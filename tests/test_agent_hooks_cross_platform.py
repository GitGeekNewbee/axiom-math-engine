"""Deterministic cross-platform contract tests for Antigravity hooks and cloud factory scripts."""

from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
HOOKS_JSON_PATH = REPO_ROOT / ".agents" / "hooks.json"
ENVIRONMENT_JSON_PATH = REPO_ROOT / ".agents" / "environment.json"
HOOK_RUNNER_PATH = REPO_ROOT / ".agents" / "scripts" / "axiom_hook_runner.py"
SAFETY_GUARD_PATH = REPO_ROOT / ".agents" / "scripts" / "axiom_safety_guard.py"
STOP_GATE_PATH = REPO_ROOT / ".agents" / "scripts" / "axiom_stop_gate.py"
CLOUD_SKILL_PATH = REPO_ROOT / ".agents" / "skills" / "axiom-cloud-factory" / "SKILL.md"
CLOUD_SETUP_PATH = REPO_ROOT / ".agents" / "CLOUD_SETUP.md"
GATE_RUNNER_PATH = REPO_ROOT / "scripts" / "run_axiom_gate.py"


def _load_script_module(module_name: str, script_path: Path) -> ModuleType:
    """Dynamically load a standalone script from ``.agents/scripts/`` for unit testing."""
    spec = importlib.util.spec_from_file_location(module_name, script_path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


def _run_safety_guard_subprocess(
    payload: dict[str, Any],
    *,
    cwd: Path,
    extra_env: dict[str, str] | None = None,
    via_runner: bool = True,
) -> tuple[int, dict[str, Any], str]:
    """Invoke ``axiom_safety_guard.py`` (or ``axiom_hook_runner.py --hook safety_guard``) via stdin."""
    env = os.environ.copy()
    env.pop("AXIOM_ALLOW_LLM_GATES", None)
    env.pop("DATABASE_URL", None)
    if extra_env:
        env.update(extra_env)

    cmd = (
        [sys.executable, str(HOOK_RUNNER_PATH), "--hook", "safety_guard"]
        if via_runner
        else [sys.executable, str(SAFETY_GUARD_PATH)]
    )
    proc = subprocess.run(
        cmd,
        input=json.dumps(payload),
        cwd=str(cwd),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=15.0,
        check=False,
    )
    parsed = json.loads(proc.stdout.strip())
    assert isinstance(parsed, dict)
    return proc.returncode, parsed, proc.stderr


@pytest.mark.parametrize(
    "command_line",
    [
        "pytest",
        'pytest -q -m "not redteam_llm"',
        "git push origin feat/stage0",
        "git push -u origin chore/cloud-mobile-factory-prep",
        "git checkout main && git pull origin main",
        "ruff check",
        "python scripts/run_axiom_gate.py --mode fast",
        "python scripts/validate_curriculum_dag.py --database-url sqlite+aiosqlite:///./axiom_local.db",
    ],
)
def test_safety_guard_allows_safe_commands(tmp_path: Path, command_line: str) -> None:
    """Allowed commands must exit 0 and return an allow decision across nested and flat payloads."""
    nested_payload = {
        "hookEventName": "PreToolUse",
        "toolCall": {
            "id": "toolu_test_allow",
            "name": "run_command",
            "args": {"CommandLine": command_line},
        },
    }
    rc, response, _ = _run_safety_guard_subprocess(
        nested_payload,
        cwd=tmp_path,
        extra_env={"AXIOM_CURRENT_BRANCH": "feat/stage0"},
    )
    assert rc == 0
    assert response.get("decision") == "allow"

    flat_payload = {"command": command_line}
    rc_flat, response_flat, _ = _run_safety_guard_subprocess(
        flat_payload,
        cwd=tmp_path,
        extra_env={"AXIOM_CURRENT_BRANCH": "feat/stage0"},
        via_runner=False,
    )
    assert rc_flat == 0
    assert response_flat.get("decision") == "allow"


@pytest.mark.parametrize(
    ("command_line", "extra_env"),
    [
        ("git push origin main", None),
        ("git push origin master", None),
        ("git push -f origin main", None),
        ("git push --force origin HEAD:main", None),
        ("git checkout main && git merge feat/stage0", None),
        ("git merge feat/stage0", {"AXIOM_CURRENT_BRANCH": "main"}),
        ("gh pr merge 42 --squash", None),
        (
            "DATABASE_URL=postgresql://user:secret@ep-cool-morning-123456.eu-central-1.aws.neon.tech/neondb "
            "alembic upgrade head",
            None,
        ),
        (
            "alembic -x url=postgresql+asyncpg://user:secret@ep-test.neon.tech/neondb upgrade head",
            None,
        ),
        (
            "alembic upgrade head",
            {"DATABASE_URL": "postgresql://user:secret@db.remote-prod.example.com:5432/axiom"},
        ),
        (
            "python scripts/seed_curriculum.py",
            {"DATABASE_URL": "postgres://user:secret@ep-prod.aws.neon.tech/neondb"},
        ),
        ("gcloud run deploy axiom-math-engine --region us-central1", None),
        ("vercel --prod", None),
        ("pytest -m redteam_llm", None),
        ("python scripts/qa_swarm.py --nodes gr9_pat_001", None),
    ],
)
def test_safety_guard_denies_dangerous_or_costly_commands(
    tmp_path: Path,
    command_line: str,
    extra_env: dict[str, str] | None,
) -> None:
    """Blocked commands must exit 0 cleanly with top-level JSON decision == 'deny' and a reason."""
    payload = {
        "hookEventName": "PreToolUse",
        "toolCall": {
            "id": "toolu_test_deny",
            "name": "run_command",
            "args": {"CommandLine": command_line},
        },
    }
    rc, response, _ = _run_safety_guard_subprocess(
        payload,
        cwd=tmp_path,
        extra_env=extra_env,
    )
    assert rc == 0
    assert response.get("decision") == "deny"
    reason = response.get("reason")
    assert isinstance(reason, str) and len(reason.strip()) > 0


def test_safety_guard_allows_llm_gates_only_when_explicit_env_flag_set(tmp_path: Path) -> None:
    """AXIOM_ALLOW_LLM_GATES=1 explicitly unlocks redteam_llm and qa_swarm.py for strand gates."""
    for cmd in ("pytest -m redteam_llm", "python scripts/qa_swarm.py --nodes gr9_pat_001"):
        payload = {
            "toolCall": {
                "name": "run_command",
                "args": {"CommandLine": cmd},
            }
        }
        rc, response, _ = _run_safety_guard_subprocess(
            payload,
            cwd=tmp_path,
            extra_env={"AXIOM_ALLOW_LLM_GATES": "1"},
        )
        assert rc == 0
        assert response.get("decision") == "allow"


def test_hook_runner_resolves_repo_root_and_python_across_platforms(tmp_path: Path) -> None:
    """axiom_hook_runner.py must resolve repo root dynamically and prioritise .venv Python paths."""
    runner = _load_script_module("_test_axiom_hook_runner", HOOK_RUNNER_PATH)

    original_cwd = Path.cwd()
    try:
        os.chdir(tmp_path)
        resolved_root = runner.resolve_repo_root()
        detected_py = runner.detect_project_python(resolved_root)
    finally:
        os.chdir(original_cwd)

    assert resolved_root == REPO_ROOT
    assert (resolved_root / "pyproject.toml").is_file()
    assert detected_py.is_file()

    # Verify cross-platform priority order: Linux/macOS -> Windows -> sys.executable
    fake_root = tmp_path / "synthetic_repo"
    linux_py = fake_root / ".venv" / "bin" / "python"
    win_py = fake_root / ".venv" / "Scripts" / "python.exe"

    assert runner.detect_project_python(fake_root) == Path(sys.executable)

    win_py.parent.mkdir(parents=True, exist_ok=True)
    win_py.write_text("", encoding="utf-8")
    assert runner.detect_project_python(fake_root) == win_py

    linux_py.parent.mkdir(parents=True, exist_ok=True)
    linux_py.write_text("", encoding="utf-8")
    assert runner.detect_project_python(fake_root) == linux_py


def test_hooks_json_is_cross_platform_with_positive_integer_timeouts() -> None:
    """Validate .agents/hooks.json schema, cross-platform commands, and integer timeouts."""
    raw_text = HOOKS_JSON_PATH.read_text(encoding="utf-8")
    assert "cmd /c" not in raw_text.lower()
    assert "cd .." not in raw_text
    assert ".venv\\Scripts\\python.exe" not in raw_text

    config = json.loads(raw_text)
    assert isinstance(config, dict) and len(config) >= 3

    seen_events: set[str] = set()
    handler_count = 0

    for group_spec in config.values():
        assert isinstance(group_spec, dict)
        for event_name, entries in group_spec.items():
            if event_name == "enabled":
                continue
            seen_events.add(event_name)
            assert isinstance(entries, list) and entries
            for entry in entries:
                assert isinstance(entry, dict)
                if event_name in ("PreToolUse", "PostToolUse"):
                    matcher = entry.get("matcher")
                    assert isinstance(matcher, str) and matcher.strip()
                    hooks = entry.get("hooks")
                    assert isinstance(hooks, list) and hooks
                else:
                    hooks = [entry]

                for handler in hooks:
                    handler_count += 1
                    cmd = handler.get("command")
                    timeout = handler.get("timeout")
                    assert isinstance(cmd, str) and "axiom_hook_runner.py" in cmd
                    assert isinstance(timeout, int) and not isinstance(timeout, bool)
                    assert timeout > 0

    assert {"PreToolUse", "PostToolUse", "Stop"}.issubset(seen_events)
    assert handler_count == 3


def test_cloud_factory_artifacts_and_preserved_files_exist() -> None:
    """Confirm environment.json, stop gate, gate runner, cloud skill, and docs remain intact."""
    env_cfg = json.loads(ENVIRONMENT_JSON_PATH.read_text(encoding="utf-8"))
    assert "install" in env_cfg and ".venv" in env_cfg["install"]

    stop_gate_source = STOP_GATE_PATH.read_text(encoding="utf-8")
    assert ".venv\\Scripts\\python.exe" not in stop_gate_source
    assert "cmd /c" not in stop_gate_source.lower()

    assert GATE_RUNNER_PATH.is_file()
    assert CLOUD_SKILL_PATH.is_file()
    assert CLOUD_SETUP_PATH.is_file()
    assert "Mobile Checkpoint Card" in CLOUD_SKILL_PATH.read_text(encoding="utf-8")
