#!/usr/bin/env python3
"""Antigravity Stop hook gate for Axiom Math Engine.

Runs fast, zero-token deterministic checks in strict order before allowing the
agent loop to stop. Logs every run to ``.agents/hook_last_run.log`` and caps
forced continuation retries at ``executionNum >= 5``.

Hook stdout contract (protojson):
- Pass / error / non-idle / retry cap reached: ``{}``
- Deterministic check failure: ``{"decision": "continue", "reason": "..."}``
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
AGENTS_DIR = REPO_ROOT / ".agents"
LOG_PATH = AGENTS_DIR / "hook_last_run.log"
VENV_PYTHON = REPO_ROOT / ".venv" / "Scripts" / "python.exe"
VENV_RUFF = REPO_ROOT / ".venv" / "Scripts" / "ruff.exe"

MAX_EXECUTION_NUM = 5
TOTAL_BUDGET_SECONDS = 225.0
MAX_REASON_OUTPUT_CHARS = 1800

NON_RETRYABLE_REASONS = frozenset(
    {
        "ERROR",
        "USER_CANCELED",
        "MAX_INVOCATIONS",
        "MAX_FORCED_INVOCATIONS",
        "MAX_TOKEN_BUDGET_EXCEEDED",
        "TERMINAL_STEP_TYPE",
        "TERMINAL_CUSTOM_HOOK",
        "INJECTED_RESPONSE",
    }
)


def _configure_stdio_utf8() -> None:
    """Ensure stdin/stdout/stderr use UTF-8 on Windows consoles."""
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def _resolve_lint_blueprint_script(repo_root: Path) -> Path:
    """Resolve root ``lint_blueprint.py`` if present, else ``scripts/lint_blueprint.py``."""
    root_candidate = repo_root / "lint_blueprint.py"
    if root_candidate.is_file():
        return root_candidate
    return repo_root / "scripts" / "lint_blueprint.py"


def _collect_changed_python_files(
    repo_root: Path, env: dict[str, str]
) -> tuple[list[str], str | None]:
    """Detect modified, staged, and untracked existing ``.py`` files via git."""
    try:
        proc = subprocess.run(
            ["git", "status", "--porcelain", "-z", "--untracked-files=all"],
            cwd=str(repo_root),
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=15.0,
            check=False,
        )
    except (subprocess.TimeoutExpired, OSError) as exc:
        return [], f"git status failed: {exc}"

    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout).strip()
        return [], f"git status exited {proc.returncode}: {detail}"

    py_files: set[str] = set()
    entries = proc.stdout.split("\0")
    idx = 0
    while idx < len(entries):
        entry = entries[idx]
        idx += 1
        if len(entry) < 4:
            continue
        status_xy = entry[:2]
        rel_path = entry[3:]
        if "R" in status_xy or "C" in status_xy:
            idx += 1
        candidate = repo_root / rel_path
        if candidate.suffix.lower() == ".py" and candidate.is_file():
            py_files.add(rel_path)

    return sorted(py_files), None


def _build_pytest_targets(repo_root: Path, changed_py_files: list[str]) -> list[str]:
    """Build deduplicated, stable-ordered pytest targets for the fast Stop gate.

    Always includes ``tests/test_redteam_personas.py`` (when present), followed by
    any modified, staged, or untracked existing test files matching
    ``tests/test_*.py`` or ``tests/**/test_*.py``.
    """
    targets: list[str] = []
    seen: set[str] = set()

    def _add(rel_posix: str) -> None:
        if rel_posix not in seen:
            seen.add(rel_posix)
            targets.append(rel_posix)

    redteam_rel = "tests/test_redteam_personas.py"
    if (repo_root / redteam_rel).is_file():
        _add(redteam_rel)

    for rel_path in changed_py_files:
        p = Path(rel_path)
        parts = p.parts
        if (
            len(parts) >= 2
            and parts[0] == "tests"
            and p.name.startswith("test_")
            and p.suffix.lower() == ".py"
            and (repo_root / p).is_file()
        ):
            _add(p.as_posix())

    return targets


def _build_check_specs(
    repo_root: Path, changed_py_files: list[str], pytest_targets: list[str]
) -> list[tuple[str, list[str] | None, float]]:
    """Build the ordered list of fast, zero-token deterministic gate checks."""
    lint_script = _resolve_lint_blueprint_script(repo_root)
    verify_script = repo_root / "verify_node.py"
    dag_script = repo_root / "scripts" / "validate_curriculum_dag.py"

    ruff_cmd: list[str] | None = (
        [str(VENV_RUFF), "check", *changed_py_files] if changed_py_files else None
    )
    pytest_cmd: list[str] | None = (
        [str(VENV_PYTHON), "-m", "pytest", "-q", "-m", "not redteam_llm", *pytest_targets]
        if pytest_targets
        else None
    )

    return [
        ("ruff check (changed .py files)", ruff_cmd, 30.0),
        ("scripts/lint_blueprint.py", [str(VENV_PYTHON), str(lint_script)], 30.0),
        ("verify_node.py", [str(VENV_PYTHON), str(verify_script)], 60.0),
        ("scripts/validate_curriculum_dag.py", [str(VENV_PYTHON), str(dag_script)], 30.0),
        ('pytest -q -m "not redteam_llm" (scoped targets)', pytest_cmd, 150.0),
    ]


def _build_utf8_env() -> dict[str, str]:
    """Return subprocess environment enforcing UTF-8 encoding."""
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    return env


def _read_hook_payload() -> tuple[dict[str, Any], str | None]:
    """Parse JSON payload from stdin, returning (payload, error_message)."""
    try:
        raw = sys.stdin.read()
    except Exception as exc:
        return {}, f"Failed to read stdin: {exc}"
    if not raw.strip():
        return {}, None
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError as exc:
        return {}, f"Invalid JSON on stdin: {exc}"
    if not isinstance(parsed, dict):
        return {}, f"Expected JSON object on stdin, got {type(parsed).__name__}"
    return parsed, None


def _write_log(lines: list[str]) -> None:
    """Persist the complete gate run trace to ``.agents/hook_last_run.log``."""
    try:
        LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        LOG_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    except Exception:
        pass


def _trim_excerpt(text: str, limit: int = MAX_REASON_OUTPUT_CHARS) -> str:
    """Return a concise tail excerpt for the hook continuation reason."""
    cleaned = text.strip()
    if len(cleaned) <= limit:
        return cleaned
    return "... (truncated; see .agents/hook_last_run.log) ...\n" + cleaned[-limit:]


def _emit(payload: dict[str, Any]) -> int:
    """Emit strict JSON to stdout and return exit code 0."""
    sys.stdout.write(json.dumps(payload, ensure_ascii=False) + "\n")
    sys.stdout.flush()
    return 0


def main() -> int:
    _configure_stdio_utf8()
    started_at = time.monotonic()
    timestamp = datetime.now(UTC).isoformat()
    log_lines: list[str] = [
        f"=== Axiom Stop Gate Run @ {timestamp} ===",
        f"repo_root={REPO_ROOT}",
        f"python={VENV_PYTHON}",
        f"ruff={VENV_RUFF}",
    ]

    try:
        payload, parse_err = _read_hook_payload()
        if parse_err:
            log_lines.append(f"SKIP: {parse_err}")
            _write_log(log_lines)
            return _emit({})

        execution_num = payload.get("executionNum", 0)
        try:
            execution_num_int = int(execution_num)
        except (TypeError, ValueError):
            execution_num_int = 0

        termination_reason = str(payload.get("terminationReason") or "")
        hook_error = str(payload.get("error") or "")
        fully_idle = payload.get("fullyIdle", True)

        log_lines.append(
            f"input: executionNum={execution_num_int}, "
            f"terminationReason={termination_reason!r}, "
            f"fullyIdle={fully_idle!r}, error={hook_error!r}"
        )

        if hook_error or termination_reason in NON_RETRYABLE_REASONS:
            log_lines.append("DECISION: {} (non-retryable termination reason or error)")
            _write_log(log_lines)
            return _emit({})

        if fully_idle is False:
            log_lines.append("DECISION: {} (agent not fullyIdle)")
            _write_log(log_lines)
            return _emit({})

        if execution_num_int >= MAX_EXECUTION_NUM:
            log_lines.append(
                f"DECISION: {{}} (retry cap reached: executionNum={execution_num_int} >= {MAX_EXECUTION_NUM})"
            )
            _write_log(log_lines)
            return _emit({})

        if not VENV_PYTHON.is_file() or not VENV_RUFF.is_file():
            log_lines.append(
                f"ERROR: Missing venv executable (python_exists={VENV_PYTHON.is_file()}, "
                f"ruff_exists={VENV_RUFF.is_file()}). Failing open with {{}}."
            )
            _write_log(log_lines)
            return _emit({})

        env = _build_utf8_env()
        changed_py_files, git_err = _collect_changed_python_files(REPO_ROOT, env)
        if git_err:
            log_lines.append(f"ERROR: {git_err}. Failing open with {{}}.")
            _write_log(log_lines)
            return _emit({})

        pytest_targets = _build_pytest_targets(REPO_ROOT, changed_py_files)
        log_lines.append(f"changed_py_files={changed_py_files}")
        log_lines.append(f"pytest_targets={pytest_targets}")
        checks = _build_check_specs(REPO_ROOT, changed_py_files, pytest_targets)

        for idx, (label, cmd, step_timeout) in enumerate(checks, start=1):
            log_lines.append(f"\n--- Step {idx}/{len(checks)}: {label} ---")
            if cmd is None:
                skip_msg = (
                    "SKIPPED: no modified, staged, or untracked .py files"
                    if idx == 1
                    else "SKIPPED: no pytest targets found"
                )
                log_lines.append(skip_msg)
                continue

            elapsed = time.monotonic() - started_at
            remaining = TOTAL_BUDGET_SECONDS - elapsed
            if remaining <= 2.0:
                log_lines.append(
                    f"ERROR: Total budget ({TOTAL_BUDGET_SECONDS:.0f}s) exhausted before step {idx} ({label}). "
                    "Failing open with {}."
                )
                _write_log(log_lines)
                return _emit({})

            effective_timeout = min(step_timeout, remaining)
            step_start = time.monotonic()
            log_lines.append(f"cmd: {cmd}")

            try:
                proc = subprocess.run(
                    cmd,
                    cwd=str(REPO_ROOT),
                    env=env,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=effective_timeout,
                    check=False,
                )
            except subprocess.TimeoutExpired as exc:
                step_dur = time.monotonic() - step_start
                log_lines.append(f"TIMEOUT after {step_dur:.2f}s (limit={effective_timeout:.1f}s)")
                if exc.stdout:
                    log_lines.append(f"stdout:\n{exc.stdout}")
                if exc.stderr:
                    log_lines.append(f"stderr:\n{exc.stderr}")
                log_lines.append("DECISION: {} (timeout error — fail open)")
                _write_log(log_lines)
                return _emit({})
            except OSError as exc:
                log_lines.append(f"OSERROR: {exc}")
                log_lines.append("DECISION: {} (execution error — fail open)")
                _write_log(log_lines)
                return _emit({})

            step_dur = time.monotonic() - step_start
            log_lines.append(f"exit_code={proc.returncode} duration={step_dur:.2f}s")
            if proc.stdout:
                log_lines.append(f"stdout:\n{proc.stdout.rstrip()}")
            if proc.stderr:
                log_lines.append(f"stderr:\n{proc.stderr.rstrip()}")

            if proc.returncode != 0:
                combined = "\n".join(
                    part for part in (proc.stdout.strip(), proc.stderr.strip()) if part
                )
                excerpt = _trim_excerpt(combined)
                reason = (
                    f"Axiom Stop gate failed at check {idx}/{len(checks)} ({label}, "
                    f"exit code {proc.returncode}). Fix the deterministic gate failure "
                    f"(full trace in .agents/hook_last_run.log):\n{excerpt}"
                )
                log_lines.append(f"\nDECISION: continue (failed at step {idx}: {label})")
                _write_log(log_lines)
                return _emit({"decision": "continue", "reason": reason})

        total_dur = time.monotonic() - started_at
        log_lines.append(f"\nALL {len(checks)} CHECKS PASSED in {total_dur:.2f}s. DECISION: {{}}")
        _write_log(log_lines)
        return _emit({})

    except Exception as exc:
        log_lines.append(f"UNHANDLED EXCEPTION: {type(exc).__name__}: {exc}")
        log_lines.append("DECISION: {} (fail open)")
        _write_log(log_lines)
        return _emit({})


if __name__ == "__main__":
    sys.exit(main())
