"""Behavioural, geometry-contract, proof-grading, and async API tests for Wave 5B gr9_ssg_004."""

from __future__ import annotations

import itertools
import json
import re
import uuid
from collections.abc import AsyncGenerator
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace

import pytest
from app.api.practice import _notebook_extras
from app.curriculum.graph import ImmutableCAPSGraph
from app.curriculum.loader import load_and_validate_seed_files, seed_curriculum_to_db
from app.db.models import (
    ActiveProblemSession,
    Base,
    EvaluationStatusEnum,
    LearnerNodeState,
    NodeStatusEnum,
    Profile,
)
from app.db.session import get_db_session
from app.generators.base import GeneratedProblemBundle
from app.generators.grading import grade_submission, parse_statement_reason_rows
from app.generators.registry import generate_problem_for_node
from app.generators.spec_engine import (
    evaluate_trap_diagnostics,
    load_curriculum_graph,
    load_node_spec,
)
from app.main import create_app
from generators.grade9._caps_reasons import (
    has_competing_isosceles_reasons,
    is_valid_caps_reason,
    reasons_equivalent,
)
from generators.grade9._geometry import verify_vertex_correspondence
from generators.grade9._geometry_layout import (
    validate_diagram_spec,
    validate_unequal_angle_markings,
)
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from verify_node import (
    check_geometry_contract_guard,
    check_geometry_degree_symbol_grading,
    check_geometry_mandatory_reason_contract,
    check_geometry_retry_and_multipath_contract,
    validate_worked_example_faded_step,
)

NODE_ID = "gr9_ssg_004"
_ROOT_DIR = Path(__file__).resolve().parent.parent
_PROOF_HEADER_EXPL = (
    "Name the two triangles you are comparing before listing equal angles or side ratios."
)


def _find_bundle(
    task_id: str,
    *,
    sub_variant: str | None = None,
    kps: tuple[int, ...] = (1, 2, 3, 4),
    max_seed: int = 40,
) -> GeneratedProblemBundle:
    node = SimpleNamespace(id=NODE_ID)
    for kp in kps:
        for seed in range(1, max_seed + 1):
            bundle = generate_problem_for_node(
                node, cognitive_level=kp, seed=seed, is_placement_mc=False
            )
            if bundle.task_id != task_id:
                continue
            if sub_variant is not None and bundle.seed_parameters.get("sub_variant") != sub_variant:
                continue
            return bundle
    raise AssertionError(f"Could not generate bundle for {NODE_ID}/{task_id} ({sub_variant})")


def _grade_bundle(
    bundle: GeneratedProblemBundle,
    raw_input: str,
    *,
    fsm_state: str | None = None,
):
    return grade_submission(
        raw_input=raw_input,
        target_answers=bundle.canonical_expr_strings,
        grading_mode=bundle.grading_mode,
        required_form=bundle.required_ast_form,
        rounding=bundle.rounding,
        ui_input_type=bundle.ui_input_type,
        correct_option_id=bundle.correct_option_id,
        part_grading_modes=bundle.part_grading_modes,
        task_id=bundle.task_id,
        seed_parameters=bundle.seed_parameters,
        statement_reason_spec=bundle.statement_reason_spec,
        accepted_setups=bundle.accepted_setups,
        accepted_reasons=bundle.accepted_reasons,
        fsm_state=fsm_state,
        retry_working_spec=bundle.retry_working_spec,
    )


def _expected_trap_feedback(trap_id: str) -> str:
    spec = load_node_spec(NODE_ID)
    for trap in spec["trap_diagnostics"]:
        if trap["trap_id"] == trap_id:
            return str(trap["feedback"])
    raise KeyError(f"trap_id '{trap_id}' not found in {NODE_ID} spec.json")


# ---------------------------------------------------------------------------
# 1. Compiled Graph, Metadata & Guard 1 Lesson Diagrams
# ---------------------------------------------------------------------------


def test_gr9_ssg_004_compiled_graph_metadata_and_topological_order() -> None:
    """Compiled graph includes >= 52 nodes with locked gr9_ssg_004 metadata after all 4 prereqs."""
    graph = load_curriculum_graph()
    assert graph["node_count"] >= 52
    nodes = graph["nodes"]
    assert NODE_ID in nodes
    meta = nodes[NODE_ID]
    assert meta["title"] == "Similar Triangles: Conditions, Order and Proportional Ratios"
    assert meta["grade"] == 9
    assert meta["term"] == 2
    assert meta["display_order"] == 9
    assert meta["is_diagnostic_anchor"] is True
    assert meta["prerequisite_ids"] == ["gr9_ssg_003", "gr9_rat_003", "gr9_ssg_001", "gr9_ssg_009"]

    ordered_ids = list(nodes.keys())
    pos_004 = ordered_ids.index(NODE_ID)
    for prereq in meta["prerequisite_ids"]:
        assert ordered_ids.index(prereq) < pos_004


