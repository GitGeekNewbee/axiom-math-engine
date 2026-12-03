# Axiom QA Swarm Report: `gr9_alg_005`

**Title:** Dividing Polynomials by Monomials and Mixed Simplification  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Runtime:** 4.28s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.695` (H = 6.94 bits, max share = 3.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `0` / `1` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **64** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **16** (False Positives: **0**)
- Spec Traps Verified: **2 / 2**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `illegal_partial_cancellation_across_addition` | `PASS` | `div_binomial_by_monomial_self_cancel` | `\dfrac{12x^2}{4x} + \dfrac{4x}{4x} 12*x^2` | Exact expected feedback triggered |
| `dropped_one_on_self_cancellation` | `PASS` | `div_binomial_by_monomial_self_cancel` | `\dfrac{12x^2}{4x} + \dfrac{4x}{4x} 3*x` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.695` | Shannon Entropy: `6.94` bits | Max Single-Answer Share: `3.0%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **1**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `div_binomial_by_monomial_self_cancel` | `\dfrac{12x^2}{4x} + \dfrac{4x}{4x} 3x + 1` | `\dfrac{12x^2}{4x} + \dfrac{4x}{4x}; 3x + 1` | `PASS` | Divide each term by 4x and simplify. |
| 1 | `div_trinomial_two_var_monomial` | `\dfrac{12a^3b^5}{3ab^2} + \dfrac{21a^2b^6}{3ab^2} - \dfrac{3ab^2}{3ab^2} 4a^2b^3 + 7ab^4 - 1` | `\dfrac{12a^3b^5}{3ab^2} + \dfrac{21a^2b^6}{3ab^2} - \dfrac{3ab^2}{3ab^2}; 4a^2b^3 + 7ab^4 - 1` | `PASS` | Divide each term in the trinomial by the monomial 3ab^2. |
| 2 | `div_poly_leaving_positive_denom` | `\dfrac{16x^3}{4x^2} - \dfrac{8x^2}{4x^2} - \dfrac{20}{4x^2} 4x - 2 - \dfrac{5}{x^2}` | `\dfrac{16x^3}{4x^2} - \dfrac{8x^2}{4x^2} - \dfrac{20}{4x^2}; 4x - 2 - \dfrac{5}{x^2}` | `PASS` | Divide each term and leave non-zero negative exponent terms as positive denominators. |
| 1 | `mixed_div_and_neg_distribution` | `(5x^2 - 3x) - (4x^2 - 12x) 5x^2 - 3x - 4x^2 + 12x = x^2 + 9x` | `5x^2 - 3x - 4x^2 + 12x; x^2 + 9x` | `PASS` | Perform division first, then distribute the negative sign and collect like terms. |
| 8 | `div_binomial_by_monomial_self_cancel` | `\dfrac{30x^2}{5x} - \dfrac{5x}{5x} 6x - 1` | `\dfrac{30x^2}{5x} - \dfrac{5x}{5x}; 6x - 1` | `PASS` | Divide each term by 5x and simplify. |
| 15 | `div_trinomial_two_var_monomial` | `\dfrac{10a^4b^5}{5ab^2} + \dfrac{30a^2b^6}{5ab^2} - \dfrac{5ab^2}{5ab^2} 2a^3b^3 + 6ab^4 - 1` | `\dfrac{10a^4b^5}{5ab^2} + \dfrac{30a^2b^6}{5ab^2} - \dfrac{5ab^2}{5ab^2}; 2a^3b^3 + 6ab^4 - 1` | `PASS` | Divide each term in the trinomial by the monomial 5ab^2. |
| 16 | `div_poly_leaving_positive_denom` | `\dfrac{12x^3}{3x^2} - \dfrac{9x^2}{3x^2} - \dfrac{15}{3x^2} 4x - 3 - \dfrac{5}{x^2}` | `\dfrac{12x^3}{3x^2} - \dfrac{9x^2}{3x^2} - \dfrac{15}{3x^2}; 4x - 3 - \dfrac{5}{x^2}` | `PASS` | Divide each term by 3x^2 and keep positive denominators. |
| 8 | `mixed_div_and_neg_distribution` | `(3x^2 - 3x) - (4x^2 - 16x) 3x^2 - 3x - 4x^2 + 16x = -x^2 + 13x` | `3x^2 - 3x - 4x^2 + 16x; -x^2 + 13x` | `PASS` | Divide, distribute the negative sign, and simplify. |
| 15 | `div_binomial_by_monomial_self_cancel` | `\dfrac{20x^2}{4x} + \dfrac{4x}{4x} 5x + 1` | `\dfrac{20x^2}{4x} + \dfrac{4x}{4x}; 5x + 1` | `PASS` | Divide each term by 4x and simplify. |
| 29 | `div_trinomial_two_var_monomial` | `\dfrac{20a^4b^4}{4ab^2} + \dfrac{24a^2b^5}{4ab^2} - \dfrac{4ab^2}{4ab^2} 5a^3b^2 + 6ab^3 - 1` | `\dfrac{20a^4b^4}{4ab^2} + \dfrac{24a^2b^5}{4ab^2} - \dfrac{4ab^2}{4ab^2}; 5a^3b^2 + 6ab^3 - 1` | `PASS` | Divide each term by 4ab^2. |
| 30 | `div_poly_leaving_positive_denom` | `\dfrac{12x^3}{4x^2} - \dfrac{8x^2}{4x^2} - \dfrac{12}{4x^2} 3x - 2 - \dfrac{3}{x^2}` | `\dfrac{12x^3}{4x^2} - \dfrac{8x^2}{4x^2} - \dfrac{12}{4x^2}; 3x - 2 - \dfrac{3}{x^2}` | `PASS` | Divide each term by 4x^2, leaving positive denominators. |
| 15 | `mixed_div_and_neg_distribution` | `(5x^2 - 2x) - (3x^2 - 15x) 5x^2 - 2x - 3x^2 + 15x = 2x^2 + 13x` | `5x^2 - 2x - 3x^2 + 15x; 2x^2 + 13x` | `PASS` | Divide, distribute the negative, and simplify. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `lesson.md line 52` | Display equation ($$...$$) is 115 chars (> 95 mobile width limit): \frac{9a^3 b^5 + 24a^2 b^8 - 3ab^3}{3ab^3} = \frac{9a^3 b^5}{3ab^3} + \frac{24a^2 b^8}{3ab^3} - \fra... | Split or shorten the display equation at lesson.md line 52 into <= 95 chars per line to prevent horizontal mobile overflow. |
