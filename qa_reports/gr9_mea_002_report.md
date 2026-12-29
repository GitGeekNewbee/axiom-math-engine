# Axiom QA Swarm Report: `gr9_mea_002`

**Title:** Area and Perimeter of a Rhombus  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Audited:** 2026-12-29 12:59  
**Runtime:** 30.85s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (0/0) |
| Unique Answer Ratio (200 seeds) | `0.355` (H = 5.75 bits, max share = 7.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `12` / `0` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **64** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **0** (False Positives: **0**)
- Spec Traps Verified: **4 / 4**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `forgot_half_in_diagonal_formula` | `PASS` | `rhomb_area_full_diagonals` | `1728` | Exact expected feedback triggered |
| `used_half_diagonals_as_full` | `PASS` | `rhomb_area_half_diagonals` | `35` | Exact expected feedback triggered |
| `forgot_to_double_pythagoras_half_diagonal` | `PASS` | `rhomb_pythagoras_area` | `12` | Exact expected feedback triggered |
| `used_side_as_height` | `PASS` | `rhomb_area_base_height` | `196` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.355` | Shannon Entropy: `5.75` bits | Max Single-Answer Share: `7.0%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **252**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 0 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `rhomb_area_full_diagonals` | `VISUAL_REQUIRED` | `864` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 2 | `rhomb_area_base_height` | `VISUAL_REQUIRED` | `112` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 1 | `rhomb_area_half_diagonals` | `VISUAL_REQUIRED` | `140` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 2 | `rhomb_perimeter_from_side` | `VISUAL_REQUIRED` | `28` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 1 | `rhomb_reverse_diagonal` | `VISUAL_REQUIRED` | `22` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 2 | `rhomb_equate_formulas_height` | `VISUAL_REQUIRED` | `33,6` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 1 | `rhomb_pythagoras_area` | `VISUAL_REQUIRED` | `24` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 2 | `rhomb_pythagoras_second_diag` | `VISUAL_REQUIRED` | `16` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 15 | `rhomb_area_full_diagonals` | `VISUAL_REQUIRED` | `216` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 16 | `rhomb_area_base_height` | `VISUAL_REQUIRED` | `165` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 15 | `rhomb_area_half_diagonals` | `VISUAL_REQUIRED` | `70` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 16 | `rhomb_perimeter_from_side` | `VISUAL_REQUIRED` | `38` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `rhomb_area_base_height (KP=1, seed=2) vs ## Worked Example 1: Area Using Full Diagonals` | Generated prompt expression '\text{cm}^2' collides with worked example expression in lesson.md (## Worked Example 1: Area Using Full Diagonals). | Add a parameter constraint in 'gr9_mea_002' (rhomb_area_base_height) to exclude the worked example expression '\text{cm}^2' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `rhomb_area_full_diagonals (KP=1, seed=1) vs ## Worked Example 1: Area Using Full Diagonals` | Generated prompt expression '\text{cm}^2' collides with worked example expression in lesson.md (## Worked Example 1: Area Using Full Diagonals). | Add a parameter constraint in 'gr9_mea_002' (rhomb_area_full_diagonals) to exclude the worked example expression '\text{cm}^2' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `rhomb_area_full_diagonals (KP=1, seed=13) vs ## Worked Example 4: Rhombus + Pythagoras` | Generated prompt expression 's=13\text{cm}' collides with worked example expression in lesson.md (## Worked Example 4: Rhombus + Pythagoras). | Add a parameter constraint in 'gr9_mea_002' (rhomb_area_full_diagonals) to exclude the worked example expression 's=13\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `rhomb_area_full_diagonals (KP=1, seed=3) vs ## Worked Example 3: Equating Both Area Formulas to Find Height` | Generated prompt expression 's=5\text{cm}' collides with worked example expression in lesson.md (## Worked Example 3: Equating Both Area Formulas to Find Height). | Add a parameter constraint in 'gr9_mea_002' (rhomb_area_full_diagonals) to exclude the worked example expression 's=5\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `rhomb_area_half_diagonals (KP=2, seed=1) vs ## Worked Example 1: Area Using Full Diagonals` | Generated prompt expression '\text{cm}^2' collides with worked example expression in lesson.md (## Worked Example 1: Area Using Full Diagonals). | Add a parameter constraint in 'gr9_mea_002' (rhomb_area_half_diagonals) to exclude the worked example expression '\text{cm}^2' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `rhomb_area_half_diagonals (KP=2, seed=15) vs ## Worked Example 2: Area From Labelled Half-Diagonals` | Generated prompt expression 'QO=7\text{cm}' collides with worked example expression in lesson.md (## Worked Example 2: Area From Labelled Half-Diagonals). | Add a parameter constraint in 'gr9_mea_002' (rhomb_area_half_diagonals) to exclude the worked example expression 'QO=7\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `rhomb_pythagoras_area (KP=4, seed=1) vs ## Worked Example 1: Area Using Full Diagonals` | Generated prompt expression '\text{cm}^2' collides with worked example expression in lesson.md (## Worked Example 1: Area Using Full Diagonals). | Add a parameter constraint in 'gr9_mea_002' (rhomb_pythagoras_area) to exclude the worked example expression '\text{cm}^2' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `rhomb_pythagoras_area (KP=4, seed=1) vs ## Worked Example 3: Equating Both Area Formulas to Find Height` | Generated prompt expression 's=5\text{cm}' collides with worked example expression in lesson.md (## Worked Example 3: Equating Both Area Formulas to Find Height). | Add a parameter constraint in 'gr9_mea_002' (rhomb_pythagoras_area) to exclude the worked example expression 's=5\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `rhomb_pythagoras_area (KP=4, seed=27) vs ## Worked Example 4: Rhombus + Pythagoras` | Generated prompt expression 's=13\text{cm}' collides with worked example expression in lesson.md (## Worked Example 4: Rhombus + Pythagoras). | Add a parameter constraint in 'gr9_mea_002' (rhomb_pythagoras_area) to exclude the worked example expression 's=13\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `rhomb_pythagoras_second_diag (KP=4, seed=26) vs ## Worked Example 3: Equating Both Area Formulas to Find Height` | Generated prompt expression 's=5\text{cm}' collides with worked example expression in lesson.md (## Worked Example 3: Equating Both Area Formulas to Find Height). | Add a parameter constraint in 'gr9_mea_002' (rhomb_pythagoras_second_diag) to exclude the worked example expression 's=5\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `rhomb_pythagoras_second_diag (KP=4, seed=6) vs ## Worked Example 4: Rhombus + Pythagoras` | Generated prompt expression 's=13\text{cm}' collides with worked example expression in lesson.md (## Worked Example 4: Rhombus + Pythagoras). | Add a parameter constraint in 'gr9_mea_002' (rhomb_pythagoras_second_diag) to exclude the worked example expression 's=13\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `rhomb_reverse_diagonal (KP=3, seed=43) vs ## Worked Example 1: Area Using Full Diagonals` | Generated prompt expression 'KM=10\text{cm}' collides with worked example expression in lesson.md (## Worked Example 1: Area Using Full Diagonals). | Add a parameter constraint in 'gr9_mea_002' (rhomb_reverse_diagonal) to exclude the worked example expression 'KM=10\text{cm}' from lesson.md. |