def test_gr9_ssg_004_lesson_inline_diagrams_all_validate() -> None:
    """Every fenced geometry-diagram JSON block in gr9_ssg_004/lesson.md passes DiagramSpec & Option B checks."""
    lesson_path = _ROOT_DIR / "blueprints" / NODE_ID / "lesson.md"
    content = lesson_path.read_text(encoding="utf-8")
    blocks = re.findall(r"```geometry-diagram\s*\n(.*?)\n```", content, flags=re.DOTALL)
    assert len(blocks) >= 13, f"Expected >= 13 Guard 1 lesson diagrams, found {len(blocks)}"
    assert "*Diagram not drawn to scale.*" not in content
    assert content.count(r"$\text{In } \triangle ") >= 3
    for idx, raw in enumerate(blocks, start=1):
        spec = json.loads(raw)
        assert validate_diagram_spec(spec) == [], f"Lesson diagram #{idx} failed validate_diagram_spec"
        assert validate_unequal_angle_markings(spec) == [], f"Lesson diagram #{idx} failed Option B check"


# ---------------------------------------------------------------------------
# 2. Rotation, Diversity, Diagrams, Proof Headers, Worked/Twin Examples & Guards
# ---------------------------------------------------------------------------


def test_gr9_ssg_004_kp1_to_kp4_contracts_diversity_and_zero_streaks() -> None:
    """All 10 tasks & sub-variants are reachable with valid diagrams, proof headers, worked/twin examples, and 0 streaks."""
    node = SimpleNamespace(id=NODE_ID)
    seen_tasks: set[str] = set()
    kp1_cond_variants: set[str] = set()
    kp1_vo_variants: set[str] = set()
    kp1_correct_labels: set[str] = set()

    for kp in (1, 2, 3, 4):
        prev_prompt: str | None = None
        for seed in range(1, 17):
            bundle = generate_problem_for_node(
                node, cognitive_level=kp, seed=seed, is_placement_mc=False
            )
            assert bundle.task_id is not None
            seen_tasks.add(bundle.task_id)
            assert bundle.prompt_sa_latex != prev_prompt
            prev_prompt = bundle.prompt_sa_latex

            assert bundle.diagram_spec is not None
            assert validate_diagram_spec(bundle.diagram_spec) == []
            assert validate_unequal_angle_markings(bundle.diagram_spec) == []

            we = bundle.worked_example
            assert we is not None and we.diagram_spec is not None
            assert validate_diagram_spec(we.diagram_spec) == []
            assert not validate_worked_example_faded_step(we, label=f"KP{kp}:we")
            assert all(step.active_highlight_ids for step in we.modelled_steps)

            twin = _notebook_extras(node, bundle, seed).get("twin_example")
            assert twin is not None and twin.diagram_spec is not None
            assert validate_diagram_spec(twin.diagram_spec) == []
            assert not validate_worked_example_faded_step(twin, label=f"KP{kp}:twin")
            assert all(step.active_highlight_ids for step in twin.modelled_steps)

            assert check_geometry_contract_guard(bundle, twin_example=twin, node_id=NODE_ID, tier=kp, seed=seed) == []
            assert check_geometry_degree_symbol_grading(bundle, node_id=NODE_ID, tier=kp, seed=seed) == []
            assert check_geometry_retry_and_multipath_contract(bundle, node_id=NODE_ID, tier=kp, seed=seed) == []
            assert check_geometry_mandatory_reason_contract(bundle, node_id=NODE_ID, tier=kp, seed=seed) == []

            # Mandatory unnumbered "In △... and △...:" header on every two_part_proof
            if (
                bundle.statement_reason_spec is not None
                and bundle.statement_reason_spec.mode == "two_part_proof"
            ):
                hdr = bundle.statement_reason_spec.proof_header_latex or ""
                assert hdr.startswith(r"In $\triangle ") and hdr.endswith("$:")
                assert bundle.solution_steps_sa_latex
                assert bundle.solution_steps_sa_latex[0].startswith(r"$\text{In } \triangle ")
                assert we.modelled_steps[0].step_latex.startswith(r"$\text{In } \triangle ")
                assert we.modelled_steps[0].explanation_short == _PROOF_HEADER_EXPL
                assert twin.modelled_steps[0].step_latex.startswith(r"$\text{In } \triangle ")
                assert twin.modelled_steps[0].explanation_short == _PROOF_HEADER_EXPL

            if kp == 1:
                sv = str(bundle.seed_parameters.get("sub_variant"))
                assert bundle.mc_options is not None and bundle.correct_option_id is not None
                correct_lbl = next(
                    o.label_sa_latex for o in bundle.mc_options if o.option_id == bundle.correct_option_id
                )
                if bundle.task_id == "similarity_condition_mcq":
                    kp1_cond_variants.add(sv)
                    kp1_correct_labels.add(correct_lbl)
                    assert bundle.socratic_steps
                    hint1 = bundle.socratic_steps[0].hint_sa_latex
                    for spoiler in ("∠∠∠", "sides in prop.", "Not similar", "Both congruent"):
                        assert spoiler not in hint1
                elif bundle.task_id == "similarity_vertex_order_mcq":
                    kp1_vo_variants.add(sv)

    spec = load_node_spec(NODE_ID)
    expected_tasks = {
        task["task_id"]
        for tier in spec["difficulty_ladder"].values()
        for task in tier["tasks"]
    }
    assert seen_tasks == expected_tasks
    assert kp1_cond_variants == {
        "aaa_third_angle",
        "sides_in_prop",
        "trap_additive",
        "trap_third_ratio",
        "congruent_and_similar",
    }
    assert kp1_vo_variants == {"statement", "proportion"}
    assert len(kp1_correct_labels) == 5


