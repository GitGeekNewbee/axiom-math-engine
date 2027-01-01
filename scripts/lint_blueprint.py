#!/usr/bin/env python3
"""
Pre-flight linter for Axiom node blueprints (lesson.md + spec.json).
Run from repo root:
    python scripts/lint_blueprint.py blueprints
"""

import ast
import json
import math
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
UTF8_BOM = b"\xef\xbb\xbf"
DECIMAL_GRADING_MODES = {"currency_rounded", "numeric_rounded"}
GEOMETRY_DIAGRAM_FENCE_TAG = "geometry-diagram"
CARTESIAN_DIAGRAM_FENCE_TAG = "cartesian-diagram"
SOLID_DIAGRAM_FENCE_TAG = "solid-diagram"
REQUIRED_LESSON_DIAGRAM_KEYS: tuple[str, ...] = (
    "version",
    "kind",
    "viewBox",
    "points",
    "segments",
    "angles",
    "altText",
)
LEGACY_PARALLELOGRAM_SHORTHAND_RE = re.compile(
    r"(?:∥|//)m\b|\\parallel\s*\\text\{\s*m\b|(?:\bof\s+)\\parallel\s*m\b"
)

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

VALID_WORKING_MODES = {"single_answer", "guided_steps", "multi_part_scenario"}
VALID_UI_INPUT_TYPES = {
    "math_input",
    "multi_select_chips",
    "single_select_mcq",
    "two_box_bounds",
    "multi_line_steps",
    "multi_part_inputs",
    "statement_reason_picker",
    "sketch_with_self_check",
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
    "SSS", "SAS", "AAS", "AAA", "SSA", "ATP", "DBE",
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


def check_strict_utf8_no_bom_no_mojibake(file_path: Path) -> tuple[str | None, list[str]]:
    """Verify strict UTF-8 encoding with zero BOM, zero U+FFFD, and zero double-encoded mojibake."""
    errors: list[str] = []
    raw_bytes = file_path.read_bytes()
    decode_bytes = raw_bytes
    if raw_bytes.startswith(UTF8_BOM):
        errors.append(
            f"{file_path.name}: UTF-8 BOM detected; save as strict UTF-8 without BOM."
        )
        decode_bytes = raw_bytes[len(UTF8_BOM) :]

    try:
        text = decode_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        errors.append(f"{file_path.name}: Invalid UTF-8 encoding at byte {exc.start}: {exc.reason}.")
        return None, errors

    for idx, line in enumerate(text.splitlines(), start=1):
        remaining = line
        for seq, label in MOJIBAKE_MULTI_SEQUENCES:
            if seq in remaining:
                errors.append(
                    f"{file_path.name} line {idx}: {label} detected; re-save clean UTF-8."
                )
                remaining = remaining.replace(seq, "")
        for ch, label in MOJIBAKE_SINGLE_CHARS:
            if ch in remaining:
                errors.append(
                    f"{file_path.name} line {idx}: {label} detected; re-save clean UTF-8."
                )

    return text, errors


def check_no_raw_python_round_in_source(source: str, *, module_label: str) -> list[str]:
    """AST-scan Python generator source and flag raw Python builtin round() calls."""
    try:
        tree = ast.parse(source, filename=module_label)
    except SyntaxError as exc:
        return [f"{module_label}: SyntaxError while scanning for raw round(): {exc}"]

    bad_lines = sorted(
        {
            node.lineno
            for node in ast.walk(tree)
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "round"
        }
    )
    return [
        (
            f"{module_label} line {lineno}: Raw Python round() is forbidden in financial/decimal "
            "generators (banker's rounding); use round_half_up / round_half_up_2 from "
            "app/generators/spec_engine.py or Decimal(..., ROUND_HALF_UP)."
        )
        for lineno in bad_lines
    ]


def check_no_raw_python_round(module_path: Path) -> list[str]:
    """Flag raw Python round() calls in a financial/decimal generator module on disk."""
    if not module_path.exists():
        return []
    try:
        rel_label = str(module_path.relative_to(REPO_ROOT)).replace("\\", "/")
    except ValueError:
        rel_label = str(module_path)
    return check_no_raw_python_round_in_source(
        module_path.read_text(encoding="utf-8"),
        module_label=rel_label,
    )


def is_geometry_blueprint_node(node_id: str) -> bool:
    """Return True when ``node_id`` belongs to the Euclidean Geometry strand (e.g. ``gr9_ssg_*``)."""
    return bool(node_id) and (node_id.startswith("gr9_ssg_") or "_ssg_" in node_id)


def check_legacy_parallelogram_notation_in_text(text: str, *, location: str) -> list[str]:
    """Guard 5: Flag any primary display text using legacy ``∥m`` instead of canonical ``∥gram``."""
    errors: list[str] = []
    for match in LEGACY_PARALLELOGRAM_SHORTHAND_RE.finditer(text or ""):
        errors.append(
            f"{location}: Legacy parallelogram shorthand {match.group(0)!r} detected; "
            "use canonical '∥gram' (or '\\parallel\\text{gram}') as primary display notation "
            "('∥m' is synonym-only inside normalise_caps_reason)."
        )
    return errors


def _validate_inline_geometry_diagram_block(
    raw_json: str,
    *,
    section_label: str,
    start_line: int,
) -> list[str]:
    """Validate that a fenced ``geometry-diagram`` block contains a well-formed DiagramSpec JSON."""
    errors: list[str] = []
    try:
        parsed = json.loads(raw_json)
    except json.JSONDecodeError as exc:
        return [
            f"lesson.md line {start_line} ({section_label}): Invalid JSON inside "
            f"```{GEOMETRY_DIAGRAM_FENCE_TAG}``` block: {exc.msg}."
        ]
    if not isinstance(parsed, dict):
        return [
            f"lesson.md line {start_line} ({section_label}): "
            f"```{GEOMETRY_DIAGRAM_FENCE_TAG}``` block must contain a JSON object."
        ]
    missing = [k for k in REQUIRED_LESSON_DIAGRAM_KEYS if k not in parsed]
    if missing:
        errors.append(
            f"lesson.md line {start_line} ({section_label}): "
            f"```{GEOMETRY_DIAGRAM_FENCE_TAG}``` block is missing required DiagramSpec keys: "
            f"{', '.join(missing)}."
        )
    elif parsed.get("kind") != "euclidean":
        errors.append(
            f"lesson.md line {start_line} ({section_label}): "
            f"```{GEOMETRY_DIAGRAM_FENCE_TAG}``` block must declare kind='euclidean', "
            f"got {parsed.get('kind')!r}."
        )
    return errors


def _validate_inline_solid_diagram_block(
    raw_json: str,
    *,
    section_label: str,
    start_line: int,
) -> list[str]:
    """Validate that a fenced ``solid-diagram`` block contains a valid ``kind='solid'`` spec."""
    try:
        parsed = json.loads(raw_json)
    except json.JSONDecodeError as exc:
        return [
            f"lesson.md line {start_line} ({section_label}): Invalid JSON inside "
            f"```{SOLID_DIAGRAM_FENCE_TAG}``` block: {exc.msg}."
        ]
    if not isinstance(parsed, dict):
        return [
            f"lesson.md line {start_line} ({section_label}): "
            f"```{SOLID_DIAGRAM_FENCE_TAG}``` block must contain a JSON object."
        ]
    if str(REPO_ROOT) not in sys.path:
        sys.path.insert(0, str(REPO_ROOT))
    from generators.grade9._solids import validate_solid_diagram_spec

    return [
        f"lesson.md line {start_line} ({section_label}): {SOLID_DIAGRAM_FENCE_TAG} validation failed: {verr}"
        for verr in validate_solid_diagram_spec(parsed)
    ]


def _validate_inline_cartesian_diagram_block(
    raw_json: str,
    *,
    section_label: str,
    start_line: int,
) -> list[str]:
    """Validate that a fenced ``cartesian-diagram`` block contains a valid ``kind='cartesian'`` spec."""
    try:
        parsed = json.loads(raw_json)
    except json.JSONDecodeError as exc:
        return [
            f"lesson.md line {start_line} ({section_label}): Invalid JSON inside "
            f"```{CARTESIAN_DIAGRAM_FENCE_TAG}``` block: {exc.msg}."
        ]
    if not isinstance(parsed, dict):
        return [
            f"lesson.md line {start_line} ({section_label}): "
            f"```{CARTESIAN_DIAGRAM_FENCE_TAG}``` block must contain a JSON object."
        ]
    if str(REPO_ROOT) not in sys.path:
        sys.path.insert(0, str(REPO_ROOT))
    from generators.grade9._cartesian_layout import validate_cartesian_spec

    return [
        f"lesson.md line {start_line} ({section_label}): {CARTESIAN_DIAGRAM_FENCE_TAG} validation failed: {verr}"
        for verr in validate_cartesian_spec(parsed)
    ]


def check_geometry_lesson_diagrams(content: str, *, node_id: str = "") -> list[str]:
    """Guard 1: Verify every Worked Example and Watch Out item in a geometry lesson.md has a diagram block.

    Accepts ``geometry-diagram`` (Euclidean), ``solid-diagram`` (3D Solids & 2D Nets),
    or ``cartesian-diagram`` (Cartesian / Transformation Geometry).
    """
    _ = node_id
    errors: list[str] = []
    lines = content.splitlines()

    # Collect (section_kind, heading_text, start_line, body_lines) for Worked Examples and Watch Out items.
    tracked_sections: list[tuple[str, str, int, list[tuple[int, str]]]] = []
    in_fence = False
    in_watch_out = False
    watch_out_heading: tuple[str, int] | None = None
    watch_out_has_subitems = False
    watch_out_body: list[tuple[int, str]] = []
    active_section: tuple[str, str, int, list[tuple[int, str]]] | None = None

    def _flush_active() -> None:
        nonlocal active_section
        if active_section is not None:
            tracked_sections.append(active_section)
            active_section = None

    def _flush_watch_out() -> None:
        nonlocal in_watch_out, watch_out_heading, watch_out_has_subitems, watch_out_body
        if in_watch_out and not watch_out_has_subitems and watch_out_heading is not None:
            tracked_sections.append(
                ("Watch Out item", watch_out_heading[0], watch_out_heading[1], list(watch_out_body))
            )
        in_watch_out = False
        watch_out_heading = None
        watch_out_has_subitems = False
        watch_out_body = []

    for line_no, raw_line in enumerate(lines, start=1):
        stripped = raw_line.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            if active_section is not None:
                active_section[3].append((line_no, raw_line))
            elif in_watch_out:
                watch_out_body.append((line_no, raw_line))
            continue

        if not in_fence and stripped.startswith("## "):
            _flush_active()
            _flush_watch_out()
            heading_title = stripped[3:].strip()
            low = heading_title.lower()
            if "worked example" in low:
                active_section = ("Worked Example", heading_title, line_no, [])
            elif "watch out" in low or "common mistake" in low:
                in_watch_out = True
                watch_out_heading = (heading_title, line_no)
            continue

        if not in_fence and stripped.startswith("### "):
            heading_title = stripped[4:].strip()
            low = heading_title.lower()
            if in_watch_out:
                _flush_active()
                watch_out_has_subitems = True
                active_section = ("Watch Out item", heading_title, line_no, [])
                continue
            if "worked example" in low:
                _flush_active()
                active_section = ("Worked Example", heading_title, line_no, [])
                continue

        if active_section is not None:
            active_section[3].append((line_no, raw_line))
        elif in_watch_out:
            watch_out_body.append((line_no, raw_line))

    _flush_active()
    _flush_watch_out()

    for sec_kind, heading, sec_line, body_lines in tracked_sections:
        diagram_blocks: list[tuple[int, str, str]] = []
        capturing_tag: str | None = None
        block_start = 0
        block_buf: list[str] = []
        for lno, raw_line in body_lines:
            stripped = raw_line.strip()
            if stripped.startswith("```"):
                if capturing_tag is None:
                    fence_tag = stripped[3:].strip().lower()
                    if fence_tag in (
                        GEOMETRY_DIAGRAM_FENCE_TAG,
                        SOLID_DIAGRAM_FENCE_TAG,
                        CARTESIAN_DIAGRAM_FENCE_TAG,
                    ):
                        capturing_tag = fence_tag
                        block_start = lno
                        block_buf = []
                else:
                    diagram_blocks.append((block_start, capturing_tag, "\n".join(block_buf).strip()))
                    capturing_tag = None
                    block_buf = []
            elif capturing_tag is not None:
                block_buf.append(raw_line)

        if capturing_tag is not None:
            errors.append(
                f"lesson.md line {block_start} ({sec_kind} '{heading}'): "
                f"Unclosed ```{capturing_tag}``` fenced block."
            )
        elif not diagram_blocks:
            errors.append(
                f"lesson.md line {sec_line}: Missing required ```{GEOMETRY_DIAGRAM_FENCE_TAG}``` "
                f"(or ```{SOLID_DIAGRAM_FENCE_TAG}``` / ```{CARTESIAN_DIAGRAM_FENCE_TAG}```) "
                f"diagram block in {sec_kind} '{heading}'."
            )
        else:
            for b_line, b_tag, raw_json in diagram_blocks:
                if b_tag == SOLID_DIAGRAM_FENCE_TAG:
                    errors.extend(
                        _validate_inline_solid_diagram_block(
                            raw_json,
                            section_label=f"{sec_kind} '{heading}'",
                            start_line=b_line,
                        )
                    )
                elif b_tag == CARTESIAN_DIAGRAM_FENCE_TAG:
                    errors.extend(
                        _validate_inline_cartesian_diagram_block(
                            raw_json,
                            section_label=f"{sec_kind} '{heading}'",
                            start_line=b_line,
                        )
                    )
                else:
                    errors.extend(
                        _validate_inline_geometry_diagram_block(
                            raw_json,
                            section_label=f"{sec_kind} '{heading}'",
                            start_line=b_line,
                        )
                    )

    return errors


def _walk_json_string_leaves(obj: object, path: str = "") -> list[tuple[str, str]]:
    """Yield ``(json_path, string_value)`` pairs recursively from a parsed JSON object."""
    found: list[tuple[str, str]] = []
    if isinstance(obj, str):
        found.append((path or "<root>", obj))
    elif isinstance(obj, dict):
        for k, v in obj.items():
            next_path = f"{path}.{k}" if path else str(k)
            found.extend(_walk_json_string_leaves(v, next_path))
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            found.extend(_walk_json_string_leaves(item, f"{path}[{idx}]"))
    return found


def lint_lesson_md(md_path: Path, *, node_id: str | None = None) -> list[str]:
    errors: list[str] = []
    if not md_path.exists():
        return [f"Missing required file: {md_path}"]

    content, utf8_errors = check_strict_utf8_no_bom_no_mojibake(md_path)
    errors.extend(utf8_errors)
    if content is None:
        return errors
    lines = content.splitlines()

    if "\u21d2" in content or "\\Rightarrow" in content:
        errors.append("lesson.md: Forbidden implication arrow ('\u21d2' or '\\Rightarrow') found.")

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

        # Guard 5: Reject legacy primary '∥m' parallelogram shorthand in lesson.md display text.
        errors.extend(
            check_legacy_parallelogram_notation_in_text(
                stripped, location=f"lesson.md line {idx}"
            )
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

    effective_node_id = node_id if node_id is not None else md_path.parent.name
    if is_geometry_blueprint_node(effective_node_id):
        errors.extend(check_geometry_lesson_diagrams(content, node_id=effective_node_id))
    errors.extend(check_cartesian_lesson_diagrams(content))
    errors.extend(check_solid_lesson_diagrams(content))

    return errors


def check_solid_lesson_diagrams(content: str) -> list[str]:
    """Validate every fenced ``solid-diagram`` JSON block via ``validate_solid_diagram_spec``."""
    errors: list[str] = []
    lines = content.splitlines()
    in_solid = False
    block_start = 0
    buf: list[str] = []

    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        if not in_solid and stripped == f"```{SOLID_DIAGRAM_FENCE_TAG}":
            in_solid = True
            block_start = idx
            buf = []
            continue
        if in_solid:
            if stripped.startswith("```"):
                raw_json = "\n".join(buf).strip()
                errors.extend(
                    _validate_inline_solid_diagram_block(
                        raw_json,
                        section_label=SOLID_DIAGRAM_FENCE_TAG,
                        start_line=block_start,
                    )
                )
                in_solid = False
                buf = []
            else:
                buf.append(line)

    if in_solid:
        errors.append(
            f"lesson.md line {block_start}: Unclosed ```{SOLID_DIAGRAM_FENCE_TAG}``` block."
        )
    return errors


def check_cartesian_lesson_diagrams(content: str) -> list[str]:
    """Validate every fenced ``cartesian-diagram`` JSON block via ``validate_cartesian_spec``."""
    errors: list[str] = []
    lines = content.splitlines()
    in_cart = False
    block_start = 0
    buf: list[str] = []

    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        if not in_cart and stripped == f"```{CARTESIAN_DIAGRAM_FENCE_TAG}":
            in_cart = True
            block_start = idx
            buf = []
            continue
        if in_cart:
            if stripped.startswith("```"):
                raw_json = "\n".join(buf).strip()
                try:
                    parsed = json.loads(raw_json)
                except json.JSONDecodeError as exc:
                    errors.append(
                        f"lesson.md line {block_start}: Invalid JSON inside "
                        f"```{CARTESIAN_DIAGRAM_FENCE_TAG}``` block: {exc.msg}."
                    )
                else:
                    if not isinstance(parsed, dict):
                        errors.append(
                            f"lesson.md line {block_start}: ```{CARTESIAN_DIAGRAM_FENCE_TAG}``` "
                            "block must contain a JSON object."
                        )
                    else:
                        if str(REPO_ROOT) not in sys.path:
                            sys.path.insert(0, str(REPO_ROOT))
                        from generators.grade9._cartesian_layout import validate_cartesian_spec

                        for verr in validate_cartesian_spec(parsed):
                            errors.append(
                                f"lesson.md line {block_start}: cartesian-diagram validation failed: {verr}"
                            )
                in_cart = False
                buf = []
            else:
                buf.append(line)

    if in_cart:
        errors.append(
            f"lesson.md line {block_start}: Unclosed ```{CARTESIAN_DIAGRAM_FENCE_TAG}``` block."
        )
    return errors


def lint_spec_json(spec_path: Path, expected_node_id: str) -> list[str]:
    errors: list[str] = []
    if not spec_path.exists():
        return [f"Missing required file: {spec_path}"]

    raw, utf8_errors = check_strict_utf8_no_bom_no_mojibake(spec_path)
    errors.extend(utf8_errors)
    if raw is None:
        return errors
    try:
        spec = json.loads(raw)
    except json.JSONDecodeError as exc:
        errors.append(
            f"spec.json: Invalid JSON syntax at line {exc.lineno}, col {exc.colno}: {exc.msg}"
        )
        return errors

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
                if "\u21d2" in step or "\\Rightarrow" in step:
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

    # Guard 5: Reject legacy primary '∥m' parallelogram shorthand anywhere in spec.json.
    for json_path, str_val in _walk_json_string_leaves(spec):
        errors.extend(
            check_legacy_parallelogram_notation_in_text(
                str_val, location=f"spec.json:{json_path}"
            )
        )

    is_financial_or_decimal = (
        bool(task_grading_modes & DECIMAL_GRADING_MODES)
        or "_fin_" in expected_node_id
    )
    gen_mod = spec.get("generator_module")
    if is_financial_or_decimal and isinstance(gen_mod, str) and gen_mod.strip():
        gen_path = REPO_ROOT / Path(*gen_mod.strip().split(".")).with_suffix(".py")
        errors.extend(check_no_raw_python_round(gen_path))

    return errors


def main() -> int:
    raw_args = sys.argv[1:] if len(sys.argv) > 1 else ["blueprints"]
    node_dirs: list[Path] = []
    for arg in raw_args:
        root = Path(arg)
        if not root.exists():
            print(f"Directory not found: {root}")
            return 1
        if (root / "spec.json").exists() or (root / "lesson.md").exists():
            node_dirs.append(root)
        else:
            node_dirs.extend(sorted(p for p in root.iterdir() if p.is_dir()))
    if not node_dirs:
        print(f"No node folders found inside {raw_args}")
        return 1

    total_errors = 0
    for node_dir in node_dirs:
        node_id = node_dir.name
        errs = lint_lesson_md(node_dir / "lesson.md", node_id=node_id) + lint_spec_json(
            node_dir / "spec.json", node_id
        )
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