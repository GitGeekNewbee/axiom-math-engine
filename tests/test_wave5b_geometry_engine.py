"""Unit and 200-seed verification tests for Phase 5 Wave 5B Stage 0.5 Geometry Engine Prep."""

from __future__ import annotations

import itertools
import json
import uuid
from types import SimpleNamespace

from app.api.practice import (
    PracticeNextResponse,
    _build_practice_next_response,
    _create_active_session_from_bundle,
)
from app.db.models import FSMStateEnum, MacroStrandEnum
from app.generators.base import (
    GeneratedProblemBundle,
    StatementReasonRowPrompt,
    StatementReasonSpec,
)
from app.generators.grading import (
    GradingMode,
    _geometry_statements_equivalent,
    build_client_safe_retry_working_prompt,
    grade_geometry_statement_reason,
)
from generators.grade9._caps_reasons import (
    ALL_CANONICAL_CAPS_REASONS,
    CONGRUENCY_SIMILARITY_REASONS,
    is_valid_caps_reason,
    normalise_caps_reason,
    reasons_equivalent,
)
from generators.grade9._geometry import (
    build_diagram_spec,
    make_angle,
    make_point,
    make_segment,
    solve_triangle_aas,
    transform_diagram_spec,
    validate_diagram_spec,
    verify_vertex_correspondence,
)
from generators.grade9._geometry_preview import (
    _build_similar_triangles_with_meta,
    build_congruent_triangles_demo,
    build_similar_triangles_demo,
)
from scripts.verify_node import (
    check_geometry_mandatory_reason_contract,
    check_geometry_retry_and_multipath_contract,
)


def _make_sample_diagram() -> dict:
    p1, p2, p3 = solve_triangle_aas((80.0, 200.0), 0.0, 170.0, 50.0, 65.0)
    raw = build_diagram_spec(
        alt_text="Sample triangle ABC for Wave 5B proof testing.",
        points={
            "A": make_point(*p1, "A"),
            "B": make_point(*p2, "B"),
            "C": make_point(*p3, "C"),
        },
        segments=[
            make_segment("A", "B", seg_id="seg_ab"),
            make_segment("B", "C", seg_id="seg_bc"),
            make_segment("C", "A", seg_id="seg_ca"),
        ],
        angles=[
            make_angle("A", "B", "C", label="50°", angle_id="ang_a"),
        ],
    )
    spec = transform_diagram_spec(raw, rotation_deg=0.0)
    assert validate_diagram_spec(spec) == []
    return spec


def _make_valid_two_part_proof_bundle(
    *,
    unordered_groups: list[list[str]] | None = None,
    rows_override: list[StatementReasonRowPrompt] | None = None,
    reason_bank_override: list[str] | None = None,
    canonical_override: list[str] | None = None,
) -> GeneratedProblemBundle:
    rows = rows_override if rows_override is not None else [
        StatementReasonRowPrompt(row_id="r1", part=1, statement_input_type="math_input"),
        StatementReasonRowPrompt(row_id="r2", part=1, statement_input_type="math_input"),
        StatementReasonRowPrompt(
            row_id="r3",
            part=1,
            statement_input_type="math_input",
            accepted_reasons=["3rd ∠ of △", "sum of ∠s in △"],
        ),
        StatementReasonRowPrompt(row_id="r4", part=1, statement_input_type="math_input"),
        StatementReasonRowPrompt(
            row_id="r5",
            part=2,
            statement_input_type="math_input",
            unit_suffix="cm",
        ),
    ]
    reason_bank = (
        reason_bank_override
        if reason_bank_override is not None
        else [
            "Given",
            "Common ∠",
            "3rd ∠ of △",
            "sum of ∠s in △",
            "∠∠∠",
            "||| △s",
            "sides in prop.",
        ]
    )
    sr_spec = StatementReasonSpec(
        mode="two_part_proof",
        reason_bank=reason_bank,
        rows=rows,
        proof_header_latex=r"In $\triangle ABC$ and $\triangle DBF$:",
        unordered_proof_groups=unordered_groups if unordered_groups is not None else [["r1", "r2", "r3"]],
    )
    canonical = canonical_override if canonical_override is not None else [
        json.dumps(
            [
                {"row_id": "r1", "statement": "∠A = ∠D", "reason": "Given"},
                {"row_id": "r2", "statement": "∠B = ∠B", "reason": "Common ∠"},
                {"row_id": "r3", "statement": "∠C = ∠F", "reason": "3rd ∠ of △"},
                {"row_id": "r4", "statement": "△ABC ||| △DBF", "reason": "∠∠∠"},
                {"row_id": "r5", "statement": "DF = 12 cm", "reason": "||| △s"},
            ],
            ensure_ascii=False,
        )
    ]
    return GeneratedProblemBundle(
        node_id="gr9_ssg_004",
        cognitive_level=2,
        prompt_sa_latex=r"Prove that $\triangle ABC \mid\mid\mid \triangle DBF$ and hence find $DF$.",
        diagram_spec=_make_sample_diagram(),
        statement_reason_spec=sr_spec,
        ui_input_type="statement_reason_picker",
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON.value,
        task_id="sim_two_part_proof_demo",
        canonical_expr_strings=canonical,
        retry_working_spec=None,
    )


