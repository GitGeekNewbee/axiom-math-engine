# Consolidated Review Report: `axiom_backend_architecture.md`

* **Target Document:** [axiom_backend_architecture.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md) (`FeatureRange`: Lines 1–537, `DetailedRange`: Lines 538–834)
* **Reference Brief:** [concepts_brief.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/concepts_brief.md)
* **Execution Mode:** Preset 1 — Uninterrupted Full Flow (Stages 5, 6, 7, 8, and 9)
* **Individual Stage Reports:**
  1. **Stage 5 (Initial Zoom Out):** [zoom_out_report.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/zoom_out_report.md)
  2. **Stage 6 (Comprehension Test):** [comprehension_report.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/comprehension_report.md)
  3. **Stage 7 (Critic Review):** [critic_report.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/critic_report.md)
  4. **Stage 8 (Intermediate Zoom Out):** [intermediate_zoom_out_report.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/intermediate_zoom_out_report.md)
  5. **Stage 9 (Implementation Readiness Test):** [implementation_readiness_report.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/implementation_readiness_report.md)

---

## Executive Summary

Across all five review stages and seven distinct Goldfish auditor personas (`egm-zoom-out`, `egm-comprehension`, `egm-design`, `egm-structural`, `egm-style`, `egm-implementation-readiness`, and `egm-codebase-details`), **35 raw observations** were collected and deduplicated into **14 Consolidated Action Items**:
* **🔴 5 Blockers** (on-disk seed data mismatches that would crash startup, missing placement session persistence table, offline sync trust boundary / grading flow contradiction, and broken relative file paths).
* **🟡 6 Major Findings** (macro-strand classification rules and `CUJ 6` enum/column naming alignment, FSRS v5 explicit equations and `last_reviewed_at` initialization for the 24-hour FIRe gate, CAPS cognitive level taxonomy `L1..L4` and mastery/XP thresholds, SymPy parser/pool simplification, SQLite test compatibility and teacher auth contract, and UTF-8 mojibake cleanup).
* **🟢 3 Nits** (Phase 1–4 item numbering alignment, altitude control between `FeatureRange` and `DetailedRange`, and minor identifier/heading normalization).

---

## Cross-Stage Traceability Matrix

