"""Full-Spectrum QA regression suite verifying all 605 CAPS nodes across diagnostic and lesson modes."""

import json

import pytest
from app.curriculum.graph import ImmutableCAPSGraph
from app.curriculum.loader import NodeRecord
from app.curriculum.strands import extract_topic_prefix, is_3d_geometry_node
from app.db.models import AssessmentModalityEnum, MacroStrandEnum, PhaseEnum
from app.generators.base import (
    CartesianGraphPayload,
    EuclideanSVGPayload,
    GeneratedProblemBundle,
    QuestionGenerator,
    StatisticsChartPayload,
)
from app.generators.grading import (
    GradingMode,
    grade_submission,
    is_geometry_angle_math_task,
    parse_statement_reason_rows,
)
from app.generators.registry import (
    generate_problem_for_node,
    get_generator_for_node,
    register_modality_generator,
    register_strand_generator,
)
from app.notation.ast_forms import RequiredASTForm, validate_ast_form
from app.notation.sa_lexer import parse_sa_input
from generators.grade9._cartesian_layout import validate_cartesian_spec
from generators.grade9._geometry_layout import validate_diagram_spec
from generators.grade9._solids import validate_solid_diagram_spec


def test_registry_forbids_generic_modality_and_strand_fallbacks() -> None:
    """Verify generic modality/strand fallbacks and unknown prefixes raise NotImplementedError."""
    forbidden_modalities = (
        AssessmentModalityEnum.SYMPY_NUMERIC,
        AssessmentModalityEnum.SYMPY_SYMBOLIC,
        AssessmentModalityEnum.CONCEPTUAL_MC,
        AssessmentModalityEnum.VISUAL_PARAMETRIC_JSON,
    )
    for mod in forbidden_modalities:
        with pytest.raises(NotImplementedError, match="Generic modality fallback registration is forbidden"):

            @register_modality_generator(mod)
            class _DummyModalityGen(QuestionGenerator):
                def generate(
                    self,
                    node: NodeRecord,
                    cognitive_level: int = 2,
                    seed: int | None = None,
                    is_placement_mc: bool = False,
                ) -> GeneratedProblemBundle:
                    raise NotImplementedError

    with pytest.raises(NotImplementedError, match="Macro-strand fallback registration is forbidden"):

        @register_strand_generator(MacroStrandEnum.NUMBERS_ALGEBRA)
        class _DummyStrandGen(QuestionGenerator):
            def generate(
                self,
                node: NodeRecord,
                cognitive_level: int = 2,
                seed: int | None = None,
                is_placement_mc: bool = False,
            ) -> GeneratedProblemBundle:
                raise NotImplementedError

    unknown_node = NodeRecord(
        id="gr10_xyz_999",
        grade=10,
        phase=PhaseEnum.FET,
        topic="Unknown Topic",
        macro_strand=MacroStrandEnum.NUMBERS_ALGEBRA,
        exam_paper=1,
        micro_concept="Unknown Micro Concept",
        assessment_modality=AssessmentModalityEnum.SYMPY_SYMBOLIC,
    )
    with pytest.raises(NotImplementedError, match="No modality-verified generator implemented"):
        get_generator_for_node(unknown_node)


