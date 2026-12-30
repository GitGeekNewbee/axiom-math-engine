"""Shared deterministic helpers for Grade 9 atomic micro-generators."""

from __future__ import annotations

import random
import re
from decimal import Decimal
from typing import Any

from app.generators.base import (
    GeneratedProblemBundle,
    InteractiveWorkedExample,
    MultipleChoiceOption,
    SketchTaskSpec,
    SocraticStepServerOnly,
    StatementReasonSpec,
    WorkedExampleStep,
)
from app.generators.spec_engine import (
    interpolate_target_answer,
    interpolate_template,
    load_node_spec,
    to_display_latex,
)
from app.notation.ast_forms import RequiredASTForm

_MATH_SEGMENT_RE = re.compile(r"(\$\$[\s\S]*?\$\$|\$[^$]+\$)")
_NUM_4PLUS_RE = re.compile(
    r"(?<![A-Za-z0-9_\\.,])(?<!\{,\})(\d{4,})(?:(?:,|\{,\})(\d+))?(?![A-Za-z0-9_])"
)


def dec(value: int | float | Decimal | str) -> Decimal:
    """Convert a numeric literal/parameter into an exact Decimal without binary float drift."""
    return value if isinstance(value, Decimal) else Decimal(str(value))


def format_caps_thousands_in_text(text: str) -> str:
    """Format displayed numbers >= 1 000 with SA CAPS space thousands separators.

    Inside LaTeX math delimiters (``$...$`` / ``$$...$$``), inserts ``\\ `` thousands spaces
    and ``{,}`` decimal commas (e.g., ``11\\ 000``, ``20\\ 240{,}00``). Outside math mode,
    inserts regular spaces and preserves plain commas (e.g., ``11 000``, ``20 240,00``).
    """

    def _fmt_math_match(match: re.Match[str]) -> str:
        int_part = match.group(1)
        frac_part = match.group(2)
        grouped = f"{int(int_part):,}".replace(",", r"\ ")
        if frac_part is not None:
            return f"{grouped}{{,}}{frac_part}"
        return grouped

    def _fmt_prose_match(match: re.Match[str]) -> str:
        int_part = match.group(1)
        frac_part = match.group(2)
        grouped = f"{int(int_part):,}".replace(",", " ")
        if frac_part is not None:
            return f"{grouped},{frac_part}"
        return grouped

    parts = _MATH_SEGMENT_RE.split(text)
    out: list[str] = []
    for idx, seg in enumerate(parts):
        if not seg:
            continue
        if idx % 2 == 1:
            out.append(_NUM_4PLUS_RE.sub(_fmt_math_match, seg))
        else:
            out.append(_NUM_4PLUS_RE.sub(_fmt_prose_match, seg))
    return "".join(out)


def make_rng(node_id: str, cognitive_level: int, seed: int | None, salt: int = 0) -> random.Random:
    """Create a deterministic RNG scoped to (node_id, cognitive_level, seed, salt)."""
    if seed is None:
        return random.Random()
    mixed = f"{node_id}:{cognitive_level}:{seed}:{salt}"
    return random.Random(mixed)


def select_tier_and_task(
    spec: dict[str, Any],
    cognitive_level: int,
    rng: random.Random,
    *,
    tier_name: str | None = None,
    task_id: str | None = None,
) -> tuple[str, dict[str, Any]]:
    """Select a difficulty tier and task matching cognitive_level (KP 1..4) or explicit override."""
    ladder: dict[str, Any] = spec["difficulty_ladder"]
    tier_names = list(ladder.keys())

    if task_id is not None:
        for t_name, t_obj in ladder.items():
            for task in t_obj["tasks"]:
                if task["task_id"] == task_id:
                    return t_name, task
        raise KeyError(f"Unknown task_id '{task_id}' for node '{spec['node_id']}'")

    if tier_name is not None:
        tasks = ladder[tier_name]["tasks"]
        return tier_name, rng.choice(tasks)

    if cognitive_level <= 1:
        chosen_tier = tier_names[0]
        tasks = ladder[chosen_tier]["tasks"]
        return chosen_tier, rng.choice(tasks)
    if cognitive_level == 2:
        chosen_tier = tier_names[min(1, len(tier_names) - 1)]
        tasks = ladder[chosen_tier]["tasks"]
        return chosen_tier, rng.choice(tasks)
    if cognitive_level == 3:
        chosen_tier = tier_names[min(2, len(tier_names) - 1)]
        tasks = ladder[chosen_tier]["tasks"]
        return chosen_tier, rng.choice(tasks)

    # KP 4: Synthesis across standard and watch-out trap tiers (biased toward watch-out trap)
    synth_tiers = tier_names[1:] if len(tier_names) >= 2 else tier_names
    weights = [1] * (len(synth_tiers) - 1) + [2] if len(synth_tiers) > 1 else [1]
    chosen_tier = rng.choices(synth_tiers, weights=weights, k=1)[0]
    tasks = ladder[chosen_tier]["tasks"]
    return chosen_tier, rng.choice(tasks)


