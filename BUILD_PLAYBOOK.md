# Axiom Build Playbook (Waves 1–3E Verified)

## 1. Proven Pipeline Rules (Keep Locked for All Future Waves)

- **One-File Dump Workflow (Never Copy Block-by-Block):** In Google AI Studio, copy the full output into a single file (`waveX_dump.txt`), trim any self-audit footer below `=== END ===` (or split on `=== END ===` in Python), unpack into flat `blueprints/<node_id>/` folders (`lesson.md` + `spec.json`), and delete the dump file immediately. Never create nested `blueprints/grade9/` folders.
- **Pre-Flight Validate, Lint & Compile Before Spending Antigravity Quota:** Run `.\.venv\Scripts\python.exe scripts\validate_blueprint.py <node_ids>` followed by `.\.venv\Scripts\python.exe scripts\lint_blueprint.py blueprints` until every node prints `Total issues: 0`, then compile the graph with `.\.venv\Scripts\python.exe scripts\build_graph.py blueprints` (`0 cycles`) before opening Antigravity.
- **Standardised Gate Execution (`Invoke-AxiomGate.ps1`):** Run wave, full-ship, and seeding gates via `.\scripts\Invoke-AxiomGate.ps1 -Mode Wave -Nodes <wave_ids>`, `.\scripts\Invoke-AxiomGate.ps1 -Mode Full -Nodes <wave_ids>`, and `.\scripts\Invoke-AxiomGate.ps1 -Mode Seed` under `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`. **Never** invoke PowerShell scripts with `powershell -ExecutionPolicy Bypass -File ...`, which triggers Norton Behavioral Protection (`IDP.Generic`).
- **Strict `spec.json` Compiler Contract:**
  - Use `[[param]]` placeholders everywhere (never `{param}`, which collides with LaTeX braces).
  - Include an explicit `target_answer` on every task.
  - Set top-level `"grading_mode": "per_task"` whenever tasks inside a node mix grading modes.
  - Enforce locked mastery rules: 5 consecutive with `hard_reset` for `single_answer` / `guided_steps`; 3 consecutive with `soft_decrement` for `multi_part_scenario`.
- **200-Seed Verification Gate (`verify_node.py`):** Every generator must pass all 10 quality gates across 200 seeds with `evaluate_trap_diagnostics(..., strict=True)` (zero `NameError`s, zero distractor collisions, zero canonical-answer trap matches, zero SymPy timeouts, and full Rule 10 faded-step self-verification).
- **Split Backend and Frontend Antigravity Passes:** Run Pass 1 strictly on `axiom-math-engine` (generators, graders, `verify_node.py`, `pytest`, `qa_swarm.py`), stop `uvicorn` to release the Windows file lock on `axiom_local.db`, discard `axiom_local.db` (`git checkout -- axiom_local.db`), seed PostgreSQL (`.\.venv\Scripts\python.exe scripts/seed_curriculum.py`), push, and restart `uvicorn`. Then run Pass 2 strictly on `axiom-frontend` (`app/page.tsx`, `LearnerDashboard.tsx`, `LessonPlayer.tsx`, `TeachersNotebook.tsx`, `tsc`, `lint`, `npx next build --webpack`).
- **Curriculum Build Order (Foundation Help Deferred):** Complete all Grade 9 nodes first before building Foundation Help / prerequisite-node drilling. Once Grade 9 is complete, work backwards down the prerequisite graph into Grade 8 and Grade 7 so every Foundation Help link points to a live, compiled node.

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

## 3. Context-Rot Protocol (When You Must Switch to a New Chat)

| Tool | Switch to a New Chat When... | Why |
| :--- | :--- | :--- |
| **Google AI Studio (Blueprints)** | • You finish 1 Wave (4–6 nodes).<br>• You attach a new PDF (e.g., Term 2 notes).<br>• Output starts dropping `[[param]]` syntax or truncating. | Long PDF + multi-node JSON histories degrade strict JSON/LaTeX compliance. |
| **Antigravity (Code Builder)** | • Every single Pass (Backend Pass 1 = Chat A; Frontend Pass 2 = Chat B).<br>• Immediately after green verification gates. | Antigravity reads files directly from disk; carrying old diffs wastes quota and causes stale edits. |
| **Gemini (Architect / Reviewer)** | • You finish a complete Wave or milestone (every new wave starts in a fresh chat).<br>• The chat exceeds ~25–30 turns or includes 3+ full terminal dumps. | Prevents drift between old drafts and current repo state. |

