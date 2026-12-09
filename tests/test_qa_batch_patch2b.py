"""Targeted unit tests for QA Batch Patch 2B across Ratio, Rate and Proportion nodes.

Covers:
1. gr9_rat_001: Single-share numeric faded steps, descriptive SA CAPS labels, unique distractors.
2. gr9_rat_002: Single numeric faded steps (speed, remaining minutes, bundle cost) and descriptive labels.
3. gr9_rat_003: Single numeric cost faded steps (no semicolon lists or prose 'Straight line') and descriptive labels.
4. gr9_rat_004: Single numeric faded steps (b, decimal time, pressure; no prose 'Hyperbola') and descriptive labels.
"""

from __future__ import annotations

import re
from types import SimpleNamespace

from app.api.practice import _notebook_extras
from app.generators.registry import generate_problem_for_node
from scripts.verify_node import (
    check_faded_step_input_guard,
    check_generic_step_labels,
    validate_worked_example_faded_step,
)

_MULTI_EQ_IGNORE_RE = re.compile(r"(==|!=|<=|>=|\\neq|\\leq|\\geq)")


def _assert_one_equals_per_step(steps: list) -> None:
    for step in steps:
        cleaned = _MULTI_EQ_IGNORE_RE.sub("", step.step_latex)
        assert cleaned.count("=") <= 1, f"Multiple '=' in modelled step: {step.step_latex!r}"


def test_gr9_rat_001_single_numeric_faded_steps_and_descriptive_labels() -> None:
    """gr9_rat_001 verifies a single numeric share on multi-share tasks and eliminates generic Step N labels."""
    node = SimpleNamespace(id="gr9_rat_001")
    seen_tasks: set[str] = set()
    for kp in (1, 2, 3, 4):
        for seed in range(1, 75):
            bundle = generate_problem_for_node(node, cognitive_level=kp, seed=seed, is_placement_mc=False)
            seen_tasks.add(bundle.task_id or "")
            twin = _notebook_extras(node, bundle, seed).get("twin_example")
            for label, ex in (("worked_example", bundle.worked_example), ("twin_example", twin)):
                assert ex is not None
                assert not validate_worked_example_faded_step(ex, label=f"gr9_rat_001:KP{kp}:s{seed}:{label}")
                assert check_faded_step_input_guard(ex, node_id="gr9_rat_001", tier=kp, seed=seed, label=label) == []
                assert ";" not in ex.faded_step_canonical_answer
                _assert_one_equals_per_step(ex.modelled_steps)
            assert check_generic_step_labels(bundle, twin_example=twin, seed=seed) == []

            we = bundle.worked_example
            assert we is not None
            if bundle.task_id == "divide_amount_two_part_ratio":
                assert we.faded_step_prompt_latex == r"$\text{Second share (R)} = \square$"
                assert we.faded_step_canonical_answer.isdigit()
            elif bundle.task_id == "share_three_part_ratio":
                assert we.faded_step_prompt_latex == r"$\text{Third share} = \square$"
                assert we.faded_step_canonical_answer.isdigit()

    assert "divide_amount_two_part_ratio" in seen_tasks
    assert "share_three_part_ratio" in seen_tasks
    assert "scale_integer_in_ratio" in seen_tasks


def test_gr9_rat_002_single_numeric_faded_steps_and_descriptive_labels() -> None:
    """gr9_rat_002 models unit conversions/whole hours and verifies one clean numeric faded answer."""
    node = SimpleNamespace(id="gr9_rat_002")
    seen_tasks: set[str] = set()
    for kp in (1, 2, 3, 4):
        for seed in range(1, 41):
            bundle = generate_problem_for_node(node, cognitive_level=kp, seed=seed, is_placement_mc=False)
            seen_tasks.add(bundle.task_id or "")
            twin = _notebook_extras(node, bundle, seed).get("twin_example")
            for label, ex in (("worked_example", bundle.worked_example), ("twin_example", twin)):
                assert ex is not None
                assert not validate_worked_example_faded_step(ex, label=f"gr9_rat_002:KP{kp}:s{seed}:{label}")
                assert check_faded_step_input_guard(ex, node_id="gr9_rat_002", tier=kp, seed=seed, label=label) == []
                assert ";" not in ex.faded_step_canonical_answer
                _assert_one_equals_per_step(ex.modelled_steps)
            assert check_generic_step_labels(bundle, twin_example=twin, seed=seed) == []

            we = bundle.worked_example
            assert we is not None
            if bundle.task_id == "dst_minutes_to_hours_speed":
                assert we.faded_step_prompt_latex == r"$\text{Speed (km/h)} = \square$"
                assert we.faded_step_canonical_answer.isdigit()
            elif bundle.task_id == "dst_time_to_hours_and_minutes":
                assert we.faded_step_prompt_latex == r"$\text{Remaining minutes} = \square$"
                assert we.faded_step_canonical_answer.isdigit()
            elif bundle.task_id == "unit_rate_ml_to_litres_and_bundle":
                assert we.faded_step_prompt_latex == r"$\text{Bundle cost (R)} = \square$"
                assert re.fullmatch(r"\d+,\d{2}", we.faded_step_canonical_answer)

    assert "dst_minutes_to_hours_speed" in seen_tasks
    assert "dst_time_to_hours_and_minutes" in seen_tasks
    assert "unit_rate_ml_to_litres_and_bundle" in seen_tasks


