"""Single-line Euclidean geometry proof generator & grader matching DBE CAPS conventions."""

import sympy

from app.curriculum.loader import NodeRecord
from app.curriculum.strands import extract_topic_prefix, is_3d_geometry_node
from app.db.models import AssessmentModalityEnum
from app.generators.base import (
    CartesianGraphPayload,
    EuclideanProofLinePrompt,
    EuclideanSVGPayload,
    GeneratedProblemBundle,
    MultipleChoiceOption,
    QuestionGenerator,
    SocraticStepServerOnly,
)
from app.generators.registry import (
    register_modality_generator,
    register_node_generator,
    register_prefix_generator,
)
from app.generators.sympy_pool import GradingOutcome, verify_symbolic_equivalence
from app.notation.ast_forms import RequiredASTForm
from app.notation.sa_lexer import parse_sa_input

DBE_REASONS: dict[str, str] = {
    "ANGLE_AT_CENTRE": r"\angle \text{ at centre } = 2 \times \angle \text{ at circumf.}",
    "TAN_CHORD": r"\text{tan-chord theorem}",
    "OPP_ANGLES_CYCLIC_QUAD": r"\text{opp. } \angle\text{s of cyclic quad}",
    "ALT_ANGLES_PARALLEL": r"\text{alt. } \angle\text{s}; AB \parallel CD",
    "CO_INT_ANGLES_PARALLEL": r"\text{co-int. } \angle\text{s}; AB \parallel CD",
    "CORRESP_ANGLES_PARALLEL": r"\text{corresp. } \angle\text{s}; AB \parallel CD",
    "ANGLES_IN_SEMI_CIRCLE": r"\angle \text{ in semi-circle}",
    "SAS": r"\text{SAS}",
    "AAA": r"\text{AAA}",
}


def render_single_line_proof_step(statement_latex: str, reason_code: str) -> str:
    """Render a mathematical statement and bracketed CAPS reason on the exact same horizontal line."""
    reason_str = DBE_REASONS.get(reason_code, reason_code)
    return f"{statement_latex} \\quad [{reason_str}]"


def grade_proof_line(
    raw_statement: str,
    selected_reason_code: str | None,
    expected_ast: sympy.Expr,
    expected_reason_code: str,
) -> GradingOutcome:
    """Verify both the geometric statement expression and the inline CAPS reason code."""
    if not selected_reason_code or selected_reason_code.strip() != expected_reason_code:
        return GradingOutcome(
            is_correct=False,
            reason="REASON_MISMATCH",
            detail_message=(
                "The geometric reason does not match the official DBE CAPS theorem for this step."
            ),
        )

    lhs_rhs = raw_statement.split("=")
    rhs_str = lhs_rhs[-1].strip()
    parse_res = parse_sa_input(rhs_str, expected_arity=1)
    if parse_res.is_format_intercept or not parse_res.parsed_items:
        return GradingOutcome(
            is_correct=False,
            reason="FORMAT_INTERCEPT",
            detail_message=parse_res.format_hint_message,
        )

    return verify_symbolic_equivalence(
        user_exprs=parse_res.parsed_items,
        target_exprs=(expected_ast,),
        required_form=RequiredASTForm.ANY_EQUIVALENT,
    )


