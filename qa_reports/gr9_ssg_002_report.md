# Axiom QA Swarm Report: `gr9_ssg_002`

**Title:** Quadrilaterals and Their Diagonals  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `BLOCK`  
**Audited:** 2026-12-16 17:19  
**Runtime:** 152.38s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **BLOCK** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `25.0%` (3/12) |
| Unique Answer Ratio (200 seeds) | `0.713` (H = 5.68 bits, max share = 3.8%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `9` / `2` / `1` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **136** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **8** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `parallelogram_opp_angles_sum_180` | `PASS` | `parallelogram_opp_angles_sr` | `58` | Exact expected feedback triggered |
| `rhombus_square_diags_assumed_180` | `PASS` | `rhombus_diags_perp_sr` | `50,5` | Exact expected feedback triggered |
| `kite_forgot_divide_by_two` | `PASS` | `kite_full_quad_angle_calc` | `234` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.713` | Shannon Entropy: `5.68` bits | Max Single-Answer Share: `3.8%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **1**

## Agent 3: Blind Solver (`gemini-3.6-flash`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `parallelogram_opp_angles_sr` | `20 \| opp. ∠s of ∥gram` | `20° \| opp. ∠s of ∥gram` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 20°. \| Solver: 3x + 2 = 62 => 3x = 60 => x = 20. |
| 2 | `parallelogram_diags_bisect_sr` | `4 \| diags of ∥gram bisect` | `4 \| diags of ∥gram bisect` | `PASS` | 3x - 4 = 8 => 3x = 12 => x = 4. Reason: diags of ∥gram bisect. |
| 3 | `parallelogram_opp_sides_sr` | `7 \| opp. sides of ∥gram` | `7 \| opp. sides of ∥gram` | `PASS` | 3y - 6 = 15 => 3y = 21 => y = 7. Reason: opp. sides of ∥gram. |
| 4 | `trapezium_coint_angles_sr` | `122 \| co-int. ∠s; KL // NM` | `122° \| co-int. ∠s; KL // NM` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 122°. \| Solver: y + 58 = 180 => y = 122. Reason: |
| 1 | `rectangle_corner_angle_sr` | `56 \| ∠s of rectangle = 90°` | `56° \| ∠s of rectangle = 90°` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 56°. \| Solver: a + 34 = 90 => a = 56. Reason: ∠s |
| 2 | `rectangle_diags_equal_sr` | `5 \| diags of rectangle =` | `5 \| diags of rectangle =` | `PASS` | 4a - 4 = 16 => 4a = 20 => a = 5. Reason: diags of rectangle =. |
| 3 | `square_diags_perp_sr` | `22 \| diags of square = and ⊥` | `22° \| diags of square = and ⊥` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 22°. \| Solver: 4x + 2 = 90 => 4x = 88 => x = 22. |
| 1 | `rhombus_diags_perp_sr` | `28 \| diags of rhombus bisect at 90°` | `28° \| diags of rhombus bisect at 90°` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 28°. \| Solver: 4a - 22 = 90 => 4a = 112 => a = 2 |
| 2 | `rhombus_diags_bisect_angles_sr` | `18 \| diags of rhombus bisect ∠s` | `18° \| diags of rhombus bisect ∠s` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 18°. \| Solver: 3x + 8 = 62 => 3x = 54 => x = 18. |
| 1 | `kite_opp_angles_equal_sr` | `42 \| one pair opp. ∠s of kite =` | `42° \| one pair opp. ∠s of kite =` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 42°. \| Solver: 2x + 20 = 104 => 2x = 84 => x = 4 |
| 2 | `kite_diag_perp_triangle_calc` | `62°` | `62` | `FAIL` | VALUE_MISMATCH: Could not parse mathematical expression '62°'. \| Solver: Diagonals of a kite intersect at 90°. In right △ABO, m = 180° - 90 |
| 3 | `kite_full_quad_angle_calc` | `117°` | `117` | `FAIL` | VALUE_MISMATCH: Could not parse mathematical expression '117°'. \| Solver: 2y + 68° + 58° = 360° => 2y = 234° => y = 117°. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **2** (CAPS Notation: 1, Depth & Scaffolding: 0, Distractors & Solutions: 1)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `kite_diag_perp_triangle_calc (KP=4, seed=2)` | Blind Solver computed '62°' vs target ['62'] (VALUE_MISMATCH: Could not parse mathematical expression '62°'.). Prompt: 'In kite $ABCD$ ($AB$ equals $AD$, $CB$ equals $CD$), diagonals meet at $O$ with $\\angle BAO$ of $28^\\circ$. Calculate $m = \\angle ABO$ (include $^\\circ$).'. Reasoning: Diagonals of a kite intersect at 90°. In right △ABO, m = 180° - 90° - 28° = 62°. | Audit the prompt wording, target_answer formula, or grading acceptance for 'kite_diag_perp_triangle_calc' (seed=2) to resolve the discrepancy between independent answer '62°' and target ['62']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `kite_full_quad_angle_calc (KP=4, seed=3)` | Blind Solver computed '117°' vs target ['117'] (VALUE_MISMATCH: Could not parse mathematical expression '117°'.). Prompt: 'In kite $EFGH$ ($EF$ equals $EH$, $GF$ equals $GH$), $\\angle E$ is $68^\\circ$ and $\\angle G$ is $58^\\circ$. Calculate equal opposite angle $y = \\angle F$ (include $^\\circ$).'. Reasoning: 2y + 68° + 58° = 360° => 2y = 234° => y = 117°. | Audit the prompt wording, target_answer formula, or grading acceptance for 'kite_full_quad_angle_calc' (seed=3) to resolve the discrepancy between independent answer '117°' and target ['117']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `kite_opp_angles_equal_sr (KP=4, seed=1)` | Blind Solver computed '42 \| one pair opp. ∠s of kite =' vs target ['42° \| one pair opp. ∠s of kite ='] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 42°.). Prompt: 'In kite $PQRS$ ($PQ$ equals $PS$, $RQ$ equals $RS$), $\\angle S$ is $104^\\circ$ and $\\angle Q$ is $2x + 20^\\circ$. Solve for $x$ with reason.'. Reasoning: 2x + 20 = 104 => 2x = 84 => x = 42. Reason: one pair opp. ∠s of kite =. | Audit the prompt wording, target_answer formula, or grading acceptance for 'kite_opp_angles_equal_sr' (seed=1) to resolve the discrepancy between independent answer '42 \| one pair opp. ∠s of kite =' and target ['42° \| one pair opp. ∠s of kite =']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `parallelogram_opp_angles_sr (KP=1, seed=1)` | Blind Solver computed '20 \| opp. ∠s of ∥gram' vs target ['20° \| opp. ∠s of ∥gram'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 20°.). Prompt: 'In parallelogram $ABCD$, $\\angle A$ is $62^\\circ$ and opposite angle $\\angle C$ is $3x + 2^\\circ$. Solve for $x$ and select the SA CAPS reason.'. Reasoning: 3x + 2 = 62 => 3x = 60 => x = 20. Reason: opp. ∠s of ∥gram. | Audit the prompt wording, target_answer formula, or grading acceptance for 'parallelogram_opp_angles_sr' (seed=1) to resolve the discrepancy between independent answer '20 \| opp. ∠s of ∥gram' and target ['20° \| opp. ∠s of ∥gram']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `rectangle_corner_angle_sr (KP=2, seed=1)` | Blind Solver computed '56 \| ∠s of rectangle = 90°' vs target ['56° \| ∠s of rectangle = 90°'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 56°.). Prompt: 'In rectangle $EFGH$, diagonal $EG$ splits $\\angle FEH$ into $\\angle FEG$ of $34^\\circ$ and $\\angle GEH$ of $a$. Find $a$ with reason.'. Reasoning: a + 34 = 90 => a = 56. Reason: ∠s of rectangle = 90°. | Audit the prompt wording, target_answer formula, or grading acceptance for 'rectangle_corner_angle_sr' (seed=1) to resolve the discrepancy between independent answer '56 \| ∠s of rectangle = 90°' and target ['56° \| ∠s of rectangle = 90°']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `rhombus_diags_bisect_angles_sr (KP=3, seed=2)` | Blind Solver computed '18 \| diags of rhombus bisect ∠s' vs target ['18° \| diags of rhombus bisect ∠s'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 18°.). Prompt: 'In rhombus $KLMN$ (four equal sides), diagonal $KM$ gives $\\angle NKM$ of $62^\\circ$ and $\\angle LKM$ of $3x + 8^\\circ$. Solve for $x$ with reason.'. Reasoning: 3x + 8 = 62 => 3x = 54 => x = 18. Reason: diags of rhombus bisect ∠s. | Audit the prompt wording, target_answer formula, or grading acceptance for 'rhombus_diags_bisect_angles_sr' (seed=2) to resolve the discrepancy between independent answer '18 \| diags of rhombus bisect ∠s' and target ['18° \| diags of rhombus bisect ∠s']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `rhombus_diags_perp_sr (KP=3, seed=1)` | Blind Solver computed '28 \| diags of rhombus bisect at 90°' vs target ['28° \| diags of rhombus bisect at 90°'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 28°.). Prompt: 'In rhombus $PQRS$ (four equal sides), diagonals meet at $T$ with $\\angle PTQ$ ($\\hat{T}_1$) of $4a - 22^\\circ$. Solve for $a$ and select the SA CAPS reason.'. Reasoning: 4a - 22 = 90 => 4a = 112 => a = 28. Reason: diags of rhombus bisect at 90°. | Audit the prompt wording, target_answer formula, or grading acceptance for 'rhombus_diags_perp_sr' (seed=1) to resolve the discrepancy between independent answer '28 \| diags of rhombus bisect at 90°' and target ['28° \| diags of rhombus bisect at 90°']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `square_diags_perp_sr (KP=2, seed=3)` | Blind Solver computed '22 \| diags of square = and ⊥' vs target ['22° \| diags of square = and ⊥'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 22°.). Prompt: 'In square $EFGH$, diagonals meet at $T$ with $\\angle ETF$ ($\\hat{T}_1$) of $4x + 2^\\circ$. Solve for $x$ and select the SA CAPS reason.'. Reasoning: 4x + 2 = 90 => 4x = 88 => x = 22. Reason: diags of square = and ⊥. | Audit the prompt wording, target_answer formula, or grading acceptance for 'square_diags_perp_sr' (seed=3) to resolve the discrepancy between independent answer '22 \| diags of square = and ⊥' and target ['22° \| diags of square = and ⊥']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `trapezium_coint_angles_sr (KP=1, seed=4)` | Blind Solver computed '122 \| co-int. ∠s; KL // NM' vs target ['122° \| co-int. ∠s; KL // NM'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 122°.). Prompt: 'In trapezium $KLMN$, $KL \\parallel NM$ and $\\angle K$ is $58^\\circ$. Calculate co-interior angle $y = \\angle N$ and select the SA CAPS reason.'. Reasoning: y + 58 = 180 => y = 122. Reason: co-int. ∠s; KL // NM. | Audit the prompt wording, target_answer formula, or grading acceptance for 'trapezium_coint_angles_sr' (seed=4) to resolve the discrepancy between independent answer '122 \| co-int. ∠s; KL // NM' and target ['122° \| co-int. ∠s; KL // NM']. |
| **HIGH** | CAPS Examiner | `caps_notation` | `lesson.md Worked Example 5` | Displayed equation step contains more than one '=' sign on a single line. | In Worked Example 5 step 2, 'x + x + 72^\circ + 56^\circ = 360^\circ \quad (\text{sum of int. }\angle\text{s of quad} = 360^\circ)' contains two '=' symbols on one line. Rephrase the reason to '(\text{sum of int. }\angle\text{s of quad})' or break into multi-line display so there is strictly one '=' per display line. |
| **HIGH** | CAPS Examiner | `grading_leak` | `task_id: kite_diag_perp_triangle_calc and kite_full_quad_angle_calc` | Prompt explicitly instructs student to '(include °)' for angle answers, but canonical_expr_strings only contains scalar numbers ('62' and '117'). | Update canonical_expr_strings to include degree targets (e.g. ['62°', '62'] and ['117°', '117']) so that learners following prompt instructions to write '62°' or '117°' are not incorrectly marked wrong. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `lesson.md line 2037` | Display equation ($$...$$) is 101 chars (> 95 mobile width limit): x + x + 72^\circ + 56^\circ = 360^\circ \quad (\text{sum of int. }\angle\text{s of quad} = 360^\circ... | Split or shorten the display equation at lesson.md line 2037 into <= 95 chars per line to prevent horizontal mobile overflow. |
