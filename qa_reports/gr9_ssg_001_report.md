# Axiom QA Swarm Report: `gr9_ssg_001`

**Title:** Triangles and Exterior Angle of a Triangle  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Audited:** 2026-12-14 20:17  
**Runtime:** 9.32s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.390` (H = 6.08 bits, max share = 4.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `3` / `0` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **112** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **4** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `exterior_adjacent_confusion` | `PASS` | `exterior_angle_find_int_sr` | `72` | Exact expected feedback triggered |
| `isosceles_forgot_divide_by_two` | `PASS` | `triangle_isosceles_find_base_calc` | `124` | Exact expected feedback triggered |
| `triangle_sum_used_360` | `PASS` | `triangle_interior_sum_sr` | `246` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.390` | Shannon Entropy: `6.08` bits | Max Single-Answer Share: `4.0%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **3**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `triangle_interior_sum_sr` | `66 \| sum of ∠s in △` | `66 \| sum of ∠s in △` | `PASS` | Sum of angles in a triangle is 180. 180 - 44 - 70 = 66. |
| 2 | `triangle_right_angle_sr` | `41 \| sum of ∠s in △` | `41 \| sum of ∠s in △` | `PASS` | Sum of angles in a triangle is 180. 180 - 90 - 49 = 41. |
| 3 | `triangle_equilateral_algebra_sr` | `20 \| equilateral △` | `20 \| equilateral △` | `PASS` | In an equilateral triangle, each angle is 60. 2x + 20 = 60 => 2x = 40 => x = 20. |
| 1 | `isosceles_base_algebra_sr` | `30 \| ∠s opp. equal sides` | `30 \| ∠s opp. equal sides` | `PASS` | KL=KM means ∠M = ∠L = 70. 3y - 20 = 70 => 3y = 90 => y = 30. |
| 2 | `isosceles_converse_side_sr` | `5 \| sides opp. equal ∠s` | `5 \| sides opp. equal ∠s` | `PASS` | Equal angles mean equal sides. 3m - 3 = 12 => 3m = 15 => m = 5. |
| 1 | `exterior_angle_find_ext_sr` | `108 \| ext. ∠ of △` | `108 \| ext. ∠ of △` | `PASS` | Exterior angle equals sum of interior opposite angles. 66 + 42 = 108. |
| 2 | `exterior_angle_find_int_sr` | `52 \| ext. ∠ of △` | `52 \| ext. ∠ of △` | `PASS` | Ext angle = 108, one int = 56. Other int = 108 - 56 = 52. |
| 1 | `triangle_ext_algebraic_sr` | `28 \| ext. ∠ of △` | `28 \| ext. ∠ of △` | `PASS` | 3x + 30 = (x + 26) + (x + 32) => 3x + 30 = 2x + 58 => x = 28. |
| 2 | `triangle_isosceles_find_base_calc` | `62` | `62` | `PASS` | Sum of angles is 180, base angles are equal. (180 - 56) / 2 = 124 / 2 = 62. |
| 3 | `triangle_sum_algebraic_sr` | `38 \| sum of ∠s in △` | `38 \| sum of ∠s in △` | `PASS` | 2k - 6 + k + 72 = 180 => 3k + 66 = 180 => 3k = 114 => k = 38. |
| 22 | `triangle_interior_sum_sr` | `64 \| sum of ∠s in △` | `64 \| sum of ∠s in △` | `PASS` | 180 - 62 - 54 = 64. |
| 23 | `triangle_right_angle_sr` | `40 \| sum of ∠s in △` | `40 \| sum of ∠s in △` | `PASS` | 180 - 90 - 50 = 40. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `triangle_ext_algebraic_sr (KP=4, seed=1) vs ## Worked Example 4: Algebraic Exterior-Angle Equation` | Generated prompt expression 'x+32^\circ' collides with worked example expression in lesson.md (## Worked Example 4: Algebraic Exterior-Angle Equation). | Add a parameter constraint in 'gr9_ssg_001' (triangle_ext_algebraic_sr) to exclude the worked example expression 'x+32^\circ' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `triangle_ext_algebraic_sr (KP=4, seed=37) vs ## Worked Example 4: Algebraic Exterior-Angle Equation` | Generated prompt expression '3x+24^\circ' collides with worked example expression in lesson.md (## Worked Example 4: Algebraic Exterior-Angle Equation). | Add a parameter constraint in 'gr9_ssg_001' (triangle_ext_algebraic_sr) to exclude the worked example expression '3x+24^\circ' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `triangle_ext_algebraic_sr (KP=4, seed=37) vs ## Worked Example 4: Algebraic Exterior-Angle Equation` | Generated prompt expression 'x+28^\circ' collides with worked example expression in lesson.md (## Worked Example 4: Algebraic Exterior-Angle Equation). | Add a parameter constraint in 'gr9_ssg_001' (triangle_ext_algebraic_sr) to exclude the worked example expression 'x+28^\circ' from lesson.md. |
