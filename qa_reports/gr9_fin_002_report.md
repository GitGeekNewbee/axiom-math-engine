# Axiom QA Swarm Report: `gr9_fin_002`

**Title:** Simple Interest  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `BLOCK`  
**Audited:** 2026-12-09 14:30  
**Runtime:** 4.60s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **BLOCK** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `83.3%` (10/12) |
| Unique Answer Ratio (200 seeds) | `0.790` (H = 7.07 bits, max share = 4.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `2` / `6` / `3` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **80** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **0** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `forgot_percent_to_decimal_in_a_formula` | `PASS` | `si_find_final_amount_a` | `935000` | Exact expected feedback triggered |
| `returned_a_instead_of_si_or_vice_versa` | `PASS` | `si_find_final_amount_a` | `9240` | Exact expected feedback triggered |
| `decimal_months_used_instead_of_twelfths` | `PASS` | `si_months_to_years_trap` | `7236,9` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.790` | Shannon Entropy: `7.07` bits | Max Single-Answer Share: `4.0%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 2 | `si_find_final_amount_a` | `20240,00` | `20240,00` | `PASS` | A = P(1 + i*n) = 11000 * (1 + 0.12 * 7) = 11000 * 1.84 = 20240. |
| 1 | `si_find_interest_only` | `1680,00` | `1680,00` | `PASS` | I = P*i*n = 3500 * 0.12 * 4 = 1680. |
| 1 | `si_solve_for_rate_r` | `7,00` | `7` | `PASS` | I = 15525 - 11500 = 4025. i = I / (P*n) = 4025 / (11500 * 5) = 0.07 = 7%. |
| 4 | `si_solve_for_time_n` | `6,00` | `6` | `PASS` | I = 28500 - 15000 = 13500. n = I / (P*i) = 13500 / (15000 * 0.15) = 6. |
| 3 | `si_solve_for_principal_p` | `20000,00` | `20000,00` | `PASS` | P = A / (1 + i*n) = 27200 / (1 + 0.12 * 3) = 27200 / 1.36 = 20000. |
| 1 | `si_months_to_years_trap` | `7193,63` | `7202,25` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: n = 4 + 4/12 = 52/12 years. A = 4950 * (1 + 0.105 * 52 |
| 13 | `si_find_final_amount_a` | `20300,00` | `20300,00` | `PASS` | A = 14000 * (1 + 0.075 * 6) = 14000 * 1.45 = 20300. |
| 19 | `si_find_interest_only` | `3060,00` | `3060,00` | `PASS` | I = 8500 * 0.09 * 4 = 3060. |
| 36 | `si_solve_for_rate_r` | `9,00` | `9` | `PASS` | I = 9240 - 6000 = 3240. i = 3240 / (6000 * 6) = 0.09 = 9%. |
| 13 | `si_solve_for_time_n` | `2,00` | `2` | `PASS` | I = 6960 - 6000 = 960. n = 960 / (6000 * 0.08) = 2. |
| 26 | `si_solve_for_principal_p` | `11500,00` | `11500,00` | `PASS` | P = 16100 / (1 + 0.08 * 5) = 16100 / 1.4 = 11500. |
| 8 | `si_months_to_years_trap` | `1786,97` | `1887,47` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: n = 3 + 3/12 = 3.25 years. A = 1350 * (1 + 0.1225 * 3. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **6** (CAPS Notation: 6, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `si_months_to_years_trap (KP=3, seed=1)` | Blind Solver computed '7193,63' vs target ['7202,25'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: 'Calculate the final amount in Rands if $\\text{R}4950$ is invested at $10,5\\%$ per annum simple interest for $4$ years and $4$ months. Round to two decimal places.'. Reasoning: n = 4 + 4/12 = 52/12 years. A = 4950 * (1 + 0.105 * 52/12) = 7193.625. | Audit the prompt wording, target_answer formula, or grading acceptance for 'si_months_to_years_trap' (seed=1) to resolve the discrepancy between independent answer '7193,63' and target ['7202,25']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `si_months_to_years_trap (KP=3, seed=8)` | Blind Solver computed '1786,97' vs target ['1887,47'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: 'Calculate the final amount in Rands if $\\text{R}1350$ is invested at $12,25\\%$ per annum simple interest for $3$ years and $3$ months. Round to two decimal places.'. Reasoning: n = 3 + 3/12 = 3.25 years. A = 1350 * (1 + 0.1225 * 3.25) = 1786.96875. | Audit the prompt wording, target_answer formula, or grading acceptance for 'si_months_to_years_trap' (seed=8) to resolve the discrepancy between independent answer '1786,97' and target ['1887,47']. |
| **HIGH** | CAPS Examiner | `caps_notation` | `si_find_final_amount_a (prompt and solution)` | Missing space thousands separators in numbers greater than 999. | Change \text{R}11000 to \text{R}11\ 000 and 20240,00 to 20\ 240,00 in prompt and canonical expressions. |
| **HIGH** | CAPS Examiner | `caps_notation` | `si_find_interest_only (prompt)` | Missing space thousands separator in \text{R}3500. | Change \text{R}3500 to \text{R}3\ 500. |
| **HIGH** | CAPS Examiner | `caps_notation` | `si_months_to_years_trap (prompt)` | Missing space thousands separator in \text{R}4950. | Change \text{R}4950 to \text{R}4\ 950. |
| **HIGH** | CAPS Examiner | `caps_notation` | `si_solve_for_principal_p (prompt)` | Missing space thousands separator in \text{R}27200. | Change \text{R}27200 to \text{R}27\ 200. |
| **HIGH** | CAPS Examiner | `caps_notation` | `si_solve_for_rate_r (prompt)` | Missing space thousands separator in \text{R}11500 and \text{R}15525. | Change \text{R}11500 to \text{R}11\ 500 and \text{R}15525 to \text{R}15\ 525. |
| **HIGH** | CAPS Examiner | `caps_notation` | `si_solve_for_time_n (prompt)` | Missing space thousands separator in \text{R}15000 and \text{R}28500. | Change \text{R}15000 to \text{R}15\ 000 and \text{R}28500 to \text{R}28\ 500. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `si_solve_for_principal_p (KP=2, seed=31, worked_example)` | Identical answer spoiler in generator's worked_example (gr9_fin_002): worked_example canonical answer '15500,00' equals the active practice answer ['15500,00']. | Ensure generator's worked_example (gr9_fin_002) excludes candidates whose final canonical answer equals the active practice answer for task 'si_solve_for_principal_p'. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `si_solve_for_rate_r (KP=2, seed=15, worked_example)` | Identical answer spoiler in generator's worked_example (gr9_fin_002): worked_example canonical answer '11' equals the active practice answer ['11']. | Ensure generator's worked_example (gr9_fin_002) excludes candidates whose final canonical answer equals the active practice answer for task 'si_solve_for_rate_r'. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `si_solve_for_time_n (KP=2, seed=11, worked_example)` | Identical answer spoiler in generator's worked_example (gr9_fin_002): worked_example canonical answer '7' equals the active practice answer ['7']. | Ensure generator's worked_example (gr9_fin_002) excludes candidates whose final canonical answer equals the active practice answer for task 'si_solve_for_time_n'. |
