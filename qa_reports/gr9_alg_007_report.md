# Axiom QA Swarm Report: `gr9_alg_007`

**Title:** Common Bracket, Sign-Change and Grouping in Pairs  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Runtime:** 111.32s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.575` (H = 6.58 bits, max share = 3.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `0` / `1` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **56** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **16** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `false_sign_change_on_addition` | `PASS` | `grp_commutative_addition_trap` | `7m(a + b) - 4(a + b) (a + b)*(7*m + 4)` | Exact expected feedback triggered |
| `forgot_outside_sign_flip_on_subtraction` | `PASS` | `grp_sign_change_bracket` | `3a(x - 4) - 7b(x - 4) (3*a + 7*b)*(x - 4)` | Exact expected feedback triggered |
| `stopped_after_pairing` | `PASS` | `grp_four_terms_in_pairs` | `5x(x + 5) - 3(x + 5) 5x(x + 5) - 3(x + 5)` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.575` | Shannon Entropy: `6.58` bits | Max Single-Answer Share: `3.0%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.8-flash`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `grp_common_binomial_bracket` | `(a + 3b)(5x + 3)` | `(a + 3b)(5x + 3)` | `PASS` | Extract common binomial bracket (a + 3b) from both terms. |
| 1 | `grp_sign_change_bracket` | `3a(x - 4) - 7b(x - 4) (x - 4)(3a - 7b)` | `3a(x - 4) - 7b(x - 4); (x - 4)(3a - 7b)` | `PASS` | Change sign of second term from +7b(4 - x) to -7b(x - 4), then extract common bracket (x - 4). |
| 2 | `grp_four_terms_in_pairs` | `5x(x + 5) - 3(x + 5) (x + 5)(5x - 3)` | `5x(x + 5) - 3(x + 5); (x + 5)(5x - 3)` | `PASS` | Group in pairs by factoring out 5x from first two terms and -3 from last two terms. |
| 1 | `grp_commutative_addition_trap` | `7m(a + b) - 4(a + b) (a + b)(7m - 4)` | `7m(a + b) - 4(a + b); (a + b)(7m - 4)` | `PASS` | Recognise (b + a) = (a + b) by commutativity, then factor out (a + b). |
| 8 | `grp_common_binomial_bracket` | `(a + 3b)(2x - 5)` | `(a + 3b)(2x - 5)` | `PASS` | Extract common binomial bracket (a + 3b) from both terms. |
| 15 | `grp_sign_change_bracket` | `3a(x - 2) + 5b(x - 2) (x - 2)(3a + 5b)` | `3a(x - 2) + 5b(x - 2); (x - 2)(3a + 5b)` | `PASS` | Change sign of second term from -5b(2 - x) to +5b(x - 2), then factor out (x - 2). |
| 16 | `grp_four_terms_in_pairs` | `3x(x + 5) - 2(x + 5) (x + 5)(3x - 2)` | `3x(x + 5) - 2(x + 5); (x + 5)(3x - 2)` | `PASS` | Group in pairs by factoring out 3x from first two terms and -2 from last two terms. |
| 8 | `grp_commutative_addition_trap` | `2m(a + b) - 3(a + b) (a + b)(2m - 3)` | `2m(a + b) - 3(a + b); (a + b)(2m - 3)` | `PASS` | Recognise (b + a) = (a + b), then factor out (a + b). |
| 15 | `grp_common_binomial_bracket` | `(a + 3b)(4x + 5)` | `(a + 3b)(4x + 5)` | `PASS` | Extract common binomial bracket (a + 3b) from both terms. |
| 29 | `grp_sign_change_bracket` | `7a(x - 5) - 5b(x - 5) (x - 5)(7a - 5b)` | `7a(x - 5) - 5b(x - 5); (x - 5)(7a - 5b)` | `PASS` | Change sign of second term from +5b(5 - x) to -5b(x - 5), then factor out (x - 5). |
| 30 | `grp_four_terms_in_pairs` | `5x(x + 2) - 2(x + 2) (x + 2)(5x - 2)` | `5x(x + 2) - 2(x + 2); (x + 2)(5x - 2)` | `PASS` | Group in pairs by factoring out 5x from first two terms and -2 from last two terms. |
| 15 | `grp_commutative_addition_trap` | `5m(a + b) - 9(a + b) (a + b)(5m - 9)` | `5m(a + b) - 9(a + b); (a + b)(5m - 9)` | `PASS` | Recognise (b + a) = (a + b), then factor out (a + b). |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **1** (Jargon: 1, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **MEDIUM** | EFAL Learner Persona | `efal_jargon` | `lesson.md introduction` | The mathematical word 'monomial' is used in the introduction without definition or inclusion in the EFAL Key Cards. | Replace 'monomial' with 'single term (like 2x or 5)' or add 'Monomial' to the Key Vocabulary section with a clear Grade 9 EFAL explanation. |
