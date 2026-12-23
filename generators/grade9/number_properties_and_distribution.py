"""Standalone micro-generator for gr9_num_003: Number Properties and Distributive Bracket Traps."""

from __future__ import annotations

import random
from typing import Any

from app.curriculum.loader import NodeRecord
from app.generators.base import (
    GeneratedProblemBundle,
    QuestionGenerator,
    SocraticStepServerOnly,
)
from app.generators.registry import register_node_generator
from app.generators.spec_engine import interpolate_template, load_node_spec
from app.notation.ast_forms import RequiredASTForm

from generators.grade9._common import (
    build_mc_options,
    build_spec_bundle,
    build_worked_example_from_steps,
    make_rng,
    render_spec_templates,
    select_tier_and_task,
)

NODE_ID = "gr9_num_003"

_RULE_SUMMARY = (
    "**Number Properties & Distribution:**\n"
    "Commutative changes order ($a + b = b + a$); Associative regroups brackets ($(a+b)+c = a+(b+c)$).\n"
    "Distributive multiplies every term inside the bracket: $a(x + b) = ax + ab$ and $(x + b)a = ax + ab$.\n"
    "Watch out: $a + (x + b)$ has a $+$ before the bracket (add, do not multiply), and $\\dfrac{a}{0}$ is Undefined while $\\dfrac{0}{a} = 0$."
)


_PROPERTY_CHOICES = [
    "Commutative Property",
    "Associative Property",
    "Distributive Property",
    "Identity Element for Addition",
]