@register_node_generator(
    "gr11_geo_001",
    "gr11_geo_002",
    "gr11_geo_003",
    "gr11_geo_004",
    "gr11_geo_005",
    "gr11_geo_006",
    "gr11_geo_007",
    "gr11_geo_008",
    "gr11_geo_009",
)
class EuclideanCircleRiderGenerator(QuestionGenerator):
    """Generates Grade 11 single-line Euclidean circle geometry proof tasks (CUJ 4)."""

    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        mc_opts = None
        correct_opt = None
        if is_placement_mc or node.assessment_modality == AssessmentModalityEnum.CONCEPTUAL_MC:
            mc_opts = [
                MultipleChoiceOption(
                    option_id="A",
                    label_sa_latex=f"${render_single_line_proof_step(r'\hat{O}_1 = 2\hat{C}', 'ANGLE_AT_CENTRE')}$",
                ),
                MultipleChoiceOption(
                    option_id="B",
                    label_sa_latex=f"${render_single_line_proof_step(r'\hat{O}_1 = \hat{C}', 'TAN_CHORD')}$",
                ),
                MultipleChoiceOption(
                    option_id="C",
                    label_sa_latex=f"${render_single_line_proof_step(r'\hat{O}_1 = 180^\circ - \hat{C}', 'OPP_ANGLES_CYCLIC_QUAD')}$",
                ),
                MultipleChoiceOption(
                    option_id="D",
                    label_sa_latex=f"${render_single_line_proof_step(r'\hat{O}_1 = 90^\circ', 'ANGLES_IN_SEMI_CIRCLE')}$",
                ),
            ]
            correct_opt = "A"

        return GeneratedProblemBundle(
            node_id=node.id,
            cognitive_level=cognitive_level,
            prompt_sa_latex=(
                r"In circle $O$, arc $AB$ subtends $\hat{O}_1$ at the centre and $\hat{C}$ "
                r"at the circumference. Complete the single-line proof statement and reason: "
                r"$\hat{O}_1 = \dots \quad [\text{reason}]$"
            ),
            required_ast_form=RequiredASTForm.ANY_EQUIVALENT,
            expected_arity=1,
            visual_payload=EuclideanSVGPayload(
                diagram_type="CIRCLE_CENTRE_CIRCUMFERENCE",
                vertices={"O": (0.0, 0.0), "A": (-3.0, -2.0), "B": (3.0, -2.0), "C": (0.5, 3.5)},
                segments=[("O", "A"), ("O", "B"), ("C", "A"), ("C", "B")],
                angle_labels_sa={"O1": r"\hat{O}_1", "C": r"\hat{C}"},
                given_facts_sa=["O is the centre of the circle passing through A, B and C"],
            ),
            proof_line_prompt=EuclideanProofLinePrompt(
                line_number=1,
                statement_template_latex=r"\hat{O}_1 = \square",
                allowed_reason_bank=list(DBE_REASONS.keys()),
            ),
            mc_options=mc_opts,
            seed_parameters={"theorem": "ANGLE_AT_CENTRE", "seed": seed or 0},
            canonical_expr_strings=["2*C"],
            expected_reason_code="ANGLE_AT_CENTRE",
            correct_option_id=correct_opt,
            socratic_steps=[
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=(
                        r"Socratic Hint 1: Recall the relationship between the angle subtended by an arc "
                        r"at the centre of a circle and the angle subtended at the circumference: "
                        r"$\hat{O}_1 = 2\hat{C} \quad [\angle \text{ at centre } = 2 \times \angle \text{ at circumf.}]$."
                    ),
                    expected_sub_answer_exprs=["2*C"],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        r"Guided Step: Enter $2C$ with reason `ANGLE_AT_CENTRE` on the same line."
                    ),
                    expected_sub_answer_exprs=["2*C"],
                ),
            ],
        )


