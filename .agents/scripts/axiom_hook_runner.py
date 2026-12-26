#!/usr/bin/env python3
"""Cross-platform Antigravity hook dispatcher for Axiom Math Engine.

Resolves the repository root dynamically from ``__file__`` without relying on
``cd ..`` or the caller's working directory, detects the project virtual
environment Python executable across Linux, macOS, and Windows, and dispatches
lifecycle hooks while forwarding ``stdin``, ``stdout``, ``stderr``, and exit
codes cleanly.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

SUPPORTED_HOOKS: tuple[str, ...] = (
    "safety_guard",
    "post_blueprint_lint",
    "stop_gate",
)


def resolve_repo_root() -> Path:
    """Resolve the repository root dynamically via ``Path(__file__).resolve().parents[2]``."""
    return Path(__file__).resolve().parents[2]


def detect_project_python(repo_root: Path | None = None) -> Path:
    """Auto-detect the project Python executable in cross-platform priority order.

    Priority:
    1. ``<repo_root>/.venv/bin/python`` (Linux / macOS)
    2. ``<repo_root>/.venv/Scripts/python.exe`` (Windows)
    3. ``Path(sys.executable)``
    """
    root = resolve_repo_root() if repo_root is None else repo_root.resolve()
    candidates = (
        root / ".venv" / "bin" / "python",
        root / ".venv" / "Scripts" / "python.exe",
    )
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return Path(sys.executable)


def build_utf8_env(base_env: dict[str, str] | None = None) -> dict[str, str]:
    """Return a subprocess environment enforcing UTF-8 I/O."""
    env = dict(os.environ if base_env is None else base_env)
    env["PYTHONUTF8"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    return env


def _resolve_lint_blueprint_script(repo_root: Path) -> Path:
    """Resolve root ``lint_blueprint.py`` if present, else ``scripts/lint_blueprint.py``."""
    root_candidate = repo_root / "lint_blueprint.py"
    if root_candidate.is_file():
        return root_candidate
    return repo_root / "scripts" / "lint_blueprint.py"


def _extract_edited_blueprint_target(repo_root: Path, stdin_bytes: bytes) -> list[str]:
    """Determine target blueprint argument(s) from a ``PostToolUse`` payload if present.

    If a single ``blueprints/<node_id>/...`` file was edited and that blueprint
    folder exists, returns ``["blueprints/<node_id>"]`` for fast targeted linting;
    otherwise returns ``["blueprints"]``.
    """
    if not stdin_bytes.strip():
        return ["blueprints"]
    try:
        payload = json.loads(stdin_bytes.decode("utf-8", errors="replace"))
    except json.JSONDecodeError:
        return ["blueprints"]
    if not isinstance(payload, dict):
        return ["blueprints"]

    args_candidates: list[dict[str, Any]] = []
    tool_call = payload.get("toolCall")
    if isinstance(tool_call, dict) and isinstance(tool_call.get("args"), dict):
        args_candidates.append(tool_call["args"])
    for key in ("args", "tool_input", "toolInput", "input", "parameters"):
        val = payload.get(key)
        if isinstance(val, dict):
            args_candidates.append(val)
    args_candidates.append(payload)

    raw_path: str | None = None
    for candidate in args_candidates:
        for field_name in ("TargetFile", "targetFile", "file_path", "filePath", "path"):
            val = candidate.get(field_name)
            if isinstance(val, str) and val.strip():
                raw_path = val.strip()
                break
        if raw_path:
            break

    if not raw_path:
        return ["blueprints"]

    normalised = raw_path.replace("\\", "/")
    try:
        candidate_path = Path(normalised)
        if not candidate_path.is_absolute():
            candidate_path = (repo_root / candidate_path).resolve()
        else:
            candidate_path = candidate_path.resolve()
        rel = candidate_path.relative_to(repo_root.resolve())
        parts = rel.parts
    except (OSError, ValueError):
        parts = tuple(p for p in normalised.split("/") if p)

    if len(parts) >= 2 and parts[0] == "blueprints":
        node_dir = repo_root / "blueprints" / parts[1]
        if node_dir.is_dir():
            return [f"blueprints/{parts[1]}"]

    return ["blueprints"]


def _run_passthrough_script(
    python_exe: Path,
    script_path: Path,
    *,
    repo_root: Path,
    stdin_bytes: bytes,
    env: dict[str, str],
) -> int:
    """Execute a child Python hook script, forwarding stdin, stdout, stderr, and exit code."""
    proc = subprocess.run(
        [str(python_exe), str(script_path)],
        input=stdin_bytes,
        cwd=str(repo_root),
        env=env,
        capture_output=True,
        check=False,
    )
    if proc.stdout:
        sys.stdout.buffer.write(proc.stdout)
        sys.stdout.buffer.flush()
    if proc.stderr:
        sys.stderr.buffer.write(proc.stderr)
        sys.stderr.buffer.flush()
    return proc.returncode


def _run_post_blueprint_lint(
    python_exe: Path,
    *,
    repo_root: Path,
    stdin_bytes: bytes,
    env: dict[str, str],
) -> int:
    """Run ``scripts/lint_blueprint.py`` for ``PostToolUse``, routing diagnostics to stderr."""
    lint_script = _resolve_lint_blueprint_script(repo_root)
    targets = _extract_edited_blueprint_target(repo_root, stdin_bytes)
    proc = subprocess.run(
        [str(python_exe), str(lint_script), *targets],
        cwd=str(repo_root),
        env=env,
        capture_output=True,
        check=False,
    )
    if proc.stdout:
        sys.stderr.buffer.write(proc.stdout)
    if proc.stderr:
        sys.stderr.buffer.write(proc.stderr)
    sys.stderr.buffer.flush()

    if proc.returncode == 0:
        sys.stdout.buffer.write(b"{}\n")
        sys.stdout.buffer.flush()
    return proc.returncode


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Cross-platform Antigravity lifecycle hook runner for Axiom Math Engine."
    )
    parser.add_argument(
        "--hook",
        required=True,
        choices=SUPPORTED_HOOKS,
        help="Lifecycle hook target to execute.",
    )
    args = parser.parse_args(argv)

    repo_root = resolve_repo_root()
    python_exe = detect_project_python(repo_root)
    env = build_utf8_env()
    stdin_bytes = sys.stdin.buffer.read()

    if args.hook == "safety_guard":
        script = repo_root / ".agents" / "scripts" / "axiom_safety_guard.py"
        return _run_passthrough_script(
            python_exe,
            script,
            repo_root=repo_root,
            stdin_bytes=stdin_bytes,
            env=env,
        )

    if args.hook == "post_blueprint_lint":
        return _run_post_blueprint_lint(
            python_exe,
            repo_root=repo_root,
            stdin_bytes=stdin_bytes,
            env=env,
        )

    if args.hook == "stop_gate":
        script = repo_root / ".agents" / "scripts" / "axiom_stop_gate.py"
        return _run_passthrough_script(
            python_exe,
            script,
            repo_root=repo_root,
            stdin_bytes=stdin_bytes,
            env=env,
        )

    return 0


if __name__ == "__main__":
    sys.exit(main())
