"""Standalone micro-generator for gr9_rat_004: Indirect (Inverse) Proportion and the Constant Product."""

from __future__ import annotations

import random
from decimal import Decimal, ROUND_HALF_UP
from typing import Any

from app.curriculum.loader import NodeRecord
from app.generators.base import (
    GeneratedProblemBundle,
    QuestionGenerator,
    SocraticStepServerOnly,
)
from app.generators.registry import register_node_generator
from app.generators.spec_engine import format_sa_decimal, load_node_spec, round_half_up
from generators.grade9._common import (
    build_mc_options,
    build_spec_bundle,
    build_worked_example_from_steps,
    make_rng,
    render_spec_templates,
    select_tier_and_task,
)

NODE_ID = "gr9_rat_004"

_RULE_SUMMARY = (
    "**Indirect (Inverse) Proportion & Constant Product:** As one quantity increases, the other decreases so their product stays constant: $k = x \\times y$.\n"
    "Use the constant-product equation $x_1 y_1 = x_2 y_2$ (never cross-multiply like direct proportion).\n"
    "The graph of an indirect proportion is a curved graph called a **hyperbola**."
)

_TABLE_PAIRS = [
    (x1, y1)
    for x1 in (2, 3, 4, 5, 6, 7, 8, 9)
    for y1 in (12, 16, 20, 24, 28, 32, 36, 40, 44, 48)
    if (x1 * y1) % (x1 * 4) == 0
    and not ({4, 8, 12}.issubset({x1, y1, x1 * 2, x1 * 4}))
]

_WORKER_COMBOS = [
    (w1, d1, w2)
    for w1 in range(4, 21, 2)
    for d1 in range(15, 61, 5)
    for w2 in range(10, 41, 5)
    if w1 != w2 and (w1 * d1) % w2 == 0 and (w1, d1, w2) != (15, 60, 25)
]


def _format_exact_sa(val: Decimal) -> str:
    """Format a Decimal with SA decimal comma, stripping insignificant trailing fractional zeros."""
    normalized = val.normalize()
    if normalized == normalized.to_integral_value():
        return str(int(normalized))
    return format(normalized, "f").replace(".", ",")


_SPEED_TIME_COMBOS = [
    (s1, t1, s2)
    for s1 in (60, 75, 80, 90, 100, 120)
    for t1 in (1.5, 2.5, 3.5, 4.5, 5.5)
    for s2 in (60, 75, 80, 90, 100, 120)
    if s1 != s2
    and (Decimal(s1) * Decimal(str(t1)) * Decimal(1000)) % Decimal(s2) == 0
    and not ({s1, s2} == {80, 90} and t1 == 4.5)
]

_PRESSURE_COMBOS = [
    (v1, p1, v2)
    for v1 in (0.3, 0.4, 0.5, 0.6, 0.8, 0.9)
    for p1 in (180, 200, 240, 280, 300, 320, 360, 400)
    for v2 in (1.2, 1.5, 1.6, 1.8, 2.0, 2.4, 3.0)
    if v1 < v2
    and int(round_half_up(v1 * p1 * 10)) % int(round_half_up(v2 * 10)) == 0
    and (v1, p1, v2) != (0.4, 300, 1.6)
]

_SHUFFLED_POOL_CACHE: dict[tuple[str, int], list[Any]] = {}


def _pick_seeded(
    pool: list[Any],
    pool_name: str,
    rng: random.Random,
    *,
    cognitive_level: int | None = None,
    seed: int | None = None,
) -> Any:
    if seed is None or cognitive_level is None:
        return rng.choice(pool)
    cache_key = (pool_name, cognitive_level)
    ordered = _SHUFFLED_POOL_CACHE.get(cache_key)
    if ordered is None:
        ordered = list(pool)
        random.Random(f"{NODE_ID}:pool:{pool_name}:kp{cognitive_level}").shuffle(ordered)
        _SHUFFLED_POOL_CACHE[cache_key] = ordered
    return ordered[(seed - 1) % len(ordered)]


