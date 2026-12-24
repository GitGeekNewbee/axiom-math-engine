"""Unit tests for the Wave 5A Geometry Blueprint + SA CAPS Statement & Reason Picker contract."""

from __future__ import annotations

import json
import uuid
from types import SimpleNamespace

import pytest
from app.api.practice import (
    PracticeNextResponse,
    _build_practice_next_response,
    _create_active_session_from_bundle,
)
from app.db.models import FSMStateEnum, MacroStrandEnum
from app.generators.base import (
    GeneratedProblemBundle,
    InteractiveWorkedExample,
    NotebookStep,
    StatementReasonRowPrompt,
    StatementReasonSpec,
    WorkedExampleStep,
)
from app.generators.grading import (
    GradingMode,
    build_client_safe_retry_working_prompt,
    grade_geometry_statement_reason,
    grade_submission,
)
from app.generators.sympy_pool import GradingOutcome
from generators.grade9._caps_reasons import (
    ALL_CANONICAL_CAPS_REASONS,
    CONGRUENCY_SIMILARITY_REASONS,
    POLYGON_REASONS,
    QUADRILATERAL_REASONS,
    STRAIGHT_AND_PARALLEL_REASONS,
    TRIANGLE_REASONS,
    format_parallel_reason,
    has_competing_isosceles_reasons,
    is_valid_caps_reason,
    normalise_caps_reason,
    reasons_equivalent,
)
from generators.grade9._geometry import (
    build_diagram_spec,
    build_quadrilateral_family_tree_spec,
    make_angle,
    make_point,
    make_polygon,
    make_segment,
    solve_triangle_aas,
    transform_diagram_spec,
    validate_diagram_spec,
    validate_internal_diagonal_label_placement,
    validate_unequal_angle_markings,
)
from scripts import lint_blueprint, validate_blueprint
from scripts.verify_node import (
    check_caps_reason_bank_parallelogram_notation,
    check_geometry_contract_guard,
    check_geometry_degree_symbol_grading,
    check_geometry_diagonal_label_placement,
    check_geometry_mandatory_reason_contract,
    check_geometry_parallelogram_notation,
    check_geometry_retry_and_multipath_contract,
    check_geometry_unequal_angle_arcs,
)


def _make_valid_triangle_diagram(*, vertices: tuple[str, str, str] = ("A", "B", "C")) -> dict:
    """Construct a valid, validated triangle diagram_spec with vertex, segment, and angle IDs."""
    v1, v2, v3 = vertices
    p1, p2, p3 = solve_triangle_aas((80.0, 200.0), 0.0, 180.0, 52.0, 64.0)
    raw = build_diagram_spec(
        alt_text=f"Triangle {v1}{v2}{v3} with known interior angles.",
        points={
            v1: make_point(*p1, v1, dx=-14.0, dy=12.0),
            v2: make_point(*p2, v2, dx=14.0, dy=12.0),
            v3: make_point(*p3, v3, dx=0.0, dy=-16.0),
        },
        segments=[
            make_segment(v1, v2, seg_id=f"seg_{v1}{v2}"),
            make_segment(v2, v3, seg_id=f"seg_{v2}{v3}"),
            make_segment(v3, v1, seg_id=f"seg_{v3}{v1}"),
        ],
        angles=[
            make_angle(v1, v2, v3, radius=24.0, label="52°", angle_id=f"ang_{v1}"),
            make_angle(v2, v1, v3, radius=24.0, label="64°", angle_id=f"ang_{v2}"),
            make_angle(v3, v1, v2, radius=24.0, label="k", highlight=True, angle_id=f"ang_{v3}"),
        ],
    )
    spec = transform_diagram_spec(raw, rotation_deg=0.0)
    assert validate_diagram_spec(spec) == []
    return spec


# ---------------------------------------------------------------------------
# 1. Canonical SA CAPS Reason Bank (_caps_reasons.py)
# ---------------------------------------------------------------------------


def test_caps_reason_bank_locked_groups_and_validation() -> None:
    """All locked SA CAPS reason groups are present, fixed-point normalised, and valid."""
    assert len(STRAIGHT_AND_PARALLEL_REASONS) == 7
    assert len(TRIANGLE_REASONS) == 6
    assert len(QUADRILATERAL_REASONS) == 10
    assert len(POLYGON_REASONS) == 4
    assert len(CONGRUENCY_SIMILARITY_REASONS) >= 12
    assert len(ALL_CANONICAL_CAPS_REASONS) >= 39
    assert is_valid_caps_reason("adj. compl. ∠s") is True
    assert normalise_caps_reason(r"adj. compl. \angle s") == "adj. compl. ∠s"

    for reason in ALL_CANONICAL_CAPS_REASONS:
        assert normalise_caps_reason(reason) == reason
        assert is_valid_caps_reason(reason) is True

    # Parameterised parallel-line reasons
    assert format_parallel_reason("corr", "PQ", "RS") == "corr. ∠s; PQ // RS"
    assert format_parallel_reason("alt", "KL", "MN") == "alt. ∠s; KL // MN"
    assert format_parallel_reason("co-int", "EF", "GH") == "co-int. ∠s; EF // GH"
    assert is_valid_caps_reason("alt. ∠s; PQ // RS") is True
    assert is_valid_caps_reason("co-int. ∠s; PQ ∥ RS") is True

    # Invalid reasons rejected
    assert is_valid_caps_reason("alt. ∠s") is False
    assert is_valid_caps_reason("alt. ∠s; AB // AB") is False
    assert is_valid_caps_reason("opposite angles are equal") is False
    assert is_valid_caps_reason("") is False

    with pytest.raises(ValueError):
        format_parallel_reason("vert", "AB", "CD")
    with pytest.raises(ValueError):
        format_parallel_reason("alt", "AB", "BA")


def test_caps_reason_normalisation_and_equivalences() -> None:
    """Verify isosceles equivalence, // vs ∥, \\angle vs ∠, whitespace, and parallelogram safety."""
    # Interchangeable isosceles triangle base-angle reasons
    assert reasons_equivalent("∠s opp. equal sides", "base ∠s of isos. △") is True
    assert reasons_equivalent("base ∠s of isos. △", "∠s opp. equal sides") is True
    assert reasons_equivalent(r"\angle s opp. equal sides", r"base \angle s of isos. \triangle") is True

    # // vs ∥, spacing, and parallel-line order/reversal equivalence
    assert normalise_caps_reason("alt. ∠s; AB ∥ CD") == "alt. ∠s; AB // CD"
    assert normalise_caps_reason(r"  alt.  \angle s ; PQ\parallel RS ") == "alt. ∠s; PQ // RS"
    assert reasons_equivalent("alt. ∠s; AB ∥ CD", "alt. ∠s; AB // CD") is True
    assert reasons_equivalent("alt. ∠s; CD // AB", "alt. ∠s; AB // CD") is True
    assert reasons_equivalent("alt. ∠s; BA ∥ DC", "alt. ∠s; AB // CD") is True
    assert reasons_equivalent("alt. ∠s; PQ // RS", "alt. ∠s; AB // CD") is False
    assert reasons_equivalent("corr. ∠s; AB // CD", "alt. ∠s; AB // CD") is False

    # Parallelogram canonical '∥gram' and synonym normalisation (without mangling 'l // m' or '||| △s')
    assert normalise_caps_reason("opp. ∠s of ∥gram") == "opp. ∠s of ∥gram"
    assert normalise_caps_reason("opp. ∠s of ∥m") == "opp. ∠s of ∥gram"
    assert normalise_caps_reason("opp. ∠s of //m") == "opp. ∠s of ∥gram"
    assert normalise_caps_reason("opp. ∠s of //gram") == "opp. ∠s of ∥gram"
    assert normalise_caps_reason("opp. sides of parallelogram") == "opp. sides of ∥gram"
    assert normalise_caps_reason(r"diags of \parallel\text{gram} bisect") == "diags of ∥gram bisect"
    assert normalise_caps_reason(r"diags of \parallel m bisect") == "diags of ∥gram bisect"
    assert normalise_caps_reason("alt. ∠s; l // m") == "alt. ∠s; l // m"
    assert normalise_caps_reason("alt. ∠s; l ∥ m") == "alt. ∠s; l // m"

    # Pythagoras & converse canonical reasons and synonyms (Phase 2B)
    assert is_valid_caps_reason("Pythagoras") is True
    assert is_valid_caps_reason("converse of Pythagoras") is True
    assert normalise_caps_reason("pythag") == "Pythagoras"
    assert normalise_caps_reason("Theorem of Pythagoras") == "Pythagoras"
    assert normalise_caps_reason("converse pythagoras") == "converse of Pythagoras"
    assert normalise_caps_reason("∠s opp. = sides") == "∠s opp. equal sides"
    assert normalise_caps_reason("sides opp. = ∠s") == "sides opp. equal ∠s"
    assert reasons_equivalent("opp. ∠s of ∥m", "opp. ∠s of ∥gram") is True
    assert reasons_equivalent("opp. sides of parallelogram", "opp. sides of ∥gram") is True
    assert reasons_equivalent("diags of //m bisect", "diags of ∥gram bisect") is True
    assert normalise_caps_reason("||| △s") == "||| △s"
    assert reasons_equivalent("||| △s", "||| △s") is True

    # Competing isosceles check
    assert has_competing_isosceles_reasons(["∠s opp. equal sides", "base ∠s of isos. △"]) is True
    assert has_competing_isosceles_reasons(["∠s opp. equal sides", "sum of ∠s in △"]) is False


def test_caps_reason_times_star_equivalence() -> None:
    """Normalise ASCII '*' and LaTeX '\\times' to '×' so polygon reasons grade as equivalent."""
    canonical = "sum of int. ∠s of n-gon = (n - 2) × 180°"
    star_variant = "sum of int. ∠s of n-gon = (n - 2) * 180°"
    compact_star = "sum of int. ∠s of n-gon = (n - 2)*180°"
    latex_variant = r"sum of int. \angle s of n-gon = (n - 2) \times 180^\circ"

    assert normalise_caps_reason(star_variant) == canonical
    assert normalise_caps_reason(compact_star) == canonical
    assert normalise_caps_reason(latex_variant) == canonical
    assert normalise_caps_reason("(n - 2) * 180°") == "(n - 2) × 180°"
    assert is_valid_caps_reason(star_variant) is True
    assert reasons_equivalent(star_variant, canonical) is True
    assert reasons_equivalent(compact_star, canonical) is True
    assert reasons_equivalent(latex_variant, canonical) is True
    assert reasons_equivalent("(n - 2) * 180°", "(n - 2) × 180°") is True

    out = grade_submission(
        f"720 | {star_variant}",
        [f"720 | {canonical}"],
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON,
        ui_input_type="statement_reason_picker",
    )
    assert out.is_correct is True
    assert out.reason == "MATCH"


# ---------------------------------------------------------------------------
# 2. Additive Schema & API Pass-Through Serialization
# ---------------------------------------------------------------------------


def test_statement_reason_spec_and_highlight_ids_serialization() -> None:
    """StatementReasonSpec, active_highlight_ids, and PracticeNextResponse serialize cleanly without leaking answers."""
    diagram = _make_valid_triangle_diagram()
    sr_spec = StatementReasonSpec(
        mode="single_step_reason",
        reason_bank=["sum of ∠s in △", "ext. ∠ of △", "∠s on a str. line"],
        rows=[
            StatementReasonRowPrompt(
                row_id="r1",
                statement_prefix_latex=r"$k =$",
                statement_placeholder="Angle in degrees",
                unit_suffix="°",
            )
        ],
    )
    we = InteractiveWorkedExample(
        rule_summary_sa_latex="The interior angles of a triangle sum to $180^\\circ$.",
        example_prompt_sa_latex=r"In $\triangle PQR$, $\hat{P} = 50^\circ$ and $\hat{Q} = 60^\circ$. Find $m$.",
        modelled_steps=[
            WorkedExampleStep(
                step_latex=r"$m + 50^\circ + 60^\circ = 180^\circ$ (sum of $\angle$s in $\triangle$)",
                explanation_short="Apply angle sum of a triangle",
                active_highlight_ids=["ang_C", "seg_AB"],
            )
        ],
        notebook_steps=[
            NotebookStep(
                step_latex=r"$m = 180^\circ - 110^\circ$",
                explanation_short="Subtract known angles from 180°",
                active_highlight_ids=["C"],
            )
        ],
        faded_step_prompt_latex=r"$m = \square$",
        faded_step_canonical_answer="70",
        diagram_spec=diagram,
    )
    bundle = GeneratedProblemBundle(
        node_id="gr9_ssg_001",
        cognitive_level=1,
        prompt_sa_latex=r"In $\triangle ABC$, $\hat{A} = 52^\circ$ and $\hat{B} = 64^\circ$. Calculate $k$ with a reason.",
        diagram_spec=diagram,
        statement_reason_spec=sr_spec,
        worked_example=we,
        ui_input_type="statement_reason_picker",
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON.value,
        canonical_expr_strings=[
            json.dumps([{"row_id": "r1", "statement": "64", "reason": "sum of ∠s in △"}])
        ],
    )

    dumped = bundle.model_dump(mode="json")
    assert dumped["statement_reason_spec"]["mode"] == "single_step_reason"
    assert dumped["statement_reason_spec"]["rows"][0]["row_id"] == "r1"
    assert dumped["worked_example"]["modelled_steps"][0]["active_highlight_ids"] == ["ang_C", "seg_AB"]
    assert dumped["worked_example"]["notebook_steps"][0]["active_highlight_ids"] == ["C"]

    # Round-trip Pydantic deserialization
    restored = StatementReasonSpec.model_validate(dumped["statement_reason_spec"])
    assert restored == sr_spec

    # Practice API session & client response pass-through (canonical answers remain server-only)
    session = _create_active_session_from_bundle(uuid.uuid4(), bundle)
    assert session.canonical_solution_server_only["statement_reason_spec"] == dumped["statement_reason_spec"]
    assert session.canonical_solution_server_only["canonical_expr_strings"] == bundle.canonical_expr_strings

    fake_graph = SimpleNamespace(
        has_blueprint_node=lambda _nid: False,
        get_lesson_markdown=lambda _nid: None,
    )
    fake_node = SimpleNamespace(
        id="gr9_ssg_001", macro_strand=MacroStrandEnum.EUCLIDEAN_GEOMETRY_MEASUREMENT
    )
    bundle_no_we = bundle.model_copy(update={"worked_example": None})
    resp = _build_practice_next_response(
        graph=fake_graph,
        target_node=fake_node,
        bundle=bundle_no_we,
        problem_instance_id=session.problem_instance_id,
        fsm_state=FSMStateEnum.S0_ACTIVE,
        strand_ceiling_status={},
        seed=1,
    )
    assert isinstance(resp, PracticeNextResponse)
    resp_json = resp.model_dump(mode="json")
    assert resp_json["statement_reason_spec"] == dumped["statement_reason_spec"]
    assert resp_json["diagram_spec"] == diagram
    assert "canonical_expr_strings" not in resp_json


