# Axiom QA Swarm Report: `gr9_ssg_008`

**Title:** Straight Lines and Parallel Lines  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `BLOCK`  
**Audited:** 2026-12-15 14:29  
**Runtime:** 105.90s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **BLOCK** |
| Deterministic Pass (Agents 1 & 2) | `FAIL` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.887` (H = 6.04 bits, max share = 2.9%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `33` / `3` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **156** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **16** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `coint_treated_as_equal` | `PASS` | `parallel_coint_numeric_sr` | `128` | Exact expected feedback triggered |
| `straight_line_point_sum_swap` | `PASS` | `straight_line_angles_sr` | `294` | Exact expected feedback triggered |
| `zigzag_crook_subtracted` | `PASS` | `parallel_zigzag_crook_calc` | `4` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.887` | Shannon Entropy: `6.04` bits | Max Single-Answer Share: `2.9%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.6-flash`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `straight_line_angles_sr` | `114 \| ∠s on a str. line` | `114 \| ∠s on a str. line` | `PASS` | Angles on a straight line add up to 180 degrees: k = 180 - 66 = 114. |
| 2 | `vert_opp_angles_sr` | `104 \| vert. opp. ∠s` | `104 \| vert. opp. ∠s` | `PASS` | Vertically opposite angles are equal: k = 104. |
| 3 | `angles_around_point_sr` | `62 \| ∠s around a pt` | `62 \| ∠s around a pt` | `PASS` | Angles around a point sum to 360 degrees: k = 360 - (128 + 112 + 58) = 62. |
| 4 | `complementary_right_angle_calc` | `40` | `40` | `PASS` | Angles forming a right angle sum to 90 degrees: k = 90 - 50 = 40. |
| 1 | `parallel_corr_numeric_sr` | `66 \| corr. ∠s; AB // CD` | `66 \| corr. ∠s; AB // CD` | `PASS` | Corresponding angles are equal when lines are parallel: y = 66. |
| 2 | `parallel_alt_numeric_sr` | `64 \| alt. ∠s; DE // FG` | `64 \| alt. ∠s; DE // FG` | `PASS` | Alternate angles are equal when lines are parallel: k = 64. |
| 3 | `parallel_coint_numeric_sr` | `52 \| co-int. ∠s; KL // MN` | `52 \| co-int. ∠s; KL // MN` | `PASS` | Co-interior angles add up to 180 degrees when lines are parallel: y = 180 - 128 = 52. |
| 1 | `parallel_algebraic_coint_sr` | `24 \| co-int. ∠s; UV // WZ` | `24 \| co-int. ∠s; UV // WZ` | `PASS` | (4m + 20) + (2m + 16) = 180 => 6m + 36 = 180 => 6m = 144 => m = 24. |
| 2 | `parallel_algebraic_alt_sr` | `32 \| alt. ∠s; AB // CD` | `32 \| alt. ∠s; AB // CD` | `PASS` | 3y - 24 = y + 40 => 2y = 64 => y = 32. |
| 1 | `parallel_zigzag_crook_calc` | `80` | `80` | `PASS` | Constructing a parallel line through G splits x into two alternate angles: 38 + 42 = 80. |
| 3 | `parallel_triangle_between_calc` | `60` | `60` | `PASS` | Angles at vertex P on straight line AB sum to 180: x = 180 - 56 - 64 = 60. |
| 2 | `converse_prove_parallel_or_line_mcq` | `A` | `Yes, co-int. ∠s add up to 180°` | `PASS` | Since 114 + 66 = 180, co-interior angles are supplementary, so the lines are parallel. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **3** (Jargon: 2, Clarity: 0, Cognitive Leaps: 1)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **3** (CAPS Notation: 2, Depth & Scaffolding: 0, Distractors & Solutions: 1)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | Adversarial Grader | `missing_degree_symbol_enforcement` | `angles_around_point_sr (KP=1, seed=3)` | [angles_around_point_sr] Grader falsely marked degree-less angle submission (bare_degreeless='[{"row_id": "r1", "statement": "62", "reason": "∠s around a pt"}]') as CORRECT instead of returning 'MISSING_DEGREE_SYMBOL'. | Enforce strict '°' grading with diagnostic code 'MISSING_DEGREE_SYMBOL' on angle task 'angles_around_point_sr' while keeping side lengths (cm/m/mm) and side counts (n) degree-free. |
| **HIGH** | Adversarial Grader | `missing_degree_symbol_enforcement` | `complementary_right_angle_calc (KP=1, seed=4)` | [complementary_right_angle_calc] Grader falsely marked degree-less angle math_input '40' as CORRECT instead of returning 'MISSING_DEGREE_SYMBOL'. | Enforce strict '°' grading with diagnostic code 'MISSING_DEGREE_SYMBOL' on angle task 'complementary_right_angle_calc' while keeping side lengths (cm/m/mm) and side counts (n) degree-free. |
| **HIGH** | Adversarial Grader | `missing_degree_symbol_enforcement` | `parallel_algebraic_alt_sr (KP=3, seed=2)` | [parallel_algebraic_alt_sr] Grader falsely marked degree-less angle submission (bare_degreeless='[{"row_id": "r1", "statement": "32", "reason": "alt. ∠s; AB // CD"}]') as CORRECT instead of returning 'MISSING_DEGREE_SYMBOL'. | Enforce strict '°' grading with diagnostic code 'MISSING_DEGREE_SYMBOL' on angle task 'parallel_algebraic_alt_sr' while keeping side lengths (cm/m/mm) and side counts (n) degree-free. |
| **HIGH** | Adversarial Grader | `missing_degree_symbol_enforcement` | `parallel_algebraic_coint_sr (KP=3, seed=1)` | [parallel_algebraic_coint_sr] Grader falsely marked degree-less angle submission (bare_degreeless='[{"row_id": "r1", "statement": "24", "reason": "co-int. ∠s; UV // WZ"}]') as CORRECT instead of returning 'MISSING_DEGREE_SYMBOL'. | Enforce strict '°' grading with diagnostic code 'MISSING_DEGREE_SYMBOL' on angle task 'parallel_algebraic_coint_sr' while keeping side lengths (cm/m/mm) and side counts (n) degree-free. |
| **HIGH** | Adversarial Grader | `missing_degree_symbol_enforcement` | `parallel_alt_numeric_sr (KP=2, seed=2)` | [parallel_alt_numeric_sr] Grader falsely marked degree-less angle submission (bare_degreeless='[{"row_id": "r1", "statement": "64", "reason": "alt. ∠s; DE // FG"}]') as CORRECT instead of returning 'MISSING_DEGREE_SYMBOL'. | Enforce strict '°' grading with diagnostic code 'MISSING_DEGREE_SYMBOL' on angle task 'parallel_alt_numeric_sr' while keeping side lengths (cm/m/mm) and side counts (n) degree-free. |
| **HIGH** | Adversarial Grader | `missing_degree_symbol_enforcement` | `parallel_coint_numeric_sr (KP=2, seed=3)` | [parallel_coint_numeric_sr] Grader falsely marked degree-less angle submission (bare_degreeless='[{"row_id": "r1", "statement": "52", "reason": "co-int. ∠s; KL // MN"}]') as CORRECT instead of returning 'MISSING_DEGREE_SYMBOL'. | Enforce strict '°' grading with diagnostic code 'MISSING_DEGREE_SYMBOL' on angle task 'parallel_coint_numeric_sr' while keeping side lengths (cm/m/mm) and side counts (n) degree-free. |
| **HIGH** | Adversarial Grader | `missing_degree_symbol_enforcement` | `parallel_corr_numeric_sr (KP=2, seed=1)` | [parallel_corr_numeric_sr] Grader falsely marked degree-less angle submission (bare_degreeless='[{"row_id": "r1", "statement": "66", "reason": "corr. ∠s; AB // CD"}]') as CORRECT instead of returning 'MISSING_DEGREE_SYMBOL'. | Enforce strict '°' grading with diagnostic code 'MISSING_DEGREE_SYMBOL' on angle task 'parallel_corr_numeric_sr' while keeping side lengths (cm/m/mm) and side counts (n) degree-free. |
| **HIGH** | Adversarial Grader | `missing_degree_symbol_enforcement` | `parallel_triangle_between_calc (KP=4, seed=3)` | [parallel_triangle_between_calc] Grader falsely marked degree-less angle math_input '60' as CORRECT instead of returning 'MISSING_DEGREE_SYMBOL'. | Enforce strict '°' grading with diagnostic code 'MISSING_DEGREE_SYMBOL' on angle task 'parallel_triangle_between_calc' while keeping side lengths (cm/m/mm) and side counts (n) degree-free. |
| **HIGH** | Adversarial Grader | `missing_degree_symbol_enforcement` | `parallel_zigzag_crook_calc (KP=4, seed=1)` | [parallel_zigzag_crook_calc] Grader falsely marked degree-less angle math_input '80' as CORRECT instead of returning 'MISSING_DEGREE_SYMBOL'. | Enforce strict '°' grading with diagnostic code 'MISSING_DEGREE_SYMBOL' on angle task 'parallel_zigzag_crook_calc' while keeping side lengths (cm/m/mm) and side counts (n) degree-free. |
| **HIGH** | Adversarial Grader | `missing_degree_symbol_enforcement` | `straight_line_angles_sr (KP=1, seed=1)` | [straight_line_angles_sr] Grader falsely marked degree-less angle submission (bare_degreeless='[{"row_id": "r1", "statement": "114", "reason": "∠s on a str. line"}]') as CORRECT instead of returning 'MISSING_DEGREE_SYMBOL'. | Enforce strict '°' grading with diagnostic code 'MISSING_DEGREE_SYMBOL' on angle task 'straight_line_angles_sr' while keeping side lengths (cm/m/mm) and side counts (n) degree-free. |
| **HIGH** | Adversarial Grader | `missing_degree_symbol_enforcement` | `vert_opp_angles_sr (KP=1, seed=2)` | [vert_opp_angles_sr] Grader falsely marked degree-less angle submission (bare_degreeless='[{"row_id": "r1", "statement": "104", "reason": "vert. opp. ∠s"}]') as CORRECT instead of returning 'MISSING_DEGREE_SYMBOL'. | Enforce strict '°' grading with diagnostic code 'MISSING_DEGREE_SYMBOL' on angle task 'vert_opp_angles_sr' while keeping side lengths (cm/m/mm) and side counts (n) degree-free. |
| **HIGH** | CAPS Examiner | `caps_notation` | `lesson.md` | Missing mandatory fenced ```geometry-diagram``` DiagramSpec blocks in lesson.md Worked Examples and Watch Out items. | Add fenced ```geometry-diagram``` DiagramSpec blocks to all 4 Worked Examples and Watch Out items in lesson.md as required by the Wave 5+ Geometry Audit Rubric. |
| **HIGH** | CAPS Examiner | `caps_notation` | `parallel_zigzag_crook_calc (seed 1)` | Omitted parallel line identifiers inside geometric reasons in solution steps (used 'alt. ∠s' without line names). | Update the solution steps of parallel_zigzag_crook_calc to include line names in reasons, e.g., '(\text{alt. }\angle\text{s; }EF\parallel KL)'. |
| **HIGH** | EFAL Learner Persona | `missing_diagram` | `lesson.md -> Worked Examples 1-4` | Worked Examples 1 through 4 in this geometry node (gr9_ssg_008) lack visual ```geometry-diagram``` blocks to illustrate the angle setups. | Insert visual ```geometry-diagram``` blocks into Worked Examples 1, 2, 3, and 4 so Grade 9 EFAL learners can visualize the lines, vertices, and transversals described in the text. |
| **HIGH** | Seed & Width Auditor | `geometry_unequal_angle_arcs` | `angles_around_point_sr (KP=1, seed=3)` | bundle.diagram_spec: Unequal angle markings violation: ang_1 (128°) and ang_2 (112°) have unequal/ungrouped measures but share identical mark (arcCount=1, marker='none'). Use arcCount=0 for plain angle labels on unequal angles. | Use arcCount=0 for plain angle labels on unequal angles in 'angles_around_point_sr'; reserve identical arcs/dots/crosses strictly for equal angle groups. |
| **HIGH** | Seed & Width Auditor | `missing_geometry_lesson_diagram` | `blueprints/gr9_ssg_008/lesson.md` | lesson.md line 49: Missing required ```geometry-diagram``` diagram block in Worked Example 'Worked Example 1: Straight Line With a Perpendicular Ray'. | Add a valid fenced ```geometry-diagram``` DiagramSpec JSON block to this Worked Example or Watch Out item in blueprints/gr9_ssg_008/lesson.md. |
| **HIGH** | Seed & Width Auditor | `missing_geometry_lesson_diagram` | `blueprints/gr9_ssg_008/lesson.md` | lesson.md line 65: Missing required ```geometry-diagram``` diagram block in Worked Example 'Worked Example 2: Co-Interior Angles Between Parallel Lines'. | Add a valid fenced ```geometry-diagram``` DiagramSpec JSON block to this Worked Example or Watch Out item in blueprints/gr9_ssg_008/lesson.md. |
| **HIGH** | Seed & Width Auditor | `missing_geometry_lesson_diagram` | `blueprints/gr9_ssg_008/lesson.md` | lesson.md line 81: Missing required ```geometry-diagram``` diagram block in Worked Example 'Worked Example 3: Parallel Lines With Algebraic Expressions'. | Add a valid fenced ```geometry-diagram``` DiagramSpec JSON block to this Worked Example or Watch Out item in blueprints/gr9_ssg_008/lesson.md. |
| **HIGH** | Seed & Width Auditor | `missing_geometry_lesson_diagram` | `blueprints/gr9_ssg_008/lesson.md` | lesson.md line 99: Missing required ```geometry-diagram``` diagram block in Worked Example 'Worked Example 4: Zigzag Crook With an Auxiliary Parallel Line'. | Add a valid fenced ```geometry-diagram``` DiagramSpec JSON block to this Worked Example or Watch Out item in blueprints/gr9_ssg_008/lesson.md. |
| **HIGH** | Seed & Width Auditor | `missing_geometry_lesson_diagram` | `blueprints/gr9_ssg_008/lesson.md` | lesson.md line 119: Missing required ```geometry-diagram``` diagram block in Watch Out item 'Trap 1: Setting Co-Interior Angles Equal'. | Add a valid fenced ```geometry-diagram``` DiagramSpec JSON block to this Worked Example or Watch Out item in blueprints/gr9_ssg_008/lesson.md. |
| **HIGH** | Seed & Width Auditor | `missing_geometry_lesson_diagram` | `blueprints/gr9_ssg_008/lesson.md` | lesson.md line 124: Missing required ```geometry-diagram``` diagram block in Watch Out item 'Trap 2: Leaving Out Parallel Line Names or Assuming Parallelism'. | Add a valid fenced ```geometry-diagram``` DiagramSpec JSON block to this Worked Example or Watch Out item in blueprints/gr9_ssg_008/lesson.md. |
| **HIGH** | Seed & Width Auditor | `missing_geometry_lesson_diagram` | `blueprints/gr9_ssg_008/lesson.md` | lesson.md line 129: Missing required ```geometry-diagram``` diagram block in Watch Out item 'Trap 3: Swapping Straight-Line ($180^\circ$) and Around-a-Point ($360^\circ$) Sums'. | Add a valid fenced ```geometry-diagram``` DiagramSpec JSON block to this Worked Example or Watch Out item in blueprints/gr9_ssg_008/lesson.md. |
| **HIGH** | Seed & Width Auditor | `geometry_unequal_angle_arcs` | `complementary_right_angle_calc (KP=1, seed=4)` | bundle.diagram_spec: Unequal angle markings violation (Option B): ang_given (50°, arcCount=1) and ang_unknown (k, arcCount=2) have unequal/ungrouped measures yet both draw arcs. Use arcCount=0 for plain labels on unequal angles; reserve arcs strictly for equal angle groups. | Use arcCount=0 for plain angle labels on unequal angles in 'complementary_right_angle_calc'; reserve identical arcs/dots/crosses strictly for equal angle groups. |
| **HIGH** | Seed & Width Auditor | `geometry_unequal_angle_arcs` | `converse_prove_parallel_or_line_mcq (KP=4, seed=2)` | bundle.diagram_spec: Unequal angle markings violation (Option B): ang_1 (114°, arcCount=1) and ang_2 (66°, arcCount=2) have unequal/ungrouped measures yet both draw arcs. Use arcCount=0 for plain labels on unequal angles; reserve arcs strictly for equal angle groups. | Use arcCount=0 for plain angle labels on unequal angles in 'converse_prove_parallel_or_line_mcq'; reserve identical arcs/dots/crosses strictly for equal angle groups. |
| **HIGH** | Seed & Width Auditor | `geometry_unequal_angle_arcs` | `parallel_algebraic_alt_sr (KP=3, seed=2)` | bundle.diagram_spec: Unequal angle markings violation: ang_1 (3y - 24°) and ang_2 (y + 40°) have unequal/ungrouped measures but share identical mark (arcCount=1, marker='none'). Use arcCount=0 for plain angle labels on unequal angles. | Use arcCount=0 for plain angle labels on unequal angles in 'parallel_algebraic_alt_sr'; reserve identical arcs/dots/crosses strictly for equal angle groups. |
| **HIGH** | Seed & Width Auditor | `geometry_unequal_angle_arcs` | `parallel_algebraic_coint_sr (KP=3, seed=1)` | bundle.diagram_spec: Unequal angle markings violation (Option B): ang_1 (4m + 20°, arcCount=1) and ang_2 (2m + 16°, arcCount=2) have unequal/ungrouped measures yet both draw arcs. Use arcCount=0 for plain labels on unequal angles; reserve arcs strictly for equal angle groups. | Use arcCount=0 for plain angle labels on unequal angles in 'parallel_algebraic_coint_sr'; reserve identical arcs/dots/crosses strictly for equal angle groups. |
| **HIGH** | Seed & Width Auditor | `geometry_unequal_angle_arcs` | `parallel_alt_numeric_sr (KP=2, seed=2)` | bundle.diagram_spec: Unequal angle markings violation: ang_1 (64°) and ang_2 (k) have unequal/ungrouped measures but share identical mark (arcCount=1, marker='none'). Use arcCount=0 for plain angle labels on unequal angles. | Use arcCount=0 for plain angle labels on unequal angles in 'parallel_alt_numeric_sr'; reserve identical arcs/dots/crosses strictly for equal angle groups. |
| **HIGH** | Seed & Width Auditor | `geometry_unequal_angle_arcs` | `parallel_coint_numeric_sr (KP=2, seed=3)` | bundle.diagram_spec: Unequal angle markings violation (Option B): ang_1 (128°, arcCount=1) and ang_2 (y, arcCount=2) have unequal/ungrouped measures yet both draw arcs. Use arcCount=0 for plain labels on unequal angles; reserve arcs strictly for equal angle groups. | Use arcCount=0 for plain angle labels on unequal angles in 'parallel_coint_numeric_sr'; reserve identical arcs/dots/crosses strictly for equal angle groups. |
| **HIGH** | Seed & Width Auditor | `geometry_unequal_angle_arcs` | `parallel_corr_numeric_sr (KP=2, seed=1)` | bundle.diagram_spec: Unequal angle markings violation: ang_1 (66°) and ang_2 (y) have unequal/ungrouped measures but share identical mark (arcCount=1, marker='none'). Use arcCount=0 for plain angle labels on unequal angles. | Use arcCount=0 for plain angle labels on unequal angles in 'parallel_corr_numeric_sr'; reserve identical arcs/dots/crosses strictly for equal angle groups. |
| **HIGH** | Seed & Width Auditor | `geometry_unequal_angle_arcs` | `parallel_triangle_between_calc (KP=4, seed=3)` | bundle.diagram_spec: Unequal angle markings violation: ang_alt (56°) and ang_unknown (x) have unequal/ungrouped measures but share identical mark (arcCount=1, marker='none'). Use arcCount=0 for plain angle labels on unequal angles. | Use arcCount=0 for plain angle labels on unequal angles in 'parallel_triangle_between_calc'; reserve identical arcs/dots/crosses strictly for equal angle groups. |
| **HIGH** | Seed & Width Auditor | `geometry_unequal_angle_arcs` | `parallel_zigzag_crook_calc (KP=4, seed=1)` | bundle.diagram_spec: Unequal angle markings violation: ang_upper (38°) and ang_crook (x) have unequal/ungrouped measures but share identical mark (arcCount=1, marker='none'). Use arcCount=0 for plain angle labels on unequal angles. | Use arcCount=0 for plain angle labels on unequal angles in 'parallel_zigzag_crook_calc'; reserve identical arcs/dots/crosses strictly for equal angle groups. |
| **HIGH** | Seed & Width Auditor | `geometry_unequal_angle_arcs` | `straight_line_angles_sr (KP=1, seed=1)` | bundle.diagram_spec: Unequal angle markings violation (Option B): ang_given (66°, arcCount=1) and ang_unknown (k, arcCount=2) have unequal/ungrouped measures yet both draw arcs. Use arcCount=0 for plain labels on unequal angles; reserve arcs strictly for equal angle groups. | Use arcCount=0 for plain angle labels on unequal angles in 'straight_line_angles_sr'; reserve identical arcs/dots/crosses strictly for equal angle groups. |
| **HIGH** | Seed & Width Auditor | `geometry_unequal_angle_arcs` | `vert_opp_angles_sr (KP=1, seed=2)` | bundle.diagram_spec: Unequal angle markings violation: ang_given (104°) and ang_unknown (k) have unequal/ungrouped measures but share identical mark (arcCount=1, marker='none'). Use arcCount=0 for plain angle labels on unequal angles. | Use arcCount=0 for plain angle labels on unequal angles in 'vert_opp_angles_sr'; reserve identical arcs/dots/crosses strictly for equal angle groups. |
| **MEDIUM** | CAPS Examiner | `low_entropy` | `parallel_zigzag_crook_calc (seed 1) & parallel_triangle_between_calc (seed 3) diagram_summary` | Unequal angles in diagram summaries share identical arcCount values (38° and 80° both use arcCount: 1; 56° and 60° both use arcCount: 1). | Ensure unequal angles use distinct arcCount values or plain un-arced labels (arcCount: 0) to avoid false geometric equality claims. |
| **MEDIUM** | EFAL Learner Persona | `efal_jargon` | `lesson.md -> Worked Example 1` | The geometric term 'ray' is introduced in Worked Example 1 ('rays QS and QT meet at Q') but is missing from Key Vocabulary. | Add a definition for 'Ray' (a straight line that starts at a fixed point and extends infinitely in one direction) to ## Key Vocabulary (EFAL Key Cards). |
| **MEDIUM** | EFAL Learner Persona | `efal_jargon` | `lesson.md -> Worked Example 1 & Worked Example 3` | The abbreviation 'LHS' is used in the solution steps without explanation or inclusion in Key Cards. | Spell out 'left-hand side' or add 'LHS (Left-Hand Side)' to the Key Vocabulary section so Grade 9 EFAL learners understand the acronym. |
