"""Math Academy Gold-Standard Generator for Grade 8 Product Rule of Exponents (gr8_nor_008)."""

import random

import sympy

from app.curriculum.loader import NodeRecord
from app.generators.base import (
    GeneratedProblemBundle,
    InteractiveWorkedExample,
    MultipleChoiceOption,
    QuestionGenerator,
    SocraticStepServerOnly,
    WorkedExampleStep,
)
from app.generators.registry import register_node_generator
from app.notation.ast_forms import RequiredASTForm
from app.notation.sa_formatter import sympy_to_sa_latex


def _wrap_math(expr_latex: str) -> str:
    """Ensure balanced inline South African $...$ delimiters."""
    stripped = expr_latex.strip()
    if stripped.startswith("$") and stripped.endswith("$"):
        return stripped
    return f"${stripped}$"


def _format_var_pow(var_name: str, exp: int) -> str:
    """Format a variable raised to a positive integer exponent, omitting exponent 1."""
    if exp == 1:
        return var_name
    return f"{var_name}^{{{exp}}}"


def _format_num_pow(base: int, exp: int) -> str:
    """Format a numerical base raised to a positive integer exponent, omitting exponent 1."""
    if exp == 1:
        return str(base)
    return f"{base}^{{{exp}}}"


def _fmt_signed_factor(n: int) -> str:
    """Wrap negative integers in brackets when following an operator in SA CAPS notation."""
    return f"({n})" if n < 0 else str(n)


def _build_shuffled_mc_options(
    correct_latex: str,
    distractors_latex: list[str],
    rng: random.Random,
) -> tuple[list[MultipleChoiceOption], str]:
    """Build 4 unique multiple-choice options (1 canonical + 3 misconception distractors)."""
    unique_distractors: list[str] = []
    seen = {_wrap_math(correct_latex)}
    for d in distractors_latex:
        wrapped = _wrap_math(d)
        if wrapped not in seen:
            seen.add(wrapped)
            unique_distractors.append(wrapped)

    if len(unique_distractors) != 3:
        raise ValueError(
            f"Distractor collision detected: {distractors_latex} vs {correct_latex}"
        )

    tagged_items = [("CORRECT", _wrap_math(correct_latex))] + [
        (f"DISTRACTOR_{idx}", d) for idx, d in enumerate(unique_distractors, start=1)
    ]
    rng.shuffle(tagged_items)

    option_letters = ["A", "B", "C", "D"]
    options: list[MultipleChoiceOption] = []
    correct_option_id = "A"
    for idx, (tag, label_latex) in enumerate(tagged_items):
        opt_id = option_letters[idx]
        if tag == "CORRECT":
            correct_option_id = opt_id
        options.append(MultipleChoiceOption(option_id=opt_id, label_sa_latex=label_latex))

    return options, correct_option_id


