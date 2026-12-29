"""Deterministic unit tests for scripts/qa_swarm.py Layer 2 backfill extensions.

Verifies (strictly offline, zero Gemini API calls):
1. Check A: SA CAPS terminology precision check catches 'negative whole/natural number(s)'
   across lesson.md, spec.json, and bundle fields, and passes 'negative integer(s)'.
2. Check B: Worked & twin example concept alignment flags task_id / sub_variant mismatches
   and prompt/answer spoilers while identifying generator vs _notebook_extras origin.
3. CLI --delay argument parsing and inter-node sleep pacing in run_swarm().
4. ISO timestamp header (**Audited:** YYYY-MM-DD HH:MM) in render_node_markdown_report().
"""

from __future__ import annotations

import inspect
import re
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import pytest
from app.generators.base import (
    GeneratedProblemBundle,
    InteractiveWorkedExample,
    SocraticStepServerOnly,
    WorkedExampleStep,
)
from app.generators.registry import generate_problem_for_node
from app.generators.spec_engine import load_lesson_markdown, load_node_spec
from scripts import qa_swarm
from scripts.qa_schemas import (
    ExaminerAuditReport,
    LearnerAuditReport,
    NodeQAReport,
)


def _make_we(
    prompt: str,
    canonical: str,
    *,
    rule_summary: str = "Apply the CAPS rule.",
    step_latex: str = "$2x = 8$",
    explanation: str = "Simplify both sides",
) -> InteractiveWorkedExample:
    return InteractiveWorkedExample(
        rule_summary_sa_latex=rule_summary,
        example_prompt_sa_latex=prompt,
        modelled_steps=[WorkedExampleStep(step_latex=step_latex, explanation_short=explanation)],
        faded_step_prompt_latex=r"$x = \square$",
        faded_step_canonical_answer=canonical,
    )


def _make_bundle(
    *,
    node_id: str = "gr9_test_001",
    task_id: str = "task_simplify",
    prompt: str = "Simplify completely: $2x + 4$",
    canonical: list[str] | None = None,
    solution_steps: list[str] | None = None,
    worked_example: InteractiveWorkedExample | None = None,
    socratic_hint: str = "Factor out the HCF.",
    trap_feedback: str = "Remember to divide both terms.",
    seed_parameters: dict | None = None,
    ui_input_type: str = "math_input",
) -> GeneratedProblemBundle:
    return GeneratedProblemBundle(
        node_id=node_id,
        cognitive_level=1,
        prompt_sa_latex=prompt,
        canonical_expr_strings=canonical if canonical is not None else ["2(x + 2)"],
        solution_steps_sa_latex=solution_steps if solution_steps is not None else ["$2(x + 2)$"],
        worked_example=worked_example,
        socratic_steps=[
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=socratic_hint,
                expected_sub_answer_exprs=["2"],
            )
        ],
        trap_diagnostics_spec=[{"trap_id": "t1", "feedback": trap_feedback}],
        task_id=task_id,
        seed_parameters=seed_parameters or {"task_id": task_id},
        ui_input_type=ui_input_type,
    )


# ---------------------------------------------------------------------------
# Check A: SA CAPS Terminology Precision
# ---------------------------------------------------------------------------


