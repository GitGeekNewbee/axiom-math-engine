"""Automated 9-Gate Math Academy Quality Verifier for Axiom Node Generators.

Usage:
    .\\.venv\\Scripts\\python.exe verify_node.py gr8_nor_008
    .\\.venv\\Scripts\\python.exe verify_node.py gr9_num_001 gr9_num_002
    .\\.venv\\Scripts\\python.exe verify_node.py --wave1
"""

from __future__ import annotations

import math
import re
import sys
from types import SimpleNamespace

import sympy

from app.adaptive.perseverance_fsm import get_mastery_policy_for_node
from app.api.practice import _notebook_extras, match_student_misconception
from app.generators.base import InteractiveWorkedExample
from app.generators.grading import (
    GradingMode,
    grade_submission,
    validate_raw_symbolic_guards,
)
from app.generators.registry import generate_problem_for_node
from app.generators.spec_engine import (
    evaluate_trap_diagnostics,
    has_node_spec,
    has_unresolved_placeholders,
    load_curriculum_graph,
    validate_locked_mastery_rules,
)
from app.generators.sympy_pool import verify_symbolic_equivalence
from app.notation.ast_forms import RequiredASTForm
from app.notation.sa_lexer import parse_sa_input

BANNED_PROMPT_SUBSTRINGS = (
    "Assume ",
    "assume ",
    "non-zero",
    "nonzero",
    "Write your answer as a power of",
)


def _normalize_faded_math(raw: str) -> str:
    """Mirror LessonPlayer.tsx normalizeMathExpression for Faded Step verification."""
    s = raw.strip()
    s = re.sub(r"^\$+|\$+$", "", s)
    s = s.replace("**", "^")
    s = re.sub(r"\\cdot|\\times|\*", "", s)
    s = re.sub(r"\{([^{}]+)\}", r"\1", s)
    s = re.sub(r"[()]", "", s)
    s = re.sub(r"\\\s+", "", s)
    s = re.sub(r"\s+", "", s)
    return s.lower()


def _is_faded_answer_match(student_input: str, canonical_answer: str) -> bool:
    if not student_input.strip():
        return False
    if student_input.strip() == canonical_answer.strip():
        return True
    return _normalize_faded_math(student_input) == _normalize_faded_math(canonical_answer)


def _latex_expr_to_lexer_ascii(tex: str) -> str:
    """Convert a LaTeX math snippet (including \\frac, \\dfrac, \\div) into SA lexer input."""
    s = tex.strip()
    s = s.replace("{,}", ",")
    s = s.replace(r"\left(", "(").replace(r"\right)", ")")
    s = s.replace(r"\left", "").replace(r"\right", "")
    frac_pattern = re.compile(
        r"\\d?frac\{([^{}]+(?:\{[^{}]*\}[^{}]*)*)\}\{([^{}]+(?:\{[^{}]*\}[^{}]*)*)\}"
    )
    guard = 0
    while frac_pattern.search(s) and guard < 10:
        s = frac_pattern.sub(r"((\1)/(\2))", s)
        guard += 1
    s = s.replace(r"\times", "*").replace(r"\cdot", "*").replace(r"\div", "/")
    s = s.replace("{", "(").replace("}", ")")
    return s


_CLASSIFICATION_PROMPT_MARKERS: tuple[str, ...] = (
    "classif",
    "select all number sets",
    "number sets",
    "sets to which",
    "which set",
)

_CATEGORICAL_EXACT_LOWER: frozenset[str] = frozenset(
    {
        "constant difference",
        "constant ratio",
        "neither",
        "non-real",
        "undefined",
        "surplus",
        "deficit",
        "straight line",
        "hyperbola",
    }
)

_SET_TOKENS: frozenset[str] = frozenset(
    {"N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"}
)

_BARE_TARGET_VAR_RE = re.compile(r"^(?:SI|CI|[a-zA-Z](?:_\{?[a-zA-Z0-9]+\}?)?)$")
_MIXED_FRAC_RE = re.compile(r"(\d+)\s*\\d?frac\{([^{}]+)\}\{([^{}]+)\}")
_SQRT_RE = re.compile(r"\\sqrt\{([^{}]+(?:\{[^{}]*\}[^{}]*)*)\}")
_CBRT_RE = re.compile(r"\\sqrt\[3\]\{([^{}]+(?:\{[^{}]*\}[^{}]*)*)\}")
_RAND_AMOUNT_RE = re.compile(r"\\text\{R\}\s*(-?\d+(?:[.,]|\{,\})?\d*)")


def _clean_faded_latex_to_ascii(tex: str) -> str:
    """Convert LaTeX math (with SA commas, units, mixed numbers, roots, fractions) to ASCII."""
    s = tex.strip()
    s = re.sub(r"^\$+|\$+$", "", s).strip()
    s = s.replace("{,}", ".")
    s = s.rstrip(".,;:")
    s = re.sub(r"\\text\{R\}\s*", "", s)
    s = re.sub(r"\\text\{USD\}\\,?\s*", "", s)
    s = re.sub(
        r"\\text\{\s*(?:km/h|hours?|min|m\\ell|\\ell|kPa|m\^3|km|m|kg|g|R|%)\s*\}",
        "",
        s,
    )
    s = re.sub(r"\s*\\text\{[^}]*\}\s*$", "", s)
    s = s.replace(r"\%", "")
    s = _MIXED_FRAC_RE.sub(r"(\1 + (\2)/(\3))", s)
    s = s.replace(r"\left(", "(").replace(r"\right)", ")")
    s = s.replace(r"\left", "").replace(r"\right", "")
    frac_pattern = re.compile(
        r"\\d?frac\{([^{}]+(?:\{[^{}]*\}[^{}]*)*)\}\{([^{}]+(?:\{[^{}]*\}[^{}]*)*)\}"
    )
    for _ in range(10):
        if not frac_pattern.search(s):
            break
        s = frac_pattern.sub(r"((\1)/(\2))", s)
    for _ in range(5):
        if not _CBRT_RE.search(s):
            break
        s = _CBRT_RE.sub(r"cbrt(\1)", s)
    for _ in range(5):
        if not _SQRT_RE.search(s):
            break
        s = _SQRT_RE.sub(r"sqrt(\1)", s)
    s = s.replace(r"\times", "*").replace(r"\cdot", "*").replace(r"\div", "/")
    s = s.replace("{", "(").replace("}", ")")
    s = re.sub(r"(\d),(\d)", r"\1.\2", s)
    return s.strip()


