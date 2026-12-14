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

## 3. Master Node Architecture Standard (Waves 1–4A Verified; Wave 5+ Hardened)
- **Current Verified Baseline (`878c075` / `v0.4a-wave4a-stable`):** **Wave 4A — Algebraic Equations (`gr9_equ_001`–`gr9_equ_005`)**, **Step 2 (25/25 Wave 1–2 Layer 2 Backfill, Batches 1–5)**, and **Step 3 (Math Academy Architectural Audit)** are complete at commit `878c075`: **43** compiled Grade 9 blueprints (`84` weighted blueprint edges, `0` cycles), **648** total seeded PostgreSQL nodes (`605` CAPS nodes + `43` compiled blueprints) with **1,016** directed edges (`943` full `weight=1.0`, `73` partial `weight<1.0`), and **165/165** passing backend `pytest` tests (sync + async) at `878c075`. Next target wave: **Wave 5+** (Grade 9 Term 2 Euclidean Geometry & beyond).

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
- **Wave 5 Euclidean Geometry Rules (Stage 0 / 0.6 Locked Standard):**
  - **Analytic Math-First Construction & Layout Kernel:** Construct every geometry diagram analytically from exact solver coordinates via `generators/grade9/_geometry.py` and `generators/grade9/_geometry_layout.py`, wrapped in `build_validated_diagram`. Apply bidirectional auto-fit scaling and centring inside the `viewBox`, conservative mobile-calibrated AABB validation (rejecting vertex/segment/angle label collisions, out-of-bounds AABB corners, and leader-line crossings of vertex labels, non-incident segments, or internal diagonals), unobstructed `parallelMarkT`/`tickMarkT` placement with aligned positive-dot parallel chevrons, perimeter-clipped leader lines, and Guard 6 (`round_half_up` with SA decimal comma `,`; zero raw Python `round()`).
  - **True Visual Diversity:** Every geometry node must provide multi-topology pools, continuous parametric deformation, full `0°–360°` orientation rotations with flips, varied vertex letter pools that strictly exclude active unknown variable letters (case-insensitively), and the `Diagram not drawn to scale.` caption.
  - **Strict SA CAPS Geometry Pedagogy:** Write every geometric statement and reason in brackets on the **exact same line** (never two-column tables). Supply minimal SA CAPS congruence conditions (`SSS`, `SAS`, `AAS`, `RHS`) using solid common sides with zero `●` spoilers on `vert. opp. ∠s` or parallel-deduced angles, and prevent shortcuttable unknowns (`AAS`/`RHS` ask for corresponding sides or enforce a 2-part formal proof + "Hence deduce" step). Cover both `∠∠∠` and `sides in prop.` for similarity with a 2-part proof + deduction scaffold. Stay strictly within Grade 9 CAPS/ATP polygon scope ($(n - 2)$ triangle decomposition, regular $n \in \{5, 6, 8\}$ interior angles, and solvable irregular quadrilaterals/pentagons; no exterior angles of general $n$-gons).