def build_mc_options(
    correct_label: str,
    distractor_labels: list[str],
    rng: random.Random,
    *,
    wrap_math: bool = False,
) -> tuple[list[MultipleChoiceOption], str]:
    """Build 4 unique shuffled MultipleChoiceOptions with balanced '$' and display '\\dfrac'."""

    def _fmt(lbl: str) -> str:
        s = to_display_latex(lbl.strip())
        if wrap_math and not (s.startswith("$") and s.endswith("$")):
            s = f"${s}$"
        return s

    correct_fmt = _fmt(correct_label)
    seen = {correct_fmt}
    unique_distractors: list[str] = []
    for d in distractor_labels:
        d_fmt = _fmt(d)
        if d_fmt not in seen:
            seen.add(d_fmt)
            unique_distractors.append(d_fmt)
        if len(unique_distractors) == 3:
            break

    if len(unique_distractors) != 3:
        raise ValueError(
            f"Could not construct 3 unique distractors for {correct_fmt!r}; got {distractor_labels!r}"
        )

    tagged = [("CORRECT", correct_fmt)] + [
        (f"D{idx}", d_lbl) for idx, d_lbl in enumerate(unique_distractors, start=1)
    ]
    rng.shuffle(tagged)
    letters = ("A", "B", "C", "D")
    options: list[MultipleChoiceOption] = []
    correct_id = "A"
    for idx, (tag, lbl) in enumerate(tagged):
        opt_id = letters[idx]
        if tag == "CORRECT":
            correct_id = opt_id
        options.append(MultipleChoiceOption(option_id=opt_id, label_sa_latex=lbl))
    return options, correct_id


def render_spec_templates(
    task: dict[str, Any],
    params: dict[str, Any],
) -> tuple[str, list[str], list[str], list[str] | None]:
    """Interpolate prompt, target_answer, solution_steps_template, and optional variable_ledger."""
    prompt_sa = to_display_latex(interpolate_template(task["prompt_template"], params))
    raw_target = interpolate_target_answer(task["target_answer"], params)
    target_list = raw_target if isinstance(raw_target, list) else [str(raw_target)]
    steps_sa = [
        to_display_latex(interpolate_template(step, params))
        for step in task["solution_steps_template"]
    ]
    ledger_tpl = task.get("variable_ledger_template")
    ledger = (
        [to_display_latex(interpolate_template(line, params)) for line in ledger_tpl]
        if ledger_tpl
        else None
    )
    return prompt_sa, target_list, steps_sa, ledger


def format_inline_step_latex(step_text: str) -> str:
    """Return a clean LaTeX string for WorkedExampleStep.step_latex with balanced '$'."""
    cleaned = to_display_latex(step_text.strip())
    if cleaned.count("$") % 2 != 0:
        cleaned = cleaned.replace("$", "")
    return cleaned


def _normalize_compare_token(raw: str) -> str:
    s = raw.strip().strip("$")
    s = s.replace("**", "^")
    s = re.sub(r"\\cdot|\\times|\*", "", s)
    s = re.sub(r"\{([^{}]+)\}", r"\1", s)
    s = re.sub(r"[()]", "", s)
    s = re.sub(r"\\\s+", "", s)
    s = re.sub(r"\s+", "", s)
    return s.lower()


