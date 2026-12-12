# Axiom QA Swarm Report: `gr9_fin_006`

**Title:** Inflation, Budgets and Combined Financial Scenarios  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `BLOCK`  
**Audited:** 2026-12-09 14:32  
**Runtime:** 74.62s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **BLOCK** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `41.7%` (5/12) |
| Unique Answer Ratio (200 seeds) | `0.950` (H = 7.54 bits, max share = 1.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `7` / `3` / `2` / `0` |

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
| 1 | `fin_budget_income_expenses_surplus` | `25500,00; 14400,00; 11100,00; Surplus` | `25500,00; 14400,00; 11100,00; Surplus` | `PASS` | Income: 22500 + 3000 = 25500. Expenses: 5500 + 5250 + 1750 + 1900 = 14400. Difference: 11100 (Surplus). |
| 1 | `fin_inflation_compound_projection` | `24,75; 8,25` | `24,76; 8,26` | `PASS` | A = 16.50 * (1.07)^6 = 24.75; increase = 24.75 - 16.50 = 8.25. |
| 1 | `fin_combined_fx_discount_vat_hp` | `10175,00; 10529,13; 317,45` | `10175,00; 10531,12; 381,75` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: (a) 550 * 18.50 = 10175.00. (b) 10175 * 0.9 * 1.15 = 1 |
| 8 | `fin_budget_income_expenses_surplus` | `20500,00; 15350,00; 5150,00; Surplus` | `20500,00; 15350,00; 5150,00; Surplus` | `PASS` | Income: 19500 + 1000 = 20500. Expenses: 7000 + 3750 + 2500 + 2100 = 15350. Difference: 5150 (Surplus). |
| 8 | `fin_inflation_compound_projection` | `80,24; 13,74` | `80,33; 13,83` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: A = 66.50 * (1.065)^3 = 80.242 -> 80,24; increase = 80 |
| 8 | `fin_combined_fx_discount_vat_hp` | `6580,00; 6425,50; 250,59` | `6580,00; 6431,95; 282,47` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: (a) 350 * 18.80 = 6580. (b) 6580 * 0.85 * 1.15 = 6425. |
| 15 | `fin_budget_income_expenses_surplus` | `16500,00; 15350,00; 1150,00; Surplus` | `16500,00; 15350,00; 1150,00; Surplus` | `PASS` | Income: 14500 + 2000 = 16500. Expenses: 7000 + 4500 + 2250 + 1600 = 15350. Difference: 1150 (Surplus). |
| 15 | `fin_inflation_compound_projection` | `108,12; 29,12` | `108,24; 29,24` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: A = 79.00 * (1.065)^5 = 108.12; increase = 108.12 - 79 |
| 15 | `fin_combined_fx_discount_vat_hp` | `6580,00; 6806,35; 260,24` | `6580,00; 6810,30; 290,57` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: (a) 350 * 18.80 = 6580.00. (b) 6580 * 0.9 * 1.15 = 680 |
| 22 | `fin_budget_income_expenses_surplus` | `21000,00; 13300,00; 7700,00; Surplus` | `21000,00; 13300,00; 7700,00; Surplus` | `PASS` | Income: 17500 + 3500 = 21000. Expenses: 5750 + 4000 + 2250 + 1300 = 13300. Difference: 7700 (Surplus). |
| 22 | `fin_inflation_compound_projection` | `111,54; 30,04` | `111,66; 30,16` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: A = 81.50 * (1.065)^5 = 111.54; increase = 111.54 - 81 |
| 22 | `fin_combined_fx_discount_vat_hp` | `11830,00; 12244,05; 367,32` | `11830,00; 12244,05; 416,30` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: (a) 650 * 18.20 = 11830.00. (b) 11830 * 0.9 * 1.15 = 1 |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **3** (CAPS Notation: 3, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `fin_combined_fx_discount_vat_hp (KP=3, seed=1)` | Blind Solver computed '10175,00; 10529,13; 317,45' vs target ['10175,00', '10531,12', '381,75'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: 'A tablet costs $\\text{USD}\\,550$ before discount and VAT, at an exchange rate of $\\text{USD}\\,1 = \\text{R}18,50$. A buyer receives a $10\\%$ discount and then pays $15\\%$ VAT. (a) Convert $\\text{USD}\\,550$ to Rands. (b) Calculate the discounted Rand cash price including $15\\%$ VAT. (c) If the buyer pays a $10\\%$ deposit on this VAT-inclusive cash price and finances the balance over $3$ years at $15\\%$ p.a. simple interest, calculate the monthly instalment in Rands.'. Reasoning: (a) 550 * 18.50 = 10175.00. (b) 10175 * 0.9 * 1.15 = 10529.12625 -> 10529,13. (c) Balance = 9476.2136; Interest = 9476.2136 * 0.15 * 3 = 4264.2961; Total = 13740.51; Monthly = 381,68... Wait: 10529.12625 * 0.9 = 9476.2136; plus 3 years @ 15% simple on balance: balance = 9476.2136, total repayment = 9476.2136 * (1 + 0.15*3) = 13740.51; 36 months = 381,68. Let's re-verify exact values. | Audit the prompt wording, target_answer formula, or grading acceptance for 'fin_combined_fx_discount_vat_hp' (seed=1) to resolve the discrepancy between independent answer '10175,00; 10529,13; 317,45' and target ['10175,00', '10531,12', '381,75']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `fin_combined_fx_discount_vat_hp (KP=3, seed=15)` | Blind Solver computed '6580,00; 6806,35; 260,24' vs target ['6580,00', '6810,30', '290,57'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: 'A tablet costs $\\text{USD}\\,350$ before discount and VAT, at an exchange rate of $\\text{USD}\\,1 = \\text{R}18,80$. A buyer receives a $10\\%$ discount and then pays $15\\%$ VAT. (a) Convert $\\text{USD}\\,350$ to Rands. (b) Calculate the discounted Rand cash price including $15\\%$ VAT. (c) If the buyer pays a $20\\%$ deposit on this VAT-inclusive cash price and finances the balance over $2$ years at $14\\%$ p.a. simple interest, calculate the monthly instalment in Rands.'. Reasoning: (a) 350 * 18.80 = 6580.00. (b) 6580 * 0.9 * 1.15 = 6806.35. (c) Deposit 20% leaves 80% = 5445.08; interest over 2 yrs at 14% = 5445.08 * 0.28 = 1524.62; total = 6969.70; monthly = 290,40. | Audit the prompt wording, target_answer formula, or grading acceptance for 'fin_combined_fx_discount_vat_hp' (seed=15) to resolve the discrepancy between independent answer '6580,00; 6806,35; 260,24' and target ['6580,00', '6810,30', '290,57']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `fin_combined_fx_discount_vat_hp (KP=3, seed=22)` | Blind Solver computed '11830,00; 12244,05; 367,32' vs target ['11830,00', '12244,05', '416,30'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: 'A tablet costs $\\text{USD}\\,650$ before discount and VAT, at an exchange rate of $\\text{USD}\\,1 = \\text{R}18,20$. A buyer receives a $10\\%$ discount and then pays $15\\%$ VAT. (a) Convert $\\text{USD}\\,650$ to Rands. (b) Calculate the discounted Rand cash price including $15\\%$ VAT. (c) If the buyer pays a $10\\%$ deposit on this VAT-inclusive cash price and finances the balance over $3$ years at $12\\%$ p.a. simple interest, calculate the monthly instalment in Rands.'. Reasoning: (a) 650 * 18.20 = 11830.00. (b) 11830 * 0.9 * 1.15 = 12244.05. (c) Deposit 10% leaves 90% = 11019.645; interest over 3 yrs at 12% = 11019.645 * 0.36 = 3967.07; total = 14986.72; monthly over 36 months = 416,30. | Audit the prompt wording, target_answer formula, or grading acceptance for 'fin_combined_fx_discount_vat_hp' (seed=22) to resolve the discrepancy between independent answer '11830,00; 12244,05; 367,32' and target ['11830,00', '12244,05', '416,30']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `fin_combined_fx_discount_vat_hp (KP=3, seed=8)` | Blind Solver computed '6580,00; 6425,50; 250,59' vs target ['6580,00', '6431,95', '282,47'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: 'A tablet costs $\\text{USD}\\,350$ before discount and VAT, at an exchange rate of $\\text{USD}\\,1 = \\text{R}18,80$. A buyer receives a $15\\%$ discount and then pays $15\\%$ VAT. (a) Convert $\\text{USD}\\,350$ to Rands. (b) Calculate the discounted Rand cash price including $15\\%$ VAT. (c) If the buyer pays a $15\\%$ deposit on this VAT-inclusive cash price and finances the balance over $2$ years at $12\\%$ p.a. simple interest, calculate the monthly instalment in Rands.'. Reasoning: (a) 350 * 18.80 = 6580. (b) 6580 * 0.85 * 1.15 = 6425.50. (c) Deposit 15% leaves 85% = 5461.675; interest over 2 yrs at 12% = 5461.675 * 0.24 = 1310.802; total = 6772.477; monthly over 24 months = 282,19. | Audit the prompt wording, target_answer formula, or grading acceptance for 'fin_combined_fx_discount_vat_hp' (seed=8) to resolve the discrepancy between independent answer '6580,00; 6425,50; 250,59' and target ['6580,00', '6431,95', '282,47']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `fin_inflation_compound_projection (KP=2, seed=15)` | Blind Solver computed '108,12; 29,12' vs target ['108,24', '29,24'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: "A basket of groceries currently costs $\\text{R}79,00$. Assuming an average annual inflation rate of $6,5\\%$ p.a.: (a) Calculate what the same basket will cost in $5$ years' time (in Rands, rounded to two decimal places). (b) By how many Rands will the price have increased?". Reasoning: A = 79.00 * (1.065)^5 = 108.12; increase = 108.12 - 79.00 = 29,12. | Audit the prompt wording, target_answer formula, or grading acceptance for 'fin_inflation_compound_projection' (seed=15) to resolve the discrepancy between independent answer '108,12; 29,12' and target ['108,24', '29,24']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `fin_inflation_compound_projection (KP=2, seed=22)` | Blind Solver computed '111,54; 30,04' vs target ['111,66', '30,16'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: "A basket of groceries currently costs $\\text{R}81,50$. Assuming an average annual inflation rate of $6,5\\%$ p.a.: (a) Calculate what the same basket will cost in $5$ years' time (in Rands, rounded to two decimal places). (b) By how many Rands will the price have increased?". Reasoning: A = 81.50 * (1.065)^5 = 111.54; increase = 111.54 - 81.50 = 30,04. | Audit the prompt wording, target_answer formula, or grading acceptance for 'fin_inflation_compound_projection' (seed=22) to resolve the discrepancy between independent answer '111,54; 30,04' and target ['111,66', '30,16']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `fin_inflation_compound_projection (KP=2, seed=8)` | Blind Solver computed '80,24; 13,74' vs target ['80,33', '13,83'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: "A basket of groceries currently costs $\\text{R}66,50$. Assuming an average annual inflation rate of $6,5\\%$ p.a.: (a) Calculate what the same basket will cost in $3$ years' time (in Rands, rounded to two decimal places). (b) By how many Rands will the price have increased?". Reasoning: A = 66.50 * (1.065)^3 = 80.242 -> 80,24; increase = 80.24 - 66.50 = 13,74. | Audit the prompt wording, target_answer formula, or grading acceptance for 'fin_inflation_compound_projection' (seed=8) to resolve the discrepancy between independent answer '80,24; 13,74' and target ['80,33', '13,83']. |
| **HIGH** | CAPS Examiner | `caps_notation` | `Task Sample fin_budget_income_expenses_surplus` | Missing space thousands separators in prompt and canonical values (e.g. 22500, 25500, 14400, 11100). | Ensure numbers with four or more digits use space thousands separators in both SA LaTeX prose and values, such as \text{R}22\ 500, \text{R}25\ 500, \text{R}14\ 400, and \text{R}11\ 100. |
| **HIGH** | CAPS Examiner | `caps_notation` | `Task Sample fin_combined_fx_discount_vat_hp` | Prompt uses unspaced thousands and missing space in USD amounts. | Use \text{USD}\ 550 and \text{R}10\ 175{,}00 with proper space thousands separators and decimal commas. |
| **HIGH** | CAPS Examiner | `caps_notation` | `Task Sample fin_inflation_compound_projection` | Solution step combines equals signs on multiple lines or lacks comma decimal formatting in prose. | Verify that all solution steps strictly adhere to one equals sign per line and use comma for decimals in LaTeX when necessary. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `fin_combined_fx_discount_vat_hp solution step 3 (e.g. seed=1)` | Solution step is 98 chars (> 95 mobile width limit): (b) $\text{Cash Price (incl. VAT)} = 10175,00 \times \left(1 - \dfrac{10}{100}\right) \times 1,15$ | Break solution step 3 in 'fin_combined_fx_discount_vat_hp' into shorter mobile-friendly lines (<= 95 characters each) in blueprints/gr9_fin_006/spec.json. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `fin_combined_fx_discount_vat_hp solution step 5 (e.g. seed=1)` | Solution step is 114 chars (> 95 mobile width limit): (c) Calculate the deposit, subtract from $\text{R}10531,12$ to get $P$, apply $A = P(1 + in)$, and d... | Break solution step 5 in 'fin_combined_fx_discount_vat_hp' into shorter mobile-friendly lines (<= 95 characters each) in blueprints/gr9_fin_006/spec.json. |
