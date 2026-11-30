# Axiom QA Swarm Report: `gr9_fin_004`

**Title:** Compound Interest and Growth Comparison  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `BLOCK`  
**Runtime:** 10.56s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **BLOCK** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `33.3%` (4/12) |
| Unique Answer Ratio (200 seeds) | `0.725` (H = 7.14 bits, max share = 1.3%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `8` / `10` / `0` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **76** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **4** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `used_simple_interest_for_compounding` | `PASS` | `ci_annual_final_amount` | `8960` | Exact expected feedback triggered |
| `forgot_half_yearly_rate_or_period_adjustment` | `PASS` | `ci_half_yearly_compounding` | `67416` | Exact expected feedback triggered |
| `returned_a_instead_of_ci` | `PASS` | `ci_interest_earned` | `20497,4` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.725` | Shannon Entropy: `7.14` bits | Max Single-Answer Share: `1.3%`
- 5-Streak Duplicate Prompt Collisions: **6**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 2 | `ci_annual_final_amount` | `8988,80` | `8988,80` | `PASS` | A = 8000 * (1 + 0.06)^2 = 8988.8 |
| 1 | `ci_interest_earned` | `6514,14` | `6497,40` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: A = 14000 * (1.10)^4 = 20514.14; CI = 20514.14 - 14000 |
| 1 | `ci_vs_si_identical_period_difference` | `1042,42` | `884,08` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: SI = 8000 * 0.10 * 5 = 4000; A_SI = 12000; CI = 8000 * |
| 1 | `ci_half_yearly_compounding` | `67586,83` | `67530,53` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: A = 60000 * (1 + 0.03)^4 = 67586.83 |
| 2 | `ci_vs_si_decision_comparison` | `C` | `Option A (Simple Interest)` | `PASS` | Option A gives A = 40000 * (1 + 0.08 * 5) = 56000. Option B gives A = 40000 * (1 + 0.03)^8 = 50694. Option A is larger. |
| 18 | `ci_annual_final_amount` | `20420,42` | `20420,51` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: A = 16000 * (1.05)^5 = 20420.42 |
| 12 | `ci_interest_earned` | `7224,28` | `7245,93` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: A = 18000 * (1.07)^5 = 25224.28; CI = 7224.28 |
| 8 | `ci_vs_si_identical_period_difference` | `1446,15` | `961,50` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: SI = 6000, A_SI = 21000; CI = 15000 * (1.1)^4 = 21946. |
| 15 | `ci_half_yearly_compounding` | `10976,01` | `10948,55` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: A = 8000 * (1 + 0.04)^8 = 10976.01 |
| 16 | `ci_vs_si_decision_comparison` | `D` | `Option A (Simple Interest)` | `PASS` | Option A: 60000 * (1 + 0.08*6) = 88800. Option B: 60000 * (1.025)^8 = 73116. Option A yields larger. |
| 33 | `ci_annual_final_amount` | `14257,20` | `14257,20` | `PASS` | A = 12000 * (1.09)^2 = 14257.20 |
| 25 | `ci_interest_earned` | `8554,34` | `8547,14` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: A = 14000 * (1.1)^5 = 22554.34; CI = 8554.34 |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **7** (CAPS Notation: 7, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `ci_annual_final_amount (KP=1, seed=18)` | Blind Solver computed '20420,42' vs target ['20420,51'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: 'Calculate the final accumulated amount in Rands if $\\text{R}16000$ is invested for $5$ years at $5\\%$ per annum compounded annually.'. Reasoning: A = 16000 * (1.05)^5 = 20420.42 | Audit the prompt wording, target_answer formula, or grading acceptance for 'ci_annual_final_amount' (seed=18) to resolve the discrepancy between independent answer '20420,42' and target ['20420,51']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `ci_half_yearly_compounding (KP=3, seed=1)` | Blind Solver computed '67586,83' vs target ['67530,53'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: 'Invest $\\text{R}60000$ at $6\\%$ per annum compounded half-yearly for $2$ years. Calculate the final amount in Rands.'. Reasoning: A = 60000 * (1 + 0.03)^4 = 67586.83 | Audit the prompt wording, target_answer formula, or grading acceptance for 'ci_half_yearly_compounding' (seed=1) to resolve the discrepancy between independent answer '67586,83' and target ['67530,53']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `ci_half_yearly_compounding (KP=3, seed=15)` | Blind Solver computed '10976,01' vs target ['10948,55'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: 'Invest $\\text{R}8000$ at $8\\%$ per annum compounded half-yearly for $4$ years. Calculate the final amount in Rands.'. Reasoning: A = 8000 * (1 + 0.04)^8 = 10976.01 | Audit the prompt wording, target_answer formula, or grading acceptance for 'ci_half_yearly_compounding' (seed=15) to resolve the discrepancy between independent answer '10976,01' and target ['10948,55']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `ci_interest_earned (KP=1, seed=1)` | Blind Solver computed '6514,14' vs target ['6497,40'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: 'An amount of $\\text{R}14000$ is invested at $10\\%$ p.a. compounded annually for $4$ years. Calculate the compound interest earned (CI) in Rands.'. Reasoning: A = 14000 * (1.10)^4 = 20514.14; CI = 20514.14 - 14000 = 6514.14 | Audit the prompt wording, target_answer formula, or grading acceptance for 'ci_interest_earned' (seed=1) to resolve the discrepancy between independent answer '6514,14' and target ['6497,40']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `ci_interest_earned (KP=1, seed=12)` | Blind Solver computed '7224,28' vs target ['7245,93'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: 'An amount of $\\text{R}18000$ is invested at $7\\%$ p.a. compounded annually for $5$ years. Calculate the compound interest earned (CI) in Rands.'. Reasoning: A = 18000 * (1.07)^5 = 25224.28; CI = 7224.28 | Audit the prompt wording, target_answer formula, or grading acceptance for 'ci_interest_earned' (seed=12) to resolve the discrepancy between independent answer '7224,28' and target ['7245,93']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `ci_interest_earned (KP=1, seed=25)` | Blind Solver computed '8554,34' vs target ['8547,14'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: 'An amount of $\\text{R}14000$ is invested at $10\\%$ p.a. compounded annually for $5$ years. Calculate the compound interest earned (CI) in Rands.'. Reasoning: A = 14000 * (1.1)^5 = 22554.34; CI = 8554.34 | Audit the prompt wording, target_answer formula, or grading acceptance for 'ci_interest_earned' (seed=25) to resolve the discrepancy between independent answer '8554,34' and target ['8547,14']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `ci_vs_si_identical_period_difference (KP=2, seed=1)` | Blind Solver computed '1042,42' vs target ['884,08'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: 'Compare investing $\\text{R}8000$ for $5$ years at $10\\%$ p.a. using Simple Interest versus Compound Interest (compounded annually). How many more Rands does Compound Interest yield?'. Reasoning: SI = 8000 * 0.10 * 5 = 4000; A_SI = 12000; CI = 8000 * (1.1)^5 - 8000 = 13042.42; Difference = 1042.42 | Audit the prompt wording, target_answer formula, or grading acceptance for 'ci_vs_si_identical_period_difference' (seed=1) to resolve the discrepancy between independent answer '1042,42' and target ['884,08']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `ci_vs_si_identical_period_difference (KP=2, seed=8)` | Blind Solver computed '1446,15' vs target ['961,50'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: 'Compare investing $\\text{R}15000$ for $4$ years at $10\\%$ p.a. using Simple Interest versus Compound Interest (compounded annually). How many more Rands does Compound Interest yield?'. Reasoning: SI = 6000, A_SI = 21000; CI = 15000 * (1.1)^4 = 21946.15; Diff = 946.15... wait let's recompute 15000 * (1.1)^4 = 21946.15, SI = 15000 * 0.4 = 6000 -> 21000. Diff = 946.15 | Audit the prompt wording, target_answer formula, or grading acceptance for 'ci_vs_si_identical_period_difference' (seed=8) to resolve the discrepancy between independent answer '1446,15' and target ['961,50']. |
| **HIGH** | CAPS Examiner | `caps_notation` | `task_id: ci_annual_final_amount prompt_sa_latex` | Thousands separator missing in prompt LaTeX for R8000. | Change '\text{R}8000' to '\text{R}8\,000' in prompt_sa_latex and solution steps. |
| **HIGH** | CAPS Examiner | `caps_notation` | `task_id: ci_annual_final_amount solution_steps_sa_latex` | Thousands separator missing in numbers >= 1000 in solution steps. | Format numbers with thin spaces as thousands separators, e.g., '8\,000' and '8\,988,80'. |
| **HIGH** | CAPS Examiner | `caps_notation` | `task_id: ci_half_yearly_compounding prompt and solutions` | Thousands separators missing in R60000 and R67530,53. | Update to '\text{R}60\,000' and '\text{R}67\,530,53'. |
| **HIGH** | CAPS Examiner | `caps_notation` | `task_id: ci_interest_earned prompt_sa_latex` | Thousands separator missing in R14000. | Change '\text{R}14000' to '\text{R}14\,000'. |
| **HIGH** | CAPS Examiner | `caps_notation` | `task_id: ci_interest_earned solution_steps_sa_latex` | Thousands separators missing in R14000, R20497,40, and R6497,40. | Use '\,': '14\,000', '20\,497,40', '6\,497,40'. |
| **HIGH** | CAPS Examiner | `caps_notation` | `task_id: ci_vs_si_decision_comparison solution and options` | Thousands separators missing in R40000, R56000,00, and R50670,80. | Format all large numbers with space thousands separators according to SA CAPS standards. |
| **HIGH** | CAPS Examiner | `caps_notation` | `task_id: ci_vs_si_identical_period_difference prompt and solutions` | Thousands separators missing in R8000, R12000,00, R12884,08, and R884,08. | Ensure space thousands separators are used across all prompt and solution LaTeX strings. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=1, seeds 18..22` | Duplicate prompt detected within a 5-seed window at KP=1: 'An amount of $\\text{R}11000$ is invested at $7\\%$ p.a. compounded annually for $4$ years. Calculate the compou' | Expand parameter pool or add anti-repeat seed diversity for KP=1 in 'gr9_fin_004' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=2, seeds 18..22` | Duplicate prompt detected within a 5-seed window at KP=2: 'Compare investing $\\text{R}20000$ for $4$ years at $6\\%$ p.a. using Simple Interest versus Compound Interest (' | Expand parameter pool or add anti-repeat seed diversity for KP=2 in 'gr9_fin_004' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=3, seeds 1..5` | Duplicate prompt detected within a 5-seed window at KP=3: 'Which investment yields the larger final amount for $\\text{R}40000$: Option A ($5$ years at $8\\%$ p.a. simple ' | Expand parameter pool or add anti-repeat seed diversity for KP=3 in 'gr9_fin_004' so no identical prompt repeats within 5 consecutive seeds. |