def _derive_concise_step_label(step_clean: str, step_num: int) -> str:
    """Produce a concise, meaningful action cue instead of generic boilerplate."""
    low = step_clean.lower()
    if re.search(r"^\([a-d]\)", low):
        part_tag = step_clean[:3].strip()
        if "=" in step_clean and any(k in low for k in ("p(1", "p(", "d/t", "d/s", "y/x")):
            return f"Part {part_tag} — Formula"
        return f"Part {part_tag} — Calculate"
    if any(k in low for k in ("identify", "check ", "inspect", "notice", "compare")):
        return "Check & identify"
    if any(k in low for k in ("convert", "litres", "millilitres", "minutes", "hours")):
        return "Convert units"
    if any(k in low for k in ("simplify", "evaluate", "reduce", "lcd", "hcf")):
        return "Simplify"
    if any(k in low for k in ("multiply", "expand", "distribute", r"\times")):
        return "Multiply & expand"
    if any(k in low for k in ("divide", r"\dfrac", r"\frac")):
        return "Divide"
    if any(k in low for k in ("subtract", "kcc", "difference", "deposit")):
        return "Subtract"
    if any(k in low for k in ("add", "total", "sum", "collect")):
        return "Add & combine"
    if any(k in low for k in ("bracket", "perfect square", "square root", r"\sqrt")):
        return "Apply root rule"
    if any(k in low for k in ("therefore", "belongs to", "undefined", "non-real", "rational")):
        return "Classify"
    if "=" in step_clean and step_num == 1:
        return "Set up formula"
    if "=" in step_clean:
        return "Calculate"
    return f"Step {step_num}"


def build_worked_example_from_steps(
    *,
    rule_summary_sa_latex: str,
    example_prompt_sa_latex: str,
    solution_steps: list[str],
    faded_step_prompt_latex: str,
    faded_step_canonical_answer: str,
    faded_step_choices: list[str] | None = None,
    notebook_title: str | None = None,
    step_labels: list[str] | None = None,
    diagram_spec: dict[str, Any] | None = None,
    step_highlight_ids: list[list[str] | None] | None = None,
) -> InteractiveWorkedExample:
    """Construct a spoiler-free InteractiveWorkedExample from interpolated solution steps."""
    canonical_norm = _normalize_compare_token(faded_step_canonical_answer)
    modelled: list[WorkedExampleStep] = []

    for idx, step in enumerate(solution_steps):
        step_clean = to_display_latex(step.strip())
        # Split mathematical RHS to check if this step reveals the final faded answer
        rhs_part = step_clean.strip("$").split("=")[-1].strip()
        rhs_norm = _normalize_compare_token(rhs_part)
        # Drop the final answer reveal line so the faded step is never spoiled
        if idx == len(solution_steps) - 1 and (
            rhs_norm == canonical_norm or canonical_norm in rhs_norm
        ):
            continue
        step_num = len(modelled) + 1
        label = (
            step_labels[idx]
            if step_labels is not None and idx < len(step_labels)
            else _derive_concise_step_label(step_clean, step_num)
        )
        hl_ids = (
            step_highlight_ids[idx]
            if step_highlight_ids is not None and idx < len(step_highlight_ids)
            else None
        )
        modelled.append(
            WorkedExampleStep(
                step_latex=step_clean,
                explanation_short=label,
                active_highlight_ids=hl_ids,
            )
        )

    # Guarantee at least 1 modelled step and verify last step does not spoil faded answer
    if not modelled:
        fallback_latex = to_display_latex(solution_steps[0]) if solution_steps else example_prompt_sa_latex
        # If even the first step spoils, show the setup without the answer
        if _normalize_compare_token(fallback_latex.strip("$").split("=")[-1]) == canonical_norm:
            fallback_latex = r"$\text{Identify the rule and substitute the given values carefully.}$"
        modelled.append(
            WorkedExampleStep(
                step_latex=fallback_latex,
                explanation_short="Set up using the rule",
            )
        )
    else:
        last_rhs = modelled[-1].step_latex.strip("$").split("=")[-1].strip()
        if _normalize_compare_token(last_rhs) == canonical_norm:
            if len(modelled) > 1:
                modelled.pop()
            else:
                modelled[0] = WorkedExampleStep(
                    step_latex=r"$\text{Apply the rule step by step to find the final value.}$",
                    explanation_short="Set up the calculation",
                )

    faded_prompt = to_display_latex(faded_step_prompt_latex.strip())
    if not (
        faded_prompt.endswith(r"= \square$")
        or faded_prompt.endswith(r"= \square^\circ$")
        or faded_prompt.endswith(r":\ \square$")
    ):
        raise ValueError(
            f"faded_step_prompt_latex must end with '= \\square$', '= \\square^\\circ$', or ':\\ \\square$': {faded_prompt}"
        )

    return InteractiveWorkedExample(
        rule_summary_sa_latex=to_display_latex(rule_summary_sa_latex),
        example_prompt_sa_latex=to_display_latex(example_prompt_sa_latex),
        modelled_steps=modelled,
        faded_step_prompt_latex=faded_prompt,
        faded_step_canonical_answer=faded_step_canonical_answer,
        faded_step_choices=faded_step_choices,
        notebook_title=notebook_title,
        diagram_spec=diagram_spec,
    )