def test_kp1_vertex_order_and_proportion_correspondence() -> None:
    """KP 1 vertex order MCQ passes verify_vertex_correspondence on canonical option and rejects distractors."""
    vo_stmt = _find_bundle("similarity_vertex_order_mcq", sub_variant="statement", kps=(1,))
    p = vo_stmt.seed_parameters
    vmap = {p["a_l"]: p["d_l"], p["b_l"]: p["e_l"], p["c_l"]: p["f_l"]}
    assert vo_stmt.mc_options is not None and vo_stmt.correct_option_id is not None
    for opt in vo_stmt.mc_options:
        m = re.search(
            r"\\triangle\s+([A-Z]{3})\s*\\mid\\mid\\mid\s*\\triangle\s+([A-Z]{3})",
            opt.label_sa_latex,
        )
        assert m is not None
        ok = verify_vertex_correspondence(m.group(1), m.group(2), vmap)
        assert ok is (opt.option_id == vo_stmt.correct_option_id)

    vo_prop = _find_bundle("similarity_vertex_order_mcq", sub_variant="proportion", kps=(1,))
    assert vo_prop.mc_options is not None and len(vo_prop.mc_options) == 4
    assert vo_prop.correct_option_id is not None


# ---------------------------------------------------------------------------
# 3. KP 2: Formal Equiangular (∠∠∠) Proofs
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("sub_variant", ("numeric_direct", "equal_markings", "angle_sum_calc"))
def test_kp2_equiangular_proof_permutations_header_and_3rd_angle_reason(sub_variant: str) -> None:
    """KP 2 ∠∠∠ proofs carry proof_header_latex, pass all 6 permutations, and accept '3rd ∠ of △'."""
    bundle = _find_bundle("similarity_equiangular_proof_sr", sub_variant=sub_variant, kps=(2,))
    assert bundle.statement_reason_spec is not None
    assert bundle.statement_reason_spec.mode == "two_part_proof"
    assert bundle.statement_reason_spec.proof_header_latex is not None
    assert bundle.statement_reason_spec.proof_header_latex.startswith(r"In $\triangle ")
    assert bundle.statement_reason_spec.unordered_proof_groups == [["r1", "r2", "r3"]]
    assert 6 <= len(bundle.statement_reason_spec.reason_bank) <= 7
    assert not has_competing_isosceles_reasons(bundle.statement_reason_spec.reason_bank)
    assert all(is_valid_caps_reason(r) for r in bundle.statement_reason_spec.reason_bank)

    canon = parse_statement_reason_rows(bundle.canonical_expr_strings)
    assert canon is not None and len(canon) == 4

    # All 6 permutations of r1..r3 pass on S0 and S1
    for perm in itertools.permutations(canon[:3]):
        rows = [
            {"row_id": "r1", "statement": perm[0]["statement"], "reason": perm[0]["reason"]},
            {"row_id": "r2", "statement": perm[1]["statement"], "reason": perm[1]["reason"]},
            {"row_id": "r3", "statement": perm[2]["statement"], "reason": perm[2]["reason"]},
            {"row_id": "r4", "statement": canon[3]["statement"], "reason": canon[3]["reason"]},
        ]
        for state in ("S0_ACTIVE", "S1_SOCRATIC_RETRY"):
            out = _grade_bundle(bundle, json.dumps(rows, ensure_ascii=False), fsm_state=state)
            assert out.is_correct is True, f"KP2 {sub_variant} perm failed on {state}: {out}"

    # Per-row accepted_reasons also accepts '3rd ∠ of △' on the 3rd-angle row (even when permuted)
    alt_rows = [
        {"row_id": "r1", "statement": canon[2]["statement"], "reason": "3rd ∠ of △"},
        {"row_id": "r2", "statement": canon[0]["statement"], "reason": canon[0]["reason"]},
        {"row_id": "r3", "statement": canon[1]["statement"], "reason": canon[1]["reason"]},
        {"row_id": "r4", "statement": canon[3]["statement"], "reason": canon[3]["reason"]},
    ]
    assert _grade_bundle(bundle, json.dumps(alt_rows, ensure_ascii=False)).is_correct is True

    # Duplicate statement rejected
    dup_rows = [
        {"row_id": "r1", "statement": canon[0]["statement"], "reason": canon[0]["reason"]},
        {"row_id": "r2", "statement": canon[0]["statement"], "reason": canon[0]["reason"]},
        {"row_id": "r3", "statement": canon[2]["statement"], "reason": canon[2]["reason"]},
        {"row_id": "r4", "statement": canon[3]["statement"], "reason": canon[3]["reason"]},
    ]
    out_dup = _grade_bundle(bundle, json.dumps(dup_rows, ensure_ascii=False))
    assert out_dup.is_correct is False and out_dup.reason == "STATEMENT_MISMATCH"

    # Wrong vertex order on r4 rejected
    r4_opts = bundle.statement_reason_spec.rows[3].statement_options or []
    wrong_r4 = next(
        opt for opt in r4_opts
        if not _grade_bundle(
            bundle,
            json.dumps([*canon[:3], {"row_id": "r4", "statement": opt, "reason": canon[3]["reason"]}]),
        ).is_correct
    )
    out_bad_r4 = _grade_bundle(
        bundle,
        json.dumps([*canon[:3], {"row_id": "r4", "statement": wrong_r4, "reason": canon[3]["reason"]}]),
    )
    assert out_bad_r4.is_correct is False and out_bad_r4.reason == "STATEMENT_MISMATCH"


