# Implementation Readiness Report (Stage 9)

**Target:** [axiom_backend_architecture.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L538-L834) (`Lines 538–834`, cross-referencing `Lines 1–537`, [concepts_brief.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/concepts_brief.md), and the 8 workspace CAPS JSON files)

## Reviewer Status

| Reviewer | Status | Findings Summary |
| :--- | :--- | :--- |
| `egm-implementation-readiness` | `completed` | 4 Blockers, 4 Major, 1 Nit |
| `egm-codebase-details` | `completed` | 3 Blockers, 2 Major, 0 Nits |
| `egm-style` | `completed` | 1 Blocker, 1 Major, 2 Nits |

**Consolidated Severity Breakdown (Deduplicated):** `4 🔴 Blockers`, `4 🟡 Major`, `2 🟢 Nits`

---

## Traceability Matrix (`concepts_brief.md` & Architecture $\leftrightarrow$ Detailed Implementation Plan)

| Requirement / Architectural Contract | Source Section (`Lines 1–537` / `concepts_brief.md`) | Target Implementation Files (`Lines 538–834`) | Verification Coverage (`Lines 803–828`) | Readiness Status |
| :--- | :--- | :--- | :--- | :--- |
| **1. 605-Node Continuous CAPS DAG & Set-Union Edge Seeding** (`259 + 194 + 152 = 605`) | Goals (L54), Sec 3.1 (L223–255), Sec 4.1 (L330–339), `concepts_brief.md` §1 | `app/curriculum/loader.py` (L628–638), `app/curriculum/graph.py` (L639–653), `scripts/seed_curriculum.py` (L796–802) | `tests/test_curriculum_graph.py` (L808) | 🔴 **Blocked** (On-disk `gr11_fin_005` missing in `caps_nodes_10_12.json`; 5 Grade 5–12 nodes have `in_degree == 0`) |
| **2. Canonical 6 Macro-Strand Taxonomy Across GET $\leftrightarrow$ FET** | Sec 4.2 (L340–351), `concepts_brief.md` §1 & §3.A | `app/curriculum/strands.py` (L617–627) | `tests/test_curriculum_graph.py` (L808) | 🟡 **Major Gap** (GET $\to$ `TRIGONOMETRY_ANALYTICAL` omission & non-deterministic keyword heuristics) |
| **3. Multi-Strand Entropy-Minimizing Placement Bisection** ($\le 24$ questions) | CUJ 1 (L77–81), Sec 5.2 (L363–372), Sec 7 (L446–447), `concepts_brief.md` §3.A | `app/adaptive/placement.py` (L703–712), `app/api/placement.py` (L777–782) | `tests/test_adaptive_routing.py` (L810), `tests/test_api_integration.py` (L811) | 🔴 **Blocked** (No DB table or persistence schema defined for placement `session_id` / `node_priors`) |
| **4. Enrolled Grade Ceiling & Teacher Override** (`GRADE_CEILING_REACHED`) | CUJ 6 (L112–120), Sec 3.1 (L257–265), Sec 5.1 (L354–362), Sec 7 (L452) | `app/adaptive/router.py` (L733–744), `app/api/teacher.py` (L786) | `tests/test_adaptive_routing.py` (L810), `tests/test_api_integration.py` (L811) | 🟡 **Major Gap** (Teacher auth claim vs. request body contract & priority rule between overdue FSRS vs. new frontier nodes) |
| **5. 24-Hour-Gated FIRe over FSRS v5 Memory Scheduler** | Goals (L57), Sec 5.3 (L373–388), `concepts_brief.md` §3.B | `app/adaptive/fsrs_fire.py` (L713–723) | `tests/test_adaptive_routing.py` (L810) | 🟡 **Major Gap** (Explicit FSRS v5 equations/weights & `MASTERED` status threshold omitted) |
| **6. Productive Perseverance FSM (`S0..S5`) & Sibling Transfer Verification** | CUJ 2 (L83–91), Sec 5.4 (L389–405), `concepts_brief.md` §3.C | `app/adaptive/perseverance_fsm.py` (L724–732), `app/api/practice.py` (L783) | `tests/test_adaptive_routing.py` (L810) | 🟡 **Major Gap** (`MASTERED` promotion threshold & XP constants per transition unspecified) |
| **7. Stage 1 SA CAPS Notation (`FORMAT_INTERCEPT`) & Post-Formatter** | CUJ 3 (L92–97), Sec 6.1 (L408–416), `concepts_brief.md` §4.A | `app/notation/sa_lexer.py` (L654–670), `app/notation/sa_formatter.py` (L671–679) | `tests/test_sa_notation_and_grading.py` (L809) | ✅ **Ready** |
| **8. Stage 2 Structural AST Form Checks & Bounded SymPy Pool (`100 ms`)** | CUJ 3 (L98), Sec 6.2 (L417–424), NFR (L507–508), `concepts_brief.md` §4.B | `app/notation/ast_forms.py` (L680–692), `app/generators/sympy_pool.py` (L693–702) | `tests/test_sa_notation_and_grading.py` (L809) | ✅ **Ready** (Note: add `mpmath` explicitly to `pyproject.toml` dependencies) |
| **9. Single-Line Euclidean Geometry Proof Engine** (`statement [reason]`) | CUJ 4 (L100–105), Sec 6.3 (L425–440), `concepts_brief.md` §4.C | `app/generators/geometry_proofs/templates.py` (L768–776) | `tests/test_sa_notation_and_grading.py` (L809) | 🟢 **Ready (Nit)** (`allowed_reason_Bank` casing cleanup) |
| **10. Server-Authoritative Grading & Idempotent IndexedDB Event Sync (`UUIDv7`)** | CUJ 5 (L106–111), Sec 3.1 (L308–325), Sec 7 (L450), `concepts_brief.md` §2 | `app/api/sync.py` (L784), `app/db/models.py` (L601–608) | `tests/test_api_integration.py` (L811) | 🟡 **Major Gap** (`profiles.id` cross-schema `auth.users` FK breaks `aiosqlite` test fixture unless isolated) |

