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