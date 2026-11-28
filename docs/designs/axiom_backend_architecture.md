# Axiom Adaptive Mathematics Engine Backend

*   **Author:** GitGeekNewbee
*   **Status:** Approved
*   **Date:** 2026-11-01

--------------------------------------------------------------------------------

## Overview

Axiom is an adaptive mathematics learning backend for South African school learners in Grades 4 through 12, aligned with the Department of Basic Education (DBE) Curriculum and Assessment Policy Statement (CAPS). Built with Python and FastAPI, Axiom models the Grades 4–12 CAPS curriculum across the General Education and Training (GET, Grades 4–9) and Further Education and Training (FET, Grades 10–12) schooling bands as a continuous 605-node directed acyclic graph (DAG) stored in Supabase PostgreSQL and loaded into a process-wide `NetworkX` graph at server startup (`259` Intermediate Phase nodes in Grades 4–6, `194` Senior Phase nodes in Grades 7–9, and `152` FET Phase nodes in Grades 10–12).

To route learners across 9 years of mathematics without overwhelming older students with elementary reviews or pushing younger students beyond their school grade without authorization, Axiom combines the Free Spaced Repetition Scheduler (FSRS) with Fractional Implicit Repetition (FIRe), multi-strand diagnostic placement testing, and an Enrolled Grade Ceiling per curriculum strand. Questions are generated procedurally at runtime using SymPy for algebraic and numeric micro-concepts and parameterized JSON payloads for visual geometry, functions, and data-handling topics rendered by a Next.js client. All prompts, worked solutions, and graded inputs enforce South African mathematical notation—decimal commas (`3,14`), space thousand separators (`10 000`), semicolon coordinate/interval delimiters (`(2,5; -1,25)`), and single-line Euclidean geometry proof statements paired with their bracketed CAPS reason on the exact same line.

## The Problem

### Current Practice and Its Limits

South African learners in Grades 4–12 face compounding prerequisite deficits across sequential mathematical strands. Because mathematics is hierarchical, an unaddressed gap in Grade 7 fraction operations (`gr7_nor_021`) or Grade 9 factorisation (`gr9_pfa_009`) blocks a Grade 11 learner from mastering algebraic fractions (`gr10_alg_011`) or quadratic inequalities (`gr11_alg_005`). Existing tools fail South African learners in five ways:

1.  **Static, Grade-Locked Content:** Fixed digital textbooks and past-paper banks group exercises by school grade rather than prerequisite mastery. When a Grade 10 learner fails a trigonometry or algebra problem, static platforms cannot diagnose whether the failure stems from the Grade 10 concept itself or a missing Grade 8 prerequisite, nor can they dynamically route the learner to repair that foundation.
2.  **Review Overload in Standard Spaced Repetition:** Flashcard schedulers (such as vanilla Anki or uncoupled FSRS) schedule every mastered topic independently. A Grade 11 student who has mastered 350 micro-concepts from Grades 4–10 accumulates dozens of expired elementary review items every day, even when their daily Grade 11 practice already exercises those foundational skills implicitly.
3.  **Premature Regression vs. Unassisted Frustration:** Adaptive platforms that immediately drop a learner to an easier skill after a single error on a medium-order thinking problem (`L2_ROUTINE` or `L3_COMPLEX`) penalize minor calculation slips and undermine mathematical perseverance. Conversely, platforms that only mark answers "wrong" without structured scaffolding leave struggling learners stuck.
4.  **Anglo-Centric Mathematical Formatting:** International math engines (such as Khan Academy or IXL) enforce Anglo-American formatting: decimal points (`3.14`), comma thousand separators (`10,000`), comma-separated coordinate pairs (`(2.5, -1.25)`), and two-column or multi-line geometry proofs. In South African CAPS classrooms and national matric examinations, decimal commas (`3,14`), space thousand separators (`10 000`), semicolon coordinate delimiters (`(2,5; -1,25)`), and single-line statement-plus-reason geometry proofs are mandatory.
5.  **Client-Side Answer Exposure and Unreliable Connectivity:** Platforms that ship plaintext or hashed answer keys to the browser for offline grading allow students to inspect solutions in browser DevTools, while platforms that require constant low-latency database round-trips for every telemetry event lose submission attempts during South African mobile network drops or load-shedding transitions.

### Proposed Solution

Axiom solves these problems through seven integrated mechanisms:

*   **In-Memory 605-Node CAPS Knowledge Graph:** Consolidates the 605 CAPS nodes and their intra-phase and cross-phase bridge edges in Supabase PostgreSQL and loads the entire validated DAG into FastAPI memory via `NetworkX` (`< 500 KB`), enabling sub-millisecond ancestor/descendant traversals without running a separate graph database.
*   **Multi-Strand DAG-Bisection Placement:** Partitions the curriculum DAG into six independent topic strands (`NUMBERS_ALGEBRA`, `FUNCTIONS_PATTERNS_CALCULUS`, `FINANCE`, `EUCLIDEAN_GEOMETRY_MEASUREMENT`, `TRIGONOMETRY_ANALYTICAL`, and `DATA_STATISTICS_PROBABILITY`) and runs entropy-minimizing binary searches along each strand independently up to the learner's enrolled grade, mapping a multi-dimensional mastery frontier in 18–24 diagnostic questions.
*   **Enrolled Grade Ceiling with Teacher Override:** Respects the learner's `enrolled_grade` on every curriculum strand. When a learner masters all nodes in a strand up to their `enrolled_grade` (for example, a Grade 9 learner mastering all Grade 9 nodes in a strand), the router caps new progression in that strand, stops generating new higher-grade questions for that strand, and redirects practice to unmastered strands within their enrolled grade—never pushing the learner into the next grade or phase (such as Grade 10 FET) unless a teacher explicitly sets an `override_max_grade` in `learner_strand_overrides` for that learner and strand.
*   **24-Hour-Gated FIRe over FSRS:** Propagates fractional implicit repetition credit (`0.5^d`) backward to ancestor nodes when a learner passes a higher-order skill unassisted, buffering credit in `implicit_credit_buffer` and gating stability increases behind a 24-hour elapsed window so same-day practice cannot cause exponential stability explosions.
*   **Productive Perseverance State Machine:** Holds a learner on the active problem instance when they err on a medium-order task (`L2_ROUTINE` or `L3_COMPLEX`), delivers Socratic scaffolding, requires a re-attempt on the active problem, and requires passing an unscaffolded sibling transfer problem before marking the node mastered—only downgrading cognitive complexity (`L1_KNOWLEDGE`) or regressing to a prerequisite node if scaffolded recovery fails.
*   **Two-Stage South African CAPS Parser & Single-Line Proof Grader:** Separates Stage 1 syntax coaching (`FORMAT_INTERCEPT`, which catches Anglo decimal points like `3.14` or comma coordinates `(2, 3)` with zero FSRS or attempt penalty) from Stage 2 structural AST form assertions (verifying factorised, completed-square, or simplified forms before bounded SymPy equivalence checking) and enforces single-line `[reason]` formatting for Euclidean geometry proofs.
*   **Server-Authoritative Verification with Idempotent Offline Submission Replay:** Executes 100% of answer grading strictly on FastAPI while using the browser's IndexedDB as an append-only queue for unacknowledged raw submission attempts (`UUIDv7` `event_id` + `client_timestamp`), replaying them idempotently through the server-side grading pipeline on reconnect.

### Impact, Cost, Timeline, and Verification Metrics

*   **Impact:** South African learners in Grades 4–12 receive individualized remediation and curriculum-aligned mastery up to their enrolled grade ceiling, eliminating elementary review spam while enforcing authentic DBE notation.
*   **Resource & Compute Cost:** Consolidating graph storage into Supabase PostgreSQL and holding the 605-node `NetworkX` graph in FastAPI RAM (`< 500 KB`) eliminates the ~$65+/month operational cost of a dedicated Neo4j instance. Bounded SymPy worker pools (`100 ms` timeout per evaluation) keep CPU utilization within a single Cloud Run or Render container instance (`1 vCPU, 512 MB RAM`) for up to 500 concurrent active learners.
*   **Timeline:**
    *   *Phase 1 (Weeks 1–2):* Curriculum DAG validation, set-union seeding into Supabase, and `NetworkX` startup loader.
    *   *Phase 2 (Weeks 3–4):* SA CAPS notation lexer/formatter (`FORMAT_INTERCEPT`), AST form validator, and bounded SymPy worker pool.
    *   *Phase 3 (Weeks 5–6):* Multi-strand placement engine, Enrolled Grade Ceiling enforcement, 24-hour-gated FIRe/FSRS scheduler, and Productive Perseverance FSM.
    *   *Phase 4 (Weeks 7–8):* SymPy and parametric visual/proof generators plus idempotent IndexedDB submission sync endpoints.
*   **Mid-Term & Final Verification Exams:**
    *   *Mid-Term Exam:* Seed the 605-node graph with zero dangling edges or cycles; verify 100% pass rate on SA notation torture tests (`3,14`, `(2,5; -1,25)`, `10 000`, and non-penalizing `FORMAT_INTERCEPT` on `3.14`) and AST form checks (rejecting unfactorised echoes of quadratic prompts).
    *   *Final Exam:* Simulated learner trajectories across Grades 4–12 demonstrating multi-strand frontier convergence in $\le 24$ placement questions, strict progression capping at `enrolled_grade` unless overridden by a teacher, zero same-day ancestor stability explosion over 50 consecutive exercises, $p95 < 150\text{ ms}$ evaluation latency, and conflict-free replay of 1,000 queued IndexedDB submission events.

## Goals

*   **Ingest and Validate the 605-Node Continuous CAPS DAG:** Store all 605 nodes (`259` Grades 4–6, `194` Grades 7–9, `152` Grades 10–12) and set-union merged intra-phase, bridge, and supplemental continuity edges in Supabase PostgreSQL, and load an immutable `NetworkX` `DiGraph` at FastAPI startup with automated cycle, orphan, and edge-integrity assertions (`100%` of Grade 5–12 nodes must have `in_degree >= 1`).
*   **Establish Multi-Dimensional Mastery Frontiers via Multi-Strand Bisection:** Partition the curriculum graph into six independent macro-strands and bisect each strand via entropy minimization up to the learner's enrolled grade so placement testing converges in $\le 24$ questions across all strands.
*   **Enforce the Enrolled Grade Ceiling per Curriculum Strand:** Respect the learner's `enrolled_grade` by capping new node unlocks and stopping new question generation for any strand where the learner has mastered all nodes up to their `enrolled_grade` (e.g., preventing automatic progression from Grade 9 into Grade 10), unless explicitly overridden by a teacher in `learner_strand_overrides` (`override_max_grade`).
*   **Prevent Review Overload and Stability Explosion via 24-Hour-Gated FIRe/FSRS:** Propagate fractional implicit repetition credit (`0.5^d` up to 3 ancestor hops) on unassisted passes while gating stability extensions behind `implicit_credit_buffer >= 1.0` and a $\ge 24\text{-hour}$ elapsed window since `last_reviewed_at`.
*   **Enforce Productive Perseverance Before Downgrade or Regression:** On any medium-order thinking error (`L2_ROUTINE` or `L3_COMPLEX`), lock the active problem instance, deliver Socratic scaffolding, require the learner to re-attempt the problem, and require passing an unscaffolded sibling transfer problem before marking the node mastered—only reducing cognitive complexity to `L1_KNOWLEDGE` or regressing to a prerequisite node after scaffolded recovery fails.
*   **Guarantee Server-Authoritative Grading and Conflict-Free Offline Replay:** Execute 100% of answer and proof verification on the FastAPI backend (zero answer keys or hashes sent to the client) and replay unacknowledged IndexedDB submission attempts idempotently via `UUIDv7` `event_id` keys.
*   **Enforce South African CAPS Notation and Single-Line Geometry Proofs:** Pre-parse and post-format all mathematical strings for decimal commas (`3,14`), space thousand separators (`10 000`), and semicolon coordinate/interval delimiters (`(2,5; -1,25)`), intercept Anglo formatting habits via `FORMAT_INTERCEPT` with zero FSRS penalty, validate algebraic AST structural forms, and render/grade Euclidean geometry statements and bracketed reasons on the exact same line.

## Non-Goals

*   **No Separate Graph Database:** Axiom will not deploy or maintain a Neo4j instance or synchronize learner states across multiple database engines.
*   **No Client-Side Answer Keys or Offline Grading:** Axiom will not transmit plaintext answers, salted answer hashes, or solution ASTs to the browser client, nor will it trust client-supplied grading outcomes or XP values.
*   **No Automatic Cross-Grade Acceleration Beyond `enrolled_grade`:** Axiom will not automatically advance a learner into nodes above their `enrolled_grade` without an explicit teacher override.
*   **No Runtime LLM Question Generation or Grading:** All question generation, distractor synthesis, Socratic hints, and answer evaluations must be deterministic Python/SymPy code; no LLM calls are permitted in the request path.
*   **No Handwritten OCR or Unconstrained Natural-Language Proofs:** Euclidean geometry riders are evaluated using structured statement-and-reason line tokens rather than free-text prose or camera OCR.
*   **No Standalone Grade 12 `alg` Category:** Following official CAPS taxonomy, Grade 12 logarithms, inverses, and cubic polynomials remain classified under Functions (`gr12_fnc_*`) and Calculus (`gr12_cal_*`).

## Open Questions

*   *None currently open.* (All architectural, data-model, grading, and pedagogical routing questions from ideation have been resolved in [concepts_brief.md](../../concepts_brief.md). Specifically, `app/curriculum/loader.py` deterministically filters [caps_nodes_10_12.json](../../caps_nodes_10_12.json) against the 152 canonical FET `target_id` keys in [caps_edges_10_12.json](../../caps_edges_10_12.json), synthesizes the missing canonical metadata record for `gr11_fin_005`, and injects 5 supplemental prerequisite edges for Grade 5–12 sub-strand entry nodes so the 605-node DAG is 100% connected on startup.)

## Critical User Journeys (CUJs)

### CUJ 1: Multi-Strand Diagnostic Placement for a New Grade 11 Learner

*   **Given:** A newly registered Grade 11 learner (`enrolled_grade = 11`) has zero prior `learner_node_states` records in Supabase PostgreSQL. The learner actually possesses Grade 11 proficiency in Algebra (`gr11_alg_*`) but has a prerequisite gap at Grade 8 Space and Shape (`gr8_ssg_004`).
*   **When:** The learner starts a placement diagnostic via `POST /v1/placement/session` and answers 4-option multiple-choice pivot questions selected by the multi-strand entropy-bisection algorithm via `POST /v1/placement/answer`.
*   **Then:** The engine independently bisects each curriculum strand up to Grade 11: passing Grade 10/11 Algebra pivots automatically credits Grade 4–9 `nor` and `pfa` ancestors without testing Grade 4 arithmetic, while failing Grade 9/10 Geometry pivots narrows the Geometry search down to the exact Grade 8 boundary (`gr8_ssg_004`), persisting a multi-dimensional mastery frontier in `learner_node_states` (with `last_reviewed_at = NOW()` on all `MASTERED` nodes) within 24 total questions.