---

## Prioritized Findings (Blockers $\to$ Major $\to$ Nits)

### 🔴 Blocker 1: `gr11_fin_005` in `caps_edges_10_12.json` Is Missing from `caps_nodes_10_12.json`, Causing `CurriculumIntegrityError` on Startup
* **Reviewer Lens:** `egm-codebase-details`, `egm-implementation-readiness`
* **Affected Scope:** [axiom_backend_architecture.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L628-L638) (`#### 8. ../../app/curriculum/loader.py`), cross-referencing `Lines 73` and `334–338`
* **Discrepancy Description:** File 8 (`app/curriculum/loader.py`, lines 633–636) instructs the implementer to load all 3 node files, filter/validate them against the canonical 605 `target_id`s defined across the 3 intra-phase edge files (`259 + 194 + 152 = 605`), and raise `CurriculumIntegrityError` if any edge references an unknown node ID. However, in the actual workspace files on disk, [caps_edges_10_12.json](file:///c:/Users/Hagan/Desktop/axiom-math-engine/caps_edges_10_12.json#L75) defines `{ "target_id": "gr11_fin_005", "prerequisite_ids": [ "gr11_fin_003" ] }`, whereas [caps_nodes_10_12.json](file:///c:/Users/Hagan/Desktop/axiom-math-engine/caps_nodes_10_12.json#L235-L245) only contains `gr11_fin_001` through `gr11_fin_004` (`gr11_fin_005` is absent from `caps_nodes_10_12.json`). Filtering `caps_nodes_10_12.json` by the 152 `target_id`s in `caps_edges_10_12.json` therefore yields only 151 FET nodes (604 total) and immediately raises `CurriculumIntegrityError` on `gr11_fin_005`.
* **Rationale & Recommendation:** Violates the Zero-Decision Rule and guarantees Phase 1 checkpoint failure (`pytest tests/test_curriculum_graph.py`). Update `#### 8. app/curriculum/loader.py` (and `Open Questions` at line 73) to specify the exact fallback `NodeRecord` synthesized by `load_and_validate_seed_files` when a canonical `target_id` in `caps_edges_10_12.json` is missing from `caps_nodes_10_12.json`—specifically:
  * `id`: `"gr11_fin_005"`
  * `grade`: `11`
  * `topic`: `"Finance, growth and decay"`
  * `micro_concept`: `"Construct and interpret timelines to solve compound interest problems involving multiple interest rate changes and interim deposits or withdrawals."`

### 🔴 Blocker 2: Five Grade 5–12 Nodes on Disk Have `in_degree == 0`, Failing the Unconditional `in_degree >= 1` Startup Assertion
* **Reviewer Lens:** `egm-codebase-details`, `egm-implementation-readiness`
* **Affected Scope:** [axiom_backend_architecture.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L628-L638) (`#### 8. ../../app/curriculum/loader.py`), cross-referencing `Lines 54` and `338`
* **Discrepancy Description:** Line 338 and Line 636 mandate that `load_and_validate_seed_files` raises `CurriculumIntegrityError` if any node with `grade >= 5` has `in_degree == 0`. However, inspecting the 5 edge JSON files on disk shows that after computing the set union $E_{\text{total}} = E_{4\_6} \cup E_{7\_9} \cup E_{10\_12} \cup B_{6\_7} \cup B_{9\_10}$, **five** Grade 5–12 nodes have `prerequisite_ids: []` (`in_degree == 0`):
  1. `gr5_ssg_003` ([caps_edges_4_6.json](file:///c:/Users/Hagan/Desktop/axiom-math-engine/caps_edges_4_6.json#L155): *"Identify an angle as an amount of turning"*)
  2. `gr5_mea_014` ([caps_edges_4_6.json](file:///c:/Users/Hagan/Desktop/axiom-math-engine/caps_edges_4_6.json#L181): *"Read temperature on analogue and digital thermometers"*)
  3. `gr8_nor_001` ([caps_edges_7_9.json](file:///c:/Users/Hagan/Desktop/axiom-math-engine/caps_edges_7_9.json#L69): *"Apply the division property of 0"*)
  4. `gr10_ana_004` ([caps_edges_10_12.json](file:///c:/Users/Hagan/Desktop/axiom-math-engine/caps_edges_10_12.json#L37) & [bridge_edges_9_10.json](file:///c:/Users/Hagan/Desktop/axiom-math-engine/bridge_edges_9_10.json#L35): *"Derive and apply the midpoint formula"*)
  5. `gr12_prb_001` ([caps_edges_10_12.json](file:///c:/Users/Hagan/Desktop/axiom-math-engine/caps_edges_10_12.json#L160): *"State and apply the Fundamental Counting Principle"*)
* **Rationale & Recommendation:** Executing `load_and_validate_seed_files()` as written will crash immediately with `CurriculumIntegrityError` against the workspace files. Resolve this deterministically in `app/curriculum/loader.py` (Line 635–636) and Section 4.1 (Line 338) by either:
  1. Injecting 5 canonical bridge/intra-phase edges during set-union normalization (`gr4_ssg_002 -> gr5_ssg_003`, `gr4_mea_008 -> gr5_mea_014`, `gr7_nor_018 -> gr8_nor_001`, `gr9_pfa_016 -> gr10_ana_004`, and `gr11_prb_001 -> gr12_prb_001`) so `100%` of Grade 5–12 nodes satisfy `in_degree >= 1`, **or**
  2. Defining an explicit constant `ALLOWED_GRADE_5_PLUS_ROOT_NODES = frozenset({"gr5_ssg_003", "gr5_mea_014", "gr8_nor_001", "gr10_ana_004", "gr12_prb_001"})` exempted from the `in_degree == 0` check.

### 🔴 Blocker 3: Missing Database Table & State Persistence Schema for Multi-Strand Placement Sessions (`/v1/placement/session` and `/v1/placement/answer`)
* **Reviewer Lens:** `egm-implementation-readiness`
* **Affected Scope:** [axiom_backend_architecture.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L601-L616) (`#### 5. app/db/models.py` & `#### 6. alembic`), [Lines 703–712](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L703-L712) (`#### 14. app/adaptive/placement.py`), and [Lines 777–782](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L777-L782) (`#### 22. app/api/placement.py`)
* **Discrepancy Description:** `POST /v1/placement/session` creates a placement diagnostic and returns `{session_id: UUID, ...}`, and `POST /v1/placement/answer` accepts `{session_id: UUID, node_id: str, selected_option_id: str, response_time_ms: int}` to update `node_priors: dict[str, float]` and `questions_asked: int` across up to 24 questions before seeding `learner_node_states`. However, none of the 7 database tables in Section 3.1 (Lines 208–326) or File 5 (`app/db/models.py`, Lines 601–608) stores placement sessions, `node_priors`, `questions_asked`, or the server-side `correct_option_id` for the active MC pivot question.
* **Rationale & Recommendation:** Violates the Zero-Decision Rule by forcing the implementer to invent a persistence layer for placement sessions. Add an 8th table `placement_sessions` to Section 3.1, `app/db/models.py` (File 5), and `001_initial_schema.py` (File 6) with explicit columns:
  * `session_id UUID PRIMARY KEY`
  * `learner_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE`
  * `status TEXT NOT NULL CHECK (status IN ('IN_PROGRESS', 'COMPLETED'))`
  * `questions_asked SMALLINT NOT NULL DEFAULT 0`
  * `node_priors JSONB NOT NULL` (mapping `node_id -> float`)
  * `current_pivot_node_id TEXT NULL REFERENCES curriculum_nodes(id)`
  * `current_question_payload JSONB NULL`
  * `current_correct_option_id TEXT NULL` (kept server-only)
  * `created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()`

### 🔴 Blocker 4: Invalid Relative Paths (`../../` and `.../../.../../`) Across Target File Headers and Markdown Links
* **Reviewer Lens:** `egm-codebase-details`, `egm-implementation-readiness`, `egm-style`
* **Affected Scope:** [axiom_backend_architecture.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L557-L818) (`Target Files to Create/Modify`, items 1–26), plus `Lines 73`, `331`, `528–529`, and `631`
* **Discrepancy Description:**
  1. All 26 target file headings in `Lines 557–813` prefix repository paths with `../../` (e.g., `#### 1. ../../pyproject.toml`, `#### 2. ../../app/__init__.py`, `#### 25. ../../tests/conftest.py`), conflicting with the canonical repository-root layout in Section 2 (`app/main.py`, `app/config.py`, etc. at `Lines 171–204`) and verification commands (`ruff check app scripts tests` at `Line 823`).
  2. Markdown links at `Lines 73`, `331`, `528–529`, and `631` use malformed path segments `[caps_nodes_4_6.json](.../../.../../caps_nodes_4_6.json)` (`...` is invalid syntax).
* **Rationale & Recommendation:** Normalize all 26 headings in `Target Files to Create/Modify` to repository-root paths (`pyproject.toml`, `app/__init__.py`, `app/config.py`, ..., `README.md`) and replace all `.../../.../../` link targets with valid workspace-relative paths (`../../caps_nodes_4_6.json`).

---

### 🟡 Major 1: Incomplete & Contradictory GET-to-Macro-Strand and Assessment Modality Classification Rules in `app/curriculum/strands.py`
* **Reviewer Lens:** `egm-implementation-readiness`, `egm-codebase-details`
* **Affected Scope:** [axiom_backend_architecture.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L617-L627) (`#### 7. ../../app/curriculum/strands.py`), cross-referencing Section 4.2 (`Lines 340–351`)
* **Discrepancy Description:**
  1. Section 4.2 (Line 349) specifies that `TRIGONOMETRY_ANALYTICAL` includes GET `ssg` (similarity/Pythagoras bridge) and `pfa` (Cartesian plane), and in `bridge_edges_9_10.json` (Lines 27, 33–34), `gr10_trg_001` and `gr10_ana_001..002` depend on `gr9_ssg_004`, `gr9_mea_009`, and `gr9_pfa_016`. However, File 7 (`app/curriculum/strands.py`, Line 624) states that all `ssg` and `mea` map to `EUCLIDEAN_GEOMETRY_MEASUREMENT` and defines zero GET nodes mapping to `TRIGONOMETRY_ANALYTICAL`.
  2. Line 624 describes GET `nor` and `pfa` classification using non-exhaustive examples (`"e.g., nor nodes containing financial keywords..."`), and Line 626 omits `CONCEPTUAL_MC` from `classify_assessment_modality()` even though `CONCEPTUAL_MC` is part of `AssessmentModalityEnum` (Line 243).
* **Rationale & Recommendation:** Provide the exact deterministic keyword sets / node-ID prefix rules in `#### 7. app/curriculum/strands.py` for:
  1. Which GET nodes map to `TRIGONOMETRY_ANALYTICAL` (e.g., Cartesian plane transformation/plotting nodes `gr8_pfa_012`, `gr8_ssg_011..013`, `gr9_ssg_009..012` and Pythagoras nodes `gr8_mea_007..009`, `gr9_mea_009`, or specify that `TRIGONOMETRY_ANALYTICAL` starts in FET while GET prerequisites are cross-strand ancestors).
  2. Exact regex patterns for `FINANCE` vs. `NUMBERS_ALGEBRA` on `nor`, `FUNCTIONS_PATTERNS_CALCULUS` vs. `NUMBERS_ALGEBRA` on `pfa`, and all 5 `AssessmentModalityEnum` values (including `CONCEPTUAL_MC`).

### 🟡 Major 2: Omitted FSRS v5 Update Equations, Mastery Promotion Threshold, and XP Award Constants
* **Reviewer Lens:** `egm-implementation-readiness`
* **Affected Scope:** [axiom_backend_architecture.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L713-L744) (`#### 15. app/adaptive/fsrs_fire.py`, `#### 16. app/adaptive/perseverance_fsm.py`, `#### 17. app/adaptive/router.py`), cross-referencing `Lines 277`, `373–405`
* **Discrepancy Description:**
  1. `apply_explicit_fsrs_review()` (Line 719) and `propagate_fire_implicit_credit()` (Line 386 / Line 722) require $S_{\text{FSRS\_Good}}(S, D, \Delta t)$ and explicit FSRS v5 updates for `Rating.Again (1)`, `Rating.Hard (2)`, and `Rating.Good (3)`, but the plan neither includes the `fsrs` package in `pyproject.toml` nor provides the closed-form equations for initial stability $S_0(G)$, difficulty update $D'(D, G)$, recall stability $S'_r(S, D, R, G)$, and lapse stability $S'_f(S, D, R)$.
  2. `LearnerNodeState` (Line 277) tracks `consecutive_unassisted_passes` and `status IN ('LOCKED', 'UNLOCKED', 'IN_PROGRESS', 'MASTERED')`, but neither `fsrs_fire.py` nor `perseverance_fsm.py` specifies the exact transition condition to `MASTERED` (e.g., `status` becomes `MASTERED` when `fsm_state` reaches `COMPLETED` via `S0_ACTIVE` with `consecutive_unassisted_passes >= 2` or via `S3_TRANSFER_PROBLEM`), nor the exact `xp_awarded` integer values (`e.g., 10 XP for S0_ACTIVE pass, 15 XP for S3_TRANSFER_PROBLEM perseverance pass, 5 XP for L1 pass, 0 XP for errors/FORMAT_INTERCEPT`).
  3. `select_next_practice_node()` (Line 743) says *"Prioritizes overdue FSRS reviews ... interleaved with unlocked frontier nodes"*, without specifying the deterministic selection order (e.g., select the most overdue `MASTERED` node with $R_v(t) < 0.90$ and $\text{grade}(v) \le G_{\max}$ first; if none are due, select the lowest-grade `IN_PROGRESS` or `UNLOCKED` frontier node in the active strand with the fewest mastered nodes).
* **Rationale & Recommendation:** Write out the exact closed-form FSRS update equations (or pin the `fsrs` package in `pyproject.toml`), the exact `status` promotion rules (`UNLOCKED -> IN_PROGRESS -> MASTERED`), the deterministic tie-breaker in `select_next_practice_node()`, and the XP award table in Files 15–17.

### 🟡 Major 3: Phasing Summary File Numbers (`Files 1–32`) Do Not Match the 26 Numbered Target Headings (`#### 1` – `#### 26`)
* **Reviewer Lens:** `egm-implementation-readiness`, `egm-style`
* **Affected Scope:** [axiom_backend_architecture.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L540-L552) (`Implementation Phasing and Checkpoints`) vs. `Lines 555–818`
* **Discrepancy Description:**
  * Phase 2 (Line 546) specifies `Files 10–14`, but heading `#### 14` is `app/adaptive/placement.py` (which is part of Phase 3; Phase 2 is actually `Items 10–13`).
  * Phase 3 (Line 548) specifies `Files 15–19`, but the adaptive routing modules are `Items 14–17`, while `Items 18–19` are `app/generators/*` (Phase 4).
  * Phase 4 (Line 550) specifies `Files 20–32`, whereas the numbered list ends at `#### 26` because `#### 6`, `#### 18`, `#### 22`, and `#### 25` group multiple files into single items.
  * Additionally, `app/generators/sympy_pool.py` (`#### 13`, Line 701) uses `mpmath` for 50-digit fallback equality checks, so `mpmath>=1.3.0` should be explicitly listed in `pyproject.toml` (Line 562) rather than relied upon as a transitive dependency of SymPy.
* **Rationale & Recommendation:** Update `Implementation Phasing and Checkpoints` (`Lines 544–550`) to reference the exact heading ranges (`Phase 1: Items 1–9`, `Phase 2: Items 10–13`, `Phase 3: Items 14–17`, `Phase 4: Items 18–26`) and add `mpmath>=1.3.0` to `pyproject.toml` (Item 1).

### 🟡 Major 4: SQLite Test Compatibility (`auth.users` FK & PostgreSQL `INTERVAL`) and Teacher Override Auth Contract
* **Reviewer Lens:** `egm-codebase-details`, `egm-implementation-readiness`
* **Affected Scope:** [axiom_backend_architecture.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L601-L608) (`#### 5. app/db/models.py`), [Lines 777–787](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L777-L787) (`#### 22. app/api/teacher.py`), and [Lines 803–812](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L803-L812) (`#### 25. tests/conftest.py`)
* **Discrepancy Description:**
  1. `pyproject.toml` (Line 563) includes `aiosqlite>=0.20.0` so `tests/conftest.py` (Line 803) and `tests/test_api_integration.py` (Line 827) can run against an ephemeral in-memory database. However, Section 3.1 (Line 213) defines `profiles.id UUID PRIMARY KEY REFERENCES auth.users(id)` and Line 305 uses PostgreSQL-specific `DEFAULT (NOW() + INTERVAL '24 hours')`. If `app/db/models.py` declares `ForeignKey("auth.users.id")` or raw PostgreSQL interval DDL, `Base.metadata.create_all()` on `aiosqlite` will fail with `NoReferencedTableError: auth.users` or SQLite syntax errors.
  2. Line 509 states that `PUT /v1/teacher/learners/{id}/grade-override` requires a verified teacher JWT claim, while Section 7 (Line 452) passes `teacher_id: UUID` in the JSON body and defines no auth header/dependency in `app/api/teacher.py`.
* **Rationale & Recommendation:**
  1. Specify in `#### 5. app/db/models.py` that `Profile.id` is mapped as `Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)` (enforcing the `auth.users` FK only in the PostgreSQL Alembic migration when `auth` schema exists) and that timestamps/expirations use Python callables (`default=lambda: datetime.now(timezone.utc) + timedelta(hours=24)`) for cross-dialect compatibility with `aiosqlite`.
  2. Specify the exact teacher verification dependency in `app/api/teacher.py` (e.g., verifying `X-Teacher-Role: teacher` / Bearer JWT claim alongside `teacher_id: UUID`).

---

### 🟢 Nit 1: Mojibake / Double-Encoded UTF-8 Characters Across the Document
* **Reviewer Lens:** `egm-style`
* **Affected Scope:** `Lines 11–60`, `172–203`, `335`, `340`, `462`, `483–484`, `528`, `544–550`, `620`, `625`
* **Discrepancy Description:** Multiple UTF-8 characters are rendered as Windows-1252 mojibake sequences (`â€“` instead of `–`, `â€”` instead of `—`, `â‰ˆ` instead of `≈`, and `â”œâ”€â”€` / `â”‚` / `â””â”€â”€` in the ASCII/box-drawing tree at `Lines 172–203`).
* **Rationale & Recommendation:** Replace all mojibake sequences with clean UTF-8 characters (`–`, `—`, `≈`, `├──`, `│`, `└──`).

### 🟢 Nit 2: Mixed-Case Field Name `allowed_reason_Bank` and Path Parameter Name Drift (`{id}` vs. `{learner_id}`)
* **Reviewer Lens:** `egm-style`, `egm-implementation-readiness`
* **Affected Scope:** [axiom_backend_architecture.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L432) (`allowed_reason_Bank: list[str]`) and `Line 452` (`/v1/teacher/learners/{id}/grade-override`) vs. `Line 203` & `Line 786` (`/v1/teacher/learners/{learner_id}/grade-override`)
* **Discrepancy Description:** `EuclideanProofLinePrompt` uses `allowed_reason_Bank` (capital `B`) instead of snake_case `allowed_reason_bank`, and the endpoint table at Line 452 uses `{id}` whereas Section 2 (Line 203) and File 22 (Line 786) use `{learner_id}`.
* **Rationale & Recommendation:** Rename `allowed_reason_Bank` to `allowed_reason_bank` at Line 432 and standardize the path parameter to `{learner_id}` at Line 452.
