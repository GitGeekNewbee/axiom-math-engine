"""Behavioural, geometry-contract, proof-grading, and async API tests for Wave 5B gr9_ssg_003."""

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

NODE_ID = "gr9_ssg_003"
_ROOT_DIR = Path(__file__).resolve().parent.parent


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


def test_gr9_ssg_003_compiled_graph_metadata_and_topological_order() -> None:
    """Compiled graph includes >= 51 nodes with locked gr9_ssg_003 metadata after all 4 prereqs."""
    graph = load_curriculum_graph()
    assert graph["node_count"] >= 51
    nodes = graph["nodes"]
    assert NODE_ID in nodes
    meta = nodes[NODE_ID]
    assert meta["title"] == "Congruent Triangles: Conditions, Proofs and Deductions"
    assert meta["grade"] == 9
    assert meta["term"] == 2
    assert meta["display_order"] == 8
    assert meta["is_diagnostic_anchor"] is True
    assert meta["prerequisite_ids"] == ["gr9_ssg_001", "gr9_ssg_009", "gr9_ssg_002", "gr9_ssg_010"]

    ordered_ids = list(nodes.keys())
    pos_003 = ordered_ids.index(NODE_ID)
    for prereq in meta["prerequisite_ids"]:
        assert ordered_ids.index(prereq) < pos_003


def test_gr9_ssg_003_lesson_inline_diagrams_all_validate() -> None:
    """Every fenced geometry-diagram JSON block in gr9_ssg_003/lesson.md passes DiagramSpec & Option B checks."""
    lesson_path = _ROOT_DIR / "blueprints" / NODE_ID / "lesson.md"
    content = lesson_path.read_text(encoding="utf-8")
    blocks = re.findall(r"```geometry-diagram\s*\n(.*?)\n```", content, flags=re.DOTALL)
    assert len(blocks) >= 11, f"Expected >= 11 Guard 1 lesson diagrams, found {len(blocks)}"
    assert "*Diagram not drawn to scale.*" not in content
    assert content.count(r"$\text{In } \triangle ") >= 4
    for idx, raw in enumerate(blocks, start=1):
        spec = json.loads(raw)
        assert validate_diagram_spec(spec) == [], f"Lesson diagram #{idx} failed validate_diagram_spec"
        assert validate_unequal_angle_markings(spec) == [], f"Lesson diagram #{idx} failed Option B check"


# ---------------------------------------------------------------------------
# 2. Rotation, Diversity, Diagrams, Highlights, Worked/Twin Examples & Guards
# ---------------------------------------------------------------------------


def test_gr9_ssg_003_kp1_to_kp4_contracts_diversity_and_zero_streaks() -> None:
    """All 9 tasks & sub-variants are reachable with valid diagrams, proof headers, worked/twin examples, and 0 streaks."""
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
                assert (
                    we.modelled_steps[0].explanation_short
                    == "Name the two triangles you are comparing before listing equal parts."
                )
                assert twin.modelled_steps[0].step_latex.startswith(r"$\text{In } \triangle ")
                assert (
                    twin.modelled_steps[0].explanation_short
                    == "Name the two triangles you are comparing before listing equal parts."
                )

            # 1-to-1 diagram-to-prompt subLabel fidelity: \hat{X}_1/_2 only when subLabel '1'/'2' drawn
            drawn_sublabels = {
                str(a.get("subLabel"))
                for a in bundle.diagram_spec.get("angles", [])
                if a.get("subLabel")
            }
            if re.search(r"\\hat\{[A-Z]\}_[12]", bundle.prompt_sa_latex):
                assert {"1", "2"}.issubset(drawn_sublabels)

            if kp == 1:
                sv = str(bundle.seed_parameters.get("sub_variant"))
                assert bundle.mc_options is not None and bundle.correct_option_id is not None
                correct_lbl = next(
                    o.label_sa_latex for o in bundle.mc_options if o.option_id == bundle.correct_option_id
                )
                if bundle.task_id == "congruence_condition_mcq":
                    kp1_cond_variants.add(sv)
                    kp1_correct_labels.add(correct_lbl)
                    # Hint 1 anti-spoiler check
                    assert bundle.socratic_steps
                    hint1 = bundle.socratic_steps[0].hint_sa_latex
                    for cond_token in ("SSS", "SAS", "AAS", "RHS", "AAA", "ASS"):
                        assert cond_token not in hint1
                elif bundle.task_id == "congruence_vertex_order_mcq":
                    kp1_vo_variants.add(sv)

    spec = load_node_spec(NODE_ID)
    expected_tasks = {
        task["task_id"]
        for tier in spec["difficulty_ladder"].values()
        for task in tier["tasks"]
    }
    assert seen_tasks == expected_tasks
    assert kp1_cond_variants == {"sss", "sas", "aas", "rhs", "right_legs_sas", "invalid_aaa", "invalid_ass"}
    assert kp1_vo_variants == {"sss", "sas", "aas"}
    assert len(kp1_correct_labels) == 6


