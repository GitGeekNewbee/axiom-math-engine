# Axiom QA Swarm Report: `gr9_int_002`

**Title:** Squares, Cubes, Roots and Bracket-Sign Traps  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Audited:** 2026-12-09 12:39  
**Runtime:** 101.01s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.305` (H = 5.31 bits, max share = 6.5%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `9` / `3` / `2` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **72** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **24** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `ignored_missing_brackets_on_even_power` | `PASS` | `eval_bracket_vs_no_bracket_square` | `-36` | Exact expected feedback triggered |
| `split_root_across_addition_or_subtraction` | `PASS` | `eval_combined_vs_split_pythagorean_root` | `1` | Exact expected feedback triggered |
| `confused_minus_inside_and_outside_sqrt` | `PASS` | `contrast_neg_outside_vs_inside_sqrt` | `Non-Real` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.305` | Shannon Entropy: `5.31` bits | Max Single-Answer Share: `6.5%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **26**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **1**

## Agent 3: Blind Solver (`gemini-3.8-flash`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `eval_basic_square_cube_or_root` | `121` | `121` | `PASS` | 11 squared is 11 * 11 = 121. |
| 3 | `eval_negative_cube_or_cbrt` | `-8` | `-8` | `PASS` | (-2)^3 = (-2) * (-2) * (-2) = -8. |
| 1 | `eval_bracket_vs_no_bracket_square` | `36` | `36` | `PASS` | (-6)^2 = (-6) * (-6) = 36. |
| 2 | `eval_power_difference_kcc` | `80` | `80` | `PASS` | (-4)^2 = 16 and (-4)^3 = -64, so 16 - (-64) = 16 + 64 = 80. |
| 1 | `eval_combined_vs_split_pythagorean_root` | `5` | `5` | `PASS` | 169 - 144 = 25, and sqrt(25) = 5. |
| 2 | `contrast_neg_outside_vs_inside_sqrt` | `B` | `$-4$` | `PASS` | sqrt(16) = 4, so -sqrt(16) = -4, which corresponds to option B. |
| 13 | `eval_basic_square_cube_or_root` | `5` | `5` | `PASS` | 5^3 = 125, so the cube root of 125 is 5. |
| 19 | `eval_negative_cube_or_cbrt` | `-3` | `-3` | `PASS` | (-3)^3 = -27, so cbrt(-27) = -3. |
| 18 | `eval_bracket_vs_no_bracket_square` | `-81` | `-81` | `PASS` | -9^2 = -(9^2) = -81. |
| 14 | `eval_power_difference_kcc` | `-7` | `-7` | `PASS` | -2^2 = -4 and cbrt(-27) = -3, so -4 + (-3) = -7. |
| 12 | `eval_combined_vs_split_pythagorean_root` | `17` | `17` | `PASS` | sqrt(144) = 12 and sqrt(25) = 5, so 12 + 5 = 17. |
| 22 | `contrast_neg_outside_vs_inside_sqrt` | `C` | `Non-Real` | `PASS` | The square root of a negative number is non-real, corresponding to option C. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **1** (Jargon: 1, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **2** (CAPS Notation: 1, Depth & Scaffolding: 1, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | Adversarial Grader | `example_concept_mismatch` | `eval_basic_square_cube_or_root (KP=1, seed=11, worked_example)` | Identical prompt spoiler in generator's worked_example (gr9_int_002): worked_example prompt duplicates the active practice prompt ('Evaluate without a calculator: $2^3$'). | Ensure generator's worked_example (gr9_int_002) samples distinct numbers/parameters from the active practice prompt for task 'eval_basic_square_cube_or_root'. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `contrast_neg_outside_vs_inside_sqrt (KP=3, seed=40) vs ## Worked Example 3: Negative Signs Inside vs. Outside Roots` | Generated prompt expression '\sqrt{-100}' collides with worked example expression in lesson.md (## Worked Example 3: Negative Signs Inside vs. Outside Roots). | Add a parameter constraint in 'gr9_int_002' (contrast_neg_outside_vs_inside_sqrt) to exclude the worked example expression '\sqrt{-100}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `eval_basic_square_cube_or_root (KP=1, seed=11)` | Generated practice prompt is identical to its own interactive worked_example prompt. | Ensure the interactive worked_example uses a distinct twin seed/numbers from the practice prompt in 'eval_basic_square_cube_or_root'. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `eval_bracket_vs_no_bracket_square (KP=2, seed=46) vs ## Worked Example 1: Bracket-Sign Contrasts and Mixed Powers` | Generated prompt expression '(-3)^2' collides with worked example expression in lesson.md (## Worked Example 1: Bracket-Sign Contrasts and Mixed Powers). | Add a parameter constraint in 'gr9_int_002' (eval_bracket_vs_no_bracket_square) to exclude the worked example expression '(-3)^2' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `eval_combined_vs_split_pythagorean_root (KP=3, seed=13) vs ## Worked Example 2: Comparing Combined Roots vs. Separate Roots` | Generated prompt expression '\sqrt{100-64}' collides with worked example expression in lesson.md (## Worked Example 2: Comparing Combined Roots vs. Separate Roots). | Add a parameter constraint in 'gr9_int_002' (eval_combined_vs_split_pythagorean_root) to exclude the worked example expression '\sqrt{100-64}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `eval_combined_vs_split_pythagorean_root (KP=3, seed=17) vs ## Worked Example 2: Comparing Combined Roots vs. Separate Roots` | Generated prompt expression '\sqrt{64+36}' collides with worked example expression in lesson.md (## Worked Example 2: Comparing Combined Roots vs. Separate Roots). | Add a parameter constraint in 'gr9_int_002' (eval_combined_vs_split_pythagorean_root) to exclude the worked example expression '\sqrt{64+36}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `eval_combined_vs_split_pythagorean_root (KP=3, seed=24) vs ## Worked Example 2: Comparing Combined Roots vs. Separate Roots` | Generated prompt expression '\sqrt{64}+\sqrt{36}' collides with worked example expression in lesson.md (## Worked Example 2: Comparing Combined Roots vs. Separate Roots). | Add a parameter constraint in 'gr9_int_002' (eval_combined_vs_split_pythagorean_root) to exclude the worked example expression '\sqrt{64}+\sqrt{36}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `eval_combined_vs_split_pythagorean_root (KP=3, seed=3) vs ## Worked Example 2: Comparing Combined Roots vs. Separate Roots` | Generated prompt expression '\sqrt{100}-\sqrt{64}' collides with worked example expression in lesson.md (## Worked Example 2: Comparing Combined Roots vs. Separate Roots). | Add a parameter constraint in 'gr9_int_002' (eval_combined_vs_split_pythagorean_root) to exclude the worked example expression '\sqrt{100}-\sqrt{64}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `eval_negative_cube_or_cbrt (KP=1, seed=42) vs ## Worked Example 3: Negative Signs Inside vs. Outside Roots` | Generated prompt expression '-\sqrt[3]{-8}' collides with worked example expression in lesson.md (## Worked Example 3: Negative Signs Inside vs. Outside Roots). | Add a parameter constraint in 'gr9_int_002' (eval_negative_cube_or_cbrt) to exclude the worked example expression '-\sqrt[3]{-8}' from lesson.md. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `eval_basic_square_cube_or_root (KP=1, seed=11, worked_example)` | Identical answer spoiler in generator's worked_example (gr9_int_002): worked_example canonical answer '8' equals the active practice answer ['8']. | Ensure generator's worked_example (gr9_int_002) excludes candidates whose final canonical answer equals the active practice answer for task 'eval_basic_square_cube_or_root'. |
| **MEDIUM** | EFAL Learner Persona | `efal_jargon` | `Worked Example 1(b)` | The abbreviation 'KCC' is used without explanation or inclusion in Key Vocabulary. | Define 'KCC' as 'Keep-Change-Change (keep the first number, change subtraction to addition, change the sign of the second number)' in Worked Example 1(b) or add 'Keep-Change-Change (KCC)' to ## Key Vocabulary. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `eval_bracket_vs_no_bracket_square solution step 1 (e.g. seed=3)` | Solution step is 108 chars (> 95 mobile width limit): There are no brackets around the minus sign, so square only $8$ and keep the minus outside: $-(8 \ti... | Break solution step 1 in 'eval_bracket_vs_no_bracket_square' into shorter mobile-friendly lines (<= 95 characters each) in blueprints/gr9_int_002/spec.json. |
| **LOW** | CAPS Examiner | `step_gap` | `eval_power_difference_kcc (seed 2) -> solution_steps_sa_latex` | Solution skips showing the explicit double-negative substitution step before simplifying to addition. | Add the step '$(-4)^2 - (-4)^3 = 16 - (-64)$' before showing '$(-4)^2 - (-4)^3 = 16 + 64$' so learners see how the subtraction of a negative transforms into addition. |
| **LOW** | CAPS Examiner | `caps_notation` | `lesson.md -> Watch Out: Common Mistakes -> Trap 2` | UTF-8 encoding corruption ('â€”') present in lesson text. | Replace 'togetherâ€”never split them!' with 'together — never split them!' to eliminate corrupted character encoding. |
