"""Math Academy Gold-Standard Generators for Grade 8-9 Exponents, Batch 2.

- gr9_nor_007: Negative Exponent Law
- gr9_nor_008: Calculations Using General Exponential Laws
- gr8_pfa_009: Grade 8 Exponential Equations (equating bases)
- gr9_pfa_014: Grade 9 Exponential Equations (negative / zero exponents, composite bases)

Every node mirrors the 4-KP architecture of ``exponents_prototype.py`` and passes the 9 gates of
``verify_node.py``. All fractions use display-style ``\\dfrac`` and prompts contain no workaround phrases.
"""

import random

import sympy

from app.generators.algebraic.exponents_prototype import _build_shuffled_mc_options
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
from app.notation.sa_lexer import parse_sa_input

_VAR_PAIRS: list[tuple[str, str]] = [("x", "y"), ("a", "b"), ("p", "q"), ("m", "n")]
_SINGLE_VARS: list[str] = ["x", "y", "a", "p", "m"]

# (latex shown in the option, string a student would type, diagnostic message)
_Distractor = tuple[str, str, str]


def _vp(var: str, exp: int) -> str:
    """LaTeX for a variable power: exponent 0 vanishes, exponent 1 is omitted."""
    if exp == 0:
        return ""
    if exp == 1:
        return var
    return f"{var}^{{{exp}}}"


def _mono_latex(coeff: int, factors: list[tuple[str, int]]) -> str:
    """LaTeX for a monomial such as -12x^{6}y^{5}."""
    body = "".join(_vp(v, e) for v, e in factors)
    if not body:
        return str(coeff)
    if coeff == 1:
        return body
    if coeff == -1:
        return f"-{body}"
    return f"{coeff}{body}"


def _mono_student(coeff: int, factors: list[tuple[str, int]]) -> str:
    """Text a learner would type for a monomial, e.g. -12*x^6*y^5."""
    parts: list[str] = []
    for v, e in factors:
        if e == 0:
            continue
        if e == 1:
            parts.append(v)
        elif e < 0:
            parts.append(f"{v}^({e})")
        else:
            parts.append(f"{v}^{e}")
    if not parts:
        return str(coeff)
    body = "*".join(parts)
    if coeff == 1:
        return body
    if coeff == -1:
        return f"-{body}"
    return f"{coeff}*{body}"


def _pick_other(rng: random.Random, pool: list, avoid):
    return rng.choice([c for c in pool if c != avoid])


def _keys(student_input: str) -> set[str]:
    """Raw unevaluated SymPy string and simplified string for a typed answer."""
    try:
        parsed = parse_sa_input(student_input).parsed_items
        if not parsed:
            return set()
        raw = parsed[0]
        return {str(raw), str(sympy.simplify(raw))}
    except (ValueError, SyntaxError, RecursionError):
        return set()


def _finalize(
    correct_latex: str,
    correct_student: str,
    distractors: list[_Distractor],
    rng: random.Random,
) -> tuple[list[MultipleChoiceOption], str, dict[str, str]]:
    """Build 4 MC options plus diagnostics keyed by raw and simplified SymPy strings."""
    options, correct_id = _build_shuffled_mc_options(
        correct_latex=correct_latex,
        distractors_latex=[d[0] for d in distractors],
        rng=rng,
    )
    protected = _keys(correct_student)
    diagnostics: dict[str, str] = {}
    for _, student, message in distractors:
        for key in _keys(student):
            if key not in protected:
                diagnostics.setdefault(key, message)
    return options, correct_id, diagnostics


def _two_steps(
    hint0: str, sub0: list[str], hint1: str, final: list[str]
) -> list[SocraticStepServerOnly]:
    return [
        SocraticStepServerOnly(step_index=0, hint_sa_latex=hint0, expected_sub_answer_exprs=sub0),
        SocraticStepServerOnly(step_index=1, hint_sa_latex=hint1, expected_sub_answer_exprs=final),
    ]


