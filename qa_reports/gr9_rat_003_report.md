# Axiom QA Swarm Report: `gr9_rat_003`

**Title:** Direct Proportion and the Constant Ratio  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Audited:** 2026-12-09 13:58  
**Runtime:** 57.87s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.770` (H = 7.12 bits, max share = 2.5%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `4` / `0` / `0` |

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

## Agent 3: Blind Solver (`gemini-3.6-flash`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `direct_prop_unit_rate_and_cost` | `16; 256` | `16,00; 256,00` | `PASS` | k = 64 / 4 = 16. Cost for 16 notebooks = 16 * 16 = 256. |
| 1 | `direct_prop_cross_multiply_rounding` | `177,78; 3555,56` | `177,78; 3555,56` | `PASS` | k = 1600 / 9 ≈ 177,78. Cost for 20 calculators = (1600 * 20) / 9 = 32000 / 9 ≈ 3555,56. |
| 4 | `direct_prop_fuel_distance` | `290,32` | `290,32` | `PASS` | Distance = (18 * 100) / 6,2 = 1800 / 6,2 ≈ 290,32 km. |
| 1 | `direct_prop_unit_conversion_and_graph` | `2500; 4,14; Straight line` | `2500; 4,14; Straight line` | `PASS` | 2,5 L = 2500 ml. Cost of 450 ml = (23 / 2500) * 450 = 4,14. Direct proportion graph is a Straight line. |
| 8 | `direct_prop_unit_rate_and_cost` | `22; 132` | `22,00; 132,00` | `PASS` | k = 66 / 3 = 22. Cost for 6 notebooks = 6 * 22 = 132. |
| 14 | `direct_prop_cross_multiply_rounding` | `260,71; 4953,57` | `260,71; 4953,57` | `PASS` | k = 1825 / 7 ≈ 260,71. Cost for 19 calculators = (1825 * 19) / 7 = 34675 / 7 ≈ 4953,57. |
| 16 | `direct_prop_fuel_distance` | `352,94` | `352,94` | `PASS` | Distance = (30 * 100) / 8,5 = 3000 / 8,5 ≈ 352,94 km. |
| 8 | `direct_prop_unit_conversion_and_graph` | `2000; 5,52; Straight line` | `2000; 5,52; Straight line` | `PASS` | 2 L = 2000 ml. Cost of 600 ml = (18,40 / 2000) * 600 = 5,52. Graph shape is a Straight line. |
| 15 | `direct_prop_unit_rate_and_cost` | `11; 121` | `11,00; 121,00` | `PASS` | k = 88 / 8 = 11. Cost for 11 notebooks = 11 * 11 = 121. |
| 32 | `direct_prop_cross_multiply_rounding` | `278,57; 4178,57` | `278,57; 4178,57` | `PASS` | k = 1950 / 7 ≈ 278,57. Cost for 15 calculators = (1950 * 15) / 7 = 29250 / 7 ≈ 4178,57. |
| 29 | `direct_prop_fuel_distance` | `419,35` | `419,35` | `PASS` | Distance = (26 * 100) / 6,2 = 2600 / 6,2 ≈ 419,35 km. |
| 15 | `direct_prop_unit_conversion_and_graph` | `1500; 7,36; Straight line` | `1500; 7,36; Straight line` | `PASS` | 1,5 L = 1500 ml. Cost of 800 ml = (13,80 / 1500) * 800 = 7,36. Graph shape is a Straight line. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **1** (CAPS Notation: 1, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | CAPS Examiner | `caps_notation` | `Worked Example 1 prompt and solution step` | In Task direct_prop_cross_multiply_rounding, \text{R}1600 is written without a thousands separator space. | Change \text{R}1600 to \text{R}1\,600 and 32000 to 32\,000 in both prompt and solution steps to comply with South African spacing rules for thousands. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=2, seeds 22..26` | Duplicate prompt detected within a 5-seed window at KP=2: 'A car uses $6,2\\text{ litres}$ of petrol for every $100\\text{ km}$. How far in $\\text{km}$ can the car travel ' | Expand parameter pool or add anti-repeat seed diversity for KP=2 in 'gr9_rat_003' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=3, seeds 10..14` | Duplicate prompt detected within a 5-seed window at KP=3: '$2,5\\text{ litres}$ of milk costs $\\text{R}15,50$. (a) Convert $2,5\\text{ litres}$ to millilitres. (b) Calcula' | Expand parameter pool or add anti-repeat seed diversity for KP=3 in 'gr9_rat_003' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=4, seeds 10..14` | Duplicate prompt detected within a 5-seed window at KP=4: '$3\\text{ litres}$ of milk costs $\\text{R}22,80$. (a) Convert $3\\text{ litres}$ to millilitres. (b) Calculate t' | Expand parameter pool or add anti-repeat seed diversity for KP=4 in 'gr9_rat_003' so no identical prompt repeats within 5 consecutive seeds. |
