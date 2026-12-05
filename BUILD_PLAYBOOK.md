## 1. Proven Pipeline Rules (Keep Locked for All Future Waves)

- **One-File Dump Workflow (Never Copy Block-by-Block):** In Google AI Studio, copy the full output into a single file (`scripts/waveX_dump.txt`) and unpack it into flat `blueprints/<node_id>/` folders (`lesson.md` + `spec.json`). Note: `unpack_batch.py` expects Markdown code fences with `gr9_xxx_001/lesson.md` headers; if AI Studio uses `=== FILE: ... ===` markers, unpack via a quick Python script directly into `blueprints/<node_id>/` (never `blueprints/grade9/`).
- **Lint & Compile Before Spending Antigravity Quota:** Always run `python scripts/lint_blueprint.py` (`Total issues: 0`) and `python scripts/build_graph.py` (`0 cycles`) before opening Antigravity.
- **Strict `spec.json` Compiler Contract:**
  - Use `[[param]]` placeholders everywhere (never `{param}`, which collides with LaTeX braces).
  - Include an explicit `target_answer` on every task.
  - Set top-level `"grading_mode": "per_task"` whenever tasks inside a node mix grading modes.
  - Enforce locked mastery rules: 5 consecutive with `hard_reset` for `single_answer` / `guided_steps`; 3 consecutive with `soft_decrement` for `multi_part_scenario`.
- **200-Seed Verification Gate (`verify_node.py`):** Every generator must pass all 10 quality gates across 200 seeds with `evaluate_trap_diagnostics(..., strict=True)` (zero `NameError`s, zero distractor collisions, zero canonical-answer trap matches, zero SymPy timeouts, and full Rule 10 faded-step self-verification).
- **Split Backend and Frontend Antigravity Passes:** Run Pass 1 strictly on `axiom-math-engine` (generators, graders, `verify_node.py`, `pytest`, `qa_swarm.py`), seed PostgreSQL (`scripts/seed_curriculum.py`), discard `axiom_local.db` noise (`git checkout -- axiom_local.db`), and push. Then run Pass 2 strictly on `axiom-frontend` (`LearnerDashboard.tsx`, `LessonPlayer.tsx`, `TeachersNotebook.tsx`, `tsc`, `lint`, `npx next build --webpack`).
- **Curriculum Build Order (Foundation Help Deferred):** Complete all Grade 9 nodes first before building Foundation Help / prerequisite-node drilling. Once Grade 9 is complete, work backwards down the prerequisite graph into Grade 8 and Grade 7 so every Foundation Help link points to a live, compiled node.

## 2. Hard Anti-Bug Rules (Caught in Waves 1–3C — Never Repeat)

- **Deterministic Task Rotation (No Random-With-Replacement):** Generators must cycle or shuffle deterministically across all task types and sub-variants within each tier so learners never get 3–4 identical answers in a row.
- **Branch `solution_steps_template` in Python:** Never put conditional `If x > 0 / If x = 0` prose into a single template string. Select the exact step list matching the generated seed.
- **Worked Example Parity & Anti-Spoiler:**
  - "Try Final Step" must render the node's actual `ui_input_type` and grade using the node's registered normalised grader (stripping `R`, spaces, and accepting `,` or `.`).
  - **Single Source of Truth for Example Tabs:** `LessonPlayer` owns active Example 1–4 tab selection and `/v1/practice/example` fetching (keyed by `node_id + kp + seed` with `AbortController` guards).
  - The left-hand Worked Example must never display the exact same task variant as the live right-hand practice question.
  - Never use boilerplate labels like `Step 1: Follow the worked calculation.` or duplicate step labels (`Apply root rule` on every step).
- **Stage Flow & EFAL Layout:**
  - Render `lesson.md` as stepped Key Cards (Key Vocabulary, Core Rules, Worked Examples, Watch Out) with a secondary Full Page toggle.
  - Auto-open Lesson Notes / Study Cards on Stage 1 only; Stages 2–4 stay in Practice mode (with `← Review Lesson` available on demand).
- **SA Notation & LaTeX Hygiene:**
  - Wrap decimal commas as `{,}` in LaTeX so `SaLatexMath` does not insert a list space (`12,23`, not `12, 23`).
  - Never place raw `$` currency symbols inside `$...$` math blocks (use `\text{USD}\,` or `\text{R}`).
  - Strictly one `=` sign per line in all worked steps and tables.
  - Never place `=` directly before an inequality (`<`, `>`, `≤`, `≥`); use a colon (`:\ \square$`).
  - Never render raw Markdown asterisks (`**`) inside Key Rule boxes.
- **Symbolic & Algebraic Grading (Caught in Wave 3C):**
  - Multi-variable algebraic terms (`ab`, `a^2b`, `ab^2`) must always route to SymPy symbolic equivalence, never plain-text string matching.
  - Square brackets (`[ ]`, `\left[ \right]`) in nested algebraic expressions are normalised to parentheses in `sa_lexer.py`.
  - In `LessonPlayer.tsx`, `algebraic_steps` mode must not prefix bare constant expressions with `x = ` during `Auto-Fill Answer`, and `LiveMultiLineMathPreview` must count standalone `=` signs without miscounting `<=` or `>=`.
  - The Math Tools toolbar includes `<`, `>`, `≤` (inserts `<=`), and `≥` (inserts `>=`), with KaTeX Live Math Preview rendering both ASCII and Unicode inequalities cleanly as `\le` and `\ge`.
