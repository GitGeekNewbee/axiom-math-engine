"""Engine support for Wave 1+ blueprint spec.json schemas.

Provides:
- ``[[param]]`` placeholder interpolation (zero collision with LaTeX ``{}`` braces).
- South African CAPS formatting and number-theory helpers referenced by specs.
- Locked mastery rule loading and validation from ``curriculum_graph.json`` / ``spec.json``.
- Display-fraction normalization (``\\frac`` -> ``\\dfrac``).
"""

from __future__ import annotations

import json
import math
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

_PLACEHOLDER_RE = re.compile(r"\[\[([a-zA-Z_]\w*)\]\]")
_EXACT_SINGLE_PLACEHOLDER_RE = re.compile(r"^\[\[([a-zA-Z_]\w*)\]\]$")
_INLINE_FRAC_RE = re.compile(r"(?<!\\)\\frac\{")

REPO_ROOT = Path(__file__).resolve().parents[2]
BLUEPRINTS_DIR = REPO_ROOT / "blueprints"
CURRICULUM_GRAPH_PATH = REPO_ROOT / "curriculum_graph.json"

LOCKED_MASTERY_RULES: dict[str, tuple[int, str]] = {
    "single_answer": (5, "hard_reset"),
    "guided_steps": (5, "hard_reset"),
    "multi_part_scenario": (3, "soft_decrement"),
}


def validate_locked_mastery_rules(
    working_mode: str,
    mastery_streak_required: int,
    streak_reset_policy: str,
    *,
    node_id: str = "<unknown>",
) -> None:
    """Enforce the locked mastery rules from spec.json.

    - ``single_answer`` / ``guided_steps`` -> 5 consecutive with ``hard_reset``.
    - ``multi_part_scenario`` -> 3 consecutive with ``soft_decrement``.
    """
    if working_mode not in LOCKED_MASTERY_RULES:
        raise ValueError(
            f"[{node_id}] Unsupported working_mode '{working_mode}'. "
            f"Expected one of {sorted(LOCKED_MASTERY_RULES)}."
        )
    expected_streak, expected_policy = LOCKED_MASTERY_RULES[working_mode]
    if mastery_streak_required != expected_streak or streak_reset_policy != expected_policy:
        raise ValueError(
            f"[{node_id}] Locked mastery rule violation for working_mode='{working_mode}': "
            f"expected (streak={expected_streak}, policy='{expected_policy}'), "
            f"got (streak={mastery_streak_required}, policy='{streak_reset_policy}')."
        )


def interpolate_template(template: str, params: dict[str, Any]) -> str:
    """Replace ``[[param]]`` tokens using ``params`` without touching LaTeX ``{}`` braces."""

    def _replace(match: re.Match[str]) -> str:
        key = match.group(1)
        if key not in params:
            raise KeyError(
                f"Missing parameter '{key}' required by template: {template!r}"
            )
        val = params[key]
        if isinstance(val, list):
            return "; ".join(str(item) for item in val)
        return str(val)

    return _PLACEHOLDER_RE.sub(_replace, template)


def interpolate_target_answer(
    target_answer: str | list[str],
    params: dict[str, Any],
) -> str | list[str]:
    """Interpolate a spec ``target_answer`` string or list using ``[[param]]`` tokens.

    If ``target_answer`` is a single token like ``"[[expected_sets]]"`` whose parameter
    value is a Python list, the list of strings is returned directly.
    """
    if isinstance(target_answer, list):
        return [interpolate_template(item, params) for item in target_answer]

    exact = _EXACT_SINGLE_PLACEHOLDER_RE.match(target_answer.strip())
    if exact:
        key = exact.group(1)
        if key not in params:
            raise KeyError(f"Missing target_answer parameter '{key}'.")
        val = params[key]
        if isinstance(val, list):
            return [str(x) for x in val]
        return str(val)

    return interpolate_template(target_answer, params)


def has_unresolved_placeholders(text: str) -> bool:
    """Return True if any ``[[...]]`` token remains uninterpolated."""
    return bool(_PLACEHOLDER_RE.search(text))


def to_display_latex(text: str) -> str:
    """Upgrade inline ``\\frac{`` to display-style ``\\dfrac{`` and keep USD symbols SaLatexMath-safe."""
    out = _INLINE_FRAC_RE.sub(r"\\dfrac{", text)
    # SaLatexMath (protected) splits on any '$' character, including '\$'.
    # Replace escaped currency '\$' with '\text{USD}\,' so inline $...$ delimiters stay balanced.
    out = out.replace(r"\$", r"\text{USD}\,")
    return out


