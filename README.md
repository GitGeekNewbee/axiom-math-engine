# Axiom Adaptive Mathematics Engine Backend

Axiom is an adaptive mathematics learning backend for South African school learners in Grades 4 through 12, aligned with the Department of Basic Education (DBE) Curriculum and Assessment Policy Statement (CAPS).

## Current Release Milestone (`v0.7-wave7-2d-measurement`)

- **Verified Baseline (29 December 2026 — Ahead of 13 January 2027 Grade 9 Live Classroom Beta at Harvest Combined School):**
  - **Release Baseline:** `v0.7-wave7-2d-measurement` (Backend `main` **`1d28096`**, PR #18 `feat/wave7-2d-measurement` merged **29 December 2026**, feature commit `53f4174`; preceded by PR #17 `d19093e` `chore/docs-and-gate-sync` and PR #16 `48dca61` `fix/wave6-qa-polish`; Frontend `main` `93228b0`)
  - **Live Endpoints:** Frontend (Vercel) `https://axiom-frontend-cyan.vercel.app` (HTTP 200); Backend (Google Cloud Run) `https://axiom-math-engine-364807343834.us-central1.run.app` (deployed & live; OpenAPI live; curriculum endpoints auth-protected)
  - **Curriculum & Database:** **65** compiled Grade 9 CAPS blueprints (+6 Wave 7 nodes under Term 3 `"Area and Perimeter of 2D Shapes"`, ATP orders `60`–`65`: `gr9_mea_001`–`gr9_mea_005`, `gr9_mea_009`), **650** total CAPS nodes, **1 052** directed edges in the merged graph, **128** compiled blueprint edges in `curriculum_graph.json` (`0` cycles; `4` stale compiled edges pruned), Cloud Run deployed and live **Neon PostgreSQL** seeded (**650** nodes / **65** blueprints / **1 052** edges). `gr9_mea_009` is routed to `EUCLIDEAN_GEOMETRY_MEASUREMENT` in `app/curriculum/strands.py` while keeping its outgoing Grade 10 bridges (`gr10_ana_001`, `gr10_trg_001`) intact. Latest Alembic migration remains `003_classroom_ux_slip_and_class_unlock` (`alembic_version.version_num` widened to `VARCHAR(128)` on Neon; zero new migrations added through `v0.7-wave7-2d-measurement`).
  - **Verification:** Backend `pytest -q -m "not redteam_llm"` (**637 passed, 0 failed**, including **19** new tests in `tests/test_wave7_2d_measurement.py`), `scripts/lint_blueprint.py blueprints` (**65/65**, `0` issues), `scripts/validate_curriculum_dag.py` (**PASS** — 65/65 compiled Grade 9 nodes, 128 compiled blueprint edges, 650 total CAPS nodes, 1 052 directed edges, 0 cycles), `ruff check app scripts tests` (0 errors), and frontend `tsc --noEmit` / `eslint` / `next build --webpack` passing.
  - **Wave 7 QA Swarm & Hardened Gate (`1d28096`, `d19093e`):** Wave 7 (`gr9_mea_001`–`gr9_mea_005`, `gr9_mea_009`) audited via `scripts/qa_swarm.py` on `gemini-3.5-flash-lite` with **6/6** nodes `Det=PASS`, `Blind=100,0%`, `C=0`, `M=0`. PR #17 (`d19093e`) hardened `scripts/Invoke-AxiomGate.ps1` with `Resolve-DatabaseTarget` (Neon vs. SQLite target guard), `--seeds 200`, `-m "not redteam_llm"`, `ruff`, `validate_curriculum_dag.py`, and `-Model` / `-Concurrency` / `-Delay` QA Swarm pass-throughs.

## Architectural Highlights

- **Continuous CAPS Knowledge Graph & Grade 9 ATP Pacing:** Consolidates **650** CAPS nodes and **1 052** directed edges (`0` cycles) across Grades 4–12 with **65** compiled Grade 9 blueprints (`128` weighted prerequisite edges in `curriculum_graph.json`, including Wave 6 Linear Graphs `gr9_pfa_014`–`gr9_pfa_019` and Wave 7 2D Measurement & Composite Pythagoras `gr9_mea_001`–`gr9_mea_005`, `gr9_mea_009`) and deterministic DBE CAPS Grade 9 ATP pacing (`app/curriculum/atp.py`, Terms 1–4, `atp_order` `1`–`65`). `gr9_mea_009` routes to `EUCLIDEAN_GEOMETRY_MEASUREMENT` in `app/curriculum/strands.py` while keeping its outgoing Grade 10 bridges (`gr10_ana_001`, `gr10_trg_001`) intact, and Grade 9 `FUNCTIONS_PATTERNS_CALCULUS` maps to **`"Patterns, Functions and Algebra"`** across all human-readable strand labels (zero `"Calculus"` strings in Grade 9 payloads).
- **Multi-Strand Entropy-Minimising Placement:** Bisects six canonical macro-strands independently up to the learner's enrolled grade in $\le 24$ questions.
- **Enrolled Grade Ceiling, Grouped Class Unlocks & Teacher Override:** Caps progression per strand at the learner's `enrolled_grade` (`GRADE_CEILING_REACHED`) unless a teacher sets `override_max_grade` via `/v1/teacher/learners/{learner_id}/grade-override`, and supports ATP-ordered class topic/unit unlocks via `GET /v1/teacher/class-unlocks` (**Access ≠ Mastery**).
- **24-Hour-Gated FIRe over FSRS v5 & XP Anti-Farming:** Propagates fractional implicit repetition credit backward to ancestors while gating stability increases behind `implicit_credit_buffer >= 1.0` and a $\ge 24\text{-hour}$ elapsed window. Awards full XP on unmastered nodes and due spaced reviews (`next_due_at <= server_now` or FSRS retrievability < `0,90`) and `0` XP on voluntary replays of already-mastered, non-due nodes.
- **Productive Perseverance FSM (`S0..S5`), 1-Slip Retry Fork & Fixed-Stem MCQ Deduplication:** Supports paper-first bare final answers on Attempt 1 (opted out on domain restrictions and formal geometry proofs), capped 1-slip retries (`used_slip_retry`, disabled on MCQs), deterministic Socratic diagnostics, fixed-stem MCQ deduplication (`_bundle_dedup_key` / `_problem_dedup_key` combining `prompt_sa_latex` + sorted normalised `mc_options`), and unscaffolded sibling transfer problems before mastery.
- **Print Studio Normaliser, Option B Sketching & 3-Window Leaderboards:** `app/services/print_studio_normaliser.py` and `app/api/teacher.py` standardise printable packs, number-set LaTeX memoranda ($\mathbb{N}, \mathbb{N}_0, \mathbb{Z}, \mathbb{Q}, \mathbb{Q}', \mathbb{R}$), clean `"Option X: <label>"` MCQ answers, SA `"(x ; y)"` coordinate-pair memos, and spoiler-free Option B pen-and-paper sketching (`diagram_spec = None` on worksheets; `memo_items[i].solution_visual_spec` in Teacher Memos only) without altering interactive practice; `/v1/teacher/leaderboard` and `/v1/practice/leaderboard` support `weekly|term|year` windows plus private `personal_standing`.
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
├── blueprints/                      # 65 compiled Grade 9 CAPS blueprints (lesson.md + spec.json)
├── generators/                      # Procedural Grade 9 node generators, geometry & Cartesian kernels
├── context_packs/                   # Split engineering & pedagogy context packs
├── scripts/                         # Invoke-AxiomGate.ps1, DAG validator, linters, QA swarm & seeder
├── tests/                           # Unit & integration test suite (637 passed, 0 failed)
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

5. **Run linting, automated tests, or the hardened PowerShell gate:**
   ```bash
   ruff check app scripts tests
   pytest -q -m "not redteam_llm"
   ```
   ```powershell
   .\scripts\Invoke-AxiomGate.ps1 -Mode Wave -Nodes gr9_mea_001,gr9_mea_002
   .\scripts\Invoke-AxiomGate.ps1 -Mode Full -Nodes gr9_mea_001,gr9_mea_002 -Model gemini-3.5-flash-lite -Concurrency 1 -Delay 2
   .\scripts\Invoke-AxiomGate.ps1 -Mode Seed
   ```

## Next Immediate Priorities & Remaining Grade 9 CAPS Roadmap

### Pre-Beta Queue for 13 January 2027
1. Final pre-beta security, POPIA, and Neon production hygiene check.
2. Classroom beta launch runbook for 13 January 2027 (learner onboarding, class unlocks, fallback checks).
3. Live classroom beta observation & post-Week-1 telemetry review.

### Remaining Grade 9 CAPS Roadmap (16 Uncovered Paper 2 Nodes)
- **Wave 8 (3D Solids & Nets — 5 nodes):** `gr9_ssg_006`–`gr9_ssg_007`, `gr9_mea_006`–`gr9_mea_008`
- **Wave 9 (Transformations & Constructions — 3 nodes):** `gr9_ssg_011`–`gr9_ssg_013`
- **Wave 10 (Data Handling & Probability — 8 nodes):** `gr9_dth_001`–`gr9_dth_008`
