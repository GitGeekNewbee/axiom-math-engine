# Axiom QA Swarm Report: `gr9_rat_003`

**Title:** Direct Proportion and the Constant Ratio  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `BLOCK`  
**Runtime:** 7.10s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **BLOCK** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `91.7%` (11/12) |
| Unique Answer Ratio (200 seeds) | `0.770` (H = 7.12 bits, max share = 2.5%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `1` / `7` / `0` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **56** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **0** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `flipped_proportion_fraction` | `PASS` | `direct_prop_cross_multiply_rounding` | `720` | Exact expected feedback triggered |
| `mixed_litres_and_ml` | `PASS` | `direct_prop_unit_conversion_and_graph` | `2500; 4140; Straight line` | Exact expected feedback triggered |
| `intermediate_rounding_drift` | `PASS` | `direct_prop_cross_multiply_rounding` | `177,78; 3555,6` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.770` | Shannon Entropy: `7.12` bits | Max Single-Answer Share: `2.5%`
- 5-Streak Duplicate Prompt Collisions: **22**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `direct_prop_unit_rate_and_cost` | `16,00; 256,00` | `16,00; 256,00` | `PASS` | 64/4 = 16.00 per notebook; 16 * 16 = 256.00. |
| 1 | `direct_prop_cross_multiply_rounding` | `177,78; 3555,56` | `177,78; 3555,56` | `PASS` | k = 1600/9 = 177.78; cost for 20 = 20 * 1600 / 9 = 3555.56. |
| 4 | `direct_prop_fuel_distance` | `290,32` | `290,32` | `PASS` | Distance = 18 * 100 / 6.2 = 290.3225... -> 290,32. |
| 1 | `direct_prop_unit_conversion_and_graph` | `2500; 4,14; Straight line` | `2500; 4,14; Straight line` | `PASS` | 2.5 L = 2500 mL; cost for 450 mL = (23.00 / 2500) * 450 = 4.14; direct proportion graph is a straight line. |
| 8 | `direct_prop_unit_rate_and_cost` | `22,00; 132,00` | `22,00; 132,00` | `PASS` | 66/3 = 22.00 per notebook; 6 * 22 = 132.00. |
| 14 | `direct_prop_cross_multiply_rounding` | `260,71; 4967,86` | `260,71; 4953,57` | `FAIL` | VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance. \| Solver: k = 1825/7 = 260.71; cost for 19 = 19 * 1825 / 7 = 496 |
| 16 | `direct_prop_fuel_distance` | `352,94` | `352,94` | `PASS` | Distance = 30 * 100 / 8.5 = 352.941... -> 352,94. |
| 8 | `direct_prop_unit_conversion_and_graph` | `2000; 5,52; Straight line` | `2000; 5,52; Straight line` | `PASS` | 2 L = 2000 mL; cost for 600 mL = (18.40 / 2000) * 600 = 5.52; direct proportion graph is a straight line. |
| 15 | `direct_prop_unit_rate_and_cost` | `11,00; 121,00` | `11,00; 121,00` | `PASS` | 88/8 = 11.00 per notebook; 11 * 11 = 121.00. |
| 32 | `direct_prop_cross_multiply_rounding` | `278,57; 4178,57` | `278,57; 4178,57` | `PASS` | k = 1950/7 = 278.57; cost for 15 = 15 * 1950 / 7 = 4178.571... -> 4178,57. |
| 29 | `direct_prop_fuel_distance` | `419,35` | `419,35` | `PASS` | Distance = 26 * 100 / 6.2 = 419.354... -> 419,35. |
| 15 | `direct_prop_unit_conversion_and_graph` | `1500; 7,36; Straight line` | `1500; 7,36; Straight line` | `PASS` | 1.5 L = 1500 mL; cost for 800 mL = (13.80 / 1500) * 800 = 7.36; direct proportion graph is a straight line. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **4** (CAPS Notation: 4, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `direct_prop_cross_multiply_rounding (KP=2, seed=14)` | Blind Solver computed '260,71; 4967,86' vs target ['260,71', '4953,57'] (VALUE_MISMATCH: Currency amount is outside the allowed rounding tolerance.). Prompt: 'If $7$ calculators cost $\\text{R}1825$: (a) Calculate the constant ratio $k = \\dfrac{y}{x}$ rounded to two decimal places. (b) Using proportion cross-multiplication (without intermediate rounding), calculate the exact cost of $19$ calculators rounded to the nearest cent.'. Reasoning: k = 1825/7 = 260.71; cost for 19 = 19 * 1825 / 7 = 4967.857... -> 4967,86. | Audit the prompt wording, target_answer formula, or grading acceptance for 'direct_prop_cross_multiply_rounding' (seed=14) to resolve the discrepancy between independent answer '260,71; 4967,86' and target ['260,71', '4953,57']. |
| **HIGH** | CAPS Examiner | `caps_notation` | `task_id: direct_prop_cross_multiply_rounding, prompt_sa_latex` | Missing space thousands separator in R1600. | Change '\text{R}1600' to '\text{R}1\,600' in prompt_sa_latex. |
| **HIGH** | CAPS Examiner | `caps_notation` | `task_id: direct_prop_cross_multiply_rounding, solution_steps_sa_latex` | Missing space thousands separators in 32000. | Change '32000' to '32\,000' in solution_steps_sa_latex. |
| **HIGH** | CAPS Examiner | `caps_notation` | `task_id: direct_prop_fuel_distance, solution_steps_sa_latex` | Missing space thousands separator in 1800. | Change '1800' to '1\,800' in solution_steps_sa_latex. |
| **HIGH** | CAPS Examiner | `caps_notation` | `task_id: direct_prop_unit_conversion_and_graph, solution_steps_sa_latex` | Missing space thousands separators in 2500 and 10350. | Change '2500' to '2\,500' and '10350' to '10\,350' in solution_steps_sa_latex. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=2, seeds 22..26` | Duplicate prompt detected within a 5-seed window at KP=2: 'A car uses $6,2\\text{ litres}$ of petrol for every $100\\text{ km}$. How far in $\\text{km}$ can the car travel ' | Expand parameter pool or add anti-repeat seed diversity for KP=2 in 'gr9_rat_003' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=3, seeds 10..14` | Duplicate prompt detected within a 5-seed window at KP=3: '$2,5\\text{ litres}$ of milk costs $\\text{R}15,50$. (a) Convert $2,5\\text{ litres}$ to millilitres. (b) Calcula' | Expand parameter pool or add anti-repeat seed diversity for KP=3 in 'gr9_rat_003' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=4, seeds 10..14` | Duplicate prompt detected within a 5-seed window at KP=4: '$3\\text{ litres}$ of milk costs $\\text{R}22,80$. (a) Convert $3\\text{ litres}$ to millilitres. (b) Calculate t' | Expand parameter pool or add anti-repeat seed diversity for KP=4 in 'gr9_rat_003' so no identical prompt repeats within 5 consecutive seeds. |
