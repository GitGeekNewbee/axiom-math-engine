# Axiom QA Swarm Report: `gr9_exp_003`

**Title:** Negative Exponents and Roots of Powers  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Audited:** 2026-12-10 07:27  
**Runtime:** 4.02s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.785` (H = 7.17 bits, max share = 2.5%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `12` / `11` / `0` |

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
| 1 | `neg_exp_coeff_and_reciprocal` | `3/(a^4)` | `3/(a^4)` | `PASS` | Only a^(-4) moves to the denominator, 3 remains in the numerator. |
| 2 | `neg_exp_fraction_flip` | `25/16` | `25/16` | `PASS` | Inverting the fraction makes the exponent positive: (5/4)^2 = 25/16. |
| 1 | `neg_exp_product_simplify` | `20a^4/(b^3)` | `(20*a^4)/(b^3)` | `PASS` | 5*4 = 20, a^(-2)*a^6 = a^4, b^3*b^(-6) = b^(-3) which goes to denominator. |
| 2 | `root_of_algebraic_powers` | `8*x^12*y^5` | `8*x^12*y^5` | `PASS` | Sqrt(64) = 8, x^(24/2) = x^12, y^(10/2) = y^5. |
| 1 | `neg_exp_quotient_sign_trap` | `3y^7/(x^5)` | `(3*y^7)/(x^5)` | `PASS` | 6/2 = 3, x^(-3-2) = x^(-5) -> x^5 in denom, y^(5 - (-2)) = y^7 in num. |
| 2 | `sqrt_square_exponent_trap` | `4m^8` | `4*m^8` | `PASS` | Sqrt(16) = 4, m^(16/2) = m^8. |
| 15 | `neg_exp_coeff_and_reciprocal` | `5*y^3` | `5*y^3` | `PASS` | y^(-3) in denominator moves to numerator with positive exponent. |
| 16 | `neg_exp_fraction_flip` | `27/8` | `27/8` | `PASS` | Inverting the fraction gives (3/2)^3 = 27/8. |
| 15 | `neg_exp_product_simplify` | `15a^2/b` | `(15*a^2)/(b)` | `PASS` | 5*3 = 15, a^(-2)*a^4 = a^2, b^4*b^(-5) = b^(-1) = 1/b. |
| 16 | `root_of_algebraic_powers` | `2*x^4*y^4` | `2*x^4*y^4` | `PASS` | Cube root of 8 is 2, x^(12/3) = x^4, y^(12/3) = y^4. |
| 15 | `neg_exp_quotient_sign_trap` | `2y^8/(x^4)` | `(2*y^8)/(x^4)` | `PASS` | 10/5 = 2, x^(-1-3) = x^(-4), y^(5 - (-3)) = y^8. |
| 16 | `sqrt_square_exponent_trap` | `9m^8` | `9*m^8` | `PASS` | Sqrt(81) = 9, m^(16/2) = m^8. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `neg_exp_coeff_and_reciprocal (KP=1, seed=1, worked_example)` | Concept mismatch from generator's worked_example (gr9_exp_003): active prompt is task 'neg_exp_coeff_and_reciprocal', but worked_example prompt matches task(s) [neg_exp_fraction_flip] ('Evaluate and write with positive exponents: $\\left(\\dfrac{2}{5}\\right)^{-2}$'). | Update generator's worked_example (gr9_exp_003) so worked_example models the same task_id 'neg_exp_coeff_and_reciprocal' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `neg_exp_coeff_and_reciprocal (KP=4, seed=6, worked_example)` | Concept mismatch from generator's worked_example (gr9_exp_003): active prompt is task 'neg_exp_coeff_and_reciprocal', but worked_example prompt matches task(s) [neg_exp_quotient_sign_trap] ('Simplify and express with positive exponents only: $\\dfrac{20x^{-3}y^{5}}{5x^{2}y^{-1}}$'). | Update generator's worked_example (gr9_exp_003) so worked_example models the same task_id 'neg_exp_coeff_and_reciprocal' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `neg_exp_fraction_flip (KP=1, seed=2, worked_example)` | Concept mismatch from generator's worked_example (gr9_exp_003): active prompt is task 'neg_exp_fraction_flip', but worked_example prompt matches task(s) [neg_exp_coeff_and_reciprocal] ('Rewrite with positive exponents only: $6a^{-2}$'). | Update generator's worked_example (gr9_exp_003) so worked_example models the same task_id 'neg_exp_fraction_flip' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `neg_exp_product_simplify (KP=2, seed=1, worked_example)` | Concept mismatch from generator's worked_example (gr9_exp_003): active prompt is task 'neg_exp_product_simplify', but worked_example prompt matches task(s) [root_of_algebraic_powers, sqrt_square_exponent_trap] ('Simplify (assuming $x > 0, y > 0$): $\\sqrt{9x^{22}y^{14}}$'). | Update generator's worked_example (gr9_exp_003) so worked_example models the same task_id 'neg_exp_product_simplify' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `neg_exp_product_simplify (KP=4, seed=4, worked_example)` | Concept mismatch from generator's worked_example (gr9_exp_003): active prompt is task 'neg_exp_product_simplify', but worked_example prompt matches task(s) [neg_exp_quotient_sign_trap] ('Simplify and express with positive exponents only: $\\dfrac{4x^{-3}y^{4}}{2x^{3}y^{-2}}$'). | Update generator's worked_example (gr9_exp_003) so worked_example models the same task_id 'neg_exp_product_simplify' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `neg_exp_quotient_sign_trap (KP=3, seed=1, worked_example)` | Concept mismatch from generator's worked_example (gr9_exp_003): active prompt is task 'neg_exp_quotient_sign_trap', but worked_example prompt matches task(s) [sqrt_square_exponent_trap] ('Simplify (assuming $x > 0$): $\\sqrt{64x^{36}}$'). | Update generator's worked_example (gr9_exp_003) so worked_example models the same task_id 'neg_exp_quotient_sign_trap' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `neg_exp_quotient_sign_trap (KP=4, seed=1, worked_example)` | Concept mismatch from generator's worked_example (gr9_exp_003): active prompt is task 'neg_exp_quotient_sign_trap', but worked_example prompt matches task(s) [root_of_algebraic_powers, sqrt_square_exponent_trap] ('Simplify (assuming $x > 0, y > 0$): $\\sqrt{25x^{12}y^{10}}$'). | Update generator's worked_example (gr9_exp_003) so worked_example models the same task_id 'neg_exp_quotient_sign_trap' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `root_of_algebraic_powers (KP=2, seed=2, worked_example)` | Concept mismatch from generator's worked_example (gr9_exp_003): active prompt is task 'root_of_algebraic_powers', but worked_example prompt matches task(s) [neg_exp_product_simplify] ('Simplify and write your answer with positive exponents: $3a^{-2}b^{2} \\times 2a^{5}b^{-7}$'). | Update generator's worked_example (gr9_exp_003) so worked_example models the same task_id 'root_of_algebraic_powers' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `root_of_algebraic_powers (KP=4, seed=2, worked_example)` | Concept mismatch from generator's worked_example (gr9_exp_003): active prompt is task 'root_of_algebraic_powers', but worked_example prompt matches task(s) [neg_exp_quotient_sign_trap] ('Simplify and express with positive exponents only: $\\dfrac{15x^{-4}y^{4}}{3x^{2}y^{-4}}$'). | Update generator's worked_example (gr9_exp_003) so worked_example models the same task_id 'root_of_algebraic_powers' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `sqrt_square_exponent_trap (KP=3, seed=2, worked_example)` | Concept mismatch from generator's worked_example (gr9_exp_003): active prompt is task 'sqrt_square_exponent_trap', but worked_example prompt matches task(s) [neg_exp_quotient_sign_trap] ('Simplify and express with positive exponents only: $\\dfrac{15x^{-4}y^{3}}{3x^{3}y^{-3}}$'). | Update generator's worked_example (gr9_exp_003) so worked_example models the same task_id 'sqrt_square_exponent_trap' with different numbers and a different answer. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=1, seeds 12..16` | Duplicate prompt detected within a 5-seed window at KP=1: 'Evaluate and write with positive exponents: $\\left(\\dfrac{2}{3}\\right)^{-3}$' | Expand parameter pool or add anti-repeat seed diversity for KP=1 in 'gr9_exp_003' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=3, seeds 1..5` | Duplicate prompt detected within a 5-seed window at KP=3: 'Simplify (assuming $m > 0$): $\\sqrt{16m^{16}}$' | Expand parameter pool or add anti-repeat seed diversity for KP=3 in 'gr9_exp_003' so no identical prompt repeats within 5 consecutive seeds. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `neg_exp_coeff_and_reciprocal (KP=1, seed=1, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'neg_exp_coeff_and_reciprocal', but twin_example prompt matches task(s) [neg_exp_fraction_flip] ('Evaluate and write with positive exponents: $\\left(\\dfrac{5}{6}\\right)^{-3}$'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'neg_exp_coeff_and_reciprocal' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `neg_exp_coeff_and_reciprocal (KP=4, seed=6, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'neg_exp_coeff_and_reciprocal', but twin_example prompt matches task(s) [neg_exp_quotient_sign_trap] ('Simplify and express with positive exponents only: $\\dfrac{10x^{-3}y^{4}}{5x^{1}y^{-3}}$'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'neg_exp_coeff_and_reciprocal' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `neg_exp_fraction_flip (KP=1, seed=2, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'neg_exp_fraction_flip', but twin_example prompt matches task(s) [neg_exp_coeff_and_reciprocal] ('Rewrite with positive exponents only: $6x^{-4}$'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'neg_exp_fraction_flip' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `neg_exp_product_simplify (KP=2, seed=1, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'neg_exp_product_simplify', but twin_example prompt matches task(s) [root_of_algebraic_powers, sqrt_square_exponent_trap] ('Simplify (assuming $x > 0, y > 0$): $\\sqrt{9x^{4}y^{30}}$'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'neg_exp_product_simplify' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `neg_exp_product_simplify (KP=4, seed=4, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'neg_exp_product_simplify', but twin_example prompt matches task(s) [neg_exp_quotient_sign_trap] ('Simplify and express with positive exponents only: $\\dfrac{8x^{-4}y^{3}}{2x^{1}y^{-2}}$'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'neg_exp_product_simplify' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `neg_exp_quotient_sign_trap (KP=3, seed=1, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'neg_exp_quotient_sign_trap', but twin_example prompt matches task(s) [sqrt_square_exponent_trap] ('Simplify (assuming $m > 0$): $\\sqrt{64m^{16}}$'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'neg_exp_quotient_sign_trap' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `neg_exp_quotient_sign_trap (KP=4, seed=1, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'neg_exp_quotient_sign_trap', but twin_example prompt matches task(s) [root_of_algebraic_powers, sqrt_square_exponent_trap] ('Simplify (assuming $x > 0, y > 0$): $\\sqrt{9x^{12}y^{24}}$'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'neg_exp_quotient_sign_trap' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `root_of_algebraic_powers (KP=2, seed=2, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'root_of_algebraic_powers', but twin_example prompt matches task(s) [neg_exp_product_simplify] ('Simplify and write your answer with positive exponents: $4a^{-3}b^{3} \\times 4a^{7}b^{-7}$'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'root_of_algebraic_powers' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `root_of_algebraic_powers (KP=4, seed=2, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'root_of_algebraic_powers', but twin_example prompt matches task(s) [neg_exp_quotient_sign_trap] ('Simplify and express with positive exponents only: $\\dfrac{10x^{-1}y^{3}}{2x^{3}y^{-3}}$'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'root_of_algebraic_powers' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `sqrt_square_exponent_trap (KP=3, seed=2, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'sqrt_square_exponent_trap', but twin_example prompt matches task(s) [neg_exp_quotient_sign_trap] ('Simplify and express with positive exponents only: $\\dfrac{10x^{-4}y^{5}}{5x^{3}y^{-2}}$'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'sqrt_square_exponent_trap' with different numbers and a different answer. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `neg_exp_coeff_and_reciprocal solution step 1 (e.g. seed=3)` | Solution step is 127 chars (> 95 mobile width limit): Keep the coefficient $5$ in the numerator and move $x^{-4}$ from the denominator to the numerator so... | Break solution step 1 in 'neg_exp_coeff_and_reciprocal' into shorter mobile-friendly lines (<= 95 characters each) in blueprints/gr9_exp_003/spec.json. |
