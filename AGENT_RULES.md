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

## 3. Master Node Architecture Standard (Waves 1–4A)
- **Current Verified Baseline (`v0.4a-wave4a-stable`):** **Wave 4A — Algebraic Equations (`gr9_equ_001`–`gr9_equ_005`)** is complete and tagged `v0.4a-wave4a-stable` across both `axiom-math-engine` and `axiom-frontend`: **43** compiled Grade 9 blueprints (`84` weighted blueprint edges, `0` cycles), **648** total seeded PostgreSQL nodes (`605` CAPS nodes + `43` compiled blueprints) with **1,016** directed edges (`943` full `weight=1.0`, `73` partial `weight<1.0`), and **112** passing backend `pytest` tests (including QA Batch 1 + Layer 1 guards + Wave 4A). Next target wave: **Wave 4B** (Grade 9 Term 2 Geometry).

Every compiled node must follow the current `spec_engine.py` + `blueprints/<node_id>/` + `generators/grade9/` standard (reference examples: `gr9_alg_001`–`gr9_alg_009`, algebraic-fraction reference nodes `gr9_alg_010`–`gr9_alg_013`, algebraic-equation reference nodes `gr9_equ_001`–`gr9_equ_005`, `gr9_fnc_002`, `gr9_exp_004`):
- **4 Knowledge Points (`cognitive_level` 1, 2, 3, 4)** with deterministic task rotation and strict occurrence-count incrementing across repeated tier slots (zero 5-streak duplicate collisions).
- **Interactive Worked & Twin Examples on Every KP:**
  - `rule_summary_sa_latex`: Clear CAPS rule explanation using Title Case headings (never all-capital letters or CSS `uppercase` transforms). Keep parentheses inside `$ ... $` delimiters.
  - `example_prompt_sa_latex`: Distinct numbers/variables from the active practice problem.
  - `modelled_steps`: Explicit transformation steps with accurate, non-boilerplate `explanation_short` labels and at most one `=` sign per line (except quadratic zero-product lines joined by `\text{or}` or ` or `).
  - `faded_step_prompt_latex`: Must end in `= \square$` (for equalities/expressions) or `:\ \square$` (for inequalities — never place `=` before `<`, `>`, `≤`, or `≥`) and pair with `faded_step_canonical_answer`.
- **Single Source of Truth (`LessonPlayer.tsx`):** `LessonPlayer` owns Example 1–4 tab selection, `/v1/practice/example` fetching (with `AbortController` guards), and faded-step grading (including commutative `FACTORED_PRODUCT` equivalence via `parseFactoredProductCanonical`).
- **Symbolic Grading & Structural Guards:**
  - Factorisation tasks enforce `RequiredASTForm.FACTORED_PRODUCT` (`is_completely_factored_ast`), accepting commutative bracket/factor order while rejecting unfactored sums and partial factorisations.
  - `single_select_mcq` tasks with text answers route via exact option-ID / choice-string matching without SymPy parsing.
  - Every declared `trap_id` in `spec.json` must be deterministically testable under `evaluate_trap_diagnostics(..., strict=True)` with zero distractor collisions across 200 seeds.
  - **Literal Step 1 Grader Alignment (`multi_line_steps`):** If a task prompt or step guide instructs a specific opening step, the grader must accept that literal Step 1 alongside condensed valid progressions.
  - **Degenerate-Equation Guards:** Always add parameter inequality constraints (such as `a != b`) so identical-bracket equations like `7(x + 4) = 4(x + 4)` cannot be generated.
  - **Forward-Compatible Node-Count Tests:** Wave test suites must assert `>= N` (never `== N`) on compiled curriculum node counts so future waves do not break earlier tests.
- **Wave 4A CAPS Equation Pedagogy & Generator Rules:**
  - **Fraction Clearing Board Method (`gr9_equ_002` / `gr9_equ_003`):** Always write whole-number terms over $1$ ($\frac{c}{1}$), multiply every term by $\frac{\text{LCD}}{1}$, and show physical cancellation with KaTeX `\cancel{}` (e.g., `$\frac{\cancel{6}^{3}}{1} \times \frac{x}{\cancel{2}_{1}}$`). Never skip clearing or balancing steps in worked examples.
  - **Domain Restrictions (`gr9_equ_003`):** Explain *why* a restriction exists using the explicit Zero-Denominator Test (set denominator to $0$, show division by zero is undefined). Never spoil `(where x ≠ ...)` in practice prompts when the learner must identify the restriction; require Line 1 to state the restriction (`x ≠ k` / `x != k`).
  - **SA CAPS Quadratic Layout (`gr9_equ_004`):** Set both factors to zero on the same line (`$2x + 1 = 0 \quad \text{or} \quad x - 3 = 0$`) followed by `\therefore` on subsequent lines (linter/validator exemption allows two `=` signs on one line *only* when joined by `\text{or}` or ` or `). Never use "Smaller Root" / "Larger Root" boxes for EFAL Grade 9 learners—use `multi_line_steps` accepting roots in any order, require both roots on faded checks, and format negative fractions as `-\frac{a}{b}` / `-\dfrac{a}{b}` (never `\frac{-a}{b}`).
  - **Explicit 3-Stage Word Problems (`gr9_equ_005`):** Use `multi_part_inputs` to test all three CAPS stages: Part 1 (Set Up the Equation), Part 2 (Solve Step by Step in a multi-line textarea preserving internal `\n` newlines when serialised with `"; "`), and Part 3+ (Final Answer in Context with explicit contextual labels—never generic "First Value" / "Second Value").
