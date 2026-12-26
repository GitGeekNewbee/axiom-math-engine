#!/usr/bin/env python3
"""Antigravity PreToolUse safety guardrail for Axiom Math Engine.

Reads the Antigravity ``PreToolUse`` hook JSON payload from ``stdin`` using only
the Python standard library and always exits with code ``0`` so Antigravity
parses the JSON decision cleanly rather than treating a block as a hook crash.

Blocked shell command classes:
1. Direct pushes (including ``--force`` / ``-f``) targeting ``main`` or ``master``.
2. Merging directly into ``main`` or ``master`` (including ``gh pr merge``).
3. Running Alembic migrations or database scripts against remote Neon
   (``neon.tech``) or non-localhost ``postgresql://`` / ``postgres://`` hosts.
4. Deploying directly to production (``gcloud run deploy``, ``vercel --prod``).
5. Running LLM-costly verification gates (``redteam_llm``, ``qa_swarm.py``)
   unless ``AXIOM_ALLOW_LLM_GATES=1`` is explicitly set.
"""

from __future__ import annotations

import ast
import json
import os
import re
import shlex
import subprocess
import sys
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

PROTECTED_BRANCHES: frozenset[str] = frozenset({"main", "master"})
LOCAL_DB_HOSTS: frozenset[str] = frozenset({"localhost", "127.0.0.1", "::1", ""})
DB_ENV_KEYS: tuple[str, ...] = (
    "DATABASE_URL",
    "DIRECT_URL",
    "NEON_DATABASE_URL",
    "POSTGRES_URL",
    "SQLALCHEMY_DATABASE_URI",
)
DB_CLI_PROGS: frozenset[str] = frozenset(
    {"alembic", "psql", "pg_dump", "pg_restore", "createdb", "dropdb"}
)
DB_PYTHON_SCRIPTS: frozenset[str] = frozenset(
    {"seed_curriculum.py", "validate_curriculum_dag.py"}
)
COMMAND_FIELD_NAMES: tuple[str, ...] = ("CommandLine", "commandLine", "command", "cmd")

_ENV_ASSIGN_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=.*$", re.DOTALL)
_POSTGRES_URL_RE = re.compile(
    r"postgres(?:ql)?(?:\+[A-Za-z0-9_]+)?://[^\s'\"`]+",
    re.IGNORECASE,
)
_NEON_HOST_RE = re.compile(r"(?<![A-Za-z0-9_-])(?:[A-Za-z0-9-]+\.)*neon\.tech\b", re.IGNORECASE)


def _configure_stdio_utf8() -> None:
    """Ensure stdin/stdout/stderr use UTF-8 across Linux and Windows."""
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def extract_command_and_env(payload: Mapping[str, Any]) -> tuple[str, dict[str, str]]:
    """Extract shell command text and optional inline env map from a hook payload."""
    extracted_env: dict[str, str] = {}

    def _collect_env(container: Mapping[str, Any]) -> None:
        raw_env = container.get("env")
        if isinstance(raw_env, Mapping):
            for k, v in raw_env.items():
                if isinstance(k, str) and v is not None:
                    extracted_env[k] = str(v)

    _collect_env(payload)

    containers: list[Mapping[str, Any]] = []
    tool_call = payload.get("toolCall")
    if isinstance(tool_call, Mapping):
        _collect_env(tool_call)
        tc_args = tool_call.get("args")
        if isinstance(tc_args, str):
            try:
                parsed_args = json.loads(tc_args)
                if isinstance(parsed_args, Mapping):
                    tc_args = parsed_args
            except json.JSONDecodeError:
                tc_args = None
        if isinstance(tc_args, Mapping):
            _collect_env(tc_args)
            containers.append(tc_args)

    for key in ("tool_input", "toolInput", "args", "input", "parameters"):
        sub = payload.get(key)
        if isinstance(sub, str):
            try:
                parsed_sub = json.loads(sub)
                if isinstance(parsed_sub, Mapping):
                    sub = parsed_sub
            except json.JSONDecodeError:
                sub = None
        if isinstance(sub, Mapping):
            _collect_env(sub)
            containers.append(sub)

    containers.append(payload)

    for container in containers:
        for field_name in COMMAND_FIELD_NAMES:
            value = container.get(field_name)
            if isinstance(value, str) and value.strip():
                return value, extracted_env
            if isinstance(value, list) and all(isinstance(item, str) for item in value):
                joined = " ".join(value).strip()
                if joined:
                    return joined, extracted_env

    return "", extracted_env


