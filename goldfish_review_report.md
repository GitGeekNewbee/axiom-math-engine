# Goldfish Annotated Review Report

* **Status:** resolved
* **Target:** [docs/designs/axiom_backend_architecture.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md) (`full file: 1..834`)
* **Source Report:** [consolidated_review_report.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/consolidated_review_report.md)

---

## Prioritized Findings & AI Suggestions

### [Issue C-01] [`egm-codebase-details` / `egm-comprehension` / `egm-design`] - Severity: High (🔴 Blocker)
* **Affected Scope:** [Lines 73, 330-338, 628-638](docs/designs/axiom_backend_architecture.md#L330-L338) (`Open Questions`, `§4.1`, `Item 8: app/curriculum/loader.py`)
* **Discrepancy Description:** `caps_nodes_10_12.json` on disk contains 206 objects while `caps_edges_10_12.json` defines 152 `target_id`s, and `gr11_fin_005` in `caps_edges_10_12.json` is missing from `caps_nodes_10_12.json`. Additionally, the document did not explain that `caps_edges_*.json` enumerates all 605 canonical nodes (including Grade 4 roots with `prerequisite_ids: []`) as `target_id` keys.
* **Rationale:** Without an explicit explanation of the `caps_edges_*.json` structure and a deterministic fallback record for `gr11_fin_005`, `load_and_validate_seed_files()` will yield 604 nodes and fail with `CurriculumIntegrityError`.
* ***AI Suggestion:*** `PROPOSE FIX`
* ***Justification:*** Explicitly document that the 3 intra-phase edge files enumerate all 605 canonical node IDs as `target_id` keys (`259 + 194 + 152 = 605`, with root nodes having `prerequisite_ids: []`), and specify the exact fallback `NodeRecord` for `gr11_fin_005` in `app/curriculum/loader.py`.
* ***Proposed Edit:***
    * Location: `Open Questions`, `§4.1`, and `#### 8. app/curriculum/loader.py`
    * Change: Define the canonical `target_id` set-membership filter and the exact fallback metadata for `gr11_fin_005`.

---

### [Issue C-02] [`egm-zoom-out` / `egm-codebase-details` / `egm-implementation-readiness`] - Severity: High (🔴 Blocker)
* **Affected Scope:** [Lines 54, 338, 521, 635-636](docs/designs/axiom_backend_architecture.md#L338) (`Goals`, `§4.1`, `Item 8: app/curriculum/loader.py`)
* **Discrepancy Description:** Five Grade 5–12 nodes in the workspace edge files (`gr5_ssg_003`, `gr5_mea_014`, `gr8_nor_001`, `gr10_ana_004`, `gr12_prb_001`) have `prerequisite_ids: []` even after merging `bridge_edges_6_7.json` and `bridge_edges_9_10.json`, causing the unconditional `G.in_degree(node_id) >= 1 for grade >= 5` startup assertion to crash.
* **Rationale:** Startup validation must succeed against the repository's CAPS seed files while preserving continuous prerequisite routing.
* ***AI Suggestion:*** `PROPOSE FIX`
* ***Justification:*** Inject the 5 canonical prerequisite edges (`gr4_ssg_002 -> gr5_ssg_003`, `gr4_mea_008 -> gr5_mea_014`, `gr7_nor_018 -> gr8_nor_001`, `gr9_pfa_016 -> gr10_ana_004`, `gr11_prb_001 -> gr12_prb_001`) during set-union edge normalization in `app/curriculum/loader.py` so all Grade 5–12 nodes satisfy `in_degree >= 1`.
* ***Proposed Edit:***
    * Location: `§4.1` and `#### 8. app/curriculum/loader.py`
    * Change: Specify `CANONICAL_SUPPLEMENTAL_EDGES` injected during set-union normalization so all 605 nodes form a connected progression with `in_degree >= 1` for every Grade 5–12 node.

---

### [Issue C-03] [`egm-zoom-out` / `egm-design`] - Severity: High (🔴 Blocker)
* **Affected Scope:** [Lines 37, 106-111, 129-164, 449-450, 783-784](docs/designs/axiom_backend_architecture.md#L106-L111) (`Proposed Solution`, `CUJ 5`, `§1`, `§3.1`, `§7`, `Item 22: app/api/sync.py`)
* **Discrepancy Description:** Because answer keys never leave the server, the browser cannot compute `evaluation_status`, `fsrs_rating`, or `xp_awarded` offline, and accepting pre-populated `FSRSReviewEventCreate` payloads in `POST /v1/sync/events` allows client spoofing and duplicates `POST /v1/practice/submit`.
* **Rationale:** Offline sync must preserve server-authoritative grading and a single minimalist data flow.
* ***AI Suggestion:*** `PROPOSE FIX`
* ***Justification:*** Specify that IndexedDB queues raw unacknowledged submission payloads (`PracticeSubmitRequest` with `UUIDv7` `event_id` and `client_timestamp`) when offline, and that `POST /v1/sync/events` replays each queued submission through the exact same idempotent server-side grading service (`submit_practice_attempt`) against `active_problem_sessions` (`ON CONFLICT (event_id) DO NOTHING`).
* ***Proposed Edit:***
    * Location: `Proposed Solution`, `CUJ 5`, `§1 Diagram`, `§3.1`, `§7`, and `#### 22. app/api/sync.py`
    * Change: Replace client-supplied `FSRSReviewEventCreate` in `POST /v1/sync/events` with `events: list[PracticeSubmitRequest]` replayed through the idempotent server-side grading pipeline.

---

### [Issue C-04] [`egm-zoom-out` / `egm-implementation-readiness`] - Severity: High (🔴 Blocker)
* **Affected Scope:** [Lines 208-326, 363-372, 446-447, 601-616, 703-712, 777-782](docs/designs/axiom_backend_architecture.md#L363-L372) (`§3.1`, `§5.2`, `§7`, `Items 5, 6, 14, 22`)
* **Discrepancy Description:** Multi-strand placement (`POST /v1/placement/session` and `POST /v1/placement/answer`) requires stateful persistence of `session_id`, `node_priors`, `questions_asked`, and the server-only `current_correct_option_id` across 18–24 HTTP requests, which was missing from the relational schema.
* **Rationale:** Stateless FastAPI workers require database persistence for active placement sessions.
* ***AI Suggestion:*** `PROPOSE FIX`
* ***Justification:*** Add the `placement_sessions` table (Table 8) to the schema summary in §3.1 and the full DDL/ORM specification in Items 5, 6, 14, and 22.
* ***Proposed Edit:***
    * Location: `§3.1`, `#### 5. app/db/models.py`, `#### 6. alembic`, `#### 14. app/adaptive/placement.py`, and `#### 22. app/api/placement.py`
    * Change: Add `PlacementSession` (`placement_sessions`) storing `session_id`, `learner_id`, `status`, `questions_asked`, `node_priors`, `current_pivot_node_id`, `current_question_payload`, `current_correct_option_id`, and `created_at`.

---

### [Issue C-05] [`egm-comprehension` / `egm-structural` / `egm-codebase-details`] - Severity: High (🔴 Blocker)
* **Affected Scope:** [Lines 73, 331, 528-529, 557-818](docs/designs/axiom_backend_architecture.md#L557-L818) (`File Links` and `Target Files to Create/Modify`)
* **Discrepancy Description:** Markdown file links use malformed `.../../.../../` syntax, and the 26 target file headings in `DetailedRange` prefix repository paths with `../../` (`#### 1. ../../pyproject.toml`).
* **Rationale:** Links must resolve cleanly and target file headers must match repository-root paths (`pyproject.toml`, `app/...`).
* ***AI Suggestion:*** `PROPOSE FIX`
* ***Justification:*** Replace all `.../../.../../` links with `../../` (from `docs/designs/axiom_backend_architecture.md` to root) and normalize all 26 target file headings to repository-root paths.
* ***Proposed Edit:***
    * Location: `L73`, `L331`, `L528–L529`, and `#### 1.` through `#### 26.`
    * Change: Use `../../<file>` for Markdown links to root files and repository-root paths (`pyproject.toml`, `app/...`) for all 26 target file headings.

---

### [Issue C-06] [`egm-zoom-out` / `egm-comprehension` / `egm-design` / `egm-implementation-readiness`] - Severity: Medium (🟡 Major)
* **Affected Scope:** [Lines 114-119, 258-265, 340-351, 617-627](docs/designs/axiom_backend_architecture.md#L340-L351) (`CUJ 6`, `§3.1`, `§4.2`, `Item 7: app/curriculum/strands.py`)
* **Discrepancy Description:** `GET` and `FET` acronyms and the 15 three-letter topic codes lack a legend; Section 4.2 and `strands.py` disagree on whether GET nodes map to `TRIGONOMETRY_ANALYTICAL`; keyword rules for `nor`/`pfa` and `CONCEPTUAL_MC` are incomplete; CUJ 6 uses `max_grade` and `ALGEBRA_FUNCTIONS` instead of `override_max_grade` and `FUNCTIONS_PATTERNS_CALCULUS`; and `learner_strand_overrides.macro_strand` lacks a `CHECK` constraint.
* **Rationale:** Eliminates classification ambiguity and aligns CUJ 6 and the database schema with the 6 canonical macro-strands.
* ***AI Suggestion:*** `PROPOSE FIX`
* ***Justification:*** Expand `GET` and `FET` on first mention, add the 15-code topic legend in §4.2, align §4.2 and `strands.py` with exact deterministic keyword/node-ID rules for all 6 strands and 5 modalities, update CUJ 6 to use `override_max_grade = 10` and `FUNCTIONS_PATTERNS_CALCULUS`, and add the 6-value `CHECK` constraint on `learner_strand_overrides.macro_strand`.
* ***Proposed Edit:***
    * Location: `Overview`, `CUJ 6`, `§3.1`, `§4.2`, and `#### 7. app/curriculum/strands.py`
    * Change: Add topic code legend, reconcile `TRIGONOMETRY_ANALYTICAL` and exact classification rules in `strands.py`, fix CUJ 6 identifiers, and add the `macro_strand` `CHECK` constraint.

---

### [Issue C-07] [`egm-zoom-out` / `egm-comprehension` / `egm-implementation-readiness`] - Severity: Medium (🟡 Major)
* **Affected Scope:** [Lines 371, 373-388, 562, 713-723](docs/designs/axiom_backend_architecture.md#L371-L388) (`§5.2`, `§5.3`, `Item 1: pyproject.toml`, `Item 15: app/adaptive/fsrs_fire.py`)
* **Discrepancy Description:** Placement-seeded `MASTERED` nodes did not specify initializing `last_reviewed_at = NOW()` (which is required by the 24-hour FIRe gate), and `fsrs_fire.py` omitted the closed-form FSRS v5 update equations.
* **Rationale:** Prevents placement-mastered ancestors from being permanently blocked at the 24-hour FIRe gate and ensures deterministic FSRS scheduling.
* ***AI Suggestion:*** `PROPOSE FIX`
* ***Justification:*** Initialize `last_reviewed_at = NOW()` and `next_due_at = NOW() + 14 days` on placement-mastered nodes, and specify the closed-form FSRS v5 difficulty/stability update equations in `#### 15. app/adaptive/fsrs_fire.py`.
* ***Proposed Edit:***
    * Location: `§5.2`, `#### 14. app/adaptive/placement.py`, and `#### 15. app/adaptive/fsrs_fire.py`
    * Change: Set `last_reviewed_at = NOW()` on placement completion and write out the closed-form FSRS v5 equations in `app/adaptive/fsrs_fire.py`.

---

### [Issue C-08] [`egm-comprehension` / `egm-implementation-readiness`] - Severity: Medium (🟡 Major)
* **Affected Scope:** [Lines 23, 58, 85-90, 277, 389-405, 724-744](docs/designs/axiom_backend_architecture.md#L389-L405) (`§5.4`, `Item 16: perseverance_fsm.py`, `Item 17: router.py`)
* **Discrepancy Description:** The 4-level CAPS cognitive taxonomy (`1=L1_KNOWLEDGE..4=L4_PROBLEM_SOLVING`), initial problem cognitive level selection, `status = 'MASTERED'` promotion condition, router tie-breaking between overdue FSRS reviews and frontier nodes, and XP award constants were not explicitly defined.
* **Rationale:** Required by the Zero-Decision Rule for `perseverance_fsm.py` and `router.py`.
* ***AI Suggestion:*** `PROPOSE FIX`
* ***Justification:*** Define the 4 CAPS cognitive levels and initial level rule (`L2` when `consecutive_unassisted_passes == 0`, `L3` when `>= 1`) in §5.4, and specify the exact `MASTERED` promotion threshold, XP award table (`10`, `15`, `5`, `0`), and router tie-breaker in Items 16 and 17.
* ***Proposed Edit:***
    * Location: `§5.4`, `#### 16. app/adaptive/perseverance_fsm.py`, and `#### 17. app/adaptive/router.py`
    * Change: Add explicit CAPS cognitive taxonomy, `MASTERED` transition rules, XP constants, and router selection priority.

---

### [Issue C-09] [`egm-zoom-out` / `egm-implementation-readiness`] - Severity: Medium (🟡 Major)
* **Affected Scope:** [Lines 414-424, 507-508, 669, 693-702, 809](docs/designs/axiom_backend_architecture.md#L669-L702) (`§6.1–6.2`, `Item 10: sa_lexer.py`, `Item 13: sympy_pool.py`, `Item 25: tests`)
* **Discrepancy Description:** `sa_lexer.py` proposed a custom recursive-descent parser instead of using `ast.parse(..., mode="eval")` with `evaluate=False`; `sympy_pool.py` included a speculative 3rd-tier 50-digit `mpmath` fallback; and `test_sa_notation_and_grading.py` used `x**(99**99)` to test `sympy_pool.py` timeout even though Stage 1 blocks `|exponent| > 20`.
* **Rationale:** Leveraging `ast.parse(..., mode="eval")` with `evaluate=False` preserves un-simplified AST forms cleanly without reinventing a parser, and aligns the test suite with Stage 1 and Stage 2 boundaries.
* ***AI Suggestion:*** `PROPOSE FIX`
* ***Justification:*** Specify `ast.parse(..., mode="eval")` node-whitelisted AST construction with `evaluate=False` in `sa_lexer.py`, remove the speculative 3rd-tier `mpmath` fallback in `sympy_pool.py`, and update `test_sa_notation_and_grading.py` to test `x**(99**99)` against Stage 1's `|exponent| <= 20` guard and test worker timeout recovery on an expression within Stage 1 bounds.
* ***Proposed Edit:***
    * Location: `§6.1–6.2`, `#### 10. app/notation/sa_lexer.py`, `#### 13. app/generators/sympy_pool.py`, and `#### 25. tests/test_sa_notation_and_grading.py`
    * Change: Update parser specification, simplify `sympy_pool.py`, and align the test case description.

---

### [Issue C-10] [`egm-codebase-details` / `egm-implementation-readiness`] - Severity: Medium (🟡 Major)
* **Affected Scope:** [Lines 213, 305, 452, 509, 601-608, 786, 803-812](docs/designs/axiom_backend_architecture.md#L601-L608) (`Item 5: app/db/models.py`, `Item 22: app/api/teacher.py`, `Item 25: tests/conftest.py`)
* **Discrepancy Description:** Cross-schema `ForeignKey("auth.users.id")` and raw PostgreSQL `INTERVAL` defaults break `Base.metadata.create_all()` on in-memory `aiosqlite`, and `app/api/teacher.py` did not specify the teacher JWT verification dependency.
* **Rationale:** Ensures `pytest` integration tests run cleanly on `aiosqlite` and enforces teacher authorization on grade-ceiling overrides.
* ***AI Suggestion:*** `PROPOSE FIX`
* ***Justification:*** Isolate the `auth.users(id)` FK to the PostgreSQL Alembic migration, use Python UTC callable defaults on ORM timestamp columns, and define `require_teacher_role` in `app/api/teacher.py`.
* ***Proposed Edit:***
    * Location: `§7`, `#### 5. app/db/models.py`, and `#### 22. app/api/teacher.py`
    * Change: Specify cross-dialect ORM mappings for `aiosqlite` and the `require_teacher_role` Bearer JWT dependency.

---

### [Issue C-11] [`egm-style` / `egm-structural`] - Severity: Medium (🟡 Major)
* **Affected Scope:** [Lines 11-58, 81, 172-204, 335-345, 462, 483-484, 528, 544-550, 620-625](docs/designs/axiom_backend_architecture.md#L11-L58)
* **Discrepancy Description:** Multi-byte UTF-8 punctuation (`–`, `—`, `≈`) and ASCII directory tree box-drawing characters (`├──`, `│`, `└──`) were corrupted into Windows-1252 mojibake (`â€“`, `â€”`, `â‰ˆ`, `â”œâ”€â”€`).
* **Rationale:** Restores clean UTF-8 encoding across the entire specification.
* ***AI Suggestion:*** `PROPOSE FIX`
* ***Justification:*** Replace every mojibake sequence with its proper UTF-8 character.
* ***Proposed Edit:***
    * Location: Full document (`1..834`)
    * Change: Normalize all `â€“`, `â€”`, `â‰ˆ`, `â”œâ”€â”€`, `â”‚`, `â””â”€â”€` sequences to clean UTF-8.

---

### [Issue C-12] [`egm-comprehension` / `egm-implementation-readiness` / `egm-style`] - Severity: Low (🟢 Nit)
* **Affected Scope:** [Lines 544-550](docs/designs/axiom_backend_architecture.md#L544-L550) (`Implementation Phasing and Checkpoints`)
* **Discrepancy Description:** Phase summary lines reference `Files 1–9`, `Files 10–14`, `Files 15–19`, and `Files 20–32`, whereas the numbered headings under `Target Files to Create/Modify` run from `#### 1.` to `#### 26.`.
* **Rationale:** Aligns phase summary references with the actual numbered headings (`Items 1–9`, `Items 10–13`, `Items 14–17`, `Items 18–26`).
* ***AI Suggestion:*** `PROPOSE FIX`
* ***Justification:*** Update the item ranges in `Implementation Phasing and Checkpoints` to match headings `1–26`.
* ***Proposed Edit:***
    * Location: `Lines 544–550`
    * Change: Reference `Items 1–9`, `Items 10–13`, `Items 14–17`, and `Items 18–26`.

---

### [Issue C-13] [`egm-zoom-out`] - Severity: Low (🟢 Nit)
* **Affected Scope:** [Lines 208-326, 410-440, 745-776](docs/designs/axiom_backend_architecture.md#L208-L326) (`§3.1`, `§6.1–6.3`, `Items 5, 6, 18`)
* **Discrepancy Description:** `FeatureRange` (`1..537`) embedded 118 lines of raw SQL DDL (`§3.1`), regex literals (`§6.1`), and Pydantic class code (`§6.3`), and Item 18 needed an explicit two-tier generator lookup contract (`node_id` override $\to$ `(macro_strand, assessment_modality, grade)` family fallback).
* **Rationale:** Maintains proper architectural altitude in `FeatureRange` while preserving 100% of the concrete DDL, regex, and Pydantic details in `DetailedRange`.
* ***AI Suggestion:*** `PROPOSE FIX`
* ***Justification:*** Present the 8-table relational schema as a concise architectural summary table in §3.1 (`FeatureRange`) and move the full SQL DDL into Item 5 / Item 6 in `DetailedRange`, keep §6.1 and §6.3 at the contract level while keeping regexes/Pydantic schemas in Items 10 and 18, and document the two-tier generator resolution in Item 18.
* ***Proposed Edit:***
    * Location: `§3.1`, `§6.1`, `§6.3`, `#### 5. app/db/models.py`, `#### 6. alembic`, and `#### 18. app/generators/base.py & registry.py`
    * Change: Summarize the 8 tables in `§3.1`, place the full SQL DDL in `#### 6.`, and specify two-tier generator resolution in `#### 18.`.

---

### [Issue C-14] [`egm-comprehension` / `egm-structural` / `egm-style`] - Severity: Low (🟢 Nit)
* **Affected Scope:** [Lines 203, 432, 452, 526-536, 786, 833](docs/designs/axiom_backend_architecture.md#L432-L536)
* **Discrepancy Description:** `allowed_reason_Bank` has a capital `B`; `/v1/teacher/learners/{id}/grade-override` uses `{id}` instead of `{learner_id}`; `### Additional Resources` and `### Future Improvements` use `H3` instead of `H2`; and `EGM` is unexpanded.
* **Rationale:** Ensures consistent naming, heading hierarchy, and self-contained prose.
* ***AI Suggestion:*** `PROPOSE FIX`
* ***Justification:*** Rename `allowed_reason_Bank` to `allowed_reason_bank`, standardize `{learner_id}`, promote `## Additional Resources` and `## Future Improvements` to `H2`, and expand `EGM` (*Elephant-Goldfish Model*).
* ***Proposed Edit:***
    * Location: `L432`, `L452`, `L526–L536`, `L833`
    * Change: Apply all 4 formatting and naming fixes.
