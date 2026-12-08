#!/usr/bin/env python3
"""
Pre-flight linter for Axiom node blueprints (lesson.md + spec.json).
Run from repo root:
    python scripts/lint_blueprint.py blueprints
"""

import json
import math
import re
import sys
from pathlib import Path

VALID_WORKING_MODES = {"single_answer", "guided_steps", "multi_part_scenario"}
VALID_UI_INPUT_TYPES = {
    "math_input",
    "multi_select_chips",
    "single_select_mcq",
    "two_box_bounds",
    "multi_line_steps",
    "multi_part_inputs",
}
VALID_GRADING_MODES = {
    "symbolic_exact",
    "currency_rounded",
    "numeric_rounded",
    "ratio_exact",
    "set_classification",
    "integer_bounds",
    "per_task",
}
VALID_CALCULATOR_POLICIES = {"allowed", "forbidden"}

US_SPELLINGS = {
    "factorize": "factorise",
    "factorizing": "factorising",
    "factorization": "factorisation",
    "installment": "instalment",
    "installments": "instalments",
    "recognize": "recognise",
    "recognized": "recognised",
    "organize": "organise",
    "analyze": "analyse",
    "summarize": "summarise",
    "memorize": "memorise",
    "standardize": "standardise",
    "visualize": "visualise",
    "color": "colour",
    "center": "centre",
}

ALLOWED_ACRONYMS = {
    "CAPS", "HCF", "LCM", "LCD", "VAT", "BODMAS", "PEMDAS", "EFAL",
    "SA", "HP", "SDT", "SI", "CI", "NB", "LHS", "RHS", "II", "III",
    "IV", "VI", "VII", "VIII", "IX", "XI", "XII", "LED", "TV", "ID",
    "JSON", "SVG", "PDF", "AI", "UI", "PA", "KCC", "ZAR", "USD", "EUR", "GBP",
}


def strip_inline_code_and_latex(text: str) -> str:
    text = re.sub(r"`[^`]*`", "", text)
    text = re.sub(r"\$\$[\s\S]*?\$\$", "", text)
    text = re.sub(r"\$[^$]*\$", "", text)
    return text


def strip_latex_braces(text: str) -> str:
    cleaned = text.replace(r"\{", "").replace(r"\}", "")
    prev = None
    while prev != cleaned:
        prev = cleaned
        cleaned = re.sub(r"\\[a-zA-Z]+(?:\[[^\]]*\])?(?:\{[^{}]*\})+", "", cleaned)
        cleaned = re.sub(r"[\^_]\{[^{}]*\}", "", cleaned)
    return cleaned


def has_legacy_curly_placeholder(text: str) -> bool:
    cleaned = strip_latex_braces(text)
    return "{{" in cleaned or bool(re.search(r"\{[a-zA-Z_]\w*\}", cleaned))


_QUADRATIC_OR_SEP_RE = re.compile(r"(?:\\text\{\s*or\s*\}|(?<=\s)or(?=\s))")


def count_math_equals(line: str) -> int:
    cleaned = re.sub(r"(==|!=|<=|>=|\\neq|\\leq|\\geq|\\le|\\ge)", "", line)
    return cleaned.count("=")


def has_forbidden_multiple_equals(line: str) -> bool:
    """Enforce one '=' per line, exempting two separate equations joined by '\\text{or}' or ' or '."""
    eq_count = count_math_equals(line)
    if eq_count <= 1:
        return False
    if eq_count == 2:
        parts = _QUADRATIC_OR_SEP_RE.split(line)
        if len(parts) == 2 and all(count_math_equals(part) == 1 for part in parts):
            return False
    return True


