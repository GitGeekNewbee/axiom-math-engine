# Axiom QA Swarm Report: `gr9_alg_004`

**Title:** Special Products: Squaring Binomials and Difference of Two Squares  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `SHIP`  
**Runtime:** 4.38s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **SHIP** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.325` (H = 5.39 bits, max share = 7.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `0` / `0` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **44** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **20** (False Positives: **0**)
- Spec Traps Verified: **2 / 2**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `dropped_middle_term_in_square` | `PASS` | `spec_prod_square_monic` | `x^2 + 9` | Exact expected feedback triggered |
| `sign_error_on_neg_outside_square` | `PASS` | `spec_prod_neg_outside_square` | `x^2 - 4*x + 4` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.325` | Shannon Entropy: `5.39` bits | Max Single-Answer Share: `7.0%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `spec_prod_square_monic` | `x^2 + 6x + 9` | `x^2 + 6x + 9` | `PASS` | Expanded using (a+b)^2 = a^2 + 2ab + b^2. |
| 2 | `spec_prod_sum_diff_monic` | `x^2 - 9` | `x^2 - 9` | `PASS` | Applied difference of two squares: (a+b)(a-b) = a^2 - b^2. |
| 1 | `spec_prod_square_coeff` | `4x^2 + 20x + 25` | `4x^2 + 20x + 25` | `PASS` | Expanded (2x)^2 + 2(2x)(5) + 5^2. |
| 2 | `spec_prod_sum_diff_two_var` | `9a^2 - 4b^2` | `9a^2 - 4b^2` | `PASS` | Applied difference of two squares: (3a)^2 - (2b)^2. |
| 1 | `spec_prod_neg_outside_square` | `-x^2 + 4x - 4` | `-x^2 + 4x - 4` | `PASS` | Expanded (x-2)^2 first and distributed the negative sign. |
| 15 | `spec_prod_square_monic` | `x^2 - 18x + 81` | `x^2 - 18x + 81` | `PASS` | Expanded using (a-b)^2 = a^2 - 2ab + b^2. |
| 16 | `spec_prod_sum_diff_monic` | `x^2 - 100` | `x^2 - 100` | `PASS` | Applied difference of two squares: x^2 - 10^2. |
| 15 | `spec_prod_square_coeff` | `9x^2 - 6x + 1` | `9x^2 - 6x + 1` | `PASS` | Expanded (3x)^2 - 2(3x)(1) + 1^2. |
| 16 | `spec_prod_sum_diff_two_var` | `9a^2 - 25b^2` | `9a^2 - 25b^2` | `PASS` | Applied difference of two squares: (3a)^2 - (5b)^2. |
| 8 | `spec_prod_neg_outside_square` | `-x^2 + 14x - 49` | `-x^2 + 14x - 49` | `PASS` | Expanded (x-7)^2 and distributed the negative sign. |
| 29 | `spec_prod_square_monic` | `x^2 + 6x + 9` | `x^2 + 6x + 9` | `PASS` | Expanded using (a+b)^2 = a^2 + 2ab + b^2. |
| 30 | `spec_prod_sum_diff_monic` | `x^2 - 64` | `x^2 - 64` | `PASS` | Applied difference of two squares: x^2 - 8^2. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

No issues found. Ready to ship.
