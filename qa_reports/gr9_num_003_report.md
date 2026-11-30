# Axiom QA Swarm Report: `gr9_num_003`

**Title:** Number Properties and Distributive Bracket Traps  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Runtime:** 4.76s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.735` (H = 7.10 bits, max share = 1.3%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `1` / `1` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **102** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **32** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `distributed_across_plus_sign` | `PASS` | `simplify_addition_outside_bracket` | `4*y + 44` | Exact expected feedback triggered |
| `dropped_second_term_distribution` | `PASS` | `expand_left_distribution` | `8*x + 6` | Exact expected feedback triggered |
| `zero_identity_confusion` | `PASS` | `evaluate_identity_or_zero_rule` | `0` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.735` | Shannon Entropy: `7.10` bits | Max Single-Answer Share: `1.3%`
- 5-Streak Duplicate Prompt Collisions: **4**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **1**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 11 | `evaluate_identity_or_zero_rule` | `62` | `62` | `PASS` | Multiplicative identity property: any number multiplied by 1 remains unchanged. |
| 1 | `identify_number_property` | `B` | `Associative Property` | `PASS` | Changing the grouping of terms in addition illustrates the associative property. |
| 2 | `expand_left_distribution` | `8x + 48` | `8*x + 48` | `PASS` | Distributing 8 into (x + 6) gives 8x + 48. |
| 2 | `expand_right_distribution` | `6a + 18` | `6*a + 18` | `PASS` | Distributing 6 into (a + 3) gives 6a + 18. |
| 1 | `expand_and_collect_like_terms` | `7x + 23` | `7*x + 23` | `PASS` | Expanding 7(x + 2) + 9 yields 7x + 14 + 9, which simplifies to 7x + 23. |
| 1 | `simplify_addition_outside_bracket` | `y + 15` | `y + 15` | `PASS` | Removing parentheses and adding constants gives 4 + y + 11 = y + 15. |
| 2 | `evaluate_zero_division_contrast` | `C` | `$0$` | `PASS` | Zero divided by any non-zero number equals 0. |
| 3 | `expand_coefficient_inside_bracket` | `20x + 35` | `20*x + 35` | `PASS` | Distributing 5 into (4x + 7) gives 20x + 35. |
| 48 | `evaluate_identity_or_zero_rule` | `63` | `63` | `PASS` | Multiplicative identity property: 63 * 1 = 63. |
| 22 | `identify_number_property` | `A` | `Commutative Property` | `PASS` | Swapping the order of addition (6 + 4 = 4 + 6) illustrates the commutative property. |
| 13 | `expand_left_distribution` | `7x + 63` | `7*x + 63` | `PASS` | Distributing 7 into (x + 9) gives 7x + 63. |
| 12 | `expand_right_distribution` | `6x + 54` | `6*x + 54` | `PASS` | Distributing 6 into (x + 9) gives 6x + 54. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=1, seeds 28..32` | Duplicate prompt detected within a 5-seed window at KP=1: 'Which number property is illustrated by $12 + 0 = 12$?' | Expand parameter pool or add anti-repeat seed diversity for KP=1 in 'gr9_num_003' so no identical prompt repeats within 5 consecutive seeds. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `identify_number_property solution step 1 (e.g. seed=1)` | Solution step is 203 chars (> 95 mobile width limit): Compare the left-hand side and right-hand side to see whether order changed (Commutative), grouping ... | Break solution step 1 in 'identify_number_property' into shorter mobile-friendly lines (<= 95 characters each) in blueprints/gr9_num_003/spec.json. |
