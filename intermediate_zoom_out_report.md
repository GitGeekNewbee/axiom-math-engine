# Stage 8: Intermediate Zoom Out Review Report (`axiom_backend_architecture.md`)

* **Target Document:** [axiom_backend_architecture.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/docs/designs/axiom_backend_architecture.md) (`FeatureRange`: Lines 1–537, `DetailedRange`: Lines 538–834)
* **Standard Applied:** [zoom-out-standard.md](file:///C:/Users/Hagan/.gemini/config/plugins/egm/resources/document_standards/zoom-out-standard.md)
* **Input Stage Reports Evaluated:**
  * Stage 5 (Initial Zoom Out): [zoom_out_report.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/zoom_out_report.md)
  * Stage 6 (Comprehension Test): [comprehension_report.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/comprehension_report.md)
  * Stage 7 (Critic Review): [critic_report.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/critic_report.md)

---

## Executive Summary

Cross-referencing the findings from Stage 6 ([comprehension_report.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/comprehension_report.md)) and Stage 7 ([critic_report.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/critic_report.md)) against the high-altitude simplicity, YAGNI, and altitude-control boundaries established in Stage 5 ([zoom_out_report.md](file:///c:/Users/Hagan/Desktop/axiom-math-engine/zoom_out_report.md)) reveals strong convergence across all three lenses—along with **five cross-cutting architectural guardrails** that must govern how those findings are resolved so that fixing comprehension and critic gaps does not bloat `FeatureRange` (`1..537`) or introduce over-engineering.

---

## Cross-Stage Synthesis & Simplicity Guardrails

### 1. Offline Sync Data Flow & Trust Boundary (`POST /v1/sync/events` vs. `POST /v1/practice/submit`)

* **Severity:** 🔴 Blocker (Convergent across Stage 5 #2 and Stage 7 F-01)
* **Affected Scope:** `Proposed Solution` (line 37), `CUJ 5` (lines 106–111), `Technical Plan §1 Diagram` (lines 129–164), `§3.1 fsrs_review_events` (lines 309–323), `§7 REST API` (lines 449–450), and `Detailed Implementation Plan — File 22` (lines 783–784).
* **Simplicity & Architectural Alignment Rationale:**
  * **Stage 5 (#2)** flagged the contradictory offline data flow: the client has zero answer keys, so it cannot pre-compute `evaluation_status`, `fsrs_rating`, or `xp_awarded` offline, and pushing online events through both `/v1/practice/submit` and `/v1/sync/events` duplicates state mutation.
  * **Stage 7 (F-01)** independently flagged the security consequence: accepting client-supplied `evaluation_status` and `xp_awarded` in `POST /v1/sync/events` creates a spoofing vulnerability.
  * **Guardrail against Over-Engineering:** Do **not** build a separate offline reconciliation engine or dual-pipeline grader. Instead, make `POST /v1/practice/submit` idempotent by `event_id` (`UUIDv7`) and define `POST /v1/sync/events` as a thin chronological batch replay wrapper (`events: list[PracticeSubmitRequest]`) that invokes the **exact same** server-side `submit_practice_attempt()` service function against `active_problem_sessions` for each unacknowledged attempt (`ON CONFLICT (event_id) DO NOTHING`). Client request payloads must contain only raw attempt inputs (`{event_id, problem_instance_id, raw_input, reason_code, response_time_ms, client_timestamp}`), never grading outcomes or XP.

---

### 2. Deterministic `206 -> 152` FET Node Filtering & Startup Connectivity Invariant

* **Severity:** 🔴 Blocker (Convergent across Stage 5 #1, Stage 6 #2, and Stage 7 F-02)
* **Affected Scope:** `Goals` (line 54), `Open Questions` (line 73), `Technical Plan §4.1` (lines 330–338), `Non-Functional Requirements §Rollout` (line 521), and `Detailed Implementation Plan — File 8: app/curriculum/loader.py` (lines 633–636).
* **Simplicity & Architectural Alignment Rationale:**
  * **Stage 6 (#2)** and **Stage 7 (F-02)** noted that the spec wasn't explicit enough for a naive reader on whether filtering by `target_id` in intra-phase edge files could drop root nodes (`in_degree == 0`).
  * Inspection of the actual seed files ([caps_edges_4_6.json](file:///c:/Users/Hagan/Desktop/axiom-math-engine/caps_edges_4_6.json#L1-L10), [caps_edges_7_9.json](file:///c:/Users/Hagan/Desktop/axiom-math-engine/caps_edges_7_9.json#L1-L15), [caps_edges_10_12.json](file:///c:/Users/Hagan/Desktop/axiom-math-engine/caps_edges_10_12.json#L1-L15)) confirms that every intra-phase edge file is a JSON array of `{ "target_id": "...", "prerequisite_ids": [...] }` records containing **one entry per canonical node** (259 in `caps_edges_4_6.json`, 194 in `caps_edges_7_9.json`, and 152 in `caps_edges_10_12.json`, where root nodes simply have `"prerequisite_ids": []`).
  * **Stage 5 (#1)** proved that several Grade 5–12 nodes legitimately introduce new sub-strands with `prerequisite_ids: []` even after merging `bridge_edges_6_7.json` and `bridge_edges_9_10.json` (e.g., `gr5_ssg_003`, `gr5_mea_014`, `gr8_nor_001`, `gr10_ana_004`, `gr12_prb_001`), meaning the `in_degree >= 1 for grade >= 5` check will crash startup.
  * **Guardrail against Over-Engineering:**
    1. Resolve Stage 6 #2 and Stage 7 F-02 with a single sentence in §4.1 and File 8: each intra-phase edge file (`caps_edges_4_6.json`, `caps_edges_7_9.json`, `caps_edges_10_12.json`) enumerates every canonical node in that phase as a `target_id` key (`259 + 194 + 152 = 605`, with root nodes having `prerequisite_ids: []`), so `loader.py` filters `caps_nodes_*.json` by `node["id"] in canonical_target_ids`—selecting the exact 152 FET nodes from the 206 entries in `caps_nodes_10_12.json` in one set-membership check.
    2. Resolve Stage 5 #1 by replacing the broken `G.in_degree(v) >= 1 for grade >= 5` check with a non-isolated node invariant (`G.in_degree(v) + G.out_degree(v) >= 1` for all 605 nodes, plus non-empty cross-phase bridge connectivity across `bridge_edges_6_7.json` and `bridge_edges_9_10.json`), and allow root nodes (`in_degree == 0`) with $\text{grade}(v) \le G_{\max}(L, M_v)$ to unlock in `router.py`.

---

### 3. Macro-Strand Classification & Topic Code Legend (`GET` vs. `FET`)

* **Severity:** 🟡 Major (Convergent across Stage 5 #4, Stage 6 #5 & #7, and Stage 7 F-02 & F-03)
* **Affected Scope:** `CUJ 6` (lines 114–119), `Technical Plan §3.1` (line 260), `§4.2` (lines 340–351), and `Detailed Implementation Plan — File 7: app/curriculum/strands.py` (lines 618–627).
* **Simplicity & Architectural Alignment Rationale:**
  * **Stage 5 (#4)** identified the contradiction between Section 4.2 (which claimed GET `ssg` and `pfa` nodes map to `TRIGONOMETRY_ANALYTICAL`) and File 7 (which mapped zero GET nodes to `TRIGONOMETRY_ANALYTICAL`).
  * **Stage 6 (#5, #7)** and **Stage 7 (F-02, F-03)** flagged the undefined `GET`/`FET` acronyms, undefined 15 three-letter topic prefixes (`nor`, `pfa`, `ssg`, etc.), ambiguous `nor`/`pfa`/`ssg` splitting rules, the `ALGEBRA_FUNCTIONS` / `max_grade` mismatch in CUJ 6, and the missing `CHECK` constraint on `learner_strand_overrides.macro_strand`.
  * **Guardrail against Altitude Drops:**
    1. In **Section 4.2** (`FeatureRange`), expand `GET` (*General Education and Training*, Grades 4–9) and `FET` (*Further Education and Training*, Grades 10–12), include the concise 15-code topic prefix legend in the Section 4.2 table, and reconcile `TRIGONOMETRY_ANALYTICAL` cleanly: either declare `TRIGONOMETRY_ANALYTICAL` an FET-phase strand (`trg`, `ana` in Grades 10–12 whose GET prerequisites reside in `EUCLIDEAN_GEOMETRY_MEASUREMENT` and `FUNCTIONS_PATTERNS_CALCULUS`) or state the single deterministic keyword rule in File 7 so §4.2 and File 7 match 100%.
    2. Keep the exact keyword tuples (`FINANCE` keywords on `nor`, function/pattern keywords on `pfa`) in **File 7 (`app/curriculum/strands.py`)** in `DetailedRange` (`538..834`) rather than cluttering `FeatureRange` with regexes.
    3. Fix CUJ 6 to use `override_max_grade = 10` and `FUNCTIONS_PATTERNS_CALCULUS` (and add the `CHECK` constraint on `learner_strand_overrides.macro_strand`).

---

### 4. FSRS v5 Specification & Placement Initial State (`last_reviewed_at`) Without Reinventing Libraries

* **Severity:** 🟡 Major (Convergent across Stage 5 #6 and Stage 6 #3)
* **Affected Scope:** `Technical Plan §5.2` (line 371), `§5.3` (lines 373–388), `Detailed Implementation Plan — File 1: pyproject.toml` (line 562), and `File 15: app/adaptive/fsrs_fire.py` (lines 715–723).
* **Simplicity & Architectural Alignment Rationale:**
  * **Stage 6 (#3)** noted that `S_FSRS_Good(S_u, D_u, \Delta t_u)` and `apply_explicit_fsrs_review` are referenced without either listing the 19 FSRS v5 weights/equations or declaring the `fsrs` package in `pyproject.toml`, and noted that leaving `last_reviewed_at = NULL` after placement would permanently block the 24-hour FIRe gate (`(review_time - u.last_reviewed_at) >= timedelta(hours=24)`).
  * **Stage 5 (#6)** warned against reinventing FSRS scheduling math from scratch when the official `fsrs` PyPI library exists, or else requiring compact, explicit formulas in `DetailedRange`.
  * **Guardrail against Altitude Drops:**
    1. Do **not** dump 19 floating-point FSRS weight constants and multi-line piecewise update equations into `FeatureRange` (§5.3). Instead, either add the standard `fsrs` package to `pyproject.toml` (leveraging existing ecosystem library per Zoom-Out §4) **or** keep §5.3 high-level (defining only the 24-hour FIRe credit buffer gate and damped stability multiplier $\alpha = 0.35$) and state the compact default FSRS stability/difficulty update equations in **File 15 (`app/adaptive/fsrs_fire.py`)** inside `DetailedRange`.
    2. In §5.2 (line 371), add the 4-word clarification that placement-mastered nodes initialize `last_reviewed_at = NOW()` (the placement completion timestamp) and `next_due_at = NOW() + INTERVAL '14 days'`, ensuring the 24-hour FIRe gate works seamlessly without extra conditional branches.

---

### 5. Cognitive Level Taxonomy (`L1..L4`) & Perseverance FSM Boundary

* **Severity:** 🟡 Major (Interaction between Stage 6 #4 and Stage 5 Simplicity / Anti-Weeds)
* **Affected Scope:** `Technical Plan §5.4` (lines 389–405) and `Detailed Implementation Plan — File 16 & File 17` (lines 724–744).
* **Simplicity & Architectural Alignment Rationale:**
  * **Stage 6 (#4)** pointed out that the 4-level CAPS cognitive taxonomy (`1 = L1_KNOWLEDGE`, `2 = L2_ROUTINE`, `3 = L3_COMPLEX`, `4 = L4_PROBLEM_SOLVING`) is never defined in one place, and asked how initial cognitive levels are chosen and how `L1` and `L4` behave in the FSM.
  * **Guardrail against Over-Engineering:** Do **not** expand the 11-row Perseverance FSM into a 44-state cross-product machine across `L1..L4`. Keep the FSM simple and deterministic by stating two concise rules in §5.4:
    1. Define the 4 CAPS cognitive levels once (`1: L1_KNOWLEDGE`, `2: L2_ROUTINE`, `3: L3_COMPLEX`, `4: L4_PROBLEM_SOLVING`).
    2. Specify that standard adaptive practice (`GET /v1/practice/next`) always initiates new problems at `L2_ROUTINE` (if `consecutive_unassisted_passes == 0`) or `L3_COMPLEX` (if `consecutive_unassisted_passes >= 1`) in state `S0_ACTIVE`. `L1_KNOWLEDGE` is entered exclusively via the `S4_DOWNGRADE_L1` scaffolding state on the same node, while `L4_PROBLEM_SOLVING` is reserved for optional challenge/mock-exam items (where it follows the exact same `L >= L2` transitions in the table).

---

### 6. Preserving Stage 5 High-Altitude Simplifications During Final Consolidation

To ensure Stage 5's architectural and altitude findings are not lost when applying Stage 6 and Stage 7 edits, the consolidated revision must also include:

1. **Placement Session Persistence (Stage 5 #3 — Major):** Persist multi-strand diagnostic state (`placement_sessions` table or JSONB state column storing `session_id`, `learner_id`, `node_priors`, `questions_asked`, `active_node_id`, `expected_option_id`) so `POST /v1/placement/answer` is stateless across FastAPI workers.
2. **Simplify Symbolic Equivalence Pool & Safe AST Parsing (Stage 5 #5 & #6, Stage 7 F-07 — Major):**
   * In `app/notation/sa_lexer.py` (File 10), use Python's `ast.parse(..., mode="eval")` node-whitelisted visitor constructing SymPy expressions with `evaluate=False` (preserving un-simplified structure for Stage 2 `ast_forms.py` without writing a custom recursive-descent parser).
   * In `app/generators/sympy_pool.py` (File 13), drop the speculative 3rd-tier 50-digit `mpmath` fallback and fix the `x**(99**99)` test description in File 25 (line 809) so it tests Stage 1's `|exponent| <= 20` guard, while using a clean timeout worker helper for `sympy.simplify(u - t) == 0`.
3. **Altitude Control in `FeatureRange` vs. `DetailedRange` (Stage 5 #7 & #8 — Nit):**
   * Replace the 118-line raw SQL DDL block in §3.1, regex literals in §6.1, and Pydantic snippet in §6.3 of `FeatureRange` (`1..537`) with high-level schema/component summaries, keeping concrete DDL, regexes, and Pydantic class definitions in `DetailedRange` (`538..834`).
   * Clarify the two-tier generator lookup in File 18 (`node_id` overrides for flagship CUJ nodes + parametric `(macro_strand, assessment_modality, grade)` family fallback generators for all 605 nodes).
4. **Structural & Encoding Hygiene (Stage 6 #1, #6, #8 & Stage 7 F-04, F-05, F-06, F-07):**
   * Fix all malformed `.../../.../../` links to `../../`.
   * Clean all UTF-8 / Windows-1252 mojibake sequences (`â€“` $\to$ `–`, `â€”` $\to$ `—`, `â‰ˆ` $\to$ `≈`, `â”œâ”€â”€` $\to$ `├──`).
   * Align the Phase 1–4 file numbering in lines 544–550 with the actual `#### 1.`–`#### 26.` headings, promote `## Additional Resources` and `## Future Improvements` to `H2`, expand `EGM` on first mention, and fix `allowed_reason_Bank` $\to$ `allowed_reason_bank`.
