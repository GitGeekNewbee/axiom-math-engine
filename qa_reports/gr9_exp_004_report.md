# Axiom QA Swarm Report: `gr9_exp_004`

**Title:** Solving Exponential Equations  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `BLOCK`  
**Audited:** 2026-12-10 07:27  
**Runtime:** 3.69s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **BLOCK** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `75.0%` (9/12) |
| Unique Answer Ratio (200 seeds) | `0.330` (H = 5.77 bits, max share = 4.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `3` / `9` / `7` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **76** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **16** (False Positives: **0**)
- Spec Traps Verified: **2 / 2**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `multiplied_coefficient_into_base` | `PASS` | `exp_eq_with_coefficient` | `15^x = 1 5^x = 5^3 3` | Exact expected feedback triggered |
| `forgot_negative_exponent_on_fraction` | `PASS` | `exp_eq_fraction_negative_exponent` | `2^x = 2^(-4) x = 4` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.330` | Shannon Entropy: `5.77` bits | Max Single-Answer Share: `4.0%`
- 5-Streak Duplicate Prompt Collisions: **33**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `exp_eq_basic_or_linear_exponent` | `3^x = 3^5 x = 5` | `3^x = 3^5; 5` | `PASS` | Rewrite 243 as 3^5 and equate exponents. |
| 1 | `exp_eq_fraction_negative_exponent` | `2^x = 1/2^4 2^x = 2^-4 x = -4` | `2^x = 2^(-4); -4` | `FAIL` | VALUE_MISMATCH: Step 1: Use the negative exponent law to write the power with a negative exponent (base^(-k)). \| Solver: Rewrite 16 as 2^4, |
| 2 | `exp_eq_with_coefficient` | `5^x = 125 5^x = 5^3 x = 3` | `5^x = 125; 5^x = 5^3; 3` | `PASS` | Isolate 5^x by dividing by 3, rewrite 125 as 5^3, and equate exponents. |
| 1 | `exp_eq_change_both_bases` | `(2^2)^(x + 2) = 2^3 2^(2x + 4) = 2^3 2x + 4 = 3 x = -1/2` | `(2^2)^(x + 2) = 2^3; 2^(2x + 4) = 2^3; 2x + 4 = 3; -1/2` | `PASS` | Express bases as powers of 2, multiply exponents, and solve linear equation. |
| 8 | `exp_eq_basic_or_linear_exponent` | `2^(x + 3) = 2^4 x + 3 = 4 x = 1` | `2^(x + 3) = 2^4; x + 3 = 4; 1` | `PASS` | Rewrite 16 as 2^4, equate exponents, and solve for x. |
| 15 | `exp_eq_fraction_negative_exponent` | `2^x = 1/2^2 2^x = 2^-2 x = -2` | `2^x = 2^(-2); -2` | `FAIL` | VALUE_MISMATCH: Step 1: Use the negative exponent law to write the power with a negative exponent (base^(-k)). \| Solver: Rewrite 4 as 2^2,  |
| 16 | `exp_eq_with_coefficient` | `3^(x - 1) = 27 3^(x - 1) = 3^3 x - 1 = 3 x = 4` | `3^(x - 1) = 27; 3^(x - 1) = 3^3; x - 1 = 3; 4` | `PASS` | Isolate power, rewrite RHS as prime power, and equate exponents. |
| 8 | `exp_eq_change_both_bases` | `(3^2)^(x - 1) = 3^3 3^(2x - 2) = 3^3 2x - 2 = 3 x = 5/2` | `(3^2)^(x - 1) = 3^3; 3^(2x - 2) = 3^3; 2x - 2 = 3; 5/2` | `PASS` | Express both sides with base 3, equate exponents, and solve. |
| 15 | `exp_eq_basic_or_linear_exponent` | `2^(x - 1) = 2^5 x - 1 = 5 x = 6` | `2^(x - 1) = 2^5; x - 1 = 5; 6` | `PASS` | Express 32 as 2^5 and equate exponents. |
| 29 | `exp_eq_fraction_negative_exponent` | `2^x = 1/2^3 2^x = 2^-3 x = -3` | `2^x = 2^(-3); -3` | `FAIL` | VALUE_MISMATCH: Step 1: Use the negative exponent law to write the power with a negative exponent (base^(-k)). \| Solver: Rewrite 8 as 2^3,  |
| 30 | `exp_eq_with_coefficient` | `2^x = 16 2^x = 2^4 x = 4` | `2^x = 16; 2^x = 2^4; 4` | `PASS` | Divide by 5 to isolate 2^x, rewrite 16 as 2^4, and equate. |
| 15 | `exp_eq_change_both_bases` | `(2^2)^(x + 2) = 2^3 2^(2x + 4) = 2^3 2x + 4 = 3 x = -1/2` | `(2^2)^(x + 2) = 2^3; 2^(2x + 4) = 2^3; 2x + 4 = 3; -1/2` | `PASS` | Convert both bases to 2, simplify exponents, and solve. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `exp_eq_fraction_negative_exponent (KP=2, seed=1)` | Blind Solver computed '2^x = 1/2^4\n2^x = 2^-4\nx = -4' vs target ['2^x = 2^(-4)', '-4'] (VALUE_MISMATCH: Step 1: Use the negative exponent law to write the power with a negative exponent (base^(-k)).). Prompt: 'Solve for $x$ step by step: $2^x = \\dfrac{1}{16}$'. Reasoning: Rewrite 16 as 2^4, apply negative exponent law, and equate exponents. | Audit the prompt wording, target_answer formula, or grading acceptance for 'exp_eq_fraction_negative_exponent' (seed=1) to resolve the discrepancy between independent answer '2^x = 1/2^4\n2^x = 2^-4\nx = -4' and target ['2^x = 2^(-4)', '-4']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `exp_eq_fraction_negative_exponent (KP=2, seed=15)` | Blind Solver computed '2^x = 1/2^2\n2^x = 2^-2\nx = -2' vs target ['2^x = 2^(-2)', '-2'] (VALUE_MISMATCH: Step 1: Use the negative exponent law to write the power with a negative exponent (base^(-k)).). Prompt: 'Solve for $x$ step by step: $2^x = \\dfrac{1}{4}$'. Reasoning: Rewrite 4 as 2^2, use negative exponent rule, and equate exponents. | Audit the prompt wording, target_answer formula, or grading acceptance for 'exp_eq_fraction_negative_exponent' (seed=15) to resolve the discrepancy between independent answer '2^x = 1/2^2\n2^x = 2^-2\nx = -2' and target ['2^x = 2^(-2)', '-2']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `exp_eq_fraction_negative_exponent (KP=2, seed=29)` | Blind Solver computed '2^x = 1/2^3\n2^x = 2^-3\nx = -3' vs target ['2^x = 2^(-3)', '-3'] (VALUE_MISMATCH: Step 1: Use the negative exponent law to write the power with a negative exponent (base^(-k)).). Prompt: 'Solve for $x$ step by step: $2^x = \\dfrac{1}{8}$'. Reasoning: Rewrite 8 as 2^3, apply negative exponent law, and get x. | Audit the prompt wording, target_answer formula, or grading acceptance for 'exp_eq_fraction_negative_exponent' (seed=29) to resolve the discrepancy between independent answer '2^x = 1/2^3\n2^x = 2^-3\nx = -3' and target ['2^x = 2^(-3)', '-3']. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `exp_eq_basic_or_linear_exponent (KP=4, seed=6, worked_example)` | Concept mismatch from generator's worked_example (gr9_exp_004): active prompt is task 'exp_eq_basic_or_linear_exponent', but worked_example prompt matches task(s) [exp_eq_change_both_bases] ('Solve for $x$ step by step by changing both bases: $4^{x + 2} = 32$'). | Update generator's worked_example (gr9_exp_004) so worked_example models the same task_id 'exp_eq_basic_or_linear_exponent' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `exp_eq_change_both_bases (KP=4, seed=1, worked_example)` | Concept mismatch from generator's worked_example (gr9_exp_004): active prompt is task 'exp_eq_change_both_bases', but worked_example prompt matches task(s) [exp_eq_basic_or_linear_exponent, exp_eq_with_coefficient] ('Solve for $x$ step by step: $5 \\cdot 3^{x - 1} = 135$'). | Update generator's worked_example (gr9_exp_004) so worked_example models the same task_id 'exp_eq_change_both_bases' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `exp_eq_fraction_negative_exponent (KP=2, seed=1, worked_example)` | Concept mismatch from generator's worked_example (gr9_exp_004): active prompt is task 'exp_eq_fraction_negative_exponent', but worked_example prompt matches task(s) [exp_eq_basic_or_linear_exponent, exp_eq_with_coefficient] ('Solve for $x$ step by step: $2 \\cdot 3^{x} = 54$'). | Update generator's worked_example (gr9_exp_004) so worked_example models the same task_id 'exp_eq_fraction_negative_exponent' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `exp_eq_fraction_negative_exponent (KP=4, seed=3, worked_example)` | Concept mismatch from generator's worked_example (gr9_exp_004): active prompt is task 'exp_eq_fraction_negative_exponent', but worked_example prompt matches task(s) [exp_eq_change_both_bases] ('Solve for $x$ step by step by changing both bases: $25^{x + 2} = 125$'). | Update generator's worked_example (gr9_exp_004) so worked_example models the same task_id 'exp_eq_fraction_negative_exponent' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `exp_eq_with_coefficient (KP=2, seed=2, worked_example)` | Concept mismatch from generator's worked_example (gr9_exp_004): active prompt is task 'exp_eq_with_coefficient', but worked_example prompt matches task(s) [exp_eq_fraction_negative_exponent] ('Solve for $x$ step by step: $2^x = \\dfrac{1}{8}$'). | Update generator's worked_example (gr9_exp_004) so worked_example models the same task_id 'exp_eq_with_coefficient' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `exp_eq_with_coefficient (KP=4, seed=2, worked_example)` | Concept mismatch from generator's worked_example (gr9_exp_004): active prompt is task 'exp_eq_with_coefficient', but worked_example prompt matches task(s) [exp_eq_change_both_bases] ('Solve for $x$ step by step by changing both bases: $4^{x + 2} = 32$'). | Update generator's worked_example (gr9_exp_004) so worked_example models the same task_id 'exp_eq_with_coefficient' with different numbers and a different answer. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=1, seeds 1..5` | Duplicate prompt detected within a 5-seed window at KP=1: 'Solve for $x$ step by step: $3^{x} = 243$' | Expand parameter pool or add anti-repeat seed diversity for KP=1 in 'gr9_exp_004' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=2, seeds 6..10` | Duplicate prompt detected within a 5-seed window at KP=2: 'Solve for $x$ step by step: $2 \\cdot 3^{x} = 54$' | Expand parameter pool or add anti-repeat seed diversity for KP=2 in 'gr9_exp_004' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=3, seeds 4..8` | Duplicate prompt detected within a 5-seed window at KP=3: 'Solve for $x$ step by step by changing both bases: $9^{x - 1} = 27$' | Expand parameter pool or add anti-repeat seed diversity for KP=3 in 'gr9_exp_004' so no identical prompt repeats within 5 consecutive seeds. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `exp_eq_basic_or_linear_exponent (KP=1, seed=7, worked_example)` | Identical answer spoiler in generator's worked_example (gr9_exp_004): worked_example canonical answer '3' equals the active practice answer ['2^x = 2^3', '3']. | Ensure generator's worked_example (gr9_exp_004) excludes candidates whose final canonical answer equals the active practice answer for task 'exp_eq_basic_or_linear_exponent'. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `exp_eq_basic_or_linear_exponent (KP=4, seed=6, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'exp_eq_basic_or_linear_exponent', but twin_example prompt matches task(s) [exp_eq_change_both_bases] ('Solve for $x$ step by step by changing both bases: $9^{x + 2} = 27$'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'exp_eq_basic_or_linear_exponent' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `exp_eq_change_both_bases (KP=4, seed=1, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'exp_eq_change_both_bases', but twin_example prompt matches task(s) [exp_eq_basic_or_linear_exponent, exp_eq_with_coefficient] ('Solve for $x$ step by step: $5 \\cdot 2^{x + 1} = 40$'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'exp_eq_change_both_bases' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `exp_eq_fraction_negative_exponent (KP=2, seed=1, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'exp_eq_fraction_negative_exponent', but twin_example prompt matches task(s) [exp_eq_basic_or_linear_exponent, exp_eq_with_coefficient] ('Solve for $x$ step by step: $5 \\cdot 3^{x} = 405$'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'exp_eq_fraction_negative_exponent' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `exp_eq_fraction_negative_exponent (KP=4, seed=3, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'exp_eq_fraction_negative_exponent', but twin_example prompt matches task(s) [exp_eq_change_both_bases] ('Solve for $x$ step by step by changing both bases: $4^{x + 2} = 32$'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'exp_eq_fraction_negative_exponent' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `exp_eq_with_coefficient (KP=2, seed=2, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'exp_eq_with_coefficient', but twin_example prompt matches task(s) [exp_eq_fraction_negative_exponent] ('Solve for $x$ step by step: $3^x = \\dfrac{1}{81}$'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'exp_eq_with_coefficient' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `exp_eq_with_coefficient (KP=4, seed=2, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'exp_eq_with_coefficient', but twin_example prompt matches task(s) [exp_eq_change_both_bases] ('Solve for $x$ step by step by changing both bases: $4^{x + 2} = 8$'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'exp_eq_with_coefficient' with different numbers and a different answer. |
