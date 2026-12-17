# Axiom QA Swarm Report: `gr9_ssg_014`

**Title:** Interior Angles of Polygons  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `BLOCK`  
**Audited:** 2026-12-16 17:20  
**Runtime:** 21.90s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **BLOCK** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `16.7%` (2/12) |
| Unique Answer Ratio (200 seeds) | `0.487` (H = 5.01 bits, max share = 6.2%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `10` / `0` / `4` / `0` |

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
- Mobile KaTeX Width Overflows (> 95 chars): **4**

## Agent 3: Blind Solver (`gemini-3.6-flash`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `polygon_interior_sum_sr` | `1440 \| sum of int. ∠s of n-gon = (n - 2) × 180°` | `1 440° \| sum of int. ∠s of n-gon = (n - 2) × 180°` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 20°. \| Solver: Sum = (10 - 2) * 180 = 1440°. |
| 2 | `polygon_find_n_from_sum_sr` | `7 \| sum of int. ∠s of n-gon = (n - 2) × 180°` | `7 \| sum of int. ∠s of n-gon = (n - 2) × 180°` | `PASS` | 900 = (n - 2) * 180 => n - 2 = 5 => n = 7. |
| 2 | `regular_polygon_interior_sr` | `120 \| regular polygon: equal int. ∠s` | `120° \| regular polygon: equal int. ∠s` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 120°. \| Solver: Sum = (6 - 2) * 180 = 720, each  |
| 2 | `regular_polygon_algebraic_sr` | `36 \| regular polygon: equal int. ∠s` | `46° \| regular polygon: equal int. ∠s` | `FAIL` | STATEMENT_MISMATCH: Your geometric reason is correct, but your statement is incorrect. Recalculate using that geometric property. \| Solver: |
| 3 | `irregular_quad_missing_sr` | `66 \| sum of int. ∠s of quad = 360°` | `66° \| sum of int. ∠s of quad = 360°` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 66°. \| Solver: 360 - (112 + 74 + 108) = 360 - 29 |
| 1 | `irregular_pentagon_missing_sr` | `122 \| sum of int. ∠s of pentagon = 540°` | `122° \| sum of int. ∠s of pentagon = 540°` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 122°. \| Solver: 540 - (96 + 108 + 96 + 118) = 54 |
| 2 | `irregular_quad_algebraic_sr` | `38 \| sum of int. ∠s of quad = 360°` | `46° \| sum of int. ∠s of quad = 360°` | `FAIL` | STATEMENT_MISMATCH: Your geometric reason is correct, but your statement is incorrect. Recalculate using that geometric property. \| Solver: |
| 15 | `polygon_interior_sum_sr` | `1260 \| sum of int. ∠s of n-gon = (n - 2) × 180°` | `1 260° \| sum of int. ∠s of n-gon = (n - 2) × 180°` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 20°. \| Solver: (9 - 2) * 180 = 1260°. |
| 16 | `polygon_find_n_from_sum_sr` | `6 \| sum of int. ∠s of n-gon = (n - 2) × 180°` | `6 \| sum of int. ∠s of n-gon = (n - 2) × 180°` | `PASS` | 720 = (n - 2) * 180 => n - 2 = 4 => n = 6. |
| 16 | `regular_polygon_interior_sr` | `150 \| regular polygon: equal int. ∠s` | `150° \| regular polygon: equal int. ∠s` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 150°. \| Solver: (12 - 2) * 180 / 12 = 1800 / 12  |
| 6 | `irregular_quad_missing_sr` | `106 \| sum of int. ∠s of quad = 360°` | `106° \| sum of int. ∠s of quad = 360°` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 106°. \| Solver: 360 - (104 + 74 + 76) = 360 - 25 |
| 15 | `irregular_pentagon_missing_sr` | `108 \| sum of int. ∠s of pentagon = 540°` | `108° \| sum of int. ∠s of pentagon = 540°` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 108°. \| Solver: 540 - (124 + 108 + 104 + 96) = 5 |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `irregular_pentagon_missing_sr (KP=4, seed=1)` | Blind Solver computed '122 \| sum of int. ∠s of pentagon = 540°' vs target ['122° \| sum of int. ∠s of pentagon = 540°'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 122°.). Prompt: 'Irregular pentagon $UVWZT$ has four angles of $96^\\circ$, $108^\\circ$, $96^\\circ$, and $118^\\circ$. Find the fifth angle $m$ with reason.'. Reasoning: 540 - (96 + 108 + 96 + 118) = 540 - 418 = 122°. | Audit the prompt wording, target_answer formula, or grading acceptance for 'irregular_pentagon_missing_sr' (seed=1) to resolve the discrepancy between independent answer '122 \| sum of int. ∠s of pentagon = 540°' and target ['122° \| sum of int. ∠s of pentagon = 540°']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `irregular_pentagon_missing_sr (KP=4, seed=15)` | Blind Solver computed '108 \| sum of int. ∠s of pentagon = 540°' vs target ['108° \| sum of int. ∠s of pentagon = 540°'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 108°.). Prompt: 'Irregular pentagon $DEFGH$ has four angles of $124^\\circ$, $108^\\circ$, $104^\\circ$, and $96^\\circ$. Find the fifth angle $y$ with reason.'. Reasoning: 540 - (124 + 108 + 104 + 96) = 540 - 432 = 108°. | Audit the prompt wording, target_answer formula, or grading acceptance for 'irregular_pentagon_missing_sr' (seed=15) to resolve the discrepancy between independent answer '108 \| sum of int. ∠s of pentagon = 540°' and target ['108° \| sum of int. ∠s of pentagon = 540°']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `irregular_quad_algebraic_sr (KP=4, seed=2)` | Blind Solver computed '38 \| sum of int. ∠s of quad = 360°' vs target ['46° \| sum of int. ∠s of quad = 360°'] (STATEMENT_MISMATCH: Your geometric reason is correct, but your statement is incorrect. Recalculate using that geometric property.). Prompt: 'Irregular quadrilateral $EFGH$ has interior angles $2a + 8^\\circ$, $a + 12^\\circ$, $76^\\circ$, and $126^\\circ$. Solve for $a$ with reason.'. Reasoning: (2a + 8) + (a + 12) + 76 + 126 = 360 => 3a + 222 = 360 => 3a = 138 => a = 46? Wait, 2a + 8 + a + 12 + 76 + 126 = 3a + 222 = 360 => 3a = 138 => a = 46. Let's write 46. | Audit the prompt wording, target_answer formula, or grading acceptance for 'irregular_quad_algebraic_sr' (seed=2) to resolve the discrepancy between independent answer '38 \| sum of int. ∠s of quad = 360°' and target ['46° \| sum of int. ∠s of quad = 360°']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `irregular_quad_missing_sr (KP=3, seed=3)` | Blind Solver computed '66 \| sum of int. ∠s of quad = 360°' vs target ['66° \| sum of int. ∠s of quad = 360°'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 66°.). Prompt: 'Irregular quadrilateral $DEFG$ has interior angles $112^\\circ$, $74^\\circ$, $108^\\circ$, and $y$. Find $y$ and select the SA CAPS reason.'. Reasoning: 360 - (112 + 74 + 108) = 360 - 294 = 66°. | Audit the prompt wording, target_answer formula, or grading acceptance for 'irregular_quad_missing_sr' (seed=3) to resolve the discrepancy between independent answer '66 \| sum of int. ∠s of quad = 360°' and target ['66° \| sum of int. ∠s of quad = 360°']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `irregular_quad_missing_sr (KP=3, seed=6)` | Blind Solver computed '106 \| sum of int. ∠s of quad = 360°' vs target ['106° \| sum of int. ∠s of quad = 360°'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 106°.). Prompt: 'Irregular quadrilateral $EFGH$ has interior angles $104^\\circ$, $74^\\circ$, $76^\\circ$, and $k$. Find $k$ and select the SA CAPS reason.'. Reasoning: 360 - (104 + 74 + 76) = 360 - 254 = 106°. | Audit the prompt wording, target_answer formula, or grading acceptance for 'irregular_quad_missing_sr' (seed=6) to resolve the discrepancy between independent answer '106 \| sum of int. ∠s of quad = 360°' and target ['106° \| sum of int. ∠s of quad = 360°']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `polygon_interior_sum_sr (KP=1, seed=1)` | Blind Solver computed '1440 \| sum of int. ∠s of n-gon = (n - 2) × 180°' vs target ['1 440° \| sum of int. ∠s of n-gon = (n - 2) × 180°'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 20°.). Prompt: 'Split a decagon ($n = 10$) into triangles from one vertex. Calculate its interior angle sum $S$ and select the SA CAPS reason.'. Reasoning: Sum = (10 - 2) * 180 = 1440°. | Audit the prompt wording, target_answer formula, or grading acceptance for 'polygon_interior_sum_sr' (seed=1) to resolve the discrepancy between independent answer '1440 \| sum of int. ∠s of n-gon = (n - 2) × 180°' and target ['1 440° \| sum of int. ∠s of n-gon = (n - 2) × 180°']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `polygon_interior_sum_sr (KP=1, seed=15)` | Blind Solver computed '1260 \| sum of int. ∠s of n-gon = (n - 2) × 180°' vs target ['1 260° \| sum of int. ∠s of n-gon = (n - 2) × 180°'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 20°.). Prompt: 'Split a nonagon ($n = 9$) into triangles from one vertex. Calculate its interior angle sum $S$ and select the SA CAPS reason.'. Reasoning: (9 - 2) * 180 = 1260°. | Audit the prompt wording, target_answer formula, or grading acceptance for 'polygon_interior_sum_sr' (seed=15) to resolve the discrepancy between independent answer '1260 \| sum of int. ∠s of n-gon = (n - 2) × 180°' and target ['1 260° \| sum of int. ∠s of n-gon = (n - 2) × 180°']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `regular_polygon_algebraic_sr (KP=3, seed=2)` | Blind Solver computed '36 \| regular polygon: equal int. ∠s' vs target ['46° \| regular polygon: equal int. ∠s'] (STATEMENT_MISMATCH: Your geometric reason is correct, but your statement is incorrect. Recalculate using that geometric property.). Prompt: 'One interior angle of a regular pentagon ($n = 5$) is $3a - 30^\\circ$. Solve for $a$ and select the SA CAPS reason.'. Reasoning: Sum for pentagon is 540, each angle = 108. 3a - 30 = 108 => 3a = 138 => a = 46? Wait, sum of pentagon is 540, 540/5 = 108. 3a - 30 = 108 => 3a = 138 => a = 46. Let's recheck: 3(46)-30 = 138-30 = 108. | Audit the prompt wording, target_answer formula, or grading acceptance for 'regular_polygon_algebraic_sr' (seed=2) to resolve the discrepancy between independent answer '36 \| regular polygon: equal int. ∠s' and target ['46° \| regular polygon: equal int. ∠s']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `regular_polygon_interior_sr (KP=2, seed=16)` | Blind Solver computed '150 \| regular polygon: equal int. ∠s' vs target ['150° \| regular polygon: equal int. ∠s'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 150°.). Prompt: 'Calculate the size of one interior angle $y$ of a regular dodecagon ($n = 12$) and select the SA CAPS reason.'. Reasoning: (12 - 2) * 180 / 12 = 1800 / 12 = 150°. | Audit the prompt wording, target_answer formula, or grading acceptance for 'regular_polygon_interior_sr' (seed=16) to resolve the discrepancy between independent answer '150 \| regular polygon: equal int. ∠s' and target ['150° \| regular polygon: equal int. ∠s']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `regular_polygon_interior_sr (KP=2, seed=2)` | Blind Solver computed '120 \| regular polygon: equal int. ∠s' vs target ['120° \| regular polygon: equal int. ∠s'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 120°.). Prompt: 'Calculate the size of one interior angle $x$ of a regular hexagon ($n = 6$) and select the SA CAPS reason.'. Reasoning: Sum = (6 - 2) * 180 = 720, each = 720 / 6 = 120°. | Audit the prompt wording, target_answer formula, or grading acceptance for 'regular_polygon_interior_sr' (seed=2) to resolve the discrepancy between independent answer '120 \| regular polygon: equal int. ∠s' and target ['120° \| regular polygon: equal int. ∠s']. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `lesson.md line 269` | Display equation ($$...$$) is 113 chars (> 95 mobile width limit): S = (6 - 2) \times 180^\circ \quad (\text{sum of int. }\angle\text{s of }n\text{-gon} = (n - 2) \tim... | Split or shorten the display equation at lesson.md line 269 into <= 95 chars per line to prevent horizontal mobile overflow. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `lesson.md line 31` | Display equation ($$...$$) is 113 chars (> 95 mobile width limit): S = (n - 2) \times 180^\circ \quad (\text{sum of int. }\angle\text{s of }n\text{-gon} = (n - 2) \tim... | Split or shorten the display equation at lesson.md line 31 into <= 95 chars per line to prevent horizontal mobile overflow. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `lesson.md line 564` | Display equation ($$...$$) is 124 chars (> 95 mobile width limit): (n - 2) \times 180^\circ = 1\,080^\circ \quad (\text{sum of int. }\angle\text{s of }n\text{-gon} = (... | Split or shorten the display equation at lesson.md line 564 into <= 95 chars per line to prevent horizontal mobile overflow. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `lesson.md line 742` | Display equation ($$...$$) is 113 chars (> 95 mobile width limit): S = (5 - 2) \times 180^\circ \quad (\text{sum of int. }\angle\text{s of }n\text{-gon} = (n - 2) \tim... | Split or shorten the display equation at lesson.md line 742 into <= 95 chars per line to prevent horizontal mobile overflow. |
