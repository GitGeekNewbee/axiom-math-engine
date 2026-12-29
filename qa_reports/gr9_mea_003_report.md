# Axiom QA Swarm Report: `gr9_mea_003`

**Title:** Area and Perimeter of a Kite  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Audited:** 2026-12-29 12:59  
**Runtime:** 28.99s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (0/0) |
| Unique Answer Ratio (200 seeds) | `0.400` (H = 6.03 bits, max share = 4.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `22` / `0` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **64** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **0** (False Positives: **0**)
- Spec Traps Verified: **4 / 4**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `forgot_half_in_diagonal_formula` | `PASS` | `kite_area_full_diagonals` | `308` | Exact expected feedback triggered |
| `doubled_asymmetric_main_segment` | `PASS` | `kite_area_from_segments` | `24` | Exact expected feedback triggered |
| `used_adjacent_sides_for_area` | `PASS` | `kite_area_full_diagonals` | `153` | Exact expected feedback triggered |
| `perimeter_added_sides_once` | `PASS` | `kite_perimeter_adjacent_sides` | `23` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.400` | Shannon Entropy: `6.03` bits | Max Single-Answer Share: `4.0%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **273**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 0 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `kite_area_full_diagonals` | `VISUAL_REQUIRED` | `154` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 2 | `kite_area_full_diagonals_vertical` | `VISUAL_REQUIRED` | `160` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 1 | `kite_area_from_segments` | `VISUAL_REQUIRED` | `48` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 2 | `kite_perimeter_adjacent_sides` | `VISUAL_REQUIRED` | `46` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 1 | `kite_reverse_full_diagonal` | `VISUAL_REQUIRED` | `14` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 2 | `kite_reverse_lower_segment` | `VISUAL_REQUIRED` | `10` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 1 | `kite_double_pythagoras_area` | `VISUAL_REQUIRED` | `252` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 2 | `kite_double_pythagoras_main_diag` | `VISUAL_REQUIRED` | `42` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 15 | `kite_area_full_diagonals` | `VISUAL_REQUIRED` | `126` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 16 | `kite_area_full_diagonals_vertical` | `VISUAL_REQUIRED` | `102` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 15 | `kite_area_from_segments` | `VISUAL_REQUIRED` | `112` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 16 | `kite_perimeter_adjacent_sides` | `VISUAL_REQUIRED` | `43` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `kite_area_from_segments (KP=2, seed=1) vs ## Worked Example 1: Direct Area With Outer-Side Distractors` | Generated prompt expression '\text{cm}^2' collides with worked example expression in lesson.md (## Worked Example 1: Direct Area With Outer-Side Distractors). | Add a parameter constraint in 'gr9_mea_003' (kite_area_from_segments) to exclude the worked example expression '\text{cm}^2' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `kite_area_full_diagonals (KP=1, seed=1) vs ## Worked Example 1: Direct Area With Outer-Side Distractors` | Generated prompt expression '\text{cm}^2' collides with worked example expression in lesson.md (## Worked Example 1: Direct Area With Outer-Side Distractors). | Add a parameter constraint in 'gr9_mea_003' (kite_area_full_diagonals) to exclude the worked example expression '\text{cm}^2' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `kite_area_full_diagonals (KP=1, seed=1) vs ## Worked Example 4: Kite + Double Pythagoras` | Generated prompt expression 'b=17\text{cm}' collides with worked example expression in lesson.md (## Worked Example 4: Kite + Double Pythagoras). | Add a parameter constraint in 'gr9_mea_003' (kite_area_full_diagonals) to exclude the worked example expression 'b=17\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `kite_area_full_diagonals (KP=1, seed=3) vs ## Worked Example 1: Direct Area With Outer-Side Distractors` | Generated prompt expression 'a=7\text{cm}' collides with worked example expression in lesson.md (## Worked Example 1: Direct Area With Outer-Side Distractors). | Add a parameter constraint in 'gr9_mea_003' (kite_area_full_diagonals) to exclude the worked example expression 'a=7\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `kite_area_full_diagonals (KP=1, seed=5) vs ## Worked Example 1: Direct Area With Outer-Side Distractors` | Generated prompt expression 'LN=10\text{cm}' collides with worked example expression in lesson.md (## Worked Example 1: Direct Area With Outer-Side Distractors). | Add a parameter constraint in 'gr9_mea_003' (kite_area_full_diagonals) to exclude the worked example expression 'LN=10\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `kite_area_full_diagonals_vertical (KP=1, seed=14) vs ## Worked Example 1: Direct Area With Outer-Side Distractors` | Generated prompt expression 'a=7\text{cm}' collides with worked example expression in lesson.md (## Worked Example 1: Direct Area With Outer-Side Distractors). | Add a parameter constraint in 'gr9_mea_003' (kite_area_full_diagonals_vertical) to exclude the worked example expression 'a=7\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `kite_area_full_diagonals_vertical (KP=1, seed=2) vs ## Worked Example 1: Direct Area With Outer-Side Distractors` | Generated prompt expression '\text{cm}^2' collides with worked example expression in lesson.md (## Worked Example 1: Direct Area With Outer-Side Distractors). | Add a parameter constraint in 'gr9_mea_003' (kite_area_full_diagonals_vertical) to exclude the worked example expression '\text{cm}^2' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `kite_area_full_diagonals_vertical (KP=1, seed=2) vs ## Worked Example 4: Kite + Double Pythagoras` | Generated prompt expression 'b=17\text{cm}' collides with worked example expression in lesson.md (## Worked Example 4: Kite + Double Pythagoras). | Add a parameter constraint in 'gr9_mea_003' (kite_area_full_diagonals_vertical) to exclude the worked example expression 'b=17\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `kite_area_full_diagonals_vertical (KP=1, seed=30) vs ## Worked Example 1: Direct Area With Outer-Side Distractors` | Generated prompt expression 'KM=15\text{cm}' collides with worked example expression in lesson.md (## Worked Example 1: Direct Area With Outer-Side Distractors). | Add a parameter constraint in 'gr9_mea_003' (kite_area_full_diagonals_vertical) to exclude the worked example expression 'KM=15\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `kite_area_full_diagonals_vertical (KP=1, seed=6) vs ## Worked Example 4: Kite + Double Pythagoras` | Generated prompt expression 'a=10\text{cm}' collides with worked example expression in lesson.md (## Worked Example 4: Kite + Double Pythagoras). | Add a parameter constraint in 'gr9_mea_003' (kite_area_full_diagonals_vertical) to exclude the worked example expression 'a=10\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `kite_double_pythagoras_area (KP=4, seed=1) vs ## Worked Example 1: Direct Area With Outer-Side Distractors` | Generated prompt expression '\text{cm}^2' collides with worked example expression in lesson.md (## Worked Example 1: Direct Area With Outer-Side Distractors). | Add a parameter constraint in 'gr9_mea_003' (kite_double_pythagoras_area) to exclude the worked example expression '\text{cm}^2' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `kite_double_pythagoras_area (KP=4, seed=23) vs ## Worked Example 4: Kite + Double Pythagoras` | Generated prompt expression 'a=10\text{cm}' collides with worked example expression in lesson.md (## Worked Example 4: Kite + Double Pythagoras). | Add a parameter constraint in 'gr9_mea_003' (kite_double_pythagoras_area) to exclude the worked example expression 'a=10\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `kite_double_pythagoras_area (KP=4, seed=23) vs ## Worked Example 4: Kite + Double Pythagoras` | Generated prompt expression 'b=17\text{cm}' collides with worked example expression in lesson.md (## Worked Example 4: Kite + Double Pythagoras). | Add a parameter constraint in 'gr9_mea_003' (kite_double_pythagoras_area) to exclude the worked example expression 'b=17\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `kite_double_pythagoras_main_diag (KP=4, seed=8) vs ## Worked Example 4: Kite + Double Pythagoras` | Generated prompt expression 'a=10\text{cm}' collides with worked example expression in lesson.md (## Worked Example 4: Kite + Double Pythagoras). | Add a parameter constraint in 'gr9_mea_003' (kite_double_pythagoras_main_diag) to exclude the worked example expression 'a=10\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `kite_double_pythagoras_main_diag (KP=4, seed=8) vs ## Worked Example 4: Kite + Double Pythagoras` | Generated prompt expression 'b=17\text{cm}' collides with worked example expression in lesson.md (## Worked Example 4: Kite + Double Pythagoras). | Add a parameter constraint in 'gr9_mea_003' (kite_double_pythagoras_main_diag) to exclude the worked example expression 'b=17\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `kite_perimeter_adjacent_sides (KP=2, seed=2) vs ## Worked Example 1: Direct Area With Outer-Side Distractors` | Generated prompt expression 'a=7\text{cm}' collides with worked example expression in lesson.md (## Worked Example 1: Direct Area With Outer-Side Distractors). | Add a parameter constraint in 'gr9_mea_003' (kite_perimeter_adjacent_sides) to exclude the worked example expression 'a=7\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `kite_perimeter_adjacent_sides (KP=2, seed=36) vs ## Worked Example 4: Kite + Double Pythagoras` | Generated prompt expression 'b=17\text{cm}' collides with worked example expression in lesson.md (## Worked Example 4: Kite + Double Pythagoras). | Add a parameter constraint in 'gr9_mea_003' (kite_perimeter_adjacent_sides) to exclude the worked example expression 'b=17\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `kite_perimeter_adjacent_sides (KP=2, seed=38) vs ## Worked Example 1: Direct Area With Outer-Side Distractors` | Generated prompt expression 'b=11\text{cm}' collides with worked example expression in lesson.md (## Worked Example 1: Direct Area With Outer-Side Distractors). | Add a parameter constraint in 'gr9_mea_003' (kite_perimeter_adjacent_sides) to exclude the worked example expression 'b=11\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `kite_perimeter_adjacent_sides (KP=2, seed=50) vs ## Worked Example 4: Kite + Double Pythagoras` | Generated prompt expression 'a=10\text{cm}' collides with worked example expression in lesson.md (## Worked Example 4: Kite + Double Pythagoras). | Add a parameter constraint in 'gr9_mea_003' (kite_perimeter_adjacent_sides) to exclude the worked example expression 'a=10\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `kite_reverse_full_diagonal (KP=3, seed=7) vs ## Worked Example 1: Direct Area With Outer-Side Distractors` | Generated prompt expression 'LN=10\text{cm}' collides with worked example expression in lesson.md (## Worked Example 1: Direct Area With Outer-Side Distractors). | Add a parameter constraint in 'gr9_mea_003' (kite_reverse_full_diagonal) to exclude the worked example expression 'LN=10\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `kite_reverse_lower_segment (KP=3, seed=10) vs ## Worked Example 3: Reverse-Solving a Lower Main Segment` | Generated prompt expression 'p=6\text{cm}' collides with worked example expression in lesson.md (## Worked Example 3: Reverse-Solving a Lower Main Segment). | Add a parameter constraint in 'gr9_mea_003' (kite_reverse_lower_segment) to exclude the worked example expression 'p=6\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `kite_reverse_lower_segment (KP=3, seed=2) vs ## Worked Example 2: Asymmetric Main Segments and Bisected Cross Diagonal` | Generated prompt expression 'p=4\text{cm}' collides with worked example expression in lesson.md (## Worked Example 2: Asymmetric Main Segments and Bisected Cross Diagonal). | Add a parameter constraint in 'gr9_mea_003' (kite_reverse_lower_segment) to exclude the worked example expression 'p=4\text{cm}' from lesson.md. |
