"""Targeted regression tests for Batch 3 Layer 2 QA fixes across gr9_fin_001–gr9_fin_006.

Covers:
1. Exact SA CAPS ROUND_HALF_UP currency rounding (specifically gr9_fin_006 seed 1: 10531.125 -> 10531,13).
2. SA CAPS space thousands separators in prompts, solutions, worked examples, and MC labels while
   keeping canonical target_answer and faded_step_canonical_answer grading strings compact.
3. Zero worked_example identical-answer spoilers (gr9_fin_001, gr9_fin_002, and siblings).
4. Zero 5-seed duplicate_prompt_streak collisions (gr9_fin_003, gr9_fin_004, gr9_fin_005).
5. Zero UTF-8 mojibake in blueprints/gr9_fin_00*/lesson.md.
6. Mobile-friendly solution steps <= 95 chars (gr9_fin_004, gr9_fin_006) and one '=' per line.
"""

from __future__ import annotations

import re
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace

import pytest

from app.generators.registry import generate_problem_for_node
from app.generators.spec_engine import round_half_up, round_half_up_2

REPO_ROOT = Path(__file__).resolve().parents[1]
FIN_NODES: tuple[str, ...] = (
    "gr9_fin_001",
    "gr9_fin_002",
    "gr9_fin_003",
    "gr9_fin_004",
    "gr9_fin_005",
    "gr9_fin_006",
)
_UNSPACED_4PLUS_RE = re.compile(r"(?<![A-Za-z0-9_\\.,])(?<!\{,\})\d{4,}(?![A-Za-z0-9_])")
_MULTI_EQ_IGNORE_RE = re.compile(r"(==|!=|<=|>=|\\neq|\\leq|\\geq)")


def test_round_half_up_helpers_never_use_bankers_rounding() -> None:
    """Exact .xx5 half-cent ties always round up per SA CAPS."""
    assert round_half_up_2(Decimal("10531.125")) == 10531.13
    assert round_half_up_2(10531.125) == 10531.13
    assert round_half_up_2(Decimal("20420.505")) == 20420.51
    assert round_half_up_2(Decimal("1.025")) == 1.03
    assert round_half_up_2(Decimal("0.005")) == 0.01
    assert round_half_up(2.5) == 3
    assert round_half_up(3.5) == 4


def test_gr9_fin_006_combined_seed1_caps_round_half_up_10531_13() -> None:
    """gr9_fin_006 fin_combined_fx_discount_vat_hp seed 1 must produce 10531,13 (not 10531,12)."""
    node = SimpleNamespace(id="gr9_fin_006")
    bundle = generate_problem_for_node(node, cognitive_level=3, seed=1, is_placement_mc=False)
    assert bundle.task_id == "fin_combined_fx_discount_vat_hp"

    # Canonical target answers
    assert bundle.canonical_expr_strings == ["10175,00", "10531,13", "381,75"]
    assert "10531,12" not in bundle.canonical_expr_strings

    # MC correct option displays CAPS-spaced 10 531,13 (never 10531,12 / 10 531,12)
    correct_opts = [o for o in bundle.mc_options if o.option_id == bundle.correct_option_id]
    assert len(correct_opts) == 1
    correct_label = correct_opts[0].label_sa_latex
    assert "10 531,13" in correct_label
    assert "10531,12" not in correct_label
    assert "10 531,12" not in correct_label

    # Displayed solution steps show CAPS-spaced \text{R}10\ 531{,}13 and clean \text{USD}\ spacing
    joined_steps = "\n".join(bundle.solution_steps_sa_latex or [])
    assert r"10\ 531{,}13" in joined_steps
    assert "10531,12" not in joined_steps
    assert r"10\ 531{,}12" not in joined_steps
    assert r"\text{USD}\ 550" in bundle.prompt_sa_latex


