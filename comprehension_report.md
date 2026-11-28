# Stage 6 Comprehension Report: `axiom_backend_architecture.md`

* **Target Document:** [axiom_backend_architecture.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md)
* **Evaluated Scopes:** `FeatureRange` (lines 1–537) and `DetailedRange` (lines 538–834)
* **Auditor Role:** Comprehension Goldfish (Naive Reader)

---

## Paraphrase of Feature Specification (FeatureRange: 1..537)

### What this proposes
Axiom is a Python 3.12 and FastAPI adaptive mathematics backend for South African learners in Grades 4–12 following the national CAPS curriculum. It stores a 605-node prerequisite directed acyclic graph (DAG) and learner states in Supabase PostgreSQL and loads the static 605-node graph into FastAPI memory via `NetworkX` at server startup. The system diagnoses new learners across six canonical topic strands using an entropy-minimizing binary search ($\le 24$ questions), enforces an Enrolled Grade Ceiling per strand so learners are not pushed beyond their school grade without a teacher override, schedules reviews using FSRS coupled with 24-hour-gated Fractional Implicit Repetition (FIRe), and guides struggling learners through a Productive Perseverance state machine (`S0_ACTIVE` through `S5_PREREQ_REGRESS`) before downgrading difficulty or regressing to prerequisites. All mathematical prompts and server-side grading enforce South African CAPS conventions—decimal commas (`3,14`), space thousand separators (`10 000`), semicolon coordinate/interval delimiters (`(2,5; -1,25)`), non-penalizing `FORMAT_INTERCEPT` syntax coaching for Anglo inputs, AST structural form checks prior to bounded SymPy equivalence testing, and single-line Euclidean geometry proof verification—while using browser IndexedDB strictly as an append-only offline queue for idempotent `UUIDv7` telemetry synchronization.

### How the existing system works, per this document
Currently, no Axiom backend code exists in the repository; the workspace contains only a design concept brief (`concepts_brief.md`) and eight static JSON seed files defining the CAPS curriculum nodes and intra-phase/bridge edges across Grades 4–6, 7–9, and 10–12. In the broader educational landscape described by the document, South African learners rely on static, grade-locked digital textbooks or international math platforms (like Khan Academy or IXL) that enforce Anglo-American notation, penalize minor slips with immediate regression, overwhelm older learners with elementary spaced-repetition reviews, or leak answer keys to the client browser. Furthermore, one of the raw seed files on disk (`caps_nodes_10_12.json`) currently contains 206 node entries rather than the canonical 152 FET nodes referenced in `caps_edges_10_12.json`, requiring the proposed ingestion loader to filter and validate the graph at startup.

---

## Paraphrase of Detailed Implementation Plan (DetailedRange: 538..834)

### What this proposes
The Detailed Implementation Plan breaks the construction of the FastAPI backend into four sequential, testable phases across 26 numbered file groups (`pyproject.toml`, `app/`, `alembic/`, `scripts/`, `tests/`, and `README.md`).
* **Phase 1** establishes project configuration (`app/config.py`), async SQLAlchemy 2.0 ORM models and Alembic migrations for the seven PostgreSQL tables (`app/db/`), the canonical 6-strand taxonomy mapper (`app/curriculum/strands.py`), the set-union JSON curriculum seeder (`app/curriculum/loader.py`), and the in-memory `ImmutableCAPSGraph` wrapper (`app/curriculum/graph.py`).
* **Phase 2** builds the South African notation and grading pipeline: the Stage 1 `FORMAT_INTERCEPT` lexer and restricted SymPy parser (`app/notation/sa_lexer.py`), the SA LaTeX/text post-formatter (`app/notation/sa_formatter.py`), the Stage 2 structural AST validator (`app/notation/ast_forms.py`), and the 5-point numeric probe plus 100 ms `ProcessPoolExecutor` symbolic verifier (`app/generators/sympy_pool.py`).
* **Phase 3** implements the adaptive routing algorithms: multi-strand bisection placement (`app/adaptive/placement.py`), FSRS v5 scheduling with 24-hour-gated FIRe credit propagation (`app/adaptive/fsrs_fire.py`), the 11-transition Productive Perseverance FSM (`app/adaptive/perseverance_fsm.py`), and the Enrolled Grade Ceiling router (`app/adaptive/router.py`).
* **Phase 4** implements the procedural question generator registry and templates for algebraic, parametric visual JSON, and single-line Euclidean proof modalities (`app/generators/`), exposes the seven REST API endpoints (`app/api/` and `app/main.py`), provides a CLI seeding script (`scripts/seed_curriculum.py`), and verifies the system with a unit and end-to-end integration test suite (`tests/`) targeting $\ge 90\%$ branch coverage.

---

## Prioritized Comprehension Findings

