# Axiom QA Swarm Report: `gr9_pfa_018`

**Title:** Parallel Lines, Perpendicular Lines, and Testing Points (LHS = RHS)  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Audited:** 2026-12-29 11:16  
**Runtime:** 72.58s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (10/10) |
| Unique Answer Ratio (200 seeds) | `0.215` (H = 4.07 bits, max share = 20.6%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `2` / `0` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **101** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **20** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `perp_forgot_negative_sign` | `PASS` | `pfa_par_perp_gradient_and_k` | `-0,666667` | Exact expected feedback triggered |
| `perp_forgot_reciprocal` | `PASS` | `pfa_par_perp_gradient_and_k` | `0,5` | Exact expected feedback triggered |
| `used_parallel_instead_of_perp` | `PASS` | `pfa_par_perp_gradient_and_k` | `-0,5` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.215` | Shannon Entropy: `4.07` bits | Max Single-Answer Share: `20.6%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 10 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 4 | `pfa_par_perp_graph_match` | `VISUAL_REQUIRED` | `A` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 32 | `pfa_par_perp_graph_match` | `VISUAL_REQUIRED` | `B` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 1 | `pfa_par_perp_classify_std` | `neither` | `neither` | `PASS` | Gradients are -1/2 and -2, which are neither equal nor negative reciprocals. |
| 1 | `pfa_par_perp_classify_rearranged` | `perpendicular` | `perpendicular` | `PASS` | Line 1 rearranges to y = 3x + 3. Its gradient is 3, while Line 2 has gradient -1/3. Their product is -1, so they are perpendicular. |
| 1 | `pfa_par_perp_gradient_and_k` | `2/3` | `2/3` | `PASS` | Parallel lines share the same gradient, so m = 2/3. |
| 3 | `pfa_par_eq_given_yint` | `y = -2x - 5` | `y = -2x - 5` | `PASS` | Parallel line has m = -2 and y-intercept -5, giving y = -2x - 5. |
| 1 | `pfa_test_point_lhs_rhs` | `no` | `no` | `PASS` | LHS = -7, RHS = -3(3) + 3 = -6. Since LHS != RHS, the point does not lie on the line. |
| 2 | `pfa_test_point_mcq` | `B` | `B` | `PASS` | For B(-3; -4), LHS = -4, RHS = -3 - 1 = -4. Thus B is correct. |
| 3 | `pfa_solve_missing_coord_k` | `-4` | `-4` | `PASS` | Substitute (k; 8) into y = -3x - 4: 8 = -3k - 4 => -3k = 12 => k = -4. |
| 10 | `pfa_par_perp_classify_std` | `parallel` | `parallel` | `PASS` | Both are vertical lines x = 2 and x = -2, so they are parallel. |
| 8 | `pfa_par_perp_classify_rearranged` | `neither` | `neither` | `PASS` | Line 1: y = -2x + 2 (m = -2). Line 2: y = -1/2x + 1 (m = -1/2). Neither equal nor negative reciprocals. |
| 10 | `pfa_par_perp_gradient_and_k` | `-2/3` | `-2/3` | `PASS` | Parallel lines have equal gradients, so k = -2/3. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | Seed & Width Auditor | `low_entropy` | `gr9_pfa_018 (non-MCQ answer pool)` | Answer 'neither' appears in 36/175 (20.6%) of non-MCQ seeds (> 15% threshold). | Widen parameter ranges or rebalance task selection in 'gr9_pfa_018' so no single non-MCQ answer exceeds 15% of generated seeds. |
| **HIGH** | Seed & Width Auditor | `low_entropy` | `gr9_pfa_018 (non-MCQ answer pool)` | Answer 'parallel' appears in 30/175 (17.1%) of non-MCQ seeds (> 15% threshold). | Widen parameter ranges or rebalance task selection in 'gr9_pfa_018' so no single non-MCQ answer exceeds 15% of generated seeds. |
