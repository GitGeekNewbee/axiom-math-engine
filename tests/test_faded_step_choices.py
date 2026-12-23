"""Tests for AX-019: Worked-Example Faded-Step Choices and Guard Tightening."""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from app.api.practice import _notebook_extras
from app.generators.base import InteractiveWorkedExample, WorkedExampleStep
from app.generators.registry import generate_problem_for_node
from httpx import AsyncClient

from verify_node import check_faded_step_input_guard


def _make_mock_worked_example(
    *,
    faded_prompt: str,
    canonical: str,
    faded_step_choices: list[str] | None = None,
) -> InteractiveWorkedExample:
    return InteractiveWorkedExample(
        rule_summary_sa_latex="Rule summary.",
        example_prompt_sa_latex="Classify the given sequence: $1; 4; 9; 16; \\dots$",
        modelled_steps=[
            WorkedExampleStep(
                step_latex="Check differences and ratios: differences grow ($3; 5; 7$) and ratios differ.",
                explanation_short="Check & identify",
            )
        ],
        faded_step_prompt_latex=faded_prompt,
        faded_step_canonical_answer=canonical,
        faded_step_choices=faded_step_choices,
    )


def test_gr9_pat_001_faded_step_choices_on_classification_tasks() -> None:
    """gr9_pat_001 KP 2 and KP 4 classification worked examples populate exact faded_step_choices."""
    node = SimpleNamespace(id="gr9_pat_001")
    saw_classify = False
    saw_numeric = False

    for kp in (2, 4):
        for seed in range(1, 25):
            bundle = generate_problem_for_node(
                node, cognitive_level=kp, seed=seed, is_placement_mc=False
            )
            twin = _notebook_extras(node, bundle, seed).get("twin_example")
            for ex in (bundle.worked_example, twin):
                assert ex is not None
                if "Classification" in ex.faded_step_prompt_latex:
                    saw_classify = True
                    assert ex.faded_step_choices == [
                        "Constant difference",
                        "Constant ratio",
                        "Neither",
                    ]
                    assert ex.faded_step_canonical_answer in ex.faded_step_choices
                else:
                    saw_numeric = True
                    assert ex.faded_step_choices is None
                assert check_faded_step_input_guard(ex, node_id="gr9_pat_001", tier=kp, seed=seed) == []

    assert saw_classify and saw_numeric


def test_gr9_num_003_faded_step_choices_on_property_and_undefined_tasks() -> None:
    """gr9_num_003 KP 1 property identification and KP 3/4 Undefined contrast populate faded_step_choices."""
    node = SimpleNamespace(id="gr9_num_003")
    saw_property = False
    saw_undefined = False

    for kp in (1, 3, 4):
        for seed in range(1, 35):
            bundle = generate_problem_for_node(
                node, cognitive_level=kp, seed=seed, is_placement_mc=False
            )
            twin = _notebook_extras(node, bundle, seed).get("twin_example")
            for ex in (bundle.worked_example, twin):
                assert ex is not None
                if "Number property" in ex.faded_step_prompt_latex:
                    saw_property = True
                    assert ex.faded_step_choices is not None
                    assert len(ex.faded_step_choices) == 4
                    assert len(set(ex.faded_step_choices)) == 4
                    assert ex.faded_step_canonical_answer in ex.faded_step_choices
                elif ex.faded_step_canonical_answer == "Undefined":
                    saw_undefined = True
                    assert ex.faded_step_choices == ["0", "Undefined", "1", "Non-Real"]
                    assert ex.faded_step_canonical_answer in ex.faded_step_choices
                else:
                    assert ex.faded_step_choices is None
                assert check_faded_step_input_guard(ex, node_id="gr9_num_003", tier=kp, seed=seed) == []

    assert saw_property and saw_undefined


def test_gr9_num_001_faded_step_choices_across_all_kps() -> None:
    """gr9_num_001 KP 1–4 classification and set-list worked examples populate valid faded_step_choices."""
    node = SimpleNamespace(id="gr9_num_001")
    saw_non_real_or_undef = False
    saw_set_list = False
    saw_numeric = False

    for kp in (1, 2, 3, 4):
        for seed in range(1, 25):
            bundle = generate_problem_for_node(
                node, cognitive_level=kp, seed=seed, is_placement_mc=False
            )
            twin = _notebook_extras(node, bundle, seed).get("twin_example")
            for ex in (bundle.worked_example, twin):
                assert ex is not None
                ans = ex.faded_step_canonical_answer
                if ans in ("Non-Real", "Undefined"):
                    saw_non_real_or_undef = True
                    assert ex.faded_step_choices == ["Real", "Non-Real", "Undefined"]
                    assert ans in ex.faded_step_choices
                elif ";" in ans:
                    saw_set_list = True
                    assert ex.faded_step_choices is not None
                    assert len(ex.faded_step_choices) == 4
                    assert len(set(ex.faded_step_choices)) == 4
                    assert ans in ex.faded_step_choices
                else:
                    saw_numeric = True
                    assert ex.faded_step_choices is None
                assert check_faded_step_input_guard(ex, node_id="gr9_num_001", tier=kp, seed=seed) == []

    assert saw_non_real_or_undef and saw_set_list and saw_numeric


