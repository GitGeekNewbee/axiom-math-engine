# Axiom Context Pack — Engineering & Verification
_Generated: 2026-12-07 16:18_


---

# Axiom Math Engine — Autonomous Agent Operating Rules

## 1. Protected Core Infrastructure (Do Not Modify Unless Explicitly Scoped)
The following files are verified and locked. Do **not** edit, overwrite, or refactor them unless a prompt explicitly scopes a change to them:
- `C:\Users\Hagan\Desktop\axiom-math-engine\app\main.py`
- `C:\Users\Hagan\Desktop\axiom-math-engine\app\db\session.py`
- `C:\Users\Hagan\Desktop\axiom-math-engine\app\db\models.py`
- `C:\Users\Hagan\Desktop\axiom-math-engine\app\notation\sympy_pool.py`
- `C:\Users\Hagan\Desktop\axiom-frontend\lib\api.ts`
- `C:\Users\Hagan\Desktop\axiom-frontend\components\SaLatexMath.tsx`

*(Note: `grading.py`, `spec_engine.py`, `sa_lexer.py`, `ast_forms.py`, `verify_node.py`, `qa_swarm.py`, `app/page.tsx`, `LessonPlayer.tsx`, and `LearnerDashboard.tsx` may be updated only during their designated Backend Pass 1 or Frontend Pass 2 scopes.)*

