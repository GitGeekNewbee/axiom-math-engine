"""Phase 2 tests: South African CAPS notation lexer, post-formatter, AST forms, and single-line proofs."""

import pytest
import sympy
from app.generators.geometry_proofs.templates import (
    grade_proof_line,
    render_single_line_proof_step,
)
from app.generators.sympy_pool import verify_symbolic_equivalence
from app.notation.ast_forms import RequiredASTForm, validate_ast_form
from app.notation.sa_formatter import format_sa_number, format_sa_tuple, sympy_to_sa_latex
from app.notation.sa_lexer import parse_sa_input


def test_stage1_format_intercept_on_anglo_inputs() -> None:
    """Verify Anglo decimal points, comma coordinates, and comma thousands trigger FORMAT_INTERCEPT."""
    res_decimal = parse_sa_input("3.14", expected_arity=1)
    assert res_decimal.is_format_intercept is True
    assert "decimal comma" in (res_decimal.format_hint_message or "")

    res_coords = parse_sa_input("(2.5, -1.25)", expected_arity=2)
    assert res_coords.is_format_intercept is True

    res_comma_coords = parse_sa_input("(2, -1)", expected_arity=2)
    assert res_comma_coords.is_format_intercept is True
    assert "semicolon" in (res_comma_coords.format_hint_message or "")

    res_thousands = parse_sa_input("10,000", expected_arity=1, expect_integer=True)
    assert res_thousands.is_format_intercept is True
    assert "spaces" in (res_thousands.format_hint_message or "")


def test_valid_sa_caps_notation_parsing_and_formatting() -> None:
    """Verify valid South African decimal commas, space thousands, and semicolon tuples."""
    res_num = parse_sa_input("10 000", expected_arity=1, expect_integer=True)
    assert res_num.is_format_intercept is False
    assert res_num.parsed_items == (sympy.Integer(10000),)

    res_dec = parse_sa_input("3,14", expected_arity=1)
    assert res_dec.is_format_intercept is False
    assert res_dec.parsed_items == (sympy.Rational("3.14"),)

    res_tuple = parse_sa_input("(2,5; -1,25)", expected_arity=2)
    assert res_tuple.is_format_intercept is False
    assert res_tuple.parsed_items == (sympy.Rational(5, 2), sympy.Rational(-5, 4))

    assert format_sa_number(10000, latex=True) == r"10\ 000"
    assert format_sa_number(3.14, latex=True) == "3{,}14"
    assert format_sa_tuple([sympy.Rational(5, 2), sympy.Rational(-5, 4)], latex=True) == (
        r"(2{,}5;\ -1{,}25)"
    )
    assert sympy_to_sa_latex(sympy.Integer(25000)) == r"25\ 000"


def test_latex_spaced_coordinate_parsing_in_sa_lexer() -> None:
    """Verify LaTeX spacing tokens (\\ , \\;, \\,, \\quad) strip cleanly before splitting SA coordinates."""
    for raw_coord, expected in (
        (r"(2\ ;\ 0)", (sympy.Integer(2), sympy.Integer(0))),
        (r"(-3\ ;\ 4)", (sympy.Integer(-3), sympy.Integer(4))),
        (r"(2\; ;\ \; 0)", (sympy.Integer(2), sympy.Integer(0))),
        (r"(2\, ;\, -5)", (sympy.Integer(2), sympy.Integer(-5))),
        (r"(2\quad ;\quad 0)", (sympy.Integer(2), sympy.Integer(0))),
        (r"(2{,}5\ ;\ -1{,}25)", (sympy.Rational(5, 2), sympy.Rational(-5, 4))),
    ):
        res = parse_sa_input(raw_coord, expected_arity=2)
        assert res.is_format_intercept is False, f"Unexpected format intercept for {raw_coord!r}: {res}"
        assert res.parsed_items == expected

    # Anglo decimal points must remain unconditionally rejected even with LaTeX spacing
    dot_res = parse_sa_input(r"(2.5\ ;\ 0)", expected_arity=2)
    assert dot_res.is_format_intercept is True
    assert "decimal comma" in (dot_res.format_hint_message or "").lower()


def test_stage1_exponent_guard_rejects_pathological_exponents() -> None:
    """Verify x**(99**99) or x**25 is rejected by Stage 1 |exponent| <= 20 guard."""
    with pytest.raises(ValueError, match="Exponent magnitude"):
        parse_sa_input("x^99", expected_arity=1)


