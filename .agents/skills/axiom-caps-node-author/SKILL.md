---
name: axiom-caps-node-author
description: >-
  Enforces locked South African CAPS Grade 8 and Grade 9 authoring, grading,
  pedagogy, classroom UX, deterministic diagram, and token-discipline standards
  whenever creating, updating, or auditing Axiom curriculum blueprints,
  generators, graders, or contract tests.
---

# Axiom CAPS Node Authoring Standard

Apply this skill for **every** Grade 9 and Grade 8 curriculum node build,
blueprint edit (`blueprints/<node_id>/lesson.md`, `spec.json`), generator
(`generators/grade9/`, future `generators/grade8/`), grader (`app/generators/grading.py`,
`app/notation/sa_lexer.py`), and contract test in `axiom-math-engine`.

---

## 1. Pedagogy & Inclusivity

- **Direct Instruction First:** Open every micro-lesson with explicit,
  structured explanation before practice, followed by modelled worked examples
  and a faded step.
- **Faded Worked Examples:** Every Knowledge Point (KP1–KP4) must include a
  concept-aligned `worked_example` and `twin_example` whose faded step passes
  `validate_worked_example_faded_step` (`verify_node.py` / `scripts/verify_node.py`).
  End faded prompts in `= \square$` (expressions/equalities),
  `= \square^\circ$` (angle worked examples paired with a numeric
  `faded_step_canonical_answer`), or `:\ \square$` (inequalities). Never use
  generic `Step 1` / `Step 2` labels in `explanation_short`.
- **South African / British English Spelling:** Use SA/UK spelling everywhere
  (`factorise`, `factorisation`, `normalise`, `categorise`, `programme`,
  `analyse`, `summarise`, `recognise`, `visualise`, `centre`, `colour`,
  `instalment`).
- **Calm Title Case Headings:** Use calm Title Case for all lesson headings and
  UI labels. Never use all-capital words (beyond approved acronyms such as
  `CAPS`, `HCF`, `LCM`, `LCD`, `VAT`, `BODMAS`, `DBE`, `SSS`, `SAS`, `AAS`,
  `RHS`) and never apply CSS/Tailwind `uppercase` transforms.
- **Learner-Facing Vocabulary Heading:** Use strictly `## Key Vocabulary` in
  every `lesson.md`. **Never** write `## Key Vocabulary (EFAL Key Cards)` on
  learner-facing content. Keep internal helpers such as `_simplify_efal_feedback`
  (`app/api/practice.py`) and Agent 4's readability persona (`scripts/qa_swarm.py`)
  unchanged.

---

## 2. Rule 1 — Strict SA Decimal Comma & CAPS Notation

- **Unconditional Decimal-Point Rejection:** Reject Anglo decimal points (`.`)
  unconditionally with `is_correct=False` and `counted_for_mastery=False`,
  returning a calm decimal-comma reminder across:
  - `app/notation/sa_lexer.py`
  - `_parse_sa_numeric_scalar` (`app/generators/grading.py`)
  - `_grade_geometry_statement` (`app/generators/grading.py`)
  - All future graph and coordinate graders
- **Zero Overrides:** Never introduce or permit `allow_decimal_point=True`
  overrides anywhere in lexers, graders, generators, or tests.
- **Coordinates & Thousands Separators:**
  - Use semicolons between coordinates: `(x ; y)`.
  - Use spaces as thousands separators in all displayed numbers $\ge 1\ 000$
    (`\ ` in LaTeX, e.g., `11\ 000`, `20\ 240{,}00`).
  - Use `Decimal` + `ROUND_HALF_UP` (`round_half_up` / `round_half_up_2`);
    never use raw Python `round()`.
- **Line Formatting & Explicit Variable Form:**
  - Strictly one `=` sign per line in worked solutions, prompts, and tables
    (sole exemption: quadratic zero-product lines joined by `\text{or}` or
    ` or `), ending in explicit variable form (e.g., `x = 5`).
