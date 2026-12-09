"""Standalone micro-generator for gr9_num_004: Prime Factorisation (Ladder Method), HCF and LCM."""

from __future__ import annotations

import math
import random
from typing import Any

from app.curriculum.loader import NodeRecord
from app.generators.base import (
    GeneratedProblemBundle,
    QuestionGenerator,
    SocraticStepServerOnly,
)
from app.generators.registry import register_node_generator
from app.generators.spec_engine import (
    format_prime_factorisation_ascii,
    format_prime_factorisation_latex,
    load_node_spec,
    max_prime_factor,
    v2,
)
from app.notation.ast_forms import RequiredASTForm
from generators.grade9._common import (
    build_mc_options,
    build_spec_bundle,
    build_worked_example_from_steps,
    make_rng,
    render_spec_templates,
    select_tier_and_task,
)

NODE_ID = "gr9_num_004"

_RULE_SUMMARY = (
    "**Prime Factorisation (Ladder Method), HCF and LCM:**\n"
    "Divide repeatedly by the smallest prime ($2, 3, 5, 7, 11, 13, \\dots$) until you reach $1$, then write repeated primes with exponents.\n"
    "**HCF Rule:** Common prime factors only, with the smallest power.\n"
    "**LCM Rule:** All unique prime factors from every number, with the highest powers."
)


def _precompute_prime_exp_tuples() -> list[tuple[int, int, int, int, int]]:
    out = []
    for e2 in range(1, 4):
        for e3 in range(0, 3):
            for e5 in range(0, 3):
                for e7 in range(0, 2):
                    n = (2**e2) * (3**e3) * (5**e5) * (7**e7)
                    if 24 <= n <= 360 and (e2 + e3 + e5 + e7) >= 3:
                        out.append((e2, e3, e5, e7, n))
    return out


def _prime_factorisation_latex_any(n: int) -> str:
    """Return SA CAPS exponential prime factorisation LaTeX for any integer n >= 2."""
    rem = abs(int(n))
    if rem <= 1:
        return str(rem)
    parts: list[str] = []
    p = 2
    while p * p <= rem:
        exp = 0
        while rem % p == 0:
            exp += 1
            rem //= p
        if exp == 1:
            parts.append(str(p))
        elif exp > 1:
            parts.append(f"{p}^{{{exp}}}")
        p += 1 if p == 2 else 2
    if rem > 1:
        parts.append(str(rem))
    return r" \times ".join(parts)


def _format_sa_int_latex(value: int) -> str:
    """Format integers >= 1 000 with SA CAPS space thousands separators (\\ ) for LaTeX."""
    sign = "-" if value < 0 else ""
    mag = abs(int(value))
    if mag < 1000:
        return f"{sign}{mag}"
    return f"{sign}{mag:,}".replace(",", r"\ ")


def _precompute_hcf3_triples() -> list[tuple[int, int, int]]:
    """Precompute balanced 3-number HCF triples across diverse HCF values (preventing '5' dominance)."""
    out: list[tuple[int, int, int]] = []
    target_hcfs = (2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 14, 15, 18, 20, 21, 24, 25, 30)
    rng_init = random.Random(f"{NODE_ID}:hcf3_pool_init")
    for g in target_hcfs:
        multiples = [
            x
            for x in range(max(12, g), 181, g)
            if max_prime_factor(x) <= 7
        ]
        cands = [
            (a, b, c)
            for i, a in enumerate(multiples)
            for j, b in enumerate(multiples)
            if j > i
            for k, c in enumerate(multiples)
            if k > j and math.gcd(a, b, c) == g
        ]
        rng_init.shuffle(cands)
        out.extend(cands[:12])
    return out