def test_stage2_ast_form_validation_on_unevaluated_expr() -> None:
    """Verify unfactorised prompt echo x^2 - 5x + 6 is rejected when FACTORED_PRODUCT is required."""
    unfactored = parse_sa_input("x^2 - 5x + 6", expected_arity=1).parsed_items
    factored = parse_sa_input("(x - 2)(x - 3)", expected_arity=1).parsed_items
    assert unfactored is not None and factored is not None

    ok_unfact, _ = validate_ast_form(unfactored[0], RequiredASTForm.FACTORED_PRODUCT)
    assert ok_unfact is False

    ok_fact, _ = validate_ast_form(factored[0], RequiredASTForm.FACTORED_PRODUCT)
    assert ok_fact is True

    outcome_echo = verify_symbolic_equivalence(
        user_exprs=unfactored,
        target_exprs=factored,
        required_form=RequiredASTForm.FACTORED_PRODUCT,
    )
    assert outcome_echo.is_correct is False
    assert outcome_echo.reason == "FORM_MISMATCH"

    outcome_valid = verify_symbolic_equivalence(
        user_exprs=factored,
        target_exprs=factored,
        required_form=RequiredASTForm.FACTORED_PRODUCT,
    )
    assert outcome_valid.is_correct is True


def test_single_line_euclidean_proof_rendering_and_grading() -> None:
    """Verify Euclidean proof statement and reason are rendered and graded on a single line."""
    rendered = render_single_line_proof_step(r"\hat{O}_1 = 2\hat{C}", "ANGLE_AT_CENTRE")
    assert "\n" not in rendered
    assert r"\hat{O}_1 = 2\hat{C} \quad [\angle \text{ at centre } = 2 \times \angle \text{ at circumf.}]" == rendered

    target_ast = parse_sa_input("2*C", expected_arity=1).parsed_items[0]  # type: ignore[index]
    ok_res = grade_proof_line("O1 = 2C", "ANGLE_AT_CENTRE", target_ast, "ANGLE_AT_CENTRE")
    assert ok_res.is_correct is True

    bad_reason = grade_proof_line("O1 = 2C", "TAN_CHORD", target_ast, "ANGLE_AT_CENTRE")
    assert bad_reason.is_correct is False
    assert bad_reason.reason == "REASON_MISMATCH"

    # Verify MC option strings for parallel-line and circle proofs are strictly wrapped in $...$
    # with single-backslash LaTeX commands (\hat, ^\circ, \quad, \text)
    from app.curriculum.loader import NodeRecord
    from app.db.models import AssessmentModalityEnum, MacroStrandEnum, PhaseEnum
    from app.generators.geometry_proofs.templates import (
        EuclideanCircleRiderGenerator,
        EuclideanStraightLinePolygonProofGenerator,
    )

    dummy_parallel_node = NodeRecord(
        id="gr9_ssg_003",
        grade=9,
        phase=PhaseEnum.SENIOR,
        topic="Geometry of Straight Lines",
        macro_strand=MacroStrandEnum.EUCLIDEAN_GEOMETRY_MEASUREMENT,
        exam_paper=None,
        micro_concept="Prove riders using parallel lines",
        assessment_modality=AssessmentModalityEnum.EUCLIDEAN_INLINE_PROOF,
    )
    parallel_bundle = EuclideanStraightLinePolygonProofGenerator().generate(
        dummy_parallel_node, cognitive_level=2, seed=1, is_placement_mc=True
    )
    assert parallel_bundle.mc_options is not None
    assert (
        parallel_bundle.mc_options[0].label_sa_latex
        == r"$\hat{A}_1 = \hat{D}_1 \quad [\text{alt. } \angle\text{s}; AB \parallel CD]$"
    )
    assert (
        parallel_bundle.mc_options[1].label_sa_latex
        == r"$\hat{A}_1 = 180^\circ - \hat{D}_1 \quad [\text{co-int. } \angle\text{s}; AB \parallel CD]$"
    )

    dummy_circle_node = NodeRecord(
        id="gr11_geo_001",
        grade=11,
        phase=PhaseEnum.FET,
        topic="Circle Geometry",
        macro_strand=MacroStrandEnum.EUCLIDEAN_GEOMETRY_MEASUREMENT,
        exam_paper=2,
        micro_concept="Prove angle at centre theorem",
        assessment_modality=AssessmentModalityEnum.EUCLIDEAN_INLINE_PROOF,
    )
    circle_bundle = EuclideanCircleRiderGenerator().generate(
        dummy_circle_node, cognitive_level=2, seed=1, is_placement_mc=True
    )
    assert circle_bundle.mc_options is not None
    assert (
        circle_bundle.mc_options[0].label_sa_latex
        == r"$\hat{O}_1 = 2\hat{C} \quad [\angle \text{ at centre } = 2 \times \angle \text{ at circumf.}]$"
    )

