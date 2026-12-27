---
name: axiom-cloud-factory
description: >-
  Codifies the autonomous Antigravity Cloud (Linux sandbox) and Antigravity
  Mobile oversight workflow for axiom-math-engine, enforcing clean branch
  bootstrap, local SQLite isolation, zero-token deterministic turn gates,
  and the Mobile Checkpoint Card summary format.
---

# Axiom Cloud Factory & Mobile Oversight Standard

Activate this skill whenever executing autonomous or remote tasks inside an
**Antigravity Cloud (Linux sandbox)** session or preparing deliverables for
review from **Antigravity Mobile**. Pair it with
`axiom-caps-node-author` whenever authoring or modifying CAPS curriculum
blueprints, generators, graders, or classroom UX flows.

---

## 1. Mandatory Git Sync & Scoped Feature Branches

1. **Sync Cleanly From `origin/main` First:**
   ```bash
   git fetch origin
   git checkout main && git pull origin main
   ```
2. **Create a Scoped Feature Branch Immediately:**
   - Curriculum / product features: `feat/<concise-scope>`
   - Defect fixes & hardening: `fix/<concise-scope>`
   - Tooling, docs & infrastructure: `chore/<concise-scope>`
3. **Protect `main` at All Times:**
   - Never commit directly to `main`.
   - Never merge into `main` (locally or via `gh pr merge`).
   - Never push directly or force-push to `main` or `master`.
   - Push only the scoped feature branch and open a Pull Request against `main`
     for human review.

---

## 2. Sandbox Isolation & Local SQLite Discipline

- **Preserve Cloud Bootstrap & Hooks:** Keep `.agents/environment.json`,
  `.agents/hooks.json`, and `.agents/scripts/` intact.
- **Local SQLite Only:** Run tests and read-only DAG checks exclusively against
  local SQLite (`axiom_local.db` or isolated ephemeral test SQLite).
- **Zero Production Mutations or Secrets in Cloud Sandboxes:**
  - Never run Alembic migrations, `scripts/seed_curriculum.py`, or database
    commands against Neon PostgreSQL (`neon.tech`) or any non-localhost
    `postgresql://` / `postgres://` host.
  - Never run production deployment commands (`gcloud run deploy`,
    `vercel --prod`).
  - Keep Neon, GCP, and Vercel production credentials out of cloud sandboxes.
- **Clean SQLite Working Tree Before Commit:** Always verify `git status` and
  discard any accidental local database mutations with
  `git checkout -- axiom_local.db` before committing.

---

## 3. Token Discipline & Deterministic Gate Cadence

- **Every Turn — Fast Zero-Token Deterministic Gate:**
  Enforced automatically by `.agents/scripts/axiom_stop_gate.py` (and runnable
  on demand via `python scripts/run_axiom_gate.py --mode fast`):
  1. Scoped `ruff check` on modified/added Python files
  2. `scripts/lint_blueprint.py` on modified/added blueprints
  3. `verify_node.py` (200 seeds, KP1–KP4) on modified/added nodes
  4. `scripts/validate_curriculum_dag.py` (read-only local SQLite parity & cycle audit)
  5. Fast scoped `pytest -q -m "not redteam_llm"` (`tests/test_redteam_personas.py`
     plus touched test files)
- **Before Every Push / PR — Full Deterministic Ship Gate:**
  Run `python scripts/run_axiom_gate.py --mode full` and confirm:
  - `0` Ruff errors across all touched Python files
  - `0` blueprint lint issues across all compiled nodes
  - `PASS` on `scripts/validate_curriculum_dag.py` (`0` cycles, exact parity)
  - Full deterministic backend `pytest -q -m "not redteam_llm"` passing with `0` failures
- **Explicit Strand-Completion Only — LLM Quota Gates:**
  Never run `pytest -m redteam_llm` or `scripts/qa_swarm.py` during routine
  cloud turns. Those suites remain blocked by `axiom_safety_guard.py` unless
  `AXIOM_ALLOW_LLM_GATES=1` is explicitly authorised for newly built or modified
  nodes at a strand-completion gate (never bulk `--all` runs).

---

## 4. South African Language, Pedagogy & Baseline Guardrails

- Use South African / British English spelling everywhere (`programme`,
  `analyse`, `finalise`, `categorise`, `normalise`, `factorise`, `colour`,
  `centre`).
- Use calm Title Case headings (never all-capital words except approved acronyms
  such as `CAPS`, `DAG`, `FSM`, `UX`, `API`, `UI`, `SA`, `PR`).
- Refer to school staff strictly as **teachers** or **educators** (never
  `colleagues`).
- Preserve all `v0.5-prebeta-classroom-ux` classroom baselines (`app/curriculum/atp.py`,
  `"Patterns, Functions and Algebra"` Grade 9 strand labels,
  `app/services/print_studio_normaliser.py`, 3-window leaderboards +
  `personal_standing` + XP Anti-Farming guard, paper-first Attempt 1 + capped
  1-slip retry fork, and grouped class unlocks).

---

## 5. Mandatory Mobile Checkpoint Card

End **every** completed or blocked autonomous run with this exact compact card
so the reviewer on **Antigravity Mobile** can audit and approve in seconds:

```markdown
### Mobile Checkpoint Card

- **Status:** `Ready for Review` | `Blocked — Needs Decision`
- **Branch:** `<branch-name>` (PR: <pull-request-url-or-pending>)
- **Summary:**
  - <Concrete change 1>
  - <Concrete change 2>
  - <Concrete change 3>

| Gate | Result | Detail |
| :--- | :--- | :--- |
| Ruff | PASS / FAIL | `<count> touched .py files clean` |
| Blueprint Lint | PASS / FAIL | `<N> nodes checked, 0 issues` |
| Verify Node | PASS / SKIP / FAIL | `<nodes verified or N/A (no node changes)>` |
| DAG Validation | PASS / FAIL | `<59/59 Grade 9 nodes, 116/116 edges, 0 cycles>` |
| Pytest (Deterministic) | PASS / FAIL | `<passed> passed, <failed> failed` |

- **Next Decision Needed:**
  1. <Short option 1 — e.g., Review and merge PR #N into `main`>
  2. <Short option 2 — e.g., Reply with follow-up scope on `<branch-name>`>
```
