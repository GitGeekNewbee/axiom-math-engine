# Axiom QA Swarm Report: `gr9_ssg_014`

**Title:** Interior Angles of Polygons  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `BLOCK`  
**Audited:** 2026-12-14 20:18  
**Runtime:** 21.61s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **BLOCK** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `58.3%` (7/12) |
| Unique Answer Ratio (200 seeds) | `0.280` (H = 5.35 bits, max share = 6.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `5` / `0` / `2` / `0` |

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

- Unique Answer Ratio: `0.280` | Shannon Entropy: `5.35` bits | Max Single-Answer Share: `6.0%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `polygon_interior_sum_sr` | `1440 \| sum of int. ∠s of n-gon = (n - 2) × 180°` | `1440 \| sum of int. ∠s of n-gon = (n - 2) × 180°` | `PASS` | For n=10, S = (10-2)*180 = 1440 degrees. |
| 2 | `polygon_find_n_from_sum_sr` | `4 \| sum of int. ∠s of quad = 360°` | `4 \| sum of int. ∠s of n-gon = (n - 2) × 180°` | `FAIL` | REASON_MISMATCH: Your statement is correct, but your geometric reason does not match this step. Check the diagram markings and choose the ri |
| 2 | `regular_polygon_interior_sr` | `120 \| regular polygon: equal int. ∠s` | `120 \| regular polygon: equal int. ∠s` | `PASS` | Sum = (6-2)*180 = 720; 720 / 6 = 120 degrees. |
| 2 | `regular_polygon_algebraic_sr` | `42 \| regular polygon: equal int. ∠s` | `46 \| regular polygon: equal int. ∠s` | `FAIL` | STATEMENT_MISMATCH: Your geometric reason is correct, but your statement is incorrect. Recalculate using that geometric property. \| Solver: |
| 3 | `irregular_quad_missing_sr` | `66 \| sum of int. ∠s of quad = 360°` | `66 \| sum of int. ∠s of quad = 360°` | `PASS` | 112 + 74 + 108 + y = 360 => 294 + y = 360 => y = 66. |
| 1 | `irregular_pentagon_missing_sr` | `122 \| sum of int. ∠s of pentagon = 540°` | `122 \| sum of int. ∠s of pentagon = 540°` | `PASS` | 96 + 108 + 96 + 118 + m = 540 => 418 + m = 540 => m = 122. |
| 2 | `irregular_quad_algebraic_sr` | `48 \| sum of int. ∠s of quad = 360°` | `46 \| sum of int. ∠s of quad = 360°` | `FAIL` | STATEMENT_MISMATCH: Your geometric reason is correct, but your statement is incorrect. Recalculate using that geometric property. \| Solver: |
| 15 | `polygon_interior_sum_sr` | `1260 \| sum of int. ∠s of n-gon = (n - 2) × 180°` | `1260 \| sum of int. ∠s of n-gon = (n - 2) × 180°` | `PASS` | For n=9, S = (9-2)*180 = 1260 degrees. |
| 16 | `polygon_find_n_from_sum_sr` | `5 \| sum of int. ∠s of pentagon = 540°` | `5 \| sum of int. ∠s of n-gon = (n - 2) × 180°` | `FAIL` | REASON_MISMATCH: Your statement is correct, but your geometric reason does not match this step. Check the diagram markings and choose the ri |
| 16 | `regular_polygon_interior_sr` | `150 \| regular polygon: equal int. ∠s` | `150 \| regular polygon: equal int. ∠s` | `PASS` | For n=12, sum = 10*180 = 1800. 1800/12 = 150 degrees. |
| 23 | `regular_polygon_algebraic_sr` | `28 \| regular polygon: equal int. ∠s` | `46 \| regular polygon: equal int. ∠s` | `FAIL` | STATEMENT_MISMATCH: Your geometric reason is correct, but your statement is incorrect. Recalculate using that geometric property. \| Solver: |
| 24 | `irregular_quad_missing_sr` | `70 \| sum of int. ∠s of quad = 360°` | `70 \| sum of int. ∠s of quad = 360°` | `PASS` | 76 + 106 + 108 + x = 360 => 290 + x = 360 => x = 70. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **2** (Jargon: 1, Clarity: 0, Cognitive Leaps: 1)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `irregular_quad_algebraic_sr (KP=4, seed=2)` | Blind Solver computed '48 \| sum of int. ∠s of quad = 360°' vs target ['46 \| sum of int. ∠s of quad = 360°'] (STATEMENT_MISMATCH: Your geometric reason is correct, but your statement is incorrect. Recalculate using that geometric property.). Prompt: 'Irregular quadrilateral $EFGH$ has interior angles $2a + 8^\\circ$, $a + 12^\\circ$, $76^\\circ$, and $126^\\circ$. Solve for $a$ with reason.'. Reasoning: (2a+8) + (a+12) + 76 + 126 = 360 => 3a + 222 = 360 => 3a = 138 => a = 46 (Wait: 3a + 8 + 12 + 76 + 126 = 3a + 222 = 360 => 3a = 138 => a = 46). | Audit the prompt wording, target_answer formula, or grading acceptance for 'irregular_quad_algebraic_sr' (seed=2) to resolve the discrepancy between independent answer '48 \| sum of int. ∠s of quad = 360°' and target ['46 \| sum of int. ∠s of quad = 360°']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `polygon_find_n_from_sum_sr (KP=1, seed=16)` | Blind Solver computed '5 \| sum of int. ∠s of pentagon = 540°' vs target ['5 \| sum of int. ∠s of n-gon = (n - 2) × 180°'] (REASON_MISMATCH: Your statement is correct, but your geometric reason does not match this step. Check the diagram markings and choose the right SA CAPS reason.). Prompt: 'The interior angles of a convex polygon add up to $540^\\circ$. Determine the number of sides $n$ and select the SA CAPS reason.'. Reasoning: Sum is 540, which corresponds to a pentagon (n=5). | Audit the prompt wording, target_answer formula, or grading acceptance for 'polygon_find_n_from_sum_sr' (seed=16) to resolve the discrepancy between independent answer '5 \| sum of int. ∠s of pentagon = 540°' and target ['5 \| sum of int. ∠s of n-gon = (n - 2) × 180°']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `polygon_find_n_from_sum_sr (KP=1, seed=2)` | Blind Solver computed '4 \| sum of int. ∠s of quad = 360°' vs target ['4 \| sum of int. ∠s of n-gon = (n - 2) × 180°'] (REASON_MISMATCH: Your statement is correct, but your geometric reason does not match this step. Check the diagram markings and choose the right SA CAPS reason.). Prompt: 'The sum of the interior angles of a polygon is $360^\\circ$. Find the number of sides $n$ and select the SA CAPS reason.'. Reasoning: Sum of interior angles of a quadrilateral is 360 degrees, so n = 4. | Audit the prompt wording, target_answer formula, or grading acceptance for 'polygon_find_n_from_sum_sr' (seed=2) to resolve the discrepancy between independent answer '4 \| sum of int. ∠s of quad = 360°' and target ['4 \| sum of int. ∠s of n-gon = (n - 2) × 180°']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `regular_polygon_algebraic_sr (KP=3, seed=2)` | Blind Solver computed '42 \| regular polygon: equal int. ∠s' vs target ['46 \| regular polygon: equal int. ∠s'] (STATEMENT_MISMATCH: Your geometric reason is correct, but your statement is incorrect. Recalculate using that geometric property.). Prompt: 'One interior angle of a regular pentagon ($n = 5$) is $3a - 30^\\circ$. Solve for $a$ and select the SA CAPS reason.'. Reasoning: Sum = 540, each angle = 108. 3a - 30 = 108 => 3a = 138 => a = 46 (Wait, (5-2)*180 = 540, 540/5 = 108; 3a-30=108 => 3a=138 => a=46). | Audit the prompt wording, target_answer formula, or grading acceptance for 'regular_polygon_algebraic_sr' (seed=2) to resolve the discrepancy between independent answer '42 \| regular polygon: equal int. ∠s' and target ['46 \| regular polygon: equal int. ∠s']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `regular_polygon_algebraic_sr (KP=3, seed=23)` | Blind Solver computed '28 \| regular polygon: equal int. ∠s' vs target ['46 \| regular polygon: equal int. ∠s'] (STATEMENT_MISMATCH: Your geometric reason is correct, but your statement is incorrect. Recalculate using that geometric property.). Prompt: 'One interior angle of a regular hexagon ($n = 6$) is $3m - 18^\\circ$. Solve for $m$ and select the SA CAPS reason.'. Reasoning: Hexagon interior angle = 120. 3m - 18 = 120 => 3m = 138 => m = 46. (Wait: 3m - 18 = 120 => 3m = 138 => m = 46). | Audit the prompt wording, target_answer formula, or grading acceptance for 'regular_polygon_algebraic_sr' (seed=23) to resolve the discrepancy between independent answer '28 \| regular polygon: equal int. ∠s' and target ['46 \| regular polygon: equal int. ∠s']. |
| **MEDIUM** | EFAL Learner Persona | `step_gap` | `Q4 (regular_polygon_algebraic_sr)` | The worked example in the lesson shows an algebraic angle of a regular hexagon set to $120^	ext{o}$, but Q4 asks for a regular pentagon where the student must first calculate that one interior angle is $108^	ext{o}$ before setting $3a - 30^	ext{o} = 108^	ext{o}$. This missing first step is a slight cognitive jump. | Add a short worked example or mention in the lesson note that for regular polygons with algebraic angles, you must first find the single interior angle using $(n - 2) 	imes 180^	ext{o}   / n$ before setting up the equation. |
| **MEDIUM** | EFAL Learner Persona | `efal_jargon` | `lesson.md under Key Vocabulary` | The word 'decomposition' in 'Triangle Decomposition (Splitting Into Triangles)' sounds very scary and technical for Grade 9 EFAL learners. | Change 'Triangle Decomposition (Splitting Into Triangles)' to simply 'Splitting into Triangles (Triangle Decomposition)' so the friendly term comes first. |
