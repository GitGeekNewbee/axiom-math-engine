# Axiom QA Swarm Report: `gr9_alg_010`

**Title:** Simplifying Algebraic Fractions by Factorisation  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `SHIP`  
**Runtime:** 8.83s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **SHIP** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.395` (H = 5.89 bits, max share = 5.5%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `0` / `0` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **68** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **20** (False Positives: **0**)
- Spec Traps Verified: **4 / 4**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `cancelled_terms_across_plus_minus` | `PASS` | `simp_hcf_over_monomial` | `7*x^2 + 6` | Exact expected feedback triggered |
| `forgot_negative_on_sign_change` | `PASS` | `simp_dots_over_sign_change` | `((x + 5)(x - 5))/(-(x - 5)) x + 5` | Exact expected feedback triggered |
| `flipped_restriction_sign` | `PASS` | `simp_restriction_find` | `6` | Exact expected feedback triggered |
| `left_hcf_uncancelled` | `PASS` | `simp_hcf_trinomial_over_hcf_dots` | `(3(x + 3)(x + 2))/(9(x + 2)(x - 2)) (3(x + 3))/(9(x - 2))` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.395` | Shannon Entropy: `5.89` bits | Max Single-Answer Share: `5.5%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.8-flash`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `simp_hcf_over_monomial` | `x + 6` | `x + 6` | `PASS` | Factorising the numerator gives 7x(x + 6), dividing by 7x yields x + 6. |
| 2 | `simp_restriction_find` | `-6` | `-6` | `PASS` | The denominator x + 6 = 0 when x = -6. |
| 1 | `simp_trinomial_over_dots` | `\frac{(x + 4)(x + 2)}{(x - 2)(x + 2)} \frac{x + 4}{x - 2}` | `((x + 4)(x + 2))/((x + 2)(x - 2)); (x + 4)/(x - 2)` | `PASS` | Factorised numerator and denominator into binomials, then cancelled the common factor (x + 2). |
| 2 | `simp_hcf_trinomial_over_hcf_dots` | `\frac{3(x + 3)(x + 2)}{9(x - 2)(x + 2)} \frac{x + 3}{3(x - 2)}` | `(3(x + 3)(x + 2))/(9(x + 2)(x - 2)); (x + 3)/(3(x - 2))` | `PASS` | Extracted HCFs, factorised completely, and simplified common factors. |
| 1 | `simp_dots_over_sign_change` | `\frac{(x - 5)(x + 5)}{-(x - 5)} -(x + 5)` | `((x + 5)(x - 5))/(-(x - 5)); -x - 5` | `PASS` | Applied DOTS to numerator and sign-change rule to denominator: (5 - x) = -(x - 5). |
| 15 | `simp_hcf_over_monomial` | `x - 6` | `x - 6` | `PASS` | Factorising the numerator gives 2x(x - 6), dividing by 2x yields x - 6. |
| 16 | `simp_restriction_find` | `5` | `5` | `PASS` | The denominator x - 5 = 0 when x = 5. |
| 15 | `simp_trinomial_over_dots` | `\frac{(x - 5)(x - 2)}{(x - 2)(x + 2)} \frac{x - 5}{x + 2}` | `((x - 5)(x - 2))/((x + 2)(x - 2)); (x - 5)/(x + 2)` | `PASS` | Factorised numerator and denominator, then cancelled (x - 2). |
| 16 | `simp_hcf_trinomial_over_hcf_dots` | `\frac{3(x - 5)(x - 1)}{6(x - 5)(x + 5)} \frac{x - 1}{2(x + 5)}` | `(3(x - 1)(x - 5))/(6(x + 5)(x - 5)); (x - 1)/(2(x + 5))` | `PASS` | Extracted HCFs, factorised completely, and simplified. |
| 8 | `simp_dots_over_sign_change` | `\frac{(x - 6)(x + 6)}{-(x - 6)} -(x + 6)` | `((x + 6)(x - 6))/(-(x - 6)); -x - 6` | `PASS` | Applied DOTS and sign-change rule to simplify. |
| 29 | `simp_hcf_over_monomial` | `x + 6` | `x + 6` | `PASS` | Factorised numerator as 2x(x + 6) and divided by 2x. |
| 30 | `simp_restriction_find` | `-5` | `-5` | `PASS` | The denominator x + 5 = 0 when x = -5. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

No issues found. Ready to ship.