# ---------------------------------------------------------------------------
# 4. KP 3: Formal Proportional Sides (sides in prop.) Proofs
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("sub_variant", ("scale_int", "scale_half"))
def test_kp3_sides_in_prop_proof_permutations_and_header(sub_variant: str) -> None:
    """KP 3 sides in prop. pure 4-row proofs carry proof_header_latex and accept all 6 permutations."""
    bundle = _find_bundle("similarity_sides_in_prop_proof_sr", sub_variant=sub_variant, kps=(3,))
    assert bundle.statement_reason_spec is not None
    assert bundle.statement_reason_spec.mode == "two_part_proof"
    assert bundle.statement_reason_spec.proof_header_latex is not None
    assert bundle.statement_reason_spec.proof_header_latex.startswith(r"In $\triangle ")
    assert bundle.statement_reason_spec.unordered_proof_groups == [["r1", "r2", "r3"]]
    assert 6 <= len(bundle.statement_reason_spec.reason_bank) <= 7
    assert not has_competing_isosceles_reasons(bundle.statement_reason_spec.reason_bank)
    assert all(is_valid_caps_reason(r) for r in bundle.statement_reason_spec.reason_bank)

    canon = parse_statement_reason_rows(bundle.canonical_expr_strings)
    assert canon is not None and len(canon) == 4

    for perm in itertools.permutations(canon[:3]):
        rows = [
            {"row_id": "r1", "statement": perm[0]["statement"], "reason": perm[0]["reason"]},
            {"row_id": "r2", "statement": perm[1]["statement"], "reason": perm[1]["reason"]},
            {"row_id": "r3", "statement": perm[2]["statement"], "reason": perm[2]["reason"]},
            {"row_id": "r4", "statement": canon[3]["statement"], "reason": canon[3]["reason"]},
        ]
        for state in ("S0_ACTIVE", "S1_SOCRATIC_RETRY"):
            out = _grade_bundle(bundle, json.dumps(rows, ensure_ascii=False), fsm_state=state)
            assert out.is_correct is True, f"KP3 {sub_variant} perm failed on {state}: {out}"

    dup_rows = [
        {"row_id": "r1", "statement": canon[0]["statement"], "reason": canon[0]["reason"]},
        {"row_id": "r2", "statement": canon[0]["statement"], "reason": canon[0]["reason"]},
        {"row_id": "r3", "statement": canon[2]["statement"], "reason": canon[2]["reason"]},
        {"row_id": "r4", "statement": canon[3]["statement"], "reason": canon[3]["reason"]},
    ]
    out_dup = _grade_bundle(bundle, json.dumps(dup_rows, ensure_ascii=False))
    assert out_dup.is_correct is False and out_dup.reason == "STATEMENT_MISMATCH"

    r4_opts = bundle.statement_reason_spec.rows[3].statement_options or []
    wrong_r4 = next(
        opt for opt in r4_opts
        if not _grade_bundle(
            bundle,
            json.dumps([*canon[:3], {"row_id": "r4", "statement": opt, "reason": canon[3]["reason"]}]),
        ).is_correct
    )
    out_bad_r4 = _grade_bundle(
        bundle,
        json.dumps([*canon[:3], {"row_id": "r4", "statement": wrong_r4, "reason": canon[3]["reason"]}]),
    )
    assert out_bad_r4.is_correct is False and out_bad_r4.reason == "STATEMENT_MISMATCH"


