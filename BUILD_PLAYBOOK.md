## 1. Proven Pipeline Rules (Keep Locked for All Future Waves)

- **One-File Dump Workflow (Never Copy Block-by-Block):** In Google AI Studio, press `Ctrl + A`, `Ctrl + C` on the full output, save it into a single file (`scripts/waveX_dump.md`), and run `unpack_batch.py`. Never manually create node folders or copy individual Markdown/JSON blocks.
- **Lint & Compile Before Spending Antigravity Quota:** Always run `python scripts/lint_blueprint.py` (`Total issues: 0`) and `python scripts/build_graph.py` (`0 cycles`) before opening Antigravity. Fixing a formatting or schema error locally takes 10 seconds and costs 0% quota.
- **Strict `spec.json` Compiler Contract:**
  - Use `[[param]]` placeholders everywhere (never `{param}`, which collides with LaTeX braces).
  - Include an explicit `target_answer` on every task.
  - Set top-level `"grading_mode": "per_task"` whenever tasks inside a node mix grading modes.
  - Enforce locked mastery rules: 5 consecutive with `hard_reset` for `single_answer` / `guided_steps`; 3 consecutive with `soft_decrement` for `multi_part_scenario`.
- **200-Seed Verification Gate (`verify_node.py`):** Every generator must pass all 10 quality gates across 200 seeds with `evaluate_trap_diagnostics(..., strict=True)` (zero `NameError`s, zero distractor collisions, zero canonical-answer trap matches, zero SymPy timeouts, and full Rule 10 faded-step self-verification).
- **Split Backend and Frontend Antigravity Passes:** Run Pass 1 strictly on `axiom-math-engine` (generators, graders, `verify_node.py`, `pytest`), then Pass 2 on `axiom-frontend` (`LessonPlayer`, `TeachersNotebook`, `npm run build`). Always instruct Antigravity to inspect `practice.py` and `grading.py` before touching frontend payloads.
- **Full Test Suite Verification:** Never accept a green run on only a newly created test file. Always run the full active `pytest` suite plus `npx tsc --noEmit`, `npm run lint`, and `npm run build` (or `npx next build --webpack`).
- **Curriculum Build Order (Foundation Help Deferred):** Complete all Grade 9 nodes first before building Foundation Help / prerequisite-node drilling. Once Grade 9 is complete, work backwards down the prerequisite graph into Grade 8 and Grade 7 so every Foundation Help link points to a live, compiled node.

## 2. Hard Anti-Bug Rules (Caught in Waves 1–3B — Never Repeat)

- **Deterministic Task Rotation (No Random-With-Replacement):** Generators must cycle or shuffle deterministically across all task types and sub-variants within each tier so learners never get 3–4 identical answers (such as `Q, R` or `Undefined`) in a row.
- **Branch `solution_steps_template` in Python:** Never put conditional `If x > 0 / If x = 0 / If x < 0` prose or multi-variant explanations into a single template string. Select the exact step list matching the generated seed.
- **Worked Example Parity & Anti-Spoiler:**
  - "Try Final Step" must render the node's actual `ui_input_type` (`multi_select_chips`, `two_box_bounds`, `multi_part_inputs`, etc.) and grade using the node's registered normalized grader (stripping `R`, spaces, and accepting `,` or `.`).
  - **Single Source of Truth for Example Tabs:** `LessonPlayer` must own active Example 1–4 tab selection and `/v1/practice/example` fetching (keyed by `node_id + kp + seed` with `AbortController` guards). Never let `TeachersNotebook` hold disconnected tab state that drifts from the right-hand **Check Step** panel.
  - The left-hand Worked Example must never display the exact same task variant as the live right-hand practice question.
  - Never use boilerplate labels like `Step 1: Follow the worked calculation.`
- **Stage Flow & EFAL Layout:**
  - Render `lesson.md` as stepped Key Cards (Key Vocabulary, Core Rules, Worked Examples, Watch Out) with a secondary Full Page toggle.
  - Auto-open Lesson Notes / Study Cards on Stage 1 only; Stages 2–4 must stay in Practice mode (with `← Review Lesson` available on demand).
- **SA Notation & LaTeX Hygiene:**
  - Wrap decimal commas as `{,}` in LaTeX so `SaLatexMath` does not insert a list space (`12,23`, not `12, 23`).
  - Never place raw `$` currency symbols inside `$...$` math blocks (use `\text{USD}\,` or `\text{R}`).
  - Strictly one `=` sign per line in all worked steps and tables.
  - Never render raw Markdown asterisks (`**`) inside Key Rule boxes.
