# Axiom QA Swarm Report: `gr9_alg_011`

**Title:** Multiplying and Dividing Algebraic Fractions  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `BLOCK`  
**Runtime:** 96.26s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **BLOCK** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `58.3%` (7/12) |
| Unique Answer Ratio (200 seeds) | `0.665` (H = 6.91 bits, max share = 3.5%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `5` / `0` / `0` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **56** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **16** (False Positives: **0**)
- Spec Traps Verified: **4 / 4**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `inverted_dividend_instead_of_divisor` | `PASS` | `div_dots_hcf_invert` | `((x + 3)(x - 3))/(5x) * (20x^2)/(5(x + 3)) 5/(4*x*(x - 3))` | Exact expected feedback triggered |
| `cancelled_before_inverting` | `PASS` | `div_dots_hcf_invert` | `((x + 3)(x - 3))/(5x) * (20x^2)/(5(x + 3)) (x + 3)*(5*x^2 - 45)/(100*x^3)` | Exact expected feedback triggered |
| `dropped_sign_change_negative` | `PASS` | `mul_trinomial_sign_change` | `((x + 6)(x + 5))/(-(x - 2)) * (x - 2)/(x + 5) x + 6` | Exact expected feedback triggered |
| `unsimplified_product_or_exponent` | `PASS` | `mul_hcf_monomial_cancel` | `15*x^3` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.665` | Shannon Entropy: `6.91` bits | Max Single-Answer Share: `3.5%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.8-flash`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `mul_hcf_monomial_cancel` | `3x` | `15x` | `FAIL` | VALUE_MISMATCH: Expression is not mathematically equivalent to the solution. \| Solver: Factor out 5, cancel (x+5), simplify 18x^2 / 6x to 3 |
| 2 | `div_dots_hcf_invert` | `\dfrac{x - 3}{5x} \times \dfrac{20x^2}{5(x + 3)} \dfrac{4x(x - 3)}{x + 3}` | `((x + 3)(x - 3))/(5x) * (20x^2)/(5(x + 3)); (4x(x - 3))/5` | `FAIL` | VALUE_MISMATCH: Step 1: Check your algebraic simplification on this line. \| Solver: Inverted divisor and factorised completely, then simpli |
| 1 | `mul_trinomial_sign_change` | `\dfrac{(x + 5)(x + 6)}{-(x - 2)} \times \dfrac{x - 2}{x + 5} -(x + 6)` | `((x + 6)(x + 5))/(-(x - 2)) * (x - 2)/(x + 5); -x - 6` | `PASS` | Factorised numerator, applied sign change on (2-x) to -(x-2), cancelled terms. |
| 1 | `div_hcf_trinomial_dots_exp` | `\dfrac{3(x + 4)(x - 3)}{(x - 3)(x + 3)} \times \dfrac{x^3(x - 3)}{15x(x + 4)} \dfrac{x^2(x - 3)}{5(x + 3)}` | `(3(x + 3)(x + 4))/((x + 3)(x - 3)) * (x^3(x - 3))/(15x(x + 4)); x^2/5` | `FAIL` | VALUE_MISMATCH: Step 1: Check your algebraic simplification on this line. \| Solver: Inverted division, factorised all components, and simpl |
| 15 | `mul_hcf_monomial_cancel` | `3x` | `15x` | `FAIL` | VALUE_MISMATCH: Expression is not mathematically equivalent to the solution. \| Solver: Factor out 5, cancel (x-2), simplify 9x^2 / 3x to 3x |
| 16 | `div_dots_hcf_invert` | `\dfrac{(x - 3)(x + 3)}{4x} \times \dfrac{8x^2}{3(x - 3)} \dfrac{2x(x + 3)}{3}` | `((x + 3)(x - 3))/(4x) * (8x^2)/(3(x - 3)); (2x(x + 3))/3` | `PASS` | Inverted divisor, factorised differences of squares and HCFs, cancelled terms. |
| 8 | `mul_trinomial_sign_change` | `\dfrac{(x - 4)(x - 2)}{-(x - 3)} \times \dfrac{x - 3}{x - 4} -(x - 2)` | `((x - 2)(x - 4))/(-(x - 3)) * (x - 3)/(x - 4); -x + 2` | `PASS` | Factorised trinomial, applied sign change rule, and cancelled common factors. |
| 8 | `div_hcf_trinomial_dots_exp` | `\dfrac{2(x - 5)(x + 4)}{(x - 4)(x + 4)} \times \dfrac{x^4(x - 4)}{10x(x - 5)} \dfrac{x^3}{5}` | `(2(x + 4)(x - 5))/((x + 4)(x - 4)) * (x^4(x - 4))/(10x(x - 5)); x^3/5` | `PASS` | Inverted divisor, fully factorised, and simplified expressions. |
| 29 | `mul_hcf_monomial_cancel` | `4x` | `20x` | `FAIL` | VALUE_MISMATCH: Expression is not mathematically equivalent to the solution. \| Solver: Factor out 5, cancel (x+6), simplify 20x^2 / 5x to 4 |
| 30 | `div_dots_hcf_invert` | `\dfrac{(x - 5)(x + 5)}{5x} \times \dfrac{10x^2}{5(x + 5)} \dfrac{2x(x - 5)}{5}` | `((x + 5)(x - 5))/(5x) * (10x^2)/(5(x + 5)); (2x(x - 5))/5` | `PASS` | Inverted divisor, factorised dots and HCF, then simplified. |
| 15 | `mul_trinomial_sign_change` | `\dfrac{(x + 6)(x + 4)}{-(x - 5)} \times \dfrac{x - 5}{x + 4} -(x + 6)` | `((x + 6)(x + 4))/(-(x - 5)) * (x - 5)/(x + 4); -x - 6` | `PASS` | Factorised trinomial, applied sign change, and simplified terms. |
| 15 | `div_hcf_trinomial_dots_exp` | `\dfrac{2(x - 4)(x + 3)}{(x - 3)(x + 3)} \times \dfrac{x^3(x - 3)}{6x(x - 4)} \dfrac{x^2}{3}` | `(2(x + 3)(x - 4))/((x + 3)(x - 3)) * (x^3(x - 3))/(6x(x - 4)); x^2/3` | `PASS` | Inverted second fraction, factorised completely, and cancelled common factors. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `div_dots_hcf_invert (KP=1, seed=2)` | Blind Solver computed '\\dfrac{x - 3}{5x} \\times \\dfrac{20x^2}{5(x + 3)}\n\\dfrac{4x(x - 3)}{x + 3}' vs target ['((x + 3)(x - 3))/(5x) * (20x^2)/(5(x + 3))', '(4x(x - 3))/5'] (VALUE_MISMATCH: Step 1: Check your algebraic simplification on this line.). Prompt: 'Invert the divisor, factorise completely, and simplify step by step (where $x \\neq 0, -3$): $\\dfrac{x^2 - 9}{5x} \\div \\dfrac{5x + 15}{20x^2}$'. Reasoning: Inverted divisor and factorised completely, then simplified. | Audit the prompt wording, target_answer formula, or grading acceptance for 'div_dots_hcf_invert' (seed=2) to resolve the discrepancy between independent answer '\\dfrac{x - 3}{5x} \\times \\dfrac{20x^2}{5(x + 3)}\n\\dfrac{4x(x - 3)}{x + 3}' and target ['((x + 3)(x - 3))/(5x) * (20x^2)/(5(x + 3))', '(4x(x - 3))/5']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `div_hcf_trinomial_dots_exp (KP=3, seed=1)` | Blind Solver computed '\\dfrac{3(x + 4)(x - 3)}{(x - 3)(x + 3)} \\times \\dfrac{x^3(x - 3)}{15x(x + 4)}\n\\dfrac{x^2(x - 3)}{5(x + 3)}' vs target ['(3(x + 3)(x + 4))/((x + 3)(x - 3)) * (x^3(x - 3))/(15x(x + 4))', 'x^2/5'] (VALUE_MISMATCH: Step 1: Check your algebraic simplification on this line.). Prompt: 'Invert the divisor, factorise completely, and simplify step by step (where $x \\neq 0, \\pm 3, -4$): $\\dfrac{3x^2 + 21x + 36}{x^2 - 9} \\div \\dfrac{15x^2 + 60x}{x^{4} - 3x^{3}}$'. Reasoning: Inverted division, factorised all components, and simplified common factors. | Audit the prompt wording, target_answer formula, or grading acceptance for 'div_hcf_trinomial_dots_exp' (seed=1) to resolve the discrepancy between independent answer '\\dfrac{3(x + 4)(x - 3)}{(x - 3)(x + 3)} \\times \\dfrac{x^3(x - 3)}{15x(x + 4)}\n\\dfrac{x^2(x - 3)}{5(x + 3)}' and target ['(3(x + 3)(x + 4))/((x + 3)(x - 3)) * (x^3(x - 3))/(15x(x + 4))', 'x^2/5']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `mul_hcf_monomial_cancel (KP=1, seed=1)` | Blind Solver computed '3x' vs target ['15x'] (VALUE_MISMATCH: Expression is not mathematically equivalent to the solution.). Prompt: 'Simplify completely (where $x \\neq 0, -5$): $\\dfrac{5x + 25}{6x} \\times \\dfrac{18x^2}{x + 5}$'. Reasoning: Factor out 5, cancel (x+5), simplify 18x^2 / 6x to 3x. | Audit the prompt wording, target_answer formula, or grading acceptance for 'mul_hcf_monomial_cancel' (seed=1) to resolve the discrepancy between independent answer '3x' and target ['15x']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `mul_hcf_monomial_cancel (KP=1, seed=15)` | Blind Solver computed '3x' vs target ['15x'] (VALUE_MISMATCH: Expression is not mathematically equivalent to the solution.). Prompt: 'Simplify completely (where $x \\neq 0, 2$): $\\dfrac{5x - 10}{3x} \\times \\dfrac{9x^2}{x - 2}$'. Reasoning: Factor out 5, cancel (x-2), simplify 9x^2 / 3x to 3x. | Audit the prompt wording, target_answer formula, or grading acceptance for 'mul_hcf_monomial_cancel' (seed=15) to resolve the discrepancy between independent answer '3x' and target ['15x']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `mul_hcf_monomial_cancel (KP=1, seed=29)` | Blind Solver computed '4x' vs target ['20x'] (VALUE_MISMATCH: Expression is not mathematically equivalent to the solution.). Prompt: 'Simplify completely (where $x \\neq 0, -6$): $\\dfrac{5x + 30}{5x} \\times \\dfrac{20x^2}{x + 6}$'. Reasoning: Factor out 5, cancel (x+6), simplify 20x^2 / 5x to 4x. | Audit the prompt wording, target_answer formula, or grading acceptance for 'mul_hcf_monomial_cancel' (seed=29) to resolve the discrepancy between independent answer '4x' and target ['20x']. |