def _split_shell_segments(command: str) -> list[str]:
    """Split a shell command string on unquoted ``;``, ``&&``, ``||``, ``|``, ``&``, and newlines."""
    segments: list[str] = []
    buf: list[str] = []
    in_single = False
    in_double = False
    escaped = False
    idx = 0
    length = len(command)

    while idx < length:
        ch = command[idx]
        if escaped:
            buf.append(ch)
            escaped = False
            idx += 1
            continue

        if ch == "\\" and not in_single:
            buf.append(ch)
            escaped = True
            idx += 1
            continue

        if ch == "'" and not in_double:
            in_single = not in_single
            buf.append(ch)
            idx += 1
            continue

        if ch == '"' and not in_single:
            in_double = not in_double
            buf.append(ch)
            idx += 1
            continue

        if not in_single and not in_double:
            two = command[idx : idx + 2]
            if two in ("&&", "||"):
                piece = "".join(buf).strip()
                if piece:
                    segments.append(piece)
                buf.clear()
                idx += 2
                continue
            if ch in (";", "|", "\n", "&"):
                # Preserve redirections like 2>&1 or 1>&2 or &>file
                prev_ch = command[idx - 1] if idx > 0 else ""
                next_ch = command[idx + 1] if idx + 1 < length else ""
                if ch == "&" and (prev_ch == ">" or next_ch == ">"):
                    buf.append(ch)
                    idx += 1
                    continue
                piece = "".join(buf).strip()
                if piece:
                    segments.append(piece)
                buf.clear()
                idx += 1
                continue

        buf.append(ch)
        idx += 1

    tail = "".join(buf).strip()
    if tail:
        segments.append(tail)
    return segments


def _tokenise_segment(segment: str) -> list[str]:
    """Tokenise a single shell command segment safely."""
    stripped = segment.strip()
    while len(stripped) >= 2 and stripped[0] == "(" and stripped[-1] == ")":
        stripped = stripped[1:-1].strip()
    if not stripped:
        return []
    try:
        return shlex.split(stripped, posix=True)
    except ValueError:
        return stripped.split()


def _normalise_prog_name(raw_token: str) -> str:
    """Return lowercase executable base name without Windows extensions."""
    cleaned = raw_token.replace("\\", "/")
    name = Path(cleaned).name.lower()
    for suffix in (".exe", ".cmd", ".bat"):
        if name.endswith(suffix):
            name = name[: -len(suffix)]
            break
    if re.fullmatch(r"python3(?:\.\d+)?", name):
        return "python"
    return name