- **Hard Authoring Standards (Wave 4A+ Non-Negotiables):**
  - **No Generic Step Labels:** Never use `Step 1`, `Step 2`, etc. as `explanation_short`; every modelled or worked step must carry a descriptive pedagogical label.
  - **No Prose or Semicolon-Delimited Answers in `= \square` Faded Steps:** Pair `= \square` only with a single clean numeric or algebraic expression (no multi-part semicolon strings or prose labels such as `"Undefined"` or `"Non-Real"`).
  - **Rule 10 Set-Notation Anti-Spoiler:** Never leak set-notation answers (e.g., $\mathbb{Z}, \mathbb{Q}, \mathbb{R}$) in `modelled_steps[-1]` immediately before a faded step.
  - **Concept-Matched Twin Examples:** Twin worked examples (`twin_example`) must match the exact `sub_variant` and skill of the active practice prompt (with distinct numbers/variables).
  - **No Skipped Intermediate Steps:** Worked examples and `lesson.md` solutions must show every algebraic or numeric simplification step explicitly and state the final answer or classification cleanly.
  - **Markdown `<ol>` Integrity:** When placing display math blocks (`$$...$$`) inside numbered lists in `lesson.md`, indent the block properly so list numbering does not reset to `1.`.
  - **SA CAPS Terminology Precision:** Use *"negative integer"* (never *"negative whole number"*, because SA CAPS defines whole numbers as $\mathbb{N}_0 = \{0, 1, 2, \dots\}$).
  - **MCQ Answer Diversity:** No `single_select_mcq` tier may resolve to the same correct option text across all seeds; rotate `sub_variant` pools so distractors and correct answers genuinely vary.
- **South African CAPS Notation Compliance:**
  - Use South African / British English spelling (`factorise`, `normalise`, `categorise`, `programme`, `analyse`).
  - Use decimal commas `{,}` in all LaTeX and display previews (lenient `,` or `.` grading).
  - Strictly **one `=` sign per line** in all worked solutions, `solution_steps_template` entries, and tables — with the sole linter/validator exemption allowing two `=` signs on one line *only* when joined by `\text{or}` or ` or ` (e.g., `$2x + 1 = 0 \quad \text{or} \quad x - 3 = 0$`).
  - Never place raw `$` currency symbols inside `$ ... $` math blocks (use `\text{R}` or `\text{USD}\,`).
  - Use `\times` for numerical multiplication, wrap negative second factors in brackets (`-6 \times (-3) = 18`), write variables in alphabetical order (`2ab`), and arrange final polynomials in descending powers.
  - Place geometric proof reasons on the **same line** as the mathematical statement.
  - Never use all-capital letters for words in headings or UI labels (including Tailwind `uppercase` classes).

## 4. Mandatory Verification Gates
A wave is not complete until all gates pass. Run `.\scripts\Invoke-AxiomGate.ps1` directly under `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` (never use `powershell -ExecutionPolicy Bypass -File ...`, which triggers Norton Behavioral Protection `IDP.Generic`):
1. **Pre-Flight Validate, Lint & Graph:** `.\.venv\Scripts\python.exe scripts\validate_blueprint.py <wave_ids>` followed by `.\.venv\Scripts\python.exe scripts\lint_blueprint.py blueprints` (`0` issues) and `.\.venv\Scripts\python.exe scripts\build_graph.py blueprints` (`0` cycles).
2. **Standardised Wave Dev Loop:** `.\scripts\Invoke-AxiomGate.ps1 -Mode Wave -Nodes <wave_ids>` (runs `validate_blueprint.py`, `lint_blueprint.py blueprints`, 200-seed `verify_node.py` across all 10 gates including Rule 10, `pytest`, and frontend `tsc --noEmit`).
3. **Full Ship Gate:** `.\scripts\Invoke-AxiomGate.ps1 -Mode Full -Nodes <wave_ids>` (runs `lint_blueprint.py blueprints`, `build_graph.py blueprints`, full backend `pytest` with `0` failures, 5-Agent QA Swarm with `0` `BLOCK` / `0` criticals / `100%` Blind Solver agreement, and frontend `npx tsc --noEmit`, `npm run lint`, and `npx next build --webpack`).
4. **PostgreSQL Seeding Gate:** `.\scripts\Invoke-AxiomGate.ps1 -Mode Seed` (interactive confirmation wrapper around `scripts\seed_curriculum.py`; requires exact uppercase `YES`).
5. **Standalone Gate Commands (when running individual checks):**
   - **200-Seed Verification (All 10 Gates including Rule 10):** `cmd /c ".venv\Scripts\python.exe scripts/verify_node.py --all --seeds 200"`.
   - **Full Backend Test Suite:** `cmd /c ".venv\Scripts\pytest.exe"` (`0` failures; Wave 4A baseline: `112` passing tests).
   - **5-Agent QA Swarm:** `.\.venv\Scripts\python.exe scripts\qa_swarm.py --nodes <wave_ids> --concurrency 1` (`0` `BLOCK`, `0` criticals, `100%` Blind Solver agreement; fall back to `--model gemini-3.6-flash` or `gemini-3.5-flash-lite` during `503`/`429` spikes, and manually verify any `flash-lite` Blind Solver `CRITICAL` flags against SymPy before editing generators).
   - **Frontend Build Gates:** `cmd /c "npx tsc --noEmit"`, `cmd /c "npm run lint"`, and `cmd /c "npx next build --webpack"`.