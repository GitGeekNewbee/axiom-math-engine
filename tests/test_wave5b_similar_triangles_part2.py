"""Behavioural, geometry-contract, proof-grading, and async API tests for Wave 5B gr9_ssg_015."""

from __future__ import annotations

import itertools
import json
import re
import uuid
from collections.abc import AsyncGenerator
from datetime import UTC, datetime
from decimal import Decimal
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
from generators.grade9._geometry import format_sa_diagram_number, verify_vertex_correspondence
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

NODE_ID = "gr9_ssg_015"
_ROOT_DIR = Path(__file__).resolve().parent.parent
_PROOF_HEADER_EXPL = "Name the two triangles you are comparing before listing equal angles."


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


def test_gr9_ssg_015_compiled_graph_metadata_and_topological_order() -> None:
    """Compiled graph includes >= 53 nodes with locked gr9_ssg_015 metadata after all 3 prereqs."""
    graph = load_curriculum_graph()
    assert graph["node_count"] >= 53
    nodes = graph["nodes"]
    assert NODE_ID in nodes
    meta = nodes[NODE_ID]
    assert meta["title"] == (
        "Proving and Applying Similar Triangles (Nested, Bowtie, Flipped and Indirect Measurement)"
    )
    assert meta["grade"] == 9
    assert meta["term"] == 2
    assert meta["display_order"] == 10
    assert meta["is_diagnostic_anchor"] is True
    assert meta["prerequisite_ids"] == ["gr9_ssg_004", "gr9_ssg_009", "gr9_ssg_005"]

    ordered_ids = list(nodes.keys())
    pos_015 = ordered_ids.index(NODE_ID)
    for prereq in meta["prerequisite_ids"]:
        assert ordered_ids.index(prereq) < pos_015


def test_gr9_ssg_015_lesson_inline_diagrams_and_proof_headers_validate() -> None:
    """Every inline diagram in gr9_ssg_015/lesson.md validates, captions are deduped, and proofs open cleanly."""
    lesson_path = _ROOT_DIR / "blueprints" / NODE_ID / "lesson.md"
    content = lesson_path.read_text(encoding="utf-8")
    blocks = re.findall(r"```geometry-diagram\s*\n(.*?)\n```", content, flags=re.DOTALL)
    assert len(blocks) >= 16, f"Expected >= 16 Guard 1 lesson diagrams, found {len(blocks)}"
    assert "*Diagram not drawn to scale.*" not in content
    assert content.count(r"$\text{In } \triangle ") >= 4
    for idx, raw in enumerate(blocks, start=1):
        spec = json.loads(raw)
        assert validate_diagram_spec(spec) == [], f"Lesson diagram #{idx} failed validate_diagram_spec"
        assert validate_unequal_angle_markings(spec) == [], f"Lesson diagram #{idx} failed Option B check"


# ---------------------------------------------------------------------------
# 2. Compact Behavioural Sweep (All 12 Tasks, Proof Headers, Diagrams, Guards)
# ---------------------------------------------------------------------------


def test_gr9_ssg_015_compact_sweep_all_tasks_proof_headers_and_guards() -> None:
    """Sweep across KP 1–KP 4 confirms all 12 tasks pass diagrams, proof headers, Rule 10, and Guards 1–7."""
    node = SimpleNamespace(id=NODE_ID)
    seen_tasks: set[str] = set()
    kp1_variants: set[str] = set()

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
                assert bundle.task_id == "complex_similarity_setup_mcq"
                kp1_variants.add(str(bundle.seed_parameters.get("sub_variant")))
                assert bundle.mc_options is not None and len(bundle.mc_options) == 4
                assert bundle.correct_option_id is not None

    spec = load_node_spec(NODE_ID)
    expected_tasks = {
        task["task_id"]
        for tier in spec["difficulty_ladder"].values()
        for task in tier["tasks"]
    }
    assert seen_tasks == expected_tasks
    assert kp1_variants == {
        "nested_full_side_ratio",
        "bowtie_vertex_order",
        "flipped_vertex_order",
        "bowtie_transversal_ratio",
        "flipped_side_ratio",
    }


# ---------------------------------------------------------------------------
# 3. KP 1: Complex Topologies & Corresponding Ratio Setup MCQ
# ---------------------------------------------------------------------------