def format_sa_thousands(value: int | float, decimal_places: int = 0) -> str:
    """Format an integer or decimal with South African space thousands and decimal comma."""
    if decimal_places <= 0:
        return f"{int(round(value)):,}".replace(",", " ")
    formatted = f"{float(value):,.{decimal_places}f}"
    int_part, frac_part = formatted.split(".")
    return f"{int_part.replace(',', ' ')},{frac_part}"


def format_sa_decimal(value: float | int, decimal_places: int = 2) -> str:
    """Format a number with South African decimal comma and fixed decimal places."""
    return f"{float(value):.{decimal_places}f}".replace(".", ",")


def frac_or_sa_decimal(num: int, den: int, display_form: str) -> str:
    """Render ``num / den`` either as a display fraction or a clean SA terminating decimal."""
    if display_form == "fraction":
        return rf"\dfrac{{{num}}}{{{den}}}"
    val = num / den
    formatted = f"{val:.6f}".rstrip("0").rstrip(".")
    return formatted.replace(".", ",")


def is_perfect_square(n: int) -> bool:
    """Return True iff ``n`` is a non-negative perfect square."""
    if n < 0:
        return False
    root = math.isqrt(n)
    return root * root == n


def max_prime_factor(n: int) -> int:
    """Return the largest prime factor of ``|n|`` (or 1 if ``|n| <= 1``)."""
    rem = abs(int(n))
    if rem <= 1:
        return 1
    largest = 1
    factor = 2
    while factor * factor <= rem:
        while rem % factor == 0:
            largest = factor
            rem //= factor
        factor += 1 if factor == 2 else 2
    if rem > 1:
        largest = rem
    return largest


def v2(n: int) -> int:
    """Return the 2-adic valuation (exponent of 2 in prime factorisation of ``n``)."""
    val = abs(int(n))
    if val == 0:
        return 0
    count = 0
    while val % 2 == 0:
        count += 1
        val //= 2
    return count


def format_prime_factorisation_latex(e2: int, e3: int, e5: int, e7: int) -> str:
    """Format prime factorisation with SA ``\\times`` and omitted exponent 1."""
    parts: list[str] = []
    for base, exp in ((2, e2), (3, e3), (5, e5), (7, e7)):
        if exp == 1:
            parts.append(str(base))
        elif exp > 1:
            parts.append(f"{base}^{{{exp}}}")
    return r" \times ".join(parts) if parts else "1"


def format_prime_factorisation_ascii(e2: int, e3: int, e5: int, e7: int) -> str:
    """Format prime factorisation in ASCII syntax accepted by ``parse_sa_input``."""
    parts: list[str] = []
    for base, exp in ((2, e2), (3, e3), (5, e5), (7, e7)):
        if exp == 1:
            parts.append(str(base))
        elif exp > 1:
            parts.append(f"{base}^{exp}")
    return " * ".join(parts) if parts else "1"


@lru_cache(maxsize=1)
def load_curriculum_graph() -> dict[str, Any]:
    """Load and cache ``curriculum_graph.json`` if present."""
    if not CURRICULUM_GRAPH_PATH.exists():
        return {"schema_version": "2.0", "node_count": 0, "nodes": {}}
    return json.loads(CURRICULUM_GRAPH_PATH.read_text(encoding="utf-8"))


@lru_cache(maxsize=64)
def load_node_spec(node_id: str) -> dict[str, Any]:
    """Load, validate locked mastery rules, and cache ``blueprints/<node_id>/spec.json``."""
    spec_path = BLUEPRINTS_DIR / node_id / "spec.json"
    if not spec_path.exists():
        raise FileNotFoundError(f"Blueprint spec not found for node '{node_id}': {spec_path}")
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    validate_locked_mastery_rules(
        working_mode=str(spec["working_mode"]),
        mastery_streak_required=int(spec["mastery_streak_required"]),
        streak_reset_policy=str(spec["streak_reset_policy"]),
        node_id=node_id,
    )
    return spec


def has_node_spec(node_id: str) -> bool:
    """Return True if a Wave 1+ ``spec.json`` blueprint exists for ``node_id``."""
    return (BLUEPRINTS_DIR / node_id / "spec.json").exists()


