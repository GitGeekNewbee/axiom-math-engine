"""Math Academy Gold-Standard Generators for Grade 8-9 Exponents, Batch 3 (Scientific Notation).

- gr8_nor_012: Scientific notation for large numbers (a x 10^n, n >= 3)
- gr9_nor_009: Scientific notation for small decimals (a x 10^-n)
- gr9_nor_010: Calculations in scientific notation (products, quotients, powers)

Every node mirrors the 4-KP architecture of ``exponents_prototype.py`` and passes the 9 gates of
``verify_node.py``. All decimals in student-facing strings and canonical answers use the South African
decimal comma; fractions use display-style ``\\dfrac``.
"""

import random
from decimal import Decimal

import sympy

from app.generators.algebraic.exponents_prototype import _build_shuffled_mc_options
from app.generators.base import (
    GeneratedProblemBundle,
    InteractiveWorkedExample,
    MarginBadge,
    MultipleChoiceOption,
    NotebookStep,
    QuestionGenerator,
    SocraticStepServerOnly,
    WorkedExampleStep,
)
from app.generators.registry import register_node_generator
from app.notation.ast_forms import RequiredASTForm
from app.notation.sa_lexer import parse_sa_input

# (latex shown in the option, string a learner would type, diagnostic message)
_Distractor = tuple[str, str, str]

# Absolute tolerance of the frozen numeric probe is 1e-7; distractors must stay well outside it.
_MIN_VALUE_GAP = 2e-7


# ---------------------------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------------------------


def _fmt(d: Decimal) -> str:
    """Plain decimal string with a South African decimal comma and no trailing zeros."""
    s = format(d, "f")
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return s.replace(".", ",")


def _dec(s: str) -> Decimal:
    return Decimal(s.replace(",", "."))


def _group(n: int) -> str:
    """Integer with LaTeX thin spaces between thousands groups, e.g. 3\\,500\\,000."""
    return f"{n:,}".replace(",", r"\,")


def _pw(e: int) -> str:
    """Exponent as typed by a learner: negative exponents are bracketed."""
    return f"{e}" if e >= 0 else f"({e})"


def _sci_s(a: str, e: int) -> str:
    """Student / canonical string for a x 10^e."""
    return f"{a}*10**{_pw(e)}"


def _sci_l(a: str, e: int) -> str:
    """LaTeX for a x 10^e."""
    return rf"{a} \times 10^{{{e}}}"


def _sum(m: int, n: int) -> str:
    return f"{m} + {n}" if n >= 0 else f"{m} + ({n})"


def _diff(m: int, n: int) -> str:
    return f"{m} - {n}" if n >= 0 else f"{m} - ({n})"


def _pick_other(rng: random.Random, pool: list, avoid) -> object:
    return rng.choice([c for c in pool if c != avoid])


# ---------------------------------------------------------------------------
# Parsing / misconception helpers
# ---------------------------------------------------------------------------


def _parse(student: str) -> sympy.Expr | None:
    try:
        parsed = parse_sa_input(student).parsed_items
        return parsed[0] if parsed else None
    except Exception:  # noqa: BLE001
        return None


def _skeys(expr: sympy.Expr) -> set[str]:
    """Raw unevaluated SymPy string plus simplified string."""
    keys = {str(expr)}
    try:
        keys.add(str(sympy.simplify(expr)))
    except Exception:  # noqa: BLE001
        pass
    return keys


def _value(expr: sympy.Expr) -> float:
    return float(sympy.N(expr))


def _finalize(
    correct_latex: str,
    canonical: str,
    distractors: list[_Distractor],
    rng: random.Random,
) -> tuple[list[MultipleChoiceOption], str, dict[str, str]]:
    """Build 4 MC options plus diagnostics (decimal-comma student keys, raw and simplified keys)."""
    options, correct_id = _build_shuffled_mc_options(
        correct_latex=correct_latex,
        distractors_latex=[d[0] for d in distractors],
        rng=rng,
    )
    canon_expr = _parse(canonical)
    if canon_expr is None:
        raise ValueError(f"canonical {canonical!r} does not parse")
    protected = _skeys(canon_expr)
    canon_val = _value(canon_expr)
    diagnostics: dict[str, str] = {}
    for _, student, message in distractors:
        expr = _parse(student)
        if expr is None:
            raise ValueError(f"distractor {student!r} does not parse")
        if expr == canon_expr:
            continue
        gap = abs(_value(expr) - canon_val)
        if 1e-12 < gap <= _MIN_VALUE_GAP:
            raise ValueError("distractor too close to the canonical value for the numeric probe")
        for key in {student} | _skeys(expr):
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


def _we(
    rule: str,
    prompt: str,
    steps: list[tuple[str, str]],
    faded: str,
    answer: str,
    notebook_steps: list[NotebookStep] | None = None,
):
    return InteractiveWorkedExample(
        rule_summary_sa_latex=rule,
        example_prompt_sa_latex=prompt,
        modelled_steps=[WorkedExampleStep(step_latex=s, explanation_short=e) for s, e in steps],
        faded_step_prompt_latex=faded,
        faded_step_canonical_answer=answer,
        notebook_steps=notebook_steps,
    )


def _bundle(
    node,
    kp: int,
    prompt: str,
    canonical: str,
    correct_latex: str,
    distractors: list[_Distractor],
    rng: random.Random,
    we: InteractiveWorkedExample,
    params: dict,
    hints: tuple[list[str], str, str],
    form: RequiredASTForm,
    expect_integer: bool = False,
) -> GeneratedProblemBundle:
    """Assemble a bundle, rejecting parameter draws that would break Gates 2, 4, 6 and 8."""
    options, correct_id, diagnostics = _finalize(correct_latex, canonical, distractors, rng)
    sub0, hint0, hint1 = hints
    steps = _two_steps(hint0, sub0, hint1, [canonical])
    for step in steps:
        for sub in step.expected_sub_answer_exprs:
            if sub == canonical:
                continue
            sub_expr = _parse(sub)
            if sub_expr is None:
                continue
            if _skeys(sub_expr) & set(diagnostics):
                raise ValueError(f"Socratic sub-answer {sub!r} collides with a misconception key")
            for key in diagnostics:
                key_expr = _parse(key)
                if key_expr is not None and key_expr == sub_expr:
                    raise ValueError(f"Socratic sub-answer {sub!r} collides with key {key!r}")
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
        worked_example=we,
        seed_parameters=params,
        canonical_expr_strings=[canonical],
        misconception_diagnostics=diagnostics,
        correct_option_id=correct_id,
        socratic_steps=steps,
    )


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


