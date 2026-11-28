"""Parametric visual JSON generators for fnc, ana/anl, trg, dth, and sta nodes."""

import random

from app.curriculum.loader import NodeRecord
from app.curriculum.strands import extract_topic_prefix
from app.db.models import AssessmentModalityEnum
from app.generators.base import (
    CartesianGraphPayload,
    EuclideanSVGPayload,
    GeneratedProblemBundle,
    MultipleChoiceOption,
    QuestionGenerator,
    SocraticStepServerOnly,
    StatisticsChartPayload,
)
from app.generators.registry import register_node_generator, register_prefix_generator
from app.notation.ast_forms import RequiredASTForm


def _wrap_math(expr_latex: str) -> str:
    stripped = expr_latex.strip()
    if stripped.startswith("$") and stripped.endswith("$"):
        return stripped
    return f"${stripped}$"


def _build_mc_options(
    correct_latex: str,
    distractors_latex: list[str],
    rng: random.Random,
) -> tuple[list[MultipleChoiceOption], str]:
    items = [("CORRECT", _wrap_math(correct_latex))] + [
        (f"D{idx}", _wrap_math(d)) for idx, d in enumerate(distractors_latex[:3], start=1)
    ]
    rng.shuffle(items)
    option_letters = ["A", "B", "C", "D"]
    options: list[MultipleChoiceOption] = []
    correct_id = "A"
    for idx, (tag, label) in enumerate(items):
        opt_id = option_letters[idx]
        if tag == "CORRECT":
            correct_id = opt_id
        options.append(MultipleChoiceOption(option_id=opt_id, label_sa_latex=label))
    return options, correct_id


@register_node_generator("gr10_ana_004")
class AnalyticalMidpointGenerator(QuestionGenerator):
    """Generates analytical geometry midpoint problems enforcing SA semicolon coordinates (x; y)."""

    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        rng = random.Random(seed if seed is not None else hash((node.id, cognitive_level)))
        x1, y1 = 1, "-5/2"
        x2, y2 = 4, "0"
        mid_x_str, mid_y_str = "5/2", "-5/4"

        mc_opts = None
        correct_opt = None
        if is_placement_mc or node.assessment_modality == AssessmentModalityEnum.CONCEPTUAL_MC:
            mc_opts = [
                MultipleChoiceOption(option_id="A", label_sa_latex=r"$\left(2{,}5;\ -1{,}25\right)$"),
                MultipleChoiceOption(option_id="B", label_sa_latex=r"$\left(1{,}5;\ -1{,}25\right)$"),
                MultipleChoiceOption(option_id="C", label_sa_latex=r"$\left(2{,}5;\ 1{,}25\right)$"),
                MultipleChoiceOption(option_id="D", label_sa_latex=r"$\left(5;\ -2{,}5\right)$"),
            ]
            correct_opt = "A"

        return GeneratedProblemBundle(
            node_id=node.id,
            cognitive_level=cognitive_level,
            prompt_sa_latex=(
                r"Determine the coordinates of the midpoint $M(x;\ y)$ of the line segment joining "
                r"$A\left(1;\ -2{,}5\right)$ and $B\left(4;\ 0\right)$."
            ),
            required_ast_form=RequiredASTForm.ANY_EQUIVALENT,
            expected_arity=2,
            visual_payload=CartesianGraphPayload(
                x_domain=(-5.0, 6.0),
                y_range=(-5.0, 5.0),
                labelled_points_sa=["A(1; -2,5)", "B(4; 0)"],
            ),
            mc_options=mc_opts,
            seed_parameters={"x1": x1, "y1": y1, "x2": x2, "y2": y2, "seed": rng.randint(1, 1000)},
            canonical_expr_strings=[mid_x_str, mid_y_str],
            correct_option_id=correct_opt,
            socratic_steps=[
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=(
                        r"Socratic Hint 1: Apply the midpoint formula "
                        r"$M\left(\frac{x_1 + x_2}{2};\ \frac{y_1 + y_2}{2}\right)$ "
                        r"using a semicolon between coordinates."
                    ),
                    expected_sub_answer_exprs=[mid_x_str, mid_y_str],
                    expected_arity=2,
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        r"Guided Step: Calculate $\frac{1 + 4}{2} = 2{,}5$ and "
                        r"$\frac{-2{,}5 + 0}{2} = -1{,}25$, then write $(2{,}5;\ -1{,}25)$."
                    ),
                    expected_sub_answer_exprs=[mid_x_str, mid_y_str],
                    expected_arity=2,
                ),
            ],
        )


