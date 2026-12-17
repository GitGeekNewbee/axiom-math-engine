# Axiom QA Swarm Report: `gr9_ssg_010`

**Title:** Proving Straight Lines and Parallel Lines (Converse Rules)  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `BLOCK`  
**Audited:** 2026-12-16 17:15  
**Runtime:** 183.23s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **BLOCK** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `33.3%` (4/12) |
| Unique Answer Ratio (200 seeds) | `0.650` (H = 5.37 bits, max share = 6.7%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `8` / `1` / `2` / `1` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **88** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **8** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `converse_coint_set_equal` | `PASS` | `converse_parallel_required_coint_sr` | `128` | Exact expected feedback triggered |
| `converse_straight_line_used_360` | `PASS` | `converse_straight_line_required_sr` | `298` | Exact expected feedback triggered |
| `converse_twostep_copied_adjacent` | `PASS` | `converse_twostep_alt_sr` | `124` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.650` | Shannon Entropy: `5.37` bits | Max Single-Answer Share: `6.7%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.6-flash`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `converse_straight_line_required_sr` | `118 \| adj. ∠s supp.` | `118° \| adj. ∠s supp.` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 118°. \| Solver: For KML to be a straight line, a |
| 2 | `converse_straight_line_test_mcq` | `A` | `Yes, adj. $\angle$s supp. (sum $= 180^\circ$)` | `PASS` | 66° + 114° = 180°, so the adjacent angles are supplementary, meaning ABC is a straight line. |
| 1 | `converse_parallel_required_coint_sr` | `52 \| co-int. ∠s supp.` | `52° \| co-int. ∠s supp.` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 52°. \| Solver: For DE \|\| FG, co-interior angle |
| 2 | `converse_parallel_test_mcq` | `C` | `Yes, co-int. $\angle$s supp.` | `PASS` | 118° + 62° = 180°, which means co-interior angles are supplementary, so DE \|\| FG. |
| 1 | `converse_twostep_alt_sr` | `124 \| alt. ∠s =` | `56° \| alt. ∠s =` | `FAIL` | STATEMENT_MISMATCH: Your geometric reason is correct, but your statement is incorrect. Recalculate using that geometric property. \| Solver: |
| 2 | `converse_algebraic_corr_sr` | `22 \| corr. ∠s =` | `22° \| corr. ∠s =` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 22°. \| Solver: Set corresponding angles equal: 3 |
| 1 | `converse_algebraic_coint_sr` | `32 \| co-int. ∠s supp.` | `32° \| co-int. ∠s supp.` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 32°. \| Solver: Set sum of co-interior angles to  |
| 2 | `converse_algebraic_straight_line_sr` | `28 \| adj. ∠s supp.` | `28° \| adj. ∠s supp.` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 28°. \| Solver: Set sum of adjacent angles to 180 |
| 15 | `converse_straight_line_required_sr` | `128 \| adj. ∠s supp.` | `128° \| adj. ∠s supp.` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 128°. \| Solver: For UVW to be a straight line, a |
| 16 | `converse_straight_line_test_mcq` | `A` | `No, adj. $\angle$s do not sum to $180^\circ$` | `PASS` | 72° + 120° = 192° ≠ 180°, so the adjacent angles do not sum to 180°, meaning UVW is not a straight line. |
| 15 | `converse_parallel_required_coint_sr` | `104 \| co-int. ∠s supp.` | `104° \| co-int. ∠s supp.` | `FAIL` | MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 104°. \| Solver: For KL \|\| MN, co-interior angl |
| 16 | `converse_parallel_test_mcq` | `D` | `No, corr. $\angle$s are not equal` | `PASS` | Corresponding angles measure 62° and 50°, which are not equal, so KL and MN are not parallel. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **3** (Jargon: 1, Clarity: 2, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **1** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 1)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `converse_algebraic_coint_sr (KP=4, seed=1)` | Blind Solver computed '32 \| co-int. ∠s supp.' vs target ['32° \| co-int. ∠s supp.'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 32°.). Prompt: 'Lines $DE$ and $FG$ are cut by transversal $HJ$ with co-interior angles $3a + 8^\\circ$ and $2a + 12^\\circ$. Solve for $a$ so that $DE \\parallel FG$, and select the converse SA CAPS reason.'. Reasoning: Set sum of co-interior angles to 180°: (3a + 8) + (2a + 12) = 180 => 5a + 20 = 180 => a = 32. | Audit the prompt wording, target_answer formula, or grading acceptance for 'converse_algebraic_coint_sr' (seed=1) to resolve the discrepancy between independent answer '32 \| co-int. ∠s supp.' and target ['32° \| co-int. ∠s supp.']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `converse_algebraic_corr_sr (KP=3, seed=2)` | Blind Solver computed '22 \| corr. ∠s =' vs target ['22° \| corr. ∠s ='] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 22°.). Prompt: 'Lines $PQ$ and $RT$ are cut by transversal $UV$ with corresponding angles $3y - 8^\\circ$ and $2y + 14^\\circ$. Solve for $y$ so that $PQ \\parallel RT$, and select the converse SA CAPS reason.'. Reasoning: Set corresponding angles equal: 3y - 8 = 2y + 14 => y = 22. | Audit the prompt wording, target_answer formula, or grading acceptance for 'converse_algebraic_corr_sr' (seed=2) to resolve the discrepancy between independent answer '22 \| corr. ∠s =' and target ['22° \| corr. ∠s =']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `converse_algebraic_straight_line_sr (KP=4, seed=2)` | Blind Solver computed '28 \| adj. ∠s supp.' vs target ['28° \| adj. ∠s supp.'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 28°.). Prompt: 'Rays $ED$, $EG$, and $EF$ meet at $E$ with adjacent angles $4y + 8^\\circ$ and $y + 32^\\circ$. Solve for $y$ so that $DEF$ is a straight line, and select the converse SA CAPS reason.'. Reasoning: Set sum of adjacent angles to 180°: (4y + 8) + (y + 32) = 180 => 5y + 40 = 180 => y = 28. | Audit the prompt wording, target_answer formula, or grading acceptance for 'converse_algebraic_straight_line_sr' (seed=2) to resolve the discrepancy between independent answer '28 \| adj. ∠s supp.' and target ['28° \| adj. ∠s supp.']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `converse_parallel_required_coint_sr (KP=2, seed=1)` | Blind Solver computed '52 \| co-int. ∠s supp.' vs target ['52° \| co-int. ∠s supp.'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 52°.). Prompt: 'Lines $DE$ and $FG$ are cut by transversal $HJ$. One co-interior angle measures $128^\\circ$. Find $x$ so that $DE \\parallel FG$ and select the converse SA CAPS reason.'. Reasoning: For DE \|\| FG, co-interior angles must sum to 180°. Thus x = 180° - 128° = 52°. | Audit the prompt wording, target_answer formula, or grading acceptance for 'converse_parallel_required_coint_sr' (seed=1) to resolve the discrepancy between independent answer '52 \| co-int. ∠s supp.' and target ['52° \| co-int. ∠s supp.']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `converse_parallel_required_coint_sr (KP=2, seed=15)` | Blind Solver computed '104 \| co-int. ∠s supp.' vs target ['104° \| co-int. ∠s supp.'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 104°.). Prompt: 'Lines $KL$ and $MN$ are cut by transversal $EF$. One co-interior angle measures $76^\\circ$. Find $x$ so that $KL \\parallel MN$ and select the converse SA CAPS reason.'. Reasoning: For KL \|\| MN, co-interior angles must sum to 180°. Thus x = 180° - 76° = 104°. | Audit the prompt wording, target_answer formula, or grading acceptance for 'converse_parallel_required_coint_sr' (seed=15) to resolve the discrepancy between independent answer '104 \| co-int. ∠s supp.' and target ['104° \| co-int. ∠s supp.']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `converse_straight_line_required_sr (KP=1, seed=1)` | Blind Solver computed '118 \| adj. ∠s supp.' vs target ['118° \| adj. ∠s supp.'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 118°.). Prompt: 'At point $M$, $\\angle KMN$ measures $62^\\circ$. Find $x = \\angle LMN$ so that $KML$ is a straight line, and select the converse SA CAPS reason.'. Reasoning: For KML to be a straight line, adjacent angles must add up to 180°. Thus x = 180° - 62° = 118°. | Audit the prompt wording, target_answer formula, or grading acceptance for 'converse_straight_line_required_sr' (seed=1) to resolve the discrepancy between independent answer '118 \| adj. ∠s supp.' and target ['118° \| adj. ∠s supp.']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `converse_straight_line_required_sr (KP=1, seed=15)` | Blind Solver computed '128 \| adj. ∠s supp.' vs target ['128° \| adj. ∠s supp.'] (MISSING_DEGREE_SYMBOL: Almost there — include the degree symbol (°) on angle answers, e.g. 128°.). Prompt: 'At point $V$, $\\angle UVT$ measures $52^\\circ$. Find $m = \\angle WVT$ so that $UVW$ is a straight line, and select the converse SA CAPS reason.'. Reasoning: For UVW to be a straight line, adjacent angles must sum to 180°. Thus m = 180° - 52° = 128°. | Audit the prompt wording, target_answer formula, or grading acceptance for 'converse_straight_line_required_sr' (seed=15) to resolve the discrepancy between independent answer '128 \| adj. ∠s supp.' and target ['128° \| adj. ∠s supp.']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `converse_twostep_alt_sr (KP=3, seed=1)` | Blind Solver computed '124 \| alt. ∠s =' vs target ['56° \| alt. ∠s ='] (STATEMENT_MISMATCH: Your geometric reason is correct, but your statement is incorrect. Recalculate using that geometric property.). Prompt: 'Lines $DE$ and $FG$ are cut by transversal $HJ$ at $P$ and $Q$. On straight line $DE$, $\\angle DPQ$ measures $124^\\circ$. Calculate $a = \\angle FQP$ needed to prove $DE \\parallel FG$, and select the converse SA CAPS reason.'. Reasoning: For DE \|\| FG, alternate interior angles must be equal, so a = 124°. | Audit the prompt wording, target_answer formula, or grading acceptance for 'converse_twostep_alt_sr' (seed=1) to resolve the discrepancy between independent answer '124 \| alt. ∠s =' and target ['56° \| alt. ∠s =']. |
| **HIGH** | EFAL Learner Persona | `step_gap` | `Q5 (task_id: converse_twostep_alt_sr, seed: 1)` | Q5 asks learners to find angle 'a = \angle FQP' given '\angle DPQ = 124^\circ' without a diagram or position labels, making it impossible to determine whether the two angles are alternate or co-interior. | Provide a diagram or explicitly state the geometric orientation (e.g., specify that \angle DPQ and \angle FQP form an alternate Z-shape angle pair). |
| **MEDIUM** | EFAL Learner Persona | `ambiguous_prompt` | `Q3 (task_id: converse_parallel_required_coint_sr, seed: 1)` | The prompt asks to 'Find x' given one co-interior angle of 128° without clarifying that x is the degree measure of the second co-interior angle. | Clarify the phrasing to state: 'Find the measure of the second co-interior angle, x, so that DE // FG...'. |
| **MEDIUM** | EFAL Learner Persona | `efal_jargon` | `lesson.md ## Key Vocabulary (EFAL Key Cards)` | The term 'transversal' is used throughout Worked Examples 2–4, Traps 1–2, and prompts Q3–Q6 without being defined in the Key Vocabulary section. | Add 'Transversal: A line that intersects (crosses) two or more other lines.' to ## Key Vocabulary (EFAL Key Cards). |
| **LOW** | CAPS Examiner | `step_gap` | `task_id: converse_algebraic_corr_sr (seed 2)` | The worked solution steps contain a duplicated final step line. | In task converse_algebraic_corr_sr (seed 2), remove the redundant third solution step ('$y = 22^\circ$') so that step 2 leads cleanly to the single final answer line without repetition. |