def test_caps_terminology_precision_catches_non_caps_phrases_and_passes_negative_integer() -> None:
    """Catch 'negative whole/natural number(s)' in lesson, spec, and bundle fields; pass 'negative integer(s)'."""
    clean_we = _make_we(
        "Evaluate $-3 + 5$",
        "2",
        rule_summary="Add a negative integer and a positive integer carefully.",
    )
    clean_bundle = _make_bundle(
        prompt="Evaluate the negative integer expression: $-4 + 7$",
        canonical=["3"],
        solution_steps=["Start at the negative integer $-4$ and move $7$ units right."],
        worked_example=clean_we,
        socratic_hint="A negative integer sits to the left of $0$.",
        trap_feedback="Do not drop the minus sign on the negative integer.",
    )
    clean_spec = {
        "node_id": "gr9_test_001",
        "title": "Integers",
        "difficulty_ladder": {},
        "trap_diagnostics": [{"trap_id": "t1", "feedback": "Check the negative integers."}],
    }
    clean_lesson = "Integers include positive integers, negative integers, and zero."

    assert (
        qa_swarm.audit_caps_terminology_precision(
            "gr9_test_001",
            clean_spec,
            clean_lesson,
            [qa_swarm.SampledBundle(kp=1, seed=1, bundle=clean_bundle)],
        )
        == []
    )

    bad_we = _make_we(
        "Evaluate $-3 + 5$",
        "2",
        rule_summary="Subtracting a Negative Whole Number is equivalent to adding its inverse.",
    )
    bad_bundle = _make_bundle(
        prompt="Find the sum of a negative natural number and $5$: $-2 + 5$",
        canonical=["3"],
        solution_steps=["Treat $-2$ as a negative whole number on the number line."],
        worked_example=bad_we,
        socratic_hint="Remember negative natural numbers are below zero.",
        trap_feedback="Careful when multiplying two negative whole numbers.",
    )
    bad_spec = {
        "node_id": "gr9_test_001",
        "knowledge_points": [
            {"rule_summary_sa_latex": "A negative whole number is less than zero."}
        ],
    }
    bad_lesson = "Line 1 ok.\nIntegers include both positive and negative whole numbers as well as zero."

    issues = qa_swarm.audit_caps_terminology_precision(
        "gr9_test_001",
        bad_spec,
        bad_lesson,
        [qa_swarm.SampledBundle(kp=1, seed=1, bundle=bad_bundle)],
    )
    assert len(issues) >= 6
    assert all(i.severity == "high" for i in issues)
    assert all(i.category == "caps_terminology_precision" for i in issues)
    locations = {i.location for i in issues}
    assert "lesson.md line 2" in locations
    assert "spec.json:knowledge_points[0].rule_summary_sa_latex" in locations
    assert any("prompt_sa_latex" in loc for loc in locations)
    assert any("solution_steps_sa_latex[0]" in loc for loc in locations)
    assert any("worked_example.rule_summary_sa_latex" in loc for loc in locations)
    assert any("socratic_steps[0].hint_sa_latex" in loc for loc in locations)
    assert any("trap_diagnostics[t1].feedback" in loc for loc in locations)


def test_caps_terminology_precision_gr9_int_001_lesson_clean_and_regression_caught() -> None:
    """Verify patched gr9_int_001 lesson is clean and re-introducing 'negative whole numbers' is flagged."""
    spec = load_node_spec("gr9_int_001")
    lesson_md = load_lesson_markdown("gr9_int_001") or ""
    assert qa_swarm.audit_caps_terminology_precision("gr9_int_001", spec, lesson_md, []) == []

    regressed_lesson = lesson_md.replace("negative integers", "negative whole numbers", 1)
    issues = qa_swarm.audit_caps_terminology_precision("gr9_int_001", spec, regressed_lesson, [])
    assert any(
        i.category == "caps_terminology_precision"
        and i.severity == "high"
        and "lesson.md line 3" in i.location
        for i in issues
    )


def test_agent5_prompt_includes_caps_terminology_precision_rule() -> None:
    """Agent 5 CAPS Examiner prompt explicitly checks 'negative whole number' vs 'negative integer'."""
    src = inspect.getsource(qa_swarm.run_agent5_caps_examiner)
    assert "negative whole number" in src.lower()
    assert "negative integer" in src.lower()


# ---------------------------------------------------------------------------
# Check B: Worked & Twin Example Concept Alignment
# ---------------------------------------------------------------------------


