# Axiom QA Swarm Report: `gr9_pat_003`

**Title:** Geometric and Non-Linear Patterns  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Runtime:** 88.16s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.375` (H = 6.00 bits, max share = 3.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `1` / `3` / `0` |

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

## Agent 3: Blind Solver (`gemini-3.6-flash`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `geom_find_general_rule` | `7 \cdot 4^{n-1}` | `7 * 4^(n - 1)` | `PASS` | The first term a = 7 and the common ratio r = 28/7 = 4. Hence T_n = 7 \cdot 4^{n-1}. |
| 2 | `geom_evaluate_term_tk` | `972` | `972` | `PASS` | Here a = 4, r = 3. T_6 = 4 \cdot 3^{6-1} = 4 \cdot 243 = 972. |
| 1 | `figure_table_find_rule` | `4n - 1` | `4n - 1` | `PASS` | Linear sequence with common difference d = 4. T_n = 4n + c; using T_1 = 3 gives c = -1. |
| 2 | `figure_table_find_figure_number` | `35` | `35` | `PASS` | Linear pattern T_n = 2n + 1. Solving 2n + 1 = 71 yields 2n = 70, so n = 35. |
| 1 | `shifted_square_find_rule` | `n^2 - 3` | `n^2 - 3` | `PASS` | Second differences are constant at 2, so T_n = n^2 + c. Using T_1 = -2 gives 1 + c = -2, c = -3. |
| 2 | `geom_unit_fraction_general_term` | `40 \cdot \left(\frac{1}{2}\right)^{n-1}` | `40 * (1/2)^(n - 1)` | `PASS` | First term a = 40, common ratio r = 1/2. Thus T_n = 40 \cdot (1/2)^{n-1}. |
| 15 | `geom_find_general_rule` | `7 \cdot 4^{n-1}` | `7 * 4^(n - 1)` | `PASS` | First term a = 7, common ratio r = 4. T_n = 7 \cdot 4^{n-1}. |
| 16 | `geom_evaluate_term_tk` | `972` | `972` | `PASS` | First term a = 4, common ratio r = 3. T_6 = 4 \cdot 3^5 = 972. |
| 15 | `figure_table_find_rule` | `4n + 1` | `4n + 1` | `PASS` | Common difference d = 4. T_1 = 5 = 4(1) + 1, so T_n = 4n + 1. |
| 16 | `figure_table_find_figure_number` | `29` | `29` | `PASS` | Common difference d = 6, T_n = 6n + 3. Solving 6n + 3 = 177 gives 6n = 174, so n = 29. |
| 15 | `shifted_square_find_rule` | `n^2 + 5` | `n^2 + 5` | `PASS` | Second difference is 2, giving a = 1. T_1 = 6 = 1 + c implies c = 5, so T_n = n^2 + 5. |
| 16 | `geom_unit_fraction_general_term` | `64 \cdot \left(\frac{1}{4}\right)^{n-1}` | `64 * (1/4)^(n - 1)` | `PASS` | First term a = 64, ratio r = 16/64 = 1/4. General term is 64 \cdot (1/4)^{n-1}. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **2** (Jargon: 1, Clarity: 1, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **2** (CAPS Notation: 1, Depth & Scaffolding: 1, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | CAPS Examiner | `caps_notation` | `geom_evaluate_term_tk (mc_options)` | Missing space thousands separator in 6-digit MC option '$248832$'. | Format the 6-digit integer with a space thousands separator in LaTeX as '$248\ 832$' in accordance with SA CAPS notation. |
| **MEDIUM** | CAPS Examiner | `step_gap` | `figure_table_find_figure_number (solution_steps_sa_latex)` | The worked solution jumps directly to stating 'Determine the rule T_n = 2n + 1' without showing how the difference d = 2 and constant c = 1 were calculated. | Insert intermediate steps showing d = 5 - 3 = 2 and solving 3 = 2(1) + c to get c = 1 prior to setting 71 = 2n + 1. |
| **MEDIUM** | EFAL Learner Persona | `instruction_clarity` | `geom_unit_fraction_general_term (seed 2)` | Prompt 6 does not clarify that learners should enter only the right-hand side expression, which creates inconsistency with Prompt 1 where '(enter the right-hand side expression in n)' is explicitly stated. | Add '(enter the right-hand side expression in n)' to the prompt text in geom_unit_fraction_general_term to avoid learners typing 'T_n =' and failing auto-grading. |
| **MEDIUM** | EFAL Learner Persona | `efal_jargon` | `lesson.md opening paragraph` | The words 'exponential' and 'quadratic' are introduced in the opening paragraph without being defined or included in the EFAL Key Vocabulary. | Replace 'exponential and quadratic growth' with Grade 9 CAPS terminology such as 'geometric and square-number patterns', or add definitions for 'exponential' and 'quadratic' to the Key Vocabulary. |
