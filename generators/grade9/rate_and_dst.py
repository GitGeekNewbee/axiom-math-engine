"""Standalone micro-generator for gr9_rat_002: Rate and Speed-Distance-Time Calculations."""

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
from app.generators.spec_engine import format_sa_decimal, load_node_spec, round_half_up
from generators.grade9._common import (
    build_mc_options,
    build_spec_bundle,
    build_worked_example_from_steps,
    make_rng,
    render_spec_templates,
    select_tier_and_task,
)

NODE_ID = "gr9_rat_002"

_RULE_SUMMARY = (
    "**Rate and the $D$-$S$-$T$ Triangle:** Always write the formula first: $D = S \\times T$, $S = \\dfrac{D}{T}$, and $T = \\dfrac{D}{S}$.\n"
    "Convert units before substituting: divide minutes by $60$ to get hours, and divide millilitres by $1\\,000$ to get litres.\n"
    "To convert decimal hours into hours and minutes, keep the whole hours and multiply only the decimal fraction by $60$ (never $100$)."
)

_MIN_SPEED_PAIRS = [
    (m, s)
    for m in (12, 15, 18, 24, 30, 36, 42, 45, 48, 54)
    for s in range(50, 131, 5)
    if (s * m) % 60 == 0 and (m, s) != (36, 100)
]

_FIND_DIST_PAIRS = [
    (s, h)
    for s in range(55, 131, 5)
    for h in range(2, 8)
    if (s, h) != (100, 4)
]

_TRAIN_COMBOS = [
    (wh, rm, sp)
    for wh in range(2, 7)
    for rm in (15, 20, 30, 40, 45, 50)
    for sp in (60, 72, 80, 90, 96, 120)
    if (sp * (wh * 60 + rm)) % 60 == 0 and (wh, rm, sp) != (5, 50, 72)
]

