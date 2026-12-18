# Axiom QA Swarm Report: `gr9_ssg_004`

**Title:** Similar Triangles: Conditions, Order and Proportional Ratios  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `BLOCK`  
**Audited:** 2026-12-18 17:53  
**Runtime:** 50.82s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **BLOCK** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `58.3%` (7/12) |
| Unique Answer Ratio (200 seeds) | `0.485` (H = 5.98 bits, max share = 6.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `5` / `0` / `0` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **96** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **8** (False Positives: **0**)
- Spec Traps Verified: **5 / 5**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `similarity_direct_angle_wrong_correspondence` | `PASS` | `similarity_direct_angle_sr` | `62` | Exact expected feedback triggered |
| `similarity_angle_sum_forgot_subtract` | `PASS` | `similarity_angle_sum_deduction_sr` | `112` | Exact expected feedback triggered |
| `similarity_side_inverted_fraction` | `PASS` | `similarity_side_numerator_sr` | `6,67` | Exact expected feedback triggered |
| `similarity_side_additive_shift` | `PASS` | `similarity_side_numerator_sr` | `14` | Exact expected feedback triggered |
| `similarity_algebraic_sign_error` | `PASS` | `similarity_algebraic_side_sr` | `11` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.485` | Shannon Entropy: `5.98` bits | Max Single-Answer Share: `6.0%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `similarity_condition_mcq` | `B` | `Similar ($\angle\angle\angle$)` | `FAIL` | VALUE_MISMATCH: That choice does not match the correct answer. \| Solver: The angles of the two triangles do not match (GHJ has 44, 62, 74;  |
| 1 | `similarity_vertex_order_mcq` | `D` | `$\triangle GHJ \mid\mid\mid \triangle SNT$` | `PASS` | Matching corresponding vertices: G(50) matches S(50), H(62) matches N(62), J(68) matches T(68), so SNT. |
| 2 | `similarity_direct_angle_sr` | `48° \| \|\|\| △s` | `48° \| \|\|\| △s` | `PASS` | Corresponding angles in similar triangles are equal, so ∠E = ∠A = 48°. |
| 4 | `similarity_angle_sum_deduction_sr` | `68° \| sum of ∠s in △` | `68° \| sum of ∠s in △` | `PASS` | Angle sum of triangle is 180°. 180° - 46° - 66° = 68°. |
| 1 | `similarity_side_numerator_sr` | `15` | `15 \| \|\|\| △s` | `FAIL` | REASON_MISMATCH: Your statement is correct, but you must also select a valid SA CAPS geometric reason. \| Solver: Using sides in prop.: k/10 |
| 2 | `similarity_side_denominator_sr` | `17.5` | `17,5 \| \|\|\| △s` | `FAIL` | REASON_MISMATCH: Your statement is correct, but you must also select a valid SA CAPS geometric reason. \| Solver: Using sides in prop.: AB/E |
| 1 | `similarity_sides_in_prop_proof_sr` | `39° \| sides in prop. 39° \| \|\|\| △s 39° \| SSS 39° \| ∠∠∠ 39° \| Given` | `[{"row_id": "r1", "statement": "$\\dfrac{LM}{DE} = 2$", "reason": "Given"}, {"row_id": "r2", "statement": "$\\dfrac{MK}{EF} = 2$", "reason": "Given"}, {"row_id": "r3", "statement": "$\\dfrac{LK}{DF} = 2$", "reason": "Given"}, {"row_id": "r4", "statement": "$\\triangle DEF \\mid\\mid\\mid \\triangle LMK$", "reason": "sides in prop."}, {"row_id": "r5", "statement": "39°", "reason": "\|\|\| △s"}]` | `FAIL` | VALUE_MISMATCH: Row 1: Both your statement and your geometric reason are incorrect. Check the diagram markings and match the SA CAPS rule to |
| 2 | `similarity_algebraic_side_sr` | `1.5 \| sides in prop.` | `9 \| \|\|\| △s` | `FAIL` | VALUE_MISMATCH: Both your statement and your geometric reason are incorrect. Check the diagram markings and match the SA CAPS rule to your c |
| 8 | `similarity_condition_mcq` | `B` | `Not similar — sides are not in the same ratio` | `PASS` | Ratios are 6/11 != 8/13 != 11/16, so sides are not in the same ratio. |
| 21 | `similarity_vertex_order_mcq` | `A` | `$\dfrac{AB}{WV} = \dfrac{BC}{VU} = \dfrac{AC}{WU}$` | `PASS` | Corresponding vertices ABC correspond to WVU. |
| 23 | `similarity_direct_angle_sr` | `52° \| \|\|\| △s` | `52° \| \|\|\| △s` | `PASS` | ∠L corresponds to ∠D = 52°. |
| 24 | `similarity_angle_sum_deduction_sr` | `74° \| sum of ∠s in △` | `74° \| sum of ∠s in △` | `PASS` | ∠G = ∠W = 42°, ∠H = ∠U = 64°, remaining angle V = 180° - 42° - 64° = 74°. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `similarity_algebraic_side_sr (KP=4, seed=2)` | Blind Solver computed '1.5 \| sides in prop.' vs target ['9 \| \|\|\| △s'] (VALUE_MISMATCH: Both your statement and your geometric reason are incorrect. Check the diagram markings and match the SA CAPS rule to your calculation.). Prompt: 'Given $\\triangle ABC \\mid\\mid\\mid \\triangle VWU$ with $AB = (2m + 2)\\text{ cm}$, $VW = 8\\text{ cm}$, $BC = 15\\text{ cm}$, and $WU = 6\\text{ cm}$, solve for $m$ and select the SA CAPS reason.'. Reasoning: (2m+2)/8 = 15/6 -> 2m+2 = 20 -> 2m = 18 -> m = 8? Wait, 15/6 = 2.5, 2m+2 = 2.5*8 = 20, 2m = 18, m = 9? Let's recompute: (2m+2)/8 = 15/6 = 5/2 = 2.5. 2m+2 = 20 -> 2m = 18 -> m = 9. | Audit the prompt wording, target_answer formula, or grading acceptance for 'similarity_algebraic_side_sr' (seed=2) to resolve the discrepancy between independent answer '1.5 \| sides in prop.' and target ['9 \| \|\|\| △s']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `similarity_condition_mcq (KP=1, seed=1)` | Blind Solver computed 'B' vs target ['Similar ($\\angle\\angle\\angle$)'] (VALUE_MISMATCH: That choice does not match the correct answer.). Prompt: 'In $\\triangle GHJ$, $\\angle G = 44^\\circ$ and $\\angle H = 62^\\circ$. In $\\triangle LMK$, $\\angle L = 44^\\circ$ and $\\angle K = 74^\\circ$. Which conclusion is mathematically correct?'. Reasoning: The angles of the two triangles do not match (GHJ has 44, 62, 74; LMK has 44, 44, 92 sum check), hence they are not similar. | Audit the prompt wording, target_answer formula, or grading acceptance for 'similarity_condition_mcq' (seed=1) to resolve the discrepancy between independent answer 'B' and target ['Similar ($\\angle\\angle\\angle$)']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `similarity_side_denominator_sr (KP=3, seed=2)` | Blind Solver computed '17.5' vs target ['17,5 \| \|\|\| △s'] (REASON_MISMATCH: Your statement is correct, but you must also select a valid SA CAPS geometric reason.). Prompt: 'Given $\\triangle ABC \\mid\\mid\\mid \\triangle EDF$ with $AB = 7\\text{ cm}$, $ED = y\\text{ cm}$, $BC = 6\\text{ cm}$, and $DF = 15\\text{ cm}$, calculate $y$ (in cm) and select the SA CAPS reason.'. Reasoning: Using sides in prop.: AB/ED = BC/DF -> 7/y = 6/15 -> y = 17.5. | Audit the prompt wording, target_answer formula, or grading acceptance for 'similarity_side_denominator_sr' (seed=2) to resolve the discrepancy between independent answer '17.5' and target ['17,5 \| \|\|\| △s']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `similarity_side_numerator_sr (KP=3, seed=1)` | Blind Solver computed '15' vs target ['15 \| \|\|\| △s'] (REASON_MISMATCH: Your statement is correct, but you must also select a valid SA CAPS geometric reason.). Prompt: 'Given $\\triangle GHJ \\mid\\mid\\mid \\triangle TNS$ with $HJ = k\\text{ cm}$, $NS = 10\\text{ cm}$, $GJ = 12\\text{ cm}$, and $TS = 8\\text{ cm}$, calculate $k$ (in cm) and select the SA CAPS reason.'. Reasoning: Using sides in prop.: k/10 = 12/8 -> k = 15. | Audit the prompt wording, target_answer formula, or grading acceptance for 'similarity_side_numerator_sr' (seed=1) to resolve the discrepancy between independent answer '15' and target ['15 \| \|\|\| △s']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `similarity_sides_in_prop_proof_sr (KP=4, seed=1)` | Blind Solver computed '39° \| sides in prop.\n39° \| \|\|\| △s\n39° \| SSS\n39° \| ∠∠∠\n39° \| Given' vs target ['[{"row_id": "r1", "statement": "$\\\\dfrac{LM}{DE} = 2$", "reason": "Given"}, {"row_id": "r2", "statement": "$\\\\dfrac{MK}{EF} = 2$", "reason": "Given"}, {"row_id": "r3", "statement": "$\\\\dfrac{LK}{DF} = 2$", "reason": "Given"}, {"row_id": "r4", "statement": "$\\\\triangle DEF \\\\mid\\\\mid\\\\mid \\\\triangle LMK$", "reason": "sides in prop."}, {"row_id": "r5", "statement": "39°", "reason": "\|\|\| △s"}]'] (VALUE_MISMATCH: Row 1: Both your statement and your geometric reason are incorrect. Check the diagram markings and match the SA CAPS rule to your calculation.). Prompt: 'In $\\triangle DEF$, $DE = 5\\text{ cm}$, $EF = 6\\text{ cm}$, $DF = 8\\text{ cm}$, and $\\angle F = 39^\\circ$. In $\\triangle LMK$, $LM = 10\\text{ cm}$, $MK = 12\\text{ cm}$, and $LK = 16\\text{ cm}$. Part 1: Prove $\\triangle DEF \\mid\\mid\\mid \\triangle LMK$. Part 2: Hence deduce $x = \\angle K$ (include $^\\circ$) with its SA CAPS reason.'. Reasoning: All steps lead to corresponding angle ∠K = ∠F = 39°. | Audit the prompt wording, target_answer formula, or grading acceptance for 'similarity_sides_in_prop_proof_sr' (seed=1) to resolve the discrepancy between independent answer '39° \| sides in prop.\n39° \| \|\|\| △s\n39° \| SSS\n39° \| ∠∠∠\n39° \| Given' and target ['[{"row_id": "r1", "statement": "$\\\\dfrac{LM}{DE} = 2$", "reason": "Given"}, {"row_id": "r2", "statement": "$\\\\dfrac{MK}{EF} = 2$", "reason": "Given"}, {"row_id": "r3", "statement": "$\\\\dfrac{LK}{DF} = 2$", "reason": "Given"}, {"row_id": "r4", "statement": "$\\\\triangle DEF \\\\mid\\\\mid\\\\mid \\\\triangle LMK$", "reason": "sides in prop."}, {"row_id": "r5", "statement": "39°", "reason": "\|\|\| △s"}]']. |
