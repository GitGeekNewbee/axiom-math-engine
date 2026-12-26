#!/usr/bin/env python3
"""Antigravity Stop hook gate for Axiom Math Engine (Cross-Platform).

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
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
AGENTS_DIR = REPO_ROOT / ".agents"
LOG_PATH = AGENTS_DIR / "hook_last_run.log"

MAX_EXECUTION_NUM = 5
TOTAL_BUDGET_SECONDS = 165.0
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


@dataclass(frozen=True)
class ChangedWorkspaceFiles:
    """Categorised modified, staged, and untracked files detected via ``git status``."""

    py_files: list[str]
    blueprint_dirs: list[str]
    node_ids: list[str]
    pytest_targets: list[str]


def _configure_stdio_utf8() -> None:
    """Ensure stdin/stdout/stderr use UTF-8 across Linux, macOS, and Windows."""
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def detect_project_python(repo_root: Path = REPO_ROOT) -> Path:
    """Auto-detect the project Python executable in cross-platform priority order.

    Priority:
    1. ``<repo_root>/.venv/bin/python`` (Linux / macOS)
    2. ``<repo_root>/.venv/Scripts/python.exe`` (Windows)
    3. ``Path(sys.executable)``
    """
    candidates = (
        repo_root / ".venv" / "bin" / "python",
        repo_root / ".venv" / "Scripts" / "python.exe",
    )
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return Path(sys.executable)


def _resolve_lint_blueprint_script(repo_root: Path) -> Path:
    """Resolve root ``lint_blueprint.py`` if present, else ``scripts/lint_blueprint.py``."""
    root_candidate = repo_root / "lint_blueprint.py"
    if root_candidate.is_file():
        return root_candidate
    return repo_root / "scripts" / "lint_blueprint.py"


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


def _collect_changed_workspace_files(
    repo_root: Path, env: dict[str, str]
) -> tuple[ChangedWorkspaceFiles | None, str | None]:
    """Detect modified, staged, and untracked Python, blueprint, node, and test files via git."""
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
        return None, f"git status failed: {exc}"

    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout).strip()
        return None, f"git status exited {proc.returncode}: {detail}"

    py_files: set[str] = set()
    blueprint_dirs: set[str] = set()
    node_ids: set[str] = set()

    entries = proc.stdout.split("\0")
    idx = 0
    while idx < len(entries):
        entry = entries[idx]
        idx += 1
        if len(entry) < 4:
            continue
        status_xy = entry[:2]
        rel_path = entry[3:].replace("\\", "/")
        if "R" in status_xy or "C" in status_xy:
            idx += 1

        candidate = repo_root / rel_path
        parts = Path(rel_path).parts

        if candidate.suffix.lower() == ".py" and candidate.is_file():
            py_files.add(Path(rel_path).as_posix())

        if len(parts) >= 2 and parts[0] == "blueprints":
            node_id = parts[1]
            bp_dir = repo_root / "blueprints" / node_id
            if bp_dir.is_dir():
                blueprint_dirs.add(f"blueprints/{node_id}")
                node_ids.add(node_id)

        if (
            len(parts) >= 3
            and parts[0] == "generators"
            and candidate.suffix.lower() == ".py"
            and not candidate.stem.startswith("_")
        ):
            stem_node_id = candidate.stem
            bp_dir = repo_root / "blueprints" / stem_node_id
            if bp_dir.is_dir():
                blueprint_dirs.add(f"blueprints/{stem_node_id}")
                node_ids.add(stem_node_id)

    sorted_py = sorted(py_files)
    pytest_targets = _build_pytest_targets(repo_root, sorted_py)
    return (
        ChangedWorkspaceFiles(
            py_files=sorted_py,
            blueprint_dirs=sorted(blueprint_dirs),
            node_ids=sorted(node_ids),
            pytest_targets=pytest_targets,
        ),
        None,
    )


def _build_dag_validation_cmd(python_exe: Path, repo_root: Path) -> list[str]:
    """Build the read-only DAG audit command, preferring local ``axiom_local.db`` SQLite."""
    dag_script = repo_root / "scripts" / "validate_curriculum_dag.py"
    local_sqlite = repo_root / "axiom_local.db"
    if local_sqlite.is_file():
        sqlite_url = f"sqlite+aiosqlite:///{local_sqlite.resolve().as_posix()}"
        return [str(python_exe), str(dag_script), "--database-url", sqlite_url]
    return [str(python_exe), str(dag_script)]


def _build_check_specs(
    repo_root: Path,
    python_exe: Path,
    changed: ChangedWorkspaceFiles,
) -> list[tuple[str, list[str] | None, float, str]]:
    """Build the ordered list of 5 fast, zero-token deterministic gate checks."""
    lint_script = _resolve_lint_blueprint_script(repo_root)
    verify_script = repo_root / "verify_node.py"

    ruff_cmd: list[str] | None = (
        [str(python_exe), "-m", "ruff", "check", *changed.py_files]
        if changed.py_files
        else None
    )
    lint_targets = changed.blueprint_dirs if changed.blueprint_dirs else ["blueprints"]
    lint_cmd: list[str] = [str(python_exe), str(lint_script), *lint_targets]

    verify_cmd: list[str] | None = (
        [str(python_exe), str(verify_script), *changed.node_ids]
        if changed.node_ids
        else None
    )
    dag_cmd = _build_dag_validation_cmd(python_exe, repo_root)
    pytest_cmd: list[str] | None = (
        [
            str(python_exe),
            "-m",
            "pytest",
            "-q",
            "-m",
            "not redteam_llm",
            *changed.pytest_targets,
        ]
        if changed.pytest_targets
        else None
    )

    return [
        (
            "ruff check (changed .py files)",
            ruff_cmd,
            30.0,
            "SKIPPED: no modified, staged, or untracked .py files",
        ),
        (
            "scripts/lint_blueprint.py",
            lint_cmd,
            30.0,
            "SKIPPED: no blueprint directories found",
        ),
        (
            "verify_node.py (changed nodes)",
            verify_cmd,
            60.0,
            "SKIPPED: no modified, staged, or untracked curriculum nodes",
        ),
        (
            "scripts/validate_curriculum_dag.py",
            dag_cmd,
            30.0,
            "SKIPPED: no DAG validator target",
        ),
        (
            'pytest -q -m "not redteam_llm" (scoped targets)',
            pytest_cmd,
            135.0,
            "SKIPPED: no pytest targets found",
        ),
    ]


def _build_utf8_env() -> dict[str, str]:
    """Return subprocess environment enforcing UTF-8 encoding."""
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    return env


def _read_hook_payload() -> tuple[dict[str, Any], str | None]:
    """Parse JSON payload from stdin, returning ``(payload, error_message)``."""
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
    python_exe = detect_project_python(REPO_ROOT)
    log_lines: list[str] = [
        f"=== Axiom Stop Gate Run @ {timestamp} ===",
        f"repo_root={REPO_ROOT}",
        f"python={python_exe}",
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

        if not python_exe.is_file():
            log_lines.append(
                f"ERROR: Python executable not found at {python_exe}. Failing open with {{}}."
            )
            _write_log(log_lines)
            return _emit({})

        env = _build_utf8_env()
        changed, git_err = _collect_changed_workspace_files(REPO_ROOT, env)
        if git_err or changed is None:
            log_lines.append(f"ERROR: {git_err}. Failing open with {{}}.")
            _write_log(log_lines)
            return _emit({})

        log_lines.append(f"changed_py_files={changed.py_files}")
        log_lines.append(f"changed_blueprint_dirs={changed.blueprint_dirs}")
        log_lines.append(f"changed_node_ids={changed.node_ids}")
        log_lines.append(f"pytest_targets={changed.pytest_targets}")
        checks = _build_check_specs(REPO_ROOT, python_exe, changed)

        for idx, (label, cmd, step_timeout, skip_msg) in enumerate(checks, start=1):
            log_lines.append(f"\n--- Step {idx}/{len(checks)}: {label} ---")
            if cmd is None:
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
                log_lines.append(
                    f"TIMEOUT after {step_dur:.2f}s (limit={effective_timeout:.1f}s)"
                )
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
        log_lines.append(
            f"\nALL {len(checks)} CHECKS PASSED in {total_dur:.2f}s. DECISION: {{}}"
        )
        _write_log(log_lines)
        return _emit({})

    except Exception as exc:
        log_lines.append(f"UNHANDLED EXCEPTION: {type(exc).__name__}: {exc}")
        log_lines.append("DECISION: {} (fail open)")
        _write_log(log_lines)
        return _emit({})


if __name__ == "__main__":
    sys.exit(main())