# ---------------------------------------------------------------------------
# 3. Statement & Reason Grader (All 4 Combinations + Degree Handling)
# ---------------------------------------------------------------------------


def test_geometry_statement_reason_grader_all_four_outcomes_and_degrees() -> None:
    """Grade all 4 correctness combinations independently plus degree symbol and fallback forms."""
    target = [
        json.dumps([{"row_id": "r1", "statement": "68", "reason": "alt. ∠s; AB // CD"}])
    ]

    # 1. Right statement + right reason (JSON, with °, whitespace, and ∥ equivalence)
    for stmt in ("68", "68°", " 68 ° ", r"68^\circ", "x = 68°"):
        payload = json.dumps([{"row_id": "r1", "statement": stmt, "reason": "alt. ∠s; AB ∥ CD"}])
        out = grade_submission(
            payload,
            target,
            grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON,
            ui_input_type="statement_reason_picker",
        )
        assert out.is_correct is True, f"Failed for statement={stmt!r}: {out}"
        assert out.reason == "MATCH"

    # Single-row 'statement | reason' fallback
    out_pipe = grade_submission(
        "68° | alt. ∠s; CD // AB",
        ["68 | alt. ∠s; AB // CD"],
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON,
        ui_input_type="statement_reason_picker",
    )
    assert out_pipe.is_correct is True

    # 2. Right statement + wrong reason
    out_wrong_reason = grade_submission(
        json.dumps([{"row_id": "r1", "statement": "68°", "reason": "corr. ∠s; AB // CD"}]),
        target,
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON,
        ui_input_type="statement_reason_picker",
    )
    assert out_wrong_reason.is_correct is False
    assert out_wrong_reason.reason == "REASON_MISMATCH"
    assert "statement is correct" in (out_wrong_reason.detail_message or "").lower()
    assert "reason" in (out_wrong_reason.detail_message or "").lower()

    # 3. Wrong statement + right reason
    out_wrong_stmt = grade_submission(
        json.dumps([{"row_id": "r1", "statement": "112°", "reason": "alt. ∠s; AB // CD"}]),
        target,
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON,
        ui_input_type="statement_reason_picker",
    )
    assert out_wrong_stmt.is_correct is False
    assert out_wrong_stmt.reason == "STATEMENT_MISMATCH"
    assert "reason is correct" in (out_wrong_stmt.detail_message or "").lower()
    assert "statement is incorrect" in (out_wrong_stmt.detail_message or "").lower()

    # 4. Both wrong
    out_both_wrong = grade_submission(
        json.dumps([{"row_id": "r1", "statement": "112", "reason": "vert. opp. ∠s"}]),
        target,
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON,
        ui_input_type="statement_reason_picker",
    )
    assert out_both_wrong.is_correct is False
    assert out_both_wrong.reason == "VALUE_MISMATCH"
    assert "both" in (out_both_wrong.detail_message or "").lower()


def test_geometry_statement_reason_grader_multi_row_isosceles_and_similarity() -> None:
    """Multi-row grading supports isosceles equivalence, equations, SA decimal comma, and ||| △s."""
    spec = StatementReasonSpec(
        mode="multi_step_reason",
        reason_bank=["∠s opp. equal sides", "sum of ∠s in △"],
        rows=[
            StatementReasonRowPrompt(row_id="r1", require_reason=True),
            StatementReasonRowPrompt(row_id="r2", require_reason=True),
        ],
    )
    target = [
        json.dumps(
            [
                {"row_id": "r1", "statement": "62,5", "reason": "∠s opp. equal sides"},
                {"row_id": "r2", "statement": "55", "reason": "sum of ∠s in △"},
            ]
        )
    ]

    # Out-of-order row_id submission using interchangeable 'base ∠s of isos. △' and SA decimal comma
    sub_ok = json.dumps(
        [
            {"row_id": "r2", "statement": "55°", "reason": "sum of ∠s in △"},
            {"row_id": "r1", "statement": "62,5°", "reason": "base ∠s of isos. △"},
        ]
    )
    res_ok = grade_submission(
        sub_ok,
        target,
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON,
        ui_input_type="statement_reason_picker",
        statement_reason_spec=spec,
    )
    assert res_ok.is_correct is True

    # Anglo decimal point triggers FORMAT_INTERCEPT with SA decimal-comma reminder
    sub_dot = json.dumps(
        [
            {"row_id": "r2", "statement": "55°", "reason": "sum of ∠s in △"},
            {"row_id": "r1", "statement": "62.5°", "reason": "base ∠s of isos. △"},
        ]
    )
    res_dot = grade_submission(
        sub_dot,
        target,
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON,
        ui_input_type="statement_reason_picker",
        statement_reason_spec=spec,
    )
    assert res_dot.is_correct is False
    assert res_dot.reason == "FORMAT_INTERCEPT"
    assert "decimal comma" in (res_dot.detail_message or "").lower()

    # Row 2 fails with Row 2 prefix
    sub_row2_wrong = json.dumps(
        [
            {"row_id": "r1", "statement": "62,5°", "reason": "∠s opp. equal sides"},
            {"row_id": "r2", "statement": "55°", "reason": "ext. ∠ of △"},
        ]
    )
    res_r2 = grade_submission(
        sub_row2_wrong,
        target,
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON,
        ui_input_type="statement_reason_picker",
        statement_reason_spec=spec,
    )
    assert res_r2.is_correct is False
    assert res_r2.reason == "REASON_MISMATCH"
    assert (res_r2.detail_message or "").startswith("Row 2:")

    # Single-row pipe fallback preserves '||| △s'
    res_sim = grade_submission(
        "12 | ||| △s",
        ["12 | ||| △s"],
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON,
        ui_input_type="statement_reason_picker",
    )
    assert res_sim.is_correct is True

    # Malformed JSON -> FORMAT_INTERCEPT
    res_bad = grade_submission(
        '[{"row_id": "r1"',
        target,
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON,
        ui_input_type="statement_reason_picker",
    )
    assert res_bad.is_correct is False
    assert res_bad.reason == "FORMAT_INTERCEPT"


# ---------------------------------------------------------------------------
# 4. Validator Constants & verify_node.py Geometry Guard Catches
# ---------------------------------------------------------------------------


def test_lint_and_validate_blueprint_wave5a_constants() -> None:
    """Both lint_blueprint and validate_blueprint register Wave 5A UI, grading, and acronym constants."""
    for mod in (lint_blueprint, validate_blueprint):
        assert "statement_reason_picker" in mod.VALID_UI_INPUT_TYPES
        assert "geometry_statement_reason" in mod.VALID_GRADING_MODES
        for acronym in ("SSS", "SAS", "AAS", "AAA", "SSA", "ATP", "DBE"):
            assert acronym in mod.ALLOWED_ACRONYMS


def test_verify_node_geometry_guard_noop_for_non_geometry_and_passes_valid_geometry() -> None:
    """Geometry guard is strictly gated (no-op on Waves 1-4) and passes valid Wave 5A bundles."""
    non_geom = GeneratedProblemBundle(
        node_id="gr9_alg_001",
        cognitive_level=1,
        prompt_sa_latex="Simplify $2x + 3x$.",
        canonical_expr_strings=["5x"],
    )
    assert check_geometry_contract_guard(non_geom, seed=1) == []

    diagram = _make_valid_triangle_diagram(vertices=("A", "B", "C"))
    we = InteractiveWorkedExample(
        rule_summary_sa_latex="Interior angles of a triangle add up to $180^\\circ$.",
        example_prompt_sa_latex=r"In $\triangle ABC$, $\hat{A} = 52^\circ$ and $\hat{B} = 64^\circ$. Calculate $k$.",
        modelled_steps=[
            WorkedExampleStep(
                step_latex=r"$k + 52^\circ + 64^\circ = 180^\circ$ (sum of $\angle$s in $\triangle$)",
                explanation_short="Use interior angle sum of triangle",
                active_highlight_ids=["ang_A", "ang_B", "ang_C", "seg_AB", "C"],
            )
        ],
        faded_step_prompt_latex=r"$k = \square$",
        faded_step_canonical_answer="64",
        diagram_spec=diagram,
    )
    valid_geom = GeneratedProblemBundle(
        node_id="gr9_ssg_001",
        cognitive_level=1,
        prompt_sa_latex=r"In $\triangle ABC$, $\hat{A} = 52^\circ$, $\hat{B} = 64^\circ$, and $AB = 5\text{ m}$. Calculate $k$ with a reason.",
        diagram_spec=diagram,
        worked_example=we,
        statement_reason_spec=StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=["sum of ∠s in △", "ext. ∠ of △", "∠s on a str. line"],
            rows=[StatementReasonRowPrompt(row_id="r1", statement_prefix_latex=r"$k =$")],
        ),
        ui_input_type="statement_reason_picker",
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON.value,
        canonical_expr_strings=[
            json.dumps([{"row_id": "r1", "statement": "64", "reason": "sum of ∠s in △"}])
        ],
    )
    assert check_geometry_contract_guard(valid_geom, twin_example=we, seed=1) == []