def test_kp1_vertex_order_correspondence() -> None:
    """KP 1 vertex order MCQ passes verify_vertex_correspondence on canonical option and fails all 3 distractors."""
    vo_bundle = _find_bundle("congruence_vertex_order_mcq", kps=(1,))
    p = vo_bundle.seed_parameters
    vmap = {p["a_l"]: p["d_l"], p["b_l"]: p["e_l"], p["c_l"]: p["f_l"]}
    assert vo_bundle.mc_options is not None and vo_bundle.correct_option_id is not None
    for opt in vo_bundle.mc_options:
        m = re.search(r"\\triangle\s+([A-Z]{3})\s*\\equiv\s*\\triangle\s+([A-Z]{3})", opt.label_sa_latex)
        assert m is not None
        ok = verify_vertex_correspondence(m.group(1), m.group(2), vmap)
        if opt.option_id == vo_bundle.correct_option_id:
            assert ok is True
        else:
            assert ok is False


# ---------------------------------------------------------------------------
# 3. KP 2 Standard Proofs & KP 3 Parallel-Line / Bowtie / Quad Proofs
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "topology",
    ("detached_rotated", "shared_side_reflection", "altitude_rhs"),
)
def test_kp2_standard_proofs_all_topologies_permutations_and_header(topology: str) -> None:
    """KP 2 standard proofs (paired, shared-side, altitude RHS) carry proof_header_latex and accept all 6 permutations."""
    bundle = _find_bundle("congruence_standard_proof_sr", sub_variant=topology, kps=(2,))
    assert bundle.statement_reason_spec is not None
    assert bundle.statement_reason_spec.mode == "two_part_proof"
    assert bundle.statement_reason_spec.proof_header_latex is not None
    assert bundle.statement_reason_spec.proof_header_latex.startswith(r"In $\triangle ")
    assert bundle.statement_reason_spec.unordered_proof_groups == [["r1", "r2", "r3"]]
    assert 6 <= len(bundle.statement_reason_spec.reason_bank) <= 8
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
            assert out.is_correct is True, f"KP2 {topology} perm failed on {state}: {out}"

    dup_rows = [
        {"row_id": "r1", "statement": canon[0]["statement"], "reason": canon[0]["reason"]},
        {"row_id": "r2", "statement": canon[0]["statement"], "reason": canon[0]["reason"]},
        {"row_id": "r3", "statement": canon[2]["statement"], "reason": canon[2]["reason"]},
        {"row_id": "r4", "statement": canon[3]["statement"], "reason": canon[3]["reason"]},
    ]
    out_dup = _grade_bundle(bundle, json.dumps(dup_rows, ensure_ascii=False))
    assert out_dup.is_correct is False and out_dup.reason == "STATEMENT_MISMATCH"