# ---------------------------------------------------------------------------
# 1. Canonical Reason Bank Extensions (_caps_reasons.py)
# ---------------------------------------------------------------------------


def test_wave5b_caps_reason_bank_extensions_and_equivalences() -> None:
    """New Wave 5B reasons & synonyms normalise cleanly without Wave 5A regressions."""
    assert "Common ∠" in CONGRUENCY_SIMILARITY_REASONS
    assert "3rd ∠ of △" in CONGRUENCY_SIMILARITY_REASONS
    assert "∠∠∠" in CONGRUENCY_SIMILARITY_REASONS
    assert "sides in prop." in CONGRUENCY_SIMILARITY_REASONS
    assert "Common ∠" in ALL_CANONICAL_CAPS_REASONS
    assert "3rd ∠ of △" in ALL_CANONICAL_CAPS_REASONS

    for reason in ("Common ∠", "3rd ∠ of △", "∠∠∠", "sides in prop.", "||| △s", "≡ △s"):
        assert normalise_caps_reason(reason) == reason
        assert is_valid_caps_reason(reason) is True

    # ASA <-> AAS
    assert reasons_equivalent("ASA", "AAS") is True
    assert reasons_equivalent("AAS", "ASA") is True
    assert is_valid_caps_reason("ASA") is True

    # 90°HS / 90 deg HS / 90HS <-> RHS
    for rhs_syn in ("90°HS", "90 deg HS", "90HS", r"90^\circ HS", r"90^\circ\text{HS}"):
        assert reasons_equivalent(rhs_syn, "RHS") is True, f"Failed RHS synonym {rhs_syn!r}"
        assert is_valid_caps_reason(rhs_syn) is True

    # ∠, ∠, ∠ / AAA / equiangular △s / equiangular triangles <-> ∠∠∠
    for aaa_syn in (
        "∠, ∠, ∠",
        r"\angle, \angle, \angle",
        "AAA",
        "equiangular △s",
        "equiangular triangles",
        r"equiangular \triangle s",
    ):
        assert reasons_equivalent(aaa_syn, "∠∠∠") is True, f"Failed AAA synonym {aaa_syn!r}"
        assert is_valid_caps_reason(aaa_syn) is True

    # sides in prop / prop. sides / proportional sides <-> sides in prop.
    for prop_syn in ("sides in prop", "prop. sides", "proportional sides"):
        assert reasons_equivalent(prop_syn, "sides in prop.") is True
        assert is_valid_caps_reason(prop_syn) is True

    # common angle <-> Common ∠
    assert reasons_equivalent("common angle", "Common ∠") is True
    assert reasons_equivalent(r"Common \angle", "Common ∠") is True

    # third ∠ of △ / 3rd angle of △ <-> 3rd ∠ of △ (kept distinct from sum of ∠s in △ globally)
    assert reasons_equivalent("third ∠ of △", "3rd ∠ of △") is True
    assert reasons_equivalent("3rd angle of △", "3rd ∠ of △") is True
    assert reasons_equivalent("3rd ∠ of △", "sum of ∠s in △") is False

    # \mid\mid\mid and ||| normalisation
    assert normalise_caps_reason(r"\mid\mid\mid \triangle s") == "||| △s"
    assert normalise_caps_reason(r"\mid\mid\mid \triangle\text{s}") == "||| △s"
    assert normalise_caps_reason("∣∣∣ △s") == "||| △s"
    assert reasons_equivalent(r"\mid\mid\mid \triangle s", "||| △s") is True

    # Zero regressions on Wave 5A ∥gram and isosceles equivalences
    assert normalise_caps_reason("opp. ∠s of ∥m") == "opp. ∠s of ∥gram"
    assert normalise_caps_reason("alt. ∠s; l // m") == "alt. ∠s; l // m"
    assert reasons_equivalent("opp. ∠s of ∥m", "opp. ∠s of ∥gram") is True
    assert reasons_equivalent("∠s opp. equal sides", "base ∠s of isos. △") is True
    assert reasons_equivalent("base ∠s of isos. △", "∠s opp. equal sides") is True


