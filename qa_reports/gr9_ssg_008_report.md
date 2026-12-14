# Axiom QA Swarm Report: `gr9_ssg_008`

**Title:** Straight Lines and Parallel Lines  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `SHIP`  
**Audited:** 2026-12-14 20:17  
**Runtime:** 18.62s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **SHIP** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.755` (H = 7.11 bits, max share = 1.7%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `0` / `0` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **156** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **16** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `coint_treated_as_equal` | `PASS` | `parallel_coint_numeric_sr` | `128` | Exact expected feedback triggered |
| `straight_line_point_sum_swap` | `PASS` | `straight_line_angles_sr` | `294` | Exact expected feedback triggered |
| `zigzag_crook_subtracted` | `PASS` | `parallel_zigzag_crook_calc` | `4` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.755` | Shannon Entropy: `7.11` bits | Max Single-Answer Share: `1.7%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `straight_line_angles_sr` | `114 \| ∠s on a str. line` | `114 \| ∠s on a str. line` | `PASS` | Angles on a straight line add up to 180 degrees. 180 - 66 = 114. |
| 2 | `vert_opp_angles_sr` | `104 \| vert. opp. ∠s` | `104 \| vert. opp. ∠s` | `PASS` | Vertically opposite angles are equal. |
| 3 | `angles_around_point_sr` | `62 \| ∠s around a pt` | `62 \| ∠s around a pt` | `PASS` | Angles around a point sum to 360 degrees. 360 - (128 + 112 + 58) = 62. |
| 4 | `complementary_right_angle_calc` | `40` | `40` | `PASS` | Complementary angles sum to 90 degrees. 90 - 50 = 40. |
| 1 | `parallel_corr_numeric_sr` | `66 \| corr. ∠s; AB // CD` | `66 \| corr. ∠s; AB // CD` | `PASS` | Corresponding angles are equal when lines are parallel. |
| 2 | `parallel_alt_numeric_sr` | `64 \| alt. ∠s; DE // FG` | `64 \| alt. ∠s; DE // FG` | `PASS` | Alternate interior angles are equal when lines are parallel. |
| 3 | `parallel_coint_numeric_sr` | `52 \| co-int. ∠s; KL // MN` | `52 \| co-int. ∠s; KL // MN` | `PASS` | Co-interior angles sum to 180 degrees. 180 - 128 = 52. |
| 1 | `parallel_algebraic_coint_sr` | `24 \| co-int. ∠s; UV // WZ` | `24 \| co-int. ∠s; UV // WZ` | `PASS` | (4m + 20) + (2m + 16) = 180 => 6m + 36 = 180 => 6m = 144 => m = 24. |
| 2 | `parallel_algebraic_alt_sr` | `32 \| alt. ∠s; AB // CD` | `32 \| alt. ∠s; AB // CD` | `PASS` | 3y - 24 = y + 40 => 2y = 64 => y = 32. |
| 1 | `parallel_zigzag_crook_calc` | `80` | `80` | `PASS` | By drawing a parallel line through the vertex, x = 38 + 42 = 80. |
| 3 | `parallel_triangle_between_calc` | `60` | `60` | `PASS` | Angle sum on a straight line: 180 - (56 + 64) = 60 degrees. |
| 2 | `converse_prove_parallel_or_line_mcq` | `A` | `Yes, co-int. ∠s add up to 180°` | `PASS` | 114 + 66 = 180, so co-interior angles add up to 180 degrees confirming parallelism. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

No issues found. Ready to ship.
