# Axiom Context Pack — Pedagogy & Blueprint Design
_Generated: 2026-12-06 12:01_


---

## South African CAPS Non-Negotiables
- Use a decimal comma (`,`), never a decimal point (`.`), in numeric outputs.
- Use one equals sign (`=`) per line, aligned vertically, with explicit `x = ...` final forms.
- Write geometric proof reasons on the exact same line as the statement.
- Use South African/British English spelling (`factorisation`, `programme`, `analyse`).
- Do not use ALL-CAPS headings.


---

## 3. Master Node Architecture Standard (Waves 1–3D)
Every compiled node must follow the current `spec_engine.py` + `blueprints/<node_id>/` + `generators/grade9/` standard (reference examples: `gr9_alg_001`–`gr9_alg_009`, `gr9_fnc_002`, `gr9_exp_004`):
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
- **South African CAPS Notation Compliance:**
  - Use South African / British English spelling (`factorisation`, `analyse`, `programme`, `normalised`).
  - Use decimal commas `{,}` in all LaTeX and display previews (lenient `,` or `.` grading).
  - Strictly **one `=` sign per line** in all worked solutions, `solution_steps_template` entries, and tables.
  - Never place raw `$` currency symbols inside `$ ... $` math blocks (use `\text{R}` or `\text{USD}\,`).
  - Use `\times` for numerical multiplication, wrap negative second factors in brackets (`-6 \times (-3) = 18`), write variables in alphabetical order (`2ab`), and arrange final polynomials in descending powers.
  - Place geometric proof reasons on the **same line** as the mathematical statement.
  - Never use all-capital letters for words in headings or UI labels (including Tailwind `uppercase` classes).

---

## 1. Proven Pipeline Rules (Keep Locked for All Future Waves)

- **One-File Dump Workflow (Never Copy Block-by-Block):** In Google AI Studio, copy the full output into a single file (`waveX_dump.txt`), trim any self-audit footer below `=== END ===` (or split on `=== END ===` in Python), unpack into flat `blueprints/<node_id>/` folders (`lesson.md` + `spec.json`), and delete the dump file immediately. Never create nested `blueprints/grade9/` folders.
- **Lint & Compile Before Spending Antigravity Quota:** Always lint **each** new node folder individually (`lint_blueprint.py` processes one directory argument per invocation) until every node prints `Total issues: 0`, then run `build_graph.py` (`0 cycles`) before opening Antigravity.
- **Strict `spec.json` Compiler Contract:**
  - Use `[[param]]` placeholders everywhere (never `{param}`, which collides with LaTeX braces).
  - Include an explicit `target_answer` on every task.
  - Set top-level `"grading_mode": "per_task"` whenever tasks inside a node mix grading modes.
  - Enforce locked mastery rules: 5 consecutive with `hard_reset` for `single_answer` / `guided_steps`; 3 consecutive with `soft_decrement` for `multi_part_scenario`.
- **200-Seed Verification Gate (`verify_node.py`):** Every generator must pass all 10 quality gates across 200 seeds with `evaluate_trap_diagnostics(..., strict=True)` (zero `NameError`s, zero distractor collisions, zero canonical-answer trap matches, zero SymPy timeouts, and full Rule 10 faded-step self-verification).
- **Split Backend and Frontend Antigravity Passes:** Run Pass 1 strictly on `axiom-math-engine` (generators, graders, `verify_node.py`, `pytest`, `qa_swarm.py`), stop `uvicorn` to release the Windows file lock on `axiom_local.db`, discard `axiom_local.db` (`git checkout -- axiom_local.db`), seed PostgreSQL (`.\.venv\Scripts\python.exe scripts/seed_curriculum.py`), push, and restart `uvicorn`. Then run Pass 2 strictly on `axiom-frontend` (`app/page.tsx`, `LearnerDashboard.tsx`, `LessonPlayer.tsx`, `TeachersNotebook.tsx`, `tsc`, `lint`, `npx next build --webpack`).
- **Curriculum Build Order (Foundation Help Deferred):** Complete all Grade 9 nodes first before building Foundation Help / prerequisite-node drilling. Once Grade 9 is complete, work backwards down the prerequisite graph into Grade 8 and Grade 7 so every Foundation Help link points to a live, compiled node.

---

## 2. Hard Anti-Bug Rules (Caught in Waves 1–3D — Never Repeat)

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

---

## 4. Wave 3B+ Schema Additions (FIRe Edge Weights & Automaticity Telemetry)

- **Weighted Prerequisite Edges (FIRe Encompassing Weights):** Set `prerequisite_weights` (e.g., `{"gr9_alg_006": 0.4}`) in `spec.json` for partial or cross-strand links. `build_graph.py` compiles weighted edges into `curriculum_graph.json`, and `app/adaptive/fsrs_fire.py` scales FIRe implicit credit across ancestor paths.
- **Automaticity Target (`target_seconds_per_item`):** Set realistic positive `int`/`float` targets per node (`25`–`45` s for `single_answer`, `45`–`85` s for `guided_steps`, `90`–`150` s for `multi_part_scenario`).
- **Response-Time Telemetry (`response_time_ms`):** `POST /v1/practice/submit` persists optional `response_time_ms` to `fsrs_review_events` alongside `target_seconds_per_item`.
