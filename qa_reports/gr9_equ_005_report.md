# Axiom QA Swarm Report: `gr9_equ_005`

**Title:** Solving Word Problems Using Linear Equations  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `SHIP`  
**Runtime:** 30.11s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **SHIP** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.520` (H = 6.56 bits, max share = 2.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `0` / `0` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **40** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **0** (False Positives: **0**)
- Spec Traps Verified: **4 / 4**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `even_odd_step_one_trap` | `PASS` | `word_consecutive_even_odd` | `x + (x + 2) + (x + 4) = 126; 41; 42` | Exact expected feedback triggered |
| `half_perimeter_trap` | `PASS` | `word_rectangle_perimeter` | `2(x + 7) + 2x = 38; 15,5; 13` | Exact expected feedback triggered |
| `age_shift_one_person_only` | `PASS` | `word_age_future_ratio` | `4x + 14 = 2(x + 14); -7; 28` | Exact expected feedback triggered |
| `stopped_at_x_instead_of_context` | `PASS` | `word_consecutive_integers` | `x + (x + 1) + (x + 2) = 36; 11; 11` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.520` | Shannon Entropy: `6.56` bits | Max Single-Answer Share: `2.0%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `word_consecutive_integers` | `x + (x + 1) + (x + 2) = 36; 11; 13` | `x + (x + 1) + (x + 2) = 36; 11; 13` | `PASS` | Sum of x, x+1, x+2 equals 36 gives 3x+3=36, so x=11, largest is 13. |
| 2 | `word_number_translation` | `4x - 4 = 12; 4` | `4x - 4 = 12; 4` | `PASS` | 4x - 4 = 12 -> 4x = 16 -> x = 4. |
| 1 | `word_rectangle_perimeter` | `2(x + (x + 7)) = 38; 6; 13` | `2(x + 7) + 2x = 38; 6; 13` | `PASS` | Perimeter = 2(width + length) = 38 -> 2(2x+7) = 38 -> width = 6, length = 13. |
| 1 | `word_consecutive_even_odd` | `x + (x + 2) + (x + 4) = 126; 40; 42` | `x + (x + 2) + (x + 4) = 126; 40; 42` | `PASS` | Sum of even integers x, x+2, x+4 is 126 -> 3x+6=126 -> x=40, middle is 42. |
| 1 | `word_age_future_ratio` | `4x + 14 = 2(x + 14); 7; 28` | `4x + 14 = 2(x + 14); 7; 28` | `PASS` | 4x+14 = 2(x+14) -> 4x+14 = 2x+28 -> 2x=14 -> x=7, parent is 28. |
| 15 | `word_consecutive_integers` | `x + (x + 1) + (x + 2) = 135; 44; 46` | `x + (x + 1) + (x + 2) = 135; 44; 46` | `PASS` | 3x + 3 = 135 -> 3x = 132 -> x = 44, largest is 46. |
| 16 | `word_number_translation` | `7x - 6 = 50; 8` | `7x - 6 = 50; 8` | `PASS` | 7x - 6 = 50 -> 7x = 56 -> x = 8. |
| 15 | `word_rectangle_perimeter` | `2(x + (x + 4)) = 56; 12; 16` | `2(x + 4) + 2x = 56; 12; 16` | `PASS` | 2(2x+4) = 56 -> 4x+8 = 56 -> 4x = 48 -> x = 12, length = 16. |
| 8 | `word_consecutive_even_odd` | `x + (x + 2) + (x + 4) = 69; 21; 23` | `x + (x + 2) + (x + 4) = 69; 21; 23` | `PASS` | 3x + 6 = 69 -> 3x = 63 -> x = 21, middle is 23. |
| 15 | `word_age_future_ratio` | `5x + 5 = 3(x + 5); 5; 25` | `5x + 5 = 3(x + 5); 5; 25` | `PASS` | 5x + 5 = 3(x + 5) -> 5x + 5 = 3x + 15 -> 2x = 10 -> x = 5, parent is 25. |
| 29 | `word_consecutive_integers` | `x + (x + 1) + (x + 2) = 36; 11; 13` | `x + (x + 1) + (x + 2) = 36; 11; 13` | `PASS` | Sum of x, x+1, x+2 equals 36 gives 3x+3=36, so x=11, largest is 13. |
| 30 | `word_number_translation` | `5x - 5 = 25; 6` | `5x - 5 = 25; 6` | `PASS` | 5x - 5 = 25 -> 5x = 30 -> x = 6. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

No issues found. Ready to ship.
