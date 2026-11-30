# Axiom QA Swarm Report: `gr9_int_002`

**Title:** Squares, Cubes, Roots and Bracket-Sign Traps  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Runtime:** 52.99s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.290` (H = 5.17 bits, max share = 7.5%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `12` / `2` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **72** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **24** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `ignored_missing_brackets_on_even_power` | `PASS` | `eval_bracket_vs_no_bracket_square` | `81` | Exact expected feedback triggered |
| `split_root_across_addition_or_subtraction` | `PASS` | `eval_combined_vs_split_pythagorean_root` | `2` | Exact expected feedback triggered |
| `confused_minus_inside_and_outside_sqrt` | `PASS` | `contrast_neg_outside_vs_inside_sqrt` | `Non-Real` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.290` | Shannon Entropy: `5.17` bits | Max Single-Answer Share: `7.5%`
- 5-Streak Duplicate Prompt Collisions: **61**
- Anti-Spoiler Collisions vs `lesson.md`: **24**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **2**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `eval_basic_square_cube_or_root` | `4` | `4` | `PASS` | Cube root of 64 is 4 because 4^3 = 64. |
| 2 | `eval_negative_cube_or_cbrt` | `5` | `5` | `PASS` | Cube root of -125 is -5, and -(-5) = 5. |
| 4 | `eval_bracket_vs_no_bracket_square` | `-81` | `-81` | `PASS` | -9^2 equals -(9^2) = -81. |
| 1 | `eval_power_difference_kcc` | `31` | `31` | `PASS` | (-2)^2 = 4 and (-3)^3 = -27, so 4 - (-27) = 4 + 27 = 31. |
| 1 | `eval_combined_vs_split_pythagorean_root` | `17` | `17` | `PASS` | sqrt(144) = 12 and sqrt(25) = 5, so 12 + 5 = 17. |
| 3 | `contrast_neg_outside_vs_inside_sqrt` | `B` | `$-8$` | `PASS` | -sqrt(64) = -8, corresponding to option B. |
| 15 | `eval_basic_square_cube_or_root` | `12` | `12` | `PASS` | sqrt(144) = 12. |
| 20 | `eval_negative_cube_or_cbrt` | `4` | `4` | `PASS` | -sqrt[3]{-64} = -(-4) = 4. |
| 14 | `eval_bracket_vs_no_bracket_square` | `49` | `49` | `PASS` | (-7)^2 = (-7) * (-7) = 49. |
| 18 | `eval_power_difference_kcc` | `44` | `44` | `PASS` | (-6)^2 = 36 and (-2)^3 = -8, so 36 - (-8) = 36 + 8 = 44. |
| 10 | `eval_combined_vs_split_pythagorean_root` | `3` | `3` | `PASS` | sqrt(25 - 16) = sqrt(9) = 3. |
| 19 | `contrast_neg_outside_vs_inside_sqrt` | `D` | `$-9$` | `PASS` | -sqrt(81) = -9, corresponding to option D. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=1, seeds 1..5` | Duplicate prompt detected within a 5-seed window at KP=1: 'Evaluate without a calculator: $5^3$' | Expand parameter pool or add anti-repeat seed diversity for KP=1 in 'gr9_int_002' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=2, seeds 7..11` | Duplicate prompt detected within a 5-seed window at KP=2: 'Evaluate carefully without a calculator: $-8^2$' | Expand parameter pool or add anti-repeat seed diversity for KP=2 in 'gr9_int_002' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=3, seeds 2..6` | Duplicate prompt detected within a 5-seed window at KP=3: 'Simplify without a calculator: $\\sqrt{25 - 16}$' | Expand parameter pool or add anti-repeat seed diversity for KP=3 in 'gr9_int_002' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=4, seeds 5..9` | Duplicate prompt detected within a 5-seed window at KP=4: 'Simplify without a calculator: $\\sqrt{169 - 144}$' | Expand parameter pool or add anti-repeat seed diversity for KP=4 in 'gr9_int_002' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `contrast_neg_outside_vs_inside_sqrt (KP=3, seed=22) vs ## Worked Example 3: Negative Signs Inside vs. Outside Roots` | Generated prompt expression '\sqrt{-100}' collides with worked example expression in lesson.md (## Worked Example 3: Negative Signs Inside vs. Outside Roots). | Add a parameter constraint in 'gr9_int_002' (contrast_neg_outside_vs_inside_sqrt) to exclude the worked example expression '\sqrt{-100}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `contrast_neg_outside_vs_inside_sqrt (KP=3, seed=44) vs ## Worked Example 3: Negative Signs Inside vs. Outside Roots` | Generated prompt expression '-\sqrt{100}' collides with worked example expression in lesson.md (## Worked Example 3: Negative Signs Inside vs. Outside Roots). | Add a parameter constraint in 'gr9_int_002' (contrast_neg_outside_vs_inside_sqrt) to exclude the worked example expression '-\sqrt{100}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `eval_combined_vs_split_pythagorean_root (KP=3, seed=2) vs ## Worked Example 2: Comparing Combined Roots vs. Separate Roots` | Generated prompt expression '\sqrt{100-64}' collides with worked example expression in lesson.md (## Worked Example 2: Comparing Combined Roots vs. Separate Roots). | Add a parameter constraint in 'gr9_int_002' (eval_combined_vs_split_pythagorean_root) to exclude the worked example expression '\sqrt{100-64}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `eval_combined_vs_split_pythagorean_root (KP=3, seed=23) vs ## Worked Example 2: Comparing Combined Roots vs. Separate Roots` | Generated prompt expression '\sqrt{64+36}' collides with worked example expression in lesson.md (## Worked Example 2: Comparing Combined Roots vs. Separate Roots). | Add a parameter constraint in 'gr9_int_002' (eval_combined_vs_split_pythagorean_root) to exclude the worked example expression '\sqrt{64+36}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `eval_combined_vs_split_pythagorean_root (KP=3, seed=7) vs ## Worked Example 2: Comparing Combined Roots vs. Separate Roots` | Generated prompt expression '\sqrt{64}+\sqrt{36}' collides with worked example expression in lesson.md (## Worked Example 2: Comparing Combined Roots vs. Separate Roots). | Add a parameter constraint in 'gr9_int_002' (eval_combined_vs_split_pythagorean_root) to exclude the worked example expression '\sqrt{64}+\sqrt{36}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `eval_combined_vs_split_pythagorean_root (KP=4, seed=4) vs ## Worked Example 2: Comparing Combined Roots vs. Separate Roots` | Generated prompt expression '\sqrt{100}-\sqrt{64}' collides with worked example expression in lesson.md (## Worked Example 2: Comparing Combined Roots vs. Separate Roots). | Add a parameter constraint in 'gr9_int_002' (eval_combined_vs_split_pythagorean_root) to exclude the worked example expression '\sqrt{100}-\sqrt{64}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `eval_negative_cube_or_cbrt (KP=1, seed=9) vs ## Worked Example 3: Negative Signs Inside vs. Outside Roots` | Generated prompt expression '-\sqrt[3]{-8}' collides with worked example expression in lesson.md (## Worked Example 3: Negative Signs Inside vs. Outside Roots). | Add a parameter constraint in 'gr9_int_002' (eval_negative_cube_or_cbrt) to exclude the worked example expression '-\sqrt[3]{-8}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `eval_power_difference_kcc (KP=2, seed=24) vs ## Worked Example 1: Bracket-Sign Contrasts and Mixed Powers` | Generated prompt expression '(-2)^2-(-1)^3' collides with worked example expression in lesson.md (## Worked Example 1: Bracket-Sign Contrasts and Mixed Powers). | Add a parameter constraint in 'gr9_int_002' (eval_power_difference_kcc) to exclude the worked example expression '(-2)^2-(-1)^3' from lesson.md. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `contrast_neg_outside_vs_inside_sqrt solution step 3 (e.g. seed=22)` | Solution step is 98 chars (> 95 mobile width limit): If inside ($\sqrt{-100}$), an even root of a negative number has no real value, so it is Non-Real. | Break solution step 3 in 'contrast_neg_outside_vs_inside_sqrt' into shorter mobile-friendly lines (<= 95 characters each) in blueprints/gr9_int_002/spec.json. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `eval_combined_vs_split_pythagorean_root solution step 1 (e.g. seed=1)` | Solution step is 104 chars (> 95 mobile width limit): Check whether the addition or subtraction is held inside one root sign or split into two separate ro... | Break solution step 1 in 'eval_combined_vs_split_pythagorean_root' into shorter mobile-friendly lines (<= 95 characters each) in blueprints/gr9_int_002/spec.json. |