class _RetryingGenerator(QuestionGenerator):
    """Base class: resamples parameters whenever MC options or Socratic keys would collide."""

    def _builders(self):
        raise NotImplementedError

    def generate(
        self,
        node,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        rng = random.Random(seed)
        builder = self._builders()[min(max(cognitive_level, 1), 4) - 1]
        last_error: ValueError | None = None
        for _ in range(500):
            try:
                return builder(node, rng, seed)
            except ValueError as exc:
                last_error = exc
        raise ValueError(
            f"[{node.id} KP={cognitive_level} seed={seed}] no collision-free problem: {last_error}"
        )


def _dfrac(num: str, den: str) -> str:
    return rf"\dfrac{{{num}}}{{{den}}}"


def _readable(canonical: str) -> str:
    """Mirror how verify_node.py (Gate 4) turns a canonical string into learner input."""
    return canonical.replace("**", "^").replace("*", "")


def _bundle(
    node,
    kp: int,
    prompt: str,
    canonical: str,
    form: RequiredASTForm,
    expect_integer: bool,
    options: list[MultipleChoiceOption],
    correct_id: str,
    worked_example: InteractiveWorkedExample,
    params: dict,
    diagnostics: dict[str, str],
    steps: list[SocraticStepServerOnly],
) -> GeneratedProblemBundle:
    """Assemble a bundle, rejecting parameter draws that would break Gates 6 and 8."""
    for step in steps:
        for sub in step.expected_sub_answer_exprs:
            if sub == canonical:
                continue
            if _keys(sub) & set(diagnostics):
                raise ValueError(f"Socratic sub-answer {sub!r} collides with a misconception key")
    if len(diagnostics) < 2:
        raise ValueError("fewer than 2 misconception diagnostics")
    return GeneratedProblemBundle(
        node_id=node.id,
        cognitive_level=kp,
        prompt_sa_latex=prompt,
        required_ast_form=form,
        expected_arity=1,
        expect_integer=expect_integer,
        mc_options=options,
        worked_example=worked_example,
        seed_parameters=params,
        canonical_expr_strings=[canonical],
        misconception_diagnostics=diagnostics,
        correct_option_id=correct_id,
        socratic_steps=steps,
    )


def _expr_bundle(node, kp, prompt, canonical, correct_latex, distractors, rng, we, params, hints):
    """Bundle for simplification nodes (positive-exponent final form)."""
    options, cid, diag = _finalize(correct_latex, _readable(canonical), distractors, rng)
    sub0, hint0, hint1 = hints
    steps = _two_steps(hint0, sub0, hint1, [canonical])
    return _bundle(
        node, kp, prompt, canonical, RequiredASTForm.POSITIVE_EXPONENTS_ONLY, False,
        options, cid, we, params, diag, steps,
    )


def _solve_bundle(node, kp, prompt, sol, wrongs, rng, we, params, hint0, sub0, hint1):
    """Bundle for equation-solving nodes with integer answers."""
    distractors: list[_Distractor] = [(f"x = {v}", str(v), msg) for v, msg in wrongs]
    options, cid, diag = _finalize(f"x = {sol}", str(sol), distractors, rng)
    steps = _two_steps(hint0, sub0, hint1, [str(sol)])
    return _bundle(
        node, kp, prompt, str(sol), RequiredASTForm.ANY_EQUIVALENT, True,
        options, cid, we, params, diag, steps,
    )


def _we(rule: str, prompt: str, steps: list[tuple[str, str]], faded: str, answer: str):
    return InteractiveWorkedExample(
        rule_summary_sa_latex=rule,
        example_prompt_sa_latex=prompt,
        modelled_steps=[WorkedExampleStep(step_latex=s, explanation_short=e) for s, e in steps],
        faded_step_prompt_latex=faded,
        faded_step_canonical_answer=answer,
    )


# ===========================================================================
# gr9_nor_007 — Negative Exponent Law
# ===========================================================================


@register_node_generator("gr9_nor_007")
class Grade9NegativeExponentGenerator(_RetryingGenerator):
    """a^(-m) = 1 / a^m with numerical, symbolic, coefficient-scope and reciprocal cases."""

    RULE = (
        r"Negative Exponent Law: A negative exponent means take the reciprocal of the power "
        r"$(a^{-m} = \dfrac{1}{a^m}, a \neq 0)$. The exponent only applies to the factor directly before it."
    )

    def _builders(self):
        return [self._kp1, self._kp2, self._kp3, self._kp4]

    def _kp1(self, node, rng: random.Random, seed):
        b, m = rng.choice([(b, m) for b in (2, 3, 4, 5, 10) for m in (2, 3, 4, 5) if b**m <= 125])
        v = b**m
        distractors: list[_Distractor] = [
            (f"-{v}", f"-{v}", "You made the answer negative. A negative exponent gives a reciprocal, not a negative number."),
            (f"-{b * m}", f"-{b * m}", f"You multiplied the base by the exponent (${b} \\times {m}$). The exponent tells you how many times ${b}$ is a factor."),
            (f"{v}", f"{v}", f"You evaluated ${b}^{{{m}}}$ and ignored the negative sign. The reciprocal of that value is needed."),
        ]
        eb, em = _pick_other(rng, [(2, 2), (3, 2), (2, 4), (5, 2), (10, 2), (4, 2)], (b, m))
        we = _we(
            r"**Negative Exponent Rule:** To change a negative exponent into a positive exponent, move the power to the **bottom of a fraction** $\left(a^{-m} = \dfrac{1}{a^m}\right)$.",
            rf"Evaluate, leaving your answer as a simplified fraction: ${eb}^{{-{em}}}$",
            [(rf"${eb}^{{-{em}}} = {_dfrac('1', f'{eb}^{{{em}}}')}$",
              f"Write ${eb}^{{-{em}}}$ as $\\dfrac{{1}}{{{eb}^{{{em}}}}}$, then work out ${eb}^{{{em}}} = {eb**em}$.")],
            rf"${_dfrac('1', f'{eb}^{{{em}}}')} = \square$",
            f"1/{eb**em}",
        )
        return _expr_bundle(
            node, 1, rf"Evaluate, leaving your answer as a simplified fraction: ${b}^{{-{m}}}$",
            f"1/{v}", _dfrac("1", str(v)), distractors, rng, we,
            {"kp": 1, "b": b, "m": m, "seed": seed},
            ([f"1/{v}"],
             rf"Rewrite ${b}^{{-{m}}}$ as one over the positive power ${b}^{{{m}}}$, and use ${b}^{{{m}}} = {v}$.",
             rf"Write the reciprocal as a fraction: ${_dfrac('1', str(v))}$."),
        )

    def _kp2(self, node, rng, seed):
        var = rng.choice(_SINGLE_VARS)
        m = rng.randint(2, 6)
        distractors: list[_Distractor] = [
            (f"-{var}^{{{m}}}", f"-{var}**{m}", "You made the power negative. A negative exponent gives a reciprocal."),
            (f"-{m}{var}", f"-{m}*{var}", f"You multiplied the base by the exponent. ${var}^{{-{m}}}$ is not ${-m}{var}$."),
            (f"{var}^{{{m}}}", f"{var}**{m}", "You ignored the negative sign of the exponent. The reciprocal is needed."),
        ]
        ev = _pick_other(rng, _SINGLE_VARS, var)
        em = _pick_other(rng, [2, 3, 4, 5], m)
        we = _we(
            r"**Negative Exponents on Letters:** Move the base with the negative exponent to the **bottom of a fraction** so the exponent becomes positive $\left(x^{-m} = \dfrac{1}{x^m}\right)$.",
            rf"Simplify, writing your answer with a positive exponent: ${ev}^{{-{em}}}$",
            [(rf"$\text{{Base}} = {ev}, \quad \text{{Exponent}} = -{em} \Rightarrow \text{{Reciprocal power}} = {ev}^{{{em}}}$",
              f"Move ${ev}^{{-{em}}}$ to the bottom of the fraction so the exponent becomes positive $+{em}$.")],
            rf"${ev}^{{-{em}}} = \square$",
            f"1/{ev}^{em}",
        )
        return _expr_bundle(
            node, 2, rf"Simplify, writing your answer with a positive exponent: ${var}^{{-{m}}}$",
            f"1/({var}**{m})", _dfrac("1", f"{var}^{{{m}}}"), distractors, rng, we,
            {"kp": 2, "var": var, "m": m, "seed": seed},
            ([f"1/({var}**{m})"],
             rf"Apply the negative exponent law to ${var}^{{-{m}}}$: put the power in the denominator.",
             rf"Check that the exponent in the denominator is positive: ${_dfrac('1', f'{var}^{{{m}}}')}$."),
        )

    def _kp3(self, node, rng, seed):
        var = rng.choice(_SINGLE_VARS)
        if rng.choice([True, False]):
            c, m = rng.randint(2, 7), rng.randint(2, 5)
            canonical = f"{c}/({var}**{m})"
            correct_latex = _dfrac(str(c), f"{var}^{{{m}}}")
            prompt = rf"Simplify, writing your answer with a positive exponent: ${c}{var}^{{-{m}}}$"
            distractors = [
                (_dfrac("1", f"{c}{var}^{{{m}}}"), f"1/({c}*{var}**{m})",
                 f"You moved the coefficient ${c}$ into the denominator. The exponent only applies to ${var}$."),
                (f"-{c}{var}^{{{m}}}", f"-{c}*{var}**{m}", "You made the term negative. A negative exponent gives a reciprocal."),
                (f"{c}{var}^{{{m}}}", f"{c}*{var}**{m}", "You ignored the negative sign of the exponent."),
            ]
            ec, em = _pick_other(rng, [(3, 2), (5, 3), (4, 2), (7, 4), (6, 2)], (c, m))
            we = _we(
                r"**What the Negative Exponent Touches:** Without brackets, $c x^{-m}$ means the negative exponent belongs **only to $x$**. Keep $c$ on top and move $x^m$ to the bottom: $c x^{-m} = \dfrac{c}{x^m}$.",
                rf"Simplify: ${ec}{var}^{{-{em}}}$",
                [(rf"${ec}{var}^{{-{em}}} = {ec} \cdot {_dfrac('1', f'{var}^{{{em}}}')}$",
                  f"Only ${var}$ has the negative exponent, so ${ec}$ stays in the numerator.")],
                rf"${ec} \cdot {_dfrac('1', f'{var}^{{{em}}}')} = \square$",
                f"{ec}/{var}^{em}",
            )
            params = {"kp": 3, "variant": "UNBRACKETED", "var": var, "c": c, "m": m, "seed": seed}
            hints = ([canonical],
                     rf"Only ${var}$ has the negative exponent. Move ${var}^{{{m}}}$ to the denominator and leave ${c}$ where it is.",
                     rf"Write the final fraction: ${correct_latex}$.")
        else:
            c, m = rng.randint(2, 4), rng.randint(2, 3)
            canonical = f"1/({c**m}*{var}**{m})"
            correct_latex = _dfrac("1", f"{c**m}{var}^{{{m}}}")
            prompt = rf"Simplify, writing your answer with a positive exponent: $({c}{var})^{{-{m}}}$"
            distractors = [
                (_dfrac(str(c), f"{var}^{{{m}}}"), f"{c}/({var}**{m})",
                 f"You applied the exponent only to ${var}$. The bracket applies it to ${c}$ as well."),
                (_dfrac("1", f"{c}{var}^{{{m}}}"), f"1/({c}*{var}**{m})",
                 f"You forgot to raise ${c}$ to the power ${m}$ in the denominator: ${c}^{{{m}}} = {c**m}$."),
                (f"{c**m}{var}^{{{m}}}", f"{c**m}*{var}**{m}", "You raised the factors correctly but ignored the negative sign of the exponent."),
            ]
            ec, em = _pick_other(rng, [(3, 2), (2, 3), (4, 2), (2, 2)], (c, m))
            we = _we(
                r"**What the Negative Exponent Touches (Brackets):** With brackets, $(cx)^{-m}$ means the negative exponent belongs to **everything inside the brackets**: $(cx)^{-m} = \dfrac{1}{c^m x^m}$. Move the whole power to the **bottom of the fraction**.",
                rf"Simplify: $({ec}{var})^{{-{em}}}$",
                [(rf"$({ec}{var})^{{-{em}}} = {_dfrac('1', f'({ec}{var})^{{{em}}}')}$",
                  f"Move the bracket to the bottom of the fraction. The next step raises both ${ec}$ and ${var}$ to the power ${em}$.")],
                rf"${_dfrac('1', f'({ec}{var})^{{{em}}}')} = \square$",
                f"1/({ec**em}{var}^{em})",
            )
            params = {"kp": 3, "variant": "BRACKETED", "var": var, "c": c, "m": m, "seed": seed}
            hints = ([canonical],
                     rf"The exponent applies to the whole bracket. Take the reciprocal and raise both ${c}$ and ${var}$ to the power ${m}$.",
                     rf"Evaluate ${c}^{{{m}}} = {c**m}$ and write ${correct_latex}$.")
        return _expr_bundle(node, 3, prompt, canonical, correct_latex, distractors, rng, we, params, hints)

    def _kp4(self, node, rng, seed):
        var = rng.choice(_SINGLE_VARS)
        c, m = rng.randint(2, 8), rng.randint(2, 6)
        distractors: list[_Distractor] = [
            (_dfrac(str(c), f"{var}^{{{m}}}"), f"{c}/({var}**{m})",
             f"You left ${var}^{{{m}}}$ in the denominator. A negative exponent in the denominator moves the power to the numerator."),
            (f"-{c}{var}^{{{m}}}", f"-{c}*{var}**{m}", "You made the answer negative. The negative exponent only moves the power."),
            (_dfrac("1", f"{c}{var}^{{{m}}}"), f"1/({c}*{var}**{m})",
             "You took the reciprocal of the whole fraction. Only the power with the negative exponent moves."),
        ]
        ec, em = _pick_other(rng, [(3, 2), (5, 3), (4, 4), (7, 2), (6, 5)], (c, m))
        ev = _pick_other(rng, _SINGLE_VARS, var)
        we = _we(
            r"**Negative Exponent on the Bottom:** When a negative exponent is at the **bottom** of a fraction, move it to the **top** to make the exponent positive $\left(\dfrac{1}{a^{-m}} = a^m\right)$.",
            rf"Simplify: ${_dfrac(str(ec), f'{ev}^{{-{em}}}')}$",
            [(rf"${_dfrac(str(ec), f'{ev}^{{-{em}}}')} = {ec} \div {ev}^{{-{em}}}$",
              f"Rewrite the fraction bar as division; dividing by ${ev}^{{-{em}}}$ is the same as multiplying by ${ev}^{{{em}}}$.")],
            rf"${ec} \div {ev}^{{-{em}}} = \square$",
            f"{ec}{ev}^{em}",
        )
        return _expr_bundle(
            node, 4,
            rf"Simplify, writing your answer with a positive exponent: ${_dfrac(str(c), f'{var}^{{-{m}}}')}$",
            f"{c}*{var}**{m}", f"{c}{var}^{{{m}}}", distractors, rng, we,
            {"kp": 4, "var": var, "c": c, "m": m, "seed": seed},
            ([f"{c}*{var}**{m}"],
             rf"Dividing by ${var}^{{-{m}}}$ is the same as multiplying by ${var}^{{{m}}}$.",
             rf"Keep the coefficient ${c}$ and write ${c}{var}^{{{m}}}$."),
        )


# ===========================================================================
# gr9_nor_008 — General Exponential Laws
# ===========================================================================


@register_node_generator("gr9_nor_008")
class Grade9GeneralExponentLawsGenerator(_RetryingGenerator):
    """Quotient, product and power laws with positive and negative exponents."""

    RULE = (
        r"General Exponent Laws: $a^m \cdot a^n = a^{m+n}$, $\dfrac{a^m}{a^n} = a^{m-n}$ and "
        r"$(a^m)^n = a^{mn}$. A negative exponent means a reciprocal $(a^{-m} = \dfrac{1}{a^m})$."
    )

    def _builders(self):
        return [self._kp1, self._kp2, self._kp3, self._kp4]

    def _kp1(self, node, rng, seed):
        var = rng.choice(_SINGLE_VARS)
        m = rng.randint(2, 4)
        n = m + rng.randint(2, 5)
        d = n - m
        distractors: list[_Distractor] = [
            (f"{var}^{{{d}}}", f"{var}**{d}", "You subtracted in the wrong order. The larger exponent is in the denominator, so the power stays in the denominator."),
            (f"{var}^{{{m + n}}}", f"{var}**{m + n}", "You added the exponents. When dividing powers with the same base, subtract them."),
            (_dfrac("1", f"{var}^{{{m + n}}}"), f"1/({var}**{m + n})", "You added the exponents and moved the power to the denominator. Subtract the exponents instead."),
        ]
        ev = _pick_other(rng, _SINGLE_VARS, var)
        em, en = _pick_other(rng, [(2, 5), (3, 6), (2, 7), (4, 6)], (m, n))
        we = _we(
            r"**Dividing Powers with Negative Answers:** Subtract the bottom exponent from the top exponent $\left(\dfrac{x^m}{x^n} = x^{m-n}\right)$. If the new exponent is negative, move the power to the **bottom of a fraction** $\left(x^{-k} = \dfrac{1}{x^k}\right)$.",
            rf"Simplify: ${_dfrac(f'{ev}^{{{em}}}', f'{ev}^{{{en}}}')}$",
            [(rf"${_dfrac(f'{ev}^{{{em}}}', f'{ev}^{{{en}}}')} = {ev}^{{{em} - {en}}} = {ev}^{{{em - en}}}$",
              "Subtract the bottom exponent from the top exponent. The next step writes the answer as a fraction with a positive exponent.")],
            rf"${ev}^{{{em - en}}} = \square$",
            f"1/{ev}^{en - em}",
        )
        return _expr_bundle(
            node, 1,
            rf"Simplify, writing your answer with positive exponents: ${_dfrac(f'{var}^{{{m}}}', f'{var}^{{{n}}}')}$",
            f"1/({var}**{d})", _dfrac("1", f"{var}^{{{d}}}"), distractors, rng, we,
            {"kp": 1, "var": var, "m": m, "n": n, "seed": seed},
            ([f"{var}**({m - n})"],
             rf"Subtract the exponents: ${m} - {n}$. What power of ${var}$ do you get?",
             rf"Write ${var}^{{{m - n}}}$ with a positive exponent: ${_dfrac('1', f'{var}^{{{d}}}')}$."),
        )

    def _kp2(self, node, rng, seed):
        v1, v2 = rng.choice(_VAR_PAIRS)
        c1 = rng.choice([1, -1]) * rng.randint(2, 4)
        c2 = rng.choice([1, -1]) * rng.randint(2, 4)
        m1 = rng.randint(2, 3)
        m2 = m1 + rng.randint(2, 4)
        n2 = rng.randint(2, 3)
        n1 = n2 + rng.randint(2, 4)
        a, b = m2 - m1, n1 - n2
        prod, total = c1 * c2, c1 + c2
        if total == 0:
            raise ValueError("zero coefficient sum")
        f = lambda co, e1, e2: [(v1, e1), (v2, e2)]  # noqa: E731
        distractors: list[_Distractor] = [
            (_mono_latex(prod, f(prod, m1 + m2, n1 + n2)), _mono_student(prod, f(prod, m1 + m2, n1 + n2)),
             "You added the magnitudes of the exponents. Add the signed exponents: a negative exponent reduces the total."),
            (_mono_latex(total, f(total, a, b)), _mono_student(total, f(total, a, b)),
             "You added the coefficients. When multiplying monomials, multiply the coefficients."),
            (_mono_latex(prod, f(prod, -a, -b)), _mono_student(prod, f(prod, -a, -b)),
             "Check the order of subtraction: add the signed exponents of each variable."),
        ]
        canonical = f"{prod}*{v1}**{a}*{v2}**{b}"
        ev1, ev2 = _pick_other(rng, _VAR_PAIRS, (v1, v2))
        ec1, ec2 = rng.choice([2, 3]), rng.choice([-2, 4])
        first = f"{ec1}{ev1}^{{-2}}{ev2}^{{3}}"
        second = f"{_mono_latex(ec2, [])}{ev1}^{{5}}{ev2}^{{-1}}"
        we = _we(
            r"**Multiplying with Negative Exponents:** Multiply the front numbers first, then **add the exponents** of matching letters. Move any letter that ends up with a negative exponent to the **bottom of the fraction**.",
            rf"Simplify: $({first})({second})$",
            [(rf"$({ec1} \times {ec2 if ec2 > 0 else f'({ec2})'}) \cdot {ev1}^{{-2 + 5}} \cdot {ev2}^{{3 + (-1)}}$",
              "Multiply the front numbers and add the exponents of each letter (watch the signs).")],
            rf"${ec1 * ec2}{ev1}^{{-2 + 5}}{ev2}^{{3 + (-1)}} = \square$",
            f"{ec1 * ec2}{ev1}^3{ev2}^2",
        )
        prompt_first = f"{_mono_latex(c1, [(v1, -m1), (v2, n1)])}"
        prompt_second = f"{_mono_latex(c2, [(v1, m2), (v2, -n2)])}"
        return _expr_bundle(
            node, 2,
            rf"Simplify, writing your answer with positive exponents: $({prompt_first})({prompt_second})$",
            canonical, _mono_latex(prod, f(prod, a, b)), distractors, rng, we,
            {"kp": 2, "vars": (v1, v2), "c1": c1, "c2": c2, "m1": m1, "m2": m2, "n1": n1, "n2": n2, "seed": seed},
            ([f"{prod}*{v1}**{a}", canonical],
             rf"Multiply the coefficients (${c1} \times {c2 if c2 > 0 else f'({c2})'} = {prod}$) and add the exponents of ${v1}$: $-{m1} + {m2}$.",
             rf"Now add the exponents of ${v2}$: ${n1} + (-{n2}) = {b}$, and combine: ${_mono_latex(prod, f(prod, a, b))}$."),
        )

    def _kp3(self, node, rng, seed):
        v1, v2 = rng.choice(_VAR_PAIRS)
        c, n, m, k = rng.randint(2, 4), rng.randint(2, 3), rng.randint(2, 3), rng.randint(2, 3)
        cn, mn, kn = c**n, m * n, k * n
        canonical = f"({cn}*{v2}**{kn})/({v1}**{mn})"
        correct_latex = _dfrac(f"{cn}{v2}^{{{kn}}}", f"{v1}^{{{mn}}}")
        distractors: list[_Distractor] = [
            (f"{cn}{v1}^{{{mn}}}{v2}^{{{kn}}}", f"{cn}*{v1}**{mn}*{v2}**{kn}",
             f"You ignored the negative sign: ${v1}^{{-{m}}}$ raised to the power ${n}$ belongs in the denominator."),
            (_dfrac(f"{c * n}{v2}^{{{kn}}}", f"{v1}^{{{mn}}}"), f"({c * n}*{v2}**{kn})/({v1}**{mn})",
             f"You multiplied the coefficient by the power (${c} \\times {n}$). Raise it instead: ${c}^{{{n}}} = {cn}$."),
            (_dfrac(f"{cn}{v2}^{{{kn}}}", f"{v1}^{{{m + n}}}"), f"({cn}*{v2}**{kn})/({v1}**{m + n})",
             f"You added ${m}$ and ${n}$. For a power of a power, multiply the exponents."),
        ]
        ev1, ev2 = _pick_other(rng, _VAR_PAIRS, (v1, v2))
        ec = _pick_other(rng, [2, 3, 4], c)
        we = _we(
            r"**Power of a Bracket with Negative Exponents:** Multiply every exponent inside the brackets by the outside exponent. Then move any base with a negative exponent to the **bottom of the fraction**.",
            rf"Simplify: $({ec}{ev1}^{{-2}}{ev2}^{{3}})^{{2}}$",
            [(rf"$({ec}{ev1}^{{-2}}{ev2}^{{3}})^{{2}} = {ec**2}{ev1}^{{-4}}{ev2}^{{6}}$",
              "Raise every part inside the brackets to the power 2. The next step writes the answer as a fraction with a positive exponent.")],
            rf"${ec**2}{ev1}^{{-4}}{ev2}^{{6}} = \square$",
            f"{ec**2}{ev2}^6/{ev1}^4",
        )
        return _expr_bundle(
            node, 3,
            rf"Simplify, writing your answer with positive exponents: $({c}{v1}^{{-{m}}}{v2}^{{{k}}})^{{{n}}}$",
            canonical, correct_latex, distractors, rng, we,
            {"kp": 3, "vars": (v1, v2), "c": c, "n": n, "m": m, "k": k, "seed": seed},
            ([f"{cn}*{v1}**(-{mn})*{v2}**{kn}", canonical],
             rf"Raise every factor to the power ${n}$: ${c}^{{{n}}} = {cn}$, ${v1}^{{-{m} \times {n}}}$ and ${v2}^{{{k} \times {n}}}$.",
             rf"Write ${v1}^{{-{mn}}}$ in the denominator: ${correct_latex}$."),
        )

    def _kp4(self, node, rng, seed):
        v1, v2 = rng.choice(_VAR_PAIRS)
        c = rng.randint(2, 4)
        m1 = rng.randint(2, 4)
        m2 = rng.randint(1, min(4, 2 * m1 - 2))
        k1, k2 = rng.randint(2, 3), rng.randint(2, 3)
        a, b = 2 * m1 - m2, 2 * k1 + k2
        canonical = f"({c}*{v1}**{a})/({v2}**{b})"
        correct_latex = _dfrac(f"{c}{v1}^{{{a}}}", f"{v2}^{{{b}}}")
        distractors: list[_Distractor] = [
            (f"{c}{v1}^{{{a}}}{v2}^{{{b}}}", f"{c}*{v1}**{a}*{v2}**{b}",
             f"You left ${v2}$ in the numerator. The negative exponent on ${v2}$ moves it to the denominator."),
            (_dfrac(f"{c**2}{v1}^{{{a}}}", f"{v2}^{{{b}}}"), f"({c**2}*{v1}**{a})/({v2}**{b})",
             f"You squared the coefficient but did not divide by ${c}$: ${c**2} \\div {c} = {c}$."),
            (_dfrac(f"{c}{v1}^{{{2 * m1 + m2}}}", f"{v2}^{{{b}}}"), f"({c}*{v1}**{2 * m1 + m2})/({v2}**{b})",
             f"You added the exponents of ${v1}$ in the quotient. Subtract them: ${2 * m1} - {m2}$."),
        ]
        ev1, ev2 = _pick_other(rng, _VAR_PAIRS, (v1, v2))
        ec = _pick_other(rng, [2, 3, 4], c)
        num = f"({ec}{ev1}^{{3}}{ev2}^{{-2}})^{{2}}"
        den = f"{ec}{ev1}^{{2}}{ev2}^{{2}}"
        we = _we(
            r"**Multi-Step Exponent Fractions:** Step 1: Remove brackets on top using the power rule. Step 2: Divide the front numbers and subtract the exponents of matching letters. Step 3: Write the answer with positive exponents only.",
            rf"Simplify: ${_dfrac(num, den)}$",
            [(rf"${_dfrac(num, den)} = {_dfrac(f'{ec**2}{ev1}^{{6}}{ev2}^{{-4}}', den)} = {ec}{ev1}^{{4}}{ev2}^{{-6}}$",
              f"Remove the brackets on top with the power rule, then divide the front numbers (${ec**2} \\div {ec} = {ec}$) and subtract the exponents of each letter.")],
            rf"${ec}{ev1}^{{4}}{ev2}^{{-6}} = \square$",
            f"{ec}{ev1}^4/{ev2}^6",
        )
        return _expr_bundle(
            node, 4,
            rf"Simplify, writing your answer with positive exponents: ${_dfrac(f'({c}{v1}^{{{m1}}}{v2}^{{-{k1}}})^{{2}}', f'{c}{v1}^{{{m2}}}{v2}^{{{k2}}}')}$",
            canonical, correct_latex, distractors, rng, we,
            {"kp": 4, "vars": (v1, v2), "c": c, "m1": m1, "m2": m2, "k1": k1, "k2": k2, "seed": seed},
            ([f"{c}*{v1}**{a}*{v2}**(-{b})", canonical],
             rf"Square the numerator first: ${c}^2 = {c**2}$, ${v1}^{{{2 * m1}}}$ and ${v2}^{{-{2 * k1}}}$. Then divide by the denominator.",
             rf"Subtract the exponents of ${v1}$ (${2 * m1} - {m2} = {a}$), combine those of ${v2}$ and write ${correct_latex}$."),
        )


# ===========================================================================
# gr8_pfa_009 — Grade 8 exponential equations (equating bases)
# ===========================================================================

_EQ_RULE_8 = (
    r"Equating Bases: If $b^x = b^k$ with the same base, then the exponents are equal, so $x = k$. "
    r"First write both sides as powers of the same base."
)


@register_node_generator("gr8_pfa_009")
class Grade8ExponentialEquationsGenerator(_RetryingGenerator):
    """b^x = b^k style equations with positive integer solutions."""

    def _builders(self):
        return [self._kp1, self._kp2, self._kp3, self._kp4]

    def _kp1(self, node, rng, seed):
        b, k = rng.choice([(b, k) for b in (2, 3, 5) for k in (2, 3, 4, 5) if b**k <= 243])
        eb = _pick_other(rng, [2, 3, 5], b)
        ek = rng.choice([kk for kk in (2, 3, 4) if eb**kk <= 243 and kk != k] or [2])
        we = _we(
            r"**Solving Exponential Equations:** Rewrite the number on the right so **both sides have the exact same base**. Once the bases match $(b^x = b^k)$, the exponents are equal $(x = k)$.",
            rf"Solve for $x$: ${eb}^x = {eb**ek}$",
            [(rf"${eb}^x = {eb**ek} \Rightarrow {eb}^x = {eb}^{{{ek}}}$", f"Write ${eb**ek}$ as a power of ${eb}$.")],
            rf"${eb}^x = {eb}^{{{ek}}} \Rightarrow x = \square$",
            str(ek),
        )
        return _solve_bundle(
            node, 1, rf"Solve for $x$: ${b}^x = {b**k}$", k,
            [((b**k) // b, f"You divided ${b**k}$ by ${b}$. Write ${b**k}$ as a power of ${b}$ and equate the exponents."),
             (b**k - b, f"You subtracted ${b}$ from ${b**k}$. The unknown is an exponent, so write ${b**k}$ as a power of ${b}$."),
             (k + 1, "Check your count: the exponent must match exactly, not one more.")],
            rng, we, {"kp": 1, "b": b, "k": k, "seed": seed},
            rf"Write ${b**k}$ as a power of ${b}$.", [f"{b}^{k}"],
            rf"Both sides now have base ${b}$, so equate the exponents to find $x$.",
        )

    def _kp2(self, node, rng, seed):
        b = rng.choice([2, 3, 5])
        c = rng.choice([cc for cc in (2, 3, 4, 5) if cc != b])
        k = rng.randint(2, 4)
        rhs = c * b**k
        ec = rng.choice([cc for cc in (2, 3, 4, 5) if cc not in (b, c)] or [c])
        eb = _pick_other(rng, [2, 3, 5], b)
        ek = rng.choice([kk for kk in (2, 3) if kk != k])
        we = _we(
            r"**Isolate the Power First:** Step 1: Divide both sides by the front number to get the power $b^x$ on its own. Step 2: Write both sides with the **same base** and make the exponents equal.",
            rf"Solve for $x$: ${ec} \cdot {eb}^x = {ec * eb**ek}$",
            [(rf"${ec} \cdot {eb}^x = {ec * eb**ek} \Rightarrow {eb}^x = {eb**ek} = {eb}^{{{ek}}}$",
              f"Divide both sides by ${ec}$ first, then write ${eb**ek}$ as a power of ${eb}$.")],
            rf"${eb}^x = {eb}^{{{ek}}} \Rightarrow x = \square$",
            str(ek),
        )
        return _solve_bundle(
            node, 2, rf"Solve for $x$: ${c} \cdot {b}^x = {rhs}$", k,
            [(k + 1, f"You treated ${c} \\cdot {b}^x$ as $({c} \\times {b})^x$. The multiplier ${c}$ is not part of the base; divide both sides by ${c}$ first."),
             (rhs // b, f"You skipped dividing by ${c}$ and worked with ${rhs}$ directly. Divide both sides by ${c}$ first."),
             (k + c, f"You added ${c}$ to the exponent. The multiplier ${c}$ is removed by dividing, not by adding.")],
            rng, we, {"kp": 2, "b": b, "c": c, "k": k, "seed": seed},
            rf"Divide both sides by ${c}$. What is the right-hand side now?", [str(b**k)],
            rf"Write ${b**k}$ as a power of ${b}$ and equate the exponents.",
        )

    def _kp3(self, node, rng, seed):
        b = rng.choice([2, 3, 5])
        plus = rng.choice([True, False])
        if plus:
            k = rng.choice([kk for kk in (2, 3, 4, 5) if b**kk <= 243])
            d = rng.randint(1, k - 1)
            sol = k - d
            sign = "+"
            wrongs = [(k + d, f"You added ${d}$ to ${k}$. Subtract ${d}$ from both sides instead."),
                      (k, f"You forgot to subtract ${d}$ after equating the exponents ($x + {d} = {k}$)."),
                      (k - d + 1, "Check your subtraction when isolating x.")]
        else:
            k = rng.choice([kk for kk in (2, 3, 4) if b**kk <= 243])
            d = rng.randint(1, 3)
            sol = k + d
            sign = "-"
            wrongs = [(k - d, f"You subtracted ${d}$ instead of adding it. Add ${d}$ to both sides."),
                      (k, f"You forgot to add ${d}$ after equating the exponents ($x - {d} = {k}$)."),
                      (k + d + 1, "Check your addition when isolating x.")]
        eb = _pick_other(rng, [2, 3, 5], b)
        ek, ed = rng.choice([(3, 1), (4, 2), (3, 2)])
        we = _we(
            r"**Equations with Matching Bases:** When both sides already have the **exact same base** $(b^{x + c} = b^k)$, make the two exponents equal and solve for $x$.",
            rf"Solve for $x$: ${eb}^{{x + {ed}}} = {eb**ek}$",
            [(rf"${eb}^{{x + {ed}}} = {eb}^{{{ek}}} \Rightarrow x + {ed} = {ek}$", "The bases are the same, so make the exponents equal.")],
            rf"$x + {ed} = {ek} \Rightarrow x = \square$",
            str(ek - ed),
        )
        return _solve_bundle(
            node, 3, rf"Solve for $x$: ${b}^{{x {sign} {d}}} = {b**k}$", sol, wrongs, rng, we,
            {"kp": 3, "b": b, "d": d, "k": k, "plus": plus, "seed": seed},
            rf"Write ${b**k}$ as a power of ${b}$.", [f"{b}^{k}"],
            rf"Equate the exponents: $x {sign} {d} = {k}$. Solve for $x$.",
        )

    def _kp4(self, node, rng, seed):
        combos = [(a, xs, d) for a in (2, 3) for xs in (2, 3, 4) for d in (1, 2) if a * xs + d <= 7]
        a, xs, d = rng.choice(combos)
        b = rng.choice([2, 3])
        k = a * xs + d
        eb = _pick_other(rng, [2, 3], b)
        we = _we(
            r"**Two-Step Exponential Equations:** Step 1: Write both sides with the **same base**. Step 2: Make the exponents equal and solve the linear equation for $x$.",
            rf"Solve for $x$: ${eb}^{{2x + 1}} = {eb**5}$",
            [(rf"${eb}^{{2x + 1}} = {eb}^{{5}} \Rightarrow 2x + 1 = 5$", "The bases are the same, so make the exponents equal."),
             (r"$2x = 4$", "Subtract 1 from both sides, then divide by 2.")],
            r"$2x = 4 \Rightarrow x = \square$",
            "2",
        )
        return _solve_bundle(
            node, 4, rf"Solve for $x$: ${b}^{{{a}x + {d}}} = {b**k}$", xs,
            [(k - d, f"You subtracted ${d}$ but forgot to divide by ${a}$."),
             (xs + d, f"You added ${d}$ instead of subtracting it after dividing by ${a}$."),
             (xs - d, f"You subtracted ${d}$ twice. Subtract it once, then divide by ${a}$.")],
            rng, we, {"kp": 4, "b": b, "a": a, "d": d, "k": k, "x": xs, "seed": seed},
            rf"Write ${b**k}$ as a power of ${b}$.", [f"{b}^{k}"],
            rf"Equate the exponents: ${a}x + {d} = {k}$. Subtract ${d}$, then divide by ${a}$.",
        )


# ===========================================================================
# gr9_pfa_014 — Grade 9 exponential equations
# ===========================================================================

_EQ_RULE_9 = (
    r"Exponential Equations: Write both sides with the same base, then equate the exponents. "
    r"Remember $b^{-k} = \dfrac{1}{b^k}$ and $b^0 = 1$."
)


# Legacy uncompiled exponential equations generator (compiled node lives at gr9_exp_004;
# gr9_pfa_014 is registered by generators.grade9.gr9_pfa_014).
class Grade9ExponentialEquationsGenerator(_RetryingGenerator):
    """Exponential equations involving reciprocals, zero exponents and composite bases."""

    def _builders(self):
        return [self._kp1, self._kp2, self._kp3, self._kp4]

    def _kp1(self, node, rng, seed):
        b, k = rng.choice([2, 3, 5]), rng.randint(2, 4)
        eb = _pick_other(rng, [2, 3, 5], b)
        ek = rng.choice([kk for kk in (2, 3) if kk != k])
        we = _we(
            r"**Exponential Equations with Fractions:** Rewrite the fraction on the right using a **negative exponent** $\left(\dfrac{1}{b^k} = b^{-k}\right)$ so both sides have the same base. Then make the exponents equal.",
            rf"Solve for $x$: ${eb}^x = {_dfrac('1', str(eb**ek))}$",
            [(rf"${eb}^x = {_dfrac('1', f'{eb}^{{{ek}}}')} = {eb}^{{-{ek}}}$", "Rewrite the fraction using a negative exponent.")],
            rf"${eb}^x = {eb}^{{-{ek}}} \Rightarrow x = \square$",
            str(-ek),
        )
        return _solve_bundle(
            node, 1, rf"Solve for $x$: ${b}^x = {_dfrac('1', str(b**k))}$", -k,
            [(k, "You lost the negative sign. A reciprocal means a negative exponent."),
             (-(b ** (k - 1)), f"You divided ${b**k}$ by ${b}$. Write ${b**k}$ as a power of ${b}$ and equate the exponents."),
             (-(b**k), f"You used ${b**k}$ as the exponent. Write ${b**k}$ as ${b}^{{{k}}}$.")],
            rng, we, {"kp": 1, "b": b, "k": k, "seed": seed},
            rf"Write ${_dfrac('1', str(b**k))}$ as a power of ${b}$ with a negative exponent.", [f"{b}^(-{k})"],
            rf"Both sides have base ${b}$, so equate the exponents to find $x$.",
        )

    def _kp2(self, node, rng, seed):
        b, d = rng.choice([2, 3, 5, 7]), rng.randint(2, 8)
        minus = rng.choice([True, False])
        if minus:
            sol, sign = d, "-"
            wrongs = [(d + 1, "You set the exponent equal to 1. Since b^0 = 1, the exponent must equal 0."),
                      (-d, f"You flipped the sign of ${d}$. Solve $x - {d} = 0$ by adding ${d}$."),
                      (d - 1, "Check your arithmetic when solving the exponent equation.")]
        else:
            sol, sign = -d, "+"
            wrongs = [(1 - d, "You set the exponent equal to 1. Since b^0 = 1, the exponent must equal 0."),
                      (d, f"You flipped the sign of ${d}$. Solve $x + {d} = 0$ by subtracting ${d}$."),
                      (-d - 1, "Check your arithmetic when solving the exponent equation.")]
        eb, ed = _pick_other(rng, [2, 3, 5, 7], b), _pick_other(rng, list(range(2, 9)), d)
        we = _we(
            r"**Exponential Equations Equal to $1$:** Rewrite $1$ as $b^0$ (using the same base $b$ as the left-hand side). Once $b^{\text{left}} = b^0$, make the exponent equal to $0$ and solve for $x$.",
            rf"Solve for $x$: ${eb}^{{x - {ed}}} = 1$",
            [(rf"${eb}^{{x - {ed}}} = {eb}^0 \Rightarrow x - {ed} = 0$", r"Write $1$ as $b^0$. Make the exponents equal.")],
            rf"$x - {ed} = 0 \Rightarrow x = \square$",
            str(ed),
        )
        return _solve_bundle(
            node, 2, rf"Solve for $x$: ${b}^{{x {sign} {d}}} = 1$", sol, wrongs, rng, we,
            {"kp": 2, "b": b, "d": d, "minus": minus, "seed": seed},
            rf"Write $1$ as a power of ${b}$. What exponent do you need?", ["0"],
            rf"Equate the exponents: $x {sign} {d} = 0$. Solve for $x$.",
        )

    def _kp3(self, node, rng, seed):
        b = rng.choice([2, 3, 5])
        c = rng.choice([cc for cc in (2, 3, 4) if cc != b])
        k = rng.randint(2, 3)
        eb = _pick_other(rng, [2, 3, 5], b)
        ec = rng.choice([cc for cc in (2, 3, 4) if cc != eb])
        ek = _pick_other(rng, [2, 3], k)
        we = _we(
            r"**Isolate the Power First:** Step 1: Divide both sides by the front number. Step 2: Rewrite the fraction as a power with a **negative exponent** $\left(\dfrac{1}{b^k} = b^{-k}\right)$ and make the exponents equal.",
            rf"Solve for $x$: ${ec} \cdot {eb}^x = {_dfrac(str(ec), str(eb**ek))}$",
            [(rf"${eb}^x = {_dfrac('1', str(eb**ek))} = {eb}^{{-{ek}}}$", f"Divide both sides by ${ec}$, then rewrite the fraction using a negative exponent.")],
            rf"${eb}^x = {eb}^{{-{ek}}} \Rightarrow x = \square$",
            str(-ek),
        )
        return _solve_bundle(
            node, 3, rf"Solve for $x$: ${c} \cdot {b}^x = {_dfrac(str(c), str(b**k))}$", -k,
            [(k, "You lost the negative sign. A reciprocal means a negative exponent."),
             (-(b**k), f"You used ${b**k}$ as the exponent. Write ${b**k}$ as ${b}^{{{k}}}$."),
             (-c * k, f"You multiplied ${c}$ into the exponent. Divide both sides by ${c}$ instead.")],
            rng, we, {"kp": 3, "b": b, "c": c, "k": k, "seed": seed},
            rf"Divide both sides by ${c}$. What is the right-hand side now?", [f"1/{b**k}"],
            rf"Write ${_dfrac('1', str(b**k))}$ as ${b}^{{-{k}}}$ and equate the exponents.",
        )

    def _kp4(self, node, rng, seed):
        b = rng.choice([2, 3])
        eb = 5 - b  # the other of {2, 3}
        if rng.choice([True, False]):
            k = rng.randint(2, 4)
            sol = k
            prompt = rf"Solve for $x$: ${b**2}^x = {b}^{{{2 * k}}}$"
            wrongs = [(2 * k, f"You equated $x$ with ${2 * k}$ without writing ${b**2}$ as ${b}^2$ first."),
                      (k + 1, "Check your division when solving $2x = " + str(2 * k) + "$."),
                      (k - 1, "Check your division when solving $2x = " + str(2 * k) + "$.")]
            hint1 = rf"Now $({b}^2)^x = {b}^{{2x}}$. Equate the exponents: $2x = {2 * k}$."
            variant = "SIMPLE"
        else:
            k = rng.randint(2, 3)
            sol = 1 - k
            prompt = rf"Solve for $x$: ${b**2}^{{x - 1}} = {_dfrac('1', f'{b}^{{{2 * k}}}')}$"
            wrongs = [(-k, "You forgot to add 1 after dividing: $x - 1 = " + str(-k) + "$."),
                      (k + 1, "You lost the negative sign of the reciprocal exponent."),
                      (1 - 2 * k, f"You forgot to divide by 2 after equating the exponents ($2(x - 1) = -{2 * k}$).")]
            hint1 = rf"Now $({b}^2)^{{x - 1}} = {b}^{{2(x - 1)}}$. Equate the exponents: $2(x - 1) = -{2 * k}$."
            variant = "RECIPROCAL"
        we = _we(
            r"**Change Both Bases to Match:** Rewrite the base on one or both sides using a smaller prime base (for example, $4 = 2^2$ or $9 = 3^2$), multiply the exponents, and then make the exponents equal.",
            rf"Solve for $x$: ${eb**2}^x = {eb}^{{6}}$",
            [(rf"${eb**2}^x = {eb}^6 \Rightarrow ({eb}^2)^x = {eb}^6 \Rightarrow {eb}^{{2x}} = {eb}^6$", f"Write ${eb**2}$ as ${eb}^2$.")],
            r"$2x = 6 \Rightarrow x = \square$",
            "3",
        )
        return _solve_bundle(
            node, 4, prompt, sol, wrongs, rng, we,
            {"kp": 4, "b": b, "k": k, "variant": variant, "seed": seed},
            rf"Write ${b**2}$ as a power of ${b}$.", [f"{b}^2"], hint1,
        )