@pytest.mark.parametrize("node_id", FIN_NODES)
def test_financial_nodes_format_displayed_thousands_and_keep_canonical_compact(node_id: str) -> None:
    """Displayed numbers >= 1 000 use SA CAPS spaces; canonical grading answers remain compact."""
    node = SimpleNamespace(id=node_id)
    for kp in (1, 2, 3, 4):
        for seed in range(1, 31):
            bundle = generate_problem_for_node(node, cognitive_level=kp, seed=seed, is_placement_mc=False)

            # Prompt, solution steps, worked example, and MC labels have zero unspaced 4+ digit numbers
            display_texts = [
                bundle.prompt_sa_latex,
                *(bundle.solution_steps_sa_latex or []),
                *(o.label_sa_latex for o in bundle.mc_options),
            ]
            if bundle.worked_example is not None:
                display_texts.append(bundle.worked_example.example_prompt_sa_latex)
                display_texts.extend(s.step_latex for s in bundle.worked_example.modelled_steps)

            for txt in display_texts:
                assert not _UNSPACED_4PLUS_RE.search(txt), (
                    f"{node_id} KP={kp} seed={seed}: unspaced 4+ digit number in {txt!r}"
                )

            # Canonical target_answer strings stay free of LaTeX spaces/braces
            for ans in bundle.canonical_expr_strings:
                assert r"\ " not in ans
                assert "{,}" not in ans


def test_gr9_fin_001_and_002_no_worked_example_identical_answer_spoilers() -> None:
    """Worked examples never share the same canonical final answer as the active practice problem."""
    for node_id in ("gr9_fin_001", "gr9_fin_002"):
        node = SimpleNamespace(id=node_id)
        for kp in (1, 2, 3, 4):
            for seed in range(1, 61):
                bundle = generate_problem_for_node(node, cognitive_level=kp, seed=seed, is_placement_mc=False)
                we = bundle.worked_example
                assert we is not None
                active_ans = "; ".join(bundle.canonical_expr_strings).strip()
                assert we.faded_step_canonical_answer.strip() != active_ans, (
                    f"{node_id} KP={kp} seed={seed} ({bundle.task_id}): "
                    f"worked_example answer {we.faded_step_canonical_answer!r} == active {active_ans!r}"
                )
                assert we.example_prompt_sa_latex.strip() != bundle.prompt_sa_latex.strip()


@pytest.mark.parametrize("node_id", ("gr9_fin_003", "gr9_fin_004", "gr9_fin_005"))
def test_no_five_seed_duplicate_prompt_streak(node_id: str) -> None:
    """No identical prompt repeats within any 5-seed window across KP1–KP4."""
    node = SimpleNamespace(id=node_id)
    for kp in (1, 2, 3, 4):
        prompts = [
            generate_problem_for_node(node, cognitive_level=kp, seed=seed, is_placement_mc=False).prompt_sa_latex
            for seed in range(1, 51)
        ]
        for idx in range(len(prompts) - 4):
            window = prompts[idx : idx + 5]
            assert len(set(window)) == 5, (
                f"{node_id} KP={kp} seeds {idx + 1}..{idx + 5} repeated a prompt"
            )


def test_financial_lessons_have_zero_utf8_mojibake() -> None:
    """No blueprints/gr9_fin_00*/lesson.md contains double-encoded UTF-8 mojibake."""
    bad_markers = ("\u00e2\u201a\u00ac", "\u00c2\u00a3", "\u00e2\u20ac\u201c", "\u00e2\u20ac\u201d", "\ufeff")
    for node_id in FIN_NODES:
        lesson_path = REPO_ROOT / "blueprints" / node_id / "lesson.md"
        text = lesson_path.read_text(encoding="utf-8")
        for marker in bad_markers:
            assert marker not in text, f"Found mojibake/BOM {marker!r} in {lesson_path}"


def test_gr9_fin_004_and_006_mobile_width_and_single_equals() -> None:
    """Solution steps stay <= 95 chars and obey one '=' per line across gr9_fin_004 and gr9_fin_006."""
    for node_id in ("gr9_fin_004", "gr9_fin_006"):
        node = SimpleNamespace(id=node_id)
        for kp in (1, 2, 3, 4):
            for seed in range(1, 51):
                bundle = generate_problem_for_node(node, cognitive_level=kp, seed=seed, is_placement_mc=False)
                for step in bundle.solution_steps_sa_latex or []:
                    assert len(step.strip()) <= 95, (
                        f"{node_id} KP={kp} seed={seed} ({bundle.task_id}): step too long ({len(step)}): {step!r}"
                    )
                    cleaned = _MULTI_EQ_IGNORE_RE.sub("", step)
                    assert cleaned.count("=") <= 1, (
                        f"{node_id} KP={kp} seed={seed}: multiple '=' in {step!r}"
                    )