- **Hard Authoring Standards (Wave 5+ Zero-Backfill Non-Negotiables):**
  1. **SA CAPS Rounding (`ROUND_HALF_UP`):** Never use Python float `round()` (banker's rounding) for currency or decimal answers. Always use `Decimal` + `ROUND_HALF_UP` (`round_half_up` / `round_half_up_2` from `app/generators/spec_engine.py`). Enforced automatically by AST scans in `scripts/lint_blueprint.py` and `verify_node.py`.
  2. **SA CAPS Thousands Separators & Decimal Commas:** All displayed numbers $\ge 1\ 000$ in `prompt_sa_latex`, `solution_steps_sa_latex`, `worked_example`, and MCQ labels must use SA CAPS space thousands separators (`\ ` in LaTeX, e.g., `\text{R}11\ 000`, `20\ 240{,}00`) while keeping canonical `target_answer` strings clean for grading. Use decimal commas (`,` / `{,}`) everywhere in SA CAPS output.
  3. **Strict UTF-8 (No Mojibake / No BOM):** All `blueprints/*/lesson.md` and `blueprints/*/spec.json` files must be valid UTF-8 without BOM, replacement characters (`\ufffd`), or double-encoded symbols (`€`, `£`, `–`, `—`). Enforced automatically by `scripts/lint_blueprint.py` and `scripts/validate_blueprint.py`.
  4. **Concept-Aligned `worked_example` & `twin_example`:** Every generator's `worked_example` must match the active `(task_id, sub_variant)`, persist `sub_variant` in `seed_parameters` where applicable, use distinct parameters/prompt, and exclude any candidate whose canonical final answer matches the active practice answer. Enforced automatically by `verify_node.py` Guard 7 and offline Agent 1.
  5. **Deterministic Seed Diversity (`_pick_seeded`):** Use occurrence-indexed deterministic cycling (`_pick_seeded`) with parameter pools large enough to maintain `duplicate_prompt_streak = 0` across 200 seeds while preserving `lesson.md` anti-spoiler exclusions.
  6. **Mobile KaTeX Width ($\le 95$ chars):** Keep every `solution_steps_sa_latex` line $\le 95$ characters and strictly one `=` sign per line (with the sole quadratic `\text{or}` / ` or ` exemption).
  7. **Grader–Lesson Step Alignment:** Every multi-line derivation taught in `lesson.md` Worked Examples must be accepted by `app/generators/grading.py` (never reject a valid intermediate step explicitly modelled in `lesson.md`).
  8. **Wave 5 Geometry Proof Rule (CAPS Paper 2 & Item #13 Opt-Out):** Formal Euclidean Geometry proofs write the mathematical statement and DBE reason code on the **exact same line** (never on the line below), and explicitly **opt out** of QA Item #13's single-line Attempt 1 policy because statement + reason are inseparable CAPS marks.
  9. **Behavioural `pytest` Assertions Only:** Never hardcode brittle RNG/seed output snapshots in `pytest`; assert mathematical invariants, task alignment, and Rule 10 compliance instead.
  10. **Frontend `LessonPlayer.tsx` Label Hygiene:** Never wrap `instructionLabel` inside outer parentheses (which causes `))` / `))))` artefacts when branch labels end in `)`).
  - **Additional Core Content Standards:**
    - **No Generic Step Labels:** Never use `Step 1`, `Step 2`, etc. as `explanation_short`; every modelled or worked step must carry a descriptive pedagogical label.
    - **No Prose or Semicolon-Delimited Answers in `= \square` Faded Steps:** Pair `= \square` only with a single clean numeric or algebraic expression (no multi-part semicolon strings or prose labels such as `"Undefined"` or `"Non-Real"`).
    - **Rule 10 Set-Notation Anti-Spoiler:** Never leak set-notation answers (e.g., $\mathbb{Z}, \mathbb{Q}, \mathbb{R}$) in `modelled_steps[-1]` immediately before a faded step.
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

## 4. Mandatory Verification Gates (Wave 5+ Zero-Backfill Standard)
A wave is not complete until all gates pass. Run `.\scripts\Invoke-AxiomGate.ps1` directly under `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` (never use `powershell -ExecutionPolicy Bypass -File ...`, which triggers Norton Behavioral Protection `IDP.Generic`):
1. **Pre-Flight Validate, Lint & Graph:** `.\.venv\Scripts\python.exe scripts\validate_blueprint.py <wave_ids>` followed by `.\.venv\Scripts\python.exe scripts\lint_blueprint.py blueprints` (`0` issues — enforces strict UTF-8 / zero BOM / zero mojibake and AST `ROUND_HALF_UP` compliance) and `.\.venv\Scripts\python.exe scripts\build_graph.py blueprints` (`0` cycles).
2. **Zero-API Deterministic Gate (200 Seeds + Offline Agents 1 & 2):**
   - `.\.venv\Scripts\python.exe verify_node.py <wave_ids> --seeds 200` (all 9 gates + 7 Layer 1 guards including Rule 10, `ROUND_HALF_UP`, and worked/twin example concept & answer-collision checks).
   - Run deterministic offline Agents 1 & 2 from `scripts/qa_swarm.py` (`0` Gemini API calls) on every new wave node to confirm `duplicate_prompt_streak = 0`, mobile step width $\le 95$ chars, CAPS terminology precision, and zero example alignment/spoiler issues before spending LLM quota.
3. **Standardised Wave Dev Loop:** `.\scripts\Invoke-AxiomGate.ps1 -Mode Wave -Nodes <wave_ids>` (runs `validate_blueprint.py`, `lint_blueprint.py blueprints`, 200-seed `verify_node.py`, `pytest`, and frontend `tsc --noEmit`).
4. **Full Ship Gate:** `.\scripts\Invoke-AxiomGate.ps1 -Mode Full -Nodes <wave_ids>` (runs `lint_blueprint.py blueprints`, `build_graph.py blueprints`, full backend `pytest` sync + async with `0` failures, 5-Agent QA Swarm on new wave nodes with `0` `BLOCK` / `0` criticals / `100%` Blind Solver agreement, and frontend `npx tsc --noEmit`, `npm run lint`, and `npx next build --webpack`).
5. **PostgreSQL Seeding Gate:** `.\scripts\Invoke-AxiomGate.ps1 -Mode Seed` (interactive confirmation wrapper around `scripts\seed_curriculum.py`; requires exact uppercase `YES`).
6. **Standalone Gate Commands (when running individual checks):**
   - **200-Seed Verification (All Gates & Layer 1 Guards):** `cmd /c ".venv\Scripts\python.exe verify_node.py <wave_ids> --seeds 200"`.
   - **Full Backend Test Suite (Sync + Async):** `cmd /c ".venv\Scripts\python.exe -m pytest -q -m \"not asyncio\""` and `cmd /c ".venv\Scripts\python.exe -m pytest -q -m asyncio"` (`0` failures; `878c075` baseline: `165` passing tests).
   - **5-Agent QA Swarm (New Wave Nodes Only):** `.\.venv\Scripts\python.exe scripts\qa_swarm.py --nodes <wave_ids> --concurrency 1` (`0` `BLOCK`, `0` criticals, `100%` Blind Solver agreement; fall back to `--model gemini-3.6-flash` or `gemini-3.5-flash-lite` during `503`/`429` spikes, and manually verify any `flash-lite` Blind Solver `CRITICAL` flags against SymPy before editing generators).
   - **Frontend Build Gates:** `cmd /c "npx tsc --noEmit"`, `cmd /c "npm run lint"`, and `cmd /c "npx next build --webpack"`.