@pytest.mark.parametrize(
    "topology",
    ("bowtie_hourglass", "parallelogram_diagonal"),
)
def test_kp3_formal_proof_all_topologies_permutations_and_zero_spoilers(topology: str) -> None:
    """KP 3 parallel-line/bowtie/quad proofs pass all 6 permutations, reject bad vertex order, and emit zero angle spoilers."""
    bundle = _find_bundle("congruence_formal_proof_sr", sub_variant=topology, kps=(3,))
    assert bundle.statement_reason_spec is not None
    assert bundle.statement_reason_spec.mode == "two_part_proof"
    assert bundle.statement_reason_spec.proof_header_latex is not None
    assert bundle.statement_reason_spec.proof_header_latex.startswith(r"In $\triangle ")
    assert bundle.statement_reason_spec.unordered_proof_groups == [["r1", "r2", "r3"]]
    assert 6 <= len(bundle.statement_reason_spec.reason_bank) <= 8
    assert not has_competing_isosceles_reasons(bundle.statement_reason_spec.reason_bank)
    assert all(is_valid_caps_reason(r) for r in bundle.statement_reason_spec.reason_bank)

    # Zero dot/arc spoilers on bowtie_hourglass and parallelogram_diagonal
    assert bundle.diagram_spec is not None
    for ang in bundle.diagram_spec.get("angles", []):
        assert ang.get("marker", "none") == "none"
        assert int(ang.get("arcCount", 0)) == 0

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
            assert out.is_correct is True, f"{topology} perm failed on {state}: {out}"

    # Duplicate statement rejected
    dup_rows = [
        {"row_id": "r1", "statement": canon[0]["statement"], "reason": canon[0]["reason"]},
        {"row_id": "r2", "statement": canon[0]["statement"], "reason": canon[0]["reason"]},
        {"row_id": "r3", "statement": canon[2]["statement"], "reason": canon[2]["reason"]},
        {"row_id": "r4", "statement": canon[3]["statement"], "reason": canon[3]["reason"]},
    ]
    out_dup = _grade_bundle(bundle, json.dumps(dup_rows, ensure_ascii=False))
    assert out_dup.is_correct is False and out_dup.reason == "STATEMENT_MISMATCH"

    # Wrong vertex order on r4 conclusion rejected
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


def test_kp3_parallelogram_uses_opp_sides_of_parallelogram_reason() -> None:
    """KP 3 parallelogram_diagonal reaches opp. sides of ∥gram proof mode with zero angle spoilers."""
    node = SimpleNamespace(id=NODE_ID)
    saw_opp_sides = False
    for seed in range(1, 30):
        b = generate_problem_for_node(node, cognitive_level=3, seed=seed, is_placement_mc=False)
        if b.seed_parameters.get("topology") == "parallelogram_diagonal":
            canon = parse_statement_reason_rows(b.canonical_expr_strings) or []
            if any(row.get("reason") == "opp. sides of ∥gram" for row in canon):
                saw_opp_sides = True
                assert _grade_bundle(b, json.dumps(canon, ensure_ascii=False)).is_correct is True
                break
    assert saw_opp_sides, "Expected parallelogram_diagonal to emit opp. sides of ∥gram proof mode in KP 3"


