# Axiom QA Swarm Report: `gr9_equ_001`

**Title:** Linear Equations: Balancing, Brackets and Negative Signs  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `BLOCK`  
**Runtime:** 85.16s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **BLOCK** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `83.3%` (10/12) |
| Unique Answer Ratio (200 seeds) | `0.710` (H = 7.03 bits, max share = 1.5%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `2` / `0` / `0` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **77** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **16** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `negative_bracket_sign_drop` | `PASS` | `solve_linear_negative_bracket` | `16 - 2x + 5 = 4x - 4 25 = 6x x = 2,5` | Exact expected feedback triggered |
| `inverse_operation_sign_error` | `PASS` | `solve_linear_both_sides` | `5x = 20 x = 1,2` | Exact expected feedback triggered |
| `nested_bracket_outer_before_inner` | `PASS` | `solve_linear_nested_brackets` | `3(3 - 3x + 3) = 5x 3(6 - 3x) = 5x 18 - 9x = 5x x = 0,5625` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.710` | Shannon Entropy: `7.03` bits | Max Single-Answer Share: `1.5%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `solve_linear_both_sides` | `5x = 20 x = 4` | `5x = 20; x = 4` | `PASS` | 9x - 4x = 13 + 7 -> 5x = 20 -> x = 4. |
| 2 | `solve_linear_single_brackets` | `5x + 20 = 3x + 12 2x = -8 x = -4` | `5x + 20 = 3x + 12; 2x = -8; x = -4` | `PASS` | Expanded brackets, grouped x terms, and solved. |
| 1 | `solve_linear_negative_bracket` | `16 - 2x + 5 = 4x - 4 -6x = -25 x = 25/6` | `16 - 2x + 5 = 4x - 4; 25 = 6x; x = 25/6` | `PASS` | Handled negative sign properly, grouped like terms, and solved for x. |
| 1 | `solve_linear_nested_brackets` | `3[3 - 3x + 3] = 6x 3[6 - 3x] = 6x 18 - 9x = 6x x = 6/5` | `3(3 - 3x + 3) = 6x; 3(6 - 3x) = 6x; 18 - 9x = 6x; x = 6/5` | `PASS` | Expanded inner bracket, simplified inside, expanded outer, solved for x. |
| 15 | `solve_linear_both_sides` | `2x = -10 x = -5` | `2x = -10; x = -5` | `PASS` | 5x - 3x = -4 - 6 -> 2x = -10 -> x = -5. |
| 16 | `solve_linear_single_brackets` | `6x - 30 = 4x - 12 2x = 18 x = 9` | `6x - 30 = 4x - 12; 2x = 18; x = 9` | `PASS` | Expanded brackets, grouped x terms, and solved. |
| 8 | `solve_linear_negative_bracket` | `16 - 6x - 8 = 3x - 3 -9x = -11 x = 11/9` | `16 - 6x - 8 = 3x - 9; 17 = 9x; x = 17/9` | `FAIL` | VALUE_MISMATCH: Step 1: This equation is not equivalent to the original equation. Check your signs and balancing. \| Solver: Distributed neg |
| 15 | `solve_linear_nested_brackets` | `2[2 - 2x - 6] = 5x 2[-2 - 2x] = 5x -4 - 4x = 5x x = -4/9` | `2(2 - 2x - 6) = 5x; 2(-4 - 2x) = 5x; -8 - 4x = 5x; x = -8/9` | `FAIL` | VALUE_MISMATCH: Step 2: This equation is not equivalent to the original equation. Check your signs and balancing. \| Solver: Followed nested |
| 29 | `solve_linear_both_sides` | `4x = 12 x = 3` | `4x = 12; x = 3` | `PASS` | 7x - 3x = 3 + 9 -> 4x = 12 -> x = 3. |
| 30 | `solve_linear_single_brackets` | `4x + 8 = 2x - 10 2x = -18 x = -9` | `4x + 8 = 2x - 10; 2x = -18; x = -9` | `PASS` | Expanded brackets, grouped variables, and solved. |
| 15 | `solve_linear_negative_bracket` | `16 - 4x + 8 = 4x + 12 -8x = -12 x = 3/2` | `16 - 4x + 8 = 4x + 12; 12 = 8x; x = 3/2` | `PASS` | Distributed negative carefully, simplified, and solved. |
| 29 | `solve_linear_nested_brackets` | `3[2 - 2x + 4] = 4x 3[6 - 2x] = 4x 18 - 6x = 4x x = 9/5` | `3(2 - 2x + 4) = 4x; 3(6 - 2x) = 4x; 18 - 6x = 4x; x = 9/5` | `PASS` | Expanded inner, simplified, expanded outer, and solved. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `solve_linear_negative_bracket (KP=3, seed=8)` | Blind Solver computed '16 - 6x - 8 = 3x - 3\n-9x = -11\nx = 11/9' vs target ['16 - 6x - 8 = 3x - 9', '17 = 9x', 'x = 17/9'] (VALUE_MISMATCH: Step 1: This equation is not equivalent to the original equation. Check your signs and balancing.). Prompt: 'Solve for $x$ step by step (leave your answer as a simplified fraction): $16 - 2(3x + 4) = 3(x - 3)$'. Reasoning: Distributed negative and coefficients correctly, grouped terms, and solved. | Audit the prompt wording, target_answer formula, or grading acceptance for 'solve_linear_negative_bracket' (seed=8) to resolve the discrepancy between independent answer '16 - 6x - 8 = 3x - 3\n-9x = -11\nx = 11/9' and target ['16 - 6x - 8 = 3x - 9', '17 = 9x', 'x = 17/9']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `solve_linear_nested_brackets (KP=4, seed=15)` | Blind Solver computed '2[2 - 2x - 6] = 5x\n2[-2 - 2x] = 5x\n-4 - 4x = 5x\nx = -4/9' vs target ['2(2 - 2x - 6) = 5x', '2(-4 - 2x) = 5x', '-8 - 4x = 5x', 'x = -8/9'] (VALUE_MISMATCH: Step 2: This equation is not equivalent to the original equation. Check your signs and balancing.). Prompt: 'Work from the inside out and solve for $x$ in 4 explicit steps (expand inner bracket, simplify inside, expand outer bracket, solve): $2[2 - 2(x + 3)] = 5x$'. Reasoning: Followed nested expansion steps and isolated x. | Audit the prompt wording, target_answer formula, or grading acceptance for 'solve_linear_nested_brackets' (seed=15) to resolve the discrepancy between independent answer '2[2 - 2x - 6] = 5x\n2[-2 - 2x] = 5x\n-4 - 4x = 5x\nx = -4/9' and target ['2(2 - 2x - 6) = 5x', '2(-4 - 2x) = 5x', '-8 - 4x = 5x', 'x = -8/9']. |
