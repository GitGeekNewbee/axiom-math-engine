"""Targeted unit tests for QA Batch Patch 2A.

Covers:
1. Semicolon '= \\square' faded-step fixes on gr9_fin_003, gr9_fin_006, and gr9_num_002.
2. Prose '= \\square' faded-step fixes on gr9_num_003 and gr9_pat_001.
3. Item #6: Full gr9_num_001 intermediate-step and set-classification audit.
4. Item #7: gr9_alg_010 + global blueprints/*/lesson.md ordered-list (<ol>) sweep.
"""

from __future__ import annotations

import re
from pathlib import Path
from types import SimpleNamespace

from app.api.practice import _notebook_extras
from app.generators.registry import generate_problem_for_node
from scripts.verify_node import (
    check_faded_step_input_guard,
    check_generic_step_labels,
    check_rule10_set_notation_spoiler,
    validate_worked_example_faded_step,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
BLUEPRINTS_DIR = REPO_ROOT / "blueprints"


# ---------------------------------------------------------------------------
# 1. Multi-Part Semicolon '= \square' Fixes (gr9_fin_003, gr9_fin_006, gr9_num_002)
# ---------------------------------------------------------------------------


def test_gr9_fin_003_single_numeric_faded_steps_across_all_kps() -> None:
    """gr9_fin_003 models earlier sub-parts and verifies only one clean SA-comma numeric final value."""
    node = SimpleNamespace(id="gr9_fin_003")
    for kp in (1, 2, 3, 4):
        for seed in range(1, 31):
            bundle = generate_problem_for_node(node, cognitive_level=kp, seed=seed, is_placement_mc=False)
            twin = _notebook_extras(node, bundle, seed).get("twin_example")
            for label, ex in (("worked_example", bundle.worked_example), ("twin_example", twin)):
                assert ex is not None
                assert not validate_worked_example_faded_step(ex, label=f"gr9_fin_003:KP{kp}:s{seed}:{label}")
                assert check_faded_step_input_guard(ex, node_id="gr9_fin_003", tier=kp, seed=seed, label=label) == []
                assert ";" not in ex.faded_step_canonical_answer
                assert re.fullmatch(r"\d+,\d{2}", ex.faded_step_canonical_answer)
            assert check_generic_step_labels(bundle, twin_example=twin, seed=seed) == []


def test_gr9_fin_006_single_numeric_faded_steps_across_all_kps() -> None:
    """gr9_fin_006 models earlier sub-parts and never pairs semicolons or 'Surplus'/'Deficit' with '= \\square'."""
    node = SimpleNamespace(id="gr9_fin_006")
    for kp in (1, 2, 3, 4):
        for seed in range(1, 31):
            bundle = generate_problem_for_node(node, cognitive_level=kp, seed=seed, is_placement_mc=False)
            twin = _notebook_extras(node, bundle, seed).get("twin_example")
            for label, ex in (("worked_example", bundle.worked_example), ("twin_example", twin)):
                assert ex is not None
                assert not validate_worked_example_faded_step(ex, label=f"gr9_fin_006:KP{kp}:s{seed}:{label}")
                assert check_faded_step_input_guard(ex, node_id="gr9_fin_006", tier=kp, seed=seed, label=label) == []
                assert ";" not in ex.faded_step_canonical_answer
                assert re.fullmatch(r"\d+,\d{2}", ex.faded_step_canonical_answer)
                # Ensure strictly one '=' per modelled step
                for step in ex.modelled_steps:
                    cleaned = re.sub(r"(==|!=|<=|>=|\\neq|\\leq|\\geq)", "", step.step_latex)
                    assert cleaned.count("=") <= 1, f"Multiple '=' in step: {step.step_latex!r}"
            assert check_generic_step_labels(bundle, twin_example=twin, seed=seed) == []


def test_gr9_num_002_single_integer_faded_steps_across_all_kps() -> None:
    """gr9_num_002 never pairs semicolon bounds 'a; b' with '= \\square'."""
    node = SimpleNamespace(id="gr9_num_002")
    for kp in (1, 2, 3, 4):
        for seed in range(1, 31):
            bundle = generate_problem_for_node(node, cognitive_level=kp, seed=seed, is_placement_mc=False)
            twin = _notebook_extras(node, bundle, seed).get("twin_example")
            for label, ex in (("worked_example", bundle.worked_example), ("twin_example", twin)):
                assert ex is not None
                assert not validate_worked_example_faded_step(ex, label=f"gr9_num_002:KP{kp}:s{seed}:{label}")
                assert check_faded_step_input_guard(ex, node_id="gr9_num_002", tier=kp, seed=seed, label=label) == []
                if r"= \square" in ex.faded_step_prompt_latex:
                    assert ";" not in ex.faded_step_canonical_answer
                    assert ex.faded_step_canonical_answer.isdigit()
            assert check_generic_step_labels(bundle, twin_example=twin, seed=seed) == []


# ---------------------------------------------------------------------------
# 2. Prose '= \square' Fixes (gr9_num_003, gr9_pat_001)
# ---------------------------------------------------------------------------


def test_gr9_num_003_no_prose_eq_square_across_all_kps() -> None:
    """gr9_num_003 KP1 property identification and KP3/KP4 zero-division contrast pass faded_step_input_guard."""
    node = SimpleNamespace(id="gr9_num_003")
    saw_property = False
    saw_zero_div = False
    for kp in (1, 2, 3, 4):
        for seed in range(1, 35):
            bundle = generate_problem_for_node(node, cognitive_level=kp, seed=seed, is_placement_mc=False)
            if bundle.task_id == "identify_number_property":
                saw_property = True
            if bundle.task_id == "evaluate_zero_division_contrast":
                saw_zero_div = True
            twin = _notebook_extras(node, bundle, seed).get("twin_example")
            for label, ex in (("worked_example", bundle.worked_example), ("twin_example", twin)):
                assert ex is not None
                assert not validate_worked_example_faded_step(ex, label=f"gr9_num_003:KP{kp}:s{seed}:{label}")
                assert check_faded_step_input_guard(ex, node_id="gr9_num_003", tier=kp, seed=seed, label=label) == []
            assert check_generic_step_labels(bundle, twin_example=twin, seed=seed) == []
    assert saw_property and saw_zero_div


def test_gr9_pat_001_no_prose_eq_square_across_all_kps() -> None:
    """gr9_pat_001 KP2–KP4 use clean numeric faded steps and never pair prose with '= \\square'."""
    node = SimpleNamespace(id="gr9_pat_001")
    for kp in (1, 2, 3, 4):
        for seed in range(1, 35):
            bundle = generate_problem_for_node(node, cognitive_level=kp, seed=seed, is_placement_mc=False)
            twin = _notebook_extras(node, bundle, seed).get("twin_example")
            for label, ex in (("worked_example", bundle.worked_example), ("twin_example", twin)):
                assert ex is not None
                assert not validate_worked_example_faded_step(ex, label=f"gr9_pat_001:KP{kp}:s{seed}:{label}")
                assert check_faded_step_input_guard(ex, node_id="gr9_pat_001", tier=kp, seed=seed, label=label) == []
                assert "Classification = \\square" not in ex.faded_step_prompt_latex
            assert check_generic_step_labels(bundle, twin_example=twin, seed=seed) == []


# ---------------------------------------------------------------------------
# 3. Item #6: Full gr9_num_001 Intermediate-Step Audit
# ---------------------------------------------------------------------------


def test_gr9_num_001_explicit_intermediate_steps_and_set_conclusions() -> None:
    """gr9_num_001 shows explicit intermediate simplifications (never jumping to sqrt(s^2)) and states sets cleanly."""
    node = SimpleNamespace(id="gr9_num_001")
    seen_tasks: set[str] = set()
    for kp in (1, 2, 3, 4):
        for seed in range(1, 31):
            bundle = generate_problem_for_node(node, cognitive_level=kp, seed=seed, is_placement_mc=False)
            seen_tasks.add(bundle.task_id or "")
            twin = _notebook_extras(node, bundle, seed).get("twin_example")
            we = bundle.worked_example
            assert we is not None
            for label, ex in (("worked_example", we), ("twin_example", twin)):
                assert ex is not None
                assert not validate_worked_example_faded_step(ex, label=f"gr9_num_001:KP{kp}:s{seed}:{label}")
                assert check_rule10_set_notation_spoiler(ex, label=label) is None
                assert check_faded_step_input_guard(ex, node_id="gr9_num_001", tier=kp, seed=seed, label=label) == []
            assert check_generic_step_labels(bundle, twin_example=twin, seed=seed) == []

            sol_text = "\n".join(bundle.solution_steps_sa_latex or [])
            we_text = "\n".join(s.step_latex for s in we.modelled_steps)

            if bundle.task_id == "classify_simplifiable_root_quotient":
                p = bundle.seed_parameters
                num, k, sq, s = p["num"], p["k"], p["sq"], p["s"]
                # Explicit division step before square root evaluation (no jump to \sqrt{s^2})
                assert rf"\dfrac{{{num}}}{{{k}}} = {sq}" in sol_text
                assert rf"\sqrt{{{sq}}} = {s}" in sol_text
                assert f"\\sqrt{{{s}^2}}" not in sol_text
                assert "^2}" not in we_text
                assert r"\mathbb{N}" in we_text and r"\mathbb{R}" in we_text
            elif bundle.task_id == "classify_root_in_denominator":
                p = bundle.seed_parameters
                sq, s = p["sq"], p["s"]
                assert rf"\sqrt{{{sq}}} = {s}" in sol_text
                assert "^2}" not in we_text
                assert r"\mathbb{Q}" in we_text and r"\mathbb{R}" in we_text
            elif bundle.task_id == "classify_non_real_vs_odd_root_negative":
                if bundle.seed_parameters["root_type"] == "odd_cube_root":
                    assert r"\mathbb{Z}" in we_text and r"\mathbb{R}" in we_text
                    assert "^3}" not in we_text
            elif bundle.task_id == "classify_recurring_decimal_or_zero_numerator":
                if bundle.seed_parameters["variant"] == "zero_over_den":
                    assert r"\mathbb{N}_0" in we_text and r"\mathbb{R}" in we_text

    assert "classify_simplifiable_root_quotient" in seen_tasks
    assert "classify_root_in_denominator" in seen_tasks

    lesson_text = (BLUEPRINTS_DIR / "gr9_num_001" / "lesson.md").read_text(encoding="utf-8")
    assert r"$$\frac{12}{3} = 4$$" in lesson_text
    assert r"$$\sqrt{\frac{12}{3}} = \sqrt{4}$$" in lesson_text
    assert r"$$\sqrt{4} = 2$$" in lesson_text


# ---------------------------------------------------------------------------
# 4. Item #7: gr9_alg_010 + Global lesson.md Ordered-List (<ol>) Sweep
# ---------------------------------------------------------------------------


def test_all_blueprint_lessons_have_continuous_ordered_lists_around_display_math() -> None:
    """No blueprints/*/lesson.md has unindented $$...$$ interrupting a numbered list, and gr9_alg_010 avoids redundant LHS."""
    ol_re = re.compile(r"^(\d+)\.\s+")
    broken: list[str] = []

    for lesson_path in sorted(BLUEPRINTS_DIR.glob("*/lesson.md")):
        lines = lesson_path.read_text(encoding="utf-8").splitlines()
        in_ol = False
        unindented_math_seen = False
        for idx, line in enumerate(lines, start=1):
            m = ol_re.match(line)
            if m:
                num = int(m.group(1))
                if in_ol and unindented_math_seen and num > 1:
                    broken.append(f"{lesson_path.parent.name}/lesson.md:{idx} (item {num}.)")
                in_ol = True
                unindented_math_seen = False
            elif line.startswith("$$"):
                if in_ol:
                    unindented_math_seen = True
            elif line.strip() == "" or line.startswith("  ") or line.startswith("\t"):
                continue
            else:
                in_ol = False
                unindented_math_seen = False

    assert broken == [], f"Broken <ol> numbering around unindented $$ blocks: {broken}"

    alg10 = (BLUEPRINTS_DIR / "gr9_alg_010" / "lesson.md").read_text(encoding="utf-8")
    assert r"   $$\frac{3x^2 - 6x}{3x} = \frac{3x(x - 2)}{3x}$$" in alg10
    assert "   $$= x - 2$$" in alg10
    assert r"$$\frac{3x(x - 2)}{3x} = x - 2$$" not in alg10
    assert r"$$-(x + 3) = -x - 3$$" not in alg10