| Consolidated ID | Consolidated Action Item Summary | Priority | Stage 5 (`zoom_out_report.md`) | Stage 6 (`comprehension_report.md`) | Stage 7 (`critic_report.md`) | Stage 8 (`intermediate_zoom_out_report.md`) | Stage 9 (`implementation_readiness_report.md`) | Affected Lines in `axiom_backend_architecture.md` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **C-01** | **Deterministic 605-Node Filtering & Missing `gr11_fin_005` Node Record:** Filter `caps_nodes_*.json` against the 605 `target_id` keys in `caps_edges_*.json` (`259 + 194 + 152 = 605`) and synthesize/seed the missing `gr11_fin_005` node record in `caps_nodes_10_12.json` / `loader.py` | 🔴 Blocker | — | Finding #2 | F-02 | Guardrail #2 | Blocker 1 | `L73`, `L330–L338`, `L628–L638` |
| **C-02** | **Grade 5–12 Root Node (`in_degree == 0`) Startup Invariant Crash:** 5 nodes on disk (`gr5_ssg_003`, `gr5_mea_014`, `gr8_nor_001`, `gr10_ana_004`, `gr12_prb_001`) have `prerequisite_ids: []` after set-union merging; either inject their 5 canonical prerequisite edges or exempt them under a non-isolated connectivity invariant (`in_degree + out_degree >= 1`) | 🔴 Blocker | Finding #1 | — | — | Guardrail #2 | Blocker 2 | `L54`, `L338`, `L521`, `L635–L636`, `L739` |
| **C-03** | **Offline Sync Trust Boundary & Unacknowledged Attempt Replay (`POST /v1/sync/events`):** Do not accept client-computed `evaluation_status`, `fsrs_rating`, or `xp_awarded`; queue raw unacknowledged submission payloads in IndexedDB and replay them through the idempotent server-side grading pipeline (`event_id` `UUIDv7`) | 🔴 Blocker | Finding #2 | — | F-01 | Guardrail #1 | — | `L37`, `L106–L111`, `L129–L164`, `L309–L323`, `L449–L450`, `L783–L784` |
| **C-04** | **Persistence Schema for Multi-Strand Placement Sessions (`/v1/placement/*`):** Add `placement_sessions` table (or JSONB state persistence) storing `session_id`, `learner_id`, `node_priors`, `questions_asked`, `current_pivot_node_id`, and server-only `current_correct_option_id` | 🔴 Blocker | Finding #3 | — | — | Section 6.1 | Blocker 3 | `L208–L326`, `L363–L372`, `L446–L447`, `L601–L616`, `L703–L712`, `L777–L782` |
| **C-05** | **Broken Relative Markdown Links (`.../../.../../`) & Target File Header Prefixes (`../../`):** Fix `.../../.../../` links to `../../` and normalize the 26 target file headings (`#### 1.`–`#### 26.`) from `../../app/...` to repository-root paths (`app/...`) | 🔴 Blocker | — | Finding #1 | F-04 | Section 6.4 | Blocker 4 | `L73`, `L331`, `L528–L529`, `L557–L818` |
| **C-06** | **Deterministic 6-Strand & Modality Classification + Topic Prefix Legend + CUJ 6 Schema Alignment:** Reconcile `TRIGONOMETRY_ANALYTICAL` between §4.2 and `strands.py`, define exact keyword/prefix rules for all 6 strands and 5 modalities, expand `GET`/`FET` and the 15 topic codes (`nor`, `pfa`, etc.), fix CUJ 6 (`override_max_grade`, `FUNCTIONS_PATTERNS_CALCULUS`), and add `CHECK` constraint on `learner_strand_overrides.macro_strand` | 🟡 Major | Finding #4 | Findings #5, #7 | F-02, F-03 | Guardrail #3 | Major 1 | `L114–L119`, `L258–L265`, `L340–L351`, `L617–L627` |
| **C-07** | **FSRS v5 Explicit Update Equations & Placement `last_reviewed_at` Initialization:** Initialize `last_reviewed_at = NOW()` for placement-mastered nodes so the 24-hour FIRe gate works, and either include the `fsrs` PyPI library in `pyproject.toml` or specify the closed-form FSRS stability/difficulty update equations in `app/adaptive/fsrs_fire.py` | 🟡 Major | Finding #6 | Finding #3 | — | Guardrail #4 | Major 2 | `L371`, `L373–L388`, `L562`, `L713–L723` |
| **C-08** | **CAPS Cognitive Level Taxonomy (`L1..L4`), Mastery Promotion Threshold, Deterministic Router Priority, and XP Table:** Define `1=L1_KNOWLEDGE..4=L4_PROBLEM_SOLVING`, initial cognitive level selection (`L2`/`L3`), exact promotion rule to `status = 'MASTERED'`, deterministic overdue-FSRS vs. frontier tie-breaker, and XP award constants | 🟡 Major | — | Finding #4 | — | Guardrail #5 | Major 2 | `L23`, `L58`, `L85–L90`, `L277`, `L389–L405`, `L724–L744` |
| **C-09** | **SymPy Safe AST Parsing (`evaluate=False`) & Equivalence Pool Simplification:** Use `ast.parse(..., mode="eval")` visitor building SymPy trees with `evaluate=False` in `sa_lexer.py` (instead of a custom recursive-descent parser), simplify `sympy_pool.py` timeout handling, and align the `x**(99**99)` test description with Stage 1's `|exponent| <= 20` guard | 🟡 Major | Findings #5, #6 | — | F-07 | Section 6.2 | Major 3 | `L414–L424`, `L507–L508`, `L562`, `L669`, `L693–L702`, `L809` |
| **C-10** | **Cross-Dialect `aiosqlite` Test Compatibility & Teacher Override Auth Contract:** Isolate PostgreSQL-only `auth.users` FK and `INTERVAL` defaults so `Base.metadata.create_all()` succeeds on in-memory `aiosqlite`, and define the teacher JWT/header dependency in `app/api/teacher.py` | 🟡 Major | — | — | — | — | Major 4 | `L213`, `L305`, `L452`, `L509`, `L601–L608`, `L786`, `L803–L812` |
| **C-11** | **UTF-8 / Windows-1252 Mojibake Cleanup:** Replace all corrupted `â€“`, `â€”`, `â‰ˆ`, and `â”œâ”€â”€` sequences with clean UTF-8 (`–`, `—`, `≈`, `├──`, `│`, `└──`) | 🟡 Major | — | — | F-05 | Section 6.4 | Nit 1 | `L11–L58`, `L81`, `L172–L204`, `L335–L345`, `L462`, `L483–L484`, `L528`, `L544–L550`, `L620–L625` |
| **C-12** | **Implementation Phasing Item Number Alignment (`Items 1–26`):** Align the Phase 1–4 summary lines (`L544–L550`) with the actual 26 numbered headings (`Phase 1: Items 1–9`, `Phase 2: Items 10–13`, `Phase 3: Items 14–17`, `Phase 4: Items 18–26`) | 🟢 Nit | — | Finding #6 | — | Section 6.4 | Major 3 | `L544–L550` vs. `L557–L818` |
| **C-13** | **Altitude Control & Two-Tier Generator Registry Clarification:** Keep `FeatureRange` (`1..537`) focused on architectural contracts while keeping concrete DDL/regex/Pydantic implementation details in `DetailedRange` (`538..834`), and clarify the two-tier generator lookup (flagship `node_id` overrides + parametric family fallbacks for all 605 nodes) | 🟢 Nit | Findings #7, #8 | — | — | Section 6.3 | — | `L208–L326`, `L410–L440`, `L745–L776` |
| **C-14** | **Identifier, Acronym & Heading Hygiene (`allowed_reason_bank`, `{learner_id}`, `EGM`, `H2` Headers):** Fix `allowed_reason_Bank` $\to$ `allowed_reason_bank`, standardize `/v1/teacher/learners/{learner_id}/grade-override`, expand `EGM` on first mention, and promote `## Additional Resources` and `## Future Improvements` from `H3` to `H2` | 🟢 Nit | Finding #7 | Finding #8 | F-06, F-07 | Section 6.4 | Nit 2 | `L203`, `L432`, `L452`, `L526–L536`, `L786`, `L833` |

