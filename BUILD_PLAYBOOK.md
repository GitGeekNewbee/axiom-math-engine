# Axiom Build Playbook (Waves 1–4A + Backfill & Step 3 Audit Verified)

## 1. Proven Pipeline Rules (Keep Locked for All Future Waves)

- **One-File Dump Workflow (Never Copy Block-by-Block):** In Google AI Studio, copy the full output into a single file (`waveX_dump.txt`), trim any self-audit footer below `=== END ===` (or split on `=== END ===` in Python), unpack into flat `blueprints/<node_id>/` folders (`lesson.md` + `spec.json`), and delete the dump file immediately. Never create nested `blueprints/grade9/` folders.
- **Pre-Flight Validate, Lint & Compile Before Spending Antigravity Quota:** Run `.\.venv\Scripts\python.exe scripts\validate_blueprint.py <node_ids>` followed by `.\.venv\Scripts\python.exe scripts\lint_blueprint.py blueprints` until every node prints `Total issues: 0`, then compile the graph with `.\.venv\Scripts\python.exe scripts\build_graph.py blueprints` (`0 cycles`) before opening Antigravity.
- **Standardised Gate Execution (`Invoke-AxiomGate.ps1`):** Run wave, full-ship, and seeding gates via `.\scripts\Invoke-AxiomGate.ps1 -Mode Wave -Nodes <wave_ids>`, `.\scripts\Invoke-AxiomGate.ps1 -Mode Full -Nodes <wave_ids>`, and `.\scripts\Invoke-AxiomGate.ps1 -Mode Seed` (requires exact uppercase `YES`) under `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`. **Never** invoke PowerShell scripts with `powershell -ExecutionPolicy Bypass -File ...`, which triggers Norton Behavioral Protection (`IDP.Generic`).
- **Strict `spec.json` Compiler Contract:**
  - Use `[[param]]` placeholders everywhere (never `{param}`, which collides with LaTeX braces).
  - Include an explicit `target_answer` on every task.
  - Set top-level `"grading_mode": "per_task"` whenever tasks inside a node mix grading modes.
  - Enforce locked mastery rules: 5 consecutive with `hard_reset` for `single_answer` / `guided_steps`; 3 consecutive with `soft_decrement` for `multi_part_scenario`.
- **200-Seed Verification Gate (`verify_node.py`):** Every generator must pass all 9 quality gates and 8 Layer 1 guards across 200 seeds with `evaluate_trap_diagnostics(..., strict=True)` (zero `NameError`s, zero distractor collisions, zero canonical-answer trap matches, zero SymPy timeouts, AST `ROUND_HALF_UP` compliance, worked/twin example concept alignment & answer-collision checks, full Rule 10 faded-step self-verification, and the geometry-gated `check_geometry_contract_guard` on Wave 5+ nodes).
- **Mandatory Zero-Backfill Pre-Commit Gate (Every New Wave — Wave 5+):** Run this exact ordered sequence before committing any new wave so future backfill queues are never needed:
  1. `.\.venv\Scripts\python.exe scripts\validate_blueprint.py <wave_ids>` (strict UTF-8 / zero BOM / zero mojibake, schema, SA decimal comma & single `=` checks)
  2. `.\.venv\Scripts\python.exe scripts\lint_blueprint.py blueprints` (`0` issues across all nodes — enforces strict UTF-8 / zero BOM / zero mojibake across every `lesson.md` and `spec.json` plus AST `ROUND_HALF_UP` enforcement on financial/decimal generators)
  3. `.\.venv\Scripts\python.exe verify_node.py <wave_ids> --seeds 200` (all 9 gates + 8 Layer 1 guards including Rule 10, `ROUND_HALF_UP`, worked/twin example concept & answer-collision guards, and the geometry-gated `check_geometry_contract_guard`)
  4. **Offline Agents 1 & 2 (`0` API calls):** Run deterministic Agents 1 & 2 from `scripts/qa_swarm.py` on `<wave_ids>` to confirm zero adversarial grading regressions, `duplicate_prompt_streak = 0`, mobile step width `<= 95` chars, CAPS terminology precision, and zero example/anti-spoiler collisions before invoking any live LLM calls
  5. `.\.venv\Scripts\python.exe scripts\qa_swarm.py --nodes <wave_ids> --concurrency 1` (5-Agent QA Swarm on the new wave nodes only — `0` `BLOCK`, `0` criticals, `100%` Blind Solver agreement)
  6. `.\.venv\Scripts\python.exe -m pytest -q -m "not asyncio"` followed by `.\.venv\Scripts\python.exe -m pytest -q -m asyncio` (full sync + async test suite green with `0` failures)