def test_verify_node_geometry_guard_catches_all_four_violations() -> None:
    """Geometry guard catches invalid diagram_spec, bad highlight IDs, vertex-variable clash, and reason issues."""
    # (a) Invalid diagram_spec
    bad_diagram_bundle = GeneratedProblemBundle(
        node_id="gr9_ssg_001",
        cognitive_level=1,
        prompt_sa_latex="Find $k$.",
        diagram_spec={"version": "1.0", "kind": "euclidean", "points": {}},
        canonical_expr_strings=["60"],
    )
    findings_a = check_geometry_contract_guard(bad_diagram_bundle, seed=1)
    assert any(f.guard == "geometry_diagram_spec" for f in findings_a)

    # (b) Unknown active_highlight_id in worked_example.modelled_steps and notebook_steps
    diagram = _make_valid_triangle_diagram(vertices=("A", "B", "C"))
    we_bad_hl = InteractiveWorkedExample(
        rule_summary_sa_latex="Rule summary.",
        example_prompt_sa_latex=r"Find $k$ in $\triangle ABC$.",
        modelled_steps=[
            WorkedExampleStep(
                step_latex=r"$k = 180^\circ - 116^\circ$",
                explanation_short="Subtract from 180°",
                active_highlight_ids=["ang_NONEXISTENT"],
            )
        ],
        notebook_steps=[
            NotebookStep(
                step_latex=r"$k = 64^\circ$",
                explanation_short="Final angle",
                active_highlight_ids=["seg_MISSING"],
            )
        ],
        faded_step_prompt_latex=r"$k = \square$",
        faded_step_canonical_answer="64",
        diagram_spec=diagram,
    )
    hl_bundle = GeneratedProblemBundle(
        node_id="gr9_ssg_001",
        cognitive_level=1,
        prompt_sa_latex=r"Find $k$ in $\triangle ABC$.",
        diagram_spec=diagram,
        worked_example=we_bad_hl,
        canonical_expr_strings=["64"],
    )
    findings_b = check_geometry_contract_guard(hl_bundle, seed=2)
    hl_guards = [f for f in findings_b if f.guard == "geometry_highlight_id"]
    assert len(hl_guards) == 2
    assert any("ang_NONEXISTENT" in f.detail for f in hl_guards)
    assert any("seg_MISSING" in f.detail for f in hl_guards)

    # (c) Case-insensitive variable-vs-vertex clash (vertex 'A' vs variable 'a', and vertex 'X' vs 'x')
    clash_diagram = _make_valid_triangle_diagram(vertices=("X", "Y", "Z"))
    clash_bundle = GeneratedProblemBundle(
        node_id="gr9_ssg_001",
        cognitive_level=2,
        prompt_sa_latex=r"In $\triangle XYZ$, find the value of $x$.",
        diagram_spec=clash_diagram,
        canonical_expr_strings=["x = 64"],
    )
    findings_c = check_geometry_contract_guard(clash_bundle, seed=3)
    assert any(f.guard == "geometry_variable_vertex_clash" and "x" in f.detail for f in findings_c)

    # (d1) Canonical reason missing from reason_bank AND invalid CAPS reason
    bad_reason_bundle = GeneratedProblemBundle(
        node_id="gr9_ssg_001",
        cognitive_level=2,
        prompt_sa_latex=r"In $\triangle ABC$, find $k$.",
        diagram_spec=diagram,
        statement_reason_spec=StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=["sum of ∠s in △", "ext. ∠ of △"],
            rows=[StatementReasonRowPrompt(row_id="r1")],
        ),
        ui_input_type="statement_reason_picker",
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON.value,
        canonical_expr_strings=[
            json.dumps([{"row_id": "r1", "statement": "64", "reason": "made-up geometry reason"}])
        ],
    )
    findings_d1 = check_geometry_contract_guard(bad_reason_bundle, seed=4)
    guards_d1 = {f.guard for f in findings_d1}
    assert "geometry_canonical_reason_invalid" in guards_d1
    assert "geometry_canonical_reason_missing_from_bank" in guards_d1

    # (d2) Competing isosceles base-angle reasons in reason_bank
    competing_iso_bundle = GeneratedProblemBundle(
        node_id="gr9_ssg_001",
        cognitive_level=2,
        prompt_sa_latex=r"In isosceles $\triangle ABC$, calculate $k$.",
        diagram_spec=diagram,
        statement_reason_spec=StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=["∠s opp. equal sides", "base ∠s of isos. △", "sum of ∠s in △"],
            rows=[StatementReasonRowPrompt(row_id="r1")],
        ),
        ui_input_type="statement_reason_picker",
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON.value,
        canonical_expr_strings=[
            json.dumps([{"row_id": "r1", "statement": "64", "reason": "∠s opp. equal sides"}])
        ],
    )
    findings_d2 = check_geometry_contract_guard(competing_iso_bundle, seed=5)
    assert any(f.guard == "geometry_reason_bank_competing_isosceles" for f in findings_d2)


# ---------------------------------------------------------------------------
# 5. Phase 0 Audit Guards (Guards 1–6: Positive & Negative Unit Tests)
# ---------------------------------------------------------------------------


def _make_option_b_clean_triangle_diagram() -> dict:
    """Build a triangle DiagramSpec complying with Option B (arcCount=0 on unequal angles)."""
    p1, p2, p3 = solve_triangle_aas((80.0, 200.0), 0.0, 180.0, 52.0, 64.0)
    raw = build_diagram_spec(
        alt_text="Triangle ABC with plain angle labels and zero unequal arcs.",
        points={
            "A": make_point(*p1, "A", dx=-14.0, dy=12.0),
            "B": make_point(*p2, "B", dx=14.0, dy=12.0),
            "C": make_point(*p3, "C", dx=0.0, dy=-16.0),
        },
        segments=[
            make_segment("A", "B", seg_id="seg_AB"),
            make_segment("B", "C", seg_id="seg_BC"),
            make_segment("C", "A", seg_id="seg_CA"),
        ],
        angles=[
            make_angle("A", "B", "C", arc_count=0, radius=24.0, label="52°", angle_id="ang_A"),
            make_angle("B", "A", "C", arc_count=0, radius=24.0, label="64°", angle_id="ang_B"),
            make_angle("C", "A", "B", arc_count=0, radius=24.0, label="k", highlight=True, angle_id="ang_C"),
        ],
    )
    spec = transform_diagram_spec(raw, rotation_deg=0.0)
    assert validate_diagram_spec(spec, strict_audit=True) == []
    return spec


def test_guard1_mandatory_geometry_lesson_diagrams(tmp_path) -> None:
    """Guard 1: Every Worked Example & Watch Out item in gr9_ssg_* lesson.md requires a geometry-diagram block."""
    valid_diagram_json = json.dumps(_make_option_b_clean_triangle_diagram(), ensure_ascii=False)
    valid_lesson = (
        "# Sample Geometry Lesson\n\n"
        "## Key Vocabulary (EFAL Key Cards)\n"
        "- **Triangle:** A three-sided polygon.\n\n"
        "## Worked Example 1: Finding a Missing Angle\n\n"
        f"```geometry-diagram\n{valid_diagram_json}\n```\n\n"
        "Find $k$ in $\\triangle ABC$.\n\n"
        "## Watch Out: Common Mistakes\n\n"
        "### Trap 1: Using $360^\\circ$ Instead of $180^\\circ$\n\n"
        f"```geometry-diagram\n{valid_diagram_json}\n```\n\n"
        "- **Incorrect:** Setting the sum equal to $360^\\circ$.\n"
    )
    geom_dir = tmp_path / "gr9_ssg_999"
    geom_dir.mkdir()
    geom_md = geom_dir / "lesson.md"
    geom_md.write_text(valid_lesson, encoding="utf-8")
    assert lint_blueprint.check_geometry_lesson_diagrams(valid_lesson, node_id="gr9_ssg_999") == []
    assert lint_blueprint.lint_lesson_md(geom_md, node_id="gr9_ssg_999") == []

    # Negative: missing diagram in Worked Example 2 and Watch Out Trap 2
    missing_lesson = (
        "# Sample Geometry Lesson\n\n"
        "## Key Vocabulary (EFAL Key Cards)\n"
        "- **Triangle:** A three-sided polygon.\n\n"
        "## Worked Example 1: Has Diagram\n\n"
        f"```geometry-diagram\n{valid_diagram_json}\n```\n\n"
        "## Worked Example 2: Missing Diagram Example\n\n"
        "No diagram block here.\n\n"
        "## Watch Out: Common Mistakes\n\n"
        "### Trap 1: Has Diagram\n\n"
        f"```geometry-diagram\n{valid_diagram_json}\n```\n\n"
        "### Trap 2: Missing Diagram Trap\n\n"
        "- **Incorrect:** No diagram provided.\n"
    )
    errs = lint_blueprint.check_geometry_lesson_diagrams(missing_lesson, node_id="gr9_ssg_999")
    assert len(errs) == 2
    assert any("Worked Example 2: Missing Diagram Example" in e for e in errs)
    assert any("Trap 2: Missing Diagram Trap" in e for e in errs)

    # Negative: malformed JSON inside geometry-diagram block
    malformed_lesson = (
        "# Bad Diagram JSON\n\n"
        "## Key Vocabulary\n- Term\n\n"
        "## Worked Example 1: Broken Block\n\n"
        "```geometry-diagram\n{not-valid-json}\n```\n\n"
        "## Watch Out\n\n"
        "### Trap 1: Missing Keys\n\n"
        '```geometry-diagram\n{"version": "1.0"}\n```\n'
    )
    malformed_errs = lint_blueprint.check_geometry_lesson_diagrams(malformed_lesson, node_id="gr9_ssg_999")
    assert len(malformed_errs) == 2
    assert any("Invalid JSON" in e for e in malformed_errs)
    assert any("missing required DiagramSpec keys" in e for e in malformed_errs)

    # Non-geometry blueprint must NOT require geometry-diagram blocks
    alg_dir = tmp_path / "gr9_alg_999"
    alg_dir.mkdir()
    alg_md = alg_dir / "lesson.md"
    alg_md.write_text(
        "# Algebra Lesson\n\n## Key Vocabulary\n- Term\n\n"
        "## Worked Example 1: Simplify\nSimplify $2x + 3x$.\n\n"
        "## Watch Out\n### Trap 1: Sign Mistake\nWatch signs.\n",
        encoding="utf-8",
    )
    assert lint_blueprint.lint_lesson_md(alg_md, node_id="gr9_alg_999") == []


def test_guard2_unequal_angle_markings_option_b() -> None:
    """Guard 2 (Option B): Plain arcCount=0 labels and equal-angle pairs pass; unequal arcs fail."""
    # Positive 1: Plain angle labels (arcCount=0) on unequal angles
    clean_tri = _make_option_b_clean_triangle_diagram()
    assert validate_unequal_angle_markings(clean_tri) == []

    # Positive 2: Equal base angles (arcCount=1) + unequal apex (arcCount=0)
    p1, p2, p3 = solve_triangle_aas((80.0, 200.0), 0.0, 180.0, 64.0, 64.0)
    iso_spec = build_diagram_spec(
        alt_text="Isosceles triangle with equal base angles marked and plain apex label.",
        points={
            "A": make_point(*p1, "A", dx=-14.0, dy=12.0),
            "B": make_point(*p2, "B", dx=14.0, dy=12.0),
            "C": make_point(*p3, "C", dx=0.0, dy=-16.0),
        },
        segments=[
            make_segment("A", "B"),
            make_segment("B", "C", tick_marks=1),
            make_segment("C", "A", tick_marks=1),
        ],
        angles=[
            make_angle("A", "B", "C", arc_count=1, radius=24.0, label="64°", angle_id="ang_A"),
            make_angle("B", "A", "C", arc_count=1, radius=24.0, label="64°", angle_id="ang_B"),
            make_angle("C", "A", "B", arc_count=0, radius=24.0, label="52°", angle_id="ang_C"),
        ],
    )
    assert validate_unequal_angle_markings(iso_spec) == []

    # Positive 3: Two distinct equal pairs in a parallelogram (68°/68° arcCount=1, 112°/112° arcCount=2)
    para_equal_pairs = build_diagram_spec(
        alt_text="Parallelogram with two distinct equal angle groups.",
        points={
            "A": make_point(80.0, 190.0, "A", dx=-14.0, dy=14.0),
            "B": make_point(250.0, 190.0, "B", dx=14.0, dy=14.0),
            "C": make_point(295.0, 80.0, "C", dx=14.0, dy=-14.0),
            "D": make_point(125.0, 80.0, "D", dx=-14.0, dy=-14.0),
        },
        segments=[
            make_segment("A", "B"),
            make_segment("B", "C"),
            make_segment("C", "D"),
            make_segment("D", "A"),
        ],
        angles=[
            make_angle("A", "B", "D", arc_count=1, label="68°", angle_id="ang_A"),
            make_angle("C", "B", "D", arc_count=1, label="68°", angle_id="ang_C"),
            make_angle("B", "A", "C", arc_count=2, label="112°", angle_id="ang_B"),
            make_angle("D", "A", "C", arc_count=2, label="112°", angle_id="ang_D"),
        ],
    )
    assert validate_unequal_angle_markings(para_equal_pairs) == []

    # Negative 1: Unequal angles both drawing arcCount=1
    bad_same_arc = build_diagram_spec(
        alt_text="Triangle with unequal angles both drawing arcCount=1.",
        points={
            "A": make_point(*p1, "A", dx=-14.0, dy=12.0),
            "B": make_point(*p2, "B", dx=14.0, dy=12.0),
            "C": make_point(*p3, "C", dx=0.0, dy=-16.0),
        },
        segments=[make_segment("A", "B"), make_segment("B", "C"), make_segment("C", "A")],
        angles=[
            make_angle("A", "B", "C", arc_count=1, label="52°", angle_id="ang_A"),
            make_angle("B", "A", "C", arc_count=1, label="64°", angle_id="ang_B"),
        ],
    )
    same_arc_errs = validate_unequal_angle_markings(bad_same_arc)
    assert same_arc_errs
    assert any("Unequal angle markings violation" in e for e in same_arc_errs)
    assert validate_diagram_spec(bad_same_arc, strict_audit=True)

    # Positive 4: Explicit equalGroup allows algebraic/variable + numeric equal angles to share arcCount=1
    iso_equal_group = build_diagram_spec(
        alt_text="Isosceles triangle with explicit equalGroup on base angles.",
        points={
            "A": make_point(*p1, "A", dx=-14.0, dy=12.0),
            "B": make_point(*p2, "B", dx=14.0, dy=12.0),
            "C": make_point(*p3, "C", dx=0.0, dy=-16.0),
        },
        segments=[make_segment("A", "B"), make_segment("B", "C"), make_segment("C", "A")],
        angles=[
            make_angle("A", "B", "C", arc_count=1, equal_group="iso_base", label="64°", angle_id="ang_A"),
            make_angle("B", "A", "C", arc_count=1, equal_group="iso_base", label="x", angle_id="ang_B"),
            make_angle("C", "A", "B", label="52°", angle_id="ang_C"),  # default arcCount=0
        ],
    )
    assert iso_equal_group["angles"][2]["arcCount"] == 0
    assert iso_equal_group["angles"][0]["equalGroup"] == "iso_base"
    assert validate_unequal_angle_markings(iso_equal_group) == []

    # Negative 3: Standalone angle with arcCount=1 and no equal partner fails Option B
    lone_arc_spec = build_diagram_spec(
        alt_text="Triangle with one standalone arcCount=1 angle.",
        points={
            "A": make_point(*p1, "A", dx=-14.0, dy=12.0),
            "B": make_point(*p2, "B", dx=14.0, dy=12.0),
            "C": make_point(*p3, "C", dx=0.0, dy=-16.0),
        },
        segments=[make_segment("A", "B"), make_segment("B", "C"), make_segment("C", "A")],
        angles=[
            make_angle("A", "B", "C", arc_count=1, label="52°", angle_id="ang_A"),
            make_angle("B", "A", "C", arc_count=0, label="64°", angle_id="ang_B"),
        ],
    )
    assert validate_unequal_angle_markings(lone_arc_spec)

    # Negative 4: Algebraic + numeric angles with arcCount=1 but NO equalGroup must fail
    ungrouped_alg_spec = build_diagram_spec(
        alt_text="Isosceles base angles marked with arcCount=1 without equalGroup.",
        points={
            "A": make_point(*p1, "A", dx=-14.0, dy=12.0),
            "B": make_point(*p2, "B", dx=14.0, dy=12.0),
            "C": make_point(*p3, "C", dx=0.0, dy=-16.0),
        },
        segments=[make_segment("A", "B"), make_segment("B", "C"), make_segment("C", "A")],
        angles=[
            make_angle("A", "B", "C", arc_count=1, label="64°", angle_id="ang_A"),
            make_angle("B", "A", "C", arc_count=1, label="x", angle_id="ang_B"),
        ],
    )
    assert validate_unequal_angle_markings(ungrouped_alg_spec)

    # Negative 2 (Option B): Unequal angles with arcCount=1 and arcCount=2 (neither in an equal pair)
    bad_diff_arc = build_diagram_spec(
        alt_text="Triangle with unequal angles drawing 1 arc and 2 arcs.",
        points={
            "A": make_point(*p1, "A", dx=-14.0, dy=12.0),
            "B": make_point(*p2, "B", dx=14.0, dy=12.0),
            "C": make_point(*p3, "C", dx=0.0, dy=-16.0),
        },
        segments=[make_segment("A", "B"), make_segment("B", "C"), make_segment("C", "A")],
        angles=[
            make_angle("A", "B", "C", arc_count=1, label="52°", angle_id="ang_A"),
            make_angle("B", "A", "C", arc_count=2, label="64°", angle_id="ang_B"),
        ],
    )
    diff_arc_errs = validate_unequal_angle_markings(bad_diff_arc)
    assert any("Option B" in e for e in diff_arc_errs)

    # Verify verify_node Guard 2 wrapper surfaces findings
    bad_bundle = GeneratedProblemBundle(
        node_id="gr9_ssg_001",
        cognitive_level=1,
        prompt_sa_latex=r"Find $k$ in $\triangle ABC$.",
        diagram_spec=bad_same_arc,
        canonical_expr_strings=["64"],
    )
    g2_findings = check_geometry_unequal_angle_arcs(bad_bundle, seed=1)
    assert any(f.guard == "geometry_unequal_angle_arcs" for f in g2_findings)