def load_lesson_markdown(node_id: str) -> str | None:
    """Load the full Markdown lesson content from ``blueprints/<node_id>/lesson.md`` if present."""
    lesson_path = BLUEPRINTS_DIR / node_id / "lesson.md"
    if not lesson_path.exists():
        return None
    return lesson_path.read_text(encoding="utf-8")


def _try_parse_float_part(raw: str) -> float | None:
    s = raw.strip()
    s = re.sub(r"^\$+|\$+$", "", s).strip()
    s = re.sub(
        r"^\s*(?:\\text\{\s*(?:R|USD|EUR|GBP)\s*\}|\\\$|R|\$|€|£|USD|EUR|GBP)\s*",
        "",
        s,
        flags=re.IGNORECASE,
    ).strip()
    s = re.sub(
        r"\s*(?:%|km/h|km|kpa|min|minutes|hours|hrs|hr|h|years|year|days|day|litres|litre|l|ml|rands|rand)\s*$",
        "",
        s,
        flags=re.IGNORECASE,
    ).strip()
    s = s.replace(r"\,", "").replace(r"\ ", "").replace(" ", "").replace("{,}", ".")
    if "," in s and "." in s:
        s = s.replace(",", "")
    elif "," in s:
        s = s.replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def _flex_gcd(*args: Any) -> int:
    if len(args) == 1 and isinstance(args[0], (list, tuple, set)):
        return math.gcd(*(int(x) for x in args[0]))
    return math.gcd(*(int(x) for x in args))


def _flex_lcm(*args: Any) -> int:
    if len(args) == 1 and isinstance(args[0], (list, tuple, set)):
        return math.lcm(*(int(x) for x in args[0]))
    return math.lcm(*(int(x) for x in args))