def _parse_faded_sympy_expr(raw: str) -> sympy.Expr | None:
    """Best-effort SymPy parse of a LaTeX or SA math expression for faded-step checking."""
    ascii_s = _clean_faded_latex_to_ascii(raw)
    if not ascii_s or ";" in ascii_s or ":" in ascii_s or "<" in ascii_s or ">" in ascii_s:
        return None
    # Reject multi-word English text strings that are not algebraic expressions
    if re.search(r"[a-zA-Z]{4,}", re.sub(r"\b(?:sqrt|cbrt)\b", "", ascii_s)):
        return None
    if "cbrt(" not in ascii_s:
        try:
            parsed = parse_sa_input(ascii_s, expected_arity=1, allow_decimal_point=True)
            if parsed.parsed_items:
                return parsed.parsed_items[0]
        except Exception:
            pass
    try:
        local_ns = {"cbrt": lambda v: sympy.real_root(v, 3), "sqrt": sympy.sqrt}
        return sympy.sympify(ascii_s.replace("^", "**"), locals=local_ns)
    except Exception:
        return None


def _faded_exprs_equivalent(e1: sympy.Expr, e2: sympy.Expr, *, tol: float = 0.02) -> bool:
    """Check exact SymPy equivalence, rounded numeric equivalence, or positive-domain probe."""
    try:
        if sympy.simplify(sympy.expand(e1 - e2)) == 0:
            return True
    except Exception:
        pass
    try:
        if not e1.free_symbols and not e2.free_symbols:
            v1 = complex(sympy.N(e1))
            v2 = complex(sympy.N(e2))
            if abs(v1.imag) < 1e-9 and abs(v2.imag) < 1e-9:
                if abs(v1.real - v2.real) <= tol:
                    return True
            return False
    except Exception:
        pass
    syms = sorted(e1.free_symbols | e2.free_symbols, key=lambda s: s.name)
    if syms:
        try:
            checked = 0
            for pt in (1.7, 2.3, 3.1):
                sub = {s: pt + 0.2 * i for i, s in enumerate(syms)}
                v1 = complex(e1.subs(sub).evalf())
                v2 = complex(e2.subs(sub).evalf())
                if abs(v1 - v2) > 1e-5:
                    return False
                checked += 1
            return checked > 0
        except Exception:
            return False
    return False


def _is_standalone_equation_step(step_latex: str) -> bool:
    s = step_latex.strip()
    return s.startswith("$") and s.endswith("$") and s.count("$") == 2 and "=" in s


def _is_set_classification_answer(canonical: str) -> bool:
    parts = [p.strip() for p in canonical.split(";") if p.strip()]
    return bool(parts) and all(p in _SET_TOKENS for p in parts)


def _is_categorical_answer(canonical: str) -> bool:
    low = canonical.strip().lower()
    if low in _CATEGORICAL_EXACT_LOWER:
        return True
    if _is_set_classification_answer(canonical):
        return True
    if low.startswith("option ") or "property" in low or "identity" in low:
        return True
    return False


def _verify_categorical_prose_consistency(
    canonical: str,
    last_step: str,
    all_steps: list[str],
) -> str | None:
    """Verify a categorical/text canonical answer agrees with the final modelled step prose."""
    c_low = canonical.strip().lower()
    l_low = last_step.lower()
    joined_low = " ".join(all_steps).lower()

    if c_low == "constant difference":
        if "difference" not in l_low or "ratios are all equal" in l_low:
            return f"Canonical 'Constant difference' inconsistent with final step {last_step!r}"
        return None
    if c_low == "constant ratio":
        if "ratio" not in l_low or "differences are all equal" in l_low:
            return f"Canonical 'Constant ratio' inconsistent with final step {last_step!r}"
        return None
    if c_low == "neither":
        if (
            not any(k in l_low for k in ("not constant", "differ", "grow", "neither"))
            or "differences are all equal" in l_low
            or "ratios are all equal" in l_low
        ):
            return f"Canonical 'Neither' inconsistent with final step {last_step!r}"
        return None
    if c_low == "non-real":
        if not any(k in l_low for k in ("non-real", "negative", "no real")):
            return f"Canonical 'Non-Real' inconsistent with final step {last_step!r}"
        return None
    if c_low == "undefined":
        if not any(k in l_low for k in ("zero", "$0$", "undefined", "not permitted", "denominator")):
            return f"Canonical 'Undefined' inconsistent with final step {last_step!r}"
        return None
    if _is_set_classification_answer(canonical):
        token_markers = {
            "N": (r"\mathbb{n}", "natural", "counting"),
            "N0": (r"\mathbb{n}_0", "whole"),
            "Z": (r"\mathbb{z}", "integer"),
            "Q": (r"\mathbb{q}", "rational", "fraction"),
            "Q'": (r"\mathbb{q}'", "irrational"),
            "R": (r"\mathbb{r}", "real"),
            "Non-Real": ("non-real", "negative", "no real"),
            "Undefined": ("zero", "$0$", "undefined", "not permitted", "denominator"),
        }
        for tok in [p.strip() for p in canonical.split(";") if p.strip()]:
            markers = token_markers.get(tok, (tok.lower(),))
            if not any(m in l_low for m in markers):
                return f"Canonical set token {tok!r} missing/inconsistent in final step {last_step!r}"
        return None
    if c_low.startswith("option "):
        if "option a" not in joined_low or "option b" not in joined_low:
            return f"Canonical {canonical!r} lacks Option A/B comparison in modelled steps"
        return None
    if "property" in c_low or "identity" in c_low:
        key_word = c_low.replace("property", "").strip().split()[0]
        if key_word not in joined_low:
            return f"Canonical {canonical!r} keyword {key_word!r} missing from modelled steps"
        return None
    if c_low not in l_low:
        return f"Canonical text answer {canonical!r} inconsistent with final step {last_step!r}"
    return None


