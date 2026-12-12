# Axiom QA Swarm Report: `gr9_fnc_001`

**Title:** Functions: Inputs, Outputs, Domain and Range  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Audited:** 2026-12-11 16:50  
**Runtime:** 8.80s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.595` (H = 6.62 bits, max share = 3.5%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `3` / `4` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **40** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **4** (False Positives: **0**)
- Spec Traps Verified: **2 / 2**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `dropped_brackets_on_negative_square` | `PASS` | `fnc_eval_quadratic_neg_input` | `-27` | Exact expected feedback triggered |
| `substituted_output_as_input` | `PASS` | `fnc_find_input_inverse_steps` | `18 = 2x + 4 2x = 14 x = 40` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.595` | Shannon Entropy: `6.62` bits | Max Single-Answer Share: `3.5%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `fnc_eval_linear_neg_input` | `-20` | `-20` | `PASS` | Substitute x = -6 into y = 3(-6) - 2 = -18 - 2 = -20. |
| 1 | `fnc_find_input_inverse_steps` | `2x = 18 - 4 2x = 14 x = 7` | `18 = 2x + 4; 2x = 14; x = 7` | `PASS` | Inverse operations: subtract 4 then divide by 2. |
| 1 | `fnc_eval_quadratic_neg_input` | `23` | `23` | `PASS` | Substitute x = -5 into y = (-5)^2 - 2 = 25 - 2 = 23. |
| 8 | `fnc_eval_linear_neg_input` | `13` | `13` | `PASS` | Substitute x = -5 into y = -3(-5) - 2 = 15 - 2 = 13. |
| 8 | `fnc_find_input_inverse_steps` | `5x = -16 - 4 5x = -20 x = -4` | `-16 = 5x + 4; 5x = -20; x = -4` | `PASS` | Inverse operations: subtract 4 then divide by 5. |
| 8 | `fnc_eval_quadratic_neg_input` | `79` | `79` | `PASS` | Substitute x = -5 into y = 3(-5)^2 + 4 = 3(25) + 4 = 79. |
| 15 | `fnc_eval_linear_neg_input` | `-28` | `-28` | `PASS` | Substitute x = -6 into y = 5(-6) + 2 = -30 + 2 = -28. |
| 15 | `fnc_find_input_inverse_steps` | `4x = 28 + 4 4x = 32 x = 8` | `28 = 4x - 4; 4x = 32; x = 8` | `PASS` | Inverse operations: add 4 then divide by 4. |
| 15 | `fnc_eval_quadratic_neg_input` | `9` | `9` | `PASS` | Substitute x = -4 into y = (-4)^2 - 7 = 16 - 7 = 9. |
| 22 | `fnc_eval_linear_neg_input` | `3` | `3` | `PASS` | Substitute x = -5 into y = -2(-5) - 7 = 10 - 7 = 3. |
| 22 | `fnc_find_input_inverse_steps` | `2x = 0 - 2 2x = -2 x = -1` | `0 = 2x + 2; 2x = -2; x = -1` | `PASS` | Inverse operations: subtract 2 then divide by 2. |
| 22 | `fnc_eval_quadratic_neg_input` | `52` | `52` | `PASS` | Substitute x = -4 into y = 3(-4)^2 + 4 = 3(16) + 4 = 52. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `fnc_eval_linear_neg_input (KP=4, seed=4, worked_example)` | Concept mismatch from generator's worked_example (gr9_fnc_001): active prompt is task 'fnc_eval_linear_neg_input', but worked_example prompt matches task(s) [fnc_eval_quadratic_neg_input] ('Calculate the output $y$ for the rule $y = x^2 - 7$ when the input is $x = -5$.'). | Update generator's worked_example (gr9_fnc_001) so worked_example models the same task_id 'fnc_eval_linear_neg_input' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `fnc_eval_quadratic_neg_input (KP=4, seed=1, worked_example)` | Concept mismatch from generator's worked_example (gr9_fnc_001): active prompt is task 'fnc_eval_quadratic_neg_input', but worked_example prompt matches task(s) [fnc_find_input_inverse_steps] ('For the rule $y = 5x + 2$, use inverse operations step by step to find the input $x$ when the o'). | Update generator's worked_example (gr9_fnc_001) so worked_example models the same task_id 'fnc_eval_quadratic_neg_input' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `fnc_find_input_inverse_steps (KP=4, seed=2, worked_example)` | Concept mismatch from generator's worked_example (gr9_fnc_001): active prompt is task 'fnc_find_input_inverse_steps', but worked_example prompt matches task(s) [fnc_eval_quadratic_neg_input] ('Calculate the output $y$ for the rule $y = x^2 + 2$ when the input is $x = -6$.'). | Update generator's worked_example (gr9_fnc_001) so worked_example models the same task_id 'fnc_find_input_inverse_steps' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `fnc_eval_linear_neg_input (KP=4, seed=28, worked_example)` | Identical answer spoiler in generator's worked_example (gr9_fnc_001): worked_example canonical answer '18' equals the active practice answer ['18']. | Ensure generator's worked_example (gr9_fnc_001) excludes candidates whose final canonical answer equals the active practice answer for task 'fnc_eval_linear_neg_input'. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `fnc_eval_linear_neg_input (KP=4, seed=4, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'fnc_eval_linear_neg_input', but twin_example prompt matches task(s) [fnc_eval_quadratic_neg_input] ('Calculate the output $y$ for the rule $y = x^2 - 3$ when the input is $x = -4$.'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'fnc_eval_linear_neg_input' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `fnc_eval_quadratic_neg_input (KP=4, seed=3, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'fnc_eval_quadratic_neg_input', but twin_example prompt matches task(s) [fnc_find_input_inverse_steps] ('For the rule $y = 6x + 7$, use inverse operations step by step to find the input $x$ when the o'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'fnc_eval_quadratic_neg_input' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `fnc_find_input_inverse_steps (KP=4, seed=2, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'fnc_find_input_inverse_steps', but twin_example prompt matches task(s) [fnc_eval_quadratic_neg_input] ('Calculate the output $y$ for the rule $y = x^2 - 5$ when the input is $x = -6$.'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'fnc_find_input_inverse_steps' with different numbers and a different answer. |