- **Geometry Notation:**
  - Write every geometric statement and SA CAPS reason in brackets on the
    **exact same line** (never two-column tables or next-line reasons).
  - Use canonical degree symbol `°` (`^\circ` in LaTeX) and strictly enforce
    `°` on angle answers (`MISSING_DEGREE_SYMBOL` when omitted; excluded for
    side lengths, ratios, and polygon side counts).
  - Use canonical `∥gram` in primary text and reason banks (never primary `∥m`).
- **Linear Graphs CAPS Rules (Wave 6 — Locked Standard):**
  - `$y = mx + c$` is the **only** "standard form" in South African Grade 9 CAPS.
    Never apply US "standard form" terminology to $ax + by = c$ or $ax + by + d = 0$
    (describe those as rearranged linear equations not yet in standard form).
  - Transformation Geometry ($P \to P'$, translations, reflections, rotations)
    belongs strictly in Space and Shape, never in Linear Graphs.

---

## 3. Rule 2 — Zero Attempt-1 Spoiler Leaks

- Attempt-1 misconception feedback and Hint 1 (`socratic_steps[0]`) must be
  strictly Socratic and must **never** reveal the solved final value, final
  equation answer, or set-notation classification.
- Never leak the faded-step answer in `modelled_steps[-1]`.
- Ensure `worked_example` and `twin_example` use distinct parameters and never
  match the active practice problem's canonical answer.

---

## 4. Rule 3 — No Raw Input Echo & Scope Boundary

- **Sanitise Parse Errors:** Always sanitise syntax/parse failures in
  `feedback_sa_latex` (via `_friendly_parse_error` in `app/api/practice.py`).
  **Never** echo raw learner input verbatim in feedback strings.
- **CAPS Scope Boundary:** Return a calm Grade 9 CAPS scope-boundary message
  (`detect_off_grade_caps_probe` in `app/generators/grading.py`) for off-grade
  FET probes (e.g., quadratic formula, discriminant, sigma notation, calculus,
  derivatives, integrals). Apply the matching grade-level CAPS scope ceiling
  for Grade 8 nodes.

---

## 5. Rule 4 — `S0_ACTIVE` + `S1_SOCRATIC_RETRY`

- **Attempt 1 (`S0_ACTIVE` — Paper Working):** Allow bare final answers on
  Attempt 1 so learners working on paper are not penalised (except explicit
  pedagogical opt-outs such as domain restrictions in `gr9_equ_003` and formal
  Euclidean geometry proofs requiring statement + same-line reason).
- **Retry (`S1_SOCRATIC_RETRY` / `S2_SOCRATIC_GUIDED`):** Enforce intermediate
  working steps (returning `WORKING_STEPS_REQUIRED` on bare final answers) and
  provide targeted, spoiler-free Socratic step analysis via deterministic Tier 1
  diagnostics (`app/generators/socratic_diagnostics.py`).

---

## 6. Rule 5 — Token Discipline & Verification Gates

- **Per-Turn Fast Zero-Token Stop Hook (`.agents/scripts/axiom_stop_gate.py`):**
  Keep only fast, deterministic, zero-token checks in the Stop hook so every
  turn completes well under the 150s step timeout:
  1. Scoped `ruff check` on modified, staged, and untracked `.py` files
     (skipped cleanly when no `.py` files changed)
  2. `scripts/lint_blueprint.py`
  3. `verify_node.py`
  4. `scripts/validate_curriculum_dag.py`
  5. Fast scoped `pytest -q -m "not redteam_llm"` targeting
     `tests/test_redteam_personas.py` plus any modified, staged, or newly added
     `tests/**/test_*.py` files
- **Pre-Merge / Pre-Commit Full Deterministic Gate:** Run
  `.\scripts\Invoke-AxiomGate.ps1 -Mode Full` (or
  `python scripts/run_axiom_gate.py --mode full` in Linux sandboxes) before
  every merge or commit to execute the complete 594+ deterministic test suite
  (59/59 Grade 9 nodes, 116/116 edges, including 200-seed geometry and wave
  sweeps).
- **Mandatory Test Registration:** Register every new Grade 9 or Grade 8 node in:
  - `tests/test_redteam_personas.py` (adversarial notation, spoiler, retry, and
    scope-boundary coverage)
  - The relevant strand contract test (including `## Key Vocabulary` heading
    enforcement and strand invariants)
- **LLM Quota Discipline:** Reserve `pytest -q -m redteam_llm` and
  `scripts/qa_swarm.py` strictly for strand-completion gates on **newly built
  or modified nodes only** (never bulk `--all` runs).

---

## 7. Classroom UX Policies

### Policy 1 — Capped 1-Slip Retry Fork

- Never hard-code an assumption that an incorrect Attempt 1 on a typed
  (non-MCQ) question must immediately lock the learner into `S1_SOCRATIC_RETRY`.
- Support a single optional typing-slip retry before forcing
  `S1_SOCRATIC_RETRY`:
  - **Disabled** on MCQs (`single_select_mcq`, `multi_select_chips`).
  - **Strictly capped** at 1 slip per question.
  - **Strictly spoiler-free** (no answer leak or hint escalation on the slip).
  - **Logged explicitly** via `used_slip_retry = true`.

### Policy 2 — Class-Level Teacher Unlock

- Always separate **node access** from **node mastery**.
- Never block a node client-side or server-side when a class-level teacher
  unlock flag is active.
- Never mark unfinished prerequisite nodes as mastered when a node is unlocked
  by a teacher.

---

## 8. Deterministic Visuals Only

- Author all visual diagrams strictly as deterministic `diagram_spec` JSON:
  - **Euclidean Geometry (`kind: "euclidean"` v1.0):** via
    `generators/grade9/_geometry.py` and `_geometry_layout.py`, and fenced
    ```` ```geometry-diagram ```` blocks in `lesson.md`.
  - **Stage 0 Cartesian Plane Renderer (`kind: "cartesian"` v1.0):** via
    `generators/grade9/_cartesian.py`, and fenced ```` ```cartesian-diagram ````
    blocks in `lesson.md`. Supports native Quadrant I–IV labels via
    `type: "callout"` and must pass `validate_cartesian_spec(spec) == []`.
- **Never** author or embed freehand SVG markup in lessons, specs, or
  generators.

---

## 9. Quick Verification Checklist (Before Finishing a Node)

1. Prefix Windows shell commands with `cmd /c` and run executables from `.venv\Scripts\`.
2. Confirm `lesson.md` uses `## Key Vocabulary`, SA/UK spelling, Title Case headings, UTF-8 without BOM, and deterministic `diagram_spec` JSON (no freehand SVG).
3. Run deterministic checks (per-turn fast checks run automatically via the Stop hook; run the full gate before every merge/commit):
   - Fast per-turn Stop hook checks: scoped `.venv\Scripts\ruff.exe check <changed .py>`, `scripts\lint_blueprint.py`, `verify_node.py`, `scripts\validate_curriculum_dag.py`, and `.venv\Scripts\python.exe -m pytest -q -m "not redteam_llm" tests/test_redteam_personas.py <changed_tests>`
   - Pre-merge / pre-commit full deterministic gate: `.\scripts\Invoke-AxiomGate.ps1 -Mode Full` (or `python scripts/run_axiom_gate.py --mode full` — 594+ tests across 59/59 Grade 9 nodes, 116/116 edges, including 200-seed sweeps)
   - Strand-completion LLM gates (new/changed nodes only): `pytest -q -m redteam_llm` and `scripts\qa_swarm.py --nodes <node_ids>`
4. Verify the new node is registered in `tests/test_redteam_personas.py` and the strand contract test.
5. Never touch `axiom-frontend` during a backend pass, and never seed the database without explicit user confirmation.