def test_example_concept_alignment_passes_aligned_and_flags_mismatches() -> None:
    """Detect generator worked_example mismatch, _notebook_extras twin_example mismatch, and spoilers."""
    spec = {
        "difficulty_ladder": {
            "q1": {
                "tasks": [
                    {
                        "task_id": "task_simplify",
                        "prompt_template": "Simplify completely: $[[expr]]$",
                    },
                    {
                        "task_id": "task_undefined",
                        "prompt_template": "For what value of $x$ is $[[expr]]$ undefined?",
                    },
                ]
            }
        }
    }

    aligned_we = _make_we("Simplify completely: $3x + 6$", "3(x + 2)")
    aligned_twin = _make_we("Simplify completely: $4x + 8$", "4(x + 2)")
    bundle_ok = _make_bundle(
        task_id="task_simplify",
        prompt="Simplify completely: $2x + 4$",
        canonical=["2(x + 2)"],
        worked_example=aligned_we,
    )
    sb_ok = qa_swarm.SampledBundle(kp=1, seed=1, bundle=bundle_ok)
    assert (
        qa_swarm.audit_example_concept_alignment(
            "gr9_test_001",
            spec,
            [sb_ok],
            twin_by_key={(1, 1): aligned_twin},
        )
        == []
    )

    # Mismatched worked_example (from generator) + mismatched twin_example (from _notebook_extras)
    bad_we = _make_we("For what value of $x$ is $\\frac{x + 1}{x - 5}$ undefined?", "5")
    bad_twin = _make_we("For what value of $x$ is $\\frac{x + 2}{x - 7}$ undefined?", "7")
    bundle_bad = _make_bundle(
        task_id="task_simplify",
        prompt="Simplify completely: $2x + 4$",
        canonical=["2(x + 2)"],
        worked_example=bad_we,
    )
    sb_bad = qa_swarm.SampledBundle(kp=1, seed=2, bundle=bundle_bad)
    issues = qa_swarm.audit_example_concept_alignment(
        "gr9_test_001",
        spec,
        [sb_bad],
        twin_by_key={(1, 2): bad_twin},
    )
    assert len(issues) == 2
    assert all(i.category == "example_concept_mismatch" for i in issues)
    we_issue = next(i for i in issues if "worked_example" in i.location)
    twin_issue = next(i for i in issues if "twin_example" in i.location)
    assert we_issue.severity == "high"
    assert "generator's worked_example" in we_issue.summary
    assert "task_undefined" in we_issue.summary
    assert twin_issue.severity == "medium"
    assert "_notebook_extras's twin_example" in twin_issue.summary
    assert "task_undefined" in twin_issue.summary

    # Identical prompt / identical answer spoiler check
    spoiler_we = _make_we("Simplify completely: $2x + 4$", "2(x + 2)")
    bundle_spoiler = _make_bundle(
        task_id="task_simplify",
        prompt="Simplify completely: $2x + 4$",
        canonical=["2(x + 2)"],
        worked_example=spoiler_we,
    )
    spoiler_issues = qa_swarm.audit_example_concept_alignment(
        "gr9_test_001",
        spec,
        [qa_swarm.SampledBundle(kp=1, seed=3, bundle=bundle_spoiler)],
        twin_by_key={(1, 3): aligned_twin},
    )
    assert any("Identical prompt spoiler" in i.summary for i in spoiler_issues)
    assert any("Identical answer spoiler" in i.summary for i in spoiler_issues)


def test_example_concept_alignment_real_gr9_alg_010_distinguishes_we_vs_twin() -> None:
    """Real gr9_alg_010 KP1: both worked_example and _notebook_extras twin_example align with zero mismatches."""
    from app.api.practice import _notebook_extras

    spec = load_node_spec("gr9_alg_010")
    node = SimpleNamespace(id="gr9_alg_010")
    samples: list[qa_swarm.SampledBundle] = []

    for seed in range(1, 13):
        b = generate_problem_for_node(node, cognitive_level=1, seed=seed, is_placement_mc=False)
        samples.append(qa_swarm.SampledBundle(kp=1, seed=seed, bundle=b))
        twin = _notebook_extras(node, b, seed)["twin_example"]
        assert twin is not None
        assert b.worked_example is not None
        # Anti-spoiler: distinct prompt and distinct final canonical answer from both active and worked_example
        active_prompt = b.prompt_sa_latex.strip()
        we_prompt = b.worked_example.example_prompt_sa_latex.strip()
        twin_prompt = twin.example_prompt_sa_latex.strip()
        assert twin_prompt != active_prompt
        assert twin_prompt != we_prompt
        active_final = (
            b.canonical_expr_strings[-1]
            if b.ui_input_type == "multi_line_steps"
            else "; ".join(b.canonical_expr_strings)
        ).strip().lower()
        we_ans = (b.worked_example.faded_step_canonical_answer or "").strip().lower()
        twin_ans = (twin.faded_step_canonical_answer or "").strip().lower()
        assert twin_ans != active_final
        assert twin_ans != we_ans

        # Concept alignment: simplification gets simplification twin; restriction gets restriction twin
        twin_low = twin_prompt.lower()
        if b.task_id == "simp_restriction_find":
            assert "undefined" in twin_low
        else:
            assert "simplify" in twin_low
            assert "undefined" not in twin_low

    issues = qa_swarm.audit_example_concept_alignment("gr9_alg_010", spec, samples)
    assert issues == [], f"Expected zero example_concept_mismatch findings on gr9_alg_010 KP1, got: {issues}"