# ===========================================================================
# gr8_nor_012 — Scientific Notation for Large Numbers
# ===========================================================================

_LARGE_RULE = (
    r"Scientific Notation: A number is in scientific notation when it is written as "
    r"$a \times 10^{n}$ with $1 \le a < 10$ and $n$ a whole number. "
    r"For a large number, $n$ is the number of places the comma moves to the left."
)


def _large_example_steps(
    a: str, n: int
) -> tuple[str, list[tuple[str, str]], str, str, list[NotebookStep]]:
    """Worked-example prompt, pure-math modelled steps, faded prompt, answer and notebook steps."""
    big_int = int(_dec(a).scaleb(n))
    big = _group(big_int)
    first_digit = str(big_int)[0]
    power_val = _group(10**n)
    s1 = rf"${big} = {a} \times {power_val}$"
    e1 = f"Place the comma after {first_digit} and remove extra zeros at the end."
    s2 = rf"${power_val} = 10^{{{n}}}$"
    e2 = f"Count {n} comma hops left to write ${power_val}$ as $10^{{{n}}}$."
    nb_steps = [
        NotebookStep(
            step_latex=s1,
            explanation_short=e1,
            margin_badge=MarginBadge(text="Place comma after 1st digit", tone="amber"),
        ),
        NotebookStep(
            step_latex=s2,
            explanation_short=e2,
            margin_badge=MarginBadge(text=f"Move comma {n} left", tone="blue"),
        ),
    ]
    return (
        rf"Write in scientific notation: ${big}$",
        [(s1, e1), (s2, e2)],
        rf"${a} \times {power_val} = \square$",
        _sci_s(a, n),
        nb_steps,
    )


