#!/usr/bin/env python3
"""Grade 4-12 Adaptive Axiom QA Swarm.

Runs 5 concurrent QA agents per compiled Axiom node (dynamically adapted to
Intermediate Phase Grades 4-6, Senior Phase Grades 7-9, and FET Phase Grades 10-12):

  Agent 1: Adversarial Grader (Deterministic Python)
  Agent 2: Seed & Diversity + Mobile Width Auditor (Deterministic Python, 200 seeds)
  Agent 3: Blind Solver (gemini-3.8-flash, 12 stripped seeds)
  Agent 4: Grade-Adaptive EFAL Learner Persona (gemini-3.8-flash)
  Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (gemini-3.8-flash)

Usage:
    python scripts/qa_swarm.py gr9_exp_001
    python scripts/qa_swarm.py --nodes gr9_exp_001 gr9_exp_002
    python scripts/qa_swarm.py --all
"""

from __future__ import annotations

import argparse
import ast
import asyncio
import hashlib
import json
import math
import os
import re
import sys
import threading
import time
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace
from typing import Any

# Ensure repo root is on sys.path whether invoked from repo root or scripts/
REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from dotenv import load_dotenv  # noqa: E402

load_dotenv(REPO_ROOT / ".env")
load_dotenv()

import sympy  # noqa: E402
from app.adaptive.perseverance_fsm import (  # noqa: E402
    MasteryPolicy,
    advance_perseverance_fsm,
    compute_kp_mastery_state,
    get_mastery_policy_for_node,
)
from app.api.practice import _notebook_extras  # noqa: E402
from app.db.models import EvaluationStatusEnum, FSMStateEnum, NodeStatusEnum  # noqa: E402
from app.generators.base import GeneratedProblemBundle, InteractiveWorkedExample  # noqa: E402
from app.generators.grading import (  # noqa: E402
    GradingMode,
    grade_submission,
    is_geometry_angle_math_task,
    is_transformation_mapping_rule_target,
    normalize_scientific_input,
    parse_statement_reason_rows,
    validate_raw_symbolic_guards,
)
from app.generators.registry import generate_problem_for_node  # noqa: E402
from app.generators.spec_engine import (  # noqa: E402
    BLUEPRINTS_DIR,
    evaluate_trap_diagnostics,
    load_curriculum_graph,
    load_lesson_markdown,
    load_node_spec,
    to_display_latex,
    validate_locked_mastery_rules,
)
from app.generators.sympy_pool import GradingOutcome, verify_symbolic_equivalence  # noqa: E402
from app.notation.ast_forms import RequiredASTForm  # noqa: E402
from app.notation.sa_lexer import parse_sa_input  # noqa: E402
from google import genai  # noqa: E402
from google.genai import types  # noqa: E402
from pydantic import BaseModel  # noqa: E402

from scripts.lint_blueprint import (  # noqa: E402
    check_geometry_lesson_diagrams,
    check_legacy_parallelogram_notation_in_text,
    is_geometry_blueprint_node,
)
from scripts.qa_schemas import (  # noqa: E402
    BlindSolveItem,
    BlindSolverReport,
    ExaminerAuditReport,
    IssueItem,
    LearnerAuditReport,
    NodeQAReport,
    Verdict,
)
from scripts.verify_node import (  # noqa: E402
    check_geometry_degree_symbol_grading,
    check_geometry_diagonal_label_placement,
    check_geometry_parallelogram_notation,
    check_geometry_unequal_angle_arcs,
    validate_worked_example_faded_step,
)

# ---------------------------------------------------------------------------
# Constants & Configuration
# ---------------------------------------------------------------------------

MODEL_NAME = "gemini-3.8-flash"
QA_REPORTS_DIR = REPO_ROOT / "qa_reports"
MOBILE_KATEX_MAX_CHARS = 95
MAX_ENTROPY_DOMINANCE = 0.15
STREAK_UNIQUENESS_WINDOW = 5
BLIND_SOLVER_SAMPLE_COUNT = 12
LEARNER_PROMPT_SAMPLE_COUNT = 6

