# Axiom QA Swarm Report: `gr9_ssg_001`

**Title:** Triangles and Exterior Angle of a Triangle  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `BLOCK`  
**Audited:** 2026-12-15 14:30  
**Runtime:** 87.00s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **BLOCK** |
| Deterministic Pass (Agents 1 & 2) | `FAIL` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.700` (H = 5.65 bits, max share = 5.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `28` / `1` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **112** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **4** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `exterior_adjacent_confusion` | `PASS` | `exterior_angle_find_int_sr` | `72` | Exact expected feedback triggered |
| `isosceles_forgot_divide_by_two` | `PASS` | `triangle_isosceles_find_base_calc` | `124` | Exact expected feedback triggered |
| `triangle_sum_used_360` | `PASS` | `triangle_interior_sum_sr` | `246` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.700` | Shannon Entropy: `5.65` bits | Max Single-Answer Share: `5.0%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **1**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.6-flash`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `triangle_interior_sum_sr` | `66 \| sum of ∠s in △` | `66 \| sum of ∠s in △` | `PASS` | Sum of interior angles of a triangle is 180°. y = 180 - (44 + 70) = 66. |
| 2 | `triangle_right_angle_sr` | `41 \| sum of ∠s in △` | `41 \| sum of ∠s in △` | `PASS` | Sum of interior angles of a triangle is 180°. k = 180 - 90 - 49 = 41. |
| 3 | `triangle_equilateral_algebra_sr` | `20 \| equilateral △` | `20 \| equilateral △` | `PASS` | Each interior angle of an equilateral triangle is 60°. 2x + 20 = 60 => x = 20. |
| 1 | `isosceles_base_algebra_sr` | `30 \| ∠s opp. equal sides` | `30 \| ∠s opp. equal sides` | `PASS` | Angles opposite equal sides are equal: 3y - 20 = 70 => 3y = 90 => y = 30. |
| 2 | `isosceles_converse_side_sr` | `5 \| sides opp. equal ∠s` | `5 \| sides opp. equal ∠s` | `PASS` | Sides opposite equal angles are equal: DE = DF => 3m - 3 = 12 => m = 5. |
| 1 | `exterior_angle_find_ext_sr` | `108 \| ext. ∠ of △` | `108 \| ext. ∠ of △` | `PASS` | Exterior angle of a triangle equals the sum of two opposite interior angles: x = 66 + 42 = 108. |
| 2 | `exterior_angle_find_int_sr` | `52 \| ext. ∠ of △` | `52 \| ext. ∠ of △` | `PASS` | Exterior angle equals the sum of two opposite interior angles: 108 = 56 + a => a = 52. |
| 1 | `triangle_ext_algebraic_sr` | `28 \| ext. ∠ of △` | `28 \| ext. ∠ of △` | `PASS` | 3x + 30 = (x + 26) + (x + 32) => 3x + 30 = 2x + 58 => x = 28. |
| 2 | `triangle_isosceles_find_base_calc` | `62` | `62` | `PASS` | Base angles are equal. 2y + 56 = 180 => 2y = 124 => y = 62. |
| 3 | `triangle_sum_algebraic_sr` | `38 \| sum of ∠s in △` | `38 \| sum of ∠s in △` | `PASS` | Sum of interior angles is 180°: (2k - 6) + k + 72 = 180 => 3k + 66 = 180 => k = 38. |
| 6 | `triangle_equilateral_algebra_sr` | `18 \| equilateral △` | `18 \| equilateral △` | `PASS` | Each interior angle of an equilateral triangle is 60°. 2k + 24 = 60 => k = 18. |
| 15 | `isosceles_base_algebra_sr` | `20 \| ∠s opp. equal sides` | `20 \| ∠s opp. equal sides` | `PASS` | Angles opposite equal sides are equal: 3a - 2 = 58 => 3a = 60 => a = 20. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **2** (Jargon: 1, Clarity: 0, Cognitive Leaps: 1)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **2** (CAPS Notation: 1, Depth & Scaffolding: 0, Distractors & Solutions: 1)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | Adversarial Grader | `missing_degree_symbol_enforcement` | `exterior_angle_find_ext_sr (KP=3, seed=1)` | [exterior_angle_find_ext_sr] Grader falsely marked degree-less angle submission (bare_degreeless='[{"row_id": "r1", "statement": "108", "reason": "ext. ∠ of △"}]') as CORRECT instead of returning 'MISSING_DEGREE_SYMBOL'. | Enforce strict '°' grading with diagnostic code 'MISSING_DEGREE_SYMBOL' on angle task 'exterior_angle_find_ext_sr' while keeping side lengths (cm/m/mm) and side counts (n) degree-free. |
| **HIGH** | Adversarial Grader | `missing_degree_symbol_enforcement` | `exterior_angle_find_int_sr (KP=3, seed=2)` | [exterior_angle_find_int_sr] Grader falsely marked degree-less angle submission (bare_degreeless='[{"row_id": "r1", "statement": "52", "reason": "ext. ∠ of △"}]') as CORRECT instead of returning 'MISSING_DEGREE_SYMBOL'. | Enforce strict '°' grading with diagnostic code 'MISSING_DEGREE_SYMBOL' on angle task 'exterior_angle_find_int_sr' while keeping side lengths (cm/m/mm) and side counts (n) degree-free. |
| **HIGH** | Adversarial Grader | `missing_degree_symbol_enforcement` | `isosceles_base_algebra_sr (KP=2, seed=1)` | [isosceles_base_algebra_sr] Grader falsely marked degree-less angle submission (bare_degreeless='[{"row_id": "r1", "statement": "30", "reason": "∠s opp. equal sides"}]') as CORRECT instead of returning 'MISSING_DEGREE_SYMBOL'. | Enforce strict '°' grading with diagnostic code 'MISSING_DEGREE_SYMBOL' on angle task 'isosceles_base_algebra_sr' while keeping side lengths (cm/m/mm) and side counts (n) degree-free. |
| **HIGH** | Adversarial Grader | `missing_degree_symbol_enforcement` | `triangle_equilateral_algebra_sr (KP=1, seed=3)` | [triangle_equilateral_algebra_sr] Grader falsely marked degree-less angle submission (bare_degreeless='[{"row_id": "r1", "statement": "20", "reason": "equilateral △"}]') as CORRECT instead of returning 'MISSING_DEGREE_SYMBOL'. | Enforce strict '°' grading with diagnostic code 'MISSING_DEGREE_SYMBOL' on angle task 'triangle_equilateral_algebra_sr' while keeping side lengths (cm/m/mm) and side counts (n) degree-free. |
| **HIGH** | Adversarial Grader | `missing_degree_symbol_enforcement` | `triangle_ext_algebraic_sr (KP=4, seed=1)` | [triangle_ext_algebraic_sr] Grader falsely marked degree-less angle submission (bare_degreeless='[{"row_id": "r1", "statement": "28", "reason": "ext. ∠ of △"}]') as CORRECT instead of returning 'MISSING_DEGREE_SYMBOL'. | Enforce strict '°' grading with diagnostic code 'MISSING_DEGREE_SYMBOL' on angle task 'triangle_ext_algebraic_sr' while keeping side lengths (cm/m/mm) and side counts (n) degree-free. |
| **HIGH** | Adversarial Grader | `missing_degree_symbol_enforcement` | `triangle_interior_sum_sr (KP=1, seed=1)` | [triangle_interior_sum_sr] Grader falsely marked degree-less angle submission (bare_degreeless='[{"row_id": "r1", "statement": "66", "reason": "sum of ∠s in △"}]') as CORRECT instead of returning 'MISSING_DEGREE_SYMBOL'. | Enforce strict '°' grading with diagnostic code 'MISSING_DEGREE_SYMBOL' on angle task 'triangle_interior_sum_sr' while keeping side lengths (cm/m/mm) and side counts (n) degree-free. |
| **HIGH** | Adversarial Grader | `missing_degree_symbol_enforcement` | `triangle_isosceles_find_base_calc (KP=4, seed=2)` | [triangle_isosceles_find_base_calc] Grader falsely marked degree-less angle math_input '62' as CORRECT instead of returning 'MISSING_DEGREE_SYMBOL'. | Enforce strict '°' grading with diagnostic code 'MISSING_DEGREE_SYMBOL' on angle task 'triangle_isosceles_find_base_calc' while keeping side lengths (cm/m/mm) and side counts (n) degree-free. |
| **HIGH** | Adversarial Grader | `missing_degree_symbol_enforcement` | `triangle_right_angle_sr (KP=1, seed=2)` | [triangle_right_angle_sr] Grader falsely marked degree-less angle submission (bare_degreeless='[{"row_id": "r1", "statement": "41", "reason": "sum of ∠s in △"}]') as CORRECT instead of returning 'MISSING_DEGREE_SYMBOL'. | Enforce strict '°' grading with diagnostic code 'MISSING_DEGREE_SYMBOL' on angle task 'triangle_right_angle_sr' while keeping side lengths (cm/m/mm) and side counts (n) degree-free. |
| **HIGH** | Adversarial Grader | `missing_degree_symbol_enforcement` | `triangle_sum_algebraic_sr (KP=4, seed=3)` | [triangle_sum_algebraic_sr] Grader falsely marked degree-less angle submission (bare_degreeless='[{"row_id": "r1", "statement": "38", "reason": "sum of ∠s in △"}]') as CORRECT instead of returning 'MISSING_DEGREE_SYMBOL'. | Enforce strict '°' grading with diagnostic code 'MISSING_DEGREE_SYMBOL' on angle task 'triangle_sum_algebraic_sr' while keeping side lengths (cm/m/mm) and side counts (n) degree-free. |
| **HIGH** | CAPS Examiner | `caps_notation` | `lesson.md` | Missing mandatory fenced ```geometry-diagram``` DiagramSpec blocks in lesson.md Worked Examples and Watch Out items. | Add valid fenced ```geometry-diagram``` DiagramSpec JSON blocks to Worked Examples 1, 2, 3, 4 and all Watch Out / Trap sections in lesson.md as required by Wave 5+ Euclidean Geometry standards. |
| **HIGH** | CAPS Examiner | `low_entropy` | `task_ids: triangle_interior_sum_sr, exterior_angle_find_ext_sr, exterior_angle_find_int_sr, triangle_ext_algebraic_sr` | Unequal, non-congruent angles share identical arcCount: 1 markings in diagram_summary. | Update diagram specs so that unequal or unknown non-congruent angles use arcCount: 0 (plain text labels) or distinct arc counts rather than reusing arcCount: 1, to prevent false visual indications of equal angle measures. |
| **HIGH** | EFAL Learner Persona | `step_gap` | `lesson.md (Worked Examples 1-4 & Watch Out section)` | All Worked Examples and Watch Out traps in geometry node gr9_ssg_001 lack visual geometry-diagram blocks, forcing EFAL learners to visualize abstract geometric relationships from text alone. | Add visual ```geometry-diagram``` blocks for Worked Examples 1, 2, 3, and 4, as well as the Watch Out traps, showing clear vertex labels, angle arcs, equal-side tick marks, and extended lines for exterior angles. |
| **HIGH** | Seed & Width Auditor | `missing_geometry_lesson_diagram` | `blueprints/gr9_ssg_001/lesson.md` | lesson.md line 34: Missing required ```geometry-diagram``` diagram block in Worked Example 'Worked Example 1: Sum of Interior Angles of a Triangle'. | Add a valid fenced ```geometry-diagram``` DiagramSpec JSON block to this Worked Example or Watch Out item in blueprints/gr9_ssg_001/lesson.md. |
| **HIGH** | Seed & Width Auditor | `missing_geometry_lesson_diagram` | `blueprints/gr9_ssg_001/lesson.md` | lesson.md line 50: Missing required ```geometry-diagram``` diagram block in Worked Example 'Worked Example 2: Finding Base Angles of an Isosceles Triangle'. | Add a valid fenced ```geometry-diagram``` DiagramSpec JSON block to this Worked Example or Watch Out item in blueprints/gr9_ssg_001/lesson.md. |
| **HIGH** | Seed & Width Auditor | `missing_geometry_lesson_diagram` | `blueprints/gr9_ssg_001/lesson.md` | lesson.md line 70: Missing required ```geometry-diagram``` diagram block in Worked Example 'Worked Example 3: Missing Interior Angle From an Exterior Angle'. | Add a valid fenced ```geometry-diagram``` DiagramSpec JSON block to this Worked Example or Watch Out item in blueprints/gr9_ssg_001/lesson.md. |
| **HIGH** | Seed & Width Auditor | `missing_geometry_lesson_diagram` | `blueprints/gr9_ssg_001/lesson.md` | lesson.md line 86: Missing required ```geometry-diagram``` diagram block in Worked Example 'Worked Example 4: Algebraic Exterior-Angle Equation'. | Add a valid fenced ```geometry-diagram``` DiagramSpec JSON block to this Worked Example or Watch Out item in blueprints/gr9_ssg_001/lesson.md. |
| **HIGH** | Seed & Width Auditor | `missing_geometry_lesson_diagram` | `blueprints/gr9_ssg_001/lesson.md` | lesson.md line 106: Missing required ```geometry-diagram``` diagram block in Watch Out item 'Trap 1: Finding the Adjacent Angle Instead of the Opposite Interior Angle'. | Add a valid fenced ```geometry-diagram``` DiagramSpec JSON block to this Worked Example or Watch Out item in blueprints/gr9_ssg_001/lesson.md. |
| **HIGH** | Seed & Width Auditor | `missing_geometry_lesson_diagram` | `blueprints/gr9_ssg_001/lesson.md` | lesson.md line 111: Missing required ```geometry-diagram``` diagram block in Watch Out item 'Trap 2: Forgetting to Divide by $2$ for an Isosceles Base Angle'. | Add a valid fenced ```geometry-diagram``` DiagramSpec JSON block to this Worked Example or Watch Out item in blueprints/gr9_ssg_001/lesson.md. |
| **HIGH** | Seed & Width Auditor | `missing_geometry_lesson_diagram` | `blueprints/gr9_ssg_001/lesson.md` | lesson.md line 116: Missing required ```geometry-diagram``` diagram block in Watch Out item 'Trap 3: Picking the Wrong Base Angles in a Rotated Triangle'. | Add a valid fenced ```geometry-diagram``` DiagramSpec JSON block to this Worked Example or Watch Out item in blueprints/gr9_ssg_001/lesson.md. |
| **HIGH** | Seed & Width Auditor | `geometry_unequal_angle_arcs` | `exterior_angle_find_ext_sr (KP=3, seed=1)` | bundle.diagram_spec: Unequal angle markings violation: ang_int_1 (66°) and ang_ext (x) have unequal/ungrouped measures but share identical mark (arcCount=1, marker='none'). Use arcCount=0 for plain angle labels on unequal angles. | Use arcCount=0 for plain angle labels on unequal angles in 'exterior_angle_find_ext_sr'; reserve identical arcs/dots/crosses strictly for equal angle groups. |
| **HIGH** | Seed & Width Auditor | `geometry_unequal_angle_arcs` | `exterior_angle_find_int_sr (KP=3, seed=2)` | bundle.diagram_spec: Unequal angle markings violation: ang_int_1 (56°) and ang_ext (108°) have unequal/ungrouped measures but share identical mark (arcCount=1, marker='none'). Use arcCount=0 for plain angle labels on unequal angles. | Use arcCount=0 for plain angle labels on unequal angles in 'exterior_angle_find_int_sr'; reserve identical arcs/dots/crosses strictly for equal angle groups. |
| **HIGH** | Seed & Width Auditor | `geometry_unequal_angle_arcs` | `isosceles_base_algebra_sr (KP=2, seed=1)` | bundle.diagram_spec: Unequal angle markings violation: ang_c (70°) and ang_b (3y - 20°) have unequal/ungrouped measures but share identical mark (arcCount=1, marker='none'). Use arcCount=0 for plain angle labels on unequal angles. | Use arcCount=0 for plain angle labels on unequal angles in 'isosceles_base_algebra_sr'; reserve identical arcs/dots/crosses strictly for equal angle groups. |
| **HIGH** | Seed & Width Auditor | `geometry_unequal_angle_arcs` | `triangle_ext_algebraic_sr (KP=4, seed=1)` | bundle.diagram_spec: Unequal angle markings violation: ang_int_1 (x + 26°) and ang_ext (3x + 30°) have unequal/ungrouped measures but share identical mark (arcCount=1, marker='none'). Use arcCount=0 for plain angle labels on unequal angles. | Use arcCount=0 for plain angle labels on unequal angles in 'triangle_ext_algebraic_sr'; reserve identical arcs/dots/crosses strictly for equal angle groups. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `triangle_ext_algebraic_sr (KP=4, seed=1) vs ## Worked Example 4: Algebraic Exterior-Angle Equation` | Generated prompt expression 'x+32^\circ' collides with worked example expression in lesson.md (## Worked Example 4: Algebraic Exterior-Angle Equation). | Add a parameter constraint in 'gr9_ssg_001' (triangle_ext_algebraic_sr) to exclude the worked example expression 'x+32^\circ' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `geometry_unequal_angle_arcs` | `triangle_interior_sum_sr (KP=1, seed=1)` | bundle.diagram_spec: Unequal angle markings violation: ang_p (44°) and ang_r (y) have unequal/ungrouped measures but share identical mark (arcCount=1, marker='none'). Use arcCount=0 for plain angle labels on unequal angles. | Use arcCount=0 for plain angle labels on unequal angles in 'triangle_interior_sum_sr'; reserve identical arcs/dots/crosses strictly for equal angle groups. |
| **HIGH** | Seed & Width Auditor | `geometry_unequal_angle_arcs` | `triangle_isosceles_find_base_calc (KP=4, seed=2)` | bundle.diagram_spec: Unequal angle markings violation (Option B): ang_apex (56°, arcCount=1) and ang_base (y, arcCount=2) have unequal/ungrouped measures yet both draw arcs. Use arcCount=0 for plain labels on unequal angles; reserve arcs strictly for equal angle groups. | Use arcCount=0 for plain angle labels on unequal angles in 'triangle_isosceles_find_base_calc'; reserve identical arcs/dots/crosses strictly for equal angle groups. |
| **HIGH** | Seed & Width Auditor | `geometry_unequal_angle_arcs` | `triangle_right_angle_sr (KP=1, seed=2)` | bundle.diagram_spec: Unequal angle markings violation (Option B): ang_given (49°, arcCount=1) and ang_unknown (k, arcCount=2) have unequal/ungrouped measures yet both draw arcs. Use arcCount=0 for plain labels on unequal angles; reserve arcs strictly for equal angle groups. | Use arcCount=0 for plain angle labels on unequal angles in 'triangle_right_angle_sr'; reserve identical arcs/dots/crosses strictly for equal angle groups. |
| **HIGH** | Seed & Width Auditor | `geometry_unequal_angle_arcs` | `triangle_sum_algebraic_sr (KP=4, seed=3)` | bundle.diagram_spec: Unequal angle markings violation: ang_1 (2k - 6°) and ang_3 (72°) have unequal/ungrouped measures but share identical mark (arcCount=1, marker='none'). Use arcCount=0 for plain angle labels on unequal angles. | Use arcCount=0 for plain angle labels on unequal angles in 'triangle_sum_algebraic_sr'; reserve identical arcs/dots/crosses strictly for equal angle groups. |
| **MEDIUM** | EFAL Learner Persona | `efal_jargon` | `lesson.md (Worked Examples 1 & 4)` | Abbreviations 'LHS' and 'RHS' are used in Worked Example solutions without being explained or defined in the Key Vocabulary. | Spell out 'Left-Hand Side (LHS)' and 'Right-Hand Side (RHS)' upon first use in Worked Example 1 and Worked Example 4, or add them to the EFAL Key Vocabulary cards. |