_PRIME_EXP_TUPLES = _precompute_prime_exp_tuples()
_HCF2_NUMS = [x for x in range(12, 121) if max_prime_factor(x) <= 7]
_HCF2_PAIRS = [
    (a, b)
    for i, a in enumerate(_HCF2_NUMS)
    for j, b in enumerate(_HCF2_NUMS)
    if j > i and math.gcd(a, b) > 1
]
_LCM2_NUMS = [x for x in range(10, 61) if max_prime_factor(x) <= 5]
_LCM2_PAIRS = [
    (a, b)
    for i, a in enumerate(_LCM2_NUMS)
    for j, b in enumerate(_LCM2_NUMS)
    if j > i and math.lcm(a, b) <= 240
]
_HCF3_TRIPLES = _precompute_hcf3_triples()
_LCM3_NUMS = [x for x in range(6, 61) if max_prime_factor(x) <= 5]
_LCM3_TRIPLES = [
    (a, b, c)
    for i, a in enumerate(_LCM3_NUMS)
    for j, b in enumerate(_LCM3_NUMS)
    if j > i
    for k, c in enumerate(_LCM3_NUMS)
    if k > j and math.lcm(a, b, c) <= 360
]
_ASYM_A = [x for x in range(12, 136, 3) if x % 3 == 0 and max_prime_factor(x) <= 5]
_ASYM_B = [x for x in range(8, 129, 4) if x % 3 != 0 and max_prime_factor(x) <= 5]
_ASYM_PAIRS = [(a, b) for a in _ASYM_A for b in _ASYM_B if a != b and v2(b) > v2(a)]
_SINGLE_COMMON_TUPLES = [
    (p, q1, q2, e1, e2)
    for p in (2, 3, 5, 7, 11)
    for q1 in (2, 3, 5, 7)
    for q2 in (2, 3, 5, 7)
    if q1 != q2 and p != q1 and p != q2
    for e1 in (1, 2)
    for e2 in (2, 3)
]
_LARGER_PRIME_TRIPLES = [
    (p1, p2, p3)
    for p1 in (2, 3, 5)
    for p2 in (3, 5, 7)
    for p3 in (11, 13, 17, 19)
    if p1 < p2 < p3
]


def _pick_seeded(pool: list[Any], rng: random.Random, cognitive_level: int | None, seed: int | None, tag: str) -> Any:
    if seed is None or cognitive_level is None:
        return rng.choice(pool)
    shuffled = list(pool)
    random.Random(f"{NODE_ID}:kp{cognitive_level}:{tag}").shuffle(shuffled)
    return shuffled[(seed - 1) % len(shuffled)]


def _canonical_answer_key(task_id: str, params: dict[str, Any]) -> str:
    if task_id == "prime_factorise_exponential":
        return str(params["expected_ascii"])
    if task_id == "prime_factorise_with_larger_primes":
        return f"{params['p1']} * {params['p2']} * {params['p3']}"
    if task_id in ("hcf_two_numbers", "hcf_three_numbers"):
        return str(params["hcf"])
    if task_id == "hcf_single_common_prime":
        return str(params["p_common"])
    return str(params["lcm_val"])