def test_guard3_internal_diagonal_label_placement() -> None:
    """Guard 3: Diagonal labels stay closer to their diagonal than outer edges; drifted labels fail."""
    points = {
        "A": make_point(80.0, 200.0, "A", dx=-16.0, dy=14.0),
        "B": make_point(280.0, 200.0, "B", dx=16.0, dy=14.0),
        "C": make_point(330.0, 70.0, "C", dx=16.0, dy=-14.0),
        "D": make_point(130.0, 70.0, "D", dx=-16.0, dy=-14.0),
        "O": make_point(205.0, 135.0, "O", dx=0.0, dy=-18.0),
    }
    base_outer = [
        make_segment("A", "B", parallel_marks=1),
        make_segment("D", "C", parallel_marks=1),
        make_segment("A", "D", parallel_marks=2),
        make_segment("B", "C", parallel_marks=2),
    ]
    polys = [make_polygon(["A", "B", "C", "D"])]

    # Positive: label on half-diagonal A-O sits 8 px from A-O (well inside polygon, far from outer edges)
    good_diag = build_diagram_spec(
        alt_text="Parallelogram with well-placed half-diagonal label.",
        points=points,
        segments=[
            *base_outer,
            make_segment("A", "O", style="internal", label="2x - 3 cm", label_offset=(6.0, 6.0)),
            make_segment("O", "C", style="internal", label="11 cm", label_offset=(-6.0, -6.0)),
            make_segment("B", "O", style="internal"),
            make_segment("O", "D", style="internal"),
        ],
        polygons=polys,
    )
    assert validate_internal_diagonal_label_placement(good_diag) == []

    # Negative: label on half-diagonal A-O pushed outward onto outer edge A-D
    drifted_diag = build_diagram_spec(
        alt_text="Parallelogram with drifted half-diagonal label closer to outer edge.",
        points=points,
        segments=[
            *base_outer,
            make_segment("A", "O", style="internal", label="2x - 3 cm", label_offset=(-42.0, -30.0)),
            make_segment("O", "C", style="internal", label="11 cm", label_offset=(-6.0, -6.0)),
            make_segment("B", "O", style="internal"),
            make_segment("O", "D", style="internal"),
        ],
        polygons=polys,
    )
    diag_errs = validate_internal_diagonal_label_placement(drifted_diag)
    assert diag_errs
    assert any("A-O" in e and "closer to outer edge" in e for e in diag_errs)

    bad_bundle = GeneratedProblemBundle(
        node_id="gr9_ssg_002",
        cognitive_level=1,
        prompt_sa_latex="In parallelogram $ABCD$, find $x$.",
        diagram_spec=drifted_diag,
        canonical_expr_strings=["7"],
    )
    g3_findings = check_geometry_diagonal_label_placement(bad_bundle, seed=1)
    assert any(f.guard == "geometry_diagonal_label_placement" for f in g3_findings)


def test_guard4_strict_degree_symbol_grading_regression() -> None:
    """Guard 4: Degree-less angle answers fail unless MISSING_DEGREE_SYMBOL returned; lengths & n pass."""
    diagram = _make_option_b_clean_triangle_diagram()

    # Angle SR bundle (e.g. x = 20°)
    angle_bundle = GeneratedProblemBundle(
        node_id="gr9_ssg_001",
        cognitive_level=1,
        task_id="triangle_equilateral_algebra_sr",
        prompt_sa_latex=r"In equilateral $\triangle ABC$, $\angle A = 3x$. Find $x$ with a reason.",
        diagram_spec=diagram,
        statement_reason_spec=StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=["equilateral △", "sum of ∠s in △"],
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=r"$x =$",
                    unit_suffix="°",
                )
            ],
        ),
        ui_input_type="statement_reason_picker",
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON.value,
        canonical_expr_strings=[
            json.dumps([{"row_id": "r1", "statement": "20°", "reason": "equilateral △"}])
        ],
        solution_steps_sa_latex=[r"$3x = 60^\circ$", r"$x = 20^\circ$"],
    )

    # Positive 0: Production grader now enforces strict '°' on angle_bundle -> Guard 4 PASSES!
    assert check_geometry_degree_symbol_grading(angle_bundle, seed=1) == []

    # Direct grader assertions for '°' enforcement (including x = 20° and ∠A = 66°)
    missing_deg_out = grade_submission(
        json.dumps([{"row_id": "r1", "statement": "20", "reason": "equilateral △"}]),
        angle_bundle.canonical_expr_strings,
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON,
        ui_input_type="statement_reason_picker",
        statement_reason_spec=angle_bundle.statement_reason_spec,
    )
    assert missing_deg_out.is_correct is False
    assert missing_deg_out.reason == "MISSING_DEGREE_SYMBOL"
    assert "°" in (missing_deg_out.detail_message or "")

    missing_deg_var_out = grade_submission(
        json.dumps([{"row_id": "r1", "statement": "x = 20", "reason": "equilateral △"}]),
        angle_bundle.canonical_expr_strings,
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON,
        ui_input_type="statement_reason_picker",
        statement_reason_spec=angle_bundle.statement_reason_spec,
    )
    assert missing_deg_var_out.is_correct is False
    assert missing_deg_var_out.reason == "MISSING_DEGREE_SYMBOL"

    ok_deg_var_out = grade_submission(
        json.dumps([{"row_id": "r1", "statement": "x = 20°", "reason": "equilateral △"}]),
        angle_bundle.canonical_expr_strings,
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON,
        ui_input_type="statement_reason_picker",
        statement_reason_spec=angle_bundle.statement_reason_spec,
    )
    assert ok_deg_var_out.is_correct is True
    assert ok_deg_var_out.reason == "MATCH"

    # Angle variable with ∠A = 66° vs missing '°'
    ang_a_target = [json.dumps([{"row_id": "r1", "statement": "∠A = 66°", "reason": "sum of ∠s in △"}])]
    assert (
        grade_geometry_statement_reason(
            json.dumps([{"row_id": "r1", "statement": "∠A = 66", "reason": "sum of ∠s in △"}]),
            ang_a_target,
        ).reason
        == "MISSING_DEGREE_SYMBOL"
    )
    assert (
        grade_geometry_statement_reason(
            json.dumps([{"row_id": "r1", "statement": "∠A = 66°", "reason": "sum of ∠s in △"}]),
            ang_a_target,
        ).is_correct
        is True
    )

    # Negative 1: Lenient mock grader accepting degree-less '20' as CORRECT -> Guard 4 MUST fail!
    def _lenient_grader(*_args, **_kwargs) -> GradingOutcome:
        return GradingOutcome(True, "MATCH")

    lenient_findings = check_geometry_degree_symbol_grading(
        angle_bundle, seed=1, grader_fn=_lenient_grader
    )
    assert any(f.guard == "geometry_degree_symbol_required" for f in lenient_findings)

    # Negative 2: Grader rejects degree-less '20' with wrong reason code -> Guard 4 flags diagnostic mismatch
    def _wrong_code_grader(*_args, **_kwargs) -> GradingOutcome:
        return GradingOutcome(False, "VALUE_MISMATCH", "Wrong value.")

    wrong_code_findings = check_geometry_degree_symbol_grading(
        angle_bundle, seed=1, grader_fn=_wrong_code_grader
    )
    assert any(f.guard == "geometry_degree_symbol_diagnostic" for f in wrong_code_findings)

    # Positive 1: Strict grader returns MISSING_DEGREE_SYMBOL on degree-less angle input -> Guard 4 PASSES
    def _strict_degree_grader(*_args, **_kwargs) -> GradingOutcome:
        return GradingOutcome(
            False, "MISSING_DEGREE_SYMBOL", "Include the degree symbol (°) on angle answers."
        )

    assert (
        check_geometry_degree_symbol_grading(angle_bundle, seed=1, grader_fn=_strict_degree_grader)
        == []
    )

    # Positive 2: Side length (cm) task MUST be excluded from '°' requirement and pass without '°'
    length_bundle = GeneratedProblemBundle(
        node_id="gr9_ssg_002",
        cognitive_level=1,
        task_id="parallelogram_opp_sides_sr",
        prompt_sa_latex=r"In parallelogram $ABCD$, $AB = (2x + 3)\text{ cm}$ and $DC = 17\text{ cm}$. Solve for $x$.",
        diagram_spec=diagram,
        statement_reason_spec=StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=["opp. sides of ∥m", "diags of ∥m bisect"],
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=r"$x =$",
                    unit_suffix=None,
                )
            ],
        ),
        ui_input_type="statement_reason_picker",
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON.value,
        canonical_expr_strings=["7 | opp. sides of ∥m"],
        solution_steps_sa_latex=[r"$2x + 3 = 17$", r"$x = 7$"],
    )
    assert check_geometry_degree_symbol_grading(length_bundle, seed=1) == []

    # Positive 3: Polygon side count (n) MUST be excluded from '°' requirement and pass without '°'
    polygon_n_bundle = GeneratedProblemBundle(
        node_id="gr9_ssg_014",
        cognitive_level=1,
        task_id="polygon_find_n_from_sum_sr",
        prompt_sa_latex=r"The sum of interior angles of a polygon is $900^\circ$. Find the number of sides $n$.",
        diagram_spec=diagram,
        statement_reason_spec=StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=["sum of int. ∠s of n-gon = (n - 2) × 180°"],
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=r"$n =$",
                    unit_suffix=None,
                )
            ],
        ),
        ui_input_type="statement_reason_picker",
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON.value,
        canonical_expr_strings=["7 | sum of int. ∠s of n-gon = (n - 2) × 180°"],
        solution_steps_sa_latex=[r"$(n - 2) \times 180^\circ = 900^\circ$", r"$n = 7$"],
    )
    assert check_geometry_degree_symbol_grading(polygon_n_bundle, seed=1) == []

    # Regression: math_input angle task whose variable is 'm' ($m = 62^\circ$) must NOT be misclassified as metres
    var_m_angle_bundle = GeneratedProblemBundle(
        node_id="gr9_ssg_002",
        cognitive_level=4,
        task_id="kite_diag_perp_triangle_calc",
        prompt_sa_latex=r"In kite $PQRS$, diagonals cross at $T$ and $\angle QPT = 28^\circ$. Find $m = \angle PQT$.",
        diagram_spec=diagram,
        ui_input_type="math_input",
        grading_mode=GradingMode.SYMBOLIC_EXACT.value,
        canonical_expr_strings=["62"],
        solution_steps_sa_latex=[r"$m + 28^\circ = 90^\circ$", r"$m = 62^\circ$"],
    )
    assert check_geometry_degree_symbol_grading(var_m_angle_bundle, seed=1) == []
    assert (
        grade_submission(
            "62",
            ["62"],
            grading_mode=GradingMode.SYMBOLIC_EXACT,
            ui_input_type="math_input",
            task_id="kite_diag_perp_triangle_calc",
        ).reason
        == "MISSING_DEGREE_SYMBOL"
    )
    assert (
        grade_submission(
            "62°",
            ["62"],
            grading_mode=GradingMode.SYMBOLIC_EXACT,
            ui_input_type="math_input",
            task_id="kite_diag_perp_triangle_calc",
        ).is_correct
        is True
    )