# ---------------------------------------------------------------------------
# 5. KP 4: Finding Unknowns From Similarity (||| △s)
# ---------------------------------------------------------------------------


def test_kp4_direct_angle_and_multipath_angle_sum() -> None:
    """Verify KP 4 direct 1-step degree equality and multi-path angle-sum deduction."""
    ang_b = _find_bundle("similarity_direct_angle_sr", kps=(4,))
    assert ang_b.worked_example is not None
    assert ang_b.worked_example.faded_step_prompt_latex.endswith(r"= \square^\circ$")
    assert ang_b.retry_working_spec is not None and ang_b.retry_working_spec.get("min_rows") == 1
    assert len(ang_b.retry_working_spec["steps"]) == 1
    ang_val = int(ang_b.seed_parameters["x_val"])
    ang_var = ang_b.seed_parameters["unknown_var"]
    out_missing = _grade_bundle(
        ang_b, json.dumps([{"row_id": "r1", "statement": str(ang_val), "reason": "||| △s"}])
    )
    assert out_missing.is_correct is False and out_missing.reason == "MISSING_DEGREE_SYMBOL"
    assert _grade_bundle(
        ang_b, json.dumps([{"row_id": "r1", "statement": f"{ang_val}°", "reason": "||| △s"}])
    ).is_correct is True
    assert _grade_bundle(
        ang_b,
        json.dumps([{"row_id": "s1", "statement": f"{ang_var} = {ang_val}°", "reason": "||| △s"}]),
        fsm_state="S1_SOCRATIC_RETRY",
    ).is_correct is True

    b_sum = _find_bundle("similarity_angle_sum_deduction_sr", kps=(4,))
    ps = b_sum.seed_parameters
    var = ps["unknown_var"]
    alpha, beta, x_val = int(ps["alpha"]), int(ps["beta"]), int(ps["x_val"])
    path1 = [
        {"row_id": "s1", "statement": f"{var} + {alpha}° + {beta}° = 180°", "reason": "sum of ∠s in △"},
        {"row_id": "s2", "statement": f"{var} = {x_val}°", "reason": ""},
    ]
    path2 = [
        {"row_id": "s1", "statement": f"∠{ps['d_l']} = {alpha}°", "reason": "||| △s"},
        {"row_id": "s2", "statement": f"{var} + {alpha}° + {beta}° = 180°", "reason": ""},
        {"row_id": "s3", "statement": f"{var} = {x_val}°", "reason": ""},
    ]
    assert _grade_bundle(b_sum, json.dumps(path1, ensure_ascii=False), fsm_state="S1_SOCRATIC_RETRY").is_correct is True
    assert _grade_bundle(b_sum, json.dumps(path2, ensure_ascii=False), fsm_state="S1_SOCRATIC_RETRY").is_correct is True