def test_gr9_rat_003_single_numeric_faded_steps_and_descriptive_labels() -> None:
    """gr9_rat_003 models k, unit conversion, and straight-line graph shape, verifying only numeric cost."""
    node = SimpleNamespace(id="gr9_rat_003")
    seen_tasks: set[str] = set()
    for kp in (1, 2, 3, 4):
        for seed in range(1, 41):
            bundle = generate_problem_for_node(node, cognitive_level=kp, seed=seed, is_placement_mc=False)
            seen_tasks.add(bundle.task_id or "")
            twin = _notebook_extras(node, bundle, seed).get("twin_example")
            for label, ex in (("worked_example", bundle.worked_example), ("twin_example", twin)):
                assert ex is not None
                assert not validate_worked_example_faded_step(ex, label=f"gr9_rat_003:KP{kp}:s{seed}:{label}")
                assert check_faded_step_input_guard(ex, node_id="gr9_rat_003", tier=kp, seed=seed, label=label) == []
                assert ";" not in ex.faded_step_canonical_answer
                assert "straight line" not in ex.faded_step_canonical_answer.lower()
                _assert_one_equals_per_step(ex.modelled_steps)
            assert check_generic_step_labels(bundle, twin_example=twin, seed=seed) == []

            we = bundle.worked_example
            assert we is not None
            if bundle.task_id in ("direct_prop_unit_rate_and_cost", "direct_prop_cross_multiply_rounding"):
                assert we.faded_step_prompt_latex == r"$\text{Cost (R)} = \square$"
                assert re.fullmatch(r"\d+,\d{2}", we.faded_step_canonical_answer)
            elif bundle.task_id == "direct_prop_unit_conversion_and_graph":
                assert we.faded_step_prompt_latex == r"$\text{Cost (R)} = \square$"
                assert re.fullmatch(r"\d+,\d{2}", we.faded_step_canonical_answer)
                modelled_text = " ".join(s.step_latex for s in we.modelled_steps).lower()
                assert "straight line" in modelled_text

    assert "direct_prop_unit_rate_and_cost" in seen_tasks
    assert "direct_prop_cross_multiply_rounding" in seen_tasks
    assert "direct_prop_unit_conversion_and_graph" in seen_tasks


def test_gr9_rat_004_single_numeric_faded_steps_and_descriptive_labels() -> None:
    """gr9_rat_004 models k, a, distance, and hyperbola shape, verifying only one numeric faded value."""
    node = SimpleNamespace(id="gr9_rat_004")
    seen_tasks: set[str] = set()
    for kp in (1, 2, 3, 4):
        for seed in range(1, 41):
            bundle = generate_problem_for_node(node, cognitive_level=kp, seed=seed, is_placement_mc=False)
            seen_tasks.add(bundle.task_id or "")
            twin = _notebook_extras(node, bundle, seed).get("twin_example")
            for label, ex in (("worked_example", bundle.worked_example), ("twin_example", twin)):
                assert ex is not None
                assert not validate_worked_example_faded_step(ex, label=f"gr9_rat_004:KP{kp}:s{seed}:{label}")
                assert check_faded_step_input_guard(ex, node_id="gr9_rat_004", tier=kp, seed=seed, label=label) == []
                assert ";" not in ex.faded_step_canonical_answer
                assert "hyperbola" not in ex.faded_step_canonical_answer.lower()
                _assert_one_equals_per_step(ex.modelled_steps)
            assert check_generic_step_labels(bundle, twin_example=twin, seed=seed) == []

            we = bundle.worked_example
            assert we is not None
            if bundle.task_id == "indirect_prop_table_k_and_missing":
                assert we.faded_step_prompt_latex == r"$b = \square$"
                assert we.faded_step_canonical_answer.isdigit()
            elif bundle.task_id == "indirect_prop_speed_and_decimal_time":
                assert we.faded_step_prompt_latex == r"$\text{Time (h)} = \square$"
                assert re.fullmatch(r"\d+(?:,\d+)?", we.faded_step_canonical_answer)
            elif bundle.task_id == "indirect_prop_decimal_pressure_and_graph":
                assert we.faded_step_prompt_latex == r"$\text{Pressure (kPa)} = \square$"
                assert re.fullmatch(r"\d+(?:,\d+)?", we.faded_step_canonical_answer)
                modelled_text = " ".join(s.step_latex for s in we.modelled_steps).lower()
                assert "hyperbola" in modelled_text

    assert "indirect_prop_table_k_and_missing" in seen_tasks
    assert "indirect_prop_speed_and_decimal_time" in seen_tasks
    assert "indirect_prop_decimal_pressure_and_graph" in seen_tasks