_LEADING_VAR_EQ_RE = re.compile(r"^(?:T_\{?[a-zA-Z0-9]+\}?|Tn|[a-zA-Z])\s*=\s*(.+)$")
_LATEX_FRAC_RE = re.compile(
    r"\\d?frac\{([^{}]+(?:\{[^{}]*\}[^{}]*)*)\}\{([^{}]+(?:\{[^{}]*\}[^{}]*)*)\}"
)
_NON_CAPS_NUMBER_SET_TERM_RE = re.compile(
    r"\bnegative\s+(?:whole|natural)\s+numbers?\b",
    re.IGNORECASE,
)
_SPEC_PLACEHOLDER_RE = re.compile(r"\[\[[^\]]+\]\]")
_INLINE_MATH_SPAN_RE = re.compile(r"\$[^$]+\$")
_FIXED_CATEGORICAL_ANSWERS: frozenset[str] = frozenset(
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

_SEVERITY_ORDER: dict[str, int] = {
    "critical": 0,
    "high": 1,
    "medium": 2,
    "low": 3,
}


# ---------------------------------------------------------------------------
# Grade-Adaptive Phase Profiles (Grades 4-12 CAPS)
# ---------------------------------------------------------------------------


def get_phase_profile(grade: int) -> dict[str, Any]:
    """Return CAPS phase metadata and persona guidance adapted to Grades 4-12."""
    if grade <= 6:
        return {
            "phase_code": "INTERMEDIATE",
            "phase_name": "Intermediate Phase (Grades 4–6)",
            "learner_age": f"{grade + 6}",
            "learner_profile": (
                f"You are a struggling South African Grade {grade} English First Additional "
                f"Language (EFAL) learner in the Intermediate Phase (around {grade + 6} years old). "
                "You speak isiZulu/Sesotho/Afrikaans/isiXhosa at home and learn Maths in English. "
                "Long English sentences, formal high-school algebra jargon, and skipped arithmetic "
                "steps confuse you quickly. You need concrete examples, simple everyday SA words, "
                "and clear Key Vocabulary cards for every maths term."
            ),
            "examiner_profile": (
                f"South African CAPS Intermediate Phase (Grade {grade}) Mathematics Examiner and "
                "Direct Instruction specialist. Check concrete-to-abstract scaffolding, age-appropriate "
                "vocabulary, strict SA decimal comma ({,}) and thousands spaces, one '=' sign per line, "
                "no high-school notation leaps, clean Q1-Q5 mastery progression, and diagnostic distractors."
            ),
            "geometry_note": "If geometry appears, verify clear Grade 4-6 naming and simple single-line reasons.",
        }
    if grade <= 9:
        return {
            "phase_code": "SENIOR",
            "phase_name": "Senior Phase (Grades 7–9)",
            "learner_age": f"{grade + 6}",
            "learner_profile": (
                f"You are a struggling South African Grade {grade} English First Additional "
                f"Language (EFAL) learner in the Senior Phase (around {grade + 6} years old). "
                "You are bridging from primary-school arithmetic to high-school algebra, integers, "
                "exponents, financial maths, and ratio/proportion. Unexplained technical words "
                "(e.g. mantissa, radicand, reciprocal, coefficient, inverse, hire purchase) or "
                "skipped steps between Worked Examples and Q1-Q5 practice questions make you freeze."
            ),
            "examiner_profile": (
                f"South African CAPS Senior Phase (Grade {grade}) Mathematics Examiner and "
                "Direct Instruction (Engelmann / Math Academy) auditor. Audit Q1-Q5 mastery progression, "
                "SA CAPS notation (decimal commas '{,}' in LaTeX and ',' in prose, space thousands separators, "
                "strictly one '=' per line, SA English spelling such as 'factorise'/'instalment', and "
                "geometric reasons on the same line as statements when geometry is present), "
                "worked-solution step gaps, and MCQ distractor diagnostic quality."
            ),
            "geometry_note": (
                "When geometry statements appear, verify: (a) no prompt/reason ambiguity where "
                "multiple valid SA CAPS reasons or setups apply without being accepted, "
                "(b) strict degree symbol ('°') enforcement on all angle answers (excluding "
                "lengths in cm/m/mm and polygon side counts n), (c) mandatory ```geometry-diagram``` "
                "blocks in every lesson.md Worked Example and Watch Out item, (d) Option B angle "
                "marking hygiene (unequal angles must NOT share arcs; diagonal labels must stay "
                "closer to their diagonal than outer sides), and (e) canonical '∥gram' instead of "
                "primary '∥m', with every CAPS reason on the SAME line as its statement."
            ),
        }
    return {
        "phase_code": "FET",
        "phase_name": "FET Phase (Grades 10–12)",
        "learner_age": f"{grade + 6}",
        "learner_profile": (
            f"You are a struggling South African Grade {grade} English First Additional "
            f"Language (EFAL) learner preparing for FET / NSC Mathematics (around {grade + 6} years old). "
            "You understand basic algebra, but dense academic phrasing, undefined NSC/FET terms, "
            "ambiguous multi-step prompts, and leaps between worked examples and exam-level Q5 traps "
            "cause cognitive overload."
        ),
        "examiner_profile": (
            f"South African CAPS FET Phase / NSC (Grade {grade}) Mathematics Examiner and "
            "Direct Instruction auditor. Audit Q1-Q5 mastery progression toward NSC exam rigour, "
            "SA CAPS/DBE notation (decimal commas '{,}', space thousands, strictly one '=' per line, "
            "DBE Euclidean geometry reasons on the same line as statements, exact surd/trig/function "
            "conventions, SA English spelling), worked-solution step gaps, and MCQ distractor quality."
        ),
        "geometry_note": "For Euclidean geometry, strictly enforce DBE acceptable reasons on the SAME line as each statement.",
    }


# ---------------------------------------------------------------------------
# Production-Mirrored Grading Wrapper
# ---------------------------------------------------------------------------


# Serialize SymPy-heavy grading calls across concurrent nodes so wall-clock 100ms
# timeouts inside protected sympy_pool.py never flake due to thread contention.
_SYMPY_LOCK = threading.Lock()


def grade_bundle_input(
    bundle: GeneratedProblemBundle,
    raw_input: str,
) -> GradingOutcome:
    """Mirror Axiom's production ``submit_practice_attempt`` grading logic exactly."""
    with _SYMPY_LOCK:
        return _grade_bundle_input_unlocked(bundle, raw_input)


def _grade_bundle_input_unlocked(
    bundle: GeneratedProblemBundle,
    raw_input: str,
) -> GradingOutcome:
    grading_mode_str = str(bundle.grading_mode or GradingMode.SYMBOLIC_EXACT.value)
    ui_input_type_str = str(bundle.ui_input_type or "math_input")
    canonical_strs = list(bundle.canonical_expr_strings)
    required_form = bundle.required_ast_form

    raw_retry_spec = bundle.retry_working_spec or (
        bundle.seed_parameters.get("retry_working_spec")
        if isinstance(bundle.seed_parameters, dict)
        else None
    )
    use_spec_grader = (
        grading_mode_str != GradingMode.SYMBOLIC_EXACT.value
        or ui_input_type_str != "math_input"
        or bool(raw_retry_spec)
        or bundle.sketch_task is not None
        or any("=" in str(c) for c in canonical_strs)
        or is_transformation_mapping_rule_target(canonical_strs)
        or is_geometry_angle_math_task(
            canonical_strs,
            task_id=bundle.task_id,
            seed_parameters=bundle.seed_parameters,
        )
    )

    if use_spec_grader:
        return grade_submission(
            raw_input=raw_input,
            target_answers=canonical_strs,
            grading_mode=grading_mode_str,
            required_form=required_form,
            rounding=bundle.rounding,
            ui_input_type=ui_input_type_str,
            correct_option_id=bundle.correct_option_id,
            part_grading_modes=bundle.part_grading_modes,
            task_id=bundle.task_id,
            seed_parameters=bundle.seed_parameters,
            statement_reason_spec=bundle.statement_reason_spec,
            accepted_setups=bundle.accepted_setups,
            accepted_reasons=bundle.accepted_reasons,
            retry_working_spec=raw_retry_spec,
            sketch_task=bundle.sketch_task,
        )

    # Mirror symbolic_exact + math_input branch in app/api/practice.py
    cleaned_input = raw_input.strip()
    if not cleaned_input:
        return GradingOutcome(False, "VALUE_MISMATCH", "Empty input.")

    # Handle plain-text/inequality symbolic targets (e.g. conceptual labels)
    if len(canonical_strs) == 1 and re.search(r"[<>]|\\lt|\\gt", canonical_strs[0]):
        return grade_submission(
            raw_input=raw_input,
            target_answers=canonical_strs,
            grading_mode=grading_mode_str,
            required_form=required_form,
            rounding=bundle.rounding,
            ui_input_type=ui_input_type_str,
            correct_option_id=bundle.correct_option_id,
            part_grading_modes=bundle.part_grading_modes,
            task_id=bundle.task_id,
            seed_parameters=bundle.seed_parameters,
        )

    expected_arity = len(canonical_strs)
    if expected_arity == 1:
        m_eq = _LEADING_VAR_EQ_RE.match(cleaned_input)
        if m_eq:
            cleaned_input = m_eq.group(1).strip()

    if required_form == RequiredASTForm.SCIENTIFIC_NOTATION or (
        bundle.task_id
        in {
            "std_to_sci_large",
            "std_to_sci_small_decimal",
            "std_to_sci_three_sig_figs_or_zero_exp",
            "sci_fix_invalid_mantissa",
        }
    ):
        cleaned_input = normalize_scientific_input(cleaned_input)

    try:
        user_parse = parse_sa_input(
            cleaned_input,
            expected_arity=expected_arity,
            expect_integer=bundle.expect_integer,
            allow_decimal_point=False,
        )
    except ValueError as exc:
        return GradingOutcome(False, "VALUE_MISMATCH", str(exc))

    if user_parse.is_format_intercept:
        return GradingOutcome(
            False,
            "FORMAT_INTERCEPT",
            user_parse.format_hint_message or "Use South African CAPS notation.",
        )

    user_items = user_parse.parsed_items or ()
    guard_outcome = validate_raw_symbolic_guards(
        cleaned_input,
        required_form=required_form,
        task_id=bundle.task_id,
        parsed_exprs=user_items,
    )
    if guard_outcome is not None:
        return guard_outcome

    try:
        target_parse = parse_sa_input(
            "; ".join(canonical_strs),
            expected_arity=expected_arity,
            allow_decimal_point=True,
        )
    except ValueError as exc:
        return GradingOutcome(False, "VALUE_MISMATCH", f"Target parse error: {exc}")

    return verify_symbolic_equivalence(
        user_exprs=user_items,
        target_exprs=target_parse.parsed_items or (),
        required_form=required_form,
    )


# ---------------------------------------------------------------------------
# Utilities for LaTeX <-> Student ASCII & Seed Sampling
# ---------------------------------------------------------------------------


def latex_to_student_ascii(tex: str) -> str:
    """Convert a LaTeX math snippet to clean ASCII student input."""
    s = tex.strip()
    s = re.sub(r"^\$+|\$+$", "", s).strip()
    s = s.replace("{,}", ",")
    s = s.replace(r"\,", " ").replace(r"\ ", " ").replace(r"\;", " ")
    s = s.replace(r"\left(", "(").replace(r"\right)", ")")
    s = s.replace(r"\left", "").replace(r"\right", "")
    guard = 0
    while _LATEX_FRAC_RE.search(s) and guard < 10:
        s = _LATEX_FRAC_RE.sub(r"((\1)/(\2))", s)
        guard += 1
    s = re.sub(r"\\sqrt\{([^{}]+)\}", r"sqrt(\1)", s)
    s = s.replace(r"\times", "*").replace(r"\cdot", "*").replace(r"\div", "/")
    s = s.replace("×", "*").replace("⋅", "*").replace("÷", "/").replace("−", "-")
    s = re.sub(r"\^\{([^{}]+)\}", r"^(\1)", s)
    s = s.replace("{", "(").replace("}", ")")
    s = re.sub(r"\s+", " ", s).strip()
    return s


def canonical_to_readable(raw: str) -> str:
    """Convert a canonical_expr_string to student-readable ASCII."""
    s = raw.strip().replace("**", "^").replace("{,}", ",")
    # Preserve '3,5 * 10^4', remove '*' before variable or '('
    s = re.sub(r"\*(?=[a-zA-Z(])", "", s)
    return s


def _normalize_prompt_key(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip())


def _prompt_uniqueness_key(bundle: GeneratedProblemBundle) -> str:
    """Return a prompt uniqueness key incorporating a deterministic digest of ``diagram_spec``."""
    prompt_norm = _normalize_prompt_key(bundle.prompt_sa_latex)
    if bundle.diagram_spec is None:
        return prompt_norm
    diag_json = json.dumps(
        bundle.diagram_spec,
        sort_keys=True,
        separators=(",", ":"),
        default=str,
    )
    digest = hashlib.sha256(diag_json.encode("utf-8")).hexdigest()[:16]
    return f"{prompt_norm} [diagram:{digest}]"


def _normalize_math_token(tex: str) -> str:
    s = tex.strip().strip("$").strip()
    s = s.replace(r"\dfrac", r"\frac").replace("{,}", ",").replace(r"\ ", "")
    s = re.sub(r"\s+", "", s)
    return s


def _all_spec_task_ids(spec: dict[str, Any]) -> list[str]:
    out: list[str] = []
    for tier in spec.get("difficulty_ladder", {}).values():
        for task in tier.get("tasks", []):
            tid = str(task["task_id"])
            if tid not in out:
                out.append(tid)
    return out


def _task_tier_map(spec: dict[str, Any]) -> dict[str, str]:
    out: dict[str, str] = {}
    for tier_name, tier in spec.get("difficulty_ladder", {}).items():
        for task in tier.get("tasks", []):
            out[str(task["task_id"])] = tier_name
    return out


@dataclass
class SampledBundle:
    kp: int
    seed: int
    bundle: GeneratedProblemBundle


def generate_seed_pool(
    node_id: str,
    spec: dict[str, Any],
    total_seeds: int = 200,
) -> tuple[list[SampledBundle], dict[str, list[SampledBundle]]]:
    """Generate ``total_seeds`` across KP 1..4, plus extra seeds if any task_id wasn't hit."""
    node = SimpleNamespace(id=node_id)
    seeds_per_kp = max(1, total_seeds // 4)
    pool: list[SampledBundle] = []
    by_task: dict[str, list[SampledBundle]] = defaultdict(list)

    for kp in (1, 2, 3, 4):
        for seed in range(1, seeds_per_kp + 1):
            b = generate_problem_for_node(
                node, cognitive_level=kp, seed=seed, is_placement_mc=False
            )
            sb = SampledBundle(kp=kp, seed=seed, bundle=b)
            pool.append(sb)
            if b.task_id:
                by_task[b.task_id].append(sb)

    # Ensure every spec task_id has at least 3 samples if reachable in extra seeds
    all_tids = _all_spec_task_ids(spec)
    missing = [tid for tid in all_tids if len(by_task.get(tid, [])) < 3]
    if missing:
        for kp in (1, 2, 3, 4):
            for seed in range(seeds_per_kp + 1, seeds_per_kp + 101):
                if not missing:
                    break
                b = generate_problem_for_node(
                    node, cognitive_level=kp, seed=seed, is_placement_mc=False
                )
                if b.task_id in missing:
                    sb = SampledBundle(kp=kp, seed=seed, bundle=b)
                    by_task[b.task_id].append(sb)
                    if len(by_task[b.task_id]) >= 3:
                        missing.remove(b.task_id)

    return pool, by_task


# ---------------------------------------------------------------------------
# AGENT 1: Adversarial Grader (Deterministic Python)
# ---------------------------------------------------------------------------


@dataclass
class Agent1Result:
    passed: bool
    variants_tested: int = 0
    false_negatives: int = 0
    echo_attacks_tested: int = 0
    false_positives: int = 0
    traps_total: int = 0
    traps_verified: int = 0
    trap_results: list[dict[str, Any]] = field(default_factory=list)
    issues: list[IssueItem] = field(default_factory=list)


def _generate_valid_sa_variants(bundle: GeneratedProblemBundle) -> list[tuple[str, str]]:
    """Build valid SA equivalent student inputs for ``bundle`` as ``(label, raw_input)``."""
    variants: list[tuple[str, str]] = []
    mode = GradingMode(bundle.grading_mode or GradingMode.SYMBOLIC_EXACT.value)
    ui = bundle.ui_input_type or "math_input"
    canon = list(bundle.canonical_expr_strings)
    req_form = bundle.required_ast_form

    if not canon:
        return variants

    # 1. Single-select MCQ
    if ui == "single_select_mcq":
        if bundle.correct_option_id:
            variants.append(("option_id_upper", bundle.correct_option_id.upper()))
            variants.append(("option_id_lower_ws", f"  {bundle.correct_option_id.lower()}  "))
        variants.append(("canonical_label_ws", f"  {canon[0]}  "))
        return variants

    # 2. Set classification chips
    if mode == GradingMode.SET_CLASSIFICATION or ui == "multi_select_chips":
        variants.append(("semicolon_joined", "; ".join(canon)))
        variants.append(("comma_joined_ws", " , ".join(canon)))
        if len(canon) > 1:
            variants.append(("reversed_order", "; ".join(reversed(canon))))
        return variants

    # 3. Integer bounds (two_box_bounds)
    if mode == GradingMode.INTEGER_BOUNDS or ui == "two_box_bounds":
        variants.append(("semicolon", f"{canon[0]}; {canon[1]}"))
        variants.append(("extra_ws", f"  {canon[0]}  ;  {canon[1]}  "))
        variants.append(("json_array", json.dumps(canon)))
        return variants

    # 4. Multi-line guided steps (e.g. exponential equations)
    if ui == "multi_line_steps":
        readable_steps = [canonical_to_readable(s) for s in canon]
        variants.append(("newline_canonical", "\n".join(readable_steps)))
        variants.append(("semicolon_ws", " ; ".join(f"  {s}  " for s in readable_steps)))

        # Test final line: both explicit "x = <val>" AND bare "<val>" AND equivalent decimal/fraction
        last_raw = readable_steps[-1]
        m_eq = _LEADING_VAR_EQ_RE.match(last_raw)
        bare_final = m_eq.group(1).strip() if m_eq else last_raw
        variants.append(("final_bare", "\n".join(readable_steps[:-1] + [bare_final])))
        variants.append(("final_x_eq", "\n".join(readable_steps[:-1] + [f"x = {bare_final}"])))

        # If final value is a fraction like \frac{3}{2} or 3/2, also test SA decimal comma & dot
        try:
            p_final = parse_sa_input(bare_final, expected_arity=1, allow_decimal_point=True)
            if p_final.parsed_items and not p_final.parsed_items[0].free_symbols:
                val = sympy.simplify(p_final.parsed_items[0])
                if isinstance(val, sympy.Rational) and not isinstance(val, sympy.Integer):
                    # Test ASCII fraction, SA decimal comma, and dot if terminating
                    variants.append(
                        ("final_ascii_frac", "\n".join(readable_steps[:-1] + [f"x = {val.p}/{val.q}"]))
                    )
                    den = int(val.q)
                    tmp = den
                    while tmp % 2 == 0:
                        tmp //= 2
                    while tmp % 5 == 0:
                        tmp //= 5
                    if tmp == 1:
                        dec_dot = f"{float(val):g}"
                        dec_comma = dec_dot.replace(".", ",")
                        variants.append(
                            ("final_sa_comma", "\n".join(readable_steps[:-1] + [f"x = {dec_comma}"]))
                        )
        except Exception:
            pass
        return variants

    # 4a. Option B Pen-and-Paper Sketching (anchor coordinates, never x = <val>)
    if ui == "sketch_with_self_check" or bundle.sketch_task is not None:
        joined_pipe = " | ".join(c.replace("{,}", ",") for c in canon)
        joined_semi = "; ".join(c.replace("{,}", ",") for c in canon)
        variants.append(("canonical_pipe", joined_pipe))
        if joined_semi != joined_pipe:
            variants.append(("canonical_semicolon", joined_semi))
        variants.append(("extra_ws", f"  {joined_pipe}  "))
        return variants

    # 4b. Geometry Statement & Reason Picker (single-row or multi-row two_part_proof)
    if mode == GradingMode.GEOMETRY_STATEMENT_REASON or ui == "statement_reason_picker":
        parsed_rows = parse_statement_reason_rows(canon)
        if parsed_rows:
            json_str = json.dumps(parsed_rows, ensure_ascii=False)
            variants.append(("canonical_json", json_str))
            variants.append(("canonical_json_ws", f"  {json_str}  "))
            if len(parsed_rows) == 1:
                r0 = parsed_rows[0]
                variants.append(("pipe_single_row", f"{r0['statement']} | {r0['reason']}"))
            else:
                pipe_lines = "\n".join(f"{r['statement']} | {r['reason']}" for r in parsed_rows)
                variants.append(("pipe_multiline", pipe_lines))
            return variants

    # 5. Ratio exact
    if mode == GradingMode.RATIO_EXACT:
        base = canon[0].strip()
        variants.append(("canonical", base))
        variants.append(("extra_ws", " : ".join(p.strip() for p in base.split(":"))))
        return variants

    # 6. Numeric / Currency / Multi-part inputs
    if mode in (GradingMode.NUMERIC_ROUNDED, GradingMode.CURRENCY_ROUNDED, GradingMode.PER_TASK) or ui == "multi_part_inputs":
        joined_comma = "; ".join(c.replace("{,}", ",") for c in canon)
        variants.append(("canonical_sa_comma", joined_comma))
        variants.append(("extra_ws", "  ;  ".join(f" {c.replace('{,}', ',')} " for c in canon)))

        # Currency 'R' prefix & thousands space variant
        if mode == GradingMode.CURRENCY_ROUNDED:
            r_parts = []
            for c in canon:
                clean_c = c.replace("{,}", ",").strip()
                if not clean_c.upper().startswith("R"):
                    r_parts.append(f"R {clean_c}")
                else:
                    r_parts.append(clean_c)
            variants.append(("currency_R_prefix", "; ".join(r_parts)))

        return variants

    # 7. Symbolic exact + math_input
    base_str = "; ".join(canonical_to_readable(c) for c in canon)
    variants.append(("canonical_readable", base_str))
    variants.append(("extra_ws", f"   {base_str}   "))

    if req_form == RequiredASTForm.SCIENTIFIC_NOTATION:
        # Test comma, 'x' times, '*' times, '\times', extra whitespace (never dot decimal)
        sci_base = base_str.replace(r"\times", "*").replace("×", "*")
        variants.append(("sci_star_comma", sci_base))
        sci_x = re.sub(r"\s*\*\s*10", " x 10", sci_base)
        variants.append(("sci_letter_x", sci_x))
        sci_tex = re.sub(r"\s*\*\s*10", r" \\times 10", sci_base)
        variants.append(("sci_latex_times", sci_tex))
        return variants

    # Single-value symbolic_exact: test x = <val>, equivalent fractions/decimals, whitespace
    if len(canon) == 1:
        ascii_v = latex_to_student_ascii(canon[0])
        if ascii_v != base_str:
            variants.append(("ascii_converted", ascii_v))

        # Test "x = <val>" vs bare "<val>" when not already containing '=' (never for sketch tasks)
        if ui != "sketch_with_self_check" and "=" not in base_str and "x" not in base_str.lower():
            variants.append(("x_equals_val", f"x = {base_str}"))

        # If pure rational number & ANY_EQUIVALENT, test equivalent fraction & SA decimal comma
        if req_form == RequiredASTForm.ANY_EQUIVALENT and bundle.task_id != "law_product_numeric_base":
            try:
                p = parse_sa_input(base_str, expected_arity=1, allow_decimal_point=True)
                if p.parsed_items and not p.parsed_items[0].free_symbols:
                    val = sympy.simplify(p.parsed_items[0])
                    if isinstance(val, sympy.Integer) and not bundle.expect_integer:
                        # Equivalent fraction e.g. 2*n / 2
                        variants.append(("equiv_frac", f"{int(val) * 2}/2"))
                    elif isinstance(val, sympy.Rational):
                        variants.append(("equiv_frac_2x", f"{val.p * 2}/{val.q * 2}"))
                        den = int(val.q)
                        tmp = den
                        while tmp % 2 == 0:
                            tmp //= 2
                        while tmp % 5 == 0:
                            tmp //= 5
                        if tmp == 1:
                            dec_dot = f"{float(val):g}"
                            variants.append(("sa_decimal_comma", dec_dot.replace(".", ",")))
            except Exception:
                pass
        elif req_form == RequiredASTForm.POSITIVE_EXPONENTS_ONLY:
            # Also test spaced fraction/multiplication syntax
            if r"\frac" in canon[0] or r"\dfrac" in canon[0]:
                variants.append(("ascii_positive_exp", latex_to_student_ascii(canon[0])))

    return variants


def _generate_echo_attacks(bundle: GeneratedProblemBundle) -> list[tuple[str, str]]:
    """Build adversarial Echo / False-Positive attack inputs that MUST be rejected."""
    attacks: list[tuple[str, str]] = []
    mode = GradingMode(bundle.grading_mode or GradingMode.SYMBOLIC_EXACT.value)
    ui = bundle.ui_input_type or "math_input"
    req_form = bundle.required_ast_form
    tid = bundle.task_id or ""
    params = bundle.seed_parameters or {}
    canon = list(bundle.canonical_expr_strings)

    # Skip echo-prompt for pure MCQ/chips where prompt isn't an algebraic simplification target
    if ui in ("single_select_mcq", "multi_select_chips"):
        # For MCQ, submit a known wrong distractor option ID
        if bundle.mc_options and bundle.correct_option_id:
            for opt in bundle.mc_options:
                if opt.option_id != bundle.correct_option_id:
                    attacks.append(("wrong_mcq_option", opt.option_id))
                    break
        return attacks

    # 1. Echo raw math expression from prompt_sa_latex back to grader
    math_blocks = re.findall(r"\$([^$]+)\$", bundle.prompt_sa_latex)
    if math_blocks and ui == "math_input":
        # Pick the longest substantive math block in the prompt (usually the expression to simplify/convert)
        candidate_blocks = [
            b for b in math_blocks
            if len(b.strip()) >= 3 and "=" not in b and r"\le" not in b and "<" not in b and ">" not in b
        ]
        if candidate_blocks:
            # Prefer the last math expression for "Simplify ...: $EXPR$" prompts, or first for "Write $EXPR$ in..."
            raw_prompt_tex = max(candidate_blocks, key=len)
            prompt_ascii = latex_to_student_ascii(raw_prompt_tex)
            canon_norm = _normalize_math_token(canon[0]) if canon else ""
            prompt_norm = _normalize_math_token(raw_prompt_tex)
            # Only attack if prompt expression is genuinely distinct from canonical answer
            # (e.g. exclude trivial "0 + a" where prompt == canonical? No, "15 + 0" != "15"!)
            if prompt_ascii and prompt_norm != canon_norm:
                # Avoid echoing a single plain number in word problems where the prompt mentions the answer
                is_word_problem = len(bundle.prompt_sa_latex.split()) > 16 and mode in (
                    GradingMode.CURRENCY_ROUNDED,
                    GradingMode.NUMERIC_ROUNDED,
                )
                if not is_word_problem:
                    attacks.append(("echo_prompt_expression", prompt_ascii))

    # 2. Scientific notation specific false-positive attacks
    if req_form == RequiredASTForm.SCIENTIFIC_NOTATION or tid in {
        "std_to_sci_large",
        "std_to_sci_small_decimal",
        "std_to_sci_three_sig_figs_or_zero_exp",
        "sci_fix_invalid_mantissa",
    }:
        d1 = params.get("d1", 4)
        d2 = params.get("d2", 5)
        exp_n = params.get("exp_n")
        neg_n = params.get("neg_n")
        if exp_n is not None:
            attacks.append(("invalid_mantissa_ge10", f"{d1}{d2} * 10^{int(exp_n) - 1}"))
            attacks.append(("invalid_mantissa_lt1", f"0,{d1}{d2} * 10^{int(exp_n) + 1}"))
        elif neg_n is not None:
            attacks.append(("invalid_mantissa_ge10_neg", f"{d1}{d2} * 10^{-int(neg_n) - 1}"))
            attacks.append(("invalid_mantissa_lt1_neg", f"0,{d1}{d2} * 10^{-int(neg_n) + 1}"))

    # 3. Standard notation from scientific notation: echoing a * 10^n must be rejected
    if req_form == RequiredASTForm.STANDARD_DECIMAL_OR_INT or tid in {
        "sci_to_std_large",
        "sci_to_std_small_decimal",
    }:
        mant = str(params.get("mantissa_sa", "4,5")).replace("{,}", ",")
        if "exp_n" in params:
            attacks.append(("echo_sci_form", f"{mant} * 10^{params['exp_n']}"))
        elif "neg_n" in params:
            attacks.append(("echo_sci_form_neg", f"{mant} * 10^-{params['neg_n']}"))

    # 4. Positive exponents only: equivalent expression with negative exponent MUST be rejected
    if req_form == RequiredASTForm.POSITIVE_EXPONENTS_ONLY or tid in {
        "neg_exp_coeff_and_reciprocal",
        "neg_exp_fraction_flip",
        "neg_exp_product_simplify",
        "neg_exp_quotient_sign_trap",
    }:
        if tid == "neg_exp_coeff_and_reciprocal":
            c = params.get("c", 2)
            var = params.get("var", "x")
            n = params.get("n", 3)
            if not params.get("in_denom", False):
                attacks.append(("echo_negative_exponent", f"{c}{var}^-{n}"))
            else:
                attacks.append(("echo_denom_neg_exp", f"{c}/({var}^-{n})"))
        elif tid == "neg_exp_product_simplify":
            attacks.append(
                (
                    "unmoved_negative_exponent",
                    f"{params.get('prod_c', 6)}a^{params.get('exp_a', 2)}b^{params.get('exp_b', -3)}",
                )
            )
        elif tid == "neg_exp_quotient_sign_trap":
            attacks.append(
                (
                    "unmoved_quotient_neg_exp",
                    f"{params.get('k', 2)}x^{params.get('exp_x', -3)}y^{params.get('exp_y', 4)}",
                )
            )

    # 5. Exponential form required (e.g. law_product_numeric_base): fully evaluated integer MUST be rejected
    if tid == "law_product_numeric_base":
        base = params.get("base")
        sum_exp = params.get("sum_exp")
        if isinstance(base, int) and isinstance(sum_exp, int):
            attacks.append(("evaluated_numeric_power", str(base**sum_exp)))

    # 6. Prime factorisation: raw composite integer n or non-prime factorisation MUST be rejected
    if tid in ("prime_factorise_exponential", "prime_factorise_with_larger_primes"):
        n_val = params.get("n")
        if isinstance(n_val, int) and n_val > 1:
            attacks.append(("echo_composite_integer", str(n_val)))
            # Non-prime product if possible (e.g. 1 * n or composite * factor)
            attacks.append(("trivial_one_times_n", f"1 * {n_val}"))

    # 7. Ratio exact: unreduced equivalent ratio MUST be rejected
    if mode == GradingMode.RATIO_EXACT and canon and ":" in canon[0]:
        parts = [p.strip() for p in canon[0].split(":")]
        if all(p.isdigit() for p in parts):
            unreduced = ":".join(str(int(p) * 2) for p in parts)
            attacks.append(("unreduced_ratio_2x", unreduced))

    # 8. Multi-line guided steps: submitting only final value (skipping steps) MUST be rejected
    if ui == "multi_line_steps" and len(canon) >= 2:
        attacks.append(("skipped_intermediate_steps", canonical_to_readable(canon[-1])))

    return attacks


# ---------------------------------------------------------------------------
# Generic AST-Driven Trap Input Synthesizer
# ---------------------------------------------------------------------------


def _build_trap_eval_ns(bundle: GeneratedProblemBundle) -> dict[str, Any]:
    """Build the same evaluation namespace used by ``spec_engine.evaluate_trap_diagnostics``."""
    params = dict(bundle.seed_parameters or {})
    task_id = bundle.task_id or params.get("task_id", "")

    def _flex_gcd(*args: Any) -> int:
        if len(args) == 1 and isinstance(args[0], (list, tuple, set)):
            return math.gcd(*(int(x) for x in args[0]))
        return math.gcd(*(int(x) for x in args))

    def _flex_lcm(*args: Any) -> int:
        if len(args) == 1 and isinstance(args[0], (list, tuple, set)):
            return math.lcm(*(int(x) for x in args[0]))
        return math.lcm(*(int(x) for x in args))

    ns: dict[str, Any] = {
        "abs": abs,
        "round": round,
        "min": min,
        "max": max,
        "int": int,
        "float": float,
        "len": len,
        "sqrt": math.sqrt,
        "gcd": _flex_gcd,
        "lcm": _flex_lcm,
        "task_id": task_id,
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

    if isinstance(ns.get("var"), str) and len(ns["var"]) == 1 and ns["var"].isalpha():
        ns["var"] = sympy.Symbol(ns["var"])

    if "expected_abs_exp" not in ns:
        if "exp_n" in params and isinstance(params["exp_n"], (int, float)):
            ns["expected_abs_exp"] = abs(int(params["exp_n"]))
        elif "neg_n" in params and isinstance(params["neg_n"], (int, float)):
            ns["expected_abs_exp"] = abs(int(params["neg_n"]))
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
    if "simplified_value" not in ns:
        if "n" in params and isinstance(params["n"], (int, float)):
            ns["simplified_value"] = params["n"]
        elif params.get("variant") == "zero_over_den":
            ns["simplified_value"] = 0
        else:
            ns["simplified_value"] = None
    if "inputs" not in ns:
        in_vals = [
            params[k]
            for k in ("a", "b", "c")
            if k in params and isinstance(params[k], (int, float))
        ]
        if in_vals:
            ns["inputs"] = in_vals
    if "asked_metric" not in ns and task_id:
        ns["asked_metric"] = "HCF" if "hcf" in task_id else ("LCM" if "lcm" in task_id else "")
    if "a" not in params and "t1" in params and "r_den" in params:
        ns["a"] = params["t1"]
    if "r" not in params and "r_den" in params:
        ns["r"] = sympy.Rational(1, int(params["r_den"]))

    return ns


_SUBMISSION_VARS = frozenset(
    {
        "submitted_val",
        "submitted_value",
        "submitted_expr",
        "submitted_mantissa",
        "submitted_exponent",
        "submitted_final",
        "submitted_choice",
        "selected_choice",
        "submitted_answer",
        "submitted_part_1",
        "submitted_part_2",
        "submitted_part_3",
        "submitted_part_4",
        "submitted_ratio",
        "selected_sets",
        "submitted_share_1",
        "submitted_share_2",
        "submitted_k",
        "submitted_future_a",
        "submitted_cost_2",
        "submitted_y2",
        "submitted_cash_vat",
        "submitted_total_hp",
        "submitted_speed",
        "submitted_price",
        "submitted_time",
        "submitted_minutes",
        "submitted_graph",
        "submitted_status",
        "submitted_a",
        "submitted_c",
        "lower_bound",
        "upper_bound",
        "first_step_contains",
        "is_linear_in_x",
        "submitted_has_higher_degree_than_target",
        "is_single_monomial",
        "coeff_of_x",
        "constant_term",
        "is_algebraically_equivalent",
        "is_completely_factored",
        "is_factored_product",
        "is_simplified_rational",
        "raw_denominator_degree",
        "submitted_step1_den",
        "expand",
    }
)


def _node_uses_submission_var(node: ast.AST) -> bool:
    for sub in ast.walk(node):
        if isinstance(sub, ast.Name) and sub.id in _SUBMISSION_VARS:
            return True
    return False


def _eval_ast_expr(node: ast.AST, ns: dict[str, Any]) -> Any:
    code = compile(ast.Expression(body=node), "<trap_synth>", "eval")
    return eval(code, {"__builtins__": {}}, ns)  # noqa: S307


def _split_top_or(node: ast.AST) -> list[ast.AST]:
    if isinstance(node, ast.BoolOp) and isinstance(node.op, ast.Or):
        out: list[ast.AST] = []
        for v in node.values:
            out.extend(_split_top_or(v))
        return out
    return [node]


def _split_top_and(node: ast.AST) -> list[ast.AST]:
    if isinstance(node, ast.BoolOp) and isinstance(node.op, ast.And):
        out: list[ast.AST] = []
        for v in node.values:
            out.extend(_split_top_and(v))
        return out
    return [node]


def _expand_dnf_branches(node: ast.AST) -> list[list[ast.AST]]:
    """Expand nested ``or`` / ``and`` boolean expressions into DNF conjunction branches."""
    if isinstance(node, ast.BoolOp) and isinstance(node.op, ast.Or):
        branches: list[list[ast.AST]] = []
        for v in node.values:
            branches.extend(_expand_dnf_branches(v))
        return branches
    if isinstance(node, ast.BoolOp) and isinstance(node.op, ast.And):
        acc: list[list[ast.AST]] = [[]]
        for v in node.values:
            sub_branches = _expand_dnf_branches(v)
            next_acc: list[list[ast.AST]] = []
            for base in acc:
                for sb in sub_branches:
                    next_acc.append(base + sb)
            acc = next_acc
        return acc
    return [[node]]


def _format_num_for_sa(val: Any) -> str:
    if isinstance(val, sympy.Expr):
        return str(val).replace("**", "^")
    if isinstance(val, float):
        if math.isfinite(val) and abs(val - round(val)) < 1e-9:
            return str(int(round(val)))
        return f"{val:.6f}".rstrip("0").rstrip(".").replace(".", ",")
    return str(val)


def _assemble_multipart_with_override(
    bundle: GeneratedProblemBundle,
    part_overrides: dict[int, str],
) -> str:
    base_parts = [c.replace("{,}", ",") for c in bundle.canonical_expr_strings]
    if not base_parts:
        base_parts = ["0"]
    max_idx = max(part_overrides.keys(), default=0)
    while len(base_parts) <= max_idx:
        base_parts.append("0")
    for idx, val in part_overrides.items():
        if idx < 0:
            base_parts[idx] = val
        else:
            base_parts[idx] = val
    sep = "\n" if bundle.ui_input_type == "multi_line_steps" else "; "
    return sep.join(base_parts)


def _part_index_for_var(var_name: str, task_id: str | None) -> int | None:
    if var_name == "submitted_a":
        if task_id == "hp_four_step_standard":
            return 2
        if task_id in ("hp_rounding_monthly_instalment", "hp_total_paid_and_extra_interest"):
            return 1
        return 0
    mapping = {
        "submitted_value": 0,
        "submitted_val": 0,
        "submitted_share_1": 0,
        "submitted_share_2": 1,
        "submitted_k": 0,
        "submitted_future_a": 0,
        "submitted_cost_2": 1,
        "submitted_y2": 1,
        "submitted_cash_vat": 1,
        "submitted_total_hp": 1,
        "submitted_speed": 1,
        "submitted_price": 1,
        "submitted_time": 0,
        "submitted_minutes": 2,
        "submitted_graph": -1,
        "submitted_status": -1,
        "submitted_final": -1,
        "submitted_c": 1,
        "submitted_part_1": 0,
        "submitted_part_2": 1,
        "submitted_part_3": 2,
        "submitted_part_4": 3,
    }
    return mapping.get(var_name)


def synthesize_trap_inputs_for_bundle(
    trap: dict[str, Any],
    bundle: GeneratedProblemBundle,
) -> tuple[list[str], str | None]:
    """Attempt to synthesize concrete student input(s) matching ``trap['trigger_condition']``.

    Returns ``(candidate_inputs, parse_error_note)``.
    """
    cond = str(trap.get("trigger_condition", "")).strip()
    if not cond:
        return [], "Empty trigger_condition"

    try:
        tree = ast.parse(cond, mode="eval")
    except SyntaxError as exc:
        return [], f"Invalid Python syntax in trigger_condition: {exc.msg} -> {cond!r}"

    ns = _build_trap_eval_ns(bundle)
    params = bundle.seed_parameters or {}
    candidates: list[str] = []

    for conjuncts in _expand_dnf_branches(tree.body):
        preconds = [c for c in conjuncts if not _node_uses_submission_var(c)]
        sub_clauses = [c for c in conjuncts if _node_uses_submission_var(c)]

        # Evaluate all preconditions for this bundle
        precond_ok = True
        for pc in preconds:
            try:
                if not bool(_eval_ast_expr(pc, ns)):
                    precond_ok = False
                    break
            except Exception:
                precond_ok = False
                break
        if not precond_ok:
            continue

        # Solve submission clauses in this branch
        solved_vars: dict[str, Any] = {}
        selected_sets_items: list[str] = []
        first_step_sub: str | None = None
        special_lt: tuple[str, Any] | None = None
        special_gt: tuple[str, Any] | None = None
        off_by_one_exp: bool = False

        # Expand nested BoolOp(Or) inside sub_clauses (e.g. "task_id == '...' and (submitted_final == A or submitted_final == B)")
        expanded_sub_clauses: list[ast.AST] = []
        for sc_raw in sub_clauses:
            if isinstance(sc_raw, ast.BoolOp) and isinstance(sc_raw.op, ast.Or):
                expanded_sub_clauses.extend(_split_top_or(sc_raw))
            else:
                expanded_sub_clauses.append(sc_raw)

        for sc in expanded_sub_clauses:
            # Pattern A: first_step_contains(expr)
            if (
                isinstance(sc, ast.Call)
                and isinstance(sc.func, ast.Name)
                and sc.func.id == "first_step_contains"
                and len(sc.args) == 1
            ):
                try:
                    first_step_sub = str(_eval_ast_expr(sc.args[0], ns))
                except Exception:
                    pass
                continue

            # Pattern A2: is_linear_in_x(submitted_expr)
            if (
                isinstance(sc, ast.Call)
                and isinstance(sc.func, ast.Name)
                and sc.func.id == "is_linear_in_x"
            ):
                y1_v = params.get("y1", 3)
                y2_v = params.get("y2", 6)
                m_lin = int(y2_v) - int(y1_v)
                c_lin = int(y1_v) - m_lin
                lin_cand = (
                    f"{m_lin}*x + {c_lin}"
                    if c_lin > 0
                    else (f"{m_lin}*x - {-c_lin}" if c_lin < 0 else f"{m_lin}*x")
                )
                candidates.append(lin_cand)
                continue

            # Pattern A3: submitted_has_higher_degree_than_target(submitted_expr, expected)
            if (
                isinstance(sc, ast.Call)
                and isinstance(sc.func, ast.Name)
                and sc.func.id == "submitted_has_higher_degree_than_target"
            ):
                target_str = str(params.get("expected") or (bundle.canonical_expr_strings[-1] if bundle.canonical_expr_strings else "x^2"))
                try:
                    p_t = parse_sa_input(target_str, expected_arity=1, allow_decimal_point=True)
                    if p_t.parsed_items:
                        t_exp = sympy.expand(p_t.parsed_items[0].doit())
                        syms = sorted(t_exp.free_symbols, key=lambda s: s.name)
                        if syms:
                            bumped = sympy.expand(t_exp * syms[0] ** 2)
                            candidates.append(_format_num_for_sa(bumped))
                except Exception:
                    pass
                continue

            # Pattern A4: is_single_monomial(submitted_expr)
            if (
                isinstance(sc, ast.Call)
                and isinstance(sc.func, ast.Name)
                and sc.func.id == "is_single_monomial"
            ):
                target_str = str(params.get("expected") or (bundle.canonical_expr_strings[-1] if bundle.canonical_expr_strings else "x + 1"))
                try:
                    p_t = parse_sa_input(target_str, expected_arity=1, allow_decimal_point=True)
                    if p_t.parsed_items:
                        t_exp = sympy.expand(p_t.parsed_items[0].doit())
                        terms = list(sympy.Add.make_args(t_exp))
                        if terms:
                            # Pick first term with same variable signature (doesn't raise degree)
                            first_term = terms[0]
                            candidates.append(_format_num_for_sa(first_term))
                except Exception:
                    pass
                continue

            # Pattern A4b: is_algebraically_equivalent(submitted_expr|submitted_final, expr_latex|final_expr)
            # combined with not is_completely_factored(...) or not is_simplified_rational(...)
            if (
                isinstance(sc, ast.Call)
                and isinstance(sc.func, ast.Name)
                and sc.func.id == "is_algebraically_equivalent"
                and len(sc.args) >= 1
                and isinstance(sc.args[0], ast.Name)
            ):
                var_nm = sc.args[0].id
                if "is_simplified_rational" in cond:
                    unreduced: str | None = None
                    if all(k in params for k in ("h", "r", "den_lead", "c_root")):
                        h_v = int(params["h"])
                        r_v = int(params["r"])
                        dl_v = int(params["den_lead"])
                        cr_v = int(params["c_root"])
                        r_s = f"+ {r_v}" if r_v > 0 else f"- {-r_v}"
                        cr_s = f"- {cr_v}" if cr_v > 0 else f"+ {-cr_v}"
                        unreduced = f"({h_v}(x {r_s}))/({dl_v}(x {cr_s}))"
                    elif "step2" in params:
                        unreduced = str(params["step2"])
                    elif "step1" in params:
                        unreduced = str(params["step1"])
                    if unreduced:
                        if bundle.ui_input_type == "multi_line_steps" and var_nm == "submitted_final":
                            candidates.append(
                                _assemble_multipart_with_override(bundle, {-1: unreduced})
                            )
                        else:
                            candidates.append(unreduced)
                elif bundle.ui_input_type == "multi_line_steps" and var_nm == "submitted_final":
                    partial_line = str(params.get("step1") or params.get("expr_latex") or "")
                    if partial_line:
                        candidates.append(
                            _assemble_multipart_with_override(bundle, {-1: partial_line})
                        )
                else:
                    unfactored = str(params.get("expr_latex") or "")
                    if unfactored:
                        candidates.append(unfactored)
                continue

            if not isinstance(sc, ast.Compare) or len(sc.ops) != 1 or len(sc.comparators) != 1:
                continue
            op = sc.ops[0]
            left, right = sc.left, sc.comparators[0]

            # Pattern A5: coeff_of_x(submitted_final|submitted_expr) == 0
            if (
                isinstance(op, ast.Eq)
                and isinstance(left, ast.Call)
                and isinstance(left.func, ast.Name)
                and left.func.id == "coeff_of_x"
                and len(left.args) == 1
                and isinstance(left.args[0], ast.Name)
            ):
                target_str = str(bundle.canonical_expr_strings[-1]) if bundle.canonical_expr_strings else ""
                try:
                    p_t = parse_sa_input(target_str, expected_arity=1, allow_decimal_point=True)
                    if p_t.parsed_items:
                        t_exp = sympy.expand(p_t.parsed_items[0].doit())
                        x_sym = sympy.Symbol("x")
                        x_coeff = sympy.Poly(t_exp, x_sym).nth(1)
                        no_x = sympy.expand(t_exp - x_coeff * x_sym)
                        formatted_no_x = _format_num_for_sa(no_x)
                        if left.args[0].id == "submitted_final" and bundle.ui_input_type == "multi_line_steps":
                            candidates.append(_assemble_multipart_with_override(bundle, {-1: formatted_no_x}))
                        else:
                            candidates.append(formatted_no_x)
                except Exception:
                    pass
                continue

            # Pattern A6: constant_term(submitted_final|expand(submitted_final)) == 0 OR == -c
            if (
                isinstance(op, ast.Eq)
                and isinstance(left, ast.Call)
                and isinstance(left.func, ast.Name)
                and left.func.id == "constant_term"
                and len(left.args) == 1
            ):
                inner_arg = left.args[0]
                if (
                    isinstance(inner_arg, ast.Call)
                    and isinstance(inner_arg.func, ast.Name)
                    and inner_arg.func.id == "expand"
                    and len(inner_arg.args) == 1
                ):
                    inner_arg = inner_arg.args[0]
                if isinstance(inner_arg, ast.Name):
                    target_str = str(bundle.canonical_expr_strings[-1]) if bundle.canonical_expr_strings else ""
                    try:
                        p_t = parse_sa_input(target_str, expected_arity=1, allow_decimal_point=True)
                        if p_t.parsed_items:
                            t_exp = sympy.expand(p_t.parsed_items[0].doit())
                            const_terms = [t for t in sympy.Add.make_args(t_exp) if not t.free_symbols]
                            c_val = sympy.Add(*const_terms) if const_terms else sympy.Integer(0)
                            want_neg = isinstance(right, ast.UnaryOp) and isinstance(right.op, ast.USub)
                            mutated = sympy.expand(t_exp - (2 * c_val if want_neg else c_val))
                            formatted_mut = _format_num_for_sa(mutated)
                            if inner_arg.id == "submitted_final" and bundle.ui_input_type == "multi_line_steps":
                                candidates.append(_assemble_multipart_with_override(bundle, {-1: formatted_mut}))
                            else:
                                candidates.append(formatted_mut)
                    except Exception:
                        pass
                continue

            # Pattern A7: submitted_choice != '<correct_text>'
            if (
                isinstance(op, ast.NotEq)
                and isinstance(left, ast.Name)
                and left.id in ("submitted_choice", "selected_choice")
            ):
                try:
                    forbidden = str(_eval_ast_expr(right, ns)).strip().lower()
                    for opt in bundle.mc_options or []:
                        if opt.label_sa_latex.strip().lower() != forbidden:
                            candidates.append(opt.label_sa_latex)
                            break
                except Exception:
                    pass
                continue

            # Pattern B: 'TOKEN' in selected_sets
            if (
                isinstance(op, ast.In)
                and isinstance(right, ast.Name)
                and right.id == "selected_sets"
            ):
                try:
                    selected_sets_items.append(str(_eval_ast_expr(left, ns)))
                except Exception:
                    pass
                continue

            # Pattern C: var == expr  OR  var.lower() == expr
            if isinstance(op, ast.Eq):
                # Pattern C0: submitted_part_I == submitted_part_J (copy canonical part J onto part I)
                if (
                    isinstance(left, ast.Name)
                    and isinstance(right, ast.Name)
                    and left.id in _SUBMISSION_VARS
                    and right.id in _SUBMISSION_VARS
                ):
                    l_idx = _part_index_for_var(left.id, bundle.task_id)
                    r_idx = _part_index_for_var(right.id, bundle.task_id)
                    if (
                        l_idx is not None
                        and r_idx is not None
                        and 0 <= r_idx < len(bundle.canonical_expr_strings)
                    ):
                        solved_vars[left.id] = bundle.canonical_expr_strings[r_idx].replace("{,}", ",")
                        continue

                var_name: str | None = None
                rhs_node: ast.AST | None = None
                if isinstance(left, ast.Name) and left.id in _SUBMISSION_VARS:
                    var_name, rhs_node = left.id, right
                elif isinstance(right, ast.Name) and right.id in _SUBMISSION_VARS:
                    var_name, rhs_node = right.id, left
                elif (
                    isinstance(left, ast.Call)
                    and isinstance(left.func, ast.Attribute)
                    and left.func.attr == "lower"
                    and isinstance(left.func.value, ast.Name)
                    and left.func.value.id in _SUBMISSION_VARS
                ):
                    var_name, rhs_node = left.func.value.id, right

                # Pattern C2: abs(abs(submitted_exponent) - expected_abs_exp) == 1
                if (
                    var_name is None
                    and isinstance(left, ast.Call)
                    and isinstance(left.func, ast.Name)
                    and left.func.id == "abs"
                    and "submitted_exponent" in ast.dump(left)
                ):
                    off_by_one_exp = True
                    continue

                if var_name is not None and rhs_node is not None:
                    try:
                        solved_vars[var_name] = _eval_ast_expr(rhs_node, ns)
                    except Exception:
                        pass
                continue

            # Pattern D: abs(var - target_expr) <= tol  or  abs(var + target_expr) < tol
            if isinstance(op, (ast.LtE, ast.Lt)):
                if (
                    isinstance(left, ast.Call)
                    and isinstance(left.func, ast.Name)
                    and left.func.id == "abs"
                    and len(left.args) == 1
                    and isinstance(left.args[0], ast.BinOp)
                    and isinstance(left.args[0].op, (ast.Sub, ast.Add))
                ):
                    sub_l, sub_r = left.args[0].left, left.args[0].right
                    is_add = isinstance(left.args[0].op, ast.Add)
                    if isinstance(sub_l, ast.Name) and sub_l.id in _SUBMISSION_VARS:
                        try:
                            rhs_val = _eval_ast_expr(sub_r, ns)
                            solved_vars[sub_l.id] = -rhs_val if is_add else rhs_val
                        except Exception:
                            pass
                    elif isinstance(sub_r, ast.Name) and sub_r.id in _SUBMISSION_VARS:
                        try:
                            lhs_val = _eval_ast_expr(sub_l, ns)
                            solved_vars[sub_r.id] = -lhs_val if is_add else lhs_val
                        except Exception:
                            pass
                elif isinstance(left, ast.Name) and left.id in _SUBMISSION_VARS:
                    try:
                        special_lt = (left.id, _eval_ast_expr(right, ns))
                    except Exception:
                        pass
                continue

            # Pattern E: var >= expr  or  var > expr
            if isinstance(op, (ast.GtE, ast.Gt)):
                if isinstance(left, ast.Name) and left.id in _SUBMISSION_VARS:
                    try:
                        special_gt = (left.id, _eval_ast_expr(right, ns))
                    except Exception:
                        pass
                continue

        # Assemble candidate input string(s) from solved values
        if first_step_sub is not None:
            step1 = f"{first_step_sub}x = 1"
            candidates.append(_assemble_multipart_with_override(bundle, {0: step1}))

        if selected_sets_items:
            candidates.append("; ".join(selected_sets_items))

        if "lower_bound" in solved_vars and "upper_bound" in solved_vars:
            candidates.append(f"{int(solved_vars['lower_bound'])}; {int(solved_vars['upper_bound'])}")

        if off_by_one_exp:
            d1 = params.get("d1", 4)
            d2 = params.get("d2", 5)
            d3 = params.get("d3")
            mant = f"{d1},{d2}{d3}" if d3 is not None else f"{d1},{d2}"
            if "neg_n" in params:
                e_bad = -(int(params["neg_n"]) - 1)
            else:
                e_bad = int(params.get("exp_n", 5)) - 1
            candidates.append(f"{mant} * 10^{e_bad}")

        if "submitted_exponent" in solved_vars:
            d1 = params.get("d1", 4)
            d2 = params.get("d2", 5)
            candidates.append(f"{d1},{d2} * 10^{int(solved_vars['submitted_exponent'])}")

        if special_lt and special_lt[0] == "submitted_mantissa":
            exp_e = params.get("exp_n", -int(params.get("neg_n", 4)))
            candidates.append(f"0,45 * 10^{exp_e}")
        if special_gt and special_gt[0] == "submitted_mantissa":
            exp_e = params.get("exp_n", -int(params.get("neg_n", 4)))
            candidates.append(f"45 * 10^{exp_e}")
        if special_lt and special_lt[0] == "submitted_val":
            bound_val = int(special_lt[1])
            # Pick a positive integer strictly below max(inputs) that isn't gcd(inputs)
            gcd_v = math.gcd(*(int(x) for x in ns.get("inputs", [1]))) if ns.get("inputs") else 1
            cand_v = max(1, bound_val - 1)
            if cand_v == gcd_v and cand_v > 1:
                cand_v -= 1
            candidates.append(str(cand_v))

        if "submitted_step1_den" in solved_vars:
            den_str = _format_num_for_sa(solved_vars["submitted_step1_den"])
            if all(k in params for k in ("p", "k", "a", "ka", "c")):
                bloat_step1 = (
                    f"({params['p']}x(x - {params['a']}) - (x + {params['c']})({params['k']}x - {params['ka']}))"
                    f"/(({params['k']}x - {params['ka']})(x - {params['a']}))"
                )
            else:
                bloat_step1 = f"(x + 1)/({den_str})"
            candidates.append(_assemble_multipart_with_override(bundle, {0: bloat_step1}))

        # Direct single-field or multi-part overrides
        direct_part_overrides: dict[int, str] = {}
        for vname, val in solved_vars.items():
            if vname in ("lower_bound", "upper_bound", "submitted_exponent", "submitted_step1_den", "raw_denominator_degree"):
                continue
            p_idx = _part_index_for_var(vname, bundle.task_id)
            if p_idx is not None and (
                len(bundle.canonical_expr_strings) > 1
                or bundle.ui_input_type in ("multi_part_inputs", "multi_line_steps")
            ):
                if vname == "submitted_final" and bundle.ui_input_type == "multi_line_steps":
                    fmt_val = _format_num_for_sa(val)
                    if (isinstance(val, sympy.Expr) and val.free_symbols) or (
                        isinstance(val, str) and bool(re.search(r"[a-zA-Z]", val))
                    ):
                        direct_part_overrides[p_idx] = fmt_val
                    else:
                        direct_part_overrides[p_idx] = f"x = {fmt_val}"
                else:
                    direct_part_overrides[p_idx] = _format_num_for_sa(val)
            else:
                if vname == "submitted_answer":
                    val_str = str(val).strip()
                    if bundle.ui_input_type == "single_select_mcq" and bundle.mc_options:
                        norm_target = re.sub(
                            r"\s+",
                            " ",
                            re.sub(
                                r"\s*=\s*",
                                " = ",
                                re.sub(r"^\$+|\$+$", "", val_str).strip(),
                            ),
                        ).lower()
                        for opt in bundle.mc_options:
                            norm_lbl = re.sub(
                                r"\s+",
                                " ",
                                re.sub(
                                    r"\s*=\s*",
                                    " = ",
                                    re.sub(r"^\$+|\$+$", "", opt.label_sa_latex).strip(),
                                ),
                            ).lower()
                            if (
                                norm_lbl == norm_target
                                or opt.option_id.strip().lower() == norm_target
                            ):
                                candidates.append(opt.label_sa_latex)
                                candidates.append(opt.option_id)
                                break
                    candidates.append(val_str)
                elif vname in ("submitted_choice", "selected_choice", "submitted_ratio"):
                    candidates.append(str(val))
                else:
                    candidates.append(_format_num_for_sa(val))

        if direct_part_overrides:
            candidates.append(_assemble_multipart_with_override(bundle, direct_part_overrides))

    # Deduplicate preserving order
    deduped = list(dict.fromkeys(c for c in candidates if c))
    return deduped, None


def _extract_snippet(text: str, start: int, end: int, radius: int = 45) -> str:
    """Return a concise single-line snippet around ``text[start:end]``."""
    lo = max(0, start - radius)
    hi = min(len(text), end + radius)
    snippet = re.sub(r"\s+", " ", text[lo:hi]).strip()
    if lo > 0:
        snippet = "..." + snippet
    if hi < len(text):
        snippet = snippet + "..."
    return snippet


def _walk_json_strings(obj: Any, prefix: str = "") -> list[tuple[str, str]]:
    """Yield ``(json_path, string_value)`` pairs recursively from a JSON structure."""
    out: list[tuple[str, str]] = []
    if isinstance(obj, str):
        out.append((prefix or "<root>", obj))
    elif isinstance(obj, dict):
        for k, v in obj.items():
            child_path = f"{prefix}.{k}" if prefix else str(k)
            out.extend(_walk_json_strings(v, child_path))
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            child_path = f"{prefix}[{idx}]"
            out.extend(_walk_json_strings(item, child_path))
    return out


def _iter_worked_example_text_fields(
    we: InteractiveWorkedExample | dict[str, Any] | None,
    prefix: str = "worked_example",
) -> list[tuple[str, str]]:
    """Extract all text fields from an InteractiveWorkedExample (or dict) for terminology scanning."""
    if we is None:
        return []
    fields: list[tuple[str, str]] = []
    get = we.get if isinstance(we, dict) else lambda k, d=None: getattr(we, k, d)
    for attr in (
        "rule_summary_sa_latex",
        "example_prompt_sa_latex",
        "faded_step_prompt_latex",
        "notebook_title",
    ):
        val = get(attr)
        if isinstance(val, str) and val:
            fields.append((f"{prefix}.{attr}", val))
    for step_list_attr in ("modelled_steps", "notebook_steps"):
        steps = get(step_list_attr) or []
        for idx, step in enumerate(steps):
            for s_attr in ("step_latex", "explanation_short"):
                s_val = step.get(s_attr) if isinstance(step, dict) else getattr(step, s_attr, None)
                if isinstance(s_val, str) and s_val:
                    fields.append((f"{prefix}.{step_list_attr}[{idx}].{s_attr}", s_val))
    return fields


def audit_wave5a_geometry_hygiene(
    node_id: str,
    spec: dict[str, Any],
    lesson_md: str,
    pool_200: list[SampledBundle],
) -> list[IssueItem]:
    """Deterministic Wave 5A Geometry Audit (Rubric items c, d, e): lesson diagrams, arcs/diagonals, '∥gram'."""
    is_geom_node = is_geometry_blueprint_node(node_id) or any(
        sb.bundle.diagram_spec is not None or sb.bundle.statement_reason_spec is not None
        for sb in pool_200[:12]
    )
    if not is_geom_node:
        return []

    issues: list[IssueItem] = []

    # (c) Missing geometry diagrams in lesson.md Worked Examples or Watch Out items.
    if is_geometry_blueprint_node(node_id):
        for diag_err in check_geometry_lesson_diagrams(lesson_md, node_id=node_id):
            issues.append(
                IssueItem(
                    agent="Seed & Width Auditor",
                    severity="high",
                    category="missing_geometry_lesson_diagram",
                    location=f"blueprints/{node_id}/lesson.md",
                    summary=diag_err,
                    fix_instruction=(
                        f"Add a valid fenced ```geometry-diagram``` DiagramSpec JSON block to "
                        f"this Worked Example or Watch Out item in blueprints/{node_id}/lesson.md."
                    ),
                )
            )

    # (e) Legacy primary '∥m' instead of canonical '∥gram' in lesson.md and spec.json.
    for line_no, line in enumerate(lesson_md.splitlines(), start=1):
        for err in check_legacy_parallelogram_notation_in_text(
            line, location=f"lesson.md line {line_no}"
        ):
            issues.append(
                IssueItem(
                    agent="Seed & Width Auditor",
                    severity="high",
                    category="legacy_parallelogram_notation",
                    location=f"lesson.md line {line_no}",
                    summary=err,
                    fix_instruction=(
                        f"Replace primary '∥m' / '\\parallel\\text{{m}}' with canonical '∥gram' "
                        f"/ '\\parallel\\text{{gram}}' at lesson.md line {line_no}."
                    ),
                )
            )

    seen_spec_legacy: set[str] = set()
    for json_path, str_val in _walk_json_strings(spec):
        errs = check_legacy_parallelogram_notation_in_text(
            str_val, location=f"spec.json:{json_path}"
        )
        if errs and json_path not in seen_spec_legacy:
            seen_spec_legacy.add(json_path)
            issues.append(
                IssueItem(
                    agent="Seed & Width Auditor",
                    severity="high",
                    category="legacy_parallelogram_notation",
                    location=f"spec.json:{json_path}",
                    summary=errs[0],
                    fix_instruction=(
                        f"Replace primary '∥m' with canonical '∥gram' in blueprints/{node_id}/spec.json "
                        f"at {json_path}."
                    ),
                )
            )

    # (d) Unequal angles sharing arcs, diagonal labels drifting onto outer sides, and (e) bundle '∥m'.
    seen_bundle_flags: set[tuple[str, str]] = set()
    for sb in pool_200:
        b = sb.bundle
        tid = b.task_id or "<unknown>"
        for finding in (
            check_geometry_unequal_angle_arcs(b, node_id=node_id, tier=sb.kp, seed=sb.seed)
            + check_geometry_diagonal_label_placement(b, node_id=node_id, tier=sb.kp, seed=sb.seed)
            + check_geometry_parallelogram_notation(b, node_id=node_id, tier=sb.kp, seed=sb.seed)
        ):
            dedup_key = (tid, finding.guard)
            if dedup_key in seen_bundle_flags:
                continue
            seen_bundle_flags.add(dedup_key)
            cat_map = {
                "geometry_unequal_angle_arcs": "geometry_unequal_angle_arcs",
                "geometry_diagonal_label_placement": "geometry_diagonal_label_placement",
                "geometry_canonical_parallelogram_notation": "legacy_parallelogram_notation",
            }
            fix_map = {
                "geometry_unequal_angle_arcs": (
                    f"Use arcCount=0 for plain angle labels on unequal angles in '{tid}'; "
                    "reserve identical arcs/dots/crosses strictly for equal angle groups."
                ),
                "geometry_diagonal_label_placement": (
                    f"Adjust diagonal segment labelOffset in '{tid}' so diagonal/half-diagonal "
                    "labels stay closer to their own diagonal than to any outer polygon edge."
                ),
                "geometry_canonical_parallelogram_notation": (
                    f"Replace primary '∥m' with canonical '∥gram' in '{tid}' reason_bank, "
                    "canonical answers, and display text."
                ),
            }
            issues.append(
                IssueItem(
                    agent="Seed & Width Auditor",
                    severity="high",
                    category=cat_map.get(finding.guard, finding.guard),
                    location=f"{tid} (KP={sb.kp}, seed={sb.seed})",
                    summary=finding.detail,
                    fix_instruction=fix_map.get(finding.guard, finding.detail),
                )
            )

    return issues


def audit_caps_terminology_precision(
    node_id: str,
    spec: dict[str, Any],
    lesson_md: str,
    pool_200: list[SampledBundle],
) -> list[IssueItem]:
    """Deterministic Check A: scan lesson.md, spec.json, and sampled bundle fields for non-CAPS number-set terms.

    SA CAPS defines whole numbers as N_0 = {0, 1, 2, ...} and natural numbers as N = {1, 2, 3, ...}.
    Negative whole values must be called 'negative integer(s)', never 'negative whole/natural number(s)'.
    """
    issues: list[IssueItem] = []
    seen_keys: set[tuple[str, str]] = set()

    def _record_matches(location: str, text: str, dedup_scope: str) -> None:
        for m in _NON_CAPS_NUMBER_SET_TERM_RE.finditer(text):
            matched = m.group(0)
            key = (dedup_scope, matched.lower())
            if key in seen_keys:
                continue
            seen_keys.add(key)
            snippet = _extract_snippet(text, m.start(), m.end())
            replacement = (
                "negative integers" if matched.lower().endswith("s") else "negative integer"
            )
            issues.append(
                IssueItem(
                    agent="Seed & Width Auditor",
                    severity="high",
                    category="caps_terminology_precision",
                    location=location,
                    summary=(
                        f"Non-CAPS number-set terminology {matched!r} found in {location}: "
                        f"{snippet!r}. SA CAPS defines whole numbers as N0 = {{0, 1, 2, ...}} "
                        "and natural numbers as N = {1, 2, 3, ...}."
                    ),
                    fix_instruction=(
                        f"Replace {matched!r} with {replacement!r} at {location} "
                        f"(in blueprints/{node_id}/ or its generator) to obey SA CAPS number-set definitions."
                    ),
                )
            )

    # 1. lesson.md (line-by-line)
    for line_no, line in enumerate(lesson_md.splitlines(), start=1):
        _record_matches(f"lesson.md line {line_no}", line, f"lesson.md:{line_no}")

    # 2. spec.json (all string leaves)
    for json_path, str_val in _walk_json_strings(spec):
        _record_matches(f"spec.json:{json_path}", str_val, f"spec.json:{json_path}")

    # 3. Sampled bundle fields across pool_200
    for sb in pool_200:
        b = sb.bundle
        tid = b.task_id or "<unknown>"
        bundle_fields: list[tuple[str, str]] = []

        prompt_text = getattr(b, "prompt_text", None)
        if isinstance(prompt_text, str) and prompt_text:
            bundle_fields.append(("prompt_text", prompt_text))
        if b.prompt_sa_latex:
            bundle_fields.append(("prompt_sa_latex", b.prompt_sa_latex))
        for idx, step in enumerate(b.solution_steps_sa_latex or []):
            if step:
                bundle_fields.append((f"solution_steps_sa_latex[{idx}]", step))
        bundle_fields.extend(_iter_worked_example_text_fields(b.worked_example, "worked_example"))

        hints = getattr(b, "hints", None)
        if isinstance(hints, (list, tuple)):
            for idx, h in enumerate(hints):
                if isinstance(h, str) and h:
                    bundle_fields.append((f"hints[{idx}]", h))
        elif isinstance(hints, str) and hints:
            bundle_fields.append(("hints", hints))
        for idx, soc in enumerate(b.socratic_steps or []):
            if soc.hint_sa_latex:
                bundle_fields.append((f"socratic_steps[{idx}].hint_sa_latex", soc.hint_sa_latex))

        for idx, trap in enumerate(b.trap_diagnostics_spec or []):
            fb = trap.get("feedback") if isinstance(trap, dict) else None
            if isinstance(fb, str) and fb:
                trap_id = trap.get("trap_id", idx)
                bundle_fields.append((f"trap_diagnostics[{trap_id}].feedback", fb))
        for m_key, m_fb in (b.misconception_diagnostics or {}).items():
            if isinstance(m_fb, str) and m_fb:
                bundle_fields.append((f"misconception_diagnostics[{m_key}]", m_fb))

        for field_name, field_val in bundle_fields:
            _record_matches(
                f"{tid} (KP={sb.kp}, seed={sb.seed}) -> {field_name}",
                field_val,
                f"bundle:{tid}:{field_name}",
            )

    return issues


def _compile_spec_prompt_regexes(spec: dict[str, Any]) -> list[tuple[str, re.Pattern[str]]]:
    """Compile each spec task's ``prompt_template`` into a match regex for task_id inference."""
    compiled: list[tuple[str, re.Pattern[str]]] = []
    for tier in spec.get("difficulty_ladder", {}).values():
        for task in tier.get("tasks", []):
            tid = str(task.get("task_id", "")).strip()
            tpl = str(task.get("prompt_template", "")).strip()
            if not tid or not tpl:
                continue
            rendered_tpl = to_display_latex(tpl)
            parts = _SPEC_PLACEHOLDER_RE.split(rendered_tpl)
            pattern = "^" + ".*?".join(re.escape(p) for p in parts) + "$"
            compiled.append((tid, re.compile(pattern, re.DOTALL)))
    return compiled


def _prompt_prose_skeleton(prompt_text: str) -> str:
    """Return a whitespace-normalised prose skeleton with ``$...$`` math spans collapsed."""
    s = _INLINE_MATH_SPAN_RE.sub("<MATH>", prompt_text.strip())
    return re.sub(r"\s+", " ", s).lower()


def _infer_task_ids_for_example_prompt(
    example_prompt: str,
    template_regexes: list[tuple[str, re.Pattern[str]]],
    skeleton_to_tasks: dict[str, set[str]],
) -> set[str]:
    """Infer matching ``task_id``(s) for an example prompt via spec templates and observed skeletons."""
    cleaned = to_display_latex(example_prompt.strip())
    regex_matches = {tid for tid, rx in template_regexes if rx.match(cleaned)}
    if regex_matches:
        return regex_matches
    skel = _prompt_prose_skeleton(cleaned)
    return set(skeleton_to_tasks.get(skel, ()))


def _extract_optional_example_meta(
    ex_obj: InteractiveWorkedExample | dict[str, Any],
) -> tuple[str | None, str | None]:
    """Safely read optional ``task_id`` and ``sub_variant``/``variant`` metadata without assuming keys."""
    if isinstance(ex_obj, dict):
        ex_tid = ex_obj.get("task_id")
        ex_sv = ex_obj.get("sub_variant") or ex_obj.get("variant")
    else:
        ex_tid = getattr(ex_obj, "task_id", None)
        ex_sv = getattr(ex_obj, "sub_variant", None) or getattr(ex_obj, "variant", None)
    return (
        str(ex_tid).strip() if ex_tid is not None and str(ex_tid).strip() else None,
        str(ex_sv).strip() if ex_sv is not None and str(ex_sv).strip() else None,
    )


def _normalize_canonical_compare(raw: str) -> str:
    return re.sub(r"\s+", "", raw.strip().replace("{,}", ",")).lower()


def audit_example_concept_alignment(
    node_id: str,
    spec: dict[str, Any],
    samples: list[SampledBundle],
    *,
    twin_by_key: dict[tuple[int, int], InteractiveWorkedExample | None] | None = None,
) -> list[IssueItem]:
    """Deterministic Check B: verify worked_example & twin_example align with active task_id/sub_variant.

    Checks across all sampled seeds/KPs:
      1. Generator's ``worked_example`` aligns with active ``task_id`` / ``sub_variant`` (via explicit
         metadata if present or spec/observed prompt template inference) and never spoils the active
         prompt or final answer.
      2. ``_notebook_extras``'s ``twin_example`` aligns with active ``task_id`` / ``sub_variant`` and
         never spoils the active prompt or final answer.
    """
    issues: list[IssueItem] = []
    template_regexes = _compile_spec_prompt_regexes(spec)
    skeleton_to_tasks: dict[str, set[str]] = defaultdict(set)
    for sb in samples:
        if sb.bundle.task_id and sb.bundle.prompt_sa_latex:
            skel = _prompt_prose_skeleton(to_display_latex(sb.bundle.prompt_sa_latex))
            skeleton_to_tasks[skel].add(sb.bundle.task_id)

    reported: set[tuple[str, str, str]] = set()
    node_stub = SimpleNamespace(id=node_id)

    for sb in samples:
        b = sb.bundle
        active_tid = b.task_id
        if not active_tid:
            continue
        params = b.seed_parameters or {}
        active_sv_raw = params.get("sub_variant") or params.get("variant")
        active_sv = str(active_sv_raw).strip() if active_sv_raw is not None and str(active_sv_raw).strip() else None

        if twin_by_key is not None and (sb.kp, sb.seed) in twin_by_key:
            twin_we = twin_by_key[(sb.kp, sb.seed)]
        else:
            twin_we = _notebook_extras(node_stub, b, sb.seed).get("twin_example")

        active_prompt_norm = _normalize_prompt_key(b.prompt_sa_latex)
        ui = b.ui_input_type or "math_input"
        if ui == "multi_line_steps" and b.canonical_expr_strings:
            active_ans_compare = _normalize_canonical_compare(b.canonical_expr_strings[-1])
        elif len(b.canonical_expr_strings) == 1:
            active_ans_compare = _normalize_canonical_compare(b.canonical_expr_strings[0])
        elif b.canonical_expr_strings:
            active_ans_compare = _normalize_canonical_compare("; ".join(b.canonical_expr_strings))
        else:
            active_ans_compare = ""

        for ex_kind, ex_obj in (("worked_example", b.worked_example), ("twin_example", twin_we)):
            if ex_obj is None:
                continue

            origin_label = (
                f"generator's worked_example ({node_id})"
                if ex_kind == "worked_example"
                else "_notebook_extras's twin_example selection (app/api/practice.py)"
            )
            mismatch_severity = "high" if ex_kind == "worked_example" else "medium"
            ex_prompt = (ex_obj.example_prompt_sa_latex or "").strip()
            ex_ans = (ex_obj.faded_step_canonical_answer or "").strip()

            # 1. Identical prompt anti-spoiler check
            if ex_prompt and _normalize_prompt_key(ex_prompt) == active_prompt_norm:
                dedup_key = (active_tid, ex_kind, "identical_prompt")
                if dedup_key not in reported:
                    reported.add(dedup_key)
                    issues.append(
                        IssueItem(
                            agent="Adversarial Grader",
                            severity="high",
                            category="example_concept_mismatch",
                            location=f"{active_tid} (KP={sb.kp}, seed={sb.seed}, {ex_kind})",
                            summary=(
                                f"Identical prompt spoiler in {origin_label}: {ex_kind} prompt "
                                f"duplicates the active practice prompt ({ex_prompt[:100]!r})."
                            ),
                            fix_instruction=(
                                f"Ensure {origin_label} samples distinct numbers/parameters from the "
                                f"active practice prompt for task '{active_tid}'."
                            ),
                        )
                    )

            # 2. Identical final canonical answer anti-spoiler check (excluding fixed/MCQ/chip sets)
            if (
                ui not in ("single_select_mcq", "multi_select_chips")
                and active_ans_compare
                and active_ans_compare not in _FIXED_CATEGORICAL_ANSWERS
                and _normalize_canonical_compare(ex_ans) == active_ans_compare
            ):
                dedup_key = (active_tid, ex_kind, "identical_answer")
                if dedup_key not in reported:
                    reported.add(dedup_key)
                    issues.append(
                        IssueItem(
                            agent="Adversarial Grader",
                            severity="medium",
                            category="example_concept_mismatch",
                            location=f"{active_tid} (KP={sb.kp}, seed={sb.seed}, {ex_kind})",
                            summary=(
                                f"Identical answer spoiler in {origin_label}: {ex_kind} canonical "
                                f"answer {ex_ans!r} equals the active practice answer {b.canonical_expr_strings!r}."
                            ),
                            fix_instruction=(
                                f"Ensure {origin_label} excludes candidates whose final canonical "
                                f"answer equals the active practice answer for task '{active_tid}'."
                            ),
                        )
                    )

            # 3. Explicit metadata alignment check (task_id / sub_variant when present)
            ex_tid, ex_sv = _extract_optional_example_meta(ex_obj)
            if ex_tid is not None and ex_tid != active_tid:
                dedup_key = (active_tid, ex_kind, f"meta_task:{ex_tid}")
                if dedup_key not in reported:
                    reported.add(dedup_key)
                    issues.append(
                        IssueItem(
                            agent="Adversarial Grader",
                            severity=mismatch_severity,
                            category="example_concept_mismatch",
                            location=f"{active_tid} (KP={sb.kp}, seed={sb.seed}, {ex_kind})",
                            summary=(
                                f"Concept mismatch from {origin_label}: active prompt is task "
                                f"'{active_tid}', but {ex_kind} carries task_id '{ex_tid}'."
                            ),
                            fix_instruction=(
                                f"Align {origin_label} to select a distinct-number example from "
                                f"the same task_id '{active_tid}'."
                            ),
                        )
                    )
                continue

            if ex_sv is not None and active_sv is not None and ex_sv != active_sv:
                dedup_key = (active_tid, ex_kind, f"meta_sv:{active_sv}->{ex_sv}")
                if dedup_key not in reported:
                    reported.add(dedup_key)
                    issues.append(
                        IssueItem(
                            agent="Adversarial Grader",
                            severity=mismatch_severity,
                            category="example_concept_mismatch",
                            location=f"{active_tid} (KP={sb.kp}, seed={sb.seed}, {ex_kind})",
                            summary=(
                                f"Sub-variant mismatch from {origin_label}: active prompt is "
                                f"'{active_tid}' (sub_variant='{active_sv}'), but {ex_kind} has "
                                f"sub_variant='{ex_sv}'."
                            ),
                            fix_instruction=(
                                f"Align {origin_label} so {ex_kind} matches active sub_variant "
                                f"'{active_sv}' for task '{active_tid}'."
                            ),
                        )
                    )
                continue

            # 4. Prompt-template / observed-skeleton task_id inference
            if ex_tid is None and ex_prompt:
                inferred_tids = _infer_task_ids_for_example_prompt(
                    ex_prompt, template_regexes, skeleton_to_tasks
                )
                if inferred_tids and active_tid not in inferred_tids:
                    inferred_str = ", ".join(sorted(inferred_tids))
                    dedup_key = (active_tid, ex_kind, f"inferred:{inferred_str}")
                    if dedup_key not in reported:
                        reported.add(dedup_key)
                        issues.append(
                            IssueItem(
                                agent="Adversarial Grader",
                                severity=mismatch_severity,
                                category="example_concept_mismatch",
                                location=f"{active_tid} (KP={sb.kp}, seed={sb.seed}, {ex_kind})",
                                summary=(
                                    f"Concept mismatch from {origin_label}: active prompt is task "
                                    f"'{active_tid}', but {ex_kind} prompt matches task(s) "
                                    f"[{inferred_str}] ({ex_prompt[:95]!r})."
                                ),
                                fix_instruction=(
                                    f"Update {origin_label} so {ex_kind} models the same task_id "
                                    f"'{active_tid}' with different numbers and a different answer."
                                ),
                            )
                        )

    return issues


def run_agent1_adversarial_grader(
    node_id: str,
    spec: dict[str, Any],
    by_task: dict[str, list[SampledBundle]],
) -> Agent1Result:
    """Agent 1: Test valid SA variants, echo/false-positive attacks, and all spec traps."""
    res = Agent1Result(passed=True)

    # 1. Valid SA input variants (0 false negatives) & 2. Echo/False-Positive attacks (0 false positives)
    fn_reported_tasks: set[tuple[str, str]] = set()
    fp_reported_tasks: set[tuple[str, str]] = set()
    faded_reported: set[tuple[str, str]] = set()
    node_stub = SimpleNamespace(id=node_id)
    all_sampled_bundles: list[SampledBundle] = []
    twin_by_key: dict[tuple[int, int], InteractiveWorkedExample | None] = {}

    for tid in _all_spec_task_ids(spec):
        samples = by_task.get(tid, [])[:4]
        if not samples:
            res.passed = False
            res.issues.append(
                IssueItem(
                    agent="Adversarial Grader",
                    severity="critical",
                    category="unreachable_task",
                    location=tid,
                    summary=f"Task '{tid}' was never generated across 200+ seeds.",
                    fix_instruction=(
                        f"Verify that generator for '{node_id}' selects task '{tid}' in "
                        "at least one KP (1..4) without getting shadowed."
                    ),
                )
            )
            continue

        # 0. Faded-Step Self-Verification on both worked_example and twin_example across all sampled seeds/KPs
        for sb_all in by_task.get(tid, []):
            b_all = sb_all.bundle
            all_sampled_bundles.append(sb_all)
            twin_we = _notebook_extras(node_stub, b_all, sb_all.seed).get("twin_example")
            twin_by_key[(sb_all.kp, sb_all.seed)] = twin_we
            for ex_kind, ex_obj in (("worked_example", b_all.worked_example), ("twin_example", twin_we)):
                faded_errs = validate_worked_example_faded_step(ex_obj, label=ex_kind)
                if faded_errs:
                    res.passed = False
                    dedup_key = (tid, f"{ex_kind}:{faded_errs[0][:80]}")
                    if dedup_key not in faded_reported:
                        faded_reported.add(dedup_key)
                        res.issues.append(
                            IssueItem(
                                agent="Adversarial Grader",
                                severity="critical",
                                category="faded_step_mismatch",
                                location=f"{tid} (KP={sb_all.kp}, seed={sb_all.seed}, {ex_kind})",
                                summary="; ".join(faded_errs),
                                fix_instruction=(
                                    f"Fix {ex_kind} faded_step_prompt_latex / faded_step_canonical_answer "
                                    f"in the generator for '{node_id}' so they strictly match the example's "
                                    "prompt and final modelled step without stale labels or spoilers."
                                ),
                            )
                        )

        for sb in samples:
            b = sb.bundle
            # Test valid SA variants
            for v_label, v_input in _generate_valid_sa_variants(b):
                res.variants_tested += 1
                outcome = grade_bundle_input(b, v_input)
                if not outcome.is_correct:
                    res.false_negatives += 1
                    res.passed = False
                    dedup_key = (tid, v_label)
                    if dedup_key not in fn_reported_tasks:
                        fn_reported_tasks.add(dedup_key)
                        res.issues.append(
                            IssueItem(
                                agent="Adversarial Grader",
                                severity="critical",
                                category="grading_false_negative",
                                location=f"{tid} (KP={sb.kp}, seed={sb.seed})",
                                summary=(
                                    f"Valid SA variant '{v_label}' ({v_input!r}) was rejected "
                                    f"with {outcome.reason}: {outcome.detail_message} "
                                    f"(target={b.canonical_expr_strings!r})."
                                ),
                                fix_instruction=(
                                    f"Update grading or canonical answer formatting for task '{tid}' "
                                    f"so valid SA input {v_input!r} grades as CORRECT."
                                ),
                            )
                        )

            # Test Echo / False-Positive attacks
            for a_label, a_input in _generate_echo_attacks(b):
                res.echo_attacks_tested += 1
                outcome = grade_bundle_input(b, a_input)
                if outcome.is_correct:
                    res.false_positives += 1
                    res.passed = False
                    dedup_key = (tid, a_label)
                    if dedup_key not in fp_reported_tasks:
                        fp_reported_tasks.add(dedup_key)
                        res.issues.append(
                            IssueItem(
                                agent="Adversarial Grader",
                                severity="critical",
                                category="grading_false_positive",
                                location=f"{tid} (KP={sb.kp}, seed={sb.seed})",
                                summary=(
                                    f"Echo/false-positive attack '{a_label}' ({a_input!r}) was falsely "
                                    f"accepted as CORRECT! Prompt: {b.prompt_sa_latex!r}; "
                                    f"Target: {b.canonical_expr_strings!r}."
                                ),
                                fix_instruction=(
                                    f"Enforce a strict RequiredASTForm or structural raw-input guard "
                                    f"for task '{tid}' so unsimplified/echo input {a_input!r} is rejected."
                                ),
                            )
                        )

            # Wave 5A Rubric (b): Strict degree symbol ('°') enforcement on geometry angle answers.
            deg_findings = check_geometry_degree_symbol_grading(
                b, node_id=node_id, tier=sb.kp, seed=sb.seed
            )
            for deg_f in deg_findings:
                res.passed = False
                dedup_key = (tid, deg_f.guard)
                if dedup_key not in fp_reported_tasks:
                    fp_reported_tasks.add(dedup_key)
                    res.issues.append(
                        IssueItem(
                            agent="Adversarial Grader",
                            severity="high",
                            category="missing_degree_symbol_enforcement",
                            location=f"{tid} (KP={sb.kp}, seed={sb.seed})",
                            summary=deg_f.detail,
                            fix_instruction=(
                                f"Enforce strict '°' grading with diagnostic code "
                                f"'MISSING_DEGREE_SYMBOL' on angle task '{tid}' while keeping "
                                "side lengths (cm/m/mm) and side counts (n) degree-free."
                            ),
                        )
                    )

    # 3. Synthesize and verify EVERY trap_id in spec.json
    traps = spec.get("trap_diagnostics", [])
    res.traps_total = len(traps)

    for trap in traps:
        trap_id = str(trap.get("trap_id", "<unnamed>"))
        expected_fb = str(trap.get("feedback", "")).strip()
        applies = list(trap.get("applies_to_tasks") or _all_spec_task_ids(spec))
        candidate_bundles: list[SampledBundle] = []
        for tid in applies:
            candidate_bundles.extend(by_task.get(tid, []))

        triggered = False
        parse_err: str | None = None
        last_tried: str | None = None
        last_actual_fb: str | None = None
        false_correct_on_trap = False

        for sb in candidate_bundles:
            b = sb.bundle
            synth_inputs, p_err = synthesize_trap_inputs_for_bundle(trap, b)
            if p_err:
                parse_err = p_err
                break
            for raw_trap in synth_inputs:
                last_tried = raw_trap
                # Must never grade as CORRECT
                g_out = grade_bundle_input(b, raw_trap)
                if g_out.is_correct:
                    false_correct_on_trap = True
                    continue
                try:
                    actual_fb = evaluate_trap_diagnostics(
                        b.trap_diagnostics_spec,
                        task_id=b.task_id,
                        raw_input=raw_trap,
                        seed_parameters=b.seed_parameters,
                        strict=True,
                    )
                except Exception as exc:
                    parse_err = f"{type(exc).__name__}: {exc}"
                    actual_fb = None
                last_actual_fb = actual_fb
                if actual_fb is not None and actual_fb.strip() == expected_fb:
                    triggered = True
                    res.trap_results.append(
                        {
                            "trap_id": trap_id,
                            "status": "PASS",
                            "task_id": b.task_id,
                            "seed": sb.seed,
                            "synthesized_input": raw_trap,
                        }
                    )
                    break
            if triggered:
                break

        if triggered:
            res.traps_verified += 1
        else:
            res.passed = False
            reason_detail = (
                parse_err
                if parse_err
                else (
                    f"Synthesized trap input {last_tried!r} was falsely graded CORRECT!"
                    if false_correct_on_trap
                    else (
                        f"Synthesized trap input {last_tried!r} returned feedback={last_actual_fb!r} "
                        f"instead of expected trap feedback."
                    )
                )
            )
            res.trap_results.append(
                {
                    "trap_id": trap_id,
                    "status": "FAIL",
                    "task_id": applies[0] if applies else "",
                    "seed": None,
                    "synthesized_input": last_tried or "<none>",
                    "reason": reason_detail,
                }
            )
            res.issues.append(
                IssueItem(
                    agent="Adversarial Grader",
                    severity="critical" if false_correct_on_trap else "high",
                    category="trap_diagnostic_failure",
                    location=f"trap:{trap_id} ({', '.join(applies)})",
                    summary=f"Trap '{trap_id}' failed to trigger exact expected feedback. {reason_detail}",
                    fix_instruction=(
                        f"Fix trigger_condition ({trap.get('trigger_condition')!r}) for trap '{trap_id}' "
                        f"in blueprints/{node_id}/spec.json (or its bindings in spec_engine.py) so it is "
                        "valid Python using bound variables and triggers the exact expected feedback."
                    ),
                )
            )

    # 4. Worked & Twin Example Concept Alignment (Check B — non-blocking high/medium findings)
    if all_sampled_bundles:
        res.issues.extend(
            audit_example_concept_alignment(
                node_id,
                spec,
                all_sampled_bundles,
                twin_by_key=twin_by_key,
            )
        )

    return res


# ---------------------------------------------------------------------------
# AGENT 2: Seed & Diversity + Mobile Width Auditor (Deterministic Python)
# ---------------------------------------------------------------------------


@dataclass
class Agent2Result:
    passed: bool
    unique_answer_ratio: float
    shannon_entropy_bits: float
    max_answer_share_pct: float
    streak_collisions: int
    spoiler_collisions: int
    mobile_overflow_count: int
    mastery_sim_ok: bool
    issues: list[IssueItem] = field(default_factory=list)


_UNIT_ONLY_MATH_RE = re.compile(
    r"^(?:\\text\{R\}|R)?-?\d+(?:[.,]\d+)?(?:\s*(?:\\text\{[^}]+\}|\\ell|\^\d+|%|[a-zA-Z/]))*$"
)
_SCALAR_ANGLE_LITERAL_RE = re.compile(
    r"^-?\d+(?:\\,\d+)*(?:[.,]\d+)?(?:\^\{\\circ\}|\^\\circ|\\degree|°)$"
)


def _extract_lesson_worked_example_signatures(
    lesson_md: str,
) -> tuple[list[tuple[str, str]], list[tuple[str, frozenset[str]]]]:
    """Extract Worked Example signatures from ``lesson.md`` for anti-spoiler checks.

    Returns:
      - ``expr_sigs``: ``(heading, normalized_math_expr)`` for substantive symbolic/conversion expressions
      - ``word_num_sigs``: ``(heading, frozenset_of_numbers)`` for multi-number word problem statements
    """
    expr_sigs: list[tuple[str, str]] = []
    word_num_sigs: list[tuple[str, frozenset[str]]] = []
    lines = lesson_md.splitlines()
    in_we = False
    in_solution = False
    current_heading = ""
    stmt_lines: list[str] = []

    def _flush_stmt() -> None:
        if not stmt_lines or not current_heading:
            return
        block = " ".join(stmt_lines)
        # Extract multi-number word-problem signature (only if >= 3 distinct numbers in the statement)
        block_clean = re.sub(r"(?<=\d)(?:\\ |\\,)(?=\d)", "", block).replace("{,}", ",")
        nums = re.findall(r"\d+(?:[.,]\d+)?", block_clean)
        unique_nums = frozenset(n for n in nums if len(n) >= 2 or n not in {"1", "2", "3"})
        if len(unique_nums) >= 3 and len(block.split()) >= 14:
            word_num_sigs.append((current_heading, unique_nums))

    for line in lines:
        stripped = line.strip()
        if stripped.startswith("## "):
            _flush_stmt()
            stmt_lines = []
            if "worked example" in stripped.lower():
                in_we = True
                in_solution = False
                current_heading = stripped
            else:
                in_we = False
                in_solution = False
            continue
        if not in_we:
            continue
        if stripped.lower().startswith("**solution"):
            _flush_stmt()
            stmt_lines = []
            in_solution = True
            continue
        if in_solution or not stripped:
            continue

        stmt_lines.append(stripped)
        # Extract substantive inline $...$ expressions (exclude single plain unit scalars like 36\text{minutes})
        math_matches = list(re.finditer(r"(?<!\$)\$([^$]+)\$(?!\$)", stripped))
        is_short_math_item = len(stripped.split()) <= 16
        for m in math_matches:
            expr = m.group(1).strip()
            norm = _normalize_math_token(expr)
            if len(norm) < 4 or not re.search(r"\d", norm):
                continue
            # Exclude domain restrictions (x \neq 0, a \neq 0, b \neq 0), bare substitution values
            # (x = -4), and bare single-angle scalar literals (e.g. 90^\circ, 48^\circ, 52^\circ, 104^\circ)
            if (
                r"\neq" in norm
                or re.fullmatch(r"[a-zA-Z]=-?\d+(?:,\d+)?", norm)
                or _SCALAR_ANGLE_LITERAL_RE.fullmatch(norm)
            ):
                continue
            has_math_op = bool(
                re.search(r"(\^|\\sqrt|\\frac|\\times|\\div|\+|-|\(|=|\\overline)", norm)
            )
            if has_math_op and not _UNIT_ONLY_MATH_RE.fullmatch(norm):
                expr_sigs.append((current_heading, norm))
            elif is_short_math_item and len(norm) >= 5 and not _UNIT_ONLY_MATH_RE.fullmatch(norm):
                expr_sigs.append((current_heading, norm))
            elif is_short_math_item and re.fullmatch(r"(?:0,\d{3,}|\d{4,})", norm):
                # Large integer or small decimal conversion target (e.g. 560 000 or 0,00032)
                expr_sigs.append((current_heading, norm))

    _flush_stmt()
    return expr_sigs, word_num_sigs


class _SimGraph:
    """Minimal graph stub for deterministic FSM mastery simulation (no 605-node DB required)."""

    def get_ancestors_within_hops(self, node_id: str, max_hops: int = 3) -> dict[str, int]:
        _ = node_id, max_hops
        return {}

    def get_fire_ancestor_credits(
        self,
        node_id: str,
        gamma: float = 0.5,
        max_hops: int = 3,
    ) -> dict[str, float]:
        _ = node_id, gamma, max_hops
        return {}

    def get_prerequisites(self, node_id: str) -> list[str]:
        _ = node_id
        return []


def _simulate_mastery_streak(node_id: str, policy: MasteryPolicy) -> list[str]:
    """Simulate clean mastery, miss-and-recover, format intercept, and S4 remediation."""
    errors: list[str] = []
    req = policy.mastery_streak_required

    # 1. Clean mastery via compute_kp_mastery_state
    clean_events = [
        (EvaluationStatusEnum.CORRECT.value, FSMStateEnum.COMPLETED.value)
        for _ in range(req)
    ]
    st_clean = compute_kp_mastery_state(clean_events, mastery_policy=policy)
    if not st_clean.mastered or st_clean.streak != req:
        errors.append(
            f"Clean {req}-streak failed to master under {policy.streak_reset_policy}: {st_clean}"
        )

    # 2. Miss at (req - 1) then recover
    pre_miss = [
        (EvaluationStatusEnum.CORRECT.value, FSMStateEnum.COMPLETED.value)
        for _ in range(max(1, req - 1))
    ]
    miss_event = [(EvaluationStatusEnum.INCORRECT.value, FSMStateEnum.S1_SOCRATIC_RETRY.value)]
    st_after_miss = compute_kp_mastery_state(pre_miss + miss_event, mastery_policy=policy)
    expected_after_miss = (
        max(0, max(1, req - 1) - 1) if policy.streak_reset_policy == "soft_decrement" else 0
    )
    if st_after_miss.streak != expected_after_miss or st_after_miss.mastered:
        errors.append(
            f"Post-miss streak mismatch for '{policy.streak_reset_policy}': "
            f"expected {expected_after_miss}, got {st_after_miss.streak}"
        )

    needed_to_recover = req - expected_after_miss
    recover_events = [
        (EvaluationStatusEnum.CORRECT.value, FSMStateEnum.COMPLETED.value)
        for _ in range(needed_to_recover)
    ]
    st_recovered = compute_kp_mastery_state(
        pre_miss + miss_event + recover_events, mastery_policy=policy
    )
    if not st_recovered.mastered:
        errors.append(
            f"Soft-lock detected: learner could not recover mastery in {needed_to_recover} passes "
            f"after miss under '{policy.streak_reset_policy}'."
        )

    # 3. FORMAT_INTERCEPT neutrality
    fi_event = [(EvaluationStatusEnum.FORMAT_INTERCEPT.value, FSMStateEnum.S0_ACTIVE.value)]
    st_fi = compute_kp_mastery_state(pre_miss + fi_event, mastery_policy=policy)
    if st_fi.streak != max(1, req - 1):
        errors.append(f"FORMAT_INTERCEPT altered streak: expected {max(1, req - 1)}, got {st_fi.streak}")

    # 4. Full FSM state transition simulation: S0 fail -> S1 fail -> S4 remediation pass -> S0 clean mastery
    now = datetime.now(UTC)
    graph = _SimGraph()
    node_state = SimpleNamespace(
        node_id=node_id,
        status=NodeStatusEnum.UNLOCKED.value,
        consecutive_unassisted_passes=0,
        fsrs_stability=0.0,
        fsrs_difficulty=5.0,
        last_reviewed_at=None,
        next_due_at=None,
        reps=0,
        lapses=0,
    )
    session = SimpleNamespace(
        node_id=node_id,
        fsm_state=FSMStateEnum.S0_ACTIVE.value,
        error_count_in_state=0,
        socratic_step_index=0,
    )
    # Fail twice -> S4 remediation
    r1 = advance_perseverance_fsm(
        session, node_state, EvaluationStatusEnum.INCORRECT, graph, {}, now, mastery_policy=policy  # type: ignore[arg-type]
    )
    r2 = advance_perseverance_fsm(
        session, node_state, EvaluationStatusEnum.INCORRECT, graph, {}, now, mastery_policy=policy  # type: ignore[arg-type]
    )
    if r1.next_fsm_state != FSMStateEnum.S1_SOCRATIC_RETRY or r2.next_fsm_state != FSMStateEnum.S4_DOWNGRADE_L1:
        errors.append(f"Unexpected remediation transition: r1={r1.next_fsm_state}, r2={r2.next_fsm_state}")
    # Pass S4 remediation -> returns to S0_ACTIVE
    r3 = advance_perseverance_fsm(
        session, node_state, EvaluationStatusEnum.CORRECT, graph, {}, now, mastery_policy=policy  # type: ignore[arg-type]
    )
    if r3.next_fsm_state != FSMStateEnum.S0_ACTIVE:
        errors.append(f"Soft-lock in S4 remediation: did not return to S0_ACTIVE (got {r3.next_fsm_state})")
    # Complete mastery streak from S0_ACTIVE
    promoted = False
    for _ in range(req):
        session.fsm_state = FSMStateEnum.S0_ACTIVE.value
        res_pass = advance_perseverance_fsm(
            session, node_state, EvaluationStatusEnum.CORRECT, graph, {}, now, mastery_policy=policy  # type: ignore[arg-type]
        )
        promoted = promoted or res_pass.promoted_to_mastered
    if not promoted:
        errors.append(f"FSM soft-lock: failed to promote to MASTERED after {req} consecutive passes.")

    return errors


def _extract_display_equations(lesson_md: str) -> list[tuple[int, str]]:
    """Extract rendered display equations inside balanced ``$$...$$`` blocks from ``lesson.md``."""
    equations: list[tuple[int, str]] = []
    for match in re.finditer(r"\$\$([\s\S]*?)\$\$", lesson_md):
        start_line = lesson_md[: match.start()].count("\n") + 1
        body = match.group(1).strip()
        for offset, raw_line in enumerate(body.splitlines()):
            cleaned = raw_line.strip()
            if cleaned:
                equations.append((start_line + offset, cleaned))
    return equations


def run_agent2_seed_diversity_and_width(
    node_id: str,
    spec: dict[str, Any],
    lesson_md: str,
    pool_200: list[SampledBundle],
) -> Agent2Result:
    """Agent 2: Audit entropy, consecutive uniqueness, anti-spoilers, mastery FSM, and mobile width."""
    issues: list[IssueItem] = []
    passed = True

    # 1. Answer entropy & dominance (>15% on non-MCQ tasks -> high)
    all_answers = [
        "; ".join(sb.bundle.canonical_expr_strings).strip() for sb in pool_200
    ]
    unique_ratio = len(set(all_answers)) / max(1, len(all_answers))

    non_mcq = [
        sb for sb in pool_200
        if (sb.bundle.ui_input_type or "math_input") not in ("single_select_mcq", "multi_select_chips")
    ]
    ans_counts = Counter(
        "; ".join(sb.bundle.canonical_expr_strings).strip() for sb in non_mcq
    )
    total_non_mcq = len(non_mcq)
    shannon_h = 0.0
    max_share = 0.0
    if total_non_mcq > 0:
        for ans, cnt in ans_counts.items():
            p = cnt / total_non_mcq
            shannon_h -= p * math.log2(p)
            if p > max_share:
                max_share = p
            if p > MAX_ENTROPY_DOMINANCE:
                issues.append(
                    IssueItem(
                        agent="Seed & Width Auditor",
                        severity="high",
                        category="low_entropy",
                        location=f"{node_id} (non-MCQ answer pool)",
                        summary=(
                            f"Answer {ans!r} appears in {cnt}/{total_non_mcq} "
                            f"({p * 100:.1f}%) of non-MCQ seeds (> {MAX_ENTROPY_DOMINANCE * 100:.0f}% threshold)."
                        ),
                        fix_instruction=(
                            f"Widen parameter ranges or rebalance task selection in '{node_id}' "
                            "so no single non-MCQ answer exceeds 15% of generated seeds."
                        ),
                    )
                )
    else:
        # Compute entropy over all seeds for informational metric when node is pure chips/MCQ
        all_counts = Counter(all_answers)
        for cnt in all_counts.values():
            p = cnt / max(1, len(all_answers))
            shannon_h -= p * math.log2(p)
            max_share = max(max_share, p)

    # 2. Consecutive-seed prompt uniqueness (no duplicate prompts in any 5-streak window per KP)
    streak_collisions = 0
    by_kp: dict[int, list[SampledBundle]] = defaultdict(list)
    for sb in pool_200:
        by_kp[sb.kp].append(sb)

    reported_streak_kps: set[int] = set()
    for kp, items in sorted(by_kp.items()):
        items_sorted = sorted(items, key=lambda x: x.seed)
        prompts = [_prompt_uniqueness_key(x.bundle) for x in items_sorted]
        for i in range(len(prompts)):
            window = prompts[i : i + STREAK_UNIQUENESS_WINDOW]
            if len(window) > len(set(window)):
                streak_collisions += 1
                if kp not in reported_streak_kps:
                    reported_streak_kps.add(kp)
                    dup_prompt = Counter(window).most_common(1)[0][0]
                    issues.append(
                        IssueItem(
                            agent="Seed & Width Auditor",
                            severity="high",
                            category="duplicate_prompt_streak",
                            location=f"KP={kp}, seeds {items_sorted[i].seed}..{items_sorted[min(len(items_sorted)-1, i+STREAK_UNIQUENESS_WINDOW-1)].seed}",
                            summary=(
                                f"Duplicate prompt detected within a {STREAK_UNIQUENESS_WINDOW}-seed "
                                f"window at KP={kp}: {dup_prompt[:110]!r}"
                            ),
                            fix_instruction=(
                                f"Expand parameter pool or add anti-repeat seed diversity for KP={kp} "
                                f"in '{node_id}' so no identical prompt repeats within 5 consecutive seeds."
                            ),
                        )
                    )

    # 3. Anti-spoiler collisions (generated seed matches a worked example in lesson.md)
    we_exprs, we_word_nums = _extract_lesson_worked_example_signatures(lesson_md)
    spoiler_collisions = 0
    reported_spoilers: set[tuple[str, str]] = set()

    for sb in pool_200:
        b = sb.bundle
        prompt_math_norms = {
            tok
            for m in re.finditer(r"(?<!\$)\$([^$]+)\$(?!\$)", b.prompt_sa_latex)
            for tok in (_normalize_math_token(m.group(1)),)
            if len(tok) >= 4 and not _SCALAR_ANGLE_LITERAL_RE.fullmatch(tok)
        }
        for heading, we_norm in we_exprs:
            if we_norm in prompt_math_norms:
                spoiler_collisions += 1
                sp_key = (b.task_id or "", we_norm)
                if sp_key not in reported_spoilers:
                    reported_spoilers.add(sp_key)
                    issues.append(
                        IssueItem(
                            agent="Seed & Width Auditor",
                            severity="high",
                            category="anti_spoiler_collision",
                            location=f"{b.task_id} (KP={sb.kp}, seed={sb.seed}) vs {heading}",
                            summary=(
                                f"Generated prompt expression '{we_norm}' collides with "
                                f"worked example expression in lesson.md ({heading})."
                            ),
                            fix_instruction=(
                                f"Add a parameter constraint in '{node_id}' ({b.task_id}) to exclude "
                                f"the worked example expression '{we_norm}' from lesson.md."
                            ),
                        )
                    )

        # Multi-number word problem collision check (all key numbers of a worked example present)
        if we_word_nums and len(b.prompt_sa_latex.split()) >= 14:
            prompt_clean = re.sub(
                r"(?<=\d)(?:\\ |\\,)(?=\d)", "", b.prompt_sa_latex
            ).replace("{,}", ",")
            prompt_nums = frozenset(re.findall(r"\d+(?:[.,]\d+)?", prompt_clean))
            for heading, we_num_set in we_word_nums:
                if we_num_set.issubset(prompt_nums):
                    spoiler_collisions += 1
                    sig_str = ",".join(sorted(we_num_set))
                    sp_key = (b.task_id or "", sig_str)
                    if sp_key not in reported_spoilers:
                        reported_spoilers.add(sp_key)
                        issues.append(
                            IssueItem(
                                agent="Seed & Width Auditor",
                                severity="high",
                                category="anti_spoiler_collision",
                                location=f"{b.task_id} (KP={sb.kp}, seed={sb.seed}) vs {heading}",
                                summary=(
                                    f"Generated word problem shares identical numbers {{{sig_str}}} "
                                    f"with worked example in lesson.md ({heading})."
                                ),
                                fix_instruction=(
                                    f"Add a parameter constraint in '{node_id}' ({b.task_id}) to exclude "
                                    f"the worked example number combination {{{sig_str}}}."
                                ),
                            )
                        )

        # Also verify bundle's own worked_example prompt never equals the practice prompt
        if b.worked_example is not None:
            if _normalize_prompt_key(b.worked_example.example_prompt_sa_latex) == _normalize_prompt_key(
                b.prompt_sa_latex
            ):
                spoiler_collisions += 1
                sp_key = (b.task_id or "", "self_we_collision")
                if sp_key not in reported_spoilers:
                    reported_spoilers.add(sp_key)
                    issues.append(
                        IssueItem(
                            agent="Seed & Width Auditor",
                            severity="high",
                            category="anti_spoiler_collision",
                            location=f"{b.task_id} (KP={sb.kp}, seed={sb.seed})",
                            summary="Generated practice prompt is identical to its own interactive worked_example prompt.",
                            fix_instruction=(
                                f"Ensure the interactive worked_example uses a distinct twin seed/numbers "
                                f"from the practice prompt in '{b.task_id}'."
                            ),
                        )
                    )

    # 4. Mastery streak simulation (hard_reset / soft_decrement) — verify no soft-locks
    mastery_sim_ok = True
    try:
        policy = get_mastery_policy_for_node(node_id)
        if policy is None:
            raise ValueError(f"Could not resolve MasteryPolicy for '{node_id}'")
        validate_locked_mastery_rules(
            working_mode=policy.working_mode,
            mastery_streak_required=policy.mastery_streak_required,
            streak_reset_policy=policy.streak_reset_policy,
            node_id=node_id,
        )
        sim_errors = _simulate_mastery_streak(node_id, policy)
        if sim_errors:
            mastery_sim_ok = False
            passed = False
            for err in sim_errors:
                issues.append(
                    IssueItem(
                        agent="Seed & Width Auditor",
                        severity="critical",
                        category="mastery_soft_lock",
                        location=f"{node_id} ({policy.working_mode}/{policy.streak_reset_policy})",
                        summary=err,
                        fix_instruction=(
                            f"Fix locked mastery streak/reset configuration or FSM transition "
                            f"for '{node_id}' so learners can cleanly reach mastery."
                        ),
                    )
                )
    except Exception as exc:
        mastery_sim_ok = False
        passed = False
        issues.append(
            IssueItem(
                agent="Seed & Width Auditor",
                severity="critical",
                category="mastery_policy_error",
                location=f"{node_id}/spec.json",
                summary=f"Mastery policy validation failed: {exc}",
                fix_instruction=(
                    "Ensure working_mode, mastery_streak_required, and streak_reset_policy "
                    "obey locked mastery rules in spec.json."
                ),
            )
        )

    # 5. Mobile-first KaTeX width audit (> 95 chars -> medium)
    mobile_overflow_count = 0

    # 5a. Display equations $$...$$ in lesson.md
    for line_no, eq_text in _extract_display_equations(lesson_md):
        if len(eq_text) > MOBILE_KATEX_MAX_CHARS:
            mobile_overflow_count += 1
            issues.append(
                IssueItem(
                    agent="Seed & Width Auditor",
                    severity="medium",
                    category="mobile_katex_overflow",
                    location=f"lesson.md line {line_no}",
                    summary=(
                        f"Display equation ($$...$$) is {len(eq_text)} chars (> {MOBILE_KATEX_MAX_CHARS} "
                        f"mobile width limit): {eq_text[:100]}..."
                    ),
                    fix_instruction=(
                        f"Split or shorten the display equation at lesson.md line {line_no} "
                        f"into <= {MOBILE_KATEX_MAX_CHARS} chars per line to prevent horizontal mobile overflow."
                    ),
                )
            )

    # 5b. Solution steps across 200 seeds (deduplicated per (task_id, step_index), recording worst length)
    worst_step_overflow: dict[tuple[str, int], tuple[int, int, str]] = {}
    for sb in pool_200:
        b = sb.bundle
        tid = b.task_id or "<unknown>"
        for s_idx, step_str in enumerate(b.solution_steps_sa_latex or [], start=1):
            step_clean = step_str.strip()
            if len(step_clean) > MOBILE_KATEX_MAX_CHARS:
                key = (tid, s_idx)
                prev = worst_step_overflow.get(key)
                if prev is None or len(step_clean) > prev[0]:
                    worst_step_overflow[key] = (len(step_clean), sb.seed, step_clean)

    for (tid, s_idx), (char_len, worst_seed, step_txt) in sorted(worst_step_overflow.items()):
        mobile_overflow_count += 1
        issues.append(
            IssueItem(
                agent="Seed & Width Auditor",
                severity="medium",
                category="mobile_katex_overflow",
                location=f"{tid} solution step {s_idx} (e.g. seed={worst_seed})",
                summary=(
                    f"Solution step is {char_len} chars (> {MOBILE_KATEX_MAX_CHARS} mobile width limit): "
                    f"{step_txt[:100]}{'...' if len(step_txt) > 100 else ''}"
                ),
                fix_instruction=(
                    f"Break solution step {s_idx} in '{tid}' into shorter mobile-friendly lines "
                    f"(<= {MOBILE_KATEX_MAX_CHARS} characters each) in blueprints/{node_id}/spec.json."
                ),
            )
        )

    # 6. SA CAPS Terminology Precision audit (Check A — non-CAPS number-set phrases -> high)
    issues.extend(audit_caps_terminology_precision(node_id, spec, lesson_md, pool_200))

    # 7. Wave 5A Geometry Hygiene audit (Rubric items c, d, e: lesson diagrams, arcs/diagonals, '∥gram')
    issues.extend(audit_wave5a_geometry_hygiene(node_id, spec, lesson_md, pool_200))

    return Agent2Result(
        passed=passed,
        unique_answer_ratio=round(unique_ratio, 4),
        shannon_entropy_bits=round(shannon_h, 3),
        max_answer_share_pct=round(max_share * 100.0, 2),
        streak_collisions=streak_collisions,
        spoiler_collisions=spoiler_collisions,
        mobile_overflow_count=mobile_overflow_count,
        mastery_sim_ok=mastery_sim_ok,
        issues=issues,
    )


# ---------------------------------------------------------------------------
# Gemini Structured-Output Helper with Exponential Backoff
# ---------------------------------------------------------------------------


FALLBACK_MODEL_CHAIN: tuple[str, ...] = (
    "gemini-3.6-flash",
    "gemini-3.5-flash-lite",
)


async def _call_gemini_structured(
    client: genai.Client,
    *,
    system_instruction: str,
    user_prompt: str,
    response_schema: type[BaseModel],
    model: str = MODEL_NAME,
    max_attempts: int = 8,
) -> BaseModel:
    """Call Gemini with structured JSON output, resilient retry, and automatic 429 model fallback."""
    models_to_try: list[str] = [model]
    for fb_model in FALLBACK_MODEL_CHAIN:
        if fb_model not in models_to_try:
            models_to_try.append(fb_model)

    last_exc: Exception | None = None
    for m_idx, current_model in enumerate(models_to_try):
        next_model = models_to_try[m_idx + 1] if m_idx + 1 < len(models_to_try) else None
        for attempt in range(1, max_attempts + 1):
            try:
                config = types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    response_mime_type="application/json",
                    response_schema=response_schema,
                    temperature=0.1,
                )
                response = await asyncio.to_thread(
                    client.models.generate_content,
                    model=current_model,
                    contents=user_prompt,
                    config=config,
                )
                raw_text = response.text or ""
                return response_schema.model_validate_json(raw_text)
            except Exception as exc:
                last_exc = exc
                err_s = str(exc)
                is_quota_429 = "429" in err_s or "RESOURCE_EXHAUSTED" in err_s
                retryable = is_quota_429 or any(
                    code in err_s
                    for code in (
                        "503",
                        "504",
                        "UNAVAILABLE",
                        "DEADLINE_EXCEEDED",
                        "timeout",
                        "Timeout",
                        "500",
                    )
                )
                m_delay = re.search(r"retryDelay['\"]?\s*[:=]\s*['\"]?(\d+(?:\.\d+)?)s", err_s)
                raw_delay = float(m_delay.group(1)) if m_delay else None
                is_daily_quota = is_quota_429 and (
                    (raw_delay is not None and raw_delay > 300)
                    or "per day" in err_s.lower()
                    or "perday" in err_s.lower()
                )

                if is_daily_quota:
                    if next_model is not None:
                        print(
                            f"  [FALLBACK] {current_model} hit 429 RESOURCE_EXHAUSTED daily quota; "
                            f"switching to {next_model}.",
                            flush=True,
                        )
                        break
                    raise RuntimeError(
                        f"Daily quota exceeded for {current_model}: {err_s[:300]}"
                    ) from exc

                if not retryable or attempt == max_attempts:
                    if is_quota_429 and next_model is not None:
                        print(
                            f"  [FALLBACK] {current_model} exhausted retries on 429 RESOURCE_EXHAUSTED; "
                            f"switching to {next_model}.",
                            flush=True,
                        )
                        break
                    raise

                # Respect server-suggested retryDelay when present, capped at 65s
                if raw_delay is not None:
                    wait_s = min(65.0, raw_delay + 2.0)
                else:
                    wait_s = min(65.0, (2.2 ** attempt) + (attempt * 1.5))
                print(
                    f"  [retry {attempt}/{max_attempts}] {current_model} transient error ({err_s[:180]}...); "
                    f"sleeping {wait_s:.1f}s",
                    flush=True,
                )
                await asyncio.sleep(wait_s)
    assert last_exc is not None
    raise last_exc


# ---------------------------------------------------------------------------
# AGENT 3: Blind Solver (gemini-3.8-flash, 12 stripped seeds)
# ---------------------------------------------------------------------------


@dataclass
class Agent3Result:
    agreement_pct: float
    total_checked: int
    agreed_count: int
    visual_skipped_count: int = 0
    details: list[dict[str, Any]] = field(default_factory=list)
    issues: list[IssueItem] = field(default_factory=list)


def _select_blind_solver_samples(
    spec: dict[str, Any],
    by_task: dict[str, list[SampledBundle]],
    count: int = BLIND_SOLVER_SAMPLE_COUNT,
) -> list[SampledBundle]:
    """Select ``count`` diverse seeds covering EVERY ``task_id`` in ``spec``."""
    all_tids = _all_spec_task_ids(spec)
    selected: list[SampledBundle] = []
    used_keys: set[tuple[int, int, str]] = set()

    # Round-robin across all task_ids until we reach `count`
    round_idx = 0
    while len(selected) < count and round_idx < 25:
        added_this_round = False
        for tid in all_tids:
            if len(selected) >= count:
                break
            task_samples = by_task.get(tid, [])
            if round_idx < len(task_samples):
                # Spread seeds across the list
                stride_idx = (round_idx * 7) % len(task_samples)
                sb = task_samples[stride_idx]
                key = (sb.kp, sb.seed, tid)
                if key not in used_keys:
                    used_keys.add(key)
                    selected.append(sb)
                    added_this_round = True
        if not added_this_round:
            break
        round_idx += 1

    return selected


def _build_stripped_item_payload(sb: SampledBundle) -> dict[str, Any]:
    """Return ONLY student-visible prompt & UI input metadata (zero spoilers)."""
    b = sb.bundle
    ui = b.ui_input_type or "math_input"
    mode = b.grading_mode or "symbolic_exact"
    payload: dict[str, Any] = {
        "seed": sb.seed,
        "task_id": b.task_id,
        "prompt": b.prompt_sa_latex,
        "ui_input_type": ui,
        "calculator_policy": b.calculator_policy or "allowed",
    }

    if ui == "single_select_mcq" and b.mc_options:
        payload["options"] = {o.option_id: o.label_sa_latex for o in b.mc_options}
        payload["answer_format_instruction"] = (
            "Return ONLY the single correct option letter (A, B, C, or D)."
        )
    elif mode == "geometry_statement_reason" and b.statement_reason_spec is not None:
        sr = b.statement_reason_spec
        payload["reason_bank"] = list(sr.reason_bank)
        if len(sr.rows) > 1:
            payload["rows_count"] = len(sr.rows)
            payload["answer_format_instruction"] = (
                f"Return EXACTLY {len(sr.rows)} lines separated by '\\n', one per step, "
                "each in the exact format '<numeric/algebraic value> | <exact chosen reason from reason_bank>'. "
                "Always include the degree symbol '°' on angle answers in degrees (e.g. '68° | sum of ∠s in △'), "
                "while omitting '°' on side lengths (cm/m/mm) and polygon side counts n. "
                "Copy the chosen reason verbatim from reason_bank (no extra prose)."
            )
        else:
            payload["answer_format_instruction"] = (
                "Return ONLY '<numeric/algebraic value> | <exact chosen reason from reason_bank>' "
                "(e.g. '68° | sum of ∠s in △' for an angle in degrees, '12 | Pythagoras' for a side length, "
                "or '7 | sum of int. ∠s of n-gon = (n - 2) × 180°' for a polygon side count n). "
                "Always include the degree symbol '°' when the question asks for an angle in degrees, "
                "and omit '°' for side lengths or counts. Copy the chosen reason verbatim from reason_bank (no extra prose)."
            )
    elif ui == "multi_select_chips" or mode == "set_classification":
        payload["allowed_chips"] = ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"]
        payload["answer_format_instruction"] = (
            "Return ALL applicable number set chips separated by '; ' using exact labels from allowed_chips "
            "(e.g. 'N; N0; Z; Q; R' or 'Q; R' or 'Non-Real' or 'Undefined'). "
            "Note SA CAPS convention: N = {1, 2, 3, ...} (excludes 0), N0 = {0, 1, 2, ...}."
        )
    elif ui == "two_box_bounds" or mode == "integer_bounds":
        payload["answer_format_instruction"] = (
            "Return the two consecutive integers separated by '; ' (e.g. '3; 4')."
        )
    elif ui == "multi_line_steps":
        num_steps = len(b.canonical_expr_strings)
        payload["required_step_lines"] = num_steps
        payload["answer_format_instruction"] = (
            f"Return EXACTLY {num_steps} working lines separated by '\\n' (newline), "
            "showing each standard CAPS step on its own line:\n"
            "- If there is a coefficient in front of the power (like c * b^(...) = rhs), Line 1 isolates b^(...) = rhs/c, "
            "Line 2 rewrites RHS as prime power b^k, Line 3 is 'x = <value>'.\n"
            "- If RHS is a unit fraction 1/N, Line 1 rewrites denominator in exponential form (b^x = 1/b^k), "
            "Line 2 uses negative exponent law (b^x = b^(-k)), Line 3 is 'x = -k'.\n"
            "- If changing both bases (like (p^2)^(x+s) = p^k), Line 1 writes (p^2)^(x+s) = p^k, "
            "Line 2 multiplies exponents p^(2x+2s) = p^k, Line 3 equates exponents 2x+2s = k, Line 4 is 'x = <value>'.\n"
            "- Otherwise Line 1 rewrites RHS with same prime base (b^(...) = b^k), Line 2 equates exponents, "
            "Line 3 is 'x = <value>'."
        )
    elif ui == "sketch_with_self_check" or b.sketch_task is not None:
        num_anchors = len(b.canonical_expr_strings)
        if num_anchors > 1:
            payload["answer_format_instruction"] = (
                f"Return all {num_anchors} required anchor coordinates in SA '(x ; y)' form "
                "separated by ' | ' (e.g. '(0 ; -2) | (2 ; 0)'). Use decimal commas if needed."
            )
        else:
            payload["answer_format_instruction"] = (
                "Return ONLY the required anchor coordinate in SA '(x ; y)' form "
                "(e.g. '(2 ; 4)'). Use decimal commas if needed."
            )
    elif ui == "multi_part_inputs":
        num_parts = len(b.canonical_expr_strings)
        payload["expected_parts_count"] = num_parts
        payload["answer_format_instruction"] = (
            f"Return all {num_parts} part answers in exact (a), (b), ... order separated by '; '. "
            "Use plain numbers (e.g. '1250,50; 8500,00') or exact requested label ('Surplus', 'Deficit', "
            "'Straight line', 'Hyperbola') without extra prose."
        )
    elif mode == "ratio_exact":
        payload["answer_format_instruction"] = (
            "Return ONLY the simplified whole-number ratio using a colon (e.g. '3:5')."
        )
    elif mode == "currency_rounded":
        payload["answer_format_instruction"] = (
            "Return ONLY the final numeric currency amount rounded to 2 decimal places (e.g. '1250,50')."
        )
    elif mode == "numeric_rounded":
        dp = (b.rounding or {}).get("decimal_places")
        dp_hint = f" rounded to {dp} decimal places" if dp is not None else ""
        payload["answer_format_instruction"] = (
            f"Return ONLY the plain ordinary number in standard notation{dp_hint} (no scientific notation, no extra text)."
        )
    else:
        if b.required_ast_form == RequiredASTForm.SCIENTIFIC_NOTATION:
            payload["answer_format_instruction"] = (
                "Return ONLY the answer in strict scientific notation a * 10^n with 1 <= |a| < 10 "
                "(e.g. '4,5 * 10^6' or '3,2 * 10^-4')."
            )
        elif b.required_ast_form == RequiredASTForm.POSITIVE_EXPONENTS_ONLY:
            payload["answer_format_instruction"] = (
                "Return ONLY the simplified algebraic/numeric expression with POSITIVE exponents only "
                "(e.g. '3/(x^4)' or '12*a^3/(b^2)')."
            )
        elif b.task_id == "law_product_numeric_base":
            payload["answer_format_instruction"] = (
                "Return ONLY the answer as a single power in exponential form 'base^exponent' (e.g. '2^7'), "
                "do NOT evaluate it to a big integer."
            )
        elif b.task_id in ("prime_factorise_exponential", "prime_factorise_with_larger_primes"):
            payload["answer_format_instruction"] = (
                "Return ONLY the prime factorisation in exponential form using '*' and '^' (e.g. '2^3 * 3^2')."
            )
        elif is_geometry_angle_math_task(
            b.canonical_expr_strings,
            task_id=b.task_id,
            seed_parameters=b.seed_parameters,
        ):
            payload["answer_format_instruction"] = (
                "Return ONLY the angle answer in degrees INCLUDING the degree symbol '°' "
                "(e.g. '68°', no prose)."
            )
        else:
            payload["answer_format_instruction"] = (
                "Return ONLY the final simplified mathematical expression or value (no prose, no units; "
                "include '°' ONLY if the question asks for an angle in degrees)."
            )

    return payload


async def run_agent3_blind_solver(
    client: genai.Client,
    node_id: str,
    grade: int,
    spec: dict[str, Any],
    by_task: dict[str, list[SampledBundle]],
    model: str = MODEL_NAME,
) -> Agent3Result:
    """Agent 3: Independently solve 12 stripped seeds via Gemini and grade with Axiom."""
    samples = _select_blind_solver_samples(spec, by_task, count=BLIND_SOLVER_SAMPLE_COUNT)
    phase = get_phase_profile(grade)

    visual_samples = [sb for sb in samples if sb.bundle.diagram_spec is not None]
    text_samples = [sb for sb in samples if sb.bundle.diagram_spec is None]

    details: list[dict[str, Any]] = []
    issues: list[IssueItem] = []

    for sb in visual_samples:
        b = sb.bundle
        details.append(
            {
                "seed": sb.seed,
                "task_id": b.task_id or "",
                "blind_answer": "VISUAL_REQUIRED",
                "target_answer": "; ".join(b.canonical_expr_strings),
                "agreed": None,
                "status": "visual_required",
                "reason": "Skipped text-only blind solve: item requires diagram_spec visual.",
            }
        )

    if not text_samples:
        return Agent3Result(
            agreement_pct=100.0,
            total_checked=0,
            agreed_count=0,
            visual_skipped_count=len(visual_samples),
            details=details,
            issues=issues,
        )

    stripped_items = [_build_stripped_item_payload(sb) for sb in text_samples]
    system_instruction = (
        f"You are an expert South African CAPS Mathematics solver auditing a Grade {grade} "
        f"({phase['phase_name']}) node. Solve each problem independently from the prompt alone "
        "with 100% mathematical precision. Follow each problem's `answer_format_instruction` strictly. "
        "For geometry problems asking for an angle or unknown angle measure in degrees, ALWAYS include "
        "the degree symbol '°' (e.g. '68°' or '68° | sum of ∠s in △'); omit '°' on side lengths "
        "(cm/m/mm) and polygon side counts n. "
        "Return a JSON object matching the BlindSolverReport schema containing one BlindSolveItem "
        "for EVERY problem in the input list (exact matching `seed` and `task_id`)."
    )
    user_prompt = (
        f"Node: {node_id} — {spec.get('title')} (Grade {grade}, Topic: {spec.get('topic')})\n\n"
        f"Solve all {len(stripped_items)} problems independently:\n"
        f"{json.dumps(stripped_items, indent=2, ensure_ascii=False)}"
    )

    report = await _call_gemini_structured(
        client,
        system_instruction=system_instruction,
        user_prompt=user_prompt,
        response_schema=BlindSolverReport,
        model=model,
    )
    assert isinstance(report, BlindSolverReport)

    # Index responses by (seed, task_id)
    sol_map: dict[tuple[int, str], BlindSolveItem] = {
        (item.seed, item.task_id): item for item in report.solutions
    }

    agreed = 0

    for sb in text_samples:
        b = sb.bundle
        tid = b.task_id or ""
        item = sol_map.get((sb.seed, tid))
        if item is None:
            # Fallback lookup by seed only if model altered task_id slightly
            item = next((s for s in report.solutions if s.seed == sb.seed), None)

        if item is None:
            details.append(
                {
                    "seed": sb.seed,
                    "task_id": tid,
                    "blind_answer": "<MISSING>",
                    "target_answer": "; ".join(b.canonical_expr_strings),
                    "agreed": False,
                    "status": "fail",
                    "reason": "Blind Solver omitted this seed from its response.",
                }
            )
            issues.append(
                IssueItem(
                    agent="Blind Solver",
                    severity="critical",
                    category="blind_solver_mismatch",
                    location=f"{tid} (KP={sb.kp}, seed={sb.seed})",
                    summary="Blind Solver did not return a solution for this sampled seed.",
                    fix_instruction="Re-run or inspect prompt clarity for this seed.",
                )
            )
            continue

        # Normalize minor JSON double-escaped newlines for multi_line_steps / multi-row geometry
        computed = item.computed_answer.strip()
        if b.ui_input_type == "multi_line_steps":
            computed = computed.replace("\\n", "\n")
        elif (
            b.grading_mode == "geometry_statement_reason"
            and b.statement_reason_spec is not None
            and len(b.statement_reason_spec.rows) > 1
        ):
            computed = re.sub(r"\\n(?![a-zA-Z])", "\n", computed)
        outcome = grade_bundle_input(b, computed)
        if outcome.is_correct:
            agreed += 1
            details.append(
                {
                    "seed": sb.seed,
                    "task_id": tid,
                    "blind_answer": computed,
                    "target_answer": "; ".join(b.canonical_expr_strings),
                    "agreed": True,
                    "status": "pass",
                    "reason": item.reasoning_brief,
                }
            )
        else:
            details.append(
                {
                    "seed": sb.seed,
                    "task_id": tid,
                    "blind_answer": computed,
                    "target_answer": "; ".join(b.canonical_expr_strings),
                    "agreed": False,
                    "status": "fail",
                    "reason": f"{outcome.reason}: {outcome.detail_message} | Solver: {item.reasoning_brief}",
                }
            )
            issues.append(
                IssueItem(
                    agent="Blind Solver",
                    severity="critical",
                    category="blind_solver_mismatch",
                    location=f"{tid} (KP={sb.kp}, seed={sb.seed})",
                    summary=(
                        f"Blind Solver computed {computed!r} vs target {b.canonical_expr_strings!r} "
                        f"({outcome.reason}: {outcome.detail_message}). "
                        f"Prompt: {b.prompt_sa_latex!r}. Reasoning: {item.reasoning_brief}"
                    ),
                    fix_instruction=(
                        f"Audit the prompt wording, target_answer formula, or grading acceptance for "
                        f"'{tid}' (seed={sb.seed}) to resolve the discrepancy between independent "
                        f"answer {computed!r} and target {b.canonical_expr_strings!r}."
                    ),
                )
            )

    total = len(text_samples)
    pct = round((agreed / max(1, total)) * 100.0, 2)
    return Agent3Result(
        agreement_pct=pct,
        total_checked=total,
        agreed_count=agreed,
        visual_skipped_count=len(visual_samples),
        details=details,
        issues=issues,
    )


# ---------------------------------------------------------------------------
# AGENT 4: Grade-Adaptive EFAL Learner Persona (gemini-3.8-flash)
# ---------------------------------------------------------------------------


@dataclass
class Agent4Result:
    report: LearnerAuditReport
    issues: list[IssueItem] = field(default_factory=list)


def _select_diverse_prompts(
    spec: dict[str, Any],
    by_task: dict[str, list[SampledBundle]],
    count: int = LEARNER_PROMPT_SAMPLE_COUNT,
) -> list[dict[str, Any]]:
    tier_map = _task_tier_map(spec)
    samples = _select_blind_solver_samples(spec, by_task, count=count)
    out: list[dict[str, Any]] = []
    for sb in samples:
        b = sb.bundle
        item: dict[str, Any] = {
            "tier": tier_map.get(b.task_id or "", f"KP{sb.kp}"),
            "task_id": b.task_id,
            "seed": sb.seed,
            "ui_input_type": b.ui_input_type,
            "prompt": b.prompt_sa_latex,
        }
        if b.ui_input_type == "single_select_mcq" and b.mc_options:
            item["options"] = [f"{o.option_id}: {o.label_sa_latex}" for o in b.mc_options]
        out.append(item)
    return out


async def run_agent4_efal_learner(
    client: genai.Client,
    node_id: str,
    grade: int,
    spec: dict[str, Any],
    lesson_md: str,
    by_task: dict[str, list[SampledBundle]],
    model: str = MODEL_NAME,
) -> Agent4Result:
    """Agent 4: Audit lesson.md + 6 prompts as a struggling SA Grade N EFAL learner."""
    phase = get_phase_profile(grade)
    sampled_prompts = _select_diverse_prompts(spec, by_task, count=LEARNER_PROMPT_SAMPLE_COUNT)

    system_instruction = (
        f"{phase['learner_profile']}\n\n"
        "You are auditing a South African CAPS Mathematics micro-lesson (`lesson.md`) and 6 practice "
        "prompts (Q1-Q5) for Axiom. Flag ONLY genuine, concrete defects:\n"
        "1. `jargon_flags`: Unexplained mathematical or English jargon in `lesson.md` or prompts, "
        "or important terms used in the lesson/prompts that are missing from `## Key Vocabulary`.\n"
        "2. `instruction_clarity_flags`: Ambiguous instructions (e.g., unclear rounding, unclear units, "
        "unclear input format, confusing phrasing for an EFAL learner, OR geometry prompt/reason ambiguity "
        "where multiple valid SA CAPS geometric reasons or algebraic setups could apply without clear "
        "guidance, OR missing '°' unit expectations on angle answers).\n"
        "3. `cognitive_leap_flags`: Unbridged conceptual jumps between the Worked Examples in `lesson.md` "
        "and the Q1-Q5 practice prompts — for geometry nodes (`gr9_ssg_*`), explicitly flag any Worked "
        "Example or Watch Out / Trap item in `lesson.md` that is missing a visual ```geometry-diagram``` "
        "block, or any confusing diagram markings (unequal angles falsely sharing angle arcs, or diagonal "
        "labels drifting onto outer polygon sides).\n\n"
        "Severity calibration (BE DISCIPLINED — do not inflate severity):\n"
        "- `critical`: ONLY if a prompt is literally unsolvable, contradictory, or mathematically broken.\n"
        "- `high`: A major unexplained concept/jargon term or a steep unmodelled cognitive leap that "
        f"would block a Grade {grade} EFAL learner from attempting Q1-Q5.\n"
        "- `medium`: Noticeable EFAL friction (a missing Key Card entry, slightly ambiguous wording, "
        "or a mild step jump that could be smoother).\n"
        "- `low`: Minor wording polish.\n"
        "If an area is genuinely clear and well-scaffolded, return an EMPTY list `[]` for that flag list! "
        "Set `agent` to 'EFAL Learner Persona' on every IssueItem."
    )

    user_prompt = (
        f"Node: {node_id} — {spec.get('title')} (Grade {grade}, {phase['phase_name']})\n"
        f"Calculator Policy: {spec.get('calculator_policy')}\n\n"
        f"=== lesson.md ===\n{lesson_md}\n\n"
        f"=== 6 Sampled Practice Prompts (Q1-Q5) ===\n"
        f"{json.dumps(sampled_prompts, indent=2, ensure_ascii=False)}"
    )

    report = await _call_gemini_structured(
        client,
        system_instruction=system_instruction,
        user_prompt=user_prompt,
        response_schema=LearnerAuditReport,
        model=model,
    )
    assert isinstance(report, LearnerAuditReport)

    all_issues: list[IssueItem] = []
    for raw_item in (
        report.jargon_flags + report.instruction_clarity_flags + report.cognitive_leap_flags
    ):
        all_issues.append(raw_item.model_copy(update={"agent": "EFAL Learner Persona"}))

    return Agent4Result(report=report, issues=all_issues)


# ---------------------------------------------------------------------------
# AGENT 5: Grade-Adaptive CAPS & Direct Instruction Examiner (gemini-3.8-flash)
# ---------------------------------------------------------------------------


@dataclass
class Agent5Result:
    report: ExaminerAuditReport
    issues: list[IssueItem] = field(default_factory=list)


async def run_agent5_caps_examiner(
    client: genai.Client,
    node_id: str,
    grade: int,
    spec: dict[str, Any],
    lesson_md: str,
    by_task: dict[str, list[SampledBundle]],
    model: str = MODEL_NAME,
) -> Agent5Result:
    """Agent 5: Audit CAPS notation, Q1-Q5 progression, solution step gaps, and MCQ distractors."""
    phase = get_phase_profile(grade)
    tier_map = _task_tier_map(spec)

    # Provide one full rendered bundle per task_id (with solution steps & MC options)
    rendered_samples: list[dict[str, Any]] = []
    for tid in _all_spec_task_ids(spec):
        samples = by_task.get(tid, [])
        if not samples:
            continue
        sb = samples[0]
        b = sb.bundle
        sample_entry: dict[str, Any] = {
            "tier": tier_map.get(tid, ""),
            "task_id": tid,
            "seed": sb.seed,
            "ui_input_type": b.ui_input_type,
            "grading_mode": b.grading_mode,
            "prompt_sa_latex": b.prompt_sa_latex,
            "canonical_expr_strings": b.canonical_expr_strings,
            "solution_steps_sa_latex": b.solution_steps_sa_latex,
            "mc_options": (
                [f"{o.option_id}: {o.label_sa_latex}" for o in b.mc_options]
                if b.mc_options
                else []
            ),
            "correct_option_id": b.correct_option_id,
        }
        if b.statement_reason_spec is not None:
            sample_entry["statement_reason_spec"] = {
                "mode": b.statement_reason_spec.mode,
                "reason_bank": list(b.statement_reason_spec.reason_bank),
                "rows": [
                    {
                        "row_id": r.row_id,
                        "prefix": r.statement_prefix_latex,
                        "unit_suffix": r.unit_suffix,
                    }
                    for r in b.statement_reason_spec.rows
                ],
            }
        if isinstance(b.diagram_spec, dict):
            if b.diagram_spec.get("kind") == "solid":
                sample_entry["diagram_summary"] = {
                    "kind": "solid",
                    "scene": b.diagram_spec.get("scene"),
                    "solidType": b.diagram_spec.get("solidType"),
                    "labels": [
                        {
                            "text": lbl.get("text"),
                            "subText": lbl.get("subText"),
                            "role": lbl.get("role"),
                        }
                        for lbl in (b.diagram_spec.get("labels") or [])
                        if isinstance(lbl, dict)
                    ],
                    "caption": b.diagram_spec.get("caption"),
                    "altText": b.diagram_spec.get("altText"),
                }
            else:
                sample_entry["diagram_summary"] = {
                    "angles": [
                        {
                            "vertex": a.get("vertex"),
                            "kind": a.get("kind", "arc"),
                            "arcCount": a.get("arcCount", 1),
                            "marker": a.get("marker"),
                            "label": a.get("label"),
                        }
                        for a in (b.diagram_spec.get("angles") or [])
                    ],
                    "internal_segments": [
                        {
                            "from": s.get("from"),
                            "to": s.get("to"),
                            "style": s.get("style"),
                            "label": s.get("label"),
                        }
                        for s in (b.diagram_spec.get("segments") or [])
                        if s.get("style") == "internal"
                    ],
                }
        rendered_samples.append(sample_entry)

    system_instruction = (
        f"You are a senior {phase['examiner_profile']}\n"
        f"{phase['geometry_note']}\n\n"
        "Audit this Axiom node rigorously across three buckets:\n"
        "1. `caps_notation_flags`: Check strict SA CAPS notation and mathematical terminology precision "
        "across lesson.md, prompts, and solution steps: decimal commas `{,}` in LaTeX (and `,` in prose) "
        "instead of decimal points, space thousands separators (e.g. `1 000` / `1\\ 000`, never `1,000`), "
        "strictly ONE `=` per line in displayed equations and solution steps, SA English spelling "
        "('factorise', 'instalment', etc.), geometric reasons on the same line as statements where "
        "applicable, and exact SA CAPS mathematical terminology — explicitly flag non-CAPS phrasing "
        "such as calling negative integers 'negative whole number(s)' or 'negative natural number(s)' "
        "instead of 'negative integer(s)' (since SA CAPS defines whole numbers as N0 = {0, 1, 2, ...} "
        "and natural numbers as N = {1, 2, 3, ...}).\n"
        "2. `depth_and_scaffolding_flags`: Audit Q1-Q5 mastery progression (fluency -> standard -> watch-out trap), "
        "whether Direct Instruction scaffolding matches the CAPS grade expectations, and worked-solution step gaps.\n"
        "3. `distractor_and_solution_flags`: Audit MCQ distractor diagnostic quality (plausibility, misconception "
        "mapping, uniqueness, no duplicate or accidentally correct distractors) and worked-solution accuracy.\n\n"
        "WAVE 5+ GEOMETRY AUDIT RUBRIC (Mandatory whenever this node is Euclidean Geometry / `gr9_ssg_*`):\n"
        "Explicitly check and flag all five defect classes below:\n"
        "  (a) Prompt / Reason Ambiguity: Flag any task where multiple valid SA CAPS geometric reasons or "
        "algebraic setups could legitimately apply (e.g. `ext. ∠ of △` vs `∠s on a str. line` + `sum of ∠s in △`, "
        "`sum of int. ∠s of quad = 360°` vs `sum of int. ∠s of n-gon = (n - 2) × 180°`, `∠s of rectangle = 90°` "
        "vs `adj. compl. ∠s`, square inheriting rhombus/rectangle diagonal rules, or parallel-line multi-path setups) "
        "without accepting all valid paths.\n"
        "  (b) Missing Degree Symbol (`°`) Enforcement: Flag angle answers (including angle variables solved from "
        "degree equations like `x = 20°`) that omit `°` in canonical targets or lack `°` enforcement, while "
        "confirming side lengths (`cm`, `m`, `mm`) and polygon side counts (`n`) are degree-free.\n"
        "  (c) Missing `lesson.md` Diagrams: Flag every Worked Example and every Watch Out / Trap item in "
        "`lesson.md` that is missing a fenced ```geometry-diagram``` DiagramSpec block.\n"
        "  (d) Unequal Angle Markings & Diagonal Label Placement: Flag diagrams where unequal/ungrouped angles "
        "both draw arcs (`arcCount >= 1` instead of `arcCount == 0` plain labels), or where internal diagonal "
        "labels drift closer to outer polygon sides than to their own diagonal.\n"
        "  (e) Canonical `∥gram` Notation: Flag any primary canonical reason, `lesson.md` display text, or "
        "`reason_bank` option that uses `∥m` instead of canonical `∥gram` (`∥m` is synonym-only).\n\n"
        "Severity calibration (BE DISCIPLINED — do not inflate severity):\n"
        "- `critical`: ONLY for mathematically WRONG answers/solutions, mathematically WRONG CAPS rules, "
        "or an MCQ with two correct options or zero correct options.\n"
        "- `high`: Clear SA CAPS notation violation (e.g. decimal point in LaTeX/prose, >1 `=` on one line, "
        "missing geometry reason on same line) or a major skipped step in worked solutions.\n"
        "- `medium`: Moderate scaffolding/progression gap or weak/implausible MCQ distractors.\n"
        "- `low`: Minor polish or nice-to-have improvement.\n"
        "Return an EMPTY list `[]` if a bucket has no real defects. "
        "Score `learning_gain_score` from 1 (poor) to 5 (exemplary Q1-Q5 mastery progression). "
        "Set `agent` to 'CAPS Examiner' on every IssueItem."
    )

    user_prompt = (
        f"Node: {node_id} — {spec.get('title')} (Grade {grade}, Term {spec.get('term')}, "
        f"Topic: {spec.get('topic')})\n"
        f"Working Mode: {spec.get('working_mode')} | Streak: {spec.get('mastery_streak_required')} "
        f"({spec.get('streak_reset_policy')}) | Calculator: {spec.get('calculator_policy')}\n\n"
        f"=== lesson.md ===\n{lesson_md}\n\n"
        f"=== Rendered Task Samples (One per task_id across Q1-Q5) ===\n"
        f"{json.dumps(rendered_samples, indent=2, ensure_ascii=False)}"
    )

    report = await _call_gemini_structured(
        client,
        system_instruction=system_instruction,
        user_prompt=user_prompt,
        response_schema=ExaminerAuditReport,
        model=model,
    )
    assert isinstance(report, ExaminerAuditReport)

    all_issues: list[IssueItem] = []
    for raw_item in (
        report.caps_notation_flags
        + report.depth_and_scaffolding_flags
        + report.distractor_and_solution_flags
    ):
        all_issues.append(raw_item.model_copy(update={"agent": "CAPS Examiner"}))

    return Agent5Result(report=report, issues=all_issues)


# ---------------------------------------------------------------------------
# Node Orchestrator (5 Concurrent Agents)
# ---------------------------------------------------------------------------


@dataclass
class FullNodeAudit:
    report: NodeQAReport
    title: str
    phase_name: str
    model_used: str
    agent1: Agent1Result
    agent2: Agent2Result
    agent3: Agent3Result
    agent4: Agent4Result
    agent5: Agent5Result
    elapsed_seconds: float
    audited_at: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M"))


async def audit_single_node(
    client: genai.Client,
    node_id: str,
    *,
    total_seeds: int = 200,
    model: str = MODEL_NAME,
) -> FullNodeAudit:
    """Run all 5 QA agents concurrently for a single compiled node."""
    t0 = time.perf_counter()
    spec = load_node_spec(node_id)
    lesson_md = load_lesson_markdown(node_id) or ""
    grade = int(spec.get("grade", 9))
    phase = get_phase_profile(grade)

    # Pre-generate 200 seeds once in a worker thread, then fan out all 5 agents concurrently
    pool_200, by_task = await asyncio.to_thread(generate_seed_pool, node_id, spec, total_seeds)

    a1_task = asyncio.to_thread(run_agent1_adversarial_grader, node_id, spec, by_task)
    a2_task = asyncio.to_thread(
        run_agent2_seed_diversity_and_width, node_id, spec, lesson_md, pool_200
    )
    a3_task = run_agent3_blind_solver(client, node_id, grade, spec, by_task, model=model)
    a4_task = run_agent4_efal_learner(client, node_id, grade, spec, lesson_md, by_task, model=model)
    a5_task = run_agent5_caps_examiner(client, node_id, grade, spec, lesson_md, by_task, model=model)

    agent1, agent2, agent3, agent4, agent5 = await asyncio.gather(
        a1_task, a2_task, a3_task, a4_task, a5_task
    )

    all_issues: list[IssueItem] = (
        agent1.issues + agent2.issues + agent3.issues + agent4.issues + agent5.issues
    )
    all_issues.sort(key=lambda i: (_SEVERITY_ORDER.get(i.severity, 99), i.agent, i.location))

    deterministic_pass = bool(agent1.passed and agent2.passed)
    total_critical = sum(1 for i in all_issues if i.severity == "critical")
    total_high = sum(1 for i in all_issues if i.severity == "high")
    total_medium = sum(1 for i in all_issues if i.severity == "medium")

    if (
        (not deterministic_pass)
        or (total_critical > 0)
        or (agent3.total_checked > 0 and agent3.agreement_pct < 100.0)
    ):
        verdict: Verdict = "BLOCK"
    elif (total_high > 0) or (total_medium > 0):
        verdict = "INSPECT"
    else:
        verdict = "SHIP"

    qa_report = NodeQAReport(
        node_id=node_id,
        grade=grade,
        verdict=verdict,
        deterministic_pass=deterministic_pass,
        blind_solver_agreement_pct=agent3.agreement_pct,
        unique_answer_ratio=agent2.unique_answer_ratio,
        total_critical=total_critical,
        total_high=total_high,
        total_medium=total_medium,
        issues=all_issues,
    )

    return FullNodeAudit(
        report=qa_report,
        title=str(spec.get("title", node_id)),
        phase_name=str(phase["phase_name"]),
        model_used=model,
        agent1=agent1,
        agent2=agent2,
        agent3=agent3,
        agent4=agent4,
        agent5=agent5,
        elapsed_seconds=round(time.perf_counter() - t0, 2),
        audited_at=datetime.now().strftime("%Y-%m-%d %H:%M"),
    )


# ---------------------------------------------------------------------------
# Markdown Report Generators
# ---------------------------------------------------------------------------


def _md_escape(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ").strip()


def render_node_markdown_report(audit: FullNodeAudit) -> str:
    r = audit.report
    low_count = sum(1 for i in r.issues if i.severity == "low")
    lines: list[str] = [
        f"# Axiom QA Swarm Report: `{r.node_id}`",
        "",
        f"**Title:** {audit.title}  ",
        f"**Grade / CAPS Phase:** Grade {r.grade} — {audit.phase_name}  ",
        f"**Verdict:** `{r.verdict}`  ",
        f"**Audited:** {audit.audited_at}  ",
        f"**Runtime:** {audit.elapsed_seconds:.2f}s",
        "",
        "## Executive Scorecard",
        "",
        "| Metric | Value |",
        "| :--- | :--- |",
        f"| **Verdict** | **{r.verdict}** |",
        f"| Deterministic Pass (Agents 1 & 2) | `{'PASS' if r.deterministic_pass else 'FAIL'}` |",
        f"| Blind Solver Agreement (Agent 3) | `{r.blind_solver_agreement_pct:.1f}%` ({audit.agent3.agreed_count}/{audit.agent3.total_checked}) |",
        f"| Unique Answer Ratio (200 seeds) | `{r.unique_answer_ratio:.3f}` (H = {audit.agent2.shannon_entropy_bits:.2f} bits, max share = {audit.agent2.max_answer_share_pct:.1f}%) |",
        f"| EFAL Grade-Level Fit (Agent 4) | `{audit.agent4.report.grade_level_fit}` |",
        f"| CAPS Learning Gain Score (Agent 5) | `{audit.agent5.report.learning_gain_score} / 5` |",
        f"| Issue Counts (Crit / High / Med / Low) | `{r.total_critical}` / `{r.total_high}` / `{r.total_medium}` / `{low_count}` |",
        "",
        "## Agent 1: Adversarial Grader (Deterministic)",
        "",
        f"- Valid SA Variants Tested: **{audit.agent1.variants_tested}** (False Negatives: **{audit.agent1.false_negatives}**)",
        f"- Echo / False-Positive Attacks Tested: **{audit.agent1.echo_attacks_tested}** (False Positives: **{audit.agent1.false_positives}**)",
        f"- Spec Traps Verified: **{audit.agent1.traps_verified} / {audit.agent1.traps_total}**",
        "",
    ]

    if audit.agent1.trap_results:
        lines.extend(
            [
                "| Trap ID | Status | Task ID | Synthesized Input | Notes |",
                "| :--- | :---: | :--- | :--- | :--- |",
            ]
        )
        for tr in audit.agent1.trap_results:
            note = tr.get("reason", "Exact expected feedback triggered")
            lines.append(
                f"| `{tr['trap_id']}` | `{tr['status']}` | `{tr.get('task_id', '')}` "
                f"| `{_md_escape(str(tr.get('synthesized_input', '')))}` | {_md_escape(str(note))} |"
            )
        lines.append("")

    lines.extend(
        [
            "## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)",
            "",
            f"- Unique Answer Ratio: `{audit.agent2.unique_answer_ratio:.3f}` | Shannon Entropy: `{audit.agent2.shannon_entropy_bits:.2f}` bits | Max Single-Answer Share: `{audit.agent2.max_answer_share_pct:.1f}%`",
            f"- 5-Streak Duplicate Prompt Collisions: **{audit.agent2.streak_collisions}**",
            f"- Anti-Spoiler Collisions vs `lesson.md`: **{audit.agent2.spoiler_collisions}**",
            f"- Mastery Streak FSM Simulation: **{'PASS' if audit.agent2.mastery_sim_ok else 'FAIL'}**",
            f"- Mobile KaTeX Width Overflows (> {MOBILE_KATEX_MAX_CHARS} chars): **{audit.agent2.mobile_overflow_count}**",
            "",
            f"## Agent 3: Blind Solver (`{audit.model_used}`, {audit.agent3.total_checked} Stripped Seeds)",
            "",
            "| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |",
            "| ---: | :--- | :--- | :--- | :---: | :--- |",
        ]
    )
    for d in audit.agent3.details:
        match_lbl = (
            "VISUAL_REQUIRED"
            if d.get("status") == "visual_required"
            else ("PASS" if d["agreed"] else "FAIL")
        )
        lines.append(
            f"| {d['seed']} | `{d['task_id']}` | `{_md_escape(str(d['blind_answer']))}` "
            f"| `{_md_escape(str(d['target_answer']))}` | `{match_lbl}` "
            f"| {_md_escape(str(d['reason']))[:140]} |"
        )
    lines.append("")

    lines.extend(
        [
            f"## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade {r.grade})",
            "",
            f"- Grade-Level Fit: `{audit.agent4.report.grade_level_fit}`",
            f"- Flags Raised: **{len(audit.agent4.issues)}** "
            f"(Jargon: {len(audit.agent4.report.jargon_flags)}, "
            f"Clarity: {len(audit.agent4.report.instruction_clarity_flags)}, "
            f"Cognitive Leaps: {len(audit.agent4.report.cognitive_leap_flags)})",
            "",
            f"## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade {r.grade})",
            "",
            f"- Learning Gain Score: **{audit.agent5.report.learning_gain_score} / 5**",
            f"- Flags Raised: **{len(audit.agent5.issues)}** "
            f"(CAPS Notation: {len(audit.agent5.report.caps_notation_flags)}, "
            f"Depth & Scaffolding: {len(audit.agent5.report.depth_and_scaffolding_flags)}, "
            f"Distractors & Solutions: {len(audit.agent5.report.distractor_and_solution_flags)})",
            "",
            "## Prioritized Findings",
            "",
        ]
    )

    if not r.issues:
        lines.append("No issues found. Ready to ship.")
    else:
        lines.extend(
            [
                "| Severity | Agent | Category | Location | Summary | Fix Instruction |",
                "| :---: | :--- | :--- | :--- | :--- | :--- |",
            ]
        )
        for iss in r.issues:
            lines.append(
                f"| **{iss.severity.upper()}** | {_md_escape(iss.agent)} | `{_md_escape(iss.category)}` "
                f"| `{_md_escape(iss.location)}` | {_md_escape(iss.summary)} "
                f"| {_md_escape(iss.fix_instruction)} |"
            )

    lines.append("")
    return "\n".join(lines)


def render_summary_dashboard(audits: list[FullNodeAudit], model: str) -> str:
    """Render master triage table and concise BLOCK breakdown to ``SUMMARY_DASHBOARD.md``."""
    audits_sorted = sorted(audits, key=lambda a: a.report.node_id)
    ship_cnt = sum(1 for a in audits_sorted if a.report.verdict == "SHIP")
    inspect_cnt = sum(1 for a in audits_sorted if a.report.verdict == "INSPECT")
    block_cnt = sum(1 for a in audits_sorted if a.report.verdict == "BLOCK")

    lines: list[str] = [
        "# Axiom QA Swarm — Master Triage Dashboard",
        "",
        f"**Audited Nodes:** {len(audits_sorted)}  ",
        f"**Model:** `{model}`  ",
        f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  ",
        f"**Triage Summary:** `SHIP`: **{ship_cnt}** | `INSPECT`: **{inspect_cnt}** | `BLOCK`: **{block_cnt}**",
        "",
        "## Triage Table",
        "",
        "| Node ID | Grade | Verdict | Det. Pass | Blind Solver | Unique Ratio | Crit | High | Med | Low | Learning Gain | Grade Fit | Report |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | ---: | ---: | ---: | ---: | :---: | :---: | :--- |",
    ]

    for a in audits_sorted:
        r = a.report
        low_cnt = sum(1 for i in r.issues if i.severity == "low")
        lines.append(
            f"| `{r.node_id}` | {r.grade} | **{r.verdict}** | "
            f"{'PASS' if r.deterministic_pass else 'FAIL'} | "
            f"{r.blind_solver_agreement_pct:.1f}% | {r.unique_answer_ratio:.3f} | "
            f"{r.total_critical} | {r.total_high} | {r.total_medium} | {low_cnt} | "
            f"{a.agent5.report.learning_gain_score}/5 | `{a.agent4.report.grade_level_fit}` | "
            f"[{r.node_id}_report.md]({r.node_id}_report.md) |"
        )

    blocked = [a for a in audits_sorted if a.report.verdict == "BLOCK"]
    lines.extend(["", "## Blocking Issues (`BLOCK`)", ""])
    if not blocked:
        lines.append("None — zero nodes blocked.")
    else:
        for a in blocked:
            r = a.report
            lines.append(
                f"### `{r.node_id}` — {a.title} "
                f"(Det: `{'PASS' if r.deterministic_pass else 'FAIL'}`, "
                f"Blind Solver: `{r.blind_solver_agreement_pct:.1f}%`, "
                f"Critical: `{r.total_critical}`)"
            )
            block_reasons = [
                i
                for i in r.issues
                if i.severity == "critical"
                or (
                    not r.deterministic_pass
                    and i.agent in ("Adversarial Grader", "Seed & Width Auditor")
                    and i.category
                    in (
                        "grading_false_negative",
                        "grading_false_positive",
                        "trap_diagnostic_failure",
                        "unreachable_task",
                        "mastery_soft_lock",
                        "mastery_policy_error",
                    )
                )
            ]
            for iss in block_reasons:
                lines.append(
                    f"- **[{iss.severity.upper()} | {iss.agent} | `{iss.category}`]** "
                    f"`{iss.location}`: {iss.summary}  \n"
                    f"  *Fix:* {iss.fix_instruction}"
                )
            lines.append("")

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# CLI Discovery & Main Runner
# ---------------------------------------------------------------------------


def discover_all_compiled_nodes() -> list[str]:
    """Return sorted list of all compiled node IDs from curriculum_graph.json / blueprints."""
    graph_nodes = set(load_curriculum_graph().get("nodes", {}).keys())
    blueprint_nodes = {
        p.name
        for p in BLUEPRINTS_DIR.iterdir()
        if p.is_dir() and (p / "spec.json").exists()
    }
    return sorted(graph_nodes | blueprint_nodes)


async def run_swarm(
    node_ids: list[str],
    *,
    concurrency: int = 3,
    total_seeds: int = 200,
    model: str = MODEL_NAME,
    delay: float = 0.0,
) -> list[FullNodeAudit]:
    if not os.getenv("GEMINI_API_KEY"):
        raise RuntimeError(
            "GEMINI_API_KEY not found in environment. Ensure .env contains GEMINI_API_KEY."
        )

    QA_REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    client = genai.Client(
        http_options=types.HttpOptions(
            timeout=90_000,
            retry_options=types.HttpRetryOptions(attempts=1),
        )
    )
    sem = asyncio.Semaphore(max(1, concurrency))
    effective_delay = max(0.0, float(delay))

    async def _run_with_sem(nid: str) -> FullNodeAudit:
        async with sem:
            print(f"[START] Auditing {nid} (5 concurrent agents)...", flush=True)
            audit = await audit_single_node(
                client, nid, total_seeds=total_seeds, model=model
            )
            report_path = QA_REPORTS_DIR / f"{nid}_report.md"
            report_path.write_text(render_node_markdown_report(audit), encoding="utf-8")
            r = audit.report
            print(
                f"[DONE]  {nid:<12} | {r.verdict:<7} | Det={'PASS' if r.deterministic_pass else 'FAIL'} "
                f"| Blind={r.blind_solver_agreement_pct:5.1f}% | Uniq={r.unique_answer_ratio:.3f} "
                f"| C={r.total_critical} H={r.total_high} M={r.total_medium} ({audit.elapsed_seconds:.1f}s)",
                flush=True,
            )
            return audit

    if concurrency <= 1:
        audits: list[FullNodeAudit] = []
        for idx, nid in enumerate(node_ids):
            if idx > 0 and effective_delay > 0.0:
                print(
                    f"[PACE]  Sleeping {effective_delay:.1f}s before starting {nid}...",
                    flush=True,
                )
                await asyncio.sleep(effective_delay)
            audits.append(await _run_with_sem(nid))
    else:
        pace_lock = asyncio.Lock()
        started_count = 0

        async def _run_paced(nid: str) -> FullNodeAudit:
            nonlocal started_count
            if effective_delay > 0.0:
                async with pace_lock:
                    if started_count > 0:
                        print(
                            f"[PACE]  Sleeping {effective_delay:.1f}s before starting {nid}...",
                            flush=True,
                        )
                        await asyncio.sleep(effective_delay)
                    started_count += 1
            return await _run_with_sem(nid)

        audits = list(await asyncio.gather(*(_run_paced(nid) for nid in node_ids)))

    dashboard_path = QA_REPORTS_DIR / "SUMMARY_DASHBOARD.md"
    dashboard_path.write_text(render_summary_dashboard(list(audits), model=model), encoding="utf-8")
    print(f"\nWrote {len(audits)} node reports and master dashboard to {dashboard_path}", flush=True)
    return list(audits)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Grade 4-12 Adaptive Axiom QA Swarm (5 concurrent agents per node)."
    )
    parser.add_argument(
        "node_id",
        nargs="?",
        help="Single compiled node_id to audit (e.g. gr9_exp_001).",
    )
    parser.add_argument(
        "--nodes",
        nargs="+",
        help="List of node IDs to audit (e.g. --nodes gr9_exp_001 gr9_exp_002).",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Audit all compiled nodes in the curriculum.",
    )
    parser.add_argument(
        "--concurrency",
        type=int,
        default=1,
        help="Maximum number of nodes to audit concurrently (default: 1; all 5 agents per node always run concurrently).",
    )
    parser.add_argument(
        "--seeds",
        type=int,
        default=200,
        help="Number of seeds per node for Agent 2 (default: 200).",
    )
    parser.add_argument(
        "--model",
        type=str,
        default=MODEL_NAME,
        help=f"Gemini model ID for Agents 3-5 (default: {MODEL_NAME}).",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=0.0,
        help="Seconds to sleep between node runs for rate-limit-safe batching (default: 0.0).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.all:
        targets = discover_all_compiled_nodes()
    elif args.nodes:
        targets = list(args.nodes)
    elif args.node_id:
        targets = [args.node_id]
    else:
        print("Usage: python scripts/qa_swarm.py <node_id> | --nodes <id1> <id2> | --all")
        return 2

    if not targets:
        print("No compiled nodes found to audit.")
        return 1

    asyncio.run(
        run_swarm(
            targets,
            concurrency=args.concurrency,
            total_seeds=args.seeds,
            model=args.model,
            delay=args.delay,
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