def test_kp4_numerator_and_denominator_proportions_with_rounding() -> None:
    """Verify KP 4 numerator and denominator side proportions on Attempt 1 and Retry."""
    for sv in ("exact_int", "decimal_half"):
        b = _find_bundle("similarity_side_numerator_sr", sub_variant=sv, kps=(4,))
        canon = parse_statement_reason_rows(b.canonical_expr_strings)
        assert canon is not None and len(canon) == 1
        assert _grade_bundle(b, json.dumps(canon, ensure_ascii=False)).is_correct is True
        out_bare = _grade_bundle(b, json.dumps(canon, ensure_ascii=False), fsm_state="S1_SOCRATIC_RETRY")
        assert out_bare.is_correct is False and out_bare.reason == "WORKING_STEPS_REQUIRED"
        retry_steps = b.retry_working_spec["steps"]  # type: ignore[index]
        retry_payload = [
            {"row_id": s["row_id"], "statement": s["equation"], "reason": s.get("reason", "")}
            for s in retry_steps
        ]
        assert _grade_bundle(b, json.dumps(retry_payload, ensure_ascii=False), fsm_state="S1_SOCRATIC_RETRY").is_correct is True

    for sv in ("exact", "rounded_2dp"):
        b = _find_bundle("similarity_side_denominator_sr", sub_variant=sv, kps=(4,))
        if sv == "rounded_2dp":
            assert "2$ decimal places" in b.prompt_sa_latex
        canon = parse_statement_reason_rows(b.canonical_expr_strings)
        assert canon is not None and len(canon) == 1
        assert _grade_bundle(b, json.dumps(canon, ensure_ascii=False)).is_correct is True
        out_bare = _grade_bundle(b, json.dumps(canon, ensure_ascii=False), fsm_state="S1_SOCRATIC_RETRY")
        assert out_bare.is_correct is False and out_bare.reason == "WORKING_STEPS_REQUIRED"
        retry_steps = b.retry_working_spec["steps"]  # type: ignore[index]
        retry_payload = [
            {"row_id": s["row_id"], "statement": s["equation"], "reason": s.get("reason", "")}
            for s in retry_steps
        ]
        assert _grade_bundle(b, json.dumps(retry_payload, ensure_ascii=False), fsm_state="S1_SOCRATIC_RETRY").is_correct is True


@pytest.mark.parametrize("sub_variant", ("linear_mx_c", "linear_x_plus_c"))
def test_kp4_algebraic_side_proportion_grading(sub_variant: str) -> None:
    """Verify KP 4 algebraic linear side proportions pass Attempt 1 and multi-step Retry."""
    b = _find_bundle("similarity_algebraic_side_sr", sub_variant=sub_variant, kps=(4,))
    canon = parse_statement_reason_rows(b.canonical_expr_strings)
    assert canon is not None and len(canon) == 1
    assert _grade_bundle(b, json.dumps(canon, ensure_ascii=False)).is_correct is True
    out_bare = _grade_bundle(b, json.dumps(canon, ensure_ascii=False), fsm_state="S1_SOCRATIC_RETRY")
    assert out_bare.is_correct is False and out_bare.reason == "WORKING_STEPS_REQUIRED"
    retry_steps = b.retry_working_spec["steps"]  # type: ignore[index]
    retry_payload = [
        {"row_id": s["row_id"], "statement": s["equation"], "reason": s.get("reason", "")}
        for s in retry_steps
    ]
    assert _grade_bundle(b, json.dumps(retry_payload, ensure_ascii=False), fsm_state="S1_SOCRATIC_RETRY").is_correct is True


@pytest.mark.parametrize("sub_variant", ("sides_in_prop_deduce_angle", "aaa_deduce_side"))
def test_kp4_two_part_prove_and_deduce_permutations_and_units(sub_variant: str) -> None:
    """KP 4 prove-and-deduce carries proof_header_latex, passes all 6 permutations, and enforces units."""
    bundle = _find_bundle("similarity_prove_and_deduce_sr", sub_variant=sub_variant, kps=(4,))
    assert bundle.statement_reason_spec is not None
    assert bundle.statement_reason_spec.mode == "two_part_proof"
    assert bundle.statement_reason_spec.proof_header_latex is not None
    assert bundle.statement_reason_spec.proof_header_latex.startswith(r"In $\triangle ")
    assert bundle.statement_reason_spec.unordered_proof_groups == [["r1", "r2", "r3"]]
    assert 6 <= len(bundle.statement_reason_spec.reason_bank) <= 7
    assert not has_competing_isosceles_reasons(bundle.statement_reason_spec.reason_bank)
    assert all(is_valid_caps_reason(r) for r in bundle.statement_reason_spec.reason_bank)

    canon = parse_statement_reason_rows(bundle.canonical_expr_strings)
    assert canon is not None and len(canon) == 5
    assert bundle.statement_reason_spec.rows[4].part == 2
    assert bundle.statement_reason_spec.rows[4].statement_input_type == "math_input"

    for perm in itertools.permutations(canon[:3]):
        rows = [
            {"row_id": "r1", "statement": perm[0]["statement"], "reason": perm[0]["reason"]},
            {"row_id": "r2", "statement": perm[1]["statement"], "reason": perm[1]["reason"]},
            {"row_id": "r3", "statement": perm[2]["statement"], "reason": perm[2]["reason"]},
            {"row_id": "r4", "statement": canon[3]["statement"], "reason": canon[3]["reason"]},
            {"row_id": "r5", "statement": canon[4]["statement"], "reason": canon[4]["reason"]},
        ]
        for state in ("S0_ACTIVE", "S1_SOCRATIC_RETRY"):
            out = _grade_bundle(bundle, json.dumps(rows, ensure_ascii=False), fsm_state=state)
            assert out.is_correct is True, f"{sub_variant} perm failed on {state}: {out}"

    if sub_variant == "sides_in_prop_deduce_angle":
        degreeless = [*canon[:4], {**canon[4], "statement": canon[4]["statement"].rstrip("°")}]
        out_deg = _grade_bundle(bundle, json.dumps(degreeless, ensure_ascii=False))
        assert out_deg.is_correct is False and out_deg.reason == "MISSING_DEGREE_SYMBOL"
    else:
        # aaa_deduce_side: '3rd ∠ of △' accepted on r3 and side answer passes cleanly without °
        alt_rows = [
            {"row_id": "r1", "statement": canon[0]["statement"], "reason": canon[0]["reason"]},
            {"row_id": "r2", "statement": canon[1]["statement"], "reason": canon[1]["reason"]},
            {"row_id": "r3", "statement": canon[2]["statement"], "reason": "3rd ∠ of △"},
            {"row_id": "r4", "statement": canon[3]["statement"], "reason": canon[3]["reason"]},
            {"row_id": "r5", "statement": canon[4]["statement"], "reason": canon[4]["reason"]},
        ]
        assert "°" not in canon[4]["statement"]
        assert _grade_bundle(bundle, json.dumps(alt_rows, ensure_ascii=False)).is_correct is True