### CUJ 2: Productive Perseverance, Socratic Recovery, and Transfer Verification

*   **Given:** A learner is practicing `gr10_alg_011` (*"Adding and subtracting algebraic fractions"*) at cognitive level `L2_ROUTINE` in state `S0_ACTIVE` on problem instance $P_1$.
*   **When:** The learner submits an incorrect algebraic numerator via `POST /v1/practice/submit`.
*   **Then:**
    1. The Perseverance FSM transitions to `S1_SOCRATIC_RETRY` on the **same problem instance $P_1$**, returning a Socratic prompt asking the learner to identify the lowest common denominator (LCD) and requiring a re-attempt on $P_1$ rather than dropping to an easier node.
    2. When the learner completes $P_1$ with Socratic scaffolding, the backend records an FSRS `Rating.Hard` update (with zero FIRe implicit credit sent to ancestors) and transitions to `S3_TRANSFER_PROBLEM`, serving an unscaffolded sibling problem $P_2$ at `L2_ROUTINE`.
    3. Only after the learner solves $P_2$ unassisted does the node advance to `MASTERED`; if the learner fails $P_2$, the FSM downgrades to `S4_DOWNGRADE_L1` on `gr10_alg_011` before considering prerequisite regression (`S5_PREREQ_REGRESS`).

### CUJ 3: South African Notation Intercept (`FORMAT_INTERCEPT`) vs. Structural Form Grading

*   **Given:** A learner is solving a coordinate geometry midpoint task (`gr10_ana_002`) expecting `(2,5; -1,25)` or a quadratic factorisation task (`gr10_alg_007`) expecting $(x - 2)(x - 3)$.
*   **When:** On `gr10_ana_002`, the learner types `(2.5, -1.25)` using Anglo decimal points and a comma delimiter; on `gr10_alg_007`, the learner submits the unfactorised prompt $x^2 - 5x + 6$.
*   **Then:**
    1. For `(2.5, -1.25)`, Stage 1 pre-parsing returns `evaluation_status: "FORMAT_INTERCEPT"` with the message *"Use South African CAPS notation: write decimal commas (2,5) and separate coordinates with a semicolon (2,5; -1,25)."* Neither FSRS stability/difficulty nor the Perseverance error counter is penalized.
    2. For $x^2 - 5x + 6$, Stage 2 AST form validation detects that the expression is an `Add` polynomial rather than a `FACTORED_PRODUCT` (`Mul`) and rejects the submission before `sympy.simplify` can falsely mark it equivalent.

### CUJ 4: Single-Line Euclidean Geometry Rider Verification

*   **Given:** A Grade 11 learner is completing a circle geometry rider on `gr11_geo_004` (*"Angle at centre is twice angle at circumference"*).
*   **When:** The learner submits a proof line pairing the statement $\hat{O}_1 = 2\hat{C}$ with the inline reason $[\angle \text{ at centre } = 2 \times \angle \text{ at circumf.}]$.
*   **Then:** The backend verifies that both the geometric relation and the canonical CAPS reason code match on that single horizontal line and renders the verified step as $\hat{O}_1 = 2\hat{C} \quad [\angle \text{ at centre } = 2 \times \angle \text{ at circumf.}]$.

### CUJ 5: Offline IndexedDB Submission Queueing and Idempotent Reconnection Sync

*   **Given:** A learner submits an answer to their active practice problem while their mobile connection drops intermittently; because the client holds zero answer keys, the Next.js client queues the unacknowledged raw submission payload (`PracticeSubmitRequest` with a client-generated `UUIDv7` `event_id` and `client_timestamp`) in IndexedDB.
*   **When:** Connectivity is restored and the client sends the queued submission batch to `POST /v1/sync/events` (and retries the same batch once due to a network timeout).
*   **Then:** FastAPI replays each queued submission in chronological `client_timestamp` order through the server-authoritative grading pipeline against `active_problem_sessions`, deduplicates retried `event_id`s (`ON CONFLICT (event_id) DO NOTHING` on `fsrs_review_events`), and returns the authoritative grading outcomes, updated `learner_node_states`, and XP total without state corruption or client XP spoofing.

### CUJ 6: Enrolled Grade Ceiling Cap and Teacher Override

*   **Given:** A Grade 9 learner (`profiles.enrolled_grade = 9`, with no row in `learner_strand_overrides`) masters the final Grade 9 terminal node in the `FUNCTIONS_PATTERNS_CALCULUS` macro-strand (`gr9_pfa_018`), which has bridge edges leading to Grade 10 Functions (`gr10_fnc_002`). Meanwhile, the learner still has unmastered Grade 9 nodes in `EUCLIDEAN_GEOMETRY_MEASUREMENT` (`gr9_ssg_008`).
*   **When:** The learner requests their next practice task via `GET /v1/practice/next`.
*   **Then:**
    1. The router evaluates the **Enrolled Grade Ceiling** (`effective_grade_ceiling = 9`), blocks `gr10_fnc_002` from unlocking despite all its Grade 9 prerequisites being mastered, marks the learner's `FUNCTIONS_PATTERNS_CALCULUS` strand status as `GRADE_CEILING_REACHED`, and stops generating new progression questions for that strand.
    2. The router redirects the learner to their remaining unmastered Grade 9 strand (`gr9_ssg_008`).
    3. Only if a verified teacher explicitly updates `learner_strand_overrides` (`override_max_grade = 10` for `macro_strand = 'FUNCTIONS_PATTERNS_CALCULUS'`) does the router unlock `gr10_fnc_002` for that learner.

--------------------------------------------------------------------------------

## Technical Plan (Architecture)

### 1. System Topology and Data Flow

Axiom separates read-heavy curriculum graph traversal (held in FastAPI process memory via `NetworkX`) from transactional learner state persistence (stored in Supabase PostgreSQL) and offline submission buffering (stored in browser IndexedDB).

```mermaid
flowchart TD
    subgraph Client["Next.js Web Client (Browser)"]
        Keypad["SA Math Keypad & Input View<br/>(3,14 | (2,5; -1,25) | 10 000)"]
        Canvas["SVG Geometry, Single-Line Proof & Chart.js View"]
        IDB[("IndexedDB Append-Only Queue<br/>Unacknowledged Submissions (UUIDv7)")]
    end

    subgraph FastAPI["Axiom FastAPI Backend (Python 3.12)"]
        Routers["API Layer<br/>(/v1/placement, /v1/practice, /v1/sync, /v1/teacher)"]
        Lexer["Stage 1 SA Notation Pre-Parser & Post-Formatter<br/>(FORMAT_INTERCEPT vs. Whitelisted SymPy AST)"]
        Grader["Stage 2 Server-Authoritative Grader<br/>(AST Structural Form Check + ProcessPool SymPy + Proof Line Matcher)"]
        FSM["Productive Perseverance FSM<br/>(S0 Active -> S1 Retry -> S2 Guided -> S3 Transfer -> S4 L1 -> S5 Regress)"]
        Router["Adaptive Scheduler<br/>(Multi-Strand Bisection + Enrolled Grade Ceiling + 24h-Gated FIRe/FSRS)"]
        Gen["Hybrid Question Engine<br/>(SymPy Templates + Parametric Visual/Proof JSON Builders)"]
        NX[("In-Memory NetworkX DiGraph<br/>(605 Nodes + Set-Union Edges)")]
    end

    subgraph Supabase["Supabase PostgreSQL"]
        StaticDB[("curriculum_nodes (605)<br/>curriculum_edges")]
        LearnerDB[("profiles (enrolled_grade)<br/>learner_strand_overrides<br/>placement_sessions<br/>learner_node_states<br/>active_problem_sessions<br/>fsrs_review_events")]
    end

    StaticDB -->|"Startup Lifespan Load & DAG Validation"| NX
    Keypad -->|"POST /v1/practice/submit"| Routers
    Canvas --> Keypad
    Keypad -->|"Queue Unacknowledged Submission"| IDB
    IDB -->|"POST /v1/sync/events (Replay On Reconnect)"| Routers
    Routers --> Lexer
    Lexer --> Grader
    Grader --> FSM
    FSM <--> Router
    Router <--> NX
    Router <--> LearnerDB
    FSM --> Gen
```

### 2. Package and Module Layout

The FastAPI service is organized into six domain packages under `app/`:

```text
axiom-math-engine/
├── app/
│   ├── main.py                      # FastAPI lifespan loader, CORS, router registration
│   ├── config.py                    # Pydantic Settings (Supabase URL/Key, SymPy worker bounds)
│   ├── db/
│   │   ├── session.py               # AsyncPG / SQLAlchemy 2.0 async engine & connection pool
│   │   └── models.py                # SQLAlchemy 2.0 ORM table definitions (8 tables)
│   ├── curriculum/
│   │   ├── loader.py                # Set-union JSON seeder & startup NetworkX DiGraph builder
│   │   ├── graph.py                 # ImmutableCAPSGraph wrapper (ancestors, strands, ceiling filter)
│   │   └── strands.py               # Canonical GET <-> FET macro-strand taxonomy mapping
│   ├── notation/
│   │   ├── sa_lexer.py              # Stage 1 FORMAT_INTERCEPT detector & SA -> SymPy AST builder
│   │   ├── sa_formatter.py          # SymPy/float -> SA LaTeX & plain text (3,14 | 10 000 | (x; y))
│   │   └── ast_forms.py             # Stage 2 structural AST form validators (FACTORED_PRODUCT, etc.)
│   ├── adaptive/
│   │   ├── placement.py             # Multi-strand entropy-minimizing DAG bisection engine
│   │   ├── fsrs_fire.py             # FSRS v5 equations + 24-hour-gated FIRe credit/penalty propagation
│   │   ├── perseverance_fsm.py      # S0..S5 Productive Perseverance state machine & transfer gate
│   │   └── router.py                # Next-node selector enforcing Enrolled Grade Ceiling
│   ├── generators/
│   │   ├── base.py                  # Abstract QuestionGenerator, ProblemInstance, SocraticStep schemas
│   │   ├── registry.py              # Two-tier registry mapping node_id / family -> QuestionGenerator
│   │   ├── sympy_pool.py            # Bounded ProcessPoolExecutor (100 ms timeout) for symbolic grading
│   │   ├── algebraic/               # SymPy generators for nor, pfa, alg, pat, fin, cal
│   │   ├── visual/                  # Parametric JSON generators for fnc, ana, trg, mea, dth, sta, prb
│   │   └── geometry_proofs/         # Single-line statement + [reason] generators for ssg, geo
│   └── api/
│       ├── placement.py             # POST /v1/placement/session, POST /v1/placement/answer
│       ├── practice.py              # GET /v1/practice/next, POST /v1/practice/submit
│       ├── sync.py                  # POST /v1/sync/events
│       ├── curriculum.py            # GET /v1/curriculum/frontier
│       └── teacher.py               # PUT /v1/teacher/learners/{learner_id}/grade-override
```

### 3. Supabase PostgreSQL Data Model

#### 3.1 Relational Schema Summary

The PostgreSQL database consists of eight normalized tables (full SQL DDL and SQLAlchemy 2.0 ORM mappings are specified in Items 5 and 6 of the Detailed Implementation Plan):

| Table Name | Primary Key | Purpose & Key Invariants |
| :--- | :--- | :--- |
| `profiles` | `id (UUID)` | Stores learner `display_name`, `enrolled_grade` (`CHECK BETWEEN 4 AND 12`), `total_xp` (`>= 0`), and `placement_completed`. |
| `curriculum_nodes` | `id (TEXT)` | Static 605-node catalog storing `grade` (`4..12`), `phase` (`INTERMEDIATE`, `SENIOR`, `FET`), `topic`, `macro_strand` (6-value `CHECK`), `exam_paper` (`1`, `2`, or `NULL`), `micro_concept`, and `assessment_modality` (5-value `CHECK`). |
| `curriculum_edges` | `(prerequisite_id, target_id)` | Directed prerequisite edges merged via set union across intra-phase, bridge, and supplemental continuity edges (`edge_type IN ('INTRA_PHASE', 'BRIDGE')`, `implicit_weight = 0.5`). |
| `learner_strand_overrides` | `(learner_id, macro_strand)` | Teacher-granted grade ceiling overrides storing `override_max_grade` (`CHECK BETWEEN 4 AND 12`), `macro_strand` (enforcing the identical 6-value `CHECK` constraint as `curriculum_nodes`), and `granted_by_teacher_id`. |
| `placement_sessions` | `session_id (UUID)` | Stateful diagnostic placement session tracking `learner_id`, `status` (`IN_PROGRESS`, `COMPLETED`), `questions_asked` (`0..24`), `node_priors (JSONB)`, `current_pivot_node_id`, `current_question_payload (JSONB)`, and server-only `current_correct_option_id`. |
| `learner_node_states` | `(learner_id, node_id)` | Per-node mastery state (`LOCKED`, `UNLOCKED`, `IN_PROGRESS`, `MASTERED`), `fsrs_stability`, `fsrs_difficulty` (`1.0..10.0`), `last_reviewed_at`, `next_due_at`, `implicit_credit_buffer` (`>= 0.0`), and `consecutive_unassisted_passes`. Indexed by `(learner_id, status, next_due_at)`. |
| `active_problem_sessions` | `problem_instance_id (UUID)` | Server-authoritative active problem state storing `learner_id`, `node_id`, `cognitive_level` (`1..4`), `fsm_state` (`S0_ACTIVE..COMPLETED`), `socratic_step_index`, `error_count_in_state`, `seed_parameters (JSONB)`, `canonical_solution_server_only (JSONB)`, `required_ast_form`, and `parent_problem_id`. |
| `fsrs_review_events` | `event_id (UUIDv7)` | Immutable append-only audit log of server-graded attempts storing `learner_id`, `node_id`, `problem_instance_id`, `cognitive_level`, `fsm_state`, `raw_input`, server-computed `evaluation_status` (`CORRECT`, `INCORRECT`, `FORMAT_INTERCEPT`), `fsrs_rating` (`1..4`), `xp_awarded`, `response_time_ms`, and `client_timestamp`. |

### 4. In-Memory `NetworkX` Curriculum Graph and Canonical Strand Mapping

#### 4.1 Set-Union Seeding, `gr11_fin_005` Normalization, and Startup Integrity Verification

