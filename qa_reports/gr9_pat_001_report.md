# Axiom QA Swarm Report: `gr9_pat_001`

**Title:** Extending and Classifying Number Patterns  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Audited:** 2026-12-11 16:49  
**Runtime:** 8.37s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.405` (H = 6.04 bits, max share = 3.8%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `7` / `9` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **60** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **20** (False Positives: **0**)
- Spec Traps Verified: **2 / 2**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `subtracted_backwards_t1_minus_t2` | `PASS` | `pat_extend_linear` | `16` | Exact expected feedback triggered |
| `treated_nonlinear_as_linear` | `PASS` | `pat_extend_geometric` | `174` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.405` | Shannon Entropy: `6.04` bits | Max Single-Answer Share: `3.8%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `pat_extend_linear` | `30` | `30` | `PASS` | Constant difference is +7, so 23 + 7 = 30. |
| 1 | `pat_extend_geometric` | `486` | `486` | `PASS` | Constant ratio is 3, so 162 * 3 = 486. |
| 2 | `pat_classify_sequence_mcq` | `D` | `Constant difference` | `PASS` | The sequence has a constant difference of -5, making it an arithmetic sequence. |
| 1 | `pat_extend_fibonacci_style` | `54` | `54` | `PASS` | Each term is the sum of the two preceding terms: 21 + 33 = 54. |
| 2 | `pat_extend_increasing_difference` | `28` | `28` | `PASS` | First differences are 2, 4, 6; next difference is 8, so 20 + 8 = 28. |
| 8 | `pat_extend_linear` | `-36` | `-36` | `PASS` | Constant difference is -6, so -30 - 6 = -36. |
| 15 | `pat_extend_geometric` | `3` | `3` | `PASS` | Constant ratio is 1/3, so 9 * (1/3) = 3. |
| 16 | `pat_classify_sequence_mcq` | `A` | `Constant ratio` | `PASS` | The sequence has a constant ratio of 2, making it a geometric sequence. |
| 15 | `pat_extend_fibonacci_style` | `43` | `43` | `PASS` | Each term is the sum of the two preceding terms: 16 + 27 = 43. |
| 16 | `pat_extend_increasing_difference` | `41` | `41` | `PASS` | First differences are 4, 7, 10; next difference is 13, so 28 + 13 = 41. |
| 15 | `pat_extend_linear` | `27` | `27` | `PASS` | Constant difference is +8, so 19 + 8 = 27. |
| 29 | `pat_extend_geometric` | `243` | `243` | `PASS` | Constant ratio is 3, so 81 * 3 = 243. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `pat_classify_sequence_mcq (KP=2, seed=2, worked_example)` | Concept mismatch from generator's worked_example (gr9_pat_001): active prompt is task 'pat_classify_sequence_mcq', but worked_example prompt matches task(s) [pat_extend_geometric] ('Find the next term in the geometric sequence: $6; 24; 96; 384; \\dots$'). | Update generator's worked_example (gr9_pat_001) so worked_example models the same task_id 'pat_classify_sequence_mcq' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `pat_classify_sequence_mcq (KP=4, seed=4, worked_example)` | Concept mismatch from generator's worked_example (gr9_pat_001): active prompt is task 'pat_classify_sequence_mcq', but worked_example prompt matches task(s) [pat_extend_fibonacci_style] ('Analyse the pattern and find the next term: $1; 6; 7; 13; 20; \\dots$'). | Update generator's worked_example (gr9_pat_001) so worked_example models the same task_id 'pat_classify_sequence_mcq' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `pat_extend_fibonacci_style (KP=3, seed=1, worked_example)` | Concept mismatch from generator's worked_example (gr9_pat_001): active prompt is task 'pat_extend_fibonacci_style', but worked_example prompt matches task(s) [pat_extend_increasing_difference] ('Find the next term in this non-linear pattern: $4; 8; 15; 25; \\dots$'). | Update generator's worked_example (gr9_pat_001) so worked_example models the same task_id 'pat_extend_fibonacci_style' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `pat_extend_fibonacci_style (KP=4, seed=1, worked_example)` | Concept mismatch from generator's worked_example (gr9_pat_001): active prompt is task 'pat_extend_fibonacci_style', but worked_example prompt matches task(s) [pat_extend_geometric] ('Find the next term in the geometric sequence: $405; 135; 45; 15; \\dots$'). | Update generator's worked_example (gr9_pat_001) so worked_example models the same task_id 'pat_extend_fibonacci_style' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `pat_extend_geometric (KP=4, seed=2, worked_example)` | Concept mismatch from generator's worked_example (gr9_pat_001): active prompt is task 'pat_extend_geometric', but worked_example prompt matches task(s) [pat_extend_fibonacci_style] ('Analyse the pattern and find the next term: $5; 3; 8; 11; 19; \\dots$'). | Update generator's worked_example (gr9_pat_001) so worked_example models the same task_id 'pat_extend_geometric' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `pat_extend_increasing_difference (KP=3, seed=2, worked_example)` | Concept mismatch from generator's worked_example (gr9_pat_001): active prompt is task 'pat_extend_increasing_difference', but worked_example prompt matches task(s) [pat_extend_fibonacci_style] ('Analyse the pattern and find the next term: $5; 3; 8; 11; 19; \\dots$'). | Update generator's worked_example (gr9_pat_001) so worked_example models the same task_id 'pat_extend_increasing_difference' with different numbers and a different answer. |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `pat_extend_linear (KP=4, seed=5, worked_example)` | Concept mismatch from generator's worked_example (gr9_pat_001): active prompt is task 'pat_extend_linear', but worked_example prompt matches task(s) [pat_extend_fibonacci_style] ('Analyse the pattern and find the next term: $5; 7; 12; 19; 31; \\dots$'). | Update generator's worked_example (gr9_pat_001) so worked_example models the same task_id 'pat_extend_linear' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `pat_classify_sequence_mcq (KP=2, seed=2, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'pat_classify_sequence_mcq', but twin_example prompt matches task(s) [pat_extend_geometric] ('Find the next term in the geometric sequence: $6; 12; 24; 48; \\dots$'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'pat_classify_sequence_mcq' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `pat_classify_sequence_mcq (KP=4, seed=4, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'pat_classify_sequence_mcq', but twin_example prompt matches task(s) [pat_extend_fibonacci_style] ('Analyse the pattern and find the next term: $5; 8; 13; 21; 34; \\dots$'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'pat_classify_sequence_mcq' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `pat_extend_fibonacci_style (KP=3, seed=1, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'pat_extend_fibonacci_style', but twin_example prompt matches task(s) [pat_extend_increasing_difference] ('Find the next term in this non-linear pattern: $8; 11; 16; 23; \\dots$'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'pat_extend_fibonacci_style' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `pat_extend_fibonacci_style (KP=3, seed=9, worked_example)` | Identical answer spoiler in generator's worked_example (gr9_pat_001): worked_example canonical answer '34' equals the active practice answer ['34']. | Ensure generator's worked_example (gr9_pat_001) excludes candidates whose final canonical answer equals the active practice answer for task 'pat_extend_fibonacci_style'. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `pat_extend_fibonacci_style (KP=4, seed=1, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'pat_extend_fibonacci_style', but twin_example prompt matches task(s) [pat_extend_geometric] ('Find the next term in the geometric sequence: $162; 54; 18; 6; \\dots$'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'pat_extend_fibonacci_style' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `pat_extend_geometric (KP=4, seed=2, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'pat_extend_geometric', but twin_example prompt matches task(s) [pat_extend_fibonacci_style] ('Analyse the pattern and find the next term: $2; 9; 11; 20; 31; \\dots$'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'pat_extend_geometric' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `pat_extend_increasing_difference (KP=3, seed=2, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'pat_extend_increasing_difference', but twin_example prompt matches task(s) [pat_extend_fibonacci_style] ('Analyse the pattern and find the next term: $4; 6; 10; 16; 26; \\dots$'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'pat_extend_increasing_difference' with different numbers and a different answer. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `pat_extend_increasing_difference (KP=3, seed=46, worked_example)` | Identical answer spoiler in generator's worked_example (gr9_pat_001): worked_example canonical answer '34' equals the active practice answer ['34']. | Ensure generator's worked_example (gr9_pat_001) excludes candidates whose final canonical answer equals the active practice answer for task 'pat_extend_increasing_difference'. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `pat_extend_linear (KP=4, seed=5, twin_example)` | Concept mismatch from _notebook_extras's twin_example selection (app/api/practice.py): active prompt is task 'pat_extend_linear', but twin_example prompt matches task(s) [pat_extend_fibonacci_style] ('Analyse the pattern and find the next term: $6; 8; 14; 22; 36; \\dots$'). | Update _notebook_extras's twin_example selection (app/api/practice.py) so twin_example models the same task_id 'pat_extend_linear' with different numbers and a different answer. |
