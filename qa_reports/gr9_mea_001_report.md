# Axiom QA Swarm Report: `gr9_mea_001`

**Title:** Area and Perimeter of a Parallelogram  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Audited:** 2026-12-29 12:58  
**Runtime:** 13.06s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (0/0) |
| Unique Answer Ratio (200 seeds) | `0.415` (H = 6.04 bits, max share = 5.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `29` / `0` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **68** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **0** (False Positives: **0**)
- Spec Traps Verified: **4 / 4**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `used_slant_side_as_height` | `PASS` | `para_area_internal_alt` | `54` | Exact expected feedback triggered |
| `confused_perimeter_and_area` | `PASS` | `para_area_internal_alt` | `30` | Exact expected feedback triggered |
| `forgot_unit_conversion` | `PASS` | `para_area_unit_conversion` | `840` | Exact expected feedback triggered |
| `multiplied_instead_of_divided` | `PASS` | `para_reverse_missing_dim` | `1764` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.415` | Shannon Entropy: `6.04` bits | Max Single-Answer Share: `5.0%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **247**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 0 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `para_area_internal_alt` | `VISUAL_REQUIRED` | `36` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 2 | `para_area_external_alt` | `VISUAL_REQUIRED` | `96` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 1 | `para_perimeter_with_height_distractor` | `VISUAL_REQUIRED` | `56` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 2 | `para_area_unit_conversion` | `VISUAL_REQUIRED` | `84` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 1 | `para_reverse_missing_dim` | `VISUAL_REQUIRED` | `9` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 2 | `para_two_altitudes` | `VISUAL_REQUIRED` | `7` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 1 | `para_pythagoras_area` | `VISUAL_REQUIRED` | `624` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 2 | `para_flooring_cost` | `VISUAL_REQUIRED` | `5610` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 15 | `para_area_internal_alt` | `VISUAL_REQUIRED` | `102` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 16 | `para_area_external_alt` | `VISUAL_REQUIRED` | `85` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 15 | `para_perimeter_with_height_distractor` | `VISUAL_REQUIRED` | `38` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 16 | `para_area_unit_conversion` | `VISUAL_REQUIRED` | `13,5` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `para_area_external_alt (KP=1, seed=12) vs ## Worked Example 4: Using Pythagoras to Find Height First` | Generated prompt expression 'b=14\text{cm}' collides with worked example expression in lesson.md (## Worked Example 4: Using Pythagoras to Find Height First). | Add a parameter constraint in 'gr9_mea_001' (para_area_external_alt) to exclude the worked example expression 'b=14\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `para_area_external_alt (KP=1, seed=18) vs ## Worked Example 1: Direct Area With Slant-Side Distractor` | Generated prompt expression 'b=11\text{cm}' collides with worked example expression in lesson.md (## Worked Example 1: Direct Area With Slant-Side Distractor). | Add a parameter constraint in 'gr9_mea_001' (para_area_external_alt) to exclude the worked example expression 'b=11\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `para_area_external_alt (KP=1, seed=18) vs ## Worked Example 1: Direct Area With Slant-Side Distractor` | Generated prompt expression 'h=4\text{cm}' collides with worked example expression in lesson.md (## Worked Example 1: Direct Area With Slant-Side Distractor). | Add a parameter constraint in 'gr9_mea_001' (para_area_external_alt) to exclude the worked example expression 'h=4\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `para_area_external_alt (KP=1, seed=24) vs ## Worked Example 2: External Height and Unit Conversion` | Generated prompt expression 'b=12\text{cm}' collides with worked example expression in lesson.md (## Worked Example 2: External Height and Unit Conversion). | Add a parameter constraint in 'gr9_mea_001' (para_area_external_alt) to exclude the worked example expression 'b=12\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `para_area_external_alt (KP=1, seed=8) vs ## Worked Example 1: Direct Area With Slant-Side Distractor` | Generated prompt expression '\text{cm}^2' collides with worked example expression in lesson.md (## Worked Example 1: Direct Area With Slant-Side Distractor). | Add a parameter constraint in 'gr9_mea_001' (para_area_external_alt) to exclude the worked example expression '\text{cm}^2' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `para_area_external_alt (KP=1, seed=8) vs ## Worked Example 2: External Height and Unit Conversion` | Generated prompt expression 's=7\text{cm}' collides with worked example expression in lesson.md (## Worked Example 2: External Height and Unit Conversion). | Add a parameter constraint in 'gr9_mea_001' (para_area_external_alt) to exclude the worked example expression 's=7\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `para_area_internal_alt (KP=1, seed=1) vs ## Worked Example 1: Direct Area With Slant-Side Distractor` | Generated prompt expression 'h=4\text{cm}' collides with worked example expression in lesson.md (## Worked Example 1: Direct Area With Slant-Side Distractor). | Add a parameter constraint in 'gr9_mea_001' (para_area_internal_alt) to exclude the worked example expression 'h=4\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `para_area_internal_alt (KP=1, seed=1) vs ## Worked Example 1: Direct Area With Slant-Side Distractor` | Generated prompt expression 's=6\text{cm}' collides with worked example expression in lesson.md (## Worked Example 1: Direct Area With Slant-Side Distractor). | Add a parameter constraint in 'gr9_mea_001' (para_area_internal_alt) to exclude the worked example expression 's=6\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `para_area_internal_alt (KP=1, seed=1) vs ## Worked Example 1: Direct Area With Slant-Side Distractor` | Generated prompt expression '\text{cm}^2' collides with worked example expression in lesson.md (## Worked Example 1: Direct Area With Slant-Side Distractor). | Add a parameter constraint in 'gr9_mea_001' (para_area_internal_alt) to exclude the worked example expression '\text{cm}^2' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `para_area_internal_alt (KP=1, seed=21) vs ## Worked Example 4: Using Pythagoras to Find Height First` | Generated prompt expression 'b=14\text{cm}' collides with worked example expression in lesson.md (## Worked Example 4: Using Pythagoras to Find Height First). | Add a parameter constraint in 'gr9_mea_001' (para_area_internal_alt) to exclude the worked example expression 'b=14\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `para_area_internal_alt (KP=1, seed=9) vs ## Worked Example 2: External Height and Unit Conversion` | Generated prompt expression 'b=12\text{cm}' collides with worked example expression in lesson.md (## Worked Example 2: External Height and Unit Conversion). | Add a parameter constraint in 'gr9_mea_001' (para_area_internal_alt) to exclude the worked example expression 'b=12\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `para_area_internal_alt (KP=1, seed=9) vs ## Worked Example 2: External Height and Unit Conversion` | Generated prompt expression 's=7\text{cm}' collides with worked example expression in lesson.md (## Worked Example 2: External Height and Unit Conversion). | Add a parameter constraint in 'gr9_mea_001' (para_area_internal_alt) to exclude the worked example expression 's=7\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `para_area_unit_conversion (KP=2, seed=14) vs ## Worked Example 1: Direct Area With Slant-Side Distractor` | Generated prompt expression 'h=4\text{cm}' collides with worked example expression in lesson.md (## Worked Example 1: Direct Area With Slant-Side Distractor). | Add a parameter constraint in 'gr9_mea_001' (para_area_unit_conversion) to exclude the worked example expression 'h=4\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `para_area_unit_conversion (KP=2, seed=14) vs ## Worked Example 2: External Height and Unit Conversion` | Generated prompt expression 's=7\text{cm}' collides with worked example expression in lesson.md (## Worked Example 2: External Height and Unit Conversion). | Add a parameter constraint in 'gr9_mea_001' (para_area_unit_conversion) to exclude the worked example expression 's=7\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `para_area_unit_conversion (KP=2, seed=18) vs ## Worked Example 2: External Height and Unit Conversion` | Generated prompt expression 'b=12\text{cm}' collides with worked example expression in lesson.md (## Worked Example 2: External Height and Unit Conversion). | Add a parameter constraint in 'gr9_mea_001' (para_area_unit_conversion) to exclude the worked example expression 'b=12\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `para_area_unit_conversion (KP=2, seed=2) vs ## Worked Example 1: Direct Area With Slant-Side Distractor` | Generated prompt expression '\text{cm}^2' collides with worked example expression in lesson.md (## Worked Example 1: Direct Area With Slant-Side Distractor). | Add a parameter constraint in 'gr9_mea_001' (para_area_unit_conversion) to exclude the worked example expression '\text{cm}^2' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `para_area_unit_conversion (KP=2, seed=2) vs ## Worked Example 4: Using Pythagoras to Find Height First` | Generated prompt expression 'b=14\text{cm}' collides with worked example expression in lesson.md (## Worked Example 4: Using Pythagoras to Find Height First). | Add a parameter constraint in 'gr9_mea_001' (para_area_unit_conversion) to exclude the worked example expression 'b=14\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `para_area_unit_conversion (KP=2, seed=22) vs ## Worked Example 1: Direct Area With Slant-Side Distractor` | Generated prompt expression 's=6\text{cm}' collides with worked example expression in lesson.md (## Worked Example 1: Direct Area With Slant-Side Distractor). | Add a parameter constraint in 'gr9_mea_001' (para_area_unit_conversion) to exclude the worked example expression 's=6\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `para_area_unit_conversion (KP=2, seed=34) vs ## Worked Example 1: Direct Area With Slant-Side Distractor` | Generated prompt expression 'b=11\text{cm}' collides with worked example expression in lesson.md (## Worked Example 1: Direct Area With Slant-Side Distractor). | Add a parameter constraint in 'gr9_mea_001' (para_area_unit_conversion) to exclude the worked example expression 'b=11\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `para_area_unit_conversion (KP=2, seed=42) vs ## Worked Example 2: External Height and Unit Conversion` | Generated prompt expression 'h=50\text{mm}' collides with worked example expression in lesson.md (## Worked Example 2: External Height and Unit Conversion). | Add a parameter constraint in 'gr9_mea_001' (para_area_unit_conversion) to exclude the worked example expression 'h=50\text{mm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `para_perimeter_with_height_distractor (KP=2, seed=15) vs ## Worked Example 2: External Height and Unit Conversion` | Generated prompt expression 'b=12\text{cm}' collides with worked example expression in lesson.md (## Worked Example 2: External Height and Unit Conversion). | Add a parameter constraint in 'gr9_mea_001' (para_perimeter_with_height_distractor) to exclude the worked example expression 'b=12\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `para_perimeter_with_height_distractor (KP=2, seed=15) vs ## Worked Example 2: External Height and Unit Conversion` | Generated prompt expression 's=7\text{cm}' collides with worked example expression in lesson.md (## Worked Example 2: External Height and Unit Conversion). | Add a parameter constraint in 'gr9_mea_001' (para_perimeter_with_height_distractor) to exclude the worked example expression 's=7\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `para_perimeter_with_height_distractor (KP=2, seed=21) vs ## Worked Example 4: Using Pythagoras to Find Height First` | Generated prompt expression 'b=14\text{cm}' collides with worked example expression in lesson.md (## Worked Example 4: Using Pythagoras to Find Height First). | Add a parameter constraint in 'gr9_mea_001' (para_perimeter_with_height_distractor) to exclude the worked example expression 'b=14\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `para_pythagoras_area (KP=4, seed=3) vs ## Worked Example 1: Direct Area With Slant-Side Distractor` | Generated prompt expression '\text{cm}^2' collides with worked example expression in lesson.md (## Worked Example 1: Direct Area With Slant-Side Distractor). | Add a parameter constraint in 'gr9_mea_001' (para_pythagoras_area) to exclude the worked example expression '\text{cm}^2' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `para_pythagoras_area (KP=4, seed=3) vs ## Worked Example 2: External Height and Unit Conversion` | Generated prompt expression 'b=12\text{cm}' collides with worked example expression in lesson.md (## Worked Example 2: External Height and Unit Conversion). | Add a parameter constraint in 'gr9_mea_001' (para_pythagoras_area) to exclude the worked example expression 'b=12\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `para_pythagoras_area (KP=4, seed=9) vs ## Worked Example 4: Using Pythagoras to Find Height First` | Generated prompt expression 's=13\text{cm}' collides with worked example expression in lesson.md (## Worked Example 4: Using Pythagoras to Find Height First). | Add a parameter constraint in 'gr9_mea_001' (para_pythagoras_area) to exclude the worked example expression 's=13\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `para_reverse_missing_dim (KP=3, seed=1) vs ## Worked Example 4: Using Pythagoras to Find Height First` | Generated prompt expression 'b=14\text{cm}' collides with worked example expression in lesson.md (## Worked Example 4: Using Pythagoras to Find Height First). | Add a parameter constraint in 'gr9_mea_001' (para_reverse_missing_dim) to exclude the worked example expression 'b=14\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `para_reverse_missing_dim (KP=3, seed=21) vs ## Worked Example 2: External Height and Unit Conversion` | Generated prompt expression 'b=12\text{cm}' collides with worked example expression in lesson.md (## Worked Example 2: External Height and Unit Conversion). | Add a parameter constraint in 'gr9_mea_001' (para_reverse_missing_dim) to exclude the worked example expression 'b=12\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `para_reverse_missing_dim (KP=3, seed=5) vs ## Worked Example 1: Direct Area With Slant-Side Distractor` | Generated prompt expression 'b=11\text{cm}' collides with worked example expression in lesson.md (## Worked Example 1: Direct Area With Slant-Side Distractor). | Add a parameter constraint in 'gr9_mea_001' (para_reverse_missing_dim) to exclude the worked example expression 'b=11\text{cm}' from lesson.md. |