_JUICE_COMBOS = [
    (vol_ml, ppl, tl)
    for vol_ml in (200, 250, 400, 500, 750)
    for ppl in range(20, 61, 2)
    if (ppl * vol_ml) % 1000 == 0
    for tl in (1.5, 2, 2.5, 3, 3.5, 4)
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
    if task_id == "dst_minutes_to_hours_speed":
        minutes, speed_kmh = _pick_seeded(
            _MIN_SPEED_PAIRS,
            "min_speed",
            rng,
            cognitive_level=cognitive_level,
            seed=seed,
        )
        hours_dec = round_half_up(minutes / 60, 2)
        hours_sa = format_sa_decimal(hours_dec, 2)
        distance = int(round_half_up(speed_kmh * (minutes / 60)))
        return {
            "minutes": minutes,
            "speed_kmh": speed_kmh,
            "hours_dec": hours_dec,
            "hours_sa": hours_sa,
            "distance": distance,
        }

    if task_id == "dst_find_distance":
        speed, hours = _pick_seeded(
            _FIND_DIST_PAIRS,
            "find_dist",
            rng,
            cognitive_level=cognitive_level,
            seed=seed,
        )
        return {"speed": speed, "hours": hours, "distance": speed * hours}

    if task_id == "dst_time_to_hours_and_minutes":
        whole_h, rem_min, speed = _pick_seeded(
            _TRAIN_COMBOS,
            "train",
            rng,
            cognitive_level=cognitive_level,
            seed=seed,
        )
        distance = int(round_half_up(speed * (whole_h + rem_min / 60)))
        time_dec_sa = format_sa_decimal(round_half_up(whole_h + rem_min / 60, 2), 2)
        return {
            "whole_h": whole_h,
            "rem_min": rem_min,
            "speed": speed,
            "distance": distance,
            "time_dec_sa": time_dec_sa,
        }

    if task_id == "unit_rate_ml_to_litres_and_bundle":
        vol_ml, price_per_l, target_litres = _pick_seeded(
            _JUICE_COMBOS,
            "juice",
            rng,
            cognitive_level=cognitive_level,
            seed=seed,
        )
        vol_l_sa = format_sa_decimal(vol_ml / 1000, 3).rstrip("0").rstrip(",")
        can_price = round_half_up(price_per_l * (vol_ml / 1000), 2)
        can_price_sa = format_sa_decimal(can_price, 2)
        price_per_l_sa = format_sa_decimal(price_per_l, 2)
        target_litres_sa = format_sa_decimal(target_litres, 1).replace(",0", "")
        bundle_price_sa = format_sa_decimal(round_half_up(price_per_l * target_litres, 2), 2)
        return {
            "vol_ml": vol_ml,
            "vol_l_sa": vol_l_sa,
            "price_per_l": price_per_l,
            "can_price": can_price,
            "can_price_sa": can_price_sa,
            "price_per_l_sa": price_per_l_sa,
            "target_litres": target_litres,
            "target_litres_sa": target_litres_sa,
            "bundle_price_sa": bundle_price_sa,
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _norm_ans(val: str) -> str:
    return val.replace("{,}", ",").replace(" ", "").strip().lower()


def _faded_ans_for_task(task_id: str, p: dict[str, Any]) -> str:
    if task_id == "dst_minutes_to_hours_speed":
        return str(p["speed_kmh"])
    if task_id == "dst_find_distance":
        return str(p["distance"])
    if task_id == "dst_time_to_hours_and_minutes":
        return str(p["rem_min"])
    if task_id == "unit_rate_ml_to_litres_and_bundle":
        return str(p["bundle_price_sa"])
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
    if task_id == "dst_time_to_hours_and_minutes":
        return (
            f"A non-stop train covers a distance of ${params['distance']}\\text{{ km}}$ at an average speed of "
            f"${params['speed']}\\text{{ km/h}}$. "
            "(a) Find the journey time in decimal hours (round to two decimal places if necessary). "
            "(b) Using the exact unrounded time from $\\dfrac{D}{S}$ (not the rounded value from part (a)), "
            "write the time as whole hours and remaining minutes."
        )
    if task_id == "unit_rate_ml_to_litres_and_bundle":
        return (
            f"A juice can holding ${params['vol_ml']}\\text{{ m}}\\ell$ sells for $\\text{{R}}{params['can_price_sa']}$. "
            f"(a) Express ${params['vol_ml']}\\text{{ m}}\\ell$ in litres. "
            "(b) Calculate the unit price for $1\\text{ litre}$ of juice in Rands. "
            f"(c) Find the total cost of ${params['target_litres_sa']}\\text{{ litres}}$ of juice at the same rate."
        )
    return base_prompt


@register_node_generator(NODE_ID)
class RateAndDstGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_rat_002 matching blueprints/gr9_rat_002/spec.json."""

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

        twin_params = _sample_task_params(task_id, make_rng(NODE_ID, cognitive_level, seed, salt=571))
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
            twin_params = _sample_task_params(task_id, make_rng(NODE_ID, cognitive_level, seed, salt=571 + retry))
            twin_prompt, twin_target, twin_steps, _ = render_spec_templates(task, twin_params)
            twin_prompt = _prompt_with_variety(task_id, twin_prompt, twin_params, seed)

        misconceptions: dict[str, str] = {}

        if task_id == "dst_minutes_to_hours_speed":
            h_sa, spd, dist, mins = (
                params["hours_sa"],
                params["speed_kmh"],
                params["distance"],
                params["minutes"],
            )
            canonical_joined = f"{h_sa}; {spd}"
            w_no_conv = f"{mins}; {format_sa_decimal(dist / mins, 2)}"
            w_inv = f"{h_sa}; {format_sa_decimal(params['hours_dec'] / dist, 2)}"
            w_div100 = f"{format_sa_decimal(mins / 100, 2)}; {format_sa_decimal(dist / (mins / 100), 2)}"
            mc_options, correct_opt = build_mc_options(canonical_joined, [w_no_conv, w_inv, w_div100], rng)
            misconceptions[w_no_conv] = (
                "Always convert your units before dividing! Divide minutes by $60$ to get hours before finding speed in $\\text{km/h}$."
            )
            misconceptions[w_inv] = (
                "Check the $D$-$S$-$T$ triangle! Distance ($D$) always goes on top: $S = \\dfrac{D}{T}$."
            )
            hours_tex = twin_params["hours_sa"].replace(",", "{,}")
            twin_we_steps = [
                rf"(a) $\text{{Time (in hours)}} = \dfrac{{{twin_params['minutes']}}}{{60}}$",
                rf"$\text{{Time (in hours)}} = {hours_tex}\text{{ h}}$",
                r"(b) $S = \dfrac{D}{T}$",
                rf"$\text{{Speed (km/h)}} = \dfrac{{{twin_params['distance']}}}{{{hours_tex}}}$",
                rf"$\text{{Speed (km/h)}} = {twin_params['speed_kmh']}\text{{ km/h}}$",
            ]
            twin_step_labels = [
                "Part (a) — Convert minutes to hours",
                "Evaluate time in hours",
                "Part (b) — Speed formula",
                "Substitute distance and time",
            ]
            twin_faded = r"$\text{Speed (km/h)} = \square$"
            twin_ans = str(twin_params["speed_kmh"])
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"First convert ${mins}\\text{{ minutes}}$ into hours by dividing by $60$.",
                    expected_sub_answer_exprs=[h_sa],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Now use $S = \\dfrac{{D}}{{T}} = \\dfrac{{{dist}}}{{{h_sa}}}$ to find the average speed.",
                    expected_sub_answer_exprs=[canonical_joined],
                ),
            ]

        elif task_id == "dst_find_distance":
            spd, hrs, dist = params["speed"], params["hours"], params["distance"]
            canonical_str = str(dist)
            w_div = format_sa_decimal(spd / hrs, 2)
            w_add = str(spd + hrs)
            w_sub = str(spd - hrs)
            mc_options, correct_opt = build_mc_options(canonical_str, [w_div, w_add, w_sub], rng, wrap_math=True)
            misconceptions[w_div] = "To find Distance ($D$) from the $D$-$S$-$T$ triangle, multiply Speed by Time ($D = S \\times T$), do not divide."
            misconceptions[w_add] = "Distance is Speed multiplied by Time ($D = S \\times T$), not Speed plus Time."
            twin_we_steps = twin_steps
            twin_step_labels = [
                "Distance formula",
                "Substitute speed and time",
            ]
            twin_faded = r"$D = \square$"
            twin_ans = str(twin_params["distance"])
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex="From the $D$-$S$-$T$ triangle, which operation links $S$ and $T$ to find $D$?",
                    expected_sub_answer_exprs=[f"{spd}*{hrs}"],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Calculate ${spd} \\times {hrs}$ to get the distance in $\\text{{km}}$.",
                    expected_sub_answer_exprs=[canonical_str],
                ),
            ]

        elif task_id == "dst_time_to_hours_and_minutes":
            t_sa, wh, rm, dist, spd = (
                params["time_dec_sa"],
                params["whole_h"],
                params["rem_min"],
                params["distance"],
                params["speed"],
            )
            canonical_joined = f"{t_sa}; {wh}; {rm}"
            dec_as_min = int(round_half_up((rm / 60) * 100))
            w_dec_min = f"{t_sa}; {wh}; {dec_as_min}"
            w_inv = f"{format_sa_decimal(spd / dist, 2)}; 0; {rm}"
            w_wrong_h = f"{t_sa}; {wh + 1}; {rm}"
            mc_options, correct_opt = build_mc_options(canonical_joined, [w_dec_min, w_inv, w_wrong_h], rng)
            misconceptions[w_dec_min] = (
                "Be careful: there are $60$ minutes in an hour, not $100$! "
                "Multiply only the decimal fraction of the hour by $60$ to convert it into minutes."
            )
            misconceptions[w_inv] = (
                "Check the $D$-$S$-$T$ triangle! Distance ($D$) always goes on top: $T = \\dfrac{D}{S}$."
            )
            time_dec_tex = twin_params["time_dec_sa"].replace(",", "{,}")
            twin_we_steps = [
                r"(a) $T = \dfrac{D}{S}$",
                rf"$T = \dfrac{{{twin_params['distance']}}}{{{twin_params['speed']}}}$",
                rf"$T \approx {time_dec_tex}\text{{ h}}$",
                rf"(b) Keep ${twin_params['whole_h']}\text{{ h}}$; use the unrounded fraction (not ${time_dec_tex}$) for minutes:",
                rf"$\text{{Remaining minutes}} = \left(\dfrac{{{twin_params['distance']}}}{{{twin_params['speed']}}} - {twin_params['whole_h']}\right) \times 60$",
                rf"$\text{{Remaining minutes}} = {twin_params['rem_min']}\text{{ min}}$",
            ]
            twin_step_labels = [
                "Part (a) — Time formula",
                "Substitute distance and speed",
                "Evaluate decimal hours",
                "Part (b) — Separate whole hours",
                "Convert fractional hour to minutes",
            ]
            twin_faded = r"$\text{Remaining minutes} = \square$"
            twin_ans = str(twin_params["rem_min"])
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Use $T = \\dfrac{{D}}{{S}} = \\dfrac{{{dist}}}{{{spd}}}$ to find the time in decimal hours.",
                    expected_sub_answer_exprs=[t_sa],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        f"Keep ${wh}$ whole hours, then multiply the leftover fractional part by $60$ to find the remaining minutes."
                    ),
                    expected_sub_answer_exprs=[canonical_joined],
                ),
            ]

        elif task_id == "unit_rate_ml_to_litres_and_bundle":
            v_l, ppl_sa, bun_sa, vol_ml, can_sa, tl_sa = (
                params["vol_l_sa"],
                params["price_per_l_sa"],
                params["bundle_price_sa"],
                params["vol_ml"],
                params["can_price_sa"],
                params["target_litres_sa"],
            )
            canonical_joined = f"{v_l}; {ppl_sa}; {bun_sa}"
            w_no_conv = f"{vol_ml}; {format_sa_decimal(params['can_price'] / vol_ml, 2)}; {bun_sa}"
            w_div100 = f"{format_sa_decimal(vol_ml / 100, 2)}; {format_sa_decimal(params['can_price'] / (vol_ml / 100), 2)}; {bun_sa}"
            w_wrong_bun = f"{v_l}; {ppl_sa}; {format_sa_decimal(params['can_price'] * params['target_litres'], 2)}"
            mc_options, correct_opt = build_mc_options(canonical_joined, [w_no_conv, w_div100, w_wrong_bun], rng)
            misconceptions[w_no_conv] = (
                "Always convert your units before dividing! Divide millilitres by $1\\,000$ to get litres."
            )
            misconceptions[w_div100] = "Remember $1\\,\\ell = 1\\,000\\text{ m}\\ell$, so divide by $1\\,000$ (not $100$)."
            vol_l_tex = twin_params["vol_l_sa"].replace(",", "{,}")
            can_tex = twin_params["can_price_sa"].replace(",", "{,}")
            ppl_tex = twin_params["price_per_l_sa"].replace(",", "{,}")
            tl_tex = twin_params["target_litres_sa"].replace(",", "{,}")
            bun_tex = twin_params["bundle_price_sa"].replace(",", "{,}")
            twin_we_steps = [
                rf"(a) $\text{{Volume in litres}} = \dfrac{{{twin_params['vol_ml']}}}{{1\,000}}$",
                rf"$\text{{Volume in litres}} = {vol_l_tex}\text{{ }}\ell$",
                rf"(b) $\text{{Price per litre}} = \dfrac{{{can_tex}}}{{{vol_l_tex}}}$",
                rf"$\text{{Price per litre}} = \text{{R}}{ppl_tex}$",
                rf"$\text{{Bundle cost (R)}} = {ppl_tex} \times {tl_tex}$",
                rf"$\text{{Bundle cost (R)}} = \text{{R}}{bun_tex}$",
            ]
            twin_step_labels = [
                "Part (a) — Convert millilitres to litres",
                "Evaluate volume in litres",
                "Part (b) — Divide price by litres",
                "Evaluate price per litre",
                "Part (c) — Multiply unit price by litres",
            ]
            twin_faded = r"$\text{Bundle cost (R)} = \square$"
            twin_ans = twin_params["bundle_price_sa"]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"First convert ${vol_ml}\\text{{ m}}\\ell$ to litres by dividing by $1\\,000$.",
                    expected_sub_answer_exprs=[v_l],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        f"Divide $\\text{{R}}{can_sa}$ by ${v_l}\\,\\ell$ for the unit price, then multiply by ${tl_sa}$."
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
        )
