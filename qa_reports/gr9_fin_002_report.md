# Axiom QA Swarm Report: `gr9_fin_002`

**Title:** Simple Interest  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `BLOCK`  
**Runtime:** 9.02s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **BLOCK** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `83.3%` (10/12) |
| Unique Answer Ratio (200 seeds) | `0.790` (H = 7.07 bits, max share = 4.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `2` / `6` / `0` / `0` |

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
| 2 | `si_find_final_amount_a` | `20240,00` | `20240,00` | `PASS` | A = P(1 + i*n) = 11000 * (1 + 0.12 * 7) = 20240. |
| 1 | `si_find_interest_only` | `1680,00` | `1680,00` | `PASS` | I = P * i * n = 3500 * 0.12 * 4 = 1680. |
| 1 | `si_solve_for_rate_r` | `7,00` | `7` | `PASS` | Interest = 15525 - 11500 = 4025. i = 4025 / (11500 * 5) = 0.07 or 7%. |
| 4 | `si_solve_for_time_n` | `6,00` | `6` | `PASS` | Interest = 28500 - 15000 = 13500. n = 13500 / (15000 * 0.15) = 6. |
| 3 | `si_solve_for_principal_p` | `20000,00` | `20000,00` | `PASS` | P = A / (1 + i*n) = 27200 / (1 + 0.12 * 3) = 20000. |
| 1 | `si_months_to_years_trap` | `7193,63` | `7202,25` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: Time = 4 + 4/12 = 52/12 years. A = 4950 * (1 + 0.105 * |
| 13 | `si_find_final_amount_a` | `20300,00` | `20300,00` | `PASS` | A = 14000 * (1 + 0.075 * 6) = 20300. |
| 19 | `si_find_interest_only` | `3060,00` | `3060,00` | `PASS` | I = 8500 * 0.09 * 4 = 3060. |
| 36 | `si_solve_for_rate_r` | `9,00` | `9` | `PASS` | Interest = 9240 - 6000 = 3240. i = 3240 / (6000 * 6) = 0.09 or 9%. |
| 13 | `si_solve_for_time_n` | `2,00` | `2` | `PASS` | Interest = 6960 - 6000 = 960. n = 960 / (6000 * 0.08) = 2. |
| 26 | `si_solve_for_principal_p` | `11500,00` | `11500,00` | `PASS` | P = 16100 / (1 + 0.08 * 5) = 11500. |
| 8 | `si_months_to_years_trap` | `1785,94` | `1887,47` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: Time = 3 + 3/12 = 3.25 years. A = 1350 * (1 + 0.1225 * |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **6** (CAPS Notation: 6, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `si_months_to_years_trap (KP=3, seed=1)` | Blind Solver computed '7193,63' vs target ['7202,25'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: 'Calculate the final amount in Rands if $\\text{R}4950$ is invested at $10,5\\%$ per annum simple interest for $4$ years and $4$ months. Round to two decimal places.'. Reasoning: Time = 4 + 4/12 = 52/12 years. A = 4950 * (1 + 0.105 * 52/12) = 7193.625 -> 7193,63. | Audit the prompt wording, target_answer formula, or grading acceptance for 'si_months_to_years_trap' (seed=1) to resolve the discrepancy between independent answer '7193,63' and target ['7202,25']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `si_months_to_years_trap (KP=3, seed=8)` | Blind Solver computed '1785,94' vs target ['1887,47'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: 'Calculate the final amount in Rands if $\\text{R}1350$ is invested at $12,25\\%$ per annum simple interest for $3$ years and $3$ months. Round to two decimal places.'. Reasoning: Time = 3 + 3/12 = 3.25 years. A = 1350 * (1 + 0.1225 * 3.25) = 1785.939... -> 1785,94. | Audit the prompt wording, target_answer formula, or grading acceptance for 'si_months_to_years_trap' (seed=8) to resolve the discrepancy between independent answer '1785,94' and target ['1887,47']. |
| **HIGH** | CAPS Examiner | `caps_notation` | `Q6 (si_months_to_years_trap) prompt and solution` | Thousands separators missing in \text{R}4950 and 7202,25. | Update amounts to \text{R}4\,950 and \text{R}7\,202,25. |
| **HIGH** | CAPS Examiner | `caps_notation` | `Task 1 (si_find_final_amount_a) prompt and solution` | Thousands separators are missing from the Rand amounts in the prompt and LaTeX steps (e.g. \text{R}11000 instead of \text{R}11\,000 and 20240,00 instead of 20\,240,00). | Update prompt_sa_latex to use \text{R}11\,000 and canonical/steps to use 20\,240,00 in accordance with SA CAPS spacing rules for thousands. |
| **HIGH** | CAPS Examiner | `caps_notation` | `Task 2 (si_find_interest_only) prompt and solution` | Thousands separator missing in \text{R}3500 and 1680,00. | Change \text{R}3500 to \text{R}3\,500 and canonical/steps to 1\,680,00. |
| **HIGH** | CAPS Examiner | `caps_notation` | `Task 3 (si_solve_for_rate_r) prompt and solution` | Thousands separators missing in \text{R}11500 and \text{R}15525. | Update amounts to \text{R}11\,500 and \text{R}15\,525. |
| **HIGH** | CAPS Examiner | `caps_notation` | `Task 4 (si_solve_for_time_n) prompt and solution` | Thousands separators missing in \text{R}15000 and \text{R}28500. | Update amounts to \text{R}15\,000 and \text{R}28\,500. |
| **HIGH** | CAPS Examiner | `caps_notation` | `Task 5 (si_solve_for_principal_p) prompt and solution` | Thousands separators missing in \text{R}27200 and 20000,00. | Update amounts to \text{R}27\,200 and \text{R}20\,000,00. |
