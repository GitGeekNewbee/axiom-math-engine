# Axiom QA Swarm Report: `gr9_exp_003`

**Title:** Negative Exponents and Roots of Powers  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Runtime:** 15.80s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.785` (H = 7.17 bits, max share = 2.5%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `2` / `1` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **79** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **32** (False Positives: **0**)
- Spec Traps Verified: **2 / 2**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `moved_coefficient_with_negative_exponent` | `PASS` | `neg_exp_coeff_and_reciprocal` | `1/(3*a^4)` | Exact expected feedback triggered |
| `took_sqrt_of_exponent_instead_of_dividing` | `PASS` | `sqrt_square_exponent_trap` | `4*m^4` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.785` | Shannon Entropy: `7.17` bits | Max Single-Answer Share: `2.5%`
- 5-Streak Duplicate Prompt Collisions: **13**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **1**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `neg_exp_coeff_and_reciprocal` | `3/(a^4)` | `3/(a^4)` | `PASS` | Rewrite a^{-4} as 1/(a^4). |
| 2 | `neg_exp_fraction_flip` | `25/16` | `25/16` | `PASS` | Invert the fraction and square: (5/4)^2 = 25/16. |
| 1 | `neg_exp_product_simplify` | `20*a^4/(b^3)` | `(20*a^4)/(b^3)` | `PASS` | Multiply coefficients and add exponents of like bases: 5*4 = 20, a^{-2+6}=a^4, b^{3-6}=b^{-3} = 1/(b^3). |
| 2 | `root_of_algebraic_powers` | `8*x^12*y^5` | `8*x^12*y^5` | `PASS` | Take the square root of 64 (8) and halve the exponents: 24/2 = 12, 10/2 = 5. |
| 1 | `neg_exp_quotient_sign_trap` | `3*y^7/(x^5)` | `(3*y^7)/(x^5)` | `PASS` | Divide coefficients (6/2=3) and subtract exponents: x^{-3-2}=x^{-5}, y^{5-(-2)}=y^7. |
| 2 | `sqrt_square_exponent_trap` | `4*m^8` | `4*m^8` | `PASS` | Sqrt(16) = 4 and m^{16/2} = m^8. |
| 15 | `neg_exp_coeff_and_reciprocal` | `5*y^3` | `5*y^3` | `PASS` | Bring y^{-3} from denominator to numerator as y^3. |
| 16 | `neg_exp_fraction_flip` | `27/8` | `27/8` | `PASS` | Invert and cube: (3/2)^3 = 27/8. |
| 15 | `neg_exp_product_simplify` | `15*a^2/b` | `(15*a^2)/(b)` | `PASS` | Multiply 5*3=15, a^{-2+4}=a^2, b^{4-5}=b^{-1} = 1/b. |
| 16 | `root_of_algebraic_powers` | `2*x^4*y^4` | `2*x^4*y^4` | `PASS` | Cube root of 8 is 2, divide exponents by 3: 12/3 = 4. |
| 15 | `neg_exp_quotient_sign_trap` | `2*y^8/(x^4)` | `(2*y^8)/(x^4)` | `PASS` | Divide 10/5=2, x^{-1-3}=x^{-4}, y^{5-(-3)}=y^8. |
| 16 | `sqrt_square_exponent_trap` | `9*m^8` | `9*m^8` | `PASS` | Sqrt(81) = 9 and m^{16/2} = m^8. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=1, seeds 12..16` | Duplicate prompt detected within a 5-seed window at KP=1: 'Evaluate and write with positive exponents: $\\left(\\dfrac{2}{3}\\right)^{-3}$' | Expand parameter pool or add anti-repeat seed diversity for KP=1 in 'gr9_exp_003' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=3, seeds 1..5` | Duplicate prompt detected within a 5-seed window at KP=3: 'Simplify (assuming $m > 0$): $\\sqrt{16m^{16}}$' | Expand parameter pool or add anti-repeat seed diversity for KP=3 in 'gr9_exp_003' so no identical prompt repeats within 5 consecutive seeds. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `neg_exp_coeff_and_reciprocal solution step 1 (e.g. seed=3)` | Solution step is 127 chars (> 95 mobile width limit): Keep the coefficient $5$ in the numerator and move $x^{-4}$ from the denominator to the numerator so... | Break solution step 1 in 'neg_exp_coeff_and_reciprocal' into shorter mobile-friendly lines (<= 95 characters each) in blueprints/gr9_exp_003/spec.json. |