@register_prefix_generator("fnc")
class FunctionsGraphsPrefixGenerator(QuestionGenerator):
    """Strict sub-skill-verified generator for FET Functions and Graphs (fnc)."""

    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        prefix = extract_topic_prefix(node.id)
        if prefix != "fnc":
            raise NotImplementedError(
                f"FunctionsGraphsPrefixGenerator cannot handle prefix '{prefix}' for node '{node.id}'"
            )

        rng = random.Random(seed if seed is not None else hash((node.id, cognitive_level)))
        concept = node.micro_concept.lower()
        need_mc = is_placement_mc or node.assessment_modality == AssessmentModalityEnum.CONCEPTUAL_MC

        # 1. Logarithm f(x) = log_b(x)
        if any(kw in concept for kw in ("logarithm", "log_b", "log")):
            base_b = rng.choice([2, 3, 5])
            exp_y = rng.choice([2, 3])
            x_val = base_b**exp_y
            canonical_str = str(exp_y)
            correct_latex = str(exp_y)
            prompt = rf"Given the logarithmic function $f(x) = \log_{{{base_b}}}(x)$, calculate $f({x_val})$."
            distractors = [str(base_b), str(x_val), str(exp_y + 1)]
            visual = CartesianGraphPayload(
                x_domain=(0.1, 10.0),
                y_range=(-5.0, 5.0),
                functions_latex=[rf"f(x) = \log_{{{base_b}}}(x)"],
                labelled_points_sa=["(1; 0)", f"({x_val}; {exp_y})"],
            )
            hint_1 = rf"Socratic Hint 1: Rewrite $y = \log_{{{base_b}}}({x_val})$ in exponential form ${base_b}^y = {x_val}$."
            hint_2 = rf"Guided Step: Since ${base_b}^{exp_y} = {x_val}$, $f({x_val}) = {exp_y}$."
            req_form = RequiredASTForm.ANY_EQUIVALENT
            expect_int = True

        # 2. Inverse functions f^{-1}(x)
        elif any(kw in concept for kw in ("inverse", "one-to-one", "many-to-one")):
            m_val = rng.choice([2, 3, 4])
            x_in = m_val * rng.choice([2, 3, 4])
            ans_val = x_in // m_val
            canonical_str = str(ans_val)
            correct_latex = str(ans_val)
            prompt = (
                rf"Given the linear function $f(x) = {m_val}x$ and its inverse $f^{{-1}}(x) = \frac{{x}}{{{m_val}}}$, "
                rf"evaluate $f^{{-1}}({x_in})$."
            )
            distractors = [str(m_val * x_in), str(x_in - m_val), str(-ans_val)]
            visual = CartesianGraphPayload(
                x_domain=(-10.0, 10.0),
                y_range=(-10.0, 10.0),
                functions_latex=[f"f(x) = {m_val}x", rf"f^{{-1}}(x) = \frac{{x}}{{{m_val}}}", "y = x"],
                labelled_points_sa=[f"({ans_val}; {x_in})", f"({x_in}; {ans_val})"],
            )
            hint_1 = rf"Socratic Hint 1: Substitute $x = {x_in}$ into the inverse rule $f^{{-1}}(x) = \frac{{x}}{{{m_val}}}$."
            hint_2 = rf"Guided Step: $f^{{-1}}({x_in}) = \frac{{{x_in}}}{{{m_val}}} = {ans_val}$."
            req_form = RequiredASTForm.ANY_EQUIVALENT
            expect_int = True

        # 3. Hyperbola f(x) = a/(x + p) + q
        elif any(kw in concept for kw in ("hyperbol", "asymptote")):
            a_val = rng.choice([2, 4, 6])
            p_val = rng.choice([1, 2, 3])
            q_val = rng.choice([2, 3, 5])
            canonical_str = str(q_val)
            correct_latex = str(q_val)
            prompt = (
                rf"Given the hyperbola $f(x) = \frac{{{a_val}}}{{x + {p_val}}} + {q_val}$, "
                r"state the constant value $k$ for the horizontal asymptote $y = k$."
            )
            distractors = [str(-p_val), str(p_val), str(a_val)]
            visual = CartesianGraphPayload(
                x_domain=(-10.0, 10.0),
                y_range=(-10.0, 10.0),
                functions_latex=[rf"f(x) = \frac{{{a_val}}}{{x + {p_val}}} + {q_val}"],
                labelled_points_sa=[f"x = -{p_val}", f"y = {q_val}"],
            )
            hint_1 = r"Socratic Hint 1: For $f(x) = \frac{a}{x + p} + q$, the horizontal asymptote is $y = q$."
            hint_2 = rf"Guided Step: The horizontal asymptote is $y = {q_val}$, so $k = {q_val}$."
            req_form = RequiredASTForm.ANY_EQUIVALENT
            expect_int = True

        # 4. Exponential f(x) = a*b^(x + p) + q
        elif "exponential" in concept and "quadratic" not in concept:
            b_base = rng.choice([2, 3])
            q_val = rng.choice([1, 2, 4])
            y_int = 1 + q_val
            canonical_str = str(y_int)
            correct_latex = str(y_int)
            prompt = (
                rf"Given the exponential function $f(x) = {b_base}^x + {q_val}$, "
                r"calculate the $y$-intercept value $f(0)$."
            )
            distractors = [str(q_val), str(b_base + q_val), "0"]
            visual = CartesianGraphPayload(
                x_domain=(-5.0, 5.0),
                y_range=(-2.0, 10.0),
                functions_latex=[f"f(x) = {b_base}^x + {q_val}"],
                labelled_points_sa=[f"(0; {y_int})"],
            )
            hint_1 = rf"Socratic Hint 1: Substitute $x = 0$ into $f(x) = {b_base}^x + {q_val}$ and recall ${b_base}^0 = 1$."
            hint_2 = rf"Guided Step: $f(0) = {b_base}^0 + {q_val} = 1 + {q_val} = {y_int}$."
            req_form = RequiredASTForm.ANY_EQUIVALENT
            expect_int = True

        # 5. Parabola / Quadratic / Average gradient on a curve
        elif any(
            kw in concept
            for kw in ("parabola", "quadratic", "turning point", "axis of symmetry", "average gradient", "curve")
        ):
            a_val = rng.choice([1, 2])
            p_val = rng.choice([1, 2, 3])
            q_val = rng.choice([2, 4, 5])
            canonical_str = str(q_val)
            correct_latex = str(q_val)
            a_prefix = f"{a_val}" if a_val > 1 else ""
            prompt = (
                rf"Given the parabola $f(x) = {a_prefix}(x - {p_val})^2 + {q_val}$, "
                r"state the minimum $y$-value (the $y$-coordinate of the turning point)."
            )
            distractors = [str(-q_val), str(p_val), str(-p_val)]
            visual = CartesianGraphPayload(
                x_domain=(-8.0, 8.0),
                y_range=(-5.0, 12.0),
                functions_latex=[f"f(x) = {a_prefix}(x - {p_val})^2 + {q_val}"],
                labelled_points_sa=[f"({p_val}; {q_val})"],
            )
            hint_1 = r"Socratic Hint 1: The turning point of $f(x) = a(x - p)^2 + q$ has coordinates $(p;\ q)$."
            hint_2 = rf"Guided Step: At $x = {p_val}$, the minimum $y$-value is $q = {q_val}$."
            req_form = RequiredASTForm.ANY_EQUIVALENT
            expect_int = True

        # 6. Linear functions & function representations
        elif any(
            kw in concept
            for kw in (
                "function",
                "linear",
                "tabular",
                "graphical",
                "domain",
                "range",
                "intercept",
                "shift",
                "stretch",
                "input",
                "output",
            )
        ):
            m_val = rng.choice([2, 3, 4])
            c_val = rng.choice([1, 2, 5])
            canonical_str = str(c_val)
            correct_latex = str(c_val)
            prompt = f"Given the function $f(x) = {m_val}x + {c_val}$, determine the $y$-intercept value $f(0)$."
            distractors = [str(m_val), str(-c_val), "0"]
            visual = CartesianGraphPayload(
                x_domain=(-10.0, 10.0),
                y_range=(-10.0, 10.0),
                functions_latex=[f"f(x) = {m_val}x + {c_val}"],
                labelled_points_sa=[f"(0; {c_val})"],
            )
            hint_1 = "Socratic Hint 1: Substitute $x = 0$ into $f(x)$ to find the $y$-intercept."
            hint_2 = rf"Guided Step: $f(0) = {m_val}(0) + {c_val} = {c_val}$."
            req_form = RequiredASTForm.ANY_EQUIVALENT
            expect_int = True

        else:
            raise NotImplementedError(
                f"FunctionsGraphsPrefixGenerator has no verified sub-dispatcher for node '{node.id}' ({node.micro_concept})"
            )

        mc_opts, correct_opt = _build_mc_options(correct_latex, distractors, rng) if need_mc else (None, None)
        return GeneratedProblemBundle(
            node_id=node.id,
            cognitive_level=cognitive_level,
            prompt_sa_latex=prompt,
            required_ast_form=req_form,
            expected_arity=1,
            expect_integer=expect_int,
            visual_payload=visual,
            mc_options=mc_opts,
            seed_parameters={"seed": seed or 0, "cognitive_level": cognitive_level},
            canonical_expr_strings=[canonical_str],
            correct_option_id=correct_opt,
            socratic_steps=[
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=hint_1,
                    expected_sub_answer_exprs=[canonical_str],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=hint_2,
                    expected_sub_answer_exprs=[canonical_str],
                ),
            ],
        )