def validate_worked_example_faded_step(
    we: InteractiveWorkedExample | None,
    *,
    label: str = "worked_example",
) -> list[str]:
    """Deterministic Gate 2 / Gate 4 guardrail verifying worked/twin example faded-step integrity.

    Returns a list of error strings (empty list means PASS).
    """
    errors: list[str] = []
    if we is None:
        return [f"{label}: Missing worked/twin example"]

    faded_prompt = (we.faded_step_prompt_latex or "").strip()
    canonical = (we.faded_step_canonical_answer or "").strip()
    ex_prompt = (we.example_prompt_sa_latex or "").strip()

    # 1. Non-empty & structural checks
    if not faded_prompt:
        errors.append(f"{label}: faded_step_prompt_latex is empty")
    elif not (faded_prompt.endswith(r"= \square$") or faded_prompt.endswith(r":\ \square$")):
        errors.append(
            f"{label}: faded_step_prompt_latex must end with '= \\square$' or ':\\ \\square$': {faded_prompt!r}"
        )
    if not canonical:
        errors.append(f"{label}: faded_step_canonical_answer is empty")
    if not we.modelled_steps:
        errors.append(f"{label}: modelled_steps must contain at least 1 step")
    if errors:
        return errors

    # 2. Self-grading under faded-step grading logic
    if not _is_faded_answer_match(canonical, canonical) or not _normalize_faded_math(canonical):
        errors.append(
            f"{label}: faded_step_canonical_answer {canonical!r} failed faded-step self-grading"
        )
    sa_norm_canonical = canonical.replace("{,}", ",")
    if not _is_faded_answer_match(sa_norm_canonical, canonical):
        errors.append(
            f"{label}: SA comma form {sa_norm_canonical!r} failed faded-step self-grading against {canonical!r}"
        )

    # 3. No stale 'Classification' label on non-classification examples (and vice versa)
    prompt_low = ex_prompt.lower()
    faded_low = faded_prompt.lower()
    if "classification" in faded_low:
        if not any(marker in prompt_low for marker in _CLASSIFICATION_PROMPT_MARKERS):
            errors.append(
                f"{label}: Stale 'Classification' in faded_step_prompt_latex ({faded_prompt!r}) "
                f"for non-classification prompt ({ex_prompt!r})"
            )
    if "how should the sequence" in prompt_low and "classified" in prompt_low:
        if "classification" not in faded_low:
            errors.append(
                f"{label}: Sequence classification example missing 'Classification' in "
                f"faded_step_prompt_latex ({faded_prompt!r})"
            )
        if canonical.lower() not in {"constant difference", "constant ratio", "neither"}:
            errors.append(
                f"{label}: Sequence classification canonical answer {canonical!r} is invalid"
            )

    # 4. Anti-spoiler check on last modelled step
    all_step_texts = [st.step_latex.strip() for st in we.modelled_steps]
    last_step = all_step_texts[-1]
    last_step_rhs_raw = (
        last_step.strip("$").split(r"\Rightarrow")[-1].split("=")[-1].strip()
    )
    last_step_ascii = _latex_expr_to_lexer_ascii(last_step_rhs_raw)
    if _normalize_faded_math(last_step_ascii) == _normalize_faded_math(canonical):
        errors.append(
            f"{label}: Last modelled_step {last_step!r} spoils faded_step_canonical_answer {canonical!r}"
        )

    # 5. Mathematical consistency of faded_step_prompt_latex LHS (when LHS is a standalone math expr)
    faded_lhs = re.sub(r"(?:=|:\\)\s*\\square\$?$", "", faded_prompt.strip("$")).strip()
    faded_lhs_verified = False
    is_bare_var = bool(_BARE_TARGET_VAR_RE.fullmatch(faded_lhs))
    if (
        not is_bare_var
        and r"\text{" not in faded_lhs
        and ";" not in faded_lhs
        and not _is_categorical_answer(canonical)
    ):
        e_faded_lhs = _parse_faded_sympy_expr(faded_lhs)
        e_canon = _parse_faded_sympy_expr(canonical)
        if e_faded_lhs is not None and e_canon is not None:
            if _faded_exprs_equivalent(e_faded_lhs, e_canon):
                faded_lhs_verified = True
            else:
                errors.append(
                    f"{label}: faded_step_prompt_latex LHS ({faded_lhs!r}) is NOT equivalent to "
                    f"faded_step_canonical_answer ({canonical!r})"
                )
        elif e_faded_lhs is not None and e_canon is None:
            errors.append(
                f"{label}: Math faded_step_prompt_latex ({faded_prompt!r}) paired with "
                f"non-math faded_step_canonical_answer ({canonical!r})"
            )

    # 6. Consistency with modelled_steps[-1].step_latex
    if _is_standalone_equation_step(last_step):
        eq_inner = last_step.strip("$").split(r"\Rightarrow")[-1].strip()
        step_lhs, step_rhs = eq_inner.split("=", 1)
        step_lhs, step_rhs = step_lhs.strip(), step_rhs.strip()

        # 6a. Multi-part check step (e.g., $\text{Check: } 119 + 85 = 204$)
        if r"\text{check:" in step_lhs.lower() and ";" in canonical:
            parts = [_parse_faded_sympy_expr(p) for p in canonical.split(";")]
            e_rhs = _parse_faded_sympy_expr(step_rhs)
            if all(p is not None for p in parts) and e_rhs is not None:
                if not _faded_exprs_equivalent(sum(parts), e_rhs):  # type: ignore[arg-type]
                    errors.append(
                        f"{label}: Multi-part canonical {canonical!r} sum does not match "
                        f"check step {last_step!r}"
                    )
            return errors

        # 6b. Multi-part canonical (';' separated): last step RHS matches the final sub-part
        if ";" in canonical and not _is_set_classification_answer(canonical):
            last_part = canonical.split(";")[-1].strip()
            e_rhs = _parse_faded_sympy_expr(step_rhs)
            e_last = _parse_faded_sympy_expr(last_part)
            if e_rhs is not None and e_last is not None:
                if not _faded_exprs_equivalent(e_rhs, e_last):
                    errors.append(
                        f"{label}: Final modelled step RHS ({step_rhs!r}) does not match "
                        f"final part ({last_part!r}) of canonical {canonical!r}"
                    )
            elif last_part.lower() not in step_rhs.lower():
                errors.append(
                    f"{label}: Final modelled step RHS ({step_rhs!r}) inconsistent with "
                    f"final part ({last_part!r}) of canonical {canonical!r}"
                )
            return errors

        # 6c. Same-target LHS (or synonym text/variable target whose RHS directly evaluates to canonical)
        norm_step_lhs = _normalize_faded_math(step_lhs)
        norm_faded_lhs = _normalize_faded_math(faded_lhs)
        same_target = norm_step_lhs == norm_faded_lhs
        if not same_target and not is_bare_var and r"\text{" not in faded_lhs:
            e_sl = _parse_faded_sympy_expr(step_lhs)
            e_fl = _parse_faded_sympy_expr(faded_lhs)
            if e_sl is not None and e_fl is not None and _faded_exprs_equivalent(e_sl, e_fl):
                same_target = True

        e_rhs = _parse_faded_sympy_expr(step_rhs)
        e_canon = _parse_faded_sympy_expr(canonical)
        if same_target:
            if e_rhs is None or e_canon is None or not _faded_exprs_equivalent(e_rhs, e_canon):
                errors.append(
                    f"{label}: Final modelled step {last_step!r} RHS ({step_rhs!r}) does not match "
                    f"faded_step_canonical_answer ({canonical!r})"
                )
            return errors
        # Synonym target label (e.g. '\% loss = ...' vs '\text{Percentage loss} = \square',
        # or 'x = ...' vs '\text{Days} = \square') where RHS directly equals canonical
        if (
            e_rhs is not None
            and e_canon is not None
            and _faded_exprs_equivalent(e_rhs, e_canon)
            and (r"\text{" in step_lhs or r"\%" in step_lhs or norm_step_lhs == "x")
        ):
            return errors

        # 6d. Equation to solve for bare target variable (e.g. $x + 3 = 4$ with $x = \square$, ans='1')
        if is_bare_var and "_" not in faded_lhs:
            var_sym = sympy.Symbol(faded_lhs)
            e_sl = _parse_faded_sympy_expr(step_lhs)
            e_sr = _parse_faded_sympy_expr(step_rhs)
            e_canon = _parse_faded_sympy_expr(canonical)
            if (
                e_sl is not None
                and e_sr is not None
                and e_canon is not None
                and var_sym in (e_sl.free_symbols | e_sr.free_symbols)
            ):
                if not _faded_exprs_equivalent(
                    e_sl.subs(var_sym, e_canon), e_sr.subs(var_sym, e_canon)
                ):
                    errors.append(
                        f"{label}: Substituting {faded_lhs}={canonical!r} does not satisfy "
                        f"final modelled equation {last_step!r}"
                    )
                return errors

        # 6e. Known intermediate-variable assignments directly linked to canonical
        e_rhs = _parse_faded_sympy_expr(step_rhs)
        e_canon = _parse_faded_sympy_expr(canonical)
        if norm_step_lhs == "i" and norm_faded_lhs == "r" and e_rhs is not None and e_canon is not None:
            if not _faded_exprs_equivalent(e_rhs * 100, e_canon):
                errors.append(
                    f"{label}: Rate canonical {canonical!r} inconsistent with {last_step!r}"
                )
            return errors
        if norm_step_lhs == "c" and norm_faded_lhs in ("y", "t_n") and e_rhs is not None and e_canon is not None:
            sym = sympy.Symbol("x") if norm_faded_lhs == "y" else sympy.Symbol("n")
            if not _faded_exprs_equivalent(e_canon.subs(sym, 0), e_rhs):
                errors.append(
                    f"{label}: Constant term in canonical {canonical!r} inconsistent with {last_step!r}"
                )
            return errors
        if norm_step_lhs == "r" and norm_faded_lhs == "t_n" and e_rhs is not None and e_canon is not None:
            n_sym = sympy.Symbol("n")
            t1_val = e_canon.subs(n_sym, 1)
            t2_val = e_canon.subs(n_sym, 2)
            if t1_val == 0 or not _faded_exprs_equivalent(t2_val / t1_val, e_rhs):
                errors.append(
                    f"{label}: Common ratio in canonical {canonical!r} inconsistent with {last_step!r}"
                )
            return errors
        if norm_step_lhs == "d" and norm_faded_lhs == "t_n" and e_rhs is not None and e_canon is not None:
            n_sym = sympy.Symbol("n")
            if not _faded_exprs_equivalent(e_canon.subs(n_sym, 2) - e_canon.subs(n_sym, 1), e_rhs):
                errors.append(
                    f"{label}: Common difference in canonical {canonical!r} inconsistent with {last_step!r}"
                )
            return errors
        if "difference" in norm_faded_lhs and e_canon is not None:
            rand_vals: list[sympy.Expr] = []
            for st in all_step_texts:
                for m in _RAND_AMOUNT_RE.findall(st):
                    ev = _parse_faded_sympy_expr(m)
                    if ev is not None:
                        rand_vals.append(ev)
            if len(rand_vals) >= 2:
                if not any(
                    _faded_exprs_equivalent(abs(rand_vals[i] - rand_vals[j]), e_canon)
                    for i in range(len(rand_vals))
                    for j in range(i + 1, len(rand_vals))
                ):
                    errors.append(
                        f"{label}: Difference canonical {canonical!r} inconsistent with modelled Rand values"
                    )
                return errors

        # 6f. If faded_lhs was already verified directly against canonical (e.g. sub-expression BODMAS step), OK
        if faded_lhs_verified:
            return errors

        # Unverified standalone equation mismatch
        errors.append(
            f"{label}: Final modelled equation {last_step!r} is inconsistent with "
            f"faded step {faded_prompt!r} -> {canonical!r}"
        )
        return errors

    # 7. Prose final step (no standalone '$LHS = RHS$' equation)
    # 7a. Categorical / text canonical answer
    if _is_categorical_answer(canonical):
        cat_err = _verify_categorical_prose_consistency(canonical, last_step, all_step_texts)
        if cat_err:
            errors.append(f"{label}: {cat_err}")
        return errors

    # 7b. Multi-part canonical ending with text label (e.g. '26000,00; ...; Surplus' or '...; Straight line')
    if ";" in canonical:
        last_part = canonical.split(";")[-1].strip()
        if _is_categorical_answer(last_part):
            cat_err = _verify_categorical_prose_consistency(last_part, last_step, all_step_texts)
            if cat_err:
                errors.append(f"{label}: {cat_err}")
            return errors
        # Consecutive integer bounds like '1; 2' -> both integers must appear in last_step
        parts = [p.strip() for p in canonical.split(";") if p.strip()]
        if all(re.fullmatch(r"-?\d+", p) for p in parts):
            if not all(re.search(rf"(?<!\d){re.escape(p)}(?!\d)", last_step) for p in parts):
                errors.append(
                    f"{label}: Multi-part integer canonical {canonical!r} inconsistent with "
                    f"final prose step {last_step!r}"
                )
            return errors

    # 7c. Ratio 'a:b' (e.g. '36:5' or unreduced equivalent '10 : 6' -> '5:3')
    if ":" in canonical and all(p.strip().isdigit() for p in canonical.split(":")):
        r_parts = [int(p.strip()) for p in canonical.split(":")]
        ratio_ok = all(re.search(rf"(?<!\d){p}(?!\d)", last_step) for p in r_parts)
        if not ratio_ok and len(r_parts) == 2:
            for a_str, b_str in re.findall(r"(\d+)\s*:\s*(\d+)", last_step):
                a_i, b_i = int(a_str), int(b_str)
                if a_i * r_parts[1] == b_i * r_parts[0] and b_i != 0:
                    ratio_ok = True
                    break
        if not ratio_ok:
            errors.append(
                f"{label}: Ratio canonical {canonical!r} inconsistent with final step {last_step!r}"
            )
        return errors

    # 7d. Surd inequality (e.g. '$9 < \sqrt{98} < 10$')
    if "<" in canonical and r"\sqrt{" in canonical:
        nums = re.findall(r"\d+", canonical)
        if len(nums) >= 3:
            lo, rad, hi = int(nums[0]), int(nums[1]), int(nums[2])
            if not (lo * lo < rad < hi * hi and str(rad) in last_step):
                errors.append(
                    f"{label}: Surd inequality canonical {canonical!r} inconsistent with final step {last_step!r}"
                )
            return errors

    # 7e. If faded_lhs itself already mathematically matched canonical, prose step is verified
    if faded_lhs_verified:
        return errors

    # 7f. LCM / HCF prose step -> verify mathematically against integers in example_prompt
    norm_faded_lhs = _normalize_faded_math(faded_lhs)
    if norm_faded_lhs in (r"\textlcm", r"\texthcf") and canonical.lstrip("-").isdigit():
        prompt_nums = [int(x) for x in re.findall(r"\$(\d+)\$", ex_prompt)]
        if len(prompt_nums) >= 2:
            expected_val = (
                math.lcm(*prompt_nums)
                if norm_faded_lhs == r"\textlcm"
                else math.gcd(*prompt_nums)
            )
            if int(canonical) != expected_val:
                errors.append(
                    f"{label}: {faded_lhs} canonical {canonical!r} != {expected_val} for {prompt_nums}"
                )
            return errors

    # 7f2. Polynomial anatomy prose step (Leading coefficient / Constant term / Degree)
    if (
        norm_faded_lhs in (r"\textleadingcoefficient", r"\textconstantterm", r"\textdegree")
        and re.fullmatch(r"-?\d+", canonical)
    ):
        poly_blocks = re.findall(r"\$([^$]+)\$", ex_prompt)
        if poly_blocks:
            e_poly = _parse_faded_sympy_expr(poly_blocks[0])
            if e_poly is not None and e_poly.free_symbols:
                x_sym = sorted(e_poly.free_symbols, key=lambda s: s.name)[0]
                try:
                    poly = sympy.Poly(sympy.expand(e_poly.doit()), x_sym)
                    if norm_faded_lhs == r"\textleadingcoefficient":
                        expected_feat = int(poly.LC())
                    elif norm_faded_lhs == r"\textconstantterm":
                        expected_feat = int(poly.eval(0))
                    else:
                        expected_feat = int(poly.degree())
                    if int(canonical) != expected_feat:
                        errors.append(
                            f"{label}: {faded_lhs} canonical {canonical!r} != {expected_feat} for {poly_blocks[0]!r}"
                        )
                    return errors
                except Exception:
                    pass

    # 7g. Bare target variable ($x = \square$, $n = \square$, $T_n = \square$, $y = \square$)
    e_canon = _parse_faded_sympy_expr(canonical)
    if is_bare_var and e_canon is not None:
        # Check preceding equation steps (and prompt equations) for variable satisfaction
        if "_" not in faded_lhs:
            var_sym = sympy.Symbol(faded_lhs)
            # Check quadratic shift prose ("shifts by $-3$")
            shift_m = re.search(r"shifts\s+by\s+\$([^$]+)\$", last_step.lower())
            if shift_m and norm_faded_lhs == "y":
                e_shift = _parse_faded_sympy_expr(shift_m.group(1))
                if e_shift is not None:
                    if not _faded_exprs_equivalent(e_canon.subs(sympy.Symbol("x"), 0), e_shift):
                        errors.append(
                            f"{label}: Quadratic shift canonical {canonical!r} inconsistent with {last_step!r}"
                        )
                    return errors
            # Search preceding steps and prompt for an equation containing var_sym
            candidate_eqs: list[str] = []
            for st in reversed(all_step_texts[:-1]):
                for m in re.findall(r"\$([^$]+)\$", st):
                    if "=" in m:
                        candidate_eqs.append(m)
            for m in re.findall(r"\$([^$]+)\$", ex_prompt):
                if "=" in m:
                    candidate_eqs.append(m)
            for eq in candidate_eqs:
                lhs_s, rhs_s = eq.split("=", 1)
                e_l = _parse_faded_sympy_expr(lhs_s)
                e_r = _parse_faded_sympy_expr(rhs_s)
                if (
                    e_l is not None
                    and e_r is not None
                    and var_sym in (e_l.free_symbols | e_r.free_symbols)
                ):
                    if not _faded_exprs_equivalent(
                        e_l.subs(var_sym, e_canon), e_r.subs(var_sym, e_canon)
                    ):
                        errors.append(
                            f"{label}: Substituting {faded_lhs}={canonical!r} fails preceding equation {eq!r}"
                        )
                    return errors
        elif norm_faded_lhs == "t_n":
            # Shifted square prose: "Every term differs from $n^2$ by $k$." (positive or negative k)
            sq_m = re.search(r"differs\s+from\s+\$n\^2\$\s+by\s+\$(-?\d+)\$", last_step.lower())
            if sq_m:
                n_sym = sympy.Symbol("n")
                diff_expr = sympy.simplify(e_canon - n_sym**2)
                if diff_expr.is_number and int(diff_expr) == int(sq_m.group(1)):
                    return errors
                errors.append(
                    f"{label}: Shifted square canonical {canonical!r} inconsistent with {last_step!r}"
                )
                return errors
            # Verify d and c from preceding modelled steps match T_n = d*n + c
            d_val = c_val = None
            for st in all_step_texts[:-1]:
                for m in re.findall(r"\$([^$]+)\$", st):
                    if "=" in m:
                        l_s, r_s = m.split("=", 1)
                        nl = _normalize_faded_math(l_s)
                        if nl == "d":
                            ev = _parse_faded_sympy_expr(r_s)
                            if ev is not None and not ev.free_symbols:
                                d_val = ev
                        elif nl == "c":
                            ev = _parse_faded_sympy_expr(r_s)
                            if ev is not None and not ev.free_symbols:
                                c_val = ev
            if d_val is not None and c_val is not None:
                n_sym = sympy.Symbol("n")
                if not _faded_exprs_equivalent(e_canon, d_val * n_sym + c_val):
                    errors.append(
                        f"{label}: Linear rule canonical {canonical!r} != {d_val}*n + {c_val}"
                    )
                return errors

    errors.append(
        f"{label}: Could not verify consistency between final prose step {last_step!r} and "
        f"faded step {faded_prompt!r} -> {canonical!r}"
    )
    return errors