# ---------------------------------------------------------------------------
# 6. Trap Diagnostics Coverage (strict=True, Zero Canonical Collisions)
# ---------------------------------------------------------------------------


def test_gr9_ssg_004_all_trap_diagnostics_fire_cleanly() -> None:
    """Every declared trap_id in gr9_ssg_004/spec.json triggers exact feedback and never grades CORRECT."""
    # Trap 1: direct angle wrong correspondence
    b_ang = _find_bundle("similarity_direct_angle_sr", kps=(4,))
    dist_ang = int(b_ang.seed_parameters["distractor_val"])
    assert _grade_bundle(b_ang, json.dumps([{"row_id": "r1", "statement": f"{dist_ang}°", "reason": "||| △s"}])).is_correct is False
    fb1 = evaluate_trap_diagnostics(
        b_ang.trap_diagnostics_spec,
        task_id=b_ang.task_id,
        raw_input=str(dist_ang),
        seed_parameters=b_ang.seed_parameters,
        strict=True,
    )
    assert fb1 == _expected_trap_feedback("similarity_direct_angle_wrong_correspondence")

    # Trap 2: angle sum forgot subtract
    b_sum = _find_bundle("similarity_angle_sum_deduction_sr", kps=(4,))
    sum_val = int(b_sum.seed_parameters["alpha"]) + int(b_sum.seed_parameters["beta"])
    assert _grade_bundle(b_sum, json.dumps([{"row_id": "r1", "statement": f"{sum_val}°", "reason": "sum of ∠s in △"}])).is_correct is False
    fb2 = evaluate_trap_diagnostics(
        b_sum.trap_diagnostics_spec,
        task_id=b_sum.task_id,
        raw_input=str(sum_val),
        seed_parameters=b_sum.seed_parameters,
        strict=True,
    )
    assert fb2 == _expected_trap_feedback("similarity_angle_sum_forgot_subtract")

    # Trap 3 & Trap 4: inverted fraction & additive shift on numerator & denominator proportions
    for tid in ("similarity_side_numerator_sr", "similarity_side_denominator_sr"):
        b_side = _find_bundle(tid, kps=(4,))
        inv_v = str(b_side.seed_parameters["inv_trap_val"]).replace(".", ",")
        add_v = str(b_side.seed_parameters["add_trap_val"]).replace(".", ",")
        assert _grade_bundle(b_side, json.dumps([{"row_id": "r1", "statement": inv_v, "reason": "||| △s"}])).is_correct is False
        assert _grade_bundle(b_side, json.dumps([{"row_id": "r1", "statement": add_v, "reason": "||| △s"}])).is_correct is False
        fb_inv = evaluate_trap_diagnostics(
            b_side.trap_diagnostics_spec,
            task_id=b_side.task_id,
            raw_input=inv_v,
            seed_parameters=b_side.seed_parameters,
            strict=True,
        )
        assert fb_inv == _expected_trap_feedback("similarity_side_inverted_fraction")
        fb_add = evaluate_trap_diagnostics(
            b_side.trap_diagnostics_spec,
            task_id=b_side.task_id,
            raw_input=add_v,
            seed_parameters=b_side.seed_parameters,
            strict=True,
        )
        assert fb_add == _expected_trap_feedback("similarity_side_additive_shift")

    # Trap 5: algebraic sign error
    b_alg = _find_bundle("similarity_algebraic_side_sr", sub_variant="linear_mx_c", kps=(4,))
    sign_v = int(b_alg.seed_parameters["sign_trap_val"])
    assert _grade_bundle(b_alg, json.dumps([{"row_id": "r1", "statement": str(sign_v), "reason": "||| △s"}])).is_correct is False
    fb5 = evaluate_trap_diagnostics(
        b_alg.trap_diagnostics_spec,
        task_id=b_alg.task_id,
        raw_input=str(sign_v),
        seed_parameters=b_alg.seed_parameters,
        strict=True,
    )
    assert fb5 == _expected_trap_feedback("similarity_algebraic_sign_error")