def test_guard5_canonical_parallelogram_notation() -> None:
    """Guard 5: Flag primary '∥m' in lesson.md, spec.json, reason_bank, and canonical reasons; allow '∥gram'."""
    # Positive: canonical '∥gram' and parallel lines 'l // m' produce zero errors
    assert (
        lint_blueprint.check_legacy_parallelogram_notation_in_text(
            "Opposite angles are equal: `opp. ∠s of ∥gram` and `alt. ∠s; l // m` ($\\parallel\\text{gram}$).",
            location="lesson.md line 10",
        )
        == []
    )

    # Negative: primary '∥m', '//m', and '\parallel\text{m}' are all caught
    for bad_text in (
        "Opposite angles: `opp. ∠s of ∥m`",
        "Parallelogram ($\\parallel\\text{m}$)",
        "$$2x - 3 = 11 \\quad (\\text{diags of }\\parallel\\text{m bisect})$$",
        "opp. sides of //m",
    ):
        errs = lint_blueprint.check_legacy_parallelogram_notation_in_text(
            bad_text, location="lesson.md line 20"
        )
        assert errs, f"Expected Guard 5 to catch {bad_text!r}"

    # Bundle-level Guard 5 positive vs negative
    diagram = _make_option_b_clean_triangle_diagram()
    clean_bundle = GeneratedProblemBundle(
        node_id="gr9_ssg_002",
        cognitive_level=1,
        prompt_sa_latex=r"In parallelogram $ABCD$, find $x$.",
        diagram_spec=diagram,
        statement_reason_spec=StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=["opp. ∠s of ∥gram", "opp. sides of ∥gram"],
            rows=[StatementReasonRowPrompt(row_id="r1")],
        ),
        ui_input_type="statement_reason_picker",
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON.value,
        canonical_expr_strings=["20° | opp. ∠s of ∥gram"],
        solution_steps_sa_latex=[r"$2x = 40^\circ \quad (\text{opp. }\angle\text{s of }\parallel\text{gram})$"],
    )
    assert check_geometry_parallelogram_notation(clean_bundle, seed=1) == []

    legacy_bundle = GeneratedProblemBundle(
        node_id="gr9_ssg_002",
        cognitive_level=1,
        prompt_sa_latex=r"In parallelogram $ABCD$, find $x$.",
        diagram_spec=diagram,
        statement_reason_spec=StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=["opp. ∠s of ∥m", "diags of ∥m bisect"],
            rows=[StatementReasonRowPrompt(row_id="r1")],
        ),
        ui_input_type="statement_reason_picker",
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON.value,
        canonical_expr_strings=["20 | opp. ∠s of ∥m"],
    )
    g5_findings = check_geometry_parallelogram_notation(legacy_bundle, seed=1)
    assert any(f.guard == "geometry_canonical_parallelogram_notation" for f in g5_findings)

    # Node-level _caps_reasons audit passes with 0 hits now that '∥gram' is canonical
    assert check_caps_reason_bank_parallelogram_notation("gr9_ssg_002") == []


def test_guard6_retry_working_and_multipath_contract() -> None:
    """Guard 6: Verify Retry step-working schema (S1/S2) and multi-path accepted setups/reasons."""
    diagram = _make_option_b_clean_triangle_diagram()

    # Negative: lacks retry working schema (Step 1 equation + reason) and multi-path acceptance metadata
    incomplete_bundle = GeneratedProblemBundle(
        node_id="gr9_ssg_001",
        cognitive_level=3,
        task_id="exterior_angle_find_int_sr",
        prompt_sa_latex=r"In $\triangle PQR$, exterior angle $\angle PRS = 118^\circ$ and $\angle P = 54^\circ$. Find $x$.",
        diagram_spec=diagram,
        statement_reason_spec=StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=["ext. ∠ of △", "sum of ∠s in △", "∠s on a str. line"],
            rows=[StatementReasonRowPrompt(row_id="r1", unit_suffix="°")],
        ),
        ui_input_type="statement_reason_picker",
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON.value,
        canonical_expr_strings=["64° | ext. ∠ of △"],
        solution_steps_sa_latex=[r"$x + 54^\circ = 118^\circ$", r"$x = 118^\circ - 54^\circ$", r"$x = 64^\circ$"],
    )
    g6_findings = check_geometry_retry_and_multipath_contract(incomplete_bundle, seed=1)
    guards_hit = {f.guard for f in g6_findings}
    assert "geometry_retry_working_contract" in guards_hit
    assert "geometry_multipath_reason_contract" in guards_hit

    # Positive: provides explicit retry_working_spec (Step 1 equation + reason + solving step) and accepted_paths
    complete_bundle = incomplete_bundle.model_copy(
        update={
            "seed_parameters": {
                "retry_working_spec": {
                    "steps": [
                        {
                            "equation": "x + 54° = 118°",
                            "require_equation": True,
                            "require_reason": True,
                            "reason": "ext. ∠ of △",
                        },
                        {"equation": "x = 64°", "require_reason": False},
                    ]
                },
                "accepted_paths": [
                    {"reason": "ext. ∠ of △", "setup": "x + 54° = 118°"},
                    {"reason": "∠s on a str. line", "setup": "∠PRQ = 180° - 118°"},
                ],
            }
        }
    )
    assert check_geometry_retry_and_multipath_contract(complete_bundle, seed=1) == []


def test_attempt1_flexible_vs_retry_strict_working_and_multipath_equilateral() -> None:
    """Attempt 1 accepts final answer + any valid multi-path reason; Retry requires equation + reason + solving steps."""
    sr_spec = StatementReasonSpec(
        mode="single_step_reason",
        reason_bank=["equilateral △", "sum of ∠s in △", "ext. ∠ of △", "∠s on a str. line"],
        rows=[
            StatementReasonRowPrompt(
                row_id="r1",
                statement_prefix_latex=r"$x =$",
                unit_suffix="°",
            )
        ],
    )
    accepted_setups = [
        ("2x + 20° = 60°", ["equilateral △"]),
        ("3(2x + 20°) = 180°", ["sum of ∠s in △"]),
    ]
    retry_working_spec = {
        "steps": [
            {
                "row_id": "s1",
                "equation": "2x + 20° = 60°",
                "require_equation": True,
                "require_reason": True,
                "reason": "equilateral △",
            },
            {
                "row_id": "s2",
                "equation": "2x = 40°",
                "require_reason": False,
            },
            {
                "row_id": "s3",
                "equation": "x = 20°",
                "require_reason": False,
                "unit_suffix": "°",
            },
        ]
    }
    target = [json.dumps([{"row_id": "r1", "statement": "20°", "reason": "equilateral △"}])]

    # 1. Attempt 1 (S0_ACTIVE): final answer with '°' + either valid multi-path reason -> CORRECT immediately
    for valid_reason in ("equilateral △", "sum of ∠s in △"):
        out_a1 = grade_submission(
            json.dumps([{"row_id": "r1", "statement": "20°", "reason": valid_reason}]),
            target,
            grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON,
            ui_input_type="statement_reason_picker",
            statement_reason_spec=sr_spec,
            accepted_setups=accepted_setups,
            fsm_state="S0_ACTIVE",
            retry_working_spec=retry_working_spec,
        )
        assert out_a1.is_correct is True, f"Attempt 1 failed for valid reason {valid_reason!r}: {out_a1}"

    # Attempt 1 omitting '°' -> MISSING_DEGREE_SYMBOL
    out_a1_no_deg = grade_submission(
        json.dumps([{"row_id": "r1", "statement": "20", "reason": "sum of ∠s in △"}]),
        target,
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON,
        ui_input_type="statement_reason_picker",
        statement_reason_spec=sr_spec,
        accepted_setups=accepted_setups,
        fsm_state="S0_ACTIVE",
        retry_working_spec=retry_working_spec,
    )
    assert out_a1_no_deg.is_correct is False
    assert out_a1_no_deg.reason == "MISSING_DEGREE_SYMBOL"

    # 2. Retry (S1_SOCRATIC_RETRY): bare final answer without working steps -> WORKING_STEPS_REQUIRED
    out_retry_bare = grade_submission(
        json.dumps([{"row_id": "r1", "statement": "20°", "reason": "equilateral △"}]),
        target,
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON,
        ui_input_type="statement_reason_picker",
        statement_reason_spec=sr_spec,
        accepted_setups=accepted_setups,
        fsm_state="S1_SOCRATIC_RETRY",
        retry_working_spec=retry_working_spec,
    )
    assert out_retry_bare.is_correct is False
    assert out_retry_bare.reason == "WORKING_STEPS_REQUIRED"

    # 3. Retry Path 1: '2x + 20° = 60°' with 'equilateral △' -> '2x = 40°' -> 'x = 20°' => MATCH
    retry_path1 = json.dumps(
        [
            {"row_id": "s1", "statement": "2x + 20° = 60°", "reason": "equilateral △"},
            {"row_id": "s2", "statement": "2x = 40°", "reason": ""},
            {"row_id": "s3", "statement": "x = 20°", "reason": ""},
        ]
    )
    out_p1 = grade_submission(
        retry_path1,
        target,
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON,
        ui_input_type="statement_reason_picker",
        statement_reason_spec=sr_spec,
        accepted_setups=accepted_setups,
        fsm_state="S1_SOCRATIC_RETRY",
        retry_working_spec=retry_working_spec,
    )
    assert out_p1.is_correct is True, f"Retry Path 1 failed: {out_p1}"

    # 4. Retry Path 2: '3(2x + 20°) = 180°' with 'sum of ∠s in △' -> '6x + 60° = 180°' -> 'x = 20°' => MATCH
    retry_path2 = json.dumps(
        [
            {"row_id": "s1", "statement": "3(2x + 20°) = 180°", "reason": "sum of ∠s in △"},
            {"row_id": "s2", "statement": "6x + 60° = 180°", "reason": ""},
            {"row_id": "s3", "statement": "x = 20°", "reason": ""},
        ]
    )
    out_p2 = grade_submission(
        retry_path2,
        target,
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON,
        ui_input_type="statement_reason_picker",
        statement_reason_spec=sr_spec,
        accepted_setups=accepted_setups,
        fsm_state="S2_SOCRATIC_GUIDED",
        retry_working_spec=retry_working_spec,
    )
    assert out_p2.is_correct is True, f"Retry Path 2 failed: {out_p2}"

    # 5. Retry mismatched equation & reason ('2x + 20° = 60°' paired with 'sum of ∠s in △') -> REASON_MISMATCH
    retry_mismatch = json.dumps(
        [
            {"row_id": "s1", "statement": "2x + 20° = 60°", "reason": "sum of ∠s in △"},
            {"row_id": "s2", "statement": "x = 20°", "reason": ""},
        ]
    )
    out_mm = grade_submission(
        retry_mismatch,
        target,
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON,
        ui_input_type="statement_reason_picker",
        statement_reason_spec=sr_spec,
        accepted_setups=accepted_setups,
        fsm_state="S1_SOCRATIC_RETRY",
        retry_working_spec=retry_working_spec,
    )
    assert out_mm.is_correct is False
    assert out_mm.reason == "REASON_MISMATCH"

    # 6. Retry final step missing '°' -> MISSING_DEGREE_SYMBOL
    retry_no_deg = "2x + 20° = 60° | equilateral △\n2x = 40\nx = 20"
    out_rnd = grade_submission(
        retry_no_deg,
        target,
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON,
        ui_input_type="statement_reason_picker",
        statement_reason_spec=sr_spec,
        accepted_setups=accepted_setups,
        fsm_state="S1_SOCRATIC_RETRY",
        retry_working_spec=retry_working_spec,
    )
    assert out_rnd.is_correct is False
    assert out_rnd.reason == "MISSING_DEGREE_SYMBOL"

    # 7. Client-safe retry prompt exposes step structure without leaking canonical equations/answers
    client_prompt = build_client_safe_retry_working_prompt(retry_working_spec, sr_spec)
    assert client_prompt is not None
    assert client_prompt["mode"] == "retry_guided_working"
    assert len(client_prompt["steps"]) == 3
    assert client_prompt["steps"][0]["require_equation"] is True
    assert client_prompt["steps"][0]["require_reason"] is True
    assert "equation" not in client_prompt["steps"][0]
    assert "reason" not in client_prompt["steps"][0]
    assert "20°" not in json.dumps(client_prompt)


