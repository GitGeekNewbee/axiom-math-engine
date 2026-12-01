# Axiom QA Swarm Report: `gr9_pat_002`

**Title:** Finding the General Term (T_n = dn + c)  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `SHIP`  
**Runtime:** 3.61s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **SHIP** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.845` (H = 7.32 bits, max share = 1.5%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `0` / `0` / `0` |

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
| 1 | `lin_pat_find_tn_positive_d` | `d = 6 c = 6 T_n = 6n + 6` | `d = 6; c = 6; 6n + 6` | `PASS` | Common difference d = 6, first term T_1 = 6(1) + c = 12 => c = 6. |
| 1 | `lin_pat_find_tn_negative_values` | `d = -6 c = -8 T_n = -6n - 8` | `d = -6; c = -8; -6n - 8` | `PASS` | Common difference d = -6, first term T_1 = -6(1) + c = -14 => c = -8. |
| 2 | `lin_pat_evaluate_high_term` | `-445` | `-445` | `PASS` | T_n = -5n + 5, so T_{90} = -5(90) + 5 = -445. |
| 1 | `lin_pat_solve_for_n` | `4n + 5 = 117 4n = 112 n = 28` | `117 = 4n + 5; 4n = 112; n = 28` | `PASS` | General term is 4n + 5. Equated to 117, solving gives n = 28. |
| 8 | `lin_pat_find_tn_positive_d` | `d = 3 c = -4 T_n = 3n - 4` | `d = 3; c = -4; 3n - 4` | `PASS` | Common difference d = 3, first term T_1 = 3(1) + c = -1 => c = -4. |
| 15 | `lin_pat_find_tn_negative_values` | `d = 4 c = -7 T_n = 4n - 7` | `d = 4; c = -7; 4n - 7` | `PASS` | Common difference d = 4, first term T_1 = 4(1) + c = -3 => c = -7. |
| 16 | `lin_pat_evaluate_high_term` | `302` | `302` | `PASS` | T_n = 6n + 2, so T_{50} = 6(50) + 2 = 302. |
| 8 | `lin_pat_solve_for_n` | `7n - 1 = 223 7n = 224 n = 32` | `223 = 7n - 1; 7n = 224; n = 32` | `PASS` | General term is 7n - 1. Equated to 223, solving gives n = 32. |
| 15 | `lin_pat_find_tn_positive_d` | `d = 6 c = 4 T_n = 6n + 4` | `d = 6; c = 4; 6n + 4` | `PASS` | Common difference d = 6, first term T_1 = 6(1) + c = 10 => c = 4. |
| 29 | `lin_pat_find_tn_negative_values` | `d = -6 c = -3 T_n = -6n - 3` | `d = -6; c = -3; -6n - 3` | `PASS` | Common difference d = -6, first term T_1 = -6(1) + c = -9 => c = -3. |
| 30 | `lin_pat_evaluate_high_term` | `-301` | `-301` | `PASS` | T_n = -4n - 1, so T_{75} = -4(75) - 1 = -301. |
| 15 | `lin_pat_solve_for_n` | `4n + 5 = 149 4n = 144 n = 36` | `149 = 4n + 5; 4n = 144; n = 36` | `PASS` | General term is 4n + 5. Equated to 149, solving gives n = 36. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

No issues found. Ready to ship.