def test_kp4_unknowns_direct_prove_deduce_algebra_and_angle_sum() -> None:
    """Verify KP 4 direct 1-step equality, 2-part prove+deduce, algebraic retry, and multi-path angle sum."""
    # KP 4 Direct side (cm): true 1-step retry spec, passes without °
    side_b = _find_bundle("congruence_direct_side_sr", kps=(4,))
    assert side_b.retry_working_spec is not None
    assert side_b.retry_working_spec.get("min_rows") == 1
    assert len(side_b.retry_working_spec["steps"]) == 1
    side_val = int(side_b.seed_parameters["x_val"])
    side_var = side_b.seed_parameters["unknown_var"]
    assert _grade_bundle(side_b, json.dumps([{"row_id": "r1", "statement": str(side_val), "reason": "≡ △s"}])).is_correct is True
    assert _grade_bundle(
        side_b,
        json.dumps([{"row_id": "s1", "statement": str(side_val), "reason": "≡ △s"}]),
        fsm_state="S1_SOCRATIC_RETRY",
    ).reason == "WORKING_STEPS_REQUIRED"
    assert _grade_bundle(
        side_b,
        json.dumps([{"row_id": "s1", "statement": f"{side_var} = {side_val}", "reason": "≡ △s"}]),
        fsm_state="S1_SOCRATIC_RETRY",
    ).is_correct is True

    # KP 4 Direct angle (°): strict degree enforcement + worked example ends in '= \square^\circ$'
    ang_b = _find_bundle("congruence_direct_angle_sr", kps=(4,))
    assert ang_b.worked_example is not None
    assert ang_b.worked_example.faded_step_prompt_latex.endswith(r"= \square^\circ$")
    assert ang_b.retry_working_spec is not None and ang_b.retry_working_spec.get("min_rows") == 1
    ang_val = int(ang_b.seed_parameters["x_val"])
    out_missing = _grade_bundle(
        ang_b, json.dumps([{"row_id": "r1", "statement": str(ang_val), "reason": "≡ △s"}])
    )
    assert out_missing.is_correct is False and out_missing.reason == "MISSING_DEGREE_SYMBOL"
    out_ok = _grade_bundle(
        ang_b, json.dumps([{"row_id": "r1", "statement": f"{ang_val}°", "reason": "≡ △s"}])
    )
    assert out_ok.is_correct is True

    # KP 4A (both side and angle deductions)
    for topo in ("shared_side_reflection", "bowtie_hourglass", "altitude_rhs"):
        b = _find_bundle("congruence_prove_and_deduce_sr", sub_variant=topo, kps=(4,))
        assert b.statement_reason_spec is not None
        assert b.statement_reason_spec.mode == "two_part_proof"
        assert b.statement_reason_spec.proof_header_latex is not None
        assert b.statement_reason_spec.proof_header_latex.startswith(r"In $\triangle ")
        canon = parse_statement_reason_rows(b.canonical_expr_strings)
        assert canon is not None and len(canon) == 5
        assert b.statement_reason_spec.rows[4].part == 2
        assert b.statement_reason_spec.rows[4].statement_input_type == "math_input"
        assert _grade_bundle(b, json.dumps(canon, ensure_ascii=False)).is_correct is True
        if b.seed_parameters["deduce_kind"] == "angle":
            degreeless = [*canon[:4], {**canon[4], "statement": canon[4]["statement"].rstrip("°")}]
            out_deg = _grade_bundle(b, json.dumps(degreeless, ensure_ascii=False))
            assert out_deg.is_correct is False and out_deg.reason == "MISSING_DEGREE_SYMBOL"

    # KP 4B Algebraic (side_eq and angle_eq)
    for sv in ("side_eq", "angle_eq"):
        b = _find_bundle("congruence_algebraic_deduction_sr", sub_variant=sv, kps=(4,))
        canon = parse_statement_reason_rows(b.canonical_expr_strings)
        assert canon is not None and len(canon) == 1
        assert _grade_bundle(b, json.dumps(canon, ensure_ascii=False)).is_correct is True
        # Retry requires >= 2 working rows
        out_bare = _grade_bundle(b, json.dumps(canon, ensure_ascii=False), fsm_state="S1_SOCRATIC_RETRY")
        assert out_bare.is_correct is False and out_bare.reason == "WORKING_STEPS_REQUIRED"
        retry_steps = b.retry_working_spec["steps"]  # type: ignore[index]
        retry_payload = [
            {"row_id": s["row_id"], "statement": s["equation"], "reason": s.get("reason", "")}
            for s in retry_steps
        ]
        assert _grade_bundle(b, json.dumps(retry_payload, ensure_ascii=False), fsm_state="S1_SOCRATIC_RETRY").is_correct is True

    # KP 4C Angle-sum multi-path
    b4c = _find_bundle("congruence_angle_sum_deduction_sr", kps=(4,))
    p = b4c.seed_parameters
    var = p["unknown_var"]
    alpha, beta, x_val = int(p["alpha"]), int(p["beta"]), int(p["x_val"])
    path1 = [
        {"row_id": "s1", "statement": f"{var} + {alpha}° + {beta}° = 180°", "reason": "sum of ∠s in △"},
        {"row_id": "s2", "statement": f"{var} = {x_val}°", "reason": ""},
    ]
    path2 = [
        {"row_id": "s1", "statement": f"∠{p['d_l']} = {alpha}°", "reason": "≡ △s"},
        {"row_id": "s2", "statement": f"{var} + {alpha}° + {beta}° = 180°", "reason": ""},
        {"row_id": "s3", "statement": f"{var} = {x_val}°", "reason": ""},
    ]
    assert _grade_bundle(b4c, json.dumps(path1, ensure_ascii=False), fsm_state="S1_SOCRATIC_RETRY").is_correct is True
    assert _grade_bundle(b4c, json.dumps(path2, ensure_ascii=False), fsm_state="S1_SOCRATIC_RETRY").is_correct is True


