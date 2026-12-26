# Axiom Cloud Sandbox & Mobile Oversight Setup

This reference documents how `axiom-math-engine` boots and verifies changes
inside **Antigravity Cloud (Linux sandboxes)** while remaining compatible with
local Windows development and **Antigravity Mobile** review.

---

## 1. Cloud Environment Bootstrap (`.agents/environment.json`)

When a new Antigravity Cloud Linux VM starts, `.agents/environment.json`
provisions the workspace automatically:

1. Ensures `python` resolves cleanly on `PATH` alongside `python3`.
2. Creates `<repo_root>/.venv` and upgrades `pip`.
3. Installs `axiom-math-engine` in editable mode with development dependencies
   (`pip install --no-input -e ".[dev]"`), providing `pytest`, `pytest-asyncio`,
   `aiosqlite`, `httpx`, `ruff`, `sympy`, `networkx`, `sqlalchemy`, and `fastapi`.
4. Prepends `<repo_root>/.venv/bin` and `$HOME/.local/bin` to `PATH` and prints
   tool versions for auditability.

Do not remove or alter `.agents/environment.json` unless intentionally updating
the cloud VM bootstrap contract.

---

## 2. Cross-Platform Lifecycle Hooks (`.agents/hooks.json`)

All lifecycle hooks dispatch through `.agents/scripts/axiom_hook_runner.py`,
which resolves the repository root via `Path(__file__).resolve().parents[2]`
and auto-detects the Python interpreter in priority order:

1. `<repo_root>/.venv/bin/python` (Linux / macOS)
2. `<repo_root>/.venv/Scripts/python.exe` (Windows)
3. `sys.executable`

Configured hooks:

- **`PreToolUse` (`safety_guard`, `15s` timeout):** Runs
  `.agents/scripts/axiom_safety_guard.py` before `run_command` executions to
  block direct pushes or merges to `main`/`master`, remote Neon/PostgreSQL
  commands, production deployments (`gcloud run deploy`, `vercel --prod`), and
  unauthorised LLM-costly test suites (`redteam_llm`, `qa_swarm.py`).
- **`PostToolUse` (`post_blueprint_lint`, `30s` timeout):** Runs
  `scripts/lint_blueprint.py` after `write_file` / `edit_file` edits.
- **`Stop` (`stop_gate`, `180s` timeout):** Runs
  `.agents/scripts/axiom_stop_gate.py` across all five fast zero-token
  deterministic checks before allowing an agent turn to finish.

---

## 3. Running Deterministic Verification Gates

Use the cross-platform gate runner from any Linux, macOS, or Windows shell:

```bash
# Fast per-turn scoped deterministic checks
python scripts/run_axiom_gate.py --mode fast

# Fast gate with explicit 200-seed node verification
python scripts/run_axiom_gate.py --mode fast --nodes gr9_pat_001 gr9_pat_002

# Full pre-PR deterministic ship gate (Ruff + Blueprint Lint + Local SQLite DAG + Full Pytest)
python scripts/run_axiom_gate.py --mode full
```

For local Windows PowerShell sessions, `scripts/Invoke-AxiomGate.ps1` remains
available unchanged.

---

## 4. Secret Hygiene & Production Isolation

- **Keep Production Secrets Out of Cloud Sandboxes:** Never inject Neon
  PostgreSQL (`neon.tech`), Google Cloud (`gcloud`), or Vercel production
  credentials into autonomous cloud sandboxes.
- **Local SQLite Only:** Cloud runs verify schema, API behaviour, and DAG parity
  exclusively against local SQLite (`axiom_local.db` in read-only mode or
  ephemeral test SQLite). Before committing, run
  `git checkout -- axiom_local.db` if local checks touched the file.
- **Token Discipline:** `pytest -m redteam_llm` and `scripts/qa_swarm.py` stay
  disabled during normal development turns and may only run when
  `AXIOM_ALLOW_LLM_GATES=1` is explicitly set for a targeted strand-completion
  audit.
