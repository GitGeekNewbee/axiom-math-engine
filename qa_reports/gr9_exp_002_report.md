# Axiom QA Swarm Report: `gr9_exp_002`

**Title:** Laws of Exponents  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Runtime:** 7.22s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.715` (H = 6.77 bits, max share = 10.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `0` / `2` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **84** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **28** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `multiplied_identical_bases` | `PASS` | `law_product_numeric_base` | `262144` | Exact expected feedback triggered |
| `added_exponents_on_power_of_power` | `PASS` | `law_power_of_product` | `64*x^7*y^8` | Exact expected feedback triggered |
| `applied_zero_exponent_to_coefficient` | `PASS` | `law_zero_exponent_coeff_trap` | `1` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.715` | Shannon Entropy: `6.77` bits | Max Single-Answer Share: `10.0%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **2**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `law_product_numeric_base` | `2^9` | `2^9` | `PASS` | Add exponents for the same base: 5 + 4 = 9. |
| 2 | `law_product_algebraic_coeff` | `15*a^9` | `15*a^9` | `PASS` | Multiply coefficients and add exponents of a: 5 * 3 = 15, 7 + 2 = 9. |
| 1 | `law_quotient_algebraic_fraction` | `5*a^4/(b^8)` | `(5*a^4)/(b^8)` | `PASS` | Divide coefficients and subtract exponents keeping positive positions: 10/2 = 5, a^(6-2) = a^4, b^(10-2) = b^8 in denominator. |
| 2 | `law_power_of_product` | `64*x^12*y^15` | `64*x^12*y^15` | `PASS` | Apply outer exponent 3 to each factor: 4^3 = 64, x^(4*3) = x^12, y^(5*3) = y^15. |
| 1 | `law_zero_exponent_coeff_trap` | `7` | `7` | `PASS` | Any non-zero base to power zero is 1, so 7 * 1 = 7. |
| 2 | `law_power_of_power_div_bodmas` | `m^8*n^10` | `m^8*n^10` | `PASS` | Expand powers to (m^16*n^16) / (m^8*n^6) and subtract exponents. |
| 15 | `law_product_numeric_base` | `2^7` | `2^7` | `PASS` | Add exponents: 4 + 3 = 7. |
| 16 | `law_product_algebraic_coeff` | `-12*p^3` | `-12*p^3` | `PASS` | Multiply coefficients (-6 * 2 = -12) and add exponents (p^2 * p^1 = p^3). |
| 15 | `law_quotient_algebraic_fraction` | `6*a^4/(b^7)` | `(6*a^4)/(b^7)` | `PASS` | 12/2 = 6, a^(6-2) = a^4, b^(10-3) = b^7 in denominator. |
| 16 | `law_power_of_product` | `64*x^9*y^6` | `64*x^9*y^6` | `PASS` | 4^3 = 64, x^(3*3) = x^9, y^(2*3) = y^6. |
| 15 | `law_zero_exponent_coeff_trap` | `1` | `1` | `PASS` | The entire term inside the parenthesis is raised to zero, giving 1. |
| 16 | `law_power_of_power_div_bodmas` | `m^12*n^14` | `m^12*n^14` | `PASS` | (m^20*n^20) / (m^8*n^6) = m^12*n^14. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `law_quotient_algebraic_fraction solution step 1 (e.g. seed=1)` | Solution step is 104 chars (> 95 mobile width limit): Divide $10 \div 2 = 5$, subtract the $a$ exponents on top, and subtract the $b$ exponents at the bot... | Break solution step 1 in 'law_quotient_algebraic_fraction' into shorter mobile-friendly lines (<= 95 characters each) in blueprints/gr9_exp_002/spec.json. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `law_zero_exponent_coeff_trap solution step 1 (e.g. seed=3)` | Solution step is 99 chars (> 95 mobile width limit): The brackets include both $13$ and $y$ under the exponent $0$, so the entire expression equals $1$: | Break solution step 1 in 'law_zero_exponent_coeff_trap' into shorter mobile-friendly lines (<= 95 characters each) in blueprints/gr9_exp_002/spec.json. |