# ---------------------------------------------------------------------------
# 4. Trap Diagnostics Coverage (strict=True, Zero Canonical Collisions)
# ---------------------------------------------------------------------------


def test_gr9_ssg_003_all_trap_diagnostics_fire_cleanly() -> None:
    """Every declared trap_id in gr9_ssg_003/spec.json triggers exact feedback and never grades CORRECT."""
    # Trap 1: wrong correspondence
    b_side = _find_bundle("congruence_direct_side_sr", kps=(4,))
    trap1_in = json.dumps([{"row_id": "r1", "statement": str(b_side.seed_parameters["distractor_val"]), "reason": "≡ △s"}])
    assert _grade_bundle(b_side, trap1_in).is_correct is False
    fb1 = evaluate_trap_diagnostics(
        b_side.trap_diagnostics_spec,
        task_id=b_side.task_id,
        raw_input=str(b_side.seed_parameters["distractor_val"]),
        seed_parameters=b_side.seed_parameters,
        strict=True,
    )
    assert fb1 == _expected_trap_feedback("congruence_direct_wrong_correspondence")

    # Trap 2: algebraic sign error
    b_alg = _find_bundle("congruence_algebraic_deduction_sr", sub_variant="side_eq", kps=(4,))
    p = b_alg.seed_parameters
    wrong_alg = (int(p["target_rhs"]) + int(p["c"])) / int(p["m"])
    wrong_str = str(int(wrong_alg)) if wrong_alg.is_integer() else f"{wrong_alg:.6g}"
    assert _grade_bundle(b_alg, json.dumps([{"row_id": "r1", "statement": wrong_str, "reason": "≡ △s"}])).is_correct is False
    fb2 = evaluate_trap_diagnostics(
        b_alg.trap_diagnostics_spec,
        task_id=b_alg.task_id,
        raw_input=wrong_str,
        seed_parameters=p,
        strict=True,
    )
    assert fb2 == _expected_trap_feedback("congruence_algebraic_sign_error")

    # Trap 3: angle sum forgot subtract from 180
    b_sum = _find_bundle("congruence_angle_sum_deduction_sr", kps=(4,))
    sum_val = int(b_sum.seed_parameters["alpha"]) + int(b_sum.seed_parameters["beta"])
    assert _grade_bundle(b_sum, json.dumps([{"row_id": "r1", "statement": f"{sum_val}°", "reason": "sum of ∠s in △"}])).is_correct is False
    fb3 = evaluate_trap_diagnostics(
        b_sum.trap_diagnostics_spec,
        task_id=b_sum.task_id,
        raw_input=str(sum_val),
        seed_parameters=b_sum.seed_parameters,
        strict=True,
    )
    assert fb3 == _expected_trap_feedback("congruence_angle_sum_forgot_subtract")


# ---------------------------------------------------------------------------
# 5. Async API Round-Trip (/v1/practice/next + /v1/practice/submit)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_gr9_ssg_003_async_practice_roundtrip_and_client_stripping() -> None:
    """Full async /v1/practice/next -> /v1/practice/submit round-trip for KP 3 two_part_proof."""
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
                    display_name="Wave 5B Congruence Tester",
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
                next_resp = await client.get(
                    "/v1/practice/next",
                    params={
                        "learner_id": str(learner_id),
                        "node_id": NODE_ID,
                        "cognitive_level": 3,
                        "seed": 7,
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
                # Client-visible proof header preserved; server-only fields strictly stripped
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
                        "response_time_ms": 18500,
                        "event_id": str(uuid.uuid4()),
                        "client_timestamp": datetime.now(UTC).isoformat(),
                    },
                )
                assert sub_resp.status_code == 200, sub_resp.text
                sub_data = sub_resp.json()
                assert sub_data["evaluation_status"] == EvaluationStatusEnum.CORRECT.value
                assert reasons_equivalent(canon_rows[3]["reason"], canon_rows[3]["reason"])
    finally:
        await engine.dispose()
