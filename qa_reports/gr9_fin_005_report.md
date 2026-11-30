# Axiom QA Swarm Report: `gr9_fin_005`

**Title:** Exchange Rates and Foreign Currency Conversions  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `BLOCK`  
**Runtime:** 10.93s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **BLOCK** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `83.3%` (10/12) |
| Unique Answer Ratio (200 seeds) | `0.905` (H = 7.45 bits, max share = 1.5%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `2` / `4` / `4` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **80** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **0** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `multiplied_instead_of_dividing_fx` | `PASS` | `fx_direct_quote_zar_to_foreign_divide` | `241200` | Exact expected feedback triggered |
| `divided_instead_of_multiplying_fx` | `PASS` | `fx_direct_quote_foreign_to_zar` | `2,48` | Exact expected feedback triggered |
| `subtracted_raw_foreign_amounts` | `PASS` | `fx_compare_two_foreign_prices_in_zar` | `13` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.905` | Shannon Entropy: `7.45` bits | Max Single-Answer Share: `1.5%`
- 5-Streak Duplicate Prompt Collisions: **8**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **4**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 3 | `fx_direct_quote_foreign_to_zar` | `1007,50` | `1007,50` | `PASS` | Multiply 50 by 20,15 to get 1007,50. |
| 1 | `fx_inverse_quote_zar_to_foreign` | `608,00` | `608,00` | `PASS` | Multiply 9500 by 0,064 to get 608,00. |
| 5 | `fx_direct_quote_zar_to_foreign_divide` | `597,01` | `597,01` | `PASS` | Divide 12000 by 20,10 to get 597,0149... |
| 1 | `fx_inverse_quote_foreign_to_zar_divide` | `17968,75` | `17968,75` | `PASS` | Divide 1150 by 0,064 to get 17968,75. |
| 1 | `fx_compare_two_foreign_prices_in_zar` | `167,40` | `161,40` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: UK price in ZAR: 75 * 23,80 = 1785. USA price in ZAR:  |
| 15 | `fx_direct_quote_foreign_to_zar` | `5535,00` | `5535,00` | `PASS` | Multiply 300 by 18,45 to get 5535,00. |
| 18 | `fx_inverse_quote_zar_to_foreign` | `512,00` | `512,00` | `PASS` | Multiply 8000 by 0,064 to get 512,00. |
| 20 | `fx_direct_quote_zar_to_foreign_divide` | `808,51` | `808,51` | `PASS` | Divide 19000 by 23,50 to get 808,5106... |
| 13 | `fx_inverse_quote_foreign_to_zar_divide` | `16666,67` | `16666,67` | `PASS` | Divide 900 by 0,054 to get 16666,666... |
| 8 | `fx_compare_two_foreign_prices_in_zar` | `382,95` | `616,95` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: UK price in ZAR: 45 * 23,60 = 1062. USA price in ZAR:  |
| 32 | `fx_direct_quote_foreign_to_zar` | `11082,50` | `11082,50` | `PASS` | Multiply 550 by 20,15 to get 11082,50. |
| 27 | `fx_inverse_quote_zar_to_foreign` | `810,00` | `810,00` | `PASS` | Multiply 15000 by 0,054 to get 810,00. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **3** (CAPS Notation: 3, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `fx_compare_two_foreign_prices_in_zar (KP=3, seed=1)` | Blind Solver computed '167,40' vs target ['161,40'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: 'A camera lens costs $£75$ in the UK or $\\text{USD}\\,88$ in the USA. Given $£1 = \\text{R}23,80$ and $\\text{USD}\\,1 = \\text{R}18,45$, calculate the absolute price difference between the two options in Rands.'. Reasoning: UK price in ZAR: 75 * 23,80 = 1785. USA price in ZAR: 88 * 18,45 = 1617,60. Difference = 167,40. | Audit the prompt wording, target_answer formula, or grading acceptance for 'fx_compare_two_foreign_prices_in_zar' (seed=1) to resolve the discrepancy between independent answer '167,40' and target ['161,40']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `fx_compare_two_foreign_prices_in_zar (KP=3, seed=8)` | Blind Solver computed '382,95' vs target ['616,95'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: 'A camera lens costs $£45$ in the UK or $\\text{USD}\\,91$ in the USA. Given $£1 = \\text{R}23,60$ and $\\text{USD}\\,1 = \\text{R}18,45$, calculate the absolute price difference between the two options in Rands.'. Reasoning: UK price in ZAR: 45 * 23,60 = 1062. USA price in ZAR: 91 * 18,45 = 1678,95. Difference = 616,95? Wait: 1678,95 - 1062 = 616,95. Let's recompute: 45*23,60 = 1062. 91*18,45 = 1678,95. \|1062 - 1678,95\| = 616,95. | Audit the prompt wording, target_answer formula, or grading acceptance for 'fx_compare_two_foreign_prices_in_zar' (seed=8) to resolve the discrepancy between independent answer '382,95' and target ['616,95']. |
| **HIGH** | CAPS Examiner | `caps_notation` | `task_id: fx_direct_quote_foreign_to_zar, seed 3` | Thousands separator missing in canonical expression string for 1007,50. | Ensure canonical expression string uses space thousand separator where applicable (though under 10 000 it is fine, but check lesson.md where 12 000 uses space: 10 000). |
| **HIGH** | CAPS Examiner | `caps_notation` | `task_id: fx_direct_quote_zar_to_foreign_divide, seed 5` | Thousands separator missing in 12000 (should be 12 000). | Update 12000 to 12 000 in the prompt and solution steps. |
| **HIGH** | CAPS Examiner | `caps_notation` | `task_id: fx_inverse_quote_zar_to_foreign, seed 1` | Thousands separator missing in 9500 in the prompt (should be 9 500 according to SA CAPS guidelines). | Update 9500 to 9 500 in the prompt and canonical strings where appropriate. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=2, seeds 3..7` | Duplicate prompt detected within a 5-seed window at KP=2: 'Given $\\text{R}1,00 = \\text{USD}\\,0,056$, calculate the Rand price of a television costing $\\text{USD}\\,750$ (' | Expand parameter pool or add anti-repeat seed diversity for KP=2 in 'gr9_fin_005' so no identical prompt repeats within 5 consecutive seeds. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `lesson.md line 10` | Display equation ($$...$$) is 96 chars (> 95 mobile width limit): - **Currency Codes:** $\text{ZAR}$ (South African Rand, $\text{R}$), $\text{USD}$ (US Dollar, $\... | Split or shorten the display equation at lesson.md line 10 into <= 95 chars per line to prevent horizontal mobile overflow. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `lesson.md line 3` | Display equation ($$...$$) is 192 chars (> 95 mobile width limit): / $\text{USD}$)**, **Euros (â‚¬ / $\text{EUR}$)**, or **British Pounds (Â£ / $\text{GBP}$)**. Knowin... | Split or shorten the display equation at lesson.md line 3 into <= 95 chars per line to prevent horizontal mobile overflow. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `lesson.md line 8` | Display equation ($$...$$) is 134 chars (> 95 mobile width limit): - **Direct Quote (Foreign to Rand):** Gives the Rand cost of $1$ foreign unit, such as $\$1 = \text{... | Split or shorten the display equation at lesson.md line 8 into <= 95 chars per line to prevent horizontal mobile overflow. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `lesson.md line 9` | Display equation ($$...$$) is 134 chars (> 95 mobile width limit): - **Inverse Quote (Rand to Foreign):** Gives the foreign value of $\text{R}1$, such as $\text{R}1 = ... | Split or shorten the display equation at lesson.md line 9 into <= 95 chars per line to prevent horizontal mobile overflow. |