def _sample_task_params(
    task_id: str,
    rng: random.Random,
    *,
    cognitive_level: int | None = None,
    seed: int | None = None,
) -> dict[str, Any]:
    if task_id == "prime_factorise_exponential":
        e2, e3, e5, e7, n = _pick_seeded(_PRIME_EXP_TUPLES, rng, cognitive_level, seed, task_id)
        return {
            "e2": e2,
            "e3": e3,
            "e5": e5,
            "e7": e7,
            "n": n,
            "expected_factorisation": format_prime_factorisation_latex(e2, e3, e5, e7),
            "expected_ascii": format_prime_factorisation_ascii(e2, e3, e5, e7),
        }

    if task_id == "hcf_two_numbers":
        a, b = _pick_seeded(_HCF2_PAIRS, rng, cognitive_level, seed, task_id)
        return {"a": a, "b": b, "hcf": math.gcd(a, b)}

    if task_id == "lcm_two_numbers":
        a, b = _pick_seeded(_LCM2_PAIRS, rng, cognitive_level, seed, task_id)
        return {"a": a, "b": b, "lcm_val": math.lcm(a, b)}

    if task_id == "hcf_three_numbers":
        a, b, c = _pick_seeded(_HCF3_TRIPLES, rng, cognitive_level, seed, task_id)
        return {
            "a": a,
            "b": b,
            "c": c,
            "a_pf": _prime_factorisation_latex_any(a),
            "b_pf": _prime_factorisation_latex_any(b),
            "c_pf": _prime_factorisation_latex_any(c),
            "hcf": math.gcd(a, b, c),
        }

    if task_id == "lcm_three_numbers":
        a, b, c = _pick_seeded(_LCM3_TRIPLES, rng, cognitive_level, seed, task_id)
        return {
            "a": a,
            "b": b,
            "c": c,
            "a_pf": _prime_factorisation_latex_any(a),
            "b_pf": _prime_factorisation_latex_any(b),
            "c_pf": _prime_factorisation_latex_any(c),
            "lcm_val": math.lcm(a, b, c),
        }

    if task_id == "lcm_asymmetric_unique_factors":
        a, b = _pick_seeded(_ASYM_PAIRS, rng, cognitive_level, seed, task_id)
        return {"a": a, "b": b, "lcm_val": math.lcm(a, b)}

    if task_id == "hcf_single_common_prime":
        p_common, q1, q2, e1, e2 = _pick_seeded(_SINGLE_COMMON_TUPLES, rng, cognitive_level, seed, task_id)
        a = p_common * (q1**e1)
        b = p_common * (q2**e2)
        return {"p_common": p_common, "q1": q1, "q2": q2, "e1": e1, "e2": e2, "a": a, "b": b}

    if task_id == "prime_factorise_with_larger_primes":
        p1, p2, p3 = _pick_seeded(_LARGER_PRIME_TRIPLES, rng, cognitive_level, seed, task_id)
        return {"p1": p1, "p2": p2, "p3": p3, "n": p1 * p2 * p3}

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _unique_int_distractors(target: int, candidates: list[int]) -> list[str]:
    out: list[str] = []
    seen = {target}
    for c in candidates:
        if c > 0 and c not in seen:
            seen.add(c)
            out.append(_format_sa_int_latex(c))
    offset = 1
    while len(out) < 3:
        cand = target + offset
        if cand not in seen:
            seen.add(cand)
            out.append(_format_sa_int_latex(cand))
        offset += 1
    return out


_STEP_LABELS_BY_TASK: dict[str, list[str]] = {
    "prime_factorise_exponential": [
        "Divide repeatedly by primes (Ladder Method)",
        "Group repeated primes with exponents",
        "Write prime factorisation",
    ],
    "hcf_two_numbers": [
        "Prime factorise both numbers",
        "Select common primes with smallest powers",
        "Multiply for HCF",
    ],
    "lcm_two_numbers": [
        "Prime factorise both numbers",
        "Select all unique primes with highest powers",
        "Multiply for LCM",
    ],
    "hcf_three_numbers": [
        "Set up Ladder Method",
        "Factorise first number",
        "Factorise second number",
        "Factorise third number",
        "Select common primes with smallest power",
        "Multiply for HCF",
    ],
    "lcm_three_numbers": [
        "Set up Ladder Method",
        "Factorise first number",
        "Factorise second number",
        "Factorise third number",
        "Select all unique primes with highest powers",
        "Multiply for LCM",
    ],
    "lcm_asymmetric_unique_factors": [
        "Prime factorise both numbers",
        "Include every unique prime with highest power",
        "Multiply for LCM",
    ],
    "hcf_single_common_prime": [
        "Prime factorise both numbers",
        "Identify single common prime factor",
        "State HCF",
    ],
    "prime_factorise_with_larger_primes": [
        "Divide by prime factors in order",
        "Write prime factorisation",
    ],
}


