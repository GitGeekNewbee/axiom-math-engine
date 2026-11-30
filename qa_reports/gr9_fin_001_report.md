# Axiom QA Swarm Report: `gr9_fin_001`

**Title:** Profit, Loss, Discount and VAT  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Runtime:** 2.60s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.800` (H = 7.08 bits, max share = 4.5%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `1` / `0` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **72** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **12** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `subtracted_15_percent_to_remove_vat` | `PASS` | `fin_remove_vat_15_percent` | `4692` | Exact expected feedback triggered |
| `multiplied_by_1_15_instead_of_dividing` | `PASS` | `fin_remove_vat_15_percent` | `6348` | Exact expected feedback triggered |
| `divided_profit_by_selling_price` | `PASS` | `fin_percentage_profit_or_loss` | `23,076923` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.800` | Shannon Entropy: `7.08` bits | Max Single-Answer Share: `4.5%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `fin_add_vat_15_percent` | `1495,00` | `1495,00` | `PASS` | Multiply 1300 by 1.15 to get 1495. |
| 2 | `fin_apply_percentage_discount` | `1845,00` | `1845,00` | `PASS` | Calculate 90% of 2050 to get 1845. |
| 2 | `fin_percentage_profit_or_loss` | `30,00` | `30` | `PASS` | Profit is 120 on 400, which is (120/400)*100 = 30%. |
| 1 | `fin_remove_vat_15_percent` | `4800,00` | `4800,00` | `PASS` | Divide 5520 by 1.15 to get 4800. |
| 1 | `fin_remove_vat_trap_non_round` | `17369,57` | `17369,57` | `PASS` | Divide 19975 by 1.15 to get 17369.5652... rounded to 17369.57. |
| 13 | `fin_add_vat_15_percent` | `3392,50` | `3392,50` | `PASS` | Multiply 2950 by 1.15 to get 3392.50. |
| 17 | `fin_apply_percentage_discount` | `2115,00` | `2115,00` | `PASS` | Calculate 90% of 2350 to get 2115. |
| 16 | `fin_percentage_profit_or_loss` | `10,00` | `10` | `PASS` | Loss is 65 on 650, which is (65/650)*100 = 10%. |
| 15 | `fin_remove_vat_15_percent` | `21400,00` | `21400,00` | `PASS` | Divide 24610 by 1.15 to get 21400. |
| 8 | `fin_remove_vat_trap_non_round` | `24043,48` | `24043,48` | `PASS` | Divide 27650 by 1.15 to get 24043.4782... rounded to 24043.48. |
| 34 | `fin_add_vat_15_percent` | `2300,00` | `2300,00` | `PASS` | Multiply 2000 by 1.15 to get 2300. |
| 28 | `fin_apply_percentage_discount` | `1050,00` | `1050,00` | `PASS` | Calculate 75% of 1400 to get 1050. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **1** (CAPS Notation: 1, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | CAPS Examiner | `caps_notation` | `q1_q2_fluency: fin_add_vat_15_percent (prompt_sa_latex)` | Missing space thousands separator in \text{R}1300. | Change \text{R}1300 to \text{R}1\ 300 in prompt_sa_latex. |