def test_quadrilateral_family_tree_spec_valid_for_lesson_markdown() -> None:
    """Quadrilateral Family Tree / Ladder helper builds a clean DiagramSpec v1.0 valid under strict audit & linter."""
    spec = build_quadrilateral_family_tree_spec()
    assert validate_diagram_spec(spec, strict_audit=True) == []
    raw_json = json.dumps(spec, ensure_ascii=False)
    assert (
        lint_blueprint._validate_inline_geometry_diagram_block(
            raw_json, section_label="Core Rules", start_line=1
        )
        == []
    )
    labels = {pt["label"] for pt in spec["points"].values() if pt.get("label")}
    assert labels == {
        "Quadrilateral",
        "Trapezium",
        "Parallelogram",
        "Kite",
        "Rectangle",
        "Rhombus",
        "Square",
    }


# ---------------------------------------------------------------------------
# 6. Hardened Retry Working Grading (S1_SOCRATIC_RETRY / S2_SOCRATIC_GUIDED)
# ---------------------------------------------------------------------------


def test_retry_working_messy_but_valid_grade9_workbook_forms() -> None:
    """Realistic Grade 9 workbook working passes cleanly on S1/S2 Retry without false negatives."""
    sr_spec = StatementReasonSpec(
        mode="single_step_reason",
        reason_bank=["equilateral △", "sum of ∠s in △", "ext. ∠ of △"],
        rows=[
            StatementReasonRowPrompt(
                row_id="r1",
                statement_prefix_latex=r"$x =$",
                unit_suffix="°",
            )
        ],
    )
    accepted_setups = [
        ("2x + 20° = 60°", ["equilateral △"]),
        ("3(2x + 20°) = 180°", ["sum of ∠s in △"]),
    ]
    retry_spec = {
        "steps": [
            {
                "row_id": "s1",
                "equation": "2x + 20° = 60°",
                "require_equation": True,
                "require_reason": True,
                "reason": "equilateral △",
            },
            {"row_id": "s2", "equation": "2x = 40°", "require_reason": False},
            {
                "row_id": "s3",
                "equation": "x = 20°",
                "require_reason": False,
                "unit_suffix": "°",
            },
        ]
    }
    target = [json.dumps([{"row_id": "r1", "statement": "20°", "reason": "equilateral △"}])]

    valid_cases: list[tuple[str, str, str]] = [
        (
            "omit_degree_on_intermediate_lines",
            "S1_SOCRATIC_RETRY",
            "2x + 20 = 60 | equilateral △\n2x = 40\nx = 20°",
        ),
        (
            "combine_algebraic_steps_two_lines",
            "S1_SOCRATIC_RETRY",
            "2x + 20 = 60 | equilateral △\nx = 20°",
        ),
        (
            "combine_steps_json_with_blank_middle_slot",
            "S1_SOCRATIC_RETRY",
            json.dumps(
                [
                    {"row_id": "s1", "statement": "2x + 20 = 60", "reason": "equilateral △"},
                    {"row_id": "s2", "statement": "", "reason": ""},
                    {"row_id": "s3", "statement": "x = 20°", "reason": ""},
                ]
            ),
        ),
        (
            "combine_steps_json_with_blank_trailing_slot",
            "S2_SOCRATIC_GUIDED",
            json.dumps(
                [
                    {"row_id": "s1", "statement": "2x + 20 = 60", "reason": "equilateral △"},
                    {"row_id": "s2", "statement": "x = 20°", "reason": ""},
                    {"row_id": "s3", "statement": "", "reason": ""},
                ]
            ),
        ),
        (
            "extra_valid_simplification_and_unicode_div",
            "S1_SOCRATIC_RETRY",
            "2x + 20 = 60 | equilateral △\n2x = 60 − 20\n2x = 40\nx = 40 ÷ 2\nx = 20°",
        ),
        (
            "swapped_lhs_rhs_every_step",
            "S2_SOCRATIC_GUIDED",
            "60 = 2x + 20 | equilateral △\n60° - 20° = 2x\n40 = 2x\n20° = x",
        ),
        (
            "commuted_terms_step1",
            "S1_SOCRATIC_RETRY",
            "20 + 2x = 60 | equilateral △\n2x = 40\n20°",
        ),
    ]

    for label, fsm, payload in valid_cases:
        out = grade_submission(
            payload,
            target,
            grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON,
            ui_input_type="statement_reason_picker",
            statement_reason_spec=sr_spec,
            accepted_setups=accepted_setups,
            fsm_state=fsm,
            retry_working_spec=retry_spec,
        )
        assert out.is_correct is True, f"{label} failed: {out}"
        assert out.reason == "MATCH"

    # Swapped LHS/RHS with variable 'm' must NOT strip 'm' as metres ('10 = 2m' stays '10 = 2m')
    side_m_retry = {
        "steps": [
            {
                "row_id": "s1",
                "equation": "2m + 2 = 12",
                "require_equation": True,
                "require_reason": True,
                "reason": "sides opp. equal ∠s",
            },
            {"row_id": "s2", "equation": "2m = 10", "require_reason": False},
            {"row_id": "s3", "equation": "m = 5", "require_reason": False, "unit_suffix": "cm"},
        ]
    }
    out_m = grade_submission(
        "12 = 2 + 2m | sides opp. equal ∠s\n10 = 2m\n5 = m",
        ["5 | sides opp. equal ∠s"],
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON,
        ui_input_type="statement_reason_picker",
        fsm_state="S1_SOCRATIC_RETRY",
        retry_working_spec=side_m_retry,
    )
    assert out_m.is_correct is True, f"Swapped variable 'm' retry failed: {out_m}"

    # Swapped angle symbol assignment ('66° = ∠A') and angle intermediate step ('180° - 114° = ∠A')
    angle_lhs_retry = {
        "steps": [
            {
                "row_id": "s1",
                "equation": "∠A = 180° - 44° - 70°",
                "require_equation": True,
                "require_reason": True,
                "reason": "sum of ∠s in △",
            },
            {"row_id": "s2", "equation": "∠A = 180° - 114°", "require_reason": False},
            {"row_id": "s3", "equation": "∠A = 66°", "require_reason": False, "unit_suffix": "°"},
        ]
    }
    out_ang = grade_submission(
        "180 - 44 - 70 = ∠A | sum of ∠s in △\n180 - 114 = ∠A\n66° = ∠A",
        ["∠A = 66° | sum of ∠s in △"],
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON,
        ui_input_type="statement_reason_picker",
        fsm_state="S2_SOCRATIC_GUIDED",
        retry_working_spec=angle_lhs_retry,
    )
    assert out_ang.is_correct is True, f"Swapped ∠A retry failed: {out_ang}"


def test_retry_working_pythagoras_unicode_and_numeric_rounded_enforcement() -> None:
    """Retry enforces structured working on numeric_rounded Pythagoras tasks and accepts Unicode ²/√."""
    pyth_retry = {
        "steps": [
            {
                "row_id": "s1",
                "equation": "x^2 = 7^2 + 10^2",
                "require_equation": True,
                "require_reason": True,
                "reason": "Pythagoras",
            },
            {"row_id": "s2", "equation": "x^2 = 149", "require_reason": False},
            {"row_id": "s3", "equation": "x = 12,21", "require_reason": False, "unit_suffix": "cm"},
        ]
    }
    accepted = [
        {"equation": "x^2 = 7^2 + 10^2", "reasons": ["Pythagoras"]},
        {"equation": "7^2 + 10^2 = x^2", "reasons": ["Pythagoras"]},
    ]
    rounding = {"decimal_places": 2, "tolerance": 0.01}

    # Bare final answer on Retry -> WORKING_STEPS_REQUIRED
    out_bare = grade_submission(
        "12,21",
        ["12,21"],
        grading_mode=GradingMode.NUMERIC_ROUNDED,
        ui_input_type="math_input",
        rounding=rounding,
        seed_parameters={"require_degree_symbol": False},
        accepted_setups=accepted,
        fsm_state="S1_SOCRATIC_RETRY",
        retry_working_spec=pyth_retry,
    )
    assert out_bare.is_correct is False
    assert out_bare.reason == "WORKING_STEPS_REQUIRED"

    # Messy-but-valid Unicode ² + commuted squares + intermediate x = √149 -> MATCH
    out_ok = grade_submission(
        "10² + 7² = x² | Pythagoras\nx² = 49 + 100\nx = √149\nx = 12,21 cm",
        ["12,21"],
        grading_mode=GradingMode.NUMERIC_ROUNDED,
        ui_input_type="math_input",
        rounding=rounding,
        seed_parameters={"require_degree_symbol": False},
        accepted_setups=accepted,
        fsm_state="S1_SOCRATIC_RETRY",
        retry_working_spec=pyth_retry,
    )
    assert out_ok.is_correct is True, f"Pythagoras numeric_rounded retry failed: {out_ok}"


def test_retry_working_rejects_bare_answers_step1_shortcuts_and_missing_degrees() -> None:
    """Retry strictly rejects bare final answers, Step 1 numeric shortcuts, bad algebra, and missing °."""
    tri_sr_spec = StatementReasonSpec(
        mode="single_step_reason",
        reason_bank=["sum of ∠s in △", "ext. ∠ of △", "∠s on a str. line"],
        rows=[StatementReasonRowPrompt(row_id="r1", statement_prefix_latex=r"$y =$", unit_suffix="°")],
    )
    tri_retry = {
        "steps": [
            {
                "row_id": "s1",
                "equation": "y + 44° + 70° = 180°",
                "require_equation": True,
                "require_reason": True,
                "reason": "sum of ∠s in △",
            },
            {"row_id": "s2", "equation": "y + 114° = 180°", "require_reason": False},
            {"row_id": "s3", "equation": "y = 66°", "require_reason": False, "unit_suffix": "°"},
        ]
    }
    tri_target = ["66° | sum of ∠s in △"]

    # 1. Bare final answer on S1 and S2 -> WORKING_STEPS_REQUIRED
    for fsm in ("S1_SOCRATIC_RETRY", "S2_SOCRATIC_GUIDED"):
        out_bare = grade_submission(
            "66° | sum of ∠s in △",
            tri_target,
            grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON,
            ui_input_type="statement_reason_picker",
            statement_reason_spec=tri_sr_spec,
            fsm_state=fsm,
            retry_working_spec=tri_retry,
        )
        assert out_bare.is_correct is False
        assert out_bare.reason == "WORKING_STEPS_REQUIRED"

    # 2. Blank s1/s2 with only final answer in s3 -> WORKING_STEPS_REQUIRED
    out_only_s3 = grade_submission(
        json.dumps(
            [
                {"row_id": "s1", "statement": "", "reason": ""},
                {"row_id": "s2", "statement": "", "reason": ""},
                {"row_id": "s3", "statement": "y = 66°", "reason": ""},
            ]
        ),
        tri_target,
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON,
        ui_input_type="statement_reason_picker",
        statement_reason_spec=tri_sr_spec,
        fsm_state="S1_SOCRATIC_RETRY",
        retry_working_spec=tri_retry,
    )
    assert out_only_s3.is_correct is False
    assert out_only_s3.reason == "WORKING_STEPS_REQUIRED"

    # 3. Bare numeric shortcut 'y = 66°' as Step 1 when a setup equation is required -> WORKING_STEPS_REQUIRED
    out_shortcut = grade_submission(
        "y = 66° | sum of ∠s in △\ny = 66°",
        tri_target,
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON,
        ui_input_type="statement_reason_picker",
        statement_reason_spec=tri_sr_spec,
        fsm_state="S1_SOCRATIC_RETRY",
        retry_working_spec=tri_retry,
    )
    assert out_shortcut.is_correct is False
    assert out_shortcut.reason == "WORKING_STEPS_REQUIRED"

    # 4. Valid setup + valid intermediate without °, but missing ° on final line -> MISSING_DEGREE_SYMBOL
    out_no_deg = grade_submission(
        "44 + 70 + y = 180 | sum of ∠s in △\ny = 180 - 114\ny = 66",
        tri_target,
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON,
        ui_input_type="statement_reason_picker",
        statement_reason_spec=tri_sr_spec,
        fsm_state="S2_SOCRATIC_GUIDED",
        retry_working_spec=tri_retry,
    )
    assert out_no_deg.is_correct is False
    assert out_no_deg.reason == "MISSING_DEGREE_SYMBOL"

    # 5. Wrong intermediate arithmetic -> STATEMENT_MISMATCH
    out_bad_mid = grade_submission(
        "y + 44 + 70 = 180 | sum of ∠s in △\ny + 124 = 180\ny = 66°",
        tri_target,
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON,
        ui_input_type="statement_reason_picker",
        statement_reason_spec=tri_sr_spec,
        fsm_state="S1_SOCRATIC_RETRY",
        retry_working_spec=tri_retry,
    )
    assert out_bad_mid.is_correct is False
    assert out_bad_mid.reason == "STATEMENT_MISMATCH"