# ---------------------------------------------------------------------------
# 2. Geometric Symmetry & Strict Vertex-Order Correspondence
# ---------------------------------------------------------------------------


def test_geometry_statement_symmetry_segments_angles_and_ratios() -> None:
    """Verify segment, angle, subscripted angle, and proportional side ratio equivalences."""
    # Segment equalities
    assert _geometry_statements_equivalent("AB = DE", "BA = ED") is True
    assert _geometry_statements_equivalent("ED = AB", "AB = DE") is True
    assert _geometry_statements_equivalent("DE = AB", "AB = DE") is True
    assert _geometry_statements_equivalent("BA = AB", "AB = AB") is True
    assert _geometry_statements_equivalent("AB = DF", "AB = DE") is False

    # 3-letter & 1-letter angles
    assert _geometry_statements_equivalent("∠ABC = ∠DEF", "∠CBA = ∠FED") is True
    assert _geometry_statements_equivalent(r"\angle CBA = \angle FED", "∠ABC = ∠DEF") is True
    assert _geometry_statements_equivalent(r"A\hat{B}C = D\hat{E}F", "∠CBA = ∠FED") is True
    assert _geometry_statements_equivalent(r"\hat{B} = \hat{E}", "∠E = ∠B") is True
    assert _geometry_statements_equivalent("∠BAC = ∠DEF", "∠ABC = ∠DEF") is False

    # Subscripted angles
    assert _geometry_statements_equivalent("∠C_1 = ∠C_2", "∠C_2 = ∠C_1") is True
    assert _geometry_statements_equivalent(r"\hat{C}_1 = \hat{C}_2", "∠C_1 = ∠C_2") is True
    assert _geometry_statements_equivalent("C_1 = C_2", "∠C_2 = ∠C_1") is True
    assert _geometry_statements_equivalent("∠C_1 = ∠C_3", "∠C_1 = ∠C_2") is False

    # Proportional side ratios
    assert _geometry_statements_equivalent("BC/EF = AB/DE", "AB/DE = BC/EF") is True
    assert _geometry_statements_equivalent("BA/ED = CB/FE", "AB/DE = BC/EF") is True
    assert _geometry_statements_equivalent("DE/AB = EF/BC", "AB/DE = BC/EF") is True
    assert _geometry_statements_equivalent("EF/BC = DE/AB", "AB/DE = BC/EF") is True
    assert _geometry_statements_equivalent(r"\dfrac{BA}{ED} = \dfrac{CB}{FE}", "AB/DE = BC/EF") is True
    # Reject mismatched inversions!
    assert _geometry_statements_equivalent("AB/DE = EF/BC", "AB/DE = BC/EF") is False
    assert _geometry_statements_equivalent("AB/DE = AB/DE", "AB/DE = BC/EF") is False

    # Ratio equal to numeric scale factor
    assert _geometry_statements_equivalent("BA/ED = 6/3", "AB/DE = 2") is True
    assert _geometry_statements_equivalent("2 = BA/ED", "AB/DE = 2") is True
    assert _geometry_statements_equivalent("DE/AB = 2", "AB/DE = 2") is False


