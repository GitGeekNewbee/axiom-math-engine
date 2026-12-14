from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BLUEPRINTS_DIR = ROOT / "blueprints"

# Keys where decimals are expected (e.g. FIRe weights, version numbers, IDs)
SKIP_DECIMAL_KEYS = {
    "weight", "fire_weight", "edge_weight", "version", "schema_version",
    "difficulty", "time_limit", "target_seconds", "mastery_threshold",
}

DECIMAL_POINT_RE = re.compile(r"(?<![A-Za-z0-9_\\])\d+\.\d+(?![A-Za-z0-9_])")
CHAINED_EQUALS_RE = re.compile(r"(?<![<>!=])=(?![=>]).*(?<![<>!=])=(?![=>])")
QUADRATIC_OR_SEP_RE = re.compile(r"(?:\\text\{\s*or\s*\}|(?<=\s)or(?=\s))")
ALL_CAPS_TITLE_RE = re.compile(r"\b[A-Z]{4,}\b")
VALID_UI_INPUT_TYPES = {
    "math_input",
    "multi_select_chips",
    "single_select_mcq",
    "two_box_bounds",
    "multi_line_steps",
    "multi_part_inputs",
    "statement_reason_picker",
}
VALID_GRADING_MODES = {
    "symbolic_exact",
    "currency_rounded",
    "numeric_rounded",
    "ratio_exact",
    "set_classification",
    "integer_bounds",
    "geometry_statement_reason",
    "per_task",
}
ALLOWED_ACRONYMS = {
    "CAPS", "FIRE", "HCF", "LCM", "LCD", "DOTS", "FOIL", "LHS", "RHS",
    "EFAL", "BODMAS", "BEDMAS", "HTML", "JSON", "STEM",
    "SSS", "SAS", "AAS", "AAA", "SSA", "ATP", "DBE",
}
UTF8_BOM = b"\xef\xbb\xbf"
MOJIBAKE_MULTI_SEQUENCES: tuple[tuple[str, str], ...] = (
    ("\ufffd", "Unicode replacement character '\\ufffd'"),
    ("\u00e2\u201a\u00ac", "double-encoded Euro mojibake"),
    ("\u00c2\u00a3", "double-encoded Pound mojibake"),
    ("\u00e2\u20ac\u201c", "double-encoded en-dash mojibake"),
    ("\u00e2\u20ac\u201d", "double-encoded em-dash mojibake"),
)
MOJIBAKE_SINGLE_CHARS: tuple[tuple[str, str], ...] = (
    ("\u00c3", "double-encoded UTF-8 marker '\\u00c3'"),
    ("\u00c2", "double-encoded UTF-8 marker '\\u00c2'"),
)


def _count_math_equals(line: str) -> int:
    cleaned = re.sub(r"(==|!=|<=|>=|\\neq|\\leq|\\geq|\\le|\\ge)", "", line)
    return cleaned.count("=")


def _is_allowed_quadratic_or_line(line: str) -> bool:
    if _count_math_equals(line) != 2:
        return False
    parts = QUADRATIC_OR_SEP_RE.split(line)
    return len(parts) == 2 and all(_count_math_equals(part) == 1 for part in parts)


def walk_strings(obj: object, path: str = "") -> list[tuple[str, str, str]]:
    found: list[tuple[str, str, str]] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            next_path = f"{path}.{k}" if path else str(k)
            if isinstance(v, str):
                found.append((next_path, str(k).lower(), v))
            else:
                found.extend(walk_strings(v, next_path))
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            found.extend(walk_strings(item, f"{path}[{i}]"))
    return found