@register_prefix_generator("ana", "anl")
class AnalyticalGeometryPrefixGenerator(QuestionGenerator):
    """Strict sub-skill-verified generator for FET Analytical Geometry (ana/anl)."""

    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        prefix = extract_topic_prefix(node.id)
        if prefix not in {"ana", "anl"}:
            raise NotImplementedError(
                f"AnalyticalGeometryPrefixGenerator cannot handle prefix '{prefix}' for node '{node.id}'"
            )

        rng = random.Random(seed if seed is not None else hash((node.id, cognitive_level)))
        concept = node.micro_concept.lower()
        need_mc = is_placement_mc or node.assessment_modality == AssessmentModalityEnum.CONCEPTUAL_MC

        # 1. Circle equation & tangent to circle
        if any(kw in concept for kw in ("circle", "centre", "radius", "tangent")):
            r_val = rng.choice([3, 4, 5, 6])
            r_sq = r_val**2
            canonical_str = str(r_val)
            correct_latex = str(r_val)
            prompt = (
                rf"Given the circle equation $(x - 2)^2 + (y + 1)^2 = {r_sq}$, "
                r"determine the length of the radius $r$."
            )
            distractors = [str(r_sq), str(2 * r_val), "2"]
            visual = CartesianGraphPayload(
                x_domain=(-10.0, 10.0),
                y_range=(-10.0, 10.0),
                functions_latex=[f"(x - 2)^2 + (y + 1)^2 = {r_sq}"],
                labelled_points_sa=["C(2; -1)"],
            )
            hint_1 = rf"Socratic Hint 1: In $(x - a)^2 + (y - b)^2 = r^2$, we have $r^2 = {r_sq}$."
            hint_2 = rf"Guided Step: $r = \sqrt{{{r_sq}}} = {r_val}$."

        # 2. Angle of inclination
        elif any(kw in concept for kw in ("inclination", "tan(theta)", "intersecting straight lines")):
            canonical_str = "45"
            correct_latex = "45"
            prompt = (
                r"A straight line has gradient $m = 1$ and angle of inclination $\theta \in [0^\circ;\ 180^\circ]$ "
                r"satisfying $\tan\theta = 1$. Determine $\theta$ in degrees."
            )
            distractors = ["30", "60", "135"]
            visual = CartesianGraphPayload(
                x_domain=(-5.0, 5.0),
                y_range=(-5.0, 5.0),
                functions_latex=["y = x + 1"],
                labelled_points_sa=["(-1; 0)", "(0; 1)"],
            )
            hint_1 = r"Socratic Hint 1: Recall the special angle in $[0^\circ;\ 90^\circ]$ where $\tan\theta = 1$."
            hint_2 = r"Guided Step: Since $\tan(45^\circ) = 1$, $\theta = 45^\circ$."

        # 3. Distance formula
        elif "distance" in concept:
            x1, y1 = 1, 2
            x2, y2 = 4, 6
            dist_val = 5
            canonical_str = str(dist_val)
            correct_latex = str(dist_val)
            prompt = (
                rf"Calculate the distance $AB$ between the points $A({x1};\ {y1})$ and $B({x2};\ {y2})$ "
                r"in the Cartesian plane."
            )
            distractors = ["7", "25", "4"]
            visual = CartesianGraphPayload(
                x_domain=(-2.0, 8.0),
                y_range=(-2.0, 8.0),
                labelled_points_sa=[f"A({x1}; {y1})", f"B({x2}; {y2})"],
            )
            hint_1 = r"Socratic Hint 1: Use $AB = \sqrt{(x_2 - x_1)^2 + (y_2 - y_1)^2}$."
            hint_2 = r"Guided Step: $AB = \sqrt{(4 - 1)^2 + (6 - 2)^2} = \sqrt{9 + 16} = 5$."

        # 4. Gradient, parallel/perpendicular lines, straight line equation
        elif any(
            kw in concept
            for kw in (
                "gradient",
                "parallel",
                "perpendicular",
                "collinear",
                "straight line",
                "equation of a line",
                "midpoint",
                "cartesian",
                "analytical",
            )
        ):
            m_val = rng.choice([2, 3, 4])
            x1, y1 = 1, 2
            x2 = 3
            y2 = y1 + m_val * (x2 - x1)
            canonical_str = str(m_val)
            correct_latex = str(m_val)
            prompt = (
                rf"Determine the gradient $m_{{AB}}$ of the line segment joining "
                rf"$A({x1};\ {y1})$ and $B({x2};\ {y2})$."
            )
            distractors = [str(-m_val), str(y2 - y1), str(x2 - x1)]
            visual = CartesianGraphPayload(
                x_domain=(-5.0, 8.0),
                y_range=(-5.0, 12.0),
                functions_latex=[f"y = {m_val}x + {y1 - m_val * x1}"],
                labelled_points_sa=[f"A({x1}; {y1})", f"B({x2}; {y2})"],
            )
            hint_1 = r"Socratic Hint 1: Apply the gradient formula $m_{AB} = \frac{y_2 - y_1}{x_2 - x_1}$."
            hint_2 = rf"Guided Step: $m_{{AB}} = \frac{{{y2} - {y1}}}{{{x2} - {x1}}} = {m_val}$."

        else:
            raise NotImplementedError(
                f"AnalyticalGeometryPrefixGenerator has no verified sub-dispatcher for node '{node.id}' ({node.micro_concept})"
            )

        mc_opts, correct_opt = _build_mc_options(correct_latex, distractors, rng) if need_mc else (None, None)
        return GeneratedProblemBundle(
            node_id=node.id,
            cognitive_level=cognitive_level,
            prompt_sa_latex=prompt,
            required_ast_form=RequiredASTForm.ANY_EQUIVALENT,
            expected_arity=1,
            expect_integer=True,
            visual_payload=visual,
            mc_options=mc_opts,
            seed_parameters={"seed": seed or 0, "cognitive_level": cognitive_level},
            canonical_expr_strings=[canonical_str],
            correct_option_id=correct_opt,
            socratic_steps=[
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=hint_1,
                    expected_sub_answer_exprs=[canonical_str],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=hint_2,
                    expected_sub_answer_exprs=[canonical_str],
                ),
            ],
        )


