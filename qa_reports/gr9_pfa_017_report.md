# Axiom QA Swarm Report: `gr9_pfa_017`

**Title:** Special Lines and Points of Intersection  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Audited:** 2026-12-29 11:15  
**Runtime:** 15.97s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (1/1) |
| Unique Answer Ratio (200 seeds) | `0.395` (H = 5.81 bits, max share = 5.1%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `2` / `2` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **74** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **13** (False Positives: **0**)
- Spec Traps Verified: **2 / 2**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `swapped_xy_coordinates` | `PASS` | `pfa_intersection_point` | `-2; 2` | Exact expected feedback triggered |
| `wrong_sign_answer` | `PASS` | `pfa_origin_and_45_deg_lines` | `-1` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.395` | Shannon Entropy: `5.81` bits | Max Single-Answer Share: `5.1%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **7**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 1 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `pfa_origin_and_45_deg_lines` | `VISUAL_REQUIRED` | `y = x` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 1 | `pfa_horizontal_and_vertical_lines` | `VISUAL_REQUIRED` | `y = 4` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 1 | `pfa_mixed_special_lines_eq` | `VISUAL_REQUIRED` | `y = -4` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 2 | `pfa_mixed_special_lines_match` | `VISUAL_REQUIRED` | `B` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 1 | `pfa_intersection_point` | `VISUAL_REQUIRED` | `2; -2` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 7 | `pfa_intersection_x_equal` | `VISUAL_REQUIRED` | `1` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 8 | `pfa_origin_and_45_deg_lines` | `VISUAL_REQUIRED` | `3` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 8 | `pfa_horizontal_and_vertical_lines` | `VISUAL_REQUIRED` | `undefined` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 15 | `pfa_mixed_special_lines_eq` | `VISUAL_REQUIRED` | `x = 2` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 16 | `pfa_mixed_special_lines_match` | `VISUAL_REQUIRED` | `C` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 19 | `pfa_intersection_point` | `VISUAL_REQUIRED` | `-2; 1` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 2 | `pfa_sketch_special_lines` | `(2 ; 4)` | `(2 ; 4)` | `PASS` | Substitute x = 2 into y = 2x to get y = 4, yielding the point (2 ; 4). |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **2** (Jargon: 1, Clarity: 1, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `pfa_intersection_point (KP=4, seed=5) vs ## Worked Example 2: Finding the Point of Intersection ($y = x$ and $y = -x + 4$)` | Generated prompt expression 'y=-x+4' collides with worked example expression in lesson.md (## Worked Example 2: Finding the Point of Intersection ($y = x$ and $y = -x + 4$)). | Add a parameter constraint in 'gr9_pfa_017' (pfa_intersection_point) to exclude the worked example expression 'y=-x+4' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `pfa_sketch_special_lines (KP=4, seed=12) vs ## Worked Example 2: Finding the Point of Intersection ($y = x$ and $y = -x + 4$)` | Generated prompt expression 'y=-x+4' collides with worked example expression in lesson.md (## Worked Example 2: Finding the Point of Intersection ($y = x$ and $y = -x + 4$)). | Add a parameter constraint in 'gr9_pfa_017' (pfa_sketch_special_lines) to exclude the worked example expression 'y=-x+4' from lesson.md. |
| **MEDIUM** | EFAL Learner Persona | `efal_jargon` | `lesson.md under Key Vocabulary` | The term 'Cartesian plane' and 'ordered pair' are used extensively without being explicitly defined in the Key Vocabulary list, which can cause confusion for a Grade 9 EFAL learner. | Add bullet entries for 'Cartesian plane' and 'ordered pair' under ## Key Vocabulary. |
| **MEDIUM** | EFAL Learner Persona | `caps_notation` | `pfa_intersection_x_equal seed 7` | The prompt asks to determine the exact x-coordinate, but the lesson and formatting guidelines strongly emphasize South African semicolon form (x ; y) for all intersections and coordinates, which might create ambiguity on whether just the number or a coordinate pair is expected. | Clarify the input format in the prompt text, e.g., 'Determine the exact x-coordinate (enter just the number or value).' or align it to request the full coordinate if standard. |