def test_kp1_complex_similarity_setup_mcq_vertex_order_and_full_side_trap() -> None:
    """KP 1 MCQ verifies nested full-side rule vs split-segment trap and bowtie/flipped vertex order."""
    # Nested full-side ratio tests AD/AB = DE/BC vs split-segment trap AD/DB = DE/BC
    b_nested = _find_bundle("complex_similarity_setup_mcq", sub_variant="nested_full_side_ratio", kps=(1,))
    p = b_nested.seed_parameters
    a_l, b_l, c_l, d_l, e_l = p["a_l"], p["b_l"], p["c_l"], p["d_l"], p["e_l"]
    assert b_nested.mc_options is not None and b_nested.correct_option_id is not None
    opt_labels = {o.option_id: o.label_sa_latex for o in b_nested.mc_options}
    expected_full = f"$\\dfrac{{{a_l}{d_l}}}{{{a_l}{b_l}}} = \\dfrac{{{d_l}{e_l}}}{{{b_l}{c_l}}}$"
    split_trap = f"$\\dfrac{{{a_l}{d_l}}}{{{d_l}{b_l}}} = \\dfrac{{{d_l}{e_l}}}{{{b_l}{c_l}}}$"
    assert opt_labels[b_nested.correct_option_id] == expected_full
    assert split_trap in opt_labels.values()
    assert _grade_bundle(b_nested, b_nested.correct_option_id).is_correct is True
    trap_opt_id = next(oid for oid, lbl in opt_labels.items() if lbl == split_trap)
    assert _grade_bundle(b_nested, trap_opt_id).is_correct is False

    # Bowtie and flipped vertex-order options pass verify_vertex_correspondence iff canonical
    for sv, vmap_fn in (
        ("bowtie_vertex_order", lambda sp: {sp["a_l"]: sp["e_l"], sp["b_l"]: sp["d_l"], sp["c_l"]: sp["c_l"]}),
        ("flipped_vertex_order", lambda sp: {sp["a_l"]: sp["a_l"], sp["b_l"]: sp["e_l"], sp["c_l"]: sp["d_l"]}),
    ):
        b_vo = _find_bundle("complex_similarity_setup_mcq", sub_variant=sv, kps=(1,))
        vmap = vmap_fn(b_vo.seed_parameters)
        assert b_vo.mc_options is not None and b_vo.correct_option_id is not None
        for opt in b_vo.mc_options:
            m = re.search(
                r"\\triangle\s+([A-Z]{3})\s*\\mid\\mid\\mid\s*\\triangle\s+([A-Z]{3})",
                opt.label_sa_latex,
            )
            assert m is not None
            ok = verify_vertex_correspondence(m.group(1), m.group(2), vmap)
            assert ok is (opt.option_id == b_vo.correct_option_id)