def _unwrap_command_tokens(
    tokens: list[str], base_env: Mapping[str, str]
) -> tuple[list[str], dict[str, str]]:
    """Strip leading ``VAR=VAL`` assignments and command wrappers (``env``, ``sudo``, ``uv run``)."""
    effective_env = dict(base_env)
    idx = 0
    n = len(tokens)

    while idx < n:
        tok = tokens[idx]
        if _ENV_ASSIGN_RE.match(tok):
            key, val = tok.split("=", 1)
            effective_env[key] = val
            idx += 1
            continue

        prog = _normalise_prog_name(tok)
        if prog == "env":
            idx += 1
            while idx < n:
                t = tokens[idx]
                if t in ("-i", "--ignore-environment", "-0", "--null"):
                    idx += 1
                elif t in ("-u", "--unset", "-C", "--chdir") and idx + 1 < n:
                    idx += 2
                elif _ENV_ASSIGN_RE.match(t):
                    k, v = t.split("=", 1)
                    effective_env[k] = v
                    idx += 1
                else:
                    break
            continue

        if prog in ("command", "nohup", "time"):
            idx += 1
            while idx < n and tokens[idx].startswith("-"):
                idx += 1
            continue

        if prog == "timeout":
            idx += 1
            while idx < n and tokens[idx].startswith("-"):
                if tokens[idx] in ("-k", "--kill-after", "-s", "--signal") and idx + 1 < n:
                    idx += 2
                else:
                    idx += 1
            if idx < n:
                idx += 1  # duration argument
            continue

        if prog == "sudo":
            idx += 1
            while idx < n and tokens[idx].startswith("-"):
                if tokens[idx] in ("-u", "-g", "-C", "-D", "-R", "-T") and idx + 1 < n:
                    idx += 2
                else:
                    idx += 1
            continue

        if prog in ("uv", "poetry") and idx + 1 < n and tokens[idx + 1] == "run":
            idx += 2
            while idx < n and tokens[idx].startswith("-"):
                idx += 1
            continue

        if prog == "npx":
            idx += 1
            while idx < n and tokens[idx].startswith("-"):
                idx += 1
            continue

        if prog in ("pnpm", "yarn") and idx + 1 < n and tokens[idx + 1] == "dlx":
            idx += 2
            continue

        break

    return tokens[idx:], effective_env


def _detect_remote_db_target(texts: Iterable[str]) -> str | None:
    """Return a redacted remote DB identifier if any string targets Neon or non-local Postgres."""
    for text in texts:
        if not text:
            continue
        for match in _POSTGRES_URL_RE.finditer(text):
            raw_url = match.group(0)
            try:
                parts = urlsplit(raw_url)
            except ValueError:
                continue
            host = (parts.hostname or "").lower()
            if host not in LOCAL_DB_HOSTS:
                return f"{parts.scheme}://{host}"
        neon_match = _NEON_HOST_RE.search(text)
        if neon_match:
            return neon_match.group(0).lower()
    return None


def _marker_expr_selects_target(expr: str, target_marker: str = "redteam_llm") -> bool:
    """Evaluate a pytest ``-m`` or ``-k`` boolean expression to see if ``target_marker`` is selected.

    Ensures ``-m "not redteam_llm"`` and ``-m "fast and not redteam_llm"`` are allowed,
    while ``-m redteam_llm`` and ``-m "redteam_llm or slow"`` are blocked.
    """
    cleaned = expr.strip()
    if not cleaned or target_marker not in cleaned:
        return False

    try:
        tree = ast.parse(cleaned, mode="eval")
    except SyntaxError:
        # Conservative fallback if non-Python syntax is passed
        lowered = re.sub(r"\s+", " ", cleaned.lower())
        return f"not {target_marker.lower()}" not in lowered

    def _eval(node: ast.AST) -> bool:
        if isinstance(node, ast.Expression):
            return _eval(node.body)
        if isinstance(node, ast.Name):
            return True
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            return not _eval(node.operand)
        if isinstance(node, ast.BoolOp):
            if isinstance(node.op, ast.And):
                return all(_eval(v) for v in node.values)
            if isinstance(node.op, ast.Or):
                return any(_eval(v) for v in node.values)
        return True

    return _eval(tree)


def _pytest_invokes_redteam_llm(args: list[str]) -> bool:
    """Check whether pytest CLI arguments select ``redteam_llm``."""
    idx = 0
    n = len(args)
    while idx < n:
        arg = args[idx]
        if arg in ("-m", "-k") and idx + 1 < n:
            if _marker_expr_selects_target(args[idx + 1], "redteam_llm"):
                return True
            idx += 2
            continue
        if arg.startswith("-m=") or arg.startswith("-k="):
            if _marker_expr_selects_target(arg.split("=", 1)[1], "redteam_llm"):
                return True
        idx += 1
    return False


