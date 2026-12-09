# Axiom QA Swarm Report: `gr9_alg_012`

**Title:** Adding and Subtracting Algebraic Fractions: Monomial Denominators  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Runtime:** 97.14s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.750` (H = 7.14 bits, max share = 1.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `0` / `1` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **56** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **16** (False Positives: **0**)
- Spec Traps Verified: **4 / 4**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `dropped_brackets_after_minus` | `PASS` | `sub_num_denom_bracket_trap` | `(2(3x - 2) - (3x - 6))/4 (6x - 4 - 3x + 6)/4 3*x/4 - 5/2` | Exact expected feedback triggered |
| `added_denominators_instead_of_lcd` | `PASS` | `add_num_denom_binomial` | `(6(x + 5) + 5(x + 4))/30 2*x/11 + 9/11` | Exact expected feedback triggered |
| `unscaled_numerator_over_lcd` | `PASS` | `add_num_denom_binomial` | `(6(x + 5) + 5(x + 4))/30 x/15 + 3/10` | Exact expected feedback triggered |
| `skipped_final_hcf_reduction` | `PASS` | `sub_monomial_denom_hcf_reduce` | `(2(3x + 1) - (2x - 2))/(8x) (4x + 4)/(8x) (4x + 4)/(8x)` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.750` | Shannon Entropy: `7.14` bits | Max Single-Answer Share: `1.0%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.8-flash`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `add_num_denom_binomial` | `\dfrac{6(x + 5) + 5(x + 4)}{30} \dfrac{11x + 50}{30}` | `(6(x + 5) + 5(x + 4))/30; (11x + 50)/30` | `PASS` | Found LCD = 30, multiplied terms, expanded numerator 6x + 30 + 5x + 20 = 11x + 50. |
| 2 | `sub_monomial_alg_denom` | `\dfrac{8x - 7}{10x^2}` | `(8x - 7)/(10x^2)` | `PASS` | LCD = 10x^2. Numerator becomes 4(2x) - 7 = 8x - 7. |
| 1 | `sub_num_denom_bracket_trap` | `\dfrac{2(3x - 2) - (3x - 6)}{4} \dfrac{6x - 4 - 3x + 6}{4} \dfrac{3x + 2}{4}` | `(2(3x - 2) - (3x - 6))/4; (6x - 4 - 3x + 6)/4; (3x + 2)/4` | `PASS` | LCD = 4. Used brackets after minus sign, expanded 6x - 4 - 3x + 6, simplified to (3x + 2)/4. |
| 1 | `sub_monomial_denom_hcf_reduce` | `\dfrac{2(3x + 1) - (2x - 2)}{8x} \dfrac{4x + 4}{8x} \dfrac{x + 1}{2x}` | `(2(3x + 1) - (2x - 2))/(8x); (4x + 4)/(8x); (x + 1)/(2x)` | `PASS` | LCD = 8x. Expanded numerator to 4x + 4. Factored out HCF of 4 to get (x + 1)/(2x). |
| 15 | `add_num_denom_binomial` | `\dfrac{3(x + 2) + 4(2x - 4)}{12} \dfrac{11x - 10}{12}` | `(3(x + 2) + 4(2x - 4))/12; (11x - 10)/12` | `PASS` | LCD = 12. Expanded numerator 3x + 6 + 8x - 16 = 11x - 10. |
| 16 | `sub_monomial_alg_denom` | `\dfrac{9x - 1}{12x^2}` | `(9x - 1)/(12x^2)` | `PASS` | LCD = 12x^2. Numerator becomes 3(3x) - 1 = 9x - 1. |
| 8 | `sub_num_denom_bracket_trap` | `\dfrac{3(2x - 4) - (2x - 5)}{12} \dfrac{6x - 12 - 2x + 5}{12} \dfrac{4x - 7}{12}` | `(3(2x - 4) - (2x - 5))/12; (6x - 12 - 2x + 5)/12; (4x - 7)/12` | `PASS` | LCD = 12. Expanded numerator 6x - 12 - 2x + 5 = 4x - 7. |
| 8 | `sub_monomial_denom_hcf_reduce` | `\dfrac{3(3x + 5) - (x - 1)}{12x} \dfrac{8x + 16}{12x} \dfrac{2x + 4}{3x}` | `(3(3x + 5) - (x - 1))/(12x); (8x + 16)/(12x); (2x + 4)/(3x)` | `PASS` | LCD = 12x. Expanded numerator to 8x + 16. Divided HCF 4 from numerator and denominator. |
| 29 | `add_num_denom_binomial` | `\dfrac{2(3x + 5) + (x - 3)}{6} \dfrac{7x + 7}{6}` | `(2(3x + 5) + 1(x - 3))/6; (7x + 7)/6` | `PASS` | LCD = 6. Expanded numerator 6x + 10 + x - 3 = 7x + 7. |
| 30 | `sub_monomial_alg_denom` | `\dfrac{6x - 7}{10x^2}` | `(6x - 7)/(10x^2)` | `PASS` | LCD = 10x^2. Numerator becomes 3(2x) - 7 = 6x - 7. |
| 15 | `sub_num_denom_bracket_trap` | `\dfrac{2(4x - 1) - (3x - 6)}{6} \dfrac{8x - 2 - 3x + 6}{6} \dfrac{5x + 4}{6}` | `(2(4x - 1) - (3x - 6))/6; (8x - 2 - 3x + 6)/6; (5x + 4)/6` | `PASS` | LCD = 6. Expanded numerator 8x - 2 - 3x + 6 = 5x + 4. |
| 15 | `sub_monomial_denom_hcf_reduce` | `\dfrac{2(2x + 5) - (2x - 2)}{6x} \dfrac{2x + 12}{6x} \dfrac{x + 6}{3x}` | `(2(2x + 5) - (2x - 2))/(6x); (2x + 12)/(6x); (x + 6)/(3x)` | `PASS` | LCD = 6x. Expanded numerator to 2x + 12. Divided HCF 2 from numerator and denominator. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **1** (Jargon: 1, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **MEDIUM** | EFAL Learner Persona | `efal_jargon` | `lesson.md Worked Example 1 heading & Step 4` | The technical terms 'binomial' (in headings) and 'polynomial' (in Step 4) are used without being defined in the EFAL Key Cards. | Add 'Binomial' (a two-term expression like x + 3) to the EFAL Key Cards, or simplify the heading to 'Two-Term Numerators' and replace 'polynomial' in Step 4 with 'algebraic expression'. |
