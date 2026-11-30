# Axiom QA Swarm Report: `gr9_exp_001`

**Title:** Scientific Notation  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Runtime:** 7.65s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.950` (H = 7.54 bits, max share = 1.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `1` / `0` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **116** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **64** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `mantissa_outside_one_to_ten` | `PASS` | `std_to_sci_large` | `0,45 * 10^8` | Exact expected feedback triggered |
| `wrong_exponent_sign_for_small_decimal` | `PASS` | `std_to_sci_small_decimal` | `9,3 * 10^6` | Exact expected feedback triggered |
| `off_by_one_comma_shift` | `PASS` | `std_to_sci_large` | `6,9 * 10^7` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.950` | Shannon Entropy: `7.54` bits | Max Single-Answer Share: `1.0%`
- 5-Streak Duplicate Prompt Collisions: **3**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `std_to_sci_large` | `6,9 * 10^8` | `6,9 * 10^8` | `PASS` | Moved decimal point 8 places to the left. |
| 2 | `sci_to_std_large` | `5900` | `5900` | `PASS` | Multiplied 5,9 by 1000. |
| 1 | `std_to_sci_small_decimal` | `9,3 * 10^-6` | `9,3 * 10^(-6)` | `PASS` | Moved decimal point 6 places to the right. |
| 2 | `sci_to_std_small_decimal` | `0,00340000` | `0,0034` | `PASS` | Moved decimal point 3 places to the left. |
| 1 | `std_to_sci_three_sig_figs_or_zero_exp` | `9,55 * 10^7` | `9,55 * 10^7` | `PASS` | Moved decimal point 7 places to the left. |
| 2 | `sci_fix_invalid_mantissa` | `9,7 * 10^7` | `9,7 * 10^7` | `PASS` | Adjusted mantissa 97 to 9,7 and increased exponent by 1. |
| 15 | `std_to_sci_large` | `2,6 * 10^6` | `2,6 * 10^6` | `PASS` | Moved decimal point 6 places to the left. |
| 16 | `sci_to_std_large` | `3200000` | `3200000` | `PASS` | Multiplied 3,2 by 1,000,000. |
| 15 | `std_to_sci_small_decimal` | `2,4 * 10^-5` | `2,4 * 10^(-5)` | `PASS` | Moved decimal point 5 places to the right. |
| 16 | `sci_to_std_small_decimal` | `0,00000640` | `0,0000064` | `PASS` | Moved decimal point 6 places to the left. |
| 15 | `std_to_sci_three_sig_figs_or_zero_exp` | `4,27 * 10^6` | `4,27 * 10^6` | `PASS` | Moved decimal point 6 places to the left. |
| 16 | `sci_fix_invalid_mantissa` | `9,1 * 10^7` | `9,1 * 10^7` | `PASS` | Adjusted mantissa 0,91 to 9,1 and decreased exponent by 1. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=1, seeds 44..48` | Duplicate prompt detected within a 5-seed window at KP=1: 'Convert $2{,}2 \\times 10^{5}$ to standard notation.' | Expand parameter pool or add anti-repeat seed diversity for KP=1 in 'gr9_exp_001' so no identical prompt repeats within 5 consecutive seeds. |