@pytest.mark.parametrize("is_placement_mc", [True, False])
def test_all_605_nodes_generate_with_clean_room_pedagogical_and_caps_invariants(
    caps_graph: ImmutableCAPSGraph,
    is_placement_mc: bool,
) -> None:
    """Verify all 605 nodes generate valid bundles in both diagnostic and lesson modes (1,210 bundles)."""
    assert caps_graph.node_count == 605

    for node in caps_graph.all_nodes:
        bundle = generate_problem_for_node(
            node=node,
            cognitive_level=2,
            seed=42,
            is_placement_mc=is_placement_mc,
        )
        assert bundle.node_id == node.id

        # 1. Balanced inline $ delimiters in prompt
        dollar_count = bundle.prompt_sa_latex.count("$")
        assert dollar_count >= 2, (
            f"Node {node.id} (mc={is_placement_mc}) has fewer than 2 '$' delimiters: "
            f"{bundle.prompt_sa_latex!r}"
        )
        assert dollar_count % 2 == 0, (
            f"Node {node.id} (mc={is_placement_mc}) has unbalanced '$' delimiters: "
            f"{bundle.prompt_sa_latex!r}"
        )

        # 2. Multiple-choice option invariants in diagnostic, CONCEPTUAL_MC, or Gold-Standard worked-example mode
        if (
            is_placement_mc
            or node.assessment_modality == AssessmentModalityEnum.CONCEPTUAL_MC
            or bundle.worked_example is not None
        ):
            assert bundle.mc_options is not None, f"Node {node.id} missing mc_options"
            assert len(bundle.mc_options) == 4, f"Node {node.id} must have 4 MC options"
            option_ids = [opt.option_id for opt in bundle.mc_options]
            assert option_ids == ["A", "B", "C", "D"], f"Node {node.id} invalid option IDs: {option_ids}"
            option_labels = [opt.label_sa_latex for opt in bundle.mc_options]
            assert len(set(option_labels)) == 4, (
                f"Node {node.id} has duplicate MC option labels: {option_labels}"
            )
            for opt in bundle.mc_options:
                opt_dollars = opt.label_sa_latex.count("$")
                assert opt_dollars >= 2 and opt_dollars % 2 == 0, (
                    f"Node {node.id} option {opt.option_id} has unbalanced '$' delimiters: "
                    f"{opt.label_sa_latex!r}"
                )
                assert r"\\hat" not in opt.label_sa_latex, (
                    f"Node {node.id} option {opt.option_id} contains double-escaped \\\\hat: "
                    f"{opt.label_sa_latex!r}"
                )
                assert r"^\\circ" not in opt.label_sa_latex, (
                    f"Node {node.id} option {opt.option_id} contains double-escaped ^\\\\circ: "
                    f"{opt.label_sa_latex!r}"
                )
            assert bundle.correct_option_id in {"A", "B", "C", "D"}, (
                f"Node {node.id} invalid correct_option_id: {bundle.correct_option_id!r}"
            )
        else:
            assert bundle.mc_options is None, (
                f"Node {node.id} should not emit mc_options in lesson mode when modality is "
                f"{node.assessment_modality}"
            )

        # 3. Socratic scaffolding steps invariant
        assert len(bundle.socratic_steps) >= 2, (
            f"Node {node.id} has fewer than 2 socratic_steps"
        )
        for step in bundle.socratic_steps:
            assert step.hint_sa_latex.count("$") % 2 == 0, (
                f"Node {node.id} socratic step {step.step_index} has unbalanced '$' delimiters: "
                f"{step.hint_sa_latex!r}"
            )
            if step.expected_arity == 1:
                assert len(step.expected_sub_answer_exprs) >= 1, (
                    f"Node {node.id} socratic step {step.step_index} missing expected_sub_answer_exprs"
                )
            else:
                assert len(step.expected_sub_answer_exprs) == step.expected_arity

        # 4. Canonical expression parsing and AST structural form validation
        assert len(bundle.canonical_expr_strings) == bundle.expected_arity, (
            f"Node {node.id} canonical_expr_strings length mismatch with expected_arity"
        )
        if bundle.grading_mode == GradingMode.GEOMETRY_STATEMENT_REASON.value:
            sr_rows = parse_statement_reason_rows(bundle.canonical_expr_strings) or []
            spec_rows = (
                list(bundle.statement_reason_spec.rows)
                if bundle.statement_reason_spec is not None
                else []
            )
            learner_rows = []
            for idx, r in enumerate(sr_rows):
                stmt = r["statement"]
                suffix = (
                    (spec_rows[idx].unit_suffix or "")
                    if idx < len(spec_rows)
                    else ""
                )
                if suffix == "°" and "°" not in stmt and r"\circ" not in stmt:
                    stmt = f"{stmt}°"
                learner_rows.append(
                    {"row_id": r["row_id"], "statement": stmt, "reason": r["reason"]}
                )
            learner_payload = (
                json.dumps(learner_rows, ensure_ascii=False)
                if learner_rows
                else bundle.canonical_expr_strings[0]
            )
            outcome = grade_submission(
                raw_input=learner_payload,
                target_answers=bundle.canonical_expr_strings,
                grading_mode=bundle.grading_mode,
                ui_input_type=bundle.ui_input_type,
                statement_reason_spec=bundle.statement_reason_spec,
            )
            assert outcome.is_correct, (
                f"Node {node.id} canonical statement-reason answer failed self-grading: {outcome}"
            )
        elif bundle.ui_input_type == "single_select_mcq":
            outcome = grade_submission(
                raw_input=bundle.canonical_expr_strings[0],
                target_answers=bundle.canonical_expr_strings,
                grading_mode=bundle.grading_mode,
                ui_input_type=bundle.ui_input_type,
                correct_option_id=bundle.correct_option_id,
            )
            assert outcome.is_correct, (
                f"Node {node.id} canonical MCQ answer failed self-grading: {outcome}"
            )
        elif any("=" in str(c) for c in bundle.canonical_expr_strings) or is_geometry_angle_math_task(
            bundle.canonical_expr_strings,
            task_id=bundle.task_id,
            seed_parameters=bundle.seed_parameters,
        ):
            outcome = grade_submission(
                raw_input=bundle.canonical_expr_strings[0],
                target_answers=bundle.canonical_expr_strings,
                grading_mode=bundle.grading_mode,
                ui_input_type=bundle.ui_input_type,
                task_id=bundle.task_id,
                seed_parameters=bundle.seed_parameters,
            )
            assert outcome.is_correct, (
                f"Node {node.id} canonical equation/angle math_input answer failed self-grading: {outcome}"
            )
        else:
            for expr_str in bundle.canonical_expr_strings:
                parse_res = parse_sa_input(
                    expr_str,
                    expected_arity=1,
                    expect_integer=bundle.expect_integer,
                )
                assert not parse_res.is_format_intercept, (
                    f"Node {node.id} canonical expr {expr_str!r} triggered format intercept: "
                    f"{parse_res.format_hint_message}"
                )
                assert parse_res.parsed_items is not None and len(parse_res.parsed_items) == 1
                ast_ok, ast_err = validate_ast_form(
                    parse_res.parsed_items[0], bundle.required_ast_form
                )
                assert ast_ok, (
                    f"Node {node.id} canonical expr {expr_str!r} failed {bundle.required_ast_form}: "
                    f"{ast_err}"
                )


