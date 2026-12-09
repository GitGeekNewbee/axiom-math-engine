# Axiom QA Swarm Report: `gr9_equ_004`

**Title:** Quadratic Equations Solved by Factorisation  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `SHIP`  
**Runtime:** 10.91s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **SHIP** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.505` (H = 6.31 bits, max share = 3.5%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `0` / `0` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **40** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **0** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `zero_product_non_zero_rhs` | `PASS` | `quad_expand_non_zero_rhs` | `x^2 + 8x + 12 = 0; (x + 2)(x + 6) = 0; -12; -2` | Exact expected feedback triggered |
| `forgot_sign_flip_on_factor_root` | `PASS` | `quad_prefactored_roots` | `-5/2; -6` | Exact expected feedback triggered |
| `dropped_zero_or_negative_root` | `PASS` | `quad_hcf_rearrange` | `x^2 - 6x = 0; x(x - 6) = 0; 6; 6` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.505` | Shannon Entropy: `6.31` bits | Max Single-Answer Share: `3.5%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `quad_prefactored_roots` | `-5/2; 6` | `-5/2; 6` | `PASS` | Roots are found by setting each factor to zero: 2x + 5 = 0 -> x = -5/2, and x - 6 = 0 -> x = 6. |
| 2 | `quad_hcf_rearrange` | `x^2 - 6x = 0; x(x - 6) = 0; 0; 6` | `x^2 - 6x = 0; x(x - 6) = 0; 0; 6` | `PASS` | Rearranged to x^2 - 6x = 0, factored as x(x - 6) = 0, giving roots 0 and 6. |
| 1 | `quad_dots_rearrange` | `(x - 4)(x + 4) = 0; -4; 4` | `(x + 4)(x - 4) = 0; -4; 4` | `PASS` | x^2 - 16 = 0 factors to (x - 4)(x + 4) = 0, giving roots -4 and 4. |
| 2 | `quad_trinomial_rearrange` | `x^2 + 5x - 14 = 0; (x + 7)(x - 2) = 0; -7; 2` | `x^2 + 5x - 14 = 0; (x - 2)(x + 7) = 0; -7; 2` | `PASS` | Standard form x^2 + 5x - 14 = 0 factors to (x + 7)(x - 2) = 0, roots are -7 and 2. |
| 1 | `quad_expand_non_zero_rhs` | `x^2 + 8x + 12 = 0; (x + 6)(x + 2) = 0; -6; -2` | `x^2 + 8x + 12 = 0; (x + 2)(x + 6) = 0; -6; -2` | `PASS` | Expanded to x^2 + 8x + 12 = 0, factored to (x + 6)(x + 2) = 0, roots -6 and -2. |
| 15 | `quad_prefactored_roots` | `-1; 5/2` | `-1; 5/2` | `PASS` | Roots are x = -1 and x = 5/2. |
| 16 | `quad_hcf_rearrange` | `x^2 + 15x = 0; x(x + 15) = 0; -15; 0` | `x^2 + 15x = 0; x(x + 15) = 0; -15; 0` | `PASS` | Standard form x^2 + 15x = 0, factored to x(x + 15) = 0, roots -15 and 0. |
| 15 | `quad_dots_rearrange` | `(2x - 9)(2x + 9) = 0; -9/2; 9/2` | `(2x + 9)(2x - 9) = 0; -9/2; 9/2` | `PASS` | 4x^2 - 81 = 0 factored to (2x - 9)(2x + 9) = 0, roots -9/2 and 9/2. |
| 16 | `quad_trinomial_rearrange` | `x^2 - 3x - 18 = 0; (x - 6)(x + 3) = 0; -3; 6` | `x^2 - 3x - 18 = 0; (x - 6)(x + 3) = 0; -3; 6` | `PASS` | Standard form x^2 - 3x - 18 = 0, factors to (x - 6)(x + 3) = 0, roots -3 and 6. |
| 15 | `quad_expand_non_zero_rhs` | `x^2 - 2x - 15 = 0; (x - 5)(x + 3) = 0; -3; 5` | `x^2 - 2x - 15 = 0; (x - 5)(x + 3) = 0; -3; 5` | `PASS` | Standard form x^2 - 2x - 15 = 0, factored to (x - 5)(x + 3) = 0, roots -3 and 5. |
| 29 | `quad_prefactored_roots` | `-3/5; 1` | `-3/5; 1` | `PASS` | Roots are x = -3/5 and x = 1. |
| 30 | `quad_hcf_rearrange` | `x^2 - 6x = 0; x(x - 6) = 0; 0; 6` | `x^2 - 6x = 0; x(x - 6) = 0; 0; 6` | `PASS` | Standard form x^2 - 6x = 0, factored to x(x - 6) = 0, roots 0 and 6. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

No issues found. Ready to ship.
