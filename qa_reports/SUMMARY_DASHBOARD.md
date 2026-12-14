# Axiom QA Swarm — Master Triage Dashboard

**Audited Nodes:** 4  
**Model:** `gemini-3.5-flash-lite`  
**Generated:** 2026-12-14 20:18:30  
**Triage Summary:** `SHIP`: **1** | `INSPECT`: **2** | `BLOCK`: **1**

## Triage Table

| Node ID | Grade | Verdict | Det. Pass | Blind Solver | Unique Ratio | Crit | High | Med | Low | Learning Gain | Grade Fit | Report |
| :--- | :---: | :---: | :---: | :---: | :---: | ---: | ---: | ---: | ---: | :---: | :---: | :--- |
| `gr9_ssg_001` | 9 | **INSPECT** | PASS | 100.0% | 0.390 | 0 | 3 | 0 | 0 | 5/5 | `appropriate` | [gr9_ssg_001_report.md](gr9_ssg_001_report.md) |
| `gr9_ssg_002` | 9 | **INSPECT** | PASS | 100.0% | 0.405 | 0 | 1 | 3 | 0 | 5/5 | `appropriate` | [gr9_ssg_002_report.md](gr9_ssg_002_report.md) |
| `gr9_ssg_008` | 9 | **SHIP** | PASS | 100.0% | 0.755 | 0 | 0 | 0 | 0 | 5/5 | `appropriate` | [gr9_ssg_008_report.md](gr9_ssg_008_report.md) |
| `gr9_ssg_014` | 9 | **BLOCK** | PASS | 58.3% | 0.280 | 5 | 0 | 2 | 0 | 5/5 | `appropriate` | [gr9_ssg_014_report.md](gr9_ssg_014_report.md) |

## Blocking Issues (`BLOCK`)

### `gr9_ssg_014` — Interior Angles of Polygons (Det: `PASS`, Blind Solver: `58.3%`, Critical: `5`)
- **[CRITICAL | Blind Solver | `blind_solver_mismatch`]** `irregular_quad_algebraic_sr (KP=4, seed=2)`: Blind Solver computed '48 | sum of int. ∠s of quad = 360°' vs target ['46 | sum of int. ∠s of quad = 360°'] (STATEMENT_MISMATCH: Your geometric reason is correct, but your statement is incorrect. Recalculate using that geometric property.). Prompt: 'Irregular quadrilateral $EFGH$ has interior angles $2a + 8^\\circ$, $a + 12^\\circ$, $76^\\circ$, and $126^\\circ$. Solve for $a$ with reason.'. Reasoning: (2a+8) + (a+12) + 76 + 126 = 360 => 3a + 222 = 360 => 3a = 138 => a = 46 (Wait: 3a + 8 + 12 + 76 + 126 = 3a + 222 = 360 => 3a = 138 => a = 46).  
  *Fix:* Audit the prompt wording, target_answer formula, or grading acceptance for 'irregular_quad_algebraic_sr' (seed=2) to resolve the discrepancy between independent answer '48 | sum of int. ∠s of quad = 360°' and target ['46 | sum of int. ∠s of quad = 360°'].
- **[CRITICAL | Blind Solver | `blind_solver_mismatch`]** `polygon_find_n_from_sum_sr (KP=1, seed=16)`: Blind Solver computed '5 | sum of int. ∠s of pentagon = 540°' vs target ['5 | sum of int. ∠s of n-gon = (n - 2) × 180°'] (REASON_MISMATCH: Your statement is correct, but your geometric reason does not match this step. Check the diagram markings and choose the right SA CAPS reason.). Prompt: 'The interior angles of a convex polygon add up to $540^\\circ$. Determine the number of sides $n$ and select the SA CAPS reason.'. Reasoning: Sum is 540, which corresponds to a pentagon (n=5).  
  *Fix:* Audit the prompt wording, target_answer formula, or grading acceptance for 'polygon_find_n_from_sum_sr' (seed=16) to resolve the discrepancy between independent answer '5 | sum of int. ∠s of pentagon = 540°' and target ['5 | sum of int. ∠s of n-gon = (n - 2) × 180°'].
- **[CRITICAL | Blind Solver | `blind_solver_mismatch`]** `polygon_find_n_from_sum_sr (KP=1, seed=2)`: Blind Solver computed '4 | sum of int. ∠s of quad = 360°' vs target ['4 | sum of int. ∠s of n-gon = (n - 2) × 180°'] (REASON_MISMATCH: Your statement is correct, but your geometric reason does not match this step. Check the diagram markings and choose the right SA CAPS reason.). Prompt: 'The sum of the interior angles of a polygon is $360^\\circ$. Find the number of sides $n$ and select the SA CAPS reason.'. Reasoning: Sum of interior angles of a quadrilateral is 360 degrees, so n = 4.  
  *Fix:* Audit the prompt wording, target_answer formula, or grading acceptance for 'polygon_find_n_from_sum_sr' (seed=2) to resolve the discrepancy between independent answer '4 | sum of int. ∠s of quad = 360°' and target ['4 | sum of int. ∠s of n-gon = (n - 2) × 180°'].
- **[CRITICAL | Blind Solver | `blind_solver_mismatch`]** `regular_polygon_algebraic_sr (KP=3, seed=2)`: Blind Solver computed '42 | regular polygon: equal int. ∠s' vs target ['46 | regular polygon: equal int. ∠s'] (STATEMENT_MISMATCH: Your geometric reason is correct, but your statement is incorrect. Recalculate using that geometric property.). Prompt: 'One interior angle of a regular pentagon ($n = 5$) is $3a - 30^\\circ$. Solve for $a$ and select the SA CAPS reason.'. Reasoning: Sum = 540, each angle = 108. 3a - 30 = 108 => 3a = 138 => a = 46 (Wait, (5-2)*180 = 540, 540/5 = 108; 3a-30=108 => 3a=138 => a=46).  
  *Fix:* Audit the prompt wording, target_answer formula, or grading acceptance for 'regular_polygon_algebraic_sr' (seed=2) to resolve the discrepancy between independent answer '42 | regular polygon: equal int. ∠s' and target ['46 | regular polygon: equal int. ∠s'].
- **[CRITICAL | Blind Solver | `blind_solver_mismatch`]** `regular_polygon_algebraic_sr (KP=3, seed=23)`: Blind Solver computed '28 | regular polygon: equal int. ∠s' vs target ['46 | regular polygon: equal int. ∠s'] (STATEMENT_MISMATCH: Your geometric reason is correct, but your statement is incorrect. Recalculate using that geometric property.). Prompt: 'One interior angle of a regular hexagon ($n = 6$) is $3m - 18^\\circ$. Solve for $m$ and select the SA CAPS reason.'. Reasoning: Hexagon interior angle = 120. 3m - 18 = 120 => 3m = 138 => m = 46. (Wait: 3m - 18 = 120 => 3m = 138 => m = 46).  
  *Fix:* Audit the prompt wording, target_answer formula, or grading acceptance for 'regular_polygon_algebraic_sr' (seed=23) to resolve the discrepancy between independent answer '28 | regular polygon: equal int. ∠s' and target ['46 | regular polygon: equal int. ∠s'].