Each intra-phase edge file ([caps_edges_4_6.json](../../caps_edges_4_6.json), [caps_edges_7_9.json](../../caps_edges_7_9.json), [caps_edges_10_12.json](../../caps_edges_10_12.json)) is a JSON array of `{ "target_id": "...", "prerequisite_ids": [...] }` objects containing **one entry per canonical node** in that phase (`259` in Grades 4–6, `194` in Grades 7–9, and `152` in Grades 10–12 = `605` total nodes, where Grade 4 root nodes have `"prerequisite_ids": []`). Filtering the node metadata files ([caps_nodes_4_6.json](../../caps_nodes_4_6.json), [caps_nodes_7_9.json](../../caps_nodes_7_9.json), [caps_nodes_10_12.json](../../caps_nodes_10_12.json)) by `node["id"] in canonical_target_ids` preserves all Grade 4 root nodes while deterministically selecting the 152 canonical FET nodes from the 206 entries in `caps_nodes_10_12.json` (and synthesizing the canonical metadata record for `gr11_fin_005`, which is referenced as a `target_id` in `caps_edges_10_12.json`).

Because boundary nodes in Grade 7 (`gr7_*`) and Grade 10 (`gr10_*`) appear as `target_id` in both their phase edge file and their cross-phase bridge file ([bridge_edges_6_7.json](../../bridge_edges_6_7.json), [bridge_edges_9_10.json](../../bridge_edges_9_10.json)), and because five Grade 5–12 sub-strand entry nodes (`gr5_ssg_003`, `gr5_mea_014`, `gr8_nor_001`, `gr10_ana_004`, `gr12_prb_001`) have empty `prerequisite_ids` in the raw JSON files, `app/curriculum/loader.py` computes the set union of all `(prerequisite_id, target_id)` pairs across the five edge files plus five canonical continuity edges $E_{\text{supp}}$:
$$E_{\text{total}} = E_{4\_6} \cup E_{7\_9} \cup E_{10\_12} \cup B_{6\_7} \cup B_{9\_10} \cup E_{\text{supp}}$$

During FastAPI lifespan startup (`app/main.py`), `ImmutableCAPSGraph` loads the 605 nodes and $E_{\text{total}}$ into a singleton `nx.DiGraph` and enforces four startup invariants:
1.  **Exact Node Count:** `len(G.nodes) == 605` (`259` in Grades 4–6, `194` in Grades 7–9, `152` in Grades 10–12).
2.  **Acyclicity:** `nx.is_directed_acyclic_graph(G)` must be `True`.
3.  **Referential Integrity:** Every `prerequisite_id` and `target_id` exists in `G.nodes`.
4.  **Connected Progression:** Every node with `grade >= 5` satisfies `G.in_degree(node_id) >= 1`, and every node in `G` satisfies `G.in_degree(v) + G.out_degree(v) >= 1`.

#### 4.2 Canonical Macro-Strand Taxonomy Across GET (Grades 4–9) and FET (Grades 10–12)

Node IDs follow the pattern `gr{grade}_{prefix}_{number}` using 15 official three-letter CAPS topic prefix codes:
*   **GET Band (General Education and Training — Intermediate Phase Grades 4–6 & Senior Phase Grades 7–9):**
    *   `nor`: Numbers, Operations and Relationships
    *   `pfa`: Patterns, Functions and Algebra
    *   `ssg`: Space and Shape (Geometry)
    *   `mea`: Measurement
    *   `dth`: Data Handling
*   **FET Band (Further Education and Training — Grades 10–12):**
    *   `alg`: Algebra (Grades 10–11)
    *   `pat`: Number Patterns, Sequences and Series
    *   `fnc`: Functions and Graphs (includes Grade 12 logarithmic functions, inverses, and cubic polynomials)
    *   `fin`: Finance, Growth and Decay
    *   `trg`: Trigonometry
    *   `ana`: Analytical Geometry
    *   `geo`: Euclidean Geometry
    *   `sta`: Statistics
    *   `prb`: Probability
    *   `cal`: Differential Calculus (Grade 12)

To allow multi-strand placement bisection and Enrolled Grade Ceiling checks to operate seamlessly across the Grade 9 $\to$ Grade 10 transition, `app/curriculum/strands.py` maps every node to one of six canonical `macro_strand` values:

| Canonical `macro_strand` | GET Phase Prefixes (Grades 4–9) | FET Phase Prefixes (Grades 10–12) |
| :--- | :--- | :--- |
| `NUMBERS_ALGEBRA` | `nor` (non-financial), `pfa` (algebraic expressions & equations) | `alg` (Grades 10–11) |
| `FUNCTIONS_PATTERNS_CALCULUS` | `pfa` (number/geometric patterns, input/output tables, flow diagrams, graphs) | `pat`, `fnc` (includes Gr 12 logs & cubics), `cal` |
| `FINANCE` | `nor` (profit/loss, discount, budgets, accounts, simple/compound interest, hire purchase, exchange rates) | `fin` |
| `EUCLIDEAN_GEOMETRY_MEASUREMENT` | `ssg` (2D shapes, 3D objects, angles, congruency, similarity), `mea` (length, mass, capacity, time, perimeter, area, volume) | `geo` |
| `TRIGONOMETRY_ANALYTICAL` | `pfa` & `ssg` Cartesian plane coordinates/transformations (`gr8_pfa_012`, `gr9_pfa_016`, `gr8_ssg_011..013`, `gr9_ssg_009..012`) & Pythagoras (`gr8_mea_007..009`, `gr9_mea_009`) | `trg`, `ana` |
| `DATA_STATISTICS_PROBABILITY` | `dth` (collecting, organizing, representing, analysing data, and probability) | `sta`, `prb` |

### 5. Adaptive Routing Engine: Placement, Enrolled Grade Ceiling, FIRe/FSRS, and Perseverance

#### 5.1 Enrolled Grade Ceiling Enforcement

For any learner $L$ with `profiles.enrolled_grade` $G_{\text{enrolled}}$ and optional per-strand row in `learner_strand_overrides`, the effective grade ceiling for macro-strand $M$ is:
$$G_{\max}(L, M) = \max\left(G_{\text{enrolled}},\ \text{COALESCE}(\text{override\_max\_grade}(L, M),\ G_{\text{enrolled}})\right)$$

The adaptive router (`app/adaptive/router.py`) enforces three hard invariants using $G_{\max}(L, M)$:
1.  **Candidate Subgraph Filtering:** A node $v \in V$ with macro-strand $M_v$ is eligible for diagnostic placement or new skill unlocking if and only if $\text{grade}(v) \le G_{\max}(L, M_v)$.
2.  **Cross-Grade Unlocking Gate:** When a learner masters a node $u$ (e.g., `gr9_pfa_018`), the post-mastery unlock traversal inspects each successor $w \in \text{Successors}(u)$. Even if all prerequisites of $w$ are `MASTERED`, $w$ transitions from `LOCKED` to `UNLOCKED` **only if** $\text{grade}(w) \le G_{\max}(L, M_w)$. If $\text{grade}(w) > G_{\max}(L, M_w)$ (e.g., `gr10_fnc_002` for a Grade 9 learner without a teacher override), $w$ remains `LOCKED`.
3.  **Strand Completion & Redirection:** When all nodes $v$ in macro-strand $M$ with $\text{grade}(v) \le G_{\max}(L, M)$ have `status == 'MASTERED'`, the router marks strand $M$ as `GRADE_CEILING_REACHED`. New progression question generation for strand $M$ halts immediately, and `GET /v1/practice/next` routes the learner to unmastered nodes in other strands where $\text{grade} \le G_{\max}$ (while still servicing due FSRS spaced-repetition reviews for already-mastered nodes $\le G_{\max}$).

#### 5.2 Multi-Strand Entropy-Minimizing Placement Testing

1.  For each macro-strand $M$, let $V_M = \{v \in V \mid M_v = M \land \text{grade}(v) \le G_{\max}(L, M)\}$ be the induced strand subgraph. Active diagnostic state is persisted in `placement_sessions`.
2.  Initialize mastery probability $P(v) = 0.5$ for all $v \in V_M$. Define the uncertain set $U_M = \{v \in V_M \mid 0.10 < P(v) < 0.90\}$.
3.  On each diagnostic step, select the macro-strand $M^*$ with the largest uncertain set $|U_{M^*}|$ and pick the pivot node $v^* \in U_{M^*}$ that minimizes the imbalance between its uncertain ancestors and uncertain descendants within $U_{M^*}$:
    $$v^* = \arg\min_{v \in U_{M^*}} \left| |\text{Ancestors}(v) \cap U_{M^*}| - |\text{Descendants}(v) \cap U_{M^*}| \right|$$
4.  Serve a 4-option multiple-choice question on $v^*$:
    *   If `CORRECT`: update $P(u) \leftarrow \max(P(u), 0.95)$ for all $u \in (\{v^*\} \cup \text{Ancestors}(v^*))$.
    *   If `INCORRECT`: update $P(w) \leftarrow \min(P(w), 0.05)$ for all $w \in (\{v^*\} \cup \text{Descendants}(v^*))$.
5.  When $U_M = \emptyset$ for all strands (or after 24 total questions), every node with $P(v) \ge 0.90$ is seeded as `MASTERED` with initial FSRS stability $S_0 = 14.0\text{ days}$, `last_reviewed_at = NOW()`, and `next_due_at = NOW() + INTERVAL '14 days'`, while the immediate frontier nodes ($P(v) < 0.90$ whose prerequisites are all `MASTERED` and $\text{grade}(v) \le G_{\max}$) are set to `UNLOCKED`.

#### 5.3 24-Hour-Gated FIRe over FSRS Memory Scheduling

1.  **Retrievability Calculation:** At time $t$, elapsed days since `last_reviewed_at` is $\Delta t = \frac{t - t_{\text{last}}}{86400}$. Current retrievability $R_v(t)$ follows the FSRS power forgetting curve:
    $$R_v(t) = \left(1 + \frac{19}{81} \cdot \frac{\Delta t}{S_v}\right)^{-0.5}$$
2.  **Explicit Review Update:**
    *   Passing node $v$ unassisted in `S0_ACTIVE` (or completing `S3_TRANSFER_PROBLEM`) applies FSRS `Rating.Good (3)` to $(S_v, D_v)$ and increments `consecutive_unassisted_passes`.
    *   Passing node $v$ via Socratic scaffolding (`S1_SOCRATIC_RETRY` or `S2_SOCRATIC_GUIDED`) applies FSRS `Rating.Hard (2)` to $(S_v, D_v)$ with **zero** ancestor FIRe credit.
    *   Failing at `S4_DOWNGRADE_L1` applies FSRS `Rating.Again (1)` to $(S_v, D_v)$ and resets `consecutive_unassisted_passes = 0`.
3.  **24-Hour-Gated Implicit Credit Propagation (FIRe):**
    *   When node $v$ is passed unassisted (`S0_ACTIVE`), traverse all ancestors $u \in \text{Ancestors}(v)$ with shortest-path hop distance $d(u, v) \in \{1, 2, 3\}$.
    *   Increment each ancestor's buffer:
        $$\text{implicit\_credit\_buffer}_u \leftarrow \text{implicit\_credit\_buffer}_u + 0.5^{d(u, v)}$$
    *   **24-Hour Gate:** Check if $\text{implicit\_credit\_buffer}_u \ge 1.0$ **and** $(t - \text{last\_reviewed\_at}_u) \ge 24\text{ hours}$. If both hold:
        *   $\text{implicit\_credit\_buffer}_u \leftarrow \text{implicit\_credit\_buffer}_u - 1.0$
        *   $S'_u \leftarrow S_u \cdot \left(1 + 0.35 \cdot \left(\frac{S_{\text{FSRS\_Good}}(S_u, D_u, \Delta t_u)}{S_u} - 1\right)\right)$
        *   $\text{last\_reviewed\_at}_u \leftarrow t$, $\text{next\_due\_at}_u \leftarrow t + S'_u\text{ days}$, while $D_u$ remains unchanged.

#### 5.4 CAPS Cognitive Levels (`L1..L4`) and Productive Perseverance Finite State Machine

Axiom aligns problem complexity with the four official DBE CAPS cognitive levels:
*   `1 = L1_KNOWLEDGE`: Straightforward recall, identification, and one-step factual calculation.
*   `2 = L2_ROUTINE`: Standard multi-step classroom procedures (initial level for newly unlocked nodes where `consecutive_unassisted_passes == 0`).
*   `3 = L3_COMPLEX`: Non-routine multi-concept synthesis and multi-step riders (selected when `consecutive_unassisted_passes >= 1`).
*   `4 = L4_PROBLEM_SOLVING`: Unseen challenge/extension problems (follows the same $L \ge L_2$ perseverance transitions).

Every active practice problem on node $v$ executes the following deterministic state transitions in `app/adaptive/perseverance_fsm.py`:

| Current State | Learner Event | Next FSM State | System Action |
| :--- | :--- | :--- | :--- |
| `Any State` | Anglo syntax detected (e.g., `3.14` or `(2, 3)`) | *Unchanged* | Return `FORMAT_INTERCEPT` nudge; **0 penalty** to FSRS or attempt counters (`0 XP`). |
| `S0_ACTIVE` | Correct answer on $P_1$ | `COMPLETED` | Apply FSRS `Good (3)` + propagate FIRe credit to ancestors; award `10 XP`; promote node to `MASTERED` once `consecutive_unassisted_passes >= 2`. |
| `S0_ACTIVE` | Math error #1 on $P_1$ ($L \ge L_2$) | `S1_SOCRATIC_RETRY` | Lock problem $P_1$; return Socratic Hint 1 (strategy/invariant) + require retry on $P_1$ (`0 XP`). |
| `S1_SOCRATIC_RETRY` | Correct retry on $P_1$ | `S3_TRANSFER_PROBLEM` | Apply FSRS `Hard (2)` (`0` FIRe credit, `5 XP`); generate & serve unscaffolded sibling $P_2$ at level $L$. |
| `S1_SOCRATIC_RETRY` | Math error #2 on $P_1$ | `S2_SOCRATIC_GUIDED` | Break $P_1$ into guided sub-steps (`step_index = 0..2`) on the same problem $P_1$ (`0 XP`). |
| `S2_SOCRATIC_GUIDED` | Complete guided sub-steps on $P_1$ | `S3_TRANSFER_PROBLEM` | Apply FSRS `Hard (2)` (`0` FIRe credit, `5 XP`); generate & serve unscaffolded sibling $P_2$ at level $L$. |
| `S2_SOCRATIC_GUIDED` | 2 errors on a guided sub-step | `S4_DOWNGRADE_L1` | Generate a foundational `L1_KNOWLEDGE` problem $P_3$ on the **same node $v$** (`0 XP`). |
| `S3_TRANSFER_PROBLEM` | Correct unassisted answer on sibling $P_2$ | `COMPLETED` | Node $v$ mastery verified (`status = 'MASTERED'`); award `15 XP` perseverance bonus; unlock eligible successors $\le G_{\max}$. |
| `S3_TRANSFER_PROBLEM` | Math error on sibling $P_2$ | `S4_DOWNGRADE_L1` | Learner failed transfer check; downgrade to `L1_KNOWLEDGE` problem $P_3$ on node $v$ (`0 XP`). |
| `S4_DOWNGRADE_L1` | Correct answer on $P_3$ (`L1`) | `S0_ACTIVE` | Award `5 XP`; restore learner to a fresh `L2_ROUTINE` problem on node $v$. |
| `S4_DOWNGRADE_L1` | Math error on $P_3$ (`L1`) | `S5_PREREQ_REGRESS` | Apply FSRS `Again (1)` on $v$ (`0 XP`); select weakest prerequisite $u^* = \arg\min_{u \in \text{Pre}(v)} R_u(t)$ and route learner to $u^*$. |

