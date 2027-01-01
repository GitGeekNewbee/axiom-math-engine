"""Automated 9-Gate Math Academy Quality Verifier for Axiom Node Generators.

Usage:
    .\\.venv\\Scripts\\python.exe verify_node.py gr8_nor_008
    .\\.venv\\Scripts\\python.exe verify_node.py gr9_num_001 gr9_num_002
    .\\.venv\\Scripts\\python.exe verify_node.py --wave1
"""

from __future__ import annotations

import ast
import json
import math
import re
import sys
from collections import Counter, defaultdict
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import sympy
from app.adaptive.perseverance_fsm import get_mastery_policy_for_node
from app.api.practice import _notebook_extras, match_student_misconception
from app.generators.base import GeneratedProblemBundle, InteractiveWorkedExample
from app.generators.grading import (
    GradingMode,
    _parse_linear_equation_exact,
    _parse_sketch_anchor_scalar,
    grade_faded_step,
    grade_geometry_statement_reason,
    grade_sketch_anchors,
    grade_submission,
    is_geometry_angle_math_task,
    is_sa_coordinate_pair_str,
    is_straight_line_equation_str,
    parse_statement_reason_rows,
    validate_raw_symbolic_guards,
)
from app.generators.registry import generate_problem_for_node
from app.generators.spec_engine import (
    evaluate_trap_diagnostics,
    has_node_spec,
    has_unresolved_placeholders,
    load_curriculum_graph,
    load_node_spec,
    to_display_latex,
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

_EQ_SQUARE_RE = re.compile(r"=\s*(?:\\square|□)")
_GENERIC_STEP_LABEL_RE = re.compile(r"^\s*Step\s+\d+\s*$", re.IGNORECASE)
_PROMPT_NUMERIC_LITERAL_RE = re.compile(r"\d+(?:\\[, ]\d{3})*(?:(?:\{,\}|[.,])\d+)?")
_LATEX_COMMAND_RE = re.compile(r"\\[a-zA-Z]+")
_MATH_FUNCTION_WORDS_RE = re.compile(
    r"\b(?:sqrt|cbrt|sin|cos|tan|log|ln|abs|exp|pi)\b", re.IGNORECASE
)
_SHORT_PROSE_WORDS: frozenset[str] = frozenset(
    {
        "yes",
        "no",
        "non",
        "not",
        "all",
        "and",
        "the",
        "set",
        "sets",
        "odd",
        "even",
        "nil",
        "none",
        "true",
        "false",
    }
)

# Order matters: match N_0 before N and Q' before Q.
_SET_TOKEN_EXTRACT_RE = re.compile(
    r"(?P<latex_n0>\\mathbb\s*\{\s*N\s*\}\s*_\s*(?:\{\s*0\s*\}|0))"
    r"|(?P<latex_n>\\mathbb\s*\{\s*N\s*\})"
    r"|(?P<latex_z>\\mathbb\s*\{\s*Z\s*\})"
    r"|(?P<latex_qp>\\mathbb\s*\{\s*Q\s*\}\s*(?:'|\\prime|\^\{\s*\\prime\s*\}))"
    r"|(?P<latex_q>\\mathbb\s*\{\s*Q\s*\})"
    r"|(?P<latex_r>\\mathbb\s*\{\s*R\s*\})"
    r"|(?P<plain_n0>(?<![A-Za-z\\])N\s*(?:_\s*(?:\{\s*0\s*\}|0)|0)(?![A-Za-z0-9]))"
    r"|(?P<plain_qp>(?<![A-Za-z\\])Q\s*'(?![A-Za-z0-9]))"
    r"|(?P<plain_single>(?<![A-Za-z\\])[NZQR](?![A-Za-z0-9']))"
)

_SET_GROUP_TO_TOKEN: dict[str, str] = {
    "latex_n0": "N0",
    "plain_n0": "N0",
    "latex_n": "N",
    "latex_z": "Z",
    "latex_qp": "Q'",
    "plain_qp": "Q'",
    "latex_q": "Q",
    "latex_r": "R",
}


@dataclass(frozen=True)
class AuditFinding:
    """Single deterministic verification finding recorded during node auditing."""

    node_id: str
    tier: str
    guard: str
    detail: str
    seed: int | None = None
    metric: str = ""


@dataclass
class NodeAuditResult:
    """Consolidated verification result for one compiled curriculum node."""

    node_id: str
    seeds_per_kp: int
    total_checked: int = 0
    findings: list[AuditFinding] = field(default_factory=list)
    tier_skeleton_stats: dict[int, dict[str, Any]] = field(default_factory=dict)

    @property
    def passed(self) -> bool:
        return len(self.findings) == 0


def _normalise_mcq_option_text(raw: str) -> str:
    """Normalise an MCQ option label for diversity comparison."""
    return re.sub(r"\s+", " ", (raw or "").strip()).lower()


def _is_mcq_bundle(bundle: GeneratedProblemBundle) -> bool:
    """Return True when a bundle uses single-select MCQ (or equivalent MCQ modality)."""
    ui_type = (bundle.ui_input_type or "").strip().lower()
    g_mode = (bundle.grading_mode or "").strip().lower()
    return (
        ui_type in {"single_select_mcq", "mcq", "multiple_choice"}
        or "mcq" in ui_type
        or g_mode in {"single_select_mcq", "mcq", "multiple_choice"}
    )


def _correct_mcq_option_text(bundle: GeneratedProblemBundle) -> str:
    """Extract the raw label text of the correct option for an MCQ bundle."""
    if bundle.mc_options and bundle.correct_option_id is not None:
        for opt in bundle.mc_options:
            if opt.option_id == bundle.correct_option_id:
                return opt.label_sa_latex
    return "; ".join(bundle.canonical_expr_strings)


def check_mcq_answer_diversity(
    node_id: str,
    tier: int,
    bundles: Sequence[GeneratedProblemBundle],
    *,
    min_samples: int = 10,
) -> AuditFinding | None:
    """Guard 1: Flag a tier when >= min_samples MCQ seeds all share one correct option text."""
    mcq_texts: list[tuple[str, str]] = []
    for bundle in bundles:
        if not _is_mcq_bundle(bundle):
            continue
        raw_text = _correct_mcq_option_text(bundle)
        norm_text = _normalise_mcq_option_text(raw_text)
        mcq_texts.append((norm_text, raw_text))

    if len(mcq_texts) < min_samples:
        return None

    unique_normalised = {norm for norm, _ in mcq_texts}
    if len(unique_normalised) == 1:
        repeated_raw = mcq_texts[0][1]
        count = len(mcq_texts)
        return AuditFinding(
            node_id=node_id,
            tier=f"KP{tier}",
            guard="mcq_answer_diversity",
            detail=(
                f"100% of {count}/{count} MCQ seeds resolve to the same correct option text: "
                f"{repeated_raw!r}"
            ),
            metric=f"{count}/{count} identical ({repeated_raw!r})",
        )
    return None


def _contains_non_numeric_prose(canonical: str) -> bool:
    """Detect non-numeric English prose words without false-positiving on algebraic expressions."""
    cleaned = canonical.strip().replace("$", "")
    cleaned = _LATEX_COMMAND_RE.sub(" ", cleaned)
    cleaned = _MATH_FUNCTION_WORDS_RE.sub(" ", cleaned)
    # Multi-word prose (two alphabetic tokens separated by space where at least one is >= 2 chars)
    if re.search(r"[A-Za-z]{2,}\s+[A-Za-z]+|[A-Za-z]+\s+[A-Za-z]{2,}", cleaned):
        return True
    words = re.findall(r"[A-Za-z]+", cleaned)
    for word in words:
        if len(word) >= 4:
            return True
        if word.lower() in _SHORT_PROSE_WORDS:
            return True
    return False


def _has_valid_faded_step_choices(
    we: InteractiveWorkedExample,
    canonical: str,
) -> bool:
    """Return True when ``faded_step_choices`` has >= 2 distinct non-empty options containing ``canonical``."""
    choices = getattr(we, "faded_step_choices", None)
    if not isinstance(choices, list) or not choices:
        return False
    cleaned = [c.strip() for c in choices if isinstance(c, str) and c.strip()]
    if len(cleaned) != len(choices):
        return False
    if len(set(cleaned)) < 2:
        return False
    return canonical in choices


_MCQ_LETTER_ID_RE = re.compile(r"^[A-F]$")


def _has_valid_faded_step_options(
    we: InteractiveWorkedExample,
    canonical: str,
) -> bool:
    """Return True when ``faded_step_options`` has >= 2 distinct A-F options matching ``canonical``."""
    options = getattr(we, "faded_step_options", None)
    if not isinstance(options, list) or len(options) < 2 or len(options) > 6:
        return False
    expected_ids = [chr(65 + i) for i in range(len(options))]
    seen_labels: set[str] = set()
    canon_norm = re.sub(r"\s+", " ", canonical.strip().replace("$", "")).lower()
    matched = False
    for idx, opt in enumerate(options):
        oid = str(getattr(opt, "option_id", None) or (opt.get("option_id") if isinstance(opt, Mapping) else "")).strip()
        lbl = str(getattr(opt, "label_sa_latex", None) or (opt.get("label_sa_latex") if isinstance(opt, Mapping) else "")).strip()
        if not oid or not lbl or oid != expected_ids[idx]:
            return False
        if lbl in seen_labels:
            return False
        seen_labels.add(lbl)
        lbl_norm = re.sub(r"\s+", " ", lbl.replace("$", "")).lower()
        if oid.upper() == canonical.strip().upper() or lbl_norm == canon_norm:
            matched = True
    return matched


def check_faded_step_input_guard(
    we: InteractiveWorkedExample | None,
    *,
    node_id: str = "",
    tier: int = 0,
    seed: int | None = None,
    label: str = "worked_example",
) -> list[AuditFinding]:
    """Guard 2: Validate faded-step input contracts across numeric, coordinate, equation, and MCQ steps."""
    if we is None:
        return []
    faded_prompt = (we.faded_step_prompt_latex or "").strip()
    canonical = (we.faded_step_canonical_answer or "").strip()
    if not faded_prompt or not canonical:
        return []

    findings: list[AuditFinding] = []
    tier_label = f"KP{tier}" if tier else "KP?"
    is_coord = is_sa_coordinate_pair_str(canonical)
    is_line_eq = is_straight_line_equation_str(canonical)
    semi_parts = [p.strip() for p in canonical.split(";") if p.strip()]
    is_semi_list = (";" in canonical and len(semi_parts) >= 2) and not is_coord
    is_set_answer = _is_set_classification_answer(canonical)
    is_prose = _contains_non_numeric_prose(canonical) and not is_coord and not is_line_eq
    options = getattr(we, "faded_step_options", None)
    choices = getattr(we, "faded_step_choices", None)
    explicit_input_type = (getattr(we, "faded_step_input_type", None) or "").strip().lower() or None

    # Validate explicit faded_step_options if present
    if options is not None and not _has_valid_faded_step_options(we, canonical):
        findings.append(
            AuditFinding(
                node_id=node_id,
                tier=tier_label,
                guard="faded_step_input_guard",
                seed=seed,
                detail=(
                    f"{label}: invalid faded_step_options (requires 2..6 distinct A..F options "
                    f"matching canonical {canonical!r})"
                ),
                metric=f"{faded_prompt} -> {canonical!r}",
            )
        )
        return findings

    if _EQ_SQUARE_RE.search(faded_prompt):
        # Allow genuine SA coordinate pairs like $(x ; y) = \square$ or $A = \square$
        if is_coord:
            return findings
        # Reject full straight-line equations paired with '= \square' (would render 'y = y = 2x + 1')
        if is_line_eq:
            findings.append(
                AuditFinding(
                    node_id=node_id,
                    tier=tier_label,
                    guard="faded_step_input_guard",
                    seed=seed,
                    detail=(
                        f"{label}: full equation answer {canonical!r} must use a colon prompt "
                        f"(e.g. '$\\text{{Equation}}:\\ \\square$'), not equation box {faded_prompt!r}"
                    ),
                    metric=f"{faded_prompt} -> {canonical!r}",
                )
            )
            return findings
        if is_semi_list:
            findings.append(
                AuditFinding(
                    node_id=node_id,
                    tier=tier_label,
                    guard="faded_step_input_guard",
                    seed=seed,
                    detail=(
                        f"{label}: semicolon-delimited multi-token answer {canonical!r} "
                        f"paired with equation box {faded_prompt!r}"
                    ),
                    metric=f"{faded_prompt} -> {canonical!r}",
                )
            )
        elif is_prose or options is not None:
            findings.append(
                AuditFinding(
                    node_id=node_id,
                    tier=tier_label,
                    guard="faded_step_input_guard",
                    seed=seed,
                    detail=(
                        f"{label}: non-numeric prose/MCQ answer {canonical!r} "
                        f"paired with equation box {faded_prompt!r}"
                    ),
                    metric=f"{faded_prompt} -> {canonical!r}",
                )
            )
        return findings

    # Non-equation / colon prompts (e.g. ':\ \square$'):
    # Allow genuine coordinate pair (x ; y), straight-line equation (y = mx + c / y = c / x = k),
    # and quadratic two-root syntax ('x = a or x = b').
    if is_coord or is_line_eq or _parse_faded_quadratic_or_roots(canonical) is not None:
        return findings

    has_valid_mcq = _has_valid_faded_step_options(we, canonical) or _has_valid_faded_step_choices(
        we, canonical
    )
    needs_choices = is_semi_list or is_set_answer or is_prose or explicit_input_type == "mcq"
    if needs_choices and not has_valid_mcq:
        kind = (
            "MCQ"
            if explicit_input_type == "mcq"
            else ("set-list/multi-token" if (is_semi_list or is_set_answer) else "non-numeric prose")
        )
        findings.append(
            AuditFinding(
                node_id=node_id,
                tier=tier_label,
                guard="faded_step_input_guard",
                seed=seed,
                detail=(
                    f"{label}: {kind} answer {canonical!r} on {faded_prompt!r} requires "
                    f"faded_step_options (A..F) or faded_step_choices (>= 2 distinct options "
                    f"containing the exact canonical answer); got choices={choices!r}"
                ),
                metric=f"{faded_prompt} -> {canonical!r} (choices={choices!r})",
            )
        )
    elif choices is not None and not _has_valid_faded_step_choices(we, canonical):
        findings.append(
            AuditFinding(
                node_id=node_id,
                tier=tier_label,
                guard="faded_step_input_guard",
                seed=seed,
                detail=(
                    f"{label}: invalid faded_step_choices {choices!r} for canonical answer {canonical!r}"
                ),
                metric=f"{faded_prompt} -> {canonical!r} (choices={choices!r})",
            )
        )
    return findings


def check_generic_step_labels(
    bundle: GeneratedProblemBundle,
    *,
    twin_example: InteractiveWorkedExample | None = None,
    node_id: str | None = None,
    tier: int | None = None,
    seed: int | None = None,
) -> list[AuditFinding]:
    """Guard 3: Ban generic 'Step N' labels across modelled, notebook, and solution steps."""
    resolved_node = node_id if node_id is not None else bundle.node_id
    resolved_tier = f"KP{tier if tier is not None else bundle.cognitive_level}"
    findings: list[AuditFinding] = []

    examples: list[tuple[str, InteractiveWorkedExample | None]] = [
        ("worked_example", bundle.worked_example),
        ("twin_example", twin_example),
    ]
    for ex_label, ex in examples:
        if ex is None:
            continue
        for idx, step in enumerate(ex.modelled_steps):
            label_text = step.explanation_short or ""
            if _GENERIC_STEP_LABEL_RE.match(label_text):
                findings.append(
                    AuditFinding(
                        node_id=resolved_node,
                        tier=resolved_tier,
                        guard="generic_step_label",
                        seed=seed,
                        detail=(
                            f"{ex_label}.modelled_steps[{idx}] has generic label "
                            f"{label_text!r} (seed={seed})"
                        ),
                        metric=f"{ex_label}.modelled_steps[{idx}]={label_text!r}",
                    )
                )
        for idx, nb_step in enumerate(ex.notebook_steps or []):
            label_text = nb_step.explanation_short or ""
            if label_text and _GENERIC_STEP_LABEL_RE.match(label_text):
                findings.append(
                    AuditFinding(
                        node_id=resolved_node,
                        tier=resolved_tier,
                        guard="generic_step_label",
                        seed=seed,
                        detail=(
                            f"{ex_label}.notebook_steps[{idx}] has generic label "
                            f"{label_text!r} (seed={seed})"
                        ),
                        metric=f"{ex_label}.notebook_steps[{idx}]={label_text!r}",
                    )
                )

    for idx, sol_step in enumerate(bundle.solution_steps_sa_latex or []):
        if _GENERIC_STEP_LABEL_RE.match(sol_step or ""):
            findings.append(
                AuditFinding(
                    node_id=resolved_node,
                    tier=resolved_tier,
                    guard="generic_step_label",
                    seed=seed,
                    detail=(
                        f"solution_steps_sa_latex[{idx}] has generic label "
                        f"{sol_step!r} (seed={seed})"
                    ),
                    metric=f"solution_steps_sa_latex[{idx}]={sol_step!r}",
                )
            )
    return findings


def normalise_set_notation_tokens(text: str) -> list[str]:
    """Extract and normalise LaTeX and plain-text number-set tokens in order."""
    tokens: list[str] = []
    for match in _SET_TOKEN_EXTRACT_RE.finditer(text or ""):
        group = match.lastgroup
        if group == "plain_single":
            tokens.append(match.group(0).strip())
        elif group is not None:
            tokens.append(_SET_GROUP_TO_TOKEN[group])
    return tokens


def _parse_canonical_set_tokens(canonical: str) -> tuple[str, ...] | None:
    """Return normalised set tokens if canonical consists solely of number-set tokens."""
    raw = (canonical or "").strip()
    if not raw:
        return None
    tokens = normalise_set_notation_tokens(raw)
    if not tokens:
        return None
    remainder = _SET_TOKEN_EXTRACT_RE.sub("", raw)
    remainder = re.sub(r"\\(?:left|right)\b|\\\{|\\\}|[$,;{}\s&]", "", remainder)
    remainder = re.sub(r"\band\b", "", remainder, flags=re.IGNORECASE).strip()
    if remainder:
        return None
    return tuple(tokens)


def check_rule10_set_notation_spoiler(
    we: InteractiveWorkedExample | None,
    *,
    label: str = "worked_example",
) -> str | None:
    """Guard 4: Detect set-notation canonical answers leaked by modelled_steps[-1]."""
    if we is None or not we.modelled_steps:
        return None
    canonical = (we.faded_step_canonical_answer or "").strip()
    canon_tokens = _parse_canonical_set_tokens(canonical)
    if not canon_tokens:
        return None

    last_step = (we.modelled_steps[-1].step_latex or "").strip()
    if not last_step or r"\subset" in last_step:
        return None

    canon_set = frozenset(canon_tokens)
    step_tokens = normalise_set_notation_tokens(last_step)
    leaked = False
    if step_tokens and (tuple(step_tokens) == canon_tokens or frozenset(step_tokens) == canon_set):
        leaked = True
    else:
        for math_seg in re.findall(r"\$([^$]+)\$", last_step):
            seg_tokens = normalise_set_notation_tokens(math_seg)
            if seg_tokens and (
                tuple(seg_tokens) == canon_tokens or frozenset(seg_tokens) == canon_set
            ):
                leaked = True
                break
        if not leaked and len(canon_tokens) >= 2 and len(step_tokens) >= len(canon_tokens):
            width = len(canon_tokens)
            for start in range(len(step_tokens) - width + 1):
                if tuple(step_tokens[start : start + width]) == canon_tokens:
                    leaked = True
                    break

    if leaked:
        norm_joined = "".join(canon_tokens)
        return (
            f"[rule10_set_notation_spoiler] {label}: Last modelled_step {last_step!r} "
            f"leaks set-notation faded_step_canonical_answer {canonical!r} "
            f"(normalised tokens: {norm_joined})"
        )
    return None


def _extract_prompt_parts(item: Any) -> tuple[str, str | None]:
    """Extract (prompt_text, prompt_latex) from a string, mapping, or bundle object."""
    if isinstance(item, str):
        return item, None
    if isinstance(item, Mapping):
        p_text = item.get("prompt_text")
        p_latex = item.get("prompt_latex")
        if p_text is not None or p_latex is not None:
            return str(p_text or ""), str(p_latex) if p_latex else None
        return str(item.get("prompt_sa_latex") or ""), None
    p_text = getattr(item, "prompt_text", None)
    p_latex = getattr(item, "prompt_latex", None)
    if p_text is not None or p_latex is not None:
        return str(p_text or ""), str(p_latex) if p_latex else None
    return str(getattr(item, "prompt_sa_latex", "") or ""), None


def normalise_prompt_skeleton(prompt: str, prompt_latex: str | None = None) -> str:
    """Replace numeric literals with '<NUM>' while preserving structural mathematical tokens.

    Combines ``prompt`` (``prompt_text`` / ``prompt_sa_latex``) and ``prompt_latex`` when
    supplied separately so shared instruction stems (e.g. ``'Simplify completely:'``) are
    distinguished by their algebraic structure (operators, fractions, brackets, exponents,
    roots, variables, and sign patterns).
    """
    base = (prompt or "").strip()
    extra = (prompt_latex or "").strip()
    if extra and extra not in base:
        combined = f"{base} {extra}".strip() if base else extra
    else:
        combined = base
    skeleton = _PROMPT_NUMERIC_LITERAL_RE.sub("<NUM>", combined)
    return re.sub(r"\s+", " ", skeleton).strip()


def check_prompt_skeleton_diversity(
    node_id: str,
    tier: int,
    prompts: Sequence[Any],
    *,
    min_seeds: int = 20,
    max_top_share: float = 0.85,
) -> tuple[AuditFinding | None, dict[str, Any]]:
    """Guard 5: Flag tiers with < 2 unique skeletons or top skeleton share > 85% (seeds >= 20)."""
    total = len(prompts)
    if total == 0:
        return None, {"total": 0, "unique_count": 0, "top_share": 0.0, "top_skeleton": ""}

    skeletons = [normalise_prompt_skeleton(*_extract_prompt_parts(p)) for p in prompts]
    counts = Counter(skeletons)
    unique_count = len(counts)
    top_skeleton, top_count = counts.most_common(1)[0]
    top_share = top_count / total
    stats = {
        "total": total,
        "unique_count": unique_count,
        "top_count": top_count,
        "top_share": top_share,
        "top_skeleton": top_skeleton,
    }
    if total < min_seeds:
        return None, stats

    if unique_count < 2 or top_share > max_top_share:
        pct = top_share * 100.0
        finding = AuditFinding(
            node_id=node_id,
            tier=f"KP{tier}",
            guard="prompt_skeleton_diversity",
            detail=(
                f"Low prompt-skeleton diversity: unique={unique_count}, "
                f"top_share={pct:.1f}% ({top_count}/{total}); top skeleton: {top_skeleton!r}"
            ),
            metric=f"unique={unique_count}, top_share={pct:.1f}% ({top_count}/{total})",
        )
        return finding, stats
    return None, stats

_BARE_TARGET_VAR_RE = re.compile(r"^(?:SI|CI|[a-zA-Z](?:_\{?[a-zA-Z0-9]+\}?)?)$")
_MIXED_FRAC_RE = re.compile(r"(\d+)\s*\\d?frac\{([^{}]+)\}\{([^{}]+)\}")
_SQRT_RE = re.compile(r"\\sqrt\{([^{}]+(?:\{[^{}]*\}[^{}]*)*)\}")
_CBRT_RE = re.compile(r"\\sqrt\[3\]\{([^{}]+(?:\{[^{}]*\}[^{}]*)*)\}")
_RAND_AMOUNT_RE = re.compile(
    r"\\text\{R\}\s*(-?\d+(?:(?:\\ |\\,| )\d{3})*(?:(?:[.,]|\{,\})\d+)?)"
)


def _clean_faded_latex_to_ascii(tex: str) -> str:
    """Convert LaTeX math (with SA commas, units, mixed numbers, roots, fractions) to ASCII."""
    s = tex.strip()
    s = re.sub(r"^\$+|\$+$", "", s).strip()
    s = re.sub(r"(?<=\d)(?:\\ |\\,)(?=\d)", "", s)
    s = s.replace("{,}", ".")
    s = s.rstrip(".,;:")
    s = re.sub(r"\\text\{R\}\s*", "", s)
    s = re.sub(r"\\text\{USD\}(?:\\,|\\ )?\s*", "", s)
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
    s = re.sub(r"(?<=\d)\s*\\pi\b", "*pi", s)
    s = s.replace(r"\pi", "pi")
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
    if re.search(r"[a-zA-Z]{4,}", re.sub(r"\b(?:sqrt|cbrt|pi)\b", "", ascii_s)):
        return None
    if "cbrt(" not in ascii_s and not re.search(r"\bpi\b", ascii_s):
        try:
            parsed = parse_sa_input(ascii_s, expected_arity=1, allow_decimal_point=True)
            if parsed.parsed_items:
                return parsed.parsed_items[0]
        except Exception:
            pass
    try:
        local_ns = {"cbrt": lambda v: sympy.real_root(v, 3), "sqrt": sympy.sqrt, "pi": sympy.pi}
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


_FADED_OR_SPLIT_RE = re.compile(r"(?:\\text\{\s*or\s*\}|\bor\b)", flags=re.IGNORECASE)
_FADED_THEREFORE_RE = re.compile(r"^\s*(?:\\therefore|∴|therefore\b)\s*", flags=re.IGNORECASE)


def _parse_faded_quadratic_or_roots(raw: str) -> list[sympy.Expr] | None:
    """Parse a two-root quadratic faded answer like 'x = -5/2 or x = 4' into ``[r1, r2]``."""
    s = raw.strip().strip("$").strip()
    s = _FADED_THEREFORE_RE.sub("", s).strip()
    s = s.replace(r"\qquad", " ").replace(r"\quad", " ")
    clauses = [c.strip() for c in _FADED_OR_SPLIT_RE.split(s) if c.strip()]
    if len(clauses) != 2:
        return None
    x_sym = sympy.Symbol("x")
    roots: list[sympy.Expr] = []
    for cl in clauses:
        if "=" not in cl:
            return None
        l_s, r_s = cl.split("=", 1)
        e_l = _parse_faded_sympy_expr(l_s)
        e_r = _parse_faded_sympy_expr(r_s)
        if e_l is None or e_r is None:
            return None
        if e_l == x_sym and not e_r.free_symbols:
            roots.append(e_r)
        elif e_r == x_sym and not e_l.free_symbols:
            roots.append(e_l)
        else:
            return None
    return roots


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
    elif not (
        faded_prompt.endswith(r"= \square$")
        or faded_prompt.endswith(r"= \square^\circ$")
        or faded_prompt.endswith(r":\ \square$")
    ):
        errors.append(
            f"{label}: faded_step_prompt_latex must end with '= \\square$', '= \\square^\\circ$', or ':\\ \\square$': {faded_prompt!r}"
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

    # 2b. Genuine coordinate pair, straight-line equation, or structured MCQ faded steps
    faded_input_type = getattr(we, "faded_step_input_type", None)
    faded_options = getattr(we, "faded_step_options", None)
    is_coord_faded = faded_input_type == "coordinate" or is_sa_coordinate_pair_str(canonical)
    is_eq_faded = faded_input_type == "equation" or is_straight_line_equation_str(canonical)
    is_mcq_faded = faded_input_type == "mcq" or bool(faded_options)

    if is_coord_faded or is_eq_faded or is_mcq_faded:
        faded_outcome = grade_faded_step(
            sa_norm_canonical,
            canonical,
            faded_step_input_type=faded_input_type,
            faded_step_choices=getattr(we, "faded_step_choices", None),
            faded_step_options=faded_options,
        )
        if not faded_outcome.is_correct:
            errors.append(
                f"{label}: faded_step_canonical_answer {canonical!r} failed backend grade_faded_step: "
                f"{faded_outcome.detail_message}"
            )
        last_step_raw = we.modelled_steps[-1].step_latex.strip()
        if _normalize_faded_math(last_step_raw) == _normalize_faded_math(canonical):
            errors.append(
                f"{label}: Last modelled_step {last_step_raw!r} spoils faded_step_canonical_answer {canonical!r}"
            )
        return errors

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

    # 4. Anti-spoiler check on last modelled step (including Rule 10 set-notation normalisation)
    all_step_texts = [st.step_latex.strip() for st in we.modelled_steps]
    last_step = all_step_texts[-1]
    set_spoiler_err = check_rule10_set_notation_spoiler(we, label=label)
    if set_spoiler_err:
        errors.append(set_spoiler_err)
    else:
        last_step_rhs_raw = (
            last_step.strip("$").split(r"\Rightarrow")[-1].split("=")[-1].strip()
        )
        last_step_ascii = _latex_expr_to_lexer_ascii(last_step_rhs_raw)
        if _normalize_faded_math(last_step_ascii) == _normalize_faded_math(canonical):
            errors.append(
                f"{label}: Last modelled_step {last_step!r} spoils faded_step_canonical_answer {canonical!r}"
            )

    # 5. Mathematical consistency of faded_step_prompt_latex LHS (when LHS is a standalone math expr)
    faded_lhs = re.sub(
        r"(?:=|:\\)\s*\\square(?:\^\{\\circ\}|\^\\circ)?\$?$",
        "",
        faded_prompt.strip("$"),
    ).strip()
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
    quad_or_roots = _parse_faded_quadratic_or_roots(canonical)
    if quad_or_roots is not None and _is_standalone_equation_step(last_step):
        x_sym = sympy.Symbol("x")
        eq_inner = last_step.strip("$").split(r"\Rightarrow")[-1].strip()
        eq_inner = _FADED_THEREFORE_RE.sub("", eq_inner).strip()
        eq_inner = eq_inner.replace(r"\qquad", " ").replace(r"\quad", " ")
        step_clauses = [c.strip() for c in _FADED_OR_SPLIT_RE.split(eq_inner) if c.strip()]
        r1, r2 = quad_or_roots
        if len(step_clauses) == 2 and all("=" in c for c in step_clauses):
            if _parse_faded_quadratic_or_roots(eq_inner) is not None:
                errors.append(
                    f"{label}: Last modelled_step {last_step!r} spoils quadratic faded_step_canonical_answer {canonical!r}"
                )
                return errors
            parsed_pair: list[tuple[sympy.Expr, sympy.Expr]] = []
            for cl in step_clauses:
                ls, rs = cl.split("=", 1)
                el = _parse_faded_sympy_expr(ls)
                er = _parse_faded_sympy_expr(rs)
                if el is not None and er is not None:
                    parsed_pair.append((el, er))
            if len(parsed_pair) == 2:
                (l1, rhs1), (l2, rhs2) = parsed_pair
                direct_ok = _faded_exprs_equivalent(
                    l1.subs(x_sym, r1), rhs1.subs(x_sym, r1)
                ) and _faded_exprs_equivalent(l2.subs(x_sym, r2), rhs2.subs(x_sym, r2))
                swapped_ok = _faded_exprs_equivalent(
                    l1.subs(x_sym, r2), rhs1.subs(x_sym, r2)
                ) and _faded_exprs_equivalent(l2.subs(x_sym, r1), rhs2.subs(x_sym, r1))
                if not (direct_ok or swapped_ok):
                    errors.append(
                        f"{label}: Quadratic roots {canonical!r} do not satisfy final modelled step {last_step!r}"
                    )
                return errors
        elif "=" in eq_inner:
            ls, rs = eq_inner.split("=", 1)
            el = _parse_faded_sympy_expr(ls)
            er = _parse_faded_sympy_expr(rs)
            if el is not None and er is not None:
                ok1 = _faded_exprs_equivalent(el.subs(x_sym, r1), er.subs(x_sym, r1))
                ok2 = _faded_exprs_equivalent(el.subs(x_sym, r2), er.subs(x_sym, r2))
                if not (ok1 and ok2):
                    errors.append(
                        f"{label}: Quadratic roots {canonical!r} do not both satisfy {last_step!r}"
                    )
                return errors
        errors.append(
            f"{label}: Could not verify quadratic faded step {canonical!r} against {last_step!r}"
        )
        return errors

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


_REPO_ROOT = Path(__file__).resolve().parent
_DECIMAL_GRADING_MODES: frozenset[str] = frozenset({"currency_rounded", "numeric_rounded"})
_SPEC_PLACEHOLDER_RE = re.compile(r"\[\[[^\]]+\]\]")
_INLINE_MATH_SPAN_RE = re.compile(r"\$[^$]+\$")
_FIXED_EXAMPLE_ANSWERS: frozenset[str] = frozenset(
    {
        "0",
        "1",
        "non-real",
        "undefined",
        "no solution",
        "constant difference",
        "constant ratio",
        "neither",
        "surplus",
        "deficit",
        "straight line",
        "hyperbola",
    }
)


def check_no_raw_python_round_in_source(source: str, *, module_label: str = "<source>") -> list[int]:
    """Return sorted 1-based line numbers containing raw Python builtin round() calls."""
    tree = ast.parse(source, filename=module_label)
    return sorted(
        {
            node.lineno
            for node in ast.walk(tree)
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "round"
        }
    )


def check_round_half_up_guard(node_id: str) -> list[AuditFinding]:
    """Guard 6: Flag raw Python round() calls in financial/decimal generator modules."""
    if not has_node_spec(node_id):
        return []
    spec = load_node_spec(node_id)
    task_modes = {
        str(task.get("grading_mode", "")).strip()
        for tier in spec.get("difficulty_ladder", {}).values()
        for task in tier.get("tasks", [])
    }
    if not (task_modes & _DECIMAL_GRADING_MODES) and "_fin_" not in node_id:
        return []

    gen_mod = spec.get("generator_module")
    if not isinstance(gen_mod, str) or not gen_mod.strip():
        return []

    module_path = _REPO_ROOT / Path(*gen_mod.strip().split(".")).with_suffix(".py")
    if not module_path.exists():
        return []

    rel_label = str(module_path.relative_to(_REPO_ROOT)).replace("\\", "/")
    try:
        bad_lines = check_no_raw_python_round_in_source(
            module_path.read_text(encoding="utf-8"),
            module_label=rel_label,
        )
    except SyntaxError as exc:
        return [
            AuditFinding(
                node_id=node_id,
                tier="Node",
                guard="round_half_up_guard",
                detail=f"{rel_label}: SyntaxError while scanning for raw round(): {exc}",
                metric=rel_label,
            )
        ]

    return [
        AuditFinding(
            node_id=node_id,
            tier="Node",
            guard="round_half_up_guard",
            detail=(
                f"{rel_label} line {lineno}: Raw Python round() is forbidden in financial/decimal "
                "generators (banker's rounding); use round_half_up / round_half_up_2 from "
                "app/generators/spec_engine.py or Decimal(..., ROUND_HALF_UP)."
            ),
            metric=f"{rel_label}:{lineno}",
        )
        for lineno in bad_lines
    ]


def _normalise_prompt_compare(raw: str) -> str:
    return re.sub(r"\s+", " ", to_display_latex((raw or "").strip())).lower()


def _normalise_canonical_answer_compare(raw: str) -> str:
    return re.sub(r"\s+", "", (raw or "").strip().replace("{,}", ",")).lower()


def _prompt_prose_skeleton(prompt_text: str) -> str:
    collapsed = _INLINE_MATH_SPAN_RE.sub("<MATH>", (prompt_text or "").strip())
    return re.sub(r"\s+", " ", collapsed).lower()


def _compile_spec_prompt_regexes(spec: Mapping[str, Any] | None) -> list[tuple[str, re.Pattern[str]]]:
    if not spec:
        return []
    compiled: list[tuple[str, re.Pattern[str]]] = []
    for tier in spec.get("difficulty_ladder", {}).values():
        for task in tier.get("tasks", []):
            tid = str(task.get("task_id", "")).strip()
            tpl = str(task.get("prompt_template", "")).strip()
            if not tid or not tpl:
                continue
            rendered = to_display_latex(tpl)
            parts = _SPEC_PLACEHOLDER_RE.split(rendered)
            pattern = "^" + ".*?".join(re.escape(part) for part in parts) + "$"
            compiled.append((tid, re.compile(pattern, re.DOTALL)))
    return compiled


def _infer_example_task_ids(
    example_prompt: str,
    template_regexes: Sequence[tuple[str, re.Pattern[str]]],
    skeleton_to_tasks: Mapping[str, set[str]],
) -> set[str]:
    cleaned = to_display_latex((example_prompt or "").strip())
    regex_matches = {tid for tid, rx in template_regexes if rx.match(cleaned)}
    if regex_matches:
        return regex_matches
    return set(skeleton_to_tasks.get(_prompt_prose_skeleton(cleaned), ()))


def _extract_optional_example_meta(ex_obj: Any) -> tuple[str | None, str | None]:
    if isinstance(ex_obj, Mapping):
        ex_tid = ex_obj.get("task_id")
        ex_sv = ex_obj.get("sub_variant") or ex_obj.get("variant")
    else:
        ex_tid = getattr(ex_obj, "task_id", None)
        ex_sv = getattr(ex_obj, "sub_variant", None) or getattr(ex_obj, "variant", None)
    return (
        str(ex_tid).strip() if ex_tid is not None and str(ex_tid).strip() else None,
        str(ex_sv).strip() if ex_sv is not None and str(ex_sv).strip() else None,
    )


def check_worked_example_alignment_and_answer_collision(
    node_id: str,
    spec: Mapping[str, Any] | None,
    sampled_items: Sequence[
        tuple[int, int, GeneratedProblemBundle, InteractiveWorkedExample | None]
    ],
) -> list[AuditFinding]:
    """Guard 7: Catch worked/twin example concept mismatches and prompt/answer spoilers."""
    template_regexes = _compile_spec_prompt_regexes(spec)
    skeleton_to_tasks: dict[str, set[str]] = defaultdict(set)
    for _kp, _seed, bundle, _twin in sampled_items:
        if bundle.task_id and bundle.prompt_sa_latex:
            skel = _prompt_prose_skeleton(to_display_latex(bundle.prompt_sa_latex))
            skeleton_to_tasks[skel].add(bundle.task_id)

    findings: list[AuditFinding] = []
    reported: set[tuple[str, str, str, str]] = set()

    for kp, seed, bundle, twin_we in sampled_items:
        tier_label = f"KP{kp}"
        active_tid = bundle.task_id
        params = bundle.seed_parameters or {}
        active_sv_raw = params.get("sub_variant") or params.get("variant")
        active_sv = (
            str(active_sv_raw).strip()
            if active_sv_raw is not None and str(active_sv_raw).strip()
            else None
        )
        active_prompt_norm = _normalise_prompt_compare(bundle.prompt_sa_latex)
        ui = bundle.ui_input_type or "math_input"
        if ui == "multi_line_steps" and bundle.canonical_expr_strings:
            active_ans_compare = _normalise_canonical_answer_compare(
                bundle.canonical_expr_strings[-1]
            )
        elif len(bundle.canonical_expr_strings) == 1:
            active_ans_compare = _normalise_canonical_answer_compare(
                bundle.canonical_expr_strings[0]
            )
        elif bundle.canonical_expr_strings:
            active_ans_compare = _normalise_canonical_answer_compare(
                "; ".join(bundle.canonical_expr_strings)
            )
        else:
            active_ans_compare = ""

        for ex_kind, ex_obj in (("worked_example", bundle.worked_example), ("twin_example", twin_we)):
            if ex_obj is None:
                continue
            ex_prompt = (ex_obj.example_prompt_sa_latex or "").strip()
            ex_ans = (ex_obj.faded_step_canonical_answer or "").strip()
            tid_key = active_tid or tier_label

            # 1. Identical prompt spoiler
            if ex_prompt and _normalise_prompt_compare(ex_prompt) == active_prompt_norm:
                dedup = (tier_label, tid_key, ex_kind, "prompt_spoiler")
                if dedup not in reported:
                    reported.add(dedup)
                    findings.append(
                        AuditFinding(
                            node_id=node_id,
                            tier=tier_label,
                            guard="worked_example_prompt_spoiler",
                            seed=seed,
                            detail=(
                                f"{ex_kind} prompt duplicates active practice prompt for "
                                f"task '{tid_key}': {ex_prompt[:100]!r}"
                            ),
                            metric=f"{tid_key}:{ex_kind}:identical_prompt",
                        )
                    )

            # 2. Identical final canonical answer spoiler
            if (
                ui not in ("single_select_mcq", "multi_select_chips")
                and active_ans_compare
                and active_ans_compare not in _FIXED_EXAMPLE_ANSWERS
                and _normalise_canonical_answer_compare(ex_ans) == active_ans_compare
            ):
                dedup = (tier_label, tid_key, ex_kind, "answer_collision")
                if dedup not in reported:
                    reported.add(dedup)
                    findings.append(
                        AuditFinding(
                            node_id=node_id,
                            tier=tier_label,
                            guard="worked_example_answer_collision",
                            seed=seed,
                            detail=(
                                f"{ex_kind} canonical answer {ex_ans!r} equals active practice "
                                f"answer {bundle.canonical_expr_strings!r} for task '{tid_key}'."
                            ),
                            metric=f"{tid_key}:{ex_kind}:{ex_ans!r}",
                        )
                    )

            if not active_tid:
                continue

            # 3. Cross-task / sub_variant concept alignment
            ex_tid, ex_sv = _extract_optional_example_meta(ex_obj)
            if ex_tid is not None and ex_tid != active_tid:
                dedup = (tier_label, active_tid, ex_kind, f"meta_tid:{ex_tid}")
                if dedup not in reported:
                    reported.add(dedup)
                    findings.append(
                        AuditFinding(
                            node_id=node_id,
                            tier=tier_label,
                            guard="worked_example_concept_mismatch",
                            seed=seed,
                            detail=(
                                f"{ex_kind} task_id '{ex_tid}' does not match active task_id "
                                f"'{active_tid}'."
                            ),
                            metric=f"{active_tid}->{ex_tid} ({ex_kind})",
                        )
                    )
                continue

            if ex_sv is not None and active_sv is not None and ex_sv != active_sv:
                dedup = (tier_label, active_tid, ex_kind, f"meta_sv:{active_sv}->{ex_sv}")
                if dedup not in reported:
                    reported.add(dedup)
                    findings.append(
                        AuditFinding(
                            node_id=node_id,
                            tier=tier_label,
                            guard="worked_example_concept_mismatch",
                            seed=seed,
                            detail=(
                                f"{ex_kind} sub_variant '{ex_sv}' does not match active "
                                f"sub_variant '{active_sv}' for task '{active_tid}'."
                            ),
                            metric=f"{active_tid}:{active_sv}->{ex_sv} ({ex_kind})",
                        )
                    )
                continue

            if ex_tid is None and ex_prompt:
                inferred = _infer_example_task_ids(ex_prompt, template_regexes, skeleton_to_tasks)
                if inferred and active_tid not in inferred:
                    inferred_str = ", ".join(sorted(inferred))
                    dedup = (tier_label, active_tid, ex_kind, f"inferred:{inferred_str}")
                    if dedup not in reported:
                        reported.add(dedup)
                        findings.append(
                            AuditFinding(
                                node_id=node_id,
                                tier=tier_label,
                                guard="worked_example_concept_mismatch",
                                seed=seed,
                                detail=(
                                    f"{ex_kind} prompt matches task(s) [{inferred_str}] instead of "
                                    f"active task '{active_tid}': {ex_prompt[:95]!r}"
                                ),
                                metric=f"{active_tid}->[{inferred_str}] ({ex_kind})",
                            )
                        )

    return findings


_GEOM_TEXT_CMD_RE = re.compile(r"\\(?:text|mathrm|operatorname|mathbf)\s*\{[^{}]*\}")
_GEOM_HAT_CMD_RE = re.compile(r"\\(?:wide)?hat\s*\{[^{}]*\}")
_GEOM_LOWER_VAR_RE = re.compile(r"(?<![A-Za-z\\])[a-z](?![A-Za-z])")
_GEOM_DIAGRAM_UNIT_RE = re.compile(r"(?<=[0-9)])\s*(?:mm|cm|km|m)\b", flags=re.IGNORECASE)


def _collect_diagram_valid_ids(spec: Mapping[str, Any]) -> set[str]:
    """Collect all valid vertex, segment, angle, Cartesian, or solid element/highlight IDs from a ``diagram_spec``."""
    valid_ids: set[str] = set()
    if spec.get("kind") == "cartesian":
        for group_key in ("lines", "points", "polygons", "vectors", "annotations"):
            for item in spec.get(group_key) or []:
                if isinstance(item, Mapping):
                    for id_key in ("id", "highlightId"):
                        val = item.get(id_key)
                        if isinstance(val, str) and val.strip():
                            valid_ids.add(val.strip())
        return valid_ids
    if spec.get("kind") == "solid":
        for group_key in ("faces", "ellipses", "edges", "markers", "labels"):
            for item in spec.get(group_key) or []:
                if isinstance(item, Mapping):
                    val = item.get("id")
                    if isinstance(val, str) and val.strip():
                        valid_ids.add(val.strip())
        return valid_ids
    points = spec.get("points")
    if isinstance(points, Mapping):
        valid_ids.update(str(k) for k in points.keys())
    vertices = spec.get("vertices")
    if isinstance(vertices, Mapping):
        valid_ids.update(str(k) for k in vertices.keys())
    elif isinstance(vertices, (list, tuple, set)):
        valid_ids.update(str(v) for v in vertices if isinstance(v, str) and v.strip())
    for seg in spec.get("segments") or []:
        if isinstance(seg, Mapping):
            seg_id = seg.get("id")
            if isinstance(seg_id, str) and seg_id.strip():
                valid_ids.add(seg_id.strip())
    for ang in spec.get("angles") or []:
        if isinstance(ang, Mapping):
            ang_id = ang.get("id")
            if isinstance(ang_id, str) and ang_id.strip():
                valid_ids.add(ang_id.strip())
    return valid_ids


def _collect_diagram_vertex_letters(spec: Mapping[str, Any]) -> set[str]:
    """Return case-folded single-letter vertex labels present in ``diagram_spec``."""
    letters: set[str] = set()
    points = spec.get("points")
    if isinstance(points, Mapping):
        for pid, pt in points.items():
            if isinstance(pt, Mapping) and pt.get("hideLabel") is True:
                continue
            label = pt.get("label") if isinstance(pt, Mapping) else None
            if isinstance(label, str) and label.strip():
                clean_lbl = label.strip()
                if len(clean_lbl) == 1 and clean_lbl.isalpha():
                    letters.add(clean_lbl.lower())
            elif isinstance(pid, str) and len(pid.strip()) == 1 and pid.strip().isalpha():
                if not isinstance(pt, Mapping) or pt.get("label", pid) != "":
                    letters.add(pid.strip().lower())
    vertices = spec.get("vertices")
    if isinstance(vertices, Mapping):
        for vid in vertices.keys():
            if isinstance(vid, str) and len(vid.strip()) == 1 and vid.strip().isalpha():
                letters.add(vid.strip().lower())
    elif isinstance(vertices, (list, tuple, set)):
        for vid in vertices:
            if isinstance(vid, str) and len(vid.strip()) == 1 and vid.strip().isalpha():
                letters.add(vid.strip().lower())
    return letters


def _extract_unknown_vars_from_latex_math(text: str) -> set[str]:
    """Extract standalone lowercase unknown variables inside ``$...$`` math spans."""
    if not text:
        return set()
    vars_found: set[str] = set()
    segments = re.findall(r"\$([^$]+)\$", text)
    for seg in segments:
        cleaned = _GEOM_TEXT_CMD_RE.sub(" ", seg)
        cleaned = _GEOM_HAT_CMD_RE.sub(" ", cleaned)
        cleaned = _LATEX_COMMAND_RE.sub(" ", cleaned)
        cleaned = _GEOM_DIAGRAM_UNIT_RE.sub(" ", cleaned)
        vars_found.update(_GEOM_LOWER_VAR_RE.findall(cleaned))
    return vars_found


def _extract_unknown_vars_from_plain_math(text: str) -> set[str]:
    """Extract standalone lowercase unknown variables from a plain math/statement expression."""
    if not text:
        return set()
    cleaned = text.strip().replace("$", "")
    cleaned = _GEOM_TEXT_CMD_RE.sub(" ", cleaned)
    cleaned = _GEOM_HAT_CMD_RE.sub(" ", cleaned)
    cleaned = _LATEX_COMMAND_RE.sub(" ", cleaned)
    cleaned = _GEOM_DIAGRAM_UNIT_RE.sub(" ", cleaned)
    return set(_GEOM_LOWER_VAR_RE.findall(cleaned))


def _collect_bundle_unknown_variables(
    bundle: GeneratedProblemBundle,
    spec: Mapping[str, Any] | None = None,
) -> set[str]:
    """Collect lowercase unknown variables referenced by prompt, canonical statements, and labels."""
    unknowns = _extract_unknown_vars_from_latex_math(bundle.prompt_sa_latex or "")

    # Extract variables from canonical mathematical statements (never from CAPS reason text).
    if bundle.statement_reason_spec is not None or (
        bundle.grading_mode == GradingMode.GEOMETRY_STATEMENT_REASON.value
    ):
        canon_rows = parse_statement_reason_rows(bundle.canonical_expr_strings) or []
        for row in canon_rows:
            unknowns.update(_extract_unknown_vars_from_plain_math(row.get("statement", "")))
        if bundle.statement_reason_spec is not None:
            for row_prompt in bundle.statement_reason_spec.rows:
                prefix = row_prompt.statement_prefix_latex or ""
                if "$" in prefix:
                    unknowns.update(_extract_unknown_vars_from_latex_math(prefix))
                else:
                    unknowns.update(_extract_unknown_vars_from_plain_math(prefix))
    else:
        for canon in bundle.canonical_expr_strings:
            unknowns.update(_extract_unknown_vars_from_plain_math(canon))

    params = bundle.seed_parameters or {}
    for key in ("unknown_var", "var", "variable"):
        raw_v = params.get(key)
        if isinstance(raw_v, str) and len(raw_v.strip()) == 1 and raw_v.strip().isalpha():
            unknowns.add(raw_v.strip().lower())
    raw_vars = params.get("unknown_vars")
    if isinstance(raw_vars, (list, tuple, set)):
        for item in raw_vars:
            if isinstance(item, str) and len(item.strip()) == 1 and item.strip().isalpha():
                unknowns.add(item.strip().lower())

    if isinstance(spec, Mapping):
        for ang in spec.get("angles") or []:
            if isinstance(ang, Mapping) and isinstance(ang.get("label"), str):
                unknowns.update(_extract_unknown_vars_from_plain_math(ang["label"]))
        for seg in spec.get("segments") or []:
            if isinstance(seg, Mapping) and isinstance(seg.get("label"), str):
                unknowns.update(_extract_unknown_vars_from_plain_math(seg["label"]))

    return unknowns


def check_geometry_contract_guard(
    bundle: GeneratedProblemBundle,
    *,
    twin_example: InteractiveWorkedExample | None = None,
    node_id: str | None = None,
    tier: int | None = None,
    seed: int | None = None,
) -> list[AuditFinding]:
    """Geometry-gated Layer 1 guard for Wave 5+ diagrams and Statement & Reason Picker bundles.

    Executes only when at least one of ``bundle.diagram_spec``, ``worked_example.diagram_spec``,
    ``twin_example.diagram_spec``, or ``bundle.statement_reason_spec`` is not ``None``.
    """
    we = bundle.worked_example
    has_geometry_payload = (
        bundle.diagram_spec is not None
        or (we is not None and we.diagram_spec is not None)
        or (twin_example is not None and twin_example.diagram_spec is not None)
        or bundle.statement_reason_spec is not None
    )
    if not has_geometry_payload:
        return []

    from generators.grade9._caps_reasons import (
        has_competing_isosceles_reasons,
        is_valid_caps_reason,
        normalise_caps_reason,
    )
    from generators.grade9._cartesian_layout import validate_cartesian_spec
    from generators.grade9._geometry_layout import validate_diagram_spec
    from generators.grade9._solids import validate_solid_diagram_spec

    resolved_node = node_id if node_id is not None else bundle.node_id
    resolved_tier = f"KP{tier if tier is not None else bundle.cognitive_level}"
    findings: list[AuditFinding] = []

    # (a) Validate every non-None diagram_spec by kind (cartesian, solid, or euclidean).
    diagram_targets: list[tuple[str, dict[str, Any] | None]] = [
        ("bundle.diagram_spec", bundle.diagram_spec),
        ("worked_example.diagram_spec", we.diagram_spec if we is not None else None),
        ("twin_example.diagram_spec", twin_example.diagram_spec if twin_example is not None else None),
    ]
    for label, spec in diagram_targets:
        if spec is None:
            continue
        spec_kind = spec.get("kind") if isinstance(spec, Mapping) else None
        if spec_kind == "cartesian":
            spec_errors = validate_cartesian_spec(spec)
            guard_name = "cartesian_diagram_spec"
        elif spec_kind == "solid":
            spec_errors = validate_solid_diagram_spec(spec)
            guard_name = "solid_diagram_spec"
        else:
            spec_errors = validate_diagram_spec(spec)
            guard_name = "geometry_diagram_spec"
        for err in spec_errors:
            findings.append(
                AuditFinding(
                    node_id=resolved_node,
                    tier=resolved_tier,
                    guard=guard_name,
                    seed=seed,
                    detail=f"{label}: {err}",
                    metric=f"{label}: {err}",
                )
            )

    # (b) Every ID in active_highlight_ids must exist in that example's diagram_spec.
    for ex_label, ex_obj in (("worked_example", we), ("twin_example", twin_example)):
        if ex_obj is None:
            continue
        valid_ids = (
            _collect_diagram_valid_ids(ex_obj.diagram_spec)
            if isinstance(ex_obj.diagram_spec, Mapping)
            else set()
        )
        step_groups: list[tuple[str, Sequence[Any]]] = [
            ("modelled_steps", ex_obj.modelled_steps),
            ("notebook_steps", ex_obj.notebook_steps or []),
        ]
        for group_name, steps in step_groups:
            for idx, step in enumerate(steps):
                highlight_ids = getattr(step, "active_highlight_ids", None)
                if not highlight_ids:
                    continue
                if ex_obj.diagram_spec is None:
                    findings.append(
                        AuditFinding(
                            node_id=resolved_node,
                            tier=resolved_tier,
                            guard="geometry_highlight_id",
                            seed=seed,
                            detail=(
                                f"{ex_label}.{group_name}[{idx}] declares active_highlight_ids="
                                f"{list(highlight_ids)!r} but {ex_label}.diagram_spec is None."
                            ),
                            metric=f"{ex_label}.{group_name}[{idx}]:missing_diagram_spec",
                        )
                    )
                    continue
                for hid in highlight_ids:
                    if hid not in valid_ids:
                        findings.append(
                            AuditFinding(
                                node_id=resolved_node,
                                tier=resolved_tier,
                                guard="geometry_highlight_id",
                                seed=seed,
                                detail=(
                                    f"{ex_label}.{group_name}[{idx}] references unknown "
                                    f"active_highlight_id {hid!r} not in {ex_label}.diagram_spec "
                                    f"(valid IDs: {sorted(valid_ids)})."
                                ),
                                metric=f"{ex_label}.{group_name}[{idx}]:{hid!r}",
                            )
                        )

    # (c) Zero variable-vs-vertex letter clashes (Euclidean diagrams only).
    if isinstance(bundle.diagram_spec, Mapping) and bundle.diagram_spec.get("kind") not in {"cartesian", "solid"}:
        vertex_letters = _collect_diagram_vertex_letters(bundle.diagram_spec)
        unknown_vars = _collect_bundle_unknown_variables(bundle, bundle.diagram_spec)
        clashes = sorted(vertex_letters & unknown_vars)
        if clashes:
            findings.append(
                AuditFinding(
                    node_id=resolved_node,
                    tier=resolved_tier,
                    guard="geometry_variable_vertex_clash",
                    seed=seed,
                    detail=(
                        f"bundle.diagram_spec: variable-vs-vertex letter clash {clashes!r} "
                        f"between unknown variables {sorted(unknown_vars)} and diagram vertices "
                        f"{sorted(vertex_letters)}."
                    ),
                    metric=f"bundle:clash={','.join(clashes)}",
                )
            )

    for ex_label, ex_obj in (("worked_example", we), ("twin_example", twin_example)):
        if (
            ex_obj is None
            or not isinstance(ex_obj.diagram_spec, Mapping)
            or ex_obj.diagram_spec.get("kind") in {"cartesian", "solid"}
        ):
            continue
        ex_vertices = _collect_diagram_vertex_letters(ex_obj.diagram_spec)
        ex_unknowns = _extract_unknown_vars_from_latex_math(ex_obj.example_prompt_sa_latex or "")
        ex_unknowns.update(
            _extract_unknown_vars_from_plain_math(ex_obj.faded_step_canonical_answer or "")
        )
        for ang in ex_obj.diagram_spec.get("angles") or []:
            if isinstance(ang, Mapping) and isinstance(ang.get("label"), str):
                ex_unknowns.update(_extract_unknown_vars_from_plain_math(ang["label"]))
        for seg in ex_obj.diagram_spec.get("segments") or []:
            if isinstance(seg, Mapping) and isinstance(seg.get("label"), str):
                ex_unknowns.update(_extract_unknown_vars_from_plain_math(seg["label"]))
        ex_clashes = sorted(ex_vertices & ex_unknowns)
        if ex_clashes:
            findings.append(
                AuditFinding(
                    node_id=resolved_node,
                    tier=resolved_tier,
                    guard="geometry_variable_vertex_clash",
                    seed=seed,
                    detail=(
                        f"{ex_label}.diagram_spec: variable-vs-vertex letter clash {ex_clashes!r} "
                        f"between unknown variables {sorted(ex_unknowns)} and diagram vertices "
                        f"{sorted(ex_vertices)}."
                    ),
                    metric=f"{ex_label}:clash={','.join(ex_clashes)}",
                )
            )

    # (d) Statement & Reason Picker canonical reasons and reason_bank hygiene.
    sr_spec = bundle.statement_reason_spec
    if sr_spec is not None:
        if has_competing_isosceles_reasons(sr_spec.reason_bank):
            findings.append(
                AuditFinding(
                    node_id=resolved_node,
                    tier=resolved_tier,
                    guard="geometry_reason_bank_competing_isosceles",
                    seed=seed,
                    detail=(
                        "statement_reason_spec.reason_bank must never present both "
                        "'∠s opp. equal sides' and 'base ∠s of isos. △' simultaneously."
                    ),
                    metric="competing_isosceles_reasons",
                )
            )

        norm_bank = {normalise_caps_reason(opt) for opt in sr_spec.reason_bank}
        row_req_by_id = {row.row_id: row.require_reason for row in sr_spec.rows}
        canon_rows = parse_statement_reason_rows(bundle.canonical_expr_strings)
        if canon_rows is None or not canon_rows:
            findings.append(
                AuditFinding(
                    node_id=resolved_node,
                    tier=resolved_tier,
                    guard="geometry_canonical_reason",
                    seed=seed,
                    detail=(
                        "statement_reason_spec is set but canonical_expr_strings could not be "
                        f"parsed into statement-and-reason rows: {bundle.canonical_expr_strings!r}"
                    ),
                    metric="unparseable_canonical_rows",
                )
            )
        else:
            for idx, crow in enumerate(canon_rows):
                rid = crow.get("row_id") or f"r{idx + 1}"
                if rid in row_req_by_id:
                    req_reason = row_req_by_id[rid]
                elif idx < len(sr_spec.rows):
                    req_reason = sr_spec.rows[idx].require_reason
                else:
                    req_reason = bool((crow.get("reason") or "").strip())

                if not req_reason:
                    continue

                canon_reason = (crow.get("reason") or "").strip()
                if not canon_reason:
                    findings.append(
                        AuditFinding(
                            node_id=resolved_node,
                            tier=resolved_tier,
                            guard="geometry_canonical_reason",
                            seed=seed,
                            detail=f"Row '{rid}' requires a reason but canonical reason is empty.",
                            metric=f"{rid}:empty_reason",
                        )
                    )
                    continue

                if not is_valid_caps_reason(canon_reason):
                    findings.append(
                        AuditFinding(
                            node_id=resolved_node,
                            tier=resolved_tier,
                            guard="geometry_canonical_reason_invalid",
                            seed=seed,
                            detail=(
                                f"Row '{rid}' canonical reason {canon_reason!r} failed "
                                "is_valid_caps_reason()."
                            ),
                            metric=f"{rid}:invalid_reason:{canon_reason!r}",
                        )
                    )

                if normalise_caps_reason(canon_reason) not in norm_bank:
                    findings.append(
                        AuditFinding(
                            node_id=resolved_node,
                            tier=resolved_tier,
                            guard="geometry_canonical_reason_missing_from_bank",
                            seed=seed,
                            detail=(
                                f"Row '{rid}' canonical reason {canon_reason!r} is missing from "
                                f"statement_reason_spec.reason_bank ({sr_spec.reason_bank!r})."
                            ),
                            metric=f"{rid}:missing_from_bank:{canon_reason!r}",
                        )
                    )

    return findings


_GEOM_DEGREE_STRIP_RE = re.compile(r"(?:\^\s*\{\s*\\circ\s*\}|\^\s*\\circ|\\circ\b|\\degree\b|°)")
_GEOM_LENGTH_UNIT_RE = re.compile(
    r"(?:(?<=[0-9)])\s*(?:mm|cm|km|m)\b|\\text\{\s*(?:mm|cm|km|m)\s*\})",
    re.IGNORECASE,
)
_GEOM_LEGACY_PARALLELOGRAM_RE = re.compile(
    r"(?:∥|//)m\b|\\parallel\s*\\text\{\s*m\b|(?:\bof\s+)\\parallel\s*m\b"
)
_GEOM_SIDE_COUNT_PROMPT_RE = re.compile(
    r"\b(?:number\s+of\s+sides|how\s+many\s+sides|find\s+(?:the\s+number\s+of\s+sides|\$?n\$?))\b",
    re.IGNORECASE,
)
_GEOM_PREFIX_VAR_RE = re.compile(r"^\s*\$?\s*([a-zA-Z])\s*=\s*\$?\s*$")


def _bundle_has_geometry_payload(
    bundle: GeneratedProblemBundle,
    twin_example: InteractiveWorkedExample | None = None,
) -> bool:
    we = bundle.worked_example
    return (
        bundle.diagram_spec is not None
        or (we is not None and we.diagram_spec is not None)
        or (twin_example is not None and twin_example.diagram_spec is not None)
        or bundle.statement_reason_spec is not None
    )


def check_geometry_unequal_angle_arcs(
    bundle: GeneratedProblemBundle,
    *,
    twin_example: InteractiveWorkedExample | None = None,
    node_id: str | None = None,
    tier: int | None = None,
    seed: int | None = None,
) -> list[AuditFinding]:
    """Phase 0 Guard 2 (Option B): Flag unequal/ungrouped angles drawing arcs on geometry diagrams."""
    if not _bundle_has_geometry_payload(bundle, twin_example):
        return []

    from generators.grade9._geometry_layout import validate_unequal_angle_markings

    we = bundle.worked_example
    resolved_node = node_id if node_id is not None else bundle.node_id
    resolved_tier = f"KP{tier if tier is not None else bundle.cognitive_level}"
    findings: list[AuditFinding] = []

    for label, spec in (
        ("bundle.diagram_spec", bundle.diagram_spec),
        ("worked_example.diagram_spec", we.diagram_spec if we is not None else None),
        ("twin_example.diagram_spec", twin_example.diagram_spec if twin_example is not None else None),
    ):
        if spec is None or (isinstance(spec, Mapping) and spec.get("kind") in {"cartesian", "solid"}):
            continue
        for err in validate_unequal_angle_markings(spec):
            findings.append(
                AuditFinding(
                    node_id=resolved_node,
                    tier=resolved_tier,
                    guard="geometry_unequal_angle_arcs",
                    seed=seed,
                    detail=f"{label}: {err}",
                    metric=f"{label}: {err}",
                )
            )
    return findings


def check_geometry_diagonal_label_placement(
    bundle: GeneratedProblemBundle,
    *,
    twin_example: InteractiveWorkedExample | None = None,
    node_id: str | None = None,
    tier: int | None = None,
    seed: int | None = None,
) -> list[AuditFinding]:
    """Phase 0 Guard 3: Flag diagonal/half-diagonal labels closer to an outer edge than their diagonal."""
    if not _bundle_has_geometry_payload(bundle, twin_example):
        return []

    from generators.grade9._geometry_layout import validate_internal_diagonal_label_placement

    we = bundle.worked_example
    resolved_node = node_id if node_id is not None else bundle.node_id
    resolved_tier = f"KP{tier if tier is not None else bundle.cognitive_level}"
    findings: list[AuditFinding] = []

    for label, spec in (
        ("bundle.diagram_spec", bundle.diagram_spec),
        ("worked_example.diagram_spec", we.diagram_spec if we is not None else None),
        ("twin_example.diagram_spec", twin_example.diagram_spec if twin_example is not None else None),
    ):
        if spec is None or (isinstance(spec, Mapping) and spec.get("kind") in {"cartesian", "solid"}):
            continue
        for err in validate_internal_diagonal_label_placement(spec):
            findings.append(
                AuditFinding(
                    node_id=resolved_node,
                    tier=resolved_tier,
                    guard="geometry_diagonal_label_placement",
                    seed=seed,
                    detail=f"{label}: {err}",
                    metric=f"{label}: {err}",
                )
            )
    return findings


def _strip_degree_symbols(text: str) -> str:
    return re.sub(r"\s+", " ", _GEOM_DEGREE_STRIP_RE.sub("", text or "")).strip()


def _is_geometry_angle_row(
    bundle: GeneratedProblemBundle,
    row_spec: Any | None,
    canon_stmt: str,
    *,
    total_rows: int = 1,
) -> bool:
    """Return True when a Statement & Reason geometry row expects an angle in degrees."""
    unit_suffix = (
        (row_spec.get("unit_suffix") if isinstance(row_spec, Mapping) else getattr(row_spec, "unit_suffix", None))
        if row_spec is not None
        else None
    )
    if isinstance(unit_suffix, str) and unit_suffix.strip():
        u = unit_suffix.strip().lower()
        if u in {"°", "deg", "degree", "degrees"}:
            return True
        if u in {"cm", "mm", "m", "km", "sides"}:
            return False

    if _GEOM_DEGREE_STRIP_RE.search(canon_stmt or ""):
        return True

    prefix = (
        (
            row_spec.get("statement_prefix_latex")
            if isinstance(row_spec, Mapping)
            else getattr(row_spec, "statement_prefix_latex", "")
        )
        if row_spec is not None
        else ""
    ) or ""
    if re.search(r"^\s*\$?\s*n\s*=\s*\$?\s*$", prefix):
        return False

    if total_rows == 1:
        steps = bundle.solution_steps_sa_latex or []
        last_step = steps[-1] if steps else ""
        if _GEOM_LENGTH_UNIT_RE.search(last_step) or _GEOM_SIDE_COUNT_PROMPT_RE.search(
            bundle.prompt_sa_latex or ""
        ):
            return False
        if _GEOM_DEGREE_STRIP_RE.search(last_step):
            return True
    return False


def _is_geometry_angle_math_task(bundle: GeneratedProblemBundle) -> bool:
    """Return True when a math_input geometry task targets an angle in degrees (excluding lengths & n)."""
    canon_joined = " ".join(bundle.canonical_expr_strings or [])
    if _GEOM_LENGTH_UNIT_RE.search(canon_joined):
        return False
    if _GEOM_SIDE_COUNT_PROMPT_RE.search(bundle.prompt_sa_latex or ""):
        return False
    if _GEOM_DEGREE_STRIP_RE.search(canon_joined):
        return True
    steps = bundle.solution_steps_sa_latex or []
    last_step = steps[-1] if steps else ""
    if _GEOM_LENGTH_UNIT_RE.search(last_step):
        return False
    if _GEOM_DEGREE_STRIP_RE.search(last_step):
        return True
    return False


def check_geometry_degree_symbol_grading(
    bundle: GeneratedProblemBundle,
    *,
    node_id: str | None = None,
    tier: int | None = None,
    seed: int | None = None,
    grader_fn: Callable[..., Any] | None = None,
) -> list[AuditFinding]:
    """Phase 0 Guard 4: Verify degree-less angle answers fail with MISSING_DEGREE_SYMBOL while lengths/n pass."""
    if not _bundle_has_geometry_payload(bundle):
        return []
    ui_type = (bundle.ui_input_type or "math_input").strip().lower()
    if ui_type in {"single_select_mcq", "multi_select_chips"}:
        return []

    resolved_node = node_id if node_id is not None else bundle.node_id
    resolved_tier = f"KP{tier if tier is not None else bundle.cognitive_level}"
    tid = bundle.task_id or "<unknown>"
    grading_mode = bundle.grading_mode or GradingMode.SYMBOLIC_EXACT.value
    invoke_grader = grader_fn if grader_fn is not None else grade_submission
    findings: list[AuditFinding] = []

    sr_spec = bundle.statement_reason_spec
    if sr_spec is not None or grading_mode == GradingMode.GEOMETRY_STATEMENT_REASON.value:
        canon_rows = parse_statement_reason_rows(bundle.canonical_expr_strings)
        if not canon_rows:
            return []

        spec_rows = list(sr_spec.rows) if sr_spec is not None else []
        angle_indices: list[int] = []
        non_angle_indices: list[int] = []
        for idx, crow in enumerate(canon_rows):
            row_spec = spec_rows[idx] if idx < len(spec_rows) else None
            if _is_geometry_angle_row(
                bundle, row_spec, crow.get("statement", ""), total_rows=len(canon_rows)
            ):
                angle_indices.append(idx)
            else:
                non_angle_indices.append(idx)

        if angle_indices:
            degreeless_rows: list[dict[str, str]] = []
            for idx, crow in enumerate(canon_rows):
                stmt_val = crow.get("statement", "")
                if idx in angle_indices:
                    stmt_val = _strip_degree_symbols(stmt_val)
                degreeless_rows.append(
                    {
                        "row_id": crow.get("row_id") or f"r{idx + 1}",
                        "statement": stmt_val,
                        "reason": crow.get("reason", ""),
                    }
                )

            probe_payloads: list[tuple[str, str]] = [
                ("bare_degreeless", json.dumps(degreeless_rows, ensure_ascii=False))
            ]
            # Also probe "<var> = <num>" degree-less form when a single-letter variable prefix exists.
            if len(degreeless_rows) == 1 and spec_rows:
                m_var = _GEOM_PREFIX_VAR_RE.match(spec_rows[0].statement_prefix_latex or "")
                base_stmt = degreeless_rows[0]["statement"]
                if m_var and "=" not in base_stmt:
                    var_rows = [
                        {
                            **degreeless_rows[0],
                            "statement": f"{m_var.group(1)} = {base_stmt}",
                        }
                    ]
                    probe_payloads.append(
                        ("var_eq_degreeless", json.dumps(var_rows, ensure_ascii=False))
                    )

            for probe_label, payload in probe_payloads:
                outcome = invoke_grader(
                    raw_input=payload,
                    target_answers=bundle.canonical_expr_strings,
                    grading_mode=grading_mode,
                    required_form=bundle.required_ast_form,
                    rounding=bundle.rounding,
                    ui_input_type=bundle.ui_input_type or "statement_reason_picker",
                    correct_option_id=bundle.correct_option_id,
                    part_grading_modes=bundle.part_grading_modes,
                    task_id=bundle.task_id,
                    seed_parameters=bundle.seed_parameters,
                    statement_reason_spec=sr_spec,
                )
                if outcome.is_correct:
                    findings.append(
                        AuditFinding(
                            node_id=resolved_node,
                            tier=resolved_tier,
                            guard="geometry_degree_symbol_required",
                            seed=seed,
                            detail=(
                                f"[{tid}] Grader falsely marked degree-less angle submission "
                                f"({probe_label}={payload!r}) as CORRECT instead of returning "
                                "'MISSING_DEGREE_SYMBOL'."
                            ),
                            metric=f"{tid}:{probe_label}:accepted_without_degree",
                        )
                    )
                    break
                if outcome.reason != "MISSING_DEGREE_SYMBOL":
                    findings.append(
                        AuditFinding(
                            node_id=resolved_node,
                            tier=resolved_tier,
                            guard="geometry_degree_symbol_diagnostic",
                            seed=seed,
                            detail=(
                                f"[{tid}] Grader rejected degree-less angle submission "
                                f"({probe_label}={payload!r}) with reason={outcome.reason!r} "
                                "instead of 'MISSING_DEGREE_SYMBOL'."
                            ),
                            metric=f"{tid}:{probe_label}:reason={outcome.reason!r}",
                        )
                    )
                    break
        elif non_angle_indices:
            # Non-angle task (side length in cm/m/mm or polygon side count n) MUST pass without '°'.
            plain_rows = [
                {
                    "row_id": crow.get("row_id") or f"r{idx + 1}",
                    "statement": _strip_degree_symbols(crow.get("statement", "")),
                    "reason": crow.get("reason", ""),
                }
                for idx, crow in enumerate(canon_rows)
            ]
            payload = json.dumps(plain_rows, ensure_ascii=False)
            outcome = invoke_grader(
                raw_input=payload,
                target_answers=bundle.canonical_expr_strings,
                grading_mode=grading_mode,
                required_form=bundle.required_ast_form,
                rounding=bundle.rounding,
                ui_input_type=bundle.ui_input_type or "statement_reason_picker",
                correct_option_id=bundle.correct_option_id,
                part_grading_modes=bundle.part_grading_modes,
                task_id=bundle.task_id,
                seed_parameters=bundle.seed_parameters,
                statement_reason_spec=sr_spec,
            )
            if not outcome.is_correct:
                findings.append(
                    AuditFinding(
                        node_id=resolved_node,
                        tier=resolved_tier,
                        guard="geometry_non_angle_degree_false_positive",
                        seed=seed,
                        detail=(
                            f"[{tid}] Non-angle geometry submission ({payload!r}) failed without "
                            f"'°' ({outcome.reason}: {outcome.detail_message})."
                        ),
                        metric=f"{tid}:non_angle_rejected:{outcome.reason}",
                    )
                )
        return findings

    # Non-SR geometry math_input tasks (e.g. complementary_right_angle_calc, zigzag crook, kite calc).
    if not bundle.canonical_expr_strings or bundle.ui_input_type == "sketch_with_self_check":
        return []
    degreeless_val = "; ".join(_strip_degree_symbols(c) for c in bundle.canonical_expr_strings)
    if _is_geometry_angle_math_task(bundle):
        outcome = invoke_grader(
            raw_input=degreeless_val,
            target_answers=bundle.canonical_expr_strings,
            grading_mode=grading_mode,
            required_form=bundle.required_ast_form,
            rounding=bundle.rounding,
            ui_input_type=bundle.ui_input_type or "math_input",
            correct_option_id=bundle.correct_option_id,
            part_grading_modes=bundle.part_grading_modes,
            task_id=bundle.task_id,
            seed_parameters=bundle.seed_parameters,
            statement_reason_spec=None,
        )
        if outcome.is_correct:
            findings.append(
                AuditFinding(
                    node_id=resolved_node,
                    tier=resolved_tier,
                    guard="geometry_degree_symbol_required",
                    seed=seed,
                    detail=(
                        f"[{tid}] Grader falsely marked degree-less angle math_input "
                        f"{degreeless_val!r} as CORRECT instead of returning "
                        "'MISSING_DEGREE_SYMBOL'."
                    ),
                    metric=f"{tid}:math_input:accepted_without_degree",
                )
            )
        elif outcome.reason != "MISSING_DEGREE_SYMBOL":
            findings.append(
                AuditFinding(
                    node_id=resolved_node,
                    tier=resolved_tier,
                    guard="geometry_degree_symbol_diagnostic",
                    seed=seed,
                    detail=(
                        f"[{tid}] Grader rejected degree-less angle math_input "
                        f"{degreeless_val!r} with reason={outcome.reason!r} instead of "
                        "'MISSING_DEGREE_SYMBOL'."
                    ),
                    metric=f"{tid}:math_input:reason={outcome.reason!r}",
                )
            )
    else:
        outcome = invoke_grader(
            raw_input=degreeless_val,
            target_answers=bundle.canonical_expr_strings,
            grading_mode=grading_mode,
            required_form=bundle.required_ast_form,
            rounding=bundle.rounding,
            ui_input_type=bundle.ui_input_type or "math_input",
            correct_option_id=bundle.correct_option_id,
            part_grading_modes=bundle.part_grading_modes,
            task_id=bundle.task_id,
            seed_parameters=bundle.seed_parameters,
            statement_reason_spec=None,
        )
        if not outcome.is_correct:
            findings.append(
                AuditFinding(
                    node_id=resolved_node,
                    tier=resolved_tier,
                    guard="geometry_non_angle_degree_false_positive",
                    seed=seed,
                    detail=(
                        f"[{tid}] Non-angle geometry math_input {degreeless_val!r} failed "
                        f"without '°' ({outcome.reason}: {outcome.detail_message})."
                    ),
                    metric=f"{tid}:non_angle_rejected:{outcome.reason}",
                )
            )
    return findings


def check_caps_reason_bank_parallelogram_notation(node_id: str) -> list[AuditFinding]:
    """Phase 0 Guard 5 (Node-level): Verify _caps_reasons uses '∥gram' primarily and '∥m' as synonym only."""
    if "_ssg_" not in node_id:
        return []
    from generators.grade9._caps_reasons import (
        ALL_CANONICAL_CAPS_REASONS,
        normalise_caps_reason,
        reasons_equivalent,
    )

    findings: list[AuditFinding] = []
    legacy_primary = [
        r for r in ALL_CANONICAL_CAPS_REASONS if _GEOM_LEGACY_PARALLELOGRAM_RE.search(r)
    ]
    if legacy_primary:
        findings.append(
            AuditFinding(
                node_id=node_id,
                tier="Node",
                guard="geometry_canonical_parallelogram_notation",
                detail=(
                    "generators/grade9/_caps_reasons.py still lists legacy '∥m' in primary "
                    f"ALL_CANONICAL_CAPS_REASONS ({legacy_primary!r}); use canonical '∥gram'."
                ),
                metric=f"caps_reasons_primary_legacy={len(legacy_primary)}",
            )
        )

    norm_synonym = normalise_caps_reason("opp. ∠s of ∥m")
    if norm_synonym != "opp. ∠s of ∥gram" or not reasons_equivalent(
        "opp. ∠s of ∥m", "opp. ∠s of ∥gram"
    ):
        findings.append(
            AuditFinding(
                node_id=node_id,
                tier="Node",
                guard="geometry_parallelogram_synonym_normalisation",
                detail=(
                    "normalise_caps_reason('opp. ∠s of ∥m') returned "
                    f"{norm_synonym!r} instead of canonical 'opp. ∠s of ∥gram' "
                    "('∥m' must normalise to '∥gram' as a synonym only)."
                ),
                metric=f"normalise('∥m')->{norm_synonym!r}",
            )
        )
    return findings


def check_geometry_parallelogram_notation(
    bundle: GeneratedProblemBundle,
    *,
    twin_example: InteractiveWorkedExample | None = None,
    node_id: str | None = None,
    tier: int | None = None,
    seed: int | None = None,
) -> list[AuditFinding]:
    """Phase 0 Guard 5 (Bundle-level): Flag primary '∥m' in reason_bank, canonical reasons, or display text."""
    if not _bundle_has_geometry_payload(bundle, twin_example):
        return []

    resolved_node = node_id if node_id is not None else bundle.node_id
    resolved_tier = f"KP{tier if tier is not None else bundle.cognitive_level}"
    findings: list[AuditFinding] = []

    checks: list[tuple[str, str]] = []
    sr_spec = bundle.statement_reason_spec
    if sr_spec is not None:
        for idx, opt in enumerate(sr_spec.reason_bank):
            checks.append((f"statement_reason_spec.reason_bank[{idx}]", opt))
    for idx, c_str in enumerate(bundle.canonical_expr_strings or []):
        checks.append((f"canonical_expr_strings[{idx}]", c_str))
    if bundle.prompt_sa_latex:
        checks.append(("prompt_sa_latex", bundle.prompt_sa_latex))
    for idx, step in enumerate(bundle.solution_steps_sa_latex or []):
        checks.append((f"solution_steps_sa_latex[{idx}]", step))
    for ex_label, ex_obj in (("worked_example", bundle.worked_example), ("twin_example", twin_example)):
        if ex_obj is None:
            continue
        if ex_obj.rule_summary_sa_latex:
            checks.append((f"{ex_label}.rule_summary_sa_latex", ex_obj.rule_summary_sa_latex))
        if ex_obj.example_prompt_sa_latex:
            checks.append((f"{ex_label}.example_prompt_sa_latex", ex_obj.example_prompt_sa_latex))
        for idx, st in enumerate(ex_obj.modelled_steps):
            checks.append((f"{ex_label}.modelled_steps[{idx}].step_latex", st.step_latex))
        for idx, st in enumerate(ex_obj.notebook_steps or []):
            checks.append((f"{ex_label}.notebook_steps[{idx}].step_latex", st.step_latex))

    for loc, text in checks:
        match = _GEOM_LEGACY_PARALLELOGRAM_RE.search(text or "")
        if match:
            findings.append(
                AuditFinding(
                    node_id=resolved_node,
                    tier=resolved_tier,
                    guard="geometry_canonical_parallelogram_notation",
                    seed=seed,
                    detail=(
                        f"{loc} uses legacy parallelogram shorthand {match.group(0)!r} "
                        f"in {text[:100]!r}; use canonical '∥gram' instead of '∥m'."
                    ),
                    metric=f"{loc}:{match.group(0)!r}",
                )
            )
    return findings


def _is_multipath_eligible_geometry_task(bundle: GeneratedProblemBundle) -> bool:
    """Return True when a geometry task admits multiple valid SA CAPS reasons or algebraic setups."""
    sr_spec = bundle.statement_reason_spec
    prompt_low = (bundle.prompt_sa_latex or "").lower()
    steps = bundle.solution_steps_sa_latex or []
    tid = (bundle.task_id or "").lower()

    if sr_spec is not None:
        bank_low = " | ".join(sr_spec.reason_bank).lower()
        # Multiple valid geometric theorems/paths in scope:
        # 1. Right-angled triangle or rectangle corner (90° sum vs complementary angles)
        if "right-angled" in prompt_low or "rectangle" in prompt_low or "90°" in bank_low:
            return True
        # 2. Exterior angle of triangle (direct ext. angle vs straight line + triangle sum)
        if "ext. ∠ of △" in bank_low or "exterior angle" in prompt_low:
            return True
        # 3. Polygons (n-gon formula vs quad=360° / pentagon=540° / regular polygon)
        if "n-gon" in bank_low or "quad = 360°" in bank_low or "pentagon = 540°" in bank_low:
            return True
        # 4. Squares / rhombuses / parallelograms (inherited quadrilateral ladder properties)
        if any(shape in prompt_low for shape in ("square", "rhombus", "parallelogram", "kite")):
            return True
        # 5. Parallel lines with transversal / algebraic setups
        if "//" in bank_low or "parallel" in prompt_low:
            return True
        # 6. Isosceles triangles (interchangeable reasons & multi-step setups)
        if "isosceles" in prompt_low or "opp. equal sides" in bank_low:
            return True

    if len(steps) >= 3 or "calc" in tid or "algebra" in tid:
        return True
    return False


def _has_valid_retry_working_schema(bundle: GeneratedProblemBundle) -> bool:
    """Return True when bundle defines Retry step-working (Step 1 equation + CAPS reason + solving steps)."""
    from generators.grade9._caps_reasons import is_valid_caps_reason

    sr_spec = bundle.statement_reason_spec
    params = bundle.seed_parameters or {}
    retry_spec = (
        getattr(bundle, "retry_working_spec", None)
        or (getattr(sr_spec, "retry_working_spec", None) if sr_spec is not None else None)
        or (getattr(sr_spec, "retry_steps", None) if sr_spec is not None else None)
        or params.get("retry_working_spec")
    )
    if isinstance(retry_spec, Mapping):
        steps = retry_spec.get("steps") or retry_spec.get("rows") or []
        is_valid_count = isinstance(steps, list) and (
            len(steps) >= 2 or (len(steps) == 1 and retry_spec.get("min_rows") == 1)
        )
        if is_valid_count:
            step1 = steps[0]
            if isinstance(step1, Mapping):
                has_eq = bool(step1.get("require_equation") or "=" in str(step1.get("equation", "")))
                has_reason = bool(
                    step1.get("require_reason")
                    or is_valid_caps_reason(str(step1.get("reason", "")))
                )
                if has_eq and has_reason:
                    return True
    elif isinstance(retry_spec, list) and len(retry_spec) >= 2:
        step1 = retry_spec[0]
        if isinstance(step1, Mapping):
            has_eq = bool(step1.get("require_equation") or "=" in str(step1.get("equation", "")))
            has_reason = bool(
                step1.get("require_reason")
                or is_valid_caps_reason(str(step1.get("reason", "")))
            )
            if has_eq and has_reason:
                return True

    # Also accept structured socratic_steps when Step 1 explicitly pairs equation + same-line CAPS reason.
    soc_steps = bundle.socratic_steps or []
    if len(soc_steps) >= 2:
        step1_exprs = soc_steps[0].expected_sub_answer_exprs or []
        for expr in step1_exprs:
            if "|" in expr and "=" in expr.split("|", 1)[0]:
                reason_part = expr.split("|", 1)[1].strip()
                if is_valid_caps_reason(reason_part):
                    return True
    return False


def _has_multipath_accepted_metadata(bundle: GeneratedProblemBundle) -> bool:
    """Return True when bundle or statement_reason_spec exposes multi-path accepted setups/reasons."""
    sr_spec = bundle.statement_reason_spec
    params = bundle.seed_parameters or {}
    for attr in ("accepted_paths", "accepted_reasons", "accepted_setups", "alternative_reasons"):
        if getattr(bundle, attr, None):
            return True
        if sr_spec is not None and getattr(sr_spec, attr, None):
            return True
        if params.get(attr):
            return True
    if sr_spec is not None:
        for row in sr_spec.rows:
            for attr in ("accepted_reasons", "accepted_setups", "accepted_paths", "alternative_reasons"):
                if getattr(row, attr, None):
                    return True
    return False


_VALID_SR_STATEMENT_INPUT_TYPES: frozenset[str] = frozenset(
    {"math_input", "fixed_statement", "select_statement"}
)


def _is_two_part_proof_bundle(bundle: GeneratedProblemBundle) -> bool:
    """Return True when ``bundle.statement_reason_spec`` declares ``mode == 'two_part_proof'``."""
    sr_spec = bundle.statement_reason_spec
    if sr_spec is None:
        return False
    mode = sr_spec.get("mode") if isinstance(sr_spec, Mapping) else getattr(sr_spec, "mode", None)
    return str(mode or "").strip() == "two_part_proof"


def _validate_two_part_proof_contract(
    bundle: GeneratedProblemBundle,
    *,
    resolved_node: str,
    resolved_tier: str,
    seed: int | None,
) -> list[AuditFinding]:
    """Validate formal ``two_part_proof`` structure, CAPS reasons, and S0/S1 grading (Rule 8)."""
    from generators.grade9._caps_reasons import is_valid_caps_reason

    tid = bundle.task_id or "<unknown>"
    sr_spec = bundle.statement_reason_spec
    findings: list[AuditFinding] = []
    if sr_spec is None:
        findings.append(
            AuditFinding(
                node_id=resolved_node,
                tier=resolved_tier,
                guard="geometry_two_part_proof_contract",
                seed=seed,
                detail=f"[{tid}] two_part_proof bundle is missing statement_reason_spec.",
                metric=f"{tid}:missing_statement_reason_spec",
            )
        )
        return findings

    reason_bank = list(getattr(sr_spec, "reason_bank", None) or [])
    rows = list(getattr(sr_spec, "rows", None) or [])

    if not reason_bank or not all(isinstance(r, str) and r.strip() for r in reason_bank):
        findings.append(
            AuditFinding(
                node_id=resolved_node,
                tier=resolved_tier,
                guard="geometry_two_part_proof_contract",
                seed=seed,
                detail=f"[{tid}] two_part_proof statement_reason_spec.reason_bank must be non-empty.",
                metric=f"{tid}:empty_reason_bank",
            )
        )

    if len(rows) < 3:
        findings.append(
            AuditFinding(
                node_id=resolved_node,
                tier=resolved_tier,
                guard="geometry_two_part_proof_contract",
                seed=seed,
                detail=(
                    f"[{tid}] two_part_proof requires at least 3 statement-and-reason rows, "
                    f"got {len(rows)}."
                ),
                metric=f"{tid}:rows={len(rows)}",
            )
        )

    for idx, row in enumerate(rows):
        rid = (
            row.get("row_id") if isinstance(row, Mapping) else getattr(row, "row_id", f"r{idx + 1}")
        )
        inp_type = (
            row.get("statement_input_type")
            if isinstance(row, Mapping)
            else getattr(row, "statement_input_type", None)
        )
        if inp_type not in _VALID_SR_STATEMENT_INPUT_TYPES:
            findings.append(
                AuditFinding(
                    node_id=resolved_node,
                    tier=resolved_tier,
                    guard="geometry_two_part_proof_contract",
                    seed=seed,
                    detail=(
                        f"[{tid}] Row {rid!r} has invalid statement_input_type {inp_type!r}; "
                        f"expected one of {sorted(_VALID_SR_STATEMENT_INPUT_TYPES)}."
                    ),
                    metric=f"{tid}:{rid}:invalid_input_type={inp_type!r}",
                )
            )

    canon_rows = parse_statement_reason_rows(bundle.canonical_expr_strings)
    if not canon_rows:
        findings.append(
            AuditFinding(
                node_id=resolved_node,
                tier=resolved_tier,
                guard="geometry_two_part_proof_contract",
                seed=seed,
                detail=(
                    f"[{tid}] two_part_proof canonical_expr_strings could not be parsed into "
                    f"statement-and-reason rows: {bundle.canonical_expr_strings!r}"
                ),
                metric=f"{tid}:unparseable_canonical_rows",
            )
        )
        return findings

    if len(canon_rows) != len(rows):
        findings.append(
            AuditFinding(
                node_id=resolved_node,
                tier=resolved_tier,
                guard="geometry_two_part_proof_contract",
                seed=seed,
                detail=(
                    f"[{tid}] two_part_proof row count mismatch: statement_reason_spec has "
                    f"{len(rows)} rows but canonical_expr_strings has {len(canon_rows)} rows."
                ),
                metric=f"{tid}:row_count_mismatch:{len(rows)}!={len(canon_rows)}",
            )
        )

    row_req_by_id: dict[str, bool] = {}
    for idx, row in enumerate(rows):
        rid = (
            row.get("row_id") if isinstance(row, Mapping) else getattr(row, "row_id", f"r{idx + 1}")
        )
        req = (
            row.get("require_reason", True)
            if isinstance(row, Mapping)
            else getattr(row, "require_reason", True)
        )
        row_req_by_id[str(rid)] = bool(req)

    for idx, crow in enumerate(canon_rows):
        rid = crow.get("row_id") or f"r{idx + 1}"
        req_reason = row_req_by_id.get(rid, bool((crow.get("reason") or "").strip()))
        exp_reason = (crow.get("reason") or "").strip()
        if req_reason:
            if not exp_reason or not is_valid_caps_reason(exp_reason):
                findings.append(
                    AuditFinding(
                        node_id=resolved_node,
                        tier=resolved_tier,
                        guard="geometry_two_part_proof_contract",
                        seed=seed,
                        detail=(
                            f"[{tid}] two_part_proof row {rid!r} expected reason {exp_reason!r} "
                            "failed is_valid_caps_reason()."
                        ),
                        metric=f"{tid}:{rid}:invalid_caps_reason:{exp_reason!r}",
                    )
                )

    canon_payload = json.dumps(canon_rows, ensure_ascii=False)
    for fsm_state in ("S0_ACTIVE", "S1_SOCRATIC_RETRY"):
        outcome = grade_geometry_statement_reason(
            raw_input=canon_payload,
            target_answers=bundle.canonical_expr_strings,
            rounding=bundle.rounding,
            ui_input_type=bundle.ui_input_type or "statement_reason_picker",
            task_id=bundle.task_id,
            seed_parameters=bundle.seed_parameters,
            statement_reason_spec=sr_spec,
            accepted_setups=bundle.accepted_setups,
            accepted_reasons=bundle.accepted_reasons,
            fsm_state=fsm_state,
            retry_working_spec=bundle.retry_working_spec,
        )
        if not outcome.is_correct:
            findings.append(
                AuditFinding(
                    node_id=resolved_node,
                    tier=resolved_tier,
                    guard="geometry_two_part_proof_contract",
                    seed=seed,
                    detail=(
                        f"[{tid}] Canonical two_part_proof failed grade_geometry_statement_reason "
                        f"on {fsm_state} ({outcome.reason}: {outcome.detail_message})."
                    ),
                    metric=f"{tid}:canonical_failed_{fsm_state}:{outcome.reason}",
                )
            )

    return findings


def _is_euclidean_geometry_reason_bundle(
    bundle: GeneratedProblemBundle,
    node_id: str | None = None,
) -> bool:
    """Return True for Euclidean Geometry nodes/bundles subject to Statement & Reason Picker rules.

    Non-geometry nodes (such as Grade 9 Patterns) and Wave 8 3D Solids & 2D Nets nodes
    (``gr9_ssg_006``, ``gr9_ssg_007``) attach ``kind='solid'`` or visual diagrams without
    being 2D Euclidean Statement & Reason proof tasks.
    """
    resolved = node_id if node_id is not None else bundle.node_id
    if (
        resolved in {"gr9_ssg_006", "gr9_ssg_007", "gr9_ssg_011", "gr9_ssg_012", "gr9_ssg_013"}
        and bundle.statement_reason_spec is None
    ):
        return False
    if (
        isinstance(bundle.diagram_spec, Mapping)
        and bundle.diagram_spec.get("kind") in {"solid", "cartesian"}
        and bundle.statement_reason_spec is None
    ):
        return False
    return (
        "_ssg_" in resolved
        or bundle.statement_reason_spec is not None
        or (bundle.grading_mode or "").strip().lower()
        == GradingMode.GEOMETRY_STATEMENT_REASON.value
    )


def check_geometry_retry_and_multipath_contract(
    bundle: GeneratedProblemBundle,
    *,
    node_id: str | None = None,
    tier: int | None = None,
    seed: int | None = None,
) -> list[AuditFinding]:
    """Phase 0 Guard 6: Verify Retry step-working schema (S1/S2) and multi-path accepted setups/reasons."""
    if not _is_euclidean_geometry_reason_bundle(bundle, node_id):
        return []
    ui_type = (bundle.ui_input_type or "math_input").strip().lower()
    if ui_type in {"single_select_mcq", "multi_select_chips"}:
        return []

    resolved_node = node_id if node_id is not None else bundle.node_id
    resolved_tier = f"KP{tier if tier is not None else bundle.cognitive_level}"
    tid = bundle.task_id or "<unknown>"

    # Rule 8: Formal two_part_proof tasks opt out of algebraic retry_working_spec and
    # instead validate multi-row proof structure, CAPS reasons, and S0/S1 proof grading.
    if _is_two_part_proof_bundle(bundle):
        return _validate_two_part_proof_contract(
            bundle,
            resolved_node=resolved_node,
            resolved_tier=resolved_tier,
            seed=seed,
        )

    findings: list[AuditFinding] = []

    if not _has_valid_retry_working_schema(bundle):
        findings.append(
            AuditFinding(
                node_id=resolved_node,
                tier=resolved_tier,
                guard="geometry_retry_working_contract",
                seed=seed,
                detail=(
                    f"[{tid}] Missing Retry step-working schema for S1_SOCRATIC_RETRY / "
                    "S2_SOCRATIC_GUIDED: Step 1 must model a geometric equation + same-line "
                    "SA CAPS reason followed by explicit solving step(s)."
                ),
                metric=f"{tid}:missing_retry_working_schema",
            )
        )

    if _is_multipath_eligible_geometry_task(bundle) and not _has_multipath_accepted_metadata(bundle):
        findings.append(
            AuditFinding(
                node_id=resolved_node,
                tier=resolved_tier,
                guard="geometry_multipath_reason_contract",
                seed=seed,
                detail=(
                    f"[{tid}] Multi-path eligible geometry task does not expose explicit "
                    "accepted_paths / accepted_reasons / accepted_setups metadata for valid "
                    "alternative geometric setups or reasons."
                ),
                metric=f"{tid}:missing_multipath_acceptance",
            )
        )

    return findings


def check_geometry_mandatory_reason_contract(
    bundle: GeneratedProblemBundle,
    *,
    node_id: str | None = None,
    tier: int | None = None,
    seed: int | None = None,
) -> list[AuditFinding]:
    """Phase 4 Guard 7: Enforce mandatory SA CAPS Statement & Reason Picker on all Geometry calculation tasks.

    Every non-MCQ geometry task (Wave 5A and upcoming Wave 5B ``gr9_ssg_003`` / ``gr9_ssg_004``)
    must ship with:
    - ``ui_input_type == "statement_reason_picker"`` and ``grading_mode == "geometry_statement_reason"``,
    - a non-empty ``statement_reason_spec`` (``reason_bank`` and ``rows``), and
    - an explicit ``retry_working_spec`` (at least 2 steps with Step 1 equation + SA CAPS reason).

    ``single_select_mcq`` is permitted strictly for non-calculation classification, naming,
    or converse identification tasks.
    """
    resolved_node = node_id if node_id is not None else bundle.node_id
    if not _is_euclidean_geometry_reason_bundle(bundle, resolved_node):
        return []
    if _is_mcq_bundle(bundle):
        return []

    resolved_tier = f"KP{tier if tier is not None else bundle.cognitive_level}"
    tid = bundle.task_id or "<unknown>"
    ui_type = (bundle.ui_input_type or "math_input").strip().lower()
    g_mode = (bundle.grading_mode or GradingMode.SYMBOLIC_EXACT.value).strip().lower()
    findings: list[AuditFinding] = []

    if ui_type != "statement_reason_picker" or g_mode != GradingMode.GEOMETRY_STATEMENT_REASON.value:
        findings.append(
            AuditFinding(
                node_id=resolved_node,
                tier=resolved_tier,
                guard="geometry_mandatory_reason_ui_type",
                seed=seed,
                detail=(
                    f"[{tid}] Geometry calculation task must use ui_input_type='statement_reason_picker' "
                    f"and grading_mode='geometry_statement_reason' (got ui_input_type={ui_type!r}, "
                    f"grading_mode={g_mode!r})."
                ),
                metric=f"{tid}:ui={ui_type}:gm={g_mode}",
            )
        )

    sr_spec = bundle.statement_reason_spec
    if sr_spec is None or not sr_spec.reason_bank or not sr_spec.rows:
        findings.append(
            AuditFinding(
                node_id=resolved_node,
                tier=resolved_tier,
                guard="geometry_mandatory_reason_spec",
                seed=seed,
                detail=(
                    f"[{tid}] Geometry calculation task is missing a non-empty statement_reason_spec "
                    "(requires non-empty reason_bank and rows)."
                ),
                metric=f"{tid}:missing_statement_reason_spec",
            )
        )

    if _is_two_part_proof_bundle(bundle):
        findings.extend(
            _validate_two_part_proof_contract(
                bundle,
                resolved_node=resolved_node,
                resolved_tier=resolved_tier,
                seed=seed,
            )
        )
        return findings

    params = bundle.seed_parameters or {}
    raw_retry = (
        getattr(bundle, "retry_working_spec", None)
        or (getattr(sr_spec, "retry_working_spec", None) if sr_spec is not None else None)
        or params.get("retry_working_spec")
    )
    has_explicit_retry = False
    if isinstance(raw_retry, Mapping):
        steps = raw_retry.get("steps") or raw_retry.get("rows") or []
        has_explicit_retry = isinstance(steps, list) and (
            len(steps) >= 2 or (len(steps) == 1 and raw_retry.get("min_rows") == 1)
        )
    elif isinstance(raw_retry, list):
        has_explicit_retry = len(raw_retry) >= 2

    if not has_explicit_retry or not _has_valid_retry_working_schema(bundle):
        findings.append(
            AuditFinding(
                node_id=resolved_node,
                tier=resolved_tier,
                guard="geometry_mandatory_retry_working_spec",
                seed=seed,
                detail=(
                    f"[{tid}] Geometry calculation task is missing an explicit retry_working_spec "
                    "(>= 2 steps starting with geometric equation + SA CAPS reason)."
                ),
                metric=f"{tid}:missing_retry_working_spec",
            )
        )

    return findings


# ---------------------------------------------------------------------------
# Wave 6 Phase 0 Permanent Regression Guards (5 Zero-LLM Deterministic Guards)
# ---------------------------------------------------------------------------

_RAW_MARKDOWN_BOLD_RE = re.compile(r"\*\*[^*\n]+\*\*")
_GRADE9_CAPS_FN_NOTATION_RE = re.compile(
    r"(?<![A-Za-z\\])\b[fgh]\s*\(\s*(?:[a-zA-Z]|-?\d+(?:[.,]\d+)?)\s*\)"
)
_GEOM_REASON_PAREN_STRIP_RE = re.compile(
    r"\([^()]*(?:\\angle|∠|\\text\{[^}]*(?:alt|corr|co-int|vert|opp|int|ext|str|isos|rect|sq|rhomb|kite|trap|para|sum|line|pt|point|rev|triangle|quad|gon|mid)[^}]*\})[^()]*\)"
)
_SINGLE_EQ_OR_AND_RE = re.compile(r"\\text\{\s*(?:or|and)\s*\}|\b(?:or|and)\b", re.IGNORECASE)
_SINGLE_EQ_CHAIN_RE = re.compile(
    r"(?:,\s*(?:so|therefore|thus|hence|giving|which\s+gives)\b|\bgives\b|\\Rightarrow|\\therefore|⇒|∴)",
    re.IGNORECASE,
)


def _strip_non_math_equals(text: str) -> str:
    """Remove HTML/XML markup attributes and non-equality relational operators before counting '='."""
    s = re.sub(r'[A-Za-z_][A-Za-z0-9_-]*\s*=\s*"[^"]*"', "", text)
    s = re.sub(r"[A-Za-z_][A-Za-z0-9_-]*\s*=\s*'[^']*'", "", s)
    s = re.sub(r"\\(?:neq|leq|geq|le|ge|equiv|approx|sim)\b", "", s)
    s = re.sub(r"(?:!=|<=|>=|==|=>|:=)", "", s)
    return s


def _iter_diagram_spec_labels(diagram_spec: Any) -> list[tuple[str, str]]:
    """Extract all user-visible text labels from a Cartesian, Solid, or Euclidean diagram_spec."""
    if not isinstance(diagram_spec, Mapping):
        return []
    out: list[tuple[str, str]] = []
    if isinstance(diagram_spec.get("altText"), str):
        out.append(("diagram_spec.altText", str(diagram_spec["altText"])))
    if isinstance(diagram_spec.get("caption"), str) and diagram_spec["caption"].strip():
        out.append(("diagram_spec.caption", str(diagram_spec["caption"])))
    for coll_name in (
        "lines",
        "points",
        "polygons",
        "vectors",
        "annotations",
        "captions",
        "angles",
        "segments",
        "labels",
    ):
        items = diagram_spec.get(coll_name)
        if not isinstance(items, list):
            continue
        for idx, item in enumerate(items):
            if not isinstance(item, Mapping):
                continue
            for key in ("label", "prefix", "text", "subText", "name"):
                val = item.get(key)
                if isinstance(val, str) and val.strip():
                    out.append((f"diagram_spec.{coll_name}[{idx}].{key}", val))
    return out


def check_mcq_letter_id_guard(
    bundle: GeneratedProblemBundle,
    *,
    twin_example: InteractiveWorkedExample | None = None,
    node_id: str | None = None,
    tier: int | None = None,
    seed: int | None = None,
) -> list[AuditFinding]:
    """Wave 6 Guard 1: Enforce contiguous single-letter A..F option IDs on all single_select_mcq items."""
    resolved_node = node_id if node_id is not None else bundle.node_id
    resolved_tier = f"KP{tier if tier is not None else bundle.cognitive_level}"
    findings: list[AuditFinding] = []

    if _is_mcq_bundle(bundle) and bundle.mc_options:
        ids = [str(o.option_id).strip() for o in bundle.mc_options]
        expected = [chr(65 + i) for i in range(len(ids))]
        if len(ids) > 6 or ids != expected or not all(_MCQ_LETTER_ID_RE.fullmatch(oid) for oid in ids):
            findings.append(
                AuditFinding(
                    node_id=resolved_node,
                    tier=resolved_tier,
                    guard="mcq_letter_id_guard",
                    seed=seed,
                    detail=(
                        f"single_select_mcq option_ids must be contiguous uppercase letters "
                        f"{expected} (matching ^[A-F]$); got {ids!r}"
                    ),
                    metric=f"option_ids={ids!r}",
                )
            )

    for ex_label, ex in (("worked_example", bundle.worked_example), ("twin_example", twin_example)):
        if ex is None:
            continue
        f_opts = getattr(ex, "faded_step_options", None)
        if f_opts:
            ids = [str(getattr(o, "option_id", "")).strip() for o in f_opts]
            expected = [chr(65 + i) for i in range(len(ids))]
            if len(ids) > 6 or ids != expected or not all(_MCQ_LETTER_ID_RE.fullmatch(oid) for oid in ids):
                findings.append(
                    AuditFinding(
                        node_id=resolved_node,
                        tier=resolved_tier,
                        guard="mcq_letter_id_guard",
                        seed=seed,
                        detail=(
                            f"{ex_label}.faded_step_options option_ids must be contiguous uppercase "
                            f"letters {expected} (matching ^[A-F]$); got {ids!r}"
                        ),
                        metric=f"{ex_label}:option_ids={ids!r}",
                    )
                )

    return findings


def check_mcq_end_to_end_grading_guard(
    bundle: GeneratedProblemBundle,
    *,
    twin_example: InteractiveWorkedExample | None = None,
    node_id: str | None = None,
    tier: int | None = None,
    seed: int | None = None,
) -> list[AuditFinding]:
    """Wave 6 Guard 2: Verify every MCQ option via the actual backend grade_submission path."""
    resolved_node = node_id if node_id is not None else bundle.node_id
    resolved_tier = f"KP{tier if tier is not None else bundle.cognitive_level}"
    findings: list[AuditFinding] = []

    if _is_mcq_bundle(bundle) and bundle.mc_options:
        grading_mode = GradingMode(bundle.grading_mode or GradingMode.SYMBOLIC_EXACT.value)
        correct_id = (bundle.correct_option_id or "").strip()
        mc_opts_dicts = [o.model_dump(mode="json") for o in bundle.mc_options]

        matched_correct = [
            o for o in bundle.mc_options if o.option_id.strip().upper() == correct_id.upper()
        ]
        if not matched_correct:
            findings.append(
                AuditFinding(
                    node_id=resolved_node,
                    tier=resolved_tier,
                    guard="mcq_end_to_end_grading_guard",
                    seed=seed,
                    detail=(
                        f"Declared correct_option_id {correct_id!r} not present in mc_options "
                        f"{[o.option_id for o in bundle.mc_options]!r}"
                    ),
                    metric=f"missing_correct_id={correct_id!r}",
                )
            )
        else:
            for opt in bundle.mc_options:
                is_declared_correct = opt.option_id.strip().upper() == correct_id.upper()
                # Test both option_id (canonical frontend payload) and label_sa_latex
                for probe_kind, probe_val in (
                    ("option_id", opt.option_id),
                    ("label", opt.label_sa_latex),
                ):
                    outcome = grade_submission(
                        raw_input=probe_val,
                        target_answers=bundle.canonical_expr_strings,
                        grading_mode=grading_mode,
                        required_form=bundle.required_ast_form,
                        rounding=bundle.rounding,
                        ui_input_type="single_select_mcq",
                        correct_option_id=bundle.correct_option_id,
                        mc_options=mc_opts_dicts,
                        part_grading_modes=bundle.part_grading_modes,
                        task_id=bundle.task_id,
                        seed_parameters=bundle.seed_parameters,
                        node_id=resolved_node,
                    )
                    if is_declared_correct and not outcome.is_correct:
                        findings.append(
                            AuditFinding(
                                node_id=resolved_node,
                                tier=resolved_tier,
                                guard="mcq_end_to_end_grading_guard",
                                seed=seed,
                                detail=(
                                    f"Correct MCQ option ({probe_kind}={probe_val!r}) graded False: "
                                    f"{outcome.detail_message}"
                                ),
                                metric=f"correct_rejected:{probe_kind}={probe_val!r}",
                            )
                        )
                    elif not is_declared_correct and outcome.is_correct:
                        findings.append(
                            AuditFinding(
                                node_id=resolved_node,
                                tier=resolved_tier,
                                guard="mcq_end_to_end_grading_guard",
                                seed=seed,
                                detail=(
                                    f"Distractor MCQ option ({probe_kind}={probe_val!r}) falsely graded True "
                                    f"(correct_option_id={correct_id!r})"
                                ),
                                metric=f"distractor_accepted:{probe_kind}={probe_val!r}",
                            )
                        )

    for ex_label, ex in (("worked_example", bundle.worked_example), ("twin_example", twin_example)):
        if ex is None:
            continue
        f_opts = getattr(ex, "faded_step_options", None)
        if not f_opts:
            continue
        canon = (ex.faded_step_canonical_answer or "").strip()
        for opt in f_opts:
            oid = str(opt.option_id).strip()
            lbl = str(opt.label_sa_latex).strip()
            is_correct_opt = (
                oid.upper() == canon.upper()
                or lbl.replace("$", "").strip().lower() == canon.replace("$", "").strip().lower()
            )
            outcome = grade_faded_step(
                oid,
                canon,
                faded_step_input_type="mcq",
                faded_step_options=f_opts,
            )
            if is_correct_opt and not outcome.is_correct:
                findings.append(
                    AuditFinding(
                        node_id=resolved_node,
                        tier=resolved_tier,
                        guard="mcq_end_to_end_grading_guard",
                        seed=seed,
                        detail=f"{ex_label}: Correct faded_step option {oid!r} graded False",
                        metric=f"{ex_label}:correct_rejected={oid!r}",
                    )
                )
            elif not is_correct_opt and outcome.is_correct:
                findings.append(
                    AuditFinding(
                        node_id=resolved_node,
                        tier=resolved_tier,
                        guard="mcq_end_to_end_grading_guard",
                        seed=seed,
                        detail=f"{ex_label}: Distractor faded_step option {oid!r} falsely graded True",
                        metric=f"{ex_label}:distractor_accepted={oid!r}",
                    )
                )

    return findings


def _check_line_single_equals(
    line: str,
    *,
    is_lesson_display_math: bool = False,
) -> str | None:
    """Return a violation reason if a worked/equation line contains more than one mathematical '='."""
    s = (line or "").strip()
    if not s:
        return None
    s_clean = _GEOM_REASON_PAREN_STRIP_RE.sub("", s)
    s_clean = _strip_non_math_equals(s_clean)
    if s_clean.count("=") <= 1:
        return None

    if is_lesson_display_math:
        inner = s_clean.strip("$").strip()
        if all(part.count("=") <= 1 for part in _SINGLE_EQ_OR_AND_RE.split(inner)):
            return None
        if not re.search(r"\d", inner) and inner.count("=") == 2 and (
            r"\frac" in inner or r"\dfrac" in inner
        ):
            return None
        return f"multiple '=' on display-math equation line: {s[:110]!r}"

    # 0. Exempt pure symbolic similar-triangle triple-ratio statements (e.g. AB/ED = BC/DF = AC/EF)
    #    that contain zero digits and exactly two '=' signs joining symbolic fractions.
    if (
        not re.search(r"\d", s_clean)
        and s_clean.count("=") == 2
        and (r"\frac" in s_clean or r"\dfrac" in s_clean)
    ):
        return None

    # 1. Single math span ($...$ or $$...$$) with >= 2 '=' signs (excluding 'A = 0 or B = 0' / 'A = x and B = y')
    for m in re.finditer(r"\$\$([\s\S]+?)\$\$|\$([^$]+)\$", s_clean):
        inner = m.group(1) if m.group(1) is not None else m.group(2)
        if not inner:
            continue
        for sub_clause in _SINGLE_EQ_OR_AND_RE.split(inner):
            if sub_clause.count("=") >= 2:
                return f"chained '=' inside single math expression: {m.group(0)[:100]!r}"

    # 2. Chained equation solving on a single line (e.g. 'm = (1 - 7)/(2 - (-2)), so m = -1,5.' or '7 = 3 + c, so c = 4.')
    if _SINGLE_EQ_CHAIN_RE.search(s_clean):
        parts = _SINGLE_EQ_CHAIN_RE.split(s_clean)
        eq_parts = [p for p in parts if "=" in p]
        if len(eq_parts) >= 2 and not re.search(r"\bLHS\b.*\bRHS\b", eq_parts[0], re.IGNORECASE):
            return f"chained equation solving on one line: {s[:110]!r}"

    # 3. Standalone equation line (no prose outside math spans) with >= 2 '=' signs
    non_math = re.sub(r"\$\$[\s\S]+?\$\$|\$[^$]+\$", "", s_clean).strip(" .;:,")
    if not non_math and not _SINGLE_EQ_OR_AND_RE.search(s_clean):
        return f"multiple '=' on standalone equation line: {s[:110]!r}"

    return None


def check_single_equals_per_line_guard(
    bundle: GeneratedProblemBundle,
    *,
    twin_example: InteractiveWorkedExample | None = None,
    node_id: str | None = None,
    tier: int | None = None,
    seed: int | None = None,
) -> list[AuditFinding]:
    """Wave 6 Guard 3 (bundle): Enforce strictly one mathematical '=' per line in worked solutions/examples."""
    resolved_node = node_id if node_id is not None else bundle.node_id
    resolved_tier = f"KP{tier if tier is not None else bundle.cognitive_level}"
    findings: list[AuditFinding] = []

    sources: list[tuple[str, str]] = []
    for idx, step in enumerate(bundle.solution_steps_sa_latex or []):
        sources.append((f"solution_steps_sa_latex[{idx}]", step))
    for ex_label, ex in (("worked_example", bundle.worked_example), ("twin_example", twin_example)):
        if ex is None:
            continue
        for idx, st in enumerate(ex.modelled_steps):
            sources.append((f"{ex_label}.modelled_steps[{idx}]", st.step_latex))
        for idx, nb in enumerate(ex.notebook_steps or []):
            sources.append((f"{ex_label}.notebook_steps[{idx}]", nb.step_latex))

    for field_name, raw_text in sources:
        for line in (raw_text or "").splitlines():
            reason = _check_line_single_equals(line, is_lesson_display_math=False)
            if reason:
                findings.append(
                    AuditFinding(
                        node_id=resolved_node,
                        tier=resolved_tier,
                        guard="single_equals_per_line_guard",
                        seed=seed,
                        detail=f"{field_name}: {reason}",
                        metric=f"{field_name}: {line.strip()[:100]!r}",
                    )
                )
    return findings


def check_lesson_md_single_equals_guard(node_id: str) -> list[AuditFinding]:
    """Wave 6 Guard 3 (lesson.md): Scan lesson.md display-math and worked-example lines for multi-'='."""
    lesson_path = _REPO_ROOT / "blueprints" / node_id / "lesson.md"
    if not lesson_path.exists():
        return []
    findings: list[AuditFinding] = []
    in_fence = False
    in_display = False
    in_watchout = False
    in_worked_section = False

    for lineno, raw_line in enumerate(lesson_path.read_text(encoding="utf-8").splitlines(), start=1):
        t = raw_line.strip()
        if t.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if t.startswith("## "):
            low_h = t.lower()
            in_watchout = (
                "watch out" in low_h or "common error" in low_h or "common mistake" in low_h
            )
            in_worked_section = "worked example" in low_h
            continue
        if in_watchout or t.startswith("|") or t.startswith("#"):
            continue
        if re.match(r"^\s*[-*]\s+\*\*Incorrect\b", t, re.IGNORECASE):
            continue
        if t == "$$":
            in_display = not in_display
            continue

        is_disp_line = in_display or (t.startswith("$$") and t.endswith("$$") and len(t) > 4)
        if is_disp_line:
            reason = _check_line_single_equals(t, is_lesson_display_math=True)
            if reason:
                findings.append(
                    AuditFinding(
                        node_id=node_id,
                        tier="Node",
                        guard="single_equals_per_line_guard",
                        detail=f"lesson.md:{lineno}: {reason}",
                        metric=f"lesson.md:{lineno}: {t[:100]!r}",
                    )
                )
        elif in_worked_section:
            # Inside Worked Example sections, flag chained equation steps on numbered/bulleted lines
            if re.match(r"^(?:\d+\.|[-*])\s+", t) and not re.match(r"^\s*[-*]\s+\*\*[^*]+:\*\*", t):
                reason = _check_line_single_equals(t, is_lesson_display_math=False)
                if reason:
                    findings.append(
                        AuditFinding(
                            node_id=node_id,
                            tier="Node",
                            guard="single_equals_per_line_guard",
                            detail=f"lesson.md:{lineno}: {reason}",
                            metric=f"lesson.md:{lineno}: {t[:100]!r}",
                        )
                    )
    return findings


def check_raw_markdown_leak_guard(
    bundle: GeneratedProblemBundle,
    *,
    twin_example: InteractiveWorkedExample | None = None,
    node_id: str | None = None,
    tier: int | None = None,
    seed: int | None = None,
) -> list[AuditFinding]:
    """Wave 6 Guard 4: Flag literal '**' bold Markdown in UI fields rendered as plain/KaTeX/SVG text."""
    resolved_node = node_id if node_id is not None else bundle.node_id
    resolved_tier = f"KP{tier if tier is not None else bundle.cognitive_level}"
    findings: list[AuditFinding] = []

    # Exact UI audit: EalPrompt (prompt_sa_latex), WorkedSolutionStepsCard (solution_steps_sa_latex),
    # MCQ option labels (SaLatexMath), Hint 1..4 drawer (socratic_steps), modelled step_latex,
    # faded_step_prompt_latex, faded choices/options, and SVG diagram_spec labels do NOT parse '**'.
    plain_or_katex_fields: list[tuple[str, str]] = [
        ("prompt_sa_latex", bundle.prompt_sa_latex or ""),
        *[
            (f"solution_steps_sa_latex[{i}]", s)
            for i, s in enumerate(bundle.solution_steps_sa_latex or [])
        ],
        *[
            (f"mc_options[{i}].label_sa_latex", o.label_sa_latex)
            for i, o in enumerate(bundle.mc_options or [])
        ],
        *[
            (f"socratic_steps[{i}].hint_sa_latex", s.hint_sa_latex)
            for i, s in enumerate(bundle.socratic_steps)
        ],
        *_iter_diagram_spec_labels(bundle.diagram_spec),
    ]
    for ex_label, ex in (("worked_example", bundle.worked_example), ("twin_example", twin_example)):
        if ex is None:
            continue
        plain_or_katex_fields.append((f"{ex_label}.faded_step_prompt_latex", ex.faded_step_prompt_latex or ""))
        for i, st in enumerate(ex.modelled_steps):
            plain_or_katex_fields.append((f"{ex_label}.modelled_steps[{i}].step_latex", st.step_latex or ""))
        for i, ch in enumerate(getattr(ex, "faded_step_choices", None) or []):
            plain_or_katex_fields.append((f"{ex_label}.faded_step_choices[{i}]", str(ch)))
        for i, opt in enumerate(getattr(ex, "faded_step_options", None) or []):
            plain_or_katex_fields.append((f"{ex_label}.faded_step_options[{i}].label_sa_latex", opt.label_sa_latex))
        for d_field, d_val in _iter_diagram_spec_labels(ex.diagram_spec):
            plain_or_katex_fields.append((f"{ex_label}.{d_field}", d_val))

    for field_name, text in plain_or_katex_fields:
        m = _RAW_MARKDOWN_BOLD_RE.search(text or "")
        if m:
            findings.append(
                AuditFinding(
                    node_id=resolved_node,
                    tier=resolved_tier,
                    guard="raw_markdown_leak_guard",
                    seed=seed,
                    detail=(
                        f"{field_name} contains unrendered Markdown bold {m.group(0)!r} "
                        f"which leaks literal '**' in the UI"
                    ),
                    metric=f"{field_name}: {m.group(0)!r}",
                )
            )
    return findings


def check_grade9_caps_function_notation_guard(
    bundle: GeneratedProblemBundle,
    *,
    twin_example: InteractiveWorkedExample | None = None,
    node_id: str | None = None,
    tier: int | None = None,
    seed: int | None = None,
) -> list[AuditFinding]:
    """Wave 6 Guard 5 (bundle): Block Grade 10 function notation f(x)/g(x)/h(x)/f(2) in gr9_* nodes."""
    resolved_node = node_id if node_id is not None else bundle.node_id
    if not resolved_node.startswith("gr9_"):
        return []
    resolved_tier = f"KP{tier if tier is not None else bundle.cognitive_level}"
    findings: list[AuditFinding] = []

    fields: list[tuple[str, str]] = [
        ("prompt_sa_latex", bundle.prompt_sa_latex or ""),
        *[
            (f"solution_steps_sa_latex[{i}]", s)
            for i, s in enumerate(bundle.solution_steps_sa_latex or [])
        ],
        *[
            (f"mc_options[{i}].label_sa_latex", o.label_sa_latex)
            for i, o in enumerate(bundle.mc_options or [])
        ],
        *[
            (f"socratic_steps[{i}].hint_sa_latex", s.hint_sa_latex)
            for i, s in enumerate(bundle.socratic_steps)
        ],
        *[
            (f"misconception_diagnostics[{k!r}]", v)
            for k, v in (bundle.misconception_diagnostics or {}).items()
        ],
        *_iter_diagram_spec_labels(bundle.diagram_spec),
    ]
    for ex_label, ex in (("worked_example", bundle.worked_example), ("twin_example", twin_example)):
        if ex is None:
            continue
        fields.append((f"{ex_label}.rule_summary_sa_latex", ex.rule_summary_sa_latex or ""))
        fields.append((f"{ex_label}.example_prompt_sa_latex", ex.example_prompt_sa_latex or ""))
        fields.append((f"{ex_label}.faded_step_prompt_latex", ex.faded_step_prompt_latex or ""))
        for i, st in enumerate(ex.modelled_steps):
            fields.append((f"{ex_label}.modelled_steps[{i}].step_latex", st.step_latex or ""))
            fields.append((f"{ex_label}.modelled_steps[{i}].explanation_short", st.explanation_short or ""))
        for d_field, d_val in _iter_diagram_spec_labels(ex.diagram_spec):
            fields.append((f"{ex_label}.{d_field}", d_val))

    for field_name, text in fields:
        m = _GRADE9_CAPS_FN_NOTATION_RE.search(text or "")
        if m:
            findings.append(
                AuditFinding(
                    node_id=resolved_node,
                    tier=resolved_tier,
                    guard="grade9_caps_function_notation_guard",
                    seed=seed,
                    detail=(
                        f"{field_name} uses Grade 10 function notation {m.group(0)!r} "
                        f"(use 'y = ...' or 'line f' instead in Grade 9 CAPS)"
                    ),
                    metric=f"{field_name}: {m.group(0)!r}",
                )
            )
    return findings


def check_lesson_md_grade9_function_notation_guard(node_id: str) -> list[AuditFinding]:
    """Wave 6 Guard 5 (lesson.md): Scan gr9_* lesson.md for Grade 10 function notation f(x)/g(x)/h(x)."""
    if not node_id.startswith("gr9_"):
        return []
    lesson_path = _REPO_ROOT / "blueprints" / node_id / "lesson.md"
    if not lesson_path.exists():
        return []
    findings: list[AuditFinding] = []
    in_fence = False
    for lineno, raw_line in enumerate(lesson_path.read_text(encoding="utf-8").splitlines(), start=1):
        t = raw_line.strip()
        if t.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = _GRADE9_CAPS_FN_NOTATION_RE.search(t)
        if m:
            findings.append(
                AuditFinding(
                    node_id=node_id,
                    tier="Node",
                    guard="grade9_caps_function_notation_guard",
                    detail=(
                        f"lesson.md:{lineno} uses Grade 10 function notation {m.group(0)!r} "
                        f"(use 'y = ...' or 'line f' instead in Grade 9 CAPS)"
                    ),
                    metric=f"lesson.md:{lineno}: {m.group(0)!r}",
                )
            )
    return findings


_SKETCH_ANGLO_DECIMAL_RE = re.compile(r"\d+\.\d+")
_SKETCH_ANGLO_COORD_RE = re.compile(r"\(\s*-?\d+\s*,\s*-?\d+\s*\)")


def _is_sketch_bundle(bundle: GeneratedProblemBundle) -> bool:
    return bool(
        bundle.response_type == "sketch_with_self_check"
        or bundle.ui_input_type == "sketch_with_self_check"
        or bundle.sketch_task is not None
    )


def _format_fraction_sa_plain(val: Any) -> str:
    """Format an exact Fraction without binary float drift using SA decimal commas if terminating."""
    from decimal import Decimal
    from fractions import Fraction

    frac = val if isinstance(val, Fraction) else Fraction(val)
    if frac.denominator == 1:
        return str(frac.numerator)
    if frac.denominator in (2, 4, 5, 8, 10, 20, 25, 50, 100):
        dec_val = (Decimal(frac.numerator) / Decimal(frac.denominator)).normalize()
        return format(dec_val, "f").replace(".", ",")
    return f"{frac.numerator}/{frac.denominator}"


def check_sketch_no_pre_submit_spoiler_guard(
    bundle: GeneratedProblemBundle,
    *,
    node_id: str | None = None,
    tier: int | None = None,
    seed: int | None = None,
) -> list[AuditFinding]:
    """Wave 6 Phase 2A Guard 1: Enforce strict pre-submit spoiler gate on Option B sketching bundles."""
    if not _is_sketch_bundle(bundle):
        return []
    resolved_node = node_id if node_id is not None else bundle.node_id
    resolved_tier = f"KP{tier if tier is not None else bundle.cognitive_level}"
    findings: list[AuditFinding] = []

    if bundle.response_type != "sketch_with_self_check":
        findings.append(
            AuditFinding(
                node_id=resolved_node,
                tier=resolved_tier,
                guard="sketch_no_pre_submit_spoiler_guard",
                seed=seed,
                detail=f"Sketch bundle must set response_type='sketch_with_self_check', got {bundle.response_type!r}",
            )
        )
    if bundle.sketch_task is None:
        findings.append(
            AuditFinding(
                node_id=resolved_node,
                tier=resolved_tier,
                guard="sketch_no_pre_submit_spoiler_guard",
                seed=seed,
                detail="Sketch bundle is missing server-side sketch_task",
            )
        )
        return findings

    if bundle.diagram_spec is not None:
        findings.append(
            AuditFinding(
                node_id=resolved_node,
                tier=resolved_tier,
                guard="sketch_no_pre_submit_spoiler_guard",
                seed=seed,
                detail="Pre-submit bundle.diagram_spec must be None on sketch_with_self_check tasks",
            )
        )

    # Simulate client-safe /next projection and verify zero server-only fields leak
    client_prompt_dict = bundle.sketch_task.to_client_prompt().model_dump(mode="json")
    forbidden_top = {"solution_visual_spec", "server_line_equations", "self_check_items"}
    leaked_top = forbidden_top.intersection(client_prompt_dict.keys())
    if leaked_top:
        findings.append(
            AuditFinding(
                node_id=resolved_node,
                tier=resolved_tier,
                guard="sketch_no_pre_submit_spoiler_guard",
                seed=seed,
                detail=f"Pre-submit sketch_prompt leaked server-only keys: {sorted(leaked_top)}",
            )
        )
    forbidden_anchor = {"canonical_x", "canonical_y", "error_hint_sa_latex", "rule"}
    for idx, anchor_dict in enumerate(client_prompt_dict.get("anchors") or []):
        leaked_anchor = forbidden_anchor.intersection(anchor_dict.keys())
        if leaked_anchor:
            findings.append(
                AuditFinding(
                    node_id=resolved_node,
                    tier=resolved_tier,
                    guard="sketch_no_pre_submit_spoiler_guard",
                    seed=seed,
                    detail=f"Pre-submit sketch_prompt.anchors[{idx}] leaked keys: {sorted(leaked_anchor)}",
                )
            )

    # Confirm valid non-empty server-side solution_visual_spec
    from generators.grade9._cartesian_layout import validate_cartesian_spec

    sol_spec = bundle.sketch_task.solution_visual_spec
    if not isinstance(sol_spec, dict) or sol_spec.get("kind") != "cartesian":
        findings.append(
            AuditFinding(
                node_id=resolved_node,
                tier=resolved_tier,
                guard="sketch_no_pre_submit_spoiler_guard",
                seed=seed,
                detail="Server-side solution_visual_spec must be a valid kind='cartesian' spec",
            )
        )
    else:
        spec_errs = validate_cartesian_spec(sol_spec)
        if spec_errs:
            findings.append(
                AuditFinding(
                    node_id=resolved_node,
                    tier=resolved_tier,
                    guard="sketch_no_pre_submit_spoiler_guard",
                    seed=seed,
                    detail=f"Server-side solution_visual_spec failed validation: {spec_errs}",
                )
            )
        if not sol_spec.get("lines"):
            findings.append(
                AuditFinding(
                    node_id=resolved_node,
                    tier=resolved_tier,
                    guard="sketch_no_pre_submit_spoiler_guard",
                    seed=seed,
                    detail="Server-side solution_visual_spec must plot at least one line",
                )
            )

    # Confirm pre-submit text and error hints never leak the canonical (x ; y) coordinate
    spoiler_surfaces: list[tuple[str, str]] = [
        ("prompt_sa_latex", bundle.prompt_sa_latex or ""),
        *[
            (f"anchors[{i}].label_sa_latex", a.label_sa_latex)
            for i, a in enumerate(bundle.sketch_task.anchors)
        ],
        *[
            (f"anchors[{i}].error_hint_sa_latex", a.error_hint_sa_latex)
            for i, a in enumerate(bundle.sketch_task.anchors)
        ],
    ]
    if bundle.socratic_steps:
        spoiler_surfaces.append(("socratic_steps[0].hint_sa_latex", bundle.socratic_steps[0].hint_sa_latex))

    for anchor in bundle.sketch_task.anchors:
        cx_s = anchor.canonical_x.strip()
        cy_s = anchor.canonical_y.strip()
        cx_tex = cx_s.replace(",", "{,}")
        cy_tex = cy_s.replace(",", "{,}")
        needle_variants = {
            f"({cx_s} ; {cy_s})",
            f"({cx_s}; {cy_s})",
            f"({cx_s};{cy_s})",
            f"({cx_tex}\\ ;\\ {cy_tex})",
        }
        for surface_name, surface_text in spoiler_surfaces:
            for needle in needle_variants:
                if needle in surface_text:
                    findings.append(
                        AuditFinding(
                            node_id=resolved_node,
                            tier=resolved_tier,
                            guard="sketch_no_pre_submit_spoiler_guard",
                            seed=seed,
                            detail=f"{surface_name} leaks canonical anchor coordinate {needle!r}",
                        )
                    )
                    break

    return findings


def check_sketch_anchor_grading_guard(
    bundle: GeneratedProblemBundle,
    *,
    node_id: str | None = None,
    tier: int | None = None,
    seed: int | None = None,
) -> list[AuditFinding]:
    """Wave 6 Phase 2A Guard 2: Verify real anchor grader accepts canonical and rejects bad mutations."""
    if not _is_sketch_bundle(bundle) or bundle.sketch_task is None:
        return []
    resolved_node = node_id if node_id is not None else bundle.node_id
    resolved_tier = f"KP{tier if tier is not None else bundle.cognitive_level}"
    findings: list[AuditFinding] = []
    task = bundle.sketch_task

    canonical_answers = [
        {"anchor_id": a.anchor_id, "x": a.canonical_x, "y": a.canonical_y}
        for a in task.anchors
    ]
    pass_res = grade_sketch_anchors(task, anchor_answers=canonical_answers)
    if not pass_res.is_correct:
        findings.append(
            AuditFinding(
                node_id=resolved_node,
                tier=resolved_tier,
                guard="sketch_anchor_grading_guard",
                seed=seed,
                detail=f"Canonical anchors failed grading: {pass_res.feedback_sa_latex}",
            )
        )

    parsed_lines = [
        coeffs
        for eq in task.server_line_equations
        if (coeffs := _parse_linear_equation_exact(eq)) is not None
    ]
    primary_line = parsed_lines[0] if parsed_lines else None
    is_vertical_primary = primary_line is not None and primary_line[1] == 0

    for idx, anchor in enumerate(task.anchors):
        cx = _parse_sketch_anchor_scalar(anchor.canonical_x)
        cy = _parse_sketch_anchor_scalar(anchor.canonical_y)
        if cx is None or cy is None:
            findings.append(
                AuditFinding(
                    node_id=resolved_node,
                    tier=resolved_tier,
                    guard="sketch_anchor_grading_guard",
                    seed=seed,
                    detail=f"Anchor {anchor.anchor_id!r} has unparseable canonical coords ({anchor.canonical_x!r}, {anchor.canonical_y!r})",
                )
            )
            continue

        # 1. Swapped (y ; x) mutation when cx != cy
        if cx != cy:
            swapped = [dict(a) for a in canonical_answers]
            swapped[idx]["x"] = anchor.canonical_y
            swapped[idx]["y"] = anchor.canonical_x
            swap_res = grade_sketch_anchors(task, anchor_answers=swapped)
            if swap_res.is_correct:
                findings.append(
                    AuditFinding(
                        node_id=resolved_node,
                        tier=resolved_tier,
                        guard="sketch_anchor_grading_guard",
                        seed=seed,
                        detail=f"Swapped (y ; x) on anchor {anchor.anchor_id!r} was falsely accepted",
                    )
                )
            elif anchor.rule == "exact_coordinate":
                a_res = next((r for r in swap_res.anchor_results if r.anchor_id == anchor.anchor_id), None)
                if a_res is None or a_res.misconception_code != "COORDINATE_SWAP":
                    findings.append(
                        AuditFinding(
                            node_id=resolved_node,
                            tier=resolved_tier,
                            guard="sketch_anchor_grading_guard",
                            seed=seed,
                            detail=(
                                f"Swapped (y ; x) on exact_coordinate anchor {anchor.anchor_id!r} "
                                f"did not return COORDINATE_SWAP (got {getattr(a_res, 'misconception_code', None)!r})"
                            ),
                        )
                    )

        # 2. Off-by-one mutation (shift x for vertical lines, y for non-vertical lines)
        off_by_one = [dict(a) for a in canonical_answers]
        if is_vertical_primary:
            off_by_one[idx]["x"] = _format_fraction_sa_plain(cx + 1)
        else:
            off_by_one[idx]["y"] = _format_fraction_sa_plain(cy + 1)
        off_res = grade_sketch_anchors(task, anchor_answers=off_by_one)
        if off_res.is_correct:
            findings.append(
                AuditFinding(
                    node_id=resolved_node,
                    tier=resolved_tier,
                    guard="sketch_anchor_grading_guard",
                    seed=seed,
                    detail=f"Off-by-one mutation on anchor {anchor.anchor_id!r} was falsely accepted",
                )
            )

        # 3. Wrong-sign mutation
        wrong_sign = [dict(a) for a in canonical_answers]
        mutated_sign = False
        if not is_vertical_primary and cy != 0:
            wrong_sign[idx]["y"] = _format_fraction_sa_plain(-cy)
            mutated_sign = True
        elif cx != 0:
            wrong_sign[idx]["x"] = _format_fraction_sa_plain(-cx)
            mutated_sign = True
        if mutated_sign:
            sign_res = grade_sketch_anchors(task, anchor_answers=wrong_sign)
            if sign_res.is_correct:
                findings.append(
                    AuditFinding(
                        node_id=resolved_node,
                        tier=resolved_tier,
                        guard="sketch_anchor_grading_guard",
                        seed=seed,
                        detail=f"Wrong-sign mutation on anchor {anchor.anchor_id!r} was falsely accepted",
                    )
                )

    # 4. Duplicate points mutation for on_line_distinct
    if len(task.anchors) == 2 and any(a.rule == "on_line_distinct" for a in task.anchors):
        dup_answers = [
            {"anchor_id": task.anchors[0].anchor_id, "x": task.anchors[0].canonical_x, "y": task.anchors[0].canonical_y},
            {"anchor_id": task.anchors[1].anchor_id, "x": task.anchors[0].canonical_x, "y": task.anchors[0].canonical_y},
        ]
        dup_res = grade_sketch_anchors(task, anchor_answers=dup_answers)
        if dup_res.is_correct or dup_res.misconception_code != "DUPLICATE_POINT":
            findings.append(
                AuditFinding(
                    node_id=resolved_node,
                    tier=resolved_tier,
                    guard="sketch_anchor_grading_guard",
                    seed=seed,
                    detail=(
                        f"Duplicate points on on_line_distinct were not rejected with DUPLICATE_POINT "
                        f"(is_correct={dup_res.is_correct}, code={dup_res.misconception_code!r})"
                    ),
                )
            )

    return findings


def check_sketch_self_check_guard(
    bundle: GeneratedProblemBundle,
    *,
    node_id: str | None = None,
    tier: int | None = None,
    seed: int | None = None,
) -> list[AuditFinding]:
    """Wave 6 Phase 2A Guard 3: Enforce 3 unique self-check items & strict SA CAPS formatting."""
    if not _is_sketch_bundle(bundle) or bundle.sketch_task is None:
        return []
    resolved_node = node_id if node_id is not None else bundle.node_id
    resolved_tier = f"KP{tier if tier is not None else bundle.cognitive_level}"
    findings: list[AuditFinding] = []
    task = bundle.sketch_task

    if len(task.self_check_items) != 3:
        findings.append(
            AuditFinding(
                node_id=resolved_node,
                tier=resolved_tier,
                guard="sketch_self_check_guard",
                seed=seed,
                detail=f"Expected exactly 3 self_check_items, got {len(task.self_check_items)}",
            )
        )
    check_ids = [item.check_id.strip() for item in task.self_check_items]
    check_labels = [item.label_sa_latex.strip() for item in task.self_check_items]
    if len(set(check_ids)) != len(check_ids) or any(not cid for cid in check_ids):
        findings.append(
            AuditFinding(
                node_id=resolved_node,
                tier=resolved_tier,
                guard="sketch_self_check_guard",
                seed=seed,
                detail=f"self_check_items must have 3 unique non-empty check_ids, got {check_ids!r}",
            )
        )
    if len(set(check_labels)) != len(check_labels) or any(not lbl for lbl in check_labels):
        findings.append(
            AuditFinding(
                node_id=resolved_node,
                tier=resolved_tier,
                guard="sketch_self_check_guard",
                seed=seed,
                detail="self_check_items must have 3 unique non-empty label_sa_latex strings",
            )
        )

    text_fields: list[tuple[str, str]] = [
        *[
            (f"sketch_task.anchors[{i}].label_sa_latex", a.label_sa_latex)
            for i, a in enumerate(task.anchors)
        ],
        *[
            (f"sketch_task.anchors[{i}].error_hint_sa_latex", a.error_hint_sa_latex)
            for i, a in enumerate(task.anchors)
        ],
        *[
            (f"sketch_task.self_check_items[{i}].label_sa_latex", item.label_sa_latex)
            for i, item in enumerate(task.self_check_items)
        ],
        *_iter_diagram_spec_labels(task.solution_visual_spec),
    ]

    for field_name, text in text_fields:
        if _RAW_MARKDOWN_BOLD_RE.search(text or ""):
            findings.append(
                AuditFinding(
                    node_id=resolved_node,
                    tier=resolved_tier,
                    guard="sketch_self_check_guard",
                    seed=seed,
                    detail=f"{field_name} contains raw '**' Markdown bold: {text!r}",
                )
            )
        if resolved_node.startswith("gr9_") and _GRADE9_CAPS_FN_NOTATION_RE.search(text or ""):
            findings.append(
                AuditFinding(
                    node_id=resolved_node,
                    tier=resolved_tier,
                    guard="sketch_self_check_guard",
                    seed=seed,
                    detail=f"{field_name} uses forbidden Grade 10 function notation f(x)/g(x): {text!r}",
                )
            )
        if (text or "").count("$") % 2 != 0:
            findings.append(
                AuditFinding(
                    node_id=resolved_node,
                    tier=resolved_tier,
                    guard="sketch_self_check_guard",
                    seed=seed,
                    detail=f"{field_name} has unbalanced '$' delimiters: {text!r}",
                )
            )
        for line in (text or "").splitlines():
            eq_reason = _check_line_single_equals(line, is_lesson_display_math=False)
            if eq_reason:
                findings.append(
                    AuditFinding(
                        node_id=resolved_node,
                        tier=resolved_tier,
                        guard="sketch_self_check_guard",
                        seed=seed,
                        detail=f"{field_name} violates single '=' per line: {eq_reason}",
                    )
                )
        if _SKETCH_ANGLO_DECIMAL_RE.search(text or ""):
            findings.append(
                AuditFinding(
                    node_id=resolved_node,
                    tier=resolved_tier,
                    guard="sketch_self_check_guard",
                    seed=seed,
                    detail=f"{field_name} contains Anglo decimal point instead of SA comma: {text!r}",
                )
            )
        if _SKETCH_ANGLO_COORD_RE.search(text or ""):
            findings.append(
                AuditFinding(
                    node_id=resolved_node,
                    tier=resolved_tier,
                    guard="sketch_self_check_guard",
                    seed=seed,
                    detail=f"{field_name} contains Anglo comma coordinate instead of SA semicolon (x ; y): {text!r}",
                )
            )

    return findings


def audit_node(node_id: str, seeds_per_kp: int = 50) -> NodeAuditResult:
    """Run all 9 Math Academy Quality Gates and 7 Layer 1 Guards without aborting early."""
    node = SimpleNamespace(id=node_id)
    result = NodeAuditResult(node_id=node_id, seeds_per_kp=seeds_per_kp)
    node_spec: dict[str, Any] | None = None
    sampled_for_alignment: list[
        tuple[int, int, GeneratedProblemBundle, InteractiveWorkedExample | None]
    ] = []

    def _add(tier: str, guard: str, detail: str, *, seed: int | None = None, metric: str = "") -> None:
        result.findings.append(
            AuditFinding(
                node_id=node_id,
                tier=tier,
                guard=guard,
                detail=detail,
                seed=seed,
                metric=metric or detail,
            )
        )

    # Enforce locked mastery rules and SA CAPS ROUND_HALF_UP upfront for spec-backed nodes.
    if has_node_spec(node_id):
        try:
            node_spec = load_node_spec(node_id)
        except Exception as exc:
            _add("Node", "spec_load_error", str(exc))
        try:
            policy = get_mastery_policy_for_node(node_id)
            if policy is None:
                _add("Node", "locked_mastery_policy", f"[{node_id}] Failed to resolve locked MasteryPolicy")
            else:
                validate_locked_mastery_rules(
                    working_mode=policy.working_mode,
                    mastery_streak_required=policy.mastery_streak_required,
                    streak_reset_policy=policy.streak_reset_policy,
                    node_id=node_id,
                )
        except Exception as exc:
            _add("Node", "locked_mastery_policy", str(exc))
        result.findings.extend(check_round_half_up_guard(node_id))
        result.findings.extend(check_caps_reason_bank_parallelogram_notation(node_id))
    result.findings.extend(check_lesson_md_single_equals_guard(node_id))
    result.findings.extend(check_lesson_md_grade9_function_notation_guard(node_id))

    for kp in (1, 2, 3, 4):
        tier_label = f"KP{kp}"
        tier_bundles: list[GeneratedProblemBundle] = []
        tier_prompts: list[str] = []

        for seed in range(1, seeds_per_kp + 1):
            try:
                bundle = generate_problem_for_node(
                    node, cognitive_level=kp, seed=seed, is_placement_mc=False
                )
            except Exception as exc:
                _add(tier_label, "generation_error", f"Generator raised {type(exc).__name__}: {exc}", seed=seed)
                continue

            tier_bundles.append(bundle)
            tier_prompts.append(bundle.prompt_sa_latex)

            # Verify locked mastery metadata when attached to the bundle.
            if bundle.working_mode is not None:
                try:
                    validate_locked_mastery_rules(
                        working_mode=bundle.working_mode,
                        mastery_streak_required=int(bundle.mastery_streak_required or 0),
                        streak_reset_policy=str(bundle.streak_reset_policy or ""),
                        node_id=node_id,
                    )
                except Exception as exc:
                    _add(tier_label, "locked_mastery_policy", str(exc), seed=seed)

            # Gate 1 & Guard 4: Worked Example & Twin Example Faded-Step Verification
            we = bundle.worked_example
            we_errors = validate_worked_example_faded_step(we, label="worked_example")
            for err in we_errors:
                guard_name = (
                    "rule10_set_notation_spoiler"
                    if err.startswith("[rule10_set_notation_spoiler]")
                    else "worked_example_faded_step"
                )
                _add(tier_label, guard_name, err, seed=seed)

            try:
                twin_we = _notebook_extras(node, bundle, seed).get("twin_example")
            except Exception as exc:
                twin_we = None
                _add(tier_label, "twin_example_generation", f"Failed to build twin example: {exc}", seed=seed)

            twin_errors = validate_worked_example_faded_step(twin_we, label="twin_example")
            for err in twin_errors:
                guard_name = (
                    "rule10_set_notation_spoiler"
                    if err.startswith("[rule10_set_notation_spoiler]")
                    else "twin_example_faded_step"
                )
                _add(tier_label, guard_name, err, seed=seed)

            sampled_for_alignment.append((kp, seed, bundle, twin_we))

            # Guard 2: Faded-Step Input Guard
            result.findings.extend(
                check_faded_step_input_guard(
                    we, node_id=node_id, tier=kp, seed=seed, label="worked_example"
                )
            )
            result.findings.extend(
                check_faded_step_input_guard(
                    twin_we, node_id=node_id, tier=kp, seed=seed, label="twin_example"
                )
            )

            # Guard 3: Generic Step Label Ban
            result.findings.extend(
                check_generic_step_labels(
                    bundle,
                    twin_example=twin_we,
                    node_id=node_id,
                    tier=kp,
                    seed=seed,
                )
            )

            # Guard 8 (Wave 5 Geometry-Gated): diagram_spec, active_highlight_ids, vertex clashes, CAPS reasons
            result.findings.extend(
                check_geometry_contract_guard(
                    bundle,
                    twin_example=twin_we,
                    node_id=node_id,
                    tier=kp,
                    seed=seed,
                )
            )
            # Phase 0 Guards 2–6 (Wave 5 Geometry-Gated): Option B arcs, diagonal labels, strict '°', '∥gram', Retry/Multi-path
            result.findings.extend(
                check_geometry_unequal_angle_arcs(
                    bundle,
                    twin_example=twin_we,
                    node_id=node_id,
                    tier=kp,
                    seed=seed,
                )
            )
            result.findings.extend(
                check_geometry_diagonal_label_placement(
                    bundle,
                    twin_example=twin_we,
                    node_id=node_id,
                    tier=kp,
                    seed=seed,
                )
            )
            result.findings.extend(
                check_geometry_degree_symbol_grading(
                    bundle,
                    node_id=node_id,
                    tier=kp,
                    seed=seed,
                )
            )
            result.findings.extend(
                check_geometry_parallelogram_notation(
                    bundle,
                    twin_example=twin_we,
                    node_id=node_id,
                    tier=kp,
                    seed=seed,
                )
            )
            result.findings.extend(
                check_geometry_retry_and_multipath_contract(
                    bundle,
                    node_id=node_id,
                    tier=kp,
                    seed=seed,
                )
            )
            result.findings.extend(
                check_geometry_mandatory_reason_contract(
                    bundle,
                    node_id=node_id,
                    tier=kp,
                    seed=seed,
                )
            )

            # Wave 6 Phase 0 Permanent Regression Guards (1-5)
            result.findings.extend(
                check_mcq_letter_id_guard(
                    bundle,
                    twin_example=twin_we,
                    node_id=node_id,
                    tier=kp,
                    seed=seed,
                )
            )
            result.findings.extend(
                check_mcq_end_to_end_grading_guard(
                    bundle,
                    twin_example=twin_we,
                    node_id=node_id,
                    tier=kp,
                    seed=seed,
                )
            )
            result.findings.extend(
                check_single_equals_per_line_guard(
                    bundle,
                    twin_example=twin_we,
                    node_id=node_id,
                    tier=kp,
                    seed=seed,
                )
            )
            result.findings.extend(
                check_raw_markdown_leak_guard(
                    bundle,
                    twin_example=twin_we,
                    node_id=node_id,
                    tier=kp,
                    seed=seed,
                )
            )
            result.findings.extend(
                check_grade9_caps_function_notation_guard(
                    bundle,
                    twin_example=twin_we,
                    node_id=node_id,
                    tier=kp,
                    seed=seed,
                )
            )

            # Wave 6 Phase 2A Permanent Sketching Regression Guards (1-3)
            result.findings.extend(
                check_sketch_no_pre_submit_spoiler_guard(
                    bundle,
                    node_id=node_id,
                    tier=kp,
                    seed=seed,
                )
            )
            result.findings.extend(
                check_sketch_anchor_grading_guard(
                    bundle,
                    node_id=node_id,
                    tier=kp,
                    seed=seed,
                )
            )
            result.findings.extend(
                check_sketch_self_check_guard(
                    bundle,
                    node_id=node_id,
                    tier=kp,
                    seed=seed,
                )
            )

            # Gate 2: Four Unique Multiple-Choice Options & Valid Correct Option ID
            labels: list[str] = []
            if not bundle.mc_options or len(bundle.mc_options) != 4:
                _add(
                    tier_label,
                    "mc_options_structure",
                    f"Expected 4 mc_options, got {len(bundle.mc_options or [])}",
                    seed=seed,
                )
            else:
                labels = [o.label_sa_latex for o in bundle.mc_options]
                if len(set(labels)) != 4:
                    _add(
                        tier_label,
                        "mc_options_duplicate",
                        f"Duplicate MC distractors: {labels}",
                        seed=seed,
                    )
                option_ids = {o.option_id for o in bundle.mc_options}
                if bundle.correct_option_id not in option_ids:
                    _add(
                        tier_label,
                        "mc_correct_option_id",
                        f"Invalid correct_option_id {bundle.correct_option_id!r} not in {option_ids}",
                        seed=seed,
                    )

            # Gate 3: Balanced Inline Math Delimiters & Zero Unresolved Placeholders
            all_strings = [
                bundle.prompt_sa_latex,
                *labels,
                *[s.hint_sa_latex for s in bundle.socratic_steps],
                *(bundle.solution_steps_sa_latex or []),
                *(bundle.variable_ledger or []),
                *list(bundle.misconception_diagnostics.values()),
            ]
            if we is not None:
                all_strings.extend(
                    [
                        we.rule_summary_sa_latex,
                        we.example_prompt_sa_latex,
                        we.faded_step_prompt_latex,
                        *[s.step_latex for s in we.modelled_steps],
                        *[s.explanation_short for s in we.modelled_steps],
                    ]
                )
            for text in all_strings:
                if text.count("$") % 2 != 0:
                    _add(
                        tier_label,
                        "latex_delimiter_balance",
                        f"Unbalanced '$' delimiters in: {text}",
                        seed=seed,
                    )
                if has_unresolved_placeholders(text):
                    _add(
                        tier_label,
                        "unresolved_placeholder",
                        f"Unresolved [[param]] placeholder in: {text}",
                        seed=seed,
                    )

            # Gate 4: Canonical Answer Must Grade as Correct and Never Trigger a Misconception
            grading_mode = GradingMode(bundle.grading_mode or GradingMode.SYMBOLIC_EXACT.value)
            ui_input_type = bundle.ui_input_type or "math_input"
            target_exprs: tuple[Any, ...] = ()

            if (
                grading_mode == GradingMode.SYMBOLIC_EXACT
                and ui_input_type == "math_input"
                and not any("=" in str(c) for c in bundle.canonical_expr_strings)
                and not is_geometry_angle_math_task(
                    bundle.canonical_expr_strings,
                    task_id=bundle.task_id,
                    seed_parameters=bundle.seed_parameters,
                )
            ):
                try:
                    target_parse = parse_sa_input(
                        "; ".join(bundle.canonical_expr_strings),
                        expected_arity=bundle.expected_arity,
                        expect_integer=bundle.expect_integer,
                    )
                    target_exprs = target_parse.parsed_items or ()
                    # Only remove '*' when followed by a letter or '(', preserving '3,5*10^4'.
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
                    if guard_err is not None:
                        _add(
                            tier_label,
                            "canonical_raw_guard",
                            f"Canonical answer {user_readable_canonical!r} failed raw structural guard: {guard_err.detail_message}",
                            seed=seed,
                        )
                    outcome = verify_symbolic_equivalence(
                        user_exprs=user_parse.parsed_items or (),
                        target_exprs=target_exprs,
                        required_form=bundle.required_ast_form,
                    )
                    if not outcome.is_correct:
                        _add(
                            tier_label,
                            "canonical_self_grading",
                            f"Canonical answer {user_readable_canonical!r} failed grading: {outcome.detail_message}",
                            seed=seed,
                        )
                    if outcome.reason == "TIMEOUT":
                        _add(
                            tier_label,
                            "sympy_timeout",
                            "SymPy verification timed out",
                            seed=seed,
                        )
                    if user_parse.parsed_items:
                        false_positive_misc = match_student_misconception(
                            user_parse.parsed_items[0], bundle.misconception_diagnostics
                        )
                        if false_positive_misc is not None:
                            _add(
                                tier_label,
                                "canonical_misconception_collision",
                                f"Canonical answer {user_readable_canonical!r} collided with misconception: {false_positive_misc}",
                                seed=seed,
                            )
                    if bundle.trap_diagnostics_spec:
                        trap_hit = evaluate_trap_diagnostics(
                            bundle.trap_diagnostics_spec,
                            task_id=bundle.task_id,
                            raw_input=user_readable_canonical,
                            seed_parameters=bundle.seed_parameters,
                            strict=True,
                        )
                        if trap_hit is not None:
                            _add(
                                tier_label,
                                "canonical_trap_collision",
                                f"Canonical answer {user_readable_canonical!r} triggered trap_diagnostics: {trap_hit}",
                                seed=seed,
                            )
                except Exception as exc:
                    _add(
                        tier_label,
                        "canonical_self_grading",
                        f"Symbolic grading raised {type(exc).__name__}: {exc}",
                        seed=seed,
                    )
            else:
                if grading_mode == GradingMode.GEOMETRY_STATEMENT_REASON:
                    if len(bundle.canonical_expr_strings) == 1:
                        canonical_joined = bundle.canonical_expr_strings[0]
                    else:
                        import json as _json

                        parsed_canon_rows = parse_statement_reason_rows(
                            bundle.canonical_expr_strings
                        )
                        canonical_joined = (
                            _json.dumps(parsed_canon_rows, ensure_ascii=False)
                            if parsed_canon_rows is not None
                            else "; ".join(bundle.canonical_expr_strings)
                        )
                elif ui_input_type == "sketch_with_self_check":
                    canonical_joined = " | ".join(bundle.canonical_expr_strings)
                else:
                    canonical_joined = "; ".join(bundle.canonical_expr_strings)
                try:
                    outcome = grade_submission(
                        raw_input=canonical_joined,
                        target_answers=bundle.canonical_expr_strings,
                        grading_mode=grading_mode,
                        required_form=bundle.required_ast_form,
                        rounding=bundle.rounding,
                        ui_input_type=ui_input_type,
                        correct_option_id=bundle.correct_option_id,
                        mc_options=[o.model_dump(mode="json") for o in bundle.mc_options]
                        if bundle.mc_options
                        else None,
                        part_grading_modes=bundle.part_grading_modes,
                        task_id=bundle.task_id,
                        seed_parameters=bundle.seed_parameters,
                        statement_reason_spec=bundle.statement_reason_spec,
                        sketch_task=bundle.sketch_task,
                    )
                    if not outcome.is_correct:
                        _add(
                            tier_label,
                            "canonical_self_grading",
                            f"Canonical answer {canonical_joined!r} ({grading_mode.value}) failed grading: {outcome.detail_message}",
                            seed=seed,
                        )
                    if canonical_joined in bundle.misconception_diagnostics:
                        _add(
                            tier_label,
                            "canonical_misconception_collision",
                            f"Canonical answer {canonical_joined!r} collided with misconception_diagnostics key",
                            seed=seed,
                        )
                    if bundle.trap_diagnostics_spec:
                        trap_hit = evaluate_trap_diagnostics(
                            bundle.trap_diagnostics_spec,
                            task_id=bundle.task_id,
                            raw_input=canonical_joined,
                            seed_parameters=bundle.seed_parameters,
                            strict=True,
                        )
                        if trap_hit is not None:
                            _add(
                                tier_label,
                                "canonical_trap_collision",
                                f"Canonical answer {canonical_joined!r} triggered trap_diagnostics: {trap_hit}",
                                seed=seed,
                            )
                except Exception as exc:
                    _add(
                        tier_label,
                        "canonical_self_grading",
                        f"Grading raised {type(exc).__name__}: {exc}",
                        seed=seed,
                    )

            # Gate 5: Unsimplified Prompt Expression Must Be Rejected by Stage 2 AST Form
            math_segments = re.findall(r"\$([^$]+)\$", bundle.prompt_sa_latex)
            if len(math_segments) < 1:
                _add(
                    tier_label,
                    "prompt_math_segment",
                    "prompt_sa_latex must contain at least one $...$ math block",
                    seed=seed,
                )
            elif (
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
                    if unsimp_parse and unsimp_parse.parsed_items and target_exprs:
                        unsimp_outcome = verify_symbolic_equivalence(
                            user_exprs=unsimp_parse.parsed_items,
                            target_exprs=target_exprs,
                            required_form=bundle.required_ast_form,
                        )
                        if unsimp_outcome.is_correct:
                            _add(
                                tier_label,
                                "unsimplified_prompt_accepted",
                                f"Unsimplified prompt {raw_prompt_expr!r} was falsely accepted as correct",
                                seed=seed,
                            )

            # Gate 6: Socratic Sub-Step Answers Must Never Collide with Misconception Keys
            for soc_step in bundle.socratic_steps:
                for sub_str in soc_step.expected_sub_answer_exprs:
                    if sub_str in set(bundle.canonical_expr_strings):
                        continue
                    if sub_str in bundle.misconception_diagnostics:
                        _add(
                            tier_label,
                            "socratic_misconception_collision",
                            f"Socratic sub-step answer {sub_str!r} collided directly with misconception key",
                            seed=seed,
                        )
                    elif grading_mode == GradingMode.SYMBOLIC_EXACT and ui_input_type == "math_input":
                        try:
                            sub_parse = parse_sa_input(sub_str, expected_arity=1)
                        except ValueError:
                            sub_parse = None
                        if sub_parse and sub_parse.parsed_items:
                            collided_msg = match_student_misconception(
                                sub_parse.parsed_items[0], bundle.misconception_diagnostics
                            )
                            if collided_msg is not None:
                                _add(
                                    tier_label,
                                    "socratic_misconception_collision",
                                    f"Socratic sub-step answer {sub_str!r} collided with misconception key: {collided_msg}",
                                    seed=seed,
                                )

            # Gate 7: Prompt Purity & Display Fraction (\dfrac) Enforcement
            for banned in BANNED_PROMPT_SUBSTRINGS:
                if banned in bundle.prompt_sa_latex:
                    _add(
                        tier_label,
                        "banned_prompt_phrase",
                        f"Banned workaround phrase {banned!r} found in prompt_sa_latex",
                        seed=seed,
                    )
            tex_checks = [
                bundle.prompt_sa_latex,
                *(bundle.solution_steps_sa_latex or []),
            ]
            if we is not None:
                tex_checks.extend(
                    [
                        we.example_prompt_sa_latex,
                        we.faded_step_prompt_latex,
                        *[s.step_latex for s in we.modelled_steps],
                    ]
                )
            for tex_check in tex_checks:
                if r"\frac{" in tex_check:
                    _add(
                        tier_label,
                        "inline_frac_ban",
                        f"Use display-style \\dfrac{{}}{{}} instead of cramped inline \\frac{{}}{{}} in: {tex_check}",
                        seed=seed,
                    )

            # Gate 8: Misconception Dictionary Coverage (At Least Two Distinct Traps per Tier)
            if len(bundle.misconception_diagnostics) < 2:
                _add(
                    tier_label,
                    "misconception_coverage",
                    f"Expected at least 2 entries in misconception_diagnostics, got {len(bundle.misconception_diagnostics)}",
                    seed=seed,
                )

            # Gate 9: Non-Duplication Between Misconception Feedback and Socratic Hints
            if len(bundle.socratic_steps) < 2:
                _add(
                    tier_label,
                    "socratic_step_coverage",
                    f"Expected at least 2 socratic_steps, got {len(bundle.socratic_steps)}",
                    seed=seed,
                )
            soc_texts = {s.hint_sa_latex.strip() for s in bundle.socratic_steps}
            for misc_msg in bundle.misconception_diagnostics.values():
                if misc_msg.strip() in soc_texts:
                    _add(
                        tier_label,
                        "misconception_socratic_duplication",
                        f"Misconception message duplicates Socratic hint: {misc_msg}",
                        seed=seed,
                    )

            result.total_checked += 1

        # Guard 1: MCQ Answer Diversity (tier-level across all sampled seeds)
        mcq_finding = check_mcq_answer_diversity(node_id, kp, tier_bundles)
        if mcq_finding is not None:
            result.findings.append(mcq_finding)

        # Guard 5: Prompt-Skeleton Diversity (tier-level across all sampled seeds)
        skel_finding, skel_stats = check_prompt_skeleton_diversity(node_id, kp, tier_bundles)
        result.tier_skeleton_stats[kp] = skel_stats
        if skel_finding is not None:
            result.findings.append(skel_finding)

    # Guard 7: Worked-Example Concept Alignment & Identical-Answer Spoiler Guard
    result.findings.extend(
        check_worked_example_alignment_and_answer_collision(
            node_id,
            node_spec,
            sampled_for_alignment,
        )
    )

    return result


def verify_node(node_id: str, seeds_per_kp: int = 50) -> None:
    """Run all 9 Math Academy Quality Gates and 7 Layer 1 Guards across KP1–KP4."""
    result = audit_node(node_id, seeds_per_kp=seeds_per_kp)
    if not result.passed:
        first = result.findings[0]
        seed_info = f" seed={first.seed}" if first.seed is not None else ""
        raise AssertionError(
            f"[{node_id} {first.tier}{seed_info}] {first.guard}: {first.detail} "
            f"(+{len(result.findings) - 1} additional finding(s))"
        )
    print(
        f"Pass: Node '{node_id}' passed all quality gates and guards across "
        f"{result.total_checked} seeds (KP1–KP4)."
    )


def _escape_md_cell(value: str, *, max_len: int = 160) -> str:
    """Escape pipe characters and line breaks for Markdown table cells."""
    cleaned = re.sub(r"\s+", " ", value).strip().replace("|", r"\|")
    if len(cleaned) > max_len:
        cleaned = cleaned[: max_len - 3] + "..."
    return cleaned


def render_audit_report(
    results: Sequence[NodeAuditResult],
    *,
    seeds_per_kp: int,
) -> str:
    """Render a consolidated Markdown Layer 1 audit report using Title Case headings."""
    total_nodes = len(results)
    passed_nodes = [r.node_id for r in results if r.passed]
    flagged_results = [r for r in results if not r.passed]

    # Aggregate findings by (node_id, tier, guard) to keep the summary table concise and concrete.
    grouped: dict[tuple[str, str, str], list[AuditFinding]] = {}
    for res in flagged_results:
        for finding in res.findings:
            key = (finding.node_id, finding.tier, finding.guard)
            grouped.setdefault(key, []).append(finding)

    guard_node_sets: dict[str, set[str]] = {}
    guard_row_counts: Counter[str] = Counter()
    for (nid, _tier, guard), _items in grouped.items():
        guard_node_sets.setdefault(guard, set()).add(nid)
        guard_row_counts[guard] += 1

    lines: list[str] = [
        "# Layer 1 Verification Audit Report",
        "",
        "## Audit Summary",
        "",
        f"- **Total Nodes Scanned:** {total_nodes}",
        f"- **Nodes Passed (Zero Findings):** {len(passed_nodes)}",
        f"- **Nodes Flagged:** {len(flagged_results)}",
        f"- **Seeds Sampled per Tier:** {seeds_per_kp} ({seeds_per_kp * 4} per node across KP1–KP4)",
        f"- **Unique Flagged (Node, Tier, Guard) Rows:** {len(grouped)}",
        "",
    ]

    if guard_row_counts:
        lines.extend(
            [
                "## Guard Breakdown",
                "",
                "| Guard | Flagged Nodes | Flagged Node-Tier Rows |",
                "| --- | ---: | ---: |",
            ]
        )
        for guard_name in sorted(guard_row_counts.keys()):
            lines.append(
                f"| `{guard_name}` | {len(guard_node_sets[guard_name])} | {guard_row_counts[guard_name]} |"
            )
        lines.append("")

    lines.extend(
        [
            "## Flagged Nodes Summary",
            "",
        ]
    )
    if grouped:
        lines.extend(
            [
                "| Node | Tier | Guard | Occurrences | Concrete Example / Metric |",
                "| --- | --- | --- | ---: | --- |",
            ]
        )
        for (nid, tier, guard) in sorted(grouped.keys()):
            items = grouped[(nid, tier, guard)]
            first = items[0]
            seed_suffix = f" (seed={first.seed})" if first.seed is not None else ""
            example_text = _escape_md_cell(f"{first.metric or first.detail}{seed_suffix}")
            distinct_seeds = {it.seed for it in items if it.seed is not None}
            if distinct_seeds:
                occ_str = f"{len(items)} ({len(distinct_seeds)}/{seeds_per_kp} seeds)"
            else:
                occ_str = str(len(items))
            lines.append(f"| `{nid}` | {tier} | `{guard}` | {occ_str} | {example_text} |")
        lines.append("")
    else:
        lines.extend(["No findings recorded across any scanned node.", ""])

    lines.extend(
        [
            "## Clean Nodes Passing All Gates",
            "",
        ]
    )
    if passed_nodes:
        for nid in sorted(passed_nodes):
            lines.append(f"- `{nid}`")
    else:
        lines.append("- None")
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> None:
    raw_args = list(sys.argv[1:] if argv is None else argv)
    seeds_per_kp = 50
    report_path: Path | None = None
    filtered: list[str] = []
    i = 0
    while i < len(raw_args):
        tok = raw_args[i]
        if tok == "--seeds" and i + 1 < len(raw_args):
            seeds_per_kp = max(1, int(raw_args[i + 1]))
            i += 2
        elif tok.startswith("--seeds="):
            seeds_per_kp = max(1, int(tok.split("=", 1)[1]))
            i += 1
        elif tok == "--report" and i + 1 < len(raw_args):
            report_path = Path(raw_args[i + 1])
            i += 2
        elif tok.startswith("--report="):
            report_path = Path(tok.split("=", 1)[1])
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

    results: list[NodeAuditResult] = []
    for nid in targets:
        try:
            res = audit_node(nid, seeds_per_kp=seeds_per_kp)
        except Exception as exc:
            res = NodeAuditResult(
                node_id=nid,
                seeds_per_kp=seeds_per_kp,
                findings=[
                    AuditFinding(
                        node_id=nid,
                        tier="Node",
                        guard="unexpected_error",
                        detail=f"{type(exc).__name__}: {exc}",
                    )
                ],
            )
        results.append(res)
        if res.passed:
            print(
                f"Pass: Node '{nid}' passed all quality gates and guards across "
                f"{res.total_checked} seeds (KP1–KP4)."
            )
        else:
            guards_hit = sorted({f.guard for f in res.findings})
            print(
                f"Flagged: Node '{nid}' reported {len(res.findings)} finding(s) "
                f"across guards: {', '.join(guards_hit)}."
            )

    passed_count = sum(1 for r in results if r.passed)
    flagged_count = len(results) - passed_count
    print(
        f"Summary: Scanned {len(results)} node(s) — {passed_count} passed, {flagged_count} flagged."
    )

    if report_path is not None:
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_md = render_audit_report(results, seeds_per_kp=seeds_per_kp)
        report_path.write_text(report_md, encoding="utf-8")
        print(f"Report written to {report_path}")

    if flagged_count > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
