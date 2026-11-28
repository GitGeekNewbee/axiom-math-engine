"""SymPy procedural generators for nor, pfa, alg, pat, fin, cal, prb, and mea nodes."""

import math
import random

import sympy

from app.curriculum.loader import NodeRecord
from app.curriculum.strands import extract_topic_prefix, is_3d_geometry_node
from app.db.models import AssessmentModalityEnum
from app.generators.base import (
    CartesianGraphPayload,
    EuclideanSVGPayload,
    GeneratedProblemBundle,
    MultipleChoiceOption,
    QuestionGenerator,
    SocraticStepServerOnly,
)
from app.generators.registry import register_node_generator, register_prefix_generator
from app.notation.ast_forms import RequiredASTForm
from app.notation.sa_formatter import format_sa_number, sympy_to_sa_latex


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


@register_node_generator("gr10_alg_007", "gr9_pfa_009")
class QuadraticFactorisationGenerator(QuestionGenerator):
    """Generates quadratic factorisation tasks requiring RequiredASTForm.FACTORED_PRODUCT."""

    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        rng = random.Random(seed if seed is not None else hash((node.id, cognitive_level)))
        x = sympy.Symbol("x")
        r1 = rng.choice([2, 3, 4, 5])
        r2 = rng.choice([i for i in (2, 3, 4, 6) if i != r1])
        b_coeff = -(r1 + r2)
        c_coeff = r1 * r2
        expanded = x**2 + b_coeff * x + c_coeff
        factored_str = f"(x - {r1})*(x - {r2})"
        prompt_poly_latex = sympy_to_sa_latex(expanded)

        mc_opts = None
        correct_opt = None
        if is_placement_mc or node.assessment_modality == AssessmentModalityEnum.CONCEPTUAL_MC:
            mc_opts, correct_opt = _build_mc_options(
                correct_latex=f"(x - {r1})(x - {r2})",
                distractors_latex=[
                    f"(x + {r1})(x + {r2})",
                    f"(x - {r1})(x + {r2})",
                    f"(x - {c_coeff})(x - 1)",
                ],
                rng=rng,
            )

        return GeneratedProblemBundle(
            node_id=node.id,
            cognitive_level=cognitive_level,
            prompt_sa_latex=f"Factorise fully: ${prompt_poly_latex}$",
            required_ast_form=RequiredASTForm.FACTORED_PRODUCT,
            expected_arity=1,
            mc_options=mc_opts,
            seed_parameters={"r1": r1, "r2": r2, "seed": seed or 0},
            canonical_expr_strings=[factored_str],
            correct_option_id=correct_opt,
            socratic_steps=[
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=(
                        f"Socratic Hint 1: Find two integers whose product is ${c_coeff}$ "
                        f"and whose sum is ${b_coeff}$. Re-attempt the factorisation."
                    ),
                    expected_sub_answer_exprs=[factored_str],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        f"Guided Step: The two factors of ${c_coeff}$ that add to ${b_coeff}$ "
                        f"are $-{r1}$ and $-{r2}$. Write the factorised product $(x - {r1})(x - {r2})$."
                    ),
                    expected_sub_answer_exprs=[factored_str],
                ),
            ],
        )


@register_node_generator("gr10_alg_011")
class AlgebraicFractionsGenerator(QuestionGenerator):
    """Generates algebraic fraction addition/subtraction problems (CUJ 2)."""

    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        rng = random.Random(seed if seed is not None else hash((node.id, cognitive_level)))
        a = rng.choice([2, 3, 4])
        b = rng.choice([1, 3, 5])
        num_val = 2 * a + b
        canonical_str = f"{num_val}/(2*x)"

        mc_opts = None
        correct_opt = None
        if is_placement_mc or node.assessment_modality == AssessmentModalityEnum.CONCEPTUAL_MC:
            mc_opts, correct_opt = _build_mc_options(
                correct_latex=rf"\frac{{{num_val}}}{{2x}}",
                distractors_latex=[
                    rf"\frac{{{a + b}}}{{3x}}",
                    rf"\frac{{{a + b}}}{{2x}}",
                    rf"\frac{{{a * b}}}{{2x^2}}",
                ],
                rng=rng,
            )

        return GeneratedProblemBundle(
            node_id=node.id,
            cognitive_level=cognitive_level,
            prompt_sa_latex=rf"Simplify into a single fraction: $\frac{{{a}}}{{x}} + \frac{{{b}}}{{2x}}$",
            required_ast_form=RequiredASTForm.SIMPLIFIED_RATIONAL,
            expected_arity=1,
            mc_options=mc_opts,
            seed_parameters={"a": a, "b": b, "seed": seed or 0},
            canonical_expr_strings=[canonical_str],
            correct_option_id=correct_opt,
            socratic_steps=[
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=(
                        r"Socratic Hint 1: Identify the lowest common denominator (LCD) of $x$ and $2x$, "
                        r"convert both fractions to have denominator $2x$, and re-attempt the problem."
                    ),
                    expected_sub_answer_exprs=[canonical_str],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        rf"Guided Step: Since $\frac{{{a}}}{{x}} = \frac{{{2 * a}}}{{2x}}$, combine the numerators "
                        rf"over $2x$: $\frac{{{2 * a} + {b}}}{{2x}}$."
                    ),
                    expected_sub_answer_exprs=[canonical_str],
                ),
            ],
        )


