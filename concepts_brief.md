# Axiom Adaptive Mathematics Engine Backend

* **Author:** GitGeekNewbee
* **Date:** 2026-11-01

## Overview

Axiom is a Python and FastAPI backend for South African CAPS Mathematics covering Grades 4 through 12 across a continuous 605-node curriculum directed acyclic graph (DAG). It tracks learner memory using the Free Spaced Repetition Scheduler (FSRS) coupled with Fractional Implicit Repetition (FIRe), conducts multi-strand diagnostic placement across independent mathematical strands, and generates practice and diagnostic questions procedurally using SymPy and parameterized JSON visual payloads.

The backend serves a Next.js web client. Answer verification executes exclusively server-side in FastAPI so answer keys and hashes are never exposed to browser inspection tools. In the browser, IndexedDB operates strictly as an append-only offline queue for immutable, time-stamped FSRS review logs and interaction telemetry that sync to Supabase PostgreSQL upon reconnection. All generated prompts, visual graphs, geometric proofs, and graded student inputs enforce South African Department of Basic Education (DBE) conventions: decimal commas (`3,14`), semicolon separators for coordinate pairs, intervals, and sets (`(2,5; -1,25)`), non-breaking spaces for thousand separators (`10 000`), and single-line geometric proof statements paired with their bracketed geometric reasons on the exact same line. When a learner struggles on a medium-order thinking problem, the routing state machine enforces productive perseverance by delivering Socratic scaffolding and requiring the learner to re-attempt the task and pass an unscaffolded transfer problem before lowering cognitive complexity or regressing down the prerequisite tree.

---

## Analysis

### 1. 605-Node Curriculum Graph Topology & Ingestion Rules

The CAPS curriculum dataset spans three educational phases across eight JSON seed files in the repository:

| Phase | Grades | Node Count | Source Files | Strand Prefixes |
| :--- | :--- | :--- | :--- | :--- |
| **Intermediate Phase (GET)** | 4–6 | 259 nodes | [caps_nodes_4_6.json](file:///c:/Users/Hagan/Desktop/axiom-math-engine/caps_nodes_4_6.json), [caps_edges_4_6.json](file:///c:/Users/Hagan/Desktop/axiom-math-engine/caps_edges_4_6.json) | `nor`, `pfa`, `ssg`, `mea`, `dth` |
| **Senior Phase (GET)** | 7–9 | 194 nodes | [caps_nodes_7_9.json](file:///c:/Users/Hagan/Desktop/axiom-math-engine/caps_nodes_7_9.json), [caps_edges_7_9.json](file:///c:/Users/Hagan/Desktop/axiom-math-engine/caps_edges_7_9.json), [bridge_edges_6_7.json](file:///c:/Users/Hagan/Desktop/axiom-math-engine/bridge_edges_6_7.json) | `nor`, `pfa`, `ssg`, `mea`, `dth` |
| **FET Phase** | 10–12 | 152 nodes | [caps_nodes_10_12.json](file:///c:/Users/Hagan/Desktop/axiom-math-engine/caps_nodes_10_12.json), [caps_edges_10_12.json](file:///c:/Users/Hagan/Desktop/axiom-math-engine/caps_edges_10_12.json), [bridge_edges_9_10.json](file:///c:/Users/Hagan/Desktop/axiom-math-engine/bridge_edges_9_10.json) | `alg` (Gr 10–11), `pat`, `fnc` (includes Gr 12 logarithms and cubic polynomials), `fin`, `trg`, `ana`, `geo`, `sta`, `prb`, `cal` (Gr 12) |
| **Total Continuous Graph** | **4–12** | **605 nodes** | **3 Node Files + 3 Phase Edge Files + 2 Bridge Edge Files** | **5 GET Strands $\to$ 10 FET Strands** |

#### Graph Ingestion & Validation Invariants
1. **605-Node Alignment:** Across Grades 4–12, the graph comprises 259 Intermediate Phase nodes, 194 Senior Phase nodes, and 152 FET Phase nodes (`259 + 194 + 152 = 605` total nodes). Under CAPS, Grade 12 does not have a standalone `alg` strand because logarithmic functions, inverses, and third-degree polynomials are classified under Functions (`gr12_fnc_*`) and Differential Calculus (`gr12_cal_*`).
2. **Set-Union Edge Merging:** Boundary nodes in Grade 7 and Grade 10 appear as `target_id` in both their intra-phase edge file and their cross-phase bridge file (for example, `gr7_nor_011` receives intra-grade prerequisites from [caps_edges_7_9.json](file:///c:/Users/Hagan/Desktop/axiom-math-engine/caps_edges_7_9.json) and Grade 6 prerequisites from [bridge_edges_6_7.json](file:///c:/Users/Hagan/Desktop/axiom-math-engine/bridge_edges_6_7.json)). The seeding pipeline inserts directed pairs `(prerequisite_id, target_id)` into a normalized `curriculum_edges` table using a set union so bridge edges never overwrite intra-grade edges.
3. **Startup DAG Verification:** On FastAPI startup, the backend loads all 605 nodes and their directed edges from Supabase PostgreSQL into a process-wide immutable `networkx.DiGraph` (`< 500 KB` in memory) and asserts:
   * `nx.is_directed_acyclic_graph(G)` is `True`.
   * Zero dangling `prerequisite_id` or `target_id` references exist.
   * All Grade 5–12 nodes have `in_degree >= 1`.

---

### 2. System Architecture, Server-Authoritative Verification, and IndexedDB Event Queue

```mermaid
flowchart TD
    subgraph Client["Next.js Web Client (Browser)"]
        UI["SA Math Keypad & Problem View<br/>(3,14 | (2,5; -1,25) | 10 000)"]
        Visuals["SVG Geometry, Inline Proof & Chart Renderer"]
        IDB[("IndexedDB Append-Only Queue<br/>Time-Stamped FSRS Logs & Telemetry")]
    end

    subgraph Backend["Python / FastAPI Backend"]
        API["FastAPI Routers<br/>(/v1/placement, /v1/practice, /v1/sync)"]
        SANotation["SA Pre-Parser & Post-Formatter<br/>(Stage 1 FORMAT_INTERCEPT)"]
        Verifier["Server-Side Answer & Proof Grader<br/>(Stage 2 AST Form Check + SymPy Pool)"]
        Perseverance["Productive Perseverance FSM<br/>(Active -> Socratic Retry -> Transfer -> Downgrade -> Regress)"]
        Adaptive["Multi-Strand Bisection + FIRe/FSRS Router"]
        Generators["Hybrid Generator Pipeline<br/>(SymPy + Parametric Visual & Proof JSON)"]
        NX[("In-Memory NetworkX DiGraph<br/>(605-Node Continuous CAPS DAG)")]
    end

    subgraph Database["Supabase PostgreSQL"]
        GraphDB[("curriculum_nodes (605)<br/>curriculum_edges")]
        StateDB[("profiles & xp_ledger<br/>learner_node_states<br/>fsrs_review_events")]
    end

    GraphDB -->|"Startup Load & Validation"| NX
    UI -->|"Submit Step / Answer"| API
    Visuals --> UI
    UI -->|"Append Immutable Telemetry & Review Logs"| IDB
    IDB -->|"Push Time-Stamped Event Logs on Reconnect"| API
    API --> SANotation
    SANotation --> Verifier
    Verifier --> Perseverance
    Perseverance <--> Adaptive
    Adaptive <--> NX
    Adaptive <--> StateDB
    Perseverance --> Generators
```

#### Server-Side Answer Verification & Conflict-Free Sync
1. **Zero Client-Side Answer Exposure:** Problem payloads sent to the Next.js client contain only the formatted prompt, visual/diagram parameters, and current step metadata. Solutions, answer hashes, and future Socratic hints remain on the FastAPI server so learners cannot extract answers via browser DevTools.
2. **Append-Only IndexedDB Event Queue:** The browser's IndexedDB stores immutable, client-timestamped review and telemetry events (`event_id` UUIDv7, `client_timestamp`, `learner_id`, `node_id`, `problem_instance_id`, `fsm_state`, `duration_ms`). When connectivity drops or fluctuates, events queue locally in IndexedDB and flush in chronological order to `POST /v1/sync/events` upon reconnection. Because state transitions are derived from time-stamped append-only logs keyed by idempotent UUIDv7 identifiers, out-of-order multi-device or reconnect conflicts are prevented natively.

#### Supabase PostgreSQL Schema
1. **`curriculum_nodes`**:
   * `id` (`TEXT PRIMARY KEY`, e.g., `gr10_alg_001`)
   * `grade` (`SMALLINT NOT NULL CHECK (grade BETWEEN 4 AND 12)`)
   * `topic` (`TEXT NOT NULL`)
   * `strand_key` (`TEXT NOT NULL` — canonical strand identifier mapping GET to FET strands: `ALGEBRA`, `PATTERNS_FUNCTIONS`, `FINANCE`, `TRIGONOMETRY`, `ANALYTICAL_GEOMETRY`, `EUCLIDEAN_GEOMETRY`, `MEASUREMENT`, `STATISTICS_DATA`, `PROBABILITY`, `CALCULUS`)
   * `exam_paper` (`SMALLINT NULL` — `1` or `2` for FET Grades 10–12)
   * `micro_concept` (`TEXT NOT NULL`)
   * `assessment_modality` (`TEXT NOT NULL` — `SYMPY_SYMBOLIC`, `SYMPY_NUMERIC`, `VISUAL_PARAMETRIC_JSON`, `EUCLIDEAN_INLINE_PROOF`, `CONCEPTUAL_MC`)
2. **`curriculum_edges`**:
   * `prerequisite_id` (`TEXT REFERENCES curriculum_nodes(id)`)
   * `target_id` (`TEXT REFERENCES curriculum_nodes(id)`)
   * `edge_type` (`TEXT NOT NULL` — `INTRA_PHASE` or `BRIDGE`)
   * `implicit_weight` (`REAL NOT NULL DEFAULT 0.5`)
   * `PRIMARY KEY (prerequisite_id, target_id)`
3. **`learner_node_states`**:
   * `learner_id` (`UUID REFERENCES profiles(id)`)
   * `node_id` (`TEXT REFERENCES curriculum_nodes(id)`)
   * `status` (`TEXT NOT NULL` — `LOCKED`, `UNLOCKED`, `IN_PROGRESS`, `MASTERED`)
   * `fsrs_stability` (`REAL NOT NULL DEFAULT 0.0`)
   * `fsrs_difficulty` (`REAL NOT NULL DEFAULT 5.0`)
   * `last_reviewed_at` (`TIMESTAMPTZ NULL`)
   * `next_due_at` (`TIMESTAMPTZ NULL`)
   * `implicit_credit_buffer` (`REAL NOT NULL DEFAULT 0.0`)
   * `PRIMARY KEY (learner_id, node_id)`
4. **`fsrs_review_events`** (Immutable Append-Only Log):
   * `event_id` (`UUID PRIMARY KEY` — client-generated UUIDv7)
   * `learner_id` (`UUID NOT NULL`)
   * `node_id` (`TEXT NOT NULL`)
   * `problem_instance_id` (`UUID NOT NULL`)
   * `cognitive_level` (`SMALLINT NOT NULL` — `1` Knowledge, `2` Routine, `3` Complex, `4` Problem Solving)
   * `fsm_state` (`TEXT NOT NULL`)
   * `raw_input` (`TEXT NOT NULL`)
   * `evaluation_status` (`TEXT NOT NULL` — `CORRECT`, `INCORRECT`, `FORMAT_INTERCEPT`)
   * `response_time_ms` (`INTEGER NOT NULL`)
   * `client_timestamp` (`TIMESTAMPTZ NOT NULL`)
   * `server_received_at` (`TIMESTAMPTZ NOT NULL DEFAULT NOW()`)

---

### 3. Adaptive Routing: Multi-Strand Placement, FIRe/FSRS, and Productive Perseverance

#### A. Multi-Strand Diagnostic Placement Engine
A learner's proficiency across mathematical strands is multi-dimensional: a Grade 11 student may be at Grade 11 level in Algebra (`gr11_alg_*`) while sitting at a Grade 8 level in Euclidean Geometry (`gr8_ssg_*`).
* **Strand-Partitioned Subgraphs:** The placement engine slices the 605-node `NetworkX` DAG (up to the learner's enrolled grade) into independent strand chains (`ALGEBRA_NUMBERS`, `FUNCTIONS_PATTERNS`, `EUCLIDEAN_GEOMETRY_MEASUREMENT`, `TRIGONOMETRY_ANALYTICAL`, `FINANCE`, `DATA_STATISTICS_PROBABILITY`).
* **Independent Binary Search / Information-Gain Routing:**
  * Within each strand subgraph, every unverified node $v$ is initialized with mastery prior $P(v) = 0.5$.
  * For each strand, the engine selects the pivot node $v^*$ that bisects the strand's remaining uncertain ancestor/descendant chain (maximizing expected Shannon entropy reduction):
    $$v^* = \arg\min_{v \in \text{Strand}} \left| |\text{UncertainAncestors}_{\text{Strand}}(v)| - |\text{UncertainDescendants}_{\text{Strand}}(v)| \right|$$
  * Passing $v^*$ marks all ancestors of $v^*$ (including cross-strand prerequisites) as mastered ($P \ge 0.95$); failing $v^*$ marks all descendants of $v^*$ as unmastered ($P \le 0.05$).
  * The diagnostic terminates per strand as soon as that strand's frontier converges, outputting a **multi-dimensional mastery frontier** across all CAPS topics.

#### B. FIRe Implicit Credit with 24-Hour Stability Gating
* **Explicit FSRS Update:** Answering node $v$ on the first attempt without hints updates $(S_v, D_v)$ using standard FSRS equations.
* **Implicit Credit Accumulation:** Passing node $v$ unassisted traverses `nx.ancestors(G, v)` up to 3 hops back. Each ancestor $u$ at hop distance $d \in \{1, 2, 3\}$ accumulates fractional credit $\Delta c_u = 0.5^d$ into `u.implicit_credit_buffer`.
* **24-Hour Gated Stability Extension:** To prevent exponential stability explosions when a learner completes multiple exercises in a single day, `u.implicit_credit_buffer` only converts into a stability increase when `implicit_credit_buffer >= 1.0` **and** `NOW() - u.last_reviewed_at >= 24 hours`. When triggered, `implicit_credit_buffer` decreases by `1.0`, `u.last_reviewed_at` updates to `NOW()`, and $S_u$ extends by $S'_u = S_u \cdot (1 + 0.35 \cdot \Delta S_{\text{FSRS}})$ without altering $D_u$.

#### C. Productive Perseverance & Socratic Scaffolding State Machine
When a learner struggles on a medium-order thinking problem (`L2_ROUTINE` or `L3_COMPLEX`), the adaptive router enforces perseverance before lowering the cognitive level or dropping down the prerequisite tree:

```mermaid
stateDiagram-v2
    [*] --> S0_ACTIVE: Serve L2/L3 Problem Instance P1 on Node v
    S0_ACTIVE --> MASTERED: Correct on 1st Try (Full FSRS Good + Ancestor FIRe Credit)
    S0_ACTIVE --> S0_ACTIVE: Stage 1 FORMAT_INTERCEPT (Syntax Nudge, Zero Penalty)
    S0_ACTIVE --> S1_SOCRATIC_RETRY: Math Error #1 on P1 (Deliver Socratic Scaffolding + Require Re-Attempt on P1)
    S1_SOCRATIC_RETRY --> S2_SOCRATIC_GUIDED: Error #2 on P1 (Step-by-Step Guided Breakdown of P1)
    S1_SOCRATIC_RETRY --> S3_TRANSFER_PROBLEM: Correct Retry on P1 (FSRS Hard, Queue Unscaffolded Sibling P2)
    S2_SOCRATIC_GUIDED --> S3_TRANSFER_PROBLEM: Complete Guided Steps on P1 (FSRS Hard, Queue Unscaffolded Sibling P2)
    S3_TRANSFER_PROBLEM --> MASTERED: Pass Unscaffolded Sibling Problem P2 at Same Level L2/L3
    S3_TRANSFER_PROBLEM --> S4_DOWNGRADE_L1: Fail Unscaffolded Sibling Problem P2
    S2_SOCRATIC_GUIDED --> S4_DOWNGRADE_L1: Fail Guided Breakdown on P1
    S4_DOWNGRADE_L1 --> S0_ACTIVE: Pass L1 Knowledge Task on Node v (Re-Attempt L2/L3)
    S4_DOWNGRADE_L1 --> S5_PREREQ_REGRESS: Fail L1 Task on Node v (Drop to Weakest Prerequisite u in Pre(v))
```

1. **Mandatory Re-Attempt With Socratic Scaffolding (`S1_SOCRATIC_RETRY` $\to$ `S2_SOCRATIC_GUIDED`):** On an initial error on problem instance $P_1$, the engine does not switch nodes or lower difficulty. It returns targeted Socratic scaffolding (highlighting the relevant invariant, formula, or first sub-step) and requires the learner to re-attempt $P_1$.
2. **Mandatory Unscaffolded Sibling Transfer Problem (`S3_TRANSFER_PROBLEM`):** Once the learner solves $P_1$ using Socratic scaffolding, the system records an FSRS `Rating.Hard` update (with zero ancestor FIRe trickle) and immediately serves a fresh, unscaffolded sibling problem $P_2$ generated from the same template and cognitive level (`L2`/`L3`). The learner must pass $P_2$ unassisted to prove mastery.
3. **Cognitive Downgrade Before Prerequisite Regression (`S4_DOWNGRADE_L1` $\to$ `S5_PREREQ_REGRESS`):** Only if the learner fails the scaffolded steps or fails the transfer problem $P_2$ does the engine reduce cognitive complexity to `L1_KNOWLEDGE` on the same node $v$. Only if the learner also fails at `L1_KNOWLEDGE` does the router regress them down the prerequisite tree to the weakest prerequisite $u^* \in \text{Pre}(v)$.

---

### 4. SymPy Procedural Generation, SA Notation, and Single-Line Geometric Proofs

#### A. Strict South African CAPS Formatting & Two-Stage Parsing
Every string entering or leaving the Python/SymPy pipeline is processed by `app/notation/sa_caps.py`:
1. **Post-Formatting Rules (Server $\to$ Client):**
   * **Decimal commas:** All floating-point and decimal representations render with a comma (`3,14`, `-0,75`), emitted in LaTeX as `3{,}14` to suppress post-comma spacing.
   * **Space thousand separators:** Digits in whole and decimal numbers with 4+ integer digits are grouped in triads separated by non-breaking spaces (`10 000`, `1 250 500,25`).
   * **Semicolon delimiters:** Coordinate pairs, function ordered pairs, intervals, and sets use semicolons exclusively (`(2,5; -1,25)`, $x \in [-3,5; 4]$, $\{1,5;\ 3;\ 4,5\}$).
2. **Pre-Parsing Rules (Client $\to$ Server):**
   * **Stage 1 (`FORMAT_INTERCEPT` — Zero Penalty):** Before mathematical grading, the lexer inspects `raw_input` for Anglo formatting habits (such as a decimal period `3.14`, comma-delimited coordinates `(2, 3)`, or comma thousand separators `10,000`). If detected, the endpoint returns `evaluation_status: "FORMAT_INTERCEPT"` with a specific formatting nudge. The learner's FSRS stability, difficulty, and Perseverance FSM attempt counters remain untouched.
   * **Stage 2 (AST Conversion):** Valid SA strings have thousand-separator spaces stripped, semicolon delimiters split into tuple tokens, and decimal commas converted to exact `sympy.Rational` objects via a bounded AST whitelist parser (no `eval()`).

#### B. Structural AST Form Assertions + Bounded SymPy Verification
To prevent `sympy.simplify(user_expr - target_expr) == 0` from marking unsimplified or unfactorised echoes of the prompt as correct:
1. **Structural AST Form Check:** Each generator specifies a `RequiredForm` validator (`FACTORED_PRODUCT`, `COMPLETED_SQUARE`, `SINGLE_FRACTION`, `EXACT_SURD`, `STANDARD_POLYNOMIAL`, `SCIENTIFIC_NOTATION`). The AST structure of `user_expr` is verified before equivalence testing.
2. **Two-Step Equivalence Check:** The grader evaluates `user_expr` and `target_expr` at 5 deterministic numeric probe points first (`< 2 ms`), followed by bounded `sympy.simplify` verification inside a process worker pool with a 100 ms timeout.

#### C. Single-Line South African Geometric Proof Layout
In South African CAPS Euclidean Geometry (Grades 4–12 `ssg` and `geo` strands), every deductive statement must carry its formal DBE-approved reason in brackets on the **exact same line**:
$$\hat{A}_1 + \hat{B} = 180^\circ \quad [\text{co-int. } \angle\text{s; } AB \parallel CD]$$
$$\triangle ABC \equiv \triangle DEF \quad [\text{SAS}]$$
$$\hat{P}_1 = \hat{Q}_2 \quad [\text{tan-chord theorem}]$$
* **Backend Contract (`EuclideanProofStep`):** Both generated worked solutions, Socratic scaffolding steps, and interactive proof-construction tasks enforce a unified single-line schema:
  ```json
  {
    "line_number": 1,
    "statement_latex": "\\hat{A}_1 + \\hat{B} = 180^\\circ",
    "reason_code": "CO_INT_ANGLES_PARALLEL",
    "reason_display_sa": "[co-int. \\angle\\text{s}; AB \\parallel CD]",
    "rendered_single_line_latex": "\\hat{A}_1 + \\hat{B} = 180^\\circ \\quad [\\text{co-int. } \\angle\\text{s; } AB \\parallel CD]"
  }
  ```
* In practice and Socratic proof steps, the learner completes or selects both the `statement` and its inline `[reason]` on a single horizontal row, and a proof step is graded `CORRECT` only when both the algebraic/geometric relation and the accompanying CAPS reason match on that line.

---

### 5. FastAPI API Contract Summary

| Endpoint | Method | Responsibility |
| :--- | :--- | :--- |
| `/v1/placement/session` | `POST` | Start or resume a multi-strand diagnostic session; returns the next high-information-gain pivot question for an active strand. |
| `/v1/placement/answer` | `POST` | Verify a diagnostic answer server-side, update ancestor/descendant probabilities along the strand, and return the next question or the multi-dimensional mastery frontier. |
| `/v1/practice/next` | `GET` | Route the learner to their highest-priority node (via FSRS due queue + FIRe frontier) and generate a problem instance (without exposing answer keys). |
| `/v1/practice/submit` | `POST` | Run Stage 1 `FORMAT_INTERCEPT`, Stage 2 AST form + SymPy/proof verification, advance the Perseverance FSM (`S0` $\to$ `S1..S5`), update FSRS + 24h-gated FIRe credit in Supabase, and return Socratic scaffolding or the transfer problem. |
| `/v1/sync/events` | `POST` | Ingest time-stamped `fsrs_review_events` and telemetry batches from the client's IndexedDB queue idempotently by `event_id`. |
| `/v1/curriculum/frontier` | `GET` | Return the 605-node graph metadata and the learner's per-strand mastery and FSRS retrievability overlay. |

---

## Goals vs. Non-Goals

* **In-Scope Goals:**
  * Ingest the 605-node continuous CAPS curriculum graph (259 Grades 4–6, 194 Grades 7–9, 152 Grades 10–12) into Supabase PostgreSQL and load it into an in-memory `NetworkX` `DiGraph` on FastAPI startup.
  * Implement Multi-Strand Placement Testing that runs independent binary searches / entropy minimization across distinct curriculum strands to establish a multi-dimensional mastery frontier bounded by the learner's `enrolled_grade`.
  * Enforce an **Enrolled Grade Ceiling** per curriculum strand: when a learner masters all nodes in a strand up to their `enrolled_grade` (for example, a Grade 9 learner mastering all Grade 9 nodes in a strand), cap new node progression in that strand and do not unlock next-grade/next-phase nodes (such as Grade 10 FET nodes) unless explicitly overridden by a teacher (`teacher_grade_override`).
  * Implement FSRS scheduling coupled with 24-hour-gated FIRe implicit credit propagation across ancestor nodes.
  * Implement the Productive Perseverance state machine requiring Socratic scaffolding, a mandatory re-attempt on the active problem, and an unscaffolded sibling transfer problem before downgrading cognitive level or regressing down the prerequisite tree.
  * Execute all answer verification server-side in FastAPI while using IndexedDB strictly as an append-only offline queue for immutable, time-stamped FSRS review logs and telemetry.
  * Enforce South African mathematical formatting (`3,14`, `10 000`, `(2,5; -1,25)`) via pre-parsing (`FORMAT_INTERCEPT`) and post-formatting, plus Stage 2 structural AST form assertions.
  * Render and grade all geometry problems and Socratic proof steps with the mathematical statement and bracketed CAPS reason on the exact same line.

* **Out-of-Scope Non-Goals:**
  * Running a separate Neo4j database instance.
  * Sending plaintext or hashed answer keys to the browser client.
  * Free-form natural-language or handwritten OCR geometry proof grading.
  * Runtime LLM generation of mathematics questions or grading of student responses.

---

## Alternatives Weighed

1. **Neo4j vs. Supabase PostgreSQL + In-Memory `NetworkX`:**
   * *Why Rejected:* Maintaining Neo4j alongside Supabase PostgreSQL for a static 605-node graph adds cross-database network latency and split-brain state joins. Loading the 605 nodes and edges from PostgreSQL into `NetworkX` at FastAPI startup keeps all graph traversals in local memory (`< 1 ms`) while consolidating persistence in Supabase.
2. **Client-Side Answer Verification in IndexedDB vs. Server-Authoritative Verification:**
   * *Why Rejected:* Shipping answer keys or salted hashes to the browser exposes solutions to DevTools inspection or offline brute-forcing. Keeping answer evaluation strictly on FastAPI while using IndexedDB as an append-only queue for time-stamped FSRS review logs and telemetry secures grading and prevents out-of-order sync conflicts.
3. **Global 1D Placement Binary Search vs. Multi-Strand Bisection:**
   * *Why Rejected:* A global binary search assumes a learner's proficiency is uniform across all topics, prematurely locking Algebra if a student fails a Geometry question. Independent bisection per strand maps a true multi-dimensional mastery frontier.
4. **Ungated Implicit Repetition vs. 24-Hour-Gated `implicit_credit_buffer`:**
   * *Why Rejected:* Applying immediate FSRS stability updates to ancestor nodes on every composite exercise causes multi-year stability explosions within a single study session. Gating implicit credit conversions behind a 24-hour elapsed window prevents same-day compounding.
5. **Pure Symbolic Equivalence (`simplify(a - b) == 0`) vs. Stage 1 `FORMAT_INTERCEPT` + Stage 2 AST Form Assertions:**
   * *Why Rejected:* Pure equivalence marks unfactorised expressions as correct on factorisation tasks, while counting Anglo decimal points (`3.14`) as math errors corrupts FSRS memory states. Two-stage parsing separates syntax coaching from structural + mathematical evaluation.

---

## Key Decisions & Staging for Next Steps

1. **605-Node Continuous CAPS DAG:** Standardized on 259 (Grades 4–6) + 194 (Grades 7–9) + 152 (Grades 10–12) = 605 nodes, with intra-phase and bridge edge files merged via set union.
2. **24-Hour Gated FIRe + FSRS:** Ancestor nodes accumulate fractional implicit credit (`0.5^d`) in `implicit_credit_buffer`, converting to a damped stability boost only after a 24-hour elapsed window.
3. **Productive Perseverance & Transfer Protocol:** Medium-order task struggles trigger Socratic scaffolding and a mandatory retry on the active problem, followed by a mandatory unscaffolded sibling transfer problem before any cognitive downgrade (`L1`) or prerequisite regression.
4. **Server-Authoritative Grading & IndexedDB Event Queue:** All answer grading runs in FastAPI; IndexedDB queues immutable, time-stamped FSRS review logs and telemetry for conflict-free reconciliation with Supabase.
5. **Multi-Strand Diagnostic Bisection:** Placement testing runs independent entropy-minimizing binary searches across each curriculum strand.
6. **Strict SA CAPS Notation & Single-Line Geometric Proofs:** Pre-parser intercepts Anglo formatting (`FORMAT_INTERCEPT`, zero penalty), post-formatter enforces decimal commas (`3,14`), space thousand separators (`10 000`), and semicolons (`(2,5; -1,25)`), and all Euclidean geometry steps render the statement and bracketed reason on the exact same line.