@register_modality_generator(AssessmentModalityEnum.EUCLIDEAN_INLINE_PROOF)
class EuclideanStraightLinePolygonProofGenerator(QuestionGenerator):
    """Generates non-circle straight-line, triangle, and polygon proof tasks for Grades 9-10 and 12."""

    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        mc_opts = None
        correct_opt = None
        if is_placement_mc or node.assessment_modality == AssessmentModalityEnum.CONCEPTUAL_MC:
            mc_opts = [
                MultipleChoiceOption(
                    option_id="A",
                    label_sa_latex=f"${render_single_line_proof_step(r'\hat{A}_1 = \hat{D}_1', 'ALT_ANGLES_PARALLEL')}$",
                ),
                MultipleChoiceOption(
                    option_id="B",
                    label_sa_latex=f"${render_single_line_proof_step(r'\hat{A}_1 = 180^\circ - \hat{D}_1', 'CO_INT_ANGLES_PARALLEL')}$",
                ),
                MultipleChoiceOption(
                    option_id="C",
                    label_sa_latex=f"${render_single_line_proof_step(r'\hat{A}_1 = 2\hat{D}_1', 'CORRESP_ANGLES_PARALLEL')}$",
                ),
                MultipleChoiceOption(
                    option_id="D",
                    label_sa_latex=f"${render_single_line_proof_step(r'\triangle ABC \equiv \triangle DEF', 'SAS')}$",
                ),
            ]
            correct_opt = "A"

        return GeneratedProblemBundle(
            node_id=node.id,
            cognitive_level=cognitive_level,
            prompt_sa_latex=(
                r"Given parallel straight lines $AB \parallel CD$ cut by transversal $AD$, "
                r"complete the single-line geometric statement and reason for alternate interior "
                r"angles $\hat{A}_1$ and $\hat{D}_1$: $\hat{A}_1 = \dots \quad [\text{reason}]$"
            ),
            required_ast_form=RequiredASTForm.ANY_EQUIVALENT,
            expected_arity=1,
            visual_payload=EuclideanSVGPayload(
                diagram_type="PARALLEL_LINES_TRANSVERSAL",
                vertices={"A": (-3.0, 2.0), "B": (3.0, 2.0), "C": (-3.0, -2.0), "D": (3.0, -2.0)},
                segments=[("A", "B"), ("C", "D"), ("A", "D")],
                angle_labels_sa={"A1": r"\hat{A}_1", "D1": r"\hat{D}_1"},
                given_facts_sa=["AB is parallel to CD with transversal AD"],
            ),
            proof_line_prompt=EuclideanProofLinePrompt(
                line_number=1,
                statement_template_latex=r"\hat{A}_1 = \square",
                allowed_reason_bank=[
                    "ALT_ANGLES_PARALLEL",
                    "CO_INT_ANGLES_PARALLEL",
                    "CORRESP_ANGLES_PARALLEL",
                    "SAS",
                    "AAA",
                ],
            ),
            mc_options=mc_opts,
            seed_parameters={"theorem": "ALT_ANGLES_PARALLEL", "seed": seed or 0},
            canonical_expr_strings=["D1"],
            expected_reason_code="ALT_ANGLES_PARALLEL",
            correct_option_id=correct_opt,
            socratic_steps=[
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=(
                        r"Socratic Hint 1: Identify the alternate interior angles formed by "
                        r"transversal $AD$ across parallel lines $AB \parallel CD$: "
                        r"$\hat{A}_1 = \hat{D}_1 \quad [\text{alt. } \angle\text{s}; AB \parallel CD]$."
                    ),
                    expected_sub_answer_exprs=["D1"],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        r"Guided Step: Enter $D1$ with reason `ALT_ANGLES_PARALLEL` on the same line."
                    ),
                    expected_sub_answer_exprs=["D1"],
                ),
            ],
        )