@register_node_generator("gr8_nor_008")
class Grade8ExponentsProductRulePrototypeGenerator(QuestionGenerator):
    """4-KP Mastery Ladder and Faded Worked Example generator for gr8_nor_008.

    - KP 1 (cognitive_level=1): Numerical base with SA '\\times' notation & invisible exponent 1.
    - KP 2 (cognitive_level=2): Symbolic base (2- and 3-factor products, including invisible exponent 1).
    - KP 3 (cognitive_level=3): Monomials with positive and negative numerical coefficients.
    - KP 4 (cognitive_level=4): Multi-factor mixed-base products requiring selective base grouping.
    """

    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        """Generate a KP-specific problem bundle and Faded Worked Example for gr8_nor_008."""
        rng = random.Random(seed)

        if cognitive_level <= 1:
            return self._generate_kp1_numerical_base(node=node, rng=rng, seed=seed)
        if cognitive_level == 2:
            return self._generate_kp2_symbolic_base(node=node, rng=rng, seed=seed)
        if cognitive_level == 3:
            return self._generate_kp3_signed_monomial_coefficients(
                node=node, rng=rng, seed=seed
            )
        return self._generate_kp4_mixed_base_products(node=node, rng=rng, seed=seed)

    def _generate_kp1_numerical_base(
        self,
        node: NodeRecord,
        rng: random.Random,
        seed: int | None,
    ) -> GeneratedProblemBundle:
        """KP 1: Numerical base with SA '\\times' notation and invisible exponent 1 traps."""
        base = rng.choice([2, 3, 5, 7, 10])
        variant = rng.choice(["TWO_POWERS", "INVISIBLE_ONE", "THREE_POWERS"])

        if variant == "INVISIBLE_ONE":
            if rng.choice([True, False]):
                exps = [1, rng.randint(3, 6)]
            else:
                exps = [rng.randint(3, 6), 1]
        elif variant == "THREE_POWERS":
            first_e = rng.randint(2, 4)
            last_e = rng.choice([e for e in (2, 3, 4, 5) if e != first_e])
            exps = [first_e, 1, last_e]
        else:
            m = rng.randint(2, 5)
            n = rng.choice([e for e in range(2, 6) if e != m])
            exps = [m, n]

        target_exp = sum(exps)
        base_sym = sympy.Integer(base)
        unevaluated_pow = sympy.Pow(base_sym, sympy.Integer(target_exp), evaluate=False)

        factors_latex = " \\times ".join(_format_num_pow(base, e) for e in exps)
        exp_sum_latex = " + ".join(str(e) for e in exps)
        correct_latex = f"{base}^{{{target_exp}}}"

        prod_exp = 1
        for e in exps:
            prod_exp *= e
        if prod_exp == target_exp or prod_exp == 1:
            wrong_exp_1 = target_exp - 1 if 1 in exps else prod_exp
        else:
            wrong_exp_1 = prod_exp

        if wrong_exp_1 == target_exp:
            wrong_exp_1 = target_exp + 2

        multiplied_base = base ** len(exps)
        distractors_latex = [
            f"{base}^{{{wrong_exp_1}}}",
            f"{multiplied_base}^{{{target_exp}}}",
            f"{multiplied_base}^{{{wrong_exp_1}}}",
        ]
        mc_options, correct_option_id = _build_shuffled_mc_options(
            correct_latex=correct_latex,
            distractors_latex=distractors_latex,
            rng=rng,
        )

        misconceptions: dict[str, str] = {
            str(
                sympy.Pow(
                    sympy.Integer(multiplied_base),
                    sympy.Integer(target_exp),
                    evaluate=False,
                )
            ): (
                f"You multiplied the bases to get ${multiplied_base}$. When multiplying powers with the same base, "
                f"**keep the base ${base}$ unchanged** and only add the exponents."
            ),
            str(int(base**target_exp)): (
                f"Your numerical value ${int(base**target_exp)}$ is mathematically equal to ${base}^{{{target_exp}}}$, "
                f"but the question asks for your answer in **exponential form**."
            ),
        }

        if 1 in exps:
            forgot_one_exp = target_exp - 1
            misconceptions[
                str(sympy.Pow(base_sym, sympy.Integer(forgot_one_exp), evaluate=False))
            ] = (
                f"You omitted the unwritten exponent on ${base}$. Remember that a base with no written "
                f"exponent has an exponent of $1$ $({base} = {base}^1)$, so that $1$ must be included when adding the exponents."
            )
        if prod_exp != target_exp and prod_exp != (target_exp - 1 if 1 in exps else -1):
            misconceptions[
                str(sympy.Pow(base_sym, sympy.Integer(prod_exp), evaluate=False))
            ] = (
                f"You multiplied the exponents to get ${prod_exp}$. When multiplying powers with the same base, "
                f"**add** the exponents instead of multiplying them."
            )

        ex_base = rng.choice([b for b in (2, 3, 5, 7) if b != base])
        ex_m = rng.randint(2, 4)
        ex_n = rng.choice([e for e in (2, 3, 4, 5) if e != ex_m])
        ex_sum = ex_m + ex_n

        worked_example = InteractiveWorkedExample(
            rule_summary_sa_latex=(
                r"**Product Rule:** When multiplying powers with the same base, keep the base the same and **add the exponents** $(a^m \times a^n = a^{m+n})$. A number with no written exponent has an exponent of $1$ $(a = a^1)$."
            ),
            example_prompt_sa_latex=(
                rf"Simplify the expression, leaving your answer in exponential form: "
                rf"${ex_base}^{{{ex_m}}} \times {ex_base}^{{{ex_n}}}$"
            ),
            modelled_steps=[
                WorkedExampleStep(
                    step_latex=rf"${ex_base}^{{{ex_m}}} \times {ex_base}^{{{ex_n}}} = {ex_base}^{{{ex_m} + {ex_n}}}$",
                    explanation_short=(
                        f"Keep the common base ${ex_base}$ and add the exponents ${ex_m}$ and ${ex_n}$."
                    ),
                ),
            ],
            faded_step_prompt_latex=rf"${ex_base}^{{{ex_m} + {ex_n}}} = \square$",
            faded_step_canonical_answer=f"{ex_base}^{ex_sum}",
        )

        return GeneratedProblemBundle(
            node_id=node.id,
            cognitive_level=1,
            prompt_sa_latex=(
                rf"Simplify the following expression, leaving your answer in exponential form: "
                rf"${factors_latex}$"
            ),
            required_ast_form=RequiredASTForm.POSITIVE_EXPONENTS_ONLY,
            expected_arity=1,
            mc_options=mc_options,
            worked_example=worked_example,
            seed_parameters={"kp": 1, "base": base, "exps": exps, "seed": seed},
            canonical_expr_strings=[str(unevaluated_pow)],
            misconception_diagnostics=misconceptions,
            correct_option_id=correct_option_id,
            socratic_steps=[
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=(
                        rf"All factors have the same base ${base}$. Keep the base ${base}$ "
                        rf"and add the exponents: ${exp_sum_latex}$."
                    ),
                    expected_sub_answer_exprs=[str(target_exp), str(unevaluated_pow)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        rf"Since ${exp_sum_latex} = {target_exp}$, write the base ${base}$ raised to the "
                        rf"exponent ${target_exp}$: ${base}^{{{target_exp}}}$."
                    ),
                    expected_sub_answer_exprs=[str(unevaluated_pow)],
                ),
            ],
        )

    def _generate_kp2_symbolic_base(
        self,
        node: NodeRecord,
        rng: random.Random,
        seed: int | None,
    ) -> GeneratedProblemBundle:
        """KP 2: Single symbolic base including invisible exponent 1 and 3-factor products."""
        var_name = rng.choice(["x", "y", "a", "p", "m"])
        variant = rng.choice(["STANDARD", "INVISIBLE_ONE", "THREE_FACTORS"])

        if variant == "INVISIBLE_ONE":
            exps = [1, rng.randint(3, 7)] if rng.choice([True, False]) else [rng.randint(3, 7), 1]
        elif variant == "THREE_FACTORS":
            first_e = rng.randint(2, 4)
            last_e = rng.choice([e for e in (2, 3, 4, 5) if e != first_e])
            exps = [first_e, 1, last_e]
        else:
            m = rng.randint(2, 6)
            n = rng.choice([e for e in range(2, 7) if e != m])
            exps = [m, n]

        sym = sympy.Symbol(var_name)
        target_exp = sum(exps)
        simplified_expr = sym**target_exp
        correct_latex = sympy_to_sa_latex(simplified_expr)

        factors_latex = " \\times ".join(_format_var_pow(var_name, e) for e in exps)
        exp_sum_latex = " + ".join(str(e) for e in exps)

        prod_exp = 1
        for e in exps:
            prod_exp *= e
        wrong_exp = target_exp - 1 if 1 in exps else prod_exp
        if wrong_exp == target_exp:
            wrong_exp = target_exp + 2

        num_factors = len(exps)
        diff_exp = max(2, abs(exps[0] - exps[-1]))
        if diff_exp in (target_exp, wrong_exp):
            diff_exp = target_exp + 3

        distractors_latex = [
            sympy_to_sa_latex(sym**wrong_exp),
            sympy_to_sa_latex(num_factors * sym**target_exp),
            sympy_to_sa_latex(sym**diff_exp),
        ]
        mc_options, correct_option_id = _build_shuffled_mc_options(
            correct_latex=correct_latex,
            distractors_latex=distractors_latex,
            rng=rng,
        )

        misconceptions: dict[str, str] = {
            str(sym**wrong_exp): (
                f"Remember that ${var_name}$ on its own means ${var_name}^1$. "
                f"Include that $1$ when adding the exponents."
                if 1 in exps
                else f"You multiplied the exponents to get ${var_name}^{{{wrong_exp}}}$. "
                f"When multiplying powers with the same base, **add** the exponents instead."
            ),
            str(num_factors * sym**target_exp): (
                f"You wrote a front number of ${num_factors}$ in front of ${var_name}^{{{target_exp}}}$. "
                f"We only add front numbers when **adding** like terms — here we are **multiplying**, so no front number is needed."
            ),
        }

        ex_var = rng.choice([v for v in ("x", "y", "a", "p") if v != var_name])
        ex_m = rng.randint(3, 6)
        ex_sum = ex_m + 1

        worked_example = InteractiveWorkedExample(
            rule_summary_sa_latex=(
                r"**Multiplying Letter Powers:** When multiplying the same letter bases, keep the letter and **add the exponents** $(x^m \times x^n = x^{m+n})$. A letter with no written exponent has an exponent of $1$ $(x = x^1)$."
            ),
            example_prompt_sa_latex=rf"Simplify: ${ex_var}^{{{ex_m}}} \times {ex_var}$",
            modelled_steps=[
                WorkedExampleStep(
                    step_latex=rf"${ex_var}^{{{ex_m}}} \times {ex_var}^1 = {ex_var}^{{{ex_m} + 1}}$",
                    explanation_short=(
                        f"Rewrite ${ex_var}$ as ${ex_var}^1$, keep the base ${ex_var}$, and add the exponents ${ex_m}$ and $1$."
                    ),
                ),
            ],
            faded_step_prompt_latex=rf"${ex_var}^{{{ex_m} + 1}} = \square$",
            faded_step_canonical_answer=f"{ex_var}^{ex_sum}",
        )

        return GeneratedProblemBundle(
            node_id=node.id,
            cognitive_level=2,
            prompt_sa_latex=rf"Simplify: ${factors_latex}$",
            required_ast_form=RequiredASTForm.POSITIVE_EXPONENTS_ONLY,
            expected_arity=1,
            mc_options=mc_options,
            worked_example=worked_example,
            seed_parameters={"kp": 2, "var": var_name, "exps": exps, "seed": seed},
            canonical_expr_strings=[str(simplified_expr)],
            misconception_diagnostics=misconceptions,
            correct_option_id=correct_option_id,
            socratic_steps=[
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=(
                        rf"Apply the product rule to the base ${var_name}$ $({var_name} = {var_name}^1)$. "
                        rf"What is the sum of the exponents ${exp_sum_latex}$?"
                    ),
                    expected_sub_answer_exprs=[str(target_exp), str(simplified_expr)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        rf"Combine the base ${var_name}$ and the summed exponent ${target_exp}$ "
                        rf"to write ${correct_latex}$."
                    ),
                    expected_sub_answer_exprs=[str(simplified_expr)],
                ),
            ],
        )

    def _generate_kp3_signed_monomial_coefficients(
        self,
        node: NodeRecord,
        rng: random.Random,
        seed: int | None,
    ) -> GeneratedProblemBundle:
        """KP 3: Monomials with positive and negative numerical coefficients."""
        var1_name, var2_name = rng.choice([("x", "y"), ("a", "b"), ("p", "q"), ("m", "n")])
        sign_mode = rng.choice(["POS_POS", "NEG_POS", "NEG_NEG"])
        abs_c1 = rng.randint(2, 6)
        abs_c2 = rng.choice([c for c in range(2, 7) if c != abs_c1])

        if sign_mode == "NEG_POS":
            c1, c2 = -abs_c1, abs_c2
        elif sign_mode == "NEG_NEG":
            c1, c2 = -abs_c1, -abs_c2
        else:
            c1, c2 = abs_c1, abs_c2

        m1 = rng.randint(2, 5)
        m2 = rng.choice([e for e in range(1, 5) if e != m1])
        n1 = rng.randint(1, 4)
        n2 = rng.choice([e for e in range(2, 6) if e != n1])

        v1 = sympy.Symbol(var1_name)
        v2 = sympy.Symbol(var2_name)

        term1_expr = c1 * (v1**m1) * (v2**n1)
        term2_expr = c2 * (v1**m2) * (v2**n2)
        simplified_expr = sympy.simplify(term1_expr * term2_expr)

        coeff_prod = c1 * c2
        coeff_sum = c1 + c2
        if coeff_sum in (0, coeff_prod, -coeff_prod):
            coeff_sum = abs_c1 + abs_c2 + 1

        exp1_sum = m1 + m2
        exp2_sum = n1 + n2
        exp1_prod = m1 * m2 if m1 * m2 != exp1_sum else exp1_sum + 2
        exp2_prod = n1 * n2 if n1 * n2 != exp2_sum else exp2_sum + 2

        t1_body = f"{c1}{_format_var_pow(var1_name, m1)}{_format_var_pow(var2_name, n1)}"
        t2_body = f"{c2}{_format_var_pow(var1_name, m2)}{_format_var_pow(var2_name, n2)}"
        prompt_expr_latex = (
            f"({t1_body})({t2_body})"
            if (c1 < 0 or c2 < 0)
            else f"{t1_body} \\times {t2_body}"
        )
        correct_latex = f"{coeff_prod}{var1_name}^{{{exp1_sum}}}{var2_name}^{{{exp2_sum}}}"
        c2_fmt = _fmt_signed_factor(c2)

        distractors_latex = [
            f"{coeff_sum}{var1_name}^{{{exp1_sum}}}{var2_name}^{{{exp2_sum}}}",
            f"{coeff_prod}{var1_name}^{{{exp1_prod}}}{var2_name}^{{{exp2_prod}}}",
            f"{-coeff_prod}{var1_name}^{{{exp1_sum}}}{var2_name}^{{{exp2_sum}}}",
        ]
        mc_options, correct_option_id = _build_shuffled_mc_options(
            correct_latex=correct_latex,
            distractors_latex=distractors_latex,
            rng=rng,
        )

        misconceptions: dict[str, str] = {
            str(coeff_sum * (v1**exp1_sum) * (v2**exp2_sum)): (
                f"You added the front numbers $({c1} + {c2_fmt} = {coeff_sum})$. "
                f"**Multiply** the front numbers $({c1} \\times {c2_fmt} = {coeff_prod})$ and add the exponents."
            ),
            str(-coeff_prod * (v1**exp1_sum) * (v2**exp2_sum)): (
                f"Check the sign of your front number: ${c1} \\times {c2_fmt} = {coeff_prod}$."
            ),
            str(coeff_prod * (v1**exp1_prod) * (v2**exp2_prod)): (
                f"You multiplied the front numbers correctly $({coeff_prod})$, "
                f"but you also multiplied the exponents. **Add** the exponents of each matching variable instead."
            ),
        }

        ex_c1, ex_c2 = -3, 4
        ex_m1, ex_m2 = 2, 3
        ex_n1, ex_n2 = 1, 4
        ex_coeff_prod = ex_c1 * ex_c2
        ex_m_sum = ex_m1 + ex_m2
        ex_n_sum = ex_n1 + ex_n2

        worked_example = InteractiveWorkedExample(
            rule_summary_sa_latex=(
                r"**Multiplying Terms with Front Numbers:** First multiply the front numbers (watch the $+$ and $-$ signs), then **add the exponents** of matching letters."
            ),
            example_prompt_sa_latex=(
                rf"Simplify: $({ex_c1}{var1_name}^{{{ex_m1}}}{var2_name})({ex_c2}{var1_name}^{{{ex_m2}}}{var2_name}^{{{ex_n2}}})$"
            ),
            modelled_steps=[
                WorkedExampleStep(
                    step_latex=(
                        rf"$({ex_c1} \times {ex_c2}) \times "
                        rf"({var1_name}^{{{ex_m1}}} \times {var1_name}^{{{ex_m2}}}) \times "
                        rf"({var2_name}^1 \times {var2_name}^{{{ex_n2}}})$"
                    ),
                    explanation_short="Group the front numbers and the matching letters (a letter with no written exponent has exponent $1$).",
                ),
                WorkedExampleStep(
                    step_latex=(
                        rf"${ex_coeff_prod}{var1_name}^{{{ex_m1} + {ex_m2}}}"
                        rf"{var2_name}^{{1 + {ex_n2}}}$"
                    ),
                    explanation_short=(
                        f"Multiply the front numbers $({ex_c1} \\times {ex_c2} = {ex_coeff_prod})$ "
                        f"and add the exponents of the matching letters ${var1_name}$ and ${var2_name}$."
                    ),
                ),
            ],
            faded_step_prompt_latex=(
                rf"${ex_coeff_prod}{var1_name}^{{{ex_m1} + {ex_m2}}}"
                rf"{var2_name}^{{1 + {ex_n2}}} = \square$"
            ),
            faded_step_canonical_answer=(
                f"{ex_coeff_prod}{var1_name}^{ex_m_sum}{var2_name}^{ex_n_sum}"
            ),
        )

        return GeneratedProblemBundle(
            node_id=node.id,
            cognitive_level=3,
            prompt_sa_latex=rf"Simplify: ${prompt_expr_latex}$",
            required_ast_form=RequiredASTForm.POSITIVE_EXPONENTS_ONLY,
            expected_arity=1,
            mc_options=mc_options,
            worked_example=worked_example,
            seed_parameters={
                "kp": 3,
                "vars": (var1_name, var2_name),
                "c1": c1,
                "c2": c2,
                "m1": m1,
                "m2": m2,
                "n1": n1,
                "n2": n2,
                "seed": seed,
            },
            canonical_expr_strings=[str(simplified_expr)],
            misconception_diagnostics=misconceptions,
            correct_option_id=correct_option_id,
            socratic_steps=[
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=(
                        rf"First multiply the front numbers $({c1} \times {c2_fmt})$ "
                        rf"and add the exponents of ${var1_name}$ $({m1} + {m2})$."
                    ),
                    expected_sub_answer_exprs=[
                        f"{coeff_prod}*{var1_name}**{exp1_sum}",
                        str(simplified_expr),
                    ],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        rf"Now add the exponents of ${var2_name}$ $({n1} + {n2} = {exp2_sum})$ "
                        rf"and combine all parts: ${correct_latex}$."
                    ),
                    expected_sub_answer_exprs=[str(simplified_expr)],
                ),
            ],
        )

    def _generate_kp4_mixed_base_products(
        self,
        node: NodeRecord,
        rng: random.Random,
        seed: int | None,
    ) -> GeneratedProblemBundle:
        """KP 4: Three-factor mixed-base products requiring selective base combination."""
        var1_name, var2_name = rng.choice([("x", "y"), ("a", "b"), ("p", "q")])
        c1 = rng.randint(2, 4)
        c2 = rng.randint(2, 5)
        c3 = rng.randint(2, 4)
        m1 = rng.randint(2, 5)
        k1 = rng.randint(2, 4)
        m2 = rng.choice([e for e in range(1, 5) if e != m1])

        v1 = sympy.Symbol(var1_name)
        v2 = sympy.Symbol(var2_name)

        simplified_expr = sympy.simplify((c1 * v1**m1) * (c2 * v2**k1) * (c3 * v1**m2))
        coeff_prod = c1 * c2 * c3
        coeff_sum = c1 + c2 + c3
        exp1_sum = m1 + m2
        all_exp_sum = m1 + k1 + m2

        mult_exp1 = m1 * m2
        if mult_exp1 in (exp1_sum, all_exp_sum):
            mult_exp1 = all_exp_sum + 1

        f1_latex = f"{c1}{_format_var_pow(var1_name, m1)}"
        f2_latex = f"{c2}{_format_var_pow(var2_name, k1)}"
        f3_latex = f"{c3}{_format_var_pow(var1_name, m2)}"
        correct_latex = f"{coeff_prod}{var1_name}^{{{exp1_sum}}}{var2_name}^{{{k1}}}"

        distractors_latex = [
            f"{coeff_prod}{var1_name}^{{{all_exp_sum}}}{var2_name}^{{{k1}}}",
            f"{coeff_sum}{var1_name}^{{{exp1_sum}}}{var2_name}^{{{k1}}}",
            f"{coeff_prod}{var1_name}^{{{mult_exp1}}}{var2_name}^{{{k1}}}",
        ]
        mc_options, correct_option_id = _build_shuffled_mc_options(
            correct_latex=correct_latex,
            distractors_latex=distractors_latex,
            rng=rng,
        )

        misconceptions: dict[str, str] = {
            str(coeff_prod * (v1**all_exp_sum) * (v2**k1)): (
                f"You added the exponent of ${var2_name}^{{{k1}}}$ onto the base ${var1_name}$. "
                f"Only add exponents of powers that have the **exact same base**."
            ),
            str(coeff_sum * (v1**exp1_sum) * (v2**k1)): (
                f"You added the front numbers $({c1} + {c2} + {c3} = {coeff_sum})$. "
                f"**Multiply** all three front numbers: ${c1} \\times {c2} \\times {c3} = {coeff_prod}$."
            ),
        }

        worked_example = InteractiveWorkedExample(
            rule_summary_sa_latex=(
                r"**Grouping Matching Bases:** Multiply all the front numbers together first. Then **add the exponents** only for letters that are the exact same base."
            ),
            example_prompt_sa_latex=(
                rf"Simplify: $2{var1_name}^3 \times 3{var2_name}^2 \times 5{var1_name}^4$"
            ),
            modelled_steps=[
                WorkedExampleStep(
                    step_latex=rf"$(2 \times 3 \times 5) \times ({var1_name}^3 \times {var1_name}^4) \times {var2_name}^2$",
                    explanation_short=(
                        f"Multiply the front numbers $(2 \\times 3 \\times 5 = 30)$ and group the matching ${var1_name}$ letters. Keep ${var2_name}^2$ separate."
                    ),
                ),
            ],
            faded_step_prompt_latex=rf"$30{var1_name}^{{3 + 4}}{var2_name}^2 = \square$",
            faded_step_canonical_answer=f"30{var1_name}^7{var2_name}^2",
        )

        return GeneratedProblemBundle(
            node_id=node.id,
            cognitive_level=4,
            prompt_sa_latex=rf"Simplify: ${f1_latex} \times {f2_latex} \times {f3_latex}$",
            required_ast_form=RequiredASTForm.POSITIVE_EXPONENTS_ONLY,
            expected_arity=1,
            mc_options=mc_options,
            worked_example=worked_example,
            seed_parameters={
                "kp": 4,
                "vars": (var1_name, var2_name),
                "c1": c1,
                "c2": c2,
                "c3": c3,
                "m1": m1,
                "k1": k1,
                "m2": m2,
                "seed": seed,
            },
            canonical_expr_strings=[str(simplified_expr)],
            misconception_diagnostics=misconceptions,
            correct_option_id=correct_option_id,
            socratic_steps=[
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=(
                        rf"Multiply the three front numbers $({c1} \times {c2} \times {c3})$ "
                        rf"and add the exponents of the ${var1_name}$ powers $({var1_name}^{{{m1}}} \times {var1_name}^{{{m2}}})$."
                    ),
                    expected_sub_answer_exprs=[str(simplified_expr)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        rf"Include the unchanged ${var2_name}^{{{k1}}}$ factor to write the complete simplified product: ${correct_latex}$."
                    ),
                    expected_sub_answer_exprs=[str(simplified_expr)],
                ),
            ],
        )