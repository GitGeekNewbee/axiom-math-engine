# Axiom QA Swarm Report: `gr9_fnc_001`

**Title:** Functions: Inputs, Outputs, Domain and Range  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Runtime:** 25.33s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.595` (H = 6.62 bits, max share = 3.5%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `1` / `2` / `0` |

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

## Agent 3: Blind Solver (`gemini-3.6-flash`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `fnc_eval_linear_neg_input` | `-20` | `-20` | `PASS` | Substitute x = -6 into y = 3x - 2 to get y = 3(-6) - 2 = -18 - 2 = -20. |
| 1 | `fnc_find_input_inverse_steps` | `2x + 4 = 18 2x = 14 x = 7` | `18 = 2x + 4; 2x = 14; x = 7` | `PASS` | Set 2x + 4 = 18, subtract 4 to get 2x = 14, then divide by 2 to get x = 7. |
| 1 | `fnc_eval_quadratic_neg_input` | `23` | `23` | `PASS` | Substitute x = -5 into y = x^2 - 2 to get y = (-5)^2 - 2 = 25 - 2 = 23. |
| 8 | `fnc_eval_linear_neg_input` | `13` | `13` | `PASS` | Substitute x = -5 into y = -3x - 2 to get y = -3(-5) - 2 = 15 - 2 = 13. |
| 8 | `fnc_find_input_inverse_steps` | `5x + 4 = -16 5x = -20 x = -4` | `-16 = 5x + 4; 5x = -20; x = -4` | `PASS` | Set 5x + 4 = -16, subtract 4 to get 5x = -20, then divide by 5 to get x = -4. |
| 8 | `fnc_eval_quadratic_neg_input` | `79` | `79` | `PASS` | Substitute x = -5 into y = 3x^2 + 4 to get y = 3(-5)^2 + 4 = 3(25) + 4 = 79. |
| 15 | `fnc_eval_linear_neg_input` | `-28` | `-28` | `PASS` | Substitute x = -6 into y = 5x + 2 to get y = 5(-6) + 2 = -30 + 2 = -28. |
| 15 | `fnc_find_input_inverse_steps` | `4x - 4 = 28 4x = 32 x = 8` | `28 = 4x - 4; 4x = 32; x = 8` | `PASS` | Set 4x - 4 = 28, add 4 to get 4x = 32, then divide by 4 to get x = 8. |
| 15 | `fnc_eval_quadratic_neg_input` | `9` | `9` | `PASS` | Substitute x = -4 into y = x^2 - 7 to get y = (-4)^2 - 7 = 16 - 7 = 9. |
| 22 | `fnc_eval_linear_neg_input` | `3` | `3` | `PASS` | Substitute x = -5 into y = -2x - 7 to get y = -2(-5) - 7 = 10 - 7 = 3. |
| 22 | `fnc_find_input_inverse_steps` | `2x + 2 = 0 2x = -2 x = -1` | `0 = 2x + 2; 2x = -2; x = -1` | `PASS` | Set 2x + 2 = 0, subtract 2 to get 2x = -2, then divide by 2 to get x = -1. |
| 22 | `fnc_eval_quadratic_neg_input` | `52` | `52` | `PASS` | Substitute x = -4 into y = 3x^2 + 4 to get y = 3(-4)^2 + 4 = 3(16) + 4 = 52. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **2** (Jargon: 1, Clarity: 1, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **1** (CAPS Notation: 1, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | CAPS Examiner | `caps_notation` | `lesson.md -> Trap 1: Dropping Brackets When Substituting a Negative Input Into x^2` | Multiple equal signs on a single line in inline math expressions ('$-3^2 - 4 = -9 - 4 = -13$' and '$(-3)^2 - 4 = 9 - 4 = 5$'). | Rewrite equality chains to ensure strictly one '=' per line, e.g., break into step-by-step display lines or rephrase the prose. |
| **MEDIUM** | EFAL Learner Persona | `efal_jargon` | `lesson.md - Introduction` | The term 'Cartesian plane' is introduced in the first paragraph but is not included or defined in the Key Vocabulary (EFAL Key Cards) section. | Add 'Cartesian plane' to the Key Vocabulary section with a simple EFAL-friendly definition, such as 'A two-dimensional grid formed by a horizontal line (x-axis) and a vertical line (y-axis)'. |
| **MEDIUM** | EFAL Learner Persona | `efal_jargon` | `task_id: fnc_eval_linear_neg_input (seed 1 and seed 8)` | The phrase '(in the Range)' in 'calculate the output y (in the Range)' creates formatting ambiguity because Worked Example 1 presents Range as a set in curly brackets like '{7; 5; 3; 1}'. An EFAL learner may be unsure whether to enter a single number or set notation. | Simplify the prompt to remove '(in the Range)' so it reads: 'Given the function rule y = 3x - 2, calculate the output y when the input is x = -6.' |