@pytest.mark.parametrize("is_placement_mc", [True, False])
def test_zero_arithmetic_bleed_through_across_algebra_calculus_geometry_and_visual_strands(
    caps_graph: ImmutableCAPSGraph,
    is_placement_mc: bool,
) -> None:
    """Verify zero whole-number addition fallback bleed-through across non-arithmetic prefixes."""
    non_arithmetic_prefixes = {
        "alg",
        "pfa",
        "pat",
        "cal",
        "fnc",
        "ssg",
        "geo",
        "ana",
        "anl",
        "trg",
        "mea",
        "ms",
        "dth",
        "sta",
    }

    for node in caps_graph.all_nodes:
        prefix = extract_topic_prefix(node.id)
        if prefix not in non_arithmetic_prefixes:
            continue

        bundle = generate_problem_for_node(
            node=node,
            cognitive_level=2,
            seed=42,
            is_placement_mc=is_placement_mc,
        )
        prompt = bundle.prompt_sa_latex

        # Never emit a bare whole-number addition prompt in any non-arithmetic prefix
        assert not prompt.startswith("Calculate: $"), (
            f"Node {node.id} (prefix={prefix}) bled through to whole-number addition: {prompt!r}"
        )

        # Every alg and cal node must contain algebraic/calculus variables or surds
        if prefix in {"alg", "cal"}:
            assert any(
                token in prompt for token in ("x", r"\sqrt", "f(x)", "f'(x)")
            ), f"Node {node.id} (prefix={prefix}) lacks algebraic/calculus symbols: {prompt!r}"

        # Every 2D ssg and geo node must populate EuclideanSVGPayload, CartesianGraphPayload,
        # or a validated Wave 5+ diagram_spec v1.1, while 3D geometry nodes MUST return visual_payload=None.
        if prefix in {"ssg", "geo"}:
            if is_3d_geometry_node(node.id, node.micro_concept):
                assert bundle.visual_payload is None, (
                    f"3D geometry node {node.id} must not return a 2D visual_payload, got {bundle.visual_payload!r}"
                )
            elif bundle.diagram_spec is not None:
                spec_kind = bundle.diagram_spec.get("kind")
                if spec_kind == "cartesian":
                    assert validate_cartesian_spec(bundle.diagram_spec) == [], (
                        f"Wave 5+ geometry node {node.id} failed cartesian diagram_spec validation"
                    )
                elif spec_kind == "solid":
                    assert validate_solid_diagram_spec(bundle.diagram_spec) == [], (
                        f"Wave 5+ geometry node {node.id} failed solid diagram_spec validation"
                    )
                else:
                    assert validate_diagram_spec(bundle.diagram_spec) == [], (
                        f"Wave 5+ geometry node {node.id} failed diagram_spec validation"
                    )
            else:
                assert isinstance(
                    bundle.visual_payload, (EuclideanSVGPayload, CartesianGraphPayload)
                ), f"2D geometry node {node.id} (prefix={prefix}) missing geometric visual_payload"
            if bundle.diagram_spec is None:
                assert "+" not in prompt, (
                    f"Node {node.id} (prefix={prefix}) contains '+' in geometric prompt: {prompt!r}"
                )
                if bundle.mc_options is not None:
                    for opt in bundle.mc_options:
                        assert "+" not in opt.label_sa_latex, (
                            f"Node {node.id} option {opt.option_id} contains '+': {opt.label_sa_latex!r}"
                        )

        if prefix in {"mea", "ms"} and is_3d_geometry_node(node.id, node.micro_concept):
            assert bundle.visual_payload is None, (
                f"3D measurement node {node.id} must not return a 2D visual_payload, got {bundle.visual_payload!r}"
            )

        # Every fnc and ana/anl node must populate CartesianGraphPayload
        if prefix in {"fnc", "ana", "anl"}:
            assert isinstance(bundle.visual_payload, CartesianGraphPayload), (
                f"Node {node.id} (prefix={prefix}) must populate CartesianGraphPayload"
            )

        # Every dth and sta node must populate StatisticsChartPayload
        if prefix in {"dth", "sta"}:
            assert isinstance(bundle.visual_payload, StatisticsChartPayload), (
                f"Node {node.id} (prefix={prefix}) must populate StatisticsChartPayload"
            )