# ---------------------------------------------------------------------------
# 4. KP 2 & KP 3: Formal 3-Statement ∠∠∠ Proofs (Nested, Bowtie, Flipped)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("kp", "task_id", "sub_variant"),
    [
        (2, "nested_parallel_proof_sr", "nested_parallel_aaa"),
        (2, "bowtie_parallel_proof_sr", "bowtie_parallel_aaa"),
        (3, "flipped_common_angle_proof_sr", "given_dot"),
        (3, "flipped_right_angle_proof_sr", "right_angle"),
    ],
)
def test_kp2_and_kp3_formal_aaa_proofs_headers_permutations_and_alt_reasons(
    kp: int,
    task_id: str,
    sub_variant: str,
) -> None:
    """All 6 permutations of r1..r3 pass, proof_header_latex is set, 3rd ∠ / sum of ∠s accepted on r3."""
    bundle = _find_bundle(task_id, sub_variant=sub_variant, kps=(kp,))
    sr = bundle.statement_reason_spec
    assert sr is not None
    assert sr.mode == "two_part_proof"
    assert sr.proof_header_latex is not None
    assert sr.proof_header_latex.startswith(r"In $\triangle ") and sr.proof_header_latex.endswith("$:")
    assert sr.unordered_proof_groups == [["r1", "r2", "r3"]]
    assert 6 <= len(sr.reason_bank) <= 8
    assert not has_competing_isosceles_reasons(sr.reason_bank)
    assert all(is_valid_caps_reason(r) for r in sr.reason_bank)
    assert all(r.statement_input_type == "select_statement" for r in sr.rows)

    # Zero spoiler angle arcs on KP 2 nested parallel and bowtie parallel proofs
    if kp == 2:
        assert bundle.diagram_spec is not None
        assert bundle.diagram_spec.get("angles", []) == []

    canon = parse_statement_reason_rows(bundle.canonical_expr_strings)
    assert canon is not None and len(canon) == 4

    # KP 3 flipped proofs use canonical 'sum of ∠s in △' on r3
    if kp == 3:
        assert canon[2]["reason"] == "sum of ∠s in △"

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
            assert out.is_correct is True, f"{task_id} perm failed on {state}: {out}"

    # Alternative 3rd-angle reasons ('sum of ∠s in △' and '3rd ∠ of △') both pass on r3 (even permuted)
    for alt_reason in ("sum of ∠s in △", "3rd ∠ of △"):
        alt_rows = [
            {"row_id": "r1", "statement": canon[2]["statement"], "reason": alt_reason},
            {"row_id": "r2", "statement": canon[0]["statement"], "reason": canon[0]["reason"]},
            {"row_id": "r3", "statement": canon[1]["statement"], "reason": canon[1]["reason"]},
            {"row_id": "r4", "statement": canon[3]["statement"], "reason": canon[3]["reason"]},
        ]
        out_alt = _grade_bundle(bundle, json.dumps(alt_rows, ensure_ascii=False))
        assert out_alt.is_correct is True, f"{task_id} rejected valid r3 reason {alt_reason!r}: {out_alt}"

    # Duplicate row in r1..r3 rejected
    dup_rows = [
        {"row_id": "r1", "statement": canon[0]["statement"], "reason": canon[0]["reason"]},
        {"row_id": "r2", "statement": canon[0]["statement"], "reason": canon[0]["reason"]},
        {"row_id": "r3", "statement": canon[2]["statement"], "reason": canon[2]["reason"]},
        {"row_id": "r4", "statement": canon[3]["statement"], "reason": canon[3]["reason"]},
    ]
    out_dup = _grade_bundle(bundle, json.dumps(dup_rows, ensure_ascii=False))
    assert out_dup.is_correct is False and out_dup.reason == "STATEMENT_MISMATCH"

    # Wrong vertex order on r4 rejected
    r4_opts = sr.rows[3].statement_options or []
    wrong_r4 = next(
        opt for opt in r4_opts
        if not _grade_bundle(
            bundle,
            json.dumps([*canon[:3], {"row_id": "r4", "statement": opt, "reason": "∠∠∠"}]),
        ).is_correct
    )
    out_bad_r4 = _grade_bundle(
        bundle,
        json.dumps([*canon[:3], {"row_id": "r4", "statement": wrong_r4, "reason": "∠∠∠"}]),
    )
    assert out_bad_r4.is_correct is False and out_bad_r4.reason == "STATEMENT_MISMATCH"


# ---------------------------------------------------------------------------
# 5. KP 4: Finding Unknowns From Complex Similarity (||| △s)
# ---------------------------------------------------------------------------


