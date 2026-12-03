# Axiom QA Swarm Report: `gr9_alg_001`

**Title:** Algebraic Language, Substitution and Like Terms  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `SHIP`  
**Runtime:** 9.13s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **SHIP** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.630` (H = 6.72 bits, max share = 3.5%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `0` / `0` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **56** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **20** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `added_exponents_on_like_terms` | `PASS` | `alg_collect_like_terms_quad` | `10*x^4 + 2*x^3` | Exact expected feedback triggered |
| `combined_unlike_terms` | `PASS` | `alg_collect_commuted_variables` | `-3*a` | Exact expected feedback triggered |
| `dropped_brackets_negative_substitution` | `PASS` | `alg_substitute_neg_quadratic` | `-137` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.630` | Shannon Entropy: `6.72` bits | Max Single-Answer Share: `3.5%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `alg_identify_poly_feature` | `-4` | `-4` | `PASS` | The first term is -4x^4, so its coefficient is -4. |
| 2 | `alg_collect_like_terms_quad` | `10x^2 + 2x` | `10x^2 + 2x` | `PASS` | Combine x^2 terms (5+5) and x terms (-4+6). |
| 1 | `alg_substitute_neg_quadratic` | `113` | `113` | `PASS` | 5(-5)^2 - 12 = 5(25) - 12 = 125 - 12 = 113. |
| 2 | `alg_collect_commuted_variables` | `8ab - 3a` | `8ab - 3a` | `PASS` | 6ab + 2ba = 8ab and -2a - a = -3a. |
| 1 | `alg_like_terms_exponent_trap` | `7a^2b + 3ab^2` | `7a^2b + 3ab^2` | `PASS` | Combine a^2b terms (4+3) and ab^2 terms (5-2). |
| 15 | `alg_identify_poly_feature` | `9` | `9` | `PASS` | The constant term is the term without x, which is 9. |
| 16 | `alg_collect_like_terms_quad` | `9x^2 + x` | `9x^2 + x` | `PASS` | Combine x^2 terms (7+2) and x terms (-6+7). |
| 15 | `alg_substitute_neg_quadratic` | `12` | `12` | `PASS` | 2(-2)^2 + 4 = 2(4) + 4 = 8 + 4 = 12. |
| 16 | `alg_collect_commuted_variables` | `7ab - 3a` | `7ab - 3a` | `PASS` | 4ab + 3ba = 7ab and -2a - a = -3a. |
| 8 | `alg_like_terms_exponent_trap` | `10a^2b - 3ab^2` | `10a^2b - 3ab^2` | `PASS` | Combine a^2b terms (5+5) and ab^2 terms (2-5). |
| 29 | `alg_identify_poly_feature` | `3` | `3` | `PASS` | The highest power of x is 3, so the degree is 3. |
| 30 | `alg_collect_like_terms_quad` | `9x^2 + 5x` | `9x^2 + 5x` | `PASS` | Combine x^2 terms (3+6) and x terms (-2+7). |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

No issues found. Ready to ship.