@register_prefix_generator("ssg", "geo")
class SeniorPhaseStraightLineGeometryGenerator(QuestionGenerator):
    """Generates verified Space and Shape (ssg) and non-proof Euclidean Geometry (geo) tasks."""

    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        prefix = extract_topic_prefix(node.id)
        if prefix not in {"ssg", "geo"}:
            raise NotImplementedError(
                f"SeniorPhaseStraightLineGeometryGenerator cannot handle prefix '{prefix}' for node '{node.id}'"
            )

        concept_lower = node.micro_concept.lower()
        need_mc = is_placement_mc or node.assessment_modality == AssessmentModalityEnum.CONCEPTUAL_MC

        # 1. Straight-line, ray, parallel & perpendicular lines
        is_line_ray_node = (
            node.id == "gr7_ssg_008"
            or (
                any(
                    kw in concept_lower
                    for kw in (
                        "ray",
                        "line segment",
                        "straight line",
                        "parallel",
                        "perpendicular",
                        "transversal",
                        "bisector",
                    )
                )
                and not any(k in concept_lower for k in ("quadrilateral", "parallelogram", "trapezium"))
            )
        )

        if is_line_ray_node:
            prompt = (
                r"Look at the diagram. Line $AB$ is parallel to line $CD$. "
                r"The ray $EF$ meets line $AB$ at $90^\circ$. Which sentence is true?"
            )
            mc_opts_all = [
                MultipleChoiceOption(
                    option_id="A",
                    label_sa_latex=(
                        r"Line $AB$ is parallel to line $CD$, and ray $EF$ is perpendicular to line $AB$."
                    ),
                ),
                MultipleChoiceOption(
                    option_id="B",
                    label_sa_latex=(
                        r"Line $AB$ is perpendicular to line $CD$, and ray $EF$ is parallel to line $AB$."
                    ),
                ),
                MultipleChoiceOption(
                    option_id="C",
                    label_sa_latex=r"The ray $EF$ meets line $AB$ at $45^\circ$.",
                ),
                MultipleChoiceOption(
                    option_id="D",
                    label_sa_latex=r"Line $AB$ and line $CD$ cross each other at $90^\circ$.",
                ),
            ]
            visual = EuclideanSVGPayload(
                diagram_type="STRAIGHT_LINES_RAYS_PARALLEL_PERPENDICULAR",
                vertices={
                    "A": (-4.0, 2.0),
                    "B": (4.0, 2.0),
                    "C": (-4.0, -2.0),
                    "D": (4.0, -2.0),
                    "E": (0.0, -2.0),
                    "F": (0.0, 2.0),
                },
                segments=[("A", "B"), ("C", "D"), ("E", "F")],
                angle_labels_sa={"F1": r"90^\circ"},
                given_facts_sa=[
                    "Line AB is parallel to line CD",
                    "Ray EF starts at E and is perpendicular to line AB",
                ],
            )
            canonical_val = "90"
            hint_1 = (
                r"Socratic Hint 1: Lines that never cross are parallel. "
                r"A ray has one endpoint. Lines that meet at $90^\circ$ are perpendicular."
            )
            hint_2 = (
                r"Guided Step: Line $AB$ is parallel to line $CD$, "
                r"and ray $EF$ is perpendicular to line $AB$."
            )

        # 2. Coordinate plane transformations (reflections, translations, rotations, enlargements on axes)
        elif any(
            kw in concept_lower
            for kw in ("coordinate", "cartesian", "x-axis", "y-axis", "origin", "y = x")
        ):
            prompt = (
                r"Point $P(3;\ 2)$ is reflected across the $x$-axis on the coordinate plane to form "
                r"the image point $P'(3;\ -2)$. What is the $x$-coordinate of $P'$?"
            )
            mc_opts_all = [
                MultipleChoiceOption(option_id="A", label_sa_latex=r"$3$"),
                MultipleChoiceOption(option_id="B", label_sa_latex=r"$-3$"),
                MultipleChoiceOption(option_id="C", label_sa_latex=r"$2$"),
                MultipleChoiceOption(option_id="D", label_sa_latex=r"$-2$"),
            ]
            visual = CartesianGraphPayload(
                x_domain=(-6.0, 6.0),
                y_range=(-6.0, 6.0),
                labelled_points_sa=["P(3; 2)", "P'(3; -2)"],
            )
            canonical_val = "3"
            hint_1 = (
                r"Socratic Hint 1: Reflecting a point $(x;\ y)$ across the $x$-axis keeps the "
                r"$x$-coordinate unchanged and negates the $y$-coordinate."
            )
            hint_2 = r"Guided Step: For $P'(3;\ -2)$, the $x$-coordinate is $3$."

        # 3. 3D objects, polyhedra, prisms, pyramids, nets, Euler's formula (strictly visual_payload=None, never 2D SVG)
        elif is_3d_geometry_node(node.id, node.micro_concept):
            prompt = (
                r"A cube is a regular $3\text{D}$ polyhedron with $8$ vertices and $12$ straight edges. "
                r"How many flat square faces does a cube have?"
            )
            mc_opts_all = [
                MultipleChoiceOption(option_id="A", label_sa_latex=r"$6$"),
                MultipleChoiceOption(option_id="B", label_sa_latex=r"$8$"),
                MultipleChoiceOption(option_id="C", label_sa_latex=r"$12$"),
                MultipleChoiceOption(option_id="D", label_sa_latex=r"$4$"),
            ]
            visual = None
            canonical_val = "6"
            hint_1 = (
                r"Socratic Hint 1: Count the top, bottom, front, back, left, and right flat square faces of the $3\text{D}$ cube."
            )
            hint_2 = r"Guided Step: A cube has $6$ flat square faces."

        # 4. 2D Triangle, quadrilateral, and polygon angle/side properties
        elif any(
            kw in concept_lower
            for kw in (
                "angle",
                "triangle",
                "quadrilateral",
                "parallelogram",
                "rhombus",
                "rhombi",
                "trapezium",
                "kite",
                "isosceles",
                "equilateral",
                "exterior",
                "interior",
                "midpoint",
                "proportionality",
                "similarity",
                "similar",
                "congruent",
                "diagonal",
                "polygon",
                "octagon",
                "heptagon",
                "pentagon",
                "hexagon",
                "square",
                "rectangle",
                "enlargement",
                "reduction",
            )
        ):
            prompt = (
                r"Look at the diagram. Line $AB$ is parallel to line $CD$. "
                r"Angle $\hat{A}$ is $65^\circ$. What is the size of angle $\hat{D}$?"
            )
            mc_opts_all = [
                MultipleChoiceOption(option_id="A", label_sa_latex=r"$65^\circ$"),
                MultipleChoiceOption(option_id="B", label_sa_latex=r"$115^\circ$"),
                MultipleChoiceOption(option_id="C", label_sa_latex=r"$90^\circ$"),
                MultipleChoiceOption(option_id="D", label_sa_latex=r"$25^\circ$"),
            ]
            visual = EuclideanSVGPayload(
                diagram_type="GEOMETRIC_2D_FIGURE_ANGLES",
                vertices={
                    "A": (-3.0, 2.0),
                    "B": (3.0, 2.0),
                    "C": (-3.0, -2.0),
                    "D": (3.0, -2.0),
                },
                segments=[("A", "B"), ("C", "D"), ("A", "D")],
                angle_labels_sa={"A": r"65^\circ", "D": r"\hat{D}"},
                given_facts_sa=["Line AB is parallel to line CD"],
            )
            canonical_val = "65"
            hint_1 = (
                r"Socratic Hint 1: Alternate angles between parallel lines $AB$ and $CD$ are equal."
            )
            hint_2 = (
                r"Guided Step: Angle $\hat{D}$ is equal to angle $\hat{A}$, "
                r"so angle $\hat{D}$ is $65^\circ$."
            )

        # 5. 2D shape symmetry, circles, tessellations, and grid properties
        elif any(
            kw in concept_lower
            for kw in (
                "2d",
                "symmetry",
                "symmetrical",
                "tessellat",
                "grid",
                "compass",
                "circle",
                "turn",
                "rotate",
                "reflect",
                "translat",
                "pattern",
                "shape",
            )
        ):
            prompt = (
                r"A square is a regular $2\text{D}$ polygon with $4$ equal straight sides and $4$ right angles. "
                r"How many lines of symmetry does a square have?"
            )
            mc_opts_all = [
                MultipleChoiceOption(option_id="A", label_sa_latex=r"$4$"),
                MultipleChoiceOption(option_id="B", label_sa_latex=r"$2$"),
                MultipleChoiceOption(option_id="C", label_sa_latex=r"$8$"),
                MultipleChoiceOption(option_id="D", label_sa_latex=r"$1$"),
            ]
            visual = EuclideanSVGPayload(
                diagram_type="GEOMETRIC_2D_SHAPE_PROPERTIES",
                vertices={
                    "A": (0.0, 0.0),
                    "B": (4.0, 0.0),
                    "C": (4.0, 4.0),
                    "D": (0.0, 4.0),
                },
                segments=[("A", "B"), ("B", "C"), ("C", "D"), ("D", "A")],
                angle_labels_sa={"A": r"90^\circ"},
                given_facts_sa=["Square ABCD with 4 equal sides and 4 lines of symmetry"],
            )
            canonical_val = "4"
            hint_1 = (
                r"Socratic Hint 1: Count the vertical, horizontal, and two diagonal lines of symmetry of square $ABCD$."
            )
            hint_2 = r"Guided Step: A square has $4$ lines of symmetry."

        else:
            raise NotImplementedError(
                f"SeniorPhaseStraightLineGeometryGenerator has no verified sub-dispatcher for node '{node.id}' ({node.micro_concept})"
            )

        return GeneratedProblemBundle(
            node_id=node.id,
            cognitive_level=cognitive_level,
            prompt_sa_latex=prompt,
            required_ast_form=RequiredASTForm.ANY_EQUIVALENT,
            expected_arity=1,
            expect_integer=True,
            visual_payload=visual,
            mc_options=mc_opts_all if need_mc else None,
            seed_parameters={"seed": seed or 0, "cognitive_level": cognitive_level},
            canonical_expr_strings=[canonical_val],
            correct_option_id="A" if need_mc else None,
            socratic_steps=[
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=hint_1,
                    expected_sub_answer_exprs=[canonical_val],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=hint_2,
                    expected_sub_answer_exprs=[canonical_val],
                ),
            ],
        )