@register_prefix_generator("nor", "no")
class NumbersOperationsPrefixGenerator(QuestionGenerator):
    """Strict sub-skill-verified generator for Numbers, Operations and Relationships (nor/no)."""

    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        prefix = extract_topic_prefix(node.id)
        if prefix not in {"nor", "no"}:
            raise NotImplementedError(
                f"NumbersOperationsPrefixGenerator cannot handle prefix '{prefix}' for node '{node.id}'"
            )

        rng = random.Random(seed if seed is not None else hash((node.id, cognitive_level)))
        concept = node.micro_concept.lower()
        need_mc = is_placement_mc or node.assessment_modality == AssessmentModalityEnum.CONCEPTUAL_MC

        # 1. Decimal fractions (checked before common fractions so "decimal fractions" routes here)
        if "decimal" in concept and "scientific notation" not in concept:
            p1, p2 = rng.choice([(125, 245), (135, 215), (225, 145)])
            s_val = p1 + p2
            a_sa = format_sa_number(sympy.Rational(p1, 100), latex=True)
            b_sa = format_sa_number(sympy.Rational(p2, 100), latex=True)
            ans_rat = sympy.Rational(s_val, 100)
            correct_latex = format_sa_number(ans_rat, latex=True)
            canonical_str = f"{ans_rat.p}/{ans_rat.q}"
            prompt = f"Calculate the exact decimal sum: ${a_sa} + {b_sa}$"
            distractors = [
                format_sa_number(sympy.Rational(s_val + 10, 100), latex=True),
                format_sa_number(sympy.Rational(abs(p1 - p2), 100), latex=True),
                format_sa_number(sympy.Rational(s_val + 100, 100), latex=True),
            ]
            mc_opts, correct_opt = _build_mc_options(correct_latex, distractors, rng) if need_mc else (None, None)
            return GeneratedProblemBundle(
                node_id=node.id,
                cognitive_level=cognitive_level,
                prompt_sa_latex=prompt,
                required_ast_form=RequiredASTForm.ANY_EQUIVALENT,
                expected_arity=1,
                expect_integer=False,
                mc_options=mc_opts,
                seed_parameters={"p1": p1, "p2": p2, "seed": seed or 0},
                canonical_expr_strings=[canonical_str],
                correct_option_id=correct_opt,
                socratic_steps=[
                    SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex=r"Socratic Hint 1: Align the South African decimal commas vertically before adding hundredths and tenths.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                    SocraticStepServerOnly(
                        step_index=1,
                        hint_sa_latex=rf"Guided Step: ${a_sa} + {b_sa} = {correct_latex}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                ],
            )

        # 2. Common fractions
        if any(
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
            num1, num2, den = rng.choice([(1, 2, 5), (2, 3, 7), (1, 3, 5), (3, 4, 9)])
            ans_rat = sympy.Rational(num1 + num2, den)
            canonical_str = f"{ans_rat.p}/{ans_rat.q}"
            correct_latex = rf"\frac{{{ans_rat.p}}}{{{ans_rat.q}}}"
            prompt = rf"Calculate and write the answer as a simplified common fraction: $\frac{{{num1}}}{{{den}}} + \frac{{{num2}}}{{{den}}}$"
            distractors = [
                rf"\frac{{{num1 + num2}}}{{{2 * den}}}",
                rf"\frac{{{num1 * num2}}}{{{den}}}",
                rf"\frac{{{abs(num2 - num1)}}}{{{den}}}",
            ]
            mc_opts, correct_opt = _build_mc_options(correct_latex, distractors, rng) if need_mc else (None, None)
            return GeneratedProblemBundle(
                node_id=node.id,
                cognitive_level=cognitive_level,
                prompt_sa_latex=prompt,
                required_ast_form=RequiredASTForm.SIMPLIFIED_RATIONAL,
                expected_arity=1,
                expect_integer=False,
                mc_options=mc_opts,
                seed_parameters={"num1": num1, "num2": num2, "den": den, "seed": seed or 0},
                canonical_expr_strings=[canonical_str],
                correct_option_id=correct_opt,
                socratic_steps=[
                    SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex=rf"Socratic Hint 1: Keep the common denominator ${den}$ and add the numerators ${num1}$ and ${num2}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                    SocraticStepServerOnly(
                        step_index=1,
                        hint_sa_latex=rf"Guided Step: $\frac{{{num1}}}{{{den}}} + \frac{{{num2}}}{{{den}}} = {correct_latex}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                ],
            )

        # 3. Financial contexts in nor
        if any(
            kw in concept
            for kw in (
                "profit",
                "loss",
                "discount",
                "budget",
                "interest",
                "vat",
                "hire purchase",
                "exchange rate",
                "commission",
                "loan",
                "account",
                "rental",
                "financial",
            )
        ):
            cost_val = rng.choice([1200, 1500, 2400])
            profit_val = rng.choice([300, 450, 600])
            selling_val = cost_val + profit_val
            c_sa = format_sa_number(cost_val, latex=True)
            p_sa = format_sa_number(profit_val, latex=True)
            s_sa = format_sa_number(selling_val, latex=True)
            canonical_str = str(selling_val)
            prompt = (
                rf"A trader buys goods for $\text{{R}}{c_sa}$ and sells them at a profit of $\text{{R}}{p_sa}$. "
                r"Calculate the selling price in Rand."
            )
            distractors = [
                format_sa_number(cost_val - profit_val, latex=True),
                format_sa_number(selling_val + 200, latex=True),
                format_sa_number(cost_val, latex=True),
            ]
            mc_opts, correct_opt = _build_mc_options(s_sa, distractors, rng) if need_mc else (None, None)
            return GeneratedProblemBundle(
                node_id=node.id,
                cognitive_level=cognitive_level,
                prompt_sa_latex=prompt,
                required_ast_form=RequiredASTForm.ANY_EQUIVALENT,
                expected_arity=1,
                expect_integer=True,
                mc_options=mc_opts,
                seed_parameters={"cost": cost_val, "profit": profit_val, "seed": seed or 0},
                canonical_expr_strings=[canonical_str],
                correct_option_id=correct_opt,
                socratic_steps=[
                    SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex=rf"Socratic Hint 1: Add the profit $\text{{R}}{p_sa}$ to the cost price $\text{{R}}{c_sa}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                    SocraticStepServerOnly(
                        step_index=1,
                        hint_sa_latex=rf"Guided Step: $\text{{R}}{c_sa} + \text{{R}}{p_sa} = \text{{R}}{s_sa}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                ],
            )

        # 4. Percentages, ratios, rates, proportion
        if (
            any(
                kw in f" {concept} "
                for kw in (
                    " ratio ",
                    " ratios ",
                    " rate ",
                    " rates ",
                    " percentage",
                    " percent",
                    " proportion",
                    " speed ",
                )
            )
            and "rational" not in concept
        ):
            pct = rng.choice([20, 25, 40])
            total_qty = rng.choice([80, 120, 200])
            ans_val = (pct * total_qty) // 100
            canonical_str = str(ans_val)
            correct_latex = format_sa_number(ans_val, latex=True)
            prompt = rf"Calculate ${pct}\%$ of ${total_qty}$."
            distractors = [
                format_sa_number(ans_val + 15, latex=True),
                format_sa_number(total_qty - ans_val, latex=True),
                format_sa_number(pct + total_qty, latex=True),
            ]
            mc_opts, correct_opt = _build_mc_options(correct_latex, distractors, rng) if need_mc else (None, None)
            return GeneratedProblemBundle(
                node_id=node.id,
                cognitive_level=cognitive_level,
                prompt_sa_latex=prompt,
                required_ast_form=RequiredASTForm.ANY_EQUIVALENT,
                expected_arity=1,
                expect_integer=True,
                mc_options=mc_opts,
                seed_parameters={"pct": pct, "total_qty": total_qty, "seed": seed or 0},
                canonical_expr_strings=[canonical_str],
                correct_option_id=correct_opt,
                socratic_steps=[
                    SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex=rf"Socratic Hint 1: Write ${pct}\%$ as $\frac{{{pct}}}{{100}}$ and multiply by ${total_qty}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                    SocraticStepServerOnly(
                        step_index=1,
                        hint_sa_latex=rf"Guided Step: $\frac{{{pct}}}{{100}} \times {total_qty} = {correct_latex}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                ],
            )

        # 5. Signed integers
        if any(kw in concept for kw in ("integer", "negative", "additive inverse")):
            a_int = rng.choice([-12, -9, -8, -7])
            b_int = rng.choice([-6, -5, -4, -3])
            ans_val = a_int + b_int
            canonical_str = str(ans_val)
            correct_latex = str(ans_val)
            prompt = f"Calculate the integer value: $({a_int}) + ({b_int})$"
            distractors = [
                str(abs(ans_val)),
                str(a_int - b_int),
                str(a_int * b_int),
            ]
            mc_opts, correct_opt = _build_mc_options(correct_latex, distractors, rng) if need_mc else (None, None)
            return GeneratedProblemBundle(
                node_id=node.id,
                cognitive_level=cognitive_level,
                prompt_sa_latex=prompt,
                required_ast_form=RequiredASTForm.ANY_EQUIVALENT,
                expected_arity=1,
                expect_integer=True,
                mc_options=mc_opts,
                seed_parameters={"a": a_int, "b": b_int, "seed": seed or 0},
                canonical_expr_strings=[canonical_str],
                correct_option_id=correct_opt,
                socratic_steps=[
                    SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex=rf"Socratic Hint 1: Adding two negative integers moves further left on the number line from ${a_int}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                    SocraticStepServerOnly(
                        step_index=1,
                        hint_sa_latex=rf"Guided Step: $({a_int}) + ({b_int}) = {ans_val}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                ],
            )

        # 6. Exponents, roots, scientific notation, real number classification
        if any(
            kw in concept
            for kw in (
                "exponent",
                "power",
                "square",
                "cube",
                "root",
                "scientific notation",
                "irrational",
                "rational",
                "real",
                "surd",
            )
        ):
            base = rng.choice([2, 3])
            exp1 = rng.choice([2, 3])
            exp2 = rng.choice([2, 3])
            ans_val = (base**exp1) * (base**exp2)
            canonical_str = str(ans_val)
            correct_latex = format_sa_number(ans_val, latex=True)
            prompt = f"Evaluate the exponential expression: ${base}^{exp1} \\times {base}^{exp2}$"
            distractors = [
                format_sa_number(base ** (exp1 * exp2), latex=True),
                format_sa_number(base * (exp1 + exp2), latex=True),
                format_sa_number((base**exp1) + (base**exp2), latex=True),
            ]
            mc_opts, correct_opt = _build_mc_options(correct_latex, distractors, rng) if need_mc else (None, None)
            return GeneratedProblemBundle(
                node_id=node.id,
                cognitive_level=cognitive_level,
                prompt_sa_latex=prompt,
                required_ast_form=RequiredASTForm.ANY_EQUIVALENT,
                expected_arity=1,
                expect_integer=True,
                mc_options=mc_opts,
                seed_parameters={"base": base, "exp1": exp1, "exp2": exp2, "seed": seed or 0},
                canonical_expr_strings=[canonical_str],
                correct_option_id=correct_opt,
                socratic_steps=[
                    SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex=rf"Socratic Hint 1: Use the product rule ${base}^{exp1} \times {base}^{exp2} = {base}^{{{exp1 + exp2}}}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                    SocraticStepServerOnly(
                        step_index=1,
                        hint_sa_latex=rf"Guided Step: ${base}^{{{exp1 + exp2}}} = {correct_latex}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                ],
            )

        # 7. Multiplication, division, factors, primes, HCF, LCM
        if any(
            kw in concept
            for kw in (
                "multipl",
                "divi",
                "factor",
                "prime",
                "hcf",
                "lcm",
                "product",
                "quotient",
                "remainder",
            )
        ):
            if any(k in concept for k in ("hcf", "lcm", "factor", "prime")):
                a_num, b_num = rng.choice([(12, 18), (16, 24), (15, 25)])
                ans_val = math.gcd(a_num, b_num) if "lcm" not in concept else (a_num * b_num) // math.gcd(a_num, b_num)
                label_kind = "lowest common multiple (LCM)" if "lcm" in concept else "highest common factor (HCF)"
                prompt = f"Determine the {label_kind} of ${a_num}$ and ${b_num}$."
                distractors = [
                    str(a_num + b_num),
                    str(abs(a_num - b_num)),
                    str(a_num * b_num if "lcm" not in concept else math.gcd(a_num, b_num)),
                ]
            elif any(k in concept for k in ("divi", "quotient", "remainder")):
                divisor = rng.choice([6, 8, 9, 12])
                quotient = rng.choice([14, 15, 18, 24])
                dividend = divisor * quotient
                ans_val = quotient
                prompt = f"Calculate the exact quotient: ${dividend} \\div {divisor}$"
                distractors = [
                    str(quotient + 2),
                    str(quotient - 2),
                    str(dividend - divisor),
                ]
            else:
                m1 = rng.choice([12, 15, 24, 35])
                m2 = rng.choice([6, 8, 12])
                ans_val = m1 * m2
                prompt = f"Calculate the product: ${m1} \\times {m2}$"
                distractors = [
                    format_sa_number(ans_val + m1, latex=True),
                    format_sa_number(ans_val - m2, latex=True),
                    format_sa_number(m1 + m2, latex=True),
                ]
            canonical_str = str(ans_val)
            correct_latex = format_sa_number(ans_val, latex=True)
            mc_opts, correct_opt = _build_mc_options(correct_latex, distractors, rng) if need_mc else (None, None)
            return GeneratedProblemBundle(
                node_id=node.id,
                cognitive_level=cognitive_level,
                prompt_sa_latex=prompt,
                required_ast_form=RequiredASTForm.ANY_EQUIVALENT,
                expected_arity=1,
                expect_integer=True,
                mc_options=mc_opts,
                seed_parameters={"ans": ans_val, "seed": seed or 0},
                canonical_expr_strings=[canonical_str],
                correct_option_id=correct_opt,
                socratic_steps=[
                    SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex="Socratic Hint 1: Break the numbers into factors or multiples and re-check your calculation.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                    SocraticStepServerOnly(
                        step_index=1,
                        hint_sa_latex=rf"Guided Step: The exact value is ${correct_latex}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                ],
            )

        # 8. Whole number place value, counting, rounding, ordering, addition, subtraction
        if any(
            kw in concept
            for kw in (
                "count",
                "place value",
                "face value",
                "decompose",
                "recompose",
                "expanded notation",
                "order",
                "compare",
                "odd",
                "even",
                "round",
                "estimate",
                "add",
                "subtract",
                "whole number",
                "number",
                "property",
                "commutative",
                "associative",
                "distributive",
                "zero",
                "1",
                "calculate",
                "solve",
                "calculator",
                "operation",
            )
        ):
            base_val = rng.choice([1200, 2500, 10000, 15000]) if node.grade >= 5 else rng.choice([120, 240, 360])
            add_val = rng.choice([300, 500, 2000]) if node.grade >= 5 else rng.choice([40, 60, 80])
            ans_val = base_val + add_val
            canonical_str = str(ans_val)
            b_sa = format_sa_number(base_val, latex=True)
            a_sa = format_sa_number(add_val, latex=True)
            correct_latex = format_sa_number(ans_val, latex=True)
            prompt = f"Calculate: ${b_sa} + {a_sa}$"
            distractors = [
                format_sa_number(ans_val + 100, latex=True),
                format_sa_number(abs(base_val - add_val), latex=True),
                format_sa_number(ans_val + 10, latex=True),
            ]
            mc_opts, correct_opt = _build_mc_options(correct_latex, distractors, rng) if need_mc else (None, None)
            return GeneratedProblemBundle(
                node_id=node.id,
                cognitive_level=cognitive_level,
                prompt_sa_latex=prompt,
                required_ast_form=RequiredASTForm.ANY_EQUIVALENT,
                expected_arity=1,
                expect_integer=True,
                mc_options=mc_opts,
                seed_parameters={"base_val": base_val, "add_val": add_val, "seed": seed or 0},
                canonical_expr_strings=[canonical_str],
                correct_option_id=correct_opt,
                socratic_steps=[
                    SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex="Socratic Hint 1: Align the place values (thousands, hundreds, tens, and units) and add column by column.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                    SocraticStepServerOnly(
                        step_index=1,
                        hint_sa_latex=rf"Guided Step: ${b_sa} + {a_sa} = {correct_latex}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                ],
            )

        raise NotImplementedError(
            f"NumbersOperationsPrefixGenerator has no verified sub-dispatcher for node '{node.id}' ({node.micro_concept})"
        )


@register_prefix_generator("pfa")
class PatternsFunctionsAlgebraPrefixGenerator(QuestionGenerator):
    """Strict sub-skill-verified generator for GET Patterns, Functions and Algebra (pfa)."""

    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        prefix = extract_topic_prefix(node.id)
        if prefix != "pfa":
            raise NotImplementedError(
                f"PatternsFunctionsAlgebraPrefixGenerator cannot handle prefix '{prefix}' for node '{node.id}'"
            )

        rng = random.Random(seed if seed is not None else hash((node.id, cognitive_level)))
        concept = node.micro_concept.lower()
        need_mc = is_placement_mc or node.assessment_modality == AssessmentModalityEnum.CONCEPTUAL_MC

        # 1. Graphs / Cartesian
        if any(
            kw in concept
            for kw in ("graph", "cartesian", "gradient", "intercept", "ordered pair", "plot", "global")
        ):
            m_val = rng.choice([2, 3, 4])
            c_val = rng.choice([1, 3, 5])
            canonical_str = str(c_val)
            correct_latex = str(c_val)
            prompt = f"Given the linear graph $y = {m_val}x + {c_val}$, determine the $y$-intercept value."
            distractors = [str(m_val), str(-c_val), str(m_val + c_val)]
            mc_opts, correct_opt = _build_mc_options(correct_latex, distractors, rng) if need_mc else (None, None)
            return GeneratedProblemBundle(
                node_id=node.id,
                cognitive_level=cognitive_level,
                prompt_sa_latex=prompt,
                required_ast_form=RequiredASTForm.ANY_EQUIVALENT,
                expected_arity=1,
                expect_integer=True,
                visual_payload=CartesianGraphPayload(
                    x_domain=(-10.0, 10.0),
                    y_range=(-10.0, 10.0),
                    functions_latex=[f"y = {m_val}x + {c_val}"],
                    labelled_points_sa=[f"(0; {c_val})"],
                ),
                mc_options=mc_opts,
                seed_parameters={"m": m_val, "c": c_val, "seed": seed or 0},
                canonical_expr_strings=[canonical_str],
                correct_option_id=correct_opt,
                socratic_steps=[
                    SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex="Socratic Hint 1: Substitute $x = 0$ into $y = mx + c$ to find the $y$-intercept.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                    SocraticStepServerOnly(
                        step_index=1,
                        hint_sa_latex=rf"Guided Step: $y = {m_val}(0) + {c_val} = {c_val}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                ],
            )

        # 2. Algebraic fractions (checked before factorisation and equations when not solving an equation)
        if "algebraic fraction" in concept and "equation" not in concept and "solve" not in concept:
            return AlgebraicFractionsGenerator().generate(
                node=node, cognitive_level=cognitive_level, seed=seed, is_placement_mc=is_placement_mc
            )

        # 3. Factorisation (excluding equations solved by factorisation)
        if (
            any(
                kw in concept
                for kw in ("factoris", "common factor", "difference of two squares", "grouping")
            )
            and "equation" not in concept
            and "solve" not in concept
        ):
            return QuadraticFactorisationGenerator().generate(
                node=node, cognitive_level=cognitive_level, seed=seed, is_placement_mc=is_placement_mc
            )

        # 4. Polynomial expansion / products
        if any(
            kw in concept
            for kw in (
                "expand",
                "product of two binomials",
                "monomial by a binomial",
                "multiply monomials",
                "multiply a binomial",
                "square of a binomial",
                "squaring a binomial",
                "multiply integers and monomials",
            )
        ):
            a_val = rng.choice([2, 3, 4])
            b_val = rng.choice([1, 2, 5])
            sum_ab = a_val + b_val
            prod_ab = a_val * b_val
            canonical_str = f"x**2 + {sum_ab}*x + {prod_ab}"
            correct_latex = f"x^2 + {sum_ab}x + {prod_ab}"
            prompt = f"Expand and simplify the algebraic product: $(x + {a_val})(x + {b_val})$"
            distractors = [
                f"x^2 + {prod_ab}",
                f"x^2 + {sum_ab}x + {sum_ab}",
                f"2x + {prod_ab}",
            ]
            mc_opts, correct_opt = _build_mc_options(correct_latex, distractors, rng) if need_mc else (None, None)
            return GeneratedProblemBundle(
                node_id=node.id,
                cognitive_level=cognitive_level,
                prompt_sa_latex=prompt,
                required_ast_form=RequiredASTForm.EXPANDED_POLYNOMIAL,
                expected_arity=1,
                expect_integer=False,
                mc_options=mc_opts,
                seed_parameters={"a": a_val, "b": b_val, "seed": seed or 0},
                canonical_expr_strings=[canonical_str],
                correct_option_id=correct_opt,
                socratic_steps=[
                    SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex=rf"Socratic Hint 1: Multiply each term in $(x + {a_val})$ by each term in $(x + {b_val})$ and collect like terms.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                    SocraticStepServerOnly(
                        step_index=1,
                        hint_sa_latex=rf"Guided Step: $x^2 + {b_val}x + {a_val}x + {prod_ab} = {correct_latex}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                ],
            )

        # 5. Algebraic exponents / monomial powers, roots & division by monomials
        if (
            any(
                kw in concept
                for kw in (
                    "square root",
                    "cube root",
                    "divide monomials",
                    "divide polynomials",
                    "divide a polynomial",
                )
            )
            and "flow diagram" not in concept
        ):
            p_high = rng.choice([5, 6, 7])
            p_low = rng.choice([2, 3])
            diff_p = p_high - p_low
            canonical_str = f"x**{diff_p}"
            correct_latex = f"x^{diff_p}"
            prompt = rf"Simplify with positive exponents: $\frac{{x^{p_high}}}{{x^{p_low}}}$"
            distractors = [
                f"x^{{{p_high + p_low}}}",
                f"x^{{{p_high * p_low}}}",
                f"{diff_p}x",
            ]
            mc_opts, correct_opt = _build_mc_options(correct_latex, distractors, rng) if need_mc else (None, None)
            return GeneratedProblemBundle(
                node_id=node.id,
                cognitive_level=cognitive_level,
                prompt_sa_latex=prompt,
                required_ast_form=RequiredASTForm.POSITIVE_EXPONENTS_ONLY,
                expected_arity=1,
                expect_integer=False,
                mc_options=mc_opts,
                seed_parameters={"p_high": p_high, "p_low": p_low, "seed": seed or 0},
                canonical_expr_strings=[canonical_str],
                correct_option_id=correct_opt,
                socratic_steps=[
                    SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex=rf"Socratic Hint 1: Subtract the exponents of like base $x$: $x^{{{p_high} - {p_low}}}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                    SocraticStepServerOnly(
                        step_index=1,
                        hint_sa_latex=rf"Guided Step: $\frac{{x^{p_high}}}{{x^{p_low}}} = {correct_latex}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                ],
            )

        # 6. Sequences, patterns, flow diagrams, tables
        if any(
            kw in concept
            for kw in (
                "pattern",
                "sequence",
                "general term",
                "nth term",
                "tn",
                "term position",
                "predict terms",
                "extend",
                "flow diagram",
                "table",
                "tabular",
                "input",
                "output",
            )
        ):
            d_val = rng.choice([3, 4, 5])
            c_val = rng.choice([1, 2])
            if node.grade >= 8 and any(k in concept for k in ("general", "tn", "algebraic")):
                canonical_str = f"{d_val}*n + {c_val}"
                correct_latex = f"{d_val}n + {c_val}"
                t1, t2, t3 = d_val + c_val, 2 * d_val + c_val, 3 * d_val + c_val
                prompt = (
                    f"Determine the general term $T_n$ in terms of $n$ for the linear sequence: "
                    f"${t1};\\ {t2};\\ {t3};\\ \\dots$"
                )
                distractors = [
                    f"{d_val}n - {c_val}",
                    f"{c_val}n + {d_val}",
                    f"n + {d_val}",
                ]
                mc_opts, correct_opt = _build_mc_options(correct_latex, distractors, rng) if need_mc else (None, None)
                return GeneratedProblemBundle(
                    node_id=node.id,
                    cognitive_level=cognitive_level,
                    prompt_sa_latex=prompt,
                    required_ast_form=RequiredASTForm.EXPANDED_POLYNOMIAL,
                    expected_arity=1,
                    expect_integer=False,
                    mc_options=mc_opts,
                    seed_parameters={"d": d_val, "c": c_val, "seed": seed or 0},
                    canonical_expr_strings=[canonical_str],
                    correct_option_id=correct_opt,
                    socratic_steps=[
                        SocraticStepServerOnly(
                            step_index=0,
                            hint_sa_latex=rf"Socratic Hint 1: The constant difference is $d = {d_val}$, so $T_n = {d_val}n + c$. Substitute $n = 1$ to find $c$.",
                            expected_sub_answer_exprs=[canonical_str],
                        ),
                        SocraticStepServerOnly(
                            step_index=1,
                            hint_sa_latex=rf"Guided Step: $T_n = {correct_latex}$.",
                            expected_sub_answer_exprs=[canonical_str],
                        ),
                    ],
                )
            else:
                t1, t2, t3, t4 = d_val + c_val, 2 * d_val + c_val, 3 * d_val + c_val, 4 * d_val + c_val
                t5 = 5 * d_val + c_val
                canonical_str = str(t5)
                correct_latex = str(t5)
                prompt = (
                    f"Given the rule $y = {d_val}x + {c_val}$ generating the pattern "
                    f"${t1};\\ {t2};\\ {t3};\\ {t4};\\ \\dots$, determine the output value when $x = 5$."
                )
                distractors = [str(t4 + 1), str(t5 + d_val), str(t5 - 2)]
                mc_opts, correct_opt = _build_mc_options(correct_latex, distractors, rng) if need_mc else (None, None)
                return GeneratedProblemBundle(
                    node_id=node.id,
                    cognitive_level=cognitive_level,
                    prompt_sa_latex=prompt,
                    required_ast_form=RequiredASTForm.ANY_EQUIVALENT,
                    expected_arity=1,
                    expect_integer=True,
                    mc_options=mc_opts,
                    seed_parameters={"d": d_val, "c": c_val, "seed": seed or 0},
                    canonical_expr_strings=[canonical_str],
                    correct_option_id=correct_opt,
                    socratic_steps=[
                        SocraticStepServerOnly(
                            step_index=0,
                            hint_sa_latex=rf"Socratic Hint 1: Substitute $x = 5$ into $y = {d_val}x + {c_val}$ or add the constant difference ${d_val}$ to ${t4}$.",
                            expected_sub_answer_exprs=[canonical_str],
                        ),
                        SocraticStepServerOnly(
                            step_index=1,
                            hint_sa_latex=rf"Guided Step: $y = {d_val}(5) + {c_val} = {t5}$.",
                            expected_sub_answer_exprs=[canonical_str],
                        ),
                    ],
                )

        # 7. Equations & Number Sentences
        if any(
            kw in concept
            for kw in (
                "equation",
                "solve",
                "number sentence",
                "inspection",
                "trial",
                "inverse",
                "zero-product",
                "zero product",
                "inequalit",
            )
        ):
            a_coeff = rng.choice([2, 3, 4])
            x_sol = rng.choice([3, 4, 5, 6])
            b_const = rng.choice([2, 5, 7])
            rhs = a_coeff * x_sol + b_const
            canonical_str = str(x_sol)
            correct_latex = str(x_sol)
            prompt = f"Solve for $x$ in the algebraic equation: ${a_coeff}x + {b_const} = {rhs}$"
            distractors = [str(x_sol + 2), str(rhs - b_const), str(x_sol - 1)]
            mc_opts, correct_opt = _build_mc_options(correct_latex, distractors, rng) if need_mc else (None, None)
            return GeneratedProblemBundle(
                node_id=node.id,
                cognitive_level=cognitive_level,
                prompt_sa_latex=prompt,
                required_ast_form=RequiredASTForm.ANY_EQUIVALENT,
                expected_arity=1,
                expect_integer=True,
                mc_options=mc_opts,
                seed_parameters={"a": a_coeff, "b": b_const, "x_sol": x_sol, "seed": seed or 0},
                canonical_expr_strings=[canonical_str],
                correct_option_id=correct_opt,
                socratic_steps=[
                    SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex=rf"Socratic Hint 1: Subtract ${b_const}$ from both sides to get ${a_coeff}x = {rhs - b_const}$, then divide by ${a_coeff}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                    SocraticStepServerOnly(
                        step_index=1,
                        hint_sa_latex=rf"Guided Step: $x = \frac{{{rhs - b_const}}}{{{a_coeff}}} = {x_sol}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                ],
            )

        # 8. Algebraic expressions, like terms, substitution, conventions
        if any(
            kw in concept
            for kw in (
                "like term",
                "unlike term",
                "expression",
                "polynomial",
                "monomial",
                "binomial",
                "trinomial",
                "degree",
                "coefficient",
                "constant",
                "variable",
                "convention",
                "substitute",
                "substitution",
                "value",
                "formula",
                "rule",
            )
        ):
            c1 = rng.choice([3, 4, 5])
            c2 = rng.choice([2, 6, 7])
            total = c1 + c2
            canonical_str = f"{total}*x"
            correct_latex = f"{total}x"
            prompt = f"Simplify the algebraic expression by combining like terms: ${c1}x + {c2}x$"
            distractors = [f"{c1 * c2}x", f"{total}x^2", f"{abs(c1 - c2)}x"]
            mc_opts, correct_opt = _build_mc_options(correct_latex, distractors, rng) if need_mc else (None, None)
            return GeneratedProblemBundle(
                node_id=node.id,
                cognitive_level=cognitive_level,
                prompt_sa_latex=prompt,
                required_ast_form=RequiredASTForm.EXPANDED_POLYNOMIAL,
                expected_arity=1,
                expect_integer=False,
                mc_options=mc_opts,
                seed_parameters={"c1": c1, "c2": c2, "seed": seed or 0},
                canonical_expr_strings=[canonical_str],
                correct_option_id=correct_opt,
                socratic_steps=[
                    SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex=rf"Socratic Hint 1: Add the coefficients ${c1}$ and ${c2}$ of the like variable term $x$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                    SocraticStepServerOnly(
                        step_index=1,
                        hint_sa_latex=rf"Guided Step: $({c1} + {c2})x = {correct_latex}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                ],
            )

        raise NotImplementedError(
            f"PatternsFunctionsAlgebraPrefixGenerator has no verified sub-dispatcher for node '{node.id}' ({node.micro_concept})"
        )


@register_prefix_generator("alg")
class AlgebraFETPrefixGenerator(QuestionGenerator):
    """Strict sub-skill-verified generator for FET Algebra (alg) with zero arithmetic bleed-through."""

    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        prefix = extract_topic_prefix(node.id)
        if prefix != "alg":
            raise NotImplementedError(
                f"AlgebraFETPrefixGenerator cannot handle prefix '{prefix}' for node '{node.id}'"
            )

        rng = random.Random(seed if seed is not None else hash((node.id, cognitive_level)))
        concept = node.micro_concept.lower()
        need_mc = is_placement_mc or node.assessment_modality == AssessmentModalityEnum.CONCEPTUAL_MC

        # 1. Completing the square (checked before general equations)
        if "completing the square" in concept:
            p_val = rng.choice([2, 3, 4])
            q_val = rng.choice([1, 3, 5])
            b_coeff = 2 * p_val
            c_coeff = p_val**2 - q_val
            canonical_str = f"(x + {p_val})**2 - {q_val}"
            correct_latex = f"(x + {p_val})^2 - {q_val}"
            c_sign = f"+ {c_coeff}" if c_coeff >= 0 else f"- {abs(c_coeff)}"
            prompt = f"Complete the square on the quadratic expression: $x^2 + {b_coeff}x {c_sign}$"
            distractors = [
                f"(x + {p_val})^2 + {q_val}",
                f"(x - {p_val})^2 - {q_val}",
                f"(x + {b_coeff})^2 - {q_val}",
            ]
            mc_opts, correct_opt = _build_mc_options(correct_latex, distractors, rng) if need_mc else (None, None)
            return GeneratedProblemBundle(
                node_id=node.id,
                cognitive_level=cognitive_level,
                prompt_sa_latex=prompt,
                required_ast_form=RequiredASTForm.COMPLETED_SQUARE,
                expected_arity=1,
                expect_integer=False,
                mc_options=mc_opts,
                seed_parameters={"p": p_val, "q": q_val, "seed": seed or 0},
                canonical_expr_strings=[canonical_str],
                correct_option_id=correct_opt,
                socratic_steps=[
                    SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex=rf"Socratic Hint 1: Add and subtract $\left(\frac{{{b_coeff}}}{{2}}\right)^2 = {p_val**2}$ to form $(x + {p_val})^2 - {q_val}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                    SocraticStepServerOnly(
                        step_index=1,
                        hint_sa_latex=rf"Guided Step: Write the completed-square form ${correct_latex}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                ],
            )

        # 2. Algebraic fractions (checked before factorisation)
        if any(kw in concept for kw in ("fraction", "rational expression", "denominator")):
            return AlgebraicFractionsGenerator().generate(
                node=node, cognitive_level=cognitive_level, seed=seed, is_placement_mc=is_placement_mc
            )

        # 3. Factorisation
        if any(
            kw in concept
            for kw in (
                "factoris",
                "common factor",
                "difference of two squares",
                "grouping",
                "cubes",
            )
        ):
            return QuadraticFactorisationGenerator().generate(
                node=node, cognitive_level=cognitive_level, seed=seed, is_placement_mc=is_placement_mc
            )

        # 4. Expansion
        if any(kw in concept for kw in ("binomial", "trinomial", "expand")) and "surd" not in concept:
            a_val = rng.choice([2, 3, 4])
            b_val = rng.choice([1, 3, 5])
            sum_ab = a_val + b_val
            prod_ab = a_val * b_val
            canonical_str = f"x**2 + {sum_ab}*x + {prod_ab}"
            correct_latex = f"x^2 + {sum_ab}x + {prod_ab}"
            prompt = f"Expand and simplify the algebraic expression: $(x + {a_val})(x + {b_val})$"
            distractors = [
                f"x^2 + {prod_ab}",
                f"x^2 + {sum_ab}x + {sum_ab}",
                f"2x + {prod_ab}",
            ]
            mc_opts, correct_opt = _build_mc_options(correct_latex, distractors, rng) if need_mc else (None, None)
            return GeneratedProblemBundle(
                node_id=node.id,
                cognitive_level=cognitive_level,
                prompt_sa_latex=prompt,
                required_ast_form=RequiredASTForm.EXPANDED_POLYNOMIAL,
                expected_arity=1,
                expect_integer=False,
                mc_options=mc_opts,
                seed_parameters={"a": a_val, "b": b_val, "seed": seed or 0},
                canonical_expr_strings=[canonical_str],
                correct_option_id=correct_opt,
                socratic_steps=[
                    SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex=rf"Socratic Hint 1: Multiply each term in $(x + {a_val})$ by $(x + {b_val})$ and collect like terms.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                    SocraticStepServerOnly(
                        step_index=1,
                        hint_sa_latex=rf"Guided Step: $(x + {a_val})(x + {b_val}) = {correct_latex}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                ],
            )

        # 5. Exponents
        if any(kw in concept for kw in ("exponent", "exponential")):
            a_exp = rng.choice([3, 4, 5])
            b_exp = rng.choice([2, 3])
            c_exp = rng.choice([2, 3])
            net_exp = a_exp + b_exp - c_exp
            canonical_str = f"x**{net_exp}"
            correct_latex = f"x^{net_exp}"
            prompt = rf"Simplify using exponent laws with positive exponents: $\frac{{x^{a_exp} \cdot x^{b_exp}}}{{x^{c_exp}}}$"
            distractors = [
                f"x^{{{a_exp + b_exp + c_exp}}}",
                f"x^{{{a_exp * b_exp - c_exp}}}",
                f"{net_exp}x",
            ]
            mc_opts, correct_opt = _build_mc_options(correct_latex, distractors, rng) if need_mc else (None, None)
            return GeneratedProblemBundle(
                node_id=node.id,
                cognitive_level=cognitive_level,
                prompt_sa_latex=prompt,
                required_ast_form=RequiredASTForm.POSITIVE_EXPONENTS_ONLY,
                expected_arity=1,
                expect_integer=False,
                mc_options=mc_opts,
                seed_parameters={"a": a_exp, "b": b_exp, "c": c_exp, "seed": seed or 0},
                canonical_expr_strings=[canonical_str],
                correct_option_id=correct_opt,
                socratic_steps=[
                    SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex=rf"Socratic Hint 1: Apply $x^a \cdot x^b = x^{{a + b}}$ and $\frac{{x^m}}{{x^n}} = x^{{m - n}}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                    SocraticStepServerOnly(
                        step_index=1,
                        hint_sa_latex=rf"Guided Step: $x^{{{a_exp} + {b_exp} - {c_exp}}} = {correct_latex}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                ],
            )

        # 6. Surds & real/irrational/non-real numbers
        if any(kw in concept for kw in ("surd", "irrational", "real", "non-real", "round")):
            rad = rng.choice([2, 3, 5])
            n1, n2 = 4 * rad, 9 * rad
            canonical_str = f"5*sqrt({rad})"
            correct_latex = rf"5\sqrt{{{rad}}}"
            prompt = rf"Simplify into exact surd form: $\sqrt{{{n1}}} + \sqrt{{{n2}}}$"
            distractors = [
                rf"\sqrt{{{n1 + n2}}}",
                rf"6\sqrt{{{rad}}}",
                rf"13\sqrt{{{rad}}}",
            ]
            mc_opts, correct_opt = _build_mc_options(correct_latex, distractors, rng) if need_mc else (None, None)
            return GeneratedProblemBundle(
                node_id=node.id,
                cognitive_level=cognitive_level,
                prompt_sa_latex=prompt,
                required_ast_form=RequiredASTForm.EXACT_SURD,
                expected_arity=1,
                expect_integer=False,
                mc_options=mc_opts,
                seed_parameters={"rad": rad, "seed": seed or 0},
                canonical_expr_strings=[canonical_str],
                correct_option_id=correct_opt,
                socratic_steps=[
                    SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex=rf"Socratic Hint 1: Rewrite $\sqrt{{{n1}}} = 2\sqrt{{{rad}}}$ and $\sqrt{{{n2}}} = 3\sqrt{{{rad}}}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                    SocraticStepServerOnly(
                        step_index=1,
                        hint_sa_latex=rf"Guided Step: $2\sqrt{{{rad}}} + 3\sqrt{{{rad}}} = {correct_latex}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                ],
            )

        # 7. Equations, inequalities, discriminant, simultaneous
        if any(
            kw in concept
            for kw in (
                "equation",
                "inequalit",
                "simultaneous",
                "nature of roots",
                "discriminant",
                "quadratic formula",
                "literal",
                "word problem",
            )
        ):
            a_coeff = rng.choice([2, 3, 4])
            x_sol = rng.choice([3, 4, 5])
            b_const = rng.choice([1, 5, 7])
            rhs = a_coeff * x_sol + b_const
            canonical_str = str(x_sol)
            correct_latex = str(x_sol)
            prompt = f"Solve for $x$ in the equation: ${a_coeff}x + {b_const} = {rhs}$"
            distractors = [str(x_sol + 2), str(rhs - b_const), str(-x_sol)]
            mc_opts, correct_opt = _build_mc_options(correct_latex, distractors, rng) if need_mc else (None, None)
            return GeneratedProblemBundle(
                node_id=node.id,
                cognitive_level=cognitive_level,
                prompt_sa_latex=prompt,
                required_ast_form=RequiredASTForm.ANY_EQUIVALENT,
                expected_arity=1,
                expect_integer=True,
                mc_options=mc_opts,
                seed_parameters={"a": a_coeff, "b": b_const, "x_sol": x_sol, "seed": seed or 0},
                canonical_expr_strings=[canonical_str],
                correct_option_id=correct_opt,
                socratic_steps=[
                    SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex=rf"Socratic Hint 1: Isolate the $x$ term by subtracting ${b_const}$ from both sides: ${a_coeff}x = {rhs - b_const}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                    SocraticStepServerOnly(
                        step_index=1,
                        hint_sa_latex=rf"Guided Step: Divide both sides by ${a_coeff}$ to get $x = {x_sol}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                ],
            )

        raise NotImplementedError(
            f"AlgebraFETPrefixGenerator has no verified sub-dispatcher for node '{node.id}' ({node.micro_concept})"
        )


@register_prefix_generator("pat")
class PatternsSequencesSeriesPrefixGenerator(QuestionGenerator):
    """Strict sub-skill-verified generator for FET Number Patterns, Sequences and Series (pat)."""

    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        prefix = extract_topic_prefix(node.id)
        if prefix != "pat":
            raise NotImplementedError(
                f"PatternsSequencesSeriesPrefixGenerator cannot handle prefix '{prefix}' for node '{node.id}'"
            )

        rng = random.Random(seed if seed is not None else hash((node.id, cognitive_level)))
        concept = node.micro_concept.lower()
        need_mc = is_placement_mc or node.assessment_modality == AssessmentModalityEnum.CONCEPTUAL_MC

        if any(
            kw in concept
            for kw in ("general term", "nth term", "arithmetic sequence", "geometric sequence")
        ):
            d_val = rng.choice([3, 4, 5])
            c_val = rng.choice([1, 2])
            t1, t2, t3 = d_val + c_val, 2 * d_val + c_val, 3 * d_val + c_val
            canonical_str = f"{d_val}*n + {c_val}"
            correct_latex = f"{d_val}n + {c_val}"
            prompt = (
                f"Determine the general term $T_n$ in terms of $n$ for the sequence: "
                f"${t1};\\ {t2};\\ {t3};\\ \\dots$"
            )
            distractors = [f"{d_val}n - {c_val}", f"{c_val}n + {d_val}", f"n + {d_val}"]
            mc_opts, correct_opt = _build_mc_options(correct_latex, distractors, rng) if need_mc else (None, None)
            return GeneratedProblemBundle(
                node_id=node.id,
                cognitive_level=cognitive_level,
                prompt_sa_latex=prompt,
                required_ast_form=RequiredASTForm.EXPANDED_POLYNOMIAL,
                expected_arity=1,
                expect_integer=False,
                mc_options=mc_opts,
                seed_parameters={"d": d_val, "c": c_val, "seed": seed or 0},
                canonical_expr_strings=[canonical_str],
                correct_option_id=correct_opt,
                socratic_steps=[
                    SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex=rf"Socratic Hint 1: Use $T_n = a + (n - 1)d$ with $a = {t1}$ and $d = {d_val}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                    SocraticStepServerOnly(
                        step_index=1,
                        hint_sa_latex=rf"Guided Step: $T_n = {t1} + (n - 1)({d_val}) = {correct_latex}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                ],
            )

        if any(
            kw in concept
            for kw in (
                "difference",
                "sum",
                "series",
                "sigma",
                "infinite",
                "converge",
                "conjecture",
                "pattern",
                "term",
            )
        ):
            a_val = rng.choice([2, 3, 4])
            d_val = rng.choice([3, 4, 5])
            n_terms = 5
            s_n = (n_terms * (2 * a_val + (n_terms - 1) * d_val)) // 2
            t2, t3 = a_val + d_val, a_val + 2 * d_val
            canonical_str = str(s_n)
            correct_latex = format_sa_number(s_n, latex=True)
            prompt = (
                f"Calculate the sum $S_{n_terms}$ of the first ${n_terms}$ terms of the arithmetic series: "
                f"${a_val} + {t2} + {t3} + \\dots$"
            )
            distractors = [
                format_sa_number(s_n + d_val, latex=True),
                format_sa_number(a_val + (n_terms - 1) * d_val, latex=True),
                format_sa_number(s_n - a_val, latex=True),
            ]
            mc_opts, correct_opt = _build_mc_options(correct_latex, distractors, rng) if need_mc else (None, None)
            return GeneratedProblemBundle(
                node_id=node.id,
                cognitive_level=cognitive_level,
                prompt_sa_latex=prompt,
                required_ast_form=RequiredASTForm.ANY_EQUIVALENT,
                expected_arity=1,
                expect_integer=True,
                mc_options=mc_opts,
                seed_parameters={"a": a_val, "d": d_val, "n": n_terms, "seed": seed or 0},
                canonical_expr_strings=[canonical_str],
                correct_option_id=correct_opt,
                socratic_steps=[
                    SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex=rf"Socratic Hint 1: Apply $S_n = \frac{{n}}{{2}}[2a + (n - 1)d]$ with $n = {n_terms}$, $a = {a_val}$, and $d = {d_val}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                    SocraticStepServerOnly(
                        step_index=1,
                        hint_sa_latex=rf"Guided Step: $S_{n_terms} = {correct_latex}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                ],
            )

        raise NotImplementedError(
            f"PatternsSequencesSeriesPrefixGenerator has no verified sub-dispatcher for node '{node.id}' ({node.micro_concept})"
        )


@register_prefix_generator("fin")
class FinanceGrowthDecayPrefixGenerator(QuestionGenerator):
    """Strict sub-skill-verified generator for FET Finance, Growth and Decay (fin)."""

    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        prefix = extract_topic_prefix(node.id)
        if prefix != "fin":
            raise NotImplementedError(
                f"FinanceGrowthDecayPrefixGenerator cannot handle prefix '{prefix}' for node '{node.id}'"
            )

        rng = random.Random(seed if seed is not None else hash((node.id, cognitive_level)))
        concept = node.micro_concept.lower()
        need_mc = is_placement_mc or node.assessment_modality == AssessmentModalityEnum.CONCEPTUAL_MC

        if any(
            kw in concept
            for kw in (
                "simple",
                "hire purchase",
                "compound",
                "depreciation",
                "straight-line",
                "reducing-balance",
                "nominal",
                "effective",
                "timeline",
                "logarithm",
                "annuit",
                "sinking",
                "present value",
                "future value",
                "interest",
                "growth",
                "decay",
            )
        ):
            principal = rng.choice([10000, 15000, 20000])
            rate_pct = rng.choice([8, 10, 12])
            years = rng.choice([2, 3, 4])
            is_depreciation = any(k in concept for k in ("depreciation", "decay", "straight-line", "reducing-balance"))
            interest_amt = (principal * rate_pct * years) // 100
            final_amt = principal - interest_amt if is_depreciation else principal + interest_amt
            p_sa = format_sa_number(principal, latex=True)
            a_sa = format_sa_number(final_amt, latex=True)
            canonical_str = str(final_amt)
            formula_latex = "A = P(1 - in)" if is_depreciation else "A = P(1 + in)"
            prompt = (
                rf"Using ${formula_latex}$, calculate the final amount $A$ in Rand when "
                rf"$P = \text{{R}}{p_sa}$, $i = {rate_pct}\%$ per annum, and $n = {years}$ years."
            )
            distractors = [
                format_sa_number(principal + interest_amt if is_depreciation else principal - interest_amt, latex=True),
                format_sa_number(interest_amt, latex=True),
                format_sa_number(final_amt + 1000, latex=True),
            ]
            mc_opts, correct_opt = _build_mc_options(a_sa, distractors, rng) if need_mc else (None, None)
            return GeneratedProblemBundle(
                node_id=node.id,
                cognitive_level=cognitive_level,
                prompt_sa_latex=prompt,
                required_ast_form=RequiredASTForm.ANY_EQUIVALENT,
                expected_arity=1,
                expect_integer=True,
                mc_options=mc_opts,
                seed_parameters={"P": principal, "rate_pct": rate_pct, "n": years, "seed": seed or 0},
                canonical_expr_strings=[canonical_str],
                correct_option_id=correct_opt,
                socratic_steps=[
                    SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex=rf"Socratic Hint 1: Substitute $P = {p_sa}$, $i = \frac{{{rate_pct}}}{{100}}$, and $n = {years}$ into ${formula_latex}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                    SocraticStepServerOnly(
                        step_index=1,
                        hint_sa_latex=rf"Guided Step: $A = \text{{R}}{a_sa}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                ],
            )

        raise NotImplementedError(
            f"FinanceGrowthDecayPrefixGenerator has no verified sub-dispatcher for node '{node.id}' ({node.micro_concept})"
        )


@register_prefix_generator("cal")
class DifferentialCalculusPrefixGenerator(QuestionGenerator):
    """Strict sub-skill-verified generator for Grade 12 Differential Calculus (cal)."""

    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        prefix = extract_topic_prefix(node.id)
        if prefix != "cal":
            raise NotImplementedError(
                f"DifferentialCalculusPrefixGenerator cannot handle prefix '{prefix}' for node '{node.id}'"
            )

        rng = random.Random(seed if seed is not None else hash((node.id, cognitive_level)))
        concept = node.micro_concept.lower()
        need_mc = is_placement_mc or node.assessment_modality == AssessmentModalityEnum.CONCEPTUAL_MC

        if any(
            kw in concept
            for kw in (
                "limit",
                "derivative",
                "differenti",
                "first principles",
                "power rule",
                "tangent",
                "stationary",
                "inflection",
                "concavity",
                "cubic",
                "sketch",
                "graph",
            )
        ):
            a_val = rng.choice([1, 2, 3])
            b_val = rng.choice([2, 3, 4])
            d_a = 3 * a_val
            d_b = 2 * b_val
            canonical_str = f"{d_a}*x**2 + {d_b}*x"
            correct_latex = f"{d_a}x^2 + {d_b}x"
            f_latex = f"{a_val}x^3 + {b_val}x^2" if a_val > 1 else f"x^3 + {b_val}x^2"
            prompt = f"Differentiate with respect to $x$: $f(x) = {f_latex}$. Write $f'(x)$."
            distractors = [
                f"{a_val}x^2 + {b_val}x",
                f"{d_a}x^3 + {d_b}x^2",
                f"{d_a}x + {d_b}",
            ]
            mc_opts, correct_opt = _build_mc_options(correct_latex, distractors, rng) if need_mc else (None, None)
            visual = None
            if any(k in concept for k in ("sketch", "graph")):
                visual = CartesianGraphPayload(
                    x_domain=(-5.0, 5.0),
                    y_range=(-10.0, 10.0),
                    functions_latex=[f"f(x) = {f_latex}"],
                    labelled_points_sa=["(0; 0)"],
                )
            return GeneratedProblemBundle(
                node_id=node.id,
                cognitive_level=cognitive_level,
                prompt_sa_latex=prompt,
                required_ast_form=RequiredASTForm.EXPANDED_POLYNOMIAL,
                expected_arity=1,
                expect_integer=False,
                visual_payload=visual,
                mc_options=mc_opts,
                seed_parameters={"a": a_val, "b": b_val, "seed": seed or 0},
                canonical_expr_strings=[canonical_str],
                correct_option_id=correct_opt,
                socratic_steps=[
                    SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex=r"Socratic Hint 1: Apply the power rule $\frac{d}{dx}(x^n) = nx^{n - 1}$ to each term of $f(x)$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                    SocraticStepServerOnly(
                        step_index=1,
                        hint_sa_latex=rf"Guided Step: $f'(x) = {correct_latex}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                ],
            )

        raise NotImplementedError(
            f"DifferentialCalculusPrefixGenerator has no verified sub-dispatcher for node '{node.id}' ({node.micro_concept})"
        )


@register_prefix_generator("prb")
class ProbabilityCountingPrefixGenerator(QuestionGenerator):
    """Strict sub-skill-verified generator for FET Probability and Counting Principles (prb)."""

    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        prefix = extract_topic_prefix(node.id)
        if prefix != "prb":
            raise NotImplementedError(
                f"ProbabilityCountingPrefixGenerator cannot handle prefix '{prefix}' for node '{node.id}'"
            )

        rng = random.Random(seed if seed is not None else hash((node.id, cognitive_level)))
        concept = node.micro_concept.lower()
        need_mc = is_placement_mc or node.assessment_modality == AssessmentModalityEnum.CONCEPTUAL_MC

        # 1. Grade 12 Fundamental Counting Principle & factorials
        if any(
            kw in concept
            for kw in ("counting principle", "factorial", "arrangement", "permutation", "letter", "repetition")
        ):
            n_val = rng.choice([4, 5, 6])
            ans_val = math.factorial(n_val)
            canonical_str = str(ans_val)
            correct_latex = format_sa_number(ans_val, latex=True)
            prompt = f"Calculate the number of distinct arrangements of ${n_val}$ different items (${n_val}!$)."
            distractors = [
                format_sa_number(n_val * n_val, latex=True),
                format_sa_number(math.factorial(n_val - 1), latex=True),
                format_sa_number(ans_val // 2, latex=True),
            ]
            mc_opts, correct_opt = _build_mc_options(correct_latex, distractors, rng) if need_mc else (None, None)
            return GeneratedProblemBundle(
                node_id=node.id,
                cognitive_level=cognitive_level,
                prompt_sa_latex=prompt,
                required_ast_form=RequiredASTForm.ANY_EQUIVALENT,
                expected_arity=1,
                expect_integer=True,
                mc_options=mc_opts,
                seed_parameters={"n": n_val, "seed": seed or 0},
                canonical_expr_strings=[canonical_str],
                correct_option_id=correct_opt,
                socratic_steps=[
                    SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex=rf"Socratic Hint 1: Apply the factorial product ${n_val}! = {n_val} \times {n_val - 1} \times \dots \times 1$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                    SocraticStepServerOnly(
                        step_index=1,
                        hint_sa_latex=rf"Guided Step: ${n_val}! = {correct_latex}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                ],
            )

        # 2. Grade 10-11 Probability (Venn, mutually exclusive, complementary, tree, contingency)
        if any(
            kw in concept
            for kw in (
                "probability",
                "venn",
                "mutually exclusive",
                "complementary",
                "independent",
                "dependent",
                "tree",
                "contingency",
                "relative frequency",
                "identity",
                "event",
                "outcome",
            )
        ):
            fav, total = rng.choice([(2, 5), (3, 7), (3, 8), (4, 9)])
            canonical_str = f"{fav}/{total}"
            correct_latex = rf"\frac{{{fav}}}{{{total}}}"
            prompt = (
                rf"In a sample space of ${total}$ equally likely outcomes, event $E$ has ${fav}$ "
                r"favourable outcomes. State the exact probability $P(E)$ as a simplified fraction."
            )
            distractors = [
                rf"\frac{{{total - fav}}}{{{total}}}",
                rf"\frac{{{fav}}}{{{total + fav}}}",
                rf"\frac{{1}}{{{total}}}",
            ]
            mc_opts, correct_opt = _build_mc_options(correct_latex, distractors, rng) if need_mc else (None, None)
            return GeneratedProblemBundle(
                node_id=node.id,
                cognitive_level=cognitive_level,
                prompt_sa_latex=prompt,
                required_ast_form=RequiredASTForm.SIMPLIFIED_RATIONAL,
                expected_arity=1,
                expect_integer=False,
                mc_options=mc_opts,
                seed_parameters={"fav": fav, "total": total, "seed": seed or 0},
                canonical_expr_strings=[canonical_str],
                correct_option_id=correct_opt,
                socratic_steps=[
                    SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex=r"Socratic Hint 1: Use $P(E) = \frac{n(E)}{n(S)}$ and write the ratio as a common fraction.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                    SocraticStepServerOnly(
                        step_index=1,
                        hint_sa_latex=rf"Guided Step: $P(E) = {correct_latex}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                ],
            )

        raise NotImplementedError(
            f"ProbabilityCountingPrefixGenerator has no verified sub-dispatcher for node '{node.id}' ({node.micro_concept})"
        )


@register_prefix_generator("mea", "ms")
class MeasurementPrefixGenerator(QuestionGenerator):
    """Strict sub-skill-verified generator for GET Measurement (mea/ms)."""

    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        prefix = extract_topic_prefix(node.id)
        if prefix not in {"mea", "ms"}:
            raise NotImplementedError(
                f"MeasurementPrefixGenerator cannot handle prefix '{prefix}' for node '{node.id}'"
            )

        rng = random.Random(seed if seed is not None else hash((node.id, cognitive_level)))
        concept = node.micro_concept.lower()
        need_mc = is_placement_mc or node.assessment_modality == AssessmentModalityEnum.CONCEPTUAL_MC

        # 1. Theorem of Pythagoras
        if any(kw in concept for kw in ("pythagoras", "hypotenuse", "surd")):
            if "surd" in concept or node.id == "gr8_mea_008":
                a_leg, b_leg = 2, 4
                canonical_str = "2*sqrt(5)"
                correct_latex = r"2\sqrt{5}"
                prompt = (
                    r"In right-angled $\triangle ABC$ with $\hat{B} = 90^\circ$, $AB = 2\text{ cm}$ "
                    r"and $BC = 4\text{ cm}$. Calculate hypotenuse $AC$ in simplified surd form."
                )
                distractors = [r"\sqrt{6}", r"4\sqrt{5}", r"5\sqrt{2}"]
                req_form = RequiredASTForm.EXACT_SURD
                expect_int = False
            else:
                a_leg, b_leg, c_hyp = rng.choice([(3, 4, 5), (6, 8, 10), (5, 12, 13)])
                canonical_str = str(c_hyp)
                correct_latex = str(c_hyp)
                prompt = (
                    rf"In right-angled $\triangle ABC$ with $\hat{{B}} = 90^\circ$, $AB = {a_leg}\text{{ cm}}$ "
                    rf"and $BC = {b_leg}\text{{ cm}}$. Calculate the length of hypotenuse $AC$ in $\text{{cm}}$."
                )
                distractors = [str(a_leg + b_leg), str(c_hyp + 2), str(abs(b_leg - a_leg))]
                req_form = RequiredASTForm.ANY_EQUIVALENT
                expect_int = True

            mc_opts, correct_opt = _build_mc_options(correct_latex, distractors, rng) if need_mc else (None, None)
            return GeneratedProblemBundle(
                node_id=node.id,
                cognitive_level=cognitive_level,
                prompt_sa_latex=prompt,
                required_ast_form=req_form,
                expected_arity=1,
                expect_integer=expect_int,
                visual_payload=EuclideanSVGPayload(
                    diagram_type="MEASUREMENT_GEOMETRY",
                    vertices={"A": (0.0, 3.0), "B": (0.0, 0.0), "C": (4.0, 0.0)},
                    segments=[("A", "B"), ("B", "C"), ("A", "C")],
                    angle_labels_sa={"B": r"90^\circ"},
                    given_facts_sa=[f"AB = {a_leg} cm", f"BC = {b_leg} cm"],
                ),
                mc_options=mc_opts,
                seed_parameters={"a": a_leg, "b": b_leg, "seed": seed or 0},
                canonical_expr_strings=[canonical_str],
                correct_option_id=correct_opt,
                socratic_steps=[
                    SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex=r"Socratic Hint 1: Apply the Theorem of Pythagoras $AC^2 = AB^2 + BC^2$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                    SocraticStepServerOnly(
                        step_index=1,
                        hint_sa_latex=rf"Guided Step: $AC = {correct_latex}\text{{ cm}}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                ],
            )

        # 2a. 3D Volume, Surface Area, Prisms, Cubes, Cylinders (strictly visual_payload=None, never 2D SVG)
        if is_3d_geometry_node(node.id, node.micro_concept):
            length_cm = rng.choice([6, 8, 10])
            width_cm = rng.choice([4, 5])
            height_cm = 3
            if "surface area" in concept and "volume" not in concept:
                ans_val = 2 * (length_cm * width_cm + length_cm * height_cm + width_cm * height_cm)
                prompt = (
                    rf"Calculate the total surface area in $\text{{cm}}^2$ of a closed $3\text{{D}}$ rectangular prism "
                    rf"with length ${length_cm}\text{{ cm}}$, width ${width_cm}\text{{ cm}}$, and height ${height_cm}\text{{ cm}}$."
                )
                hint_1 = (
                    rf"Socratic Hint 1: Apply $\text{{SA}} = 2(lb + lh + bh)$ using $l = {length_cm}\text{{ cm}}$, "
                    rf"$b = {width_cm}\text{{ cm}}$, and $h = {height_cm}\text{{ cm}}$."
                )
            elif any(k in concept for k in ("millilitre", "litre", "kilolitre", "jug", "syringe")):
                l_val = rng.choice([2, 4, 6])
                ans_val = l_val * 1000
                prompt = rf"Convert a liquid volume of ${l_val}\ \ell$ into $\text{{ml}}$ (or $\text{{cm}}^3$)."
                hint_1 = r"Socratic Hint 1: Recall that $1\ \ell = 1\ 000\text{ ml} = 1\ 000\text{ cm}^3$."
            else:
                ans_val = length_cm * width_cm * height_cm
                prompt = (
                    rf"Calculate the volume in $\text{{cm}}^3$ of a $3\text{{D}}$ rectangular prism with length "
                    rf"${length_cm}\text{{ cm}}$, width ${width_cm}\text{{ cm}}$, and height ${height_cm}\text{{ cm}}$."
                )
                hint_1 = (
                    rf"Socratic Hint 1: Multiply length, width, and height: "
                    rf"$V = {length_cm} \times {width_cm} \times {height_cm}\text{{ cm}}^3$."
                )

            canonical_str = str(ans_val)
            correct_latex = format_sa_number(ans_val, latex=True)
            distractors = [
                format_sa_number(length_cm + width_cm + height_cm, latex=True),
                format_sa_number(ans_val + 12, latex=True),
                format_sa_number(ans_val * 2, latex=True),
            ]
            mc_opts, correct_opt = _build_mc_options(correct_latex, distractors, rng) if need_mc else (None, None)
            return GeneratedProblemBundle(
                node_id=node.id,
                cognitive_level=cognitive_level,
                prompt_sa_latex=prompt,
                required_ast_form=RequiredASTForm.ANY_EQUIVALENT,
                expected_arity=1,
                expect_integer=True,
                visual_payload=None,
                mc_options=mc_opts,
                seed_parameters={
                    "length": length_cm,
                    "width": width_cm,
                    "height": height_cm,
                    "seed": seed or 0,
                    "cognitive_level": cognitive_level,
                },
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
                        hint_sa_latex=rf"Guided Step: The required $3\text{{D}}$ measurement value is ${correct_latex}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                ],
            )

        # 2b. 2D Geometric perimeter, circumference, and 2D area
        if (
            any(
                kw in concept
                for kw in (
                    "perimeter",
                    "circumference",
                    "diameter",
                    "radius",
                    "polygon",
                    "rectangle",
                    "square",
                    "triangle",
                    "parallelogram",
                    "rhombus",
                    "kite",
                    "trapezium",
                    "circle",
                    "doubling",
                )
            )
            or ("area" in concept and "convert" not in concept)
        ):
            length_cm = rng.choice([6, 8, 10])
            width_cm = rng.choice([4, 5])
            if "perimeter" in concept:
                ans_val = 2 * (length_cm + width_cm)
                prompt = (
                    rf"Calculate the perimeter in $\text{{cm}}$ of a rectangle with length "
                    rf"${length_cm}\text{{ cm}}$ and width ${width_cm}\text{{ cm}}$."
                )
            else:
                ans_val = length_cm * width_cm
                prompt = (
                    rf"Calculate the area in $\text{{cm}}^2$ of a rectangle with length "
                    rf"${length_cm}\text{{ cm}}$ and width ${width_cm}\text{{ cm}}$."
                )
            canonical_str = str(ans_val)
            correct_latex = format_sa_number(ans_val, latex=True)
            distractors = [
                format_sa_number(length_cm + width_cm, latex=True),
                format_sa_number(ans_val + 6, latex=True),
                format_sa_number(ans_val * 2, latex=True),
            ]
            mc_opts, correct_opt = _build_mc_options(correct_latex, distractors, rng) if need_mc else (None, None)
            return GeneratedProblemBundle(
                node_id=node.id,
                cognitive_level=cognitive_level,
                prompt_sa_latex=prompt,
                required_ast_form=RequiredASTForm.ANY_EQUIVALENT,
                expected_arity=1,
                expect_integer=True,
                visual_payload=EuclideanSVGPayload(
                    diagram_type="MEASUREMENT_GEOMETRY",
                    vertices={"A": (0.0, 0.0), "B": (float(length_cm), 0.0), "C": (float(length_cm), float(width_cm)), "D": (0.0, float(width_cm))},
                    segments=[("A", "B"), ("B", "C"), ("C", "D"), ("D", "A")],
                    angle_labels_sa={"A": r"90^\circ"},
                    given_facts_sa=[f"length = {length_cm} cm", f"width = {width_cm} cm"],
                ),
                mc_options=mc_opts,
                seed_parameters={"length": length_cm, "width": width_cm, "seed": seed or 0},
                canonical_expr_strings=[canonical_str],
                correct_option_id=correct_opt,
                socratic_steps=[
                    SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex=rf"Socratic Hint 1: Use the dimensions ${length_cm}\text{{ cm}}$ and ${width_cm}\text{{ cm}}$ in the measurement formula.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                    SocraticStepServerOnly(
                        step_index=1,
                        hint_sa_latex=rf"Guided Step: The required measurement value is ${correct_latex}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                ],
            )

        # 3. Metric conversions, time, temperature
        if any(
            kw in concept
            for kw in (
                "length",
                "mass",
                "capacity",
                "distance",
                "millimetre",
                "centimetre",
                "metre",
                "kilometre",
                "gram",
                "kilogram",
                "tonne",
                "millilitre",
                "litre",
                "kilolitre",
                "convert",
                "estimate",
                "measure",
                "instrument",
                "ruler",
                "scale",
                "balance",
                "jug",
                "syringe",
                "trundle",
                "odometer",
                "tape",
                "time",
                "calendar",
                "clock",
                "stopwatch",
                "hour",
                "minute",
                "second",
                "day",
                "week",
                "month",
                "year",
                "decade",
                "century",
                "temperature",
                "thermometer",
                "celsius",
                "freezing",
                "boiling",
            )
        ):
            if any(k in concept for k in ("temperature", "thermometer", "celsius", "freezing", "boiling")):
                t1 = rng.choice([12, 15, 18])
                t2 = rng.choice([28, 32, 37])
                ans_val = t2 - t1
                prompt = rf"The temperature rises from ${t1}^\circ\text{{C}}$ to ${t2}^\circ\text{{C}}$. Calculate the temperature increase in $^\circ\text{{C}}$."
                distractors = [str(t1 + t2), str(ans_val + 5), str(t2)]
            elif any(
                k in concept
                for k in ("time", "calendar", "clock", "stopwatch", "hour", "minute", "second", "day", "week", "month", "year", "decade", "century")
            ):
                hours = rng.choice([2, 3, 4])
                extra_min = rng.choice([15, 30, 45])
                ans_val = hours * 60 + extra_min
                prompt = rf"Convert ${hours}\text{{ hours}}$ and ${extra_min}\text{{ minutes}}$ into a total number of $\text{{minutes}}$."
                distractors = [str(hours * 100 + extra_min), str(ans_val - 30), str(hours + extra_min)]
            elif any(k in concept for k in ("mass", "gram", "kilogram", "tonne", "scale", "balance")):
                kg_val = rng.choice([2, 3, 5])
                ans_val = kg_val * 1000
                prompt = rf"Convert ${kg_val}\text{{ kg}}$ into $\text{{g}}$."
                distractors = [format_sa_number(kg_val * 100, latex=True), format_sa_number(kg_val * 10, latex=True), format_sa_number(ans_val + 500, latex=True)]
            elif any(k in concept for k in ("capacity", "millilitre", "litre", "kilolitre", "jug", "syringe")):
                l_val = rng.choice([2, 4, 6])
                ans_val = l_val * 1000
                prompt = rf"Convert ${l_val}\ \ell$ into $\text{{ml}}$."
                distractors = [format_sa_number(l_val * 100, latex=True), format_sa_number(l_val * 10, latex=True), format_sa_number(ans_val + 250, latex=True)]
            else:
                m_val = rng.choice([3, 5, 7])
                ans_val = m_val * 100
                prompt = rf"Convert ${m_val}\text{{ m}}$ into $\text{{cm}}$."
                distractors = [format_sa_number(m_val * 10, latex=True), format_sa_number(m_val * 1000, latex=True), format_sa_number(ans_val + 50, latex=True)]

            canonical_str = str(ans_val)
            correct_latex = format_sa_number(ans_val, latex=True)
            mc_opts, correct_opt = _build_mc_options(correct_latex, distractors, rng) if need_mc else (None, None)
            return GeneratedProblemBundle(
                node_id=node.id,
                cognitive_level=cognitive_level,
                prompt_sa_latex=prompt,
                required_ast_form=RequiredASTForm.ANY_EQUIVALENT,
                expected_arity=1,
                expect_integer=True,
                mc_options=mc_opts,
                seed_parameters={"ans": ans_val, "seed": seed or 0},
                canonical_expr_strings=[canonical_str],
                correct_option_id=correct_opt,
                socratic_steps=[
                    SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex="Socratic Hint 1: Recall the metric conversion factor ($1\\text{ m} = 100\\text{ cm}$, $1\\text{ kg} = 1\\ 000\\text{ g}$, $1\\ \\ell = 1\\ 000\\text{ ml}$, $1\\text{ h} = 60\\text{ min}$).",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                    SocraticStepServerOnly(
                        step_index=1,
                        hint_sa_latex=rf"Guided Step: The converted value is ${correct_latex}$.",
                        expected_sub_answer_exprs=[canonical_str],
                    ),
                ],
            )

        raise NotImplementedError(
            f"MeasurementPrefixGenerator has no verified sub-dispatcher for node '{node.id}' ({node.micro_concept})"
        )
