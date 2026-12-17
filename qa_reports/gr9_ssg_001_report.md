# Axiom QA Swarm Report: `gr9_ssg_001`

**Title:** Triangles and Exterior Angle of a Triangle  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `BLOCK`  
**Audited:** 2026-12-16 17:16  
**Runtime:** 48.24s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **BLOCK** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `16.7%` (2/12) |
| Unique Answer Ratio (200 seeds) | `0.662` (H = 5.42 bits, max share = 4.3%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `4 / 5` |
| Issue Counts (Crit / High / Med / Low) | `10` / `3` / `1` / `1` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **118** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **8** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `exterior_adjacent_confusion` | `PASS` | `exterior_angle_find_int_sr` | `72` | Exact expected feedback triggered |
| `isosceles_forgot_divide_by_two` | `PASS` | `triangle_isosceles_find_base_calc` | `124` | Exact expected feedback triggered |
| `triangle_sum_used_360` | `PASS` | `triangle_interior_sum_sr` | `246` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.662` | Shannon Entropy: `5.42` bits | Max Single-Answer Share: `4.3%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.6-flash`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `triangle_interior_sum_sr` | `66 \| sum of ∠s in △` | `66° \| sum of ∠s in △` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 66°. \| Solver: Sum of interior angles of a trian |
| 2 | `triangle_classify_mcq` | `D` | `Equilateral and acute-angled triangle` | `PASS` | Equal sides mean equilateral triangle, and 60° interior angles are acute, so it is an Equilateral and acute-angled triangle. |
| 3 | `triangle_right_angle_sr` | `41 \| sum of ∠s in △` | `41° \| sum of ∠s in △` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 41°. \| Solver: Sum of interior angles of a trian |
| 5 | `triangle_equilateral_algebra_sr` | `18 \| equilateral △` | `18° \| equilateral △` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 18°. \| Solver: Each interior angle of an equilat |
| 1 | `isosceles_base_algebra_sr` | `30 \| ∠s opp. equal sides` | `30° \| ∠s opp. equal sides` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 30°. \| Solver: Base angles opposite equal sides  |
| 2 | `isosceles_converse_side_sr` | `5 \| sides opp. equal ∠s` | `5 \| sides opp. equal ∠s` | `PASS` | Sides opposite equal angles are equal. DE = DF => 2m + 2 = 12 => 2m = 10 => m = 5. |
| 1 | `exterior_angle_find_ext_sr` | `108 \| ext. ∠ of △` | `108° \| ext. ∠ of △` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 108°. \| Solver: Exterior angle equals the sum of |
| 2 | `exterior_angle_find_int_sr` | `52 \| ext. ∠ of △` | `52° \| ext. ∠ of △` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 52°. \| Solver: Exterior angle equals sum of oppo |
| 1 | `triangle_ext_algebraic_sr` | `32 \| ext. ∠ of △` | `32° \| ext. ∠ of △` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 32°. \| Solver: Exterior angle equals sum of oppo |
| 2 | `triangle_isosceles_find_base_calc` | `62°` | `62` | `FAIL` | VALUE_MISMATCH: Could not parse mathematical expression '62°'. \| Solver: Base angles of isosceles triangle are equal: (180 - 56) / 2 = 62°. |
| 3 | `triangle_sum_algebraic_sr` | `38 \| sum of ∠s in △` | `38° \| sum of ∠s in △` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 38°. \| Solver: Sum of interior angles of a trian |
| 19 | `triangle_interior_sum_sr` | `68 \| sum of ∠s in △` | `68° \| sum of ∠s in △` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 68°. \| Solver: Sum of interior angles of a trian |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **2** (Jargon: 1, Clarity: 0, Cognitive Leaps: 1)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **4 / 5**
- Flags Raised: **3** (CAPS Notation: 1, Depth & Scaffolding: 1, Distractors & Solutions: 1)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `exterior_angle_find_ext_sr (KP=3, seed=1)` | Blind Solver computed '108 \| ext. ∠ of △' vs target ['108° \| ext. ∠ of △'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 108°.). Prompt: 'In $\\triangle UVW$, side $VW$ extends to $T$, with $\\angle U$ of $66^\\circ$ and $\\angle V$ of $42^\\circ$. Find $x = \\angle UWT$ and select the SA CAPS reason.'. Reasoning: Exterior angle equals the sum of two opposite interior angles. 66 + 42 = 108. | Audit the prompt wording, target_answer formula, or grading acceptance for 'exterior_angle_find_ext_sr' (seed=1) to resolve the discrepancy between independent answer '108 \| ext. ∠ of △' and target ['108° \| ext. ∠ of △']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `exterior_angle_find_int_sr (KP=3, seed=2)` | Blind Solver computed '52 \| ext. ∠ of △' vs target ['52° \| ext. ∠ of △'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 52°.). Prompt: 'In $\\triangle KLM$, exterior angle $\\angle KMN$ is $108^\\circ$ and $\\angle K$ is $56^\\circ$. Find $a = \\angle L$ and select the SA CAPS reason.'. Reasoning: Exterior angle equals sum of opposite interior angles. 56 + a = 108 => a = 52. | Audit the prompt wording, target_answer formula, or grading acceptance for 'exterior_angle_find_int_sr' (seed=2) to resolve the discrepancy between independent answer '52 \| ext. ∠ of △' and target ['52° \| ext. ∠ of △']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `isosceles_base_algebra_sr (KP=2, seed=1)` | Blind Solver computed '30 \| ∠s opp. equal sides' vs target ['30° \| ∠s opp. equal sides'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 30°.). Prompt: 'In $\\triangle KLM$, side $KL$ equals side $KM$, $\\angle M$ is $58^\\circ$, and $\\angle L$ is $2y - 2^\\circ$. Solve for $y$ and select the SA CAPS reason.'. Reasoning: Base angles opposite equal sides are equal. 2y - 2 = 58 => 2y = 60 => y = 30. | Audit the prompt wording, target_answer formula, or grading acceptance for 'isosceles_base_algebra_sr' (seed=1) to resolve the discrepancy between independent answer '30 \| ∠s opp. equal sides' and target ['30° \| ∠s opp. equal sides']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `triangle_equilateral_algebra_sr (KP=1, seed=5)` | Blind Solver computed '18 \| equilateral △' vs target ['18° \| equilateral △'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 18°.). Prompt: 'In equilateral $\\triangle DEF$, interior angle $\\angle D$ is $4k - 12^\\circ$. Solve for $k$ and select the SA CAPS reason.'. Reasoning: Each interior angle of an equilateral triangle is 60°. 4k - 12 = 60 => 4k = 72 => k = 18. | Audit the prompt wording, target_answer formula, or grading acceptance for 'triangle_equilateral_algebra_sr' (seed=5) to resolve the discrepancy between independent answer '18 \| equilateral △' and target ['18° \| equilateral △']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `triangle_ext_algebraic_sr (KP=4, seed=1)` | Blind Solver computed '32 \| ext. ∠ of △' vs target ['32° \| ext. ∠ of △'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 32°.). Prompt: 'In $\\triangle PQR$, exterior angle $\\angle PRS$ is $3x + 22^\\circ$, while $\\angle P$ is $x + 34^\\circ$ and $\\angle Q$ is $x + 20^\\circ$. Solve for $x$ with reason.'. Reasoning: Exterior angle equals sum of opposite interior angles. 3x + 22 = (x + 34) + (x + 20) => x = 32. | Audit the prompt wording, target_answer formula, or grading acceptance for 'triangle_ext_algebraic_sr' (seed=1) to resolve the discrepancy between independent answer '32 \| ext. ∠ of △' and target ['32° \| ext. ∠ of △']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `triangle_interior_sum_sr (KP=1, seed=1)` | Blind Solver computed '66 \| sum of ∠s in △' vs target ['66° \| sum of ∠s in △'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 66°.). Prompt: 'In $\\triangle PQR$, $\\angle P$ is $44^\\circ$ and $\\angle Q$ is $70^\\circ$. Find $y = \\angle R$ and select the SA CAPS reason.'. Reasoning: Sum of interior angles of a triangle is 180°. 180 - 44 - 70 = 66. | Audit the prompt wording, target_answer formula, or grading acceptance for 'triangle_interior_sum_sr' (seed=1) to resolve the discrepancy between independent answer '66 \| sum of ∠s in △' and target ['66° \| sum of ∠s in △']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `triangle_interior_sum_sr (KP=1, seed=19)` | Blind Solver computed '68 \| sum of ∠s in △' vs target ['68° \| sum of ∠s in △'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 68°.). Prompt: 'In $\\triangle PQR$, $\\angle P$ is $62^\\circ$ and $\\angle Q$ is $50^\\circ$. Find $k = \\angle R$ and select the SA CAPS reason.'. Reasoning: Sum of interior angles of a triangle is 180°. 180 - 62 - 50 = 68. | Audit the prompt wording, target_answer formula, or grading acceptance for 'triangle_interior_sum_sr' (seed=19) to resolve the discrepancy between independent answer '68 \| sum of ∠s in △' and target ['68° \| sum of ∠s in △']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `triangle_isosceles_find_base_calc (KP=4, seed=2)` | Blind Solver computed '62°' vs target ['62'] (VALUE_MISMATCH: Could not parse mathematical expression '62°'.). Prompt: 'In isosceles $\\triangle KLM$, side $KL$ equals side $KM$ and apex angle $\\angle K$ is $56^\\circ$. Calculate base angle $y = \\angle L$ (include the degree symbol).'. Reasoning: Base angles of isosceles triangle are equal: (180 - 56) / 2 = 62°. | Audit the prompt wording, target_answer formula, or grading acceptance for 'triangle_isosceles_find_base_calc' (seed=2) to resolve the discrepancy between independent answer '62°' and target ['62']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `triangle_right_angle_sr (KP=1, seed=3)` | Blind Solver computed '41 \| sum of ∠s in △' vs target ['41° \| sum of ∠s in △'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 41°.). Prompt: 'In right-angled $\\triangle ABC$, $\\angle B$ is $90^\\circ$ and $\\angle A$ is $49^\\circ$. Find $y = \\angle C$ and select the SA CAPS reason.'. Reasoning: Sum of interior angles of a triangle is 180°. 180 - 90 - 49 = 41. | Audit the prompt wording, target_answer formula, or grading acceptance for 'triangle_right_angle_sr' (seed=3) to resolve the discrepancy between independent answer '41 \| sum of ∠s in △' and target ['41° \| sum of ∠s in △']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `triangle_sum_algebraic_sr (KP=4, seed=3)` | Blind Solver computed '38 \| sum of ∠s in △' vs target ['38° \| sum of ∠s in △'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 38°.). Prompt: 'In $\\triangle DEF$, the three interior angles are $2k - 6^\\circ$, $k$, and $72^\\circ$. Solve for $k$ and select the SA CAPS reason.'. Reasoning: Sum of interior angles of a triangle is 180°. (2k - 6) + k + 72 = 180 => 3k = 114 => k = 38. | Audit the prompt wording, target_answer formula, or grading acceptance for 'triangle_sum_algebraic_sr' (seed=3) to resolve the discrepancy between independent answer '38 \| sum of ∠s in △' and target ['38° \| sum of ∠s in △']. |
| **HIGH** | CAPS Examiner | `caps_notation` | `triangle_isosceles_find_base_calc (seed 2)` | Prompt instructs student to include degree symbol, but canonical answer string lacks '°'. | In 'triangle_isosceles_find_base_calc', the prompt text explicitly asks students to '(include the degree symbol)', but 'canonical_expr_strings' is set to ["62"]. Ensure canonical expression strings accept both "62°" and "62" (or align prompt instruction with grading engine expectation) so students who follow the prompt instruction are not marked incorrect. |
| **HIGH** | CAPS Examiner | `grading_leak` | `triangle_isosceles_find_base_calc (seed 2)` | Grading discrepancy between prompt instructions and canonical target string. | Update 'canonical_expr_strings' for 'triangle_isosceles_find_base_calc' to include "62°" alongside "62" to prevent exact string matching from rejecting valid student entries containing the degree symbol. |
| **HIGH** | EFAL Learner Persona | `step_gap` | `task_id: isosceles_converse_side_sr, seed: 2` | Prompt 6 requires learners to apply the converse theorem (sides opp. equal ∠s) to set up and solve an algebraic equation for side lengths (2m + 2 = 12), but all Worked Examples in lesson.md only model angle calculations. | Add a Worked Example or explicit sub-step in lesson.md showing how to set side length expressions equal when opposite angles are equal using the reason 'sides opp. equal ∠s'. |
| **MEDIUM** | EFAL Learner Persona | `efal_jargon` | `lesson.md section 2` | The term 'canonical' in 'Write each exact canonical SA CAPS reason' is advanced teacher jargon not explained in the Key Vocabulary. | Replace 'canonical SA CAPS reason' with 'accepted SA CAPS reason' or 'standard SA CAPS reason'. |
| **LOW** | CAPS Examiner | `step_gap` | `triangle_ext_algebraic_sr (seed 1)` | Solution steps skip explicit variable and constant transposition step. | In 'solution_steps_sa_latex', insert the explicit transposition step '$3x - 2x = 54^\circ - 22^\circ$' between '$3x + 22^\circ = 2x + 54^\circ$' and '$x = 32^\circ$' for complete DI scaffolding. |
