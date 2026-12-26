# AXIOM_STATE.md — Ground-Truth Project Handover

**Last Updated:** 26 December 2026  
**Release Milestone:** `v0.5-prebeta-classroom-ux` (annotated tag pushed across both repositories)  
**Target Launch:** 13 January 2027 — Grade 9 Live Classroom Beta at Harvest Combined School  
**Product Goal:** High-fidelity, mastery-based adaptive mathematics learning engine for South African DBE CAPS Grades 8–12 (launch cohort: Grade 9 across 53 compiled CAPS nodes).

---

## 1. Release Milestone & Live Deployment State

* **Annotated Release Tag:** `v0.5-prebeta-classroom-ux`
  * **Backend (`axiom-math-engine`, `main`):** commit `23fd178`
  * **Frontend (`axiom-frontend`, `main`):** commit `bad81d0`
* **Live Production Endpoints (Verified 26 December 2026):**
  * **Frontend (Vercel):** `https://axiom-frontend-cyan.vercel.app` (HTTP 200)
  * **Backend (Google Cloud Run):** `https://axiom-math-engine-364807343834.us-central1.run.app` (OpenAPI live with `/v1/practice/leaderboard`; curriculum endpoints auth-protected)
* **Database & Migrations:**
  * Latest migration remains `003_classroom_ux_slip_and_class_unlock` (`alembic_version.version_num` widened to `VARCHAR(128)` on Neon).
  * Zero schema migrations were added in `v0.5-prebeta-classroom-ux`.
* **Stack Summary:**
  * **Frontend:** `C:\Users\Hagan\Desktop\axiom-frontend` — Next.js `16.4.5` (`--webpack`, never Turbopack), TypeScript, Tailwind CSS (`@tailwindcss/postcss`), KaTeX (`SaLatexMath`), deterministic SVG (`GeometryDiagram.tsx`).
  * **Backend:** `C:\Users\Hagan\Desktop\axiom-math-engine` — FastAPI, Python, SQLAlchemy (async), Neon PostgreSQL, SymPy deterministic verification, NetworkX DAG + FSRS/FIRe adaptive engine.

---

## 2. Verified Test & Build Gate Baseline

* **Backend (`axiom-math-engine`):**
  * `pytest -q -m "not redteam_llm"`: **493 passed, 0 failed**
  * `scripts/validate_curriculum_dag.py`: **PASS** — 53/53 compiled Grade 9 nodes, 107/107 weighted prerequisite edges, 0 cycles, 0 self-loops, 0 dangling edges
  * `verify_node.py` (200 seeds, KP1–KP4) on `gr9_pat_001`–`gr9_pat_003`: **0 findings**
  * `ruff`: **0 errors** across all modified/added files
* **Frontend (`axiom-frontend`):**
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

## 3. New Capabilities & Locked Contracts (`v0.5-prebeta-classroom-ux`)

1. **Deterministic DBE CAPS Grade 9 ATP Pacing & Strand Rename:**
   * `app/curriculum/atp.py` assigns `atp_term` (`1..4`), `atp_unit`, and `atp_order` (`1..53`, topologically aligned to all 107 edges) across all 53 Grade 9 nodes.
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
* **Paper-First Attempt 1 & 1-Slip Retry Fork:** Paper-first bare final answer on Attempt 1 (with explicit opt-outs for `gr9_equ_003` domain restrictions and formal geometry proofs) and capped 1-slip retry fork (`used_slip_retry`, disabled on MCQs).
* **Anti-Spoiler, Privacy & Vocabulary Hygiene:** Zero Attempt-1 spoiler leaks, zero raw learner input echo, and `## Key Vocabulary` headings (never display `"EFAL"` in learner or teacher UI).
* **Editorial & Staff Conventions:** South African / British English spelling (`analyse`, `normaliser`, `personalisation`, `factorisation`, `programme`, `standardise`), Title Case headings (no all-caps UI labels), and refer to school staff as **teachers** or **educators**.
* **Protected Infrastructure & Auth:** `@harvestschools.org.za` Google Workspace OIDC with fail-closed production defaults (`REQUIRE_AUTH=true`, `ENABLE_INSPECTOR_ENDPOINTS=false`, `ENABLE_DEV_ROUTES=false`), SA Copyright Act 98 of 1978 footer (`CopyrightFooter.tsx`), and Next.js `--webpack` build pin.

---

## 5. Next Immediate Priorities (Pre-Beta Queue for 13 January 2027)

1. **Final pre-beta security, POPIA, and Neon production hygiene check.**
2. **Classroom beta launch runbook for 13 January 2027** (learner onboarding, class unlocks, fallback checks).
3. **Live classroom beta observation & post-Week-1 telemetry review.**