# ---------------------------------------------------------------------------
# 7. Async API Round-Trip (/v1/practice/next + /v1/practice/submit)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_gr9_ssg_004_async_practice_roundtrip_and_client_stripping() -> None:
    """Full async /v1/practice/next -> /v1/practice/submit round-trip for KP 2/KP 3 two_part_proof."""
    nodes, edges = load_and_validate_seed_files(_ROOT_DIR)
    graph = ImmutableCAPSGraph.from_records(nodes, edges)

    engine = create_async_engine("sqlite+aiosqlite:///:memory:", future=True)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
    learner_id = uuid.uuid4()

    try:
        async with session_factory() as db:
            await seed_curriculum_to_db(db, nodes, edges)
            db.add(
                Profile(
                    id=learner_id,
                    display_name="Wave 5B Similarity Part 1 Tester",
                    enrolled_grade=9,
                    total_xp=0,
                )
            )
            db.add(
                LearnerNodeState(
                    learner_id=learner_id,
                    node_id=NODE_ID,
                    status=NodeStatusEnum.UNLOCKED.value,
                )
            )
            await db.commit()

            app = create_app()
            app.state.caps_graph = graph

            async def _override_db() -> AsyncGenerator[AsyncSession, None]:
                yield db

            app.dependency_overrides[get_db_session] = _override_db

            async with AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver") as client:
                # Seed 1 on KP 3 selects similarity_sides_in_prop_proof_sr (two_part_proof)
                next_resp = await client.get(
                    "/v1/practice/next",
                    params={
                        "learner_id": str(learner_id),
                        "node_id": NODE_ID,
                        "cognitive_level": 3,
                        "seed": 1,
                    },
                )
                assert next_resp.status_code == 200, next_resp.text
                payload = next_resp.json()
                assert payload["node_id"] == NODE_ID
                assert payload["diagram_spec"] is not None
                assert validate_diagram_spec(payload["diagram_spec"]) == []
                sr_client = payload["statement_reason_spec"]
                assert sr_client is not None
                assert sr_client["mode"] == "two_part_proof"
                assert sr_client["proof_header_latex"] is not None
                assert sr_client["proof_header_latex"].startswith(r"In $\triangle ")
                assert sr_client["unordered_proof_groups"] is None
                assert sr_client["retry_working_spec"] is None
                assert sr_client["accepted_setups"] is None
                assert sr_client["accepted_reasons"] is None

                active = await db.get(ActiveProblemSession, uuid.UUID(payload["problem_instance_id"]))
                assert active is not None
                canon_rows = parse_statement_reason_rows(
                    active.canonical_solution_server_only["canonical_expr_strings"]
                )
                assert canon_rows is not None and len(canon_rows) == 4

                permuted_submit = [
                    {"row_id": "r1", "statement": canon_rows[2]["statement"], "reason": canon_rows[2]["reason"]},
                    {"row_id": "r2", "statement": canon_rows[0]["statement"], "reason": canon_rows[0]["reason"]},
                    {"row_id": "r3", "statement": canon_rows[1]["statement"], "reason": canon_rows[1]["reason"]},
                    {"row_id": "r4", "statement": canon_rows[3]["statement"], "reason": canon_rows[3]["reason"]},
                ]
                sub_resp = await client.post(
                    "/v1/practice/submit",
                    json={
                        "learner_id": str(learner_id),
                        "problem_instance_id": payload["problem_instance_id"],
                        "raw_input": json.dumps(permuted_submit, ensure_ascii=False),
                        "response_time_ms": 19200,
                        "event_id": str(uuid.uuid4()),
                        "client_timestamp": datetime.now(UTC).isoformat(),
                    },
                )
                assert sub_resp.status_code == 200, sub_resp.text
                sub_data = sub_resp.json()
                assert sub_data["evaluation_status"] == EvaluationStatusEnum.CORRECT.value
                assert reasons_equivalent(canon_rows[3]["reason"], "sides in prop.")
    finally:
        await engine.dispose()