---

## Detailed Actionable Tasks by Priority

### 🔴 Blockers (Must Resolve Before Implementation)

#### [C-01] Deterministic `206 -> 152` FET Node Filtering and Missing `gr11_fin_005` Node Metadata
* **Sources:** Stage 6 (#2), Stage 7 (F-02), Stage 8 (Guardrail #2), Stage 9 (Blocker 1)
* **Affected Lines:** `L73`, `L330–L338`, `L628–L638` (`app/curriculum/loader.py`)
* **Problem:**
  1. Each intra-phase edge file (`caps_edges_4_6.json`, `caps_edges_7_9.json`, `caps_edges_10_12.json`) contains an entry `{ "target_id": "...", "prerequisite_ids": [...] }` for every canonical node in that phase (`259 + 194 + 152 = 605`, where root nodes have `"prerequisite_ids": []`), while `caps_nodes_10_12.json` on disk currently has `206` objects. The specification did not explain why filtering by `target_id` across the 3 intra-phase edge files preserves Grade 4 root nodes.
  2. In the actual workspace files on disk, `caps_edges_10_12.json` (line 75) defines `{ "target_id": "gr11_fin_005", "prerequisite_ids": ["gr11_fin_003"] }`, but `gr11_fin_005` is missing from `caps_nodes_10_12.json` (which only lists `gr11_fin_001` through `gr11_fin_004`). Filtering `caps_nodes_10_12.json` by the 152 `target_id`s in `caps_edges_10_12.json` yields only 151 FET nodes (604 total) and raises `CurriculumIntegrityError`.
* **Actionable Fix:**
  1. State explicitly in Section 4.1 (`L334`) and `app/curriculum/loader.py` (`L634`) that `caps_edges_4_6.json` (`259`), `caps_edges_7_9.json` (`194`), and `caps_edges_10_12.json` (`152`) enumerate all 605 canonical node IDs as `target_id` keys (including root nodes with `prerequisite_ids: []`), and that `loader.py` filters the loaded node records by `node_id in canonical_target_ids`.
  2. Add `gr11_fin_005` (`grade: 11`, `topic: "Finance, growth and decay"`, `micro_concept: "Construct and interpret timelines to solve compound interest problems involving multiple interest rate changes and interim deposits or withdrawals."`) as an explicit canonical fallback in `loader.py` (or directly in `caps_nodes_10_12.json`) so all 152 FET target IDs resolve deterministically to 605 nodes.

---

#### [C-02] Startup Connectivity Invariant (`in_degree >= 1` for Grade 5–12 Nodes) Fails on 5 Workspace Nodes
* **Sources:** Stage 5 (#1), Stage 8 (Guardrail #2), Stage 9 (Blocker 2)
* **Affected Lines:** `L54`, `L338`, `L521`, `L635–L636` (`app/curriculum/loader.py`), `L739` (`app/adaptive/router.py`)
* **Problem:** The design requires `load_and_validate_seed_files()` to raise `CurriculumIntegrityError` if any node with `grade >= 5` has `in_degree == 0`. However, in the workspace JSON files, even after taking the set union $E_{\text{total}} = E_{4\_6} \cup E_{7\_9} \cup E_{10\_12} \cup B_{6\_7} \cup B_{9\_10}$, five Grade 5–12 nodes introduce new sub-topics with `prerequisite_ids: []` (`in_degree == 0`):
  * `gr5_ssg_003` (*Identify an angle as an amount of turning*)
  * `gr5_mea_014` (*Read temperature on analogue and digital thermometers*)
  * `gr8_nor_001` (*Apply the division property of 0*)
  * `gr10_ana_004` (*Derive and apply the midpoint formula*)
  * `gr12_prb_001` (*State and apply the Fundamental Counting Principle*)
* **Actionable Fix:** In Section 4.1 (`L338`) and `app/curriculum/loader.py` (`L635–L636`), either:
  * Inject the 5 canonical prerequisite edges during set-union normalization (`gr4_ssg_002 -> gr5_ssg_003`, `gr4_mea_008 -> gr5_mea_014`, `gr7_nor_018 -> gr8_nor_001`, `gr9_pfa_016 -> gr10_ana_004`, `gr11_prb_001 -> gr12_prb_001`) so 100% of Grade 5–12 nodes satisfy `in_degree >= 1`, **or**
  * Replace the rigid `in_degree >= 1 for grade >= 5` rule with a non-isolated connectivity invariant (`G.in_degree(v) + G.out_degree(v) >= 1` for all 605 nodes, plus verifying cross-phase bridge connectivity for `bridge_edges_6_7.json` and `bridge_edges_9_10.json`) and allow nodes with `in_degree == 0` and $\text{grade}(v) \le G_{\max}(L, M_v)$ to unlock in `router.py`.

---

#### [C-03] Offline Sync Trust Boundary & Unacknowledged Attempt Replay (`POST /v1/sync/events` vs. `POST /v1/practice/submit`)
* **Sources:** Stage 5 (#2), Stage 7 (F-01), Stage 8 (Guardrail #1)
* **Affected Lines:** `L37`, `L106–L111` (CUJ 5), `L129–L164`, `L309–L323`, `L449–L450`, `L783–L784` (`app/api/practice.py`, `app/api/sync.py`)
* **Problem:** Because the client has zero answer keys, it cannot grade submissions offline to produce `evaluation_status`, `fsrs_rating`, or `xp_awarded`. Furthermore, allowing `POST /v1/sync/events` to accept pre-populated `FSRSReviewEventCreate` fields (`evaluation_status`, `fsrs_rating`, `xp_awarded`) directly from the client creates a spoofing vulnerability and duplicates the mutation logic of `POST /v1/practice/submit`.
* **Actionable Fix:**
  1. Specify in CUJ 5 (`L106–L111`), Section 7 (`L449–L450`), and `app/api/sync.py` (`L784`) that the browser's IndexedDB queues **unacknowledged raw submission requests** (`{event_id: UUIDv7, problem_instance_id: UUID, raw_input: str, reason_code: str | None, response_time_ms: int, client_timestamp: datetime}`) when a network drop occurs.
  2. Define `POST /v1/sync/events` (`events: list[PracticeSubmitRequest]`) as a chronological batch replay endpoint that invokes the exact same idempotent server-side grading and state-transition service as `POST /v1/practice/submit` against `active_problem_sessions` (`ON CONFLICT (event_id) DO NOTHING`), returning the server-graded results and never accepting client-supplied `evaluation_status`, `fsrs_rating`, or `xp_awarded`.

---

#### [C-04] Missing Database Table & Persistence Schema for Multi-Strand Placement Sessions (`/v1/placement/*`)
* **Sources:** Stage 5 (#3), Stage 8 (Section 6.1), Stage 9 (Blocker 3)
* **Affected Lines:** `L208–L326` (Section 3.1), `L363–L372` (Section 5.2), `L446–L447` (Section 7), `L601–L616` (`app/db/models.py`, `alembic`), `L703–L712` (`app/adaptive/placement.py`), `L777–L782` (`app/api/placement.py`)
* **Problem:** `POST /v1/placement/session` and `POST /v1/placement/answer` conduct an 18–24 question stateful binary search keyed by `session_id: UUID`, but none of the 7 tables in Section 3.1 or `app/db/models.py` persists the placement session (`node_priors`, `questions_asked`, `current_pivot_node_id`, or the server-only `current_correct_option_id`).
* **Actionable Fix:** Add `placement_sessions` (Table 8) to Section 3.1, `app/db/models.py` (Item 5), and `001_initial_schema.py` (Item 6) with columns:
  * `session_id UUID PRIMARY KEY`
  * `learner_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE`
  * `status TEXT NOT NULL CHECK (status IN ('IN_PROGRESS', 'COMPLETED'))`
  * `questions_asked SMALLINT NOT NULL DEFAULT 0`
  * `node_priors JSONB NOT NULL`
  * `current_pivot_node_id TEXT NULL REFERENCES curriculum_nodes(id)`
  * `current_question_payload JSONB NULL`
  * `current_correct_option_id TEXT NULL` (kept strictly server-side)
  * `created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()`

---

#### [C-05] Invalid Relative Path Syntax (`.../../.../../` and `../../`) in File Links and Target Headings
* **Sources:** Stage 6 (#1), Stage 7 (F-04), Stage 8 (Section 6.4), Stage 9 (Blocker 4)
* **Affected Lines:** `L73`, `L331`, `L528–L529`, `L557–L818`
* **Problem:**
  1. Markdown links to workspace root files at lines 73, 331, 528–529, and 631 use the malformed path prefix `.../../.../../` (triple dots `...`).
  2. All 26 target file headings in the Detailed Implementation Plan (`L557–L813`) prefix repository paths with `../../` (e.g., `#### 1. ../../pyproject.toml`, `#### 2. ../../app/__init__.py`), conflicting with the repository-root layout in Section 2 (`app/main.py`) and verification commands (`ruff check app scripts tests`).
* **Actionable Fix:**
  1. Replace `.../../.../../` in all Markdown links with `../../` (relative from `docs/designs/axiom_backend_architecture.md` to the workspace root).
  2. Normalize all 26 target file headings (`#### 1.`–`#### 26.`) to clean repository-root paths (`pyproject.toml`, `app/__init__.py`, `app/config.py`, ..., `README.md`).

---

### 🟡 Major Findings (High-Impact Design & Implementation Specifications)

#### [C-06] Deterministic 6-Strand & Modality Classification, Topic Code Legend (`GET`/`FET`), and CUJ 6 Alignment
* **Sources:** Stage 5 (#4), Stage 6 (#5, #7), Stage 7 (F-02, F-03), Stage 8 (Guardrail #3), Stage 9 (Major 1)
* **Affected Lines:** `L114–L119` (CUJ 6), `L258–L265` (Section 3.1), `L340–L351` (Section 4.2), `L617–L627` (`app/curriculum/strands.py`)
* **Problem:**
  1. Section 4.2 (line 349) claims GET `ssg` (similarity/Pythagoras) and `pfa` (Cartesian plane) map to `TRIGONOMETRY_ANALYTICAL`, whereas `app/curriculum/strands.py` (line 624) maps all GET `ssg`/`mea` nodes to `EUCLIDEAN_GEOMETRY_MEASUREMENT` and splits `pfa` only between `FUNCTIONS_PATTERNS_CALCULUS` and `NUMBERS_ALGEBRA` (leaving 0 GET nodes in `TRIGONOMETRY_ANALYTICAL`).
  2. The acronyms `GET` (*General Education and Training*, Grades 4–9) and `FET` (*Further Education and Training*, Grades 10–12) and the 15 three-letter topic codes (`nor`, `pfa`, `ssg`, `mea`, `dth`, `alg`, `pat`, `fnc`, `fin`, `trg`, `ana`, `geo`, `sta`, `prb`, `cal`) are never expanded in a legend, and `classify_assessment_modality()` in `strands.py` omits `CONCEPTUAL_MC` and leaves keyword sets non-exhaustive.
  3. CUJ 6 (line 119) references `max_grade = 10` and `ALGEBRA_FUNCTIONS` instead of `override_max_grade = 10` and `FUNCTIONS_PATTERNS_CALCULUS`, and `learner_strand_overrides.macro_strand` (line 260) lacks the 6-value SQL `CHECK` constraint present on `curriculum_nodes.macro_strand`.
* **Actionable Fix:**
  1. Expand `GET` and `FET` on first use and include the 15-code CAPS topic prefix legend in Section 4.2.
  2. Reconcile `TRIGONOMETRY_ANALYTICAL` between Section 4.2 and `app/curriculum/strands.py`, and list the exact deterministic keyword tuples and node-ID rules for all 6 `MacroStrandEnum` values and all 5 `AssessmentModalityEnum` values in `app/curriculum/strands.py` (`L617–L627`).
  3. Update CUJ 6 (`L114–L119`) to use `override_max_grade = 10` and `FUNCTIONS_PATTERNS_CALCULUS`, and add `CHECK (macro_strand IN ('NUMBERS_ALGEBRA', 'FUNCTIONS_PATTERNS_CALCULUS', 'EUCLIDEAN_GEOMETRY_MEASUREMENT', 'TRIGONOMETRY_ANALYTICAL', 'FINANCE', 'DATA_STATISTICS_PROBABILITY'))` to `learner_strand_overrides` (`L260`).

---

#### [C-07] FSRS v5 Explicit Update Equations & Placement `last_reviewed_at` Initialization for the 24-Hour FIRe Gate
* **Sources:** Stage 5 (#6), Stage 6 (#3), Stage 8 (Guardrail #4), Stage 9 (Major 2)
* **Affected Lines:** `L371` (Section 5.2), `L373–L388` (Section 5.3), `L562` (`pyproject.toml`), `L713–L723` (`app/adaptive/fsrs_fire.py`)
* **Problem:**
  1. In Section 5.2 (`L371`), nodes seeded as `MASTERED` ($S_0 = 14.0\text{ days}$) during placement do not specify setting `last_reviewed_at = NOW()`. Because the 24-hour FIRe gate in `fsrs_fire.py` (`L722`) checks `u.last_reviewed_at is not None and (review_time - u.last_reviewed_at) >= timedelta(hours=24)`, leaving `last_reviewed_at` as `NULL` prevents placement-mastered ancestors from ever converting FIRe credit.
  2. `app/adaptive/fsrs_fire.py` (`L719–L722`) references $S_{\text{FSRS\_Good}}(S, D, \Delta t)$ and explicit FSRS v5 updates across ratings `1..3` without either adding the `fsrs` package to `pyproject.toml` or stating the closed-form stability/difficulty equations.
* **Actionable Fix:**
  1. Specify in Section 5.2 (`L371`) and `app/adaptive/placement.py` (`L711`) that placement-mastered nodes initialize `last_reviewed_at = NOW()` and `next_due_at = NOW() + timedelta(days=14)`.
  2. In `app/adaptive/fsrs_fire.py` (`L715–L723`), provide the exact closed-form FSRS v5 stability and difficulty update formulas (or pin the `fsrs` package in `pyproject.toml`) while keeping Section 5.3 (`FeatureRange`) concise.

---

#### [C-08] CAPS Cognitive Level Taxonomy (`L1..L4`), Mastery Promotion Threshold, Router Priority, and XP Constants
* **Sources:** Stage 6 (#4), Stage 8 (Guardrail #5), Stage 9 (Major 2)
* **Affected Lines:** `L23`, `L58`, `L85–L90`, `L277`, `L389–L405` (Section 5.4), `L724–L744` (`app/adaptive/perseverance_fsm.py`, `app/adaptive/router.py`)
* **Problem:**
  1. The 4-level CAPS cognitive taxonomy (`1 = L1_KNOWLEDGE`, `2 = L2_ROUTINE`, `3 = L3_COMPLEX`, `4 = L4_PROBLEM_SOLVING`) is not defined in one place, nor is the rule for how `select_next_practice_node()` chooses the starting cognitive level (`L2` vs. `L3`).
  2. Neither `perseverance_fsm.py` nor `fsrs_fire.py` specifies the exact condition that transitions `LearnerNodeState.status` from `'UNLOCKED'` / `'IN_PROGRESS'` to `'MASTERED'`, the exact `xp_awarded` constants per transition, or the deterministic tie-breaker between overdue FSRS reviews and unlocked frontier nodes in `select_next_practice_node()`.
* **Actionable Fix:**
  1. Define the 4 CAPS cognitive levels (`1: L1_KNOWLEDGE`, `2: L2_ROUTINE`, `3: L3_COMPLEX`, `4: L4_PROBLEM_SOLVING`) in Section 5.4 (`L390`) and specify that standard practice starts at `L2_ROUTINE` when `consecutive_unassisted_passes == 0` and `L3_COMPLEX` when `consecutive_unassisted_passes >= 1` (`L1_KNOWLEDGE` is entered via `S4_DOWNGRADE_L1`).
  2. In `app/adaptive/perseverance_fsm.py` and `app/adaptive/router.py` (`L724–L744`), specify:
     * **Mastery Promotion:** A node transitions to `status = 'MASTERED'` (unlocking eligible descendants up to $G_{\max}$) upon completing `S0_ACTIVE` with `consecutive_unassisted_passes >= 2` or upon passing `S3_TRANSFER_PROBLEM`.
     * **XP Award Constants:** `10 XP` for `S0_ACTIVE` unassisted pass, `15 XP` for `S3_TRANSFER_PROBLEM` perseverance recovery pass, `5 XP` for `S1_SOCRATIC_RETRY` / `S2_SOCRATIC_GUIDED` / `S4_DOWNGRADE_L1` passes, and `0 XP` for `INCORRECT` or `FORMAT_INTERCEPT`.
     * **Router Priority:** `select_next_practice_node()` first selects the most overdue `MASTERED` node with $R_v(t) < 0.90$ and $\text{grade}(v) \le G_{\max}(L, M_v)$ (ordered by lowest $R_v(t)$); if no review is due, it selects the lowest-grade `IN_PROGRESS` or `UNLOCKED` frontier node in the active strand with the fewest mastered nodes.

---

#### [C-09] Safe AST Parsing (`evaluate=False`) and Symbolic Equivalence Pool Simplification
* **Sources:** Stage 5 (#5, #6), Stage 7 (F-07), Stage 8 (Section 6.2), Stage 9 (Major 3)
* **Affected Lines:** `L414–L424` (Section 6.1–6.2), `L507–L508`, `L562` (`pyproject.toml`), `L669` (`app/notation/sa_lexer.py`), `L693–L702` (`app/generators/sympy_pool.py`), `L809` (`tests/test_sa_notation_and_grading.py`)
* **Problem:**
  1. `sa_lexer.py` (`L669`) proposes a custom recursive-descent parser from scratch, whereas Python's `ast.parse(normalized_expr, mode="eval")` with a strict node-whitelisted `ast.NodeVisitor` that constructs SymPy expressions using `evaluate=False` is simpler, safer, and preserves the un-simplified AST needed by `ast_forms.py` (`FACTORED_PRODUCT`, `COMPLETED_SQUARE`).
  2. Stage 1 already blocks `|exponent| > 20` and `ast_depth > 12`, so `x**(99**99)` in `test_sa_notation_and_grading.py` (`L809`) is rejected at Stage 1 before reaching `sympy_pool.py`. Standard `ProcessPoolExecutor` also cannot forcibly kill a running worker without creating a `BrokenProcessPool`, and the 3rd-tier 50-digit `mpmath` fallback (or undeclared `mpmath` dependency in `pyproject.toml`) adds unnecessary complexity.
* **Actionable Fix:**
  1. Specify in `app/notation/sa_lexer.py` (`L669`) that normalized SA strings are parsed via a whitelisted `ast.parse(..., mode="eval")` visitor into un-evaluated SymPy ASTs (`evaluate=False`).
  2. In `app/generators/sympy_pool.py` (`L693–L702`), use the 5-point rational/numeric probe + bounded `sympy.simplify(u - t) == 0` check (with clean worker recycling on timeout) and update `L809` so `x**(99**99)` explicitly tests Stage 1's `|exponent| <= 20` complexity guard.

---

#### [C-10] Cross-Dialect `aiosqlite` Test Compatibility & Teacher Override Auth Contract
* **Sources:** Stage 9 (Major 4)
* **Affected Lines:** `L213`, `L305`, `L452`, `L509`, `L601–L608` (`app/db/models.py`), `L786` (`app/api/teacher.py`), `L803–L812` (`tests/conftest.py`)
* **Problem:**
  1. `tests/conftest.py` runs integration tests on in-memory `aiosqlite`, which will fail on `Base.metadata.create_all()` if `app/db/models.py` hardcodes a cross-schema `ForeignKey("auth.users.id")` on `Profile.id` or raw PostgreSQL `INTERVAL '24 hours'` server defaults.
  2. Line 509 requires a verified teacher JWT claim on `PUT /v1/teacher/learners/{learner_id}/grade-override`, while Section 7 (`L452`) and `app/api/teacher.py` (`L786`) do not specify the FastAPI auth dependency.
* **Actionable Fix:**
  1. Specify in `app/db/models.py` (`L602`) that `Profile.id` is mapped without the cross-schema `auth.users` ORM `ForeignKey` (enforcing the `auth.users(id)` FK in the PostgreSQL Alembic migration when the `auth` schema is present) and that `expires_at` uses a Python callable default (`default=lambda: datetime.now(timezone.utc) + timedelta(hours=24)`).
  2. Specify a `require_teacher_role` FastAPI dependency in `app/api/teacher.py` (`L786`) that validates the Bearer JWT role claim (`role == "teacher"`) and returns `403 Forbidden` for learner tokens.

---

#### [C-11] Widespread UTF-8 / Windows-1252 Mojibake Corruption
* **Sources:** Stage 7 (F-05), Stage 8 (Section 6.4), Stage 9 (Nit 1)
* **Affected Lines:** `L11–L58`, `L81`, `L172–L204`, `L335–L345`, `L462`, `L483–L484`, `L528`, `L544–L550`, `L620–L625`
* **Problem:** Multi-byte UTF-8 dashes, math symbols, and box-drawing characters were double-encoded as Windows-1252 mojibake (`â€“` instead of `–`, `â€”` instead of `—`, `â‰ˆ` instead of `≈`, and `â”œâ”€â”€` / `â”‚` / `â””â”€â”€` in the Section 2 directory tree).
* **Actionable Fix:** Replace all corrupted mojibake sequences throughout `docs/designs/axiom_backend_architecture.md` with clean UTF-8 characters (`–`, `—`, `≈`, `├──`, `│`, `└──`).

---

### 🟢 Nits (Structural Polish, Numbering & Naming Consistency)

#### [C-12] Implementation Phasing Summary Item Numbers (`Items 1–26` vs. `Files 1–32`)
* **Sources:** Stage 6 (#6), Stage 8 (Section 6.4), Stage 9 (Major 3)
* **Affected Lines:** `L544–L550` vs. `L557–L818`
* **Problem:** Lines 544–550 reference `Files 1–9`, `Files 10–14`, `Files 15–19`, and `Files 20–32`, whereas the numbered headings under `Target Files to Create/Modify` run from `#### 1.` to `#### 26.` (`Phase 1: Items 1–9`, `Phase 2: Items 10–13`, `Phase 3: Items 14–17`, `Phase 4: Items 18–26`).
* **Actionable Fix:** Update lines 544–550 to reference the exact heading ranges (`Items 1–9`, `Items 10–13`, `Items 14–17`, and `Items 18–26`).

---

#### [C-13] Altitude Control in `FeatureRange` vs. `DetailedRange` & Two-Tier Generator Lookup
* **Sources:** Stage 5 (#7, #8), Stage 8 (Section 6.3)
* **Affected Lines:** `L208–L326`, `L410–L440`, `L745–L776`
* **Problem:**
  1. `FeatureRange` (`1..537`) embeds 118 lines of raw SQL DDL (`§3.1`), regex literals (`§6.1`), and Pydantic class code (`§6.3`) that are repeated in `DetailedRange` (`538..834`).
  2. Items 18–21 (`app/generators/*`) should clearly distinguish between flagship `node_id` generator overrides (for CUJ and test nodes) and parametric `(macro_strand, assessment_modality, grade)` family fallback generators covering the remaining nodes in the 605-node graph.
* **Actionable Fix:** Keep `FeatureRange` focused on schema/component contracts (or concise summary tables) while placing low-level DDL/regex/Pydantic implementation details in `DetailedRange`, and explicitly document the 2-tier generator resolution order (`node_id` override $\to$ `(macro_strand, assessment_modality, grade)` parametric family fallback) in Item 18 (`app/generators/registry.py`).

---

#### [C-14] Identifier, Acronym & Heading Hygiene (`allowed_reason_bank`, `{learner_id}`, `EGM`, `H2` Headers)
* **Sources:** Stage 5 (#7), Stage 6 (#8), Stage 7 (F-06, F-07), Stage 8 (Section 6.4), Stage 9 (Nit 2)
* **Affected Lines:** `L203`, `L432`, `L452`, `L526–L536`, `L786`, `L833`
* **Problem:**
  1. `EuclideanProofLinePrompt` (`L432`) uses mixed-case `allowed_reason_Bank: list[str]` instead of snake_case `allowed_reason_bank: list[str]`.
  2. Line 452 uses `/v1/teacher/learners/{id}/grade-override` whereas lines 203 and 786 use `{learner_id}`.
  3. Lines 526 (`### Additional Resources`) and 531 (`### Future Improvements`) use `H3` instead of top-level `H2` (`##`).
  4. Lines 528 and 833 use the internal acronym `EGM` without expansion.
* **Actionable Fix:** Rename `allowed_reason_Bank` to `allowed_reason_bank`, standardize the route parameter to `{learner_id}`, promote `## Additional Resources` and `## Future Improvements` to `H2`, and replace or expand `EGM` (*Elephant-Goldfish Model*).