@register_prefix_generator("trg")
class TrigonometryPrefixGenerator(QuestionGenerator):
    """Strict sub-skill-verified generator for FET Trigonometry (trg)."""

    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        prefix = extract_topic_prefix(node.id)
        if prefix != "trg":
            raise NotImplementedError(
                f"TrigonometryPrefixGenerator cannot handle prefix '{prefix}' for node '{node.id}'"
            )

        rng = random.Random(seed if seed is not None else hash((node.id, cognitive_level)))
        concept = node.micro_concept.lower()
        need_mc = is_placement_mc or node.assessment_modality == AssessmentModalityEnum.CONCEPTUAL_MC

        # 1. Compound & double angles
        if any(kw in concept for kw in ("compound", "double angle", "2alpha", "alpha")):
            canonical_str = "1/2"
            correct_latex = r"\frac{1}{2}"
            prompt = (
                r"Using the double-angle identity $\cos(2\alpha) = 2\cos^2\alpha - 1$, "
                r"evaluate $\cos(60^\circ)$ as a simplified common fraction."
            )
            distractors = [r"\frac{\sqrt{3}}{2}", "1", r"-\frac{1}{2}"]
            req_form = RequiredASTForm.SIMPLIFIED_RATIONAL
            expect_int = False
            visual = EuclideanSVGPayload(
                diagram_type="TRIGONOMETRY_RIGHT_TRIANGLE",
                vertices={"O": (0.0, 0.0), "A": (1.0, 0.0), "B": (1.0, 1.732)},
                segments=[("O", "A"), ("A", "B"), ("O", "B")],
                angle_labels_sa={"O": r"60^\circ", "A": r"90^\circ"},
                given_facts_sa=["OA = 1", "OB = 2"],
            )
            hint_1 = r"Socratic Hint 1: Substitute $\alpha = 30^\circ$ where $\cos(30^\circ) = \frac{\sqrt{3}}{2}$."
            hint_2 = r"Guided Step: $\cos(60^\circ) = 2\left(\frac{3}{4}\right) - 1 = \frac{1}{2}$."

        # 2. Sine, cosine, and area rules
        elif any(kw in concept for kw in ("sine rule", "cosine rule", "area rule", "acute and obtuse")):
            canonical_str = "6"
            correct_latex = "6"
            prompt = (
                r"In $\triangle ABC$, $b = 4$, $c = 6$, and $\sin\hat{A} = \frac{1}{2}$. "
                r"Using the area rule $\text{Area} = \frac{1}{2}bc\sin\hat{A}$, calculate the area of $\triangle ABC$."
            )
            distractors = ["12", "24", "5"]
            req_form = RequiredASTForm.ANY_EQUIVALENT
            expect_int = True
            visual = EuclideanSVGPayload(
                diagram_type="TRIGONOMETRY_TRIANGLE_RULES",
                vertices={"A": (0.0, 0.0), "B": (6.0, 0.0), "C": (3.46, 2.0)},
                segments=[("A", "B"), ("B", "C"), ("A", "C")],
                angle_labels_sa={"A": r"30^\circ"},
                given_facts_sa=["b = 4", "c = 6", "sin A = 1/2"],
            )
            hint_1 = r"Socratic Hint 1: Substitute $b = 4$, $c = 6$, and $\sin\hat{A} = \frac{1}{2}$ into $\frac{1}{2}bc\sin\hat{A}$."
            hint_2 = r"Guided Step: $\text{Area} = \frac{1}{2}(4)(6)\left(\frac{1}{2}\right) = 6$."

        # 3. Reduction formulae & CAST quadrant diagrams
        elif any(kw in concept for kw in ("reduction", "180", "360", "90", "cast", "quadrant")):
            canonical_str = "1/2"
            correct_latex = r"\frac{1}{2}"
            prompt = (
                r"Using the reduction formula $\sin(180^\circ - \theta) = \sin\theta$, "
                r"evaluate $\sin(150^\circ)$ as a simplified common fraction."
            )
            distractors = [r"-\frac{1}{2}", r"\frac{\sqrt{3}}{2}", "1"]
            req_form = RequiredASTForm.SIMPLIFIED_RATIONAL
            expect_int = False
            visual = CartesianGraphPayload(
                x_domain=(-2.0, 2.0),
                y_range=(-2.0, 2.0),
                labelled_points_sa=["P(-sqrt(3); 1)", "150 deg"],
            )
            hint_1 = r"Socratic Hint 1: Write $150^\circ = 180^\circ - 30^\circ$ in Quadrant II where $\sin\theta > 0$."
            hint_2 = r"Guided Step: $\sin(150^\circ) = \sin(30^\circ) = \frac{1}{2}$."

        # 4. Trigonometric identities
        elif any(kw in concept for kw in ("identity", "identities", "quotient", "square identity")):
            canonical_str = "1"
            correct_latex = "1"
            prompt = r"Simplify the trigonometric expression using fundamental identities: $\sin^2\theta + \cos^2\theta$"
            distractors = ["0", r"\tan^2\theta", "2"]
            req_form = RequiredASTForm.ANY_EQUIVALENT
            expect_int = True
            visual = EuclideanSVGPayload(
                diagram_type="TRIGONOMETRY_RIGHT_TRIANGLE",
                vertices={"O": (0.0, 0.0), "A": (4.0, 0.0), "B": (4.0, 3.0)},
                segments=[("O", "A"), ("A", "B"), ("O", "B")],
                angle_labels_sa={"O": r"\theta", "A": r"90^\circ"},
                given_facts_sa=["sin^2(theta) + cos^2(theta) = 1"],
            )
            hint_1 = r"Socratic Hint 1: Recall the fundamental Pythagorean trigonometric identity for any angle $\theta$."
            hint_2 = r"Guided Step: $\sin^2\theta + \cos^2\theta = 1$."

        # 5. Special angles
        elif "special angle" in concept:
            canonical_str = "2"
            correct_latex = "2"
            prompt = (
                r"Evaluate without a calculator using special angles: "
                r"$2\sin(30^\circ) + \tan(45^\circ)$"
            )
            distractors = ["1", "3", "0"]
            req_form = RequiredASTForm.ANY_EQUIVALENT
            expect_int = True
            visual = EuclideanSVGPayload(
                diagram_type="TRIGONOMETRY_SPECIAL_ANGLES",
                vertices={"O": (0.0, 0.0), "A": (3.0, 0.0), "B": (3.0, 3.0)},
                segments=[("O", "A"), ("A", "B"), ("O", "B")],
                angle_labels_sa={"O": r"45^\circ", "A": r"90^\circ"},
                given_facts_sa=["sin(30 deg) = 1/2", "tan(45 deg) = 1"],
            )
            hint_1 = r"Socratic Hint 1: Substitute $\sin(30^\circ) = \frac{1}{2}$ and $\tan(45^\circ) = 1$."
            hint_2 = r"Guided Step: $2\left(\frac{1}{2}\right) + 1 = 1 + 1 = 2$."

        # 6. Trigonometric equations
        elif any(kw in concept for kw in ("equation", "general solution", "specific solution")):
            canonical_str = "30"
            correct_latex = "30"
            prompt = (
                r"Solve for the acute angle $\theta \in [0^\circ;\ 90^\circ]$ in degrees: "
                r"$2\sin\theta = 1$"
            )
            distractors = ["45", "60", "90"]
            req_form = RequiredASTForm.ANY_EQUIVALENT
            expect_int = True
            visual = CartesianGraphPayload(
                x_domain=(0.0, 90.0),
                y_range=(0.0, 1.5),
                functions_latex=[r"y = \sin(\theta)", "y = 0{,}5"],
                labelled_points_sa=["(30; 0,5)"],
            )
            hint_1 = r"Socratic Hint 1: Divide both sides by $2$ to get $\sin\theta = \frac{1}{2}$."
            hint_2 = r"Guided Step: For $\theta \in [0^\circ;\ 90^\circ]$, $\sin(30^\circ) = \frac{1}{2}$, so $\theta = 30^\circ$."

        # 7. Right-angled triangle trigonometric ratios & 2D problems
        elif any(
            kw in concept
            for kw in ("right-angled", "ratio", "sin", "cos", "tan", "cosec", "sec", "cot", "two-dimensional")
        ):
            opp, adj, hyp = 3, 4, 5
            canonical_str = "3/5"
            correct_latex = r"\frac{3}{5}"
            prompt = (
                rf"In right-angled $\triangle ABC$ with $\hat{{B}} = 90^\circ$, the side opposite $\theta$ is "
                rf"${opp}$, the adjacent side is ${adj}$, and the hypotenuse is ${hyp}$. "
                r"Determine $\sin\theta$ as a simplified fraction."
            )
            distractors = [r"\frac{4}{5}", r"\frac{3}{4}", r"\frac{5}{3}"]
            req_form = RequiredASTForm.SIMPLIFIED_RATIONAL
            expect_int = False
            visual = EuclideanSVGPayload(
                diagram_type="TRIGONOMETRY_RIGHT_TRIANGLE",
                vertices={"A": (0.0, 0.0), "B": (4.0, 0.0), "C": (4.0, 3.0)},
                segments=[("A", "B"), ("B", "C"), ("A", "C")],
                angle_labels_sa={"A": r"\theta", "B": r"90^\circ"},
                given_facts_sa=["AB = 4", "BC = 3", "AC = 5"],
            )
            hint_1 = r"Socratic Hint 1: Recall $\sin\theta = \frac{\text{opposite}}{\text{hypotenuse}}$."
            hint_2 = r"Guided Step: $\sin\theta = \frac{3}{5}$."

        else:
            raise NotImplementedError(
                f"TrigonometryPrefixGenerator has no verified sub-dispatcher for node '{node.id}' ({node.micro_concept})"
            )

        mc_opts, correct_opt = _build_mc_options(correct_latex, distractors, rng) if need_mc else (None, None)
        return GeneratedProblemBundle(
            node_id=node.id,
            cognitive_level=cognitive_level,
            prompt_sa_latex=prompt,
            required_ast_form=req_form,
            expected_arity=1,
            expect_integer=expect_int,
            visual_payload=visual,
            mc_options=mc_opts,
            seed_parameters={"seed": seed or 0, "cognitive_level": cognitive_level},
            canonical_expr_strings=[canonical_str],
            correct_option_id=correct_opt,
            socratic_steps=[
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=hint_1,
                    expected_sub_answer_exprs=[canonical_str],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=hint_2,
                    expected_sub_answer_exprs=[canonical_str],
                ),
            ],
        )