### 6. SymPy Procedural Pipeline, SA CAPS Notation, and Single-Line Geometric Proofs

#### 6.1 Stage 1 Pre-Parser (`FORMAT_INTERCEPT`) and Post-Formatter

Implemented in `app/notation/sa_lexer.py` and `app/notation/sa_formatter.py`:
1.  **Stage 1 Format Intercept Contract:** Detects Anglo decimal points (e.g., `3.14`), comma-delimited coordinate/interval pairs without semicolons (e.g., `(2, 3)`), and comma thousand separators (e.g., `10,000`), returning `evaluation_status = "FORMAT_INTERCEPT"` with targeted South African CAPS syntax coaching and zero penalty to FSRS or FSM state.
2.  **Safe Un-Simplified SymPy AST Construction (`evaluate=False`):** Valid SA input strips spaces between digits (`10 000` $\to$ `10000`), splits top-level `;` into tuple elements, converts decimal commas into exact `sympy.Rational` literals, and parses expressions via Python's `ast.parse(..., mode="eval")` using a strict node-whitelisted `ast.NodeVisitor` (`max_length = 128`, `max_ast_depth = 12`, `max_exponent = 20`) that constructs SymPy expressions with `evaluate=False` so student expression structure is preserved for Stage 2 form checks.
3.  **Post-Formatter (`sympy_to_sa_latex`):** Renders all numeric literals with `{,}` for decimals, `\ ` thin spaces for 4+ digit triads, and `;` for tuples/intervals.

#### 6.2 Stage 2 Structural AST Form Validator + Bounded SymPy Pool

Before checking mathematical equivalence in `app/generators/sympy_pool.py`, `app/notation/ast_forms.py` validates the un-evaluated student AST against the problem's `required_ast_form`:
*   `FACTORED_PRODUCT`: Root AST node must be `sympy.Mul` (or `sympy.Pow` with integer exponent $\ge 2$) where each factor is irreducible over $\mathbb{Z}[x]$ (rejects unfactorised `sympy.Add` polynomials).
*   `COMPLETED_SQUARE`: Root AST must match $a(x + p)^2 + q$ (`Add(Mul(a, Pow(Add(x, p), 2)), q)`).
*   `SIMPLIFIED_RATIONAL`: Numerator and denominator must satisfy $\gcd(\text{num}, \text{den}) = 1$.
*   `EXACT_SURD`: Expression must contain no floating-point approximations and have rationalized denominators.
Once the AST form passes, 5-point rational/numeric probing runs in $< 2\text{ ms}$, followed by `sympy.simplify(user_ast - canonical_ast) == 0` inside a bounded worker pool with a hard `100 ms` timeout.

#### 6.3 Parametric Visual JSON and Single-Line Euclidean Geometry Proof Contracts

Problem payloads use a Pydantic discriminated union (`payload_type`) so the Next.js frontend renders visuals and proofs deterministically without receiving answer keys:
*   `EuclideanProofLinePrompt`: Exposes `line_number: int`, `statement_template_latex: str` (e.g., `r"\hat{O}_1 = \square"`), and `allowed_reason_bank: list[str]` (official DBE CAPS reason strings), keeping `expected_statement_ast` and `expected_reason_code` strictly server-side in `active_problem_sessions`.
*   `VerifiedEuclideanProofLine`: Returns `line_number: int`, `statement_latex: str`, `reason_display_sa: str`, and `rendered_single_line_latex: str` (rendering statement and bracketed reason on the exact same horizontal line: $\hat{O}_1 = 2\hat{C} \quad [\angle \text{ at centre } = 2 \times \angle \text{ at circumf.}]$).

### 7. FastAPI REST API Endpoints

| Endpoint | Method | Request Body / Query Params | Response Payload Summary |
| :--- | :--- | :--- | :--- |
| `/v1/placement/session` | `POST` | `{learner_id: UUID}` | `{session_id, macro_strand, enrolled_grade_ceiling, question_payload}` |
| `/v1/placement/answer` | `POST` | `{session_id: UUID, node_id: str, selected_option_id: str, response_time_ms: int}` | `{status: "IN_PROGRESS" \| "COMPLETED", next_question?, frontier_summary?}` |
| `/v1/practice/next` | `GET` | `learner_id: UUID` | `{problem_instance_id, node_id, macro_strand, cognitive_level, fsm_state: "S0_ACTIVE", prompt_sa_latex, visual_payload?, strand_ceiling_status}` |
| `/v1/practice/submit` | `POST` | `PracticeSubmitRequest`: `{learner_id: UUID, problem_instance_id: UUID, raw_input: str, reason_code?: str, response_time_ms: int, event_id: UUID, client_timestamp: datetime}` | `{evaluation_status: "CORRECT" \| "INCORRECT" \| "FORMAT_INTERCEPT", fsm_state, feedback_sa_latex, socratic_prompt?, transfer_problem?, xp_delta}` |
| `/v1/sync/events` | `POST` | `{learner_id: UUID, events: list[PracticeSubmitRequest]}` | `{acked_event_ids: list[UUID], skipped_duplicate_ids: list[UUID], results: list[PracticeSubmitResponse], total_xp: int}` |
| `/v1/curriculum/frontier` | `GET` | `learner_id: UUID` | `{enrolled_grade, strands: list[StrandFrontierStatus], nodes: list[LearnerNodeOverlay]}` |
| `/v1/teacher/learners/{learner_id}/grade-override` | `PUT` | Header: `Authorization: Bearer <teacher_jwt>`; Body: `{macro_strand: str, override_max_grade: int, teacher_id: UUID}` | `{learner_id, macro_strand, effective_grade_ceiling, newly_unlocked_node_ids}` |

--------------------------------------------------------------------------------

## Alternatives Considered

### Alternative A: Dual-Database Topology (Neo4j for Curriculum Graph + Supabase PostgreSQL for Learner State)

*   **Pros:** Native Cypher graph query syntax (`MATCH (u)-[:PREREQUISITE*1..3]->(v)`) for ancestor and descendant lookups; built-in graph visualization browser in Neo4j Aura.
*   **Cons:** The entire Grades 4–12 CAPS curriculum graph is static and contains 605 nodes and fewer than 1,000 directed edges (`< 500 KB` in RAM). Splitting static topology into Neo4j while keeping dynamic learner FSRS states in Supabase PostgreSQL forces every routing, placement, and FIRe implicit-credit calculation to perform cross-database network round-trips and application-level joins—or requires dual-writing learner mastery state into Neo4j, introducing distributed transaction failure modes and an extra ~$65+/month managed database cost.
*   **Reason for Rejection:** Storing `curriculum_nodes` and `curriculum_edges` in Supabase PostgreSQL and loading an immutable `NetworkX` `DiGraph` into FastAPI memory at startup delivers sub-millisecond in-process graph traversals, eliminates cross-database synchronization bugs, and consolidates persistence into a single transactional database.

### Alternative B: Client-Side Offline Answer Evaluation in IndexedDB (Shipping Salted Hashes or Solution ASTs)

*   **Pros:** Enables the browser to grade practice attempts and advance Socratic steps while completely disconnected from the network.
*   **Cons:** Transmitting plaintext answers, canonical ASTs, or salted SHA-256 hashes of numeric/algebraic answers to the browser allows learners to inspect network payloads in Chrome DevTools or brute-force short numeric answers (such as integer roots in `[-20, 20]`) locally to spoof XP and mastery. Furthermore, trusting client-computed `evaluation_status` or `xp_awarded` in `/v1/sync/events` allows trivial API spoofing.
*   **Reason for Rejection:** Security and assessment integrity require server-authoritative grading in FastAPI (`active_problem_sessions.canonical_solution_server_only` is never serialized to the client). Restricting IndexedDB to an append-only queue of unacknowledged `PracticeSubmitRequest` payloads (`UUIDv7` `event_id`) and replaying them through the server-side grading pipeline on reconnect protects answer keys while preventing out-of-order state conflicts.

### Alternative C: Global 1D Binary Search for Diagnostic Placement

*   **Pros:** Simple implementation that orders all 605 nodes into a single topological array and bisects globally in $\approx 10$ questions ($\lceil \log_2(605) \rceil = 10$).
*   **Cons:** Mathematics proficiency across school topics is not one-dimensional. A learner who excels in Grade 11 Algebra (`gr11_alg_*`) may have a Grade 8 gap in Euclidean Geometry (`gr8_ssg_*`). In a global 1D binary search, failing two Geometry pivot questions suppresses the entire upper half of the topological sort, falsely placing the learner in Grade 8 Algebra.
*   **Reason for Rejection:** Slicing the DAG into six canonical macro-strands (`NUMBERS_ALGEBRA`, `FUNCTIONS_PATTERNS_CALCULUS`, `FINANCE`, `EUCLIDEAN_GEOMETRY_MEASUREMENT`, `TRIGONOMETRY_ANALYTICAL`, `DATA_STATISTICS_PROBABILITY`) and running independent entropy-minimizing bisection per strand (bounded by `enrolled_grade`) accurately resolves asymmetric learner profiles across strands.

### Alternative D: Uncoupled Vanilla FSRS vs. Ungated Immediate FIRe Propagation

*   **Pros:**
    *   *Uncoupled Vanilla FSRS:* Zero graph traversal overhead on review updates; each of the 605 nodes acts as an isolated flashcard.
    *   *Ungated Immediate FIRe:* Immediately running a full FSRS `Rating.Good` update on all ancestor nodes whenever a composite skill is passed requires no `implicit_credit_buffer` column.
*   **Cons:**
    *   *Uncoupled Vanilla FSRS:* A Grade 11 learner who has mastered 350 nodes from Grades 4–10 accumulates dozens of expired elementary arithmetic reviews every day, even while practicing higher-order algebra that exercises those skills implicitly.
    *   *Ungated Immediate FIRe:* Because a learner may solve 15–20 exercises in a single 30-minute study session that share foundational ancestors, applying unbuffered FSRS stability multipliers on the same day (`elapsed_days ≈ 0`) compounds ancestor stabilities exponentially to multi-year intervals in a single sitting.
*   **Reason for Rejection:** Accumulating fractional implicit credit (`0.5^d`) in `implicit_credit_buffer` and gating stability extensions behind `implicit_credit_buffer >= 1.0` AND a $\ge 24\text{-hour}$ elapsed window eliminates elementary review overload while preventing same-day stability explosions.

### Alternative E: Immediate Prerequisite Regression on First Error (Skipping Productive Perseverance)

*   **Pros:** Simplifies the practice endpoint to a stateless pass/fail check that immediately drops the learner to a lower-grade prerequisite node on any wrong answer.
*   **Cons:** On medium-order thinking tasks (`L2_ROUTINE` and `L3_COMPLEX`), a single sign slip or careless arithmetic error would eject the learner from their current topic and demote them to a lower grade, causing frustration and discouraging mathematical perseverance.
*   **Reason for Rejection:** Enforcing the Productive Perseverance state machine (`S0_ACTIVE` $\to$ `S1_SOCRATIC_RETRY` $\to$ `S2_SOCRATIC_GUIDED` $\to$ `S3_TRANSFER_PROBLEM` $\to$ `S4_DOWNGRADE_L1` $\to$ `S5_PREREQ_REGRESS`) scaffolds the learner through their active problem and verifies recovery via an unscaffolded sibling transfer problem before downgrading cognitive complexity or regressing down the prerequisite tree.

### Alternative F: Pure `sympy.simplify(user - target) == 0` Equivalence Grading and Hard-Failing Anglo Syntax

*   **Pros:** Requires only a single call to `sympy.parse_expr` and `sympy.simplify`.
*   **Cons:**
    *   Calling `sympy.simplify(user - target) == 0` without checking AST structure marks an unfactorised prompt echo (e.g., entering $x^2 - 5x + 6$ when asked to factorise $x^2 - 5x + 6$) as mathematically equivalent and therefore `CORRECT`.
    *   Hard-failing a learner who types `3.14` (period) instead of `3,14` (comma) on a standard keyboard conflates a notation habit with conceptual failure, corrupting FSRS difficulty and triggering Socratic hints unnecessarily.
*   **Reason for Rejection:** Separating Stage 1 `FORMAT_INTERCEPT` (zero penalty syntax coaching) from Stage 2 structural AST form assertions (`FACTORED_PRODUCT`, `COMPLETED_SQUARE`, etc.) and bounded worker-pool equivalence checks guarantees both pedagogical fairness and mathematical rigor.

--------------------------------------------------------------------------------

## Non-Functional Requirements

### Security & Privacy

*   **Zero Arbitrary Code Execution in SymPy Parsing:** Student inputs are never passed to Python `eval()` or unrestricted `sympy.parse_expr()`. `app/notation/sa_lexer.py` uses Python's `ast.parse(..., mode="eval")` with a strict AST node whitelist (`Add`, `Mul`, `Pow`, `Rational`, `Integer`, `Symbol`, `sqrt`, `sin`, `cos`, `tan`, `log`) constructing SymPy expressions with `evaluate=False` under hard bounds: `len(raw_input) <= 128`, `ast_depth <= 12`, and integer exponent magnitude `|exp| <= 20`.
*   **Algorithmic Complexity / CPU Denial-of-Service Protection:** Symbolic equivalence checks execute inside a bounded worker pool (`app/generators/sympy_pool.py`) with a hard `100 ms` per-call timeout. Any worker exceeding `100 ms` is terminated and replaced cleanly.
*   **Server-Side Solution Isolation & Row-Level Security (RLS):** `active_problem_sessions.canonical_solution_server_only` and `placement_sessions.current_correct_option_id` are never exposed in Pydantic response models. Supabase PostgreSQL enforces Row-Level Security on `profiles`, `placement_sessions`, `learner_node_states`, and `fsrs_review_events` (`auth.uid() = learner_id`), while teacher overrides (`PUT /v1/teacher/learners/{learner_id}/grade-override`) require a verified teacher Bearer JWT claim (`role == "teacher"`).

