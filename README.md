# Axiom Adaptive Mathematics Engine Backend

Axiom is an adaptive mathematics learning backend for South African school learners in Grades 4 through 12, aligned with the Department of Basic Education (DBE) Curriculum and Assessment Policy Statement (CAPS).

## Current Release Milestone (`v0.9-wave9-transformations`)

- **Verified Baseline (1 January 2027 — Ahead of 13 January 2027 Grade 9 Live Classroom Beta at Harvest Combined School):**
  - **Planned Release Tag & Commits:** `v0.9-wave9-transformations` (Backend `main` **`bf8d238`**, PR #27 `feat/wave9-transformations` commit `f038602`; preceded by PR #26 `1c17257` `feat/wave9-phase0-cartesian-transformations` / `ddc2968`, PR #25 `3da6667`, PR #24 `4e452a8` `v0.8-wave8-3d-measurement`, PR #23 `aded096`, PR #22 `2b46856`, and PR #18 `1d28096`; Frontend `axiom-frontend` includes Wave 9 Phase 0 Cartesian renderer extensions)
  - **Live Endpoints:** Frontend (Vercel) `https://axiom-frontend-cyan.vercel.app` (HTTP 200); Backend (Google Cloud Run) `https://axiom-math-engine-364807343834.us-central1.run.app` (deployed & live; OpenAPI live; curriculum endpoints auth-protected)
  - **Curriculum & Database (Live Neon PostgreSQL Seed Verified 1 January 2027):** **73** compiled Grade 9 CAPS blueprints (+3 Wave 9 Term 4 `"Transformation Geometry"` nodes, ATP orders `71`–`73`, zero Constructions content: `gr9_ssg_011`, `gr9_ssg_012`, `gr9_ssg_013`), **650** total nodes (605 CAPS + **73** compiled blueprints; `FET: 152`, `INTERMEDIATE: 259`, `SENIOR: 239`; `NUMBERS_ALGEBRA: 215`, `TRIGONOMETRY_ANALYTICAL: 42`, `FINANCE: 23`, `FUNCTIONS_PATTERNS_CALCULUS: 117`, `EUCLIDEAN_GEOMETRY_MEASUREMENT: 179`, `DATA_STATISTICS_PROBABILITY: 74`), **1 058** directed edges in live **Neon PostgreSQL (`neondb`)** (**921** full + **137** partial, **4** stale compiled edges pruned, **0** cycles), and **137** weighted edges in `curriculum_graph.json` (`0` cycles, max depth **19**, `0` isolated Grade 9 nodes). Cold-start compiled roots remain strictly `gr9_num_001` and `gr9_pat_001`, and `gr9_mea_009` remains routed to `EUCLIDEAN_GEOMETRY_MEASUREMENT` in `app/curriculum/strands.py` with its outgoing Grade 10 bridges (`gr10_ana_001`, `gr10_trg_001`) intact. Latest Alembic migration remains `003_classroom_ux_slip_and_class_unlock` (`alembic_version.version_num` widened to `VARCHAR(128)` on Neon; zero new migrations added through `v0.9-wave9-transformations`).
  - **Wave 9 Phase 0 Infrastructure (Backend + Frontend):** Cartesian renderer extensions (`polygons[]`, unidirectional `vectors[]`, `"cross"` / `"ring"` point markers, `textAnchor`, `pinLabel`, and `/dev/cartesian-preview` Wave 9 fixtures) plus hardened SA coordinate-pair parsing and symbolic transformation mapping-rule grading (`(x ; y) -> (expr_x ; expr_y)` across `grade_symbolic_exact`, `grade_faded_step`, and `use_spec_grader` in `app/api/practice.py` / `scripts/qa_swarm.py`).
  - **Verification & Wave 9 QA Swarm:** Backend test suite **`746` passed, `0` failed** (`pytest -q -m "not redteam_llm"`, including `tests/test_wave9_phase0_cartesian_transformations.py` and `tests/test_wave9_transformations.py`); all **3/3** Wave 9 nodes (`gr9_ssg_011`, `gr9_ssg_012`, `gr9_ssg_013`) at **`SHIP`** (`Det=PASS`, `Blind=100.0%`, `C=0 H=0 M=0`).

## Architectural Highlights

- **Continuous CAPS Knowledge Graph & Grade 9 ATP Pacing:** Consolidates **650** total nodes (605 CAPS + **73** compiled blueprints) and **1 058** directed edges (`0` cycles; `921` full + `137` partial, `4` stale compiled edges pruned) across Grades 4–12 with **73** compiled Grade 9 blueprints (`137` weighted prerequisite edges in `curriculum_graph.json`, max depth `19`, `0` isolated Grade 9 nodes, including Wave 6 Linear Graphs `gr9_pfa_014`–`gr9_pfa_019`, Wave 7 2D Measurement & Composite Pythagoras `gr9_mea_001`–`gr9_mea_005`, `gr9_mea_009`, Wave 8 3D Objects, Nets, Surface Area, Volume & Scaling `gr9_ssg_006`–`gr9_ssg_007`, `gr9_mea_006`–`gr9_mea_008`, and Wave 9 Transformation Geometry `gr9_ssg_011`–`gr9_ssg_013`) and deterministic DBE CAPS Grade 9 ATP pacing (`app/curriculum/atp.py`, Terms 1–4, `atp_order` `1`–`73`). Cold-start compiled roots are strictly `gr9_num_001` and `gr9_pat_001`, `gr9_mea_009` routes to `EUCLIDEAN_GEOMETRY_MEASUREMENT` in `app/curriculum/strands.py` while keeping its outgoing Grade 10 bridges (`gr10_ana_001`, `gr10_trg_001`) intact, and Grade 9 `FUNCTIONS_PATTERNS_CALCULUS` maps to **`"Patterns, Functions and Algebra"`** across all human-readable strand labels (zero `"Calculus"` strings in Grade 9 payloads).
- **Deterministic SVG Geometry, Cartesian & 3D Solid/Net Renderers:** Generates analytical Euclidean diagrams (`kind: "euclidean"`), Cartesian graphs and Transformation Geometry diagrams (`kind: "cartesian"`, supporting `polygons[]`, unidirectional `vectors[]`, `"cross"` / `"ring"` point markers, `textAnchor`, `pinLabel`, and `/dev/cartesian-preview` Wave 9 fixtures), and 3D solids, 2D nets (`open_top` cylinder, `invalid_cluster` cube), and `scale_mode` comparison diagrams (`kind: "solid"`, `app/generators/solid_spec.py`, `generators/grade9/_solids.py`), with env-gated `/v1/dev/solid-preview` and `/v1/dev/solid-preview/sheet` inspection routes.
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
│   └── api/                         # REST endpoints (/v1/auth, /v1/placement, /v1/practice, /v1/teacher, /v1/sync, /v1/dev)
├── alembic/                         # Async Alembic migrations (latest: 003_classroom_ux_slip_and_class_unlock)
├── blueprints/                      # 73 compiled Grade 9 CAPS blueprints (lesson.md + spec.json)
├── generators/                      # Procedural Grade 9 node generators, geometry, Cartesian & 3D solid kernels
├── context_packs/                   # Split engineering & pedagogy context packs
├── scripts/                         # Invoke-AxiomGate.ps1, DAG validator, linters, QA swarm & seeder
├── tests/                           # Unit & integration test suite (746 passing, including Wave 9 Transformation Geometry)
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

### Remaining Grade 9 CAPS Roadmap (8 Uncovered Paper 2 Nodes)
- **Next Milestone — Wave 10 (Data Handling & Probability — 8 nodes):** `gr9_dth_001`–`gr9_dth_008`
