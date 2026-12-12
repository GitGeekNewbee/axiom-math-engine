# Axiom QA Swarm Report: `gr9_pat_002`

**Title:** Finding the General Term (T_n = dn + c)  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Audited:** 2026-12-11 16:49  
**Runtime:** 34.21s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.845` (H = 7.32 bits, max share = 1.5%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `6` / `6` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **60** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **16** (False Positives: **0**)
- Spec Traps Verified: **2 / 2**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `used_t1_as_constant_c` | `PASS` | `lin_pat_find_tn_positive_d` | `d = 6 12 6n + 6` | Exact expected feedback triggered |
| `confused_term_value_and_position_n` | `PASS` | `lin_pat_evaluate_high_term` | `-17` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.845` | Shannon Entropy: `7.32` bits | Max Single-Answer Share: `1.5%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `lin_pat_find_tn_positive_d` | `d = 6 c = 6 T_n = 6n + 6` | `d = 6; c = 6; 6n + 6` | `PASS` | Sequence increases by 6, so d=6. T_1 = 6(1) + c = 12 => c = 6. |
| 1 | `lin_pat_find_tn_negative_values` | `d = -6 c = -8 T_n = -6n - 8` | `d = -6; c = -8; -6n - 8` | `PASS` | Sequence decreases by 6, so d=-6. T_1 = -6(1) + c = -14 => c = -8. |
| 2 | `lin_pat_evaluate_high_term` | `-445` | `-445` | `PASS` | T_n = -5n + 5. T_90 = -5(90) + 5 = -445. |
| 1 | `lin_pat_solve_for_n` | `4n + 5 = 117 4n = 112 n = 28` | `117 = 4n + 5; 4n = 112; n = 28` | `PASS` | T_n = 4n + 5 = 117 gives 4n = 112, so n = 28. |
| 8 | `lin_pat_find_tn_positive_d` | `d = 3 c = -4 T_n = 3n - 4` | `d = 3; c = -4; 3n - 4` | `PASS` | Sequence increases by 3, so d=3. T_1 = 3(1) + c = -1 => c = -4. |
| 15 | `lin_pat_find_tn_negative_values` | `d = 4 c = -7 T_n = 4n - 7` | `d = 4; c = -7; 4n - 7` | `PASS` | Sequence increases by 4, so d=4. T_1 = 4(1) + c = -3 => c = -7. |
| 16 | `lin_pat_evaluate_high_term` | `302` | `302` | `PASS` | T_n = 6n + 2. T_50 = 6(50) + 2 = 302. |
| 8 | `lin_pat_solve_for_n` | `7n - 1 = 223 7n = 224 n = 32` | `223 = 7n - 1; 7n = 224; n = 32` | `PASS` | T_n = 7n - 1 = 223 gives 7n = 224, so n = 32. |
| 15 | `lin_pat_find_tn_positive_d` | `d = 6 c = 4 T_n = 6n + 4` | `d = 6; c = 4; 6n + 4` | `PASS` | Sequence increases by 6, so d=6. T_1 = 6(1) + c = 10 => c = 4. |
| 29 | `lin_pat_find_tn_negative_values` | `d = -6 c = -3 T_n = -6n - 3` | `d = -6; c = -3; -6n - 3` | `PASS` | Sequence decreases by 6, so d=-6. T_1 = -6(1) + c = -9 => c = -3. |
| 30 | `lin_pat_evaluate_high_term` | `-301` | `-301` | `PASS` | T_n = -4n - 1. T_75 = -4(75) - 1 = -301. |
| 15 | `lin_pat_solve_for_n` | `4n + 5 = 149 4n = 144 n = 36` | `149 = 4n + 5; 4n = 144; n = 36` | `PASS` | T_n = 4n + 5 = 149 gives 4n = 144, so n = 36. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `lin_pat_evaluate_high_term (KP=2, seed=2, worked_example)` | Concept mismatch from generator's worked_example (gr9_pat_002): active prompt is task 'lin_pat_evaluate_high_term', but worked_example prompt matches task(s) [lin_pat_find_tn_negative_values, lin_pat_find_tn_positive_d] ('Find the general term $T_n = dn + c$ for the sequence $-1; -6; -11; -16; \\dots$ Enter $d = \\dot'). | Update generator's worked_example (gr9_pat_002) so worked_example models the same task_id 'lin_pat_evaluate_high_term' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `lin_pat_evaluate_high_term (KP=4, seed=3, worked_example)` | Concept mismatch from generator's worked_example (gr9_pat_002): active prompt is task 'lin_pat_evaluate_high_term', but worked_example prompt matches task(s) [lin_pat_solve_for_n] ('In the sequence $7; 13; 19; 25; \\dots$, which term ($n$) is equal to $223$? Show your equation '). | Update generator's worked_example (gr9_pat_002) so worked_example models the same task_id 'lin_pat_evaluate_high_term' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `lin_pat_find_tn_negative_values (KP=2, seed=1, worked_example)` | Concept mismatch from generator's worked_example (gr9_pat_002): active prompt is task 'lin_pat_find_tn_negative_values', but worked_example prompt matches task(s) [lin_pat_evaluate_high_term] ('Consider the linear pattern $-5; -9; -13; -17; \\dots$ Determine the value of the $75^{\\text{th}'). | Update generator's worked_example (gr9_pat_002) so worked_example models the same task_id 'lin_pat_find_tn_negative_values' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `lin_pat_find_tn_negative_values (KP=4, seed=2, worked_example)` | Concept mismatch from generator's worked_example (gr9_pat_002): active prompt is task 'lin_pat_find_tn_negative_values', but worked_example prompt matches task(s) [lin_pat_solve_for_n] ('In the sequence $10; 15; 20; 25; \\dots$, which term ($n$) is equal to $95$? Show your equation '). | Update generator's worked_example (gr9_pat_002) so worked_example models the same task_id 'lin_pat_find_tn_negative_values' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `lin_pat_find_tn_positive_d (KP=4, seed=5, worked_example)` | Concept mismatch from generator's worked_example (gr9_pat_002): active prompt is task 'lin_pat_find_tn_positive_d', but worked_example prompt matches task(s) [lin_pat_solve_for_n] ('In the sequence $8; 11; 14; 17; \\dots$, which term ($n$) is equal to $107$? Show your equation '). | Update generator's worked_example (gr9_pat_002) so worked_example models the same task_id 'lin_pat_find_tn_positive_d' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `lin_pat_solve_for_n (KP=4, seed=1, worked_example)` | Concept mismatch from generator's worked_example (gr9_pat_002): active prompt is task 'lin_pat_solve_for_n', but worked_example prompt matches task(s) [lin_pat_find_tn_negative_values, lin_pat_find_tn_positive_d] ('Find the general term $T_n = dn + c$ for the sequence $-7; -11; -15; -19; \\dots$ Enter $d = \\do'). | Update generator's worked_example (gr9_pat_002) so worked_example models the same task_id 'lin_pat_solve_for_n' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `lin_pat_evaluate_high_term (KP=2, seed=2, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'lin_pat_evaluate_high_term', but twin_example prompt matches task(s) [lin_pat_find_tn_negative_values, lin_pat_find_tn_positive_d] ('Find the general term $T_n = dn + c$ for the sequence $-10; -15; -20; -25; \\dots$ Enter $d = \\d'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'lin_pat_evaluate_high_term' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `lin_pat_evaluate_high_term (KP=4, seed=3, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'lin_pat_evaluate_high_term', but twin_example prompt matches task(s) [lin_pat_solve_for_n] ('In the sequence $9; 13; 17; 21; \\dots$, which term ($n$) is equal to $113$? Show your equation '). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'lin_pat_evaluate_high_term' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `lin_pat_find_tn_negative_values (KP=2, seed=1, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'lin_pat_find_tn_negative_values', but twin_example prompt matches task(s) [lin_pat_evaluate_high_term] ('Consider the linear pattern $2; 5; 8; 11; \\dots$ Determine the value of the $50^{\\text{th}}$ te'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'lin_pat_find_tn_negative_values' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `lin_pat_find_tn_negative_values (KP=4, seed=2, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'lin_pat_find_tn_negative_values', but twin_example prompt matches task(s) [lin_pat_solve_for_n] ('In the sequence $6; 9; 12; 15; \\dots$, which term ($n$) is equal to $99$? Show your equation st'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'lin_pat_find_tn_negative_values' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `lin_pat_find_tn_positive_d (KP=4, seed=5, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'lin_pat_find_tn_positive_d', but twin_example prompt matches task(s) [lin_pat_solve_for_n] ('In the sequence $5; 8; 11; 14; \\dots$, which term ($n$) is equal to $86$? Show your equation st'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'lin_pat_find_tn_positive_d' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `lin_pat_solve_for_n (KP=4, seed=4, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'lin_pat_solve_for_n', but twin_example prompt matches task(s) [lin_pat_find_tn_negative_values, lin_pat_find_tn_positive_d] ('Find the general term $T_n = dn + c$ for the sequence $-9; -15; -21; -27; \\dots$ Enter $d = \\do'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'lin_pat_solve_for_n' with different numbers and a different answer. |