def test_math_input_angle_degree_parsing_without_seed_parameters() -> None:
    """math_input angle grading accepts '68°' / '68^\\circ' and rejects bare '68' with MISSING_DEGREE_SYMBOL even when seed_parameters is omitted."""
    # 1. Canonical target includes '°': works cleanly with neither seed_parameters nor task_id
    for valid_input in ("68°", r"68^\circ", r"68^{\circ}", r"$68^\circ$", "x = 68°", "68° = ∠FEG"):
        out_ok = grade_submission(
            valid_input,
            ["68°"],
            grading_mode=GradingMode.SYMBOLIC_EXACT,
            ui_input_type="math_input",
        )
        assert out_ok.is_correct is True, f"Failed for {valid_input!r}: {out_ok}"
        assert out_ok.reason == "MATCH"

    out_bare = grade_submission(
        "68",
        ["68°"],
        grading_mode=GradingMode.SYMBOLIC_EXACT,
        ui_input_type="math_input",
    )
    assert out_bare.is_correct is False
    assert out_bare.reason == "MISSING_DEGREE_SYMBOL"

    # 2. All Wave 5 math_input angle task_ids parse '°' and enforce MISSING_DEGREE_SYMBOL without seed_parameters
    for tid in (
        "complementary_right_angle_algebraic_calc",
        "parallel_triangle_between_calc",
        "parallel_zigzag_crook_calc",
        "triangle_isosceles_find_base_calc",
        "kite_diag_perp_triangle_calc",
        "kite_full_quad_angle_calc",
    ):
        assert (
            grade_submission(
                "68°",
                ["68°"],
                grading_mode=GradingMode.SYMBOLIC_EXACT,
                ui_input_type="math_input",
                task_id=tid,
            ).is_correct
            is True
        )
        assert (
            grade_submission(
                r"68^\circ",
                ["68"],
                grading_mode=GradingMode.SYMBOLIC_EXACT,
                ui_input_type="math_input",
                task_id=tid,
            ).is_correct
            is True
        )
        out_missing = grade_submission(
            "68",
            ["68°"],
            grading_mode=GradingMode.SYMBOLIC_EXACT,
            ui_input_type="math_input",
            task_id=tid,
        )
        assert out_missing.is_correct is False
        assert out_missing.reason == "MISSING_DEGREE_SYMBOL"


# ---------------------------------------------------------------------------
# 6. Phase 4 Guard 7: Mandatory SA CAPS Reason on All Geometry Calculations
# ---------------------------------------------------------------------------


def test_guard7_mandatory_geometry_reason_contract_positive_and_negative() -> None:
    """Guard 7 enforces statement_reason_picker + statement_reason_spec + retry_working_spec on all geometry calculation tasks."""
    # 1. No-op on non-geometry nodes
    non_geom = GeneratedProblemBundle(
        node_id="gr9_alg_001",
        cognitive_level=1,
        prompt_sa_latex="Simplify $2x + 3x$.",
        ui_input_type="math_input",
        grading_mode=GradingMode.SYMBOLIC_EXACT.value,
        canonical_expr_strings=["5x"],
    )
    assert check_geometry_mandatory_reason_contract(non_geom, seed=1) == []

    # 2. Exempts single_select_mcq non-calculation geometry tasks
    diagram = _make_option_b_clean_triangle_diagram()
    mcq_geom = GeneratedProblemBundle(
        node_id="gr9_ssg_001",
        cognitive_level=1,
        prompt_sa_latex=r"Classify $\triangle ABC$.",
        diagram_spec=diagram,
        ui_input_type="single_select_mcq",
        grading_mode=GradingMode.SYMBOLIC_EXACT.value,
        canonical_expr_strings=["Isosceles and acute-angled triangle"],
    )
    assert check_geometry_mandatory_reason_contract(mcq_geom, seed=1) == []

    # 3. Passes on fully compliant Wave 5A / 5B statement_reason_picker bundle
    retry_spec = {
        "steps": [
            {
                "row_id": "s1",
                "label": "Geometric Equation & Reason",
                "equation": "k + 52° + 64° = 180°",
                "require_equation": True,
                "require_reason": True,
                "reason": "sum of ∠s in △",
            },
            {
                "row_id": "s2",
                "label": "Final Answer",
                "equation": "k = 64°",
                "require_equation": False,
                "require_reason": False,
                "unit_suffix": "°",
            },
        ]
    }
    sr_spec = StatementReasonSpec(
        mode="single_step_reason",
        reason_bank=["sum of ∠s in △", "ext. ∠ of △", "∠s on a str. line"],
        rows=[StatementReasonRowPrompt(row_id="r1", statement_prefix_latex=r"$k =$", unit_suffix="°")],
        retry_working_spec=retry_spec,
    )
    valid_bundle = GeneratedProblemBundle(
        node_id="gr9_ssg_003",
        task_id="congruency_deduce_angle_sr",
        cognitive_level=2,
        prompt_sa_latex=r"Find $k$ and select the SA CAPS reason.",
        diagram_spec=diagram,
        statement_reason_spec=sr_spec,
        retry_working_spec=retry_spec,
        ui_input_type="statement_reason_picker",
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON.value,
        canonical_expr_strings=["64° | sum of ∠s in △"],
    )
    assert check_geometry_mandatory_reason_contract(valid_bundle, seed=1) == []

    # 4. Flags math_input / numeric_rounded geometry calculation tasks (including Wave 5B gr9_ssg_003/004)
    for bad_node, bad_mode in (
        ("gr9_ssg_003", GradingMode.SYMBOLIC_EXACT.value),
        ("gr9_ssg_004", GradingMode.NUMERIC_ROUNDED.value),
    ):
        bad_calc = GeneratedProblemBundle(
            node_id=bad_node,
            task_id="missing_reason_calc",
            cognitive_level=3,
            prompt_sa_latex=r"Calculate $k$.",
            diagram_spec=diagram,
            ui_input_type="math_input",
            grading_mode=bad_mode,
            canonical_expr_strings=["64°"],
        )
        findings = check_geometry_mandatory_reason_contract(bad_calc, seed=2)
        guards = {f.guard for f in findings}
        assert "geometry_mandatory_reason_ui_type" in guards
        assert "geometry_mandatory_reason_spec" in guards
        assert "geometry_mandatory_retry_working_spec" in guards


def test_phase4_converted_geometry_calc_tasks_attempt1_and_retry() -> None:
    """All 8 converted Wave 5A calculation tasks use statement_reason_picker and grade cleanly on Attempt 1 & Retry."""
    from app.generators.grading import parse_statement_reason_rows
    from app.generators.registry import generate_problem_for_node

    converted_targets: list[tuple[str, str, tuple[int, ...], bool]] = [
        ("gr9_ssg_008", "complementary_right_angle_algebraic_calc", (4,), True),
        ("gr9_ssg_009", "parallel_triangle_between_calc", (2,), True),
        ("gr9_ssg_009", "parallel_zigzag_crook_calc", (4,), True),
        ("gr9_ssg_001", "triangle_isosceles_find_base_calc", (4,), True),
        ("gr9_ssg_005", "pythagoras_hypotenuse_decimal_calc", (2,), False),
        ("gr9_ssg_005", "pythagoras_shorter_side_decimal_calc", (3,), False),
        ("gr9_ssg_002", "kite_diag_perp_triangle_calc", (4,), True),
        ("gr9_ssg_002", "kite_full_quad_angle_calc", (4,), True),
    ]

    for node_id, task_id, kps, is_angle in converted_targets:
        node = SimpleNamespace(id=node_id)
        found = None
        for kp in kps:
            for seed in range(1, 30):
                cand = generate_problem_for_node(node, cognitive_level=kp, seed=seed)
                if cand.task_id == task_id:
                    found = cand
                    break
            if found is not None:
                break
        assert found is not None, f"Could not generate {node_id}/{task_id}"
        assert found.ui_input_type == "statement_reason_picker"
        assert found.grading_mode == GradingMode.GEOMETRY_STATEMENT_REASON.value
        assert found.statement_reason_spec is not None
        assert found.retry_working_spec is not None
        assert check_geometry_mandatory_reason_contract(found, seed=1) == []

        canon_rows = parse_statement_reason_rows(found.canonical_expr_strings)
        assert canon_rows is not None and len(canon_rows) == 1
        exp_stmt = canon_rows[0]["statement"]
        exp_reason = canon_rows[0]["reason"]

        # Attempt 1: Canonical statement + reason passes
        out_a1 = grade_submission(
            json.dumps([{"row_id": "r1", "statement": exp_stmt, "reason": exp_reason}]),
            found.canonical_expr_strings,
            grading_mode=found.grading_mode,
            rounding=found.rounding,
            ui_input_type=found.ui_input_type,
            task_id=found.task_id,
            seed_parameters=found.seed_parameters,
            statement_reason_spec=found.statement_reason_spec,
            accepted_setups=found.accepted_setups,
            accepted_reasons=found.accepted_reasons,
            fsm_state="S0_ACTIVE",
        )
        assert out_a1.is_correct is True, f"{node_id}/{task_id} Attempt 1 failed: {out_a1}"

        # Attempt 1: Every declared accepted_reason is accepted for multi-step chains
        for alt_reason in (found.accepted_reasons or []):
            out_alt = grade_submission(
                json.dumps([{"row_id": "r1", "statement": exp_stmt, "reason": alt_reason}]),
                found.canonical_expr_strings,
                grading_mode=found.grading_mode,
                rounding=found.rounding,
                ui_input_type=found.ui_input_type,
                task_id=found.task_id,
                seed_parameters=found.seed_parameters,
                statement_reason_spec=found.statement_reason_spec,
                accepted_setups=found.accepted_setups,
                accepted_reasons=found.accepted_reasons,
                fsm_state="S0_ACTIVE",
            )
            assert out_alt.is_correct is True, f"{node_id}/{task_id} accepted_reason={alt_reason!r} failed: {out_alt}"

        # Attempt 1: Wrong reason fails with REASON_MISMATCH
        bank = found.statement_reason_spec.reason_bank
        accepted_set = list(found.accepted_reasons or [exp_reason])
        wrong_reason = next(
            r for r in bank if not any(reasons_equivalent(r, acc) for acc in accepted_set)
        )
        out_wr = grade_submission(
            json.dumps([{"row_id": "r1", "statement": exp_stmt, "reason": wrong_reason}]),
            found.canonical_expr_strings,
            grading_mode=found.grading_mode,
            rounding=found.rounding,
            ui_input_type=found.ui_input_type,
            task_id=found.task_id,
            seed_parameters=found.seed_parameters,
            statement_reason_spec=found.statement_reason_spec,
            accepted_setups=found.accepted_setups,
            accepted_reasons=found.accepted_reasons,
            fsm_state="S0_ACTIVE",
        )
        assert out_wr.is_correct is False
        assert out_wr.reason == "REASON_MISMATCH"

        # Attempt 1: Missing '°' on angle tasks returns MISSING_DEGREE_SYMBOL
        if is_angle:
            out_no_deg = grade_submission(
                json.dumps([{"row_id": "r1", "statement": exp_stmt.replace("°", ""), "reason": exp_reason}]),
                found.canonical_expr_strings,
                grading_mode=found.grading_mode,
                rounding=found.rounding,
                ui_input_type=found.ui_input_type,
                task_id=found.task_id,
                seed_parameters=found.seed_parameters,
                statement_reason_spec=found.statement_reason_spec,
                accepted_setups=found.accepted_setups,
                accepted_reasons=found.accepted_reasons,
                fsm_state="S0_ACTIVE",
            )
            assert out_no_deg.is_correct is False
            assert out_no_deg.reason == "MISSING_DEGREE_SYMBOL"

        # Retry: Bare answer returns WORKING_STEPS_REQUIRED
        out_retry_bare = grade_submission(
            json.dumps([{"row_id": "r1", "statement": exp_stmt, "reason": exp_reason}]),
            found.canonical_expr_strings,
            grading_mode=found.grading_mode,
            rounding=found.rounding,
            ui_input_type=found.ui_input_type,
            task_id=found.task_id,
            seed_parameters=found.seed_parameters,
            statement_reason_spec=found.statement_reason_spec,
            accepted_setups=found.accepted_setups,
            accepted_reasons=found.accepted_reasons,
            fsm_state="S1_SOCRATIC_RETRY",
            retry_working_spec=found.retry_working_spec,
        )
        assert out_retry_bare.is_correct is False
        assert out_retry_bare.reason == "WORKING_STEPS_REQUIRED"

        # Retry: Full guided working passes
        steps_cfg = found.retry_working_spec["steps"]
        retry_rows = [
            {
                "row_id": st["row_id"],
                "statement": st["equation"],
                "reason": st.get("reason", "") if idx == 0 else "",
            }
            for idx, st in enumerate(steps_cfg)
        ]
        out_retry_ok = grade_submission(
            json.dumps(retry_rows),
            found.canonical_expr_strings,
            grading_mode=found.grading_mode,
            rounding=found.rounding,
            ui_input_type=found.ui_input_type,
            task_id=found.task_id,
            seed_parameters=found.seed_parameters,
            statement_reason_spec=found.statement_reason_spec,
            accepted_setups=found.accepted_setups,
            accepted_reasons=found.accepted_reasons,
            fsm_state="S1_SOCRATIC_RETRY",
            retry_working_spec=found.retry_working_spec,
        )
        assert out_retry_ok.is_correct is True, f"{node_id}/{task_id} Retry failed: {out_retry_ok}"


