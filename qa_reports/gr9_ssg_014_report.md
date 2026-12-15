# Axiom QA Swarm Report: `gr9_ssg_014`

**Title:** Interior Angles of Polygons  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `BLOCK`  
**Audited:** 2026-12-15 14:33  
**Runtime:** 86.29s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **BLOCK** |
| Deterministic Pass (Agents 1 & 2) | `FAIL` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.487` (H = 5.01 bits, max share = 6.2%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `4 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `17` / `3` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **72** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **0** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `polygon_forgot_minus_two` | `PASS` | `polygon_interior_sum_sr` | `1800` | Exact expected feedback triggered |
| `regular_polygon_sum_not_single` | `PASS` | `regular_polygon_interior_sr` | `720` | Exact expected feedback triggered |
| `pentagon_used_hexagon_sum` | `PASS` | `irregular_pentagon_missing_sr` | `302` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.487` | Shannon Entropy: `5.01` bits | Max Single-Answer Share: `6.2%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.6-flash`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `polygon_interior_sum_sr` | `1440° \| sum of int. ∠s of n-gon = (n - 2) × 180°` | `1440 \| sum of int. ∠s of n-gon = (n - 2) × 180°` | `PASS` | For n = 10, interior sum S = (10 - 2) × 180° = 1440°. |
| 2 | `polygon_find_n_from_sum_sr` | `7 \| sum of int. ∠s of n-gon = (n - 2) × 180°` | `7 \| sum of int. ∠s of n-gon = (n - 2) × 180°` | `PASS` | Solving (n - 2) × 180° = 900° gives n - 2 = 5, so n = 7. |
| 2 | `regular_polygon_interior_sr` | `120° \| regular polygon: equal int. ∠s` | `120 \| regular polygon: equal int. ∠s` | `PASS` | Interior sum of hexagon is (6 - 2) × 180° = 720°. Each angle x = 720° / 6 = 120°. |
| 2 | `regular_polygon_algebraic_sr` | `46 \| regular polygon: equal int. ∠s` | `46 \| regular polygon: equal int. ∠s` | `PASS` | Interior angle of regular pentagon is 540° / 5 = 108°. Solving 3a - 30 = 108 gives 3a = 138, so a = 46. |
| 3 | `irregular_quad_missing_sr` | `66° \| sum of int. ∠s of quad = 360°` | `66 \| sum of int. ∠s of quad = 360°` | `PASS` | Interior sum of quad is 360°. y = 360° - (112° + 74° + 108°) = 66°. |
| 1 | `irregular_pentagon_missing_sr` | `122° \| sum of int. ∠s of pentagon = 540°` | `122 \| sum of int. ∠s of pentagon = 540°` | `PASS` | Interior sum of pentagon is 540°. m = 540° - (96° + 108° + 96° + 118°) = 122°. |
| 2 | `irregular_quad_algebraic_sr` | `46 \| sum of int. ∠s of quad = 360°` | `46 \| sum of int. ∠s of quad = 360°` | `PASS` | Sum of quad angles = (2a + 8) + (a + 12) + 76 + 126 = 360 => 3a + 222 = 360 => 3a = 138 => a = 46. |
| 15 | `polygon_interior_sum_sr` | `1260° \| sum of int. ∠s of n-gon = (n - 2) × 180°` | `1260 \| sum of int. ∠s of n-gon = (n - 2) × 180°` | `PASS` | For n = 9, interior sum S = (9 - 2) × 180° = 1260°. |
| 16 | `polygon_find_n_from_sum_sr` | `6 \| sum of int. ∠s of n-gon = (n - 2) × 180°` | `6 \| sum of int. ∠s of n-gon = (n - 2) × 180°` | `PASS` | Solving (n - 2) × 180° = 720° gives n - 2 = 4, so n = 6. |
| 16 | `regular_polygon_interior_sr` | `150° \| regular polygon: equal int. ∠s` | `150 \| regular polygon: equal int. ∠s` | `PASS` | Interior sum of dodecagon is (12 - 2) × 180° = 1800°. Each angle y = 1800° / 12 = 150°. |
| 6 | `irregular_quad_missing_sr` | `106° \| sum of int. ∠s of quad = 360°` | `106 \| sum of int. ∠s of quad = 360°` | `PASS` | Interior sum of quad is 360°. k = 360° - (104° + 74° + 76°) = 106°. |
| 15 | `irregular_pentagon_missing_sr` | `108° \| sum of int. ∠s of pentagon = 540°` | `108 \| sum of int. ∠s of pentagon = 540°` | `PASS` | Interior sum of pentagon is 540°. y = 540° - (124° + 108° + 104° + 96°) = 108°. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **2** (Jargon: 1, Clarity: 0, Cognitive Leaps: 1)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **4 / 5**
- Flags Raised: **2** (CAPS Notation: 1, Depth & Scaffolding: 0, Distractors & Solutions: 1)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | Adversarial Grader | `missing_degree_symbol_enforcement` | `irregular_pentagon_missing_sr (KP=4, seed=1)` | [irregular_pentagon_missing_sr] Grader falsely marked degree-less angle submission (bare_degreeless='[{"row_id": "r1", "statement": "122", "reason": "sum of int. ∠s of pentagon = 540°"}]') as CORRECT instead of returning 'MISSING_DEGREE_SYMBOL'. | Enforce strict '°' grading with diagnostic code 'MISSING_DEGREE_SYMBOL' on angle task 'irregular_pentagon_missing_sr' while keeping side lengths (cm/m/mm) and side counts (n) degree-free. |
| **HIGH** | Adversarial Grader | `missing_degree_symbol_enforcement` | `irregular_quad_algebraic_sr (KP=4, seed=2)` | [irregular_quad_algebraic_sr] Grader falsely marked degree-less angle submission (bare_degreeless='[{"row_id": "r1", "statement": "46", "reason": "sum of int. ∠s of quad = 360°"}]') as CORRECT instead of returning 'MISSING_DEGREE_SYMBOL'. | Enforce strict '°' grading with diagnostic code 'MISSING_DEGREE_SYMBOL' on angle task 'irregular_quad_algebraic_sr' while keeping side lengths (cm/m/mm) and side counts (n) degree-free. |
| **HIGH** | Adversarial Grader | `missing_degree_symbol_enforcement` | `irregular_quad_missing_sr (KP=3, seed=3)` | [irregular_quad_missing_sr] Grader falsely marked degree-less angle submission (bare_degreeless='[{"row_id": "r1", "statement": "66", "reason": "sum of int. ∠s of quad = 360°"}]') as CORRECT instead of returning 'MISSING_DEGREE_SYMBOL'. | Enforce strict '°' grading with diagnostic code 'MISSING_DEGREE_SYMBOL' on angle task 'irregular_quad_missing_sr' while keeping side lengths (cm/m/mm) and side counts (n) degree-free. |
| **HIGH** | Adversarial Grader | `missing_degree_symbol_enforcement` | `polygon_interior_sum_sr (KP=1, seed=1)` | [polygon_interior_sum_sr] Grader falsely marked degree-less angle submission (bare_degreeless='[{"row_id": "r1", "statement": "1440", "reason": "sum of int. ∠s of n-gon = (n - 2) × 180°"}]') as CORRECT instead of returning 'MISSING_DEGREE_SYMBOL'. | Enforce strict '°' grading with diagnostic code 'MISSING_DEGREE_SYMBOL' on angle task 'polygon_interior_sum_sr' while keeping side lengths (cm/m/mm) and side counts (n) degree-free. |
| **HIGH** | Adversarial Grader | `missing_degree_symbol_enforcement` | `regular_polygon_algebraic_sr (KP=3, seed=2)` | [regular_polygon_algebraic_sr] Grader falsely marked degree-less angle submission (bare_degreeless='[{"row_id": "r1", "statement": "46", "reason": "regular polygon: equal int. ∠s"}]') as CORRECT instead of returning 'MISSING_DEGREE_SYMBOL'. | Enforce strict '°' grading with diagnostic code 'MISSING_DEGREE_SYMBOL' on angle task 'regular_polygon_algebraic_sr' while keeping side lengths (cm/m/mm) and side counts (n) degree-free. |
| **HIGH** | Adversarial Grader | `missing_degree_symbol_enforcement` | `regular_polygon_interior_sr (KP=2, seed=2)` | [regular_polygon_interior_sr] Grader falsely marked degree-less angle submission (bare_degreeless='[{"row_id": "r1", "statement": "120", "reason": "regular polygon: equal int. ∠s"}]') as CORRECT instead of returning 'MISSING_DEGREE_SYMBOL'. | Enforce strict '°' grading with diagnostic code 'MISSING_DEGREE_SYMBOL' on angle task 'regular_polygon_interior_sr' while keeping side lengths (cm/m/mm) and side counts (n) degree-free. |
| **HIGH** | CAPS Examiner | `caps_notation` | `lesson.md` | Missing mandatory fenced geometry-diagram blocks in all Worked Examples and Watch Out items in lesson.md. | Add fenced ```geometry-diagram``` DiagramSpec blocks to every Worked Example and Watch Out item in lesson.md as required by Wave 5+ Geometry standards. |
| **HIGH** | Seed & Width Auditor | `missing_geometry_lesson_diagram` | `blueprints/gr9_ssg_014/lesson.md` | lesson.md line 48: Missing required ```geometry-diagram``` diagram block in Worked Example 'Worked Example 1: Interior Angle Sum of a Hexagon'. | Add a valid fenced ```geometry-diagram``` DiagramSpec JSON block to this Worked Example or Watch Out item in blueprints/gr9_ssg_014/lesson.md. |
| **HIGH** | Seed & Width Auditor | `missing_geometry_lesson_diagram` | `blueprints/gr9_ssg_014/lesson.md` | lesson.md line 64: Missing required ```geometry-diagram``` diagram block in Worked Example 'Worked Example 2: Finding the Number of Sides $n$'. | Add a valid fenced ```geometry-diagram``` DiagramSpec JSON block to this Worked Example or Watch Out item in blueprints/gr9_ssg_014/lesson.md. |
| **HIGH** | Seed & Width Auditor | `missing_geometry_lesson_diagram` | `blueprints/gr9_ssg_014/lesson.md` | lesson.md line 81: Missing required ```geometry-diagram``` diagram block in Worked Example 'Worked Example 3: Interior Angle of a Regular Pentagon'. | Add a valid fenced ```geometry-diagram``` DiagramSpec JSON block to this Worked Example or Watch Out item in blueprints/gr9_ssg_014/lesson.md. |
| **HIGH** | Seed & Width Auditor | `missing_geometry_lesson_diagram` | `blueprints/gr9_ssg_014/lesson.md` | lesson.md line 103: Missing required ```geometry-diagram``` diagram block in Worked Example 'Worked Example 4: Missing Angle in an Irregular Pentagon'. | Add a valid fenced ```geometry-diagram``` DiagramSpec JSON block to this Worked Example or Watch Out item in blueprints/gr9_ssg_014/lesson.md. |
| **HIGH** | Seed & Width Auditor | `missing_geometry_lesson_diagram` | `blueprints/gr9_ssg_014/lesson.md` | lesson.md line 122: Missing required ```geometry-diagram``` diagram block in Watch Out item 'Trap 1: Forgetting to Subtract $2$ in $(n - 2) \times 180^\circ$'. | Add a valid fenced ```geometry-diagram``` DiagramSpec JSON block to this Worked Example or Watch Out item in blueprints/gr9_ssg_014/lesson.md. |
| **HIGH** | Seed & Width Auditor | `missing_geometry_lesson_diagram` | `blueprints/gr9_ssg_014/lesson.md` | lesson.md line 127: Missing required ```geometry-diagram``` diagram block in Watch Out item 'Trap 2: Stopping at $n - 2$ When Finding the Number of Sides'. | Add a valid fenced ```geometry-diagram``` DiagramSpec JSON block to this Worked Example or Watch Out item in blueprints/gr9_ssg_014/lesson.md. |
| **HIGH** | Seed & Width Auditor | `missing_geometry_lesson_diagram` | `blueprints/gr9_ssg_014/lesson.md` | lesson.md line 132: Missing required ```geometry-diagram``` diagram block in Watch Out item 'Trap 3: Giving the Total Sum Instead of One Angle for a Regular Polygon'. | Add a valid fenced ```geometry-diagram``` DiagramSpec JSON block to this Worked Example or Watch Out item in blueprints/gr9_ssg_014/lesson.md. |
| **HIGH** | Seed & Width Auditor | `geometry_unequal_angle_arcs` | `irregular_pentagon_missing_sr (KP=4, seed=1)` | bundle.diagram_spec: Unequal angle markings violation: ang_0 (96°) and ang_1 (108°) have unequal/ungrouped measures but share identical mark (arcCount=1, marker='none'). Use arcCount=0 for plain angle labels on unequal angles. | Use arcCount=0 for plain angle labels on unequal angles in 'irregular_pentagon_missing_sr'; reserve identical arcs/dots/crosses strictly for equal angle groups. |
| **HIGH** | Seed & Width Auditor | `geometry_unequal_angle_arcs` | `irregular_quad_algebraic_sr (KP=4, seed=2)` | bundle.diagram_spec: Unequal angle markings violation: ang_0 (2a + 8°) and ang_1 (a + 12°) have unequal/ungrouped measures but share identical mark (arcCount=1, marker='none'). Use arcCount=0 for plain angle labels on unequal angles. | Use arcCount=0 for plain angle labels on unequal angles in 'irregular_quad_algebraic_sr'; reserve identical arcs/dots/crosses strictly for equal angle groups. |
| **HIGH** | Seed & Width Auditor | `geometry_unequal_angle_arcs` | `irregular_quad_missing_sr (KP=3, seed=3)` | bundle.diagram_spec: Unequal angle markings violation: ang_0 (112°) and ang_1 (74°) have unequal/ungrouped measures but share identical mark (arcCount=1, marker='none'). Use arcCount=0 for plain angle labels on unequal angles. | Use arcCount=0 for plain angle labels on unequal angles in 'irregular_quad_missing_sr'; reserve identical arcs/dots/crosses strictly for equal angle groups. |
| **MEDIUM** | CAPS Examiner | `low_entropy` | `irregular_quad_missing_sr, irregular_pentagon_missing_sr, irregular_quad_algebraic_sr` | Unequal interior angles in irregular polygons are assigned arcCount: 1 instead of arcCount: 0. | Update diagram summaries for irregular polygons so that unequal angles use arcCount: 0 (plain labels without arc lines) to prevent misleading arc marks on unequal angles. |
| **MEDIUM** | EFAL Learner Persona | `step_gap` | `lesson.md (Worked Examples 1-4 and Watch Out / Trap section)` | This geometry node (gr9_ssg_014) lacks visual geometry-diagram blocks in Worked Examples 1-4 and Watch Out traps to illustrate triangle decomposition and interior angles for Grade 9 EFAL learners. | Add visual ```geometry-diagram``` blocks to Worked Example 1 (hexagon split into 4 triangles), Worked Example 3 (regular pentagon angles), and Worked Example 4 (irregular pentagon) to visually bridge the text calculations. |
| **MEDIUM** | EFAL Learner Persona | `efal_jargon` | `task_id: polygon_interior_sum_sr (seed 1) / lesson.md Key Vocabulary` | The term 'decagon' is introduced in Question 1 prompt but is missing from the EFAL Key Cards in lesson.md. | Add 'Decagon: A 10-sided polygon whose interior angles always add up to 1 440°.' to the ## Key Vocabulary (EFAL Key Cards) section in lesson.md. |
