# Axiom QA Swarm Report: `gr9_pfa_014`

**Title:** The Cartesian Plane, Plotting Points, and the Table Method  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `SHIP`  
**Audited:** 2026-12-29 11:14  
**Runtime:** 8.46s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **SHIP** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (7/7) |
| Unique Answer Ratio (200 seeds) | `0.400` (H = 6.02 bits, max share = 4.5%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `0` / `0` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **82** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **19** (False Positives: **0**)
- Spec Traps Verified: **2 / 2**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `swapped_xy_coordinates` | `PASS` | `pfa_read_coords_all_quadrants` | `-3; -1` | Exact expected feedback triggered |
| `wrong_sign_coordinate` | `PASS` | `pfa_table_method_integer` | `-1` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.400` | Shannon Entropy: `6.02` bits | Max Single-Answer Share: `4.5%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 7 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `pfa_read_coords_all_quadrants` | `VISUAL_REQUIRED` | `-1; -3` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 3 | `pfa_identify_plotted_point` | `VISUAL_REQUIRED` | `B` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 3 | `pfa_match_table_to_line` | `VISUAL_REQUIRED` | `B` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 8 | `pfa_read_coords_all_quadrants` | `VISUAL_REQUIRED` | `0; -2` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 24 | `pfa_identify_plotted_point` | `VISUAL_REQUIRED` | `A` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 1 | `pfa_identify_quadrant_or_axis` | `A` | `A` | `PASS` | Both x and y coordinates are positive, so the point lies in Quadrant I. |
| 1 | `pfa_table_method_integer` | `0` | `0` | `PASS` | Substitute x = 1 into y = x - 1: y = 1 - 1 = 0. |
| 2 | `pfa_sketch_table_method` | `(-1 ; 0) \| (0 ; -2)` | `(-1 ; 0); (0 ; -2)` | `PASS` | For y = -2x - 2, at x = -1, y = 0; at x = 0, y = -2. |
| 1 | `pfa_table_method_fraction` | `-4` | `-4` | `PASS` | Substitute x = 0 into y = (3/2)x - 4: y = 0 - 4 = -4. |
| 11 | `pfa_identify_quadrant_or_axis` | `A` | `A` | `PASS` | Since the y-coordinate is 0, the point lies on the x-axis. |
| 15 | `pfa_table_method_integer` | `(0 ; -3)` | `0; -3` | `PASS` | For y = 2x - 3, when x = 0, y = -3, giving (0 ; -3). |
| 16 | `pfa_sketch_table_method` | `(-2 ; 1) \| (0 ; -3)` | `(-2 ; 1); (0 ; -3)` | `PASS` | For y = -2x - 3, at x = -2, y = 1; at x = 0, y = -3. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

No issues found. Ready to ship.