@register_node_generator("gr8_nor_012")
class Grade8ScientificLargeGenerator(_RetryingGenerator):
    """a x 10^n for large numbers: conversion both ways and re-normalising."""

    def _builders(self):
        return [self._kp1, self._kp2, self._kp3, self._kp4]

    def _kp1(self, node, rng: random.Random, seed):
        two = rng.choice([False, True])
        n = rng.randint(3, 9)
        if two:
            sig = rng.randint(1, 9) * 10 + rng.randint(1, 9)
            a = _fmt(Decimal(sig).scaleb(-1))
            big = sig * 10 ** (n - 1)
            unnorm = str(sig)
            first_msg = (
                f"You counted only the zeros ({n - 1}). The comma moves ${n}$ places, "
                f"once for every digit after the first."
            )
        else:
            a_int = rng.randint(1, 9)
            a = str(a_int)
            big = a_int * 10**n
            unnorm = str(a_int * 10)
            first_msg = (
                f"You moved the comma one place too few. Count every place from the end of the "
                f"number to just after the first digit."
            )
        canonical = _sci_s(a, n)
        distractors: list[_Distractor] = [
            (_sci_l(a, n - 1), _sci_s(a, n - 1), first_msg),
            (_sci_l(a, n + 1), _sci_s(a, n + 1), "You moved the comma one place too far."),
            (
                _sci_l(unnorm, n - 1),
                _sci_s(unnorm, n - 1),
                f"The front number ${unnorm}$ is not between $1$ and $10$. Move the comma once more and add $1$ to the exponent.",
            ),
        ]
        ex_a, ex_n = rng.choice(
            [
                c
                for c in [("5,2", 6), ("7", 4), ("2,8", 5), ("6", 7), ("1,9", 8), ("9", 5)]
                if c != (a, n) and ("," in c[0]) == two
            ]
        )
        ex_prompt, ex_steps, faded, answer, ex_nb = _large_example_steps(ex_a, ex_n)
        kp1_rule = (
            r"Write a big number as $a \times 10^{n}$."
            "\n"
            r"Keep only 1 digit before the comma (1 to 9)."
            "\n"
            r"Count how many places the comma hops left for $n$."
        )
        we = _we(kp1_rule, ex_prompt, ex_steps, faded, answer, notebook_steps=ex_nb)
        return _bundle(
            node, 1, rf"Write in scientific notation: ${_group(big)}$", canonical,
            _sci_l(a, n), distractors, rng, we,
            {"kp": 1, "a": a, "n": n, "seed": seed},
            ([a, canonical],
             r"Move the comma left until there is 1 digit before the comma (1 to 9). What is your front number $a$?",
             r"Now count how many places the comma moved left to find the exponent $n$, then write your answer as $a \times 10^{n}$."),
            RequiredASTForm.SCIENTIFIC_NOTATION,
        )

    def _kp2(self, node, rng, seed):
        places = rng.choice([0, 1, 2])
        n = rng.randint(3, 7)
        if places == 0:
            a_dec = Decimal(rng.randint(2, 9))
        elif places == 1:
            a_dec = Decimal(rng.randint(1, 9) * 10 + rng.randint(1, 9)).scaleb(-1)
        else:
            a_dec = Decimal(rng.randint(1, 9) * 100 + rng.randint(0, 9) * 10 + rng.randint(1, 9)).scaleb(-2)
        a = _fmt(a_dec)
        value = int(a_dec.scaleb(n))
        times_n = a_dec * 10 * n
        canonical = str(value)
        distractors: list[_Distractor] = [
            (_group(value // 10), str(value // 10),
             "You moved the comma one place too few, so the answer is ten times too small."),
            (_group(value * 10), str(value * 10),
             "You moved the comma one place too many, so the answer is ten times too big."),
            (_fmt(times_n), _fmt(times_n),
             f"You multiplied ${a} \\times 10 \\times {n}$. The exponent ${n}$ is the number of places to move the comma, not a multiplier."),
        ]
        kp2_pools = {
            0: [("7", 4), ("3", 5), ("8", 6)],
            1: [("2,5", 4), ("6,3", 3), ("1,2", 6)],
            2: [("4,05", 5), ("1,25", 4), ("6,18", 5)],
        }
        ex_a, ex_n = rng.choice(
            [c for c in kp2_pools[places] if c != (a, n)]
        )
        ex_value = int(_dec(ex_a).scaleb(ex_n))
        kp2_s1 = rf"${ex_a} \times 10^{{{ex_n}}} = {ex_a} \times {_group(10**ex_n)}$"
        kp2_e1 = f"Write $10^{{{ex_n}}}$ as $1$ with {ex_n} zeros, then shift the comma right."
        kp2_rule = (
            r"Write $10^{n}$ as $1$ with $n$ zeros."
            "\n"
            r"Move the comma $n$ places to the right."
            "\n"
            r"Fill any empty places with zeros."
        )
        we = _we(
            kp2_rule,
            rf"Write as an ordinary whole number: ${ex_a} \times 10^{{{ex_n}}}$",
            [(kp2_s1, kp2_e1)],
            rf"${ex_a} \times {_group(10**ex_n)} = \square$",
            str(ex_value),
            notebook_steps=[
                NotebookStep(
                    step_latex=kp2_s1,
                    explanation_short=kp2_e1,
                    margin_badge=MarginBadge(text=f"Expand 10^{ex_n} ({ex_n} zeros)", tone="blue"),
                )
            ],
        )
        return _bundle(
            node, 2, rf"Write as an ordinary whole number: ${a} \times 10^{{{n}}}$", canonical,
            _group(value), distractors, rng, we,
            {"kp": 2, "a": a, "n": n, "seed": seed},
            ([str(10**n)],
             rf"Write $10^{{{n}}}$ as an ordinary number first. What is it?",
             rf"Multiply ${a}$ by ${_group(10**n)}$ by shifting the comma ${n}$ places right."),
            RequiredASTForm.STANDARD_DECIMAL_OR_INT, expect_integer=True,
        )

    def _kp3(self, node, rng, seed):
        d1, d2, d3 = rng.randint(1, 9), rng.randint(0, 9), rng.randint(1, 9)
        sig = d1 * 100 + d2 * 10 + d3
        a = f"{d1},{d2}{d3}"
        n = rng.randint(3, 9)
        big = sig * 10 ** (n - 2)
        canonical = _sci_s(a, n)
        distractors: list[_Distractor] = [
            (_sci_l(a, n - 2), _sci_s(a, n - 2),
             f"You counted only the trailing zeros (${n - 2}$). The comma also moves past the two digits after the first."),
            (_sci_l(str(sig), n - 2), _sci_s(str(sig), n - 2),
             f"The front number ${sig}$ is not between $1$ and $10$. Move the comma two places and add $2$ to the exponent."),
            (_sci_l(a, n + 1), _sci_s(a, n + 1), "You moved the comma one place too far."),
        ]
        ex_a, ex_n = rng.choice(
            [c for c in [("7,24", 6), ("3,05", 5), ("8,91", 7), ("2,36", 4), ("5,17", 8)] if c != (a, n)]
        )
        ex_prompt, ex_steps, faded, answer, ex_nb = _large_example_steps(ex_a, ex_n)
        kp3_rule = (
            r"Keep only 1 digit before the comma (1 to 9)."
            "\n"
            r"Keep the middle digits and remove extra zeros at the end."
            "\n"
            r"Count every hop left to find the exponent $n$."
        )
        we = _we(kp3_rule, ex_prompt, ex_steps, faded, answer, notebook_steps=ex_nb)
        return _bundle(
            node, 3, rf"Write in scientific notation: ${_group(big)}$", canonical,
            _sci_l(a, n), distractors, rng, we,
            {"kp": 3, "a": a, "n": n, "seed": seed},
            ([a, canonical],
             r"Move the comma left until there is 1 digit before the comma (1 to 9) and keep all middle digits. What is $a$?",
             r"Now count every place the comma moved left to find $n$, then write your answer as $a \times 10^{n}$."),
            RequiredASTForm.SCIENTIFIC_NOTATION,
        )

    def _kp4(self, node, rng, seed):
        if rng.choice([True, False]):
            c = rng.choice([v for v in range(12, 96) if v % 10 != 0])
            shift = 1
        else:
            c = rng.choice([v for v in range(120, 951, 10) if v % 100 != 0])
            shift = 2
        k = rng.randint(3, 7)
        a = _fmt(Decimal(c).scaleb(-shift))
        n = k + shift
        canonical = _sci_s(a, n)
        distractors: list[_Distractor] = [
            (_sci_l(a, k - shift), _sci_s(a, k - shift),
             f"You subtracted ${shift}$ from the exponent. Moving the comma left makes the front number smaller, so the exponent must increase."),
            (_sci_l(a, k), _sci_s(a, k),
             f"You changed the front number but kept the exponent ${k}$. The exponent must absorb the {shift} place(s) the comma moved."),
            (_sci_l(a, n + 1), _sci_s(a, n + 1), "You moved the comma one place too far."),
        ]
        examples = (
            [(45, 4), (62, 6), (28, 5)]
            if shift == 1
            else [(380, 5), (910, 3), (540, 4)]
        )
        ex_c, ex_k = rng.choice([e for e in examples if e != (c, k)])
        ex_shift = 1 if ex_c < 100 else 2
        ex_a = _fmt(Decimal(ex_c).scaleb(-ex_shift))
        ex_ten = f"10^{{{ex_shift}}}"
        ex_final_exp = ex_k + ex_shift
        kp4_s1 = rf"${ex_c} = {ex_a} \times {ex_ten}$"
        kp4_e1 = f"Rewrite {ex_c} with 1 digit before the comma."
        kp4_s2 = rf"${ex_c} \times 10^{{{ex_k}}} = ({ex_a} \times {ex_ten}) \times 10^{{{ex_k}}}$"
        kp4_e2 = rf"Replace {ex_c} with $({ex_a} \times {ex_ten})$."
        kp4_s3 = rf"$= {ex_a} \times 10^{{{ex_final_exp}}}$"
        kp4_e3 = f"Add the exponents of 10 ({ex_shift} + {ex_k} = {ex_final_exp})."
        kp4_rule = (
            r"Keep only 1 digit before the comma (1 to 9)."
            "\n"
            r"Rewrite the front number as a digit times a power of $10$."
            "\n"
            r"Add the exponents of $10$ together."
        )
        we = _we(
            kp4_rule,
            rf"Write in scientific notation: ${ex_c} \times 10^{{{ex_k}}}$",
            [(kp4_s1, kp4_e1), (kp4_s2, kp4_e2)],
            rf"$({ex_a} \times {ex_ten}) \times 10^{{{ex_k}}} = \square$",
            _sci_s(ex_a, ex_final_exp),
            notebook_steps=[
                NotebookStep(
                    step_latex=kp4_s1,
                    explanation_short=kp4_e1,
                    margin_badge=MarginBadge(text=f"Move comma {ex_shift} left", tone="amber"),
                ),
                NotebookStep(
                    step_latex=kp4_s2,
                    explanation_short=kp4_e2,
                    margin_badge=MarginBadge(text="Substitute front number", tone="blue"),
                ),
                NotebookStep(
                    step_latex=kp4_s3,
                    explanation_short=kp4_e3,
                    margin_badge=MarginBadge(text="Final answer", tone="green"),
                ),
            ],
        )
        return _bundle(
            node, 4, rf"Write in scientific notation: ${c} \times 10^{{{k}}}$", canonical,
            _sci_l(a, n), distractors, rng, we,
            {"kp": 4, "c": c, "k": k, "shift": shift, "seed": seed},
            ([a, canonical],
             rf"Move the comma in ${c}$ left until there is 1 digit before the comma (1 to 9). What is the new front number $a$?",
             rf"The comma moved {shift} {'place' if shift == 1 else 'places'} left, so add ${shift}$ to the exponent ${k}$ and write your answer as $a \times 10^{{n}}$."),
            RequiredASTForm.SCIENTIFIC_NOTATION,
        )


# ===========================================================================
# gr9_nor_009 — Scientific Notation for Small Decimals
# ===========================================================================

_SMALL_RULE = (
    r"Scientific Notation for Small Numbers: A small decimal is written as $a \times 10^{-n}$ "
    r"with $1 \le a < 10$, where $n$ is the number of places the comma moves to the right."
)


def _small_decimal(a: str, n: int) -> str:
    """Ordinary decimal (with comma) equal to a x 10^-n."""
    return _fmt(_dec(a).scaleb(-n))


@register_node_generator("gr9_nor_009")
class Grade9ScientificSmallGenerator(_RetryingGenerator):
    """a x 10^-n for small decimals: conversion both ways and re-normalising."""

    def _builders(self):
        return [self._kp1, self._kp2, self._kp3, self._kp4]

    def _kp1(self, node, rng, seed):
        d = rng.randint(2, 9)
        n = rng.randint(2, 6)
        dec = _small_decimal(str(d), n)
        canonical = f"{d}*10**(-{n})"
        distractors: list[_Distractor] = [
            (rf"{d} \times 10^{{{n}}}", f"{d}*10**{n}",
             "You used a positive exponent. A number smaller than $1$ needs a negative exponent."),
            (_sci_l(str(d), -(n - 1)), f"{d}*10**(-{n - 1})",
             "You counted only the zeros after the comma. The comma moves past the leading zero as well."),
            (_sci_l(str(d), -(n + 1)), f"{d}*10**(-{n + 1})",
             "You moved the comma one place too far."),
        ]
        examples = [(5, 3), (3, 5), (8, 2), (6, 4), (2, 6)]
        ex_d, ex_n = rng.choice([e for e in examples if e != (d, n)])
        ex_dec = _small_decimal(str(ex_d), ex_n)
        denom = _group(10**ex_n)
        s1_small = rf"${ex_dec} = {ex_d} \div {denom}$"
        e1_small = f"Move the comma right after {ex_d} and divide by ${denom}$."
        s2_small = rf"$\dfrac{{1}}{{{denom}}} = 10^{{-{ex_n}}}$"
        e2_small = f"Count {ex_n} hops right, so dividing by ${denom}$ gives $10^{{-{ex_n}}}$."
        we = _we(
            (
                r"Write a small decimal as $a \times 10^{-n}$."
                "\n"
                r"Keep only 1 digit before the comma (1 to 9)."
                "\n"
                r"Count comma hops right for the negative exponent $-n$."
            ),
            rf"Write in scientific notation: ${ex_dec}$",
            [(s1_small, e1_small), (s2_small, e2_small)],
            rf"${ex_d} \div {denom} = \square$",
            f"{ex_d}*10**(-{ex_n})",
            notebook_steps=[
                NotebookStep(
                    step_latex=s1_small,
                    explanation_short=e1_small,
                    margin_badge=MarginBadge(text="Place comma after 1st digit", tone="amber"),
                ),
                NotebookStep(
                    step_latex=s2_small,
                    explanation_short=e2_small,
                    margin_badge=MarginBadge(text=f"Move comma {ex_n} right", tone="pink"),
                ),
            ],
        )
        return _bundle(
            node, 1, rf"Write in scientific notation: ${dec}$", canonical,
            _sci_l(str(d), -n), distractors, rng, we,
            {"kp": 1, "d": d, "n": n, "seed": seed},
            ([str(d), canonical],
             r"Move the comma right until there is 1 digit before the comma (1 to 9). What is your front number $a$?",
             r"Count how many places the comma moved right and use a negative exponent to write $a \times 10^{-n}$."),
            RequiredASTForm.SCIENTIFIC_NOTATION,
        )

    def _kp2(self, node, rng, seed):
        places = rng.choice([1, 2])
        if places == 1:
            sig = rng.randint(1, 9) * 10 + rng.randint(1, 9)
        else:
            sig = rng.randint(1, 9) * 100 + rng.randint(0, 9) * 10 + rng.randint(1, 9)
        n = rng.randint(2, 6)
        a = _fmt(Decimal(sig).scaleb(-places))
        dec = _small_decimal(a, n)
        canonical = f"{a}*10**(-{n})"
        distractors: list[_Distractor] = [
            (_sci_l(str(sig), -(n + places)), f"{sig}*10**(-{n + places})",
             f"You moved the comma to the end of the digits. The front number ${sig}$ is not between $1$ and $10$."),
            (rf"{a} \times 10^{{{n}}}", f"{a}*10**{n}",
             "You used a positive exponent. A number smaller than $1$ needs a negative exponent."),
            (_sci_l(a, -(n - 1)), f"{a}*10**(-{n - 1})",
             "You moved the comma one place too few."),
        ]
        examples = [("4,2", 4), ("3,15", 3), ("6,8", 5), ("2,07", 2), ("9,5", 6)]
        ex_a, ex_n = rng.choice([e for e in examples if e != (a, n)])
        ex_dec = _small_decimal(ex_a, ex_n)
        denom = _group(10**ex_n)
        s1_sm2 = rf"${ex_dec} = {ex_a} \div {denom}$"
        e1_sm2 = f"Move the comma right after {ex_a[0]} and keep the remaining digits."
        s2_sm2 = rf"$\dfrac{{1}}{{{denom}}} = 10^{{-{ex_n}}}$"
        e2_sm2 = f"Count {ex_n} hops right, so dividing by ${denom}$ gives $10^{{-{ex_n}}}$."
        we = _we(
            (
                r"Keep only 1 digit before the comma (1 to 9)."
                "\n"
                r"Keep all the digits that follow after the comma."
                "\n"
                r"Count comma hops right for the negative exponent $-n$."
            ),
            rf"Write in scientific notation: ${ex_dec}$",
            [(s1_sm2, e1_sm2), (s2_sm2, e2_sm2)],
            rf"${ex_a} \div {denom} = \square$",
            f"{ex_a}*10**(-{ex_n})",
            notebook_steps=[
                NotebookStep(
                    step_latex=s1_sm2,
                    explanation_short=e1_sm2,
                    margin_badge=MarginBadge(text="Place comma after 1st digit", tone="amber"),
                ),
                NotebookStep(
                    step_latex=s2_sm2,
                    explanation_short=e2_sm2,
                    margin_badge=MarginBadge(text=f"Move comma {ex_n} right", tone="pink"),
                ),
            ],
        )
        return _bundle(
            node, 2, rf"Write in scientific notation: ${dec}$", canonical,
            _sci_l(a, -n), distractors, rng, we,
            {"kp": 2, "a": a, "n": n, "seed": seed},
            ([a, canonical],
             r"Move the comma right until there is 1 digit before the comma (1 to 9) and keep the digits after it. What is $a$?",
             r"Count how many places the comma moved right and use a negative exponent to write $a \times 10^{-n}$."),
            RequiredASTForm.SCIENTIFIC_NOTATION,
        )

    def _kp3(self, node, rng, seed):
        places = rng.choice([0, 1, 2])
        n = rng.randint(3, 5)
        if places == 0:
            a_dec = Decimal(rng.randint(2, 9))
        elif places == 1:
            a_dec = Decimal(rng.randint(1, 9) * 10 + rng.randint(1, 9)).scaleb(-1)
        else:
            a_dec = Decimal(rng.randint(1, 9) * 100 + rng.randint(0, 9) * 10 + rng.randint(1, 9)).scaleb(-2)
        a = _fmt(a_dec)
        canonical = _fmt(a_dec.scaleb(-n))
        wrong_extra_zero_sa = _fmt(a_dec.scaleb(-(n + 1)))
        wrong_fewer_zero_sa = _fmt(a_dec.scaleb(-(n - 1)))
        wrong_right_sa = str(int(round(float(a_dec) * (10**n))))
        distractors: list[_Distractor] = [
            (wrong_extra_zero_sa, wrong_extra_zero_sa,
             f"You put ${n}$ zeros after the comma. The comma moves ${n}$ places, so only ${n - 1}$ zeros come before the first digit."),
            (wrong_fewer_zero_sa, wrong_fewer_zero_sa,
             f"You put too few zeros after the comma. Move the comma ${n}$ places to the left."),
            (wrong_right_sa, wrong_right_sa,
             "You moved the comma to the right. A negative exponent makes the number smaller, so move the comma left."),
        ]
        examples = [("3,5", 3), ("6", 4), ("2,25", 5), ("7,1", 3), ("8", 5)]
        ex_a, ex_n = rng.choice([e for e in examples if e != (a, n)])
        we = _we(
            r"Negative Scientific Notation to Ordinary Decimal: In $a \times 10^{-n}$, the negative exponent $-n$ tells you to move the comma $n$ places to the left (filling empty spaces with zeros) to make a small decimal.",
            rf"Write as an ordinary decimal number: ${ex_a} \times 10^{{-{ex_n}}}$",
            [(rf"${ex_a} \times 10^{{-{ex_n}}} = {ex_a} \div {_group(10**ex_n)}$",
              f"A negative exponent means divide by the power of $10$: a one followed by {ex_n} zeros.")],
            rf"${ex_a} \div {_group(10**ex_n)} = \square$",
            _small_decimal(ex_a, ex_n),
        )
        return _bundle(
            node, 3, rf"Write as an ordinary decimal number: ${a} \times 10^{{-{n}}}$", canonical,
            canonical, distractors, rng, we,
            {"kp": 3, "a": a, "n": n, "seed": seed},
            ([str(n)],
             rf"The exponent is $-{n}$. How many places must the comma move to the left?",
             rf"Move the comma in ${a}$ that many places left, filling gaps with zeros."),
            RequiredASTForm.STANDARD_DECIMAL_OR_INT,
        )

    def _kp4(self, node, rng, seed):
        if rng.choice([True, False]):
            c_sa = rng.choice(["0,2", "0,4", "0,5", "0,8"])
            k = rng.randint(2, 5)
            shift = 1  # comma moves right: exponent decreases
            a = _fmt(_dec(c_sa).scaleb(1))
            n = k + 1
            wrong = [(k - 1, "You adjusted the exponent the wrong way. Moving the comma right makes the exponent more negative."),
                     (k, "You changed the front number but kept the exponent. The exponent must absorb the comma move."),
                     (k + 2, "You moved the comma one place too far.")]
        else:
            c_sa = rng.choice(["25", "35", "45"])
            k = rng.randint(3, 6)
            shift = -1  # comma moves left: exponent increases
            a = _fmt(_dec(c_sa).scaleb(-1))
            n = k - 1
            wrong = [(k + 1, "You adjusted the exponent the wrong way. Moving the comma left makes the exponent less negative."),
                     (k, "You changed the front number but kept the exponent. The exponent must absorb the comma move."),
                     (k - 2, "You moved the comma one place too far.")]
        canonical = f"{a}*10**(-{n})"
        distractors: list[_Distractor] = [
            (_sci_l(a, -w), f"{a}*10**(-{w})", msg) for w, msg in wrong
        ]
        examples = [("0,5", 3), ("0,8", 4), ("25", 4), ("35", 5), ("0,4", 2), ("45", 3)]
        ex_c, ex_k = rng.choice(
            [e for e in examples if e != (c_sa, k) and (_dec(e[0]) < 1) == (shift == 1)]
        )
        if _dec(ex_c) < 1:
            ex_a = _fmt(_dec(ex_c).scaleb(1))
            ex_step = rf"${ex_c} \times 10^{{-{ex_k}}} = {ex_a} \times 10^{{-1}} \times 10^{{-{ex_k}}}$"
            ex_faded = rf"${ex_a} \times 10^{{-1}} \times 10^{{-{ex_k}}} = \square$"
            ex_n = ex_k + 1
        else:
            ex_a = _fmt(_dec(ex_c).scaleb(-1))
            ex_step = rf"${ex_c} \times 10^{{-{ex_k}}} = {ex_a} \times 10 \times 10^{{-{ex_k}}}$"
            ex_faded = rf"${ex_a} \times 10 \times 10^{{-{ex_k}}} = \square$"
            ex_n = ex_k - 1
        we = _we(
            r"Fixing Small Numbers in Scientific Notation: Scientific notation must have only one non-zero digit in front of the comma $(1 \le a < 10)$. Rewrite the front number in scientific notation first, then add the exponents of $10$.",
            rf"Write in scientific notation: ${ex_c} \times 10^{{-{ex_k}}}$",
            [(ex_step, f"Rewrite ${ex_c}$ as ${ex_a} \\times {'10^{-1}' if _dec(ex_c) < 1 else '10'}$ so there is one non-zero digit in front of the comma, then add the exponents of $10$.")],
            ex_faded,
            f"{ex_a}*10**(-{ex_n})",
        )
        return _bundle(
            node, 4, rf"Write in scientific notation: ${c_sa} \times 10^{{-{k}}}$", canonical,
            _sci_l(a, -n), distractors, rng, we,
            {"kp": 4, "c": c_sa, "k": k, "shift": shift, "seed": seed},
            ([a, canonical],
             rf"Move the comma in ${c_sa}$ until there is 1 digit before the comma (1 to 9). What is the new front number $a$?",
             rf"Rewrite ${c_sa}$ as $a \times 10^{{m}}$, then add the exponents of $10$ to finish."),
            RequiredASTForm.SCIENTIFIC_NOTATION,
        )


# ===========================================================================
# gr9_nor_010 — Calculations in Scientific Notation
# ===========================================================================

_CALC_RULE = (
    r"Calculating in Scientific Notation: Multiply or divide the front numbers, then add or subtract "
    r"the exponents of $10$. If the front number is no longer between $1$ and $10$, "
    r"rewrite it and adjust the exponent."
)


def _check_exp(*exps: int) -> None:
    """Reject draws whose answer exponent is 0 or 1 or whose strings would exceed the lexer limit."""
    if any(abs(e) > 20 for e in exps):
        raise ValueError("exponent too large for the lexer")


@register_node_generator("gr9_nor_010")
class Grade9ScientificCalculationsGenerator(_RetryingGenerator):
    """Products, quotients and powers of numbers in scientific notation."""

    def _builders(self):
        return [self._kp1, self._kp2, self._kp3, self._kp4]

    def _kp1(self, node, rng, seed):
        a1, a2 = rng.choice([(2, 2), (2, 3), (3, 2), (2, 4), (4, 2), (3, 3)])
        m, n = rng.randint(-4, 6), rng.randint(-4, 6)
        e = m + n
        if e in (0, 1):
            raise ValueError("answer exponent 0 or 1")
        _check_exp(m * n, m - n, e)
        p = a1 * a2
        canonical = f"{p}*10**({e})"
        distractors: list[_Distractor] = [
            (_sci_l(str(p), m * n), f"{p}*10**{_pw(m * n)}",
             "You multiplied the exponents. When multiplying powers of $10$, add the exponents."),
            (_sci_l(str(a1 + a2), e), f"{a1 + a2}*10**{_pw(e)}",
             "You added the front numbers. Multiply the front numbers instead."),
            (_sci_l(str(p), m - n), f"{p}*10**{_pw(m - n)}",
             "You subtracted the exponents. When multiplying powers of $10$, add the exponents."),
        ]
        ex_a1, ex_a2, ex_m, ex_n = rng.choice(
            [t for t in [(2, 3, 3, 4), (3, 3, 5, 2), (2, 4, -2, 6), (4, 2, -3, -2), (2, 2, 4, 3)] if (t[0], t[1]) != (a1, a2)]
        )
        ex_e = ex_m + ex_n
        we = _we(
            r"Multiplying in Scientific Notation: Step 1: Multiply the front numbers $(a_1 \times a_2)$. Step 2: Add the exponents of $10$ $(10^{m+n})$.",
            rf"Calculate, leaving your answer in scientific notation: $\left({ex_a1} \times 10^{{{ex_m}}}\right) \times \left({ex_a2} \times 10^{{{ex_n}}}\right)$",
            [(rf"$\left({ex_a1} \times 10^{{{ex_m}}}\right) \times \left({ex_a2} \times 10^{{{ex_n}}}\right) = ({ex_a1} \times {ex_a2}) \times 10^{{{_sum(ex_m, ex_n)}}}$",
              "Multiply the front numbers and add the exponents of $10$.")],
            rf"$({ex_a1} \times {ex_a2}) \times 10^{{{_sum(ex_m, ex_n)}}} = \square$",
            f"{ex_a1 * ex_a2}*10**({ex_e})",
        )
        return _bundle(
            node, 1,
            rf"Calculate, leaving your answer in scientific notation: $\left({a1} \times 10^{{{m}}}\right) \times \left({a2} \times 10^{{{n}}}\right)$",
            canonical, _sci_l(str(p), e), distractors, rng, we,
            {"kp": 1, "a1": a1, "a2": a2, "m": m, "n": n, "seed": seed},
            ([str(p)],
             rf"Multiply the front numbers first: ${a1} \times {a2}$. What do you get?",
             rf"Now add the exponents: ${_sum(m, n)}$, and write your answer as $a \times 10^{{n}}$."),
            RequiredASTForm.SCIENTIFIC_NOTATION,
        )

    def _kp2(self, node, rng, seed):
        a1, a2 = rng.choice([(3, 5), (4, 6), (5, 7), (6, 8), (5, 5), (4, 8)])
        if rng.choice([True, False]):
            a1, a2 = a2, a1
        m, n = rng.randint(-4, 6), rng.randint(-4, 6)
        e = m + n + 1
        if e in (0, 1):
            raise ValueError("answer exponent 0 or 1")
        _check_exp(m + n - 1, e)
        p = a1 * a2
        a = _fmt(Decimal(p).scaleb(-1))
        canonical = f"{a}*10**({e})"
        distractors: list[_Distractor] = [
            (_sci_l(str(p), m + n), f"{p}*10**{_pw(m + n)}",
             f"The front number ${p}$ is not between $1$ and $10$. Rewrite it and add $1$ to the exponent."),
            (_sci_l(a, m + n - 1), f"{a}*10**{_pw(m + n - 1)}",
             "You subtracted $1$ from the exponent. Making the coefficient ten times smaller means the exponent increases by $1$."),
            (_sci_l(a, m + n), f"{a}*10**{_pw(m + n)}",
             "You divided the front number by $10$ but kept the exponent. The exponent must increase by $1$."),
        ]
        ex_a1, ex_a2, ex_m, ex_n = rng.choice(
            [t for t in [(3, 5, 4, 2), (4, 6, 3, 2), (5, 7, 2, 3), (6, 8, -2, 5), (5, 5, 4, -1), (4, 8, 3, 3)]
             if sorted((t[0], t[1])) != sorted((a1, a2))]
        )
        ex_p = ex_a1 * ex_a2
        ex_e = ex_m + ex_n
        we = _we(
            r"Multiplying When the Front Number Is $10$ or More: Multiply the front numbers and add the exponents of $10$. If the new front number is $10$ or bigger, move its comma $1$ place left and add $1$ to the exponent of $10$.",
            rf"Calculate, leaving your answer in scientific notation: $\left({ex_a1} \times 10^{{{ex_m}}}\right) \times \left({ex_a2} \times 10^{{{ex_n}}}\right)$",
            [(rf"$\left({ex_a1} \times 10^{{{ex_m}}}\right) \times \left({ex_a2} \times 10^{{{ex_n}}}\right) = ({ex_a1} \times {ex_a2}) \times 10^{{{_sum(ex_m, ex_n)}}}$",
              "Multiply the front numbers and add the exponents of $10$."),
             (rf"$= {ex_p} \times 10^{{{ex_e}}}$",
              f"The front number ${ex_p}$ is $10$ or more. Move the comma 1 place left (${ex_p} = {_fmt(Decimal(ex_p).scaleb(-1))} \\times 10^1$) and add $1$ to the exponent of $10$.")],
            rf"${ex_p} \times 10^{{{ex_e}}} = \square$",
            f"{_fmt(Decimal(ex_p).scaleb(-1))}*10**({ex_e + 1})",
        )
        return _bundle(
            node, 2,
            rf"Calculate, leaving your answer in scientific notation: $\left({a1} \times 10^{{{m}}}\right) \times \left({a2} \times 10^{{{n}}}\right)$",
            canonical, _sci_l(a, e), distractors, rng, we,
            {"kp": 2, "a1": a1, "a2": a2, "m": m, "n": n, "seed": seed},
            ([str(p)],
             rf"Multiply the front numbers first: ${a1} \times {a2}$. Is there 1 digit before the comma (1 to 9)?",
             "Rewrite the product so there is 1 digit before the comma, then add the exponents of $10$."),
            RequiredASTForm.SCIENTIFIC_NOTATION,
        )

    def _kp3(self, node, rng, seed):
        borrow = rng.choice([False, True])
        if borrow:
            a1, a2 = rng.choice([(3, 6), (2, 4), (4, 8), (2, 5), (3, 5), (4, 5), (3, 4), (6, 8), (3, 8)])
        else:
            a1, a2 = rng.choice([(4, 2), (6, 2), (8, 2), (6, 3), (9, 3)])
        m, n = rng.randint(2, 8), rng.randint(-3, 4)
        if n == 0:
            raise ValueError("zero denominator exponent")
        ratio = Decimal(a1) / Decimal(a2)
        if borrow:
            a = _fmt(ratio.scaleb(1))
            e = m - n - 1
        else:
            a = _fmt(ratio)
            e = m - n
        if e in (0, 1):
            raise ValueError("answer exponent 0 or 1")
        _check_exp(m + n, m - n, e)
        canonical = f"{a}*10**({e})"
        if borrow:
            second: _Distractor = (
                _sci_l(a, m - n + 1), f"{a}*10**{_pw(m - n + 1)}",
                f"The quotient ${_fmt(ratio)}$ is smaller than $1$. Moving the comma right to rewrite it lowers the exponent by $1$.",
            )
        else:
            second = (
                _sci_l(str(a1 * a2), m - n), f"{a1 * a2}*10**{_pw(m - n)}",
                "You multiplied the front numbers. Divide the front numbers instead.",
            )
        distractors: list[_Distractor] = [
            (_sci_l(a, m + n), f"{a}*10**{_pw(m + n)}",
             "You added the exponents. When dividing powers of $10$, subtract the exponent of the denominator."),
            second,
            (_sci_l(str(a1 - a2), m - n), f"{a1 - a2}*10**{_pw(m - n)}",
             "You subtracted the front numbers. Divide the front numbers instead."),
        ]
        if borrow:
            ex_a1, ex_a2, ex_m, ex_n = rng.choice(
                [t for t in [(3, 6, 5, 2), (2, 5, 6, 3), (3, 4, 7, 2), (4, 5, 6, 1)] if (t[0], t[1]) != (a1, a2)]
            )
            ex_ratio = Decimal(ex_a1) / Decimal(ex_a2)
            ex_steps = [
                (rf"$\dfrac{{{ex_a1} \times 10^{{{ex_m}}}}}{{{ex_a2} \times 10^{{{ex_n}}}}} = \dfrac{{{ex_a1}}}{{{ex_a2}}} \times 10^{{{_diff(ex_m, ex_n)}}}$",
                  "Divide the front numbers and subtract the exponents of $10$."),
                (rf"$= {_fmt(ex_ratio)} \times 10^{{{ex_m - ex_n}}}$",
                 f"The front number ${_fmt(ex_ratio)}$ is less than $1$. Move the comma 1 place right and subtract $1$ from the exponent of $10$."),
            ]
            ex_faded = rf"${_fmt(ex_ratio)} \times 10^{{{ex_m - ex_n}}} = \square$"
            ex_answer = f"{_fmt(ex_ratio.scaleb(1))}*10**({ex_m - ex_n - 1})"
        else:
            ex_a1, ex_a2, ex_m, ex_n = rng.choice(
                [t for t in [(8, 2, 7, 3), (6, 3, 8, 2), (9, 3, 6, 1), (4, 2, 9, 4)] if (t[0], t[1]) != (a1, a2)]
            )
            ex_ratio = Decimal(ex_a1) / Decimal(ex_a2)
            ex_steps = [
                (rf"$\dfrac{{{ex_a1} \times 10^{{{ex_m}}}}}{{{ex_a2} \times 10^{{{ex_n}}}}} = \dfrac{{{ex_a1}}}{{{ex_a2}}} \times 10^{{{_diff(ex_m, ex_n)}}}$",
                  "Divide the front numbers and subtract the exponents of $10$."),
            ]
            ex_faded = rf"$\dfrac{{{ex_a1}}}{{{ex_a2}}} \times 10^{{{_diff(ex_m, ex_n)}}} = \square$"
            ex_answer = f"{_fmt(ex_ratio)}*10**({ex_m - ex_n})"
        we = _we(
            r"Dividing in Scientific Notation: Step 1: Divide the front numbers $(a_1 \div a_2)$. Step 2: Subtract the bottom exponent of $10$ from the top exponent $(10^{m-n})$. Make sure the final front number has one non-zero digit before the comma.",
            rf"Calculate, leaving your answer in scientific notation: $\dfrac{{{ex_a1} \times 10^{{{ex_m}}}}}{{{ex_a2} \times 10^{{{ex_n}}}}}$",
            ex_steps, ex_faded, ex_answer,
        )
        return _bundle(
            node, 3,
            rf"Calculate, leaving your answer in scientific notation: $\dfrac{{{a1} \times 10^{{{m}}}}}{{{a2} \times 10^{{{n}}}}}$",
            canonical, _sci_l(a, e), distractors, rng, we,
            {"kp": 3, "a1": a1, "a2": a2, "m": m, "n": n, "borrow": borrow, "seed": seed},
            ([_fmt(ratio)],
             rf"Divide the front numbers first: $\dfrac{{{a1}}}{{{a2}}}$. What do you get?",
             rf"Subtract the exponents (${_diff(m, n)}$) and rewrite if the front number is below $1$."),
            RequiredASTForm.SCIENTIFIC_NOTATION,
        )

    def _kp4(self, node, rng, seed):
        c = rng.choice([2, 3, 4, 5, 6, 8])
        m = rng.choice([-4, -3, -2, 2, 3, 4, 5])
        sq = c * c
        carry = sq >= 10
        if carry:
            a = _fmt(Decimal(sq).scaleb(-1))
            e = 2 * m + 1
        else:
            a = str(sq)
            e = 2 * m
        if e in (0, 1):
            raise ValueError("answer exponent 0 or 1")
        _check_exp(e, m + 2, 2 * m + 1)
        canonical = f"{a}*10**({e})"
        alt_exp = m + 2 if m + 2 != 2 * m else m - 2
        alt_msg = (
            "You added $2$ to the exponent. When raising a power of $10$ to the power $2$, multiply the exponent by $2$."
            if m + 2 != 2 * m
            else "You subtracted $2$ from the exponent. Raising a power of $10$ to the power $2$ means multiplying the exponent by $2$."
        )
        d1: _Distractor = (
            _sci_l(str(c), 2 * m), f"{c}*10**{_pw(2 * m)}",
            f"You did not square the front number ${c}$. The power $2$ applies to the front number as well.",
        )
        d2: _Distractor = (
            _sci_l(a, alt_exp + (1 if carry else 0)), f"{a}*10**{_pw(alt_exp + (1 if carry else 0))}", alt_msg,
        )
        if carry:
            d3: _Distractor = (
                _sci_l(a, 2 * m), f"{a}*10**{_pw(2 * m)}",
                f"You rewrote ${sq}$ as ${a}$ but forgot to add $1$ to the exponent.",
            )
        else:
            d3 = (
                _sci_l(a, 2 * m + 1), f"{a}*10**{_pw(2 * m + 1)}",
                "You added an extra $1$ to the exponent. The exponent only increases when the squared coefficient reaches $10$ or more.",
            )
        ex_c, ex_m = rng.choice(
            [t for t in [(3, 4), (6, 3), (5, -2), (2, 5), (8, 2), (4, -3)] if t != (c, m)]
        )
        ex_sq = ex_c * ex_c
        if ex_sq >= 10:
            ex_steps = [
                (rf"$\left({ex_c} \times 10^{{{ex_m}}}\right)^2 = {ex_c}^{{2}} \times 10^{{{ex_m} \times 2}}$",
                 "Square the front number and multiply the exponent of $10$ by $2$."),
                (rf"$= {ex_sq} \times 10^{{{2 * ex_m}}}$",
                 f"The front number ${ex_sq}$ is $10$ or more. Move the comma 1 place left and add $1$ to the exponent of $10$."),
            ]
            ex_faded = rf"${ex_sq} \times 10^{{{2 * ex_m}}} = \square$"
            ex_answer = f"{_fmt(Decimal(ex_sq).scaleb(-1))}*10**({2 * ex_m + 1})"
        else:
            ex_steps = [
                (rf"$\left({ex_c} \times 10^{{{ex_m}}}\right)^2 = {ex_c}^{{2}} \times 10^{{{ex_m} \times 2}}$",
                 "Square the front number and multiply the exponent of $10$ by $2$."),
            ]
            ex_faded = rf"${ex_c}^{{2}} \times 10^{{{ex_m} \times 2}} = \square$"
            ex_answer = f"{ex_sq}*10**({2 * ex_m})"
        we = _we(
            r"Squaring in Scientific Notation: In $\left(c \times 10^{m}\right)^2$, square the front number $(c^2)$ and multiply the exponent of $10$ by $2$ $(10^{2m})$. If $c^2$ is $10$ or bigger, move its comma $1$ place left and add $1$ to the exponent.",
            rf"Calculate, leaving your answer in scientific notation: $\left({ex_c} \times 10^{{{ex_m}}}\right)^2$",
            ex_steps, ex_faded, ex_answer,
        )
        return _bundle(
            node, 4,
            rf"Calculate, leaving your answer in scientific notation: $\left({c} \times 10^{{{m}}}\right)^2$",
            canonical, _sci_l(a, e), distractors_list(d1, d2, d3), rng, we,
            {"kp": 4, "c": c, "m": m, "seed": seed},
            ([str(sq)],
             rf"Square the front number first: ${c}^2$. What is it?",
             rf"Multiply the exponent ${m}$ by $2$, then rewrite if needed so there is 1 digit before the comma."),
            RequiredASTForm.SCIENTIFIC_NOTATION,
        )


def distractors_list(*items: _Distractor) -> list[_Distractor]:
    return list(items)