@register_node_generator(NODE_ID)
class PrimeFactorisationHcfLcmGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_num_004 matching blueprints/gr9_num_004/spec.json."""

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
        active_ans_key = _canonical_answer_key(task_id, params)

        twin_params = _sample_task_params(task_id, make_rng(NODE_ID, cognitive_level, seed, salt=541))
        twin_prompt, twin_target, twin_steps, _ = render_spec_templates(task, twin_params)
        for retry in range(1, 60):
            if twin_prompt != prompt_sa and _canonical_answer_key(task_id, twin_params) != active_ans_key:
                break
            twin_params = _sample_task_params(task_id, make_rng(NODE_ID, cognitive_level, seed, salt=541 + retry))
            twin_prompt, twin_target, twin_steps, _ = render_spec_templates(task, twin_params)

        misconceptions: dict[str, str] = {}
        expect_integer = False
        required_form = RequiredASTForm.ANY_EQUIVALENT

        if task_id == "prime_factorise_exponential":
            required_form = RequiredASTForm.PRIME_FACTORISATION
            e2, e3, e5, e7, n = params["e2"], params["e3"], params["e5"], params["e7"], params["n"]
            canonical_ascii = params["expected_ascii"]
            target_list = [canonical_ascii]
            correct_latex = params["expected_factorisation"]
            # Distractors: wrong exponents, composite factor
            d1 = format_prime_factorisation_latex(e2 + 1, e3, e5, e7)
            d2 = format_prime_factorisation_latex(max(0, e2 - 1), e3 + 1, e5, e7)
            d3 = rf"1 \times {correct_latex}"
            d4 = format_prime_factorisation_latex(e2, e3, e5 + 1, e7)
            mc_options, correct_opt = build_mc_options(correct_latex, [d1, d2, d3, d4], rng, wrap_math=True)
            # Misconception keys that do NOT symbolically equal n (so they never collide with canonical)
            wrong_val_1 = str(n * 2)
            wrong_val_2 = str(max(1, n // 2))
            misconceptions[wrong_val_1] = (
                "Check the exponent of $2$ in your Ladder Method division — your product is double the original number."
            )
            misconceptions[wrong_val_2] = (
                "You missed a factor of $2$ in the Ladder Method — multiply your prime powers back together to check."
            )
            twin_faded = f"${twin_params['n']} = \\square$"
            twin_ans = twin_params["expected_ascii"]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Start the Ladder Method by dividing ${n}$ by $2$ repeatedly. What is ${n} \\div 2$?",
                    expected_sub_answer_exprs=[str(n // 2)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Continue dividing by primes ($2, 3, 5, 7$) until $1$, then write ${n}$ in exponential form.",
                    expected_sub_answer_exprs=[canonical_ascii],
                ),
            ]
            # Avoid Socratic collision with misconceptions
            if str(n // 2) in misconceptions:
                del misconceptions[str(n // 2)]
                misconceptions[str(n * 3)] = (
                    "Check each prime factor exponent carefully — multiply all prime powers together to confirm they equal the starting number."
                )

        elif task_id == "prime_factorise_with_larger_primes":
            required_form = RequiredASTForm.PRIME_FACTORISATION
            p1, p2, p3, n = params["p1"], params["p2"], params["p3"], params["n"]
            canonical_ascii = f"{p1} * {p2} * {p3}"
            target_list = [canonical_ascii]
            correct_latex = rf"{p1} \times {p2} \times {p3}"
            d1 = rf"{p1 * p2} \times {p3}"
            d2 = rf"{p1} \times {p2 * p3}"
            d3 = rf"1 \times {p1} \times {p2} \times {p3}"
            mc_options, correct_opt = build_mc_options(correct_latex, [d1, d2, d3], rng, wrap_math=True)
            misconceptions[str(p1 * p2 + p3)] = (
                "Multiply the prime factors together rather than adding them."
            )
            misconceptions[str(n * p1)] = (
                "In prime factorisation, every base must be a prime number ($2, 3, 5, 7, 11, 13, \\dots$) and their product must equal the starting number."
            )
            twin_faded = f"${twin_params['n']} = \\square$"
            twin_ans = f"{twin_params['p1']} * {twin_params['p2']} * {twin_params['p3']}"
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Divide ${n}$ by its smallest prime factor ${p1}$. What quotient remains?",
                    expected_sub_answer_exprs=[str(p2 * p3)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Now factorise ${p2 * p3}$ into two primes and write the full product of all three primes.",
                    expected_sub_answer_exprs=[canonical_ascii],
                ),
            ]

        elif task_id in ("hcf_two_numbers", "hcf_single_common_prime"):
            expect_integer = True
            a, b = params["a"], params["b"]
            hcf = params.get("hcf", params.get("p_common"))
            lcm_ab = math.lcm(a, b)
            distractors = _unique_int_distractors(hcf, [lcm_ab, hcf * 2, max(1, hcf // 2), min(a, b)])
            mc_options, correct_opt = build_mc_options(_format_sa_int_latex(hcf), distractors, rng, wrap_math=True)
            misconceptions[str(lcm_ab)] = (
                "Check which one was asked! HCF uses 'Common factors, smallest power' (at most the smallest given number). "
                "LCM uses 'All unique factors, highest powers' (at least the largest given number)."
            )
            wrong_double = str(hcf * 2) if hcf * 2 != lcm_ab else str(hcf + 1)
            misconceptions[wrong_double] = (
                f"Check the smallest exponent of each common prime factor shared by both ${a}$ and ${b}$."
            )
            twin_faded = r"$\text{HCF} = \square$"
            twin_ans = str(twin_params.get("hcf", twin_params.get("p_common")))
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Prime factorise ${a}$ and ${b}$ using the Ladder Method. Which prime bases appear in both?",
                    expected_sub_answer_exprs=[str(hcf)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Multiply the common prime factors using their smallest powers to get the HCF.",
                    expected_sub_answer_exprs=[str(hcf)],
                ),
            ]

        elif task_id == "hcf_three_numbers":
            expect_integer = True
            a, b, c, hcf = params["a"], params["b"], params["c"], params["hcf"]
            lcm_abc = math.lcm(a, b, c)
            pair_gcd = max(math.gcd(a, b), math.gcd(b, c), math.gcd(a, c))
            distractors = _unique_int_distractors(hcf, [lcm_abc, pair_gcd, hcf * 2, hcf * 3])
            mc_options, correct_opt = build_mc_options(_format_sa_int_latex(hcf), distractors, rng, wrap_math=True)
            misconceptions[str(lcm_abc)] = (
                "Check which one was asked! HCF uses 'Common factors, smallest power' across all three numbers, not the LCM."
            )
            wrong_2 = str(pair_gcd if pair_gcd != hcf and pair_gcd != lcm_abc else hcf * 2)
            misconceptions[wrong_2] = (
                "A prime factor only belongs in the HCF if it divides all three numbers — check all three factorisations."
            )
            twin_faded = r"$\text{HCF} = \square$"
            twin_ans = str(twin_params["hcf"])
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Start by finding the HCF of the first two numbers ${a}$ and ${b}$.",
                    expected_sub_answer_exprs=[str(math.gcd(a, b))],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Now find the HCF of that result with ${c}$ to get the final HCF.",
                    expected_sub_answer_exprs=[str(hcf)],
                ),
            ]
            # Avoid Socratic sub-step collision with misconceptions
            if str(math.gcd(a, b)) in misconceptions:
                del misconceptions[str(math.gcd(a, b))]
                misconceptions[str(hcf * 3 if hcf * 3 != lcm_abc else hcf + 5)] = (
                    "Check that your HCF divides all three numbers evenly without a remainder."
                )

        elif task_id in ("lcm_two_numbers", "lcm_asymmetric_unique_factors"):
            expect_integer = True
            a, b, lcm_val = params["a"], params["b"], params["lcm_val"]
            hcf_ab = math.gcd(a, b)
            prod_ab = a * b
            dropped_factor = max(1, lcm_val // 3) if lcm_val % 3 == 0 else max(1, lcm_val // 2)
            distractors = _unique_int_distractors(lcm_val, [hcf_ab, dropped_factor, prod_ab, lcm_val * 2])
            mc_options, correct_opt = build_mc_options(_format_sa_int_latex(lcm_val), distractors, rng, wrap_math=True)
            misconceptions[str(hcf_ab)] = (
                "Check which one was asked! LCM uses 'All unique factors, highest powers' (at least the largest given number), not the HCF."
            )
            trap_drop_candidates = [dropped_factor, max(a, b), min(a, b), lcm_val * 2, lcm_val + hcf_ab]
            trap_drop = str(
                next(c for c in trap_drop_candidates if c > 0 and c != lcm_val and c != hcf_ab)
            )
            misconceptions[trap_drop] = (
                "Remember the LCM rule: 'All unique factors, highest powers'. You must include prime factors that appear in only one number and take the highest exponent of every prime."
            )
            twin_faded = r"$\text{LCM} = \square$"
            twin_ans = str(twin_params["lcm_val"])
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Write ${a}$ and ${b}$ as products of prime factors. List every unique prime base with its highest power.",
                    expected_sub_answer_exprs=[str(lcm_val)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Multiply all those highest prime powers together to calculate the LCM.",
                    expected_sub_answer_exprs=[str(lcm_val)],
                ),
            ]

        elif task_id == "lcm_three_numbers":
            expect_integer = True
            a, b, c, lcm_val = params["a"], params["b"], params["c"], params["lcm_val"]
            hcf_abc = math.gcd(a, b, c)
            dropped = max(1, lcm_val // 2)
            distractors = _unique_int_distractors(lcm_val, [hcf_abc, dropped, lcm_val * 2, max(a, b, c)])
            mc_options, correct_opt = build_mc_options(_format_sa_int_latex(lcm_val), distractors, rng, wrap_math=True)
            misconceptions[str(hcf_abc)] = (
                "Check which one was asked! LCM uses 'All unique factors, highest powers', not the HCF."
            )
            trap_drop = str(dropped if dropped != lcm_val and dropped != hcf_abc else max(a, b, c))
            misconceptions[trap_drop] = (
                "Remember the LCM rule: 'All unique factors, highest powers' across all three numbers."
            )
            twin_faded = r"$\text{LCM} = \square$"
            twin_ans = str(twin_params["lcm_val"])
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"First find the LCM of ${a}$ and ${b}$.",
                    expected_sub_answer_exprs=[str(math.lcm(a, b))],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Now combine that result with the prime factors of ${c}$ using highest powers.",
                    expected_sub_answer_exprs=[str(lcm_val)],
                ),
            ]
            if str(math.lcm(a, b)) in misconceptions:
                del misconceptions[str(math.lcm(a, b))]
                misconceptions[str(lcm_val * 2)] = (
                    "Only take the highest exponent of each prime once — do not multiply repeated primes from separate numbers together."
                )
        else:
            raise ValueError(f"Unhandled task_id '{task_id}'")

        # Defensive cleanup: zero collisions between misconceptions, canonical answer, and Socratic sub-answers
        forbidden_keys = set(target_list)
        for step in socratic_steps:
            forbidden_keys.update(step.expected_sub_answer_exprs)
        for fk in list(forbidden_keys):
            misconceptions.pop(fk, None)
        filler_idx = 1
        while len(misconceptions) < 2:
            cand = str(1000 + filler_idx)
            filler_idx += 1
            if cand not in forbidden_keys and cand not in misconceptions:
                misconceptions[cand] = (
                    "Check your Ladder Method prime factorisation and verify the HCF ('common, smallest') vs LCM ('all unique, highest') rule."
                )

        worked_example = build_worked_example_from_steps(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=twin_prompt,
            solution_steps=twin_steps,
            faded_step_prompt_latex=twin_faded,
            faded_step_canonical_answer=twin_ans,
            notebook_title=spec["title"],
            step_labels=_STEP_LABELS_BY_TASK[task_id],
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