def evaluate_trap_diagnostics(
    trap_specs: list[dict[str, Any]] | None,
    *,
    task_id: str | None,
    raw_input: str,
    seed_parameters: dict[str, Any] | None = None,
    strict: bool = False,
) -> str | None:
    """Evaluate spec.json ``trap_diagnostics`` against a student submission.

    Returns the exact ``feedback`` string from the first matching trap, or ``None``.
    When ``strict=True``, re-raises ``NameError`` so verifiers catch unbound variables.
    """
    if not trap_specs:
        return None

    params = dict(seed_parameters or {})
    cleaned = raw_input.strip()
    parts = [p.strip() for p in cleaned.split(";")] if ";" in cleaned else [cleaned]
    part_floats = [_try_parse_float_part(p) for p in parts]
    first_float = part_floats[0] if part_floats else None

    def _pf(idx: int, default: float = float("nan")) -> float:
        if 0 <= idx < len(part_floats) and part_floats[idx] is not None:
            return float(part_floats[idx])  # type: ignore[arg-type]
        if first_float is not None:
            return float(first_float)
        return default

    # Build a rich, safe evaluation namespace matching all spec.json trigger_condition schemas
    ns: dict[str, Any] = {
        "abs": abs,
        "round": round,
        "min": min,
        "max": max,
        "int": int,
        "float": float,
        "len": len,
        "gcd": _flex_gcd,
        "lcm": _flex_lcm,
        "task_id": task_id or params.get("task_id", ""),
    }
    ns.update(params)

    # Helpful parameter aliases referenced in trigger_condition expressions across multi-task specs
    if "original_value" not in ns:
        if "original" in params:
            ns["original_value"] = params["original"]
        elif "price_cents" in params:
            ns["original_value"] = float(params["price_cents"]) / 100.0
        elif "value" in params:
            ns["original_value"] = params["value"]
    if "speed" not in ns and "speed_kmh" in params:
        ns["speed"] = params["speed_kmh"]
    if "hours_dec" not in ns and "whole_h" in params and "rem_min" in params:
        ns["hours_dec"] = float(params["whole_h"]) + float(params["rem_min"]) / 60.0
    if "x1" not in ns:
        if "litres_100" in params and "litres_avail" in params:
            ns["x1"] = params["litres_100"]
            ns["y1"] = 100
            ns["x2"] = params["litres_avail"]
        elif "ml_1" in params and "cost_1" in params and "ml_2" in params:
            ns["x1"] = params["ml_1"]
            ns["y1"] = params["cost_1"]
            ns["x2"] = params["ml_2"]
        elif "s1" in params and "t1" in params:
            ns["x1"] = params["s1"]
            ns["y1"] = params["t1"]
        elif "v1" in params and "p1" in params:
            ns["x1"] = params["v1"]
            ns["y1"] = params["p1"]
    if "w1" not in ns and "v1" in params and "p1" in params and "v2" in params:
        ns["w1"] = params["v1"]
        ns["d1"] = params["p1"]
        ns["w2"] = params["v2"]

    # Submitted value bindings
    val_scalar = first_float if first_float is not None else float("nan")
    ns["submitted_val"] = val_scalar
    ns["submitted_value"] = val_scalar
    ns["submitted_choice"] = cleaned
    ns["selected_choice"] = cleaned
    ns["submitted_ratio"] = re.sub(r"^\$+|\$+$", "", cleaned).replace(" ", "")
    ns["selected_sets"] = {
        re.sub(r"^\$+|\$+$", "", tok.strip()).strip()
        for tok in re.split(r"[;,]", cleaned)
        if tok.strip()
    }
    ns["submitted_share_1"] = _pf(0)
    ns["submitted_share_2"] = _pf(1)
    ns["submitted_k"] = _pf(0)
    ns["submitted_future_a"] = _pf(0)
    ns["submitted_cost_2"] = _pf(1)
    ns["submitted_y2"] = _pf(1)
    ns["submitted_cash_vat"] = _pf(1)
    ns["submitted_total_hp"] = _pf(1)
    ns["submitted_speed"] = _pf(1)
    ns["submitted_price"] = _pf(1)
    ns["submitted_time"] = _pf(0)
    ns["submitted_minutes"] = _pf(2)
    ns["submitted_graph"] = parts[-1] if parts else ""
    ns["submitted_status"] = parts[-1] if parts else ""

    # Task-aware bindings for multi-part tasks where part indices vary
    if task_id == "hp_four_step_standard":
        ns["submitted_a"] = _pf(2)
    elif task_id == "hp_rounding_monthly_instalment":
        ns["submitted_a"] = _pf(1)
    elif task_id == "hp_total_paid_and_extra_interest":
        ns["submitted_a"] = _pf(1)
        ns["submitted_total_hp"] = _pf(1)
    else:
        ns["submitted_a"] = _pf(0)

    if len(part_floats) == 2 and part_floats[0] is not None and part_floats[1] is not None:
        ns["lower_bound"] = int(round(part_floats[0]))
        ns["upper_bound"] = int(round(part_floats[1]))
    else:
        ns["lower_bound"] = None
        ns["upper_bound"] = None

    if "simplified_value" not in ns:
        if "n" in params and isinstance(params["n"], (int, float)):
            ns["simplified_value"] = params["n"]
        elif params.get("variant") == "zero_over_den":
            ns["simplified_value"] = 0
        else:
            ns["simplified_value"] = None

    if "inputs" not in ns:
        in_vals = [params[k] for k in ("a", "b", "c") if k in params and isinstance(params[k], (int, float))]
        if in_vals:
            ns["inputs"] = in_vals
    if "asked_metric" not in ns and task_id:
        ns["asked_metric"] = "HCF" if "hcf" in task_id else ("LCM" if "lcm" in task_id else "")

    for trap in trap_specs:
        applies = trap.get("applies_to_tasks") or []
        if task_id and applies and task_id not in applies:
            continue
        cond = str(trap.get("trigger_condition", "")).strip()
        if not cond:
            continue
        # Skip non-Python pseudo-code clauses (e.g. "(or a * var + b)") unless valid Python
        try:
            compiled = compile(cond, "<trap_condition>", "eval")
        except SyntaxError:
            continue
        try:
            matched = bool(eval(compiled, {"__builtins__": {}}, ns))  # noqa: S307
        except NameError:
            # Multi-task 'or' conditions (e.g. "clause_task_a or clause_task_b") may reference
            # parameters belonging to the sibling task in the second branch. Evaluate each
            # top-level 'or' branch independently and only raise in strict mode if NONE resolve.
            if " or " in cond:
                branches = cond.split(" or ")
                evaluated_any = False
                matched = False
                last_err: NameError | None = None
                for branch in branches:
                    try:
                        b_code = compile(branch.strip(), "<trap_branch>", "eval")
                        b_res = bool(eval(b_code, {"__builtins__": {}}, ns))  # noqa: S307
                        evaluated_any = True
                        if b_res:
                            matched = True
                            break
                    except NameError as exc:
                        last_err = exc
                    except Exception:
                        continue
                if not evaluated_any and strict and last_err is not None:
                    raise last_err
            else:
                if strict:
                    raise
                continue
        except Exception:
            continue
        if matched:
            return str(trap["feedback"])

    return None