- **Protected Code:** Never modify `SaLatexMath`, `lib/api.ts` dynamic URL resolution, Supabase RLS migrations, or `sympy_pool.py` (2-worker / 3-second timeout) unless explicitly scoped.
- **Exact Arithmetic & Financial Consistency (Caught in QA Swarm):** Never truncate intermediate values with `int(round(...))` (use exact `Decimal` or rational arithmetic before final display rounding), and constrain percentage/financial generators (e.g., `(cp * pct) % 100 == 0`) so displayed Rand values match the exact target answer.
- **Echo & Prime-Factorisation Structural Guards:** Enforce AST form guards (`STANDARD_DECIMAL_OR_INT`, `EXPANDED_POLYNOMIAL`, `PRIME_FACTORISATION`) so unsimplified echoes (e.g., `62 * 1`, `4 + (y + 11)`, or raw composites like `90`) are rejected with `FORM_MISMATCH`.
- **Dynamic `multi_line_steps` & Unreduced Working:** Match required step counts to the true mathematical steps (e.g., 2 lines for $3^x = 243$, 3 lines for $2^{x+3} = 16$ or $3 \cdot 5^x = 375$ — never force a learner to duplicate a line). Allow valid unreduced numeric division (e.g., `5^x = 375/3`) in intermediate steps.
- **SA Decimal Commas in Previews & God Mode:** Live Math Preview and God Mode `Auto-Fill Answer` must format decimals with South African commas (`{,}`), while grading leniently accepts either `,` or `.` from learners.
- **Rule 10: Faded-Step Self-Verification:** Every `worked_example` and `twin_example` across all KPs and seeds must pass deterministic faded-step self-verification in both Gate 2 (`verify_node.py`) and Gate 4 Agent 1 (`scripts/qa_swarm.py`):
  - `faded_step_prompt_latex` (ending in `= \square$`) and `faded_step_canonical_answer` must be non-empty and self-grade as `is_correct=True` under the faded-step grading logic.
  - `faded_step_prompt_latex` must NEVER contain `"Classification"` unless `example_prompt_sa_latex` actually asks to classify a sequence or select number sets.
  - `modelled_steps[-1]` must never spoil the canonical answer string, yet must mathematically agree with `faded_step_canonical_answer` (RHS SymPy/numeric equivalence on equations including SA decimal commas `,` / `{,}` / `.`, or prose consistency when the final step has no `=`). Any violation fails `verify_node.py` and raises a `CRITICAL` defect in Agent 1.

## 3. Context-Rot Protocol (When You Must Switch to a New Chat)

Switch to a fresh chat immediately whenever any of the triggers below occur—do not push through a degraded thread.

| Tool | Switch to a New Chat When... | Why |
| :--- | :--- | :--- |
| **Google AI Studio (Blueprints)** | • You finish 1 Wave (5–10 nodes) or 2 Batches.<br>• You attach a new PDF (e.g., Section 2 / Term 2 notes).<br>• Output starts dropping `[[param]]` syntax or repeating earlier nodes. | Long PDF + 10-node JSON histories degrade strict JSON/LaTeX compliance. |
| **Antigravity (Code Builder)** | • Every single Pass (e.g., Wave 2 Backend = Chat A; Frontend Polish = Chat B; Wave 3 Backend = Chat C).<br>• Immediately after a green `verify_node.py` + `npm run build`. | Antigravity reads files directly from disk; carrying old diffs wastes quota and causes stale-code edits. |
| **Gemini (Architect / Reviewer)** | • You finish a complete milestone (e.g., Term 1 deployed, starting Term 2).<br>• The chat exceeds ~25–30 turns or includes 3+ full terminal/code dumps.<br>• You notice the model referencing a retired file, old filename, or superseded rule. | Prevents drift between old drafts and current repo state. |

## 4. Wave 3B+ Schema Additions (FIRe Edge Weights & Automaticity Telemetry)

- **Weighted Prerequisite Edges (FIRe Encompassing Weights):**
  - Every prerequisite edge supports an optional `weight` float in `[0.0, 1.0]` (default `1.0`).
  - Set `prerequisite_weights` (e.g. `{"gr9_rat_001": 0.4}`) or `prerequisite_edges` in `spec.json` for partial or cross-strand links (typically `0.35`–`0.5` where a multi-step or cross-topic node only partially exercises an earlier skill). Omit or set `1.0` for direct full encompassings.
  - `scripts/build_graph.py` compiles both per-node `prerequisite_edges` and top-level `edges` into `curriculum_graph.json`, and `app/adaptive/fsrs_fire.py` scales FIRe implicit credit by `gamma^d * prod(edge_weights)` across ancestor paths.
