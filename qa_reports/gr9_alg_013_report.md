# Axiom QA Swarm Report: `gr9_alg_013`

**Title:** Adding and Subtracting Algebraic Fractions: Simple Binomial Denominators  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `SHIP`  
**Runtime:** 6.16s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **SHIP** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.750` (H = 7.14 bits, max share = 1.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `0` / `0` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **64** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **16** (False Positives: **0**)
- Spec Traps Verified: **4 / 4**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `unfactored_lcd_bloat` | `PASS` | `sub_hcf_shared_binomial_denom` | `(7x(x - 2) - (x + 2)(2x - 4))/((2x - 4)(x - 2)) (7x - 2x - 4)/(2(x - 2)) (5x - 4)/(2(x - 2))` | Exact expected feedback triggered |
| `ignored_sign_change_denom` | `PASS` | `add_sub_sign_change_denom` | `8/(x - 7) - 5/(x - 7) 13/(x - 7)` | Exact expected feedback triggered |
| `failed_negative_distribution_binomial` | `PASS` | `sub_distinct_binomial_denom` | `(5(x + 3) - (x - 4))/((x - 4)(x + 3)) (5x + 15 - x + 4)/((x - 4)(x + 3)) (4*x + 11)/((x - 4)*(x + 3))` | Exact expected feedback triggered |
| `added_numerators_without_lcd` | `PASS` | `add_distinct_binomial_denom` | `(3(x - 2) + 4(x + 3))/((x + 3)(x - 2)) 7/(2*x + 1)` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.750` | Shannon Entropy: `7.14` bits | Max Single-Answer Share: `1.0%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.8-flash`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `add_distinct_binomial_denom` | `\dfrac{3(x-2)+4(x+3)}{(x+3)(x-2)} \dfrac{7x+6}{(x+3)(x-2)}` | `(3(x - 2) + 4(x + 3))/((x + 3)(x - 2)); (7x + 6)/((x + 3)(x - 2))` | `PASS` | Combined fractions over LCD (x+3)(x-2) and expanded numerator. |
| 2 | `sub_distinct_binomial_denom` | `\dfrac{5(x+3)-(x-4)}{(x-4)(x+3)} \dfrac{5x+15-x+4}{(x-4)(x+3)} \dfrac{4x+19}{(x-4)(x+3)}` | `(5(x + 3) - (x - 4))/((x - 4)(x + 3)); (5x + 15 - x + 4)/((x - 4)(x + 3)); (4x + 19)/((x - 4)(x + 3))` | `PASS` | Combined with LCD (x-4)(x+3), distributed the negative sign, and simplified numerator. |
| 1 | `add_sub_sign_change_denom` | `\dfrac{8}{x-7}-\dfrac{5}{x-7} \dfrac{3}{x-7}` | `8/(x - 7) - 5/(x - 7); 3/(x - 7)` | `PASS` | Applied sign change to second fraction to make denominators identical. |
| 1 | `sub_hcf_shared_binomial_denom` | `\dfrac{7x}{2(x-2)}-\dfrac{x+2}{x-2} \dfrac{7x-2(x+2)}{2(x-2)} \dfrac{5x-4}{2(x-2)}` | `(7x - 2(x + 2))/(2(x - 2)); (7x - 2x - 4)/(2(x - 2)); (5x - 4)/(2(x - 2))` | `PASS` | Factored denominator as 2(x-2), used LCD 2(x-2), and simplified. |
| 15 | `add_distinct_binomial_denom` | `\dfrac{5(x-4)+3(x+3)}{(x+3)(x-4)} \dfrac{8x-11}{(x+3)(x-4)}` | `(5(x - 4) + 3(x + 3))/((x + 3)(x - 4)); (8x - 11)/((x + 3)(x - 4))` | `PASS` | Combined fractions over LCD (x+3)(x-4) and expanded numerator. |
| 16 | `sub_distinct_binomial_denom` | `\dfrac{4(x+3)-3(x-5)}{(x-5)(x+3)} \dfrac{4x+12-3x+15}{(x-5)(x+3)} \dfrac{x+27}{(x-5)(x+3)}` | `(4(x + 3) - 3(x - 5))/((x - 5)(x + 3)); (4x + 12 - 3x + 15)/((x - 5)(x + 3)); (x + 27)/((x - 5)(x + 3))` | `PASS` | Combined with LCD (x-5)(x+3), distributed the negative sign, and simplified numerator. |
| 8 | `add_sub_sign_change_denom` | `\dfrac{8}{x-6}+\dfrac{1}{x-6} \dfrac{9}{x-6}` | `8/(x - 6) + 1/(x - 6); 9/(x - 6)` | `PASS` | Applied sign change to second denominator and added numerators. |
| 8 | `sub_hcf_shared_binomial_denom` | `\dfrac{7x}{3(x-4)}-\dfrac{x+1}{x-4} \dfrac{7x-3(x+1)}{3(x-4)} \dfrac{4x-3}{3(x-4)}` | `(7x - 3(x + 1))/(3(x - 4)); (7x - 3x - 3)/(3(x - 4)); (4x - 3)/(3(x - 4))` | `PASS` | Factored 3(x-4), used LCD 3(x-4), and simplified. |
| 29 | `add_distinct_binomial_denom` | `\dfrac{3(x-3)+4(x+5)}{(x+5)(x-3)} \dfrac{7x+11}{(x+5)(x-3)}` | `(3(x - 3) + 4(x + 5))/((x + 5)(x - 3)); (7x + 11)/((x + 5)(x - 3))` | `PASS` | Combined fractions over LCD (x+5)(x-3) and expanded numerator. |
| 30 | `sub_distinct_binomial_denom` | `\dfrac{6(x+5)-1(x-1)}{(x-1)(x+5)} \dfrac{6x+30-x+1}{(x-1)(x+5)} \dfrac{5x+31}{(x-1)(x+5)}` | `(6(x + 5) - (x - 1))/((x - 1)(x + 5)); (6x + 30 - x + 1)/((x - 1)(x + 5)); (5x + 31)/((x - 1)(x + 5))` | `PASS` | Combined with LCD (x-1)(x+5), distributed the negative sign, and simplified numerator. |
| 15 | `add_sub_sign_change_denom` | `\dfrac{5}{x-3}-\dfrac{3}{x-3} \dfrac{2}{x-3}` | `5/(x - 3) - 3/(x - 3); 2/(x - 3)` | `PASS` | Applied sign change to second denominator and subtracted numerators. |
| 15 | `sub_hcf_shared_binomial_denom` | `\dfrac{7x}{2(x-2)}-\dfrac{x+1}{x-2} \dfrac{7x-2(x+1)}{2(x-2)} \dfrac{5x-2}{2(x-2)}` | `(7x - 2(x + 1))/(2(x - 2)); (7x - 2x - 2)/(2(x - 2)); (5x - 2)/(2(x - 2))` | `PASS` | Factored 2(x-2), used LCD 2(x-2), and simplified. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

No issues found. Ready to ship.
