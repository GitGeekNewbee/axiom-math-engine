"""Automated 9-Gate Math Academy Quality Verifier for Axiom Node Generators.

Usage:
    .\\.venv\\Scripts\\python.exe verify_node.py gr8_nor_008
    .\\.venv\\Scripts\\python.exe verify_node.py gr9_num_001 gr9_num_002
    .\\.venv\\Scripts\\python.exe verify_node.py --wave1
"""

from __future__ import annotations

import re
import sys
from types import SimpleNamespace

from app.adaptive.perseverance_fsm import get_mastery_policy_for_node
from app.api.practice import match_student_misconception
from app.generators.grading import (
    GradingMode,
    grade_submission,
    validate_raw_symbolic_guards,
)
from app.generators.registry import generate_problem_for_node
from app.generators.spec_engine import (
    evaluate_trap_diagnostics,
    has_node_spec,
    has_unresolved_placeholders,
    load_curriculum_graph,
    validate_locked_mastery_rules,
)
from app.generators.sympy_pool import verify_symbolic_equivalence
from app.notation.ast_forms import RequiredASTForm
from app.notation.sa_lexer import parse_sa_input

BANNED_PROMPT_SUBSTRINGS = (
    "Assume ",
    "assume ",
    "non-zero",
    "nonzero",
    "Write your answer as a power of",
)


def _normalize_faded_math(raw: str) -> str:
    """Mirror LessonPlayer.tsx normalizeMathExpression for Faded Step verification."""
    s = raw.strip()
    s = re.sub(r"^\$+|\$+$", "", s)
    s = s.replace("**", "^")
    s = re.sub(r"\\cdot|\\times|\*", "", s)
    s = re.sub(r"\{([^{}]+)\}", r"\1", s)
    s = re.sub(r"[()]", "", s)
    s = re.sub(r"\\\s+", "", s)
    s = re.sub(r"\s+", "", s)
    return s.lower()


def _is_faded_answer_match(student_input: str, canonical_answer: str) -> bool:
    if not student_input.strip():
        return False
    if student_input.strip() == canonical_answer.strip():
        return True
    return _normalize_faded_math(student_input) == _normalize_faded_math(canonical_answer)


def _latex_expr_to_lexer_ascii(tex: str) -> str:
    """Convert a LaTeX math snippet (including \\frac, \\dfrac, \\div) into SA lexer input."""
    s = tex.strip()
    s = s.replace("{,}", ",")
    s = s.replace(r"\left(", "(").replace(r"\right)", ")")
    s = s.replace(r"\left", "").replace(r"\right", "")
    frac_pattern = re.compile(
        r"\\d?frac\{([^{}]+(?:\{[^{}]*\}[^{}]*)*)\}\{([^{}]+(?:\{[^{}]*\}[^{}]*)*)\}"
    )
    guard = 0
    while frac_pattern.search(s) and guard < 10:
        s = frac_pattern.sub(r"((\1)/(\2))", s)
        guard += 1
    s = s.replace(r"\times", "*").replace(r"\cdot", "*").replace(r"\div", "/")
    s = s.replace("{", "(").replace("}", ")")
    return s