def test_kp4_nested_base_and_multipath_subsegment_retry() -> None:
    """Verify KP 4 nested base calculations and both Retry paths for nested_find_subsegment_sr."""
    for sv in ("find_outer_base", "find_inner_base"):
        b = _find_bundle("nested_find_base_full_side_sr", sub_variant=sv, kps=(4,))
        canon = parse_statement_reason_rows(b.canonical_expr_strings)
        assert canon is not None and len(canon) == 1
        assert _grade_bundle(b, json.dumps(canon, ensure_ascii=False)).is_correct is True
        out_bare = _grade_bundle(b, json.dumps(canon, ensure_ascii=False), fsm_state="S1_SOCRATIC_RETRY")
        assert out_bare.is_correct is False and out_bare.reason == "WORKING_STEPS_REQUIRED"
        retry_payload = [
            {"row_id": s["row_id"], "statement": s["equation"], "reason": s.get("reason", "")}
            for s in b.retry_working_spec["steps"]  # type: ignore[index]
        ]
        assert _grade_bundle(b, json.dumps(retry_payload, ensure_ascii=False), fsm_state="S1_SOCRATIC_RETRY").is_correct is True

    # Multi-path Retry on nested_find_subsegment_sr:
    # Path 1: find full side AB first, then subtract AD
    # Path 2: solve AD/(AD + w) = DE/BC directly
    b_sub = _find_bundle("nested_find_subsegment_sr", sub_variant="exact_int", kps=(4,))
    p = b_sub.seed_parameters
    a_l, b_l = p["a_l"], p["b_l"]
    ad_v, de_v, bc_v = int(p["ad_val"]), int(p["de_val"]), int(p["bc_val"])
    ab_str = str(p["ab_val_str"]).replace(".", ",")
    db_str = str(p["x_val_str"]).replace(".", ",")
    var = p["unknown_var"]

    path1 = [
        {"row_id": "s1", "statement": f"{a_l}{b_l}/{ad_v} = {bc_v}/{de_v}", "reason": "||| △s"},
        {"row_id": "s2", "statement": f"{a_l}{b_l} = {ab_str}", "reason": ""},
        {"row_id": "s3", "statement": f"{var} = {db_str}", "reason": ""},
    ]
    path2 = [
        {"row_id": "s1", "statement": f"{ad_v}/({ad_v} + {var}) = {de_v}/{bc_v}", "reason": "||| △s"},
        {"row_id": "s2", "statement": f"{de_v}*({ad_v} + {var}) = {ad_v * bc_v}", "reason": ""},
        {"row_id": "s3", "statement": f"{var} = {db_str}", "reason": ""},
    ]
    assert _grade_bundle(b_sub, json.dumps(path1, ensure_ascii=False), fsm_state="S1_SOCRATIC_RETRY").is_correct is True
    assert _grade_bundle(b_sub, json.dumps(path2, ensure_ascii=False), fsm_state="S1_SOCRATIC_RETRY").is_correct is True


@pytest.mark.parametrize(
    ("task_id", "sub_variant"),
    [
        ("bowtie_unknown_side_sr", "find_transversal_seg"),
        ("bowtie_unknown_side_sr", "find_parallel_base"),
        ("flipped_unknown_side_sr", "flipped_dot_angle"),
        ("flipped_unknown_side_sr", "flipped_right_angle"),
        ("indirect_measurement_shadow_sr", "shadow_exact"),
        ("indirect_measurement_shadow_sr", "shadow_rounded_2dp"),
        ("indirect_measurement_river_bowtie_sr", "river_exact"),
        ("indirect_measurement_river_bowtie_sr", "river_decimal"),
    ],
)
def test_kp4_bowtie_flipped_and_indirect_attempt1_and_retry(task_id: str, sub_variant: str) -> None:
    """Verify Attempt 1 grading, bare-answer Retry rejection, and structured Retry pass across KP 4."""
    b = _find_bundle(task_id, sub_variant=sub_variant, kps=(4,))
    canon = parse_statement_reason_rows(b.canonical_expr_strings)
    assert canon is not None and len(canon) == 1
    assert _grade_bundle(b, json.dumps(canon, ensure_ascii=False)).is_correct is True
    out_bare = _grade_bundle(b, json.dumps(canon, ensure_ascii=False), fsm_state="S1_SOCRATIC_RETRY")
    assert out_bare.is_correct is False and out_bare.reason == "WORKING_STEPS_REQUIRED"
    retry_payload = [
        {"row_id": s["row_id"], "statement": s["equation"], "reason": s.get("reason", "")}
        for s in b.retry_working_spec["steps"]  # type: ignore[index]
    ]
    assert _grade_bundle(b, json.dumps(retry_payload, ensure_ascii=False), fsm_state="S1_SOCRATIC_RETRY").is_correct is True


