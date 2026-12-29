# Axiom QA Swarm Report: `gr9_pfa_019`

**Title:** Determining the Equation of a Straight Line  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `BLOCK`  
**Audited:** 2026-12-29 11:16  
**Runtime:** 24.25s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **BLOCK** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `66.7%` (4/6) |
| Unique Answer Ratio (200 seeds) | `0.605` (H = 6.71 bits, max share = 2.5%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `2` / `0` / `0` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **48** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **22** (False Positives: **0**)
- Spec Traps Verified: **2 / 2**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `swapped_gradient_and_intercept` | `PASS` | `pfa_eq_method1_graph_or_intercepts` | `-3` | Exact expected feedback triggered |
| `swapped_xy_coordinates` | `PASS` | `pfa_eq_capstone_multiline_intercept` | `0; 2` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.605` | Shannon Entropy: `6.71` bits | Max Single-Answer Share: `2.5%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 6 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `pfa_eq_method1_graph_or_intercepts` | `VISUAL_REQUIRED` | `y = 2x - 3` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 3 | `pfa_eq_capstone_multiline_eq` | `VISUAL_REQUIRED` | `y = 2x - 4` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 4 | `pfa_eq_capstone_multiline_intercept` | `VISUAL_REQUIRED` | `2; 0` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 8 | `pfa_eq_method1_graph_or_intercepts` | `VISUAL_REQUIRED` | `y = 2x - 2` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 31 | `pfa_eq_capstone_multiline_eq` | `VISUAL_REQUIRED` | `y = -x + 4` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 32 | `pfa_eq_capstone_multiline_intercept` | `VISUAL_REQUIRED` | `4; 0` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 1 | `pfa_eq_method2_grad_and_point` | `y = x - 1` | `y = x - 1` | `PASS` | Using y = mx + c with m = 1 and point (2, 1) gives 1 = 1(2) + c, so c = -1. |
| 1 | `pfa_eq_method3_two_points_table` | `y = -3x + 2` | `y = -3x + 2` | `PASS` | Gradient m = (-4 - 5) / (2 - (-1)) = -9 / 3 = -3. Using point (2, -4): -4 = -3(2) + c => c = 2. |
| 1 | `pfa_eq_capstone_par_perp` | `x = 4` | `x = 4` | `PASS` | A line parallel to x = -4 is a vertical line of the form x = k. Passing through (4, -1), the equation is x = 4. |
| 8 | `pfa_eq_method2_grad_and_point` | `y = -rac{1}{3}x - 4` | `y = -(1/3)x - 4` | `FAIL` | VALUE_MISMATCH: Check the variable and value in your equation. \| Solver: Using y = mx + c with m = -1/3 and point (3, -5): -5 = (-1/3)(3) + |
| 8 | `pfa_eq_method3_two_points_table` | `y = -rac{1}{2}x + 1` | `y = -(1/2)x + 1` | `FAIL` | VALUE_MISMATCH: Check the variable and value in your equation. \| Solver: From the table, c = 1 (when x = 0). Gradient m = (1 - 2) / (0 - (- |
| 14 | `pfa_eq_capstone_par_perp` | `y = 2x + 2` | `y = 2x + 2` | `PASS` | Perpendicular gradient to m = -1/2 is m = 2. Passing through (2, 6): 6 = 2(2) + c => c = 2. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `pfa_eq_method2_grad_and_point (KP=2, seed=8)` | Blind Solver computed 'y = -\x0crac{1}{3}x - 4' vs target ['y = -(1/3)x - 4'] (VALUE_MISMATCH: Check the variable and value in your equation.). Prompt: 'A straight line has gradient $m = -\\dfrac{1}{3}$ and passes through the point $(3\\ ;\\ -5)$.\n\nDetermine the equation of the straight line in standard form $y = mx + c$.'. Reasoning: Using y = mx + c with m = -1/3 and point (3, -5): -5 = (-1/3)(3) + c => -5 = -1 + c => c = -4. | Audit the prompt wording, target_answer formula, or grading acceptance for 'pfa_eq_method2_grad_and_point' (seed=8) to resolve the discrepancy between independent answer 'y = -\x0crac{1}{3}x - 4' and target ['y = -(1/3)x - 4']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `pfa_eq_method3_two_points_table (KP=3, seed=8)` | Blind Solver computed 'y = -\x0crac{1}{2}x + 1' vs target ['y = -(1/2)x + 1'] (VALUE_MISMATCH: Check the variable and value in your equation.). Prompt: 'The table below gives ordered pairs lying on a straight line:\n\n\| $x$ (input) \| $-2$ \| $0$ \| $2$ \| $4$ \|\n\| :--- \| :---: \| :---: \| :---: \| :---: \|\n\| $y$ (output) \| $2$ \| $1$ \| $0$ \| $-1$ \|\n\nDetermine the equation of the straight line in standard form $y = mx + c$.'. Reasoning: From the table, c = 1 (when x = 0). Gradient m = (1 - 2) / (0 - (-2)) = -1/2. | Audit the prompt wording, target_answer formula, or grading acceptance for 'pfa_eq_method3_two_points_table' (seed=8) to resolve the discrepancy between independent answer 'y = -\x0crac{1}{2}x + 1' and target ['y = -(1/2)x + 1']. |
