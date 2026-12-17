# Axiom QA Swarm Report: `gr9_ssg_008`

**Title:** Straight-Line Angle Rules (Naming Angles, Adjacent, Vertically Opposite & Revolution)  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `BLOCK`  
**Audited:** 2026-12-16 17:11  
**Runtime:** 56.48s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **BLOCK** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `0.0%` (0/12) |
| Unique Answer Ratio (200 seeds) | `0.662` (H = 5.49 bits, max share = 8.8%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `12` / `4` / `3` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **124** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **4** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `straight_line_point_sum_swap` | `PASS` | `straight_line_angles_sr` | `298` | Exact expected feedback triggered |
| `complementary_used_180` | `PASS` | `complementary_right_angle_sr` | `142` | Exact expected feedback triggered |
| `straight_line_treated_as_equal` | `PASS` | `straight_line_angles_sr` | `62` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.662` | Shannon Entropy: `5.49` bits | Max Single-Answer Share: `8.8%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **3**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **1**

## Agent 3: Blind Solver (`gemini-3.6-flash`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `straight_line_angles_sr` | `118 \| ∠s on a str. line` | `118° \| ∠s on a str. line` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 118°. \| Solver: Angles on a straight line add up |
| 2 | `complementary_right_angle_sr` | `52 \| adj. compl. ∠s` | `52° \| adj. compl. ∠s` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 52°. \| Solver: Adjacent complementary angles sum |
| 3 | `vert_opp_angles_sr` | `108 \| vert. opp. ∠s` | `108° \| vert. opp. ∠s` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 108°. \| Solver: Vertically opposite angles are e |
| 1 | `angles_around_point_sr` | `106 \| ∠s around a pt` | `106° \| ∠s around a pt` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 106°. \| Solver: Angles around a point sum to 360 |
| 2 | `straight_line_three_angles_sr` | `50 \| ∠s on a str. line` | `50° \| ∠s on a str. line` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 50°. \| Solver: Angles on a straight line add to  |
| 3 | `vert_opp_numbered_sr` | `60 \| vert. opp. ∠s` | `60° \| vert. opp. ∠s` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 60°. \| Solver: Vertically opposite angles are eq |
| 1 | `straight_line_algebraic_sr` | `24 \| ∠s on a str. line` | `24° \| ∠s on a str. line` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 24°. \| Solver: (4a + 20) + (2a + 16) = 180 => 6a |
| 2 | `vert_opp_algebraic_sr` | `32 \| vert. opp. ∠s` | `32° \| vert. opp. ∠s` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 32°. \| Solver: Vertically opposite angles are eq |
| 1 | `angles_around_point_algebraic_sr` | `48 \| ∠s around a pt` | `48° \| ∠s around a pt` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 48°. \| Solver: 90 + 116 + 2x + 10 + x = 360 => 3 |
| 2 | `complementary_right_angle_algebraic_calc` | `14°` | `14` | `FAIL` | VALUE_MISMATCH: Could not parse mathematical expression '14°'. \| Solver: (3x + 10) + (2x + 10) = 90 => 5x + 20 = 90 => 5x = 70 => x = 14°. |
| 6 | `vert_opp_angles_sr` | `128 \| vert. opp. ∠s` | `128° \| vert. opp. ∠s` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 128°. \| Solver: Vertically opposite angles are e |
| 6 | `vert_opp_numbered_sr` | `64 \| vert. opp. ∠s` | `64° \| vert. opp. ∠s` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 64°. \| Solver: Vertically opposite angles are eq |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **2** (Jargon: 1, Clarity: 1, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **2** (CAPS Notation: 1, Depth & Scaffolding: 0, Distractors & Solutions: 1)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `angles_around_point_algebraic_sr (KP=4, seed=1)` | Blind Solver computed '48 \| ∠s around a pt' vs target ['48° \| ∠s around a pt'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 48°.). Prompt: 'Four angles around point $G$ measure $90^\\circ$, $116^\\circ$, $2x + 10^\\circ$, and $x$. Solve for $x$ and select the SA CAPS reason.'. Reasoning: 90 + 116 + 2x + 10 + x = 360 => 3x + 216 = 360 => 3x = 144 => x = 48. | Audit the prompt wording, target_answer formula, or grading acceptance for 'angles_around_point_algebraic_sr' (seed=1) to resolve the discrepancy between independent answer '48 \| ∠s around a pt' and target ['48° \| ∠s around a pt']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `angles_around_point_sr (KP=2, seed=1)` | Blind Solver computed '106 \| ∠s around a pt' vs target ['106° \| ∠s around a pt'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 106°.). Prompt: 'Four angles around point $H$ measure $116^\\circ$, $72^\\circ$, $66^\\circ$, and $y$. Find $y$ and select the SA CAPS reason.'. Reasoning: Angles around a point sum to 360°. So y = 360° - (116° + 72° + 66°) = 106°. | Audit the prompt wording, target_answer formula, or grading acceptance for 'angles_around_point_sr' (seed=1) to resolve the discrepancy between independent answer '106 \| ∠s around a pt' and target ['106° \| ∠s around a pt']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `complementary_right_angle_algebraic_calc (KP=4, seed=2)` | Blind Solver computed '14°' vs target ['14'] (VALUE_MISMATCH: Could not parse mathematical expression '14°'.). Prompt: 'Perpendicular rays $MK \\perp ML$ form right angle $\\angle KML$, split by ray $MN$ into $3x + 10^\\circ$ and $2x + 10^\\circ$. Calculate $x$ (include the degree symbol).'. Reasoning: (3x + 10) + (2x + 10) = 90 => 5x + 20 = 90 => 5x = 70 => x = 14°. | Audit the prompt wording, target_answer formula, or grading acceptance for 'complementary_right_angle_algebraic_calc' (seed=2) to resolve the discrepancy between independent answer '14°' and target ['14']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `complementary_right_angle_sr (KP=1, seed=2)` | Blind Solver computed '52 \| adj. compl. ∠s' vs target ['52° \| adj. compl. ∠s'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 52°.). Prompt: 'Perpendicular rays $OP \\perp OR$ form right angle $\\angle POR$, split by ray $OQ$ into $\\angle POQ$ of $38^\\circ$ and $\\angle QOR$ of $k$. Find $k$ and select the SA CAPS reason.'. Reasoning: Adjacent complementary angles sum to 90°. So k = 90° - 38° = 52°. | Audit the prompt wording, target_answer formula, or grading acceptance for 'complementary_right_angle_sr' (seed=2) to resolve the discrepancy between independent answer '52 \| adj. compl. ∠s' and target ['52° \| adj. compl. ∠s']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `straight_line_algebraic_sr (KP=3, seed=1)` | Blind Solver computed '24 \| ∠s on a str. line' vs target ['24° \| ∠s on a str. line'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 24°.). Prompt: 'On straight line $KML$, adjacent angles $\\angle KMN$ and $\\angle NML$ measure $4a + 20^\\circ$ and $2a + 16^\\circ$. Solve for $a$ and select the SA CAPS reason.'. Reasoning: (4a + 20) + (2a + 16) = 180 => 6a + 36 = 180 => 6a = 144 => a = 24. | Audit the prompt wording, target_answer formula, or grading acceptance for 'straight_line_algebraic_sr' (seed=1) to resolve the discrepancy between independent answer '24 \| ∠s on a str. line' and target ['24° \| ∠s on a str. line']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `straight_line_angles_sr (KP=1, seed=1)` | Blind Solver computed '118 \| ∠s on a str. line' vs target ['118° \| ∠s on a str. line'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 118°.). Prompt: 'On straight line $PQR$, $\\angle PQS$ is $62^\\circ$ and $\\angle SQR$ is $k$. Find $k$ and select the SA CAPS reason.'. Reasoning: Angles on a straight line add up to 180°. So k = 180° - 62° = 118°. | Audit the prompt wording, target_answer formula, or grading acceptance for 'straight_line_angles_sr' (seed=1) to resolve the discrepancy between independent answer '118 \| ∠s on a str. line' and target ['118° \| ∠s on a str. line']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `straight_line_three_angles_sr (KP=2, seed=2)` | Blind Solver computed '50 \| ∠s on a str. line' vs target ['50° \| ∠s on a str. line'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 50°.). Prompt: 'On straight line $DEF$, $\\angle DEG$ is $40^\\circ$, $\\angle GEJ$ is $90^\\circ$, and $\\angle JEF$ is $k$. Find $k$ and select the SA CAPS reason.'. Reasoning: Angles on a straight line add to 180°. So k = 180° - (40° + 90°) = 50°. | Audit the prompt wording, target_answer formula, or grading acceptance for 'straight_line_three_angles_sr' (seed=2) to resolve the discrepancy between independent answer '50 \| ∠s on a str. line' and target ['50° \| ∠s on a str. line']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `vert_opp_algebraic_sr (KP=3, seed=2)` | Blind Solver computed '32 \| vert. opp. ∠s' vs target ['32° \| vert. opp. ∠s'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 32°.). Prompt: 'Straight lines $GH$ and $JT$ intersect at $M$ with vertically opposite angles $3y - 24^\\circ$ and $y + 40^\\circ$. Solve for $y$ and select the SA CAPS reason.'. Reasoning: Vertically opposite angles are equal: 3y - 24 = y + 40 => 2y = 64 => y = 32. | Audit the prompt wording, target_answer formula, or grading acceptance for 'vert_opp_algebraic_sr' (seed=2) to resolve the discrepancy between independent answer '32 \| vert. opp. ∠s' and target ['32° \| vert. opp. ∠s']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `vert_opp_angles_sr (KP=1, seed=3)` | Blind Solver computed '108 \| vert. opp. ∠s' vs target ['108° \| vert. opp. ∠s'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 108°.). Prompt: 'Straight lines $AB$ and $CD$ cross at $O$, with $\\angle AOC$ measuring $108^\\circ$. Find $k = \\angle BOD$ and select the SA CAPS reason.'. Reasoning: Vertically opposite angles are equal, so k = 108°. | Audit the prompt wording, target_answer formula, or grading acceptance for 'vert_opp_angles_sr' (seed=3) to resolve the discrepancy between independent answer '108 \| vert. opp. ∠s' and target ['108° \| vert. opp. ∠s']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `vert_opp_angles_sr (KP=1, seed=6)` | Blind Solver computed '128 \| vert. opp. ∠s' vs target ['128° \| vert. opp. ∠s'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 128°.). Prompt: 'Straight lines $PQ$ and $RS$ cross at $O$, with $\\angle POR$ measuring $128^\\circ$. Find $a = \\angle QOS$ and select the SA CAPS reason.'. Reasoning: Vertically opposite angles are equal, so a = 128°. | Audit the prompt wording, target_answer formula, or grading acceptance for 'vert_opp_angles_sr' (seed=6) to resolve the discrepancy between independent answer '128 \| vert. opp. ∠s' and target ['128° \| vert. opp. ∠s']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `vert_opp_numbered_sr (KP=2, seed=3)` | Blind Solver computed '60 \| vert. opp. ∠s' vs target ['60° \| vert. opp. ∠s'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 60°.). Prompt: 'Straight lines $UV$ and $WZ$ intersect at $O$, with numbered angle $\\hat{O}_1$ measuring $60^\\circ$. Find $a = \\hat{O}_2$ and select the SA CAPS reason.'. Reasoning: Vertically opposite angles are equal, so a = 60°. | Audit the prompt wording, target_answer formula, or grading acceptance for 'vert_opp_numbered_sr' (seed=3) to resolve the discrepancy between independent answer '60 \| vert. opp. ∠s' and target ['60° \| vert. opp. ∠s']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `vert_opp_numbered_sr (KP=2, seed=6)` | Blind Solver computed '64 \| vert. opp. ∠s' vs target ['64° \| vert. opp. ∠s'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 64°.). Prompt: 'Straight lines $GH$ and $JT$ intersect at $M$, with numbered angle $\\hat{M}_1$ measuring $64^\\circ$. Find $a = \\hat{M}_2$ and select the SA CAPS reason.'. Reasoning: Vertically opposite angles are equal, so a = 64°. | Audit the prompt wording, target_answer formula, or grading acceptance for 'vert_opp_numbered_sr' (seed=6) to resolve the discrepancy between independent answer '64 \| vert. opp. ∠s' and target ['64° \| vert. opp. ∠s']. |
| **HIGH** | CAPS Examiner | `caps_notation` | `task_id: complementary_right_angle_algebraic_calc, seed 2` | Canonical expression string '14' omits the mandatory degree symbol (°), contradicting the prompt's explicit instruction to include it. | Update canonical_expr_strings to ['14°'] so that degree symbol enforcement aligns with CAPS geometry rules and the task prompt requirement. |
| **HIGH** | EFAL Learner Persona | `caps_notation` | `vert_opp_numbered_sr (seed 3)` | Without a diagram showing the relative positions of numbered angles around vertex O, it is ambiguous whether angle O_2 is adjacent to angle O_1 (summing to 180°) or vertically opposite to angle O_1 (equal to 60°). By standard sequential numbering around a vertex, O_1 and O_2 are adjacent. | Clarify the prompt by specifying that O_2 is vertically opposite to O_1, or change the target angle to O_3 (which is standardly opposite O_1) and explicitly state the spatial relationship in the text if no diagram is rendered. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `angles_around_point_algebraic_sr (KP=4, seed=1) vs ## Worked Example 4: Angles Around a Point (Revolution With Algebra)` | Generated prompt expression '2x+10^\circ' collides with worked example expression in lesson.md (## Worked Example 4: Angles Around a Point (Revolution With Algebra)). | Add a parameter constraint in 'gr9_ssg_008' (angles_around_point_algebraic_sr) to exclude the worked example expression '2x+10^\circ' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `complementary_right_angle_algebraic_calc (KP=4, seed=2) vs ## Worked Example 4: Angles Around a Point (Revolution With Algebra)` | Generated prompt expression '2x+10^\circ' collides with worked example expression in lesson.md (## Worked Example 4: Angles Around a Point (Revolution With Algebra)). | Add a parameter constraint in 'gr9_ssg_008' (complementary_right_angle_algebraic_calc) to exclude the worked example expression '2x+10^\circ' from lesson.md. |
| **MEDIUM** | CAPS Examiner | `schema_mismatch` | `task_id: complementary_right_angle_algebraic_calc, seed 2` | Task defines ui_input_type as 'math_input' and grading_mode as 'symbolic_exact', but redundantly includes an unused mc_options array. | Remove the redundant mc_options array from math_input task definitions to prevent UI schema confusion. |
| **MEDIUM** | EFAL Learner Persona | `efal_jargon` | `lesson.md (## Key Vocabulary (EFAL Key Cards))` | The term 'intersect' / 'intersecting' is used repeatedly in the core rules, Worked Example 3, and Practice Prompts 3 and 6, but it is missing from the EFAL Key Cards. | Add an entry for 'Intersect / Intersecting Lines' to the Key Vocabulary section (e.g., 'Intersect: Lines that cross each other at a single point'). |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `lesson.md line 694` | Display equation ($$...$$) is 102 chars (> 95 mobile width limit): (2x + 10^\circ) + (x + 30^\circ) + 110^\circ + 90^\circ = 360^\circ \quad (\angle\text{s around a pt... | Split or shorten the display equation at lesson.md line 694 into <= 95 chars per line to prevent horizontal mobile overflow. |
