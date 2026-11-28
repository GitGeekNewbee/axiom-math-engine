"""Math Academy Gold-Standard Generators for Grade 8 Core Exponent Laws:
- gr8_nor_009: Quotient Rule of Exponents (a^m / a^n = a^(m-n), m > n)
- gr8_nor_010: Power of a Power & Power of a Product ((a^m)^n = a^(mn), (ab)^n = a^n b^n)
- gr8_nor_011: Zero-Exponent Rule (a^0 = 1, a != 0)
"""

import random

import sympy

from app.curriculum.loader import NodeRecord
from app.generators.algebraic.exponents_prototype import (
    _build_shuffled_mc_options,
    _fmt_signed_factor,
    _format_num_pow,
    _format_var_pow,
)
from app.generators.base import (
    GeneratedProblemBundle,
    InteractiveWorkedExample,
    QuestionGenerator,
    SocraticStepServerOnly,
    WorkedExampleStep,
)
from app.generators.registry import register_node_generator
from app.notation.ast_forms import RequiredASTForm
from app.notation.sa_formatter import sympy_to_sa_latex


# ===========================================================================
# NODE 1: gr8_nor_009 — Quotient Rule of Exponents (a^m / a^n = a^(m-n), m > n)
# ===========================================================================


@register_node_generator("gr8_nor_009")
class Grade8ExponentsQuotientRuleGenerator(QuestionGenerator):
    """4-KP Mastery Ladder and Faded Worked Example generator for gr8_nor_009."""

    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        rng = random.Random(seed)
        if cognitive_level <= 1:
            return self._generate_kp1_numerical_quotient(node=node, rng=rng, seed=seed)
        if cognitive_level == 2:
            return self._generate_kp2_symbolic_quotient(node=node, rng=rng, seed=seed)
        if cognitive_level == 3:
            return self._generate_kp3_signed_monomial_quotient(node=node, rng=rng, seed=seed)
        return self._generate_kp4_cancelling_variable_quotient(node=node, rng=rng, seed=seed)

    def _generate_kp1_numerical_quotient(
        self,
        node: NodeRecord,
        rng: random.Random,
        seed: int | None,
    ) -> GeneratedProblemBundle:
        """KP 1: Numerical base quotient with fraction or division symbol and invisible exponent 1."""
        base = rng.choice([2, 3, 5, 7, 10])
        variant = rng.choice(["FRACTION_STANDARD", "INVISIBLE_ONE", "DIV_SYMBOL"])

        if variant == "INVISIBLE_ONE":
            n = 1
            m = rng.randint(4, 8)
        else:
            n = rng.randint(2, 4)
            m = n + rng.randint(2, 5)

        target_exp = m - n
        sum_exp = m + n
        base_sym = sympy.Integer(base)
        unevaluated_pow = sympy.Pow(base_sym, sympy.Integer(target_exp), evaluate=False)

        num_tex = _format_num_pow(base, m)
        den_tex = _format_num_pow(base, n)
        if variant == "DIV_SYMBOL":
            prompt_math = rf"{num_tex} \div {den_tex}"
        else:
            prompt_math = rf"\dfrac{{{num_tex}}}{{{den_tex}}}"

        correct_latex = f"{base}^{{{target_exp}}}"

        wrong_exp_alt = (
            m
            if n == 1
            else (m // n if m % n == 0 and (m // n) != target_exp else target_exp + 1)
        )
        if wrong_exp_alt in (target_exp, sum_exp):
            wrong_exp_alt = sum_exp + 1

        distractors_latex = [
            f"{base}^{{{sum_exp}}}",
            f"{base}^{{{wrong_exp_alt}}}",
            f"1^{{{target_exp}}}",
        ]
        mc_options, correct_option_id = _build_shuffled_mc_options(
            correct_latex=correct_latex,
            distractors_latex=distractors_latex,
            rng=rng,
        )

        misconceptions: dict[str, str] = {
            str(sympy.Pow(base_sym, sympy.Integer(sum_exp), evaluate=False)): (
                f"You added the exponents $({m} + {n} = {sum_exp})$. When **dividing** powers with the same base, "
                f"**subtract** the denominator exponent from the numerator exponent: ${m} - {n}$."
            ),
            "1": (
                f"You divided the bases $({base} \\div {base} = 1)$. When dividing powers with the same base, "
                f"**keep the base ${base}$ unchanged** and subtract the exponents."
            ),
            str(int(base**target_exp)): (
                f"Your numerical value ${int(base**target_exp)}$ equals ${base}^{{{target_exp}}}$, "
                f"but the question asks for your answer in **exponential form**."
            ),
        }

        if n == 1:
            misconceptions[str(sympy.Pow(base_sym, sympy.Integer(m), evaluate=False))] = (
                f"Remember that ${base}$ in the denominator has an unwritten exponent of $1$ $({base} = {base}^1)$, "
                f"so subtract $1$ from the numerator exponent: ${m} - 1 = {target_exp}$."
            )
        elif m % n == 0 and (m // n) != target_exp:
            div_exp = m // n
            misconceptions[str(sympy.Pow(base_sym, sympy.Integer(div_exp), evaluate=False))] = (
                f"You divided the exponents $({m} \\div {n} = {div_exp})$. For the quotient rule, "
                f"**subtract** the exponents instead of dividing them: ${m} - {n}$."
            )

        ex_base = rng.choice([b for b in (2, 3, 5, 7) if b != base])
        ex_n = rng.randint(2, 3)
        ex_m = ex_n + rng.randint(3, 5)
        ex_diff = ex_m - ex_n

        worked_example = InteractiveWorkedExample(
            rule_summary_sa_latex=(
                r"**Quotient Rule:** When dividing powers with the same base, keep the base the same and **subtract the bottom exponent from the top exponent** $\left(\dfrac{a^m}{a^n} = a^{m-n}\right)$. The top exponent is bigger, so the answer has a positive exponent."
            ),
            example_prompt_sa_latex=(
                rf"Simplify, leaving your answer in exponential form: $\dfrac{{{ex_base}^{{{ex_m}}}}}{{{ex_base}^{{{ex_n}}}}}$"
            ),
            modelled_steps=[
                WorkedExampleStep(
                    step_latex=rf"$\dfrac{{{ex_base}^{{{ex_m}}}}}{{{ex_base}^{{{ex_n}}}}} = {ex_base}^{{{ex_m} - {ex_n}}}$",
                    explanation_short=(
                        f"Keep the common base ${ex_base}$ and subtract the bottom exponent ${ex_n}$ from the top exponent ${ex_m}$."
                    ),
                ),
            ],
            faded_step_prompt_latex=rf"${ex_base}^{{{ex_m} - {ex_n}}} = \square$",
            faded_step_canonical_answer=f"{ex_base}^{ex_diff}",
        )

        return GeneratedProblemBundle(
            node_id=node.id,
            cognitive_level=1,
            prompt_sa_latex=rf"Simplify, leaving your answer in exponential form: ${prompt_math}$",
            required_ast_form=RequiredASTForm.POSITIVE_EXPONENTS_ONLY,
            expected_arity=1,
            mc_options=mc_options,
            worked_example=worked_example,
            seed_parameters={"kp": 1, "base": base, "m": m, "n": n, "seed": seed},
            canonical_expr_strings=[str(unevaluated_pow)],
            misconception_diagnostics=misconceptions,
            correct_option_id=correct_option_id,
            socratic_steps=[
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=(
                        rf"Keep the base ${base}$ unchanged and subtract the denominator exponent "
                        rf"from the numerator exponent: what is ${m} - {n}$?"
                    ),
                    expected_sub_answer_exprs=[str(target_exp), str(unevaluated_pow)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        rf"Since ${m} - {n} = {target_exp}$, write the base ${base}$ raised to the "
                        rf"exponent ${target_exp}$: ${base}^{{{target_exp}}}$."
                    ),
                    expected_sub_answer_exprs=[str(unevaluated_pow)],
                ),
            ],
        )

    def _generate_kp2_symbolic_quotient(
        self,
        node: NodeRecord,
        rng: random.Random,
        seed: int | None,
    ) -> GeneratedProblemBundle:
        """KP 2: Symbolic base quotients including invisible exponent 1 and product-over-power."""
        var_name = rng.choice(["x", "y", "a", "p", "m"])
        sym = sympy.Symbol(var_name)
        variant = rng.choice(["STANDARD", "INVISIBLE_ONE"])

        if variant == "INVISIBLE_ONE":
            m = rng.randint(5, 9)
            n = 1
            target_exp = m - 1
            sum_exp = m + 1
            prompt_math = rf"\dfrac{{{var_name}^{{{m}}}}}{{{var_name}}}"
            step0_expr = f"{m} - 1"
        else:
            n = rng.randint(2, 4)
            m = n + rng.randint(2, 6)
            target_exp = m - n
            sum_exp = m + n
            prompt_math = rf"\dfrac{{{var_name}^{{{m}}}}}{{{var_name}^{{{n}}}}}"
            step0_expr = f"{m} - {n}"

        simplified_expr = sym**target_exp
        correct_latex = sympy_to_sa_latex(simplified_expr)

        alt_wrong_exp = (
            m
            if n == 1
            else (target_exp + 1 if target_exp + 1 != sum_exp else target_exp + 2)
        )
        distractors_latex = [
            sympy_to_sa_latex(sym**sum_exp),
            sympy_to_sa_latex(sym**alt_wrong_exp),
            f"{target_exp}{var_name}",
        ]
        mc_options, correct_option_id = _build_shuffled_mc_options(
            correct_latex=correct_latex,
            distractors_latex=distractors_latex,
            rng=rng,
        )

        misconceptions: dict[str, str] = {
            str(sym**sum_exp): (
                f"You added the denominator exponent instead of subtracting it. "
                f"When dividing powers of ${var_name}$, **subtract** the bottom exponent: ${step0_expr} = {target_exp}$."
            ),
            str(target_exp * sym): (
                f"Keep ${target_exp}$ in the **exponent** position on base ${var_name}$ (${correct_latex}$), "
                f"not as a front number in front of ${var_name}$."
            ),
        }
        if n == 1:
            misconceptions[str(sym**m)] = (
                f"Remember that ${var_name}$ in the denominator means ${var_name}^1$. "
                f"Subtract $1$ from the numerator exponent: ${m} - 1 = {target_exp}$."
            )

        ex_var = rng.choice([v for v in ("x", "y", "a", "p") if v != var_name])
        ex_m = rng.randint(6, 8)
        ex_diff = ex_m - 1

        worked_example = InteractiveWorkedExample(
            rule_summary_sa_latex=(
                r"**Dividing Letter Powers:** Keep the letter base and **subtract the bottom exponent from the top exponent** $\left(\dfrac{x^m}{x^n} = x^{m-n}\right)$. The top exponent is bigger, so the answer has a positive exponent. A letter with no written exponent has an exponent of $1$ $(x = x^1)$."
            ),
            example_prompt_sa_latex=rf"Simplify: $\dfrac{{{ex_var}^{{{ex_m}}}}}{{{ex_var}}}$",
            modelled_steps=[
                WorkedExampleStep(
                    step_latex=rf"$\dfrac{{{ex_var}^{{{ex_m}}}}}{{{ex_var}^1}} = {ex_var}^{{{ex_m} - 1}}$",
                    explanation_short=(
                        f"Rewrite ${ex_var}$ in the denominator as ${ex_var}^1$ and subtract the exponents."
                    ),
                ),
            ],
            faded_step_prompt_latex=rf"${ex_var}^{{{ex_m} - 1}} = \square$",
            faded_step_canonical_answer=f"{ex_var}^{ex_diff}",
        )

        return GeneratedProblemBundle(
            node_id=node.id,
            cognitive_level=2,
            prompt_sa_latex=rf"Simplify: ${prompt_math}$",
            required_ast_form=RequiredASTForm.POSITIVE_EXPONENTS_ONLY,
            expected_arity=1,
            mc_options=mc_options,
            worked_example=worked_example,
            seed_parameters={"kp": 2, "var": var_name, "m": m, "n": n, "seed": seed},
            canonical_expr_strings=[str(simplified_expr)],
            misconception_diagnostics=misconceptions,
            correct_option_id=correct_option_id,
            socratic_steps=[
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=(
                        rf"Apply the quotient rule to base ${var_name}$. "
                        rf"What is the resulting exponent when you calculate ${step0_expr}$?"
                    ),
                    expected_sub_answer_exprs=[str(target_exp), str(simplified_expr)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        rf"Write the base ${var_name}$ raised to the exponent ${target_exp}$: ${correct_latex}$."
                    ),
                    expected_sub_answer_exprs=[str(simplified_expr)],
                ),
            ],
        )

    def _generate_kp3_signed_monomial_quotient(
        self,
        node: NodeRecord,
        rng: random.Random,
        seed: int | None,
    ) -> GeneratedProblemBundle:
        """KP 3: Signed monomial quotients with integer coefficient division."""
        var1_name, var2_name = rng.choice([("x", "y"), ("a", "b"), ("p", "q"), ("m", "n")])
        v1 = sympy.Symbol(var1_name)
        v2 = sympy.Symbol(var2_name)

        abs_quot = rng.randint(2, 6)
        abs_c2 = rng.randint(2, 5)
        abs_c1 = abs_quot * abs_c2

        sign_mode = rng.choice(["POS_POS", "NEG_POS", "NEG_NEG"])
        if sign_mode == "NEG_POS":
            c1, c2 = -abs_c1, abs_c2
        elif sign_mode == "NEG_NEG":
            c1, c2 = -abs_c1, -abs_c2
        else:
            c1, c2 = abs_c1, abs_c2

        m2 = rng.randint(1, 3)
        m1 = m2 + rng.randint(2, 4)
        n2 = rng.randint(1, 3)
        n1 = n2 + rng.choice([e for e in range(2, 5) if (n2 + e) != (m1 - m2 + n2)])

        coeff_quot = c1 // c2
        coeff_diff = c1 - c2
        if coeff_diff in (0, coeff_quot, -coeff_quot):
            coeff_diff = c1 + c2

        exp1_diff = m1 - m2
        exp2_diff = n1 - n2
        exp1_sum = m1 + m2
        exp2_sum = n1 + n2

        simplified_expr = coeff_quot * (v1**exp1_diff) * (v2**exp2_diff)
        correct_latex = f"{coeff_quot}{var1_name}^{{{exp1_diff}}}{var2_name}^{{{exp2_diff}}}"

        num_tex = f"{c1}{_format_var_pow(var1_name, m1)}{_format_var_pow(var2_name, n1)}"
        den_tex = f"{c2}{_format_var_pow(var1_name, m2)}{_format_var_pow(var2_name, n2)}"
        c2_fmt = _fmt_signed_factor(c2)

        distractors_latex = [
            f"{coeff_diff}{var1_name}^{{{exp1_diff}}}{var2_name}^{{{exp2_diff}}}",
            f"{-coeff_quot}{var1_name}^{{{exp1_diff}}}{var2_name}^{{{exp2_diff}}}",
            f"{coeff_quot}{var1_name}^{{{exp1_sum}}}{var2_name}^{{{exp2_sum}}}",
        ]
        mc_options, correct_option_id = _build_shuffled_mc_options(
            correct_latex=correct_latex,
            distractors_latex=distractors_latex,
            rng=rng,
        )

        misconceptions: dict[str, str] = {
            str(coeff_diff * (v1**exp1_diff) * (v2**exp2_diff)): (
                f"You subtracted the front numbers $({c1} - {c2_fmt} = {coeff_diff})$. "
                f"**Divide** the front numbers $({c1} \\div {c2_fmt} = {coeff_quot})$ and subtract the exponents."
            ),
            str(-coeff_quot * (v1**exp1_diff) * (v2**exp2_diff)): (
                f"Check the sign of your front number: ${c1} \\div {c2_fmt} = {coeff_quot}$."
            ),
            str(coeff_quot * (v1**exp1_sum) * (v2**exp2_sum)): (
                f"You divided the front numbers correctly $({coeff_quot})$, "
                f"but you added the exponents instead of subtracting them."
            ),
        }

        worked_example = InteractiveWorkedExample(
            rule_summary_sa_latex=(
                r"**Dividing Terms with Front Numbers:** First divide the front numbers (watch the $+$ and $-$ signs), then **subtract the bottom exponent from the top exponent** for each matching letter."
            ),
            example_prompt_sa_latex=(
                rf"Simplify: $\dfrac{{-18{var1_name}^6{var2_name}^5}}{{3{var1_name}^2{var2_name}}}$"
            ),
            modelled_steps=[
                WorkedExampleStep(
                    step_latex=(
                        rf"$\left(\dfrac{{-18}}{{3}}\right) \times "
                        rf"\left({var1_name}^{{6 - 2}}\right) \times "
                        rf"\left({var2_name}^{{5 - 1}}\right)$"
                    ),
                    explanation_short=(
                        f"Divide the front numbers $(-18 \\div 3 = -6)$. Subtract the bottom exponent from the top exponent for ${var1_name}$ and ${var2_name}$ (remember ${var2_name} = {var2_name}^1$)."
                    ),
                ),
            ],
            faded_step_prompt_latex=rf"$-6{var1_name}^{{6 - 2}}{var2_name}^{{5 - 1}} = \square$",
            faded_step_canonical_answer=f"-6{var1_name}^4{var2_name}^4",
        )

        return GeneratedProblemBundle(
            node_id=node.id,
            cognitive_level=3,
            prompt_sa_latex=rf"Simplify: $\dfrac{{{num_tex}}}{{{den_tex}}}$",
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
                        rf"First divide the front numbers: what is ${c1} \div {c2_fmt}$?"
                    ),
                    expected_sub_answer_exprs=[
                        str(coeff_quot),
                        str(simplified_expr),
                    ],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        rf"Now subtract the exponents of ${var1_name}$ $({m1} - {m2} = {exp1_diff})$ and "
                        rf"${var2_name}$ $({n1} - {n2} = {exp2_diff})$ to write ${correct_latex}$."
                    ),
                    expected_sub_answer_exprs=[str(simplified_expr)],
                ),
            ],
        )

    def _generate_kp4_cancelling_variable_quotient(
        self,
        node: NodeRecord,
        rng: random.Random,
        seed: int | None,
    ) -> GeneratedProblemBundle:
        """KP 4: Multi-variable quotients where one variable cancels completely (y^k / y^k = 1)."""
        var1_name, var2_name = rng.choice([("x", "y"), ("a", "b"), ("p", "q")])
        # var1 survives, var2 cancels; randomise which letter is written first.
        canc_first = rng.choice([True, False])
        v1 = sympy.Symbol(var1_name)
        v2 = sympy.Symbol(var2_name)

        coeff_quot = rng.randint(3, 6)
        c2 = rng.randint(2, 5)
        c1 = coeff_quot * c2
        coeff_diff = c1 - c2

        m2 = rng.randint(2, 4)
        m1 = m2 + rng.randint(2, 4)
        k = rng.choice([e for e in range(2, 5) if e != m2])

        exp1_diff = m1 - m2
        simplified_expr = coeff_quot * (v1**exp1_diff)
        correct_latex = f"{coeff_quot}{var1_name}^{{{exp1_diff}}}"

        if canc_first:
            num_tex = f"{c1}{var2_name}^{{{k}}}{var1_name}^{{{m1}}}"
            den_tex = f"{c2}{var2_name}^{{{k}}}{var1_name}^{{{m2}}}"
        else:
            num_tex = f"{c1}{var1_name}^{{{m1}}}{var2_name}^{{{k}}}"
            den_tex = f"{c2}{var1_name}^{{{m2}}}{var2_name}^{{{k}}}"

        distractors_latex = [
            f"{coeff_quot}{var1_name}^{{{exp1_diff}}}{var2_name}",
            f"{coeff_quot}{var1_name}^{{{exp1_diff}}}{var2_name}^{{{2 * k}}}",
            f"{coeff_diff}{var1_name}^{{{exp1_diff}}}",
        ]
        mc_options, correct_option_id = _build_shuffled_mc_options(
            correct_latex=correct_latex,
            distractors_latex=distractors_latex,
            rng=rng,
        )

        misconceptions: dict[str, str] = {
            str(coeff_quot * (v1**exp1_diff) * v2): (
                f"The ${var2_name}^{{{k}}}$ on the top and the bottom are identical, "
                f"so the ${var2_name}$ factor cancels completely to $1$ rather than leaving ${var2_name}^1$."
            ),
            str(coeff_quot * (v1**exp1_diff) * (v2 ** (2 * k))): (
                f"You added the exponents of ${var2_name}^{{{k}}}$. When dividing identical powers "
                f"$\\dfrac{{{var2_name}^{{{k}}}}}{{{var2_name}^{{{k}}}}}$, they cancel completely to $1$."
            ),
            str(coeff_diff * (v1**exp1_diff)): (
                f"You subtracted the front numbers $({c1} - {c2} = {coeff_diff})$. "
                f"**Divide** the front numbers instead: ${c1} \\div {c2} = {coeff_quot}$."
            ),
        }

        if canc_first:
            ex_num_mid = f"{var2_name}^3{var1_name}^5"
            ex_den_mid = f"{var2_name}^3{var1_name}^2"
        else:
            ex_num_mid = f"{var1_name}^5{var2_name}^3"
            ex_den_mid = f"{var1_name}^2{var2_name}^3"

        worked_example = InteractiveWorkedExample(
            rule_summary_sa_latex=(
                r"**Cancelling Identical Powers:** When the exact same power is on the top and bottom of a fraction $\left(\dfrac{y^k}{y^k} = 1\right)$, they cancel out to $1$."
            ),
            example_prompt_sa_latex=(
                rf"Simplify: $\dfrac{{20{ex_num_mid}}}{{4{ex_den_mid}}}$"
            ),
            modelled_steps=[
                WorkedExampleStep(
                    step_latex=r"$\dfrac{20}{4} = 5$",
                    explanation_short="Divide the front numbers.",
                ),
                WorkedExampleStep(
                    step_latex=rf"$\dfrac{{{var1_name}^5}}{{{var1_name}^2}} = {var1_name}^{{5 - 2}}$",
                    explanation_short=f"Keep the base ${var1_name}$ and subtract the bottom exponent from the top exponent.",
                ),
                WorkedExampleStep(
                    step_latex=rf"$\dfrac{{{var2_name}^3}}{{{var2_name}^3}} = 1$",
                    explanation_short=f"The same power ${var2_name}^3$ is on the top and the bottom, so it cancels to $1$.",
                ),
            ],
            faded_step_prompt_latex=rf"$5{var1_name}^{{5 - 2}} \times 1 = \square$",
            faded_step_canonical_answer=f"5{var1_name}^3",
        )

        return GeneratedProblemBundle(
            node_id=node.id,
            cognitive_level=4,
            prompt_sa_latex=rf"Simplify: $\dfrac{{{num_tex}}}{{{den_tex}}}$",
            required_ast_form=RequiredASTForm.POSITIVE_EXPONENTS_ONLY,
            expected_arity=1,
            mc_options=mc_options,
            worked_example=worked_example,
            seed_parameters={
                "kp": 4,
                "vars": (var1_name, var2_name),
                "c1": c1,
                "c2": c2,
                "m1": m1,
                "m2": m2,
                "k": k,
                "seed": seed,
            },
            canonical_expr_strings=[str(simplified_expr)],
            misconception_diagnostics=misconceptions,
            correct_option_id=correct_option_id,
            socratic_steps=[
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=(
                        rf"First divide the front numbers: what is ${c1} \div {c2}$?"
                    ),
                    expected_sub_answer_exprs=[str(coeff_quot), str(simplified_expr)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        rf"Subtract the exponents of ${var1_name}$ $({m1} - {m2})$. The ${var2_name}$ powers are identical, "
                        rf"so they cancel to $1$. The final simplified term is ${correct_latex}$."
                    ),
                    expected_sub_answer_exprs=[str(simplified_expr)],
                ),
            ],
        )