def build_geometry_worked_example(
    *,
    rule_summary_sa_latex: str,
    example_prompt_sa_latex: str,
    solution_steps: list[str],
    step_labels: list[str],
    step_highlight_ids: list[list[str] | None],
    faded_step_prompt_latex: str,
    faded_step_canonical_answer: str,
    faded_step_choices: list[str] | None = None,
    notebook_title: str | None = None,
    diagram_spec: dict[str, Any] | None = None,
) -> InteractiveWorkedExample:
    """Build an explicit, spoiler-free geometry InteractiveWorkedExample preserving all modelled steps."""
    faded_prompt = to_display_latex(faded_step_prompt_latex.strip())
    if not (
        faded_prompt.endswith(r"= \square$")
        or faded_prompt.endswith(r"= \square^\circ$")
        or faded_prompt.endswith(r":\ \square$")
    ):
        raise ValueError(
            f"faded_step_prompt_latex must end with '= \\square$', '= \\square^\\circ$', or ':\\ \\square$': {faded_prompt}"
        )
    modelled = [
        WorkedExampleStep(
            step_latex=to_display_latex(step.strip()),
            explanation_short=label,
            active_highlight_ids=hl_ids,
        )
        for step, label, hl_ids in zip(solution_steps, step_labels, step_highlight_ids, strict=True)
    ]
    return InteractiveWorkedExample(
        rule_summary_sa_latex=to_display_latex(rule_summary_sa_latex),
        example_prompt_sa_latex=to_display_latex(example_prompt_sa_latex),
        modelled_steps=modelled,
        faded_step_prompt_latex=faded_prompt,
        faded_step_canonical_answer=faded_step_canonical_answer,
        faded_step_choices=faded_step_choices,
        notebook_title=notebook_title,
        diagram_spec=diagram_spec,
    )


def sanitize_geometry_misconceptions(
    misconceptions: dict[str, str],
    *,
    canonical_expr_strings: list[str],
    socratic_steps: list[SocraticStepServerOnly],
    fallback_base: int,
    reason_suffix: str | None = None,
    fallback_msg: str = "Check your diagram markings and recalculate step by step.",
) -> dict[str, str]:
    """Ensure misconception keys never collide with canonical/socratic answers and have >= 2 entries."""
    forbidden: set[str] = set(canonical_expr_strings)
    for st in socratic_steps:
        forbidden.update(st.expected_sub_answer_exprs)

    cleaned = {k: v for k, v in misconceptions.items() if k not in forbidden}
    for delta in (7, -7, 13, -13, 19, 23):
        if len(cleaned) >= 2:
            break
        cand_num = fallback_base + delta
        if cand_num <= 0:
            cand_num = fallback_base + abs(delta) + 5
        key = f"{cand_num} | {reason_suffix}" if reason_suffix else str(cand_num)
        if key not in forbidden and key not in cleaned:
            cleaned[key] = fallback_msg
    return cleaned