def test_strict_vertex_order_correspondence_and_helper() -> None:
    """Valid corresponding vertex permutations & swaps PASS; broken vertex correspondence FAILS."""
    # Congruence
    for valid_cong in (
        "△ABC ≡ △DEF",
        "△BAC ≡ △EDF",
        "△CAB ≡ △FDE",
        "△DEF ≡ △ABC",
        "△EDF ≡ △BAC",
        r"\triangle ABC \equiv \triangle DEF",
    ):
        assert _geometry_statements_equivalent(valid_cong, "△ABC ≡ △DEF") is True

    for invalid_cong in (
        "△ABC ≡ △DFE",
        "△ABC ≡ △EDF",
        "△ABC ≡ △FDE",
        "△ABC ||| △DEF",
    ):
        assert _geometry_statements_equivalent(invalid_cong, "△ABC ≡ △DEF") is False

    # Similarity
    for valid_sim in (
        "△ABC ||| △EDC",
        "△CBA ||| △CDE",
        "△BAC ||| △DEC",
        "△EDC ||| △ABC",
        r"\triangle CBA \mid\mid\mid \triangle CDE",
    ):
        assert _geometry_statements_equivalent(valid_sim, "△ABC ||| △EDC") is True

    for invalid_sim in (
        "△ABC ||| △DCE",
        "△ABC ||| △DEC",
        "△ABC ||| △CED",
        "△ABC ≡ △EDC",
    ):
        assert _geometry_statements_equivalent(invalid_sim, "△ABC ||| △EDC") is False

    # Programmatic helper verify_vertex_correspondence
    vmap = {"A": "D", "B": "E", "C": "F"}
    assert verify_vertex_correspondence("ABC", "DEF", vmap) is True
    assert verify_vertex_correspondence("△BAC", "△EDF", vmap) is True
    assert verify_vertex_correspondence("DEF", "ABC", vmap) is True
    assert verify_vertex_correspondence("ABC", "DFE", vmap) is False
    assert verify_vertex_correspondence("ABC", "EDF", vmap) is False
    assert verify_vertex_correspondence("ABC", "DEF", {"A": "D", "B": "D", "C": "F"}) is False

    shared_map = {"A": "E", "B": "D", "C": "C"}
    assert verify_vertex_correspondence("△ABC", "△EDC", shared_map) is True
    assert verify_vertex_correspondence("△CBA", "△CDE", shared_map) is True
    assert verify_vertex_correspondence("△ABC", "△DCE", shared_map) is False


# ---------------------------------------------------------------------------
# 3. Order-Independent Proof-Block Matching, Client Stripping & Retry Mode
# ---------------------------------------------------------------------------