def test_notebook_extras_prefers_same_task_and_sub_variant_with_diff_task_fallback(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """_notebook_extras prefers same task_id + sub_variant with distinct prompt/answer, falling back to diff_task only if needed."""
    from app.api import practice

    node = SimpleNamespace(id="gr9_alg_008")
    # Real multi-task / sub_variant node check (gr9_alg_008 KP2 has sub_variants)
    for seed in range(1, 9):
        b = generate_problem_for_node(node, cognitive_level=2, seed=seed, is_placement_mc=False)
        twin = practice._notebook_extras(node, b, seed)["twin_example"]
        assert twin is not None
        assert b.worked_example is not None
        assert twin.example_prompt_sa_latex.strip() != b.prompt_sa_latex.strip()
        assert twin.example_prompt_sa_latex.strip() != b.worked_example.example_prompt_sa_latex.strip()
        active_final = (
            b.canonical_expr_strings[-1]
            if b.ui_input_type == "multi_line_steps"
            else "; ".join(b.canonical_expr_strings)
        ).strip().lower()
        assert (twin.faded_step_canonical_answer or "").strip().lower() != active_final
        assert (
            (twin.faded_step_canonical_answer or "").strip().lower()
            != (b.worked_example.faded_step_canonical_answer or "").strip().lower()
        )

    # Synthetic verification of priority order:
    # 1) same_task + same_sub_variant beats same_task + diff_sub_variant and diff_task
    active = _make_bundle(
        task_id="task_a",
        prompt="Simplify: $2x + 4$",
        canonical=["2(x + 2)"],
        worked_example=_make_we("Simplify: $3x + 6$", "3(x + 2)"),
        seed_parameters={"task_id": "task_a", "sub_variant": "sv1"},
    )
    cand_diff_task = _make_bundle(
        task_id="task_b",
        prompt="Other: $9x$",
        canonical=["9x"],
        worked_example=_make_we("Other: $7x$", "7x"),
        seed_parameters={"task_id": "task_b", "sub_variant": "sv1"},
    )
    cand_same_task_diff_sv = _make_bundle(
        task_id="task_a",
        prompt="Simplify: $4x - 8$",
        canonical=["4(x - 2)"],
        worked_example=_make_we("Simplify: $4x - 8$", "4(x - 2)"),
        seed_parameters={"task_id": "task_a", "sub_variant": "sv2"},
    )
    cand_same_task_same_sv = _make_bundle(
        task_id="task_a",
        prompt="Simplify: $5x + 10$",
        canonical=["5(x + 2)"],
        worked_example=_make_we("Simplify: $5x + 10$", "5(x + 2)"),
        seed_parameters={"task_id": "task_a", "sub_variant": "sv1"},
    )
    cand_spoiler_same_ans = _make_bundle(
        task_id="task_a",
        prompt="Simplify: $2x + 4$ (alt)",
        canonical=["2(x + 2)"],
        worked_example=_make_we("Simplify: $2x + 4$ (alt)", "2(x + 2)"),
        seed_parameters={"task_id": "task_a", "sub_variant": "sv1"},
    )

    seq = [cand_spoiler_same_ans, cand_diff_task, cand_same_task_diff_sv, cand_same_task_same_sv]

    def _fake_gen(_node, *, cognitive_level, seed, is_placement_mc=False):
        _ = cognitive_level, is_placement_mc
        idx = (seed - (1 + practice.TWIN_SEED_OFFSET)) % len(seq)
        return seq[idx]

    monkeypatch.setattr(practice, "generate_problem_for_node", _fake_gen)
    chosen = practice._notebook_extras(SimpleNamespace(id="gr9_test_001"), active, 1)["twin_example"]
    assert chosen is not None
    assert chosen.example_prompt_sa_latex == "Simplify: $5x + 10$"
    assert chosen.faded_step_canonical_answer == "5(x + 2)"

    # 2) Fallback to diff_task ONLY when every same_task candidate collides with active/WE prompt or answer
    fallback_seq = [cand_spoiler_same_ans, cand_diff_task]

    def _fake_gen_fallback(_node, *, cognitive_level, seed, is_placement_mc=False):
        _ = cognitive_level, is_placement_mc
        idx = (seed - (1 + practice.TWIN_SEED_OFFSET)) % len(fallback_seq)
        return fallback_seq[idx]

    monkeypatch.setattr(practice, "generate_problem_for_node", _fake_gen_fallback)
    fallback_chosen = practice._notebook_extras(SimpleNamespace(id="gr9_test_001"), active, 1)[
        "twin_example"
    ]
    assert fallback_chosen is not None
    assert fallback_chosen.example_prompt_sa_latex == "Other: $7x$"
    assert fallback_chosen.faded_step_canonical_answer == "7x"


# ---------------------------------------------------------------------------
# CLI --delay & Report Timestamp
# ---------------------------------------------------------------------------


def test_parse_args_supports_delay_flag() -> None:
    """--delay defaults to 0.0 and parses positive floats cleanly."""
    args_default = qa_swarm.parse_args(["gr9_exp_001"])
    assert args_default.delay == 0.0
    assert args_default.node_id == "gr9_exp_001"

    args_custom = qa_swarm.parse_args(
        ["--nodes", "gr9_exp_001", "gr9_exp_002", "--concurrency", "1", "--delay", "3.5"]
    )
    assert args_custom.nodes == ["gr9_exp_001", "gr9_exp_002"]
    assert args_custom.concurrency == 1
    assert args_custom.delay == pytest.approx(3.5)


def _make_dummy_audit(node_id: str, audited_at: str = "2026-12-09 11:30") -> qa_swarm.FullNodeAudit:
    return qa_swarm.FullNodeAudit(
        report=NodeQAReport(
            node_id=node_id,
            grade=9,
            verdict="SHIP",
            deterministic_pass=True,
            blind_solver_agreement_pct=100.0,
            unique_answer_ratio=0.75,
            total_critical=0,
            total_high=0,
            total_medium=0,
            issues=[],
        ),
        title="Dummy Node",
        phase_name="Senior Phase (Grades 7–9)",
        model_used="gemini-3.8-flash",
        agent1=qa_swarm.Agent1Result(passed=True),
        agent2=qa_swarm.Agent2Result(
            passed=True,
            unique_answer_ratio=0.75,
            shannon_entropy_bits=6.5,
            max_answer_share_pct=2.0,
            streak_collisions=0,
            spoiler_collisions=0,
            mobile_overflow_count=0,
            mastery_sim_ok=True,
        ),
        agent3=qa_swarm.Agent3Result(agreement_pct=100.0, total_checked=12, agreed_count=12),
        agent4=qa_swarm.Agent4Result(
            report=LearnerAuditReport(
                grade_level_fit="appropriate",
                jargon_flags=[],
                instruction_clarity_flags=[],
                cognitive_leap_flags=[],
            )
        ),
        agent5=qa_swarm.Agent5Result(
            report=ExaminerAuditReport(
                learning_gain_score=5,
                caps_notation_flags=[],
                depth_and_scaffolding_flags=[],
                distractor_and_solution_flags=[],
            )
        ),
        elapsed_seconds=1.23,
        audited_at=audited_at,
    )


def test_render_node_markdown_report_includes_iso_timestamp() -> None:
    """render_node_markdown_report emits an ISO **Audited:** YYYY-MM-DD HH:MM header."""
    audit = _make_dummy_audit("gr9_exp_001", audited_at="2026-12-09 11:30")
    md = qa_swarm.render_node_markdown_report(audit)
    assert "**Audited:** 2026-12-09 11:30" in md
    assert re.search(r"\*\*Audited:\*\*\s+\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}", md)


async def test_run_swarm_sleeps_between_nodes_when_delay_positive(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """run_swarm sleeps `delay` seconds between nodes when concurrency=1 (no external API calls)."""
    monkeypatch.setenv("GEMINI_API_KEY", "dummy-test-key")
    monkeypatch.setattr(qa_swarm, "QA_REPORTS_DIR", tmp_path)

    sleep_calls: list[float] = []

    async def _fake_sleep(sec: float) -> None:
        sleep_calls.append(sec)

    async def _fake_audit(client, nid: str, *, total_seeds: int = 200, model: str = qa_swarm.MODEL_NAME):
        _ = client, total_seeds, model
        return _make_dummy_audit(nid)

    with (
        patch.object(qa_swarm.genai, "Client", return_value=SimpleNamespace()),
        patch.object(qa_swarm, "audit_single_node", new=AsyncMock(side_effect=_fake_audit)),
        patch.object(qa_swarm.asyncio, "sleep", new=_fake_sleep),
    ):
        await qa_swarm.run_swarm(
            ["gr9_exp_001", "gr9_exp_002", "gr9_exp_003"],
            concurrency=1,
            delay=4.5,
        )

    assert sleep_calls == [4.5, 4.5]
    assert (tmp_path / "gr9_exp_001_report.md").exists()
    assert "**Audited:**" in (tmp_path / "gr9_exp_001_report.md").read_text(encoding="utf-8")
    assert (tmp_path / "SUMMARY_DASHBOARD.md").exists()


def test_qa_swarm_wave6_harness_alignment() -> None:
    """Verify BlindSolveItem field order, Rule 1 decimal rejection, sketch_task, diagram digest, and trap synthesis."""
    from scripts.qa_schemas import BlindSolveItem

    # 1. BlindSolveItem field ordering: reasoning_brief before computed_answer
    field_names = list(BlindSolveItem.model_fields.keys())
    assert field_names.index("reasoning_brief") < field_names.index("computed_answer")

    # 2. Rule 1 decimal-point rejection in grade_bundle_input and no dot_decimal valid variants
    dec_bundle = _make_bundle(
        node_id="gr9_pfa_015",
        task_id="pfa_calc_gradient",
        prompt="Calculate the gradient.",
        canonical=["3/2"],
    )
    dot_outcome = qa_swarm.grade_bundle_input(dec_bundle, "1.5")
    assert not dot_outcome.is_correct and dot_outcome.reason == "FORMAT_INTERCEPT"
    variants = qa_swarm._generate_valid_sa_variants(dec_bundle)
    assert all(lbl not in ("dot_decimal", "final_dot", "sci_star_dot") for lbl, _ in variants)
    assert any(lbl == "sa_decimal_comma" and val == "1,5" for lbl, val in variants)

    # 3. use_spec_grader handles '=' equations and sketch_task passes through without x_equals_val
    eq_bundle = _make_bundle(
        node_id="gr9_pfa_019",
        task_id="pfa_eq_method2_grad_and_point",
        prompt="Write the equation.",
        canonical=["y = 2x - 3"],
    )
    assert qa_swarm.grade_bundle_input(eq_bundle, "y = -3 + 2x").is_correct

    sketch_bundle = generate_problem_for_node(
        SimpleNamespace(id="gr9_pfa_017"), cognitive_level=4, seed=2, is_placement_mc=False
    )
    assert sketch_bundle.ui_input_type == "sketch_with_self_check"
    assert sketch_bundle.sketch_task is not None
    sketch_variants = qa_swarm._generate_valid_sa_variants(sketch_bundle)
    assert all(lbl != "x_equals_val" for lbl, _ in sketch_variants)
    for lbl, val in sketch_variants:
        assert qa_swarm.grade_bundle_input(sketch_bundle, val).is_correct, f"Sketch variant {lbl}={val!r} failed"

    # 4. diagram_spec digest in _prompt_uniqueness_key
    b_g1 = generate_problem_for_node(
        SimpleNamespace(id="gr9_pfa_016"), cognitive_level=1, seed=1, is_placement_mc=False
    )
    b_g3 = generate_problem_for_node(
        SimpleNamespace(id="gr9_pfa_016"), cognitive_level=1, seed=3, is_placement_mc=False
    )
    assert b_g1.prompt_sa_latex == b_g3.prompt_sa_latex
    assert qa_swarm._prompt_uniqueness_key(b_g1) != qa_swarm._prompt_uniqueness_key(b_g3)

    # 5. Trap synthesiser handles submitted_value -> part 0 and ast.Add
    spec_14 = load_node_spec("gr9_pfa_014")
    b_coord = generate_problem_for_node(
        SimpleNamespace(id="gr9_pfa_014"), cognitive_level=1, seed=1, is_placement_mc=False
    )
    swap_trap = next(t for t in spec_14["trap_diagnostics"] if t["trap_id"] == "swapped_xy_coordinates")
    cands_swap, err_swap = qa_swarm.synthesize_trap_inputs_for_bundle(swap_trap, b_coord)
    assert err_swap is None and cands_swap
    assert any(
        qa_swarm.evaluate_trap_diagnostics(
            [swap_trap],
            task_id=b_coord.task_id,
            raw_input=c,
            seed_parameters=b_coord.seed_parameters,
            strict=True,
        )
        == swap_trap["feedback"]
        for c in cands_swap
    )

    b_scalar = next(
        b
        for s in range(1, 20)
        for b in (
            generate_problem_for_node(
                SimpleNamespace(id="gr9_pfa_014"), cognitive_level=3, seed=s, is_placement_mc=False
            ),
        )
        if b.task_id == "pfa_table_method_integer"
        and len(b.canonical_expr_strings) == 1
        and abs(float(b.seed_parameters.get("ans_float") or 0.0)) > 1e-6
    )
    sign_trap = next(t for t in spec_14["trap_diagnostics"] if t["trap_id"] == "wrong_sign_coordinate")
    cands_sign, err_sign = qa_swarm.synthesize_trap_inputs_for_bundle(sign_trap, b_scalar)
    assert err_sign is None and cands_sign
    assert any(
        qa_swarm.evaluate_trap_diagnostics(
            [sign_trap],
            task_id=b_scalar.task_id,
            raw_input=c,
            seed_parameters=b_scalar.seed_parameters,
            strict=True,
        )
        == sign_trap["feedback"]
        for c in cands_sign
    )


async def test_agent3_blind_solver_skips_visual_required_items() -> None:
    """Agent 3 skips diagram_spec items as visual_required without calling Gemini on them."""
    spec_14 = load_node_spec("gr9_pfa_014")
    b_vis = generate_problem_for_node(
        SimpleNamespace(id="gr9_pfa_014"), cognitive_level=1, seed=1, is_placement_mc=False
    )
    assert b_vis.diagram_spec is not None
    by_task = {b_vis.task_id or "pfa_read_coords_all_quadrants": [qa_swarm.SampledBundle(kp=1, seed=1, bundle=b_vis)]}

    with patch.object(qa_swarm, "_call_gemini_structured", new=AsyncMock()) as mock_llm:
        res = await qa_swarm.run_agent3_blind_solver(
            SimpleNamespace(), "gr9_pfa_014", 9, spec_14, by_task
        )
        mock_llm.assert_not_called()

    assert res.total_checked == 0
    assert res.visual_skipped_count == 1
    assert res.agreement_pct == 100.0
    assert res.issues == []
    assert res.details[0]["status"] == "visual_required"
    assert res.details[0]["blind_answer"] == "VISUAL_REQUIRED"
