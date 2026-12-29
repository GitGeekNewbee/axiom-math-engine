# AXIOM_STATE.md — Ground-Truth Project Handover

**Last Updated:** 29 December 2026  
**Release Milestone:** `v0.6-wave6-linear-graphs` + PR #16 (`48dca61` merged 29 December 2026 — Wave 6 Linear Graphs `gr9_pfa_014`–`gr9_pfa_019` deployed, QA-audited & seeded to Neon PostgreSQL)  
**Target Launch:** 13 January 2027 — Grade 9 Live Classroom Beta at Harvest Combined School  
**Product Goal:** High-fidelity, mastery-based adaptive mathematics learning engine for South African DBE CAPS Grades 8–12 (launch cohort: Grade 9 across **59** compiled CAPS blueprints; **650** total CAPS nodes, **1 041** directed edges, **116** compiled blueprint edges, `0` cycles).

---

## 1. Release Milestone & Live Deployment State

* **Live Production Release Baseline (`v0.6-wave6-linear-graphs` + PR #16):**
  * **Backend (`axiom-math-engine`, `main`):** commit **`48dca61`** (PR #16 merged **29 December 2026**)
  * **Frontend (`axiom-frontend`, `main`):** commit `93228b0`
* **Live Production Endpoints (Verified 29 December 2026):**
  * **Frontend (Vercel):** `https://axiom-frontend-cyan.vercel.app` (HTTP 200)
  * **Backend (Google Cloud Run):** `https://axiom-math-engine-364807343834.us-central1.run.app` (deployed via GitHub `main` Cloud Build trigger; OpenAPI live; curriculum endpoints auth-protected)
* **Database & Migrations:**
  * Latest migration remains `003_classroom_ux_slip_and_class_unlock` (`alembic_version.version_num` widened to `VARCHAR(128)` on Neon).
  * Zero schema migrations were added in `v0.5-prebeta-classroom-ux`, `v0.6-wave6-linear-graphs`, or PR #16.
  * Live **Neon PostgreSQL** is seeded with **650** CAPS nodes, **1 041** directed edges (`0` cycles), and all **59** compiled Grade 9 CAPS blueprints (**116** compiled blueprint edges).
* **Stack Summary:**
  * **Frontend:** `C:\Users\Hagan\Desktop\axiom-frontend` — Next.js `16.4.5` (`--webpack`, never Turbopack), TypeScript, Tailwind CSS (`@tailwindcss/postcss`), KaTeX (`SaLatexMath`), deterministic SVG (`GeometryDiagram.tsx`, Cartesian Plane Renderer v1.0).
  * **Backend:** `C:\Users\Hagan\Desktop\axiom-math-engine` — FastAPI, Python, SQLAlchemy (async), Neon PostgreSQL, SymPy deterministic verification, NetworkX DAG + FSRS/FIRe adaptive engine.

---

## 2. Verified Test & Build Gate Baseline

* **Backend (`axiom-math-engine`, `main` `48dca61`, PR #16 merged 29 December 2026):**
  * `pytest -q -m "not redteam_llm"`: **618 passed, 0 failed**
  * `scripts/lint_blueprint.py blueprints`: **59/59** compiled Grade 9 CAPS blueprints checked, `0` issues
  * `scripts/validate_curriculum_dag.py`: **PASS** — **59/59** compiled Grade 9 blueprints, **116** compiled blueprint edges, **650** total CAPS nodes, **1 041** directed edges, `0` cycles, `0` self-loops, `0` dangling edges, seeded to live Neon PostgreSQL
  * `verify_node.py` (**26 `check_*` guards**) on `gr9_pfa_014`–`gr9_pfa_019` (4 800 seeds total, KP1–KP4): **6 passed, 0 flagged** (28/28 embedded `cartesian-diagram` specs pass `validate_cartesian_spec(spec) == []`)
  * `ruff check app scripts tests`: **0 errors**
  * **5-Agent QA Swarm (`scripts/qa_swarm.py`) & PR #16 (`48dca61`):** Wave 6 (`gr9_pfa_014`–`gr9_pfa_019`) audited on `gemini-3.5-flash-lite` with **6/6 `Det=PASS`** and **100% mathematical Blind Solver accuracy** (the 2 `gr9_pfa_019` Blind Solver flags were Flash-Lite JSON `\x0c` form-feed escape typos on `\frac`, not maths or grading defects). PR #16 also merged runtime fixes (`sa_lexer.py` LaTeX-spaced coordinates; `spec_engine.py` parenthesised coordinate trap splitting and `submitted_c=None`) and `qa_swarm.py` / `qa_schemas.py` alignment (`VISUAL_REQUIRED` skip, `diagram_spec` digest in `duplicate_prompt_streak`, `sketch_with_self_check` variants, `allow_decimal_point=False` parity, `reasoning_brief` before `computed_answer`).
* **Frontend (`axiom-frontend`, `v0.6-wave6-linear-graphs` `main` `93228b0`):**
  * `npx tsc --noEmit`: **0 errors**
  * `npm run lint`: **0 errors/warnings**
  * `npm run build` (Next.js `16.4.5` `--webpack`): **passed**, 7/7 static pages generated
* **Manual Desktop & `360 px` Mobile Smoke Test:** **8/8 checks passed**
  1. Teacher ATP Mastery
  2. Grouped Class Unlocks
  3. Workbook Mode Print Studio
  4. Number-Set LaTeX Memos
  5. 3-Window Leaderboards + Personal Standing
  6. `360 px` Mobile Learn Dashboard
  7. Pattern Diagrams
  8. Mobile Auto-Focus & Smooth Scroll

---

## 3. Completed Curriculum Waves & Locked Contracts

### Wave 6 Complete (`v0.6-wave6-linear-graphs` — Term 3 Linear Graphs, PRs #10–#12 & #14)
Locked 6-node Grade 9 CAPS Linear Graphs sequence compiled into the `59/59` baseline and seeded to live Neon PostgreSQL:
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
   * `app/curriculum/atp.py` assigns `atp_term` (`1..4`), `atp_unit`, and `atp_order` (`1..59`, topologically aligned to all 116 edges) across all 59 compiled Grade 9 nodes.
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
* **Protected Infrastructure & Auth:** `@harvestschools.org.za` Google Workspace OIDC with fail-closed production defaults (`APP_ENV=production` / `REQUIRE_AUTH=true`, `ENABLE_INSPECTOR_ENDPOINTS=false`, `ENABLE_DEV_ROUTES=false`), local-dev Teacher Dashboard bypass gated strictly on `NEXT_PUBLIC_REQUIRE_AUTH=false` / `effective_require_auth=False` (no `Authorization` header) with an `8 000 ms` `AbortController` timeout on `/v1/auth/me`, SA Copyright Act 98 of 1978 footer (`CopyrightFooter.tsx`), and Next.js `--webpack` build pin.

---

## 5. Next Immediate Priorities (Pre-Beta Queue for 13 January 2027)

1. **Final pre-beta security, POPIA, and Neon production hygiene check.**
2. **Classroom beta launch runbook for 13 January 2027** (learner onboarding, class unlocks, fallback checks).
3. **Live classroom beta observation & post-Week-1 telemetry review.**