### Performance & Latency

*   **In-Memory Graph Traversal:** All `NetworkX` ancestor, descendant, strand-filtering, and Enrolled Grade Ceiling lookups execute in process memory in $< 1\text{ ms}$ with a static memory footprint under `500 KB`.
*   **API Latency Targets:**
    *   `GET /v1/practice/next`: $p95 < 80\text{ ms}$ (in-memory graph routing + deterministic SymPy/JSON template instantiation).
    *   `POST /v1/practice/submit`: $p95 < 150\text{ ms}$ (Stage 1 lexer + Stage 2 AST form check + 5-point numeric probe `< 2 ms` + bounded SymPy verification).
*   **Compact Mobile Payloads:** Parameterized visual JSON payloads for Euclidean geometry (`SVG`), Cartesian functions, and statistics charts are capped at `< 15 KB` uncompressed JSON to support South African learners on prepaid mobile data.

### Rollout, Migration & Rollback

*   **Idempotent Curriculum Seeding:** `app/curriculum/loader.py` runs inside a single PostgreSQL transaction using `INSERT ... ON CONFLICT DO UPDATE` after passing `validate_dag_integrity()`. If the startup DAG check detects any cycle, orphan node, or missing prerequisite reference, FastAPI aborts startup before serving traffic.
*   **Database Migrations:** Managed via Alembic (`alembic/versions/`). Every schema migration includes a verified `downgrade()` path.

--------------------------------------------------------------------------------

## Additional Resources

*   [concepts_brief.md](../../concepts_brief.md) — Approved Elephant-Goldfish Model (EGM) brainstorm concept brief.
*   CAPS Curriculum JSON Seed Corpus: [caps_nodes_4_6.json](../../caps_nodes_4_6.json), [caps_nodes_7_9.json](../../caps_nodes_7_9.json), [caps_nodes_10_12.json](../../caps_nodes_10_12.json), [caps_edges_4_6.json](../../caps_edges_4_6.json), [caps_edges_7_9.json](../../caps_edges_7_9.json), [caps_edges_10_12.json](../../caps_edges_10_12.json), [bridge_edges_6_7.json](../../bridge_edges_6_7.json), [bridge_edges_9_10.json](../../bridge_edges_9_10.json).

## Future Improvements

*   **Bilingual Afrikaans / isiZulu Prompt Templates:** Extend `QuestionGenerator` text templates to support official DBE Afrikaans (*Wiskunde*) and isiZulu mathematical terminology alongside English while sharing the same SymPy and SA notation core.
*   **Paper 1 / Paper 2 Mock Exam Simulator:** Use the `exam_paper` (`1` or `2`) and `cognitive_level` (`L1..L4`) node tags to assemble timed 150-mark FET matric mock papers weighted to official DBE cognitive distributions (`20% L1, 35% L2, 30% L3, 15% L4`).

--------------------------------------------------------------------------------

## Detailed Implementation Plan

### Implementation Phasing and Checkpoints

The implementation is partitioned into four sequential phases across the 26 numbered target file groups below. Each phase produces a buildable, independently testable increment:

1.  **Phase 1 — Foundation, Database Schema & 605-Node Curriculum Graph (`Items 1–9`):** Project dependencies, configuration, async SQLAlchemy models (8 tables), Alembic migrations, canonical 6-strand classifier, set-union JSON curriculum seeder (`gr11_fin_005` + 5 supplemental continuity edges), and startup `NetworkX` `DiGraph` singleton with integrity assertions.
    *   *Checkpoint:* `pytest tests/test_curriculum_graph.py` passes (`605` nodes loaded, `0` cycles, `0` dangling edges, `100%` of Grade 5–12 nodes have `in_degree >= 1`, canonical macro-strand mapping verified).
2.  **Phase 2 — South African CAPS Notation, AST Form Validator & Bounded SymPy Pool (`Items 10–13`):** Stage 1 `FORMAT_INTERCEPT` lexer + `ast.parse(..., mode="eval")` un-simplified SymPy AST builder (`evaluate=False`), SA post-formatter (`3,14`, `10 000`, `(x; y)`), Stage 2 structural AST form validators, and bounded SymPy equivalence grader (`100 ms` timeout).
    *   *Checkpoint:* `pytest tests/test_sa_notation_and_grading.py` passes (all Anglo syntax inputs intercepted with zero penalty; unfactorised expressions rejected; numeric probe + symbolic pool verified).
3.  **Phase 3 — Adaptive Routing Engine: Multi-Strand Placement, Enrolled Grade Ceiling, 24h-Gated FIRe/FSRS & Perseverance FSM (`Items 14–17`):** Entropy-minimizing strand bisection, FSRS v5 + 24-hour-gated `implicit_credit_buffer`, Enrolled Grade Ceiling enforcement (`GRADE_CEILING_REACHED`), and `S0..S5` Productive Perseverance FSM with transfer problem gating.
    *   *Checkpoint:* `pytest tests/test_adaptive_routing.py` passes (placement converges in $\le 24$ questions; Grade 9 learner capped at Grade 9 unless teacher override exists; 24-hour FIRe gate prevents same-day stability compounding; FSM enforces Socratic retry + sibling transfer problem).
4.  **Phase 4 — Procedural Question Generators, Single-Line Proof Engine & FastAPI Routers (`Items 18–26`):** Two-tier generator registry, SymPy algebraic/numeric generators, parametric visual JSON builders, single-line Euclidean proof builders, FastAPI endpoints (`/v1/placement`, `/v1/practice`, `/v1/sync`, `/v1/curriculum`, `/v1/teacher`), CLI seeder, and integration tests.
    *   *Checkpoint:* `pytest` full suite passes with $\ge 90\%$ branch coverage and `ruff check app scripts tests` exits with `0` warnings.

---

### Target Files to Create/Modify

#### 1. `pyproject.toml` (Create)

*   **Type / Scope:** Python Project & Dependency Configuration (PEP 621).
*   **Rationale:** Declares pinned runtime and development dependencies, Python version (`>=3.12`), `ruff` linter rules, and `pytest-asyncio` settings so all engineers and CI runners build identical environments.
*   **Proposed Changes:**
    *   Runtime dependencies: `fastapi>=0.115.0`, `uvicorn[standard]>=0.32.0`, `sqlalchemy[asyncio]>=2.0.36`, `asyncpg>=0.30.0`, `alembic>=1.14.0`, `pydantic>=2.10.0`, `pydantic-settings>=2.6.0`, `networkx>=3.4.2`, `sympy>=1.13.3`, `mpmath>=1.3.0`, `uuid-utils>=0.9.0`, `pyjwt>=2.9.0`.
    *   Dev dependencies: `pytest>=8.3.0`, `pytest-asyncio>=0.24.0`, `pytest-cov>=6.0.0`, `httpx>=0.28.0`, `aiosqlite>=0.20.0`, `ruff>=0.8.0`.

#### 2. `app/__init__.py` (Create)

*   **Type / Scope:** Python Package Marker.
*   **Rationale:** Marks `app` as the root application package and exposes `__version__ = "0.1.0"`.
*   **Proposed Changes:** Define package version string constant.

#### 3. `app/config.py` (Create)

*   **Type / Scope:** Application Configuration Module.
*   **Rationale:** Centralizes environment variables and deterministic mathematical/routing constants so no magic numbers are scattered across modules.
*   **Proposed Changes:**
    *   Define `Settings(BaseSettings)` loading from `.env`:
        *   `database_url: str` (async PostgreSQL DSN `postgresql+asyncpg://...`)
        *   `jwt_secret_key: str = "dev-secret-change-in-prod"`
        *   `jwt_algorithm: str = "HS256"`
        *   `sympy_worker_count: int = 2`
        *   `sympy_timeout_ms: int = 100`
        *   `max_input_length: int = 128`
        *   `max_ast_depth: int = 12`
        *   `max_exponent_abs: int = 20`
        *   `fire_decay_gamma: float = 0.5`
        *   `fire_max_hops: int = 3`
        *   `fire_damping_alpha: float = 0.35`
        *   `fire_min_elapsed_hours: int = 24`
        *   `placement_max_questions: int = 24`
        *   `placement_certainty_high: float = 0.90`
        *   `placement_certainty_low: float = 0.10`
        *   `curriculum_data_dir: Path = Path(".")`

#### 4. `app/db/session.py` (Create)

*   **Type / Scope:** Async Database Engine & Session Factory.
*   **Rationale:** Provides connection pooling to Supabase PostgreSQL (`create_async_engine`) and the FastAPI dependency `get_db_session() -> AsyncGenerator[AsyncSession, None]`.
*   **Proposed Changes:**
    *   Configure `create_async_engine(settings.database_url, pool_size=10, max_overflow=20, pool_pre_ping=True)`.
    *   Expose `async_session_factory = async_sessionmaker(engine, expire_on_commit=False)`.
    *   Expose `get_db_session()` yielding a transactional `AsyncSession`.

#### 5. `app/db/models.py` (Create)

*   **Type / Scope:** SQLAlchemy 2.0 Declarative ORM Models (8 Tables).
*   **Rationale:** Maps the eight relational tables (`profiles`, `curriculum_nodes`, `curriculum_edges`, `learner_strand_overrides`, `placement_sessions`, `learner_node_states`, `active_problem_sessions`, `fsrs_review_events`) using cross-dialect types (`Uuid`, `JSON().with_variant(JSONB, "postgresql")`, and Python callable UTC timestamp defaults `default=lambda: datetime.now(timezone.utc)`) so `Base.metadata.create_all()` succeeds cleanly on both PostgreSQL and in-memory `aiosqlite` test fixtures.
*   **Proposed Changes:**
    *   Define `StrEnum` types:
        *   `PhaseEnum`: `INTERMEDIATE`, `SENIOR`, `FET`
        *   `MacroStrandEnum`: `NUMBERS_ALGEBRA`, `FUNCTIONS_PATTERNS_CALCULUS`, `EUCLIDEAN_GEOMETRY_MEASUREMENT`, `TRIGONOMETRY_ANALYTICAL`, `FINANCE`, `DATA_STATISTICS_PROBABILITY`
        *   `AssessmentModalityEnum`: `SYMPY_SYMBOLIC`, `SYMPY_NUMERIC`, `VISUAL_PARAMETRIC_JSON`, `EUCLIDEAN_INLINE_PROOF`, `CONCEPTUAL_MC`
        *   `EdgeTypeEnum`: `INTRA_PHASE`, `BRIDGE`
        *   `NodeStatusEnum`: `LOCKED`, `UNLOCKED`, `IN_PROGRESS`, `MASTERED`
        *   `PlacementStatusEnum`: `IN_PROGRESS`, `COMPLETED`
        *   `FSMStateEnum`: `S0_ACTIVE`, `S1_SOCRATIC_RETRY`, `S2_SOCRATIC_GUIDED`, `S3_TRANSFER_PROBLEM`, `S4_DOWNGRADE_L1`, `S5_PREREQ_REGRESS`, `COMPLETED`
        *   `EvaluationStatusEnum`: `CORRECT`, `INCORRECT`, `FORMAT_INTERCEPT`
    *   Define ORM classes `Profile` (mapping `id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)` without hardcoding the cross-schema `auth.users` FK in ORM metadata so `aiosqlite` tests run without `auth` schema errors), `CurriculumNode`, `CurriculumEdge`, `LearnerStrandOverride`, `PlacementSession`, `LearnerNodeState`, `ActiveProblemSession`, and `FSRSReviewEvent`.

#### 6. `alembic.ini` and `alembic/versions/001_initial_schema.py` (Create)