@pytest.mark.parametrize("sub_variant", ("find_hypotenuse", "find_leg"))
def test_kp4_pythagoras_similarity_capstone_dual_reasons_and_multipath_retry(sub_variant: str) -> None:
    """Capstone accepts both Pythagoras and ||| △s on Attempt 1 and both multi-step Retry paths."""
    b = _find_bundle("similarity_pythagoras_capstone_sr", sub_variant=sub_variant, kps=(4,))
    p = b.seed_parameters
    x_plain = str(p["x_val_str"]).replace(".", ",")
    var = p["unknown_var"]
    a1, tri1_miss = int(p["a1"]), int(p["tri1_missing_side"])
    a2_plain = format_sa_diagram_number(Decimal(p["a2_str"]), max_decimals=1, strip_trailing_zeros=True)

    # Attempt 1 accepts BOTH '||| △s' and 'Pythagoras'
    for valid_r in ("||| △s", "Pythagoras"):
        out = _grade_bundle(b, json.dumps([{"row_id": "r1", "statement": x_plain, "reason": valid_r}]))
        assert out.is_correct is True, f"Capstone rejected valid Attempt 1 reason {valid_r!r}: {out}"

    # Retry Path 1 (canonical Pythagoras first -> similarity scale)
    retry_payload = [
        {"row_id": s["row_id"], "statement": s["equation"], "reason": s.get("reason", "")}
        for s in b.retry_working_spec["steps"]  # type: ignore[index]
    ]
    assert _grade_bundle(b, json.dumps(retry_payload, ensure_ascii=False), fsm_state="S1_SOCRATIC_RETRY").is_correct is True

    # Retry Path 2 (similarity ratio first with ||| △s -> final value)
    path2 = [
        {"row_id": "s1", "statement": f"{var}/{tri1_miss} = {a2_plain}/{a1}", "reason": "||| △s"},
        {"row_id": "s2", "statement": f"{var} = {x_plain}", "reason": ""},
    ]
    assert _grade_bundle(b, json.dumps(path2, ensure_ascii=False), fsm_state="S1_SOCRATIC_RETRY").is_correct is True


# ---------------------------------------------------------------------------
# 6. Trap Diagnostics Coverage (strict=True, Zero Canonical Collisions)
# ---------------------------------------------------------------------------


def test_gr9_ssg_015_all_trap_diagnostics_fire_cleanly() -> None:
    """Every declared trap_id in gr9_ssg_015/spec.json triggers exact feedback and never grades CORRECT."""
    cases = [
        ("nested_find_base_full_side_sr", 4, "split_trap_val", "nested_split_segment_ratio_trap"),
        ("nested_find_subsegment_sr", 4, "full_side_trap_val", "nested_forgot_subtract_top_segment"),
        ("bowtie_unknown_side_sr", 4, "crossed_trap_val", "bowtie_crossed_transversal_trap"),
        ("indirect_measurement_river_bowtie_sr", 4, "crossed_trap_val", "bowtie_crossed_transversal_trap"),
        ("flipped_unknown_side_sr", 4, "parallel_trap_val", "flipped_parallel_mismatch_trap"),
        ("indirect_measurement_shadow_sr", 4, "swap_trap_val", "indirect_height_shadow_swap_trap"),
        ("similarity_pythagoras_capstone_sr", 4, "tri1_missing_side", "capstone_forgot_similarity_scale_trap"),
    ]
    for task_id, kp, param_key, trap_id in cases:
        b = _find_bundle(task_id, kps=(kp,))
        raw_val = str(b.seed_parameters[param_key]).replace(".", ",")
        out = _grade_bundle(b, json.dumps([{"row_id": "r1", "statement": raw_val, "reason": "||| △s"}]))
        assert out.is_correct is False, f"{task_id} trap value {raw_val!r} falsely graded CORRECT"
        fb = evaluate_trap_diagnostics(
            b.trap_diagnostics_spec,
            task_id=b.task_id,
            raw_input=raw_val,
            seed_parameters=b.seed_parameters,
            strict=True,
        )
        assert fb == _expected_trap_feedback(trap_id)


# ---------------------------------------------------------------------------
# 7. Async API Round-Trip (/v1/practice/next + /v1/practice/submit)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_gr9_ssg_015_async_practice_roundtrip_and_client_stripping() -> None:
    """Full async /v1/practice/next -> /v1/practice/submit round-trip for KP 2 two_part_proof with proof_header_latex."""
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
                    display_name="Wave 5B Similarity Part 2 Tester",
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
                        "cognitive_level": 2,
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
                    {"row_id": "r1", "statement": canon_rows[2]["statement"], "reason": "sum of ∠s in △"},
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
                        "response_time_ms": 18400,
                        "event_id": str(uuid.uuid4()),
                        "client_timestamp": datetime.now(UTC).isoformat(),
                    },
                )
                assert sub_resp.status_code == 200, sub_resp.text
                sub_data = sub_resp.json()
                assert sub_data["evaluation_status"] == EvaluationStatusEnum.CORRECT.value
                assert reasons_equivalent(canon_rows[3]["reason"], "∠∠∠")
    finally:
        await engine.dispose()
