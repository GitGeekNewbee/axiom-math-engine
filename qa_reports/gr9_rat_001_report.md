# Axiom QA Swarm Report: `gr9_rat_001`

**Title:** Dividing and Scaling Quantities in a Given Ratio  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Audited:** 2026-12-09 13:56  
**Runtime:** 19.09s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.830` (H = 7.25 bits, max share = 2.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `3` / `3` / `1` |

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

## Agent 3: Blind Solver (`gemini-3.6-flash`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `divide_amount_two_part_ratio` | `80; 60` | `80; 60` | `PASS` | Total parts = 7. First share = (4/7)*140 = 80, second share = (3/7)*140 = 60. |
| 2 | `scale_integer_in_ratio` | `56` | `56` | `PASS` | Increase in ratio 3:7 means multiplying by 7/3: 24 * (7/3) = 56. |
| 3 | `share_three_part_ratio` | `77; 14; 21` | `77; 14; 21` | `PASS` | Total parts = 16. Each part = 112/16 = 7. Shares are 11*7=77, 2*7=14, 3*7=21. |
| 2 | `scale_decimal_price_in_ratio` | `42,70` | `42,70` | `PASS` | Increase in ratio 3:7 gives 18,30 * (7/3) = 42,70. |
| 1 | `simplify_fraction_ratio` | `7:8` | `7:8` | `PASS` | Multiply both fractions by LCM 28: (1/4)*28 : (2/7)*28 = 7 : 8. |
| 2 | `simplify_mixed_number_ratio` | `3:10` | `3:10` | `PASS` | 5/4 : 25/6 = 15/12 : 50/12 = 15:50, which simplifies to 3:10. |
| 1 | `scale_trap_ascending_or_rounded` | `15,2` | `15,20` | `PASS` | Decrease in ratio 5:2 means multiplying by 2/5: 38 * (2/5) = 15,2. |
| 22 | `divide_amount_two_part_ratio` | `138; 115` | `138; 115` | `PASS` | Total parts = 11. First share = (6/11)*253 = 138, second share = (5/11)*253 = 115. |
| 12 | `scale_integer_in_ratio` | `27` | `27` | `PASS` | Decrease in ratio 3:5 means multiplying by 3/5: 45 * (3/5) = 27. |
| 17 | `share_three_part_ratio` | `84; 56; 49` | `84; 56; 49` | `PASS` | Total parts = 27. Each part = 189/27 = 7. Shares are 12*7=84, 8*7=56, 7*7=49. |
| 43 | `scale_decimal_price_in_ratio` | `54,00` | `54,00` | `PASS` | Increase in ratio 4:3 gives 40,50 * (4/3) = 54,00. |
| 23 | `simplify_fraction_ratio` | `6:5` | `6:5` | `PASS` | Multiply both fractions by LCM 15: (2/5)*15 : (1/3)*15 = 6 : 5. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **2** (Jargon: 1, Clarity: 1, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **1** (CAPS Notation: 1, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=1, seeds 6..10` | Duplicate prompt detected within a 5-seed window at KP=1: 'Divide $\\text{R}119$ in the ratio $2 : 5$. Enter the first and second shares in Rands.' | Expand parameter pool or add anti-repeat seed diversity for KP=1 in 'gr9_rat_001' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=3, seeds 13..17` | Duplicate prompt detected within a 5-seed window at KP=3: 'Simplify the ratio $1\\dfrac{2}{3} : 4\\dfrac{1}{6}$ to its simplest whole-number form.' | Expand parameter pool or add anti-repeat seed diversity for KP=3 in 'gr9_rat_001' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `share_three_part_ratio (KP=2, seed=11) vs ## Worked Example 3: Simplifying Ratios With Fractions and Mixed Numbers` | Generated word problem shares identical numbers {4,5,6} with worked example in lesson.md (## Worked Example 3: Simplifying Ratios With Fractions and Mixed Numbers). | Add a parameter constraint in 'gr9_rat_001' (share_three_part_ratio) to exclude the worked example number combination {4,5,6}. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `simplify_mixed_number_ratio (KP=3, seed=41, worked_example)` | Identical answer spoiler in generator's worked_example (gr9_rat_001): worked_example canonical answer '3:4' equals the active practice answer ['3:4']. | Ensure generator's worked_example (gr9_rat_001) excludes candidates whose final canonical answer equals the active practice answer for task 'simplify_mixed_number_ratio'. |
| **MEDIUM** | CAPS Examiner | `efal_jargon` | `scale_integer_in_ratio (seed 2), scale_decimal_price_in_ratio (seed 2)` | Grammatical EFAL defect in prompt string: 'undergoes a increase' uses the indefinite article 'a' before a vowel sound instead of 'an'. | Update the prompt template generation logic to use 'an increase' instead of 'a increase'. |
| **MEDIUM** | EFAL Learner Persona | `efal_jargon` | `lesson.md` | The acronym 'HCF' (Highest Common Factor) is used multiple times in the rules and worked examples, but is omitted from Key Vocabulary. | Add 'Highest Common Factor (HCF)' to the '## Key Vocabulary' section so EFAL learners can easily reference what HCF stands for and means. |
| **LOW** | EFAL Learner Persona | `efal_jargon` | `task_id: scale_integer_in_ratio (seed 2) and task_id: scale_decimal_price_in_ratio (seed 2)` | Grammatical error 'undergoes a increase' in prompt text creates awkward phrasing for an EFAL learner. | Update prompt text from 'undergoes a increase' to 'undergoes an increase'. |