@register_prefix_generator("dth", "sta")
class DataStatisticsPrefixGenerator(QuestionGenerator):
    """Strict sub-skill-verified generator for Data Handling and Statistics (dth/sta)."""

    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        prefix = extract_topic_prefix(node.id)
        if prefix not in {"dth", "sta"}:
            raise NotImplementedError(
                f"DataStatisticsPrefixGenerator cannot handle prefix '{prefix}' for node '{node.id}'"
            )

        rng = random.Random(seed if seed is not None else hash((node.id, cognitive_level)))
        concept = node.micro_concept.lower()
        need_mc = is_placement_mc or node.assessment_modality == AssessmentModalityEnum.CONCEPTUAL_MC

        # 1. GET data-handling probability & trials
        if any(
            kw in concept
            for kw in (
                "probability",
                "experiment",
                "outcome",
                "coin",
                "die",
                "spinner",
                "trial",
                "relative frequency",
                "tree diagram",
                "two-way",
                "contingency",
            )
        ):
            canonical_str = "15"
            correct_latex = "15"
            prompt = (
                r"In a probability experiment of $30$ trials recorded on the frequency chart, "
                r"Outcome $A$ occurred $15$ times, Outcome $B$ occurred $9$ times, and Outcome $C$ "
                r"occurred $6$ times. How many times did Outcome $A$ occur?"
            )
            distractors = ["9", "6", "30"]
            chart = StatisticsChartPayload(
                chart_kind="BAR",
                categories=["Outcome A", "Outcome B", "Outcome C"],
                values_sa=["15", "9", "6"],
            )
            hint_1 = r"Socratic Hint 1: Read the frequency bar height corresponding to Outcome $A$."
            hint_2 = r"Guided Step: Outcome $A$ occurred $15$ times."

        # 2. Scatter plots, bivariate correlation & regression
        elif any(
            kw in concept
            for kw in ("scatter", "regression", "correlation", "bivariate", "interpolation", "extrapolation")
        ):
            canonical_str = "14"
            correct_latex = "14"
            prompt = (
                r"A bivariate data set has least squares regression line $\hat{y} = 2 + 3x$. "
                r"Predict the value of $\hat{y}$ when $x = 4$."
            )
            distractors = ["10", "12", "18"]
            chart = StatisticsChartPayload(
                chart_kind="SCATTER",
                categories=["(1; 5)", "(2; 8)", "(3; 11)", "(4; 14)"],
                values_sa=["5", "8", "11", "14"],
            )
            hint_1 = r"Socratic Hint 1: Substitute $x = 4$ into the regression equation $\hat{y} = 2 + 3x$."
            hint_2 = r"Guided Step: $\hat{y} = 2 + 3(4) = 14$."

        # 3. Ogives, quartiles, IQR, range, and dispersion
        elif any(
            kw in concept
            for kw in ("ogive", "cumulative", "quartile", "interquartile", "iqr", "percentile", "range", "extreme", "box")
        ):
            q1, med, q3 = 12, 18, 26
            iqr = q3 - q1
            canonical_str = str(iqr)
            correct_latex = str(iqr)
            prompt = (
                rf"From the box-and-whisker summary where $Q_1 = {q1}$, $M = {med}$, and $Q_3 = {q3}$, "
                r"calculate the interquartile range ($\text{IQR} = Q_3 - Q_1$)."
            )
            distractors = [str(q3 + q1), str(med - q1), str(q3 - med)]
            chart = StatisticsChartPayload(
                chart_kind="BOX_AND_WHISKER",
                categories=["Min", "Q1", "Median", "Q3", "Max"],
                values_sa=["6", str(q1), str(med), str(q3), "34"],
            )
            hint_1 = rf"Socratic Hint 1: Subtract the lower quartile $Q_1 = {q1}$ from the upper quartile $Q_3 = {q3}$."
            hint_2 = rf"Guided Step: $\text{{IQR}} = {q3} - {q1} = {iqr}$."

        # 4. Central tendency (mean, median, mode)
        elif any(kw in concept for kw in ("mean", "median", "mode", "central tendency", "modal")):
            vals = [4, 6, 8, 10, 12]
            mean_val = sum(vals) // len(vals)
            canonical_str = str(mean_val)
            correct_latex = str(mean_val)
            prompt = (
                r"Calculate the mean (or median) of the ordered numerical data set: "
                r"$4;\ 6;\ 8;\ 10;\ 12$"
            )
            distractors = ["6", "10", "40"]
            chart = StatisticsChartPayload(
                chart_kind="BAR",
                categories=["Item 1", "Item 2", "Item 3", "Item 4", "Item 5"],
                values_sa=["4", "6", "8", "10", "12"],
            )
            hint_1 = r"Socratic Hint 1: Sum the $5$ data values ($4 + 6 + 8 + 10 + 12 = 40$) and divide by $5$."
            hint_2 = r"Guided Step: $\bar{x} = \frac{40}{5} = 8$."

        # 5. Charts, tables, sampling, and data interpretation
        elif any(
            kw in concept
            for kw in (
                "tally",
                "frequency",
                "pictograph",
                "bar",
                "pie",
                "histogram",
                "polygon",
                "stem-and-leaf",
                "questionnaire",
                "population",
                "sample",
                "bias",
                "broken-line",
                "data",
                "collect",
                "organize",
                "summarize",
                "compare",
                "predict",
                "analyze",
                "interval",
                "report",
            )
        ):
            c_kind = "PIE" if "pie" in concept else ("HISTOGRAM" if ("histogram" in concept or "interval" in concept) else "BAR")
            v1, v2, v3 = 12, 18, 10
            total_v = v1 + v2 + v3
            canonical_str = str(total_v)
            correct_latex = str(total_v)
            prompt = (
                rf"A statistical chart records frequencies of ${v1}$, ${v2}$, and ${v3}$ across three categories. "
                r"Calculate the total frequency."
            )
            distractors = [str(v2), str(v1 + v2), str(total_v + 10)]
            chart = StatisticsChartPayload(
                chart_kind=c_kind,
                categories=["Category A", "Category B", "Category C"],
                values_sa=[str(v1), str(v2), str(v3)],
            )
            hint_1 = rf"Socratic Hint 1: Add the category frequencies ${v1}$, ${v2}$, and ${v3}$."
            hint_2 = rf"Guided Step: ${v1} + {v2} + {v3} = {total_v}$."

        else:
            raise NotImplementedError(
                f"DataStatisticsPrefixGenerator has no verified sub-dispatcher for node '{node.id}' ({node.micro_concept})"
            )

        mc_opts, correct_opt = _build_mc_options(correct_latex, distractors, rng) if need_mc else (None, None)
        return GeneratedProblemBundle(
            node_id=node.id,
            cognitive_level=cognitive_level,
            prompt_sa_latex=prompt,
            required_ast_form=RequiredASTForm.ANY_EQUIVALENT,
            expected_arity=1,
            expect_integer=True,
            visual_payload=chart,
            mc_options=mc_opts,
            seed_parameters={"seed": seed or 0, "cognitive_level": cognitive_level},
            canonical_expr_strings=[canonical_str],
            correct_option_id=correct_opt,
            socratic_steps=[
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=hint_1,
                    expected_sub_answer_exprs=[canonical_str],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=hint_2,
                    expected_sub_answer_exprs=[canonical_str],
                ),
            ],
        )