# ===========================================================================
# NODE 2: gr8_nor_010 — Power of a Power & Power of a Product
# ===========================================================================


@register_node_generator("gr8_nor_010")
class Grade8ExponentsPowerOfPowerGenerator(QuestionGenerator):
    """4-KP Mastery Ladder and Faded Worked Example generator for gr8_nor_010."""

    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        rng = random.Random(seed)
        if cognitive_level <= 1:
            return self._generate_kp1_numerical_power_of_power(node=node, rng=rng, seed=seed)
        if cognitive_level == 2:
            return self._generate_kp2_symbolic_power_of_product(node=node, rng=rng, seed=seed)
        if cognitive_level == 3:
            return self._generate_kp3_signed_monomial_power(node=node, rng=rng, seed=seed)
        return self._generate_kp4_combined_power_and_product(node=node, rng=rng, seed=seed)

    def _generate_kp1_numerical_power_of_power(
        self,
        node: NodeRecord,
        rng: random.Random,
        seed: int | None,
    ) -> GeneratedProblemBundle:
        """KP 1: Numerical power of a power (b^m)^n = b^(mn)."""
        base = rng.choice([2, 3, 5, 7])
        m = rng.randint(2, 4)
        n = rng.choice([e for e in range(2, 5) if e != m])

        target_exp = m * n
        sum_exp = m + n
        pow_exp = m**n if (m**n <= 20 and m**n not in (target_exp, sum_exp)) else target_exp + 2

        base_sym = sympy.Integer(base)
        unevaluated_pow = sympy.Pow(base_sym, sympy.Integer(target_exp), evaluate=False)
        correct_latex = f"{base}^{{{target_exp}}}"

        distractors_latex = [
            f"{base}^{{{sum_exp}}}",
            f"{base}^{{{pow_exp}}}",
            f"{base * n}^{{{m}}}",
        ]
        mc_options, correct_option_id = _build_shuffled_mc_options(
            correct_latex=correct_latex,
            distractors_latex=distractors_latex,
            rng=rng,
        )

        misconceptions: dict[str, str] = {
            str(sympy.Pow(base_sym, sympy.Integer(sum_exp), evaluate=False)): (
                f"You added the exponents $({m} + {n} = {sum_exp})$. When a power is raised to another power, "
                f"**multiply** the exponents instead of adding them."
            ),
            str(sympy.Pow(base_sym, sympy.Integer(pow_exp), evaluate=False)): (
                f"You raised the inner exponent ${m}$ to the power of ${n}$. "
                f"Multiply the two exponents instead: ${m} \\times {n}$."
            ),
            str(int(base**target_exp)): (
                f"Your numerical value ${int(base**target_exp)}$ equals ${base}^{{{target_exp}}}$, "
                f"but the question asks for your answer in **exponential form**."
            ),
        }

        ex_base = rng.choice([b for b in (2, 3, 5, 7) if b != base])
        ex_m, ex_n = 3, 4
        if (ex_m, ex_n) == (m, n):
            ex_m, ex_n = 2, 5
        ex_prod = ex_m * ex_n

        worked_example = InteractiveWorkedExample(
            rule_summary_sa_latex=(
                r"**Power of a Power Rule:** When a power inside brackets is raised to an outside exponent, keep the base and **multiply the exponents** $\left((a^m)^n = a^{m \times n}\right)$."
            ),
            example_prompt_sa_latex=(
                rf"Simplify, leaving your answer in exponential form: $\left({ex_base}^{{{ex_m}}}\right)^{{{ex_n}}}$"
            ),
            modelled_steps=[
                WorkedExampleStep(
                    step_latex=rf"$\left({ex_base}^{{{ex_m}}}\right)^{{{ex_n}}} = {ex_base}^{{{ex_m} \times {ex_n}}}$",
                    explanation_short=f"Keep the base ${ex_base}$ and multiply the inner exponent ${ex_m}$ by the outer exponent ${ex_n}$.",
                ),
            ],
            faded_step_prompt_latex=rf"${ex_base}^{{{ex_m} \times {ex_n}}} = \square$",
            faded_step_canonical_answer=f"{ex_base}^{ex_prod}",
        )

        return GeneratedProblemBundle(
            node_id=node.id,
            cognitive_level=1,
            prompt_sa_latex=(
                rf"Simplify, leaving your answer in exponential form: $\left({base}^{{{m}}}\right)^{{{n}}}$"
            ),
            required_ast_form=RequiredASTForm.POSITIVE_EXPONENTS_ONLY,
            expected_arity=1,
            mc_options=mc_options,
            worked_example=worked_example,
            seed_parameters={"kp": 1, "base": base, "m": m, "n": n, "seed": seed},
            canonical_expr_strings=[str(unevaluated_pow)],
            misconception_diagnostics=misconceptions,
            correct_option_id=correct_option_id,
            socratic_steps=[
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=(
                        rf"Keep the base ${base}$ unchanged and multiply the exponents: what is ${m} \times {n}$?"
                    ),
                    expected_sub_answer_exprs=[str(target_exp), str(unevaluated_pow)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        rf"Since ${m} \times {n} = {target_exp}$, write the base ${base}$ with exponent ${target_exp}$: ${base}^{{{target_exp}}}$."
                    ),
                    expected_sub_answer_exprs=[str(unevaluated_pow)],
                ),
            ],
        )

    def _generate_kp2_symbolic_power_of_product(
        self,
        node: NodeRecord,
        rng: random.Random,
        seed: int | None,
    ) -> GeneratedProblemBundle:
        """KP 2: Symbolic power of a product (x^m y^k)^n = x^(mn) y^(kn)."""
        var1_name, var2_name = rng.choice([("x", "y"), ("a", "b"), ("p", "q")])
        v1 = sympy.Symbol(var1_name)
        v2 = sympy.Symbol(var2_name)

        m = rng.randint(2, 4)
        k = rng.choice([e for e in range(1, 5) if e != m])
        n = rng.randint(2, 4)

        exp1 = m * n
        exp2 = k * n
        sum1 = m + n
        sum2 = k + n

        simplified_expr = (v1**exp1) * (v2**exp2)
        correct_latex = f"{var1_name}^{{{exp1}}}{var2_name}^{{{exp2}}}"
        inner_tex = f"{_format_var_pow(var1_name, m)}{_format_var_pow(var2_name, k)}"

        distractors_latex = [
            f"{var1_name}^{{{sum1}}}{var2_name}^{{{sum2}}}",
            f"{var1_name}^{{{m}}}{var2_name}^{{{exp2}}}",
            f"{var1_name}^{{{exp1}}}{var2_name}^{{{k}}}",
        ]
        mc_options, correct_option_id = _build_shuffled_mc_options(
            correct_latex=correct_latex,
            distractors_latex=distractors_latex,
            rng=rng,
        )

        misconceptions: dict[str, str] = {
            str((v1**sum1) * (v2**sum2)): (
                f"You added the outer exponent ${n}$ to each inner exponent. "
                f"When raising a bracketed product to a power, **multiply** each inner exponent by ${n}$."
            ),
            str((v1**m) * (v2**exp2)): (
                f"You only applied the outer exponent ${n}$ to ${var2_name}$. "
                f"Every factor inside the brackets must have its exponent multiplied by ${n}$."
            ),
            str((v1**exp1) * (v2**k)): (
                f"You only applied the outer exponent ${n}$ to ${var1_name}$. "
                f"Remember to multiply the exponent of ${var2_name}$ by ${n}$ as well."
            ),
        }

        worked_example = InteractiveWorkedExample(
            rule_summary_sa_latex=(
                r"**Power of a Product Rule:** Multiply the exponent of **every part inside the brackets** by the outside exponent $\left((x^m y^k)^n = x^{mn} y^{kn}\right)$."
            ),
            example_prompt_sa_latex=rf"Simplify: $\left({var1_name}^3{var2_name}^2\right)^4$",
            modelled_steps=[
                WorkedExampleStep(
                    step_latex=rf"$\left({var1_name}^3\right)^4 \times \left({var2_name}^2\right)^4 = {var1_name}^{{3 \times 4}}{var2_name}^{{2 \times 4}}$",
                    explanation_short=f"Distribute the outer exponent $4$ to both ${var1_name}^3$ and ${var2_name}^2$, multiplying each exponent by $4$.",
                ),
            ],
            faded_step_prompt_latex=rf"${var1_name}^{{3 \times 4}}{var2_name}^{{2 \times 4}} = \square$",
            faded_step_canonical_answer=f"{var1_name}^12{var2_name}^8",
        )

        return GeneratedProblemBundle(
            node_id=node.id,
            cognitive_level=2,
            prompt_sa_latex=rf"Simplify: $\left({inner_tex}\right)^{{{n}}}$",
            required_ast_form=RequiredASTForm.POSITIVE_EXPONENTS_ONLY,
            expected_arity=1,
            mc_options=mc_options,
            worked_example=worked_example,
            seed_parameters={"kp": 2, "vars": (var1_name, var2_name), "m": m, "k": k, "n": n, "seed": seed},
            canonical_expr_strings=[str(simplified_expr)],
            misconception_diagnostics=misconceptions,
            correct_option_id=correct_option_id,
            socratic_steps=[
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=(
                        rf"Multiply the exponent of ${var1_name}$ by ${n}$: what is ${m} \times {n}$?"
                    ),
                    expected_sub_answer_exprs=[str(exp1), str(simplified_expr)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        rf"Now multiply the exponent of ${var2_name}$ by ${n}$ $({k} \times {n} = {exp2})$ "
                        rf"and combine both powers: ${correct_latex}$."
                    ),
                    expected_sub_answer_exprs=[str(simplified_expr)],
                ),
            ],
        )

    def _generate_kp3_signed_monomial_power(
        self,
        node: NodeRecord,
        rng: random.Random,
        seed: int | None,
    ) -> GeneratedProblemBundle:
        """KP 3: Monomial power with positive and negative front numbers (c x^m y^k)^n."""
        var1_name, var2_name = rng.choice([("x", "y"), ("a", "b"), ("p", "q")])
        v1 = sympy.Symbol(var1_name)
        v2 = sympy.Symbol(var2_name)

        n = rng.choice([2, 3])
        abs_c = rng.choice([3, 4, 5]) if n == 2 else rng.choice([2, 3, 4])
        c = -abs_c if rng.choice([True, False]) else abs_c

        m = rng.randint(2, 4)
        k = rng.choice([e for e in range(1, 4) if e != m])

        coeff_pow = c**n
        coeff_mult = c * n
        exp1 = m * n
        exp2 = k * n

        simplified_expr = coeff_pow * (v1**exp1) * (v2**exp2)
        correct_latex = f"{coeff_pow}{var1_name}^{{{exp1}}}{var2_name}^{{{exp2}}}"
        inner_tex = f"{c}{_format_var_pow(var1_name, m)}{_format_var_pow(var2_name, k)}"
        c_fmt = _fmt_signed_factor(c)

        distractors_latex = [
            f"{coeff_mult}{var1_name}^{{{exp1}}}{var2_name}^{{{exp2}}}",
            f"{-coeff_pow}{var1_name}^{{{exp1}}}{var2_name}^{{{exp2}}}",
            f"{c}{var1_name}^{{{exp1}}}{var2_name}^{{{exp2}}}",
        ]
        mc_options, correct_option_id = _build_shuffled_mc_options(
            correct_latex=correct_latex,
            distractors_latex=distractors_latex,
            rng=rng,
        )

        misconceptions: dict[str, str] = {
            str(coeff_mult * (v1**exp1) * (v2**exp2)): (
                f"You multiplied the front number ${c}$ by the exponent ${n}$ $({c} \\times {n} = {coeff_mult})$. "
                f"Raise the front number to the power of ${n}$ instead: ${c_fmt}^{{{n}}} = {coeff_pow}$."
            ),
            str(-coeff_pow * (v1**exp1) * (v2**exp2)): (
                f"Check the sign of ${c_fmt}^{{{n}}}$: a negative number raised to an "
                f"{'even' if n % 2 == 0 else 'odd'} exponent is {'positive' if coeff_pow > 0 else 'negative'} $({coeff_pow})$."
            ),
            str(c * (v1**exp1) * (v2**exp2)): (
                f"You multiplied the variable exponents by ${n}$, but forgot to raise the front number "
                f"${c}$ to the power of ${n}$ $({c_fmt}^{{{n}}} = {coeff_pow})$."
            ),
        }

        worked_example = InteractiveWorkedExample(
            rule_summary_sa_latex=(
                r"**Raising a Term with a Front Number to a Power:** First raise the front number to the outside exponent (remember $(-)^2 = +$ and $(-)^3 = -$), then **multiply** each letter's exponent by the outside exponent."
            ),
            example_prompt_sa_latex=rf"Simplify: $\left(-3{var1_name}^2{var2_name}^4\right)^2$",
            modelled_steps=[
                WorkedExampleStep(
                    step_latex=rf"$(-3)^2 \times \left({var1_name}^2\right)^2 \times \left({var2_name}^4\right)^2 = 9{var1_name}^{{2 \times 2}}{var2_name}^{{4 \times 2}}$",
                    explanation_short=f"Square the front number $((-3)^2 = 9)$ and multiply the exponents of ${var1_name}$ and ${var2_name}$ by $2$.",
                ),
            ],
            faded_step_prompt_latex=rf"$9{var1_name}^{{2 \times 2}}{var2_name}^{{4 \times 2}} = \square$",
            faded_step_canonical_answer=f"9{var1_name}^4{var2_name}^8",
        )

        return GeneratedProblemBundle(
            node_id=node.id,
            cognitive_level=3,
            prompt_sa_latex=rf"Simplify: $\left({inner_tex}\right)^{{{n}}}$",
            required_ast_form=RequiredASTForm.POSITIVE_EXPONENTS_ONLY,
            expected_arity=1,
            mc_options=mc_options,
            worked_example=worked_example,
            seed_parameters={"kp": 3, "vars": (var1_name, var2_name), "c": c, "m": m, "k": k, "n": n, "seed": seed},
            canonical_expr_strings=[str(simplified_expr)],
            misconception_diagnostics=misconceptions,
            correct_option_id=correct_option_id,
            socratic_steps=[
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=(
                        rf"First raise the front number to the power of ${n}$: what is ${c_fmt}^{{{n}}}$?"
                    ),
                    expected_sub_answer_exprs=[str(coeff_pow), str(simplified_expr)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        rf"Since ${c_fmt}^{{{n}}} = {coeff_pow}$, multiply the variable exponents by ${n}$ "
                        rf"to get ${correct_latex}$."
                    ),
                    expected_sub_answer_exprs=[str(simplified_expr)],
                ),
            ],
        )

    def _generate_kp4_combined_power_and_product(
        self,
        node: NodeRecord,
        rng: random.Random,
        seed: int | None,
    ) -> GeneratedProblemBundle:
        """KP 4: Combined power-of-a-product and product rule c1 (x^m1)^n1 * (c2 x^m2)^n2."""
        var_name = rng.choice(["x", "y", "a", "p"])
        v = sympy.Symbol(var_name)

        c1 = rng.randint(2, 4)
        c2 = rng.randint(2, 4)
        m1, m2 = rng.choice([(2, 3), (3, 2), (2, 4), (4, 2)])
        n1 = 2 if m1 == 4 else rng.randint(2, 3)
        n2 = 2

        coeff_final = c1 * (c2**n2)
        coeff_wrong_unraised = c1 * c2
        coeff_wrong_mult = c1 * (c2 * n2)
        if coeff_wrong_mult in (coeff_final, coeff_wrong_unraised):
            coeff_wrong_mult = coeff_final + c1

        exp1 = m1 * n1
        exp2 = m2 * n2
        exp_final = exp1 + exp2
        exp_wrong_add_inner = (m1 + n1) + (m2 + n2)
        if exp_wrong_add_inner == exp_final:
            exp_wrong_add_inner = exp_final + 2

        simplified_expr = coeff_final * (v**exp_final)
        correct_latex = f"{coeff_final}{var_name}^{{{exp_final}}}"

        distractors_latex = [
            f"{coeff_wrong_unraised}{var_name}^{{{exp_final}}}",
            f"{coeff_wrong_mult}{var_name}^{{{exp_final}}}",
            f"{coeff_final}{var_name}^{{{exp_wrong_add_inner}}}",
        ]
        mc_options, correct_option_id = _build_shuffled_mc_options(
            correct_latex=correct_latex,
            distractors_latex=distractors_latex,
            rng=rng,
        )

        misconceptions: dict[str, str] = {
            str(coeff_wrong_unraised * (v**exp_final)): (
                f"Remember to raise the front number ${c2}$ inside the second bracket to the power of ${n2}$ "
                f"$({c2}^{{{n2}}} = {c2**n2})$ before multiplying by ${c1}$."
            ),
            str(coeff_wrong_mult * (v**exp_final)): (
                f"In $\\left({c2}{var_name}^{{{m2}}}\\right)^{{{n2}}}$, raise ${c2}$ to the power of ${n2}$ "
                f"$({c2}^{{{n2}}} = {c2**n2})$ rather than multiplying ${c2} \\times {n2}$."
            ),
            str(coeff_final * (v**exp_wrong_add_inner)): (
                f"When removing brackets in $\\left({var_name}^{{{m1}}}\\right)^{{{n1}}}$ and "
                f"$\\left({c2}{var_name}^{{{m2}}}\\right)^{{{n2}}}$, **multiply** each inner exponent by the outer exponent before adding."
            ),
        }

        worked_example = InteractiveWorkedExample(
            rule_summary_sa_latex=(
                r"**Brackets First, Then Multiply:** Step 1: Remove the brackets using the power rule. Step 2: Multiply the front numbers and **add** the exponents of matching letters."
            ),
            example_prompt_sa_latex=(
                rf"Simplify: $2\left({var_name}^3\right)^2 \times \left(3{var_name}^2\right)^2$"
            ),
            modelled_steps=[
                WorkedExampleStep(
                    step_latex=rf"$2\left({var_name}^3\right)^2 = 2{var_name}^6$",
                    explanation_short=f"First bracket: the $2$ is outside the bracket, so it stays. Multiply the exponents of ${var_name}$ $(3 \\times 2 = 6)$.",
                ),
                WorkedExampleStep(
                    step_latex=rf"$\left(3{var_name}^2\right)^2 = 9{var_name}^4$",
                    explanation_short=f"Second bracket: the $3$ is inside the bracket, so square it $(3^2 = 9)$ and multiply the exponents of ${var_name}$ $(2 \\times 2 = 4)$.",
                ),
                WorkedExampleStep(
                    step_latex=rf"$2{var_name}^6 \times 9{var_name}^4 = 18{var_name}^{{6 + 4}}$",
                    explanation_short=f"Multiply the front numbers $(2 \\times 9 = 18)$ and add the exponents of ${var_name}$.",
                ),
            ],
            faded_step_prompt_latex=rf"$18{var_name}^{{6 + 4}} = \square$",
            faded_step_canonical_answer=f"18{var_name}^10",
        )

        return GeneratedProblemBundle(
            node_id=node.id,
            cognitive_level=4,
            prompt_sa_latex=(
                rf"Simplify: ${c1}\left({var_name}^{{{m1}}}\right)^{{{n1}}} \times \left({c2}{var_name}^{{{m2}}}\right)^{{{n2}}}$"
            ),
            required_ast_form=RequiredASTForm.POSITIVE_EXPONENTS_ONLY,
            expected_arity=1,
            mc_options=mc_options,
            worked_example=worked_example,
            seed_parameters={
                "kp": 4,
                "var": var_name,
                "c1": c1,
                "c2": c2,
                "m1": m1,
                "n1": n1,
                "m2": m2,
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
                        rf"Remove each bracket first: multiply the exponents of ${var_name}$, and square the front number inside the second bracket. "
                        rf"Then multiply the front numbers: what is ${c1} \times {c2}^{{{n2}}}$?"
                    ),
                    expected_sub_answer_exprs=[str(coeff_final), str(simplified_expr)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        rf"Now add the exponents of ${var_name}$ $({exp1} + {exp2} = {exp_final})$ "
                        rf"and write the complete answer: ${correct_latex}$."
                    ),
                    expected_sub_answer_exprs=[str(simplified_expr)],
                ),
            ],
        )


