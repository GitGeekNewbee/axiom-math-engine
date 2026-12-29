# Axiom QA Swarm Report: `gr9_pfa_016`

**Title:** The Dual-Intercept Method  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Audited:** 2026-12-29 11:14  
**Runtime:** 6.24s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (8/8) |
| Unique Answer Ratio (200 seeds) | `0.340` (H = 5.43 bits, max share = 6.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `2` / `0` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **68** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **24** (False Positives: **0**)
- Spec Traps Verified: **2 / 2**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `swapped_xy_coordinates` | `PASS` | `pfa_read_intercepts_from_graph` | `0; 2` | Exact expected feedback triggered |
| `wrong_sign_intercept` | `PASS` | `pfa_read_intercepts_from_graph` | `-2; 0` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.340` | Shannon Entropy: `5.43` bits | Max Single-Answer Share: `6.0%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **6**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 8 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `pfa_read_intercepts_from_graph` | `VISUAL_REQUIRED` | `2; 0` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 1 | `pfa_dual_intercept_match_graph` | `VISUAL_REQUIRED` | `A` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 8 | `pfa_read_intercepts_from_graph` | `VISUAL_REQUIRED` | `0; 1` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 43 | `pfa_dual_intercept_match_graph` | `VISUAL_REQUIRED` | `A` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 1 | `pfa_calc_intercept_std_form` | `(0 ; -10)` | `0; -10` | `PASS` | Substitute x = 0 into y = x - 10 to find y = -10. |
| 1 | `pfa_calc_intercept_rearranged` | `(2 ; 0)` | `2; 0` | `PASS` | Substitute y = 0 into 5x - 2y = 10 to get 5x = 10, so x = 2. |
| 3 | `pfa_dual_intercept_fails_origin` | `A` | `A` | `PASS` | Lines passing through the origin have both y-intercept and x-intercept at (0 ; 0). |
| 5 | `pfa_dual_intercept_second_intercept` | `(0 ; 6)` | `0; 6` | `PASS` | Substitute x = 0 into y = -x + 6 to get y = 6. |
| 2 | `pfa_sketch_dual_intercept` | `(4 ; 0) \| (0 ; 2)` | `(4 ; 0); (0 ; 2)` | `PASS` | For x + 2y = 4, x-int is (4 ; 0) and y-int is (0 ; 2). |
| 8 | `pfa_calc_intercept_std_form` | `(-6 ; 0)` | `-6; 0` | `PASS` | Substitute y = 0 into y = 1/3 x + 2 to get 0 = 1/3 x + 2, so x = -6. |
| 8 | `pfa_calc_intercept_rearranged` | `(0 ; 9)` | `0; 9` | `PASS` | Substitute x = 0 into y + 3x = 9 to get y = 9. |
| 45 | `pfa_dual_intercept_fails_origin` | `A` | `A` | `PASS` | y = -x passes through the origin, collapsing both intercepts into (0 ; 0). |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `pfa_calc_intercept_rearranged (KP=3, seed=12) vs ## Worked Example 3: Equation Not Yet in Standard Form ($2y - 4x = 8$)` | Generated word problem shares identical numbers {0,4,8} with worked example in lesson.md (## Worked Example 3: Equation Not Yet in Standard Form ($2y - 4x = 8$)). | Add a parameter constraint in 'gr9_pfa_016' (pfa_calc_intercept_rearranged) to exclude the worked example number combination {0,4,8}. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `pfa_calc_intercept_std_form (KP=2, seed=38) vs ## Worked Example 3: Equation Not Yet in Standard Form ($2y - 4x = 8$)` | Generated word problem shares identical numbers {0,4,8} with worked example in lesson.md (## Worked Example 3: Equation Not Yet in Standard Form ($2y - 4x = 8$)). | Add a parameter constraint in 'gr9_pfa_016' (pfa_calc_intercept_std_form) to exclude the worked example number combination {0,4,8}. |