- **Exact Arithmetic & Structural Guards:** Use exact `Decimal` or rational arithmetic before final display rounding. Enforce AST form guards (`STANDARD_DECIMAL_OR_INT`, `EXPANDED_POLYNOMIAL`, `PRIME_FACTORISATION`) so unsimplified echoes are rejected with `FORM_MISMATCH`.
- **Dynamic `multi_line_steps` & Unreduced Working:** Match required step counts to true mathematical steps and allow valid intermediate working (e.g., Switch Rule `(B) - (A)`, reordered FOIL/Butterfly Split lines, or `5^x = 375/3`).
- **Rule 10: Faded-Step Self-Verification:** Every `worked_example` and `twin_example` across all KPs and seeds must pass deterministic faded-step self-verification in both Gate 2 (`verify_node.py`) and Gate 4 Agent 1 (`scripts/qa_swarm.py`):
  - `faded_step_prompt_latex` (ending in `= \square$` or `:\ \square$`) and `faded_step_canonical_answer` must be non-empty and self-grade as `is_correct=True`.
  - `faded_step_prompt_latex` must NEVER contain `"Classification"` unless `example_prompt_sa_latex` asks to classify a sequence or select number sets.
  - `modelled_steps[-1]` must never spoil the canonical answer string, yet must mathematically agree with `faded_step_canonical_answer`. Any violation fails `verify_node.py` and raises a `CRITICAL` defect in Agent 1.

## 3. Context-Rot Protocol (When You Must Switch to a New Chat)

| Tool | Switch to a New Chat When... | Why |
| :--- | :--- | :--- |
| **Google AI Studio (Blueprints)** | • You finish 1 Wave (4–6 nodes).<br>• You attach a new PDF (e.g., Term 2 notes).<br>• Output starts dropping `[[param]]` syntax or truncating. | Long PDF + multi-node JSON histories degrade strict JSON/LaTeX compliance. |
| **Antigravity (Code Builder)** | • Every single Pass (Backend Pass 1 = Chat A; Frontend Pass 2 = Chat B).<br>• Immediately after green verification gates. | Antigravity reads files directly from disk; carrying old diffs wastes quota and causes stale edits. |
| **Gemini (Architect / Reviewer)** | • You finish a complete Wave or milestone.<br>• The chat exceeds ~25–30 turns or includes 3+ full terminal dumps. | Prevents drift between old drafts and current repo state. |

## 4. Wave 3B+ Schema Additions (FIRe Edge Weights & Automaticity Telemetry)

- **Weighted Prerequisite Edges (FIRe Encompassing Weights):** Set `prerequisite_weights` (e.g., `{"gr9_alg_002": 0.6}`) in `spec.json` for partial or cross-strand links. `build_graph.py` compiles weighted edges into `curriculum_graph.json`, and `app/adaptive/fsrs_fire.py` scales FIRe implicit credit across ancestor paths.
- **Automaticity Target (`target_seconds_per_item`):** Set realistic positive `int`/`float` targets per node (`25`–`45` s for `single_answer`, `45`–`75` s for `guided_steps`, `90`–`150` s for `multi_part_scenario`).
- **Response-Time Telemetry (`response_time_ms`):** `POST /v1/practice/submit` persists optional `response_time_ms` to `fsrs_review_events` alongside `target_seconds_per_item`.

## 5. Zero-Student-Tester Policy & 5-Agent QA Swarm Gate

- **Core Rule — Never Use Students as Testers:** Every node must pass the full deterministic gates, the 5-Agent QA Swarm, and a Principal Browser Smoke Test before any learner sees it.
- **5-Agent Adaptive QA Swarm (`scripts/qa_swarm.py`):** Run `cmd /c .venv\Scripts\python.exe scripts\qa_swarm.py --nodes <wave_ids>` after Backend Pass 1 and before Frontend Pass 2. *(If `gemini-3.8-flash` or `gemini-3.6-flash` hits 503/429 quota limits, pass `--model gemini-3.5-flash-lite --concurrency 2`.)*
- **Triage Gate (`qa_reports/SUMMARY_DASHBOARD.md`):** `BLOCK` (deterministic failure, any `critical`, or Blind Solver `< 100%`) must be fixed before moving on. `INSPECT` (`high`/`medium` only, `0` criticals, `Det=PASS`) or `SHIP` may proceed to Frontend Pass 2.
- **Windows Antigravity & Cleanup Rules:** Prefix Windows commands with `cmd /c`, build Next.js 16 on Node v26 with `cmd /c npx next build --webpack`, and delete all temporary scratch files (`wave*_dump.txt`, `verify_preview.js`, `next-panic-*.log`) before committing.
- **Principal Browser Smoke Test (Before Committing Frontend):** Verify in Inspector God Mode: Dashboard node count, Example 1–4 tab switching + Check Step sync, SA decimal comma & inequality Live Math Preview (`<`, `>`, `≤`, `≥`), `Auto-Fill Answer`, dynamic `multi_line_steps` count, `Instant Master Node`, and `response_time_ms` in `/v1/practice/submit`.