# ===========================================================================
# NODE 3: gr8_nor_011 — Zero-Exponent Rule (a^0 = 1, a != 0)
# ===========================================================================


@register_node_generator("gr8_nor_011")
class Grade8ExponentsZeroRuleGenerator(QuestionGenerator):
    """4-KP Mastery Ladder and Faded Worked Example generator for gr8_nor_011."""

    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        rng = random.Random(seed)
        if cognitive_level <= 1:
            return self._generate_kp1_direct_zero_power(node=node, rng=rng, seed=seed)
        if cognitive_level == 2:
            return self._generate_kp2_coefficient_scope(node=node, rng=rng, seed=seed)
        if cognitive_level == 3:
            return self._generate_kp3_monomial_product_with_zero_exp(node=node, rng=rng, seed=seed)
        return self._generate_kp4_multi_term_zero_exp_arithmetic(node=node, rng=rng, seed=seed)

    def _generate_kp1_direct_zero_power(
        self,
        node: NodeRecord,
        rng: random.Random,
        seed: int | None,
    ) -> GeneratedProblemBundle:
        """KP 1: Direct numerical or bracketed algebraic zero power: b^0 = 1 or (-c x^m)^0 = 1."""
        variant = rng.choice(["NUMERICAL", "BRACKETED_POS", "BRACKETED_NEG"])
        var_name = rng.choice(["x", "y", "a", "p"])
        v = sympy.Symbol(var_name)

        if variant == "NUMERICAL":
            b = rng.choice([3, 5, 7, 9, 12, 15])
            prompt_math = f"{b}^0"
            distractors_latex = ["0", str(b), "-1"]
            misconceptions = {
                "0": f"Any non-zero base raised to the power of $0$ equals $1$, not $0$ $({b}^0 = 1)$.",
                str(b): f"An exponent of $1$ gives ${b}^1 = {b}$, whereas an exponent of $0$ gives ${b}^0 = 1$.",
                "-1": f"Raising a positive number to the power of $0$ always gives $+1$.",
            }
        else:
            abs_c = rng.randint(2, 8)
            c = -abs_c if variant == "BRACKETED_NEG" else abs_c
            m = rng.randint(2, 5)
            prompt_math = rf"\left({c}{var_name}^{{{m}}}\right)^0"
            distractors_latex = ["0", "-1", f"{c}"] if c < 0 else ["0", f"{c}", "-1"]
            misconceptions = {
                "0": rf"Any non-zero expression raised to the power of $0$ equals $1$, not $0$.",
                "-1": (
                    rf"Because the negative sign is **inside** the brackets in $\left({c}{var_name}^{{{m}}}\right)^0$, "
                    rf"the entire bracketed base is raised to the power of $0$, which equals $+1$ (not $-1$)."
                ),
                str(c): (
                    rf"Because ${c}$ is **inside** the brackets in $\left({c}{var_name}^{{{m}}}\right)^0$, "
                    rf"the exponent $0$ applies to ${c}$ as well, making the entire expression equal to $1$."
                ),
                str(c * (v**m)): (
                    rf"An exponent of $0$ on the bracket turns the entire non-zero base into $1$."
                ),
            }

        mc_options, correct_option_id = _build_shuffled_mc_options(
            correct_latex="1",
            distractors_latex=distractors_latex,
            rng=rng,
        )

        worked_example = InteractiveWorkedExample(
            rule_summary_sa_latex=(
                r"**Zero-Exponent Rule:** Any number or bracket raised to the power of $0$ equals $1$ $\left(a^0 = 1\right)$."
            ),
            example_prompt_sa_latex=rf"Simplify: $\left(-5{var_name}^3\right)^0$",
            modelled_steps=[
                WorkedExampleStep(
                    step_latex=rf"$\left(-5{var_name}^3\right)^0$",
                    explanation_short=(
                        f"The negative sign and the front number are inside the brackets, so the whole bracket $-5{var_name}^3$ is raised to the exponent $0$. Anything (except $0$) raised to the exponent $0$ is $1$."
                    ),
                ),
            ],
            faded_step_prompt_latex=rf"$\left(-5{var_name}^3\right)^0 = \square$",
            faded_step_canonical_answer="1",
        )

        return GeneratedProblemBundle(
            node_id=node.id,
            cognitive_level=1,
            prompt_sa_latex=rf"Simplify: ${prompt_math}$",
            required_ast_form=RequiredASTForm.POSITIVE_EXPONENTS_ONLY,
            expected_arity=1,
            mc_options=mc_options,
            worked_example=worked_example,
            seed_parameters={"kp": 1, "variant": variant, "seed": seed},
            canonical_expr_strings=["1"],
            misconception_diagnostics=misconceptions,
            correct_option_id=correct_option_id,
            socratic_steps=[
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=(
                        rf"By the zero-exponent law $(a^0 = 1)$, what does the entire base in ${prompt_math}$ simplify to?"
                    ),
                    expected_sub_answer_exprs=["1"],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=rf"Write the simplified value of ${prompt_math}$, which is $1$.",
                    expected_sub_answer_exprs=["1"],
                ),
            ],
        )

    def _generate_kp2_coefficient_scope(
        self,
        node: NodeRecord,
        rng: random.Random,
        seed: int | None,
    ) -> GeneratedProblemBundle:
        """KP 2: Unbracketed coefficient scope: c x^0 = c and -c x^0 = -c."""
        var_name = rng.choice(["x", "y", "a", "p"])
        abs_c = rng.randint(2, 9)
        c = -abs_c if rng.choice([True, False]) else abs_c

        prompt_math = f"{c}{var_name}^0"
        correct_latex = str(c)

        distractors_latex = ["1", "-1" if c > 0 else str(abs_c), "0"]
        mc_options, correct_option_id = _build_shuffled_mc_options(
            correct_latex=correct_latex,
            distractors_latex=distractors_latex,
            rng=rng,
        )

        misconceptions: dict[str, str] = {
            "1": (
                f"There are no brackets around ${c}{var_name}$, so the exponent $0$ applies **only** to ${var_name}$ "
                f"$( {var_name}^0 = 1 )$. Multiply that $1$ by the front number ${c}$: ${c} \\times 1 = {c}$."
            ),
            "-1": (
                f"The exponent $0$ applies only to ${var_name}$ $( {var_name}^0 = 1 )$, leaving the front number ${c}$ unchanged: ${c} \\times 1 = {c}$."
            ),
            "0": (
                f"Remember that ${var_name}^0 = 1$, not $0$. So ${c}{var_name}^0$ becomes ${c} \\times 1$, which is ${c}$."
            ),
            str(-c): (
                f"Keep the sign of the front number ${c}$ unchanged: ${c} \\times 1 = {c}$."
            ),
        }

        ex_c = 7 if abs_c != 7 else 4
        worked_example = InteractiveWorkedExample(
            rule_summary_sa_latex=(
                r"**What the Zero Exponent Touches:** Without brackets, the exponent $0$ applies **only** to the letter right next to it, so $c x^0$ means $c \times 1$. With brackets, $(cx)^0 = 1$."
            ),
            example_prompt_sa_latex=rf"Simplify: ${ex_c}{var_name}^0$",
            modelled_steps=[
                WorkedExampleStep(
                    step_latex=rf"${ex_c}{var_name}^0 = {ex_c} \times 1$",
                    explanation_short=f"Replace ${var_name}^0$ with $1$ and keep the front number ${ex_c}$ the same.",
                ),
            ],
            faded_step_prompt_latex=rf"${ex_c} \times 1 = \square$",
            faded_step_canonical_answer=str(ex_c),
        )

        return GeneratedProblemBundle(
            node_id=node.id,
            cognitive_level=2,
            prompt_sa_latex=rf"Simplify: ${prompt_math}$",
            required_ast_form=RequiredASTForm.POSITIVE_EXPONENTS_ONLY,
            expected_arity=1,
            mc_options=mc_options,
            worked_example=worked_example,
            seed_parameters={"kp": 2, "var": var_name, "c": c, "seed": seed},
            canonical_expr_strings=[str(c)],
            misconception_diagnostics=misconceptions,
            correct_option_id=correct_option_id,
            socratic_steps=[
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=(
                        rf"Only ${var_name}$ is raised to the power of $0$, so ${var_name}^0 = 1$. "
                        rf"Now multiply the front number ${c}$ by $1$: what is ${c} \times 1$?"
                    ),
                    expected_sub_answer_exprs=[str(c)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=rf"Since ${c} \times 1 = {c}$, write the simplified answer ${c}$.",
                    expected_sub_answer_exprs=[str(c)],
                ),
            ],
        )

    def _generate_kp3_monomial_product_with_zero_exp(
        self,
        node: NodeRecord,
        rng: random.Random,
        seed: int | None,
    ) -> GeneratedProblemBundle:
        """KP 3: Monomial products containing a zero-exponent factor: (c1 x^m1 y^0)(c2 x^m2 y^n2)."""
        var1_name, var2_name = rng.choice([("x", "y"), ("a", "b"), ("p", "q")])
        v1 = sympy.Symbol(var1_name)
        v2 = sympy.Symbol(var2_name)

        c1 = rng.randint(2, 5)
        c2 = rng.choice([c for c in range(2, 6) if c != c1])
        m1 = rng.randint(2, 4)
        m2 = rng.choice([e for e in range(2, 5) if e != m1])
        n2 = rng.randint(2, 4)

        coeff_prod = c1 * c2
        coeff_sum = c1 + c2
        exp1_sum = m1 + m2

        simplified_expr = coeff_prod * (v1**exp1_sum) * (v2**n2)
        correct_latex = f"{coeff_prod}{var1_name}^{{{exp1_sum}}}{var2_name}^{{{n2}}}"

        distractors_latex = [
            f"{coeff_prod}{var1_name}^{{{exp1_sum}}}{var2_name}^{{{n2 + 1}}}",
            f"{coeff_sum}{var1_name}^{{{exp1_sum}}}{var2_name}^{{{n2}}}",
            f"{coeff_prod}{var1_name}^{{{exp1_sum}}}",
        ]
        mc_options, correct_option_id = _build_shuffled_mc_options(
            correct_latex=correct_latex,
            distractors_latex=distractors_latex,
            rng=rng,
        )

        misconceptions: dict[str, str] = {
            str(coeff_prod * (v1**exp1_sum) * (v2 ** (n2 + 1))): (
                f"You treated ${var2_name}^0$ as ${var2_name}^1$ and added $1$ to the exponent of ${var2_name}$. "
                f"Because ${var2_name}^0 = 1$, the exponent of ${var2_name}$ remains $0 + {n2} = {n2}$."
            ),
            str(coeff_sum * (v1**exp1_sum) * (v2**n2)): (
                f"You added the front numbers $({c1} + {c2} = {coeff_sum})$. "
                f"**Multiply** the front numbers instead: ${c1} \\times {c2} = {coeff_prod}$."
            ),
            str(coeff_prod * (v1**exp1_sum)): (
                f"While ${var2_name}^0 = 1$ in the first bracket, the second bracket still has ${var2_name}^{{{n2}}}$, "
                f"so $1 \\times {var2_name}^{{{n2}}} = {var2_name}^{{{n2}}}$ remains in the final product."
            ),
        }

        worked_example = InteractiveWorkedExample(
            rule_summary_sa_latex=(
                r"**Zero Exponents in Multiplication:** Any letter raised to the power of $0$ equals $1$ $(y^0 = 1)$, so you can replace $y^0$ with $1$ when multiplying terms."
            ),
            example_prompt_sa_latex=(
                rf"Simplify: $\left(3{var1_name}^2{var2_name}^0\right)\left(4{var1_name}^3{var2_name}^5\right)$"
            ),
            modelled_steps=[
                WorkedExampleStep(
                    step_latex=(
                        rf"$(3 \times 4) \times \left({var1_name}^{{2 + 3}}\right) \times \left(1 \times {var2_name}^5\right)$"
                    ),
                    explanation_short=f"Since ${var2_name}^0 = 1$, multiply the front numbers $(3 \\times 4 = 12)$, add the exponents of ${var1_name}$, and keep ${var2_name}^5$.",
                ),
            ],
            faded_step_prompt_latex=rf"$12{var1_name}^{{2 + 3}}{var2_name}^5 = \square$",
            faded_step_canonical_answer=f"12{var1_name}^5{var2_name}^5",
        )

        return GeneratedProblemBundle(
            node_id=node.id,
            cognitive_level=3,
            prompt_sa_latex=(
                rf"Simplify: $\left({c1}{var1_name}^{{{m1}}}{var2_name}^0\right)\left({c2}{var1_name}^{{{m2}}}{var2_name}^{{{n2}}}\right)$"
            ),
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
                        rf"First multiply the front numbers: what is ${c1} \times {c2}$?"
                    ),
                    expected_sub_answer_exprs=[
                        str(coeff_prod),
                        str(simplified_expr),
                    ],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        rf"Now combine the ${var1_name}$ powers $({var1_name}^{{{m1} + {m2}}} = {var1_name}^{{{exp1_sum}}})$ "
                        rf"and include $1 \times {var2_name}^{{{n2}}} = {var2_name}^{{{n2}}}$ to get ${correct_latex}$."
                    ),
                    expected_sub_answer_exprs=[str(simplified_expr)],
                ),
            ],
        )

    def _generate_kp4_multi_term_zero_exp_arithmetic(
        self,
        node: NodeRecord,
        rng: random.Random,
        seed: int | None,
    ) -> GeneratedProblemBundle:
        """KP 4: Multi-term arithmetic expressions with bracketed and unbracketed zero powers."""
        var_name = rng.choice(["x", "y", "a", "p"])
        c1 = rng.randint(3, 8)
        c2 = rng.choice([c for c in range(2, 7) if c != c1])
        c3 = rng.randint(1, c1 - 1)
        b = rng.choice([2, 3, 5, 7])
        m = rng.randint(2, 4)

        target_val = c1 + 1 - c3
        wrong_all_one = 1 + 1 - 1
        wrong_c2_kept = c1 + c2 - c3
        wrong_all_zero = 0

        if wrong_all_one == target_val:
            c1 += 1
            target_val = c1 + 1 - c3
        if wrong_c2_kept == target_val:
            c2 += 1
            wrong_c2_kept = c1 + c2 - c3

        first_two_sum = c1 + 1
        if first_two_sum in (target_val, wrong_all_one, wrong_c2_kept, wrong_all_zero):
            c2 += 1
            wrong_c2_kept = c1 + c2 - c3

        correct_latex = str(target_val)
        distractors_latex = [
            str(wrong_c2_kept),
            str(wrong_all_one),
            str(wrong_all_zero),
        ]
        mc_options, correct_option_id = _build_shuffled_mc_options(
            correct_latex=correct_latex,
            distractors_latex=distractors_latex,
            rng=rng,
        )

        misconceptions: dict[str, str] = {
            str(wrong_c2_kept): (
                f"In the middle term $\\left({c2}{var_name}^{{{m}}}\\right)^0$, the front number ${c2}$ is **inside** the brackets, "
                f"so the entire middle term equals $1$ (not ${c2}$): ${c1} + 1 - {c3} = {target_val}$."
            ),
            str(wrong_all_one): (
                f"In ${c1}{var_name}^0$, only ${var_name}$ has the exponent $0$, so this term is ${c1} \\times 1$, which is ${c1}$ (not $1$). "
                f"Evaluate each term carefully: ${c1} + 1 - {c3} = {target_val}$."
            ),
            "0": (
                f"Remember that non-zero bases raised to the power of $0$ equal $1$, not $0$. "
                f"The terms simplify to ${c1} + 1 - {c3} = {target_val}$."
            ),
        }

        worked_example = InteractiveWorkedExample(
            rule_summary_sa_latex=(
                r"**Adding and Subtracting with Zero Exponents:** Work out each zero-exponent part first ($x^0 = 1$ and $(cx)^0 = 1$), then add or subtract the numbers."
            ),
            example_prompt_sa_latex=(
                rf"Simplify: $5{var_name}^0 + \left(4{var_name}^2\right)^0 - 2 \times 3^0$"
            ),
            modelled_steps=[
                WorkedExampleStep(
                    step_latex=r"$5(1) + 1 - 2(1) = 5 + 1 - 2$",
                    explanation_short=(
                        f"Replace ${var_name}^0$ with $1$, $\\left(4{var_name}^2\\right)^0$ with $1$, and $3^0$ with $1$."
                    ),
                ),
            ],
            faded_step_prompt_latex=r"$5 + 1 - 2 = \square$",
            faded_step_canonical_answer="4",
        )

        return GeneratedProblemBundle(
            node_id=node.id,
            cognitive_level=4,
            prompt_sa_latex=(
                rf"Simplify: ${c1}{var_name}^0 + \left({c2}{var_name}^{{{m}}}\right)^0 - {c3} \times {b}^0$"
            ),
            required_ast_form=RequiredASTForm.POSITIVE_EXPONENTS_ONLY,
            expected_arity=1,
            mc_options=mc_options,
            worked_example=worked_example,
            seed_parameters={
                "kp": 4,
                "var": var_name,
                "c1": c1,
                "c2": c2,
                "c3": c3,
                "b": b,
                "m": m,
                "seed": seed,
            },
            canonical_expr_strings=[str(target_val)],
            misconception_diagnostics=misconceptions,
            correct_option_id=correct_option_id,
            socratic_steps=[
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=(
                        rf"Evaluate the first two terms: ${c1}{var_name}^0 = {c1}$ and $\left({c2}{var_name}^{{{m}}}\right)^0 = 1$. "
                        rf"What is ${c1} + 1$?"
                    ),
                    expected_sub_answer_exprs=[str(first_two_sum), str(target_val)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        rf"Since ${c1} + 1 = {first_two_sum}$ and ${c3} \times {b}^0$ is ${c3} \times 1$, "
                        rf"calculate ${first_two_sum} - {c3} = {target_val}$."
                    ),
                    expected_sub_answer_exprs=[str(target_val)],
                ),
            ],
        )