# Axiom Adaptive Mathematics Engine Backend

Axiom is an adaptive mathematics learning backend for South African school learners in Grades 4 through 12, aligned with the Department of Basic Education (DBE) Curriculum and Assessment Policy Statement (CAPS).

## Current Release Milestone (`v0.5-prebeta-classroom-ux`)

- **Verified Baseline (26 December 2026 — Ahead of 13 January 2027 Grade 9 Live Classroom Beta at Harvest Combined School):**
  - **Release Tag:** `v0.5-prebeta-classroom-ux` (Backend `main` `23fd178`; Frontend `main` `bad81d0`)
  - **Live Endpoints:** Frontend (Vercel) `https://axiom-frontend-cyan.vercel.app` (HTTP 200); Backend (Google Cloud Run) `https://axiom-math-engine-364807343834.us-central1.run.app` (OpenAPI live with `/v1/practice/leaderboard`; curriculum endpoints auth-protected)
  - **Migrations:** Latest Alembic migration is `003_classroom_ux_slip_and_class_unlock` (`alembic_version.version_num` widened to `VARCHAR(128)` on Neon; zero new migrations added in `v0.5-prebeta-classroom-ux`)
  - **Verification:** `pytest -q -m "not redteam_llm"` (**493 passed, 0 failed**), `scripts/validate_curriculum_dag.py` (**PASS** — 53/53 compiled Grade 9 nodes, 107/107 weighted edges, 0 cycles, 0 self-loops, 0 dangling edges), `verify_node.py` (200 seeds, KP1–KP4) on `gr9_pat_001`–`gr9_pat_003` (0 findings), and `ruff` (0 errors across modified/added files)

## Architectural Highlights

- **Continuous CAPS Knowledge Graph & Grade 9 ATP Pacing:** Consolidates `259` Intermediate Phase nodes (Grades 4–6), `194` Senior Phase nodes (Grades 7–9), and `152` FET Phase nodes (Grades 10–12) with 53 compiled Grade 9 blueprints (`107` weighted prerequisite edges) and deterministic DBE CAPS Grade 9 ATP pacing (`app/curriculum/atp.py`, Terms 1–4, `atp_order` 1–53). Grade 9 `FUNCTIONS_PATTERNS_CALCULUS` maps to **`"Patterns, Functions and Algebra"`** across all human-readable strand labels (zero `"Calculus"` strings in Grade 9 payloads).
- **Multi-Strand Entropy-Minimising Placement:** Bisects six canonical macro-strands independently up to the learner's enrolled grade in $\le 24$ questions.
- **Enrolled Grade Ceiling, Grouped Class Unlocks & Teacher Override:** Caps progression per strand at the learner's `enrolled_grade` (`GRADE_CEILING_REACHED`) unless a teacher sets `override_max_grade` via `/v1/teacher/learners/{learner_id}/grade-override`, and supports ATP-ordered class topic/unit unlocks via `GET /v1/teacher/class-unlocks` (**Access ≠ Mastery**).
- **24-Hour-Gated FIRe over FSRS v5 & XP Anti-Farming:** Propagates fractional implicit repetition credit backward to ancestors while gating stability increases behind `implicit_credit_buffer >= 1.0` and a $\ge 24\text{-hour}$ elapsed window. Awards full XP on unmastered nodes and due spaced reviews (`next_due_at <= server_now` or FSRS retrievability < `0,90`) and `0` XP on voluntary replays of already-mastered, non-due nodes.
- **Productive Perseverance FSM (`S0..S5`) & 1-Slip Retry Fork:** Supports paper-first bare final answers on Attempt 1 (opted out on domain restrictions and formal geometry proofs), capped 1-slip retries (`used_slip_retry`, disabled on MCQs), deterministic Socratic diagnostics, and unscaffolded sibling transfer problems before mastery.
- **Print Studio Normaliser & 3-Window Leaderboards:** `app/services/print_studio_normaliser.py` standardises printable packs and number-set LaTeX memoranda ($\mathbb{N}, \mathbb{N}_0, \mathbb{Z}, \mathbb{Q}, \mathbb{Q}', \mathbb{R}$) without altering interactive practice; `/v1/teacher/leaderboard` and `/v1/practice/leaderboard` support `weekly|term|year` windows plus private `personal_standing`.
- **South African CAPS Notation & Single-Line Euclidean Proofs:** Strictly enforces decimal commas (`,`) via non-penalising `FORMAT_INTERCEPT` on `.`, `ROUND_HALF_UP` rounding, space thousands separators (`10 000`), semicolon coordinate delimiters (`(2,5; -1,25)`), Stage 2 structural AST form checks (`evaluate=False`), zero Attempt-1 spoiler leaks, zero raw learner input echo, `## Key Vocabulary` headings, and single-line Euclidean geometry proof statements paired with their bracketed CAPS reason on the same line.

## Repository Structure

```text
axiom-math-engine/
├── app/
│   ├── main.py                      # FastAPI lifespan loader & router registration
│   ├── config.py                    # Pydantic Settings & mathematical/routing constants
│   ├── core/                        # Google OIDC & Bearer JWT auth guards
│   ├── db/                          # Async SQLAlchemy 2.0 session & ORM models
│   ├── curriculum/                  # CAPS loader, strand classifier, ATP pacing & NetworkX wrapper
│   ├── notation/                    # SA CAPS FORMAT_INTERCEPT lexer, formatter & AST validators
│   ├── adaptive/                    # Multi-strand placement, FSRS/FIRe, FSM & Grade Ceiling router
│   ├── generators/                  # SymPy pool, Socratic diagnostics, algebraic, visual & proof templates
│   ├── services/                    # Print Studio print-safe normaliser & classroom services
│   └── api/                         # REST endpoints (/v1/auth, /v1/placement, /v1/practice, /v1/teacher, /v1/sync)
├── alembic/                         # Async Alembic migrations (latest: 003_classroom_ux_slip_and_class_unlock)
├── blueprints/                      # 53 compiled Grade 9 CAPS blueprints (lesson.md + spec.json)
├── generators/                      # Procedural Grade 9 node generators & geometry kernel
├── context_packs/                   # Split engineering & pedagogy context packs
├── scripts/                         # Curriculum DAG validator, blueprint linters, QA swarm & seeder
├── tests/                           # Unit & integration test suite (493 passed, 0 failed)
└── docs/designs/                    # Original architecture specification
```

## Setup & Commands

1. **Install dependencies:**
   ```bash
   pip install -e ".[dev]"
   ```

2. **Validate the compiled Grade 9 curriculum DAG:**
   ```bash
   python scripts/validate_curriculum_dag.py
   ```

3. **Run database migrations and seed PostgreSQL:**
   ```bash
   alembic upgrade head
   python -m scripts.seed_curriculum
   ```

4. **Run the FastAPI server:**
   ```bash
   uvicorn app.main:app --reload
   ```

5. **Run linting and automated tests:**
   ```bash
   ruff check app scripts tests
   pytest -q -m "not redteam_llm"
   ```

## Next Immediate Priorities (Pre-Beta Queue for 13 January 2027)

1. Final pre-beta security, POPIA, and Neon production hygiene check.
2. Classroom beta launch runbook for 13 January 2027 (learner onboarding, class unlocks, fallback checks).
3. Live classroom beta observation & post-Week-1 telemetry review.