def test_unordered_proof_block_matching_all_permutations_and_rejections() -> None:
    """All 6 permutations of r1..r3 pass; duplicates, wrong reasons, and out-of-order r4/r5 fail."""
    sr_spec = StatementReasonSpec(
        mode="two_part_proof",
        reason_bank=["Given", "Common side", "SAS", "≡ △s", "SSS"],
        rows=[
            StatementReasonRowPrompt(row_id="r1", part=1),
            StatementReasonRowPrompt(row_id="r2", part=1),
            StatementReasonRowPrompt(row_id="r3", part=1),
            StatementReasonRowPrompt(row_id="r4", part=1),
            StatementReasonRowPrompt(row_id="r5", part=2, unit_suffix="°"),
        ],
        unordered_proof_groups=[["r1", "r2", "r3"]],
    )
    target = [
        json.dumps(
            [
                {"row_id": "r1", "statement": "AB = DE", "reason": "Given"},
                {"row_id": "r2", "statement": "∠ABC = ∠DEF", "reason": "Given"},
                {"row_id": "r3", "statement": "BC = EF", "reason": "Given"},
                {"row_id": "r4", "statement": "△ABC ≡ △DEF", "reason": "SAS"},
                {"row_id": "r5", "statement": "∠A = 54°", "reason": "≡ △s"},
            ],
            ensure_ascii=False,
        )
    ]

    proof_facts = [
        ("BA = ED", "Given"),
        ("∠FED = ∠CBA", "Given"),
        ("EF = BC", "Given"),
    ]
    # All 6 permutations of (r1, r2, r3) PASS
    for perm in itertools.permutations(proof_facts):
        submitted = [
            {"row_id": "r1", "statement": perm[0][0], "reason": perm[0][1]},
            {"row_id": "r2", "statement": perm[1][0], "reason": perm[1][1]},
            {"row_id": "r3", "statement": perm[2][0], "reason": perm[2][1]},
            {"row_id": "r4", "statement": "△BAC ≡ △EDF", "reason": "SAS"},
            {"row_id": "r5", "statement": "∠A = 54°", "reason": "≡ △s"},
        ]
        out = grade_geometry_statement_reason(
            json.dumps(submitted, ensure_ascii=False),
            target,
            statement_reason_spec=sr_spec,
        )
        assert out.is_correct is True, f"Permutation {perm} failed: {out}"

    # Duplicate submission (including symmetric duplicate BA = ED) REJECTED
    dup_submitted = [
        {"row_id": "r1", "statement": "AB = DE", "reason": "Given"},
        {"row_id": "r2", "statement": "BA = ED", "reason": "Given"},
        {"row_id": "r3", "statement": "BC = EF", "reason": "Given"},
        {"row_id": "r4", "statement": "△ABC ≡ △DEF", "reason": "SAS"},
        {"row_id": "r5", "statement": "∠A = 54°", "reason": "≡ △s"},
    ]
    dup_out = grade_geometry_statement_reason(
        json.dumps(dup_submitted, ensure_ascii=False),
        target,
        statement_reason_spec=sr_spec,
    )
    assert dup_out.is_correct is False
    assert dup_out.reason == "STATEMENT_MISMATCH"

    # Wrong reason on one permuted row REJECTED
    wrong_reason_sub = [
        {"row_id": "r1", "statement": "BC = EF", "reason": "Common side"},
        {"row_id": "r2", "statement": "AB = DE", "reason": "Given"},
        {"row_id": "r3", "statement": "∠ABC = ∠DEF", "reason": "Given"},
        {"row_id": "r4", "statement": "△ABC ≡ △DEF", "reason": "SAS"},
        {"row_id": "r5", "statement": "∠A = 54°", "reason": "≡ △s"},
    ]
    wr_out = grade_geometry_statement_reason(
        json.dumps(wrong_reason_sub, ensure_ascii=False),
        target,
        statement_reason_spec=sr_spec,
    )
    assert wr_out.is_correct is False
    assert wr_out.reason == "REASON_MISMATCH"

    # Rows outside unordered_proof_groups (r4, r5) remain strictly ordered
    swapped_tail = [
        {"row_id": "r1", "statement": "AB = DE", "reason": "Given"},
        {"row_id": "r2", "statement": "∠ABC = ∠DEF", "reason": "Given"},
        {"row_id": "r3", "statement": "BC = EF", "reason": "Given"},
        {"row_id": "r4", "statement": "∠A = 54°", "reason": "≡ △s"},
        {"row_id": "r5", "statement": "△ABC ≡ △DEF", "reason": "SAS"},
    ]
    tail_out = grade_geometry_statement_reason(
        json.dumps(swapped_tail, ensure_ascii=False),
        target,
        statement_reason_spec=sr_spec,
    )
    assert tail_out.is_correct is False