def build_spec_bundle(
    *,
    node_id: str,
    cognitive_level: int,
    seed: int | None,
    task: dict[str, Any],
    params: dict[str, Any],
    prompt_sa_latex: str,
    canonical_expr_strings: list[str],
    solution_steps_sa_latex: list[str],
    variable_ledger: list[str] | None,
    mc_options: list[MultipleChoiceOption],
    correct_option_id: str,
    worked_example: InteractiveWorkedExample,
    misconception_diagnostics: dict[str, str],
    socratic_steps: list[SocraticStepServerOnly],
    required_ast_form: RequiredASTForm = RequiredASTForm.ANY_EQUIVALENT,
    expect_integer: bool = False,
    part_grading_modes: list[str] | None = None,
    format_caps_thousands: bool = False,
    diagram_spec: dict[str, Any] | None = None,
    statement_reason_spec: StatementReasonSpec | None = None,
    retry_working_spec: dict[str, Any] | None = None,
    accepted_setups: list[dict[str, Any]] | None = None,
    accepted_reasons: list[str] | None = None,
    response_type: str | None = None,
    sketch_task: SketchTaskSpec | None = None,
) -> GeneratedProblemBundle:
    """Assemble a complete GeneratedProblemBundle carrying all spec.json locked metadata."""
    spec = load_node_spec(node_id)
    traps_for_task = [
        t
        for t in spec.get("trap_diagnostics", [])
        if task["task_id"] in t.get("applies_to_tasks", [])
    ]
    safe_params = {k: v for k, v in params.items()}
    safe_params["seed"] = seed if seed is not None else 0
    safe_params["task_id"] = task["task_id"]

    final_prompt = to_display_latex(prompt_sa_latex)
    final_steps = [to_display_latex(s) for s in solution_steps_sa_latex]
    final_ledger = variable_ledger
    final_mc_options = mc_options
    final_worked_example = worked_example
    final_misconceptions = misconception_diagnostics
    final_socratic = socratic_steps

    if format_caps_thousands:
        final_prompt = format_caps_thousands_in_text(final_prompt)
        final_steps = [format_caps_thousands_in_text(s) for s in final_steps]
        if final_ledger is not None:
            final_ledger = [format_caps_thousands_in_text(line) for line in final_ledger]
        final_mc_options = [
            MultipleChoiceOption(
                option_id=opt.option_id,
                label_sa_latex=format_caps_thousands_in_text(opt.label_sa_latex),
            )
            for opt in mc_options
        ]
        if final_worked_example is not None:
            final_worked_example = InteractiveWorkedExample(
                rule_summary_sa_latex=format_caps_thousands_in_text(
                    final_worked_example.rule_summary_sa_latex
                ),
                example_prompt_sa_latex=format_caps_thousands_in_text(
                    final_worked_example.example_prompt_sa_latex
                ),
                modelled_steps=[
                    WorkedExampleStep(
                        step_latex=format_caps_thousands_in_text(st.step_latex),
                        explanation_short=st.explanation_short,
                        active_highlight_ids=st.active_highlight_ids,
                    )
                    for st in final_worked_example.modelled_steps
                ],
                faded_step_prompt_latex=format_caps_thousands_in_text(
                    final_worked_example.faded_step_prompt_latex
                ),
                faded_step_canonical_answer=final_worked_example.faded_step_canonical_answer,
                faded_step_choices=final_worked_example.faded_step_choices,
                faded_step_input_type=final_worked_example.faded_step_input_type,
                faded_step_options=final_worked_example.faded_step_options,
                notebook_title=final_worked_example.notebook_title,
                notebook_steps=final_worked_example.notebook_steps,
                diagram_spec=final_worked_example.diagram_spec,
            )
        final_misconceptions = {
            k: format_caps_thousands_in_text(v) for k, v in misconception_diagnostics.items()
        }
        final_socratic = [
            SocraticStepServerOnly(
                step_index=st.step_index,
                hint_sa_latex=format_caps_thousands_in_text(st.hint_sa_latex),
                expected_sub_answer_exprs=st.expected_sub_answer_exprs,
            )
            for st in socratic_steps
        ]

    return GeneratedProblemBundle(
        node_id=node_id,
        cognitive_level=cognitive_level,
        prompt_sa_latex=final_prompt,
        required_ast_form=required_ast_form,
        expected_arity=len(canonical_expr_strings),
        expect_integer=expect_integer,
        response_type=response_type,
        diagram_spec=diagram_spec,
        statement_reason_spec=statement_reason_spec,
        mc_options=final_mc_options,
        worked_example=final_worked_example,
        seed_parameters=safe_params,
        canonical_expr_strings=canonical_expr_strings,
        misconception_diagnostics=final_misconceptions,
        correct_option_id=correct_option_id,
        socratic_steps=final_socratic,
        retry_working_spec=retry_working_spec,
        accepted_setups=accepted_setups,
        accepted_reasons=accepted_reasons,
        sketch_task=sketch_task,
        grading_mode=str(task["grading_mode"]),
        ui_input_type=str(task["ui_input_type"]),
        rounding=task.get("rounding"),
        part_grading_modes=part_grading_modes,
        task_id=str(task["task_id"]),
        working_mode=str(spec["working_mode"]),
        mastery_streak_required=int(spec["mastery_streak_required"]),
        streak_reset_policy=str(spec["streak_reset_policy"]),
        calculator_policy=str(spec["calculator_policy"]),
        variable_ledger=final_ledger,
        solution_steps_sa_latex=final_steps,
        trap_diagnostics_spec=traps_for_task or list(spec.get("trap_diagnostics", [])),
    )