def _sample_task_params(
    task_id: str,
    rng: random.Random,
    *,
    cognitive_level: int | None = None,
    seed: int | None = None,
) -> dict[str, Any]:
    if task_id == "evaluate_identity_or_zero_rule":
        rule_types = ["plus_zero", "times_one", "times_zero"]
        if seed is not None:
            rule_type = rule_types[(seed - 1) % len(rule_types)]
            a_pool = [
                x
                for x in range(2, 96)
                if not (
                    (rule_type == "plus_zero" and x == 17)
                    or (rule_type == "times_one" and x == 25)
                )
            ]
            shuffled = list(a_pool)
            random.Random(f"{NODE_ID}:kp{cognitive_level}:eval_id:{rule_type}").shuffle(shuffled)
            a = shuffled[(seed - 1) % len(shuffled)]
        else:
            rule_type = rng.choice(rule_types)
            a = rng.randint(2, 95)
            while (rule_type == "plus_zero" and a == 17) or (rule_type == "times_one" and a == 25):
                a = rng.randint(2, 95)
        expr_latex = (
            f"{a} + 0"
            if rule_type == "plus_zero"
            else (rf"{a} \times 1" if rule_type == "times_one" else rf"{a} \times 0")
        )
        expected = a if rule_type in ("plus_zero", "times_one") else 0
        return {"a": a, "rule_type": rule_type, "expr_latex": expr_latex, "expected": expected}

    if task_id == "identify_number_property":
        if seed is not None:
            target_property = _PROPERTY_CHOICES[(seed - 1) % len(_PROPERTY_CHOICES)]
            a_pool = [x for x in range(2, 26) if x != 17]
            shuffled_a = list(a_pool)
            random.Random(f"{NODE_ID}:kp{cognitive_level}:id_prop:{target_property}").shuffle(shuffled_a)
            a = shuffled_a[(seed - 1) % len(shuffled_a)]
            other = [x for x in range(2, 26) if x != a]
            b, c = rng.sample(other, 2)
            while (target_property == "Associative Property" and (a, b, c) == (3, 7, 5)) or (
                target_property == "Commutative Property" and (a, b) == (4, 9)
            ):
                b, c = rng.sample(other, 2)
        else:
            target_property = rng.choice(_PROPERTY_CHOICES)
            a, b, c = rng.sample(range(2, 26), 3)
            while (
                (target_property == "Identity Element for Addition" and a == 17)
                or (target_property == "Associative Property" and (a, b, c) == (3, 7, 5))
                or (target_property == "Commutative Property" and (a, b) == (4, 9))
            ):
                a, b, c = rng.sample(range(2, 26), 3)
        if target_property == "Commutative Property":
            stmt = f"{a} + {b} = {b} + {a}"
        elif target_property == "Associative Property":
            stmt = f"({a} + {b}) + {c} = {a} + ({b} + {c})"
        elif target_property == "Distributive Property":
            stmt = f"{a}({b} + {c}) = {a}({b}) + {a}({c})"
        else:
            stmt = f"{a} + 0 = {a}"
        return {
            "a": a,
            "b": b,
            "c": c,
            "target_property": target_property,
            "statement_latex": stmt,
        }

    if task_id == "expand_left_distribution":
        a = rng.randint(2, 9)
        b = rng.randint(1, 12)
        var = rng.choice(["x", "y", "m", "p"])
        while (a, var, b) in {(4, "x", 5), (5, "x", 2)}:
            b = rng.randint(1, 12)
        return {"a": a, "b": b, "var": var, "prod": a * b}

    if task_id == "expand_right_distribution":
        a = rng.randint(2, 9)
        b = rng.randint(1, 12)
        var = rng.choice(["x", "y", "a", "k"])
        while (a, var, b) == (6, "y", 3):
            b = rng.randint(1, 12)
        return {"a": a, "b": b, "var": var, "prod": a * b}

    if task_id == "expand_and_collect_like_terms":
        a = rng.randint(2, 7)
        b = rng.randint(1, 9)
        c = rng.randint(1, 15)
        var = rng.choice(["x", "y", "n"])
        return {"a": a, "b": b, "c": c, "var": var, "ab": a * b, "const_sum": a * b + c}

    if task_id == "simplify_addition_outside_bracket":
        a = rng.randint(2, 12)
        b = rng.randint(1, 12)
        var = rng.choice(["x", "y", "m"])
        while (a, var, b) == (5, "x", 2):
            b = rng.randint(1, 12)
        return {"a": a, "b": b, "var": var, "const_sum": a + b}

    if task_id == "evaluate_zero_division_contrast":
        a = rng.randint(2, 25)
        form = rng.choice(["zero_over_a", "a_over_zero"])
        expr_latex = rf"\dfrac{{0}}{{{a}}}" if form == "zero_over_a" else rf"\dfrac{{{a}}}{{0}}"
        expected_choice = "$0$" if form == "zero_over_a" else "Undefined"
        return {"a": a, "form": form, "expr_latex": expr_latex, "expected_choice": expected_choice}

    if task_id == "expand_coefficient_inside_bracket":
        a = rng.randint(2, 8)
        coeff = rng.randint(2, 5)
        b = rng.randint(1, 9)
        var = rng.choice(["x", "y"])
        return {
            "a": a,
            "coeff": coeff,
            "b": b,
            "var": var,
            "first_coeff": a * coeff,
            "second_const": a * b,
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


@register_node_generator(NODE_ID)
class NumberPropertiesAndDistributionGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_num_003 matching blueprints/gr9_num_003/spec.json."""

    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        spec = load_node_spec(NODE_ID)
        rng = make_rng(NODE_ID, cognitive_level, seed)
        _, task = select_tier_and_task(spec, cognitive_level, rng)
        task_id = task["task_id"]

        params = _sample_task_params(task_id, rng, cognitive_level=cognitive_level, seed=seed)
        prompt_sa, target_list, steps_sa, ledger = render_spec_templates(task, params)

        twin_params = _sample_task_params(task_id, make_rng(NODE_ID, cognitive_level, seed, salt=521))
        twin_prompt, twin_target, twin_steps, _ = render_spec_templates(task, twin_params)
        for retry in range(1, 40):
            if twin_prompt != prompt_sa and twin_target != target_list:
                break
            twin_params = _sample_task_params(task_id, make_rng(NODE_ID, cognitive_level, seed, salt=521 + retry))
            twin_prompt, twin_target, twin_steps, _ = render_spec_templates(task, twin_params)
        twin_we_steps = twin_steps
        twin_step_labels: list[str] | None = None
        twin_faded_choices: list[str] | None = None

        required_form = RequiredASTForm.ANY_EQUIVALENT
        expect_integer = False
        misconceptions: dict[str, str] = {}

        if task_id == "evaluate_identity_or_zero_rule":
            required_form = RequiredASTForm.STANDARD_DECIMAL_OR_INT
            expect_integer = True
            a = params["a"]
            rt = params["rule_type"]
            exp = params["expected"]
            mc_options, correct_opt = build_mc_options(
                str(exp), [str(0 if exp == a else a), str(a + 1), str(1)], rng, wrap_math=True
            )
            if rt == "plus_zero":
                misconceptions["0"] = (
                    "Check the operation sign! Adding $0$ keeps a number the same ($a + 0 = a$), "
                    "while multiplying by $0$ gives $0$."
                )
                misconceptions[str(a + 1)] = "Adding $0$ does not increase the number by $1$."
            elif rt == "times_zero":
                misconceptions[str(a)] = (
                    "Check the operation sign! Multiplying any number by $0$ always gives $0$ ($a \\times 0 = 0$)."
                )
                misconceptions["1"] = "Multiplying by $0$ gives $0$, not $1$."
            else:
                misconceptions[str(a + 1)] = (
                    "Multiplying by $1$ leaves the number unchanged ($a \\times 1 = a$); do not add $1$."
                )
                misconceptions["1"] = "Multiplying $a$ by $1$ equals $a$, not $1$."
            twin_faded = f"${twin_params['expr_latex']} = \\square$"
            twin_ans = twin_target[0]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex="Identify whether the operation is $+ 0$, $\\times 1$, or $\\times 0$.",
                    expected_sub_answer_exprs=[str(exp)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Write the final simplified whole number.",
                    expected_sub_answer_exprs=[str(exp)],
                ),
            ]
        elif task_id == "identify_number_property":
            choices = list(task["parameters"]["choices"])
            correct_label = target_list[0]
            distractors = [c for c in choices if c != correct_label]
            mc_options, correct_opt = build_mc_options(correct_label, distractors, rng, wrap_math=False)
            for d in distractors:
                misconceptions[d] = (
                    f"Look closely at what changed from left to right: {d} does not match this transformation."
                )
            twin_faded = r"$\text{Number property}:\ \square$"
            twin_ans = twin_target[0]
            twin_faded_choices = list(choices)
            if twin_ans not in twin_faded_choices:
                twin_faded_choices.append(twin_ans)
            twin_step_labels = ["Compare both sides of the equation"]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=(
                        "Compare both sides: did the order swap, did the grouping brackets shift, "
                        "was a factor multiplied into a bracket, or was $0$ added?"
                    ),
                    expected_sub_answer_exprs=[correct_label],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Select the matching property name.",
                    expected_sub_answer_exprs=[correct_label],
                ),
            ]
        elif task_id in ("expand_left_distribution", "expand_right_distribution"):
            required_form = RequiredASTForm.EXPANDED_POLYNOMIAL
            a, b, var, prod = params["a"], params["b"], params["var"], params["prod"]
            canonical_str = f"{a}*{var} + {prod}"
            target_list = [canonical_str]
            mc_options, correct_opt = build_mc_options(
                f"{a}{var} + {prod}",
                [f"{a}{var} + {b}", f"{var} + {a + b}", f"{a + b}{var}"],
                rng,
                wrap_math=True,
            )
            misconceptions[f"{a}*{var} + {b}"] = (
                "You multiplied the first term inside the bracket, but forgot to multiply the second term! "
                "Multiply every term inside the bracket by the number outside."
            )
            misconceptions[f"{a + b}*{var}"] = (
                f"Do not combine ${a}{var}$ and ${prod}$ — a variable term and a constant are unlike terms."
            )
            twin_lhs = (
                f"{twin_params['a']}({twin_params['var']} + {twin_params['b']})"
                if task_id == "expand_left_distribution"
                else f"({twin_params['var']} + {twin_params['b']}){twin_params['a']}"
            )
            twin_faded = f"${twin_lhs} = \\square$"
            twin_ans = f"{twin_params['a']}{twin_params['var']} + {twin_params['prod']}"
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"First multiply ${a}$ by ${b}$ to find the constant term.",
                    expected_sub_answer_exprs=[str(prod)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Now combine ${a}{var}$ with $+ {prod}$ to write the expanded expression.",
                    expected_sub_answer_exprs=[canonical_str],
                ),
            ]
        elif task_id == "expand_and_collect_like_terms":
            required_form = RequiredASTForm.EXPANDED_POLYNOMIAL
            a, b, c, var, ab, const_sum = (
                params["a"],
                params["b"],
                params["c"],
                params["var"],
                params["ab"],
                params["const_sum"],
            )
            canonical_str = f"{a}*{var} + {const_sum}"
            target_list = [canonical_str]
            mc_options, correct_opt = build_mc_options(
                f"{a}{var} + {const_sum}",
                [f"{a}{var} + {b + c}", f"{a}{var} + {a * (b + c)}", f"{a + const_sum}{var}"],
                rng,
                wrap_math=True,
            )
            misconceptions[f"{a}*{var} + {a * (b + c)}"] = (
                f"Only multiply terms inside the bracket by ${a}$; the $+ {c}$ sits outside the bracket."
            )
            if b + c != ab:
                misconceptions[f"{a}*{var} + {b + c}"] = (
                    f"You forgot to multiply ${b}$ by ${a}$ inside the bracket before adding ${c}$."
                )
            else:
                misconceptions[f"{a + const_sum}*{var}"] = (
                    f"Do not combine ${a}{var}$ and ${const_sum}$ — a variable term and a constant are unlike terms."
                )
            twin_faded = (
                f"${twin_params['a']}({twin_params['var']} + {twin_params['b']}) + {twin_params['c']} = \\square$"
            )
            twin_ans = f"{twin_params['a']}{twin_params['var']} + {twin_params['const_sum']}"
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"First expand ${a}({var} + {b})$ before adding ${c}$.",
                    expected_sub_answer_exprs=[f"{a}*{var} + {ab}"],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Now add the constant terms ${ab} + {c}$ to finish simplifying.",
                    expected_sub_answer_exprs=[canonical_str],
                ),
            ]
        elif task_id == "simplify_addition_outside_bracket":
            required_form = RequiredASTForm.EXPANDED_POLYNOMIAL
            a, b, var, const_sum = params["a"], params["b"], params["var"], params["const_sum"]
            canonical_str = f"{var} + {const_sum}"
            target_list = [canonical_str]
            mc_options, correct_opt = build_mc_options(
                f"{var} + {const_sum}",
                [f"{a}{var} + {a * b}", f"{a}{var} + {b}", f"{const_sum}{var}"],
                rng,
                wrap_math=True,
            )
            misconceptions[f"{a}*{var} + {a * b}"] = (
                f"Check the sign in front of the bracket! In ${a} + ({var} + {b})$, there is a $+$ sign "
                f"between ${a}$ and the bracket, so you are adding, not multiplying by ${a}$."
            )
            misconceptions[f"{const_sum}*{var}"] = (
                f"Do not multiply ${const_sum}$ by ${var}$ — the variable term is $+ {var}$ and the constant is $+ {const_sum}$."
            )
            twin_faded = f"${twin_params['a']} + ({twin_params['var']} + {twin_params['b']}) = \\square$"
            twin_ans = f"{twin_params['var']} + {twin_params['const_sum']}"
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Remove the bracket and add the two constant numbers ${a} + {b}$.",
                    expected_sub_answer_exprs=[str(const_sum)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Write the simplified sum of ${var}$ and ${const_sum}$.",
                    expected_sub_answer_exprs=[canonical_str],
                ),
            ]
        elif task_id == "evaluate_zero_division_contrast":
            rendered_choices = [interpolate_template(c, params) for c in task["parameters"]["choices"]]
            correct_label = target_list[0]
            distractors = [c for c in rendered_choices if c != correct_label]
            mc_options, correct_opt = build_mc_options(correct_label, distractors, rng, wrap_math=False)
            if params["form"] == "zero_over_a":
                misconceptions["Undefined"] = (
                    "Zero is in the numerator, not the denominator! Zero divided by a non-zero number equals $0$."
                )
                misconceptions[f"${params['a']}$"] = (
                    f"Dividing $0$ into ${params['a']}$ equal shares gives $0$, not ${params['a']}$."
                )
            else:
                misconceptions["$0$"] = (
                    "Zero is in the denominator! Any non-zero number divided by $0$ is Undefined, not $0$."
                )
                misconceptions[f"${params['a']}$"] = (
                    "You cannot divide by zero — placing $0$ in the denominator makes the expression Undefined."
                )
            if twin_params["form"] == "zero_over_a":
                twin_we_steps = [
                    rf"Inspect $\dfrac{{0}}{{{twin_params['a']}}}$: zero sits in the numerator while the denominator is non-zero.",
                    rf"$\dfrac{{0}}{{{twin_params['a']}}} = 0 \div {twin_params['a']}$",
                    rf"$\dfrac{{0}}{{{twin_params['a']}}} = 0$",
                ]
                twin_step_labels = ["Locate zero in the fraction", "Rewrite fraction as division"]
                twin_faded = rf"$\dfrac{{0}}{{{twin_params['a']}}} = \square$"
                twin_ans = "0"
            else:
                twin_we_steps = [
                    rf"Inspect $\dfrac{{{twin_params['a']}}}{{0}}$ to locate the zero.",
                    "Zero is in the denominator (bottom of the fraction), and division by zero is not permitted.",
                ]
                twin_step_labels = ["Locate zero in the fraction", "Apply division-by-zero rule"]
                twin_faded = rf"$\text{{Result for }} \dfrac{{{twin_params['a']}}}{{0}}:\ \square$"
                twin_ans = "Undefined"
                twin_faded_choices = ["0", "Undefined", "1", "Non-Real"]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex="Check whether $0$ is in the top (numerator) or bottom (denominator) of the fraction.",
                    expected_sub_answer_exprs=[correct_label],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="State whether the value is $0$ or Undefined.",
                    expected_sub_answer_exprs=[correct_label],
                ),
            ]
        elif task_id == "expand_coefficient_inside_bracket":
            required_form = RequiredASTForm.EXPANDED_POLYNOMIAL
            a, coeff, b, var = params["a"], params["coeff"], params["b"], params["var"]
            fc, sc = params["first_coeff"], params["second_const"]
            canonical_str = f"{fc}*{var} + {sc}"
            target_list = [canonical_str]
            mc_options, correct_opt = build_mc_options(
                f"{fc}{var} + {sc}",
                [
                    f"{fc}{var} + {b}",
                    f"{a + coeff}{var} + {sc}",
                    f"{fc + sc}{var}",
                    f"{coeff}{var} + {sc}",
                    f"{fc}{var} + {a + b}",
                ],
                rng,
                wrap_math=True,
            )
            misconceptions[f"{fc}*{var} + {b}"] = (
                "You multiplied the first term inside the bracket, but forgot to multiply the second term! "
                "Multiply every term inside the bracket by the number outside."
            )
            if a + coeff != fc:
                misconceptions[f"{a + coeff}*{var} + {sc}"] = (
                    f"Multiply the coefficients (${a} \\times {coeff} = {fc}$); do not add them."
                )
            else:
                misconceptions[f"{fc + sc}*{var}"] = (
                    f"Do not combine ${fc}{var}$ and ${sc}$ — a variable term and a constant are unlike terms."
                )
            twin_faded = (
                f"${twin_params['a']}({twin_params['coeff']}{twin_params['var']} + {twin_params['b']}) = \\square$"
            )
            twin_ans = f"{twin_params['first_coeff']}{twin_params['var']} + {twin_params['second_const']}"
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Multiply ${a}$ by ${coeff}{var}$ to find the first expanded term.",
                    expected_sub_answer_exprs=[f"{fc}*{var}"],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Now also multiply ${a} \\times {b}$ and write the complete expanded expression.",
                    expected_sub_answer_exprs=[canonical_str],
                ),
            ]
        else:
            raise ValueError(f"Unhandled task_id '{task_id}'")

        worked_example = build_worked_example_from_steps(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=twin_prompt,
            solution_steps=twin_we_steps,
            faded_step_prompt_latex=twin_faded,
            faded_step_canonical_answer=twin_ans,
            faded_step_choices=twin_faded_choices,
            notebook_title=spec["title"],
            step_labels=twin_step_labels,
        )

        return build_spec_bundle(
            node_id=NODE_ID,
            cognitive_level=cognitive_level,
            seed=seed,
            task=task,
            params=params,
            prompt_sa_latex=prompt_sa,
            canonical_expr_strings=target_list,
            solution_steps_sa_latex=steps_sa,
            variable_ledger=ledger,
            mc_options=mc_options,
            correct_option_id=correct_opt,
            worked_example=worked_example,
            misconception_diagnostics=misconceptions,
            socratic_steps=socratic_steps,
            required_ast_form=required_form,
            expect_integer=expect_integer,
        )
