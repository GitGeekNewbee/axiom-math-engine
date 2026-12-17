# Axiom QA Swarm Report: `gr9_ssg_009`

**Title:** Parallel Lines Cut by a Transversal  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `BLOCK`  
**Audited:** 2026-12-16 17:12  
**Runtime:** 77.86s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **BLOCK** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `0.0%` (0/12) |
| Unique Answer Ratio (200 seeds) | `0.938` (H = 6.20 bits, max share = 2.5%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `4 / 5` |
| Issue Counts (Crit / High / Med / Low) | `13` / `2` / `3` / `1` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **116** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **8** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `coint_treated_as_equal` | `PASS` | `parallel_coint_numeric_sr` | `104` | Exact expected feedback triggered |
| `corr_or_alt_subtracted_180` | `PASS` | `parallel_corr_numeric_sr` | `62` | Exact expected feedback triggered |
| `zigzag_crook_subtracted` | `PASS` | `parallel_zigzag_crook_calc` | `24` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.938` | Shannon Entropy: `6.20` bits | Max Single-Answer Share: `2.5%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **1**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **2**

## Agent 3: Blind Solver (`gemini-3.6-flash`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `parallel_corr_numeric_sr` | `118 \| corr. ∠s; AB // CD` | `118° \| corr. ∠s; AB // CD` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 118°. \| Solver: Corresponding angles between par |
| 2 | `parallel_alt_numeric_sr` | `58 \| alt. ∠s; DE // FG` | `58° \| alt. ∠s; DE // FG` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 58°. \| Solver: Alternate interior angles between |
| 1 | `parallel_coint_numeric_sr` | `76 \| co-int. ∠s; DE // FG` | `76° \| co-int. ∠s; DE // FG` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 76°. \| Solver: Co-interior angles between parall |
| 2 | `parallel_triangle_between_calc` | `68°` | `68` | `FAIL` | VALUE_MISMATCH: Could not parse mathematical expression '68°'. \| Solver: Using alternate angles between parallel lines and sum of angles in |
| 1 | `parallel_algebraic_coint_sr` | `28 \| co-int. ∠s; UV // WZ` | `28° \| co-int. ∠s; UV // WZ` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 28°. \| Solver: Co-interior angles sum to 180°: ( |
| 2 | `parallel_algebraic_alt_sr` | `22 \| alt. ∠s; AB // CD` | `22° \| alt. ∠s; AB // CD` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 22°. \| Solver: Alternate angles are equal: 4m -  |
| 3 | `parallel_algebraic_corr_sr` | `42 \| corr. ∠s; AB // CD` | `42° \| corr. ∠s; AB // CD` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 42°. \| Solver: Corresponding angles are equal: 3 |
| 1 | `parallel_zigzag_crook_calc` | `100°` | `100` | `FAIL` | VALUE_MISMATCH: Could not parse mathematical expression '100°'. \| Solver: By drawing a line through G parallel to EF and JH, angle a is the |
| 2 | `parallel_triangle_between_sr` | `70 \| sum of ∠s in △` | `70° \| sum of ∠s in △` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 70°. \| Solver: First find the alternate interior |
| 15 | `parallel_corr_numeric_sr` | `122 \| corr. ∠s; UV // WZ` | `122° \| corr. ∠s; UV // WZ` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 122°. \| Solver: Corresponding angles between par |
| 16 | `parallel_alt_numeric_sr` | `62 \| alt. ∠s; KL // MN` | `62° \| alt. ∠s; KL // MN` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 62°. \| Solver: Alternate interior angles between |
| 15 | `parallel_coint_numeric_sr` | `118 \| co-int. ∠s; KL // MN` | `118° \| co-int. ∠s; KL // MN` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 118°. \| Solver: Co-interior angles between paral |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **1** (Jargon: 0, Clarity: 1, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **4 / 5**
- Flags Raised: **3** (CAPS Notation: 1, Depth & Scaffolding: 1, Distractors & Solutions: 1)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `parallel_algebraic_alt_sr (KP=3, seed=2)` | Blind Solver computed '22 \| alt. ∠s; AB // CD' vs target ['22° \| alt. ∠s; AB // CD'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 22°.). Prompt: 'Lines $AB \\parallel CD$ have alternate angles $4m - 24^\\circ$ and $2m + 20^\\circ$. Solve for $m$ and select the SA CAPS reason.'. Reasoning: Alternate angles are equal: 4m - 24 = 2m + 20 => 2m = 44 => m = 22. | Audit the prompt wording, target_answer formula, or grading acceptance for 'parallel_algebraic_alt_sr' (seed=2) to resolve the discrepancy between independent answer '22 \| alt. ∠s; AB // CD' and target ['22° \| alt. ∠s; AB // CD']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `parallel_algebraic_coint_sr (KP=3, seed=1)` | Blind Solver computed '28 \| co-int. ∠s; UV // WZ' vs target ['28° \| co-int. ∠s; UV // WZ'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 28°.). Prompt: 'Lines $UV \\parallel WZ$ have co-interior angles $4a + 20^\\circ$ and $2a - 8^\\circ$. Solve for $a$ and select the SA CAPS reason.'. Reasoning: Co-interior angles sum to 180°: (4a + 20) + (2a - 8) = 180 => 6a + 12 = 180 => a = 28. | Audit the prompt wording, target_answer formula, or grading acceptance for 'parallel_algebraic_coint_sr' (seed=1) to resolve the discrepancy between independent answer '28 \| co-int. ∠s; UV // WZ' and target ['28° \| co-int. ∠s; UV // WZ']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `parallel_algebraic_corr_sr (KP=3, seed=3)` | Blind Solver computed '42 \| corr. ∠s; AB // CD' vs target ['42° \| corr. ∠s; AB // CD'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 42°.). Prompt: 'Lines $AB \\parallel CD$ have corresponding angles $3x - 6^\\circ$ and $2x + 36^\\circ$. Solve for $x$ and select the SA CAPS reason.'. Reasoning: Corresponding angles are equal: 3x - 6 = 2x + 36 => x = 42. | Audit the prompt wording, target_answer formula, or grading acceptance for 'parallel_algebraic_corr_sr' (seed=3) to resolve the discrepancy between independent answer '42 \| corr. ∠s; AB // CD' and target ['42° \| corr. ∠s; AB // CD']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `parallel_alt_numeric_sr (KP=1, seed=16)` | Blind Solver computed '62 \| alt. ∠s; KL // MN' vs target ['62° \| alt. ∠s; KL // MN'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 62°.). Prompt: 'Lines $KL \\parallel MN$ are cut by transversal $EF$. Find the alternate angle $y$ to $62^\\circ$ and select the SA CAPS reason.'. Reasoning: Alternate interior angles between parallel lines KL and MN are equal, so y = 62. | Audit the prompt wording, target_answer formula, or grading acceptance for 'parallel_alt_numeric_sr' (seed=16) to resolve the discrepancy between independent answer '62 \| alt. ∠s; KL // MN' and target ['62° \| alt. ∠s; KL // MN']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `parallel_alt_numeric_sr (KP=1, seed=2)` | Blind Solver computed '58 \| alt. ∠s; DE // FG' vs target ['58° \| alt. ∠s; DE // FG'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 58°.). Prompt: 'Lines $DE \\parallel FG$ are cut by transversal $HJ$. Find the alternate angle $a$ to $58^\\circ$ and select the SA CAPS reason.'. Reasoning: Alternate interior angles between parallel lines DE and FG are equal, so a = 58. | Audit the prompt wording, target_answer formula, or grading acceptance for 'parallel_alt_numeric_sr' (seed=2) to resolve the discrepancy between independent answer '58 \| alt. ∠s; DE // FG' and target ['58° \| alt. ∠s; DE // FG']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `parallel_coint_numeric_sr (KP=2, seed=1)` | Blind Solver computed '76 \| co-int. ∠s; DE // FG' vs target ['76° \| co-int. ∠s; DE // FG'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 76°.). Prompt: 'Lines $DE \\parallel FG$ are cut by transversal $HJ$. Find the co-interior angle $x$ with $104^\\circ$ and select the SA CAPS reason.'. Reasoning: Co-interior angles between parallel lines DE and FG add up to 180°, so x = 180 - 104 = 76. | Audit the prompt wording, target_answer formula, or grading acceptance for 'parallel_coint_numeric_sr' (seed=1) to resolve the discrepancy between independent answer '76 \| co-int. ∠s; DE // FG' and target ['76° \| co-int. ∠s; DE // FG']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `parallel_coint_numeric_sr (KP=2, seed=15)` | Blind Solver computed '118 \| co-int. ∠s; KL // MN' vs target ['118° \| co-int. ∠s; KL // MN'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 118°.). Prompt: 'Lines $KL \\parallel MN$ are cut by transversal $EF$. Find the co-interior angle $x$ with $62^\\circ$ and select the SA CAPS reason.'. Reasoning: Co-interior angles between parallel lines KL and MN add up to 180°, so x = 180 - 62 = 118. | Audit the prompt wording, target_answer formula, or grading acceptance for 'parallel_coint_numeric_sr' (seed=15) to resolve the discrepancy between independent answer '118 \| co-int. ∠s; KL // MN' and target ['118° \| co-int. ∠s; KL // MN']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `parallel_corr_numeric_sr (KP=1, seed=1)` | Blind Solver computed '118 \| corr. ∠s; AB // CD' vs target ['118° \| corr. ∠s; AB // CD'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 118°.). Prompt: 'Lines $AB \\parallel CD$ are cut by transversal $EF$. Find the corresponding angle $x$ to $118^\\circ$ and select the SA CAPS reason.'. Reasoning: Corresponding angles between parallel lines AB and CD are equal, so x = 118. | Audit the prompt wording, target_answer formula, or grading acceptance for 'parallel_corr_numeric_sr' (seed=1) to resolve the discrepancy between independent answer '118 \| corr. ∠s; AB // CD' and target ['118° \| corr. ∠s; AB // CD']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `parallel_corr_numeric_sr (KP=1, seed=15)` | Blind Solver computed '122 \| corr. ∠s; UV // WZ' vs target ['122° \| corr. ∠s; UV // WZ'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 122°.). Prompt: 'Lines $UV \\parallel WZ$ are cut by transversal $EF$. Find the corresponding angle $y$ to $122^\\circ$ and select the SA CAPS reason.'. Reasoning: Corresponding angles between parallel lines UV and WZ are equal, so y = 122. | Audit the prompt wording, target_answer formula, or grading acceptance for 'parallel_corr_numeric_sr' (seed=15) to resolve the discrepancy between independent answer '122 \| corr. ∠s; UV // WZ' and target ['122° \| corr. ∠s; UV // WZ']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `parallel_triangle_between_calc (KP=2, seed=2)` | Blind Solver computed '68°' vs target ['68'] (VALUE_MISMATCH: Could not parse mathematical expression '68°'.). Prompt: 'Triangle $EFG$ sits between $KL \\parallel MN$ with $\\angle KEF$ of $68^\\circ$ and $\\angle EGF$ of $44^\\circ$. Calculate $y = \\angle FEG$ (include the degree symbol).'. Reasoning: Using alternate angles between parallel lines and sum of angles in a triangle, y = 180° - 68° - 44° = 68°. | Audit the prompt wording, target_answer formula, or grading acceptance for 'parallel_triangle_between_calc' (seed=2) to resolve the discrepancy between independent answer '68°' and target ['68']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `parallel_triangle_between_sr (KP=4, seed=2)` | Blind Solver computed '70 \| sum of ∠s in △' vs target ['70° \| sum of ∠s in △'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 70°.). Prompt: 'Triangle $JHK$ sits between $DE \\parallel FG$ with $\\angle DJH$ of $52^\\circ$ and $\\angle JKH$ of $58^\\circ$. Find $x = \\angle HJK$ and select the final SA CAPS reason.'. Reasoning: First find the alternate interior angle in triangle JHK (52°), then use sum of angles in △: x = 180° - 52° - 58° = 70°. | Audit the prompt wording, target_answer formula, or grading acceptance for 'parallel_triangle_between_sr' (seed=2) to resolve the discrepancy between independent answer '70 \| sum of ∠s in △' and target ['70° \| sum of ∠s in △']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `parallel_zigzag_crook_calc (KP=4, seed=1)` | Blind Solver computed '100°' vs target ['100'] (VALUE_MISMATCH: Could not parse mathematical expression '100°'.). Prompt: 'Lines $EF \\parallel JH$ meet a crook at $G$ with $\\angle FPG$ of $38^\\circ$ and $\\angle HRG$ of $62^\\circ$. Calculate $a = \\angle PGR$ (include the degree symbol).'. Reasoning: By drawing a line through G parallel to EF and JH, angle a is the sum of alternate angles: 38° + 62° = 100°. | Audit the prompt wording, target_answer formula, or grading acceptance for 'parallel_zigzag_crook_calc' (seed=1) to resolve the discrepancy between independent answer '100°' and target ['100']. |
| **CRITICAL** | CAPS Examiner | `grading_leak` | `parallel_triangle_between_calc (seed 2) & parallel_zigzag_crook_calc (seed 1)` | The prompts explicitly instruct students to '(include the degree symbol)', but the canonical_expr_strings targets are unitless numbers ('68' and '100'), causing students who follow instructions and type '68°' or '100°' to be marked incorrect. | Update canonical_expr_strings for math_input angle questions to include '68°' and '100°' (or accept both unitless and degree-marked strings), aligning canonical targets with prompt instructions and Wave 5+ degree enforcement rules. |
| **HIGH** | EFAL Learner Persona | `step_gap` | `task_id: parallel_triangle_between_calc, seed: 2` | The geometry prompt describes Triangle EFG sitting between parallel lines KL and MN without a diagram or detailed positioning of vertices (e.g. which vertex lies on KL, which base lies on MN, and whether K is to the left or right of E), making the layout ambiguous for an EFAL learner. | Include a geometry-diagram or explicitly state the placement of vertices (e.g., 'Vertex E lies on line KL, and base FG lies on line MN with K to the left of E') so learners can unambiguously determine alternate and interior angle relationships. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `parallel_algebraic_alt_sr (KP=3, seed=11) vs ## Worked Example 3: Algebraic Co-Interior Angles` | Generated prompt expression '2x+10^\circ' collides with worked example expression in lesson.md (## Worked Example 3: Algebraic Co-Interior Angles). | Add a parameter constraint in 'gr9_ssg_009' (parallel_algebraic_alt_sr) to exclude the worked example expression '2x+10^\circ' from lesson.md. |
| **MEDIUM** | CAPS Examiner | `reason_ambiguity` | `parallel_triangle_between_sr (seed 2)` | Prompt asks for the final SA CAPS reason to find $x$, but two valid geometric paths exist ('sum of ∠s in △' vs '∠s on a str. line') and both reason options appear in the reason bank while only one is set as canonical target. | Either specify in the prompt to find $x$ using the interior angle sum of a triangle, or update the statement_reason_spec to accept both 'sum of ∠s in △' and '∠s on a str. line' as correct options. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `lesson.md line 595` | Display equation ($$...$$) is 99 chars (> 95 mobile width limit): (2x + 10^\circ) + (x + 20^\circ) = 180^\circ \quad (\text{co-int. }\angle\text{s; }AB \parallel CD)... | Split or shorten the display equation at lesson.md line 595 into <= 95 chars per line to prevent horizontal mobile overflow. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `parallel_algebraic_coint_sr solution step 1 (e.g. seed=1)` | Solution step is 97 chars (> 95 mobile width limit): $4a + 20^\circ + 2a - 8^\circ = 180^\circ \quad (\text{co-int. }\angle\text{s; }UV \parallel WZ)$ | Break solution step 1 in 'parallel_algebraic_coint_sr' into shorter mobile-friendly lines (<= 95 characters each) in blueprints/gr9_ssg_009/spec.json. |
| **LOW** | CAPS Examiner | `step_gap` | `parallel_algebraic_corr_sr (seed 3)` | Duplicate step in solution_steps_sa_latex where '$x = 42^\circ$' is listed twice consecutively. | Remove the redundant '$x = 42^\circ$' line from solution_steps_sa_latex so the steps end cleanly at a single conclusion. |
