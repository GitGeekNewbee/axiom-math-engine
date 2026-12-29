"""Engine support for Wave 1+ blueprint spec.json schemas.

Provides:
- ``[[param]]`` placeholder interpolation (zero collision with LaTeX ``{}`` braces).
- South African CAPS formatting and number-theory helpers referenced by specs.
- Locked mastery rule loading and validation from ``curriculum_graph.json`` / ``spec.json``.
- Display-fraction normalization (``\\frac`` -> ``\\dfrac``).
"""

from __future__ import annotations

import json
import math
import re
from decimal import ROUND_HALF_UP, Decimal
from functools import lru_cache
from pathlib import Path
from typing import Any

import sympy

from app.notation.ast_forms import (
    _split_unevaluated_fraction,
    is_completely_factored_ast,
    is_simplified_rational_ast,
)
from app.notation.sa_lexer import (
    _LATEX_SPACING_RE,
    _has_matching_outer_parens,
    parse_sa_input,
)

_PLACEHOLDER_RE = re.compile(r"\[\[([a-zA-Z_]\w*)\]\]")
_EXACT_SINGLE_PLACEHOLDER_RE = re.compile(r"^\[\[([a-zA-Z_]\w*)\]\]$")
_INLINE_FRAC_RE = re.compile(r"(?<!\\)\\frac\{")

REPO_ROOT = Path(__file__).resolve().parents[2]
BLUEPRINTS_DIR = REPO_ROOT / "blueprints"
CURRICULUM_GRAPH_PATH = REPO_ROOT / "curriculum_graph.json"

LOCKED_MASTERY_RULES: dict[str, tuple[int, str]] = {
    "single_answer": (5, "hard_reset"),
    "guided_steps": (5, "hard_reset"),
    "multi_part_scenario": (3, "soft_decrement"),
}


def validate_locked_mastery_rules(
    working_mode: str,
    mastery_streak_required: int,
    streak_reset_policy: str,
    *,
    node_id: str = "<unknown>",
) -> None:
    """Enforce the locked mastery rules from spec.json.

    - ``single_answer`` / ``guided_steps`` -> 5 consecutive with ``hard_reset``.
    - ``multi_part_scenario`` -> 3 consecutive with ``soft_decrement``.
    """
    if working_mode not in LOCKED_MASTERY_RULES:
        raise ValueError(
            f"[{node_id}] Unsupported working_mode '{working_mode}'. "
            f"Expected one of {sorted(LOCKED_MASTERY_RULES)}."
        )
    expected_streak, expected_policy = LOCKED_MASTERY_RULES[working_mode]
    if mastery_streak_required != expected_streak or streak_reset_policy != expected_policy:
        raise ValueError(
            f"[{node_id}] Locked mastery rule violation for working_mode='{working_mode}': "
            f"expected (streak={expected_streak}, policy='{expected_policy}'), "
            f"got (streak={mastery_streak_required}, policy='{streak_reset_policy}')."
        )


def interpolate_template(template: str, params: dict[str, Any]) -> str:
    """Replace ``[[param]]`` tokens using ``params`` without touching LaTeX ``{}`` braces."""

    def _replace(match: re.Match[str]) -> str:
        key = match.group(1)
        if key not in params:
            raise KeyError(
                f"Missing parameter '{key}' required by template: {template!r}"
            )
        val = params[key]
        if isinstance(val, list):
            return "; ".join(str(item) for item in val)
        return str(val)

    return _PLACEHOLDER_RE.sub(_replace, template)


def interpolate_target_answer(
    target_answer: str | list[str],
    params: dict[str, Any],
) -> str | list[str]:
    """Interpolate a spec ``target_answer`` string or list using ``[[param]]`` tokens.

    If ``target_answer`` is a single token like ``"[[expected_sets]]"`` whose parameter
    value is a Python list, the list of strings is returned directly.
    """
    if isinstance(target_answer, list):
        return [interpolate_template(item, params) for item in target_answer]

    exact = _EXACT_SINGLE_PLACEHOLDER_RE.match(target_answer.strip())
    if exact:
        key = exact.group(1)
        if key not in params:
            raise KeyError(f"Missing target_answer parameter '{key}'.")
        val = params[key]
        if isinstance(val, list):
            return [str(x) for x in val]
        return str(val)

    return interpolate_template(target_answer, params)


def has_unresolved_placeholders(text: str) -> bool:
    """Return True if any ``[[...]]`` token remains uninterpolated."""
    return bool(_PLACEHOLDER_RE.search(text))


def to_display_latex(text: str) -> str:
    """Upgrade inline ``\\frac{`` to display-style ``\\dfrac{`` and keep USD symbols SaLatexMath-safe."""
    out = _INLINE_FRAC_RE.sub(r"\\dfrac{", text)
    # SaLatexMath (protected) splits on any '$' character, including '\$'.
    # Replace escaped currency '\$' with '\text{USD}\,' so inline $...$ delimiters stay balanced.
    out = out.replace(r"\$", r"\text{USD}\,")
    return out


