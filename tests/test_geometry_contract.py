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
    grade_submission,
)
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
    make_angle,
    make_point,
    make_segment,
    solve_triangle_aas,
    transform_diagram_spec,
    validate_diagram_spec,
)
from scripts import lint_blueprint, validate_blueprint
from scripts.verify_node import check_geometry_contract_guard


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
    assert len(CONGRUENCY_SIMILARITY_REASONS) == 10
    assert len(ALL_CANONICAL_CAPS_REASONS) == 37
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

    # Parallelogram shorthand '∥m' and similarity '||| △s' must not be mangled
    assert normalise_caps_reason("opp. ∠s of ∥m") == "opp. ∠s of ∥m"
    assert normalise_caps_reason("opp. ∠s of //m") == "opp. ∠s of ∥m"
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

    # Out-of-order row_id submission using interchangeable 'base ∠s of isos. △' and dot decimal
    sub_ok = json.dumps(
        [
            {"row_id": "r2", "statement": "55°", "reason": "sum of ∠s in △"},
            {"row_id": "r1", "statement": "62.5°", "reason": "base ∠s of isos. △"},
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