- **Automaticity Target (`target_seconds_per_item`):**
  - Optional top-level (or per-task) positive `int`/`float` in `spec.json` (defaults to `null` / omitted for backward compatibility with Wave 1–2 specs). Validated by `scripts/lint_blueprint.py`, `scripts/build_graph.py`, and `app/generators/spec_engine.py`.
  - Recommended automaticity baselines for Wave 3B+ specs: `25`–`45` s for `single_answer`, `45`–`75` s for `guided_steps`, and `90`–`150` s for `multi_part_scenario`.
  - Reference `spec.json` templates for Wave 3B+: `blueprints/gr9_exp_001/spec.json` (`single_answer`, `target_seconds_per_item: 30`) and `blueprints/gr9_exp_004/spec.json` (`guided_steps`, `target_seconds_per_item: 60`).
- **Response-Time Telemetry (`response_time_ms`):**
  - `POST /v1/practice/submit` accepts optional `response_time_ms` (`int >= 0`, default `null`), persists it to `fsrs_review_events`, and emits structured telemetry logs paired with `target_seconds_per_item` when configured.

## 5. Zero-Student-Tester Policy & 5-Agent QA Swarm Gate

- **Core Rule — Never Use Students as Testers:** Struggling South African learners must never be used to test unverified nodes. A single unfair grading bug, wrong target answer, or confusing step count can shatter a learner's confidence. Every node must pass the full deterministic gates, the 5-Agent QA Swarm, and a Principal Browser Smoke Test before any learner sees it.
- **5-Agent Adaptive QA Swarm (`scripts/qa_swarm.py` + `scripts/qa_schemas.py`):** Run `cmd /c .venv\Scripts\python.exe scripts\qa_swarm.py --nodes <wave_ids>` after Backend Pass 1 and before Frontend Pass 2:
  1. **Agent 1 (Adversarial Grader — Deterministic Python):** Tests SA input variants (`,` vs `.`, `x = <val>` vs `<val>`), unsimplified echo attacks (0 false positives), every declared `trap_id`, and Rule 10 faded-step self-verification across `worked_example` and `twin_example`.
  2. **Agent 2 (Seed, Diversity & Mobile Width Auditor — Deterministic Python, 200 seeds):** Checks answer entropy (`>15%` single answer on non-MCQ), 5-streak prompt uniqueness, anti-spoiler collisions against `lesson.md`, mastery streak soft-locks, and display equations/steps exceeding 95 characters (mobile KaTeX overflow).
  3. **Agent 3 (Blind Solver — Gemini Flash):** Solves 12 diverse seeds blind (target answers and solutions stripped) and grades via Axiom's engine; any mismatch is flagged `critical`.
  4. **Agent 4 (Grade-Adaptive EFAL Learner Persona — Gemini Flash):** Audits `lesson.md` and prompts as a struggling Grade `N` SA EFAL learner for unexplained jargon, missing Key Card terms, and cognitive leaps.
  5. **Agent 5 (Grade-Adaptive CAPS & Direct Instruction Examiner — Gemini Flash):** Audits Q1–Q5 progression, SA CAPS notation, worked-solution step gaps, and distractor quality.
- **Triage Gate (`qa_reports/SUMMARY_DASHBOARD.md`):**
  - `BLOCK` (deterministic failure, any `critical` issue, or Blind Solver `< 100%`) must be fixed with regression tests before moving on.
  - `INSPECT` (`high`/`medium` only, 0 criticals, `Det=PASS`) or `SHIP` may proceed to Frontend Pass 2.
- **Windows Antigravity & Cleanup Rules:**
  - Always instruct Antigravity to prefix Windows shell commands with `cmd /c` so terminal processes exit cleanly without EOF hangs.
  - On local Node v26 machines where Next.js 16 Turbopack hits a worker IPC panic, verify the production build with `cmd /c npx next build --webpack` alongside `npx tsc --noEmit` and `npm run lint`.
  - Delete any temporary scratch scripts or panic logs (`apply_spec_updates.py`, `verify_exponents.mjs`, `next-panic-*.log`, `wave*_dump.txt`) before committing.
- **Principal Browser Smoke Test (Before Committing Frontend):**
  - Verify in Inspector God Mode: Dashboard node count, **Example 1–4 tab switching + Check Step sync**, SA decimal comma Live Math Preview & `Auto-Fill Answer`, dynamic `multi_line_steps` count, `Instant Master Node`, and `response_time_ms` in the `/v1/practice/submit` network payload.