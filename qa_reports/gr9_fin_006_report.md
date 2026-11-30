# Axiom QA Swarm Report: `gr9_fin_006`

**Title:** Inflation, Budgets and Combined Financial Scenarios  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `BLOCK`  
**Runtime:** 11.08s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **BLOCK** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `41.7%` (5/12) |
| Unique Answer Ratio (200 seeds) | `0.950` (H = 7.54 bits, max share = 1.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `7` / `4` / `3` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **44** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **0** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `used_simple_interest_for_inflation` | `PASS` | `fin_inflation_compound_projection` | `23,43; 8,26` | Exact expected feedback triggered |
| `added_discount_and_vat_percentages_linearly` | `PASS` | `fin_combined_fx_discount_vat_hp` | `10175,00; 10683,75; 381,75` | Exact expected feedback triggered |
| `swapped_surplus_and_deficit_label` | `PASS` | `fin_budget_income_expenses_surplus` | `25500,00; 14400,00; 11100,00; Deficit` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.950` | Shannon Entropy: `7.54` bits | Max Single-Answer Share: `1.0%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **2**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `fin_budget_income_expenses_surplus` | `25500,00; 14400,00; 11100,00; Surplus` | `25500,00; 14400,00; 11100,00; Surplus` | `PASS` | Income: 22500+3000=25500. Expenses: 5500+5250+1750+1900=14400. Difference: 11100 (Surplus). |
| 1 | `fin_inflation_compound_projection` | `24,76; 8,26` | `24,76; 8,26` | `PASS` | Future value = 16.50 * (1 + 0.07)^6 = 24.76; Increase = 24.76 - 16.50 = 8.26. |
| 1 | `fin_combined_fx_discount_vat_hp` | `10175,00; 10531,13; 317,67` | `10175,00; 10531,12; 381,75` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: USD550 * 18.50 = 10175. Discounted & VAT: 10175 * 0.9  |
| 8 | `fin_budget_income_expenses_surplus` | `20500,00; 15350,00; 5150,00; Surplus` | `20500,00; 15350,00; 5150,00; Surplus` | `PASS` | Income: 20500. Expenses: 15350. Difference: 5150 (Surplus). |
| 8 | `fin_inflation_compound_projection` | `80,24; 13,74` | `80,33; 13,83` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: Future cost = 66.50 * (1.065)^3 = 80.24. Increase = 13 |
| 8 | `fin_combined_fx_discount_vat_hp` | `6580,00; 6427,05; 250,65` | `6580,00; 6431,95; 282,47` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: USD350 * 18.80 = 6580. Price with discount and VAT = 6 |
| 15 | `fin_budget_income_expenses_surplus` | `16500,00; 15350,00; 1150,00; Surplus` | `16500,00; 15350,00; 1150,00; Surplus` | `PASS` | Income: 16500. Expenses: 15350. Difference: 1150 (Surplus). |
| 15 | `fin_inflation_compound_projection` | `108,21; 29,21` | `108,24; 29,24` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: Future cost = 79.00 * (1.065)^5 = 108.21. Increase = 2 |
| 15 | `fin_combined_fx_discount_vat_hp` | `6580,00; 6807,45; 265,49` | `6580,00; 6810,30; 290,57` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: USD350 * 18.80 = 6580. Price = 6580 * 0.9 * 1.15 = 680 |
| 22 | `fin_budget_income_expenses_surplus` | `21000,00; 13300,00; 7700,00; Surplus` | `21000,00; 13300,00; 7700,00; Surplus` | `PASS` | Income: 21000. Expenses: 13300. Difference: 7700 (Surplus). |
| 22 | `fin_inflation_compound_projection` | `111,54; 30,04` | `111,66; 30,16` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: Future cost = 81.50 * (1.065)^5 = 111.54. Increase = 3 |
| 22 | `fin_combined_fx_discount_vat_hp` | `11830,00; 12244,05; 367,32` | `11830,00; 12244,05; 416,30` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: USD650 * 18.20 = 11830. Price = 11830 * 0.9 * 1.15 = 1 |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **5** (CAPS Notation: 4, Depth & Scaffolding: 0, Distractors & Solutions: 1)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `fin_combined_fx_discount_vat_hp (KP=3, seed=1)` | Blind Solver computed '10175,00; 10531,13; 317,67' vs target ['10175,00', '10531,12', '381,75'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: 'A tablet costs $\\text{USD}\\,550$ before discount and VAT, at an exchange rate of $\\text{USD}\\,1 = \\text{R}18,50$. A buyer receives a $10\\%$ discount and then pays $15\\%$ VAT. (a) Convert $\\text{USD}\\,550$ to Rands. (b) Calculate the discounted Rand cash price including $15\\%$ VAT. (c) If the buyer pays a $10\\%$ deposit on this VAT-inclusive cash price and finances the balance over $3$ years at $15\\%$ p.a. simple interest, calculate the monthly instalment in Rands.'. Reasoning: USD550 * 18.50 = 10175. Discounted & VAT: 10175 * 0.9 * 1.15 = 10531.125. Loan: 90% of 10531.125 = 9478.0125, SI over 3 yrs @ 15% = 13743.118, /36 = 317.67. | Audit the prompt wording, target_answer formula, or grading acceptance for 'fin_combined_fx_discount_vat_hp' (seed=1) to resolve the discrepancy between independent answer '10175,00; 10531,13; 317,67' and target ['10175,00', '10531,12', '381,75']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `fin_combined_fx_discount_vat_hp (KP=3, seed=15)` | Blind Solver computed '6580,00; 6807,45; 265,49' vs target ['6580,00', '6810,30', '290,57'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: 'A tablet costs $\\text{USD}\\,350$ before discount and VAT, at an exchange rate of $\\text{USD}\\,1 = \\text{R}18,80$. A buyer receives a $10\\%$ discount and then pays $15\\%$ VAT. (a) Convert $\\text{USD}\\,350$ to Rands. (b) Calculate the discounted Rand cash price including $15\\%$ VAT. (c) If the buyer pays a $20\\%$ deposit on this VAT-inclusive cash price and finances the balance over $2$ years at $14\\%$ p.a. simple interest, calculate the monthly instalment in Rands.'. Reasoning: USD350 * 18.80 = 6580. Price = 6580 * 0.9 * 1.15 = 6807.45. Balance after 20% deposit over 2 yrs at 14% gives monthly payment = 265,49. | Audit the prompt wording, target_answer formula, or grading acceptance for 'fin_combined_fx_discount_vat_hp' (seed=15) to resolve the discrepancy between independent answer '6580,00; 6807,45; 265,49' and target ['6580,00', '6810,30', '290,57']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `fin_combined_fx_discount_vat_hp (KP=3, seed=22)` | Blind Solver computed '11830,00; 12244,05; 367,32' vs target ['11830,00', '12244,05', '416,30'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: 'A tablet costs $\\text{USD}\\,650$ before discount and VAT, at an exchange rate of $\\text{USD}\\,1 = \\text{R}18,20$. A buyer receives a $10\\%$ discount and then pays $15\\%$ VAT. (a) Convert $\\text{USD}\\,650$ to Rands. (b) Calculate the discounted Rand cash price including $15\\%$ VAT. (c) If the buyer pays a $10\\%$ deposit on this VAT-inclusive cash price and finances the balance over $3$ years at $12\\%$ p.a. simple interest, calculate the monthly instalment in Rands.'. Reasoning: USD650 * 18.20 = 11830. Price = 11830 * 0.9 * 1.15 = 12244.05. Balance after 10% deposit over 3 yrs at 12% gives monthly payment = 367,32. | Audit the prompt wording, target_answer formula, or grading acceptance for 'fin_combined_fx_discount_vat_hp' (seed=22) to resolve the discrepancy between independent answer '11830,00; 12244,05; 367,32' and target ['11830,00', '12244,05', '416,30']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `fin_combined_fx_discount_vat_hp (KP=3, seed=8)` | Blind Solver computed '6580,00; 6427,05; 250,65' vs target ['6580,00', '6431,95', '282,47'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: 'A tablet costs $\\text{USD}\\,350$ before discount and VAT, at an exchange rate of $\\text{USD}\\,1 = \\text{R}18,80$. A buyer receives a $15\\%$ discount and then pays $15\\%$ VAT. (a) Convert $\\text{USD}\\,350$ to Rands. (b) Calculate the discounted Rand cash price including $15\\%$ VAT. (c) If the buyer pays a $15\\%$ deposit on this VAT-inclusive cash price and finances the balance over $2$ years at $12\\%$ p.a. simple interest, calculate the monthly instalment in Rands.'. Reasoning: USD350 * 18.80 = 6580. Price with discount and VAT = 6580 * 0.85 * 1.15 = 6427.05. Deposit = 15%, Balance = 85%, SI over 2 yrs at 12%, monthly instalment = 250,65. | Audit the prompt wording, target_answer formula, or grading acceptance for 'fin_combined_fx_discount_vat_hp' (seed=8) to resolve the discrepancy between independent answer '6580,00; 6427,05; 250,65' and target ['6580,00', '6431,95', '282,47']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `fin_inflation_compound_projection (KP=2, seed=15)` | Blind Solver computed '108,21; 29,21' vs target ['108,24', '29,24'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: "A basket of groceries currently costs $\\text{R}79,00$. Assuming an average annual inflation rate of $6,5\\%$ p.a.: (a) Calculate what the same basket will cost in $5$ years' time (in Rands, rounded to two decimal places). (b) By how many Rands will the price have increased?". Reasoning: Future cost = 79.00 * (1.065)^5 = 108.21. Increase = 29.21. | Audit the prompt wording, target_answer formula, or grading acceptance for 'fin_inflation_compound_projection' (seed=15) to resolve the discrepancy between independent answer '108,21; 29,21' and target ['108,24', '29,24']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `fin_inflation_compound_projection (KP=2, seed=22)` | Blind Solver computed '111,54; 30,04' vs target ['111,66', '30,16'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: "A basket of groceries currently costs $\\text{R}81,50$. Assuming an average annual inflation rate of $6,5\\%$ p.a.: (a) Calculate what the same basket will cost in $5$ years' time (in Rands, rounded to two decimal places). (b) By how many Rands will the price have increased?". Reasoning: Future cost = 81.50 * (1.065)^5 = 111.54. Increase = 30.04. | Audit the prompt wording, target_answer formula, or grading acceptance for 'fin_inflation_compound_projection' (seed=22) to resolve the discrepancy between independent answer '111,54; 30,04' and target ['111,66', '30,16']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `fin_inflation_compound_projection (KP=2, seed=8)` | Blind Solver computed '80,24; 13,74' vs target ['80,33', '13,83'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: "A basket of groceries currently costs $\\text{R}66,50$. Assuming an average annual inflation rate of $6,5\\%$ p.a.: (a) Calculate what the same basket will cost in $3$ years' time (in Rands, rounded to two decimal places). (b) By how many Rands will the price have increased?". Reasoning: Future cost = 66.50 * (1.065)^3 = 80.24. Increase = 13.74. | Audit the prompt wording, target_answer formula, or grading acceptance for 'fin_inflation_compound_projection' (seed=8) to resolve the discrepancy between independent answer '80,24; 13,74' and target ['80,33', '13,83']. |
| **HIGH** | CAPS Examiner | `caps_notation` | `fin_budget_income_expenses_surplus (prompt_sa_latex)` | Missing space thousands separator in large integer literals (e.g., 22500 instead of 22 500 or 22\ 500). | Update prompt and canonical values to use space thousands separators in accordance with SA CAPS standards: \text{R}22\ 500, \text{R}3\ 000, \text{R}5\ 500, \text{R}5\ 250, \text{R}1\ 750, \text{R}1\ 900, 25\ 500, 14\ 400, 11\ 100. |
| **HIGH** | CAPS Examiner | `caps_notation` | `fin_budget_income_expenses_surplus (solution_steps_sa_latex & mc_options)` | Missing space thousands separators in solution steps and MCQ options. | Insert space thousands separators for all numbers >= 1 000 in solution steps and MCQ options, e.g., 25 500,00 and 14 400,00. |
| **HIGH** | CAPS Examiner | `caps_notation` | `fin_combined_fx_discount_vat_hp (prompt_sa_latex, canonical_expr_strings, solution_steps_sa_latex)` | Missing space thousands separators in currency values >= 1 000 (e.g. 10175,00, 10531,12) and missing decimal commas in USD notation. | Format all currency values with space thousands separators and decimal commas: \text{R}10\ 175,00, \text{R}10\ 531,12, \text{R}381,75. |
| **HIGH** | CAPS Examiner | `caps_notation` | `fin_inflation_compound_projection (prompt_sa_latex)` | Using decimal point instead of decimal comma in LaTeX expression {16.50}. | Change \text{R}16,50 to use the decimal comma: \text{R}16{,}%50 or \text{R}16{,}50. |
| **MEDIUM** | CAPS Examiner | `step_gap` | `fin_combined_fx_discount_vat_hp (solution_steps_sa_latex)` | Solution step 5 lumps multiple distinct arithmetic calculations (deposit calculation, principal subtraction, simple interest formula, and division by 36) into a single descriptive sentence rather than showing the explicit equation steps. | Expand solution step 5 into explicit algebraic equations showing deposit = \text{R}1\ 053,11, $P = \text{R}9\ 478,01$, $A = 9\ 478,01(1 + (0,15)(3))$, and monthly instalment = \frac{13\ 743,11}{36} = \text{R}381,75. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `fin_combined_fx_discount_vat_hp solution step 3 (e.g. seed=1)` | Solution step is 98 chars (> 95 mobile width limit): (b) $\text{Cash Price (incl. VAT)} = 10175,00 \times \left(1 - \dfrac{10}{100}\right) \times 1,15$ | Break solution step 3 in 'fin_combined_fx_discount_vat_hp' into shorter mobile-friendly lines (<= 95 characters each) in blueprints/gr9_fin_006/spec.json. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `fin_combined_fx_discount_vat_hp solution step 5 (e.g. seed=1)` | Solution step is 114 chars (> 95 mobile width limit): (c) Calculate the deposit, subtract from $\text{R}10531,12$ to get $P$, apply $A = P(1 + in)$, and d... | Break solution step 5 in 'fin_combined_fx_discount_vat_hp' into shorter mobile-friendly lines (<= 95 characters each) in blueprints/gr9_fin_006/spec.json. |