def test_faded_step_input_guard_flags_prose_without_choices_and_allows_with_choices() -> None:
    """Tightened guard flags prose/set-list colon steps without choices and allows valid choices or quadratic 'or'."""
    prose_no_choices = _make_mock_worked_example(
        faded_prompt=r"$\text{Classification}:\ \square$",
        canonical="Neither",
        faded_step_choices=None,
    )
    findings = check_faded_step_input_guard(prose_no_choices, node_id="gr9_pat_001", tier=2, seed=6)
    assert len(findings) == 1
    assert findings[0].guard == "faded_step_input_guard"
    assert "faded_step_choices" in findings[0].detail

    prose_missing_canonical = _make_mock_worked_example(
        faded_prompt=r"$\text{Classification}:\ \square$",
        canonical="Neither",
        faded_step_choices=["Constant difference", "Constant ratio"],
    )
    assert (
        len(
            check_faded_step_input_guard(
                prose_missing_canonical, node_id="gr9_pat_001", tier=2, seed=6
            )
        )
        == 1
    )

    prose_single_choice = _make_mock_worked_example(
        faded_prompt=r"$\text{Classification}:\ \square$",
        canonical="Neither",
        faded_step_choices=["Neither"],
    )
    assert (
        len(
            check_faded_step_input_guard(
                prose_single_choice, node_id="gr9_pat_001", tier=2, seed=6
            )
        )
        == 1
    )

    prose_with_choices = _make_mock_worked_example(
        faded_prompt=r"$\text{Classification}:\ \square$",
        canonical="Neither",
        faded_step_choices=["Constant difference", "Constant ratio", "Neither"],
    )
    assert (
        check_faded_step_input_guard(prose_with_choices, node_id="gr9_pat_001", tier=2, seed=6)
        == []
    )

    # Quadratic root syntax 'x = a or x = b' remains allowed without faded_step_choices
    quad_roots = _make_mock_worked_example(
        faded_prompt=r"$\text{Both roots}:\ \square$",
        canonical="x = -5/2 or x = 4",
        faded_step_choices=None,
    )
    assert check_faded_step_input_guard(quad_roots, node_id="gr9_equ_004", tier=1, seed=3) == []


@pytest.mark.asyncio
async def test_practice_example_endpoint_exposes_faded_step_choices(
    async_client: AsyncClient,
) -> None:
    """GET /v1/practice/example exposes faded_step_choices on both worked_example and twin_example."""
    both_choice_cases = [
        ("gr9_pat_001", 2, 2, ["Constant difference", "Constant ratio", "Neither"]),
        ("gr9_num_001", 1, 1, ["N; N0; Z; Q; R", "Z; Q; R", "Q; R", "Q'; R"]),
        (
            "gr9_num_003",
            1,
            1,
            [
                "Commutative Property",
                "Associative Property",
                "Distributive Property",
                "Identity Element for Addition",
            ],
        ),
    ]
    for node_id, kp, seed, expected_choices in both_choice_cases:
        resp = await async_client.get(
            "/v1/practice/example",
            params={"node_id": node_id, "cognitive_level": kp, "seed": seed},
        )
        assert resp.status_code == 200, f"Failed for {node_id} KP={kp} seed={seed}"
        payload = resp.json()
        for key in ("worked_example", "twin_example"):
            ex = payload[key]
            assert ex is not None, f"Missing {key} for {node_id} KP={kp} seed={seed}"
            assert "faded_step_choices" in ex
            assert ex["faded_step_choices"] == expected_choices
            assert ex["faded_step_canonical_answer"] in ex["faded_step_choices"]

    # gr9_num_001 KP 3 seed=1: worked_example is Non-Real (with choices), while twin_example
    # may be numeric odd_cube_root (None) or another classification task (with choices).
    resp_nr = await async_client.get(
        "/v1/practice/example",
        params={"node_id": "gr9_num_001", "cognitive_level": 3, "seed": 1},
    )
    assert resp_nr.status_code == 200
    payload_nr = resp_nr.json()
    we_nr = payload_nr["worked_example"]
    tw_nr = payload_nr["twin_example"]
    assert we_nr is not None and tw_nr is not None
    assert we_nr["faded_step_canonical_answer"] == "Non-Real"
    assert we_nr["faded_step_choices"] == ["Real", "Non-Real", "Undefined"]
    assert "faded_step_choices" in tw_nr
    if tw_nr["faded_step_choices"] is not None:
        assert tw_nr["faded_step_canonical_answer"] in tw_nr["faded_step_choices"]
