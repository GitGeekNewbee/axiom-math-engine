# Axiom QA Swarm Report: `gr9_alg_008`

**Title:** Difference of Two Squares (DOTS)  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Runtime:** 118.02s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.320` (H = 5.57 bits, max share = 8.5%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `0` / `2` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **56** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **16** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `factored_sum_of_two_squares` | `PASS` | `dots_sum_of_squares_trap_mcq` | `$(x + 5)(x - 5)$` | Exact expected feedback triggered |
| `halved_coefficients_instead_of_sqrt` | `PASS` | `dots_pure_two_var` | `(18.0*a - 12.5*b)*(18.0*a + 12.5*b)` | Exact expected feedback triggered |
| `forgot_hcf_or_incomplete_repeated_dots` | `PASS` | `dots_hcf_first_steps` | `2(x^2 - 4) 2(x^2 - 4)` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.320` | Shannon Entropy: `5.57` bits | Max Single-Answer Share: `8.5%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **1**

## Agent 3: Blind Solver (`gemini-3.8-flash`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `dots_pure_two_var` | `(6a - 5b)(6a + 5b)` | `(6a + 5b)(6a - 5b)` | `PASS` | 36a^2 - 25b^2 is a difference of two squares: (6a)^2 - (5b)^2 = (6a - 5b)(6a + 5b). |
| 1 | `dots_hcf_first_steps` | `2(x^2 - 4) 2(x - 2)(x + 2)` | `2(x^2 - 4); 2(x + 2)(x - 2)` | `PASS` | First factor out the HCF 2 to get 2(x^2 - 4), then factorise the difference of squares to get 2(x - 2)(x + 2). |
| 2 | `dots_repeated_fourth_power` | `(x^2 - 16)(x^2 + 16) (x - 4)(x + 4)(x^2 + 16)` | `(x^2 + 16)(x^2 - 16); (x^2 + 16)(x + 4)(x - 4)` | `PASS` | First factorise x^4 - 256 as (x^2 - 16)(x^2 + 16), then factorise the remaining difference of squares x^2 - 16 as (x - 4)(x + 4). |
| 1 | `dots_sum_of_squares_trap_mcq` | `A` | `Cannot be factorised over the real numbers` | `PASS` | The sum of two squares x^2 + 25 cannot be factorised over the real numbers. |
| 8 | `dots_pure_two_var` | `(5a - 7b)(5a + 7b)` | `(5a + 7b)(5a - 7b)` | `PASS` | 25a^2 - 49b^2 = (5a)^2 - (7b)^2 = (5a - 7b)(5a + 7b). |
| 15 | `dots_hcf_first_steps` | `4(x^2 - 49) 4(x - 7)(x + 7)` | `4(x^2 - 49); 4(x + 7)(x - 7)` | `PASS` | Factor out the HCF 4 to get 4(x^2 - 49), then factorise the difference of squares to get 4(x - 7)(x + 7). |
| 16 | `dots_repeated_fourth_power` | `(x^2 - 9)(x^2 + 9) (x - 3)(x + 3)(x^2 + 9)` | `(x^2 + 9)(x^2 - 9); (x^2 + 9)(x + 3)(x - 3)` | `PASS` | Factorise x^4 - 81 into (x^2 - 9)(x^2 + 9), then factorise x^2 - 9 into (x - 3)(x + 3). |
| 8 | `dots_sum_of_squares_trap_mcq` | `D` | `Cannot be factorised over the real numbers` | `PASS` | The expression x^2 + 49 is a sum of squares and cannot be factorised over the real numbers. |
| 15 | `dots_pure_two_var` | `(10a - 11b)(10a + 11b)` | `(10a + 11b)(10a - 11b)` | `PASS` | 100a^2 - 121b^2 = (10a)^2 - (11b)^2 = (10a - 11b)(10a + 11b). |
| 29 | `dots_hcf_first_steps` | `6(x^2 - 16) 6(x - 4)(x + 4)` | `6(x^2 - 16); 6(x + 4)(x - 4)` | `PASS` | Factor out the HCF 6 to get 6(x^2 - 16), then factorise the difference of squares to get 6(x - 4)(x + 4). |
| 30 | `dots_repeated_fourth_power` | `(x^2 - 25)(x^2 + 25) (x - 5)(x + 5)(x^2 + 25)` | `(x^2 + 25)(x^2 - 25); (x^2 + 25)(x + 5)(x - 5)` | `PASS` | Factorise x^4 - 625 into (x^2 - 25)(x^2 + 25), then factorise x^2 - 25 into (x - 5)(x + 5). |
| 15 | `dots_sum_of_squares_trap_mcq` | `D` | `Cannot be factorised over the real numbers` | `PASS` | The expression x^2 + 9 is a sum of squares and cannot be factorised over the real numbers. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **1** (Jargon: 1, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **MEDIUM** | EFAL Learner Persona | `efal_jargon` | `lesson.md section Core Rules and Step-by-Step Method` | The term 'binomial' is used in step 2 of the Mandatory Factorisation Sequence without explanation or inclusion in the Key Vocabulary. | Replace 'binomial' with 'two-term expression' or add 'Binomial' to the Key Vocabulary (EFAL Key Cards). |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `dots_sum_of_squares_trap_mcq solution step 1 (e.g. seed=1)` | Solution step is 98 chars (> 95 mobile width limit): Test for Difference of Two Squares: the two squares are separated by a $+$ sign, not a minus sign. | Break solution step 1 in 'dots_sum_of_squares_trap_mcq' into shorter mobile-friendly lines (<= 95 characters each) in blueprints/gr9_alg_008/spec.json. |
