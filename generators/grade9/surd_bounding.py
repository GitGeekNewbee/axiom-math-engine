"""Standalone micro-generator for gr9_num_002: Bounding Irrational Surds Between Consecutive Integers."""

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
from app.generators.spec_engine import interpolate_template, is_perfect_square, load_node_spec
from generators.grade9._common import (
    build_mc_options,
    build_spec_bundle,
    build_worked_example_from_steps,
    make_rng,
    render_spec_templates,
    select_tier_and_task,
)

NODE_ID = "gr9_num_002"

_RULE_SUMMARY = (
    "**Bounding Irrational Surds:** Bracket the number inside the root between the nearest perfect squares below and above it.\n"
    "Take the square root of all three parts: $\\sqrt{k^2} < \\sqrt{n} < \\sqrt{(k+1)^2}$.\n"
    "Simplify the outer roots to find the two consecutive integers: $k < \\sqrt{n} < k + 1$."
)


_LESSON_EXCLUDED_N: frozenset[int] = frozenset({8, 13, 40, 50, 98})


def _build_task_pool(task_id: str) -> list[dict[str, Any]]:
    if task_id == "bound_small_square_root":
        pool: list[dict[str, Any]] = []
        for k in range(1, 7):
            low_sq = k * k
            high_sq = (k + 1) * (k + 1)
            for n in range(max(2, low_sq + 1), min(48, high_sq - 1) + 1):
                if n not in _LESSON_EXCLUDED_N:
                    pool.append(
                        {"k": k, "n": n, "low_sq": low_sq, "high_sq": high_sq, "k_next": k + 1}
                    )
        return pool

    if task_id == "bound_medium_square_root":
        pool = []
        for k in range(7, 12):
            low_sq = k * k
            high_sq = (k + 1) * (k + 1)
            for n in range(max(50, low_sq + 1), min(143, high_sq - 1) + 1):
                if n not in _LESSON_EXCLUDED_N:
                    pool.append(
                        {"k": k, "n": n, "low_sq": low_sq, "high_sq": high_sq, "k_next": k + 1}
                    )
        return pool

    if task_id == "bound_near_boundary_surd":
        pool = []
        seen_n: set[int] = set()
        for boundary in range(3, 14):
            for offset in (-2, -1, 1, 2):
                n = boundary * boundary + offset
                if n in _LESSON_EXCLUDED_N or n in seen_n or is_perfect_square(n):
                    continue
                k = boundary - 1 if offset < 0 else boundary
                k_next = k + 1
                low_sq = k * k
                high_sq = k_next * k_next
                if low_sq < n < high_sq:
                    seen_n.add(n)
                    pool.append(
                        {
                            "boundary": boundary,
                            "offset": offset,
                            "n": n,
                            "k": k,
                            "k_next": k_next,
                            "low_sq": low_sq,
                            "high_sq": high_sq,
                        }
                    )
        return pool

    if task_id == "select_correct_surd_inequality":
        pool = []
        for k in range(3, 11):
            low_sq = k * k
            high_sq = (k + 1) * (k + 1)
            for n in range(max(10, low_sq + 1), min(120, high_sq - 1) + 1):
                if n not in _LESSON_EXCLUDED_N:
                    pool.append(
                        {
                            "k": k,
                            "n": n,
                            "low_sq": low_sq,
                            "high_sq": high_sq,
                            "k_next": k + 1,
                            "n_minus_1": n - 1,
                            "n_plus_1": n + 1,
                        }
                    )
        return pool

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


_TASK_POOLS: dict[str, list[dict[str, Any]]] = {
    tid: _build_task_pool(tid)
    for tid in (
        "bound_small_square_root",
        "bound_medium_square_root",
        "bound_near_boundary_surd",
        "select_correct_surd_inequality",
    )
}


def _interleave_by_k(items: list[dict[str, Any]], salt: str) -> list[dict[str, Any]]:
    """Interleave items round-robin across distinct lower bounds ``k`` to prevent large-k entropy skew."""
    buckets: dict[int, list[dict[str, Any]]] = {}
    for item in items:
        buckets.setdefault(int(item["k"]), []).append(item)
    rng_init = random.Random(f"{NODE_ID}:interleave:{salt}")
    keys = sorted(buckets)
    rng_init.shuffle(keys)
    for k in keys:
        rng_init.shuffle(buckets[k])
    out: list[dict[str, Any]] = []
    max_len = max((len(v) for v in buckets.values()), default=0)
    for idx in range(max_len):
        for k in keys:
            bucket = buckets[k]
            if idx < len(bucket):
                out.append(bucket[idx])
    return out


def _sample_task_params(
    task_id: str,
    rng: random.Random,
    *,
    cognitive_level: int | None = None,
    seed: int | None = None,
) -> dict[str, Any]:
    pool = _TASK_POOLS[task_id]
    if seed is None or cognitive_level is None:
        return dict(rng.choice(pool))
    ordered = _interleave_by_k(pool, f"kp{cognitive_level}:{task_id}")
    return dict(ordered[(seed - 1) % len(ordered)])