def _normalise_git_ref_target(refspec: str) -> str:
    """Extract normalised destination branch name from a git push/fetch refspec."""
    spec = refspec.lstrip("+")
    dst = spec.split(":", 1)[1] if ":" in spec else spec
    if dst.startswith("refs/heads/"):
        dst = dst[len("refs/heads/") :]
    elif dst.startswith("refs/remotes/origin/"):
        dst = dst[len("refs/remotes/origin/") :]
    return dst


def _parse_git_subcommand(args: list[str]) -> tuple[str, list[str]]:
    """Skip global git flags (``-C``, ``-c``, etc.) and return ``(subcommand, sub_args)``."""
    idx = 0
    n = len(args)
    flags_with_value = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--config-env"}
    while idx < n:
        tok = args[idx]
        if tok in flags_with_value and idx + 1 < n:
            idx += 2
            continue
        if tok.startswith("-"):
            idx += 1
            continue
        return tok, args[idx + 1 :]
    return "", []


def _check_git_command(
    args: list[str], active_branch: str | None
) -> tuple[bool, str | None, str | None]:
    """Validate a ``git`` subcommand, returning ``(allowed, reason, updated_branch)``."""
    subcmd, sub_args = _parse_git_subcommand(args)
    if not subcmd:
        return True, None, active_branch

    if subcmd in ("checkout", "switch"):
        idx = 0
        create_reset_flag = False
        positionals: list[str] = []
        while idx < len(sub_args):
            tok = sub_args[idx]
            if tok == "--":
                break
            if tok in ("-B", "-C", "--force-create"):
                create_reset_flag = True
                if idx + 1 < len(sub_args):
                    positionals.append(sub_args[idx + 1])
                    idx += 2
                    continue
            if tok in ("-b", "-c", "--create", "--orphan") and idx + 1 < len(sub_args):
                positionals.append(sub_args[idx + 1])
                idx += 2
                continue
            if not tok.startswith("-"):
                positionals.append(tok)
            idx += 1

        if positionals:
            target = positionals[0]
            if create_reset_flag and target in PROTECTED_BRANCHES:
                return (
                    False,
                    f"Resetting protected branch '{target}' is blocked by Axiom safety policy.",
                    active_branch,
                )
            return True, None, target
        return True, None, active_branch

    if subcmd == "branch":
        if any(flag in sub_args for flag in ("-f", "--force", "-D", "-M")):
            for tok in sub_args:
                if not tok.startswith("-") and tok in PROTECTED_BRANCHES:
                    return (
                        False,
                        f"Force-modifying protected branch '{tok}' is blocked by Axiom safety policy.",
                        active_branch,
                    )
        return True, None, active_branch

    if subcmd == "push":
        push_opts_with_val = {"--repo", "--receive-pack", "--exec", "-o", "--push-option"}
        has_delete = False
        positionals = []
        idx = 0
        while idx < len(sub_args):
            tok = sub_args[idx]
            if tok in push_opts_with_val and idx + 1 < len(sub_args):
                idx += 2
                continue
            if tok in ("-d", "--delete"):
                has_delete = True
                idx += 1
                continue
            if tok.startswith("-"):
                idx += 1
                continue
            positionals.append(tok)
            idx += 1

        refspecs: list[str] = []
        if len(positionals) >= 2:
            refspecs = positionals[1:]
        elif len(positionals) == 1:
            only = positionals[0]
            if (
                ":" in only
                or only.lstrip("+") in PROTECTED_BRANCHES
                or only.lstrip("+").startswith("refs/heads/")
            ):
                refspecs = [only]

        for spec in refspecs:
            target = _normalise_git_ref_target(spec)
            if target in PROTECTED_BRANCHES or (has_delete and spec in PROTECTED_BRANCHES):
                return (
                    False,
                    f"Direct pushes to '{target}' are blocked by Axiom safety policy. "
                    "Push to a scoped feature branch and open a Pull Request.",
                    active_branch,
                )

        if not refspecs and active_branch in PROTECTED_BRANCHES:
            return (
                False,
                f"Direct pushes while on protected branch '{active_branch}' are blocked. "
                "Create and push a feature branch instead.",
                active_branch,
            )
        return True, None, active_branch

    if subcmd == "merge":
        if "--abort" in sub_args or "--quit" in sub_args:
            return True, None, active_branch
        if active_branch in PROTECTED_BRANCHES:
            return (
                False,
                f"Merging directly into '{active_branch}' is blocked by Axiom safety policy. "
                "Open a Pull Request for review instead.",
                active_branch,
            )
        return True, None, active_branch

    if subcmd == "pull":
        positionals = [tok for tok in sub_args if not tok.startswith("-")]
        if active_branch in PROTECTED_BRANCHES and len(positionals) >= 2:
            pulled_ref = _normalise_git_ref_target(positionals[1])
            if pulled_ref not in PROTECTED_BRANCHES:
                return (
                    False,
                    f"Pulling non-main branch '{pulled_ref}' into '{active_branch}' is blocked.",
                    active_branch,
                )
        return True, None, active_branch

    if subcmd == "fetch":
        for tok in sub_args:
            if not tok.startswith("-") and ":" in tok:
                dst = _normalise_git_ref_target(tok)
                if dst in PROTECTED_BRANCHES:
                    return (
                        False,
                        f"Updating local protected branch '{dst}' via fetch refspec is blocked.",
                        active_branch,
                    )
        return True, None, active_branch

    return True, None, active_branch