*   **Type / Scope:** Database Migration Configuration & Initial PostgreSQL DDL Revision.
*   **Rationale:** Applies and rolls back all eight PostgreSQL tables, indexes, and `CHECK` constraints reproducibly:
    ```sql
    CREATE TABLE profiles (
        id UUID PRIMARY KEY, -- Links to auth.users(id) ON DELETE CASCADE in Supabase production
        display_name TEXT NOT NULL,
        enrolled_grade SMALLINT NOT NULL CHECK (enrolled_grade BETWEEN 4 AND 12),
        total_xp INTEGER NOT NULL DEFAULT 0 CHECK (total_xp >= 0),
        placement_completed BOOLEAN NOT NULL DEFAULT FALSE,
        created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
        updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );

    CREATE TABLE curriculum_nodes (
        id TEXT PRIMARY KEY,
        grade SMALLINT NOT NULL CHECK (grade BETWEEN 4 AND 12),
        phase TEXT NOT NULL CHECK (phase IN ('INTERMEDIATE', 'SENIOR', 'FET')),
        topic TEXT NOT NULL,
        macro_strand TEXT NOT NULL CHECK (macro_strand IN (
            'NUMBERS_ALGEBRA', 'FUNCTIONS_PATTERNS_CALCULUS', 'EUCLIDEAN_GEOMETRY_MEASUREMENT',
            'TRIGONOMETRY_ANALYTICAL', 'FINANCE', 'DATA_STATISTICS_PROBABILITY'
        )),
        exam_paper SMALLINT NULL CHECK (exam_paper IN (1, 2)),
        micro_concept TEXT NOT NULL,
        assessment_modality TEXT NOT NULL CHECK (assessment_modality IN (
            'SYMPY_SYMBOLIC', 'SYMPY_NUMERIC', 'VISUAL_PARAMETRIC_JSON',
            'EUCLIDEAN_INLINE_PROOF', 'CONCEPTUAL_MC'
        ))
    );

    CREATE TABLE curriculum_edges (
        prerequisite_id TEXT NOT NULL REFERENCES curriculum_nodes(id) ON DELETE CASCADE,
        target_id TEXT NOT NULL REFERENCES curriculum_nodes(id) ON DELETE CASCADE,
        edge_type TEXT NOT NULL CHECK (edge_type IN ('INTRA_PHASE', 'BRIDGE')),
        implicit_weight REAL NOT NULL DEFAULT 0.5 CHECK (implicit_weight > 0.0 AND implicit_weight <= 1.0),
        PRIMARY KEY (prerequisite_id, target_id),
        CHECK (prerequisite_id <> target_id)
    );

    CREATE TABLE learner_strand_overrides (
        learner_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
        macro_strand TEXT NOT NULL CHECK (macro_strand IN (
            'NUMBERS_ALGEBRA', 'FUNCTIONS_PATTERNS_CALCULUS', 'EUCLIDEAN_GEOMETRY_MEASUREMENT',
            'TRIGONOMETRY_ANALYTICAL', 'FINANCE', 'DATA_STATISTICS_PROBABILITY'
        )),
        override_max_grade SMALLINT NOT NULL CHECK (override_max_grade BETWEEN 4 AND 12),
        granted_by_teacher_id UUID NOT NULL,
        updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
        PRIMARY KEY (learner_id, macro_strand)
    );

    CREATE TABLE placement_sessions (
        session_id UUID PRIMARY KEY,
        learner_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
        status TEXT NOT NULL CHECK (status IN ('IN_PROGRESS', 'COMPLETED')),
        questions_asked SMALLINT NOT NULL DEFAULT 0 CHECK (questions_asked BETWEEN 0 AND 24),
        node_priors JSONB NOT NULL,
        current_pivot_node_id TEXT NULL REFERENCES curriculum_nodes(id),
        current_question_payload JSONB NULL,
        current_correct_option_id TEXT NULL,
        created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );

    CREATE TABLE learner_node_states (
        learner_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
        node_id TEXT NOT NULL REFERENCES curriculum_nodes(id) ON DELETE CASCADE,
        status TEXT NOT NULL DEFAULT 'LOCKED' CHECK (status IN ('LOCKED', 'UNLOCKED', 'IN_PROGRESS', 'MASTERED')),
        fsrs_stability REAL NOT NULL DEFAULT 0.0,
        fsrs_difficulty REAL NOT NULL DEFAULT 5.0 CHECK (fsrs_difficulty BETWEEN 1.0 AND 10.0),
        last_reviewed_at TIMESTAMPTZ NULL,
        next_due_at TIMESTAMPTZ NULL,
        implicit_credit_buffer REAL NOT NULL DEFAULT 0.0 CHECK (implicit_credit_buffer >= 0.0),
        consecutive_unassisted_passes SMALLINT NOT NULL DEFAULT 0,
        PRIMARY KEY (learner_id, node_id)
    );
    CREATE INDEX idx_learner_due ON learner_node_states (learner_id, status, next_due_at);

    CREATE TABLE active_problem_sessions (
        problem_instance_id UUID PRIMARY KEY,
        learner_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
        node_id TEXT NOT NULL REFERENCES curriculum_nodes(id),
        cognitive_level SMALLINT NOT NULL CHECK (cognitive_level BETWEEN 1 AND 4),
        fsm_state TEXT NOT NULL CHECK (fsm_state IN (
            'S0_ACTIVE', 'S1_SOCRATIC_RETRY', 'S2_SOCRATIC_GUIDED',
            'S3_TRANSFER_PROBLEM', 'S4_DOWNGRADE_L1', 'S5_PREREQ_REGRESS', 'COMPLETED'
        )),
        socratic_step_index SMALLINT NOT NULL DEFAULT 0,
        error_count_in_state SMALLINT NOT NULL DEFAULT 0,
        seed_parameters JSONB NOT NULL,
        canonical_solution_server_only JSONB NOT NULL,
        required_ast_form TEXT NOT NULL,
        parent_problem_id UUID NULL REFERENCES active_problem_sessions(problem_instance_id),
        created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
        expires_at TIMESTAMPTZ NOT NULL
    );

    CREATE TABLE fsrs_review_events (
        event_id UUID PRIMARY KEY,
        learner_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
        node_id TEXT NOT NULL REFERENCES curriculum_nodes(id),
        problem_instance_id UUID NOT NULL,
        cognitive_level SMALLINT NOT NULL CHECK (cognitive_level BETWEEN 1 AND 4),
        fsm_state TEXT NOT NULL,
        raw_input TEXT NOT NULL,
        evaluation_status TEXT NOT NULL CHECK (evaluation_status IN ('CORRECT', 'INCORRECT', 'FORMAT_INTERCEPT')),
        fsrs_rating SMALLINT NULL CHECK (fsrs_rating IN (1, 2, 3, 4)),
        xp_awarded SMALLINT NOT NULL DEFAULT 0,
        response_time_ms INTEGER NOT NULL CHECK (response_time_ms >= 0),
        client_timestamp TIMESTAMPTZ NOT NULL,
        server_received_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
    CREATE INDEX idx_review_events_learner_time ON fsrs_review_events (learner_id, client_timestamp);
    ```

#### 7. `app/curriculum/strands.py` (Create)

*   **Type / Scope:** Deterministic Macro-Strand, Exam Paper, and Assessment Modality Classifier.
*   **Rationale:** Bridges the GET 5-topic taxonomy (Grades 4–9: `nor`, `pfa`, `ssg`, `mea`, `dth`) and the FET 10-topic taxonomy (Grades 10–12: `alg`, `pat`, `fnc`, `fin`, `trg`, `ana`, `geo`, `sta`, `prb`, `cal`) into six continuous `MacroStrandEnum` chains with zero ambiguity.
*   **Proposed Changes:**
    *   Define explicit GET analytical/trig bridge set:
        `GET_TRIG_ANALYTICAL_NODE_IDS = frozenset({"gr8_pfa_012", "gr9_pfa_016", "gr8_ssg_011", "gr8_ssg_012", "gr8_ssg_013", "gr9_ssg_009", "gr9_ssg_010", "gr9_ssg_011", "gr9_ssg_012", "gr8_mea_007", "gr8_mea_008", "gr8_mea_009", "gr9_mea_009"})`.
    *   Define explicit keyword tuples:
        *   `FINANCE_KEYWORDS = ("profit", "loss", "discount", "budget", "account", "interest", "hire purchase", "exchange rate", "commission", "vat", "loan", "inflation")`
        *   `FUNCTIONS_PATTERNS_KEYWORDS = ("pattern", "sequence", "flow diagram", "input and output", "table", "graph", "cartesian", "gradient", "intercept", "direct proportion", "indirect proportion")`
    *   `classify_macro_strand(node_id: str, grade: int, topic: str, micro_concept: str) -> MacroStrandEnum`:
        1. Extract prefix `prefix = node_id.split("_")[1]`.
        2. If `prefix in {"alg"}`: return `MacroStrandEnum.NUMBERS_ALGEBRA`.
        3. If `prefix in {"pat", "fnc", "cal"}`: return `MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS`.
        4. If `prefix in {"fin"}`: return `MacroStrandEnum.FINANCE`.
        5. If `prefix in {"trg", "ana"}` or `node_id in GET_TRIG_ANALYTICAL_NODE_IDS`: return `MacroStrandEnum.TRIGONOMETRY_ANALYTICAL`.
        6. If `prefix in {"geo", "ssg", "mea"}`: return `MacroStrandEnum.EUCLIDEAN_GEOMETRY_MEASUREMENT`.
        7. If `prefix in {"sta", "prb", "dth"}`: return `MacroStrandEnum.DATA_STATISTICS_PROBABILITY`.
        8. If `prefix == "nor"`: return `MacroStrandEnum.FINANCE` if any `k in micro_concept.lower()` for `k in FINANCE_KEYWORDS`, else `MacroStrandEnum.NUMBERS_ALGEBRA`.
        9. If `prefix == "pfa"`: return `MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS` if any `k in micro_concept.lower()` for `k in FUNCTIONS_PATTERNS_KEYWORDS`, else `MacroStrandEnum.NUMBERS_ALGEBRA`.
    *   `classify_exam_paper(node_id: str, grade: int) -> int | None`: Returns `1` for FET `alg, pat, fnc, fin, cal, prb`, `2` for FET `sta, ana, trg, geo`, and `None` for Grades 4–9.
    *   `classify_assessment_modality(node_id: str, micro_concept: str) -> AssessmentModalityEnum`:
        *   If `prefix in {"geo", "ssg"}` and any keyword in `("prove", "rider", "congruent", "similar", "cyclic", "tangent", "parallel", "theorem")` appears in `micro_concept.lower()`: return `EUCLIDEAN_INLINE_PROOF`.
        *   Else if `prefix in {"fnc", "ana", "trg", "dth", "sta"}` and any keyword in `("sketch", "plot", "graph", "histogram", "pie chart", "bar graph", "scatter", "ogive", "box-and-whisker", "symmetry", "transformation")` appears in `micro_concept.lower()`: return `VISUAL_PARAMETRIC_JSON`.
        *   Else if any keyword in `("identify", "classify", "name", "define", "state", "recognise", "recognize", "list")` appears at the start of `micro_concept.lower()`: return `CONCEPTUAL_MC`.
        *   Else if `prefix in {"alg", "pfa", "cal"}`: return `SYMPY_SYMBOLIC`.
        *   Else: return `SYMPY_NUMERIC`.

#### 8. `app/curriculum/loader.py` (Create)

*   **Type / Scope:** Curriculum JSON Validator, Set-Union Edge Merger & Database Seeder.
*   **Rationale:** Reads the 8 workspace JSON files ([caps_nodes_4_6.json](../../caps_nodes_4_6.json), [caps_nodes_7_9.json](../../caps_nodes_7_9.json), [caps_nodes_10_12.json](../../caps_nodes_10_12.json), [caps_edges_4_6.json](../../caps_edges_4_6.json), [caps_edges_7_9.json](../../caps_edges_7_9.json), [caps_edges_10_12.json](../../caps_edges_10_12.json), [bridge_edges_6_7.json](../../bridge_edges_6_7.json), [bridge_edges_9_10.json](../../bridge_edges_9_10.json)), enforces the 605-node contract (`259 + 194 + 152`), synthesizes `gr11_fin_005`, injects 5 canonical continuity edges, merges intra-phase and bridge edges via set union, and upserts them into PostgreSQL.
*   **Proposed Changes:**
    *   Define `FALLBACK_CANONICAL_NODES`:
        *   `"gr11_fin_005": {"id": "gr11_fin_005", "grade": 11, "topic": "Finance, growth and decay", "micro_concept": "Construct and interpret timelines to solve compound interest problems involving multiple interest rate changes and interim deposits or withdrawals."}`
    *   Define `CANONICAL_SUPPLEMENTAL_EDGES`:
        *   `("gr4_ssg_002", "gr5_ssg_003", EdgeTypeEnum.INTRA_PHASE)`
        *   `("gr4_mea_008", "gr5_mea_014", EdgeTypeEnum.INTRA_PHASE)`
        *   `("gr7_nor_018", "gr8_nor_001", EdgeTypeEnum.INTRA_PHASE)`
        *   `("gr9_pfa_016", "gr10_ana_004", EdgeTypeEnum.BRIDGE)`
        *   `("gr11_prb_001", "gr12_prb_001", EdgeTypeEnum.INTRA_PHASE)`
    *   `load_and_validate_seed_files(data_dir: Path) -> tuple[list[NodeRecord], list[EdgeRecord]]`:
        1. Collect the 605 canonical `target_id` keys from `caps_edges_4_6.json` (`259`), `caps_edges_7_9.json` (`194`), and `caps_edges_10_12.json` (`152`).
        2. Load raw node dicts from `caps_nodes_4_6.json`, `caps_nodes_7_9.json`, and `caps_nodes_10_12.json`, merge `FALLBACK_CANONICAL_NODES` for any canonical `target_id` missing from disk (`gr11_fin_005`), and filter strictly to `node["id"] in canonical_target_ids` (`len == 605`).
        3. Compute the set union of directed edges $(u, v)$ across all 5 edge files plus `CANONICAL_SUPPLEMENTAL_EDGES` (if an edge appears in both an intra-phase file and a `bridge_edges_*` file, label it `EdgeTypeEnum.BRIDGE`).
        4. Raise `CurriculumIntegrityError` if `len(nodes) != 605`, if any edge references an unknown node ID, if `nx.is_directed_acyclic_graph(G)` is `False`, or if any node with `grade >= 5` has `G.in_degree(node_id) == 0`.
    *   `seed_curriculum_to_db(session: AsyncSession, nodes: list[NodeRecord], edges: list[EdgeRecord]) -> None`: Performs transactional batch upsert.

#### 9. `app/curriculum/graph.py` (Create)

*   **Type / Scope:** Process-Wide Immutable `NetworkX` Graph Wrapper.
*   **Rationale:** Holds the 605-node `nx.DiGraph` in FastAPI RAM and exposes precomputed ancestor/descendant maps, hop distances, and grade-ceiling subgraph views.
*   **Proposed Changes:**
    *   Class `ImmutableCAPSGraph`:
        *   `from_records(nodes: Sequence[NodeRecord], edges: Sequence[EdgeRecord]) -> ImmutableCAPSGraph`
        *   `get_node(node_id: str) -> NodeRecord`
        *   `get_prerequisites(node_id: str) -> tuple[str, ...]` (direct predecessors, $d = 1$)
        *   `get_successors(node_id: str) -> tuple[str, ...]` (direct dependents, $d = 1$)
        *   `get_ancestors_within_hops(node_id: str, max_hops: int = 3) -> dict[str, int]` (maps `ancestor_id -> shortest_hop_distance` for FIRe propagation)
        *   `get_all_ancestors(node_id: str) -> frozenset[str]`
        *   `get_all_descendants(node_id: str) -> frozenset[str]`
        *   `get_strand_subgraph_nodes(macro_strand: MacroStrandEnum, max_grade: int) -> tuple[str, ...]` (topologically sorted node IDs in `macro_strand` with `grade <= max_grade`).

#### 10. `app/notation/sa_lexer.py` (Create)