def verify_node(node_id: str, seeds_per_kp: int = 50) -> None:
    """Run all 9 Math Academy Quality Gates across KP 1..4 for ``node_id`` (200 seeds)."""
    node = SimpleNamespace(id=node_id)
    total_checked = 0

    # If the node has a Wave 1+ spec.json blueprint, enforce locked mastery rules upfront.
    if has_node_spec(node_id):
        policy = get_mastery_policy_for_node(node_id)
        assert policy is not None, f"[{node_id}] Failed to resolve locked MasteryPolicy"
        validate_locked_mastery_rules(
            working_mode=policy.working_mode,
            mastery_streak_required=policy.mastery_streak_required,
            streak_reset_policy=policy.streak_reset_policy,
            node_id=node_id,
        )

    for kp in (1, 2, 3, 4):
        for seed in range(1, seeds_per_kp + 1):
            bundle = generate_problem_for_node(
                node, cognitive_level=kp, seed=seed, is_placement_mc=False
            )

            # Verify locked mastery metadata when attached to the bundle
            if bundle.working_mode is not None:
                validate_locked_mastery_rules(
                    working_mode=bundle.working_mode,
                    mastery_streak_required=int(bundle.mastery_streak_required or 0),
                    streak_reset_policy=str(bundle.streak_reset_policy or ""),
                    node_id=node_id,
                )

            # GATE 1: Worked Example & Faded Step Integrity (No Partial Fraction Boxes, No Spoilers)
            # Note: No hard character/word/line length caps on explanations or worked examples.
            we = bundle.worked_example
            assert we is not None, f"[{node_id} KP={kp} seed={seed}] Missing worked_example"
            assert we.faded_step_prompt_latex.strip().endswith(r"= \square$"), (
                f"[{node_id} KP={kp} seed={seed}] faded_step_prompt_latex must end with "
                f"'= \\square$' (never trap \\square inside a fraction numerator/denominator): "
                f"{we.faded_step_prompt_latex}"
            )
            assert _is_faded_answer_match(
                we.faded_step_canonical_answer, we.faded_step_canonical_answer
            ), f"[{node_id} KP={kp} seed={seed}] Faded step canonical answer failed self-match"

            assert len(we.modelled_steps) >= 1, (
                f"[{node_id} KP={kp} seed={seed}] worked_example must have at least 1 modelled_step"
            )
            last_step_rhs = (
                we.modelled_steps[-1]
                .step_latex.strip()
                .strip("$")
                .split(r"\Rightarrow")[-1]
                .split("=")[-1]
                .strip()
            )
            last_step_ascii = _latex_expr_to_lexer_ascii(last_step_rhs)
            assert _normalize_faded_math(last_step_ascii) != _normalize_faded_math(
                we.faded_step_canonical_answer
            ), (
                f"[{node_id} KP={kp} seed={seed}] Last modelled_step '{we.modelled_steps[-1].step_latex}' "
                f"spoils the final faded_step_canonical_answer '{we.faded_step_canonical_answer}'!"
            )

            # GATE 2: 4 Unique MC Options & Valid Correct Option ID
            assert bundle.mc_options and len(bundle.mc_options) == 4, (
                f"[{node_id} KP={kp} seed={seed}] Expected 4 mc_options"
            )
            labels = [o.label_sa_latex for o in bundle.mc_options]
            assert len(set(labels)) == 4, (
                f"[{node_id} KP={kp} seed={seed}] Duplicate MC distractors: {labels}"
            )
            option_ids = {o.option_id for o in bundle.mc_options}
            assert bundle.correct_option_id in option_ids, (
                f"[{node_id} KP={kp} seed={seed}] Invalid correct_option_id "
                f"'{bundle.correct_option_id}' not in {option_ids}"
            )

            # GATE 3: Balanced Inline $...$ Math Delimiters & Zero Unresolved [[param]] Tokens
            all_strings = [
                bundle.prompt_sa_latex,
                we.rule_summary_sa_latex,
                we.example_prompt_sa_latex,
                we.faded_step_prompt_latex,
                *labels,
                *[s.step_latex for s in we.modelled_steps],
                *[s.explanation_short for s in we.modelled_steps],
                *[s.hint_sa_latex for s in bundle.socratic_steps],
                *(bundle.solution_steps_sa_latex or []),
                *(bundle.variable_ledger or []),
                *list(bundle.misconception_diagnostics.values()),
            ]
            for text in all_strings:
                dollar_count = text.count("$")
                assert dollar_count % 2 == 0, (
                    f"[{node_id} KP={kp} seed={seed}] Unbalanced '$' delimiters in: {text}"
                )
                assert not has_unresolved_placeholders(text), (
                    f"[{node_id} KP={kp} seed={seed}] Unresolved [[param]] placeholder in: {text}"
                )

            # GATE 4: Canonical Answer Must Grade as CORRECT and NEVER Trigger a Misconception
            grading_mode = GradingMode(bundle.grading_mode or GradingMode.SYMBOLIC_EXACT.value)
            ui_input_type = bundle.ui_input_type or "math_input"

            if grading_mode == GradingMode.SYMBOLIC_EXACT and ui_input_type == "math_input":
                target_parse = parse_sa_input(
                    "; ".join(bundle.canonical_expr_strings),
                    expected_arity=bundle.expected_arity,
                    expect_integer=bundle.expect_integer,
                )
                target_exprs = target_parse.parsed_items or ()
                # Only remove '*' when followed by a letter or '(', preserving '3,5*10^4'
                user_readable_canonical = re.sub(
                    r"\*(?=[a-zA-Z(])",
                    "",
                    "; ".join(bundle.canonical_expr_strings).replace("**", "^"),
                )
                user_parse = parse_sa_input(
                    user_readable_canonical,
                    expected_arity=bundle.expected_arity,
                    expect_integer=bundle.expect_integer,
                )
                guard_err = validate_raw_symbolic_guards(
                    user_readable_canonical,
                    required_form=bundle.required_ast_form,
                    task_id=bundle.task_id,
                    parsed_exprs=user_parse.parsed_items or (),
                )
                assert guard_err is None, (
                    f"[{node_id} KP={kp} seed={seed}] Canonical answer '{user_readable_canonical}' "
                    f"failed raw structural guard: {guard_err.detail_message}"
                )
                outcome = verify_symbolic_equivalence(
                    user_exprs=user_parse.parsed_items or (),
                    target_exprs=target_exprs,
                    required_form=bundle.required_ast_form,
                )
                assert outcome.is_correct, (
                    f"[{node_id} KP={kp} seed={seed}] Canonical answer '{user_readable_canonical}' "
                    f"failed grading: {outcome.detail_message}"
                )
                assert outcome.reason != "TIMEOUT", (
                    f"[{node_id} KP={kp} seed={seed}] SymPy verification timed out!"
                )
                if user_parse.parsed_items:
                    false_positive_misc = match_student_misconception(
                        user_parse.parsed_items[0], bundle.misconception_diagnostics
                    )
                    assert false_positive_misc is None, (
                        f"[{node_id} KP={kp} seed={seed}] Canonical answer '{user_readable_canonical}' "
                        f"collided with misconception_diagnostics: {false_positive_misc}"
                    )
                if bundle.trap_diagnostics_spec:
                    trap_hit = evaluate_trap_diagnostics(
                        bundle.trap_diagnostics_spec,
                        task_id=bundle.task_id,
                        raw_input=user_readable_canonical,
                        seed_parameters=bundle.seed_parameters,
                        strict=True,
                    )
                    assert trap_hit is None, (
                        f"[{node_id} KP={kp} seed={seed}] Canonical answer '{user_readable_canonical}' "
                        f"triggered trap_diagnostics: {trap_hit}"
                    )
            else:
                canonical_joined = "; ".join(bundle.canonical_expr_strings)
                outcome = grade_submission(
                    raw_input=canonical_joined,
                    target_answers=bundle.canonical_expr_strings,
                    grading_mode=grading_mode,
                    required_form=bundle.required_ast_form,
                    rounding=bundle.rounding,
                    ui_input_type=ui_input_type,
                    correct_option_id=bundle.correct_option_id,
                    part_grading_modes=bundle.part_grading_modes,
                    task_id=bundle.task_id,
                    seed_parameters=bundle.seed_parameters,
                )
                assert outcome.is_correct, (
                    f"[{node_id} KP={kp} seed={seed} mode={grading_mode.value}] "
                    f"Canonical answer '{canonical_joined}' failed grading: {outcome.detail_message}"
                )
                assert canonical_joined not in bundle.misconception_diagnostics, (
                    f"[{node_id} KP={kp} seed={seed}] Canonical answer '{canonical_joined}' "
                    f"collided with misconception_diagnostics key!"
                )
                # Strict trap_diagnostics check: zero NameErrors and canonical answer never triggers a trap
                if bundle.trap_diagnostics_spec:
                    trap_hit = evaluate_trap_diagnostics(
                        bundle.trap_diagnostics_spec,
                        task_id=bundle.task_id,
                        raw_input=canonical_joined,
                        seed_parameters=bundle.seed_parameters,
                        strict=True,
                    )
                    assert trap_hit is None, (
                        f"[{node_id} KP={kp} seed={seed}] Canonical answer '{canonical_joined}' "
                        f"triggered trap_diagnostics: {trap_hit}"
                    )
                target_exprs = ()

            # GATE 5: Unsimplified Prompt Expression Must Be REJECTED by Stage 2 AST Form
            math_segments = re.findall(r"\$([^$]+)\$", bundle.prompt_sa_latex)
            assert len(math_segments) >= 1, (
                f"[{node_id} KP={kp} seed={seed}] prompt_sa_latex must contain at least one $...$ math block"
            )
            if (
                grading_mode == GradingMode.SYMBOLIC_EXACT
                and ui_input_type == "math_input"
                and bundle.required_ast_form
                in (
                    RequiredASTForm.POSITIVE_EXPONENTS_ONLY,
                    RequiredASTForm.SCIENTIFIC_NOTATION,
                    RequiredASTForm.STANDARD_DECIMAL_OR_INT,
                )
            ):
                raw_prompt_expr = _latex_expr_to_lexer_ascii(math_segments[0])
                if "=" not in raw_prompt_expr and ";" not in raw_prompt_expr:
                    try:
                        unsimp_parse = parse_sa_input(raw_prompt_expr, expected_arity=1)
                    except ValueError:
                        unsimp_parse = None
                    if unsimp_parse and unsimp_parse.parsed_items:
                        unsimp_outcome = verify_symbolic_equivalence(
                            user_exprs=unsimp_parse.parsed_items,
                            target_exprs=target_exprs,
                            required_form=bundle.required_ast_form,
                        )
                        assert not unsimp_outcome.is_correct, (
                            f"[{node_id} KP={kp} seed={seed}] Unsimplified prompt '{raw_prompt_expr}' "
                            f"was falsely accepted as CORRECT!"
                        )

            # GATE 6: Socratic Sub-Step Answers Must Never Collide with Misconception Keys
            for soc_step in bundle.socratic_steps:
                for sub_str in soc_step.expected_sub_answer_exprs:
                    if sub_str in set(bundle.canonical_expr_strings):
                        continue
                    assert sub_str not in bundle.misconception_diagnostics, (
                        f"[{node_id} KP={kp} seed={seed}] Socratic sub-step answer '{sub_str}' "
                        f"collided directly with misconception key"
                    )
                    if grading_mode == GradingMode.SYMBOLIC_EXACT and ui_input_type == "math_input":
                        try:
                            sub_parse = parse_sa_input(sub_str, expected_arity=1)
                        except ValueError:
                            sub_parse = None
                        if sub_parse and sub_parse.parsed_items:
                            collided_msg = match_student_misconception(
                                sub_parse.parsed_items[0], bundle.misconception_diagnostics
                            )
                            assert collided_msg is None, (
                                f"[{node_id} KP={kp} seed={seed}] Socratic sub-step answer '{sub_str}' "
                                f"collided with misconception key: {collided_msg}"
                            )

            # GATE 7: Prompt Purity & Display Fraction (\dfrac) Enforcement
            for banned in BANNED_PROMPT_SUBSTRINGS:
                assert banned not in bundle.prompt_sa_latex, (
                    f"[{node_id} KP={kp} seed={seed}] Banned workaround phrase '{banned}' "
                    f"found in prompt_sa_latex: {bundle.prompt_sa_latex}"
                )
            for tex_check in (
                bundle.prompt_sa_latex,
                we.example_prompt_sa_latex,
                we.faded_step_prompt_latex,
                *[s.step_latex for s in we.modelled_steps],
                *(bundle.solution_steps_sa_latex or []),
            ):
                assert r"\frac{" not in tex_check, (
                    f"[{node_id} KP={kp} seed={seed}] Use display-style \\dfrac{{}}{{}} instead of "
                    f"cramped inline \\frac{{}}{{}} in: {tex_check}"
                )

            # GATE 8: Misconception Dictionary Coverage (At Least 2 Distinct Traps Per KP)
            assert len(bundle.misconception_diagnostics) >= 2, (
                f"[{node_id} KP={kp} seed={seed}] Expected at least 2 entries in "
                f"misconception_diagnostics, got {len(bundle.misconception_diagnostics)}"
            )

            # GATE 9: Non-Duplication Between Misconception Feedback and Socratic Hints
            assert len(bundle.socratic_steps) >= 2, (
                f"[{node_id} KP={kp} seed={seed}] Expected at least 2 socratic_steps"
            )
            soc_texts = {s.hint_sa_latex.strip() for s in bundle.socratic_steps}
            for misc_msg in bundle.misconception_diagnostics.values():
                assert misc_msg.strip() not in soc_texts, (
                    f"[{node_id} KP={kp} seed={seed}] Misconception message duplicates Socratic hint: {misc_msg}"
                )

            total_checked += 1

    print(
        f"PASS: Node '{node_id}' passed all 9 Math Academy Quality Gates across {total_checked} seeds (KP 1..4)!"
    )