def validate_spec(spec_path: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    if not spec_path.exists():
        return [f"Missing file: {spec_path}"], warnings

    raw_bytes = spec_path.read_bytes()
    decode_bytes = raw_bytes
    if raw_bytes.startswith(UTF8_BOM):
        errors.append(f"{spec_path.name}: UTF-8 BOM detected; save as strict UTF-8 without BOM.")
        decode_bytes = raw_bytes[len(UTF8_BOM) :]

    try:
        raw_text = decode_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        errors.append(f"{spec_path.name}: Invalid UTF-8 encoding at byte {exc.start}: {exc.reason}")
        return errors, warnings

    for idx, line in enumerate(raw_text.splitlines(), start=1):
        remaining = line
        for seq, label in MOJIBAKE_MULTI_SEQUENCES:
            if seq in remaining:
                errors.append(f"{spec_path.name} line {idx}: {label} detected; re-save clean UTF-8.")
                remaining = remaining.replace(seq, "")
        for ch, label in MOJIBAKE_SINGLE_CHARS:
            if ch in remaining:
                errors.append(f"{spec_path.name} line {idx}: {label} detected; re-save clean UTF-8.")

    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        errors.append(f"Invalid JSON in {spec_path}: {exc}")
        return errors, warnings

    if not isinstance(data, dict):
        return [f"Top-level JSON must be an object: {spec_path}"], warnings

    folder_id = spec_path.parent.name
    declared_id = data.get("node_id") or data.get("id")
    if declared_id and declared_id != folder_id:
        errors.append(f"ID mismatch: folder is '{folder_id}' but spec declares '{declared_id}'")

    ladder = data.get("difficulty_ladder")
    if isinstance(ladder, dict):
        for tier_obj in ladder.values():
            if not isinstance(tier_obj, dict):
                continue
            for task in tier_obj.get("tasks", []) or []:
                if not isinstance(task, dict):
                    continue
                tid = task.get("task_id", "<missing>")
                ui_type = task.get("ui_input_type")
                if ui_type is not None and ui_type not in VALID_UI_INPUT_TYPES:
                    errors.append(f"spec.json [{tid}]: Invalid ui_input_type '{ui_type}'.")
                g_mode = task.get("grading_mode")
                if g_mode is not None and g_mode not in VALID_GRADING_MODES:
                    errors.append(f"spec.json [{tid}]: Invalid grading_mode '{g_mode}'.")

    for field_path, key_name, text in walk_strings(data):
        # 1. Decimal point check inside math/instruction strings
        if key_name not in SKIP_DECIMAL_KEYS and not text.startswith(("http://", "https://")):
            if DECIMAL_POINT_RE.search(text):
                warnings.append(
                    f"{field_path}: contains a decimal point (check SA decimal comma rule) -> {text[:80]!r}"
                )

        # 2. Chained equals on a single line (e.g. "2x = 6 = 3"), exempting SA quadratic 'or' lines
        if key_name in {"step", "steps", "solution", "working", "latex", "expression", "answer"}:
            for line in text.splitlines():
                if CHAINED_EQUALS_RE.search(line) and not _is_allowed_quadratic_or_line(line):
                    warnings.append(
                        f"{field_path}: multiple '=' signs on one line -> {line[:80]!r}"
                    )

        # 3. ALL-CAPS heading check
        if key_name in {"title", "heading", "name", "label"}:
            caps_words = [w for w in ALL_CAPS_TITLE_RE.findall(text) if w not in ALLOWED_ACRONYMS]
            if caps_words:
                warnings.append(
                    f"{field_path}: ALL-CAPS word(s) {caps_words} in heading -> {text!r}"
                )

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description="Pre-flight validator for Axiom spec.json blueprints.")
    parser.add_argument("nodes", nargs="+", help="Node IDs to validate (e.g. gr9_alg_006 gr9_alg_007)")
    args = parser.parse_args()

    total_errors = 0
    total_warnings = 0

    for node_id in args.nodes:
        spec_path = BLUEPRINTS_DIR / node_id / "spec.json"
        errors, warnings = validate_spec(spec_path)
        total_errors += len(errors)
        total_warnings += len(warnings)

        if errors:
            print(f"[FAIL] {node_id}")
            for err in errors:
                print(f"  ERROR: {err}")
        elif warnings:
            print(f"[WARN] {node_id} ({len(warnings)} review item(s))")
        else:
            print(f"[PASS] {node_id}")

        for warn in warnings:
            print(f"  WARN:  {warn}")

    print(f"\nSummary: {len(args.nodes)} node(s) checked | {total_errors} error(s) | {total_warnings} warning(s)")
    return 1 if total_errors > 0 else 0


if __name__ == "__main__":
    sys.exit(main())