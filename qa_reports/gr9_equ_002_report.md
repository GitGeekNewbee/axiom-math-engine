# Axiom QA Swarm Report: `gr9_equ_002`

**Title:** Linear Equations With Numerical Fractions  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `BLOCK`  
**Runtime:** 75.65s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **BLOCK** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `91.7%` (11/12) |
| Unique Answer Ratio (200 seeds) | `0.715` (H = 7.03 bits, max share = 1.5%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `1` / `0` / `0` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **78** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **16** (False Positives: **0**)
- Spec Traps Verified: **2 / 2**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `forgot_lcd_on_constant` | `PASS` | `solve_frac_sum_const` | `x + 2x = 36 3x = 36 x = 3` | Exact expected feedback triggered |
| `dropped_brackets_after_minus_fraction` | `PASS` | `solve_frac_binomial_sub_const` | `4(x - 1) - 3(x + 1) = 36 4x - 4 - 3x - 3 = 36 x = 37` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.715` | Shannon Entropy: `7.03` bits | Max Single-Answer Share: `1.5%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `solve_frac_sum_const` | `2x + x = 30 3x = 30 x = 10` | `2x + x = 30; 3x = 30; x = 10` | `PASS` | LCD is 6; multiplying by 6 gives 2x + x = 30, which simplifies to 3x = 30, so x = 10. |
| 2 | `solve_frac_cross_binomial` | `2(x + 1) = 4(x - 5) 2x + 2 = 4x - 20 x = 11` | `(x + 1) = 2(x - 5); x + 1 = 2x - 10; x = 11` | `PASS` | Cross multiplying yields 2(x + 1) = 4(x - 5), expanding gives 2x + 2 = 4x - 20, leading to x = 11. |
| 1 | `solve_frac_binomial_sub_const` | `4(x - 1) - 3(x + 1) = 36 4x - 4 - 3x - 3 = 36 x = 43` | `4(x - 1) - 3(x + 1) = 36; 4x - 4 - 3x - 3 = 36; x = 43` | `PASS` | LCD is 12; multiplying gives 4(x - 1) - 3(x + 1) = 36, expanding to x - 7 = 36, so x = 43. |
| 1 | `solve_frac_three_terms_mixed` | `4(2x - 2) - 3(x + 1) = 12 + x 8x - 8 - 3x - 3 = 12 + x x = 5.75` | `4(2x - 2) - 3(x + 1) = 12 + x; 8x - 8 - 3x - 3 = 12 + x; x = 23/4` | `PASS` | LCD is 12; multiplying all terms gives 4(2x - 2) - 3(x + 1) = 12 + x, which simplifies to 4x = 23, so x = 23/4. |
| 15 | `solve_frac_sum_const` | `2x + 5x = 70 7x = 70 x = 10` | `2x + 5x = 70; 7x = 70; x = 10` | `PASS` | LCD is 10; multiplying by 10 yields 2x + 5x = 70, which simplifies to 7x = 70, so x = 10. |
| 16 | `solve_frac_cross_binomial` | `2(x - 3) = 4(x - 3) 2x - 6 = 4x - 12 x = 3` | `(x - 3) = 2(x - 3); x - 3 = 2x - 6; x = 3` | `PASS` | Cross multiplying yields 2(x - 3) = 4(x - 3), expanding gives 2x - 6 = 4x - 12, leading to x = 3. |
| 8 | `solve_frac_binomial_sub_const` | `3(x + 1) - (x - 2) = 18 3x + 3 - x + 2 = 18 x = 6.5` | `3(x + 1) - (x - 2) = 18; 3x + 3 - x + 2 = 18; x = 13/2` | `PASS` | LCD is 6; multiplying gives 3(x + 1) - (x - 2) = 18, simplifying to 2x + 5 = 18, so x = 13/2. |
| 15 | `solve_frac_three_terms_mixed` | `3(2x - 2) - 4(2x - 1) = 12 + x 6x - 6 - 8x + 4 = 12 + x x = -4.666` | `3(2x - 2) - 4(2x - 1) = 12 + x; 6x - 6 - 8x + 4 = 12 + x; x = -14/3` | `FAIL` | VALUE_MISMATCH: Step 3 (Final Answer): Check your final value for x. \| Solver: LCD is 12; multiplying all terms gives 3(2x - 2) - 4(2x - 1) |
| 29 | `solve_frac_sum_const` | `3x + x = 24 4x = 24 x = 6` | `3x + x = 24; 4x = 24; x = 6` | `PASS` | LCD is 6; multiplying by 6 yields 3x + x = 24, which simplifies to 4x = 24, so x = 6. |
| 30 | `solve_frac_cross_binomial` | `4(x + 4) = 3(x - 2) 4x + 16 = 3x - 6 x = -22` | `4(x + 4) = 3(x - 2); 4x + 16 = 3x - 6; x = -22` | `PASS` | Cross multiplying yields 4(x + 4) = 3(x - 2), expanding gives 4x + 16 = 3x - 6, leading to x = -22. |
| 15 | `solve_frac_binomial_sub_const` | `4(x - 3) - 3(x + 1) = 12 4x - 12 - 3x - 3 = 12 x = 27` | `4(x - 3) - 3(x + 1) = 12; 4x - 12 - 3x - 3 = 12; x = 27` | `PASS` | LCD is 12; multiplying gives 4(x - 3) - 3(x + 1) = 12, expanding to x - 15 = 12, so x = 27. |
| 29 | `solve_frac_three_terms_mixed` | `5(2x + 3) - 3(x - 2) = 45 + x 10x + 15 - 3x + 6 = 45 + x x = 4` | `5(2x + 3) - 3(x - 2) = 45 + x; 10x + 15 - 3x + 6 = 45 + x; x = 4` | `PASS` | LCD is 15; multiplying all terms gives 5(2x + 3) - 3(x - 2) = 45 + x, which simplifies to 6x + 21 = 45 + x, so x = 4. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `solve_frac_three_terms_mixed (KP=4, seed=15)` | Blind Solver computed '3(2x - 2) - 4(2x - 1) = 12 + x\n6x - 6 - 8x + 4 = 12 + x\nx = -4.666' vs target ['3(2x - 2) - 4(2x - 1) = 12 + x', '6x - 6 - 8x + 4 = 12 + x', 'x = -14/3'] (VALUE_MISMATCH: Step 3 (Final Answer): Check your final value for x.). Prompt: 'Clear all denominators using the LCD (remember to multiply $1$ as well) and solve for $x$: $\\dfrac{2x - 2}{4} - \\dfrac{2x - 1}{3} = 1 + \\dfrac{x}{12}$'. Reasoning: LCD is 12; multiplying all terms gives 3(2x - 2) - 4(2x - 1) = 12 + x, which simplifies to -3x = 14, so x = -14/3. | Audit the prompt wording, target_answer formula, or grading acceptance for 'solve_frac_three_terms_mixed' (seed=15) to resolve the discrepancy between independent answer '3(2x - 2) - 4(2x - 1) = 12 + x\n6x - 6 - 8x + 4 = 12 + x\nx = -4.666' and target ['3(2x - 2) - 4(2x - 1) = 12 + x', '6x - 6 - 8x + 4 = 12 + x', 'x = -14/3']. |
