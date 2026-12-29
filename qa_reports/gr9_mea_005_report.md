# Axiom QA Swarm Report: `gr9_mea_005`

**Title:** Effect of Scaling 2D Dimensions on Perimeter and Area  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Audited:** 2026-12-29 13:40  
**Runtime:** 2.66s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (0/0) |
| Unique Answer Ratio (200 seeds) | `0.400` (H = 6.00 bits, max share = 3.5%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `8` / `0` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **68** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **0** (False Positives: **0**)
- Spec Traps Verified: **4 / 4**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `linear_scaling_for_area` | `PASS` | `scale_all_dims_area` | `64` | Exact expected feedback triggered |
| `squared_scaling_for_perimeter` | `PASS` | `scale_all_dims_perimeter` | `12` | Exact expected feedback triggered |
| `confused_single_vs_both_dimensions` | `PASS` | `scale_single_vs_both_area` | `720` | Exact expected feedback triggered |
| `confused_factor_with_percentage_increase` | `PASS` | `scale_percentage_increase_area` | `2500` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.400` | Shannon Entropy: `6.00` bits | Max Single-Answer Share: `3.5%`
- 5-Streak Duplicate Prompt Collisions: **5**
- Anti-Spoiler Collisions vs `lesson.md`: **161**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 0 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `scale_all_dims_perimeter` | `VISUAL_REQUIRED` | `24` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 2 | `scale_all_dims_area` | `VISUAL_REQUIRED` | `128` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 1 | `scale_single_vs_both_area` | `VISUAL_REQUIRED` | `180` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 2 | `scale_single_dim_perimeter_contrast` | `VISUAL_REQUIRED` | `60` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 1 | `scale_independent_factors_area` | `VISUAL_REQUIRED` | `160` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 2 | `scale_find_factor_from_areas` | `VISUAL_REQUIRED` | `3` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 1 | `scale_percentage_increase_area` | `VISUAL_REQUIRED` | `2400` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 2 | `scale_tiling_painting_budget` | `VISUAL_REQUIRED` | `1980` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 15 | `scale_all_dims_perimeter` | `VISUAL_REQUIRED` | `76` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 16 | `scale_all_dims_area` | `VISUAL_REQUIRED` | `128` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 15 | `scale_single_vs_both_area` | `VISUAL_REQUIRED` | `630` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 16 | `scale_single_dim_perimeter_contrast` | `VISUAL_REQUIRED` | `70` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=2, seeds 1..5` | Duplicate prompt detected within a 5-seed window at KP=2: 'A rectangle has length $l = 8\\text{ cm}$ and breadth $w = 6\\text{ cm}$. Only the length is multiplied by $3$, ' | Expand parameter pool or add anti-repeat seed diversity for KP=2 in 'gr9_mea_005' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=3, seeds 1..5` | Duplicate prompt detected within a 5-seed window at KP=3: 'All dimensions of a parallelogram are enlarged by a uniform linear scale factor $k$. Its area increases from $' | Expand parameter pool or add anti-repeat seed diversity for KP=3 in 'gr9_mea_005' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=4, seeds 2..6` | Duplicate prompt detected within a 5-seed window at KP=4: 'The cost of paving a parallelogram driveway is $\\text{R}220$. A similar project has all linear dimensions trip' | Expand parameter pool or add anti-repeat seed diversity for KP=4 in 'gr9_mea_005' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `scale_all_dims_area (KP=1, seed=2) vs ## Worked Example 2: Uniform Scaling of Area (Circle)` | Generated prompt expression '\text{cm}^2' collides with worked example expression in lesson.md (## Worked Example 2: Uniform Scaling of Area (Circle)). | Add a parameter constraint in 'gr9_mea_005' (scale_all_dims_area) to exclude the worked example expression '\text{cm}^2' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `scale_all_dims_perimeter (KP=1, seed=25) vs ## Worked Example 1: Uniform Scaling of Perimeter` | Generated prompt expression 'P=26\text{cm}' collides with worked example expression in lesson.md (## Worked Example 1: Uniform Scaling of Perimeter). | Add a parameter constraint in 'gr9_mea_005' (scale_all_dims_perimeter) to exclude the worked example expression 'P=26\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `scale_independent_factors_area (KP=3, seed=1) vs ## Worked Example 2: Uniform Scaling of Area (Circle)` | Generated prompt expression 'A=20\text{cm}^2' collides with worked example expression in lesson.md (## Worked Example 2: Uniform Scaling of Area (Circle)). | Add a parameter constraint in 'gr9_mea_005' (scale_independent_factors_area) to exclude the worked example expression 'A=20\text{cm}^2' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `scale_independent_factors_area (KP=3, seed=1) vs ## Worked Example 2: Uniform Scaling of Area (Circle)` | Generated prompt expression '\text{cm}^2' collides with worked example expression in lesson.md (## Worked Example 2: Uniform Scaling of Area (Circle)). | Add a parameter constraint in 'gr9_mea_005' (scale_independent_factors_area) to exclude the worked example expression '\text{cm}^2' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `scale_single_vs_both_area (KP=2, seed=1) vs ## Worked Example 2: Uniform Scaling of Area (Circle)` | Generated prompt expression '\text{cm}^2' collides with worked example expression in lesson.md (## Worked Example 2: Uniform Scaling of Area (Circle)). | Add a parameter constraint in 'gr9_mea_005' (scale_single_vs_both_area) to exclude the worked example expression '\text{cm}^2' from lesson.md. |
