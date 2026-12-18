# Axiom QA Swarm Report: `gr9_ssg_003`

**Title:** Congruent Triangles: Conditions, Proofs and Deductions  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `BLOCK`  
**Audited:** 2026-12-18 17:41  
**Runtime:** 37.32s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **BLOCK** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `75.0%` (9/12) |
| Unique Answer Ratio (200 seeds) | `0.510` (H = 6.14 bits, max share = 5.5%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `3` / `0` / `0` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **96** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **8** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `congruence_direct_wrong_correspondence` | `PASS` | `congruence_direct_side_sr` | `8` | Exact expected feedback triggered |
| `congruence_algebraic_sign_error` | `PASS` | `congruence_algebraic_deduction_sr` | `7,5` | Exact expected feedback triggered |
| `congruence_angle_sum_forgot_subtract` | `PASS` | `congruence_angle_sum_deduction_sr` | `112` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.510` | Shannon Entropy: `6.14` bits | Max Single-Answer Share: `5.5%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `congruence_condition_mcq` | `D` | `SSS` | `FAIL` | VALUE_MISMATCH: That choice does not match the correct answer. \| Solver: Two sides and the included angle are marked equal, hence SAS. |
| 1 | `congruence_vertex_order_mcq` | `D` | `$\triangle ABC \equiv \triangle EDF$` | `FAIL` | VALUE_MISMATCH: That choice does not match the correct answer. \| Solver: Corresponding vertices match directly: A to D, B to E, C to F. |
| 2 | `congruence_direct_side_sr` | `11 \| ≡ △s` | `11 \| ≡ △s` | `PASS` | By congruence, TS corresponds to DE, so TS = 11 cm. |
| 3 | `congruence_direct_angle_sr` | `62° \| ≡ △s` | `62° \| ≡ △s` | `PASS` | Angle N corresponds to angle L in congruent triangles, so N = 62°. |
| 1 | `congruence_formal_proof_sr` | `UW = UT \| Given VW = VT \| Given UV = UV \| Common side \triangle UVW \equiv \triangle UVT \| SSS` | `[{"row_id": "r1", "statement": "UW = UT", "reason": "Given"}, {"row_id": "r2", "statement": "VW = VT", "reason": "Given"}, {"row_id": "r3", "statement": "UV = UV", "reason": "Common side"}, {"row_id": "r4", "statement": "△UVW ≡ △UVT", "reason": "SSS"}]` | `PASS` | Formal proof of SSS congruence using given sides and common side UV. |
| 1 | `congruence_prove_and_deduce_sr` | `AC = AD \| Given BC = BD \| Given AB = AB \| Common side \triangle ABC \equiv \triangle ABD \| SSS 74° \| ≡ △s` | `[{"row_id": "r1", "statement": "AC = AD", "reason": "Given"}, {"row_id": "r2", "statement": "BC = BD", "reason": "Given"}, {"row_id": "r3", "statement": "AB = AB", "reason": "Common side"}, {"row_id": "r4", "statement": "△ABC ≡ △ABD", "reason": "SSS"}, {"row_id": "r5", "statement": "74°", "reason": "≡ △s"}]` | `PASS` | Proves SSS and deduces angle D equals angle C (74°). |
| 2 | `congruence_algebraic_deduction_sr` | `6 \| ≡ △s` | `6 \| ≡ △s` | `PASS` | NT = NS gives 4a + 3 = 27, so 4a = 24 and a = 6. |
| 3 | `congruence_angle_sum_deduction_sr` | `68° \| sum of ∠s in △` | `68° \| sum of ∠s in △` | `PASS` | ∠U equals ∠P. In △MNP, ∠P = 180° - 50° - 62° = 68°, so ∠U = 68°. |
| 8 | `congruence_condition_mcq` | `A` | `SSS` | `FAIL` | VALUE_MISMATCH: That choice does not match the correct answer. \| Solver: Right-angled triangles with equal hypotenuses and a common side pr |
| 18 | `congruence_vertex_order_mcq` | `B` | `$\triangle RST \equiv \triangle VWU$` | `PASS` | Vertex matching for SAS ensures correct correspondence RST to VWU. |
| 26 | `congruence_direct_side_sr` | `6 \| ≡ △s` | `6 \| ≡ △s` | `PASS` | KM corresponds to HJ, hence KM = 6 cm. |
| 28 | `congruence_direct_angle_sr` | `58° \| ≡ △s` | `58° \| ≡ △s` | `PASS` | Angle N corresponds to angle L, so N = 58°. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `congruence_condition_mcq (KP=1, seed=1)` | Blind Solver computed 'D' vs target ['SSS'] (VALUE_MISMATCH: That choice does not match the correct answer.). Prompt: 'Inspect the markings on $\\triangle GHJ$ and $\\triangle LMK$. Which SA CAPS congruence condition (if any) guarantees that the two triangles are congruent?'. Reasoning: Two sides and the included angle are marked equal, hence SAS. | Audit the prompt wording, target_answer formula, or grading acceptance for 'congruence_condition_mcq' (seed=1) to resolve the discrepancy between independent answer 'D' and target ['SSS']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `congruence_condition_mcq (KP=1, seed=8)` | Blind Solver computed 'A' vs target ['SSS'] (VALUE_MISMATCH: That choice does not match the correct answer.). Prompt: 'Triangles $\\triangle DEF$ and $\\triangle DEG$ share solid common side $DE$ with the markings shown. Which SA CAPS congruence condition (if any) proves them congruent?'. Reasoning: Right-angled triangles with equal hypotenuses and a common side prove RHS. | Audit the prompt wording, target_answer formula, or grading acceptance for 'congruence_condition_mcq' (seed=8) to resolve the discrepancy between independent answer 'A' and target ['SSS']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `congruence_vertex_order_mcq (KP=2, seed=1)` | Blind Solver computed 'D' vs target ['$\\triangle ABC \\equiv \\triangle EDF$'] (VALUE_MISMATCH: That choice does not match the correct answer.). Prompt: 'Triangles $\\triangle ABC$ and $\\triangle DEF$ are congruent (SSS). Match the tick and angle markings carefully to choose the exact congruence statement starting with $\\triangle ABC$.'. Reasoning: Corresponding vertices match directly: A to D, B to E, C to F. | Audit the prompt wording, target_answer formula, or grading acceptance for 'congruence_vertex_order_mcq' (seed=1) to resolve the discrepancy between independent answer 'D' and target ['$\\triangle ABC \\equiv \\triangle EDF$']. |