def lint_lesson_md(md_path: Path) -> list[str]:
    errors: list[str] = []
    if not md_path.exists():
        return [f"Missing required file: {md_path}"]

    content = md_path.read_text(encoding="utf-8")
    lines = content.splitlines()

    if "â‡’" in content or "\\Rightarrow" in content:
        errors.append("lesson.md: Forbidden implication arrow ('â‡’' or '\\Rightarrow') found.")

    required_sections = ["## Key Vocabulary", "## Watch Out"]
    for sec in required_sections:
        if sec.lower() not in content.lower():
            errors.append(f"lesson.md: Missing required section heading containing '{sec}'.")

    in_code_block = False
    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code_block = not in_code_block
            continue
        if in_code_block or not stripped:
            continue

        prose_only = strip_inline_code_and_latex(stripped)
        for us_word, sa_word in US_SPELLINGS.items():
            if re.search(rf"\b{us_word}\b", prose_only, flags=re.IGNORECASE):
                errors.append(
                    f"lesson.md line {idx}: US spelling '{us_word}' detected (use '{sa_word}')."
                )

        for word in re.findall(r"\b[A-Z]{3,}\b", prose_only):
            if word not in ALLOWED_ACRONYMS:
                errors.append(
                    f"lesson.md line {idx}: All-capital word '{word}' is forbidden; use Title Case or bold."
                )

        no_links = re.sub(r"\[[^\]]*\]\([^)]*\)", "", stripped)
        for match in re.finditer(r"(?<![A-Za-z0-9_.])\d+\.\d+(?![A-Za-z0-9_.])", no_links):
            errors.append(
                f"lesson.md line {idx}: Decimal point '{match.group(0)}' detected; use South African decimal comma."
            )

        # Enforce single '=' per line on displayed equations ($$ ... $$) and left-hand Working Steps cells
        if stripped.startswith("$$") and "\\quad" not in stripped and has_forbidden_multiple_equals(stripped):
            errors.append(
                f"lesson.md line {idx}: More than one '=' sign in displayed equation -> {stripped}"
            )
        elif stripped.startswith("|"):
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            if cells and has_forbidden_multiple_equals(cells[0]):
                errors.append(
                    f"lesson.md line {idx}: More than one '=' sign in Working Steps cell -> {cells[0]}"
                )

    return errors