*   **Type / Scope:** Stage 1 South African CAPS Input Pre-Parser & Un-Simplified SymPy AST Builder.
*   **Rationale:** Intercepts Anglo syntax habits (`3.14`, `(2, 3)`, `10,000`) with zero FSRS/FSM penalty (`FORMAT_INTERCEPT`) and converts valid SA mathematical strings into safe, un-simplified SymPy ASTs (`evaluate=False`) using Python's `ast.parse(..., mode="eval")`.
*   **Proposed Changes:**
    *   Dataclass `ParseResult`:
        *   `is_format_intercept: bool`
        *   `format_hint_message: str | None`
        *   `parsed_items: tuple[sympy.Expr, ...] | None`
    *   `parse_sa_input(raw_input: str, expected_arity: int = 1) -> ParseResult`:
        1. Reject `len(raw_input) > 128` with `ValueError("Input exceeds maximum length of 128 characters")`.
        2. Run Stage 1 Anglo-habit regex detectors:
           * Decimal period `\d+\.\d+`: return `ParseResult(is_format_intercept=True, format_hint_message="Use South African CAPS notation: write a decimal comma (e.g., 3,14) instead of a decimal point.")`.
           * Coordinate/tuple comma delimiter when `expected_arity > 1` (e.g., `,` followed by whitespace `\s` or multiple commas without `;`): return `ParseResult(is_format_intercept=True, format_hint_message="Use South African CAPS notation: separate coordinates or interval bounds with a semicolon (e.g., (2,5; -1,25)).")`.
           * Comma thousand separator `^\s*-?\d{1,3}(,\d{3})+\s*$` when `expected_arity == 1` and target is an integer: return `ParseResult(is_format_intercept=True, format_hint_message="Use South African CAPS notation: use spaces for thousand separators (e.g., 10 000).")`.
        3. Normalize SA string: strip outer parens if `expected_arity > 1`, split top-level `;` into items, strip spaces between digits (`(\d)\s+(\d)` $\to$ `\1\2`), insert explicit `*` for implicit multiplication (`2x` $\to$ `2*x`, `)(` $\to$ `)*(`), replace `^` with `**`, and replace decimal commas `(\d+),(\d+)` with `Rational('\1.\2')`.
        4. Parse each item via `ast.parse(item_str, mode="eval")` and walk with `_SafeSymPyASTVisitor(ast.NodeVisitor)` enforcing `ast_depth <= 12`, integer exponent magnitude `|exp| <= 20`, and building SymPy nodes (`sympy.Add(..., evaluate=False)`, `sympy.Mul(..., evaluate=False)`, `sympy.Pow(..., evaluate=False)`, `sympy.Rational`, `sympy.Integer`, `sympy.Symbol`) with `evaluate=False` so unfactorised/unsimplified forms remain intact for Stage 2.

#### 11. `app/notation/sa_formatter.py` (Create)

*   **Type / Scope:** South African CAPS Post-Formatter (SymPy/Numbers $\to$ SA LaTeX & Plain Text).
*   **Rationale:** Guarantees every number, coordinate pair, interval, and algebraic expression sent to the Next.js client uses decimal commas (`3,14`), space thousand separators (`10 000`), and semicolon delimiters (`(2,5; -1,25)`).
*   **Proposed Changes:**
    *   `format_sa_number(value: int | float | Decimal | sympy.Rational, latex: bool = True) -> str`: Groups integer digits into triads from the decimal mark using `\ ` (in LaTeX) or ` ` (in plain text) for numbers with $\ge 4$ integer digits, and joins fractional digits with `{,}` (LaTeX) or `,` (plain text).
    *   `format_sa_tuple(items: Sequence[sympy.Expr], brackets: tuple[str, str] = ("(", ")"), latex: bool = True) -> str`: Formats each expression and joins with `;\ ` (LaTeX) or `; ` (plain text).
    *   `sympy_to_sa_latex(expr: sympy.Expr) -> str`: Custom SymPy `LatexPrinter` subclass overriding `_print_Float`, `_print_Rational`, `_print_Integer`, and `_print_Tuple` to emit strict SA CAPS notation.

#### 12. `app/notation/ast_forms.py` (Create)

*   **Type / Scope:** Stage 2 Structural AST Form Validator.
*   **Rationale:** Inspects the un-evaluated student SymPy AST (`evaluate=False`) before `sympy.simplify` so unfactorised, unexpanded, or unsimplified echoes of the problem prompt are rejected.
*   **Proposed Changes:**
    *   Enum `RequiredASTForm(StrEnum)`: `ANY_EQUIVALENT`, `FACTORED_PRODUCT`, `COMPLETED_SQUARE`, `EXPANDED_POLYNOMIAL`, `SIMPLIFIED_RATIONAL`, `EXACT_SURD`, `POSITIVE_EXPONENTS_ONLY`.
    *   `validate_ast_form(expr: sympy.Expr, required_form: RequiredASTForm) -> tuple[bool, str | None]`:
        *   `FACTORED_PRODUCT`: Verifies root is `sympy.Mul` or `sympy.Pow` (with integer exponent $\ge 2$) and no factor is a reducible polynomial of degree $\ge 2$ (`sympy.Add` root is rejected).
        *   `COMPLETED_SQUARE`: Verifies structure $a(x + p)^2 + q$ where $(x + p)$ is linear in $x$ and $q$ is constant.
        *   `EXPANDED_POLYNOMIAL`: Verifies no `Mul` or `Pow` distributes over an `Add` containing a symbol.
        *   `SIMPLIFIED_RATIONAL`: Verifies $\deg(\gcd(\text{numer}, \text{denom})) == 0$ and integer GCD of coefficients is $1$.
        *   `EXACT_SURD`: Verifies no `sympy.Float` nodes and no radical `Pow(..., Rational(p, q))` with $q > 1$ in any denominator.
        *   `POSITIVE_EXPONENTS_ONLY`: Verifies no `Pow(base, exp)` has a negative exponent.

#### 13. `app/generators/sympy_pool.py` (Create)

*   **Type / Scope:** Two-Tier Numeric Probe + Bounded `100 ms` Symbolic Equivalence Grader.
*   **Rationale:** Rejects non-equivalent answers in $< 2\text{ ms}$ via a 5-point probe and isolates `sympy.simplify(u - t) == 0` behind a `100 ms` timeout so pathological symbolic expressions cannot block the FastAPI event loop.
*   **Proposed Changes:**
    *   Dataclass `GradingOutcome`: `is_correct: bool`, `reason: str` (`"MATCH"`, `"FORM_MISMATCH"`, `"VALUE_MISMATCH"`, `"TIMEOUT"`), `detail_message: str | None = None`.
    *   `verify_symbolic_equivalence(user_exprs: tuple[sympy.Expr, ...], target_exprs: tuple[sympy.Expr, ...], required_form: RequiredASTForm, timeout_ms: int = 100) -> GradingOutcome`:
        1. Run `validate_ast_form` on each expression in `user_exprs`; if invalid, return `GradingOutcome(is_correct=False, reason="FORM_MISMATCH", detail_message=msg)`.
        2. Run Tier 1 fast numeric probing at 5 deterministic points $x \in \{-2.3, -0.7, 0.5, 1.7, 3.1\}$ avoiding poles; if $\max |u(x_i) - t(x_i)| > 10^{-7}$, return `GradingOutcome(is_correct=False, reason="VALUE_MISMATCH")`.
        3. Execute `sympy.simplify(u - t) == 0` in a bounded worker with `timeout = timeout_ms / 1000.0`; if it exceeds `100 ms`, terminate/recycle the worker and return `GradingOutcome(is_correct=False, reason="TIMEOUT")`.

#### 14. `app/adaptive/placement.py` (Create)

*   **Type / Scope:** Multi-Strand Entropy-Minimizing DAG Bisection Engine.
*   **Rationale:** Conducts independent binary searches across the six canonical macro-strands up to the learner's effective grade ceiling $G_{\max}(L, M)$, persisting progress in `placement_sessions` and establishing a multi-dimensional mastery frontier in $\le 24$ questions.
*   **Proposed Changes:**
    *   `initialize_placement_priors(graph: ImmutableCAPSGraph, grade_ceilings: dict[MacroStrandEnum, int]) -> dict[str, float]`: Initializes $P(v) = 0.5$ for all $v$ with $\text{grade}(v) \le G_{\max}(L, M_v)$.
    *   `select_next_placement_node(graph: ImmutableCAPSGraph, node_priors: dict[str, float], grade_ceilings: dict[MacroStrandEnum, int], questions_asked: int) -> str | None`:
        *   Returns `None` if `questions_asked >= 24` or all strands have $U_M = \{v \in V_M \mid 0.10 < P(v) < 0.90\} = \emptyset$.
        *   Otherwise selects the strand $M^*$ with maximum $|U_{M^*}|$ and returns $v^* = \arg\min_{v \in U_{M^*}} ||\text{Ancestors}(v) \cap U_{M^*}| - |\text{Descendants}(v) \cap U_{M^*}||$.
    *   `update_placement_priors(graph: ImmutableCAPSGraph, node_priors: dict[str, float], pivot_node_id: str, is_correct: bool) -> dict[str, float]`:
        *   Updates $P(u) \leftarrow \max(P(u), 0.95)$ for all $u \in \{v^*\} \cup \text{Ancestors}(v^*)$ on `is_correct=True`, or $P(w) \leftarrow \min(P(w), 0.05)$ for all $w \in \{v^*\} \cup \text{Descendants}(v^*)$ on `is_correct=False`.
    *   `build_initial_learner_states_from_priors(graph: ImmutableCAPSGraph, learner_id: UUID, node_priors: dict[str, float], grade_ceilings: dict[MacroStrandEnum, int], now: datetime) -> list[LearnerNodeState]`:
        *   Seeds nodes with $P(v) \ge 0.90$ as `status = MASTERED`, `fsrs_stability = 14.0`, `fsrs_difficulty = 5.0`, `last_reviewed_at = now`, `next_due_at = now + timedelta(days=14)`, `consecutive_unassisted_passes = 2`.
        *   Seeds immediate frontier nodes ($P(v) < 0.90$, all prerequisites `MASTERED`, and $\text{grade}(v) \le G_{\max}(L, M_v)$) as `status = UNLOCKED`, and all remaining nodes as `status = LOCKED`.

#### 15. `app/adaptive/fsrs_fire.py` (Create)

*   **Type / Scope:** FSRS v5 Memory Scheduler + 24-Hour-Gated FIRe Implicit Credit Engine.
*   **Rationale:** Computes deterministic FSRS stability/difficulty updates and propagates fractional implicit credit (`0.5^d`) backward to ancestors with a strict 24-hour elapsed-time gate to prevent same-day stability explosions.
*   **Proposed Changes:**
    *   `compute_retrievability(stability: float, elapsed_days: float) -> float`:
        *   Returns $1.0$ if `stability <= 0` or `elapsed_days <= 0`, else $\left(1 + \frac{19}{81} \cdot \frac{\Delta t}{S}\right)^{-0.5}$.
    *   `compute_fsrs_next_state(stability: float, difficulty: float, rating: int, elapsed_days: float) -> tuple[float, float]`:
        *   Initial stability when `stability <= 0.0`: $S_0(1) = 0.4$, $S_0(2) = 1.2$, $S_0(3) = 3.2$, $S_0(4) = 8.0$ days.
        *   Difficulty update (clamped to $[1.0, 10.0]$): $D' = \text{clip}\left(D - 0.8 \cdot (rating - 3),\ 1.0,\ 10.0\right)$ with mean reversion $D_{\text{next}} = 0.9 \cdot D' + 0.1 \cdot 5.0$.
        *   Subsequent stability for recall (`rating in {2, 3, 4}` with retrievability $R = R(S, \Delta t)$ and hard factor $h = 0.45$ if `rating == 2` else $1.0$):
            $$S_{\text{next}}(S, D, R, rating) = S \cdot \left(1 + h \cdot e^{1.6} \cdot (11 - D) \cdot S^{-0.2} \cdot \left(e^{0.8 \cdot (1 - R)} - 1\right)\right)$$
        *   Lapse stability for `rating == 1` (`Again`):
            $$S_{\text{next}} = \max\left(0.4,\ 0.35 \cdot S^{0.7} \cdot D^{-0.3}\right)$$
    *   `apply_explicit_fsrs_review(state: LearnerNodeState, rating: int, review_time: datetime) -> LearnerNodeState`:
        *   Computes $\Delta t = \max(0.0, (review\_time - state.last\_reviewed\_at).total\_seconds() / 86400.0)$ if `state.last_reviewed_at` else $0.0$, updates $(S, D)$ via `compute_fsrs_next_state`, sets `last_reviewed_at = review_time`, and sets `next_due_at = review_time + timedelta(days=S)`.
    *   `propagate_fire_implicit_credit(graph: ImmutableCAPSGraph, target_node_id: str, ancestor_states: dict[str, LearnerNodeState], review_time: datetime) -> list[LearnerNodeState]`:
        *   For each ancestor $u$ at hop distance $d \in \{1, 2, 3\}$, adds $0.5^d$ to `u.implicit_credit_buffer`.
        *   **24-Hour Gate:** If `u.implicit_credit_buffer >= 1.0` and `u.last_reviewed_at is not None` and `(review_time - u.last_reviewed_at) >= timedelta(hours=24)`:
            *   Deducts `1.0` from `u.implicit_credit_buffer`.
            *   Computes $S_{\text{good}}, \_ = \text{compute\_fsrs\_next\_state}(u.fsrs\_stability, u.fsrs\_difficulty, 3, \Delta t_u)$.
            *   Updates $u.fsrs\_stability \leftarrow u.fsrs\_stability \cdot \left(1 + 0.35 \cdot \left(\frac{S_{\text{good}}}{u.fsrs\_stability} - 1\right)\right)$, sets `u.last_reviewed_at = review_time`, and sets `u.next_due_at = review_time + timedelta(days=u.fsrs_stability)` while keeping `u.fsrs_difficulty` unchanged.

#### 16. `app/adaptive/perseverance_fsm.py` (Create)

*   **Type / Scope:** Productive Perseverance Finite State Machine (`S0..S5`), Mastery Promotion & XP Calculator.
*   **Rationale:** Enforces Socratic scaffolding, mandatory retry on the active problem instance $P_1$, and mandatory completion of an unscaffolded sibling transfer problem $P_2$ before reducing cognitive level (`L1`) or regressing down the prerequisite tree.
*   **Proposed Changes:**
    *   Define XP award constants:
        *   `XP_S0_UNASSISTED_PASS = 10`
        *   `XP_S3_TRANSFER_PASS = 15`
        *   `XP_SCAFFOLDED_OR_L1_PASS = 5`
        *   `XP_PENALTY_OR_INTERCEPT = 0`
    *   `advance_perseverance_fsm(session: ActiveProblemSession, node_state: LearnerNodeState, eval_status: EvaluationStatusEnum, graph: ImmutableCAPSGraph, prerequisite_states: dict[str, LearnerNodeState], review_time: datetime) -> FSMTransitionResult`:
        *   Implements all 11 deterministic transitions in Section 5.4.
        *   On `FORMAT_INTERCEPT`: leaves `session.fsm_state`, `session.error_count_in_state`, and `node_state` completely unchanged (`xp_delta = 0`).
        *   On `S0_ACTIVE` + `CORRECT`: increments `node_state.consecutive_unassisted_passes += 1`, applies FSRS `Rating.Good (3)`, triggers `propagate_fire_implicit_credit`, awards `10 XP`, and promotes `node_state.status` to `MASTERED` if `node_state.consecutive_unassisted_passes >= 2` (else `IN_PROGRESS`).
        *   On `S3_TRANSFER_PROBLEM` + `CORRECT`: sets `node_state.status = MASTERED`, `node_state.consecutive_unassisted_passes = max(2, node_state.consecutive_unassisted_passes + 1)`, applies FSRS `Rating.Good (3)`, and awards `15 XP`.
        *   On `S4_DOWNGRADE_L1` + `INCORRECT`: transitions to `S5_PREREQ_REGRESS`, applies FSRS `Rating.Again (1)` on `node_state`, resets `consecutive_unassisted_passes = 0`, and selects weakest prerequisite $u^* = \arg\min_{u \in \text{Pre}(v)} R_u(t)$ (setting `u*.status = IN_PROGRESS` if `MASTERED` so the router serves $u^*$ next).

