"""Targeted unit tests for QA Batch Patch 1 across gr9_fin_004, gr9_num_001, gr9_int_002, and gr9_alg_001."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

from app.api.practice import _notebook_extras
from app.generators.registry import generate_problem_for_node
from scripts.verify_node import (
    check_faded_step_input_guard,
    check_generic_step_labels,
    check_mcq_answer_diversity,
    check_rule10_set_notation_spoiler,
    validate_worked_example_faded_step,
)

REPO_ROOT = Path(__file__).resolve().parents[1]


# ---------------------------------------------------------------------------
# Node 2: gr9_fin_004 — MCQ Diversity & Numeric Faded Steps
# ---------------------------------------------------------------------------


def test_gr9_fin_004_kp3_kp4_mcq_diversity_and_numeric_faded_steps() -> None:
    """KP3 and KP4 rotate investment/loan scenarios so all Option A/B winners occur, with numeric faded steps."""
    node = SimpleNamespace(id="gr9_fin_004")
    for kp in (3, 4):
        bundles = [
            generate_problem_for_node(node, cognitive_level=kp, seed=seed, is_placement_mc=False)
            for seed in range(1, 51)
        ]
        assert check_mcq_answer_diversity("gr9_fin_004", kp, bundles) is None

        mcq_winners = {
            b.canonical_expr_strings[0]
            for b in bundles
            if b.task_id == "ci_vs_si_decision_comparison"
        }
        assert len(mcq_winners) >= 3, f"KP{kp} expected >= 3 distinct MCQ winners, got {mcq_winners}"
        assert any("Option A" in w for w in mcq_winners)
        assert any("Option B" in w for w in mcq_winners)
        assert any("Simple Interest" in w for w in mcq_winners)
        assert any("Compound Interest" in w for w in mcq_winners)

        for idx, bundle in enumerate(bundles, start=1):
            we = bundle.worked_example
            assert we is not None
            assert not validate_worked_example_faded_step(we, label=f"gr9_fin_004:KP{kp}:s{idx}")
            assert check_faded_step_input_guard(we, node_id="gr9_fin_004", tier=kp, seed=idx) == []
            assert check_generic_step_labels(bundle, seed=idx) == []
            if bundle.task_id == "ci_vs_si_decision_comparison":
                assert "Better option" not in we.faded_step_prompt_latex
                assert "," in we.faded_step_canonical_answer


# ---------------------------------------------------------------------------
# Node 3: gr9_num_001 — Faded-Step UX, Rule 10, Twin Alignment & SA CAPS Terms
# ---------------------------------------------------------------------------


def test_gr9_num_001_faded_steps_rule10_twin_alignment_and_terminology() -> None:
    """gr9_num_001 passes all faded-step/Rule-10/label guards, aligns twins to sub-type, and avoids 'negative whole number'."""
    node = SimpleNamespace(id="gr9_num_001")
    for kp in (1, 2, 3, 4):
        for seed in range(1, 31):
            bundle = generate_problem_for_node(node, cognitive_level=kp, seed=seed, is_placement_mc=False)
            we = bundle.worked_example
            assert we is not None
            assert not validate_worked_example_faded_step(we, label=f"gr9_num_001:KP{kp}:s{seed}")
            assert check_rule10_set_notation_spoiler(we) is None
            assert check_faded_step_input_guard(we, node_id="gr9_num_001", tier=kp, seed=seed) == []
            assert check_generic_step_labels(bundle, seed=seed) == []

            # Twin worked example stays locked to the same classification sub-type
            task_id = bundle.task_id
            params = bundle.seed_parameters
            if task_id == "classify_division_by_zero":
                assert "/0" in we.example_prompt_sa_latex or "{0}" in we.example_prompt_sa_latex
                assert we.faded_step_canonical_answer == "Undefined"
            elif task_id == "classify_non_real_vs_odd_root_negative":
                if params["root_type"] == "even_square_root":
                    assert r"\sqrt{-" in we.example_prompt_sa_latex
                    assert we.faded_step_canonical_answer == "Non-Real"
                else:
                    assert r"\sqrt[3]{-" in we.example_prompt_sa_latex
                    # Computational odd-cube-root uses numeric evaluation faded step
                    assert we.faded_step_canonical_answer.startswith("-")
                    assert we.faded_step_canonical_answer[1:].isdigit()
            elif task_id == "classify_recurring_decimal_or_zero_numerator":
                if params["variant"] == "zero_over_den":
                    assert r"\dfrac{0}{" in we.example_prompt_sa_latex
                    assert we.faded_step_canonical_answer == "0"
                else:
                    assert r"\overline{" in we.example_prompt_sa_latex
            elif task_id in {"classify_simplifiable_root_quotient", "classify_root_in_denominator"}:
                assert we.faded_step_canonical_answer.isdigit()

            # Zero instances of SA CAPS terminology error 'negative whole number'
            all_text = " ".join(
                [
                    bundle.prompt_sa_latex,
                    *(bundle.solution_steps_sa_latex or []),
                    we.example_prompt_sa_latex,
                    *[s.step_latex for s in we.modelled_steps],
                ]
            ).lower()
            assert "negative whole number" not in all_text

    lesson_text = (REPO_ROOT / "blueprints" / "gr9_num_001" / "lesson.md").read_text(encoding="utf-8").lower()
    assert "negative whole number" not in lesson_text


# ---------------------------------------------------------------------------
# Node 4: gr9_int_002 — Tier Variety, Numeric Faded Steps & Descriptive Labels
# ---------------------------------------------------------------------------


def test_gr9_int_002_tier_progression_variety_and_faded_step_guards() -> None:
    """gr9_int_002 varies structure across consecutive seeds, avoids prose '= \\square', and bans Step N labels."""
    node = SimpleNamespace(id="gr9_int_002")
    for kp in (1, 2, 3, 4):
        signatures: list[tuple[str | None, str]] = []
        for seed in range(1, 25):
            bundle = generate_problem_for_node(node, cognitive_level=kp, seed=seed, is_placement_mc=False)
            twin = _notebook_extras(node, bundle, seed).get("twin_example")
            we = bundle.worked_example
            assert we is not None
            assert not validate_worked_example_faded_step(we, label=f"gr9_int_002:KP{kp}:s{seed}")
            assert check_faded_step_input_guard(we, node_id="gr9_int_002", tier=kp, seed=seed) == []
            assert check_faded_step_input_guard(twin, node_id="gr9_int_002", tier=kp, seed=seed, label="twin_example") == []
            assert check_generic_step_labels(bundle, twin_example=twin, seed=seed) == []

            p = bundle.seed_parameters
            sub_sig = str(p.get("kind") or p.get("variant") or p.get("pos_type") or p.get("has_brackets"))
            signatures.append((bundle.task_id, sub_sig))

        # Every tier cycles through at least 4 distinct structural sub-variants
        assert len(set(signatures)) >= 4, f"KP{kp} lacks structural variety: {set(signatures)}"
        # Consecutive seeds must not repeat the exact same structural variant
        for prev_sig, curr_sig in zip(signatures, signatures[1:]):
            assert prev_sig != curr_sig, f"KP{kp} repeated consecutive variant {curr_sig}"


# ---------------------------------------------------------------------------
# Node 5: gr9_alg_001 — Worked Example 2 Visual Grouping & Descriptive Labels
# ---------------------------------------------------------------------------


def test_gr9_alg_001_worked_example_2_visual_grouping_and_descriptive_step_labels() -> None:
    """gr9_alg_001 lesson uses sign-inclusive boxed visual grouping and generator has zero generic Step N labels."""
    lesson_text = (REPO_ROOT / "blueprints" / "gr9_alg_001" / "lesson.md").read_text(encoding="utf-8")
    assert r"\fcolorbox" in lesson_text
    assert "= 4x^2 + 2x^2 - 3x + 5x" in lesson_text
    assert "= 6x^2 + 2x" in lesson_text
    assert "= 10ab + 2ab - 4a - 1a" in lesson_text
    assert "= 12ab - 5a" in lesson_text
    # Ensure premature factoring notation is removed
    assert "(4 + 2)x^2" not in lesson_text
    assert "(10 + 2)ab" not in lesson_text
    assert "(7 + 4)xy" not in lesson_text

    node = SimpleNamespace(id="gr9_alg_001")
    for kp in (1, 2, 3, 4):
        for seed in range(1, 25):
            bundle = generate_problem_for_node(node, cognitive_level=kp, seed=seed, is_placement_mc=False)
            twin = _notebook_extras(node, bundle, seed).get("twin_example")
            assert check_generic_step_labels(bundle, twin_example=twin, seed=seed) == []
