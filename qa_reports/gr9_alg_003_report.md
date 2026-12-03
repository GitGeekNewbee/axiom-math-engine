# Axiom QA Swarm Report: `gr9_alg_003`

**Title:** Multiplying Binomials (FOIL and Double Distribution)  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Runtime:** 4.64s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.570` (H = 6.63 bits, max share = 3.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `0` / `1` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **64** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **16** (False Positives: **0**)
- Spec Traps Verified: **2 / 2**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `dropped_outer_and_inner_terms` | `PASS` | `foil_monic_binomials` | `x^2 - 2x - 8x + 16 x^2 + 16` | Exact expected feedback triggered |
| `last_term_sign_error_neg_times_neg` | `PASS` | `foil_monic_binomials` | `x^2 - 2x - 8x + 16 x^2 - 10*x - 16` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.570` | Shannon Entropy: `6.63` bits | Max Single-Answer Share: `3.0%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **1**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `foil_monic_binomials` | `x^2 - 2x - 8x + 16 x^2 - 10x + 16` | `x^2 - 2x - 8x + 16; x^2 - 10x + 16` | `PASS` | Expanded using FOIL and combined like terms. |
| 1 | `foil_leading_coeff_binomials` | `12x^2 - 8x + 6x - 4 12x^2 - 2x - 4` | `12x^2 - 8x + 6x - 4; 12x^2 - 2x - 4` | `PASS` | Expanded using FOIL and simplified. |
| 2 | `foil_two_variable_binomials` | `9a^2 - 12ab + 15ab - 20b^2 9a^2 + 3ab - 20b^2` | `9a^2 - 12ab + 15ab - 20b^2; 9a^2 + 3ab - 20b^2` | `PASS` | Expanded and simplified with correct alphabetical order for variables. |
| 1 | `double_distribution_binomial_trinomial` | `x^3 + 2x^2 + 5x - 4x^2 - 8x - 20 x^3 - 2x^2 - 3x - 20` | `x^3 + 2x^2 + 5x - 4x^2 - 8x - 20; x^3 - 2x^2 - 3x - 20` | `PASS` | Used double distribution and collected like terms. |
| 8 | `foil_monic_binomials` | `x^2 + 3x + 6x + 18 x^2 + 9x + 18` | `x^2 + 3x + 6x + 18; x^2 + 9x + 18` | `PASS` | Expanded using FOIL and combined like terms. |
| 15 | `foil_leading_coeff_binomials` | `6x^2 + 2x + 9x + 3 6x^2 + 11x + 3` | `6x^2 + 2x + 9x + 3; 6x^2 + 11x + 3` | `PASS` | Expanded using FOIL and combined like terms. |
| 16 | `foil_two_variable_binomials` | `4a^2 - 4ab + 8ab - 8b^2 4a^2 + 4ab - 8b^2` | `4a^2 - 4ab + 8ab - 8b^2; 4a^2 + 4ab - 8b^2` | `PASS` | Expanded and simplified with correct alphabetical order for variables. |
| 8 | `double_distribution_binomial_trinomial` | `x^3 - 3x^2 + 6x + 4x^2 - 12x + 24 x^3 + x^2 - 6x + 24` | `x^3 - 3x^2 + 6x + 4x^2 - 12x + 24; x^3 + x^2 - 6x + 24` | `PASS` | Used double distribution and collected like terms. |
| 15 | `foil_monic_binomials` | `x^2 + 6x - 3x - 18 x^2 + 3x - 18` | `x^2 + 6x - 3x - 18; x^2 + 3x - 18` | `PASS` | Expanded using FOIL and combined like terms. |
| 29 | `foil_leading_coeff_binomials` | `6x^2 - 9x - 10x + 15 6x^2 - 19x + 15` | `6x^2 - 9x - 10x + 15; 6x^2 - 19x + 15` | `PASS` | Expanded using FOIL and combined like terms. |
| 30 | `foil_two_variable_binomials` | `9a^2 - 15ab + 9ab - 15b^2 9a^2 - 6ab - 15b^2` | `9a^2 - 15ab + 9ab - 15b^2; 9a^2 - 6ab - 15b^2` | `PASS` | Expanded and simplified with correct alphabetical order for variables. |
| 15 | `double_distribution_binomial_trinomial` | `x^3 - 4x^2 + 5x - 4x^2 + 16x - 20 x^3 - 8x^2 + 21x - 20` | `x^3 - 4x^2 + 5x - 4x^2 + 16x - 20; x^3 - 8x^2 + 21x - 20` | `PASS` | Used double distribution and collected like terms. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `lesson.md line 66` | Display equation ($$...$$) is 106 chars (> 95 mobile width limit): \left(x + \frac{1}{2}\right)\left(x - \frac{1}{4}\right) = x^2 - \frac{1}{4}x + \frac{1}{2}x - \frac... | Split or shorten the display equation at lesson.md line 66 into <= 95 chars per line to prevent horizontal mobile overflow. |