def _prompt_with_variety(task_id: str, base_prompt: str, n: int, seed: int | None) -> str:
    """Provide two clear, distinct SA Grade 9 phrasings on single-task tiers (KP1 & KP2)."""
    use_alt = (seed or 0) % 2 == 0
    if task_id == "bound_small_square_root" and use_alt:
        return (
            f"Find the two consecutive integers that enclose $\\sqrt{{{n}}}$ without a calculator. "
            "Enter the lower and upper integers."
        )
    if task_id == "bound_medium_square_root":
        if use_alt:
            return (
                f"Bracket $\\sqrt{{{n}}}$ between two consecutive integers without a calculator. "
                "Enter the lower and upper integers."
            )
        return (
            f"Determine the two consecutive integers between which $\\sqrt{{{n}}}$ lies. "
            "Enter the lower and upper integers."
        )
    return base_prompt


@register_node_generator(NODE_ID)
class SurdBoundingGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_num_002 matching blueprints/gr9_num_002/spec.json."""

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
        prompt_sa = _prompt_with_variety(task_id, prompt_sa, int(params["n"]), seed)
        k, k_next, n = params["k"], params["k_next"], params["n"]
        low_sq, high_sq = params["low_sq"], params["high_sq"]

        # Twin worked example with distinct n and distinct integer bounds (k)
        twin_params = _sample_task_params(task_id, make_rng(NODE_ID, cognitive_level, seed, salt=509))
        for retry in range(1, 30):
            if twin_params["n"] != n and twin_params["k"] != k:
                break
            twin_params = _sample_task_params(task_id, make_rng(NODE_ID, cognitive_level, seed, salt=509 + retry))
        twin_prompt, twin_target, twin_steps, _ = render_spec_templates(task, twin_params)
        twin_prompt = _prompt_with_variety(task_id, twin_prompt, int(twin_params["n"]), seed)

        if task_id == "select_correct_surd_inequality":
            choice_templates = task["parameters"]["choices"]
            rendered_choices = [interpolate_template(c, params) for c in choice_templates]
            correct_label = target_list[0]
            distractors = [c for c in rendered_choices if c != correct_label]
            mc_options, correct_opt = build_mc_options(correct_label, distractors, rng, wrap_math=False)
            misconceptions = {
                rendered_choices[1]: (
                    "You found the nearest perfect squares, which is Step 1! Now complete Step 3 by "
                    "taking the square root of both outer numbers to get consecutive integers."
                ),
                rendered_choices[2]: (
                    "Careful: you bounded the number inside the root instead of the square root itself! "
                    "Bracket the radicand between perfect squares first, then simplify their square roots."
                ),
                rendered_choices[3]: (
                    "Check the direction of the inequality signs! Because the lower integer is smaller "
                    "than the surd, use the less-than symbol ($<$) pointing towards the smaller number."
                ),
            }
            twin_we_steps = twin_steps
            twin_faded_prompt = rf"$\text{{Correct inequality for }} \sqrt{{{twin_params['n']}}}:\ \square$"
            twin_faded_ans = twin_target[0]
            step_labels: list[str] | None = [
                "Bracket between perfect squares",
                "Take the square root of all parts",
            ]
        else:
            canonical_pair = f"{k}; {k_next}"
            distractor_pairs = [
                f"{low_sq}; {high_sq}",
                f"{n - 1}; {n + 1}",
                f"{k + 1}; {k + 2}",
                f"{max(0, k - 1)}; {k}",
            ]
            mc_options, correct_opt = build_mc_options(canonical_pair, distractor_pairs, rng, wrap_math=False)
            misconceptions = {
                f"{low_sq}; {high_sq}": (
                    "You found the nearest perfect squares, which is Step 1! Now complete Step 3 by "
                    "taking the square root of both outer numbers to get consecutive integers."
                ),
                f"{n - 1}; {n + 1}": (
                    "Careful: you bounded the number inside the root instead of the square root itself! "
                    "Bracket the radicand between perfect squares first, then simplify their square roots."
                ),
            }
            tk = twin_params["k"]
            tk_next = twin_params["k_next"]
            t_low = twin_params["low_sq"]
            t_high = twin_params["high_sq"]
            tn = twin_params["n"]
            twin_we_steps = [
                f"Bracket ${tn}$ between the nearest perfect squares: ${t_low} < {tn} < {t_high}$.",
                rf"Take the square root of all three parts: $\sqrt{{{t_low}}} < \sqrt{{{tn}}} < \sqrt{{{t_high}}}$.",
                rf"Evaluate the lower bounding square root: $\sqrt{{{t_low}}} = {tk}$, so the lower integer bound is ${tk}$. Now evaluate the upper bounding square root $\sqrt{{{t_high}}}$.",
                rf"$\sqrt{{{t_high}}} = {tk_next}$",
            ]
            twin_faded_prompt = rf"$\sqrt{{{t_high}}} = \square$"
            twin_faded_ans = str(tk_next)
            step_labels = [
                "Bracket between perfect squares",
                "Take square roots of all parts",
                "Evaluate lower bound and set up upper bound",
            ]

        worked_example = build_worked_example_from_steps(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=twin_prompt,
            solution_steps=twin_we_steps,
            faded_step_prompt_latex=twin_faded_prompt,
            faded_step_canonical_answer=twin_faded_ans,
            notebook_title=spec["title"],
            step_labels=step_labels,
        )

        socratic_steps = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Which two consecutive perfect squares sit directly below and above ${n}$?",
                expected_sub_answer_exprs=[str(low_sq), str(high_sq)],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=(
                    f"Take the square root of both ${low_sq}$ and ${high_sq}$ to get the two consecutive integers."
                ),
                expected_sub_answer_exprs=target_list,
            ),
        ]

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
