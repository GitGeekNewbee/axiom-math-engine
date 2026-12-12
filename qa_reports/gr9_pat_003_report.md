# Axiom QA Swarm Report: `gr9_pat_003`

**Title:** Geometric and Non-Linear Patterns  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `BLOCK`  
**Audited:** 2026-12-11 16:50  
**Runtime:** 5.53s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **BLOCK** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `91.7%` (11/12) |
| Unique Answer Ratio (200 seeds) | `0.375` (H = 6.00 bits, max share = 3.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `1` / `10` / `10` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **72** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **24** (False Positives: **0**)
- Spec Traps Verified: **2 / 2**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `multiplied_a_and_r_bases` | `PASS` | `geom_find_general_rule` | `28^(n - 1)` | Exact expected feedback triggered |
| `used_exponent_n_instead_of_n_minus_1` | `PASS` | `geom_find_general_rule` | `7*4^n` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.375` | Shannon Entropy: `6.00` bits | Max Single-Answer Share: `3.0%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `geom_find_general_rule` | `7\cdot 4^{n-1}` | `7 * 4^(n - 1)` | `PASS` | The first term is 7 and the common ratio is 4. |
| 2 | `geom_evaluate_term_tk` | `972` | `972` | `PASS` | T_n = 4 * 3^(n-1). For n = 6, T_6 = 4 * 3^5 = 4 * 243 = 972. |
| 1 | `figure_table_find_rule` | `4n-1` | `4n - 1` | `PASS` | The sequence has a common difference of 4, so T_n = 4n + c. For n=1, T_1 = 3 -> c = -1. |
| 2 | `figure_table_find_figure_number` | `35` | `35` | `PASS` | T_n = 2n + 1 = 71 -> 2n = 70 -> n = 35. |
| 1 | `shifted_square_find_rule` | `n^2-3` | `n^2 - 3` | `PASS` | Differences are 3, 5, 7, 9 (second difference is 2). Formula is n^2 - 3. |
| 2 | `geom_unit_fraction_general_term` | `40\cdot (\frac{1}{2})^{n-1}` | `40 * (1/2)^(n - 1)` | `PASS` | First term is 40 and ratio is 1/2. |
| 15 | `geom_find_general_rule` | `7\cdot 4^{n-1}` | `7 * 4^(n - 1)` | `PASS` | First term is 7 and ratio is 4. |
| 16 | `geom_evaluate_term_tk` | `972` | `972` | `PASS` | T_6 = 4 * 3^5 = 972. |
| 15 | `figure_table_find_rule` | `4n+1` | `4n + 1` | `PASS` | Common difference is 4, T_n = 4n + 1. |
| 16 | `figure_table_find_figure_number` | `30` | `29` | `FAIL` | VALUE_MISMATCH: Expression is not mathematically equivalent to the solution. \| Solver: T_n = 6n + 3 = 177 -> 6n = 174 -> n = 30. |
| 15 | `shifted_square_find_rule` | `n^2+5` | `n^2 + 5` | `PASS` | Square numbers shifted: 1^2+5=6, 2^2+5=9, etc. |
| 16 | `geom_unit_fraction_general_term` | `64\cdot (\frac{1}{4})^{n-1}` | `64 * (1/4)^(n - 1)` | `PASS` | First term 64, ratio 1/4. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `figure_table_find_figure_number (KP=2, seed=16)` | Blind Solver computed '30' vs target ['29'] (VALUE_MISMATCH: Expression is not mathematically equivalent to the solution.). Prompt: 'A visual pattern follows the table below:\n\n\| Figure ($n$) \| $1$ \| $2$ \| $3$ \| $4$ \|\n\| :--- \| :---: \| :---: \| :---: \| :---: \|\n\| Beads ($T_n$) \| $9$ \| $15$ \| $21$ \| $27$ \|\n\nWhich figure number ($n$) has $177$ beads?'. Reasoning: T_n = 6n + 3 = 177 -> 6n = 174 -> n = 30. | Audit the prompt wording, target_answer formula, or grading acceptance for 'figure_table_find_figure_number' (seed=16) to resolve the discrepancy between independent answer '30' and target ['29']. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `figure_table_find_figure_number (KP=2, seed=2, worked_example)` | Concept mismatch from generator's worked_example (gr9_pat_003): active prompt is task 'figure_table_find_figure_number', but worked_example prompt matches task(s) [figure_table_find_rule] ('The table shows a visual pattern:\n\n\| Figure ($n$) \| $1$ \| $2$ \| $3$ \| $4$ \|\n\| :--- \| :---: \| :-'). | Update generator's worked_example (gr9_pat_003) so worked_example models the same task_id 'figure_table_find_figure_number' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `figure_table_find_figure_number (KP=4, seed=3, worked_example)` | Concept mismatch from generator's worked_example (gr9_pat_003): active prompt is task 'figure_table_find_figure_number', but worked_example prompt matches task(s) [shifted_square_find_rule] ('Find the general term $T_n$ (enter the expression in $n$) for the non-linear sequence: $-1; 2; '). | Update generator's worked_example (gr9_pat_003) so worked_example models the same task_id 'figure_table_find_figure_number' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `figure_table_find_rule (KP=2, seed=1, worked_example)` | Concept mismatch from generator's worked_example (gr9_pat_003): active prompt is task 'figure_table_find_rule', but worked_example prompt matches task(s) [figure_table_find_figure_number] ('A visual pattern follows the table below:\n\n\| Figure ($n$) \| $1$ \| $2$ \| $3$ \| $4$ \|\n\| :--- \| :-'). | Update generator's worked_example (gr9_pat_003) so worked_example models the same task_id 'figure_table_find_rule' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `figure_table_find_rule (KP=4, seed=5, worked_example)` | Concept mismatch from generator's worked_example (gr9_pat_003): active prompt is task 'figure_table_find_rule', but worked_example prompt matches task(s) [shifted_square_find_rule] ('Find the general term $T_n$ (enter the expression in $n$) for the non-linear sequence: $-2; 1; '). | Update generator's worked_example (gr9_pat_003) so worked_example models the same task_id 'figure_table_find_rule' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `geom_evaluate_term_tk (KP=1, seed=2, worked_example)` | Concept mismatch from generator's worked_example (gr9_pat_003): active prompt is task 'geom_evaluate_term_tk', but worked_example prompt matches task(s) [geom_find_general_rule] ('Write the general term $T_n = a \\cdot r^{n-1}$ (enter the right-hand side expression in $n$) fo'). | Update generator's worked_example (gr9_pat_003) so worked_example models the same task_id 'geom_evaluate_term_tk' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `geom_evaluate_term_tk (KP=4, seed=6, worked_example)` | Concept mismatch from generator's worked_example (gr9_pat_003): active prompt is task 'geom_evaluate_term_tk', but worked_example prompt matches task(s) [shifted_square_find_rule] ('Find the general term $T_n$ (enter the expression in $n$) for the non-linear sequence: $4; 7; 1'). | Update generator's worked_example (gr9_pat_003) so worked_example models the same task_id 'geom_evaluate_term_tk' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `geom_find_general_rule (KP=1, seed=1, worked_example)` | Concept mismatch from generator's worked_example (gr9_pat_003): active prompt is task 'geom_find_general_rule', but worked_example prompt matches task(s) [geom_evaluate_term_tk] ('Find the value of $T_{5}$ for the geometric sequence: $5; 15; 45; 135; \\dots$'). | Update generator's worked_example (gr9_pat_003) so worked_example models the same task_id 'geom_find_general_rule' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `geom_find_general_rule (KP=4, seed=4, worked_example)` | Concept mismatch from generator's worked_example (gr9_pat_003): active prompt is task 'geom_find_general_rule', but worked_example prompt matches task(s) [shifted_square_find_rule] ('Find the general term $T_n$ (enter the expression in $n$) for the non-linear sequence: $0; 3; 8'). | Update generator's worked_example (gr9_pat_003) so worked_example models the same task_id 'geom_find_general_rule' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `geom_unit_fraction_general_term (KP=3, seed=2, worked_example)` | Concept mismatch from generator's worked_example (gr9_pat_003): active prompt is task 'geom_unit_fraction_general_term', but worked_example prompt matches task(s) [shifted_square_find_rule] ('Find the general term $T_n$ (enter the expression in $n$) for the non-linear sequence: $3; 6; 1'). | Update generator's worked_example (gr9_pat_003) so worked_example models the same task_id 'geom_unit_fraction_general_term' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `shifted_square_find_rule (KP=3, seed=1, worked_example)` | Concept mismatch from generator's worked_example (gr9_pat_003): active prompt is task 'shifted_square_find_rule', but worked_example prompt matches task(s) [geom_unit_fraction_general_term] ('Write the general term $T_n$ (in the form $a \\cdot r^{n-1}$) for the sequence: $8; 4; 2; 1; \\do'). | Update generator's worked_example (gr9_pat_003) so worked_example models the same task_id 'shifted_square_find_rule' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `figure_table_find_figure_number (KP=2, seed=2, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'figure_table_find_figure_number', but twin_example prompt matches task(s) [figure_table_find_rule] ('The table shows a visual pattern:\n\n\| Figure ($n$) \| $1$ \| $2$ \| $3$ \| $4$ \|\n\| :--- \| :---: \| :-'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'figure_table_find_figure_number' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `figure_table_find_figure_number (KP=4, seed=3, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'figure_table_find_figure_number', but twin_example prompt matches task(s) [shifted_square_find_rule] ('Find the general term $T_n$ (enter the expression in $n$) for the non-linear sequence: $5; 8; 1'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'figure_table_find_figure_number' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `figure_table_find_rule (KP=2, seed=1, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'figure_table_find_rule', but twin_example prompt matches task(s) [figure_table_find_figure_number] ('A visual pattern follows the table below:\n\n\| Figure ($n$) \| $1$ \| $2$ \| $3$ \| $4$ \|\n\| :--- \| :-'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'figure_table_find_rule' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `figure_table_find_rule (KP=4, seed=5, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'figure_table_find_rule', but twin_example prompt matches task(s) [shifted_square_find_rule] ('Find the general term $T_n$ (enter the expression in $n$) for the non-linear sequence: $3; 6; 1'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'figure_table_find_rule' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `geom_evaluate_term_tk (KP=1, seed=2, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'geom_evaluate_term_tk', but twin_example prompt matches task(s) [geom_find_general_rule] ('Write the general term $T_n = a \\cdot r^{n-1}$ (enter the right-hand side expression in $n$) fo'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'geom_evaluate_term_tk' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `geom_evaluate_term_tk (KP=4, seed=6, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'geom_evaluate_term_tk', but twin_example prompt matches task(s) [shifted_square_find_rule] ('Find the general term $T_n$ (enter the expression in $n$) for the non-linear sequence: $-1; 2; '). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'geom_evaluate_term_tk' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `geom_find_general_rule (KP=1, seed=1, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'geom_find_general_rule', but twin_example prompt matches task(s) [geom_evaluate_term_tk] ('Find the value of $T_{6}$ for the geometric sequence: $5; 10; 20; 40; \\dots$'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'geom_find_general_rule' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `geom_find_general_rule (KP=4, seed=4, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'geom_find_general_rule', but twin_example prompt matches task(s) [shifted_square_find_rule] ('Find the general term $T_n$ (enter the expression in $n$) for the non-linear sequence: $6; 9; 1'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'geom_find_general_rule' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `geom_unit_fraction_general_term (KP=3, seed=2, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'geom_unit_fraction_general_term', but twin_example prompt matches task(s) [shifted_square_find_rule] ('Find the general term $T_n$ (enter the expression in $n$) for the non-linear sequence: $7; 10; '). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'geom_unit_fraction_general_term' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `shifted_square_find_rule (KP=3, seed=1, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'shifted_square_find_rule', but twin_example prompt matches task(s) [geom_unit_fraction_general_term] ('Write the general term $T_n$ (in the form $a \\cdot r^{n-1}$) for the sequence: $40; 20; 10; 5; '). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'shifted_square_find_rule' with different numbers and a different answer. |