### 1. Broken Relative Markdown Links (`.../../.../../`) Across the Document
* **Severity:** 🔴 Blocker
* **Affected Scope:** Lines 73, 331, 528–529, and 631
* **Discrepancy Description & Rationale:** Every Markdown hyperlink pointing to repository root files uses the malformed relative path prefix `.../../.../../` (containing three dots `...`, which is invalid path syntax) instead of `../../` (from `docs/designs/axiom_backend_architecture.md` to the workspace root). Specifically:
  * `[concepts_brief.md](.../../.../../concepts_brief.md)` (lines 73, 528)
  * `[caps_nodes_4_6.json](.../../.../../caps_nodes_4_6.json)` and the other 7 JSON seed files (lines 73, 331, 529, 631)
  A fresh reader or automated tooling clicking these links cannot resolve any of the referenced seed files or the concept brief. All root links from `docs/designs/axiom_backend_architecture.md` should use `../../<filename>`.

---

### 2. Ambiguous Filtering Rule for Resolving 206 Disk Nodes to 152 Canonical FET Nodes
* **Severity:** 🔴 Blocker
* **Affected Scope:** "Open Questions" (line 73), Section 4.1 (lines 330–338), and Detailed Plan Item 8 `app/curriculum/loader.py` (lines 633–636)
* **Discrepancy Description & Rationale:** Line 73 notes that `caps_nodes_10_12.json` on disk contains `206` FET node entries while `caps_edges_10_12.json` holds `152` target IDs. Line 634 states that `load_and_validate_seed_files` *"Loads all 3 node files and filters/validates against the canonical 605 target IDs defined across the 3 intra-phase edge files (`259 + 194 + 152 = 605`)."*
  However, in a DAG, Grade 4 root nodes have `in_degree == 0` (meaning they do not appear as `target_id` in `caps_edges_4_6.json`), and it is unclear whether `caps_edges_4_6.json` and `caps_edges_7_9.json` contain entries for all 259 and 194 nodes as keys/targets or if filtering strictly by `target_id` in intra-phase edge files would accidentally drop Grade 4 root nodes. The document must state the exact, unambiguous schema structure of `caps_edges_*.json` and the exact filtering predicate used to select the 152 FET nodes from the 206 entries in `caps_nodes_10_12.json`.

---

### 3. Undefined FSRS v5 Update Equations and Initial `last_reviewed_at` Behavior for the 24-Hour FIRe Gate
* **Severity:** 🟡 Major
* **Affected Scope:** Section 5.3 "24-Hour-Gated FIRe over FSRS Memory Scheduling" (lines 373–388) and Detailed Plan Item 15 `app/adaptive/fsrs_fire.py` (lines 715–723)
* **Discrepancy Description & Rationale:**
  1. Line 386 defines the damped FIRe stability update using the term $S_{\text{FSRS\_Good}}(S_u, D_u, \Delta t_u)$, and line 719 specifies `apply_explicit_fsrs_review(state: LearnerNodeState, rating: int, review_time: datetime)`, without providing the FSRS v5 mathematical equations or weight parameters ($w_0 \dots w_{18}$) for computing initial/subsequent stability $S$ and difficulty $D$ across ratings `1..4` (or specifying an external library dependency in `pyproject.toml`, which does not list the `fsrs` package).
  2. In Section 5.2 (line 371), nodes mastered during diagnostic placement are seeded as `MASTERED` with $S_0 = 14.0\text{ days}$, but the document does not state whether `last_reviewed_at` is initialized to the placement completion timestamp `NOW()` or left `NULL`. In Section 5.3 / Item 15 (line 722), the 24-hour FIRe gate requires `u.last_reviewed_at is not None and (review_time - u.last_reviewed_at) >= timedelta(hours=24)`. If placement leaves `last_reviewed_at` as `NULL`, ancestors mastered via placement can never convert buffered FIRe credit into stability extensions.

---

### 4. Incomplete Cognitive Level Taxonomy (`L1`–`L4`) and Unspecified FSM Behavior for `L1` and `L4` Problems
* **Severity:** 🟡 Major
* **Affected Scope:** "The Problem" (line 23), "Goals" (line 58), CUJ 2 (lines 85–90), Section 3.1 DDL (lines 288, 314), Section 5.4 (lines 390–404), and "Future Improvements" (line 534)
* **Discrepancy Description & Rationale:**
  1. The document alternates between symbolic string identifiers (`L1_KNOWLEDGE`, `L2_ROUTINE`, `L3_COMPLEX`, `L4`) and database integer constraints (`cognitive_level SMALLINT NOT NULL CHECK (cognitive_level BETWEEN 1 AND 4)` in `active_problem_sessions` and `fsrs_review_events`). It never defines the full four-tier CAPS cognitive taxonomy (`1 = L1_KNOWLEDGE`, `2 = L2_ROUTINE`, `3 = L3_COMPLEX`, `4 = L4_PROBLEM_SOLVING`) in one place.
  2. Section 5.4 (line 390) defines Productive Perseverance FSM transitions exclusively for $L \in \{L_2, L_3\}$. It does not specify how `select_next_practice_node` selects the initial cognitive level `1..4` for a new practice session, nor what state transition occurs if a learner starts a problem directly at `L1_KNOWLEDGE` or `L4` in state `S0_ACTIVE`.

