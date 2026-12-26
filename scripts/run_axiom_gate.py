#!/usr/bin/env python3
"""Cross-platform deterministic verification gate runner for Axiom Math Engine.

Python equivalent of ``scripts/Invoke-AxiomGate.ps1`` designed for both
Antigravity Cloud (Linux sandboxes) and local Windows/macOS development:

- ``--mode fast``: Scoped ``ruff check`` on touched Python files, blueprint
  linter on touched blueprints (or ``blueprints``), ``verify_node.py`` on
  explicit/touched nodes, read-only local SQLite DAG validation, and fast
  scoped ``pytest -q -m "not redteam_llm"``.
- ``--mode full``: Scoped ``ruff check`` on touched Python files, full
  ``scripts/lint_blueprint.py blueprints``, ``verify_node.py`` on explicit or
  touched nodes (if any), ``scripts/validate_curriculum_dag.py`` against local
  ``axiom_local.db`` SQLite, and the full deterministic backend ``pytest``
  suite (``-m "not redteam_llm"``).
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class TouchedWorkspaceState:
    """Touched files across uncommitted git status and feature-branch commits vs main."""

    py_files: list[str]
    blueprint_dirs: list[str]
    node_ids: list[str]
    pytest_targets: list[str]


def _configure_stdio_utf8() -> None:
    """Ensure stdout and stderr emit UTF-8 cleanly across Linux and Windows."""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def detect_project_python(repo_root: Path = REPO_ROOT) -> Path:
    """Auto-detect the project Python executable in cross-platform priority order."""
    candidates = (
        repo_root / ".venv" / "bin" / "python",
        repo_root / ".venv" / "Scripts" / "python.exe",
    )
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return Path(sys.executable)


def _build_utf8_env() -> dict[str, str]:
    """Return a subprocess environment enforcing UTF-8 encoding."""
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    return env


def _collect_touched_rel_paths(repo_root: Path, env: dict[str, str]) -> list[str]:
    """Collect touched relative file paths from working tree status and branch diff vs main."""
    touched: set[str] = set()

    status_proc = subprocess.run(
        ["git", "status", "--porcelain", "-z", "--untracked-files=all"],
        cwd=str(repo_root),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if status_proc.returncode == 0:
        entries = status_proc.stdout.split("\0")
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
            touched.add(rel_path)

    for base_ref in ("origin/main", "main"):
        ref_check = subprocess.run(
            ["git", "rev-parse", "--verify", base_ref],
            cwd=str(repo_root),
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        if ref_check.returncode == 0:
            diff_proc = subprocess.run(
                [
                    "git",
                    "diff",
                    "--name-only",
                    "--diff-filter=ACMR",
                    f"{base_ref}...HEAD",
                ],
                cwd=str(repo_root),
                env=env,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
            if diff_proc.returncode == 0:
                for line in diff_proc.stdout.splitlines():
                    cleaned = line.strip().replace("\\", "/")
                    if cleaned:
                        touched.add(cleaned)
            break

    return sorted(touched)


def _analyse_touched_workspace(
    repo_root: Path, env: dict[str, str]
) -> TouchedWorkspaceState:
    """Categorise touched workspace files into Python, blueprint, node, and pytest targets."""
    rel_paths = _collect_touched_rel_paths(repo_root, env)
    py_files: set[str] = set()
    blueprint_dirs: set[str] = set()
    node_ids: set[str] = set()

    for rel_path in rel_paths:
        candidate = repo_root / rel_path
        parts = Path(rel_path).parts

        if candidate.suffix.lower() == ".py" and candidate.is_file():
            py_files.add(Path(rel_path).as_posix())

        if len(parts) >= 2 and parts[0] == "blueprints":
            node_id = parts[1]
            if (repo_root / "blueprints" / node_id).is_dir():
                blueprint_dirs.add(f"blueprints/{node_id}")
                node_ids.add(node_id)

        if (
            len(parts) >= 3
            and parts[0] == "generators"
            and candidate.suffix.lower() == ".py"
            and not candidate.stem.startswith("_")
        ):
            stem_id = candidate.stem
            if (repo_root / "blueprints" / stem_id).is_dir():
                blueprint_dirs.add(f"blueprints/{stem_id}")
                node_ids.add(stem_id)

    sorted_py = sorted(py_files)
    pytest_targets: list[str] = []
    seen_tests: set[str] = set()

    redteam_rel = "tests/test_redteam_personas.py"
    if (repo_root / redteam_rel).is_file():
        seen_tests.add(redteam_rel)
        pytest_targets.append(redteam_rel)

    for py_rel in sorted_py:
        p = Path(py_rel)
        if (
            len(p.parts) >= 2
            and p.parts[0] == "tests"
            and p.name.startswith("test_")
            and (repo_root / p).is_file()
        ):
            posix = p.as_posix()
            if posix not in seen_tests:
                seen_tests.add(posix)
                pytest_targets.append(posix)

    return TouchedWorkspaceState(
        py_files=sorted_py,
        blueprint_dirs=sorted(blueprint_dirs),
        node_ids=sorted(node_ids),
        pytest_targets=pytest_targets,
    )


def _normalise_nodes_arg(raw_nodes: list[str]) -> list[str]:
    """Split comma/whitespace-separated node IDs while preserving order."""
    result: list[str] = []
    seen: set[str] = set()
    for item in raw_nodes:
        for part in item.replace(",", " ").split():
            cleaned = part.strip()
            if cleaned and cleaned not in seen:
                seen.add(cleaned)
                result.append(cleaned)
    return result


def _has_python_module(python_exe: Path, module_name: str, *, env: dict[str, str]) -> bool:
    """Return True if ``module_name`` is importable by ``python_exe``."""
    proc = subprocess.run(
        [
            str(python_exe),
            "-c",
            f"import importlib.util, sys; sys.exit(0 if importlib.util.find_spec({module_name!r}) else 1)",
        ],
        env=env,
        capture_output=True,
        check=False,
    )
    return proc.returncode == 0


def _build_dag_cmd(python_exe: Path, repo_root: Path) -> list[str]:
    """Build the read-only local SQLite DAG validation command."""
    dag_script = repo_root / "scripts" / "validate_curriculum_dag.py"
    local_sqlite = repo_root / "axiom_local.db"
    if local_sqlite.is_file():
        sqlite_url = f"sqlite+aiosqlite:///{local_sqlite.resolve().as_posix()}"
        return [str(python_exe), str(dag_script), "--database-url", sqlite_url]
    return [str(python_exe), str(dag_script)]


def _run_step(
    label: str,
    cmd: list[str] | None,
    *,
    repo_root: Path,
    env: dict[str, str],
    skip_reason: str = "no matching targets",
) -> int:
    """Execute one deterministic gate step, streaming output and reporting pass/fail."""
    print(f"\n==> {label}", flush=True)
    if cmd is None:
        print(f"[SKIP] {label} ({skip_reason})", flush=True)
        return 0

    started = time.monotonic()
    proc = subprocess.run(
        cmd,
        cwd=str(repo_root),
        env=env,
        check=False,
    )
    elapsed = time.monotonic() - started
    if proc.returncode != 0:
        print(
            f"[FAIL] {label} (exit code {proc.returncode}, {elapsed:.2f}s)",
            file=sys.stderr,
            flush=True,
        )
        return proc.returncode

    print(f"[PASS] {label} ({elapsed:.2f}s)", flush=True)
    return 0


def main(argv: list[str] | None = None) -> int:
    _configure_stdio_utf8()
    parser = argparse.ArgumentParser(
        description="Cross-platform deterministic gate runner for Axiom Math Engine."
    )
    parser.add_argument(
        "--mode",
        required=True,
        type=str.lower,
        choices=("fast", "full"),
        help="Verification mode: 'fast' (scoped per-turn gate) or 'full' (full deterministic suite).",
    )
    parser.add_argument(
        "--nodes",
        nargs="*",
        default=[],
        help="Optional node IDs (space- or comma-separated) for targeted 200-seed verify_node checks.",
    )
    parser.add_argument(
        "--ruff-all",
        action="store_true",
        help="Run ruff check across the entire repository instead of touched Python files.",
    )
    args = parser.parse_args(argv)

    python_exe = detect_project_python(REPO_ROOT)
    env = _build_utf8_env()
    touched = _analyse_touched_workspace(REPO_ROOT, env)
    explicit_nodes = _normalise_nodes_arg(args.nodes)
    target_nodes = explicit_nodes if explicit_nodes else touched.node_ids

    print(
        f"Axiom Gate Runner (mode={args.mode}) | repo={REPO_ROOT} | python={python_exe}",
        flush=True,
    )
    overall_start = time.monotonic()

    # Step 1: Ruff lint
    if args.ruff_all:
        ruff_label = "Ruff check (entire repository)"
        ruff_cmd: list[str] | None = [str(python_exe), "-m", "ruff", "check", "."]
    else:
        ruff_label = f"Ruff check ({len(touched.py_files)} touched .py file(s))"
        ruff_cmd = (
            [str(python_exe), "-m", "ruff", "check", *touched.py_files]
            if touched.py_files
            else None
        )
    rc = _run_step(
        ruff_label,
        ruff_cmd,
        repo_root=REPO_ROOT,
        env=env,
        skip_reason="0 touched .py files",
    )
    if rc != 0:
        return rc

    # Step 2: Blueprint linter
    lint_script = REPO_ROOT / "scripts" / "lint_blueprint.py"
    if args.mode == "fast" and touched.blueprint_dirs:
        lint_targets = touched.blueprint_dirs
    else:
        lint_targets = ["blueprints"]
    rc = _run_step(
        f"Blueprint linter ({', '.join(lint_targets)})",
        [str(python_exe), str(lint_script), *lint_targets],
        repo_root=REPO_ROOT,
        env=env,
    )
    if rc != 0:
        return rc

    # Step 3: 200-seed verify_node.py (when explicit --nodes or touched nodes exist)
    verify_script = REPO_ROOT / "verify_node.py"
    verify_cmd = (
        [str(python_exe), str(verify_script), *target_nodes] if target_nodes else None
    )
    rc = _run_step(
        f"Node quality verifier ({', '.join(target_nodes) if target_nodes else 'changed nodes'})",
        verify_cmd,
        repo_root=REPO_ROOT,
        env=env,
        skip_reason="no touched or explicit curriculum nodes",
    )
    if rc != 0:
        return rc

    # Step 4: Read-only Curriculum DAG Audit (local SQLite)
    rc = _run_step(
        "Curriculum DAG audit (scripts/validate_curriculum_dag.py)",
        _build_dag_cmd(python_exe, REPO_ROOT),
        repo_root=REPO_ROOT,
        env=env,
    )
    if rc != 0:
        return rc

    # Step 5: Deterministic Pytest Suite (-m "not redteam_llm")
    if args.mode == "fast":
        pytest_label = (
            f'Scoped deterministic pytest (-m "not redteam_llm", {len(touched.pytest_targets)} file(s))'
        )
        pytest_cmd: list[str] | None = (
            [
                str(python_exe),
                "-m",
                "pytest",
                "-q",
                "-m",
                "not redteam_llm",
                *touched.pytest_targets,
            ]
            if touched.pytest_targets
            else None
        )
    else:
        pytest_label = 'Full deterministic backend pytest suite (-m "not redteam_llm")'
        pytest_cmd = [str(python_exe), "-m", "pytest", "-q", "-m", "not redteam_llm"]
        if _has_python_module(python_exe, "xdist", env=env):
            pytest_cmd.extend(["-n", "auto"])
            pytest_label = (
                'Full deterministic backend pytest suite (-m "not redteam_llm" -n auto)'
            )

    rc = _run_step(
        pytest_label,
        pytest_cmd,
        repo_root=REPO_ROOT,
        env=env,
        skip_reason="no pytest targets found",
    )
    if rc != 0:
        return rc

    total_elapsed = time.monotonic() - overall_start
    print(
        f"\n[GREEN] Axiom {args.mode} deterministic gate passed in {total_elapsed:.2f}s.",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
