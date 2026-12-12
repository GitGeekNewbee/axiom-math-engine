# Axiom QA Swarm Report: `gr9_exp_002`

**Title:** Laws of Exponents  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Audited:** 2026-12-10 07:27  
**Runtime:** 10.51s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.715` (H = 6.77 bits, max share = 10.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `11` / `13` / `0` |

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
| 1 | `law_product_numeric_base` | `2^9` | `2^9` | `PASS` | Using laws of exponents: 2^(5+4) = 2^9. |
| 2 | `law_product_algebraic_coeff` | `15*a^9` | `15*a^9` | `PASS` | Multiply coefficients and add exponents: 5*3 = 15, a^(7+2) = a^9. |
| 1 | `law_quotient_algebraic_fraction` | `5*a^4/(b^8)` | `(5*a^4)/(b^8)` | `PASS` | Simplify coefficients (10/2=5), subtract exponents: a^(6-2)=a^4, b^(10-2)=b^8 in denominator. |
| 2 | `law_power_of_product` | `64*x^12*y^15` | `64*x^12*y^15` | `PASS` | Apply power to each factor: 4^3 * x^(4*3) * y^(5*3) = 64*x^12*y^15. |
| 1 | `law_zero_exponent_coeff_trap` | `7` | `7` | `PASS` | Only x is raised to the power 0, so x^0=1, leaving 7 * 1 = 7. |
| 2 | `law_power_of_power_div_bodmas` | `m^8*n^10` | `m^8*n^10` | `PASS` | Expand powers to m^16*n^16 / m^8*n^6 = m^(16-8)*n^(16-6) = m^8*n^10. |
| 15 | `law_product_numeric_base` | `2^7` | `2^7` | `PASS` | Using laws of exponents: 2^(4+3) = 2^7. |
| 16 | `law_product_algebraic_coeff` | `-12*p^3` | `-12*p^3` | `PASS` | Multiply coefficients (-6*2 = -12) and add exponents (p^(2+1) = p^3). |
| 15 | `law_quotient_algebraic_fraction` | `6*a^4/(b^7)` | `(6*a^4)/(b^7)` | `PASS` | Simplify coefficients (12/2=6), subtract exponents: a^(6-2)=a^4, b^(10-3)=b^7 in denominator. |
| 16 | `law_power_of_product` | `64*x^9*y^6` | `64*x^9*y^6` | `PASS` | Apply power to each factor: 4^3 * x^(3*3) * y^(2*3) = 64*x^9*y^6. |
| 15 | `law_zero_exponent_coeff_trap` | `1` | `1` | `PASS` | The entire expression (11x) is inside the parentheses and raised to the 0 power, so it equals 1. |
| 16 | `law_power_of_power_div_bodmas` | `m^12*n^14` | `m^12*n^14` | `PASS` | Expand powers: m^20*n^20 / m^8*n^6 = m^(20-8)*n^(20-6) = m^12*n^14. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `law_power_of_power_div_bodmas (KP=3, seed=2, worked_example)` | Concept mismatch from generator's worked_example (gr9_exp_002): active prompt is task 'law_power_of_power_div_bodmas', but worked_example prompt matches task(s) [law_zero_exponent_coeff_trap] ('Simplify ($m \\neq 0$): $15m^0$'). | Update generator's worked_example (gr9_exp_002) so worked_example models the same task_id 'law_power_of_power_div_bodmas' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `law_power_of_power_div_bodmas (KP=4, seed=1, worked_example)` | Concept mismatch from generator's worked_example (gr9_exp_002): active prompt is task 'law_power_of_power_div_bodmas', but worked_example prompt matches task(s) [law_quotient_algebraic_fraction] ('Simplify (writing all exponents positively): $\\dfrac{4a^{8}b^{2}}{2a^{2}b^{9}}$'). | Update generator's worked_example (gr9_exp_002) so worked_example models the same task_id 'law_power_of_power_div_bodmas' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `law_power_of_product (KP=2, seed=2, worked_example)` | Concept mismatch from generator's worked_example (gr9_exp_002): active prompt is task 'law_power_of_product', but worked_example prompt matches task(s) [law_quotient_algebraic_fraction] ('Simplify (writing all exponents positively): $\\dfrac{20a^{9}b^{4}}{5a^{4}b^{10}}$'). | Update generator's worked_example (gr9_exp_002) so worked_example models the same task_id 'law_power_of_product' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `law_power_of_product (KP=4, seed=4, worked_example)` | Concept mismatch from generator's worked_example (gr9_exp_002): active prompt is task 'law_power_of_product', but worked_example prompt matches task(s) [law_power_of_power_div_bodmas] ('Simplify: $(m^{4}n^{4})^{3} \\div (m^{3}n^{2})^{2}$'). | Update generator's worked_example (gr9_exp_002) so worked_example models the same task_id 'law_power_of_product' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `law_product_algebraic_coeff (KP=1, seed=2, worked_example)` | Concept mismatch from generator's worked_example (gr9_exp_002): active prompt is task 'law_product_algebraic_coeff', but worked_example prompt matches task(s) [law_product_numeric_base] ('Simplify and leave your answer in exponential form: $2^{6} \\times 2^{5}$'). | Update generator's worked_example (gr9_exp_002) so worked_example models the same task_id 'law_product_algebraic_coeff' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `law_product_numeric_base (KP=1, seed=1, worked_example)` | Concept mismatch from generator's worked_example (gr9_exp_002): active prompt is task 'law_product_numeric_base', but worked_example prompt matches task(s) [law_product_algebraic_coeff] ('Simplify: $(5x^{4})(6x^{2})$'). | Update generator's worked_example (gr9_exp_002) so worked_example models the same task_id 'law_product_numeric_base' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `law_product_numeric_base (KP=1, seed=15, worked_example)` | Concept mismatch from generator's worked_example (gr9_exp_002): active prompt is task 'law_product_numeric_base', but worked_example prompt matches task(s) [law_power_of_power_div_bodmas, law_power_of_product, law_product_algebraic_coeff] ('Simplify: $(-4a^{2})(3a)$'). | Update generator's worked_example (gr9_exp_002) so worked_example models the same task_id 'law_product_numeric_base' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `law_product_numeric_base (KP=4, seed=6, worked_example)` | Concept mismatch from generator's worked_example (gr9_exp_002): active prompt is task 'law_product_numeric_base', but worked_example prompt matches task(s) [law_power_of_power_div_bodmas] ('Simplify: $(m^{4}n^{4})^{4} \\div (m^{3}n^{3})^{2}$'). | Update generator's worked_example (gr9_exp_002) so worked_example models the same task_id 'law_product_numeric_base' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `law_quotient_algebraic_fraction (KP=2, seed=1, worked_example)` | Concept mismatch from generator's worked_example (gr9_exp_002): active prompt is task 'law_quotient_algebraic_fraction', but worked_example prompt matches task(s) [law_power_of_product] ('Simplify: $(4x^{4}y^{2})^{2}$'). | Update generator's worked_example (gr9_exp_002) so worked_example models the same task_id 'law_quotient_algebraic_fraction' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `law_quotient_algebraic_fraction (KP=4, seed=2, worked_example)` | Concept mismatch from generator's worked_example (gr9_exp_002): active prompt is task 'law_quotient_algebraic_fraction', but worked_example prompt matches task(s) [law_power_of_power_div_bodmas] ('Simplify: $(m^{5}n^{5})^{4} \\div (m^{2}n^{3})^{2}$'). | Update generator's worked_example (gr9_exp_002) so worked_example models the same task_id 'law_quotient_algebraic_fraction' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `law_zero_exponent_coeff_trap (KP=3, seed=1, worked_example)` | Concept mismatch from generator's worked_example (gr9_exp_002): active prompt is task 'law_zero_exponent_coeff_trap', but worked_example prompt matches task(s) [law_power_of_power_div_bodmas] ('Simplify: $(m^{5}n^{6})^{3} \\div (m^{2}n^{3})^{2}$'). | Update generator's worked_example (gr9_exp_002) so worked_example models the same task_id 'law_zero_exponent_coeff_trap' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `law_power_of_power_div_bodmas (KP=3, seed=2, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'law_power_of_power_div_bodmas', but twin_example prompt matches task(s) [law_zero_exponent_coeff_trap] ('Simplify ($x \\neq 0$): $5x^0$'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'law_power_of_power_div_bodmas' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `law_power_of_power_div_bodmas (KP=4, seed=1, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'law_power_of_power_div_bodmas', but twin_example prompt matches task(s) [law_quotient_algebraic_fraction] ('Simplify (writing all exponents positively): $\\dfrac{24a^{6}b^{4}}{4a^{2}b^{9}}$'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'law_power_of_power_div_bodmas' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `law_power_of_product (KP=2, seed=2, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'law_power_of_product', but twin_example prompt matches task(s) [law_quotient_algebraic_fraction] ('Simplify (writing all exponents positively): $\\dfrac{6a^{7}b^{4}}{3a^{2}b^{6}}$'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'law_power_of_product' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `law_power_of_product (KP=4, seed=4, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'law_power_of_product', but twin_example prompt matches task(s) [law_power_of_power_div_bodmas] ('Simplify: $(m^{5}n^{6})^{3} \\div (m^{4}n^{3})^{2}$'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'law_power_of_product' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `law_product_algebraic_coeff (KP=1, seed=2, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'law_product_algebraic_coeff', but twin_example prompt matches task(s) [law_product_numeric_base] ('Simplify and leave your answer in exponential form: $7^{4} \\times 7^{4}$'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'law_product_algebraic_coeff' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `law_product_numeric_base (KP=1, seed=1, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'law_product_numeric_base', but twin_example prompt matches task(s) [law_product_algebraic_coeff] ('Simplify: $(-4p^{5})(2p^{5})$'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'law_product_numeric_base' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `law_product_numeric_base (KP=1, seed=33, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'law_product_numeric_base', but twin_example prompt matches task(s) [law_power_of_power_div_bodmas, law_power_of_product, law_product_algebraic_coeff] ('Simplify: $(4x^{4})(7x)$'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'law_product_numeric_base' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `law_product_numeric_base (KP=4, seed=6, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'law_product_numeric_base', but twin_example prompt matches task(s) [law_power_of_power_div_bodmas] ('Simplify: $(m^{6}n^{3})^{3} \\div (m^{4}n^{2})^{2}$'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'law_product_numeric_base' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `law_quotient_algebraic_fraction (KP=2, seed=1, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'law_quotient_algebraic_fraction', but twin_example prompt matches task(s) [law_power_of_product] ('Simplify: $(3x^{3}y^{3})^{3}$'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'law_quotient_algebraic_fraction' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `law_quotient_algebraic_fraction (KP=4, seed=2, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'law_quotient_algebraic_fraction', but twin_example prompt matches task(s) [law_power_of_power_div_bodmas] ('Simplify: $(m^{4}n^{3})^{4} \\div (m^{3}n^{2})^{2}$'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'law_quotient_algebraic_fraction' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `law_zero_exponent_coeff_trap (KP=3, seed=1, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'law_zero_exponent_coeff_trap', but twin_example prompt matches task(s) [law_power_of_power_div_bodmas] ('Simplify: $(m^{5}n^{4})^{4} \\div (m^{2}n^{3})^{2}$'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'law_zero_exponent_coeff_trap' with different numbers and a different answer. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `law_quotient_algebraic_fraction solution step 1 (e.g. seed=1)` | Solution step is 104 chars (> 95 mobile width limit): Divide $10 \div 2 = 5$, subtract the $a$ exponents on top, and subtract the $b$ exponents at the bot... | Break solution step 1 in 'law_quotient_algebraic_fraction' into shorter mobile-friendly lines (<= 95 characters each) in blueprints/gr9_exp_002/spec.json. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `law_zero_exponent_coeff_trap solution step 1 (e.g. seed=3)` | Solution step is 99 chars (> 95 mobile width limit): The brackets include both $13$ and $y$ under the exponent $0$, so the entire expression equals $1$: | Break solution step 1 in 'law_zero_exponent_coeff_trap' into shorter mobile-friendly lines (<= 95 characters each) in blueprints/gr9_exp_002/spec.json. |