---

### 5. Schema and Enum Naming Contradiction Between CUJ 6 and Section 3.1 / Section 4.2
* **Severity:** 🟡 Major
* **Affected Scope:** CUJ 6 (lines 114–119) vs. Section 3.1 DDL (lines 228–235, 258–265) and Section 4.2 (lines 343–350)
* **Discrepancy Description & Rationale:** In CUJ 6:
  * Line 114 refers to `teacher_grade_override = NULL` as if it were a scalar attribute on the learner profile, whereas the database schema represents overrides via a separate table `learner_strand_overrides`.
  * Line 119 states: *"Only if a teacher explicitly updates `learner_strand_overrides` (`max_grade = 10` for `ALGEBRA_FUNCTIONS`) does the router unlock `gr10_fnc_002` for that learner."* However, in Section 3.1 (line 261), the column name is `override_max_grade` (not `max_grade`), and `ALGEBRA_FUNCTIONS` does not exist in `MacroStrandEnum` (the six canonical strands are `NUMBERS_ALGEBRA`, `FUNCTIONS_PATTERNS_CALCULUS`, `EUCLIDEAN_GEOMETRY_MEASUREMENT`, `TRIGONOMETRY_ANALYTICAL`, `FINANCE`, and `DATA_STATISTICS_PROBABILITY`; `gr10_fnc_002` belongs to `FUNCTIONS_PATTERNS_CALCULUS`).

---

### 6. File Numbering Mismatch Between "Implementation Phasing and Checkpoints" and "Target Files to Create/Modify"
* **Severity:** 🟡 Major
* **Affected Scope:** Detailed Implementation Plan (lines 544–550 vs. lines 557–818)
* **Discrepancy Description & Rationale:** The phase summary at lines 544–550 references file numbers `Files 1–9`, `Files 10–14`, `Files 15–19`, and `Files 20–32`. However, the numbered headings under "Target Files to Create/Modify" only go from `#### 1.` to `#### 26.` because several headings combine multiple files (`#### 6.` combines 2 files, `#### 18.` combines 2 files, `#### 22.` combines 5 files, and `#### 25.` combines 5 files). As a result, the item numbers in the phase summary are out of sync with the actual numbered headings (for example, Phase 2 says `Files 10–14`, but heading `#### 14.` is `app/adaptive/placement.py`, which is part of Phase 3).

---

### 7. Undefined Curriculum Phase Acronyms (`GET`, `FET`) and 15 Node Topic Prefix Codes
* **Severity:** 🟡 Major
* **Affected Scope:** Lines 11, 19, 33, 81, 181, 195–197, 340–350, and 620–626
* **Discrepancy Description & Rationale:**
  * The South African school phase acronyms `GET` (*General Education and Training*, Grades R–9) and `FET` (*Further Education and Training*, Grades 10–12) are used throughout the architecture (lines 11, 33, 181, 340, 620) without ever being expanded on first use.
  * The 15 three-letter topic prefix codes embedded in node IDs (`nor`, `pfa`, `ssg`, `mea`, `dth` in Grades 4–9; `alg`, `pat`, `fnc`, `fin`, `trg`, `ana`, `geo`, `sta`, `prb`, `cal` in Grades 10–12) are used throughout the text and code specifications without a legend defining their full CAPS topic names (e.g., `nor` = Numbers, Operations and Relationships; `pfa` = Patterns, Functions and Algebra; `ssg` = Space and Shape / Geometry; `mea` = Measurement; `dth` = Data Handling).
  * Similarly, in Detailed Plan Item 7 (line 624), `classify_macro_strand` states that `pfa` nodes are split between `FUNCTIONS_PATTERNS_CALCULUS` and `NUMBERS_ALGEBRA`, and in Section 4.2 (line 349) `ssg` (similarity/Pythagoras) and `pfa` (Cartesian plane) also appear under `TRIGONOMETRY_ANALYTICAL`, without listing the exact keyword/ID rules that partition `pfa` and `ssg` across those three macro-strands.

---

### 8. Undefined Acronym `EGM` and Casing Typo in `allowed_reason_Bank`
* **Severity:** 🟢 Nit
* **Affected Scope:** Lines 432, 528, and 833
* **Discrepancy Description & Rationale:**
  * Lines 528 (*"Approved EGM brainstorm concept brief"*) and 833 (*"Drafted with EGM"*) use the internal acronym `EGM` without defining it.
  * Line 432 defines the Pydantic field `allowed_reason_Bank: list[str]` with an inconsistent capital `B` in `Bank` instead of standard `snake_case` (`allowed_reason_bank`).
