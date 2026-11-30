# Axiom QA Swarm Report: `gr9_rat_001`

**Title:** Dividing and Scaling Quantities in a Given Ratio  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `BLOCK`  
**Runtime:** 12.76s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **BLOCK** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `91.7%` (11/12) |
| Unique Answer Ratio (200 seeds) | `0.830` (H = 7.25 bits, max share = 2.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `1` / `5` / `1` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **72** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **20** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `inverted_scale_fraction` | `PASS` | `scale_integer_in_ratio` | `10,285714` | Exact expected feedback triggered |
| `divided_by_single_part_instead_of_total` | `PASS` | `divide_amount_two_part_ratio` | `35; 60` | Exact expected feedback triggered |
| `unreduced_ratio_after_lcd` | `PASS` | `simplify_fraction_ratio` | `10:6` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.830` | Shannon Entropy: `7.25` bits | Max Single-Answer Share: `2.0%`
- 5-Streak Duplicate Prompt Collisions: **7**
- Anti-Spoiler Collisions vs `lesson.md`: **1**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `divide_amount_two_part_ratio` | `80; 60` | `80; 60` | `PASS` | Total parts = 4 + 3 = 7. Share 1 = (4/7)*140 = 80, Share 2 = (3/7)*140 = 60. |
| 2 | `scale_integer_in_ratio` | `56,00` | `56` | `PASS` | Scaling 24 in ratio 3:7 means multiplying by 7/3, so 24 * (7/3) = 56. |
| 3 | `share_three_part_ratio` | `<MISSING>` | `77; 14; 21` | `FAIL` | Blind Solver omitted this seed from its response. |
| 2 | `scale_decimal_price_in_ratio` | `42,70` | `42,70` | `PASS` | New price = 18.30 * (7/3) = 42.70. |
| 1 | `simplify_fraction_ratio` | `7:8` | `7:8` | `PASS` | (1/4) : (2/7) = (1*7) : (2*4) = 7 : 8. |
| 2 | `simplify_mixed_number_ratio` | `3:10` | `3:10` | `PASS` | 1 1/4 = 5/4, 4 1/6 = 25/6. Ratio 5/4 : 25/6 => multiply by 12 gives 15 : 50 => simplify to 3 : 10. |
| 1 | `scale_trap_ascending_or_rounded` | `15,20` | `15,20` | `PASS` | Decrease in ratio 5:2 means multiply by 2/5. 38 * (2/5) = 15.20. |
| 22 | `divide_amount_two_part_ratio` | `138; 115` | `138; 115` | `PASS` | Total parts = 11. 253 / 11 = 23. First share = 6*23 = 138, Second = 5*23 = 115. |
| 12 | `scale_integer_in_ratio` | `27` | `27` | `PASS` | Decrease 45 in ratio 3:5 means 45 * (3/5) = 27. |
| 17 | `share_three_part_ratio` | `84; 56; 49` | `84; 56; 49` | `PASS` | Total parts = 12 + 8 + 7 = 27. 189 / 27 = 7. Shares = 12*7=84, 8*7=56, 7*7=49. |
| 43 | `scale_decimal_price_in_ratio` | `54,00` | `54,00` | `PASS` | Increase in ratio 4:3 means multiply by 4/3. 40.50 * (4/3) = 54.00. |
| 23 | `simplify_fraction_ratio` | `6:5` | `6:5` | `PASS` | (2/5) : (1/3) = (2*3) : (1*5) = 6 : 5. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **3** (Jargon: 1, Clarity: 2, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `share_three_part_ratio (KP=2, seed=3)` | Blind Solver did not return a solution for this sampled seed. | Re-run or inspect prompt clarity for this seed. |
| **HIGH** | EFAL Learner Persona | `caps_notation` | `scale_decimal_price_in_ratio` | The prompt states 'undergoes a increase in the ratio $3 : 7$', which is grammatically awkward ('a increase') and mathematically inconsistent with an increase since $3:7 < 1$. | Change the ratio to $7 : 3$ for an increase, or change the operation to a decrease if the ratio $3 : 7$ is intended. |
| **HIGH** | EFAL Learner Persona | `caps_notation` | `scale_integer_in_ratio` | The prompt says 'undergoes a increase in the ratio $3:7$', which is ungrammatical ('a increase') and mathematically problematic because $3:7$ is less than 1 (a decrease), yet it asks for an increase. | Change the wording to 'undergoes an increase in the ratio $7:3$' so the scale factor fraction is greater than 1. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=1, seeds 6..10` | Duplicate prompt detected within a 5-seed window at KP=1: 'Divide $\\text{R}119$ in the ratio $2 : 5$. Enter the first and second shares in Rands.' | Expand parameter pool or add anti-repeat seed diversity for KP=1 in 'gr9_rat_001' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=3, seeds 13..17` | Duplicate prompt detected within a 5-seed window at KP=3: 'Simplify the ratio $1\\dfrac{2}{3} : 4\\dfrac{1}{6}$ to its simplest whole-number form.' | Expand parameter pool or add anti-repeat seed diversity for KP=3 in 'gr9_rat_001' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `share_three_part_ratio (KP=2, seed=11) vs ## Worked Example 3: Simplifying Ratios With Fractions and Mixed Numbers` | Generated word problem shares identical numbers {4,5,6} with worked example in lesson.md (## Worked Example 3: Simplifying Ratios With Fractions and Mixed Numbers). | Add a parameter constraint in 'gr9_rat_001' (share_three_part_ratio) to exclude the worked example number combination {4,5,6}. |
| **MEDIUM** | EFAL Learner Persona | `efal_jargon` | `lesson.md Key Vocabulary` | The term 'HCF' (Highest Common Factor) is used in step 4 of simplifying ratios without being explicitly defined in the Key Vocabulary cards, which might confuse an EFAL learner. | Add a Key Vocabulary card for 'HCF (Highest Common Factor)' explaining that it is the largest whole number that divides evenly into two or more numbers. |