- **Split Backend and Frontend Antigravity Passes:** Run Pass 1 strictly on `axiom-math-engine` (generators, graders, `verify_node.py`, `pytest`, `qa_swarm.py`), stop `uvicorn` to release the Windows file lock on `axiom_local.db`, discard `axiom_local.db` (`git checkout -- axiom_local.db`), seed PostgreSQL (`.\.venv\Scripts\python.exe scripts/seed_curriculum.py`), push, and restart `uvicorn`. Then run Pass 2 strictly on `axiom-frontend` (`app/page.tsx`, `LearnerDashboard.tsx`, `LessonPlayer.tsx`, `TeachersNotebook.tsx`, `tsc`, `lint`, `npx next build --webpack`).
- **Curriculum Build Order (Foundation Help Deferred):** Complete all Grade 9 nodes first before building Foundation Help / prerequisite-node drilling. With **Wave 4A — Algebraic Equations (`gr9_equ_001`–`gr9_equ_005`)**, **Step 2 (25/25 Wave 1–2 Layer 2 Backfill, Batches 1–5)**, and **Step 3 (Math Academy Architectural Audit)** complete at commit `878c075` (`165/165` tests green), the next target wave is **Wave 5+** (Grade 9 Term 2 Euclidean Geometry & beyond), followed by the **Pre-Beta Hardening Gate (P0.1–P0.4)** before the 13 Jan 2027 beta launch. Once Grade 9 is complete, work backwards down the prerequisite graph into Grade 8 and Grade 7 so every Foundation Help link points to a live, compiled node.

## 2. Hard Anti-Bug Rules (Caught in Waves 1–4A — Never Repeat)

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
  - Strictly one `=` sign per line in all worked steps, `solution_steps_template` entries, and tables — with the sole linter/validator exemption allowing two `=` signs on one line *only* when joined by `\text{or}` or ` or ` (e.g., `$2x + 1 = 0 \quad \text{or} \quad x - 3 = 0$`).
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
- **Algebraic Equations & CAPS Pedagogy (Wave 4A — `gr9_equ_001`–`gr9_equ_005`):**
  - **Fraction Clearing Board Method (`gr9_equ_002` / `gr9_equ_003`):** Always write whole-number terms over $1$ ($\frac{c}{1}$), multiply every term by $\frac{\text{LCD}}{1}$, and show physical cancellation with KaTeX `\cancel{}` (e.g., `$\frac{\cancel{6}^{3}}{1} \times \frac{x}{\cancel{2}_{1}}$`). Never skip clearing or balancing steps in worked examples.
  - **Domain Restrictions (`gr9_equ_003`):** Explain *why* a restriction exists using the explicit Zero-Denominator Test (set denominator to $0$, show division by zero is undefined). Never spoil `(where x ≠ ...)` in practice prompts when the learner must identify the restriction; require Line 1 to state the restriction (`x ≠ k` / `x != k`).
  - **SA CAPS Quadratic Layout (`gr9_equ_004`):** Set both factors to zero on the same line (`$2x + 1 = 0 \quad \text{or} \quad x - 3 = 0$`) followed by `\therefore` on subsequent lines. The linter/validator exemption allows two `=` signs on one line *only* when joined by `\text{or}` or ` or `. Never use "Smaller Root" / "Larger Root" boxes for EFAL Grade 9 learners—use `multi_line_steps` accepting roots in any order, require both roots on faded checks, and format negative fractions as `-\frac{a}{b}` / `-\dfrac{a}{b}` (never `\frac{-a}{b}`).
  - **Explicit 3-Stage Word Problems (`gr9_equ_005`):** Use `multi_part_inputs` to test all three CAPS stages: Part 1 (Set Up the Equation), Part 2 (Solve Step by Step in a multi-line textarea preserving internal `\n` newlines when serialised with `"; "`), and Part 3+ (Final Answer in Context with explicit contextual labels—never generic "First Value" / "Second Value").
  - **Degenerate-Equation Guards:** Always add parameter inequality constraints (such as `a != b`) so identical-bracket equations like `7(x + 4) = 4(x + 4)` cannot be generated.
