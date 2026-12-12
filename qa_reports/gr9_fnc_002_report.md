# Axiom QA Swarm Report: `gr9_fnc_002`

**Title:** Determining Algebraic Rules From Tables and Flow Diagrams  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Audited:** 2026-12-11 16:50  
**Runtime:** 9.92s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.485` (H = 6.16 bits, max share = 4.5%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `3` / `3` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **24** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **2** (False Positives: **0**)
- Spec Traps Verified: **2 / 2**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `dropped_constant_c_in_rule` | `PASS` | `fnc_rule_from_positive_table` | `2*x` | Exact expected feedback triggered |
| `forced_linear_rule_on_quadratic_table` | `PASS` | `fnc_rule_from_quadratic_table` | `3*x + 1` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.485` | Shannon Entropy: `6.16` bits | Max Single-Answer Share: `4.5%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `fnc_rule_from_positive_table` | `2x + 7` | `2x + 7` | `PASS` | The first difference is 2, so the coefficient of x is 2. For x=1, 2(1)+7 = 9. |
| 1 | `fnc_rule_from_negative_table` | `-4x + 2` | `-4x + 2` | `PASS` | The first difference is -4, and at x=0, y=2. |
| 1 | `fnc_rule_from_quadratic_table` | `x^2 + 3` | `x^2 + 3` | `PASS` | First differences are 3, 5, 7. Second difference is 2, leading to x^2 + 3. |
| 8 | `fnc_rule_from_positive_table` | `7x - 2` | `7x - 2` | `PASS` | First difference is 7, and at x=1, 7(1)-2 = 5. |
| 8 | `fnc_rule_from_negative_table` | `-5x - 4` | `-5x - 4` | `PASS` | First difference is -5, and at x=0, y=-4. |
| 8 | `fnc_rule_from_quadratic_table` | `x^2 - 5` | `x^2 - 5` | `PASS` | First differences are 3, 5, 7. Second difference is 2, leading to x^2 - 5. |
| 15 | `fnc_rule_from_positive_table` | `5x + 1` | `5x + 1` | `PASS` | First difference is 5, and at x=1, 5(1)+1 = 6. |
| 15 | `fnc_rule_from_negative_table` | `-2x + 4` | `-2x + 4` | `PASS` | First difference is -2, and at x=0, y=4. |
| 15 | `fnc_rule_from_quadratic_table` | `x^2 - 3` | `x^2 - 3` | `PASS` | First differences are 3, 5, 7. Second difference is 2, leading to x^2 - 3. |
| 22 | `fnc_rule_from_positive_table` | `6x - 1` | `6x - 1` | `PASS` | First difference is 6, and at x=1, 6(1)-1 = 5. |
| 22 | `fnc_rule_from_negative_table` | `-3x - 7` | `-3x - 7` | `PASS` | First difference is -3, and at x=0, y=-7. |
| 22 | `fnc_rule_from_quadratic_table` | `x^2 + 5` | `x^2 + 5` | `PASS` | First differences are 3, 5, 7. Second difference is 2, leading to x^2 + 5. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `fnc_rule_from_negative_table (KP=4, seed=2, worked_example)` | Concept mismatch from generator's worked_example (gr9_fnc_002): active prompt is task 'fnc_rule_from_negative_table', but worked_example prompt matches task(s) [fnc_rule_from_quadratic_table] ('Check the first differences carefully, then determine the algebraic rule (enter the expression '). | Update generator's worked_example (gr9_fnc_002) so worked_example models the same task_id 'fnc_rule_from_negative_table' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `fnc_rule_from_positive_table (KP=4, seed=4, worked_example)` | Concept mismatch from generator's worked_example (gr9_fnc_002): active prompt is task 'fnc_rule_from_positive_table', but worked_example prompt matches task(s) [fnc_rule_from_quadratic_table] ('Check the first differences carefully, then determine the algebraic rule (enter the expression '). | Update generator's worked_example (gr9_fnc_002) so worked_example models the same task_id 'fnc_rule_from_positive_table' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `fnc_rule_from_quadratic_table (KP=4, seed=1, worked_example)` | Concept mismatch from generator's worked_example (gr9_fnc_002): active prompt is task 'fnc_rule_from_quadratic_table', but worked_example prompt matches task(s) [fnc_rule_from_negative_table] ('Determine the linear rule (enter the expression in $x$ for $y = \\dots$) from the table:\n\n\| Inpu'). | Update generator's worked_example (gr9_fnc_002) so worked_example models the same task_id 'fnc_rule_from_quadratic_table' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `fnc_rule_from_negative_table (KP=4, seed=2, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'fnc_rule_from_negative_table', but twin_example prompt matches task(s) [fnc_rule_from_quadratic_table] ('Check the first differences carefully, then determine the algebraic rule (enter the expression '). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'fnc_rule_from_negative_table' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `fnc_rule_from_positive_table (KP=4, seed=4, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'fnc_rule_from_positive_table', but twin_example prompt matches task(s) [fnc_rule_from_quadratic_table] ('Check the first differences carefully, then determine the algebraic rule (enter the expression '). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'fnc_rule_from_positive_table' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `fnc_rule_from_quadratic_table (KP=4, seed=1, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'fnc_rule_from_quadratic_table', but twin_example prompt matches task(s) [fnc_rule_from_negative_table] ('Determine the linear rule (enter the expression in $x$ for $y = \\dots$) from the table:\n\n\| Inpu'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'fnc_rule_from_quadratic_table' with different numbers and a different answer. |