## 2. Server, Shell & Directory Discipline
- **Never** start, stop, or restart `uvicorn` or `npm run dev`. Both servers run in dedicated user terminals.
- **Windows Shell Rule:** Always prefix Windows shell commands with `cmd /c` in Antigravity so terminal processes exit cleanly without EOF hangs. In interactive PowerShell, prefix local executables with `.\` (e.g., `.\.venv\Scripts\python.exe`).
- **Zero Stray Files:** Delete any temporary scratch scripts, dump files, or panic logs before finishing, and never commit `axiom_local.db` test noise (`git checkout -- axiom_local.db`).
- **Strict Repo Separation:**
  - **Pass 1 (Backend Only):** Work exclusively inside `C:\Users\Hagan\Desktop\axiom-math-engine` (`blueprints/<node_id>/`, `generators/grade9/`, `app/generators/`, `app/notation/`, `tests/`). Never touch `axiom-frontend`.
  - **Pass 2 (Frontend Only):** Work exclusively inside `C:\Users\Hagan\Desktop\axiom-frontend` (`app/page.tsx`, `components/LearnerDashboard.tsx`, `components/LessonPlayer.tsx`, `components/TeachersNotebook.tsx`). Never touch `axiom-math-engine`.
- **Antigravity CLI (`agy`) Repo Switching:** Always run `/exit` inside `agy` before running `cd` to switch repositories between Pass 1 (`axiom-math-engine`) and Pass 2 (`axiom-frontend`).
- **Blueprint Directory Layout:** All compiled blueprints live flat under `blueprints/<node_id>/` (`lesson.md` + `spec.json`), never inside nested grade subfolders like `blueprints/grade9/`.

## 3. Master Node Architecture Standard (Waves 1–3E)
Every compiled node must follow the current `spec_engine.py` + `blueprints/<node_id>/` + `generators/grade9/` standard (reference examples: `gr9_alg_001`–`gr9_alg_009`, algebraic-fraction reference nodes `gr9_alg_010`–`gr9_alg_013`, `gr9_fnc_002`, `gr9_exp_004`):
- **4 Knowledge Points (`cognitive_level` 1, 2, 3, 4)** with deterministic task rotation and strict occurrence-count incrementing across repeated tier slots (zero 5-streak duplicate collisions).
- **Interactive Worked & Twin Examples on Every KP:**
  - `rule_summary_sa_latex`: Clear CAPS rule explanation using Title Case headings (never all-capital letters or CSS `uppercase` transforms). Keep parentheses inside `$ ... $` delimiters.
  - `example_prompt_sa_latex`: Distinct numbers/variables from the active practice problem.
  - `modelled_steps`: Explicit transformation steps with accurate, non-boilerplate `explanation_short` labels and at most one `=` sign per line.
  - `faded_step_prompt_latex`: Must end in `= \square$` (for equalities/expressions) or `:\ \square$` (for inequalities — never place `=` before `<`, `>`, `≤`, or `≥`) and pair with `faded_step_canonical_answer`.
- **Single Source of Truth (`LessonPlayer.tsx`):** `LessonPlayer` owns Example 1–4 tab selection, `/v1/practice/example` fetching (with `AbortController` guards), and faded-step grading (including commutative `FACTORED_PRODUCT` equivalence via `parseFactoredProductCanonical`).
- **Symbolic Grading & Structural Guards:**
  - Factorisation tasks enforce `RequiredASTForm.FACTORED_PRODUCT` (`is_completely_factored_ast`), accepting commutative bracket/factor order while rejecting unfactored sums and partial factorisations.
  - `single_select_mcq` tasks with text answers route via exact option-ID / choice-string matching without SymPy parsing.
  - Every declared `trap_id` in `spec.json` must be deterministically testable under `evaluate_trap_diagnostics(..., strict=True)` with zero distractor collisions across 200 seeds.
  - **Literal Step 1 Grader Alignment (`multi_line_steps`):** If a task prompt or step guide instructs a specific opening step, the grader must accept that literal Step 1 alongside condensed valid progressions.
  - **Forward-Compatible Node-Count Tests:** Wave test suites must assert `>= N` (never `== N`) on compiled curriculum node counts so future waves do not break earlier tests.
- **South African CAPS Notation Compliance:**
  - Use South African / British English spelling (`factorisation`, `analyse`, `programme`, `normalised`).
  - Use decimal commas `{,}` in all LaTeX and display previews (lenient `,` or `.` grading).
  - Strictly **one `=` sign per line** in all worked solutions, `solution_steps_template` entries, and tables.
  - Never place raw `$` currency symbols inside `$ ... $` math blocks (use `\text{R}` or `\text{USD}\,`).
  - Use `\times` for numerical multiplication, wrap negative second factors in brackets (`-6 \times (-3) = 18`), write variables in alphabetical order (`2ab`), and arrange final polynomials in descending powers.
  - Place geometric proof reasons on the **same line** as the mathematical statement.
  - Never use all-capital letters for words in headings or UI labels (including Tailwind `uppercase` classes).

## 4. Mandatory Verification Gates
A wave is not complete until all gates pass. Run `.\scripts\Invoke-AxiomGate.ps1` directly under `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` (never use `powershell -ExecutionPolicy Bypass -File ...`, which triggers Norton Behavioral Protection `IDP.Generic`):
1. **Pre-Flight Validate, Lint & Graph:** `.\.venv\Scripts\python.exe scripts\validate_blueprint.py <wave_ids>` followed by `.\.venv\Scripts\python.exe scripts\lint_blueprint.py blueprints` (`0` issues) and `.\.venv\Scripts\python.exe scripts\build_graph.py blueprints` (`0` cycles).
2. **Standardised Wave Dev Loop:** `.\scripts\Invoke-AxiomGate.ps1 -Mode Wave -Nodes <wave_ids>` (runs `validate_blueprint.py`, `lint_blueprint.py blueprints`, 200-seed `verify_node.py` across all 10 gates including Rule 10, `pytest`, and frontend `tsc --noEmit`).
3. **Full Ship Gate:** `.\scripts\Invoke-AxiomGate.ps1 -Mode Full -Nodes <wave_ids>` (runs `lint_blueprint.py blueprints`, `build_graph.py blueprints`, full backend `pytest` with `0` failures, 5-Agent QA Swarm with `0` `BLOCK` / `0` criticals / `100%` Blind Solver agreement, and frontend `npx tsc --noEmit`, `npm run lint`, and `npx next build --webpack`).
4. **PostgreSQL Seeding Gate:** `.\scripts\Invoke-AxiomGate.ps1 -Mode Seed` (interactive confirmation wrapper around `scripts\seed_curriculum.py`).
5. **Standalone Gate Commands (when running individual checks):**
   - **200-Seed Verification (All 10 Gates including Rule 10):** `cmd /c ".venv\Scripts\python.exe scripts/verify_node.py --all --seeds 200"`.
   - **Full Backend Test Suite:** `cmd /c ".venv\Scripts\pytest.exe"` (`0` failures).
   - **5-Agent QA Swarm:** `cmd /c ".venv\Scripts\python.exe scripts/qa_swarm.py --nodes <wave_ids>"` (`0` `BLOCK`, `0` criticals, `100%` Blind Solver agreement).
   - **Frontend Build Gates:** `cmd /c "npx tsc --noEmit"`, `cmd /c "npm run lint"`, and `cmd /c "npx next build --webpack"`.

---

## 2. Hard Anti-Bug Rules (Caught in Waves 1–3E — Never Repeat)

- **Deterministic Task Rotation & Slot Occurrence Indexing:** Generators must cycle deterministically across all task types and sub-variants within each tier, and repeated slots in `_TIER_SLOTS` must strictly increment occurrence counts in `_select_cycled_slot` to prevent `duplicate_prompt_streak` (`HIGH`) flags in `qa_swarm.py`.
- **Branch `solution_steps_template` in Python:** Never put conditional `If x > 0 / If x = 0` prose into a single template string. Select the exact step list matching the generated seed.
- **Worked Example Parity & Anti-Spoiler:**
  - "Try Final Step" must render the node's actual `ui_input_type` and grade using the node's registered normalised grader (stripping `R`, spaces, accepting `,` or `.`, and accepting commutative factor order via `parseFactoredProductCanonical`).
  - **Single Source of Truth for Example Tabs:** `LessonPlayer` owns active Example 1–4 tab selection and `/v1/practice/example` fetching (keyed by `node_id + kp + seed` with `AbortController` guards).
  - The left-hand Worked Example must never display the exact same task variant as the live right-hand practice question.
  - Never use boilerplate labels like `Step 1: Follow the worked calculation.` or duplicate step labels.
- **Stage Flow, Mastery State & EFAL Layout:**
  - Render `lesson.md` as stepped Key Cards (Key Vocabulary, Core Rules, Worked Examples, Watch Out) with a secondary Full Page toggle.
  - Auto-open Lesson Notes / Study Cards on Stage 1 only; Stages 2–4 stay in Practice mode (with `← Review Lesson` available on demand).
  - **Prevent Stage 4 Mastery Loops (`page.tsx` & `LessonPlayer.tsx`):** Preserve `pendingCorrectKeyRef` in `app/page.tsx` so `fetchDashboard()` does not double-count a newly persisted pass before the learner clicks `Continue to Next Question →`, and keep Inspector Mode `S4` progress calculation aligned with `NodeProgressHeader` so completing Stage 4 Q5 surfaces `Complete Lesson & View Summary →`.
  - **Dynamic Term Headers & Title Case UI:** Compute compiled term ranges dynamically (`Terms 1–2`, etc.) in `LearnerDashboard.tsx` and `page.tsx` instead of hardcoding `"Term 1"`, and never apply Tailwind `uppercase` classes to headings.
- **SA Notation & LaTeX Hygiene:**
  - Wrap decimal commas as `{,}` in LaTeX so `SaLatexMath` does not insert a list space (`12,23`, not `12, 23`).
  - Never place raw `$` currency symbols inside `$...$` math blocks (use `\text{USD}\,` or `\text{R}`).
  - Strictly one `=` sign per line in all worked steps, `solution_steps_template` entries, and tables.
  - Never place `=` directly before an inequality (`<`, `>`, `≤`, `≥`); use a colon (`:\ \square$`).
  - Never render raw Markdown asterisks (`**`) inside Key Rule boxes.
- **Symbolic, Algebraic & Factorisation Grading (Waves 3C–3D):**
  - Multi-variable algebraic terms (`ab`, `a^2b`, `ab^2`) must always route to SymPy symbolic equivalence, never plain-text string matching.
  - Square brackets (`[ ]`, `\left[ \right]`) in nested algebraic expressions are normalised to parentheses in `sa_lexer.py`.
  - **Factorisation AST Guard (`RequiredASTForm.FACTORED_PRODUCT`):** `is_completely_factored_ast` accepts any commutative bracket/factor order while rejecting unfactored sums, partial numerical/variable HCFs remaining inside brackets, and incomplete DOTS/trinomial factorisations.
  - **No Hidden Secondary Factorisation:** On HCF-only trinomial tasks (`gr9_alg_006` `hcf_trinomial_positive`), constrain the inner quadratic's discriminant (`b^2 - 4ac < 0` or non-square) so `"Factorise completely"` never has an unintended second factorisation step.
  - **Exact MCQ Routing:** `single_select_mcq` tasks with text answers (e.g., `dots_sum_of_squares_trap_mcq`) route via exact option-ID / choice-string matching without SymPy parsing.
  - **Multi-Line Step Modes (`LessonPlayer.tsx`):** Use `algebraic_steps` or `factorisation_steps` modes with task-specific step guidance pills and realistic non-spoiler placeholders (never prefixing `x = ` during `Auto-Fill Answer`). `handleInspectorAutoFill` must use `Math.max(multiLineGuide?.expectedSteps, bundle.expected_arity, canonical_answers.length)` so 3-line tasks are never truncated.
  - **No Compressed Mental Steps:** Never force learners to combine two distinct algebraic operations on one line (e.g., nested brackets in `gr9_alg_002` require 3 explicit lines: expand inner bracket → collect like terms inside bracket → multiply by outside monomial, accepting `[...]` or `(...)` interchangeably on intermediate lines).
  - The Math Tools toolbar includes `<`, `>`, `≤` (inserts `<=`), and `≥` (inserts `>=`), with KaTeX Live Math Preview rendering both ASCII and Unicode inequalities cleanly as `\le` and `\ge`.
- **Exact Arithmetic & Structural Guards:** Use exact `Decimal` or rational arithmetic before final display rounding. Enforce AST form guards (`STANDARD_DECIMAL_OR_INT`, `EXPANDED_POLYNOMIAL`, `PRIME_FACTORISATION`, `FACTORED_PRODUCT`) so unsimplified echoes are rejected with `FORM_MISMATCH`.
- **Rule 10: Faded-Step Self-Verification:** Every `worked_example` and `twin_example` across all KPs and seeds must pass deterministic faded-step self-verification in both Gate 2 (`verify_node.py`) and Gate 4 Agent 1 (`scripts/qa_swarm.py`):
  - `faded_step_prompt_latex` (ending in `= \square$` or `:\ \square$`) and `faded_step_canonical_answer` must be non-empty and self-grade as `is_correct=True`.
  - `faded_step_prompt_latex` must NEVER contain `"Classification"` unless `example_prompt_sa_latex` asks to classify a sequence or select number sets.
  - `modelled_steps[-1]` must never spoil the canonical answer string, yet must mathematically agree with `faded_step_canonical_answer`. Any violation fails `verify_node.py` and raises a `CRITICAL` defect in Agent 1.
- **Rational & Algebraic-Fraction Grading & Preview (Wave 3E):** Enforce rational/algebraic-fraction AST grading so unsimplified or uncancelled algebraic fractions are rejected while mathematically equivalent simplified forms pass. In the frontend (`LessonPlayer.tsx`), use `algebraic_fraction_steps` multi-line mode, render inline fractions cleanly via `convertBalancedInlineFractions`, and grade faded-step checks with `parseRationalCanonical`.
- **Literal Prompt-to-Grader Alignment on `multi_line_steps`:** Whenever a task prompt or step-guidance pill instructs a specific opening step, the grader must accept that literal Step 1 alongside mathematically equivalent condensed valid progressions.
- **Pre-Swarm Hygiene (Worked-Example Exclusion, EFAL Glossary & Step Width):**
  - Exclude all `lesson.md` worked-example number/parameter tuples in generators so live practice seeds never duplicate a lesson worked example.
  - Define every rule or prompt abbreviation and technical term in the EFAL Key Cards (`Key Vocabulary` / `Core Rules`).
  - Keep every solution step (`modelled_steps` and `solution_steps_template`) `<= 95` characters to avoid horizontal card overflow.
- **Forward-Compatible Node-Count Test Assertions:** Always assert `>= N` (never `== N`) on compiled curriculum node counts in wave test suites so later waves do not break earlier tests.

---

## 4. Wave 3B+ Schema Additions (FIRe Edge Weights & Automaticity Telemetry)

- **Weighted Prerequisite Edges (FIRe Encompassing Weights):** Set `prerequisite_weights` (e.g., `{"gr9_alg_006": 0.4}`) in `spec.json` for partial or cross-strand links. `build_graph.py` compiles weighted edges into `curriculum_graph.json`, and `app/adaptive/fsrs_fire.py` scales FIRe implicit credit across ancestor paths.
- **Automaticity Target (`target_seconds_per_item`):** Set realistic positive `int`/`float` targets per node (`25`–`45` s for `single_answer`, `45`–`85` s for `guided_steps`, `90`–`150` s for `multi_part_scenario`).
- **Response-Time Telemetry (`response_time_ms`):** `POST /v1/practice/submit` persists optional `response_time_ms` to `fsrs_review_events` alongside `target_seconds_per_item`.

---

## 5. Zero-Student-Tester Policy & 5-Agent QA Swarm Gate

- **Core Rule — Never Use Students as Testers:** Every node must pass the full deterministic gates, the 5-Agent QA Swarm, and a Principal Browser Smoke Test before any learner sees it.
- **Standardised Gate Execution (`Invoke-AxiomGate.ps1`):** Run `.\.venv\Scripts\python.exe scripts\validate_blueprint.py <node_ids>` followed by `.\.venv\Scripts\python.exe scripts\lint_blueprint.py blueprints` before code generation, and execute verification gates via `.\scripts\Invoke-AxiomGate.ps1 -Mode Wave|Full|Seed` under `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`. **Never** use `powershell -ExecutionPolicy Bypass -File ...` (triggers Norton Behavioral Protection `IDP.Generic`).
- **5-Agent Adaptive QA Swarm (`scripts/qa_swarm.py`):** Run `cmd /c .venv\Scripts\python.exe scripts\qa_swarm.py --nodes <wave_ids>` after Backend Pass 1 and before Frontend Pass 2. *(If `gemini-3.8-flash` or `gemini-3.6-flash` hits 503/429 quota limits, pass `--model gemini-3.5-flash-lite --concurrency 2`.)*
- **`429` Fallback Triage Rule (`gemini-3.5-flash-lite`):** When `qa_swarm.py` falls back to `gemini-3.5-flash-lite` due to `429` quota limits, verify any Blind Solver `CRITICAL` findings manually against deterministic SymPy targets before patching generators or blueprints.
- **Triage Gate (`qa_reports/SUMMARY_DASHBOARD.md`):** `BLOCK` (deterministic failure, any `critical`, or Blind Solver `< 100%`) must be fixed before moving on. `INSPECT` (`high`/`medium` only, `0` criticals, `Det=PASS`) or `SHIP` may proceed to Frontend Pass 2.
- **Windows Antigravity & Cleanup Rules:** Prefix Windows commands with `cmd /c`, build Next.js 16 on Node v26 with `cmd /c npx next build --webpack`, and delete all temporary scratch files (`wave*_dump.txt`, `verify_preview.js`, `next-panic-*.log`) before committing.
- **Principal Browser Smoke Test (Before Committing Frontend):** Verify in Inspector God Mode: Dashboard node count and Title Case headings, Example 1–4 tab switching + Check Step sync, SA decimal comma & inequality Live Math Preview (`<`, `>`, `≤`, `≥`), `Auto-Fill Answer`, dynamic `multi_line_steps` count, Stage 4 Question 5 mastery transition, `Instant Master Node`, and `response_time_ms` in `/v1/practice/submit`.