def verify_node(node_id: str, seeds_per_kp: int = 50) -> None:
    """Run all 9 Math Academy Quality Gates across KP 1..4 for ``node_id`` (200 seeds)."""
    node = SimpleNamespace(id=node_id)
    total_checked = 0

    # If the node has a Wave 1+ spec.json blueprint, enforce locked mastery rules upfront.
    if has_node_spec(node_id):
        policy = get_mastery_policy_for_node(node_id)
        assert policy is not None, f"[{node_id}] Failed to resolve locked MasteryPolicy"
        validate_locked_mastery_rules(
            working_mode=policy.working_mode,
            mastery_streak_required=policy.mastery_streak_required,
            streak_reset_policy=policy.streak_reset_policy,
            node_id=node_id,
        )

    for kp in (1, 2, 3, 4):
        for seed in range(1, seeds_per_kp + 1):
            bundle = generate_problem_for_node(
                node, cognitive_level=kp, seed=seed, is_placement_mc=False
            )

            # Verify locked mastery metadata when attached to the bundle
            if bundle.working_mode is not None:
                validate_locked_mastery_rules(
                    working_mode=bundle.working_mode,
                    mastery_streak_required=int(bundle.mastery_streak_required or 0),
                    streak_reset_policy=str(bundle.streak_reset_policy or ""),
                    node_id=node_id,
                )

            # GATE 1: Worked Example & Twin Example Faded-Step Self-Verification (No Partial Boxes, No Spoilers, Strict Consistency)
            # Note: No hard character/word/line length caps on explanations or worked examples.
            we = bundle.worked_example
            we_errors = validate_worked_example_faded_step(we, label="worked_example")
            assert not we_errors, (
                f"[{node_id} KP={kp} seed={seed}] Worked example faded-step guardrail failed: "
                + "; ".join(we_errors)
            )
            assert we is not None

            twin_we = _notebook_extras(node, bundle, seed).get("twin_example")
            twin_errors = validate_worked_example_faded_step(twin_we, label="twin_example")
            assert not twin_errors, (
                f"[{node_id} KP={kp} seed={seed}] Twin example faded-step guardrail failed: "
                + "; ".join(twin_errors)
            )

            # GATE 2: 4 Unique MC Options & Valid Correct Option ID
            assert bundle.mc_options and len(bundle.mc_options) == 4, (
                f"[{node_id} KP={kp} seed={seed}] Expected 4 mc_options"
            )
            labels = [o.label_sa_latex for o in bundle.mc_options]
            assert len(set(labels)) == 4, (
                f"[{node_id} KP={kp} seed={seed}] Duplicate MC distractors: {labels}"
            )
            option_ids = {o.option_id for o in bundle.mc_options}
            assert bundle.correct_option_id in option_ids, (
                f"[{node_id} KP={kp} seed={seed}] Invalid correct_option_id "
                f"'{bundle.correct_option_id}' not in {option_ids}"
            )

            # GATE 3: Balanced Inline $...$ Math Delimiters & Zero Unresolved [[param]] Tokens
            all_strings = [
                bundle.prompt_sa_latex,
                we.rule_summary_sa_latex,
                we.example_prompt_sa_latex,
                we.faded_step_prompt_latex,
                *labels,
                *[s.step_latex for s in we.modelled_steps],
                *[s.explanation_short for s in we.modelled_steps],
                *[s.hint_sa_latex for s in bundle.socratic_steps],
                *(bundle.solution_steps_sa_latex or []),
                *(bundle.variable_ledger or []),
                *list(bundle.misconception_diagnostics.values()),
            ]
            for text in all_strings:
                dollar_count = text.count("$")
                assert dollar_count % 2 == 0, (
                    f"[{node_id} KP={kp} seed={seed}] Unbalanced '$' delimiters in: {text}"
                )
                assert not has_unresolved_placeholders(text), (
                    f"[{node_id} KP={kp} seed={seed}] Unresolved [[param]] placeholder in: {text}"
                )

            # GATE 4: Canonical Answer Must Grade as CORRECT and NEVER Trigger a Misconception
            grading_mode = GradingMode(bundle.grading_mode or GradingMode.SYMBOLIC_EXACT.value)
            ui_input_type = bundle.ui_input_type or "math_input"

            if grading_mode == GradingMode.SYMBOLIC_EXACT and ui_input_type == "math_input":
                target_parse = parse_sa_input(
                    "; ".join(bundle.canonical_expr_strings),
                    expected_arity=bundle.expected_arity,
                    expect_integer=bundle.expect_integer,
                )
                target_exprs = target_parse.parsed_items or ()
                # Only remove '*' when followed by a letter or '(', preserving '3,5*10^4'
                user_readable_canonical = re.sub(
                    r"\*(?=[a-zA-Z(])",
                    "",
                    "; ".join(bundle.canonical_expr_strings).replace("**", "^"),
                )
                user_parse = parse_sa_input(
                    user_readable_canonical,
                    expected_arity=bundle.expected_arity,
                    expect_integer=bundle.expect_integer,
                )
                guard_err = validate_raw_symbolic_guards(
                    user_readable_canonical,
                    required_form=bundle.required_ast_form,
                    task_id=bundle.task_id,
                    parsed_exprs=user_parse.parsed_items or (),
                )
                assert guard_err is None, (
                    f"[{node_id} KP={kp} seed={seed}] Canonical answer '{user_readable_canonical}' "
                    f"failed raw structural guard: {guard_err.detail_message}"
                )
                outcome = verify_symbolic_equivalence(
                    user_exprs=user_parse.parsed_items or (),
                    target_exprs=target_exprs,
                    required_form=bundle.required_ast_form,
                )
                assert outcome.is_correct, (
                    f"[{node_id} KP={kp} seed={seed}] Canonical answer '{user_readable_canonical}' "
                    f"failed grading: {outcome.detail_message}"
                )
                assert outcome.reason != "TIMEOUT", (
                    f"[{node_id} KP={kp} seed={seed}] SymPy verification timed out!"
                )
                if user_parse.parsed_items:
                    false_positive_misc = match_student_misconception(
                        user_parse.parsed_items[0], bundle.misconception_diagnostics
                    )
                    assert false_positive_misc is None, (
                        f"[{node_id} KP={kp} seed={seed}] Canonical answer '{user_readable_canonical}' "
                        f"collided with misconception_diagnostics: {false_positive_misc}"
                    )
                if bundle.trap_diagnostics_spec:
                    trap_hit = evaluate_trap_diagnostics(
                        bundle.trap_diagnostics_spec,
                        task_id=bundle.task_id,
                        raw_input=user_readable_canonical,
                        seed_parameters=bundle.seed_parameters,
                        strict=True,
                    )
                    assert trap_hit is None, (
                        f"[{node_id} KP={kp} seed={seed}] Canonical answer '{user_readable_canonical}' "
                        f"triggered trap_diagnostics: {trap_hit}"
                    )
            else:
                canonical_joined = "; ".join(bundle.canonical_expr_strings)
                outcome = grade_submission(
                    raw_input=canonical_joined,
                    target_answers=bundle.canonical_expr_strings,
                    grading_mode=grading_mode,
                    required_form=bundle.required_ast_form,
                    rounding=bundle.rounding,
                    ui_input_type=ui_input_type,
                    correct_option_id=bundle.correct_option_id,
                    part_grading_modes=bundle.part_grading_modes,
                    task_id=bundle.task_id,
                    seed_parameters=bundle.seed_parameters,
                )
                assert outcome.is_correct, (
                    f"[{node_id} KP={kp} seed={seed} mode={grading_mode.value}] "
                    f"Canonical answer '{canonical_joined}' failed grading: {outcome.detail_message}"
                )
                assert canonical_joined not in bundle.misconception_diagnostics, (
                    f"[{node_id} KP={kp} seed={seed}] Canonical answer '{canonical_joined}' "
                    f"collided with misconception_diagnostics key!"
                )
                # Strict trap_diagnostics check: zero NameErrors and canonical answer never triggers a trap
                if bundle.trap_diagnostics_spec:
                    trap_hit = evaluate_trap_diagnostics(
                        bundle.trap_diagnostics_spec,
                        task_id=bundle.task_id,
                        raw_input=canonical_joined,
                        seed_parameters=bundle.seed_parameters,
                        strict=True,
                    )
                    assert trap_hit is None, (
                        f"[{node_id} KP={kp} seed={seed}] Canonical answer '{canonical_joined}' "
                        f"triggered trap_diagnostics: {trap_hit}"
                    )
                target_exprs = ()

            # GATE 5: Unsimplified Prompt Expression Must Be REJECTED by Stage 2 AST Form
            math_segments = re.findall(r"\$([^$]+)\$", bundle.prompt_sa_latex)
            assert len(math_segments) >= 1, (
                f"[{node_id} KP={kp} seed={seed}] prompt_sa_latex must contain at least one $...$ math block"
            )
            if (
                grading_mode == GradingMode.SYMBOLIC_EXACT
                and ui_input_type == "math_input"
                and bundle.required_ast_form
                in (
                    RequiredASTForm.POSITIVE_EXPONENTS_ONLY,
                    RequiredASTForm.SCIENTIFIC_NOTATION,
                    RequiredASTForm.STANDARD_DECIMAL_OR_INT,
                    RequiredASTForm.FACTORED_PRODUCT,
                )
            ):
                raw_prompt_expr = _latex_expr_to_lexer_ascii(math_segments[0])
                if "=" not in raw_prompt_expr and ";" not in raw_prompt_expr:
                    try:
                        unsimp_parse = parse_sa_input(raw_prompt_expr, expected_arity=1)
                    except ValueError:
                        unsimp_parse = None
                    if unsimp_parse and unsimp_parse.parsed_items:
                        unsimp_outcome = verify_symbolic_equivalence(
                            user_exprs=unsimp_parse.parsed_items,
                            target_exprs=target_exprs,
                            required_form=bundle.required_ast_form,
                        )
                        assert not unsimp_outcome.is_correct, (
                            f"[{node_id} KP={kp} seed={seed}] Unsimplified prompt '{raw_prompt_expr}' "
                            f"was falsely accepted as CORRECT!"
                        )

            # GATE 6: Socratic Sub-Step Answers Must Never Collide with Misconception Keys
            for soc_step in bundle.socratic_steps:
                for sub_str in soc_step.expected_sub_answer_exprs:
                    if sub_str in set(bundle.canonical_expr_strings):
                        continue
                    assert sub_str not in bundle.misconception_diagnostics, (
                        f"[{node_id} KP={kp} seed={seed}] Socratic sub-step answer '{sub_str}' "
                        f"collided directly with misconception key"
                    )
                    if grading_mode == GradingMode.SYMBOLIC_EXACT and ui_input_type == "math_input":
                        try:
                            sub_parse = parse_sa_input(sub_str, expected_arity=1)
                        except ValueError:
                            sub_parse = None
                        if sub_parse and sub_parse.parsed_items:
                            collided_msg = match_student_misconception(
                                sub_parse.parsed_items[0], bundle.misconception_diagnostics
                            )
                            assert collided_msg is None, (
                                f"[{node_id} KP={kp} seed={seed}] Socratic sub-step answer '{sub_str}' "
                                f"collided with misconception key: {collided_msg}"
                            )

            # GATE 7: Prompt Purity & Display Fraction (\dfrac) Enforcement
            for banned in BANNED_PROMPT_SUBSTRINGS:
                assert banned not in bundle.prompt_sa_latex, (
                    f"[{node_id} KP={kp} seed={seed}] Banned workaround phrase '{banned}' "
                    f"found in prompt_sa_latex: {bundle.prompt_sa_latex}"
                )
            for tex_check in (
                bundle.prompt_sa_latex,
                we.example_prompt_sa_latex,
                we.faded_step_prompt_latex,
                *[s.step_latex for s in we.modelled_steps],
                *(bundle.solution_steps_sa_latex or []),
            ):
                assert r"\frac{" not in tex_check, (
                    f"[{node_id} KP={kp} seed={seed}] Use display-style \\dfrac{{}}{{}} instead of "
                    f"cramped inline \\frac{{}}{{}} in: {tex_check}"
                )

            # GATE 8: Misconception Dictionary Coverage (At Least 2 Distinct Traps Per KP)
            assert len(bundle.misconception_diagnostics) >= 2, (
                f"[{node_id} KP={kp} seed={seed}] Expected at least 2 entries in "
                f"misconception_diagnostics, got {len(bundle.misconception_diagnostics)}"
            )

            # GATE 9: Non-Duplication Between Misconception Feedback and Socratic Hints
            assert len(bundle.socratic_steps) >= 2, (
                f"[{node_id} KP={kp} seed={seed}] Expected at least 2 socratic_steps"
            )
            soc_texts = {s.hint_sa_latex.strip() for s in bundle.socratic_steps}
            for misc_msg in bundle.misconception_diagnostics.values():
                assert misc_msg.strip() not in soc_texts, (
                    f"[{node_id} KP={kp} seed={seed}] Misconception message duplicates Socratic hint: {misc_msg}"
                )

            total_checked += 1

    print(
        f"PASS: Node '{node_id}' passed all 9 Math Academy Quality Gates across {total_checked} seeds (KP 1..4)!"
    )


