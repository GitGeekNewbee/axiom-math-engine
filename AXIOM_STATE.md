# AXIOM_STATE.md — Ground-Truth Project Handover

**Last Updated:** 1 January 2027  
**Release Milestone:** `v0.9-wave9-transformations` (planned release tag; Wave 9 complete — PR #26 `1c17257` Phase 0 & PR #27 `bf8d238` Wave 9 merged to `main`, QA-audited at `SHIP`, `746/746` backend tests passing, and seeded to live Neon PostgreSQL `neondb` on 1 January 2027; preceded by PR #25 `3da6667`, PR #24 `4e452a8` `v0.8-wave8-3d-measurement`, PR #23 `aded096`, PR #22 `2b46856`, and PR #18 `1d28096`)  
**Target Launch:** 13 January 2027 — Grade 9 Live Classroom Beta at Harvest Combined School  
**Product Goal:** High-fidelity, mastery-based adaptive mathematics learning engine for South African DBE CAPS Grades 8–12 (launch cohort: Grade 9 across **73** compiled CAPS blueprints; **650** total nodes [605 CAPS + **73** compiled blueprints], **1 058** directed edges in live Neon PostgreSQL [**921** full `weight=1.0`, **137** partial `weight<1.0`], **137** weighted edges in `curriculum_graph.json`, `0` cycles, max depth **19**, `0` isolated Grade 9 nodes).

---

## 1. Release Milestone & Live Deployment State

* **Current Release Baseline (Planned Tag `v0.9-wave9-transformations`):**
  * **Backend (`axiom-math-engine`, `main`):** commit **`bf8d238`** (PR #27 `feat/wave9-transformations`, commit `f038602`; preceded by PR #26 `1c17257` `feat/wave9-phase0-cartesian-transformations` / `ddc2968`, PR #25 `3da6667`, PR #24 `4e452a8` `v0.8-wave8-3d-measurement`, PR #23 `aded096`, PR #22 `2b46856`, and PR #18 `1d28096`)
  * **Frontend (`axiom-frontend`, `main`):** includes Wave 9 Phase 0 Cartesian renderer extensions (`polygons[]`, unidirectional `vectors[]`, `"cross"` / `"ring"` point markers, `textAnchor`, `pinLabel`, and `/dev/cartesian-preview` Wave 9 fixtures) on top of the Wave 8 Phase 0 solid/net renderer (`lib/solidSpec.ts`, `components/geometry/SolidDiagram.tsx`, fail-closed `/dev/solid-preview`) and classroom UI polish
* **Live Production Endpoints:**
  * **Frontend (Vercel):** `https://axiom-frontend-cyan.vercel.app` (HTTP 200)
  * **Backend (Google Cloud Run):** `https://axiom-math-engine-364807343834.us-central1.run.app` (deployed via GitHub `main` Cloud Build trigger; OpenAPI live; curriculum endpoints auth-protected)
* **Database & Migrations:**
  * Latest migration remains `003_classroom_ux_slip_and_class_unlock` (`alembic_version.version_num` widened to `VARCHAR(128)` on Neon).
  * Zero schema migrations were added in `v0.5-prebeta-classroom-ux`, `v0.6-wave6-linear-graphs`, PR #16, PR #17, `v0.7-wave7-2d-measurement` (PR #18), `v0.8-wave8-3d-measurement` (PRs #23–#24), or `v0.9-wave9-transformations` (PRs #26–#27).
  * Live **Neon PostgreSQL (`neondb`)** seed verified **1 January 2027**: **650** total nodes (605 CAPS + **73** compiled blueprints) and **1 058** directed edges (**921** full + **137** partial, **4** stale compiled edges pruned, **0** cycles).
  * `curriculum_graph.json` contains **73** compiled Grade 9 blueprints, **137** weighted edges, **0** cycles, max depth **19**, and **0** isolated Grade 9 nodes. Cold-start compiled roots remain strictly `gr9_num_001` and `gr9_pat_001`.
  * **CAPS Phase Breakdown (`650` nodes):** `FET: 152`, `INTERMEDIATE: 259`, `SENIOR: 239`.
  * **Macro-Strand Breakdown (`650` nodes):** `NUMBERS_ALGEBRA: 215`, `TRIGONOMETRY_ANALYTICAL: 42`, `FINANCE: 23`, `FUNCTIONS_PATTERNS_CALCULUS: 117`, `EUCLIDEAN_GEOMETRY_MEASUREMENT: 179`, `DATA_STATISTICS_PROBABILITY: 74`.
* **Stack Summary:**
  * **Frontend:** `C:\Users\Hagan\Desktop\axiom-frontend` — Next.js `16.4.5` (`--webpack`, never Turbopack), TypeScript, Tailwind CSS (`@tailwindcss/postcss`), KaTeX (`SaLatexMath`), deterministic SVG (`GeometryDiagram.tsx`, Cartesian Plane Renderer with Wave 9 transformation primitives, `SolidDiagram.tsx`).
  * **Backend:** `C:\Users\Hagan\Desktop\axiom-math-engine` — FastAPI, Python, SQLAlchemy (async), Neon PostgreSQL, SymPy deterministic verification, NetworkX DAG + FSRS/FIRe adaptive engine.

---

## 2. Verified Test & Build Gate Baseline

* **Backend (`axiom-math-engine`, `main` `bf8d238`, Wave 9 complete 1 January 2027):**
  * **Test Suite Gate:** **`746` passed, `0` failed** (`pytest -q -m "not redteam_llm"`, including `tests/test_wave9_phase0_cartesian_transformations.py` and `tests/test_wave9_transformations.py`).
  * **Wave 9 QA Swarm Scorecard:** **3/3** Wave 9 nodes (`gr9_ssg_011`, `gr9_ssg_012`, `gr9_ssg_013`) at **`SHIP`** (`Det=PASS`, `Blind=100.0%`, `C=0 H=0 M=0`).
  * **Live Neon PostgreSQL Seed & Graph Hygiene (Verified 1 January 2027):** **650** total nodes (605 CAPS + **73** compiled blueprints), **1 058** directed edges (**921** full + **137** partial, **4** stale compiled edges pruned, **0** cycles); `curriculum_graph.json` holds **73/73** compiled Grade 9 blueprints and **137** weighted edges (`0` cycles, max depth **19**, `0` isolated Grade 9 nodes, cold-start roots strictly `gr9_num_001` and `gr9_pat_001`).
  * **Prior Wave 8 Baseline Preserved (`4e452a8`, 31 December 2026):** All **5** Wave 8 nodes (`gr9_ssg_006`, `gr9_ssg_007`, `gr9_mea_006`, `gr9_mea_007`, `gr9_mea_008`) passed `scripts/lint_blueprint.py blueprints` (**70/70**, `0` issues), `verify_node.py --seeds 200` (**800** seeds each, `0` flagged), `ruff check app scripts tests` (`0` errors), `tests/test_wave8_phase0_solids.py`, `tests/test_wave8_3d_measurement.py`, and Wave 8 QA Swarm (`gemini-3.5-flash-lite`) **5/5** at **`SHIP`** (`Det=PASS`, `Blind=100,0%`, `C=0 H=0 M=0`).
  * **Prior Wave Baselines Preserved:** Wave 7 (`1d28096`, PR #18, 29 December 2026) passed `pytest -q -m "not redteam_llm"` at **637 passed, 0 failed** (including **19** tests in `tests/test_wave7_2d_measurement.py`) and Wave 7 QA Swarm **6/6** nodes (`gr9_mea_001`–`gr9_mea_005`, `gr9_mea_009`) `Det=PASS`, `Blind=100,0%`, `C=0`, `M=0`; `gr9_mea_009` remains routed to `EUCLIDEAN_GEOMETRY_MEASUREMENT` in `app/curriculum/strands.py` while keeping its outgoing Grade 10 bridges (`gr10_ana_001`, `gr10_trg_001`) intact.
  * **Hardened Gate Runner (`scripts/Invoke-AxiomGate.ps1`, PR #17 `d19093e`):** `Resolve-DatabaseTarget` Neon vs. SQLite target guard (credential-free display + uppercase `YES` confirmation), `--seeds 200` on `scripts\verify_node.py`, `-m "not redteam_llm"` on `pytest`, `ruff check app scripts tests`, `scripts\validate_curriculum_dag.py`, and `-Model` / `-Concurrency` / `-Delay` QA Swarm pass-throughs.
  * **Wave 6 QA Swarm & PR #16 (`48dca61`):** Wave 6 (`gr9_pfa_014`–`gr9_pfa_019`) audited on `gemini-3.5-flash-lite` with **6/6 `Det=PASS`** and **100% mathematical Blind Solver accuracy** (the 2 `gr9_pfa_019` Blind Solver flags were Flash-Lite JSON `\x0c` form-feed escape typos on `\frac`, not maths or grading defects); `verify_node.py` (**26 `check_*` guards**) 4 800 Wave 6 seeds `0` findings (28/28 `cartesian-diagram` specs valid).
* **Frontend (`axiom-frontend`, `v0.8-wave8-3d-measurement`, merged to `main` and live on Vercel):**
  * Wave 8 Phase 0 solid/net renderer (`lib/solidSpec.ts`, `components/geometry/SolidDiagram.tsx`, fail-closed `/dev/solid-preview`) and `LessonPlayer.tsx` / `app/page.tsx` / `PrintStudioTab.tsx` classroom polish live in production on Vercel (`Next.js 16.4.5 --webpack`).
  * Verified pre-beta build baseline (`npx tsc --noEmit` **0 errors**, `npm run lint` **0 errors/warnings**, `npm run build` `--webpack` passing).
* **Manual Desktop & `360 px` Mobile Smoke Test:** **8/8 checks passed**
  1. Teacher ATP Mastery
  2. Grouped Class Unlocks
  3. Workbook Mode Print Studio
  4. Number-Set LaTeX Memos
  5. 3-Window Leaderboards + Personal Standing
  6. `360 px` Mobile Learn Dashboard
  7. Pattern Diagrams
  8. Mobile Auto-Focus & Smooth Scroll

### Stage 3 Mobile Data & Tap-Target Hardening (30 December 2026)
* **Backend (`fix/gzip-middleware`, commit `74c1d36`):** Added `GZipMiddleware(minimum_size=500, compresslevel=5)` before `CORSMiddleware`; `658/658` `pytest` passing; `/v1/curriculum/frontier` wire size reduced from `249,8 KB` to `8,8 KB` (`−96,5%`).
* **Frontend (`fix/mobile-data-and-tap-targets`, commit `07a516e`):** Removed redundant mid-practice `fetchDashboard()` calls in `app/page.tsx` (retaining live `total_xp` sync and mastery/navigation refreshes) and raised lesson tabs, exit CTA, and key-card pills to `42 px` on mobile (`min-h-[42px] sm:min-h-0`); `npx tsc --noEmit`, `npm run lint`, and `npm run build` (`next build --webpack`) all passed.
* **Post-Fix Stage 3 Mobile Audit (`360 × 800`, production build + gzip backend):** Pass 1 cold `0,47 MB` (`485,6 KB`); Pass 2 warm `0,05 MB` (`55,5 KB`, `14` API JSON requests); average `3,0 KB`/question; projected 10-question daily homework `0,05 MB`/day (`~0,96 MB` per 20 school days); `0 px` horizontal overflow across all 8 screens.

---

## 3. Completed Curriculum Waves & Locked Contracts

### Wave 9 Complete (Planned Tag `v0.9-wave9-transformations` — Term 4 Transformation Geometry, PRs #26–#27 `1c17257`, `bf8d238`)
Locked 3-node Grade 9 CAPS Term 4 Transformation Geometry sequence (zero Constructions content; aligned to national CAPS ATP) compiled into the `73/73` baseline (ATP orders `71`–`73`), QA-audited at `SHIP`, and seeded to live Neon PostgreSQL (`neondb`: **650** total nodes [605 CAPS + **73** compiled blueprints] / **1 058** directed edges):
1. `gr9_ssg_011` — Translations and Reflections on the Cartesian Plane (`atp_order: 71`) — `SHIP` (`Det=PASS`, `Blind=100.0%`, `C=0 H=0 M=0`)
2. `gr9_ssg_012` — Rotations About the Origin and Identifying Transformation Rules (`atp_order: 72`) — `SHIP` (`Det=PASS`, `Blind=100.0%`, `C=0 H=0 M=0`)
3. `gr9_ssg_013` — Enlargements and Reductions on the Cartesian Plane (`atp_order: 73`) — `SHIP` (`Det=PASS`, `Blind=100.0%`, `C=0 H=0 M=0`)

**Wave 9 Phase 0 Infrastructure & Locked Contracts (`1c17257`, `bf8d238`):**
* **Cartesian Renderer Extensions (Backend + Frontend):** Extended `app/generators/cartesian_spec.py`, `generators/grade9/_cartesian.py`, `generators/grade9/_cartesian_layout.py`, and the frontend Cartesian renderer with `polygons[]`, unidirectional `vectors[]`, `"cross"` / `"ring"` point markers, `textAnchor`, `pinLabel`, and `/dev/cartesian-preview` Wave 9 fixtures; `verify_node.py` dispatches `validate_cartesian_spec` for `kind == "cartesian"`, and `scripts/lint_blueprint.py` validates inline fenced ```` ```cartesian-diagram ```` blocks.
* **Symbolic Mapping-Rule Grading & SA Coordinate Parsing:** Hardened SA coordinate-pair parsing (`app/notation/sa_lexer.py`) and symbolic transformation mapping-rule grading (`(x ; y) -> (expr_x ; expr_y)` across `grade_symbolic_exact`, `grade_faded_step`, and `use_spec_grader` via `is_transformation_mapping_rule_target` in `app/api/practice.py` and `scripts/qa_swarm.py`).
* **Compiled Graph & Live Neon PostgreSQL State (`neondb`, Verified 1 January 2027):** **650** total nodes (605 CAPS + **73** compiled blueprints) and **1 058** directed edges (**921** full + **137** partial, **4** stale compiled edges pruned, **0** cycles); `curriculum_graph.json` contains **73** compiled Grade 9 blueprints, **137** weighted edges, **0** cycles, max depth **19**, and **0** isolated Grade 9 nodes.
* **Test Suite & QA Swarm Gate:** **`746` passed, `0` failed** (`pytest -q -m "not redteam_llm"`), with **3/3** Wave 9 nodes at **`SHIP`** (`Det=PASS`, `Blind=100.0%`, `C=0 H=0 M=0`).

### Wave 8 Complete (`v0.8-wave8-3d-measurement` — Term 4 3D Objects, Nets, Surface Area, Volume & Scaling, PRs #23–#24 `aded096`, `4e452a8`)
Locked 5-node Grade 9 CAPS Term 4 3D Geometry & Measurement sequence compiled into the `70/70` baseline (ATP orders `66`–`70`), deployed to Cloud Run & Vercel, and seeded to live Neon PostgreSQL (`neondb`: **650** total CAPS nodes / **70** compiled blueprints / **1 054** directed edges):
* **Batch 8A (`Geometry of 3D Objects`):**
  1. `gr9_ssg_006` — Geometric Properties of 3D Objects (`atp_order: 66`)
  2. `gr9_ssg_007` — 2D Nets of 3D Objects (`atp_order: 67`)
* **Batch 8B (`Surface Area and Volume of 3D Objects`):**
  3. `gr9_mea_006` — Surface Area of a Right Cylinder (`atp_order: 68`)
  4. `gr9_mea_007` — Volume and Capacity of a Right Cylinder (`atp_order: 69`)
  5. `gr9_mea_008` — Effect of Scaling Dimensions on Volume and Surface Area (`atp_order: 70`)

**Wave 8 Phase 0 Infrastructure & Locked Contracts (`aded096`, `4e452a8`):**
* **Backend Infrastructure:** `app/generators/solid_spec.py` (`kind: "solid"`), `generators/grade9/_solids.py` (3D solids, 2D nets including `open_top` cylinder and `invalid_cluster` cube variants, and scaling comparison diagrams with `scale_mode`), `/v1/dev/solid-preview` and `/v1/dev/solid-preview/sheet` in `app/api/dev.py`, self-scoped `POST /v1/teacher/god-mode/master-self` in `app/api/teacher.py`, plus `verify_node.py`, `scripts/lint_blueprint.py`, and `scripts/qa_swarm.py` support for `kind: "solid"` and fenced ```` ```solid-diagram ```` blocks.
* **Frontend Infrastructure & Classroom Polish (`axiom-frontend`, merged to `main` and live on Vercel):** `lib/solidSpec.ts`, `components/geometry/SolidDiagram.tsx`, `/dev/solid-preview` workbench (fail-closed in production), and `LessonPlayer.tsx` / `app/page.tsx` / `PrintStudioTab.tsx` polish (neutral cross-strand KP labels `Foundational / Standard / Extended / Synthesis`, learner-visible notebook `Collapse` toggle in the header, consolidated `Teacher Preview` bar pinned `md:sticky md:top-14` on desktop and non-sticky on `360 px` mobile, practice-only God Mode action gating, restored `Mark Mastered` pill, and scroll-to-top + `preventScroll` on phase transitions).
* **Compiled Graph & Live Neon PostgreSQL State (`neondb`):** `curriculum_graph.json` has **70** compiled Grade 9 blueprints, **133** weighted edges, **0** cycles, max depth **19**, and **0** isolated Grade 9 nodes. Live Neon PostgreSQL holds **650** total CAPS nodes (**70** compiled blueprints) and **1 054** directed edges (**921** full `weight=1.0`, **133** partial `weight<1.0`, **4** stale compiled edges pruned, **0** cycles). Cold-start compiled roots remain strictly `gr9_num_001` and `gr9_pat_001` (anchored via `gr9_mea_001 -> gr9_ssg_006` and `gr9_mea_006 -> gr9_mea_007`).
* **Verification & QA Swarm Scorecard:** All **5** Wave 8 nodes passed `lint_blueprint` (`70/70`, `0` issues), `verify_node --seeds 200` (**800** seeds each, `0` flagged), `ruff`, `tests/test_wave8_phase0_solids.py`, `tests/test_wave8_3d_measurement.py`, and Layer 2 `qa_swarm.py --model gemini-3.5-flash-lite` at **`SHIP`** (`Det=PASS`, `Blind=100,0%`, `C=0 H=0 M=0`).

### Wave 7 Complete (`v0.7-wave7-2d-measurement` — Term 3 "Area and Perimeter of 2D Shapes", PR #18 `1d28096`)
Locked 6-node Grade 9 CAPS 2D Measurement & Composite Pythagoras sequence compiled into the `65/65` baseline (ATP orders `60`–`65`), deployed to Cloud Run, and seeded to live Neon PostgreSQL (**650** nodes / **65** blueprints / **1 052** directed edges):
1. `gr9_mea_001` — Area and Perimeter of a Parallelogram (`atp_order: 60`)
2. `gr9_mea_002` — Area and Perimeter of a Rhombus (`atp_order: 61`)
3. `gr9_mea_003` — Area and Perimeter of a Kite (`atp_order: 62`)
4. `gr9_mea_004` — Area and Perimeter of a Trapezium (`atp_order: 63`)
5. `gr9_mea_005` — Effect of Scaling 2D Dimensions on Perimeter and Area (`atp_order: 64`)
6. `gr9_mea_009` — Pythagoras in Composite 2D Figures and Measurement (`atp_order: 65`)

**Wave 7 & PR #17–#18 Contracts Locked (`d19093e`, `1d28096`):**
* **Strand & Bridge Integrity (`app/curriculum/strands.py`):** `gr9_mea_009` is routed to `EUCLIDEAN_GEOMETRY_MEASUREMENT` while keeping its outgoing Grade 10 bridges (`gr10_ana_001`, `gr10_trg_001`) intact.
* **Graph Hygiene:** `128` compiled blueprint edges in `curriculum_graph.json` (`0` cycles; `4` stale compiled edges pruned) and `1 052` directed edges in the merged graph across `650` total CAPS nodes.
* **Test & QA Verification:** `19` new tests in `tests/test_wave7_2d_measurement.py` (**637 passed, 0 failed** via `pytest -q -m "not redteam_llm"`); Wave 7 QA Swarm on `gemini-3.5-flash-lite` **6/6** nodes `Det=PASS`, `Blind=100,0%`, `C=0`, `M=0`.
* **Hardened `Invoke-AxiomGate.ps1` (PR #17 `d19093e`):** Enforces `Resolve-DatabaseTarget` (Neon vs. SQLite guard), `--seeds 200`, `-m "not redteam_llm"`, `ruff`, `validate_curriculum_dag.py`, and `-Model` / `-Concurrency` / `-Delay` pass-throughs.

### Wave 6 Complete (`v0.6-wave6-linear-graphs` + PR #16 `48dca61` — Term 3 Linear Graphs, PRs #10–#12, #14 & #16)
Locked 6-node Grade 9 CAPS Linear Graphs sequence compiled into the Grade 9 baseline and seeded to live Neon PostgreSQL:
1. `gr9_pfa_014` — The Cartesian Plane, Plotting Points, and the Table Method (with native v1.0 Quadrant I–IV callout diagram)
2. `gr9_pfa_015` — Standard Form ($y = mx + c$), Gradient, and the Gradient-Intercept Method
3. `gr9_pfa_016` — The Dual-Intercept Method
4. `gr9_pfa_017` — Special Lines and Points of Intersection ($y = mx$, $y = x$, $y = -x$, $y = c$, $x = k$)
5. `gr9_pfa_018` — Parallel Lines, Perpendicular Lines, and Testing Points ($\text{LHS} = \text{RHS}$)
6. `gr9_pfa_019` — Determining the Equation of a Straight Line (Capstone + integrated multi-line graphs)

**New Wave 6, Print Studio & PR #16 Contracts Locked (`48dca61`):**
* **Option B Pen-and-Paper Sketching:** Worksheet items keep `diagram_spec = None` (spoiler-free); Print Studio exposes `memo_items[i].solution_visual_spec` for the Teacher Memo only.
* **Print Studio Memo Final Answers:** MCQ `final_answer_sa` is formatted cleanly as `"Option X: <label>"` (never double-prefixed on the frontend); single coordinate-pair answers retain outer parentheses in SA `"(x ; y)"` format.
* **Fixed-Stem MCQ Deduplication (`app/api/practice.py`):** `_bundle_dedup_key` / `_problem_dedup_key` combine `prompt_sa_latex` + sorted normalised `mc_options` for MCQ `ui_input_type`s so fixed-stem MCQs (e.g., `gr9_pfa_016` `fails_origin_mcq`) generate genuinely fresh twins and remain shuffle-invariant.
* **Local-Dev Teacher Dashboard Bypass:** Local dev allows `/teacher` and `/v1/teacher/*` when `NEXT_PUBLIC_REQUIRE_AUTH=false` (frontend) and `effective_require_auth=False` with no `Authorization` header (backend), plus an `8 000 ms` `AbortController` timeout on `/v1/auth/me`; production (`APP_ENV=production` / `REQUIRE_AUTH=true`) stays strictly fail-closed.
* **PR #16 Runtime & QA Swarm Alignment (`48dca61`):** `sa_lexer.py` LaTeX-spaced coordinate normalisation, `spec_engine.py` parenthesised coordinate trap splitting and `submitted_c=None`, plus `qa_swarm.py` / `qa_schemas.py` alignment (`VISUAL_REQUIRED` skip, `diagram_spec` digest in `duplicate_prompt_streak`, `sketch_with_self_check` variants, `allow_decimal_point=False` parity, `reasoning_brief` before `computed_answer`).

### Classroom UX Capabilities (`v0.5-prebeta-classroom-ux`)
1. **Deterministic DBE CAPS Grade 9 ATP Pacing & Strand Rename:**
   * `app/curriculum/atp.py` assigns `atp_term` (`1..4`), `atp_unit`, and `atp_order` (`1..73`, topologically aligned to all 137 compiled edges) across all **73** compiled Grade 9 nodes (including Term 3 `"Area and Perimeter of 2D Shapes"`, ATP orders `60`–`65`, Term 4 `"Geometry of 3D Objects"` / `"Surface Area and Volume of 3D Objects"`, ATP orders `66`–`70`, and Term 4 `"Transformation Geometry"`, ATP orders `71`–`73`).
   * Grade 9 `FUNCTIONS_PATTERNS_CALCULUS` maps to **`"Patterns, Functions and Algebra"`** on all human-readable strand labels (`strand`, `macro_strand_label`, `label`, and frontend `lib/capsStrand.ts`). Zero `"Calculus"` strings appear in Grade 9 UI or payloads.
   * Teacher Dashboard Mastery tab provides a Term 1–4 + Full Year CAPS ATP Pacing Roadmap with expandable unit rows and a secondary `Paper 1 / Paper 2` revision filter.
2. **Grouped Class Topic Unlocks (Access ≠ Mastery):**
   * `GET /v1/teacher/class-unlocks` exposes ATP-ordered `topics[]`; the frontend groups topics by Term filter pills and collapsible CAPS Unit accordions with one-click `Unlock Unit` / `Lock Unit` controls alongside individual topic switches.
   * Unlocking a topic grants classroom access without faking mastery: unfinished prerequisites remain visibly **In Progress**.
3. **Print Studio Workbook Mode & Print-Safe Normaliser:**
   * Backend `app/services/print_studio_normaliser.py` rewrites non-MCQ digital verbs (`"Select all..."` → `"List all..."`, etc.) **only** on printable packs (never altering interactive practice or grading) and standardises number-set memo answers (`gr9_num_001`, etc.) to blackboard-bold LaTeX ($\mathbb{N}, \mathbb{N}_0, \mathbb{Z}, \mathbb{Q}, \mathbb{Q}', \mathbb{R}$).
   * Frontend `PrintStudioTab.tsx` + `.print-workbook-mode` CSS omit blank write-on lines by default so 8–12 questions fit on one A4 page, with an off-by-default `Include write-on lines` checkbox and `break-inside: avoid` on question blocks.
4. **3-Window Leaderboard, Personal Year Standing & XP Anti-Farming:**
   * Both Teacher (`GET /v1/teacher/leaderboard`) and Learner (`GET /v1/practice/leaderboard`) endpoints support `window=weekly|term|year` with pedagogical defaults (`weekly` → `xp`; `term` & `year` → `mastered_nodes`, tie-broken by `xp`, `accuracy`, `streak_days`) and teacher helper copy.
   * The learner endpoint returns opt-in Top 5 plus private `personal_standing` (`rank`, `mastered_nodes`, `xp`, `accuracy`, `nodes_behind_top_5`, `xp_behind_top_5`, `in_top_5`).
   * **XP Anti-Farming Guard (`app/api/practice.py`):** Full XP on unmastered nodes and due spaced reviews (`next_due_at <= server_now` or FSRS retrievability < `0,90`); `0` XP on voluntary replays of already-mastered, non-due nodes (grading and worked steps continue to function normally).
5. **Mobile-First Learn Dashboard & Active Lesson Hardening:**
   * Slim `56px` single-row mobile header (`Axiom` + initials menu), thin single-line Teacher Preview banner, Personalised Hero Strip + "You Are Here" CTA, `My Path` | `Progress & Ranks` 2-tab split, 4-column Term bar + auto-expanding CAPS Unit accordions, 4 unmistakable lesson states, and zero developer jargon.
   * `GeometryDiagram.tsx` renders `dots[]`, `captions[]`, and respects `hideLabel: true` with explicit responsive `viewBox` (never bailing out when `points: {}` if `dots`/`captions` exist). Shifted-square pattern wording is aligned in `patterns_classify.py` and `geometric_nonlinear_patterns.py`.
   * Programmatic `.focus()` in `LessonPlayer.tsx` and `StatementReasonPicker.tsx` is strictly gated behind `window.matchMedia("(pointer: fine)").matches`, paired with mobile smooth-scroll to the Practice Question card, a horizontally scrollable Maths Symbols row, and a compact single-line mobile Stage progress strip.

---

## 4. Non-Negotiable Guardrails (Do Not Regress)

* **Strict SA Notation & Proofs:** Strict South African decimal comma (`,`) enforcement (`FORMAT_INTERCEPT` on `.`), `ROUND_HALF_UP` rounding, space thousands separators (`10 000`), and same-line geometric proof reasons.
* **Locked Linear Graphs CAPS Rules:** `$y = mx + c$` is the **only** "standard form" in South African Grade 9 CAPS (never apply US "standard form" to $ax + by = c$ or $ax + by + d = 0$); Transformation Geometry ($P \to P'$, translations, reflections, rotations) belongs strictly in Space and Shape, never in Linear Graphs; Stage 0 Cartesian Plane Renderer (`kind: "cartesian"` v1.0) supports native Quadrant I–IV labels via `type: "callout"` and passes `validate_cartesian_spec(spec) == []`.
* **Paper-First Attempt 1 & 1-Slip Retry Fork:** Paper-first bare final answer on Attempt 1 (with explicit opt-outs for `gr9_equ_003` domain restrictions and formal geometry proofs) and capped 1-slip retry fork (`used_slip_retry`, disabled on MCQs).
* **Anti-Spoiler, Privacy & Vocabulary Hygiene:** Zero Attempt-1 spoiler leaks, zero raw learner input echo, and `## Key Vocabulary` headings (never display `"EFAL"` in learner or teacher UI).
* **Editorial & Staff Conventions:** South African / British English spelling (`analyse`, `normaliser`, `personalisation`, `factorisation`, `programme`, `standardise`), Title Case headings (no all-caps UI labels), and refer to school staff as **teachers** or **educators**.
* **Locked Wave 8 3D Solids & DAG Root Anchoring:** Author 3D solid, 2D net, and scaling comparison diagrams deterministically via `app/generators/solid_spec.py` (`kind: "solid"`), `generators/grade9/_solids.py`, and fenced ```` ```solid-diagram ```` blocks (with `/dev/solid-preview` fail-closed in production); anchor any Term 2–4 Grade 9 blueprint whose master CAPS prerequisites are uncompiled Grade 7/8 nodes to a pedagogically valid compiled Grade 9 prerequisite so `compiled_only=True` keeps `gr9_num_001` and `gr9_pat_001` as the sole cold-start roots.
* **Locked Wave 9 Transformation Geometry & Cartesian Guardrails:** Keep Wave 9 Term 4 Transformation Geometry (`gr9_ssg_011`–`gr9_ssg_013`) strictly free of Constructions content (aligned to national CAPS ATP); dispatch `validate_cartesian_spec` whenever `spec.get("kind") == "cartesian"`; route 2-element symbolic coordinate-rule targets `(x ; y) -> (expr_x ; expr_y)` through `use_spec_grader` (`is_transformation_mapping_rule_target`) in both `app/api/practice.py` and `scripts/qa_swarm.py`; and wrap LaTeX math expressions inside `mc_options` with explicit `$ ... $` delimiters.
* **Protected Infrastructure & Auth:** `@harvestschools.org.za` Google Workspace OIDC with fail-closed production defaults (`APP_ENV=production` / `REQUIRE_AUTH=true`, `ENABLE_INSPECTOR_ENDPOINTS=false`, `ENABLE_DEV_ROUTES=false`), local-dev Teacher Dashboard bypass gated strictly on `NEXT_PUBLIC_REQUIRE_AUTH=false` / `effective_require_auth=False` (no `Authorization` header) with an `8 000 ms` `AbortController` timeout on `/v1/auth/me`, SA Copyright Act 98 of 1978 footer (`CopyrightFooter.tsx`), and Next.js `--webpack` build pin.

---

## 5. Next Immediate Priorities & Remaining Grade 9 CAPS Roadmap

### Pre-Beta Queue for 13 January 2027
1. **Final pre-beta security, POPIA, and Neon production hygiene check.**
2. **Classroom beta launch runbook for 13 January 2027** (learner onboarding, class unlocks, fallback checks).
3. **Live classroom beta observation & post-Week-1 telemetry review.**

### Remaining Grade 9 CAPS Roadmap (8 Uncovered Paper 2 Nodes)
* **Next Milestone — Wave 10 — Data Handling & Probability (8 nodes):** `gr9_dth_001`–`gr9_dth_008`
