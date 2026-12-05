# Axiom QA Swarm Report: `gr9_alg_002`

**Title:** Adding, Subtracting and Distributive Law (Monomial x Polynomial)  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Runtime:** 28.63s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.870` (H = 7.38 bits, max share = 1.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `0` / `1` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **56** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **16** (False Positives: **0**)
- Spec Traps Verified: **2 / 2**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `partial_negative_distribution` | `PASS` | `alg_combined_two_brackets_neg` | `4x + 8 - 6x + 18 -2*x - 10` | Exact expected feedback triggered |
| `reversed_subtract_from_order` | `PASS` | `alg_subtract_poly_from_poly` | `8x^2 + 2x - 2 - 3x^2 + 4x - 4 -5*x^2 - 6*x + 6` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.870` | Shannon Entropy: `7.38` bits | Max Single-Answer Share: `1.0%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.8-flash`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `alg_distribute_neg_monomial` | `-20x^2 - 15x` | `-20x^2 - 15x` | `PASS` | Distribute -5x into (4x + 3): -5x * 4x + (-5x) * 3 = -20x^2 - 15x. |
| 1 | `alg_subtract_poly_from_poly` | `8x^2 + 2x - 2 - 3x^2 + 4x - 4 5x^2 + 6x - 6` | `8x^2 + 2x - 2 - 3x^2 + 4x - 4; 5x^2 + 6x - 6` | `PASS` | Distribute the negative sign across the subtracted polynomial, then combine like terms. |
| 2 | `alg_combined_two_brackets_neg` | `4x + 8 - 6x + 18 -2x + 26` | `4x + 8 - 6x + 18; -2x + 26` | `PASS` | Expand both brackets distributing 4 and -6, then combine like terms. |
| 1 | `alg_nested_bracket_minus_trap` | `4x[5x - x - 3] 4x[4x - 3] 16x^2 - 12x` | `4x[5x - x - 3]; 4x(4x - 3); 16x^2 - 12x` | `PASS` | Remove inner bracket, simplify inside square brackets, then distribute 4x. |
| 8 | `alg_distribute_neg_monomial` | `-30x^2 + 10x` | `-30x^2 + 10x` | `PASS` | Distribute -5x into (6x - 2): -5x * 6x + (-5x) * (-2) = -30x^2 + 10x. |
| 15 | `alg_subtract_poly_from_poly` | `5x^2 + 6x - 2 - 2x^2 + 6x - 4 3x^2 + 12x - 6` | `5x^2 + 6x - 2 - 2x^2 + 6x - 4; 3x^2 + 12x - 6` | `PASS` | Distribute negative sign, then group and simplify like terms. |
| 16 | `alg_combined_two_brackets_neg` | `5x + 25 - 4x + 20 x + 45` | `5x + 25 - 4x + 20; x + 45` | `PASS` | Expand brackets: 5(x+5) - 4(x-5) = 5x + 25 - 4x + 20, then simplify to x + 45. |
| 8 | `alg_nested_bracket_minus_trap` | `5x[6x - x - 6] 5x[5x - 6] 25x^2 - 30x` | `5x[6x - x - 6]; 5x(5x - 6); 25x^2 - 30x` | `PASS` | Expand inner round bracket, simplify terms inside square brackets, then distribute 5x. |
| 15 | `alg_distribute_neg_monomial` | `-12x^2 - 24x` | `-12x^2 - 24x` | `PASS` | Distribute -6x into (2x + 4): -6x * 2x + (-6x) * 4 = -12x^2 - 24x. |
| 29 | `alg_subtract_poly_from_poly` | `6x^2 + 4x - 5 - 3x^2 + 6x - 2 3x^2 + 10x - 7` | `6x^2 + 4x - 5 - 3x^2 + 6x - 2; 3x^2 + 10x - 7` | `PASS` | Distribute negative sign across (3x^2 - 6x + 2) and combine like terms. |
| 30 | `alg_combined_two_brackets_neg` | `3x + 9 - 7x + 28 -4x + 37` | `3x + 9 - 7x + 28; -4x + 37` | `PASS` | Expand 3(x+3) - 7(x-4) into 3x + 9 - 7x + 28 and combine terms to get -4x + 37. |
| 15 | `alg_nested_bracket_minus_trap` | `2x[4x - x - 7] 2x[3x - 7] 6x^2 - 14x` | `2x[4x - x - 7]; 2x(3x - 7); 6x^2 - 14x` | `PASS` | Expand inner parenthesis, combine terms in square brackets, then distribute 2x. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **1** (Jargon: 1, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **MEDIUM** | EFAL Learner Persona | `efal_jargon` | `lesson.md` | The mathematical terms 'monomial' and 'polynomial' are used extensively in the title, headers, and core rules, but are not defined in the Key Vocabulary (EFAL Key Cards). | Add definitions for 'Monomial' (an algebraic expression with only one term, like 3x or -5x^2) and 'Polynomial' (an algebraic expression with two or more terms added or subtracted) to ## Key Vocabulary (EFAL Key Cards). |