def test_phase4_pythagoras_decimal_rounding_inside_statement_reason() -> None:
    """Decimal Pythagoras tasks preserve ROUND_HALF_UP tolerance inside statement_reason on Attempt 1 and Retry."""
    from app.generators.registry import generate_problem_for_node

    node = SimpleNamespace(id="gr9_ssg_005")
    for task_id, kp in (
        ("pythagoras_hypotenuse_decimal_calc", 2),
        ("pythagoras_shorter_side_decimal_calc", 3),
    ):
        bundle = None
        for seed in range(1, 20):
            cand = generate_problem_for_node(node, cognitive_level=kp, seed=seed)
            if cand.task_id == task_id:
                bundle = cand
                break
        assert bundle is not None
        assert bundle.rounding == {"decimals": 2, "tolerance": 0.01}
        ans_float = float(bundle.seed_parameters["ans_float"])
        ans_sa = str(bundle.seed_parameters["ans_sa"])
        ans_dot = ans_sa.replace(",", ".")
        within_tol = f"{ans_float + 0.01:.2f}".replace(".", ",")
        outside_tol = f"{ans_float + 0.05:.2f}".replace(".", ",")
        radicand = int(bundle.seed_parameters.get("sum_sq") or bundle.seed_parameters.get("diff_sq"))

        for valid_stmt in (ans_sa, f"{ans_sa} {bundle.seed_parameters['unit']}", within_tol):
            out = grade_submission(
                json.dumps([{"row_id": "r1", "statement": valid_stmt, "reason": "Pythagoras"}]),
                bundle.canonical_expr_strings,
                grading_mode=bundle.grading_mode,
                rounding=bundle.rounding,
                ui_input_type=bundle.ui_input_type,
                task_id=bundle.task_id,
                seed_parameters=bundle.seed_parameters,
                statement_reason_spec=bundle.statement_reason_spec,
                fsm_state="S0_ACTIVE",
            )
            assert out.is_correct is True, f"{task_id} failed for {valid_stmt!r}: {out}"

        # Anglo decimal point triggers FORMAT_INTERCEPT with SA decimal-comma reminder
        out_dot = grade_submission(
            json.dumps([{"row_id": "r1", "statement": ans_dot, "reason": "Pythagoras"}]),
            bundle.canonical_expr_strings,
            grading_mode=bundle.grading_mode,
            rounding=bundle.rounding,
            ui_input_type=bundle.ui_input_type,
            task_id=bundle.task_id,
            seed_parameters=bundle.seed_parameters,
            statement_reason_spec=bundle.statement_reason_spec,
            fsm_state="S0_ACTIVE",
        )
        assert out_dot.is_correct is False
        assert out_dot.reason == "FORMAT_INTERCEPT"
        assert "decimal comma" in (out_dot.detail_message or "").lower()

        # Outside tolerance rejected
        out_far = grade_submission(
            json.dumps([{"row_id": "r1", "statement": outside_tol, "reason": "Pythagoras"}]),
            bundle.canonical_expr_strings,
            grading_mode=bundle.grading_mode,
            rounding=bundle.rounding,
            ui_input_type=bundle.ui_input_type,
            task_id=bundle.task_id,
            seed_parameters=bundle.seed_parameters,
            statement_reason_spec=bundle.statement_reason_spec,
            fsm_state="S0_ACTIVE",
        )
        assert out_far.is_correct is False
        assert out_far.reason == "STATEMENT_MISMATCH"

        # Unevaluated surd rejected when 2 d.p. decimal is requested
        out_surd = grade_submission(
            json.dumps([{"row_id": "r1", "statement": f"sqrt({radicand})", "reason": "Pythagoras"}]),
            bundle.canonical_expr_strings,
            grading_mode=bundle.grading_mode,
            rounding=bundle.rounding,
            ui_input_type=bundle.ui_input_type,
            task_id=bundle.task_id,
            seed_parameters=bundle.seed_parameters,
            statement_reason_spec=bundle.statement_reason_spec,
            fsm_state="S0_ACTIVE",
        )
        assert out_surd.is_correct is False
        assert out_surd.reason == "STATEMENT_MISMATCH"

        # Retry accepts rounded value within tolerance on Final Step
        steps_cfg = bundle.retry_working_spec["steps"]
        retry_tol_rows = [
            {"row_id": steps_cfg[0]["row_id"], "statement": steps_cfg[0]["equation"], "reason": "Pythagoras"},
            {"row_id": steps_cfg[1]["row_id"], "statement": steps_cfg[1]["equation"], "reason": ""},
            {"row_id": steps_cfg[2]["row_id"], "statement": within_tol, "reason": ""},
        ]
        out_retry_tol = grade_submission(
            json.dumps(retry_tol_rows),
            bundle.canonical_expr_strings,
            grading_mode=bundle.grading_mode,
            rounding=bundle.rounding,
            ui_input_type=bundle.ui_input_type,
            task_id=bundle.task_id,
            seed_parameters=bundle.seed_parameters,
            statement_reason_spec=bundle.statement_reason_spec,
            fsm_state="S1_SOCRATIC_RETRY",
            retry_working_spec=bundle.retry_working_spec,
        )
        assert out_retry_tol.is_correct is True


def test_phase4_no_phantom_numbered_angle_subscripts_in_gr9_ssg_008() -> None:
    """gr9_ssg_008 intersecting-lines prompts never reference phantom numbered subscripts like \\hat{M}_1 / \\hat{M}_2."""
    from app.generators.registry import generate_problem_for_node

    node = SimpleNamespace(id="gr9_ssg_008")
    checked_vert = 0
    for kp in (1, 2, 3, 4):
        for seed in range(1, 25):
            bundle = generate_problem_for_node(node, cognitive_level=kp, seed=seed)
            assert r"\hat{" not in bundle.prompt_sa_latex
            assert "numbered angle" not in bundle.prompt_sa_latex.lower()
            if bundle.task_id == "vert_opp_numbered_sr":
                checked_vert += 1
                assert bundle.diagram_spec is not None
                for ang in bundle.diagram_spec.get("angles", []):
                    assert not ang.get("subLabel")
    assert checked_vert >= 5


def test_phase4_single_step_direct_equality_retry_and_spoiler_free_hints() -> None:
    """True 1-step direct equality Retry passes with 1 valid equation+reason row, rejects bare numbers and missing °."""
    from app.generators.registry import generate_problem_for_node

    from verify_node import validate_worked_example_faded_step

    retry_spec = {
        "min_rows": 1,
        "steps": [
            {
                "row_id": "s1",
                "label": "Geometric Equation & Reason",
                "equation": "m = 108°",
                "require_equation": True,
                "require_reason": True,
                "reason": "vert. opp. ∠s",
                "unit_suffix": "°",
            },
        ],
    }
    sr_spec = StatementReasonSpec(
        mode="single_step_reason",
        reason_bank=["vert. opp. ∠s", "∠s on a str. line", "adj. compl. ∠s", "∠s around a pt"],
        rows=[StatementReasonRowPrompt(row_id="r1", statement_prefix_latex="$m =$", unit_suffix="°")],
        retry_working_spec=retry_spec,
    )
    accepted_setups = [
        {"equation": "m = 108°", "reasons": ["vert. opp. ∠s"]},
        {"equation": "108° = m", "reasons": ["vert. opp. ∠s"]},
    ]
    target = ["108° | vert. opp. ∠s"]

    # 1. Single valid equation + reason row passes on S1 and S2 (JSON and pipe, normal and swapped LHS/RHS)
    for fsm in ("S1_SOCRATIC_RETRY", "S2_SOCRATIC_GUIDED"):
        for payload in (
            json.dumps([{"row_id": "s1", "statement": "m = 108°", "reason": "vert. opp. ∠s"}]),
            "m = 108° | vert. opp. ∠s",
            "108° = m | vert. opp. ∠s",
        ):
            out_ok = grade_submission(
                payload,
                target,
                grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON,
                ui_input_type="statement_reason_picker",
                statement_reason_spec=sr_spec,
                accepted_setups=accepted_setups,
                fsm_state=fsm,
                retry_working_spec=retry_spec,
            )
            assert out_ok.is_correct is True, f"1-step Retry failed for {fsm}/{payload!r}: {out_ok}"
            assert out_ok.reason == "MATCH"

    # 2. Bare number without equation ('108°' or '108° | vert. opp. ∠s') -> WORKING_STEPS_REQUIRED
    for bare_payload in (
        "108°",
        "108° | vert. opp. ∠s",
        json.dumps([{"row_id": "s1", "statement": "108°", "reason": "vert. opp. ∠s"}]),
    ):
        out_bare = grade_submission(
            bare_payload,
            target,
            grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON,
            ui_input_type="statement_reason_picker",
            statement_reason_spec=sr_spec,
            accepted_setups=accepted_setups,
            fsm_state="S1_SOCRATIC_RETRY",
            retry_working_spec=retry_spec,
        )
        assert out_bare.is_correct is False
        assert out_bare.reason == "WORKING_STEPS_REQUIRED"

    # 3. Valid equation without reason -> REASON_MISMATCH
    out_no_reason = grade_submission(
        json.dumps([{"row_id": "s1", "statement": "m = 108°", "reason": ""}]),
        target,
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON,
        ui_input_type="statement_reason_picker",
        statement_reason_spec=sr_spec,
        accepted_setups=accepted_setups,
        fsm_state="S1_SOCRATIC_RETRY",
        retry_working_spec=retry_spec,
    )
    assert out_no_reason.is_correct is False
    assert out_no_reason.reason == "REASON_MISMATCH"

    # 4. Equation + valid reason missing '°' ('m = 108') -> MISSING_DEGREE_SYMBOL
    out_no_deg = grade_submission(
        json.dumps([{"row_id": "s1", "statement": "m = 108", "reason": "vert. opp. ∠s"}]),
        target,
        grading_mode=GradingMode.GEOMETRY_STATEMENT_REASON,
        ui_input_type="statement_reason_picker",
        statement_reason_spec=sr_spec,
        accepted_setups=accepted_setups,
        fsm_state="S1_SOCRATIC_RETRY",
        retry_working_spec=retry_spec,
    )
    assert out_no_deg.is_correct is False
    assert out_no_deg.reason == "MISSING_DEGREE_SYMBOL"

    # 5. Client-safe retry prompt exposes 1 step with min_rows=1 and does not leak canonical values
    client_prompt = build_client_safe_retry_working_prompt(retry_spec, sr_spec)
    assert client_prompt is not None
    assert client_prompt["min_rows"] == 1
    assert len(client_prompt["steps"]) == 1
    assert client_prompt["steps"][0]["unit_suffix"] == "°"
    assert "108" not in json.dumps(client_prompt)

    # 6. Live sweep across all 4 true 1-step direct equality tasks verifies 1-step Retry, Hint 1 anti-spoiler, & WE °
    direct_tasks = [
        ("gr9_ssg_008", "vert_opp_angles_sr", 1),
        ("gr9_ssg_008", "vert_opp_numbered_sr", 2),
        ("gr9_ssg_009", "parallel_corr_numeric_sr", 1),
        ("gr9_ssg_009", "parallel_alt_numeric_sr", 1),
    ]
    for nid, tid, kp in direct_tasks:
        node = SimpleNamespace(id=nid)
        bundle = None
        for seed in range(1, 30):
            cand = generate_problem_for_node(node, cognitive_level=kp, seed=seed)
            if cand.task_id == tid:
                bundle = cand
                break
        assert bundle is not None, f"Could not generate {nid}/{tid}"
        assert bundle.retry_working_spec is not None
        assert bundle.retry_working_spec.get("min_rows") == 1
        assert len(bundle.retry_working_spec["steps"]) == 1
        assert check_geometry_retry_and_multipath_contract(bundle, seed=1) == []
        assert check_geometry_mandatory_reason_contract(bundle, seed=1) == []

        s1 = bundle.retry_working_spec["steps"][0]
        out_live = grade_submission(
            json.dumps([{"row_id": "s1", "statement": s1["equation"], "reason": s1["reason"]}]),
            bundle.canonical_expr_strings,
            grading_mode=bundle.grading_mode,
            ui_input_type=bundle.ui_input_type,
            statement_reason_spec=bundle.statement_reason_spec,
            accepted_setups=bundle.accepted_setups,
            accepted_reasons=bundle.accepted_reasons,
            fsm_state="S1_SOCRATIC_RETRY",
            retry_working_spec=bundle.retry_working_spec,
        )
        assert out_live.is_correct is True, f"Live 1-step Retry failed for {nid}/{tid}: {out_live}"

        # Hint 1 must not state the final numerical answer equation (e.g. 'm = 108^\circ')
        hint0 = bundle.socratic_steps[0].hint_sa_latex
        var = bundle.seed_parameters["unknown_var"]
        ans_val = bundle.seed_parameters["x_val"]
        assert f"{var} = {ans_val}" not in hint0, f"Spoiler in Hint 1 of {nid}/{tid}: {hint0!r}"

        # Worked example faded step renders '= \square^\circ$' and passes validate_worked_example_faded_step
        assert bundle.worked_example is not None
        assert bundle.worked_example.faded_step_prompt_latex.endswith(r"= \square^\circ$")
        assert validate_worked_example_faded_step(bundle.worked_example, label=f"{nid}:{tid}") == []
