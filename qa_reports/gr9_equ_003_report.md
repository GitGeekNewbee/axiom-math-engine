# Axiom QA Swarm Report: `gr9_equ_003`

**Title:** Equations With Variables in the Denominator and Restrictions  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `BLOCK`  
**Runtime:** 48.57s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **BLOCK** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `75.0%` (9/12) |
| Unique Answer Ratio (200 seeds) | `0.430` (H = 5.95 bits, max share = 6.3%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `3` / `0` / `0` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **72** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **20** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `accepted_extraneous_root` | `PASS` | `solve_var_denom_extraneous_mcq` | `$x = 7$` | Exact expected feedback triggered |
| `wrong_sign_binomial_restriction` | `PASS` | `state_restriction_value` | `-1` | Exact expected feedback triggered |
| `forgot_lcd_on_constant_var_denom` | `PASS` | `solve_var_denom_monomial` | `4 + 3x = 19 3x = 15 x = 12` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.430` | Shannon Entropy: `5.95` bits | Max Single-Answer Share: `6.3%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `solve_var_denom_monomial` | `4 + 3x = 19 3x = 15 x = 5` | `4 + 3x = 19; 3x = 15; x = 5` | `PASS` | Multiplied by LCD x to clear denominators, solved linear equation. |
| 2 | `solve_var_denom_monomial_lcd` | `14 + 16 = 11x 11x = 30 x = 30/11` | `14 + 8 = 11x; 22 = 11x; x = 2` | `FAIL` | VALUE_MISMATCH: Step 1: This equation is not equivalent to the original equation. Check your signs and balancing. \| Solver: Used LCD 4x to  |
| 2 | `state_restriction_value` | `1` | `1` | `PASS` | Denominator x - 1 = 0 when x = 1. |
| 1 | `solve_var_denom_binomial_valid` | `2 + 3(x + 2) = 23 2 + 3x + 6 = 23 3x + 8 = 23 x = 5` | `2 + 3(x + 2) = 23; 3x + 8 = 23; 3x = 15; x = 5` | `PASS` | Cleared denominator (x + 2) and solved linear equation. |
| 1 | `solve_var_denom_extraneous_mcq` | `C` | `No Solution` | `FAIL` | VALUE_MISMATCH: That choice does not match the correct answer. \| Solver: Clearing denominator yields 3 + x = 10, so x = 7, which violates r |
| 15 | `solve_var_denom_monomial` | `4 + 5x = 29 5x = 25 x = 5` | `4 + 5x = 29; 5x = 25; x = 5` | `PASS` | Multiplied by x and solved. |
| 16 | `solve_var_denom_monomial_lcd` | `7 + 9 = 8x 8x = 16 x = 2` | `7 + 9 = 8x; 16 = 8x; x = 2` | `PASS` | Multiplied by LCD 3x and solved. |
| 16 | `state_restriction_value` | `6` | `6` | `PASS` | 3x - 18 = 0 implies x = 6. |
| 15 | `solve_var_denom_binomial_valid` | `1 + 2(x - 3) = 7 1 + 2x - 6 = 7 2x - 5 = 7 x = 6` | `1 + 2(x - 3) = 7; 2x - 5 = 7; 2x = 12; x = 6` | `PASS` | Cleared denominator (x - 3) and solved. |
| 15 | `solve_var_denom_extraneous_mcq` | `C` | `x = 6` | `FAIL` | VALUE_MISMATCH: That choice does not match the correct answer. \| Solver: Clearing denominator gives 5 + x = 11, so x = 6. Wait, 5/(6-4) + 6 |
| 29 | `solve_var_denom_monomial` | `5 + 3x = 17 3x = 12 x = 4` | `5 + 3x = 17; 3x = 12; x = 4` | `PASS` | Multiplied by x and solved. |
| 30 | `solve_var_denom_monomial_lcd` | `3 + 6 = 3x 3x = 9 x = 3` | `3 + 6 = 3x; 9 = 3x; x = 3` | `PASS` | Multiplied by LCD 2x and solved. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `solve_var_denom_extraneous_mcq (KP=4, seed=1)` | Blind Solver computed 'C' vs target ['No Solution'] (VALUE_MISMATCH: That choice does not match the correct answer.). Prompt: 'Solve the equation and check the domain restriction: $\\dfrac{3}{x - 7} + \\dfrac{x}{x - 7} = \\dfrac{10}{x - 7}$'. Reasoning: Clearing denominator yields 3 + x = 10, so x = 7, which violates restriction x != 7, making it No Solution (or C if checking the root x=7 which leads to division by zero). | Audit the prompt wording, target_answer formula, or grading acceptance for 'solve_var_denom_extraneous_mcq' (seed=1) to resolve the discrepancy between independent answer 'C' and target ['No Solution']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `solve_var_denom_extraneous_mcq (KP=4, seed=15)` | Blind Solver computed 'C' vs target ['x = 6'] (VALUE_MISMATCH: That choice does not match the correct answer.). Prompt: 'Solve the equation and check the domain restriction: $\\dfrac{5}{x - 4} + \\dfrac{x}{x - 4} = \\dfrac{11}{x - 4}$'. Reasoning: Clearing denominator gives 5 + x = 11, so x = 6. Wait, 5/(6-4) + 6/(6-4) = 5/2 + 3 = 5.5 = 11/2. Let's check: 5 + x = 11 -> x = 6, which is valid since restriction is x != 4. Therefore options: wait, 5 + x = 11 gives x = 6, which is option D. | Audit the prompt wording, target_answer formula, or grading acceptance for 'solve_var_denom_extraneous_mcq' (seed=15) to resolve the discrepancy between independent answer 'C' and target ['x = 6']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `solve_var_denom_monomial_lcd (KP=1, seed=2)` | Blind Solver computed '14 + 16 = 11x\n11x = 30\nx = 30/11' vs target ['14 + 8 = 11x', '22 = 11x', 'x = 2'] (VALUE_MISMATCH: Step 1: This equation is not equivalent to the original equation. Check your signs and balancing.). Prompt: 'Clear the denominators using the algebraic LCD and solve for $x$ step by step (where $x \\neq 0$): $\\dfrac{7}{2x} + \\dfrac{2}{x} = \\dfrac{11}{4}$'. Reasoning: Used LCD 4x to clear denominators and solve for x. | Audit the prompt wording, target_answer formula, or grading acceptance for 'solve_var_denom_monomial_lcd' (seed=2) to resolve the discrepancy between independent answer '14 + 16 = 11x\n11x = 30\nx = 30/11' and target ['14 + 8 = 11x', '22 = 11x', 'x = 2']. |