def _sample_task_params(
    task_id: str,
    rng: random.Random,
    *,
    cognitive_level: int | None = None,
    seed: int | None = None,
) -> dict[str, Any]:
    if task_id == "indirect_prop_table_k_and_missing":
        x1, y1 = _pick_seeded(
            _TABLE_PAIRS,
            "table",
            rng,
            cognitive_level=cognitive_level,
            seed=seed,
        )
        k = x1 * y1
        x2 = x1 * 2
        x3 = x1 * 4
        return {
            "x1": x1,
            "y1": y1,
            "k": k,
            "x2": x2,
            "x3": x3,
            "a": k // x2,
            "b": k // x3,
        }

    if task_id == "indirect_prop_workers_and_days":
        w1, d1, w2 = _pick_seeded(
            _WORKER_COMBOS,
            "workers",
            rng,
            cognitive_level=cognitive_level,
            seed=seed,
        )
        k = w1 * d1
        return {"w1": w1, "d1": d1, "w2": w2, "k": k, "d2": k // w2}

    if task_id == "indirect_prop_speed_and_decimal_time":
        s1, t1, s2 = _pick_seeded(
            _SPEED_TIME_COMBOS,
            "speed_time",
            rng,
            cognitive_level=cognitive_level,
            seed=seed,
        )
        t1_dec = Decimal(str(t1))
        t1_sa = format_sa_decimal(t1, 1)
        dist_dec = Decimal(s1) * t1_dec
        dist: int | float = (
            int(dist_dec) if dist_dec == dist_dec.to_integral_value() else float(dist_dec)
        )
        dist_sa = _format_exact_sa(dist_dec)
        t2_exact = dist_dec / Decimal(s2)
        t2_rounded = t2_exact.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        t2 = float(t2_rounded)
        t2_sa = _format_exact_sa(t2_rounded)
        return {
            "s1": s1,
            "t1": t1,
            "t1_sa": t1_sa,
            "dist": dist,
            "dist_sa": dist_sa,
            "s2": s2,
            "t2": t2,
            "t2_sa": t2_sa,
        }

    if task_id == "indirect_prop_decimal_pressure_and_graph":
        v1, p1, v2 = _pick_seeded(
            _PRESSURE_COMBOS,
            "pressure",
            rng,
            cognitive_level=cognitive_level,
            seed=seed,
        )
        v1_sa = format_sa_decimal(v1, 1)
        v2_sa = format_sa_decimal(v2, 1)
        k = int(round_half_up(v1 * p1))
        p2 = round_half_up(k / v2, 2)
        p2_sa = format_sa_decimal(p2, 2).rstrip("0").rstrip(",")
        return {
            "v1": v1,
            "p1": p1,
            "v2": v2,
            "v1_sa": v1_sa,
            "v2_sa": v2_sa,
            "k": k,
            "p2": p2,
            "p2_sa": p2_sa,
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _norm_ans(val: str) -> str:
    return val.replace("{,}", ",").replace(" ", "").strip().lower()


def _faded_ans_for_task(task_id: str, p: dict[str, Any]) -> str:
    if task_id == "indirect_prop_table_k_and_missing":
        return str(p["b"])
    if task_id == "indirect_prop_workers_and_days":
        return str(p["d2"])
    if task_id == "indirect_prop_speed_and_decimal_time":
        return str(p["t2_sa"])
    if task_id == "indirect_prop_decimal_pressure_and_graph":
        return str(p["p2_sa"])
    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _prompt_with_variety(
    task_id: str,
    base_prompt: str,
    params: dict[str, Any],
    seed: int | None,
) -> str:
    """Provide two clear SA Grade 9 phrasings on single-task tiers (KP2 & KP3)."""
    if (seed or 0) % 2 != 0:
        return base_prompt
    if task_id == "indirect_prop_speed_and_decimal_time":
        return (
            f"A coach completes a route in ${params['t1_sa']}\\text{{ hours}}$ at an average speed of "
            f"${params['s1']}\\text{{ km/h}}$. "
            "(a) Determine the constant product (the total distance in $\\text{km}$). "
            f"(b) Calculate the journey time in hours if the average speed changes to ${params['s2']}\\text{{ km/h}}$."
        )
    if task_id == "indirect_prop_decimal_pressure_and_graph":
        return (
            "At constant temperature, the volume ($\\text{m}^3$) and pressure ($\\text{kPa}$) of a gas are in indirect proportion. "
            f"A volume of ${params['v1_sa']}\\text{{ m}}^3$ corresponds to a pressure of ${params['p1']}\\text{{ kPa}}$. "
            "(a) Determine the constant product $k$. "
            f"(b) Find the pressure in $\\text{{kPa}}$ when the volume changes to ${params['v2_sa']}\\text{{ m}}^3$. "
            "(c) Identify the shape of the graph for this relationship."
        )
    return base_prompt


@register_node_generator(NODE_ID)
class IndirectProportionGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_rat_004 matching blueprints/gr9_rat_004/spec.json."""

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
        prompt_sa = _prompt_with_variety(task_id, prompt_sa, params, seed)
        active_joined_norm = _norm_ans("; ".join(target_list))
        active_parts_norm = {_norm_ans(t) for t in target_list}

        twin_params = _sample_task_params(task_id, make_rng(NODE_ID, cognitive_level, seed, salt=601))
        twin_prompt, twin_target, twin_steps, _ = render_spec_templates(task, twin_params)
        twin_prompt = _prompt_with_variety(task_id, twin_prompt, twin_params, seed)
        for retry in range(1, 60):
            cand_faded_norm = _norm_ans(_faded_ans_for_task(task_id, twin_params))
            if (
                twin_prompt != prompt_sa
                and twin_target != target_list
                and cand_faded_norm != active_joined_norm
                and cand_faded_norm not in active_parts_norm
            ):
                break
            twin_params = _sample_task_params(task_id, make_rng(NODE_ID, cognitive_level, seed, salt=601 + retry))
            twin_prompt, twin_target, twin_steps, _ = render_spec_templates(task, twin_params)
            twin_prompt = _prompt_with_variety(task_id, twin_prompt, twin_params, seed)

        misconceptions: dict[str, str] = {}
        part_modes: list[str] | None = None

        if task_id == "indirect_prop_table_k_and_missing":
            k, a, b, x1, y1, x2, x3 = (
                params["k"],
                params["a"],
                params["b"],
                params["x1"],
                params["y1"],
                params["x2"],
                params["x3"],
            )
            canonical_joined = f"{k}; {a}; {b}"
            k_quot = format_sa_decimal(y1 / x1, 2).rstrip("0").rstrip(",")
            w_quot = f"{k_quot}; {y1 * 2}; {y1 * 4}"
            w_dir = f"{k}; {y1 * 2}; {y1 * 4}"
            w_swap = f"{k}; {b}; {a}"
            mc_options, correct_opt = build_mc_options(canonical_joined, [w_quot, w_dir, w_swap], rng)
            misconceptions[w_quot] = (
                "Remember the difference between direct and indirect proportion: $k = \\dfrac{y}{x}$ is for direct proportion, "
                "whereas indirect proportion has a constant product $k = x \\times y$."
            )
            misconceptions[w_dir] = (
                "In indirect proportion, when $x$ doubles, $y$ must halve (not double) so that $x \\times y$ stays constant."
            )
            twin_we_steps = twin_steps
            twin_step_labels = [
                "Part (a) — Constant product formula",
                "Substitute known pair",
                "Evaluate constant product k",
                "Part (b) — Constant product for a",
                "Divide k by x",
                "Evaluate value of a",
                "Part (c) — Constant product for b",
                "Divide k by x",
            ]
            twin_faded = r"$b = \square$"
            twin_ans = str(twin_params["b"])
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"First calculate the constant product $k = x \\times y = {x1} \\times {y1}$.",
                    expected_sub_answer_exprs=[str(k)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Now divide $k = {k}$ by ${x2}$ and by ${x3}$ to find the missing $y$ values.",
                    expected_sub_answer_exprs=[canonical_joined],
                ),
            ]

        elif task_id == "indirect_prop_workers_and_days":
            w1, d1, w2, k, d2 = params["w1"], params["d1"], params["w2"], params["k"], params["d2"]
            canonical_str = str(d2)
            direct_wrong = format_sa_decimal(round_half_up((w2 * d1) / w1, 2), 2).rstrip("0").rstrip(",")
            w_add = str(d1 + abs(w2 - w1))
            w_double = str(d2 * 2)
            w_half = str(max(1, d2 // 2))
            w_plus = str(d2 + 5)
            w_plus10 = str(d2 + 10)
            mc_options, correct_opt = build_mc_options(
                canonical_str,
                [direct_wrong, w_add, w_double, w_half, w_plus, w_plus10],
                rng,
                wrap_math=True,
            )
            if direct_wrong != canonical_str:
                misconceptions[direct_wrong] = (
                    "Wait! Check the direction of change: when one quantity increases here, the other must decrease. "
                    "Do not cross-multiply as in direct proportion; use the constant product $x_1 y_1 = x_2 y_2$."
                )
            add_key = w_add if w_add != canonical_str else w_plus
            misconceptions[add_key] = (
                "Use the constant product $x_1 y_1 = x_2 y_2$ rather than adding or subtracting the difference in workers."
            )
            twin_we_steps = twin_steps
            twin_step_labels = [
                "Identify indirect proportion",
                "Substitute into constant product",
                "Multiply worker-days",
                "Divide by new workers",
            ]
            twin_faded = r"$\text{Days} = \square$"
            twin_ans = str(twin_params["d2"])
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Find the constant worker-days product $k = {w1} \\times {d1}$.",
                    expected_sub_answer_exprs=[str(k)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Now divide ${k}$ by ${w2}$ workers to find how many days it takes.",
                    expected_sub_answer_exprs=[canonical_str],
                ),
            ]

        elif task_id == "indirect_prop_speed_and_decimal_time":
            s1, t1, t1_sa, dist, dist_sa, s2, t2_sa = (
                params["s1"],
                params["t1"],
                params["t1_sa"],
                params["dist"],
                params["dist_sa"],
                params["s2"],
                params["t2_sa"],
            )
            canonical_joined = f"{dist_sa}; {t2_sa}"
            direct_t2_dec = (Decimal(s2) * Decimal(str(t1)) / Decimal(s1)).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP
            )
            direct_t2 = _format_exact_sa(direct_t2_dec)
            w_direct = f"{dist_sa}; {direct_t2}"
            quot_dec = (Decimal(s1) / Decimal(str(t1))).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP
            )
            w_quot = f"{format_sa_decimal(float(quot_dec), 2)}; {t2_sa}"
            inv_dec = (Decimal(s2) / Decimal(str(dist))).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP
            )
            w_inv = f"{dist_sa}; {format_sa_decimal(float(inv_dec), 2)}"
            mc_options, correct_opt = build_mc_options(canonical_joined, [w_direct, w_quot, w_inv], rng)
            misconceptions[w_direct] = (
                "Wait! Travelling faster takes less time, so speed and time are in indirect proportion. "
                "Use the constant product $x_1 y_1 = x_2 y_2$, not direct proportion."
            )
            misconceptions[w_quot] = (
                "Remember the constant product for indirect proportion is $k = x \\times y$ (speed multiplied by time), not speed divided by time."
            )
            t1_tex = twin_params["t1_sa"].replace(",", "{,}")
            dist_tex = twin_params["dist_sa"].replace(",", "{,}")
            t2_tex = twin_params["t2_sa"].replace(",", "{,}")
            twin_we_steps = [
                rf"(a) $k = {twin_params['s1']} \times {t1_tex}$",
                rf"$k = {dist_tex}\text{{ km}}$",
                rf"(b) ${twin_params['s2']} \times x = {dist_tex}$",
                rf"$\text{{Time (h)}} = \dfrac{{{dist_tex}}}{{{twin_params['s2']}}}$",
                rf"$\text{{Time (h)}} = {t2_tex}\text{{ hours}}$",
            ]
            twin_step_labels = [
                "Part (a) — Constant product (distance)",
                "Evaluate total distance",
                "Part (b) — Set up constant product",
                "Divide distance by new speed",
            ]
            twin_faded = r"$\text{Time (h)} = \square$"
            twin_ans = twin_params["t2_sa"]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Calculate the constant product (distance): ${s1} \\times {t1_sa}$.",
                    expected_sub_answer_exprs=[dist_sa],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Divide the total distance ${dist_sa}\\text{{ km}}$ by ${s2}\\text{{ km/h}}$ to find the new time.",
                    expected_sub_answer_exprs=[canonical_joined],
                ),
            ]

        elif task_id == "indirect_prop_decimal_pressure_and_graph":
            part_modes = ["numeric_rounded", "numeric_rounded", "symbolic_exact"]
            v1, p1, v2, v1_sa, v2_sa, k, p2_sa = (
                params["v1"],
                params["p1"],
                params["v2"],
                params["v1_sa"],
                params["v2_sa"],
                params["k"],
                params["p2_sa"],
            )
            canonical_joined = f"{k}; {p2_sa}; Hyperbola"
            w_graph = f"{k}; {p2_sa}; Straight line"
            w_direct = f"{k}; {format_sa_decimal(round_half_up((v2 * p1) / v1, 2), 2).rstrip('0').rstrip(',')}; Hyperbola"
            w_quot = f"{format_sa_decimal(round_half_up(p1 / v1, 2), 2).rstrip('0').rstrip(',')}; {p2_sa}; Hyperbola"
            mc_options, correct_opt = build_mc_options(canonical_joined, [w_graph, w_direct, w_quot], rng)
            misconceptions[w_graph] = (
                "A straight line is the graph of a direct proportion! An indirect (inverse) proportion forms a curved graph called a hyperbola."
            )
            misconceptions[w_direct] = (
                "Wait! When volume increases at constant temperature, pressure must decrease. Use $k = V_1 P_1 = V_2 P_2$."
            )
            misconceptions[w_quot] = (
                "Indirect proportion uses the constant product $k = x \\times y$, not the quotient $\\dfrac{y}{x}$."
            )
            v1_tex = twin_params["v1_sa"].replace(",", "{,}")
            v2_tex = twin_params["v2_sa"].replace(",", "{,}")
            p2_tex = twin_params["p2_sa"].replace(",", "{,}")
            twin_we_steps = [
                rf"(a) $k = {v1_tex} \times {twin_params['p1']}$",
                rf"$k = {twin_params['k']}$",
                r"(c) The graph of an indirect proportion is a hyperbola.",
                rf"(b) ${v2_tex} \times x = {twin_params['k']}$",
                rf"$\text{{Pressure (kPa)}} = \dfrac{{{twin_params['k']}}}{{{v2_tex}}}$",
                rf"$\text{{Pressure (kPa)}} = {p2_tex}\text{{ kPa}}$",
            ]
            twin_step_labels = [
                "Part (a) — Constant product formula",
                "Evaluate constant product k",
                "Part (c) — Identify indirect proportion graph",
                "Part (b) — Set up constant product",
                "Divide k by new volume",
            ]
            twin_faded = r"$\text{Pressure (kPa)} = \square$"
            twin_ans = twin_params["p2_sa"]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Multiply volume by pressure to get the constant product $k = {v1_sa} \\times {p1}$.",
                    expected_sub_answer_exprs=[str(k)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        f"Divide $k = {k}$ by ${v2_sa}$ for the new pressure, and name the curved graph of indirect proportion."
                    ),
                    expected_sub_answer_exprs=[canonical_joined],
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
            part_grading_modes=part_modes,
        )
