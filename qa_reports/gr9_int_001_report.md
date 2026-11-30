# Axiom QA Swarm Report: `gr9_int_001`

**Title:** Integer Operations and Order of Operations (BODMAS)  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `BLOCK`  
**Runtime:** 9.87s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **BLOCK** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `91.7%` (11/12) |
| Unique Answer Ratio (200 seeds) | `0.620` (H = 6.71 bits, max share = 3.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `1` / `0` / `1` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **72** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **24** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `two_negatives_added_made_positive` | `PASS` | `int_add_subtract_or_mul_div_two_terms` | `13` | Exact expected feedback triggered |
| `added_before_multiplying_in_bodmas` | `PASS` | `bodmas_add_before_mul_and_power_trap` | `1000` | Exact expected feedback triggered |
| `dropped_negative_sign_before_bracket` | `PASS` | `bodmas_three_bracket_negative_terms` | `-103` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.620` | Shannon Entropy: `6.71` bits | Max Single-Answer Share: `3.0%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **1**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `int_add_subtract_or_mul_div_two_terms` | `21` | `21` | `PASS` | Subtracting a negative is adding: 9 + 12 = 21. |
| 2 | `int_implicit_bracket_product` | `162` | `162` | `PASS` | Evaluate inside brackets: 7 - 25 = -18, then -9 * (-18) = 162. |
| 1 | `bodmas_mul_div_add_sub_chain` | `-57` | `-57` | `PASS` | -9 * 6 = -54 and -24 / 8 = -3; -54 + (-3) = -57. |
| 3 | `bodmas_kcc_and_division` | `17` | `17` | `PASS` | 12 - (-11) = 23, 18 / (-3) = -6; 23 + (-6) = 17. |
| 3 | `bodmas_add_before_mul_and_power_trap` | `208` | `208` | `PASS` | (12 - 2)^2 = 100; 2 * 100 = 200; 8 + 200 = 208. |
| 1 | `bodmas_three_bracket_negative_terms` | `-1` | `5` | `FAIL` | VALUE_MISMATCH: Expression is not mathematically equivalent to the solution. \| Solver: -49 - (-42) - (-12) = -49 + 42 + 12 = 5. |
| 12 | `int_add_subtract_or_mul_div_two_terms` | `-30` | `-30` | `PASS` | -22 - 8 = -30. |
| 16 | `int_implicit_bracket_product` | `60` | `60` | `PASS` | 3 - 23 = -20, -3 * (-20) = 60. |
| 15 | `bodmas_mul_div_add_sub_chain` | `-18` | `-18` | `PASS` | -2 * 7 = -14 and -20 / 5 = -4; -14 + (-4) = -18. |
| 16 | `bodmas_kcc_and_division` | `15` | `15` | `PASS` | 11 + 8 + (-4) = 19 - 4 = 15. |
| 10 | `bodmas_add_before_mul_and_power_trap` | `150` | `150` | `PASS` | (10 - 4)^2 = 36; 4 * 36 = 144; 6 + 144 = 150. |
| 19 | `bodmas_three_bracket_negative_terms` | `-4` | `-4` | `PASS` | -28 - (-18) - (-6) = -28 + 18 + 6 = -4. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `bodmas_three_bracket_negative_terms (KP=3, seed=1)` | Blind Solver computed '-1' vs target ['5'] (VALUE_MISMATCH: Expression is not mathematically equivalent to the solution.). Prompt: 'Simplify without a calculator: $7(-7) - 7(-6) - 2(-6)$'. Reasoning: -49 - (-42) - (-12) = -49 + 42 + 12 = 5. | Audit the prompt wording, target_answer formula, or grading acceptance for 'bodmas_three_bracket_negative_terms' (seed=1) to resolve the discrepancy between independent answer '-1' and target ['5']. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `lesson.md line 111` | Display equation ($$...$$) is 110 chars (> 95 mobile width limit): 15 \times (-10 + 4) - 4 \times (-3 - 7) - 2 \times (-5 - 6) = 15 \times (-6) - 4 \times (-10) - 2 \t... | Split or shorten the display equation at lesson.md line 111 into <= 95 chars per line to prevent horizontal mobile overflow. |