def test_two_part_proof_retry_behaviour_and_client_stripping() -> None:
    """two_part_proof grades directly on S0/S1/S2 Retry and strips server-only metadata from client responses."""
    bundle = _make_valid_two_part_proof_bundle()
    assert bundle.statement_reason_spec is not None

    # Server session retains unordered_proof_groups & per-row accepted_reasons
    session = _create_active_session_from_bundle(uuid.uuid4(), bundle)
    stored_sr = session.canonical_solution_server_only["statement_reason_spec"]
    assert stored_sr["unordered_proof_groups"] == [["r1", "r2", "r3"]]
    assert stored_sr["rows"][2]["accepted_reasons"] == ["3rd ∠ of △", "sum of ∠s in △"]

    # Client-facing PracticeNextResponse strips unordered_proof_groups & server-only fields
    fake_graph = SimpleNamespace(
        has_blueprint_node=lambda _nid: False,
        get_lesson_markdown=lambda _nid: None,
    )
    fake_node = SimpleNamespace(
        id="gr9_ssg_004", macro_strand=MacroStrandEnum.EUCLIDEAN_GEOMETRY_MEASUREMENT
    )
    resp = _build_practice_next_response(
        graph=fake_graph,
        target_node=fake_node,
        bundle=bundle,
        problem_instance_id=session.problem_instance_id,
        fsm_state=FSMStateEnum.S0_ACTIVE,
        strand_ceiling_status={},
        seed=1,
    )
    assert isinstance(resp, PracticeNextResponse)
    client_sr = resp.model_dump(mode="json")["statement_reason_spec"]
    assert client_sr["proof_header_latex"] == r"In $\triangle ABC$ and $\triangle DBF$:"
    assert client_sr["unordered_proof_groups"] is None
    assert client_sr["accepted_setups"] is None
    assert client_sr["accepted_reasons"] is None
    assert client_sr["retry_working_spec"] is None
    assert all(r["accepted_reasons"] is None and r["accepted_setups"] is None for r in client_sr["rows"])

    # Retry prompt helper returns None for two_part_proof
    assert build_client_safe_retry_working_prompt(None, stored_sr) is None
    assert build_client_safe_retry_working_prompt(
        {"steps": [{"equation": "x=1", "reason": "Given"}, {"equation": "x=1"}], "min_rows": 2},
        stored_sr,
    ) is None

    # Permuted submission using per-row accepted_reasons ("sum of ∠s in △") passes on S0, S1, and S2
    permuted_rows = [
        {"row_id": "r1", "statement": "∠C = ∠F", "reason": "sum of ∠s in △"},
        {"row_id": "r2", "statement": "∠A = ∠D", "reason": "Given"},
        {"row_id": "r3", "statement": "∠B = ∠B", "reason": "common angle"},
        {"row_id": "r4", "statement": "△CBA ||| △FBD", "reason": "AAA"},
        {"row_id": "r5", "statement": "FD = 12 cm", "reason": r"\mid\mid\mid \triangle s"},
    ]
    payload = json.dumps(permuted_rows, ensure_ascii=False)
    for state in ("S0_ACTIVE", "S1_SOCRATIC_RETRY", "S2_SOCRATIC_GUIDED"):
        out = grade_geometry_statement_reason(
            payload,
            bundle.canonical_expr_strings,
            statement_reason_spec=stored_sr,
            fsm_state=state,
        )
        assert out.is_correct is True, f"two_part_proof failed on {state}: {out}"


# ---------------------------------------------------------------------------
# 4. Guard 6 & Guard 7 two_part_proof Support (verify_node.py)
# ---------------------------------------------------------------------------