def _detect_current_git_branch(cwd: str | None = None) -> str | None:
    """Best-effort lookup of the current workspace git branch when needed."""
    override = os.environ.get("AXIOM_CURRENT_BRANCH", "").strip()
    if override:
        return override
    try:
        proc = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            cwd=cwd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=3.0,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if proc.returncode != 0:
        return None
    branch = proc.stdout.strip()
    return branch or None


def evaluate_command(
    command: str,
    *,
    env: Mapping[str, str] | None = None,
    current_branch: str | None = None,
    _depth: int = 0,
) -> tuple[bool, str | None]:
    """Evaluate a shell command string against Axiom PreToolUse safety rules.

    Returns ``(True, None)`` when allowed, or ``(False, reason)`` when denied.
    """
    if not command or not command.strip() or _depth > 4:
        return True, None

    base_env: dict[str, str] = dict(os.environ)
    if env is not None:
        base_env.update({k: str(v) for k, v in env.items()})

    active_branch = current_branch
    segments = _split_shell_segments(command)

    for segment in segments:
        raw_tokens = _tokenise_segment(segment)
        if not raw_tokens:
            continue

        inline_env_before = set(base_env.keys())
        tokens, effective_env = _unwrap_command_tokens(raw_tokens, base_env)

        # Check inline DB env assignments even if no command follows or before any DB command
        inline_db_values = [
            effective_env[key]
            for key in DB_ENV_KEYS
            if key in effective_env
            and (key not in inline_env_before or effective_env[key] != base_env.get(key))
        ]
        inline_remote_db = _detect_remote_db_target(inline_db_values)
        if inline_remote_db:
            return (
                False,
                f"Remote database URL ({inline_remote_db}) is blocked in sandbox runs. "
                "Use local SQLite (axiom_local.db or isolated test SQLite) only.",
            )

        if not tokens:
            continue

        prog = _normalise_prog_name(tokens[0])
        args = tokens[1:]

        # Unwrap subshell invocations: sh -c / bash -c / cmd /c / powershell -Command
        if prog in ("sh", "bash", "zsh", "dash"):
            for idx, tok in enumerate(args):
                if tok == "-c" and idx + 1 < len(args):
                    ok, reason = evaluate_command(
                        args[idx + 1],
                        env=effective_env,
                        current_branch=active_branch,
                        _depth=_depth + 1,
                    )
                    if not ok:
                        return False, reason
                    break
            continue

        if prog == "cmd":
            for idx, tok in enumerate(args):
                if tok.lower() in ("/c", "/k") and idx + 1 < len(args):
                    sub_cmd = " ".join(args[idx + 1 :])
                    ok, reason = evaluate_command(
                        sub_cmd,
                        env=effective_env,
                        current_branch=active_branch,
                        _depth=_depth + 1,
                    )
                    if not ok:
                        return False, reason
                    break
            continue

        if prog in ("powershell", "pwsh"):
            for idx, tok in enumerate(args):
                if tok.lower() in ("-c", "-command") and idx + 1 < len(args):
                    sub_cmd = " ".join(args[idx + 1 :])
                    ok, reason = evaluate_command(
                        sub_cmd,
                        env=effective_env,
                        current_branch=active_branch,
                        _depth=_depth + 1,
                    )
                    if not ok:
                        return False, reason
                    break

        # Unwrap python -m <module> or python <script.py>
        script_name = ""
        if prog == "python":
            p_idx = 0
            py_opts_with_val = {"-W", "-X", "--check-hash-based-pycs"}
            while p_idx < len(args):
                tok = args[p_idx]
                if tok == "-m" and p_idx + 1 < len(args):
                    mod_name = args[p_idx + 1]
                    mod_args = args[p_idx + 2 :]
                    if mod_name == "alembic":
                        prog = "alembic"
                        args = mod_args
                    elif mod_name == "pytest":
                        prog = "pytest"
                        args = mod_args
                    elif mod_name in ("qa_swarm", "scripts.qa_swarm"):
                        script_name = "qa_swarm.py"
                    break
                if tok == "-c" and p_idx + 1 < len(args):
                    snippet = args[p_idx + 1]
                    remote_in_snippet = _detect_remote_db_target([snippet])
                    if remote_in_snippet:
                        return (
                            False,
                            f"Remote database connection ({remote_in_snippet}) is blocked. "
                            "Use local SQLite only.",
                        )
                    if "qa_swarm" in snippet and effective_env.get(
                        "AXIOM_ALLOW_LLM_GATES", ""
                    ).strip() != "1":
                        return (
                            False,
                            "Running qa_swarm via inline Python is blocked unless "
                            "AXIOM_ALLOW_LLM_GATES=1 is explicitly set.",
                        )
                    break
                if tok in py_opts_with_val and p_idx + 1 < len(args):
                    p_idx += 2
                    continue
                if tok.startswith("-"):
                    p_idx += 1
                    continue
                script_name = Path(tok.replace("\\", "/")).name
                args = args[p_idx + 1 :]
                break

        # 1 & 2. Git push / merge guardrails + gh pr merge guardrail
        if prog == "git":
            subcmd, _ = _parse_git_subcommand(args)
            if active_branch is None and subcmd in ("merge", "push", "pull"):
                active_branch = _detect_current_git_branch()
            ok, reason, active_branch = _check_git_command(args, active_branch)
            if not ok:
                return False, reason
            continue

        if prog == "gh":
            non_flag = [t for t in args if not t.startswith("-")]
            if len(non_flag) >= 2 and non_flag[0] == "pr" and non_flag[1] == "merge":
                return (
                    False,
                    "Merging Pull Requests into main/master is blocked in autonomous runs. "
                    "Leave the Pull Request open for human review.",
                )
            if non_flag[:1] == ["api"] and any(
                "/pulls/" in tok and tok.rstrip("/").endswith("/merge") for tok in args
            ):
                return (
                    False,
                    "Merging Pull Requests via GitHub API is blocked in autonomous runs.",
                )
            continue

        # 3. Alembic & remote Neon / non-localhost PostgreSQL guardrails
        if prog in DB_CLI_PROGS or script_name in DB_PYTHON_SCRIPTS:
            env_db_values = [effective_env.get(key, "") for key in DB_ENV_KEYS]
            remote_db = _detect_remote_db_target([*args, *env_db_values])
            if remote_db:
                target_label = prog if prog in DB_CLI_PROGS else script_name
                return (
                    False,
                    f"Running '{target_label}' against remote database '{remote_db}' is blocked. "
                    "Use only local SQLite (axiom_local.db or isolated test SQLite).",
                )

        if prog == "python" and script_name:
            remote_arg_db = _detect_remote_db_target(args)
            if remote_arg_db:
                return (
                    False,
                    f"Running '{script_name}' against remote database '{remote_arg_db}' is blocked. "
                    "Use only local SQLite.",
                )

        # 4. Production deployment guardrails (gcloud run deploy, vercel --prod)
        if prog == "gcloud":
            non_flag = [t for t in args if not t.startswith("-")]
            for i in range(len(non_flag) - 1):
                if non_flag[i] == "run" and non_flag[i + 1] == "deploy":
                    return (
                        False,
                        "Production deployment ('gcloud run deploy') is blocked in autonomous "
                        "cloud runs.",
                    )

        if prog == "vercel":
            if any(
                tok in ("--prod", "--production") or tok.startswith("--prod=")
                for tok in args
            ):
                return (
                    False,
                    "Production deployment ('vercel --prod') is blocked in autonomous cloud runs.",
                )

        # 5. LLM-costly gates (redteam_llm, qa_swarm.py) unless AXIOM_ALLOW_LLM_GATES=1
        allow_llm_gates = effective_env.get("AXIOM_ALLOW_LLM_GATES", "").strip() == "1"
        if not allow_llm_gates:
            if prog in ("qa_swarm", "qa_swarm.py") or script_name == "qa_swarm.py":
                return (
                    False,
                    "LLM-costly suite 'qa_swarm.py' is blocked during standard runs. "
                    "Set AXIOM_ALLOW_LLM_GATES=1 explicitly on strand-completion gates only.",
                )

            if prog in ("pytest", "py.test") and _pytest_invokes_redteam_llm(args):
                return (
                    False,
                    "LLM-costly pytest marker 'redteam_llm' is blocked during standard runs. "
                    "Run deterministic tests (-m \"not redteam_llm\") or set AXIOM_ALLOW_LLM_GATES=1.",
                )

    return True, None


def _emit(payload: dict[str, Any]) -> int:
    """Write top-level JSON decision to stdout and always return exit code 0."""
    sys.stdout.write(json.dumps(payload, ensure_ascii=False) + "\n")
    sys.stdout.flush()
    return 0


def main() -> int:
    _configure_stdio_utf8()
    try:
        raw = sys.stdin.read()
    except Exception:
        return _emit({"decision": "allow"})

    if not raw.strip():
        return _emit({"decision": "allow"})

    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        return _emit({"decision": "allow"})

    if not isinstance(payload, Mapping):
        return _emit({"decision": "allow"})

    command, payload_env = extract_command_and_env(payload)
    if not command:
        return _emit({"decision": "allow"})

    cwd = payload.get("cwd") if isinstance(payload.get("cwd"), str) else None
    current_branch: str | None = None
    if "git" in command:
        current_branch = _detect_current_git_branch(cwd=cwd)

    allowed, reason = evaluate_command(
        command,
        env=payload_env,
        current_branch=current_branch,
    )
    if not allowed:
        return _emit({"decision": "deny", "reason": reason or "Command blocked by safety policy."})
    return _emit({"decision": "allow"})


if __name__ == "__main__":
    sys.exit(main())