def main(argv: list[str] | None = None) -> None:
    raw_args = list(sys.argv[1:] if argv is None else argv)
    seeds_per_kp = 50
    filtered: list[str] = []
    i = 0
    while i < len(raw_args):
        tok = raw_args[i]
        if tok == "--seeds" and i + 1 < len(raw_args):
            total_seeds = int(raw_args[i + 1])
            seeds_per_kp = max(1, total_seeds // 4)
            i += 2
        elif tok.startswith("--seeds="):
            total_seeds = int(tok.split("=", 1)[1])
            seeds_per_kp = max(1, total_seeds // 4)
            i += 1
        elif tok in ("--node", "--nodes"):
            i += 1
        elif tok.startswith("--node="):
            filtered.append(tok.split("=", 1)[1])
            i += 1
        else:
            filtered.append(tok)
            i += 1

    if not filtered:
        targets = ["gr8_nor_008"]
    elif filtered in (["--wave1"], ["--all"], ["--all-gr9"]):
        targets = sorted(load_curriculum_graph().get("nodes", {}).keys())
    elif filtered == ["--wave2"]:
        targets = sorted(
            nid for nid in load_curriculum_graph().get("nodes", {}).keys() if nid.startswith("gr9_fin_")
        )
    elif filtered == ["--wave3a"]:
        targets = sorted(
            nid for nid in load_curriculum_graph().get("nodes", {}).keys() if nid.startswith("gr9_exp_")
        )
    elif filtered == ["--wave3b"]:
        targets = sorted(
            nid
            for nid in load_curriculum_graph().get("nodes", {}).keys()
            if nid.startswith(("gr9_pat_", "gr9_fnc_"))
        )
    elif filtered == ["--wave3c"]:
        targets = sorted(
            nid
            for nid in load_curriculum_graph().get("nodes", {}).keys()
            if nid.startswith("gr9_alg_")
        )
    else:
        targets = filtered
    for nid in targets:
        verify_node(nid, seeds_per_kp=seeds_per_kp)


if __name__ == "__main__":
    main()