def test_verify_node_guards_6_and_7_two_part_proof_and_wave5a_preservation() -> None:
    """Valid two_part_proof passes Guards 6 & 7; malformed fails; Wave 5A single_step_reason unchanged."""
    valid_proof = _make_valid_two_part_proof_bundle()
    assert check_geometry_retry_and_multipath_contract(valid_proof) == []
    assert check_geometry_mandatory_reason_contract(valid_proof) == []

    # Malformed 1: fewer than 3 rows
    too_few_rows = _make_valid_two_part_proof_bundle(
        rows_override=[
            StatementReasonRowPrompt(row_id="r1", part=1),
            StatementReasonRowPrompt(row_id="r2", part=1),
        ],
        unordered_groups=[],
        canonical_override=[
            json.dumps(
                [
                    {"row_id": "r1", "statement": "∠A = ∠D", "reason": "Given"},
                    {"row_id": "r2", "statement": "△ABC ||| △DBF", "reason": "∠∠∠"},
                ]
            )
        ],
    )
    assert check_geometry_retry_and_multipath_contract(too_few_rows) != []
    assert check_geometry_mandatory_reason_contract(too_few_rows) != []

    # Malformed 2: empty reason_bank
    empty_bank = _make_valid_two_part_proof_bundle(reason_bank_override=[])
    assert check_geometry_retry_and_multipath_contract(empty_bank) != []
    assert check_geometry_mandatory_reason_contract(empty_bank) != []

    # Malformed 3: invalid CAPS reason
    bad_reason = _make_valid_two_part_proof_bundle(
        canonical_override=[
            json.dumps(
                [
                    {"row_id": "r1", "statement": "∠A = ∠D", "reason": "not a real caps reason"},
                    {"row_id": "r2", "statement": "∠B = ∠B", "reason": "Common ∠"},
                    {"row_id": "r3", "statement": "∠C = ∠F", "reason": "3rd ∠ of △"},
                    {"row_id": "r4", "statement": "△ABC ||| △DBF", "reason": "∠∠∠"},
                    {"row_id": "r5", "statement": "DF = 12 cm", "reason": "||| △s"},
                ]
            )
        ]
    )
    assert check_geometry_retry_and_multipath_contract(bad_reason) != []
    assert check_geometry_mandatory_reason_contract(bad_reason) != []

    # Malformed 4: invalid statement_input_type (bypass Pydantic literal check via model_construct)
    bad_row = StatementReasonRowPrompt.model_construct(
        row_id="r1",
        part=1,
        statement_prefix_latex="",
        statement_placeholder="",
        statement_input_type="free_text_invalid",
        statement_options=None,
        require_reason=True,
        unit_suffix=None,
        accepted_reasons=None,
        accepted_setups=None,
    )
    bad_input_type_bundle = _make_valid_two_part_proof_bundle(
        rows_override=[
            bad_row,
            StatementReasonRowPrompt(row_id="r2", part=1),
            StatementReasonRowPrompt(row_id="r3", part=1),
            StatementReasonRowPrompt(row_id="r4", part=1),
            StatementReasonRowPrompt(row_id="r5", part=2, unit_suffix="cm"),
        ]
    )
    assert check_geometry_retry_and_multipath_contract(bad_input_type_bundle) != []
    assert check_geometry_mandatory_reason_contract(bad_input_type_bundle) != []

    # Wave 5A single_step_reason without retry_working_spec MUST still fail Guards 6 & 7
    wave5a_no_retry = GeneratedProblemBundle(
        node_id="gr9_ssg_001",
        cognitive_level=1,
        prompt_sa_latex=r"In $\triangle ABC$, find $x$.",
        diagram_spec=_make_sample_diagram(),
        statement_reason_spec=StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=["sum of ∠s in △", "ext. ∠ of △"],
            rows=[StatementReasonRowPrompt(row_id="r1", unit_suffix="°")],
        ),
        ui_input_type="statement_reason_picker",
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON.value,
        task_id="tri_sum_single",
        canonical_expr_strings=[
            json.dumps([{"row_id": "r1", "statement": "65°", "reason": "sum of ∠s in △"}])
        ],
        retry_working_spec=None,
    )
    g6_findings = check_geometry_retry_and_multipath_contract(wave5a_no_retry)
    g7_findings = check_geometry_mandatory_reason_contract(wave5a_no_retry)
    assert any(f.guard == "geometry_retry_working_contract" for f in g6_findings)
    assert any(f.guard == "geometry_mandatory_retry_working_spec" for f in g7_findings)


# ---------------------------------------------------------------------------
# 5. 200-Seed AABB Validation Sweep of Wave 5B Triangle Preview Builders
# ---------------------------------------------------------------------------