## 4. Wave 3B+ Schema Additions (FIRe Edge Weights & Automaticity Telemetry)

- **Weighted Prerequisite Edges (FIRe Encompassing Weights):** Set `prerequisite_weights` (e.g., `{"gr9_alg_006": 0.4}`) in `spec.json` for partial or cross-strand links. `build_graph.py` compiles weighted edges into `curriculum_graph.json`, and `app/adaptive/fsrs_fire.py` scales FIRe implicit credit across ancestor paths.
- **Automaticity Target (`target_seconds_per_item`):** Set realistic positive `int`/`float` targets per node (`25`–`45` s for `single_answer`, `45`–`85` s for `guided_steps`, `90`–`150` s for `multi_part_scenario`).
- **Response-Time Telemetry (`response_time_ms`):** `POST /v1/practice/submit` persists optional `response_time_ms` to `fsrs_review_events` alongside `target_seconds_per_item`.

## 5. Zero-Student-Tester Policy & 5-Agent QA Swarm Gate

- **Core Rule — Never Use Students as Testers:** Every node must pass the full deterministic gates, the 5-Agent QA Swarm, and a Principal Browser Smoke Test before any learner sees it.
- **Standardised Gate Execution (`Invoke-AxiomGate.ps1`):** Run `.\.venv\Scripts\python.exe scripts\validate_blueprint.py <node_ids>` followed by `.\.venv\Scripts\python.exe scripts\lint_blueprint.py blueprints` before code generation, and execute verification gates via `.\scripts\Invoke-AxiomGate.ps1 -Mode Wave|Full|Seed` under `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`. **Never** use `powershell -ExecutionPolicy Bypass -File ...` (triggers Norton Behavioral Protection `IDP.Generic`).
- **5-Agent Adaptive QA Swarm (`scripts/qa_swarm.py`):** Run `cmd /c .venv\Scripts\python.exe scripts\qa_swarm.py --nodes <wave_ids>` after Backend Pass 1 and before Frontend Pass 2. *(If `gemini-3.8-flash` or `gemini-3.6-flash` hits 503/429 quota limits, pass `--model gemini-3.5-flash-lite --concurrency 2`.)*
- **`429` Fallback Triage Rule (`gemini-3.5-flash-lite`):** When `qa_swarm.py` falls back to `gemini-3.5-flash-lite` due to `429` quota limits, verify any Blind Solver `CRITICAL` findings manually against deterministic SymPy targets before patching generators or blueprints.
- **Triage Gate (`qa_reports/SUMMARY_DASHBOARD.md`):** `BLOCK` (deterministic failure, any `critical`, or Blind Solver `< 100%`) must be fixed before moving on. `INSPECT` (`high`/`medium` only, `0` criticals, `Det=PASS`) or `SHIP` may proceed to Frontend Pass 2.
- **Windows Antigravity & Cleanup Rules:** Prefix Windows commands with `cmd /c`, build Next.js 16 on Node v26 with `cmd /c npx next build --webpack`, and delete all temporary scratch files (`wave*_dump.txt`, `verify_preview.js`, `next-panic-*.log`) before committing.
- **Principal Browser Smoke Test (Before Committing Frontend):** Verify in Inspector God Mode: Dashboard node count and Title Case headings, Example 1–4 tab switching + Check Step sync, SA decimal comma & inequality Live Math Preview (`<`, `>`, `≤`, `≥`), `Auto-Fill Answer`, dynamic `multi_line_steps` count, Stage 4 Question 5 mastery transition, `Instant Master Node`, and `response_time_ms` in `/v1/practice/submit`.

## 6. Phase 1 Workflow Automation & Antigravity CLI (Wave 3E+)

### 6.1 Rollback Safety Baseline
* Both `axiom-math-engine` and `axiom-frontend` are tagged at `v0.3e-wave3e-stable` representing the verified 38-node / 70 weighted-edge Waves 1–3E baseline (superseding the `v0.3d-wave3d-stable` tag and local `backup/pre-phase1` branches from the 34-node Waves 1–3D baseline).
* Before any major infrastructure or schema upgrade, create an annotated Git tag in both repositories before editing files.

### 6.2 Split Context Packs (`scripts\build_context_packs.py`)
* Run after any edit to `AGENT_RULES.md` or `BUILD_PLAYBOOK.md`:
  ```powershell
  .\.venv\Scripts\python.exe scripts\build_context_packs.py
  ```