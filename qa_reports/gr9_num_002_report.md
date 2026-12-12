# Axiom QA Swarm Report: `gr9_num_002`

**Title:** Bounding Irrational Surds Between Consecutive Integers  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Audited:** 2026-12-09 12:32  
**Runtime:** 173.71s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.235` (H = 3.50 bits, max share = 14.8%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `8` / `1` / `1` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **48** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **4** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `forgot_to_take_square_root` | `PASS` | `bound_small_square_root` | `16; 25` | Exact expected feedback triggered |
| `bounded_radicand_directly` | `PASS` | `bound_small_square_root` | `23; 25` | Exact expected feedback triggered |
| `reversed_inequality_sign` | `PASS` | `select_correct_surd_inequality` | `$6 > \sqrt{41} > 7$` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.235` | Shannon Entropy: `3.50` bits | Max Single-Answer Share: `14.8%`
- 5-Streak Duplicate Prompt Collisions: **10**
- Anti-Spoiler Collisions vs `lesson.md`: **7**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.8-flash`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `bound_small_square_root` | `4; 5` | `4; 5` | `PASS` | Since 16 < 24 < 25, taking square roots gives 4 < sqrt(24) < 5. |
| 1 | `bound_medium_square_root` | `9; 10` | `9; 10` | `PASS` | Since 81 < 91 < 100, taking square roots gives 9 < sqrt(91) < 10. |
| 3 | `bound_near_boundary_surd` | `9; 10` | `9; 10` | `PASS` | Since 81 < 82 < 100, taking square roots gives 9 < sqrt(82) < 10. |
| 1 | `select_correct_surd_inequality` | `D` | `$6 < \sqrt{41} < 7$` | `PASS` | Since 36 < 41 < 49, 6 < sqrt(41) < 7, which corresponds to option D. |
| 8 | `bound_small_square_root` | `6; 7` | `6; 7` | `PASS` | Since 36 < 44 < 49, taking square roots gives 6 < sqrt(44) < 7. |
| 8 | `bound_medium_square_root` | `11; 12` | `11; 12` | `PASS` | Since 11^2 = 121 and 12^2 = 144, 121 < 136 < 144, so 11 < sqrt(136) < 12. |
| 16 | `bound_near_boundary_surd` | `3; 4` | `3; 4` | `PASS` | Since 9 < 14 < 16, taking square roots gives 3 < sqrt(14) < 4. |
| 13 | `select_correct_surd_inequality` | `D` | `$7 < \sqrt{53} < 8$` | `PASS` | Since 49 < 53 < 64, 7 < sqrt(53) < 8, which corresponds to option D. |
| 15 | `bound_small_square_root` | `3; 4` | `3; 4` | `PASS` | Since 9 < 11 < 16, taking square roots gives 3 < sqrt(11) < 4. |
| 15 | `bound_medium_square_root` | `9; 10` | `9; 10` | `PASS` | Since 81 < 84 < 100, taking square roots gives 9 < sqrt(84) < 10. |
| 30 | `bound_near_boundary_surd` | `2; 3` | `2; 3` | `PASS` | Since 4 < 8 < 9, taking square roots gives 2 < sqrt(8) < 3. |
| 29 | `select_correct_surd_inequality` | `A` | `$7 < \sqrt{50} < 8$` | `PASS` | Since 49 < 50 < 64, 7 < sqrt(50) < 8, which corresponds to option A. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **2** (Jargon: 1, Clarity: 1, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **1** (CAPS Notation: 1, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | CAPS Examiner | `caps_notation` | `lesson.md under 'Core Rules and Step-by-Step Method'` | Displayed math blocks contain multiple '=' signs on a single line. | Replace the multi-equation display blocks ($$1^2 = 1, \quad 2^2 = 4, \dots$$) with inline math separated by commas ($1^2 = 1$, $2^2 = 4$, $3^2 = 9$, etc.) or format them into a markdown list/table so that no displayed LaTeX line contains more than one '=' sign. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=1, seeds 1..5` | Duplicate prompt detected within a 5-seed window at KP=1: 'Between which two consecutive integers does $\\sqrt{30}$ lie? Enter the lower and upper integers.' | Expand parameter pool or add anti-repeat seed diversity for KP=1 in 'gr9_num_002' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=4, seeds 3..7` | Duplicate prompt detected within a 5-seed window at KP=4: 'Without using a calculator, find the two consecutive integers between which $\\sqrt{66}$ lies.' | Expand parameter pool or add anti-repeat seed diversity for KP=4 in 'gr9_num_002' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `bound_medium_square_root (KP=4, seed=8) vs ## Worked Example 3: Bounding $\sqrt{98}$ and $\sqrt{50}$` | Generated prompt expression '\sqrt{50}' collides with worked example expression in lesson.md (## Worked Example 3: Bounding $\sqrt{98}$ and $\sqrt{50}$). | Add a parameter constraint in 'gr9_num_002' (bound_medium_square_root) to exclude the worked example expression '\sqrt{50}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `bound_near_boundary_surd (KP=3, seed=30) vs ## Worked Example 2: Bounding $\sqrt{40}$ and $\sqrt{8}$` | Generated prompt expression '\sqrt{8}' collides with worked example expression in lesson.md (## Worked Example 2: Bounding $\sqrt{40}$ and $\sqrt{8}$). | Add a parameter constraint in 'gr9_num_002' (bound_near_boundary_surd) to exclude the worked example expression '\sqrt{8}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `bound_small_square_root (KP=1, seed=20) vs ## Worked Example 2: Bounding $\sqrt{40}$ and $\sqrt{8}$` | Generated prompt expression '\sqrt{8}' collides with worked example expression in lesson.md (## Worked Example 2: Bounding $\sqrt{40}$ and $\sqrt{8}$). | Add a parameter constraint in 'gr9_num_002' (bound_small_square_root) to exclude the worked example expression '\sqrt{8}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `select_correct_surd_inequality (KP=3, seed=29) vs ## Worked Example 3: Bounding $\sqrt{98}$ and $\sqrt{50}$` | Generated prompt expression '\sqrt{50}' collides with worked example expression in lesson.md (## Worked Example 3: Bounding $\sqrt{98}$ and $\sqrt{50}$). | Add a parameter constraint in 'gr9_num_002' (select_correct_surd_inequality) to exclude the worked example expression '\sqrt{50}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `select_correct_surd_inequality (KP=3, seed=5) vs ## Worked Example 3: Bounding $\sqrt{98}$ and $\sqrt{50}$` | Generated prompt expression '\sqrt{98}' collides with worked example expression in lesson.md (## Worked Example 3: Bounding $\sqrt{98}$ and $\sqrt{50}$). | Add a parameter constraint in 'gr9_num_002' (select_correct_surd_inequality) to exclude the worked example expression '\sqrt{98}' from lesson.md. |
| **MEDIUM** | EFAL Learner Persona | `efal_jargon` | `lesson.md: Common Mistakes -> Trap 2` | The heading of Trap 2 introduces the technical term 'radicand' ('Around the Radicand') without defining it in the text or including it in Key Vocabulary. | Change the heading from 'Using the Consecutive Integers Around the Radicand Instead of Perfect Squares' to 'Using Consecutive Integers Around the Number Inside the Root Instead of Perfect Squares', or define 'radicand' in '## Key Vocabulary' as the number inside/under the square root symbol. |
| **LOW** | EFAL Learner Persona | `instruction_clarity` | `bound_medium_square_root, bound_near_boundary_surd` | While bound_small_square_root explicitly tells learners 'Enter the lower and upper integers', bound_medium_square_root and bound_near_boundary_surd omit this ordering instruction for the two-box input. | Add 'Enter the lower and upper integers.' to the prompt text of bound_medium_square_root and bound_near_boundary_surd for consistency. |