#### 17. `app/adaptive/router.py` (Create)

*   **Type / Scope:** Next-Node Adaptive Scheduler & Enrolled Grade Ceiling Enforcer.
*   **Rationale:** Selects the optimal node and cognitive level for practice while strictly enforcing the learner's **Enrolled Grade Ceiling** $G_{\max}(L, M) = \max(G_{\text{enrolled}}, \text{override\_max\_grade})$.
*   **Proposed Changes:**
    *   `get_effective_grade_ceilings(enrolled_grade: int, overrides: Sequence[LearnerStrandOverride]) -> dict[MacroStrandEnum, int]`.
    *   `unlock_eligible_successors(graph: ImmutableCAPSGraph, learner_states: dict[str, LearnerNodeState], grade_ceilings: dict[MacroStrandEnum, int]) -> list[str]`:
        *   Unlocks a `LOCKED` node $w$ if and only if all $u \in \text{Pre}(w)$ have `status == MASTERED` **and** $\text{grade}(w) \le G_{\max}(L, M_w)$.
    *   `select_next_practice_node(graph: ImmutableCAPSGraph, learner_states: dict[str, LearnerNodeState], grade_ceilings: dict[MacroStrandEnum, int], now: datetime) -> RoutingDecision`:
        1. Computes per-strand status (`GRADE_CEILING_REACHED` when every node $v$ in strand $M$ with $\text{grade}(v) \le G_{\max}(L, M)$ has `status == MASTERED`, else `ACTIVE`).
        2. **Priority 1 (Active Remediation / In-Progress Node):** If any node $v$ with $\text{grade}(v) \le G_{\max}(L, M_v)$ has `status == IN_PROGRESS`, select the lowest-grade (then topologically earliest) `IN_PROGRESS` node.
        3. **Priority 2 (Overdue FSRS Spaced-Repetition Review):** If any `MASTERED` node $v$ with $\text{grade}(v) \le G_{\max}(L, M_v)$ has retrievability $R_v(\text{now}) < 0.90$ (or `next_due_at <= now`), select the node with the lowest retrievability $R_v(\text{now})$.
        4. **Priority 3 (Unlocked Frontier Progression):** Among strands with status `ACTIVE`, select the strand with the fewest `MASTERED` nodes (for balanced multi-strand progression) and pick its lowest-grade, topologically earliest `UNLOCKED` node $v$.
        5. **Initial Cognitive Level Rule:** Assigns `cognitive_level = 2` (`L2_ROUTINE`) if `state.consecutive_unassisted_passes == 0`, and `cognitive_level = 3` (`L3_COMPLEX`) if `state.consecutive_unassisted_passes >= 1`.

#### 18. `app/generators/base.py` and `app/generators/registry.py` (Create)

*   **Type / Scope:** Procedural Generator Contracts & Two-Tier Node Template Registry.
*   **Rationale:** Defines the Pydantic schemas for generated problems, Socratic steps, visual payloads, and single-line Euclidean proof lines, and resolves every `node_id` in the 605-node graph via a two-tier lookup: (1) exact `node_id` overrides for flagship CUJ/topic nodes, and (2) parametric `(macro_strand, assessment_modality, grade)` family fallback generators.
*   **Proposed Changes:**
    *   In `app/generators/base.py`:
        *   Define `EuclideanProofLinePrompt(BaseModel)` with `line_number: int`, `statement_template_latex: str`, and `allowed_reason_bank: list[str]`.
        *   Define `VerifiedEuclideanProofLine(BaseModel)` with `line_number: int`, `statement_latex: str`, `reason_display_sa: str`, and `rendered_single_line_latex: str`.
        *   Define `CartesianGraphPayload`, `EuclideanSVGPayload`, `StatisticsChartPayload`, and discriminated union `VisualPayload`.
        *   Define `GeneratedProblemBundle` (containing client-safe prompt, `VisualPayload | None`, `EuclideanProofLinePrompt | None`, and server-only `canonical_solution` + `socratic_steps`).
    *   In `app/generators/registry.py`:
        *   Implement `@register_node_generator(*node_ids: str)` for exact `node_id` templates and `@register_family_generator(macro_strand, modality)` so all 605 CAPS nodes are deterministically routable at all times.

#### 19. `app/generators/algebraic/templates.py` (Create)

*   **Type / Scope:** SymPy Procedural Generators for `nor`, `pfa`, `alg`, `pat`, `fin`, and `cal`.
*   **Rationale:** Instantiates randomized, pedagogically constrained arithmetic, algebraic, financial, sequence, and calculus problems (including flagship templates for `gr7_nor_021`, `gr9_pfa_009`, `gr9_pfa_018`, `gr10_alg_007` quadratic factorisation with `RequiredASTForm.FACTORED_PRODUCT`, and `gr10_alg_011` algebraic fractions) with 3 Socratic scaffolding steps and sibling transfer problem cloning (`generate_sibling_transfer_problem()`).
*   **Proposed Changes:**
    *   Implement parameterized SymPy generators across cognitive levels `L1..L4`, formatting all numbers and expressions via `sympy_to_sa_latex`.

#### 20. `app/generators/visual/templates.py` (Create)

*   **Type / Scope:** Parametric Visual JSON Generators for `fnc`, `ana`, `trg`, `mea`, `dth`, `sta`, and `prb`.
*   **Rationale:** Produces compact (`< 15 KB`) structured JSON payloads for Cartesian function sketching/interpretation (including Grade 12 logarithms and cubic polynomials under `gr12_fnc_*`), analytical geometry midpoint/gradient tasks (`gr10_ana_002` expecting semicolon-delimited `(2,5; -1,25)`), trig graphs, and statistics charts.
*   **Proposed Changes:**
    *   Implement `CartesianGraphGenerator`, `AnalyticalGeometryGenerator`, `TrigGraphGenerator`, and `StatisticsChartGenerator` with strict SA semicolon coordinate labels and decimal commas.

#### 21. `app/generators/geometry_proofs/templates.py` (Create)

*   **Type / Scope:** Single-Line Euclidean Geometry Proof Generator & Grader (`ssg`, `geo`).
*   **Rationale:** Generates geometry diagrams (`EuclideanSVGPayload`) and single-line statement-plus-reason proof steps matching South African DBE school conventions ($\text{statement} \quad [\text{reason}]$ on the exact same line, including `gr11_geo_004` circle geometry riders).
*   **Proposed Changes:**
    *   Define official DBE CAPS reason bank constants (`[co-int. \angle\text{s}; AB \parallel CD]`, `[\text{alt. } \angle\text{s}; AB \parallel CD]`, `[\angle \text{ at centre } = 2 \times \angle \text{ at circumf.}]`, `[\text{tan-chord theorem}]`, `[\text{opp. } \angle\text{s of cyclic quad}]`, `[\text{SAS}]`, `[\text{AAA}]`, etc.).
    *   Implement `render_single_line_proof_step(statement_latex: str, reason_code: str) -> str` returning `f"{statement_latex} \\quad [{DBE_REASONS[reason_code]}]"`.
    *   Implement `grade_proof_line(raw_statement: str, selected_reason_code: str, expected_ast: sympy.Expr, expected_reason_code: str) -> GradingOutcome`.

#### 22. `app/api/placement.py`, `app/api/practice.py`, `app/api/sync.py`, `app/api/curriculum.py`, and `app/api/teacher.py` (Create)

*   **Type / Scope:** FastAPI Route Handlers.
*   **Rationale:** Exposes the seven REST endpoints documented in Section 7 of the Technical Plan with strict Pydantic request/response schemas and server-authoritative grading.
*   **Proposed Changes:**
    *   `placement.py`: `POST /v1/placement/session` (creates `PlacementSession` row and returns initial pivot question without `current_correct_option_id`) and `POST /v1/placement/answer` (grades selected option against `PlacementSession.current_correct_option_id`, updates `node_priors`, and seeds `learner_node_states` upon completion).
    *   `practice.py`: `GET /v1/practice/next` (enforcing Enrolled Grade Ceiling) and `POST /v1/practice/submit` (idempotent by `event_id`; executes Stage 1 `FORMAT_INTERCEPT`, Stage 2 AST form + SymPy/proof grading, Perseverance FSM transitions, and 24h-gated FIRe updates).
    *   `sync.py`: `POST /v1/sync/events` (accepts `events: list[PracticeSubmitRequest]` sorted by `client_timestamp`, checks `fsrs_review_events` for existing `event_id`s to skip duplicates via `ON CONFLICT (event_id) DO NOTHING`, and replays each new attempt through `submit_practice_attempt` so zero client-supplied grading fields are trusted).
    *   `curriculum.py`: `GET /v1/curriculum/frontier` (returning per-strand mastery, `GRADE_CEILING_REACHED` flags, and node retrievability overlay).
    *   `teacher.py`: `PUT /v1/teacher/learners/{learner_id}/grade-override` (protected by `require_teacher_role` dependency verifying the Bearer JWT `role == "teacher"` claim; upserts `LearnerStrandOverride` and calls `unlock_eligible_successors` to unlock cross-grade bridge nodes up to `override_max_grade`).

#### 23. `app/main.py` (Create)

*   **Type / Scope:** FastAPI Application Entrypoint & Lifespan Manager.
*   **Rationale:** Loads and validates the 605-node `ImmutableCAPSGraph` into `app.state.caps_graph` and initializes the SymPy worker pool on startup, shutting it down cleanly on exit.
*   **Proposed Changes:**
    *   Define `lifespan(app: FastAPI)` context manager.
    *   Register `/v1/placement`, `/v1/practice`, `/v1/sync`, `/v1/curriculum`, `/v1/teacher`, and `GET /healthz`.

#### 24. `scripts/seed_curriculum.py` (Create)

*   **Type / Scope:** CLI Seeding & Graph Audit Script.
*   **Rationale:** Allows operators and CI pipelines to validate the 8 CAPS JSON files and seed Supabase PostgreSQL from the command line.
*   **Proposed Changes:**
    *   Run `load_and_validate_seed_files()`, print per-phase node/edge counts (`259 + 194 + 152 = 605`), and execute `seed_curriculum_to_db()`.

#### 25. `tests/conftest.py`, `tests/test_curriculum_graph.py`, `tests/test_sa_notation_and_grading.py`, `tests/test_adaptive_routing.py`, and `tests/test_api_integration.py` (Create)

*   **Type / Scope:** Automated Unit & Integration Test Suite.
*   **Rationale:** Verifies every architectural invariant, edge case, and CUJ end to end against an ephemeral `aiosqlite` database and the real 8 workspace JSON files.
*   **Proposed Changes:**
    *   `test_curriculum_graph.py`: Asserts 605 nodes (`gr11_fin_005` synthesized and 206 FET disk entries filtered to the 152 canonical FET target IDs), set-union merging of `bridge_edges_6_7.json`, `bridge_edges_9_10.json`, and `CANONICAL_SUPPLEMENTAL_EDGES` (`100%` of Grade 5–12 nodes satisfy `in_degree >= 1`), DAG acyclicity, and Grade 12 logarithms/cubics mapped under `gr12_fnc_*`.
    *   `test_sa_notation_and_grading.py`: Tests `FORMAT_INTERCEPT` on `3.14`, `(2, 3)`, and `10,000` (asserting zero FSRS/FSM penalty); tests SA post-formatting (`3{,}14`, `10\ 000`, `(2{,}5;\ -1{,}25)`); tests Stage 1 exponent guard rejecting `x**(99**99)` (`|exponent| > 20`); tests `FACTORED_PRODUCT` and `COMPLETED_SQUARE` on un-evaluated ASTs (`evaluate=False`) rejecting unfactorised prompt echoes; tests single-line Euclidean proof grading and rendering; tests `100 ms` worker timeout recovery.
    *   `test_adaptive_routing.py`: Tests multi-strand placement convergence in $\le 24$ questions for asymmetric learners (verifying `last_reviewed_at` is initialized); tests **Enrolled Grade Ceiling** capping a Grade 9 learner at `gr9_pfa_018` (`GRADE_CEILING_REACHED` on `FUNCTIONS_PATTERNS_CALCULUS`) and unlocking `gr10_fnc_002` only after teacher override; tests 24-hour FIRe credit gating across 50 same-day exercises; tests `S0 -> S1 -> S2 -> S3 -> S4 -> S5` Perseverance FSM transitions and sibling transfer verification.
    *   `test_api_integration.py`: Tests all 7 FastAPI endpoints using `httpx.AsyncClient`, verifying zero `canonical_solution` leakage in responses, `403 Forbidden` when a non-teacher calls `PUT /v1/teacher/learners/{learner_id}/grade-override`, and idempotent server-side grading replay of queued `PracticeSubmitRequest` batches (`UUIDv7`) in `POST /v1/sync/events`.

#### 26. `README.md` (Modify)

*   **Type / Scope:** Project Documentation.
*   **Rationale:** Documents local setup, environment variables, curriculum seeding (`python -m scripts.seed_curriculum`), running the FastAPI server, and running the test suite.
*   **Proposed Changes:** Add architecture overview, setup instructions, and verification commands.

---

### Verification Plan

*   **Static Analysis & Linting:** `ruff check app scripts tests` and `ruff format --check app scripts tests` (must exit with code `0`).
*   **Curriculum Graph Integrity Check:** `python -m scripts.seed_curriculum --validate-only` (must verify `605` nodes, `0` cycles, `0` orphan target/prerequisite IDs, `in_degree >= 1` for all Grade 5–12 nodes, and set-union bridge merging).
*   **Unit & Integration Tests:** `pytest -v --cov=app --cov-report=term-missing`
*   **Test Coverage Requirement:** $\ge 90\%$ line and branch coverage across `app/curriculum/`, `app/notation/`, `app/adaptive/`, `app/generators/`, and `app/api/`.
*   **End-to-End CUJ Verification:** Automated test runners in `tests/test_api_integration.py` executing CUJ 1 through CUJ 6 against an ephemeral database and asserting latency ($p95 < 150\text{ ms}$) and zero client-side answer exposure.

--------------------------------------------------------------------------------

<!-- Provenance: Indicates initial structural drafting via the Elephant-Goldfish Model (EGM). -->

*Drafted with the Elephant-Goldfish Model (EGM)*