def round_half_up(value: int | float | Decimal | str, ndigits: int | None = None) -> int | float:
    """Round using SA CAPS half-up rounding (5 always rounds away from zero, never banker's rounding).

    Matches Python ``round()`` return types: ``int`` when ``ndigits is None``, ``float`` otherwise.
    """
    if isinstance(value, float) and not math.isfinite(value):
        return value
    dec = value if isinstance(value, Decimal) else Decimal(str(value))
    if ndigits is None:
        return int(dec.quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    quantum = Decimal(10) ** (-ndigits)
    return float(dec.quantize(quantum, rounding=ROUND_HALF_UP))


def round_half_up_2(value: int | float | Decimal | str) -> float:
    """Round a numeric value to 2 decimal places using exact SA CAPS ROUND_HALF_UP."""
    return float(round_half_up(value, 2))


def format_sa_thousands(value: int | float | Decimal, decimal_places: int = 0) -> str:
    """Format an integer or decimal with South African space thousands and decimal comma."""
    if decimal_places <= 0:
        return f"{int(round_half_up(value)):,}".replace(",", " ")
    dec = value if isinstance(value, Decimal) else Decimal(str(value))
    rounded = dec.quantize(Decimal(10) ** (-decimal_places), rounding=ROUND_HALF_UP)
    formatted = f"{rounded:,.{decimal_places}f}"
    int_part, frac_part = formatted.split(".")
    return f"{int_part.replace(',', ' ')},{frac_part}"


def format_sa_decimal(value: float | int | Decimal, decimal_places: int = 2) -> str:
    """Format a number with South African decimal comma and fixed decimal places (ROUND_HALF_UP)."""
    if isinstance(value, float) and not math.isfinite(value):
        return str(value)
    dec = value if isinstance(value, Decimal) else Decimal(str(value))
    if decimal_places <= 0:
        return str(dec.quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    rounded = dec.quantize(Decimal(10) ** (-decimal_places), rounding=ROUND_HALF_UP)
    return f"{rounded:.{decimal_places}f}".replace(".", ",")


def frac_or_sa_decimal(num: int, den: int, display_form: str) -> str:
    """Render ``num / den`` either as a display fraction or a clean SA terminating decimal."""
    if display_form == "fraction":
        return rf"\dfrac{{{num}}}{{{den}}}"
    val = num / den
    formatted = f"{val:.6f}".rstrip("0").rstrip(".")
    return formatted.replace(".", ",")


def is_perfect_square(n: int) -> bool:
    """Return True iff ``n`` is a non-negative perfect square."""
    if n < 0:
        return False
    root = math.isqrt(n)
    return root * root == n


def max_prime_factor(n: int) -> int:
    """Return the largest prime factor of ``|n|`` (or 1 if ``|n| <= 1``)."""
    rem = abs(int(n))
    if rem <= 1:
        return 1
    largest = 1
    factor = 2
    while factor * factor <= rem:
        while rem % factor == 0:
            largest = factor
            rem //= factor
        factor += 1 if factor == 2 else 2
    if rem > 1:
        largest = rem
    return largest


def v2(n: int) -> int:
    """Return the 2-adic valuation (exponent of 2 in prime factorisation of ``n``)."""
    val = abs(int(n))
    if val == 0:
        return 0
    count = 0
    while val % 2 == 0:
        count += 1
        val //= 2
    return count


def format_prime_factorisation_latex(e2: int, e3: int, e5: int, e7: int) -> str:
    """Format prime factorisation with SA ``\\times`` and omitted exponent 1."""
    parts: list[str] = []
    for base, exp in ((2, e2), (3, e3), (5, e5), (7, e7)):
        if exp == 1:
            parts.append(str(base))
        elif exp > 1:
            parts.append(f"{base}^{{{exp}}}")
    return r" \times ".join(parts) if parts else "1"


def format_prime_factorisation_ascii(e2: int, e3: int, e5: int, e7: int) -> str:
    """Format prime factorisation in ASCII syntax accepted by ``parse_sa_input``."""
    parts: list[str] = []
    for base, exp in ((2, e2), (3, e3), (5, e5), (7, e7)):
        if exp == 1:
            parts.append(str(base))
        elif exp > 1:
            parts.append(f"{base}^{exp}")
    return " * ".join(parts) if parts else "1"


@lru_cache(maxsize=1)
def load_curriculum_graph() -> dict[str, Any]:
    """Load and cache ``curriculum_graph.json`` if present."""
    if not CURRICULUM_GRAPH_PATH.exists():
        return {"schema_version": "2.0", "node_count": 0, "nodes": {}}
    return json.loads(CURRICULUM_GRAPH_PATH.read_text(encoding="utf-8"))


def validate_target_seconds_per_item(
    value: Any,
    *,
    node_id: str = "<unknown>",
    task_id: str | None = None,
) -> float | None:
    """Validate optional ``target_seconds_per_item`` automaticity metadata.

    Returns ``None`` when omitted/``None`` (backward-compatible default for existing specs),
    otherwise validates a finite positive ``int``/``float`` (excluding ``bool``) and returns ``float``.
    """
    if value is None:
        return None
    scope = f"{node_id}/{task_id}" if task_id else node_id
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(
            f"[{scope}] Invalid target_seconds_per_item={value!r}: expected positive int or float."
        )
    seconds = float(value)
    if not math.isfinite(seconds) or seconds <= 0.0:
        raise ValueError(
            f"[{scope}] Invalid target_seconds_per_item={value!r}: must be a finite number > 0."
        )
    return seconds


def get_target_seconds_per_item(
    spec: dict[str, Any],
    task_id: str | None = None,
) -> float | None:
    """Resolve optional automaticity target (task-level override first, then top-level spec)."""
    node_id = str(spec.get("node_id", "<unknown>"))
    if task_id:
        for tier_obj in (spec.get("difficulty_ladder") or {}).values():
            for task in tier_obj.get("tasks") or []:
                if task.get("task_id") == task_id and task.get("target_seconds_per_item") is not None:
                    return validate_target_seconds_per_item(
                        task.get("target_seconds_per_item"),
                        node_id=node_id,
                        task_id=task_id,
                    )
    return validate_target_seconds_per_item(
        spec.get("target_seconds_per_item"),
        node_id=node_id,
    )


@lru_cache(maxsize=64)
def load_node_spec(node_id: str) -> dict[str, Any]:
    """Load, validate locked mastery rules and optional automaticity metadata, and cache ``spec.json``."""
    spec_path = BLUEPRINTS_DIR / node_id / "spec.json"
    if not spec_path.exists():
        raise FileNotFoundError(f"Blueprint spec not found for node '{node_id}': {spec_path}")
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    validate_locked_mastery_rules(
        working_mode=str(spec["working_mode"]),
        mastery_streak_required=int(spec["mastery_streak_required"]),
        streak_reset_policy=str(spec["streak_reset_policy"]),
        node_id=node_id,
    )
    validate_target_seconds_per_item(spec.get("target_seconds_per_item"), node_id=node_id)
    for tier_obj in (spec.get("difficulty_ladder") or {}).values():
        for task in tier_obj.get("tasks") or []:
            if "target_seconds_per_item" in task:
                validate_target_seconds_per_item(
                    task.get("target_seconds_per_item"),
                    node_id=node_id,
                    task_id=str(task.get("task_id", "<missing>")),
                )
    return spec


def has_node_spec(node_id: str) -> bool:
    """Return True if a Wave 1+ ``spec.json`` blueprint exists for ``node_id``."""
    return (BLUEPRINTS_DIR / node_id / "spec.json").exists()


def load_lesson_markdown(node_id: str) -> str | None:
    """Load the full Markdown lesson content from ``blueprints/<node_id>/lesson.md`` if present."""
    lesson_path = BLUEPRINTS_DIR / node_id / "lesson.md"
    if not lesson_path.exists():
        return None
    return lesson_path.read_text(encoding="utf-8")


_SCI_RAW_RE = re.compile(
    r"^\s*([+-]?\d+(?:[.,]\d+)?)\s*"
    r"(?:\\times|\\cdot|[×⋅✕*]|(?<=\d)\s*[xX](?=\s*10))\s*"
    r"10\s*(?:\^|\*\*)\s*(?:\{\s*([+-]?\d+)\s*\}|\(\s*([+-]?\d+)\s*\)|([+-]?\d+))\s*$"
)
_LEADING_EQ_VAR_RE = re.compile(r"^(?:T_\{?[a-zA-Z0-9]+\}?|Tn|[a-zA-Z])\s*=\s*(.+)$")
_TRAILING_EQ_VAR_RE = re.compile(r"^(.+?)\s*=\s*(?:T_\{?[a-zA-Z0-9]+\}?|Tn|[a-zA-Z])$")


def parse_scientific_notation_raw(raw: str) -> tuple[float, int] | None:
    """Structurally parse raw scientific notation ``a × 10^n`` without evaluating it.

    Accepts SA decimal commas (``,`` or ``{,}``) and dots (``.``), ``\\times``, ``*``,
    ``×``, ``\\cdot``, or ``x``, and exponents in ``^n``, ``^{n}``, ``^(n)``, or ``**n``.
    Returns ``(mantissa_float, exponent_int)`` or ``None`` if not in ``a * 10^n`` form.
    """
    s = raw.strip()
    s = re.sub(r"^\$+|\$+$", "", s).strip()
    s = s.replace(r"\left(", "(").replace(r"\right)", ")")
    s = s.replace(r"\left", "").replace(r"\right", "")
    s = s.replace("{,}", ",").replace(r"\,", "").replace(r"\ ", "")
    m = _SCI_RAW_RE.match(s)
    if not m:
        return None
    mant_str = m.group(1).replace(",", ".")
    exp_str = m.group(2) or m.group(3) or m.group(4)
    if exp_str is None:
        return None
    try:
        return float(mant_str), int(exp_str)
    except ValueError:
        return None


def _split_raw_steps(raw_input: str) -> list[str]:
    """Split a single or multi-line/semicolon/JSON-array submission into stripped lines."""
    cleaned = raw_input.strip()
    if not cleaned:
        return []
    if cleaned.startswith("[") and cleaned.endswith("]"):
        try:
            parsed = json.loads(cleaned)
            if isinstance(parsed, list):
                return [str(item).strip() for item in parsed if str(item).strip()]
        except json.JSONDecodeError:
            pass
    if "\n" in cleaned:
        return [line.strip() for line in cleaned.splitlines() if line.strip()]
    if ";" in cleaned:
        coord_body = re.sub(r"^\$+|\$+$", "", cleaned).strip()
        coord_body = coord_body.replace(r"\left(", "(").replace(r"\right)", ")")
        coord_body = _LATEX_SPACING_RE.sub(" ", coord_body).strip()
        if _has_matching_outer_parens(coord_body):
            coord_body = coord_body[1:-1].strip()
        if ";" in coord_body:
            return [seg.strip() for seg in coord_body.split(";") if seg.strip()]
    return [cleaned]


def _try_parse_float_part(raw: str) -> float | None:
    s = raw.strip()
    s = re.sub(r"^\$+|\$+$", "", s).strip()
    m_lead = _LEADING_EQ_VAR_RE.match(s)
    if m_lead:
        s = m_lead.group(1).strip()
    else:
        m_trail = _TRAILING_EQ_VAR_RE.match(s)
        if m_trail:
            s = m_trail.group(1).strip()
    s = re.sub(
        r"^\s*(?:\\text\{\s*(?:R|USD|EUR|GBP)\s*\}|\\\$|R|\$|€|£|USD|EUR|GBP)\s*",
        "",
        s,
        flags=re.IGNORECASE,
    ).strip()
    s = re.sub(r"(?:\^\s*\{\s*\\circ\s*\}|\^\s*\\circ|\\degree|°)\s*$", "", s).strip()
    s = re.sub(
        r"\s*(?:\\text\{\s*(?:cm|mm|m|km|years|year|yrs|yr)\s*\}|%|km/h|km|kpa|cm|mm|min|minutes|hours|hrs|hr|h|years|year|yrs|yr|days|day|litres|litre|l|ml|rands|rand)\s*$",
        "",
        s,
        flags=re.IGNORECASE,
    ).strip()
    s = s.replace(r"\,", "").replace(r"\ ", "").replace(" ", "").replace("{,}", ".")
    if "," in s and "." in s:
        s = s.replace(",", "")
    elif "," in s:
        s = s.replace(",", ".")
    try:
        return float(s)
    except ValueError:
        pass
    # Handle fractions like "3/2" or "\\frac{3}{2}"
    try:
        parsed = parse_sa_input(s, expected_arity=1, allow_decimal_point=True)
        if not parsed.is_format_intercept and parsed.parsed_items:
            expr = parsed.parsed_items[0]
            if not expr.free_symbols:
                return float(expr.evalf(25))
    except Exception:
        pass
    return None


class _SympyEquivProxy:
    """Wrapper around a SymPy expression whose ``==`` checks mathematical equivalence.

    Retains the original unevaluated AST in ``raw_expr`` so structural predicates like
    ``is_completely_factored`` and ``is_factored_product`` inspect the student's actual form.
    """

    __slots__ = ("expr", "raw_expr")

    def __init__(self, expr: sympy.Expr, raw_expr: sympy.Expr | None = None) -> None:
        self.expr = expr
        self.raw_expr = raw_expr if raw_expr is not None else expr

    def __eq__(self, other: object) -> bool:
        if other is None:
            return False
        if isinstance(other, _SympyEquivProxy):
            other_expr = other.expr
        elif isinstance(other, sympy.Basic):
            other_expr = other
        elif isinstance(other, str):
            parsed_other = _try_parse_sympy_expr(other)
            if parsed_other is None:
                return False
            other_expr = parsed_other
        elif isinstance(other, (int, float)):
            if isinstance(other, float) and not math.isfinite(other):
                return False
            other_expr = sympy.nsimplify(other)
        else:
            return False
        if self.expr == other_expr:
            return True
        try:
            diff = sympy.simplify(sympy.expand(self.expr - other_expr))
            if diff == 0:
                return True
            if any(isinstance(sub, sympy.Float) for sub in sympy.preorder_traversal(diff)):
                rat_diff = sympy.simplify(
                    sympy.expand(
                        sympy.nsimplify(self.expr, rational=True)
                        - sympy.nsimplify(other_expr, rational=True)
                    )
                )
                return bool(rat_diff == 0)
            return False
        except Exception:
            return False

    def __repr__(self) -> str:
        return repr(self.expr)


def _is_algebraically_equivalent(expr_a: Any, expr_b: Any) -> bool:
    """Return True iff two expressions (SymPy, proxy, or math string) are algebraically equal."""
    a_raw = expr_a.expr if isinstance(expr_a, _SympyEquivProxy) else expr_a
    if isinstance(a_raw, str):
        a_raw = _try_parse_sympy_expr(a_raw)
    b_raw = expr_b.expr if isinstance(expr_b, _SympyEquivProxy) else expr_b
    if isinstance(b_raw, str):
        b_raw = _try_parse_sympy_expr(b_raw)
    if (
        a_raw is None
        or b_raw is None
        or not isinstance(a_raw, sympy.Expr)
        or not isinstance(b_raw, sympy.Expr)
    ):
        return False
    try:
        return bool(sympy.simplify(sympy.expand(a_raw - b_raw)) == 0)
    except Exception:
        return False


def _is_completely_factored(expr: Any) -> bool:
    """Return True iff the unevaluated student AST is completely factorised over ZZ."""
    if isinstance(expr, _SympyEquivProxy):
        raw_ast: Any = expr.raw_expr
    elif isinstance(expr, str):
        raw_ast = _try_parse_raw_sympy_expr(expr)
    else:
        raw_ast = expr
    if raw_ast is None or not isinstance(raw_ast, sympy.Expr):
        return False
    ok, _ = is_completely_factored_ast(raw_ast)
    return ok


def _is_factored_product(expr: Any) -> bool:
    """Return True iff the unevaluated student AST is in completely factorised product form."""
    return _is_completely_factored(expr)


def _is_simplified_rational(expr: Any) -> bool:
    """Return True iff the unevaluated student AST is a single fully simplified rational expression."""
    if isinstance(expr, _SympyEquivProxy):
        raw_ast: Any = expr.raw_expr
    elif isinstance(expr, str):
        raw_ast = _try_parse_raw_sympy_expr(expr)
    else:
        raw_ast = expr
    if raw_ast is None or not isinstance(raw_ast, sympy.Expr):
        return False
    ok, _ = is_simplified_rational_ast(raw_ast)
    return ok


def _extract_raw_step_denominator(raw_step: str) -> tuple[sympy.Expr | None, int]:
    """Extract the unevaluated denominator AST and its polynomial degree from a single step string."""
    raw_ast = _try_parse_raw_sympy_expr(raw_step)
    if raw_ast is None or isinstance(raw_ast, sympy.Add):
        return None, 0
    _, den_factors = _split_unevaluated_fraction(raw_ast)
    if not den_factors:
        return sympy.Integer(1), 0
    den_expr = (
        den_factors[0]
        if len(den_factors) == 1
        else sympy.Mul(*den_factors, evaluate=False)
    )
    try:
        expanded_den = sympy.expand(den_expr.doit())
        syms = sorted(expanded_den.free_symbols, key=lambda s: s.name)
        deg = int(sympy.Poly(expanded_den, *syms).total_degree()) if syms else 0
    except Exception:
        deg = 0
    return den_expr, deg


def _safe_expand(expr: Any) -> sympy.Expr | None:
    """Safely expand a SymPy expression, proxy, or math string."""
    raw = expr.expr if isinstance(expr, _SympyEquivProxy) else expr
    if isinstance(raw, str):
        raw = _try_parse_sympy_expr(raw)
    if raw is None or not isinstance(raw, sympy.Expr):
        return None
    try:
        return sympy.expand(raw)
    except Exception:
        return None


def _is_linear_in_x(expr: Any) -> bool:
    """Return True iff ``expr`` is a degree-1 polynomial solely in ``x``."""
    raw = expr.expr if isinstance(expr, _SympyEquivProxy) else expr
    if raw is None or not isinstance(raw, sympy.Expr):
        return False
    x_sym = sympy.Symbol("x")
    if x_sym not in raw.free_symbols or (raw.free_symbols - {x_sym}):
        return False
    try:
        poly = sympy.Poly(sympy.expand(raw), x_sym)
        return poly.degree() == 1
    except Exception:
        return False


def _submitted_has_higher_degree_than_target(submitted_expr: Any, expected: Any) -> bool:
    """Return True iff ``submitted_expr`` has a strictly higher total or per-variable degree than ``expected``."""
    sub_raw = submitted_expr.expr if isinstance(submitted_expr, _SympyEquivProxy) else submitted_expr
    if isinstance(sub_raw, str):
        sub_raw = _try_parse_sympy_expr(sub_raw)
    tgt_raw = expected.expr if isinstance(expected, _SympyEquivProxy) else expected
    if isinstance(tgt_raw, str):
        tgt_raw = _try_parse_sympy_expr(tgt_raw)
    if (
        sub_raw is None
        or tgt_raw is None
        or not isinstance(sub_raw, sympy.Expr)
        or not isinstance(tgt_raw, sympy.Expr)
    ):
        return False
    try:
        sub_exp = sympy.expand(sub_raw.doit())
        tgt_exp = sympy.expand(tgt_raw.doit())
        syms = sorted(sub_exp.free_symbols | tgt_exp.free_symbols, key=lambda s: s.name)
        if not syms or not sub_exp.free_symbols:
            return False
        sub_poly = sympy.Poly(sub_exp, *syms)
        tgt_poly = sympy.Poly(tgt_exp, *syms)
        if sub_poly.total_degree() > tgt_poly.total_degree():
            return True
        return any(sub_poly.degree(sym) > tgt_poly.degree(sym) for sym in syms)
    except Exception:
        return False


def _is_single_monomial(submitted_expr: Any) -> bool:
    """Return True iff ``submitted_expr`` simplifies to a single non-zero algebraic monomial term."""
    raw = submitted_expr.expr if isinstance(submitted_expr, _SympyEquivProxy) else submitted_expr
    if isinstance(raw, str):
        raw = _try_parse_sympy_expr(raw)
    if raw is None or not isinstance(raw, sympy.Expr) or not raw.free_symbols:
        return False
    try:
        expanded = sympy.expand(raw)
        return expanded != 0 and not isinstance(expanded, sympy.Add)
    except Exception:
        return False


def _coeff_of_x(expr: Any) -> sympy.Expr | None:
    """Return the linear coefficient of ``x`` in a polynomial containing ``x`` (or None if invalid)."""
    raw = expr.expr if isinstance(expr, _SympyEquivProxy) else expr
    if isinstance(raw, str):
        raw = _try_parse_sympy_expr(raw)
    if raw is None or not isinstance(raw, sympy.Expr):
        return None
    x_sym = sympy.Symbol("x")
    if x_sym not in raw.free_symbols:
        return None
    try:
        poly = sympy.Poly(sympy.expand(raw.doit()), x_sym)
        return poly.nth(1)
    except Exception:
        return None


def _constant_term(expr: Any) -> sympy.Expr | None:
    """Return the constant (variable-free) additive term of an algebraic expression."""
    raw = expr.expr if isinstance(expr, _SympyEquivProxy) else expr
    if isinstance(raw, str):
        raw = _try_parse_sympy_expr(raw)
    if raw is None or not isinstance(raw, sympy.Expr):
        return None
    try:
        expanded = sympy.expand(raw)
        terms = sympy.Add.make_args(expanded)
        const_terms = [t for t in terms if not t.free_symbols]
        return sympy.Add(*const_terms) if const_terms else sympy.Integer(0)
    except Exception:
        return None


def _try_parse_raw_sympy_expr(raw: str) -> sympy.Expr | None:
    """Best-effort parse of a single expression into an UNEVALUATED SymPy AST."""
    s = re.sub(r"^\$+|\$+$", "", raw.strip()).strip()
    if not s or ";" in s or "\n" in s:
        return None
    if s.startswith("="):
        s = s[1:].strip()
    if "=" in s:
        m_lead = _LEADING_EQ_VAR_RE.match(s)
        if m_lead:
            s = m_lead.group(1).strip()
        else:
            m_trail = _TRAILING_EQ_VAR_RE.match(s)
            if m_trail:
                s = m_trail.group(1).strip()
            else:
                return None
        if "=" in s:
            return None
    try:
        parsed = parse_sa_input(s, expected_arity=1, allow_decimal_point=True)
        if not parsed.is_format_intercept and parsed.parsed_items:
            return parsed.parsed_items[0]
    except Exception:
        return None
    return None


def _try_parse_sympy_expr(raw: str) -> sympy.Expr | None:
    """Best-effort parse of a single expression into simplified SymPy for trap matching."""
    raw_expr = _try_parse_raw_sympy_expr(raw)
    if raw_expr is None:
        return None
    try:
        return sympy.simplify(raw_expr)
    except Exception:
        return None


def _flex_gcd(*args: Any) -> int:
    if len(args) == 1 and isinstance(args[0], (list, tuple, set)):
        return math.gcd(*(int(x) for x in args[0]))
    return math.gcd(*(int(x) for x in args))


def _flex_lcm(*args: Any) -> int:
    if len(args) == 1 and isinstance(args[0], (list, tuple, set)):
        return math.lcm(*(int(x) for x in args[0]))
    return math.lcm(*(int(x) for x in args))


_WORD_PROBLEM_SE_TASKS = frozenset(
    {
        "word_consecutive_integers",
        "word_number_translation",
        "word_rectangle_perimeter",
        "word_consecutive_even_odd",
        "word_age_future_ratio",
    }
)
_TRAP_THEREFORE_RE = re.compile(r"^\s*(?:\\therefore|∴|therefore\b)\s*", flags=re.IGNORECASE)
_TRAP_ROOT_SPLIT_RE = re.compile(
    r"(?:\\text\{\s*or\s*\}|\bor\b|;|(?<!\d),|,(?!\d))", flags=re.IGNORECASE
)


def _extract_submitted_roots(final_line: str) -> list[float]:
    """Extract numeric root values from a quadratic final roots line (e.g. '∴ x = -1/2 or x = 3')."""
    s = re.sub(r"^\$+|\$+$", "", final_line.strip()).strip()
    s = _TRAP_THEREFORE_RE.sub("", s).strip()
    s = s.replace(r"\qquad", " ").replace(r"\quad", " ")
    if not s:
        return []
    out: list[float] = []
    for clause in _TRAP_ROOT_SPLIT_RE.split(s):
        c = _TRAP_THEREFORE_RE.sub("", clause.strip()).strip()
        if not c:
            continue
        val = _try_parse_float_part(c)
        if val is not None and math.isfinite(val):
            out.append(val)
    return out


def _extract_part_int_list(raw_part: str) -> list[int]:
    """Extract integer values from a contextual multi-integer answer (e.g. '29, 31 and 33' or '29')."""
    s = re.sub(r"^\$+|\$+$", "", raw_part.strip()).strip().rstrip(".")
    if not s or re.search(r"\d\.\d|/", s):
        return []
    s = re.sub(r"^.*?\b(?:are|is)\b\s*:?\s*", "", s, flags=re.IGNORECASE).strip()
    tokens = [tok.strip() for tok in re.split(r"(?:,|\band\b|&|\s+)+", s, flags=re.IGNORECASE) if tok.strip()]
    if not tokens or not all(re.fullmatch(r"-?\d+", tok) for tok in tokens):
        return []
    return [int(tok) for tok in tokens]


def evaluate_trap_diagnostics(
    trap_specs: list[dict[str, Any]] | None,
    *,
    task_id: str | None,
    raw_input: str,
    seed_parameters: dict[str, Any] | None = None,
    strict: bool = False,
) -> str | None:
    """Evaluate spec.json ``trap_diagnostics`` against a student submission.

    Returns the exact ``feedback`` string from the first matching trap, or ``None``.
    When ``strict=True``, re-raises ``NameError`` so verifiers catch unbound variables.
    """
    if not trap_specs:
        return None

    params = dict(seed_parameters or {})
    cleaned = raw_input.strip()
    eff_task_id = task_id or str(params.get("task_id", ""))
    if eff_task_id in _WORD_PROBLEM_SE_TASKS and not (cleaned.startswith("[") and cleaned.endswith("]")):
        parts = [seg.strip() for seg in cleaned.split(";") if seg.strip()] if ";" in cleaned else [cleaned]
    elif cleaned.startswith(("[", "{")):
        sr_stmts: list[str] | None = None
        try:
            parsed_obj = json.loads(cleaned)
            if isinstance(parsed_obj, dict) and "statement" in parsed_obj:
                sr_stmts = [str(parsed_obj["statement"]).strip()]
            elif (
                isinstance(parsed_obj, list)
                and parsed_obj
                and all(isinstance(item, dict) and "statement" in item for item in parsed_obj)
            ):
                sr_stmts = [str(item["statement"]).strip() for item in parsed_obj]
        except json.JSONDecodeError:
            sr_stmts = None
        parts = sr_stmts if sr_stmts is not None else (_split_raw_steps(cleaned) or [cleaned])
    elif re.search(r"(?<!\|)\|(?!\|)", cleaned):
        parts = [re.split(r"(?<!\|)\|(?!\|)", cleaned, maxsplit=1)[0].strip()]
    else:
        parts = _split_raw_steps(cleaned) or [cleaned]
    part_floats = [_try_parse_float_part(p) for p in parts]
    first_float = part_floats[0] if part_floats else None
    sci_parsed = parse_scientific_notation_raw(cleaned)
    raw_sympy_expr = _try_parse_raw_sympy_expr(cleaned)
    sympy_expr = _try_parse_sympy_expr(cleaned)

    def _contains_non_prime_base(expr: Any = None) -> bool:
        """Return True if the unevaluated submitted factorisation contains a non-prime base or 1."""
        target = raw_sympy_expr if raw_sympy_expr is not None else expr
        if target is None or not isinstance(target, sympy.Expr):
            return False

        def _flat_mul(node: sympy.Expr) -> list[sympy.Expr]:
            if isinstance(node, sympy.Mul):
                items: list[sympy.Expr] = []
                for arg in node.args:
                    items.extend(_flat_mul(arg))
                return items
            return [node]

        for factor in _flat_mul(target):
            if isinstance(factor, sympy.Integer):
                if not sympy.isprime(int(factor)):
                    return True
            elif isinstance(factor, sympy.Pow):
                base_node, exp_node = factor.args[0], factor.args[1]
                if not (isinstance(base_node, sympy.Integer) and isinstance(exp_node, sympy.Integer)):
                    return True
                if not sympy.isprime(int(base_node)) or int(exp_node) < 1:
                    return True
            else:
                return True
        return False

    def _first_step_contains(substr: str) -> bool:
        if not parts:
            return False
        step0 = re.sub(r"^\$+|\$+$", "", parts[0]).replace("**", "^").replace(" ", "")
        return substr.replace("**", "^").replace(" ", "") in step0

    def _pf(idx: int, default: float = float("nan")) -> float:
        if 0 <= idx < len(part_floats) and part_floats[idx] is not None:
            return float(part_floats[idx])  # type: ignore[arg-type]
        if first_float is not None:
            return float(first_float)
        return default

    # Build a rich, safe evaluation namespace matching all spec.json trigger_condition schemas
    ns: dict[str, Any] = {
        "abs": abs,
        "all": all,
        "any": any,
        "round": round_half_up,
        "round_half_up": round_half_up,
        "round_half_up_2": round_half_up_2,
        "min": min,
        "max": max,
        "int": int,
        "float": float,
        "len": len,
        "sqrt": math.sqrt,
        "gcd": _flex_gcd,
        "lcm": _flex_lcm,
        "first_step_contains": _first_step_contains,
        "contains_non_prime_base": _contains_non_prime_base,
        "is_linear_in_x": _is_linear_in_x,
        "submitted_has_higher_degree_than_target": _submitted_has_higher_degree_than_target,
        "is_single_monomial": _is_single_monomial,
        "coeff_of_x": _coeff_of_x,
        "constant_term": _constant_term,
        "is_algebraically_equivalent": _is_algebraically_equivalent,
        "is_completely_factored": _is_completely_factored,
        "is_factored_product": _is_factored_product,
        "is_simplified_rational": _is_simplified_rational,
        "expand": _safe_expand,
        "product_equals_n": bool(
            first_float is not None
            and "n" in params
            and isinstance(params["n"], (int, float))
            and abs(first_float - float(params["n"])) < 1e-9
        ),
        "task_id": task_id or params.get("task_id", ""),
        # Fallback algebraic symbols (overridden below if present in seed_parameters)
        "a": sympy.Symbol("a"),
        "a_var": sympy.Symbol("a"),
        "b": sympy.Symbol("b"),
        "b_var": sympy.Symbol("b"),
        "m": sympy.Symbol("m"),
        "n": sympy.Symbol("n"),
        "p": sympy.Symbol("p"),
        "q": sympy.Symbol("q"),
        "x": sympy.Symbol("x"),
        "y": sympy.Symbol("y"),
    }
    ns.update(params)

    # Convert single-letter variable parameter (e.g. var='x') to a SymPy Symbol for algebraic traps
    if isinstance(ns.get("var"), str) and len(ns["var"]) == 1 and ns["var"].isalpha():
        ns["var"] = sympy.Symbol(ns["var"])

    # Scientific notation & exponent bindings
    if sci_parsed is not None:
        ns["submitted_mantissa"] = sci_parsed[0]
        ns["submitted_exponent"] = sci_parsed[1]
    else:
        ns["submitted_mantissa"] = float("nan")
        ns["submitted_exponent"] = float("nan")
    if "expected_abs_exp" not in ns:
        if "exp_n" in params and isinstance(params["exp_n"], (int, float)):
            ns["expected_abs_exp"] = abs(int(params["exp_n"]))
        elif "neg_n" in params and isinstance(params["neg_n"], (int, float)):
            ns["expected_abs_exp"] = abs(int(params["neg_n"]))
    ns["submitted_expr"] = (
        _SympyEquivProxy(sympy_expr, raw_expr=raw_sympy_expr)
        if sympy_expr is not None
        else None
    )
    if part_floats and part_floats[-1] is not None:
        ns["submitted_final"] = float(part_floats[-1])
    else:
        raw_final_sympy = _try_parse_raw_sympy_expr(parts[-1]) if parts else None
        final_sympy = _try_parse_sympy_expr(parts[-1]) if parts else None
        ns["submitted_final"] = (
            _SympyEquivProxy(final_sympy, raw_expr=raw_final_sympy)
            if final_sympy is not None
            else float("nan")
        )
    ns["submitted_c"] = (
        float(part_floats[1])
        if len(part_floats) > 1 and part_floats[1] is not None
        else None
    )
    step1_raw_den, step1_den_deg = (
        _extract_raw_step_denominator(parts[0]) if parts else (None, 0)
    )
    ns["raw_denominator_degree"] = step1_den_deg
    ns["submitted_step1_den"] = (
        _SympyEquivProxy(sympy.simplify(step1_raw_den), raw_expr=step1_raw_den)
        if step1_raw_den is not None
        else None
    )

    # Geometric unit-fraction aliases (geom_unit_fraction_general_term uses t1, r_den)
    if "a" not in params and "t1" in params and "r_den" in params:
        ns["a"] = params["t1"]
    if "r" not in params and "r_den" in params:
        ns["r"] = sympy.Rational(1, int(params["r_den"]))

    # Helpful parameter aliases referenced in trigger_condition expressions across multi-task specs
    if "original_value" not in ns:
        if "original" in params:
            ns["original_value"] = params["original"]
        elif "price_cents" in params:
            ns["original_value"] = float(params["price_cents"]) / 100.0
        elif "value" in params:
            ns["original_value"] = params["value"]
    if "speed" not in ns and "speed_kmh" in params:
        ns["speed"] = params["speed_kmh"]
    if "hours_dec" not in ns and "whole_h" in params and "rem_min" in params:
        ns["hours_dec"] = float(params["whole_h"]) + float(params["rem_min"]) / 60.0
    if "x1" not in ns:
        if "litres_100" in params and "litres_avail" in params:
            ns["x1"] = params["litres_100"]
            ns["y1"] = 100
            ns["x2"] = params["litres_avail"]
        elif "ml_1" in params and "cost_1" in params and "ml_2" in params:
            ns["x1"] = params["ml_1"]
            ns["y1"] = params["cost_1"]
            ns["x2"] = params["ml_2"]
        elif "s1" in params and "t1" in params:
            ns["x1"] = params["s1"]
            ns["y1"] = params["t1"]
        elif "v1" in params and "p1" in params:
            ns["x1"] = params["v1"]
            ns["y1"] = params["p1"]
    if "w1" not in ns and "v1" in params and "p1" in params and "v2" in params:
        ns["w1"] = params["v1"]
        ns["d1"] = params["p1"]
        ns["w2"] = params["v2"]

    def _exact_pf(idx: int) -> float:
        if 0 <= idx < len(part_floats) and part_floats[idx] is not None:
            return float(part_floats[idx])  # type: ignore[arg-type]
        return float("nan")

    # Submitted value bindings
    val_scalar = first_float if first_float is not None else float("nan")
    ns["submitted_val"] = val_scalar
    ns["submitted_value"] = val_scalar
    ns["submitted_choice"] = cleaned
    ns["selected_choice"] = cleaned
    norm_answer = re.sub(r"^\$+|\$+$", "", cleaned).strip()
    norm_answer = re.sub(r"\s*=\s*", " = ", norm_answer)
    norm_answer = re.sub(r"\s+", " ", norm_answer)
    ns["submitted_answer"] = norm_answer
    ns["submitted_part_1"] = _exact_pf(0)
    ns["submitted_part_2"] = _exact_pf(1)
    ns["submitted_part_3"] = _exact_pf(2)
    ns["submitted_part_4"] = _exact_pf(3)
    ns["submitted_roots"] = _extract_submitted_roots(parts[-1]) if parts else []
    if len(parts) > 1:
        p2_lines = [ln.strip() for ln in parts[1].splitlines() if ln.strip()]
        solved_x_val = _try_parse_float_part(p2_lines[-1]) if p2_lines else None
        ns["submitted_solved_x"] = float(solved_x_val) if solved_x_val is not None else float("nan")
    else:
        ns["submitted_solved_x"] = float("nan")
    ns["submitted_part_3_ints"] = _extract_part_int_list(parts[2]) if len(parts) > 2 else []
    ns["submitted_ratio"] = re.sub(r"^\$+|\$+$", "", cleaned).replace(" ", "")
    ns["selected_sets"] = {
        re.sub(r"^\$+|\$+$", "", tok.strip()).strip()
        for tok in re.split(r"[;,]", cleaned)
        if tok.strip()
    }
    ns["submitted_share_1"] = _pf(0)
    ns["submitted_share_2"] = _pf(1)
    ns["submitted_k"] = _pf(0)
    ns["submitted_future_a"] = _pf(0)
    ns["submitted_cost_2"] = _pf(1)
    ns["submitted_y2"] = _pf(1)
    ns["submitted_cash_vat"] = _pf(1)
    ns["submitted_total_hp"] = _pf(1)
    ns["submitted_speed"] = _pf(1)
    ns["submitted_price"] = _pf(1)
    ns["submitted_time"] = _pf(0)
    ns["submitted_minutes"] = _pf(2)
    ns["submitted_graph"] = parts[-1] if parts else ""
    ns["submitted_status"] = parts[-1] if parts else ""

    # Task-aware bindings for multi-part tasks where part indices vary
    if task_id == "hp_four_step_standard":
        ns["submitted_a"] = _pf(2)
    elif task_id == "hp_rounding_monthly_instalment":
        ns["submitted_a"] = _pf(1)
    elif task_id == "hp_total_paid_and_extra_interest":
        ns["submitted_a"] = _pf(1)
        ns["submitted_total_hp"] = _pf(1)
    else:
        ns["submitted_a"] = _pf(0)

    if len(part_floats) == 2 and part_floats[0] is not None and part_floats[1] is not None:
        ns["lower_bound"] = int(round(part_floats[0]))
        ns["upper_bound"] = int(round(part_floats[1]))
    else:
        ns["lower_bound"] = None
        ns["upper_bound"] = None

    if "simplified_value" not in ns:
        if "n" in params and isinstance(params["n"], (int, float)):
            ns["simplified_value"] = params["n"]
        elif params.get("variant") == "zero_over_den":
            ns["simplified_value"] = 0
        else:
            ns["simplified_value"] = None

    if "inputs" not in ns:
        in_vals = [params[k] for k in ("a", "b", "c") if k in params and isinstance(params[k], (int, float))]
        if in_vals:
            ns["inputs"] = in_vals
    if "asked_metric" not in ns and task_id:
        ns["asked_metric"] = "HCF" if "hcf" in task_id else ("LCM" if "lcm" in task_id else "")

    eval_globals: dict[str, Any] = {"__builtins__": {}, **ns}

    for trap in trap_specs:
        applies = trap.get("applies_to_tasks") or []
        if task_id and applies and task_id not in applies:
            continue
        cond = str(trap.get("trigger_condition", "")).strip()
        if not cond:
            continue
        # Skip non-Python pseudo-code clauses (e.g. "(or a * var + b)") unless valid Python
        try:
            compiled = compile(cond, "<trap_condition>", "eval")
        except SyntaxError:
            continue
        try:
            matched = bool(eval(compiled, eval_globals))  # noqa: S307
        except NameError:
            # Multi-task 'or' conditions (e.g. "clause_task_a or clause_task_b") may reference
            # parameters belonging to the sibling task in the second branch. Evaluate each
            # top-level 'or' branch independently and only raise in strict mode if NONE resolve.
            if " or " in cond:
                branches = cond.split(" or ")
                evaluated_any = False
                matched = False
                last_err: NameError | None = None
                for branch in branches:
                    try:
                        b_code = compile(branch.strip(), "<trap_branch>", "eval")
                        b_res = bool(eval(b_code, eval_globals))  # noqa: S307
                        evaluated_any = True
                        if b_res:
                            matched = True
                            break
                    except NameError as exc:
                        last_err = exc
                    except Exception:
                        continue
                if not evaluated_any and strict and last_err is not None:
                    raise last_err from None
            else:
                if strict:
                    raise
                continue
        except Exception:
            continue
        if matched:
            return str(trap["feedback"])

    return None

