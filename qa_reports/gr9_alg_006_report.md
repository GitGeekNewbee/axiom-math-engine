# Axiom QA Swarm Report: `gr9_alg_006`

**Title:** Factorising by Highest Common Factor (Monomial HCF)  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Runtime:** 121.29s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.620` (H = 6.81 bits, max share = 2.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `0` / `1` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **39** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **16** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `dropped_placeholder_one` | `PASS` | `hcf_binomial_placeholder_one` | `9*p^2` | Exact expected feedback triggered |
| `partial_hcf_left_inside_bracket` | `PASS` | `hcf_multivar_binomial` | `18a^2b + 30ab^2` | Exact expected feedback triggered |
| `negative_hcf_sign_flip_error` | `PASS` | `hcf_negative_leading_trinomial` | `-2*x*(4*x^2 + x - 5)` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.620` | Shannon Entropy: `6.81` bits | Max Single-Answer Share: `2.0%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.8-flash`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `hcf_binomial_placeholder_one` | `3p(3p + 1)` | `3p(3p + 1)` | `PASS` | Extracted the highest common factor 3p from both terms. |
| 1 | `hcf_multivar_binomial` | `6ab(3a + 5b)` | `6ab(3a + 5b)` | `PASS` | Extracted the highest common factor 6ab from both terms. |
| 2 | `hcf_trinomial_positive` | `2x(x^2 - 5x + 2)` | `2x(x^2 - 5x + 2)` | `PASS` | Extracted the highest common factor 2x from all three terms. |
| 1 | `hcf_negative_leading_trinomial` | `-2x(4x^2 - x + 5)` | `-2x(4x^2 - x + 5)` | `PASS` | Extracted the negative highest common factor -2x from all terms. |
| 8 | `hcf_binomial_placeholder_one` | `3p(5p - 1)` | `3p(5p - 1)` | `PASS` | Extracted the highest common factor 3p from both terms. |
| 15 | `hcf_multivar_binomial` | `3ab(3a - 2b)` | `3ab(3a - 2b)` | `PASS` | Extracted the highest common factor 3ab from both terms. |
| 16 | `hcf_trinomial_positive` | `3x(x^2 - 5x + 2)` | `3x(x^2 - 5x + 2)` | `PASS` | Extracted the highest common factor 3x from all three terms. |
| 8 | `hcf_negative_leading_trinomial` | `-2x(4x^2 - x + 3)` | `-2x(4x^2 - x + 3)` | `PASS` | Extracted the negative highest common factor -2x from all terms. |
| 15 | `hcf_binomial_placeholder_one` | `2m(2m + 1)` | `2m(2m + 1)` | `PASS` | Extracted the highest common factor 2m from both terms. |
| 29 | `hcf_multivar_binomial` | `7ab(5a + 4b)` | `7ab(5a + 4b)` | `PASS` | Extracted the highest common factor 7ab from both terms. |
| 30 | `hcf_trinomial_positive` | `2x(x^2 - 5x + 1)` | `2x(x^2 - 5x + 1)` | `PASS` | Extracted the highest common factor 2x from all three terms. |
| 15 | `hcf_negative_leading_trinomial` | `-3x(4x^2 - x + 3)` | `-3x(4x^2 - x + 3)` | `PASS` | Extracted the negative highest common factor -3x from all terms. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **1** (Jargon: 1, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **MEDIUM** | EFAL Learner Persona | `efal_jargon` | `lesson.md -> Key Vocabulary & Core Rules` | The terms 'coefficient' (used in Core Rules Step 1) and 'polynomial' (used in Key Vocabulary under Leading Term) are not defined in the Key Vocabulary cards. | Add 'Coefficient' to the EFAL Key Cards with a simple definition (e.g., 'The number multiplying a variable/letter, such as 3 in 3x'), and simplify or define 'polynomial' under Leading Term. |
