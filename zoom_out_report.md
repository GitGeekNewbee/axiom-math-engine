# Zoom Out Architecture Review Report (`axiom_backend_architecture.md`)

* **Target Document:** [axiom_backend_architecture.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md) (Lines 1–834)
* **Standard Applied:** [zoom-out-standard.md](file:///C:/Users/Hagan/.gemini/config/plugins/egm/resources/document_standards/zoom-out-standard.md)
* **Reference Context:** [concepts_brief.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/concepts_brief.md) and workspace CAPS JSON seed files

---

## Executive Summary

The design document clearly defines its high-level objective (an adaptive Grades 4–12 South African CAPS mathematics engine backed by FastAPI, `NetworkX`, and Supabase PostgreSQL) and aligns well with the core pedagogical goals in [concepts_brief.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/concepts_brief.md), including the **Enrolled Grade Ceiling**, **24-hour-gated FIRe/FSRS**, **Productive Perseverance FSM**, and **South African CAPS notation (`FORMAT_INTERCEPT`)**.

However, evaluating the full document against the **Zoom Out Standard** reveals **2 Blockers**, **4 Major findings**, and **2 Nits** across Root Problem / Seed Data Alignment, Minimalist Data Flow, Premature Optimization / YAGNI, Leverage Existing Libraries, and Altitude Control (Anti-Weeds).

---

## Findings

### 1. Startup Graph Invariant (`in_degree >= 1` for All Grade 5–12 Nodes) Will Crash on Actual CAPS Seed Data

* **Severity:** 🔴 Blocker
* **Affected Scope:** `Goals` (line 54), `Technical Plan §4.1` (line 338), `Non-Functional Requirements §Rollout` (line 521), and `Detailed Implementation Plan — File 8: app/curriculum/loader.py` (line 636).
* **Standard Vector:** 1. Root Problem Focus & 2. No Architectural Dead-Ends.
* **Simplicity Rationale:**
  The design mandates a hard startup invariant that raises `CurriculumIntegrityError` and aborts FastAPI startup if any node with `grade >= 5` has `G.in_degree(node_id) == 0` (lines 338, 521, 636). However, inspecting the actual CAPS JSON seed files in the repository shows that several Grade 5–12 nodes legitimately introduce new sub-strands with `prerequisite_ids: []` even after taking the set union with `bridge_edges_6_7.json` and `bridge_edges_9_10.json`:
  * `gr5_ssg_003` and `gr5_mea_014` in [caps_edges_4_6.json](file:///c:/Users/Hagan/Desktop/axiom-math-engine/caps_edges_4_6.json#L155-L181)
  * `gr8_nor_001` in [caps_edges_7_9.json](file:///c:/Users/Hagan/Desktop/axiom-math-engine/caps_edges_7_9.json#L69)
  * `gr10_ana_004`, `gr10_alg_006`, `gr10_alg_007`, etc. in [caps_edges_10_12.json](file:///c:/Users/Hagan/Desktop/axiom-math-engine/caps_edges_10_12.json#L5-L38) and [bridge_edges_9_10.json](file:///c:/Users/Hagan/Desktop/axiom-math-engine/bridge_edges_9_10.json#L6-L35) (note also that `bridge_edges_9_10.json` has `prerequisite_ids: []` for 28 of its 48 Grade 10 entries, such as `gr10_ana_004`, `gr10_geo_004`, `gr10_prb_002`)
  * `gr12_prb_001` (*Fundamental Counting Principle*) in [caps_edges_10_12.json](file:///c:/Users/Hagan/Desktop/axiom-math-engine/caps_edges_10_12.json#L160)
  Enforcing `in_degree >= 1` for 100% of Grade 5–12 nodes will cause `scripts/seed_curriculum.py` and FastAPI startup to fail immediately on the repository's own dataset.
* **Recommendation:** Replace the overly rigid `in_degree >= 1 for grade >= 5` rule with a non-isolated connectivity invariant (`G.in_degree(v) + G.out_degree(v) >= 1` for all 605 nodes, plus verifying that `bridge_edges_6_7.json` and `bridge_edges_9_10.json` connect every macro-strand across the Grade 6$\to$7 and Grade 9$\to$10 boundaries). In the adaptive router (`app/adaptive/router.py`), treat any node $w$ with `in_degree == 0` and $\text{grade}(w) \le G_{\max}(L, M_w)$ as eligible to unlock when its grade/strand is active.

---

### 2. Contradictory Offline Data Flow Between `POST /v1/practice/submit` and `POST /v1/sync/events`

* **Severity:** 🔴 Blocker
* **Affected Scope:** `Proposed Solution` (line 37), `CUJ 5` (lines 106–111), `Technical Plan §1 Diagram` (lines 129–164), `§3.1 fsrs_review_events` (lines 309–323), `§7 REST API` (lines 449–450), and `Detailed Implementation Plan — File 22` (lines 783–784).
* **Standard Vector:** 2. Simplicity & Extensibility (Minimalist Data Flow / YAGNI).
* **Simplicity Rationale:**
  The design states that 100% of answer grading, Socratic scaffolding, and transfer problem generation execute strictly server-side on FastAPI (`POST /v1/practice/submit`) with zero answer keys or hashes on the client (explicitly rejecting offline client-side grading in Alternative B, lines 465–470). Yet CUJ 5 (lines 108–110) and `POST /v1/sync/events` (line 450) claim that a learner can "complete 3 practice submissions while their mobile connection drops" and later sync a batch of `FSRSReviewEventCreate` records containing server-computed fields (`evaluation_status`, `fsrs_rating`, `xp_awarded`, `fsm_state`).
  1. If the client has no answer keys, it cannot compute `evaluation_status` (`CORRECT` / `INCORRECT` / `FORMAT_INTERCEPT`), `fsrs_rating`, `fsm_state`, or `xp_awarded` while offline to queue into `fsrs_review_events`.
  2. When the client *is* online, `POST /v1/practice/submit` already receives `event_id` and `client_timestamp` (line 449) and synchronously updates `learner_node_states` and writes the review event. Having the client also push those same events through a second mutation pipeline (`POST /v1/sync/events`) duplicates state-mutation logic and risks double-applying FSRS updates or XP.
* **Recommendation:** Unify around a single minimalist data flow:
  * Make `POST /v1/practice/submit` idempotent by `event_id` (`UUIDv7`): if a mobile network drop occurs *after* the learner clicks Submit, the browser's IndexedDB queues the **unacknowledged submission request** (`{event_id, problem_instance_id, raw_input, reason_code, response_time_ms, client_timestamp}`) and replays it to `POST /v1/practice/submit` (or `POST /v1/sync/events` as a batch wrapper around the exact same submission grader/service) on reconnect.
  * If `event_id` was already processed, the server simply returns the cached grading outcome without re-running FSRS/FSM transitions. Remove client-supplied `evaluation_status`, `fsrs_rating`, and `xp_awarded` from any client request schema.

---

### 3. Missing Persistence State for Multi-Strand Placement Sessions (`/v1/placement/*`)

* **Severity:** 🟡 Major
* **Affected Scope:** `Technical Plan §3.1 Relational Schema` (lines 210–326), `§5.2 Multi-Strand Placement` (lines 363–372), `§7 REST API` (lines 446–447), and `Detailed Implementation Plan — File 5 & File 22` (lines 601–608, 782).
* **Standard Vector:** 2. Simplicity & Extensibility (No Architectural Dead-Ends) & 3. Right Placement.
* **Simplicity Rationale:**
  `POST /v1/placement/session` returns a `session_id: UUID` and `POST /v1/placement/answer` accepts `{session_id: UUID, node_id: str, selected_option_id: str, response_time_ms: int}` over 18–24 sequential HTTP requests. However, neither the PostgreSQL schema in Section 3.1 nor `app/db/models.py` (File 5) defines a table or column to persist the active placement session (`session_id`, `node_priors: dict[str, float]`, `questions_asked`, and the server-only `correct_option_id` for the current diagnostic question). Note that `active_problem_sessions` (lines 284–306) is constrained to practice `fsm_state IN ('S0_ACTIVE', ...)` and does not store `node_priors`.
* **Recommendation:** Either add a lightweight `placement_sessions` table (storing `session_id`, `learner_id`, `node_priors JSONB`, `questions_asked SMALLINT`, `active_node_id`, `expected_option_id`, `status`) or store the placement state in a JSONB column on `profiles` / `active_problem_sessions` so `/v1/placement/answer` is stateless across FastAPI workers and restarts.

---

### 4. Inconsistent Macro-Strand Mapping Between Section 4.2 and File 7 (`app/curriculum/strands.py`)

* **Severity:** 🟡 Major
* **Affected Scope:** `Technical Plan §4.2 Table` (lines 340–351) vs. `Detailed Implementation Plan — File 7: app/curriculum/strands.py` (lines 618–627).
* **Standard Vector:** 1. Root Problem Focus & 3. Right Placement.
* **Simplicity Rationale:**
  Section 4.2 (line 349) states that the `TRIGONOMETRY_ANALYTICAL` macro-strand maps GET Phase (Grades 4–9) nodes from `ssg (similarity/Pythagoras bridge)` and `pfa (Cartesian plane)` to FET `trg, ana`. However, File 7 (`app/curriculum/strands.py`, line 624) specifies that *all* GET `ssg` and `mea` nodes map to `EUCLIDEAN_GEOMETRY_MEASUREMENT` and splits `pfa` only between `FUNCTIONS_PATTERNS_CALCULUS` and `NUMBERS_ALGEBRA`—leaving **zero** Grades 4–9 nodes mapped to `TRIGONOMETRY_ANALYTICAL`.
  Furthermore, the raw JSON node files only contain `id`, `grade`, `topic`, and `micro_concept`. Relying on ad-hoc substring regexes over `micro_concept` (line 624) without explicitly defining deterministic rules for all 6 strands will misclassify nodes or leave `TRIGONOMETRY_ANALYTICAL` empty for all GET learners (`enrolled_grade <= 9`).
* **Recommendation:** Align Section 4.2 and File 7 so they use one simple, deterministic classification rule (either explicitly state that `TRIGONOMETRY_ANALYTICAL` is an FET-only strand for Grades 10–12 whose GET prerequisites live in `EUCLIDEAN_GEOMETRY_MEASUREMENT` and `FUNCTIONS_PATTERNS_CALCULUS`, or define the exact GET node IDs/keywords that belong to `TRIGONOMETRY_ANALYTICAL`).

---

### 5. Over-Engineered 3-Tier Symbolic Equivalence Pipeline (`ProcessPoolExecutor` Kill/Recycle + 50-Digit `mpmath` Fallback)

* **Severity:** 🟡 Major
* **Affected Scope:** `Technical Plan §6.2` (lines 417–424), `Non-Functional Requirements` (line 508), `Detailed Implementation Plan — File 13: app/generators/sympy_pool.py` (lines 693–701), and `File 25` (line 809).
* **Standard Vector:** 2. Simplicity & Extensibility (Premature Optimization / YAGNI) & 4. Leverage Existing.
* **Simplicity Rationale:**
  1. Stage 1 (`app/notation/sa_lexer.py`, lines 414, 507, 669) *already* enforces strict complexity bounds (`len <= 128`, `ast_depth <= 12`, `|exponent| <= 20`) before any expression reaches SymPy. This makes the `x**(99**99)` pathological example cited in File 25 (line 809) impossible past Stage 1.
  2. Standard library `concurrent.futures.ProcessPoolExecutor` in Python cannot forcibly kill a running worker process on a `0.100s` `TimeoutError` (`Future.cancel()` only cancels queued futures, not executing ones, and killing a child PID corrupts `ProcessPoolExecutor` into a `BrokenProcessPool`).
  3. Adding a 3rd-tier fallback ("12-point high-precision `mpmath` 50-digit numeric equality check" on timeout, line 701) after already running a 5-point numeric probe (line 700) and bounded `sympy.simplify` is unnecessary complexity (YAGNI).
* **Recommendation:** Simplify `app/generators/sympy_pool.py`:
  * Rely on the Stage 1 AST depth/exponent bounds (`ast_depth <= 12`, `|exponent| <= 20`) + Stage 2 AST structural form check + 5-point exact rational/numeric probe to reject 99.9% of invalid or non-equivalent inputs in `< 2 ms`.
  * Run `sympy.simplify(u - t) == 0` via `asyncio.to_thread` (or a simple subprocess helper if hard timeout isolation is still desired) without the speculative 3rd-tier 50-digit `mpmath` fallback. Fix the test case in File 25 (line 809) so `x**(99**99)` is tested against Stage 1's exponent bound (`|exp| <= 20`).

---

### 6. Reinventing Standard Parsing and FSRS Libraries from Scratch

* **Severity:** 🟡 Major
* **Affected Scope:** `Detailed Implementation Plan — File 1: pyproject.toml` (lines 561–563), `File 10: app/notation/sa_lexer.py` (line 669), and `File 15: app/adaptive/fsrs_fire.py` (lines 715–723).
* **Standard Vector:** 4. Leverage Existing (Platform Standards).
* **Simplicity Rationale:**
  * **Custom Recursive-Descent Parser (`sa_lexer.py`, line 669):** Writing a custom recursive-descent parser from scratch is unnecessary when Python's standard library `ast.parse(normalized_expr, mode="eval")` or SymPy's `parse_expr(..., evaluate=False)` with a 30-line `ast.NodeVisitor` whitelist can safely inspect AST depth (`<= 12`), exponent bounds (`<= 20`), and allowed operators while preserving un-simplified structure (`evaluate=False` is critical so `sympy` does not auto-expand or auto-simplify the student's AST before `ast_forms.py` checks `FACTORED_PRODUCT` or `COMPLETED_SQUARE`!).
  * **FSRS v5 Update Equations (`fsrs_fire.py`, line 719):** The document writes out the retrievability curve $R(t)$ (line 375) but never specifies the 19 weights or stability/difficulty update formulas for `FSRS_Good`, `FSRS_Hard`, and `FSRS_Again`, while omitting the official `fsrs` PyPI library from `pyproject.toml`.
* **Recommendation:**
  1. In `sa_lexer.py`, explicitly specify using Python's `ast.parse(..., mode="eval")` walker producing SymPy nodes with `evaluate=False` (so Stage 2 AST form validation can inspect the un-evaluated student expression tree).
  2. Either add the official `fsrs` package to `pyproject.toml` for explicit stability/difficulty calculation or explicitly state the exact FSRS stability/difficulty update equations used in `fsrs_fire.py`.

---

### 7. Altitude Drops (Raw 118-Line SQL DDL, Regexes, and Pydantic Snippets) in Feature Range (`lines 1..537`)

* **Severity:** 🟢 Nit
* **Affected Scope:** `Technical Plan §3.1` (lines 208–326), `§6.1` (lines 410–415), and `§6.3` (lines 428–440).
* **Standard Vector:** 3. Anti-Weeds (Altitude Control).
* **Simplicity Rationale:**
  The high-level Technical Plan (`lines 1..537`) drops into implementation-level weeds that are then repeated in the Detailed Implementation Plan (`lines 538..834`):
  * Section 3.1 embeds 118 lines of raw SQL `CREATE TABLE` DDL with column-by-column `CHECK` constraints, which is restated in File 5 (`app/db/models.py`) and File 6 (`001_initial_schema.py`).
  * Section 6.1 embeds concrete regex literals (`\d+\.\d+`, `\d{1,3}(,\d{3})+\b`), which are repeated verbatim in File 10 (`app/notation/sa_lexer.py`, lines 666–669).
  * Section 6.3 embeds concrete Pydantic class code (including a casing typo `allowed_reason_Bank: list[str]` on line 431), which belongs in File 18 (`app/generators/base.py`).
* **Recommendation:** Keep the high-level Technical Plan (`lines 1..537`) focused on architectural tables/schemas and component boundaries (e.g., summarizing the 7 tables in a concise Markdown table or ER diagram in §3.1), and move the concrete DDL/Pydantic field definitions and regexes into the Detailed Implementation Plan (`lines 538..834`). Fix the `allowed_reason_Bank` $\to$ `allowed_reason_bank` field name typo.

---

### 8. Speculative "all 605 CAPS node IDs" Generator Scope in Phase 4 (`File 18–21`)

* **Severity:** 🟢 Nit
* **Affected Scope:** `Detailed Implementation Plan — File 18–21` (lines 745–776).
* **Standard Vector:** 2. Simplicity & Extensibility (YAGNI).
* **Simplicity Rationale:**
  Hand-coding 605 distinct node generators in a single phase is infeasible, which File 18 acknowledges on line 752 by mentioning "parametric fallback family generators covering all 605 CAPS node IDs by strand and topic." However, Files 19–21 do not clearly distinguish between flagship node-specific generators (needed for the CUJs and tests, such as `gr7_nor_021`, `gr9_pfa_018`, `gr10_alg_007`, `gr10_alg_011`, `gr10_ana_002`, `gr11_geo_004`) and the topic/modality-level parametric family fallback generators that cover the remaining nodes.
* **Recommendation:** Explicitly specify in Files 18–21 that `registry.py` resolves generators in two tiers: (1) exact `node_id` overrides for flagship CUJ nodes, and (2) parametric `(macro_strand, assessment_modality, grade)` family generators so all 605 nodes are deterministically routable without writing 605 bespoke classes.
