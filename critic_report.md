# Critic Review Report (`FeatureRange`: Lines 1–537)

**Target:** [axiom_backend_architecture.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L1-L537) (`Lines 1–537`)  
**Standard Applied:** [feature-spec-standard.md](file:///C:/Users/Hagan/.gemini/config/plugins/egm/resources/document_standards/feature-spec-standard.md)

---

## Reviewer Status

| Reviewer | Status | Findings Summary |
| :--- | :--- | :--- |
| `egm-design` | `completed` | 0 Blockers, 3 Major, 1 Nit |
| `egm-structural` | `completed` | 0 Blockers, 2 Major, 1 Nit |
| `egm-style` | `completed` | 0 Blockers, 1 Major, 1 Nit |

---

## Traceability Matrix

| Finding ID | Issue Summary | Severity | Reviewer Lens(es) | Affected Lines | Standard / Requirement Mapping |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **F-01** | Unauthenticated trust boundary in `POST /v1/sync/events` allows client-supplied `evaluation_status` / `xp_awarded` spoofing unless re-graded server-side against `active_problem_sessions` | 🟡 Major | `egm-design` | `L106–L110`, `L309–L323`, `L450`, `L465–L470` | Feature Spec Standard: *Risks & Limits (Security Implications)* |
| **F-02** | Missing deterministic ingestion filter for the 206-entry `caps_nodes_10_12.json` file and deterministic `macro_strand` disambiguation rule for shared GET prefixes (`nor`, `pfa`, `ssg`) | 🟡 Major | `egm-design` | `L73`, `L330–L351` | Feature Spec Standard: *Proposed Architecture & Core Principle* |
| **F-03** | Macro-strand enum mismatch (`ALGEBRA_FUNCTIONS` in CUJ 6 vs. canonical `macro_strand` taxonomy) and missing `CHECK` constraint on `learner_strand_overrides.macro_strand` | 🟡 Major | `egm-design`, `egm-structural` | `L119`, `L228–L235`, `L258–L265`, `L343–L350` | Feature Spec Standard: *Proposed Architecture (Data Model Consistency)* |
| **F-04** | Malformed relative file links (`.../../.../../`) throughout `FeatureRange` | 🟡 Major | `egm-structural` | `L73`, `L331`, `L528–L529` | Structural Audit Vector: *Link Compliance Gaps* |
| **F-05** | Widespread UTF-8 / Windows-1252 mojibake corruption (`â€“`, `â€”`, `â‰ˆ`, `â”œâ”€â”€`) across prose, formulas, and ASCII directory tree | 🟡 Major | `egm-style`, `egm-structural` | `L11–L58`, `L81`, `L172–L204`, `L335–L345`, `L462`, `L483–L484`, `L528` | Copy-Editing Standard: *Encoding & Formatting Hygiene* |
| **F-06** | Heading hierarchy violation: `### Additional Resources` and `### Future Improvements` use H3 instead of H2 after a top-level section divider | 🟢 Nit | `egm-structural` | `L524–L536` | Structural Audit Vector: *Header Hierarchy Violations* |
| **F-07** | Mixed-case field typo `allowed_reason_Bank` in `EuclideanProofLinePrompt` Pydantic schema and unspecified `ProcessPoolExecutor` Cold-Start / Recycle behaviour | 🟢 Nit | `egm-style`, `egm-design` | `L432`, `L508` | Copy-Editing & Design Precision |

---

## Prioritized Findings (Blockers -> Major -> Nits)

### [F-01] Offline Sync Endpoint (`POST /v1/sync/events`) Trusts Client-Supplied Grading Fields - Severity: 🟡 Major
* **Reviewer Lens:** `egm-design`
* **Affected Scope:** [axiom_backend_architecture.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L106-L110), [Lines 309–323](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L309-L323), [Line 450](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L450), [Lines 465–470](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L465-L470)
* **Discrepancy Description:** The specification mandates strict server-authoritative grading so that answer keys are never exposed and clients cannot spoof XP or mastery (Goals L59, Non-Goals L65, Alternative B L465–470). However, `fsrs_review_events` (L309–L323) and `POST /v1/sync/events` (`events: list[FSRSReviewEventCreate]`, L450) appear to accept pre-populated `evaluation_status`, `fsrs_rating`, and `xp_awarded` fields directly from the browser's IndexedDB queue. If the browser cannot grade offline (because it has no answer keys) and `POST /v1/sync/events` blindly inserts `FSRSReviewEventCreate` rows to update `learner_node_states` and `total_xp` (CUJ 5, L110), a malicious client can bypass `POST /v1/practice/submit` and post synthetic `CORRECT` events to `/v1/sync/events`.
* **Rationale & Recommendation:** Explicitly specify in Section 3.1 (Table 7), CUJ 5, and Section 7 that IndexedDB queues **ungraded** client submission attempts (`event_id`, `problem_instance_id`, `raw_input`, `reason_code`, `response_time_ms`, `client_timestamp`) when offline, and that `POST /v1/sync/events` replays each queued submission through the server-side `sa_lexer` $\to$ `grader` $\to$ `perseverance_fsm` $\to$ `fsrs_fire` pipeline against the server-stored `active_problem_sessions` record before persisting the resulting `fsrs_review_events` row and awarding XP.

---

### [F-02] Undocumented Deterministic Filtering for 206-Entry FET Node File and Shared GET Strand Prefixes - Severity: 🟡 Major
* **Reviewer Lens:** `egm-design`
* **Affected Scope:** [axiom_backend_architecture.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L73), [Lines 330–351](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L330-L351)
* **Discrepancy Description:** Two data-ingestion ambiguities exist in Section 4:
  1. Line 73 notes that `caps_nodes_10_12.json` contains 206 node entries on disk while `caps_edges_10_12.json` references 152 FET target IDs, and states that `loader.py` will enforce the 152 FET / 605 total node contract (`len(G.nodes) == 605` on L335). However, Section 4.1 does not specify the exact deterministic filter rule `loader.py` uses to select the 152 canonical FET nodes from the 206 entries in `caps_nodes_10_12.json` (e.g., filtering `caps_nodes_10_12.json` to nodes participating in $E_{10\_12} \cup B_{9\_10}$).
  2. In Section 4.2 (L343–L350), GET phase node ID prefixes (`nor`, `pfa`, `ssg`) map to multiple canonical `macro_strand` values (e.g., `pfa` maps to `NUMBERS_ALGEBRA`, `FUNCTIONS_PATTERNS_CALCULUS`, and `TRIGONOMETRY_ANALYTICAL`), but the deterministic classification rule (such as inspecting `topic` / `micro_concept` keywords in `app/curriculum/strands.py`) is not specified.
* **Rationale & Recommendation:** In Section 4.1, specify the exact filter predicate for `caps_nodes_10_12.json` so `len(G.nodes) == 605` is reproducible. In Section 4.2, define the deterministic precedence order or `topic`/`micro_concept` keyword rules in `app/curriculum/strands.py` that map every GET node (`nor`, `pfa`, `ssg`) to a single canonical `macro_strand`.

---

### [F-03] Macro-Strand Identifier Mismatch in CUJ 6 and Missing SQL `CHECK` Constraint on `learner_strand_overrides` - Severity: 🟡 Major
* **Reviewer Lens:** `egm-design`, `egm-structural`
* **Affected Scope:** [axiom_backend_architecture.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L119), [Lines 228–235](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L228-L235), [Lines 258–265](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L258-L265), [Lines 343–L350](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L343-L350)
* **Discrepancy Description:**
  1. In CUJ 6 (L119), the teacher override example uses `ALGEBRA_FUNCTIONS` (`max_grade = 10` for `ALGEBRA_FUNCTIONS`), and uses column name `max_grade` instead of `override_max_grade`. Neither `ALGEBRA_FUNCTIONS` nor `max_grade` exists in the schema: the canonical `macro_strand` for `gr9_pfa_018` $\to$ `gr10_fnc_002` is `FUNCTIONS_PATTERNS_CALCULUS` (L230, L346), and the column in `learner_strand_overrides` is `override_max_grade` (L261).
  2. While `curriculum_nodes.macro_strand` enforces a strict `CHECK (macro_strand IN (...))` constraint (L228–L235), `learner_strand_overrides.macro_strand` (L260) is an unconstrained `TEXT NOT NULL` column, allowing typos like `ALGEBRA_FUNCTIONS` to be written without error and silently ignored by $G_{\max}(L, M)$ lookups.
* **Rationale & Recommendation:** Update CUJ 6 (L119) to reference `override_max_grade = 10` and `macro_strand = 'FUNCTIONS_PATTERNS_CALCULUS'`, and add the identical 6-value `CHECK (macro_strand IN (...))` constraint to `learner_strand_overrides.macro_strand` in Section 3.1 (L260).

---

### [F-04] Broken Relative Path Syntax (`.../../.../../`) in File Links - Severity: 🟡 Major
* **Reviewer Lens:** `egm-structural`
* **Affected Scope:** [axiom_backend_architecture.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L73), [Line 331](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L331), [Lines 528–529](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L528-L529)
* **Discrepancy Description:** All Markdown links to workspace files in `FeatureRange` use the invalid relative path prefix `.../../.../../` (containing triple dots `...` and four parent hops from `docs/designs/axiom_backend_architecture.md`, which is only two directories below the repository root).
* **Rationale & Recommendation:** Replace `.../../.../../` with `../../` (e.g., `[concepts_brief.md](../../concepts_brief.md)` and `[caps_nodes_10_12.json](../../caps_nodes_10_12.json)`) across lines 73, 331, and 528–529 so all Markdown links resolve properly.

---

### [F-05] Widespread UTF-8 Mojibake Corruption Across Prose, Equations, and Directory Tree - Severity: 🟡 Major
* **Reviewer Lens:** `egm-style`, `egm-structural`
* **Affected Scope:** [axiom_backend_architecture.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L11-L58), [Line 81](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L81), [Lines 172–204](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L172-L204), [Lines 335–345](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L335-L345), [Line 462](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L462), [Lines 483–484](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L483-L484), [Line 528](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L528)
* **Discrepancy Description:** Multi-byte UTF-8 punctuation and box-drawing characters were double-encoded as Windows-1252 mojibake throughout the document:
  * En-dashes (`–`) render as `â€“` (e.g., `Grades 4â€“12` on L11, L19, L22, L32, L41, L44–47, L50, L54, L81, L335, L340, L343, L345, L462, L483, L484).
  * Em-dashes (`—`) render as `â€”` (e.g., `notationâ€”decimal` on L13, `strandâ€”never` on L33, `masteredâ€”only` on L35 and L58, `joinsâ€”or` on L462, `[concepts_brief.md] â€”` on L528).
  * Approximate sign (`≈`) renders as `â‰ˆ` on L484 (`elapsed_days â‰ˆ 0`).
  * ASCII directory tree connectors in Section 2 (L172–L204) render as `â”œâ”€â”€`, `â”‚`, and `â””â”€â”€`.
* **Rationale & Recommendation:** Normalize all corrupted sequences in `axiom_backend_architecture.md` back to clean UTF-8 (`–`, `—`, `≈`, `├──`, `│`, `└──`).

---

### [F-06] Inconsistent Heading Level (`H3` Instead of `H2`) for `Additional Resources` and `Future Improvements` - Severity: 🟢 Nit
* **Reviewer Lens:** `egm-structural`
* **Affected Scope:** [axiom_backend_architecture.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L524-L536)
* **Discrepancy Description:** Lines 526 (`### Additional Resources`) and 531 (`### Future Improvements`) are separated from `## Non-Functional Requirements` by a top-level horizontal rule (`L524`), but are formatted as `H3` (`###`) instead of top-level `H2` (`##`) sections. This nests them structurally under `## Non-Functional Requirements`.
* **Rationale & Recommendation:** Promote `### Additional Resources` and `### Future Improvements` to `## Additional Resources` and `## Future Improvements` for structural symmetry with `## Overview`, `## The Problem`, `## Goals`, `## Non-Goals`, `## Open Questions`, `## Critical User Journeys (CUJs)`, `## Technical Plan (Architecture)`, `## Alternatives Considered`, and `## Non-Functional Requirements`.

---

### [F-07] Mixed-Case Field Name Typo (`allowed_reason_Bank`) in `EuclideanProofLinePrompt` - Severity: 🟢 Nit
* **Reviewer Lens:** `egm-style`, `egm-design`
* **Affected Scope:** [axiom_backend_architecture.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md#L432)
* **Discrepancy Description:** In the `EuclideanProofLinePrompt` Pydantic model (L432), the attribute `allowed_reason_Bank: list[str]` capitalizes `Bank`, violating snake_case naming conventions used across all other Python/Pydantic schemas in the specification.
* **Rationale & Recommendation:** Rename `allowed_reason_Bank` to `allowed_reason_bank` on line 432 (and in any downstream implementation references).