def main(argv: list[str] | None = None) -> None:
    raw_args = list(sys.argv[1:] if argv is None else argv)
    seeds_per_kp = 50
    filtered: list[str] = []
    i = 0
    while i < len(raw_args):
        tok = raw_args[i]
        if tok == "--seeds" and i + 1 < len(raw_args):
            total_seeds = int(raw_args[i + 1])
            seeds_per_kp = max(1, total_seeds // 4)
            i += 2
        elif tok.startswith("--seeds="):
            total_seeds = int(tok.split("=", 1)[1])
            seeds_per_kp = max(1, total_seeds // 4)
            i += 1
        elif tok == "--nodes":
            i += 1
        else:
            filtered.append(tok)
            i += 1

    if not filtered:
        targets = ["gr8_nor_008"]
    elif filtered in (["--wave1"], ["--all"], ["--all-gr9"]):
        targets = sorted(load_curriculum_graph().get("nodes", {}).keys())
    elif filtered == ["--wave2"]:
        targets = sorted(
            nid for nid in load_curriculum_graph().get("nodes", {}).keys() if nid.startswith("gr9_fin_")
        )
    elif filtered == ["--wave3a"]:
        targets = sorted(
            nid for nid in load_curriculum_graph().get("nodes", {}).keys() if nid.startswith("gr9_exp_")
        )
    else:
        targets = filtered
    for nid in targets:
        verify_node(nid, seeds_per_kp=seeds_per_kp)


if __name__ == "__main__":
    main()
