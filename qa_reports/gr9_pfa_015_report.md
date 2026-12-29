# Axiom QA Swarm Report: `gr9_pfa_015`

**Title:** Standard Form (y = mx + c), Gradient, and the Gradient-Intercept Method  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Audited:** 2026-12-29 11:14  
**Runtime:** 8.60s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (8/8) |
| Unique Answer Ratio (200 seeds) | `0.440` (H = 5.89 bits, max share = 5.6%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `3` / `0` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **90** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **17** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `swapped_xy_coordinates` | `PASS` | `pfa_read_m_c_standard_form` | `-4; 0` | Exact expected feedback triggered |
| `inverted_gradient_formula` | `PASS` | `pfa_calc_gradient` | `1,333333` | Exact expected feedback triggered |
| `wrong_sign_gradient_or_intercept` | `PASS` | `pfa_read_m_c_standard_form` | `3` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.440` | Shannon Entropy: `5.89` bits | Max Single-Answer Share: `5.6%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **20**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 8 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 3 | `pfa_classify_gradient_type` | `VISUAL_REQUIRED` | `D` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 1 | `pfa_calc_gradient` | `VISUAL_REQUIRED` | `1` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 5 | `pfa_match_eq_to_line` | `VISUAL_REQUIRED` | `C` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 31 | `pfa_classify_gradient_type` | `VISUAL_REQUIRED` | `D` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 1 | `pfa_read_m_c_standard_form` | `-3` | `-3` | `PASS` | In y = mx + c, the gradient m is the coefficient of x. |
| 1 | `pfa_rewrite_standard_form` | `4/3` | `4/3` | `PASS` | Rearranging 3y - 4x = -3 gives 3y = 4x - 3, so y = (4/3)x - 1, meaning m = 4/3. |
| 1 | `pfa_grad_int_step_point` | `(2 ; 0)` | `2; 0` | `PASS` | Starting at (0 ; -1), adding run 2 gives x = 0 + 2 = 2, and adding rise 1 gives y = -1 + 1 = 0. |
| 2 | `pfa_sketch_gradient_intercept` | `(0 ; -2) \| (2 ; -1)` | `(0 ; -2); (2 ; -1)` | `PASS` | y-intercept is (0 ; -2). With gradient 1/2, a step of run = 2 gives x = 2 and y = -1. |
| 10 | `pfa_read_m_c_standard_form` | `(0 ; -1)` | `0; -1` | `PASS` | The y-intercept occurs where x = 0, giving c = -1. |
| 8 | `pfa_calc_gradient` | `-1/3` | `-1/3` | `PASS` | m = (-7 - (-6)) / (0 - (-3)) = -1 / 3. |
| 8 | `pfa_rewrite_standard_form` | `1` | `1` | `PASS` | Dividing 4y = 2x + 4 by 4 gives y = (1/2)x + 1, so c = 1. |
| 21 | `pfa_grad_int_step_point` | `(2 ; 4)` | `2; 4` | `PASS` | Standard form is y = (1/2)x + 3. y-intercept is (0 ; 3). With run = 2, x = 2 and y = 3 + 1 = 4. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `pfa_calc_gradient (KP=2, seed=34) vs ## Worked Example 2: Calculating Gradient From a Graph and Two Points` | Generated prompt expression 'B(3;1)' collides with worked example expression in lesson.md (## Worked Example 2: Calculating Gradient From a Graph and Two Points). | Add a parameter constraint in 'gr9_pfa_015' (pfa_calc_gradient) to exclude the worked example expression 'B(3;1)' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `pfa_grad_int_step_point (KP=4, seed=19) vs ## Worked Example 3: Rewriting Equations Not Yet in Standard Form Into $y = mx + c$` | Generated prompt expression '(0;2)' collides with worked example expression in lesson.md (## Worked Example 3: Rewriting Equations Not Yet in Standard Form Into $y = mx + c$). | Add a parameter constraint in 'gr9_pfa_015' (pfa_grad_int_step_point) to exclude the worked example expression '(0;2)' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `pfa_grad_int_step_point (KP=4, seed=3) vs ## Worked Example 1: Reading $m$ and $c$ From Standard Form ($y = mx + c$)` | Generated prompt expression '(0;c)' collides with worked example expression in lesson.md (## Worked Example 1: Reading $m$ and $c$ From Standard Form ($y = mx + c$)). | Add a parameter constraint in 'gr9_pfa_015' (pfa_grad_int_step_point) to exclude the worked example expression '(0;c)' from lesson.md. |