def lint_spec_json(spec_path: Path, expected_node_id: str) -> list[str]:
    errors: list[str] = []
    if not spec_path.exists():
        return [f"Missing required file: {spec_path}"]

    raw = spec_path.read_text(encoding="utf-8")
    try:
        spec = json.loads(raw)
    except json.JSONDecodeError as exc:
        return [f"spec.json: Invalid JSON syntax at line {exc.lineno}, col {exc.colno}: {exc.msg}"]

    required_top = [
        "node_id", "title", "grade", "term", "topic", "generator_module",
        "working_mode", "mastery_streak_required", "streak_reset_policy",
        "review_reps_required", "calculator_policy", "difficulty_ladder",
        "trap_diagnostics", "prerequisite_ids", "fire_credit_weights",
        "is_diagnostic_anchor",
    ]
    for field in required_top:
        if field not in spec:
            errors.append(f"spec.json: Missing required top-level field '{field}'.")

    if spec.get("node_id") != expected_node_id:
        errors.append(
            f"spec.json: node_id '{spec.get('node_id')}' does not match folder name '{expected_node_id}'."
        )

    w_mode = spec.get("working_mode")
    if w_mode not in VALID_WORKING_MODES:
        errors.append(f"spec.json: Invalid working_mode '{w_mode}'.")
    elif w_mode in {"single_answer", "guided_steps"}:
        if spec.get("mastery_streak_required") != 5:
            errors.append(f"spec.json: '{w_mode}' requires mastery_streak_required == 5.")
        if spec.get("streak_reset_policy") != "hard_reset":
            errors.append(f"spec.json: '{w_mode}' requires streak_reset_policy == 'hard_reset'.")
    elif w_mode == "multi_part_scenario":
        if spec.get("mastery_streak_required") != 3:
            errors.append("spec.json: 'multi_part_scenario' requires mastery_streak_required == 3.")
        if spec.get("streak_reset_policy") != "soft_decrement":
            errors.append("spec.json: 'multi_part_scenario' requires streak_reset_policy == 'soft_decrement'.")

    if spec.get("review_reps_required") != 2:
        errors.append("spec.json: review_reps_required must be 2.")

    if spec.get("calculator_policy") not in VALID_CALCULATOR_POLICIES:
        errors.append(f"spec.json: Invalid calculator_policy '{spec.get('calculator_policy')}'.")

    if "target_seconds_per_item" in spec and spec["target_seconds_per_item"] is not None:
        tsi = spec["target_seconds_per_item"]
        if isinstance(tsi, bool) or not isinstance(tsi, (int, float)) or not math.isfinite(float(tsi)) or float(tsi) <= 0:
            errors.append(
                f"spec.json: target_seconds_per_item must be a positive number (or null), got {tsi!r}."
            )

    prereqs = spec.get("prerequisite_ids", [])
    weights = spec.get("fire_credit_weights", {})
    if not isinstance(prereqs, list) or not isinstance(weights, dict):
        errors.append("spec.json: prerequisite_ids must be a list and fire_credit_weights a dict.")
    else:
        if set(prereqs) != set(weights.keys()):
            errors.append(
                f"spec.json: fire_credit_weights keys {sorted(weights.keys())} must match prerequisite_ids {sorted(prereqs)}."
            )
        for pid, weight in weights.items():
            if not isinstance(weight, (int, float)) or not (0.05 <= weight <= 0.6):
                errors.append(
                    f"spec.json: fire_credit_weights['{pid}'] = {weight} should be between 0.05 and 0.6."
                )

        if "prerequisite_weights" in spec and spec["prerequisite_weights"] is not None:
            pw = spec["prerequisite_weights"]
            if not isinstance(pw, dict):
                errors.append("spec.json: prerequisite_weights must be a dict mapping prerequisite_id -> weight.")
            else:
                prereq_set = set(prereqs)
                for pid, edge_w in pw.items():
                    if pid not in prereq_set:
                        errors.append(
                            f"spec.json: prerequisite_weights['{pid}'] references unknown prerequisite not in prerequisite_ids."
                        )
                    elif (
                        isinstance(edge_w, bool)
                        or not isinstance(edge_w, (int, float))
                        or not math.isfinite(float(edge_w))
                        or not (0.0 <= float(edge_w) <= 1.0)
                    ):
                        errors.append(
                            f"spec.json: prerequisite_weights['{pid}'] = {edge_w!r} must be a number in [0.0, 1.0]."
                        )

        if "prerequisite_edges" in spec and spec["prerequisite_edges"] is not None:
            pe = spec["prerequisite_edges"]
            if not isinstance(pe, list):
                errors.append("spec.json: prerequisite_edges must be a list of edge objects.")
            else:
                prereq_set = set(prereqs)
                for entry in pe:
                    if not isinstance(entry, dict) or "prerequisite_id" not in entry:
                        errors.append(
                            "spec.json: prerequisite_edges entries must be objects with 'prerequisite_id'."
                        )
                        continue
                    pid = entry["prerequisite_id"]
                    if pid not in prereq_set:
                        errors.append(
                            f"spec.json: prerequisite_edges entry '{pid}' is not in prerequisite_ids."
                        )
                    if "weight" in entry and entry["weight"] is not None:
                        edge_w = entry["weight"]
                        if (
                            isinstance(edge_w, bool)
                            or not isinstance(edge_w, (int, float))
                            or not math.isfinite(float(edge_w))
                            or not (0.0 <= float(edge_w) <= 1.0)
                        ):
                            errors.append(
                                f"spec.json: prerequisite_edges['{pid}'].weight = {edge_w!r} must be in [0.0, 1.0]."
                            )

    ladder = spec.get("difficulty_ladder", {})
    seen_task_ids: set[str] = set()
    task_grading_modes: set[str] = set()

    for tier_name, tier_obj in ladder.items():
        tasks = tier_obj.get("tasks", [])
        if not tasks:
            errors.append(f"spec.json: Tier '{tier_name}' has no 'tasks' array.")
            continue

        for task in tasks:
            tid = task.get("task_id", "<missing>")
            seen_task_ids.add(tid)

            if task.get("ui_input_type") not in VALID_UI_INPUT_TYPES:
                errors.append(f"spec.json [{tid}]: Invalid ui_input_type '{task.get('ui_input_type')}'.")

            g_mode = task.get("grading_mode")
            if g_mode not in VALID_GRADING_MODES:
                errors.append(f"spec.json [{tid}]: Invalid grading_mode '{g_mode}'.")
            else:
                task_grading_modes.add(g_mode)

            if "target_answer" not in task:
                errors.append(f"spec.json [{tid}]: Missing explicit 'target_answer' field.")

            if "target_seconds_per_item" in task and task["target_seconds_per_item"] is not None:
                task_tsi = task["target_seconds_per_item"]
                if (
                    isinstance(task_tsi, bool)
                    or not isinstance(task_tsi, (int, float))
                    or not math.isfinite(float(task_tsi))
                    or float(task_tsi) <= 0
                ):
                    errors.append(
                        f"spec.json [{tid}]: target_seconds_per_item must be a positive number (or null), got {task_tsi!r}."
                    )

            prompt = task.get("prompt_template", "")
            if not prompt:
                errors.append(f"spec.json [{tid}]: Missing 'prompt_template'.")
            else:
                if has_legacy_curly_placeholder(prompt):
                    errors.append(
                        f"spec.json [{tid}]: Use [[param]] placeholders in prompt_template, not {{param}} -> {prompt}"
                    )
                if prompt[0].islower():
                    errors.append(
                        f"spec.json [{tid}]: prompt_template starts with a lowercase letter -> {prompt}"
                    )

            steps = task.get("solution_steps_template", [])
            if not steps:
                errors.append(f"spec.json [{tid}]: Missing 'solution_steps_template'.")
            for s_idx, step in enumerate(steps, start=1):
                if "â‡’" in step or "\\Rightarrow" in step:
                    errors.append(f"spec.json [{tid}] step {s_idx}: Forbidden arrow found.")
                if has_forbidden_multiple_equals(step):
                    errors.append(
                        f"spec.json [{tid}] step {s_idx}: More than one '=' sign on one line -> {step}"
                    )
                if has_legacy_curly_placeholder(step):
                    errors.append(
                        f"spec.json [{tid}] step {s_idx}: Use [[param]] placeholders instead of {{param}} -> {step}"
                    )

    if len(task_grading_modes) > 1 and spec.get("grading_mode") != "per_task":
        errors.append(
            f"spec.json: Tasks use mixed grading modes {sorted(task_grading_modes)}; set top-level grading_mode to 'per_task'."
        )

    traps = spec.get("trap_diagnostics", [])
    if len(traps) < 2:
        errors.append("spec.json: Provide at least 2 entries in trap_diagnostics.")
    for trap in traps:
        for tid in trap.get("applies_to_tasks", []):
            if tid not in seen_task_ids:
                errors.append(
                    f"spec.json: trap '{trap.get('trap_id')}' references unknown task_id '{tid}'."
                )

    return errors


def main() -> int:
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("blueprints")
    if not root.exists():
        print(f"Directory not found: {root}")
        return 1

    if (root / "spec.json").exists() or (root / "lesson.md").exists():
        node_dirs = [root]
    else:
        node_dirs = sorted(p for p in root.iterdir() if p.is_dir())
    if not node_dirs:
        print(f"No node folders found inside {root}")
        return 1

    total_errors = 0
    for node_dir in node_dirs:
        node_id = node_dir.name
        errs = lint_lesson_md(node_dir / "lesson.md") + lint_spec_json(node_dir / "spec.json", node_id)
        if errs:
            total_errors += len(errs)
            print(f"\n[FAIL] {node_id} ({len(errs)} issues):")
            for err in errs:
                print(f"  - {err}")
        else:
            print(f"[PASS] {node_id}")

    print(f"\nChecked {len(node_dirs)} nodes. Total issues: {total_errors}")
    return 1 if total_errors > 0 else 0


if __name__ == "__main__":
    sys.exit(main())