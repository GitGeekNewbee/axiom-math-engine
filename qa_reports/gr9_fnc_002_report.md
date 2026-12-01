# Axiom QA Swarm Report: `gr9_fnc_002`

**Title:** Determining Algebraic Rules From Tables and Flow Diagrams  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `SHIP`  
**Runtime:** 2.62s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **SHIP** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.485` (H = 6.16 bits, max share = 4.5%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `0` / `0` / `0` |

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
| 1 | `fnc_rule_from_positive_table` | `2x + 7` | `2x + 7` | `PASS` | Linear rule with common difference 2 and y-intercept 7. |
| 1 | `fnc_rule_from_negative_table` | `-4x + 2` | `-4x + 2` | `PASS` | Linear rule with common difference -4 and y-intercept 2. |
| 1 | `fnc_rule_from_quadratic_table` | `x^2 + 3` | `x^2 + 3` | `PASS` | Quadratic sequence differences indicate y = x^2 + 3. |
| 8 | `fnc_rule_from_positive_table` | `7x - 2` | `7x - 2` | `PASS` | Linear rule with common difference 7 and constant term -2. |
| 8 | `fnc_rule_from_negative_table` | `-5x - 4` | `-5x - 4` | `PASS` | Linear rule with common difference -5 and y-intercept -4. |
| 8 | `fnc_rule_from_quadratic_table` | `x^2 - 5` | `x^2 - 5` | `PASS` | Quadratic sequence differences indicate y = x^2 - 5. |
| 15 | `fnc_rule_from_positive_table` | `5x + 1` | `5x + 1` | `PASS` | Linear rule with common difference 5 and y-intercept 1. |
| 15 | `fnc_rule_from_negative_table` | `-2x + 4` | `-2x + 4` | `PASS` | Linear rule with common difference -2 and y-intercept 4. |
| 15 | `fnc_rule_from_quadratic_table` | `x^2 - 3` | `x^2 - 3` | `PASS` | Quadratic sequence differences indicate y = x^2 - 3. |
| 22 | `fnc_rule_from_positive_table` | `6x - 1` | `6x - 1` | `PASS` | Linear rule with common difference 6 and y-intercept -1. |
| 22 | `fnc_rule_from_negative_table` | `-3x - 7` | `-3x - 7` | `PASS` | Linear rule with common difference -3 and y-intercept -7. |
| 22 | `fnc_rule_from_quadratic_table` | `x^2 + 5` | `x^2 + 5` | `PASS` | Quadratic sequence differences indicate y = x^2 + 5. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

No issues found. Ready to ship.