- **Frontend KaTeX & Markdown Rendering Guardrails (Wave 4A):**
  - Preserve `.katex svg` / `.katex svg line` strokes for `\cancel{}`.
  - Support multi-line `>` blockquotes and `<ol start={...}>` numbering across `$$...$$` display math.
  - Isolate trailing prompt equations after a colon onto their own `whitespace-nowrap` line.
  - Avoid vertical scrollbars on tall `\dfrac` prompts/previews (`overflow-y-hidden` + vertical padding).
  - Keep `whitespace-nowrap` on short Variable Ledger algebra expressions.
  - Treat multi-line step counts as flexible ranges so valid extra CAPS steps never trigger premature `Final` warnings.
- **Pre-Swarm Hygiene (Worked-Example Exclusion, EFAL Glossary & Step Width):**
  - Exclude all `lesson.md` worked-example number/parameter tuples in generators so live practice seeds never duplicate a lesson worked example.
  - Define every rule or prompt abbreviation and technical term in the EFAL Key Cards (`Key Vocabulary` / `Core Rules`).
  - Keep every solution step (`modelled_steps` and `solution_steps_template`) `<= 95` characters to avoid horizontal card overflow.
- **Forward-Compatible Node-Count Test Assertions:** Always assert `>= N` (never `== N`) on compiled curriculum node counts in wave test suites so later waves do not break earlier tests.
- **Wave 5A Blueprint + SA CAPS Statement & Reason Picker Contract (Phase 1A Hardened Backend Standard):**
  - **Canonical SA CAPS Reason Bank (`generators/grade9/_caps_reasons.py`):** All Wave 5+ geometric reasons must come from the locked canonical groups (`STRAIGHT_AND_PARALLEL_REASONS`, `TRIANGLE_REASONS`, `QUADRILATERAL_REASONS`, `POLYGON_REASONS`, `CONGRUENCY_SIMILARITY_REASONS`) or `format_parallel_reason(kind, line_a, line_b)`. Primary Grade 9 parallelogram reasons use **`∥gram`** (`opp. ∠s of ∥gram`, `opp. sides of ∥gram`, `diags of ∥gram bisect`), while `normalise_caps_reason()` accepts `∥m`, `//m`, `//gram`, `\parallel\text{gram}`, `\parallel m`, and `parallelogram` as synonyms without mangling parallel line pairs (`l // m`). `reasons_equivalent()` treats `"∠s opp. equal sides"` and `"base ∠s of isos. △"` as interchangeable equivalents and normalises `//` vs `∥`, `\angle` vs `∠`, `*` / `\times` vs `×`, whitespace, and parallel-line order; `reason_bank` must **never** display both interchangeable isosceles reasons simultaneously.
  - **Geometry Kernel Option B, Diagonal Labels & Family Tree (`generators/grade9/_geometry.py`, `_geometry_layout.py`):** `make_angle` defaults to `arcCount=0` (plain interior bisector label with zero arc) and accepts optional `equalGroup: str | None` for genuinely equal angle groups sharing `arcCount in {1, 2, 3}` (standalone or ungrouped `arcCount >= 1` fails `validate_unequal_angle_markings`). `make_segment` accepts optional `labelHalo: bool`, and `auto_place_segment_label_with_meta` anchors internal diagonal / half-diagonal labels tightly on or near the diagonal midpoint with a geometric distance guard (`dist(label, diagonal) < dist(label, nearest outer edge)`). `build_quadrilateral_family_tree_spec()` generates a deterministic DiagramSpec v1.0 Quadrilateral Family Tree / Ladder diagram for `gr9_ssg_002/lesson.md`.
  - **Additive Schema & Client Pass-Through (`app/generators/base.py`, `app/api/practice.py`):** `WorkedExampleStep` and `NotebookStep` accept optional `active_highlight_ids: list[str] | None`; `GeneratedProblemBundle` and `PracticeNextResponse` pass `statement_reason_spec` (`StatementReasonSpec` + `StatementReasonRowPrompt`) and `diagram_spec` to the client while keeping canonical answers, `retry_working_spec`, `accepted_setups`, and `accepted_reasons` strictly server-only. When a geometry submission enters `S1_SOCRATIC_RETRY` / `S2_SOCRATIC_GUIDED`, `PracticeSubmitResponse.retry_working_prompt` delivers the sanitized step prompts via `build_client_safe_retry_working_prompt(...)`.
  - **Dedicated Statement & Reason Grader (`app/generators/grading.py`):** Blueprints use `ui_input_type: "statement_reason_picker"` and `grading_mode: "geometry_statement_reason"`. Enforces strict degree symbols (`°` / `^\circ`) on every angle answer across both `grade_geometry_statement_reason` and angle `math_input` tasks — returning `INCORRECT` with diagnostic code **`MISSING_DEGREE_SYMBOL`** when omitted, while excluding side lengths (`cm`, `m`, `mm`), ratios, and polygon side counts (`n`). Supports multi-path `accepted_setups` / `accepted_reasons` (`[(equation_or_expr, valid_reasons), ...]`) and **Attempt 1 Flexible / Retry Strict Guided-Working**: Attempt 1 (`S0_ACTIVE`) immediately marks a correct final answer (with `°` if angle) + valid SA CAPS reason as `CORRECT`, whereas Retry (`S1_SOCRATIC_RETRY` / `S2_SOCRATIC_GUIDED`, when `retry_working_spec` is configured) rejects bare final answers with `WORKING_STEPS_REQUIRED` and grades Step 1 (geometric equation + matching same-line SA CAPS reason across any valid multi-path setup) + equivalent intermediate solving step(s) + final value with `°`.
  - **Geometry-Gated `verify_node.py` Guard (`check_geometry_contract_guard`):** Runs automatically across all 200 seeds only when `bundle.diagram_spec`, `worked_example.diagram_spec`, `twin_example.diagram_spec`, or `bundle.statement_reason_spec` is present — verifying `validate_diagram_spec(spec) == []`, valid `active_highlight_ids`, zero case-insensitive variable-vs-vertex letter clashes, canonical reason membership + `is_valid_caps_reason(...)`, and zero competing isosceles reason pairs in `reason_bank`.
  - **Wave 5A Phase 0–4 Audit Guards (7 Deterministic + QA Swarm Guards):**
    1. **Mandatory Inline `lesson.md` Geometry Diagrams (`scripts/lint_blueprint.py`):** Every Worked Example section and every Watch Out / Common Mistakes item in a `gr9_ssg_*` `lesson.md` must contain a fenced ```` ```geometry-diagram ```` block with valid `DiagramSpec` v1.0 JSON (`version`, `kind: "euclidean"`, `viewBox`, `points`, `segments`, `angles`, `altText`) for deterministic rendering by `LessonMarkdownRenderer.tsx`.
    2. **Unequal Angle Markings — Option B (`_geometry_layout.py` + `verify_node.py`):** `validate_unequal_angle_markings` and `check_geometry_unequal_angle_arcs` flag diagrams where unequal/ungrouped angles both draw arcs (`arcCount >= 1`) or share identical arc/dot/cross markers; plain angle labels use `arcCount == 0`, reserving arcs/dots/crosses strictly for equal angles.
    3. **Internal Diagonal Label Placement (`_geometry_layout.py` + `verify_node.py`):** `validate_internal_diagonal_label_placement` and `check_geometry_diagonal_label_placement` flag any diagonal or half-diagonal label (`AO`, `OC`, `BO`, `OD`) whose `(x, y)` centre lies closer to an outer polygon edge than to its own diagonal segment.
    4. **Strict Degree Symbol (`°`) Grading Regression Check (`verify_node.py` + `scripts/qa_swarm.py`):** `check_geometry_degree_symbol_grading` probes the live grader with the degree-less equivalent of every angle answer (including angle variables such as `x = 20°`), failing unless rejected with `MISSING_DEGREE_SYMBOL`, while confirming side lengths (`cm`, `m`, `mm`) and polygon side counts (`n`) pass without `°`.
    5. **Canonical `∥gram` Notation Guard (`scripts/lint_blueprint.py` + `verify_node.py` + `scripts/qa_swarm.py`):** Rejects primary `∥m` (`\parallel\text{m}`) in canonical Grade 9 reasons, `lesson.md`, `spec.json`, and `reason_bank` display labels; `∥gram` (`\parallel\text{gram}`) is canonical and `∥m` is accepted strictly as a synonym inside `normalise_caps_reason`.
    6. **Prompt/Reason Ambiguity & Retry Working Contract (`verify_node.py` + `scripts/qa_swarm.py`):** `check_geometry_retry_and_multipath_contract` checks for explicit Retry step-working schemas (Step 1 geometric equation + same-line SA CAPS reason + solving steps for `S1_SOCRATIC_RETRY` / `S2_SOCRATIC_GUIDED`) and multi-path accepted setups/reasons where applicable; `scripts/qa_swarm.py` Agents 1, 2, 4, and 5 audit all five Wave 5A geometry rubric items explicitly.
    7. **Mandatory SA CAPS Reason on All Geometry Calculations (`verify_node.py` + `scripts/verify_node.py`):** `check_geometry_mandatory_reason_contract` enforces that every Geometry calculation task across Wave 5A and upcoming Wave 5B (`gr9_ssg_003`, `gr9_ssg_004`) ships with `ui_input_type == "statement_reason_picker"`, `grading_mode == "geometry_statement_reason"`, a non-empty `statement_reason_spec` (non-empty `reason_bank` and `rows`), and an explicit `retry_working_spec` (preserving `ROUND_HALF_UP` decimal rounding tolerance inside `grade_geometry_statement_reason` when `rounding` is configured). `single_select_mcq` is permitted strictly for non-calculation classification, naming, or converse identification tasks.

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
- **Standardised Gate Execution (`Invoke-AxiomGate.ps1`):** Run `.\.venv\Scripts\python.exe scripts\validate_blueprint.py <node_ids>` followed by `.\.venv\Scripts\python.exe scripts\lint_blueprint.py blueprints` before code generation, and execute verification gates via `.\scripts\Invoke-AxiomGate.ps1 -Mode Wave|Full|Seed` under `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` (note that `-Mode Seed` requires exact uppercase `YES`). **Never** use `powershell -ExecutionPolicy Bypass -File ...` (triggers Norton Behavioral Protection `IDP.Generic`).
- **5-Agent Adaptive QA Swarm (`scripts/qa_swarm.py`):** Always run `.\.venv\Scripts\python.exe scripts\qa_swarm.py --nodes <wave_ids> --concurrency 1` after Backend Pass 1 and before Frontend Pass 2. *(Fall back to `--model gemini-3.6-flash` or `gemini-3.5-flash-lite` during `503`/`429` spikes.)* Agent 1 now supports `submitted_answer` (MCQ) and `submitted_part_1..4` (`multi_part_inputs`) trap synthesis.
- **`503` / `429` Fallback Triage Rule (`gemini-3.5-flash-lite`):** When `qa_swarm.py` falls back to `gemini-3.5-flash-lite` during `503`/`429` spikes, manually verify any Blind Solver `CRITICAL` flags against deterministic SymPy targets before editing generators or blueprints.
- **Triage Gate (`qa_reports/SUMMARY_DASHBOARD.md`):** `BLOCK` (deterministic failure, any `critical`, or Blind Solver `< 100%`) must be fixed before moving on. `INSPECT` (`high`/`medium` only, `0` criticals, `Det=PASS`) or `SHIP` may proceed to Frontend Pass 2.
- **Windows Antigravity & Cleanup Rules:** Prefix Windows commands with `cmd /c`, build Next.js 16 on Node v26 with `cmd /c npx next build --webpack`, and delete all temporary scratch files (`wave*_dump.txt`, `verify_preview.js`, `next-panic-*.log`) before committing.
- **Principal Browser Smoke Test (Before Committing Frontend):** Verify in Inspector God Mode: Dashboard node count and Title Case headings, Example 1–4 tab switching + Check Step sync, SA decimal comma & inequality Live Math Preview (`<`, `>`, `≤`, `≥`), `Auto-Fill Answer`, dynamic `multi_line_steps` count, Stage 4 Question 5 mastery transition, `Instant Master Node`, and `response_time_ms` in `/v1/practice/submit`.

## 6. Phase 1 Workflow Automation & Antigravity CLI (Wave 4A+)

### 6.1 Rollback Safety Baseline & Completed Milestones
* **Step 2 (25/25 Wave 1–2 Layer 2 Backfill, Batches 1–5)** and **Step 3 (Math Academy Architectural Audit)** are **COMPLETE** at commit `878c075` (`165/165` backend `pytest` tests green across sync + async), building on the `v0.4a-wave4a-stable` milestone tag:
  * **43** compiled Grade 9 blueprints (`84` weighted blueprint edges, `0` cycles)
  * **648** total seeded PostgreSQL nodes (`605` CAPS nodes + `43` compiled blueprints) and **1,016** directed edges (`943` full `weight=1.0`, `73` partial `weight<1.0`)
  * **25/25** Wave 1–2 nodes verified clean through Batches 1–5 (`gr9_num_001`–`004`, `gr9_int_001`–`002`, `gr9_rat_001`–`004`, `gr9_fin_001`–`006`, `gr9_exp_001`–`004`, `gr9_pat_001`–`003`, `gr9_fnc_001`–`002`)
  * **165/165** passing backend `pytest` tests at commit `878c075` (plus new Layer 1 regression guards added post-`878c075`)
* **Wave 5 Euclidean Geometry Status:**
  * **Stage 0 / 0.6 Geometry Engine: COMPLETE** — backend analytic kernel and layout validator (`generators/grade9/_geometry.py`, `generators/grade9/_geometry_layout.py`, `generators/grade9/_geometry_preview.py`), read-only Contact Sheet endpoint (`app/api/dev.py`), and behavioural test suite (`tests/test_geometry_engine.py`); frontend `lib/geometryTypes.ts`, `components/geometry/GeometryDiagram.tsx` v1.1 renderer with `activeHighlightIds`, and `/dev/geometry-preview` 12-Seed Contact Sheet + Mobile `360 px` workbench.
  * **Next Up:** Wave 5A (`gr9_ssg_008`, `gr9_ssg_001`, `gr9_ssg_002`, `gr9_ssg_014`) + SA CAPS Statement & Reason Picker UX, followed by Wave 5B (`gr9_ssg_003`, `gr9_ssg_004` with 2-part formal proof + "Hence deduce" scaffold), Wave 5C, Wave 5D, and then Pre-Beta Hardening (`P0.1`–`P0.4`) ahead of the 13 January 2027 beta.
* Next target wave: **Wave 5+** (Grade 9 Term 2 Euclidean Geometry & beyond), followed by the **Pre-Beta Hardening Gate (P0.1–P0.4)** prior to 13 Jan 2027.
* Before any major infrastructure or schema upgrade, create an annotated Git tag in both repositories before editing files.

### 6.2 Split Context Packs (`scripts\build_context_packs.py`)
* Run after any edit to `AGENT_RULES.md` or `BUILD_PLAYBOOK.md`:
  ```powershell
  .\.venv\Scripts\python.exe scripts\build_context_packs.py
  ```

## 7. Pre-Beta Hardening Gate (Post-Wave 5, Before 13 Jan 2027)

Every item below was locked during the **Step 3 Math Academy Architectural Audit** (completed at commit `878c075`) and **must** ship after Wave 5 and before any beta learner touches production on **13 Jan 2027**:

- **P0.1 — Security, Mastery Integrity, Telemetry & Adaptive Credit Hardening:**
  - Gate `/inspector/*` endpoints (never exposed in learner/beta environments).
  - Fix `COMPLETED`-session replay exploit and `_load_kp_mastery` deduplication.
  - Enforce server-authoritative timestamps on practice attempts and review events.
  - Wire `HINT_ASSISTED` properly into evaluation and mastery state transitions.
  - Rebalance XP awards (`S0=15, S1=5, S3=10`).
  - Enable FIRe implicit credit propagation on `S3` and reconcile `fire_credit_weights` with graph encompassing weights.
  - Enforce learner authentication and locked-node override guards.
  - Calibrate mastery streaks strictly against `LOCKED_MASTERY_RULES`.
- **P0.2 — Grader Pedagogy (QA Item #13) & Frontend Structural Hygiene:**
  - Implement QA Item #13 (`allow_direct_final_answer: bool = False` default; flexible Attempt 1 → strict Retry Diagnostic Breakdown; explicit opt-outs for formal Euclidean Geometry proofs and `gr9_equ_003` domain restrictions).
  - Ship the `LessonPlayer.tsx` structural fix removing outer parentheses around `instructionLabel` (permanently eliminating `))` / `))))` artefacts).
- **P0.3 — Unified DAG Frontier Routing & FSRS Review Engine:**
  - Replace the hardcoded 11-node legacy spine with unified DAG frontier routing over all compiled blueprints.
  - Wire the overdue FSRS `REVIEW` queue (`task_type`) into active routing and dashboard delivery.
  - Implement FSRS `rating=1` lapse decay so forgotten nodes reliably resurface on shortened intervals.
- **P0.4 — Beta Learner Dashboard & Cold-Start Cleanup:**
  - Mount the adaptive learner flow cleanly in `app/page.tsx`.
  - Env-gate all developer/inspector chrome so production/beta builds show zero dev controls.
  - Drive the learner queue from the unified compiled blueprint catalog.
  - Remove all hardcoded fake peer / leaderboard placeholders.

## Target Architectural Standards (Math Academy Way — Tracked for Post-Wave-4 Audit)

The six architectural standards below define the post-Wave-4 adaptive-engine roadmap. Each entry explicitly separates what is **Implemented** in the current codebase from what remains **Planned / Post-Wave-4 Audit** so documentation never claims unbuilt functionality.

- **Two-Stage Retrieval:**
  - **Implemented:** Blocked retrieval practice is live across each node's 4 KPs — locked consecutive mastery streaks (`5` consecutive with `hard_reset` for `single_answer` / `guided_steps`; `3` consecutive with `soft_decrement` for `multi_part_scenario` in `app/adaptive/perseverance_fsm.py`), `worked_example` → faded-step check → `twin_example` scaffolding fade (`LessonPlayer.tsx`, `TeachersNotebook.tsx`), and FSRS v5 due-review scheduling (`app/adaptive/fsrs_fire.py`, `app/adaptive/router.py` Priority 2).
  - **Planned / Post-Wave-4 Audit:** Audit all pre-Wave-4A generators to enforce exact `sub_variant` parity on concept-matched twins across every node, and introduce true interleaved spaced retrieval sessions layered through downstream skills rather than serving overdue reviews strictly one node at a time.
- **Two-Strike KP Remediation:**
  - **Implemented:** The Productive Perseverance FSM (`app/adaptive/perseverance_fsm.py`) tracks intra-problem retries (`S0_ACTIVE` → `S1_SOCRATIC_RETRY` → `S4_DOWNGRADE_L1` automatic same-KP remediation rep) and defines `FSMStateEnum.S5_PREREQ_REGRESS` alongside node-level `_select_weakest_prerequisite()`; `spec.json` currently records node-level `prerequisites` only.
  - **Planned / Post-Wave-4 Audit:** Introduce KP-level `key_prerequisites` metadata in `spec.json` (distinct from general node prerequisites). Implement true two-strike KP remediation: Fail #1 halts the active task and detours the learner to parallel frontier strands; Fail #2 at the same KP triggers remedial review on that KP's Key Prerequisites.
- **Closed-Book Overall-Timed Quizzes:**
  - **Implemented:** `POST /v1/practice/submit` persists optional `response_time_ms` to `fsrs_review_events` alongside per-node `target_seconds_per_item` (`app/api/practice.py`, `app/db/models.py`), and `app/adaptive/fsrs_fire.py` does **not** dock FSRS stability or FIRe credit for slower processing speed on accurate responses.
  - **Planned / Post-Wave-4 Audit:** Build a dedicated closed-book, broad-coverage quiz mode (backend quiz sessions/endpoints and frontend quiz UI) with lesson notes and hints locked and an overall quiz timer, preserving the rule that accurate responses are never penalised in stability or FIRe credit solely for slower speed.
- **HSRS (FIRe + Spaced Repetition Compression):**
  - **Implemented:** Weighted prerequisite edges (`prerequisite_weights` / `fire_credit_weights`) compile into `curriculum_graph.json` (`app/curriculum/graph.py`), and `propagate_fire_implicit_credit()` (`app/adaptive/fsrs_fire.py`) propagates 24-hour-gated, depth-decayed (`gamma^d * prod(w)`) fractional credit into ancestor `implicit_credit_buffer`s to extend ancestor FSRS stability and `next_due_at`.
  - **Planned / Post-Wave-4 Audit:** Separate encompassing weights cleanly from prerequisite-unlocking edges in the schema and graph compiler; audit downstream generators across waves to verify every encompassed subskill is genuinely exercised; implement full HSRS review compression so higher-level mastery actively knocks out redundant due reviews while leaf strands reliably receive explicit spaced reviews.
- **Non-Interference:**
  - **Implemented:** `app/curriculum/strands.py` classifies nodes into 6 canonical macro-strands, and `app/adaptive/router.py` (Priority 3) selects unlocked frontier nodes from the active strand with the fewest mastered nodes first.
  - **Planned / Post-Wave-4 Audit:** Implement explicit macro-interleaving across dissimilar CAPS strands on the learner dashboard and practice queue (currently `/v1/practice/dashboard` and `LearnerDashboard.tsx` group cards by curriculum module/topic sequence, and Priority 1/2 routing does not enforce cross-strand spacing) so learners are not served long consecutive blocks of closely related topics.
- **Prerequisite-Driven Progression:**
  - **Implemented:** `unlock_eligible_successors()` (`app/adaptive/router.py`) unlocks nodes once all prerequisites are `MASTERED`, subject to `enrolled_grade` and per-strand `LearnerStrandOverride` ceilings (`G_max(L, M)` via `app/api/teacher.py`), alongside multi-strand diagnostic placement (`app/adaptive/placement.py`).
  - **Planned / Post-Wave-4 Audit:** Once Grades 4–8 blueprints are compiled, make readiness purely prerequisite-driven by default and refactor `enrolled_grade_ceiling` into an opt-in school/teacher constraint rather than an automatic grade cap.