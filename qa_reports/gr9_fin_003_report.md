# Axiom QA Swarm Report: `gr9_fin_003`

**Title:** Hire Purchase Agreements  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `BLOCK`  
**Audited:** 2026-12-09 14:30  
**Runtime:** 6.40s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **BLOCK** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `33.3%` (4/12) |
| Unique Answer Ratio (200 seeds) | `0.950` (H = 7.54 bits, max share = 1.5%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `8` / `4` / `0` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **48** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **0** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `did_not_subtract_deposit_before_interest` | `PASS` | `hp_four_step_standard` | `2000,00; 18000,00; 28000; 525,00` | Exact expected feedback triggered |
| `used_compound_interest_for_hp` | `PASS` | `hp_four_step_standard` | `2000,00; 18000,00; 26353,8; 525,00` | Exact expected feedback triggered |
| `forgot_deposit_in_total_hp_price` | `PASS` | `hp_total_paid_and_extra_interest` | `749,44; 26980; 7980,00` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.950` | Shannon Entropy: `7.54` bits | Max Single-Answer Share: `1.5%`
- 5-Streak Duplicate Prompt Collisions: **14**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `hp_four_step_standard` | `2000,00; 18000,00; 25200,00; 525,00` | `2000,00; 18000,00; 25200,00; 525,00` | `PASS` | Deposit = 2000; P = 18000; A = 18000 * (1 + 0.1 * 4) = 25200; Monthly = 25200 / 48 = 525 |
| 1 | `hp_rounding_monthly_instalment` | `775,00; 24707,50; 411,79` | `775,00; 24296,25; 404,94` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: Deposit = 775; P = 14725; A = 14725 * (1 + 0.13 * 5) = |
| 1 | `hp_total_paid_and_extra_interest` | `791,67; 30500,00; 10500,00` | `749,44; 27980,00; 7980,00` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: Deposit = 1000; P = 19000; A = 19000 * (1 + 0.14 * 3)  |
| 8 | `hp_four_step_standard` | `1000,00; 9000,00; 14040,00; 292,50` | `1000,00; 9000,00; 14040,00; 292,50` | `PASS` | Deposit = 1000; P = 9000; A = 9000 * (1 + 0.14 * 4) = 14040; Monthly = 14040 / 48 = 292.50 |
| 8 | `hp_rounding_monthly_instalment` | `925,00; 26085,00; 543,44` | `925,00; 25308,00; 527,25` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: Deposit = 925; P = 17575; A = 17575 * (1 + 0.11 * 4) = |
| 8 | `hp_total_paid_and_extra_interest` | `685,00; 35880,00; 15880,00` | `609,17; 32240,00; 12240,00` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: Deposit = 3000; P = 17000; A = 17000 * (1 + 0.18 * 4)  |
| 15 | `hp_four_step_standard` | `700,00; 6300,00; 8190,00; 341,25` | `700,00; 6300,00; 8190,00; 341,25` | `PASS` | Deposit = 700; P = 6300; A = 6300 * (1 + 0.15 * 2) = 8190; Monthly = 8190 / 24 = 341.25 |
| 15 | `hp_rounding_monthly_instalment` | `675,00; 24975,00; 416,25` | `675,00; 23726,25; 395,44` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: Deposit = 675; P = 12825; A = 12825 * (1 + 0.17 * 5) = |
| 15 | `hp_total_paid_and_extra_interest` | `312,00; 12232,00; 4232,00` | `308,00; 11888,00; 3888,00` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: Deposit = 800; P = 7200; Interest = 7200 * 0.18 * 3 =  |
| 22 | `hp_four_step_standard` | `1400,00; 12600,00; 16380,00; 455,00` | `1400,00; 12600,00; 16380,00; 455,00` | `PASS` | Deposit = 1400; P = 12600; A = 12600 * (1 + 0.1 * 3) = 16380; Monthly = 16380 / 36 = 455 |
| 22 | `hp_rounding_monthly_instalment` | `1980,00; 25773,00; 536,94` | `1980,00; 24393,60; 508,20` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: Deposit = 1980; P = 14520; A = 14520 * (1 + 0.17 * 4)  |
| 22 | `hp_total_paid_and_extra_interest` | `212,33; 8608,00; 608,00` | `234,33; 11648,00; 3648,00` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: Deposit = 400; P = 7600; Interest = 7600 * 0.12 * 4 =  |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **1** (CAPS Notation: 1, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `hp_rounding_monthly_instalment (KP=2, seed=1)` | Blind Solver computed '775,00; 24707,50; 411,79' vs target ['775,00', '24296,25', '404,94'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: 'A television has a cash price of $\\text{R}15500$. A buyer signs a Hire Purchase agreement requiring a $5\\%$ deposit, with the remaining balance paid over $5$ years at $13\\%$ p.a. simple interest. Calculate in Rands (rounded to two decimal places): (a) the deposit, (b) the final loan amount ($A$), and (c) the monthly instalment.'. Reasoning: Deposit = 775; P = 14725; A = 14725 * (1 + 0.13 * 5) = 24707.5; Monthly = 24707.50 / 60 = 411.7916... | Audit the prompt wording, target_answer formula, or grading acceptance for 'hp_rounding_monthly_instalment' (seed=1) to resolve the discrepancy between independent answer '775,00; 24707,50; 411,79' and target ['775,00', '24296,25', '404,94']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `hp_rounding_monthly_instalment (KP=2, seed=15)` | Blind Solver computed '675,00; 24975,00; 416,25' vs target ['675,00', '23726,25', '395,44'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: 'A television has a cash price of $\\text{R}13500$. A buyer signs a Hire Purchase agreement requiring a $5\\%$ deposit, with the remaining balance paid over $5$ years at $17\\%$ p.a. simple interest. Calculate in Rands (rounded to two decimal places): (a) the deposit, (b) the final loan amount ($A$), and (c) the monthly instalment.'. Reasoning: Deposit = 675; P = 12825; A = 12825 * (1 + 0.17 * 5) = 24975; Monthly = 24975 / 60 = 416.25 | Audit the prompt wording, target_answer formula, or grading acceptance for 'hp_rounding_monthly_instalment' (seed=15) to resolve the discrepancy between independent answer '675,00; 24975,00; 416,25' and target ['675,00', '23726,25', '395,44']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `hp_rounding_monthly_instalment (KP=2, seed=22)` | Blind Solver computed '1980,00; 25773,00; 536,94' vs target ['1980,00', '24393,60', '508,20'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: 'A television has a cash price of $\\text{R}16500$. A buyer signs a Hire Purchase agreement requiring a $12\\%$ deposit, with the remaining balance paid over $4$ years at $17\\%$ p.a. simple interest. Calculate in Rands (rounded to two decimal places): (a) the deposit, (b) the final loan amount ($A$), and (c) the monthly instalment.'. Reasoning: Deposit = 1980; P = 14520; A = 14520 * (1 + 0.17 * 4) = 24393? Let's check: 14520 * 0.17 * 4 = 98736/10 = 9873.6. A = 14520 + 9873.6 = 24393.6. Monthly = 24393.6 / 48 = 508.20. | Audit the prompt wording, target_answer formula, or grading acceptance for 'hp_rounding_monthly_instalment' (seed=22) to resolve the discrepancy between independent answer '1980,00; 25773,00; 536,94' and target ['1980,00', '24393,60', '508,20']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `hp_rounding_monthly_instalment (KP=2, seed=8)` | Blind Solver computed '925,00; 26085,00; 543,44' vs target ['925,00', '25308,00', '527,25'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: 'A television has a cash price of $\\text{R}18500$. A buyer signs a Hire Purchase agreement requiring a $5\\%$ deposit, with the remaining balance paid over $4$ years at $11\\%$ p.a. simple interest. Calculate in Rands (rounded to two decimal places): (a) the deposit, (b) the final loan amount ($A$), and (c) the monthly instalment.'. Reasoning: Deposit = 925; P = 17575; A = 17575 * (1 + 0.11 * 4) = 26085; Monthly = 26085 / 48 = 543.4375 | Audit the prompt wording, target_answer formula, or grading acceptance for 'hp_rounding_monthly_instalment' (seed=8) to resolve the discrepancy between independent answer '925,00; 26085,00; 543,44' and target ['925,00', '25308,00', '527,25']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `hp_total_paid_and_extra_interest (KP=3, seed=1)` | Blind Solver computed '791,67; 30500,00; 10500,00' vs target ['749,44', '27980,00', '7980,00'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: 'A laptop with a cash price of $\\text{R}20000$ is bought on Hire Purchase with a $5\\%$ deposit and the balance financed over $3$ years at $14\\%$ p.a. simple interest. Calculate in Rands: (a) the monthly instalment, (b) the total HP price paid (including the deposit), and (c) the extra interest paid above the cash price.'. Reasoning: Deposit = 1000; P = 19000; A = 19000 * (1 + 0.14 * 3) = 26980; Total = 27980; wait, recompute: A = 19000 * 1.42 = 26980 + 1000 = 27980? Let's check: 26980 / 36 = 749.44. Let's re-verify exact numbers: 19000 * 0.14 * 3 = 7980. A = 26980. Total paid = 26980 + 1000 = 27980. Monthly = 26980 / 36 = 749.44. Extra interest = 7980. Let's use computed values: 749,44; 27980,00; 7980,00 | Audit the prompt wording, target_answer formula, or grading acceptance for 'hp_total_paid_and_extra_interest' (seed=1) to resolve the discrepancy between independent answer '791,67; 30500,00; 10500,00' and target ['749,44', '27980,00', '7980,00']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `hp_total_paid_and_extra_interest (KP=3, seed=15)` | Blind Solver computed '312,00; 12232,00; 4232,00' vs target ['308,00', '11888,00', '3888,00'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: 'A laptop with a cash price of $\\text{R}8000$ is bought on Hire Purchase with a $10\\%$ deposit and the balance financed over $3$ years at $18\\%$ p.a. simple interest. Calculate in Rands: (a) the monthly instalment, (b) the total HP price paid (including the deposit), and (c) the extra interest paid above the cash price.'. Reasoning: Deposit = 800; P = 7200; Interest = 7200 * 0.18 * 3 = 3888; A = 11088; Total = 11888; Monthly = 11088 / 36 = 308.00. Wait, 7200 * 0.18 * 3 = 3888. A = 11088. Total = 11888. Monthly = 308. Extra = 3888. | Audit the prompt wording, target_answer formula, or grading acceptance for 'hp_total_paid_and_extra_interest' (seed=15) to resolve the discrepancy between independent answer '312,00; 12232,00; 4232,00' and target ['308,00', '11888,00', '3888,00']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `hp_total_paid_and_extra_interest (KP=3, seed=22)` | Blind Solver computed '212,33; 8608,00; 608,00' vs target ['234,33', '11648,00', '3648,00'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: 'A laptop with a cash price of $\\text{R}8000$ is bought on Hire Purchase with a $5\\%$ deposit and the balance financed over $4$ years at $12\\%$ p.a. simple interest. Calculate in Rands: (a) the monthly instalment, (b) the total HP price paid (including the deposit), and (c) the extra interest paid above the cash price.'. Reasoning: Deposit = 400; P = 7600; Interest = 7600 * 0.12 * 4 = 3648; A = 11248? Wait, 7600 * 0.12 * 4 = 3648 is incorrect: 7600 * 0.48 = 3648. A = 11248? Let's re-verify: 8000 - 400 = 7600. 7600 * 0.12 * 4 = 3648. A = 11248. Monthly = 11248 / 48 = 234.33. Total = 11648. Extra = 3648. | Audit the prompt wording, target_answer formula, or grading acceptance for 'hp_total_paid_and_extra_interest' (seed=22) to resolve the discrepancy between independent answer '212,33; 8608,00; 608,00' and target ['234,33', '11648,00', '3648,00']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `hp_total_paid_and_extra_interest (KP=3, seed=8)` | Blind Solver computed '685,00; 35880,00; 15880,00' vs target ['609,17', '32240,00', '12240,00'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: 'A laptop with a cash price of $\\text{R}20000$ is bought on Hire Purchase with a $15\\%$ deposit and the balance financed over $4$ years at $18\\%$ p.a. simple interest. Calculate in Rands: (a) the monthly instalment, (b) the total HP price paid (including the deposit), and (c) the extra interest paid above the cash price.'. Reasoning: Deposit = 3000; P = 17000; A = 17000 * (1 + 0.18 * 4) = 29240; Total = 32240? Wait, 17000 * 0.18 * 4 = 12240; A = 29240; Total = 32240. Monthly = 29240 / 48 = 609.17. Extra = 12240. Let's check prompt numbers. Deposit 15% of 20000 = 3000. P = 17000. Interest = 17000*0.18*4 = 12240. A = 29240. Monthly = 29240/48 = 609.17. Total = 32240. Extra = 12240. | Audit the prompt wording, target_answer formula, or grading acceptance for 'hp_total_paid_and_extra_interest' (seed=8) to resolve the discrepancy between independent answer '685,00; 35880,00; 15880,00' and target ['609,17', '32240,00', '12240,00']. |
| **HIGH** | CAPS Examiner | `caps_notation` | `lesson.md Worked Example 1 & Task prompts` | Thousands separators in numbers like R15,000 and R20000 should use thin spaces (R15 000 / R20 000) rather than commas or no spaces per SA CAPS convention. | Replace R15,000 and R20000 with R15\,000 and R20\,000 or R15 000 and R20 000 across lesson.md and task prompts. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=1, seeds 5..9` | Duplicate prompt detected within a 5-seed window at KP=1: 'A customer buys a lounge suite with a cash price of $\\text{R}9000$ on a Hire Purchase agreement. She pays a $1' | Expand parameter pool or add anti-repeat seed diversity for KP=1 in 'gr9_fin_003' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=3, seeds 7..11` | Duplicate prompt detected within a 5-seed window at KP=3: 'A laptop with a cash price of $\\text{R}19000$ is bought on Hire Purchase with a $15\\%$ deposit and the balance' | Expand parameter pool or add anti-repeat seed diversity for KP=3 in 'gr9_fin_003' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=4, seeds 45..49` | Duplicate prompt detected within a 5-seed window at KP=4: 'A laptop with a cash price of $\\text{R}9000$ is bought on Hire Purchase with a $15\\%$ deposit and the balance ' | Expand parameter pool or add anti-repeat seed diversity for KP=4 in 'gr9_fin_003' so no identical prompt repeats within 5 consecutive seeds. |