def test_200_seed_wave5b_triangle_builders_zero_aabb_errors() -> None:
    """200-seed sweep of congruent and similar triangle demos (including shadow_right_pair) has 0 errors."""
    shadow_count = 0
    similar_topos: set[str] = set()

    for seed in range(1, 201):
        cong_spec = build_congruent_triangles_demo(seed)
        cong_errors = validate_diagram_spec(cong_spec)
        assert cong_errors == [], f"congruent_triangles seed={seed} failed: {cong_errors}"

        sim_spec, topo = _build_similar_triangles_with_meta(seed)
        sim_errors = validate_diagram_spec(sim_spec)
        assert sim_errors == [], f"similar_triangles seed={seed} ({topo}) failed: {sim_errors}"
        similar_topos.add(topo)
        if topo == "shadow_right_pair":
            shadow_count += 1
            assert "circles" not in sim_spec
            right_angles = [a for a in sim_spec["angles"] if a.get("kind") == "right"]
            assert len(right_angles) == 2

    # Sanity check direct public wrapper matches
    assert validate_diagram_spec(build_similar_triangles_demo(4)) == []
    assert shadow_count == 40
    assert similar_topos == {
        "detached_rotated",
        "nested_parallel",
        "nested_antiparallel",
        "shadow_right_pair",
        "bowtie_similar",
    }


def test_zero_floating_angle_labels_in_small_triangles_and_validator_guard() -> None:
    """Small triangles never leave angle labels floating near the centroid; validator catches floating labels."""
    from generators.grade9._geometry import make_polygon
    from generators.grade9._geometry_layout import compute_angle_label_position, vec_len, vec_sub

    # 1. Small scaled triangle with arcCount=0 degree label: resolver must keep it tight or use exterior leaderTo
    a_pt, b_pt, c_pt = solve_triangle_aas((160.0, 175.0), 0.0, 82.0, 46.0, 62.0)
    raw = build_diagram_spec(
        alt_text="Small scaled triangle with acute angle label.",
        points={
            "A": make_point(*a_pt, "A"),
            "B": make_point(*b_pt, "B"),
            "C": make_point(*c_pt, "C"),
        },
        segments=[
            make_segment("A", "B"),
            make_segment("B", "C"),
            make_segment("C", "A"),
        ],
        polygons=[make_polygon(["A", "B", "C"])],
        angles=[
            make_angle("A", "B", "C", arc_count=0, radius=20.0, label="46°", angle_id="ang_a"),
        ],
    )
    resolved = transform_diagram_spec(raw, rotation_deg=0.0)
    assert validate_diagram_spec(resolved) == []
    ang_a = resolved["angles"][0]
    pts = resolved["points"]
    v_a = (pts["A"]["x"], pts["A"]["y"])
    v_b = (pts["B"]["x"], pts["B"]["y"])
    v_c = (pts["C"]["x"], pts["C"]["y"])
    if not ang_a.get("leaderTo"):
        lbl_pt = compute_angle_label_position(pts, ang_a)
        d_own = vec_len(vec_sub(lbl_pt, v_a))
        min_edge = min(vec_len(vec_sub(v_b, v_a)), vec_len(vec_sub(v_c, v_a)))
        assert d_own <= 0.36 * min_edge + 0.5
        assert d_own < vec_len(vec_sub(lbl_pt, v_b))
        assert d_own < vec_len(vec_sub(lbl_pt, v_c))
    else:
        assert "labelAnchor" in ang_a and "leaderTo" in ang_a

    # 2. Negative test: floating angle label without leaderTo closer to another vertex MUST be flagged
    floating_spec = build_diagram_spec(
        alt_text="Floating angle label negative test.",
        points={
            "A": make_point(80.0, 190.0, "A", dx=-16.0, dy=12.0),
            "B": make_point(180.0, 190.0, "B", dx=16.0, dy=12.0),
            "C": make_point(130.0, 105.0, "C", dx=0.0, dy=-16.0),
        },
        segments=[
            make_segment("A", "B"),
            make_segment("B", "C"),
            make_segment("C", "A"),
        ],
        polygons=[make_polygon(["A", "B", "C"])],
        angles=[
            make_angle("A", "B", "C", arc_count=0, radius=20.0, label="60°", label_radius=62.0),
        ],
    )
    errs = validate_diagram_spec(floating_spec)
    assert any("Floating angle label violation" in e for e in errs), f"Expected floating violation, got: {errs}"