@pytest.mark.parametrize("is_placement_mc", [True, False])
def test_nor_fractional_and_decimal_remediation_fidelity(
    caps_graph: ImmutableCAPSGraph,
    is_placement_mc: bool,
) -> None:
    """Verify common fraction and decimal fraction nodes in nor preserve exact CAPS notation."""
    common_fraction_count = 0
    decimal_fraction_count = 0

    for node in caps_graph.all_nodes:
        prefix = extract_topic_prefix(node.id)
        if prefix not in {"nor", "no"}:
            continue

        concept = node.micro_concept.lower()
        bundle = generate_problem_for_node(
            node=node,
            cognitive_level=2,
            seed=42,
            is_placement_mc=is_placement_mc,
        )

        if "decimal" in concept and "scientific notation" not in concept:
            decimal_fraction_count += 1
            assert "{,}" in bundle.prompt_sa_latex, (
                f"Decimal node {node.id} missing SA decimal comma '{{,}}' in prompt: "
                f"{bundle.prompt_sa_latex!r}"
            )
            assert bundle.expect_integer is False, (
                f"Decimal node {node.id} must have expect_integer=False"
            )
            if bundle.mc_options is not None:
                assert all("{,}" in opt.label_sa_latex for opt in bundle.mc_options), (
                    f"Decimal node {node.id} MC options must use SA decimal comma '{{,}}'"
                )
        elif any(
            kw in concept
            for kw in (
                "fraction",
                "mixed number",
                "numerator",
                "denominator",
                "half",
                "halves",
                "quarter",
                "third",
                "fifth",
                "sixth",
                "seventh",
                "eighth",
                "ninth",
                "tenth",
                "eleventh",
                "twelfth",
                "thousandth",
            )
        ):
            common_fraction_count += 1
            assert r"\frac" in bundle.prompt_sa_latex, (
                f"Common fraction node {node.id} missing '\\frac' in prompt: "
                f"{bundle.prompt_sa_latex!r}"
            )
            assert bundle.expect_integer is False, (
                f"Common fraction node {node.id} must have expect_integer=False"
            )
            assert bundle.required_ast_form == RequiredASTForm.SIMPLIFIED_RATIONAL, (
                f"Common fraction node {node.id} must require SIMPLIFIED_RATIONAL"
            )

    assert common_fraction_count > 0
    assert decimal_fraction_count > 0


@pytest.mark.parametrize("is_placement_mc", [True, False])
def test_grade5_and_all_3d_geometry_nodes_never_return_2d_svg_payloads(
    caps_graph: ImmutableCAPSGraph,
    is_placement_mc: bool,
) -> None:
    """Assert Grade 5 3D geometry nodes and all 3D geometry/measurement nodes never return 2D SVG payloads."""
    grade5_3d_node_ids = [
        "gr5_ssg_006",
        "gr5_ssg_007",
        "gr5_ssg_008",
        "gr5_ssg_013",
        "gr5_mea_019",
    ]
    for nid in grade5_3d_node_ids:
        node = caps_graph.get_node(nid)
        assert node.grade == 5
        assert is_3d_geometry_node(node.id, node.micro_concept)
        bundle = generate_problem_for_node(
            node=node,
            cognitive_level=2,
            seed=42,
            is_placement_mc=is_placement_mc,
        )
        assert bundle.visual_payload is None, (
            f"Grade 5 3D node {nid} returned 2D visual payload: {bundle.visual_payload!r}"
        )
        assert not isinstance(
            bundle.visual_payload, (EuclideanSVGPayload, CartesianGraphPayload)
        )

    three_d_nodes = [
        n for n in caps_graph.all_nodes if is_3d_geometry_node(n.id, n.micro_concept)
    ]
    assert len(three_d_nodes) >= 25
    for node in three_d_nodes:
        bundle = generate_problem_for_node(
            node=node,
            cognitive_level=2,
            seed=42,
            is_placement_mc=is_placement_mc,
        )
        assert bundle.visual_payload is None, (
            f"3D node {node.id} ({node.micro_concept}) must not emit 2D SVG payload"
        )

