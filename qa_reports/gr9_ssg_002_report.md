# Axiom QA Swarm Report: `gr9_ssg_002`

**Title:** Quadrilaterals and Their Diagonals  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Audited:** 2026-12-14 20:18  
**Runtime:** 23.80s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.405` (H = 6.14 bits, max share = 4.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `1` / `3` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **124** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **8** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `parallelogram_opp_angles_sum_180` | `PASS` | `parallelogram_opp_angles_sr` | `58` | Exact expected feedback triggered |
| `rhombus_square_diags_assumed_180` | `PASS` | `rhombus_diags_perp_sr` | `50,5` | Exact expected feedback triggered |
| `kite_forgot_divide_by_two` | `PASS` | `kite_full_quad_angle_calc` | `234` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.405` | Shannon Entropy: `6.14` bits | Max Single-Answer Share: `4.0%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `parallelogram_opp_angles_sr` | `20 \| opp. ∠s of ∥m` | `20 \| opp. ∠s of ∥m` | `PASS` | Opposite angles of a parallelogram are equal: 3x + 2 = 62 -> 3x = 60 -> x = 20. |
| 2 | `parallelogram_diags_bisect_sr` | `4 \| diags of ∥m bisect` | `4 \| diags of ∥m bisect` | `PASS` | Diagonals of a parallelogram bisect each other: 3x - 4 = 8 -> 3x = 12 -> x = 4. |
| 3 | `parallelogram_opp_sides_sr` | `7 \| opp. sides of ∥m` | `7 \| opp. sides of ∥m` | `PASS` | Opposite sides of a parallelogram are equal: 3y - 6 = 15 -> 3y = 21 -> y = 7. |
| 1 | `rectangle_corner_angle_sr` | `56 \| ∠s of rectangle = 90°` | `56 \| ∠s of rectangle = 90°` | `PASS` | Corner angle is 90 degrees: 34 + a = 90 -> a = 56. |
| 2 | `rectangle_diags_equal_sr` | `5 \| diags of rectangle =` | `5 \| diags of rectangle =` | `PASS` | Diagonals of a rectangle are equal: 4a - 4 = 16 -> 4a = 20 -> a = 5. |
| 3 | `square_diags_perp_sr` | `22 \| diags of square = and ⊥` | `22 \| diags of square = and ⊥` | `PASS` | Diagonals of a square intersect at 90 degrees: 4x + 2 = 90 -> 4x = 88 -> x = 22. |
| 1 | `rhombus_diags_perp_sr` | `28 \| diags of rhombus bisect at 90°` | `28 \| diags of rhombus bisect at 90°` | `PASS` | Diagonals of a rhombus intersect at 90 degrees: 4a - 22 = 90 -> 4a = 112 -> a = 28. |
| 2 | `rhombus_diags_bisect_angles_sr` | `18 \| diags of rhombus bisect ∠s` | `18 \| diags of rhombus bisect ∠s` | `PASS` | Diagonals bisect vertex angles, so adjacent parts are equal: 3x + 8 = 62 -> 3x = 54 -> x = 18. |
| 1 | `kite_opp_angles_equal_sr` | `42 \| one pair opp. ∠s of kite =` | `42 \| one pair opp. ∠s of kite =` | `PASS` | Kites have one pair of equal opposite angles: 2x + 20 = 104 -> 2x = 84 -> x = 42. |
| 2 | `kite_diag_perp_triangle_calc` | `62` | `62` | `PASS` | Diagonals of a kite intersect at 90 degrees, so in the right triangle, m = 90 - 28 = 62. |
| 3 | `kite_full_quad_angle_calc` | `117` | `117` | `PASS` | Sum of angles is 360; 360 - 68 - 58 = 234; divided equally between the two remaining angles gives 117. |
| 22 | `parallelogram_opp_angles_sr` | `18 \| opp. ∠s of ∥m` | `18 \| opp. ∠s of ∥m` | `PASS` | Opposite angles are equal: 3a + 18 = 72 -> 3a = 54 -> a = 18. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **4** (Jargon: 2, Clarity: 0, Cognitive Leaps: 2)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | EFAL Learner Persona | `step_gap` | `Practice Prompts / rectangle_corner_angle_sr` | Prompt uses a rectangle corner angle split by a diagonal (angle $FEH$ split into $34^	heta$ and $a$), but none of the Worked Examples model how rectangle corner angles of $90^	heta$ are split by diagonals into complementary angles. | Add a Worked Example or a Twin Practice Check demonstrating how the $90^	heta$ corner of a rectangle is bisected or split by a diagonal before presenting task 'rectangle_corner_angle_sr'. |
| **MEDIUM** | EFAL Learner Persona | `step_gap` | `Practice Prompts / parallelogram_opp_sides_sr` | Prompt introduces opposite side lengths for parallelograms ($EF = 3y - 6$ and $HG = 15$), but none of the Worked Examples explicitly model solving for $x$ or $y$ using opposite sides. | Add a Worked Example or Twin Practice Check showing how opposite sides of a parallelogram are equal with the reason `opp. sides of ∥m`. |
| **MEDIUM** | EFAL Learner Persona | `efal_jargon` | `lesson.md / Family Ladder (Kite)` | The phrase 'unequal sides' and 'main diagonal (line of symmetry)' are used for kites without full explanations in the vocabulary. | Expand the Key Vocabulary card for 'Kite' to explicitly clarify what the main diagonal and unequal sides mean. |
| **MEDIUM** | EFAL Learner Persona | `efal_jargon` | `lesson.md / Key Vocabulary` | The term 'consecutive angles' is used in the paragraph under the family ladder without being defined in the Key Vocabulary section. | Add a definition for 'Consecutive angles' to the Key Vocabulary section explaining that they are angles next to each other inside the quadrilateral adding up to 180°. |
