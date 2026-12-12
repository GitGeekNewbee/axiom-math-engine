# Axiom QA Swarm Report: `gr9_int_001`

**Title:** Integer Operations and Order of Operations (BODMAS)  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Audited:** 2026-12-09 12:37  
**Runtime:** 18.13s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.620` (H = 6.71 bits, max share = 3.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `4` / `3` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **72** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **24** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `two_negatives_added_made_positive` | `PASS` | `int_add_subtract_or_mul_div_two_terms` | `13` | Exact expected feedback triggered |
| `added_before_multiplying_in_bodmas` | `PASS` | `bodmas_add_before_mul_and_power_trap` | `1000` | Exact expected feedback triggered |
| `dropped_negative_sign_before_bracket` | `PASS` | `bodmas_three_bracket_negative_terms` | `-103` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.620` | Shannon Entropy: `6.71` bits | Max Single-Answer Share: `3.0%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **1**

## Agent 3: Blind Solver (`gemini-3.8-flash`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `int_add_subtract_or_mul_div_two_terms` | `21` | `21` | `PASS` | Subtracting a negative is equivalent to adding: 9 + 12 = 21. |
| 2 | `int_implicit_bracket_product` | `162` | `162` | `PASS` | Evaluate bracket first: 7 - 25 = -18. Multiply: -9 * (-18) = 162. |
| 1 | `bodmas_mul_div_add_sub_chain` | `-57` | `-57` | `PASS` | Perform multiplication and division first: -54 + (-3) = -57. |
| 3 | `bodmas_kcc_and_division` | `17` | `17` | `PASS` | Perform division first: 18 / (-3) = -6. Simplify: 12 + 11 - 6 = 17. |
| 3 | `bodmas_add_before_mul_and_power_trap` | `208` | `208` | `PASS` | Bracket: 12 - 2 = 10; Exponents: 10^2 = 100; Multiply: 2 * 100 = 200; Add: 8 + 200 = 208. |
| 1 | `bodmas_three_bracket_negative_terms` | `5` | `5` | `PASS` | Multiply terms: -49 - (-42) - (-12) = -49 + 42 + 12 = 5. |
| 12 | `int_add_subtract_or_mul_div_two_terms` | `-30` | `-30` | `PASS` | Adding two negative numbers: -22 - 8 = -30. |
| 16 | `int_implicit_bracket_product` | `60` | `60` | `PASS` | Evaluate bracket: 3 - 23 = -20. Multiply: -3 * (-20) = 60. |
| 15 | `bodmas_mul_div_add_sub_chain` | `-18` | `-18` | `PASS` | Perform multiplication and division: -14 + (-4) = -18. |
| 16 | `bodmas_kcc_and_division` | `15` | `15` | `PASS` | Perform division: 16 / (-4) = -4. Simplify: 11 + 8 - 4 = 15. |
| 10 | `bodmas_add_before_mul_and_power_trap` | `150` | `150` | `PASS` | Bracket: 10 - 4 = 6; Exponents: 6^2 = 36; Multiply: 4 * 36 = 144; Add: 6 + 144 = 150. |
| 19 | `bodmas_three_bracket_negative_terms` | `-4` | `-4` | `PASS` | Multiply terms: -28 - (-18) - (-6) = -28 + 18 + 6 = -4. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **4** (CAPS Notation: 3, Depth & Scaffolding: 1, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | CAPS Examiner | `caps_notation` | `lesson.md` | Non-CAPS mathematical terminology used: Integers are defined as including 'positive and negative whole numbers'. | Replace 'Integers include both positive and negative whole numbers as well as zero.' with 'Integers consist of positive integers, negative integers, and zero.' In SA CAPS, whole numbers are strictly defined as N0 = {0, 1, 2, ...}. |
| **HIGH** | CAPS Examiner | `caps_notation` | `lesson.md` | Multiple equals signs on a single line in displayed equations. | Split lines containing multiple '=' signs (e.g. '$3 - (-5) = 3 + 5 = 8$' and '$(9 - 3)^2 = 6^2 = 36$') so that every line has strictly one '=' sign. |
| **HIGH** | CAPS Examiner | `caps_notation` | `task_id: bodmas_add_before_mul_and_power_trap (seed 3)` | Missing space thousands separator in MCQ option D ('$1000$'). | Change 'D: $1000$' to 'D: $1\ 000$' to comply with SA CAPS space thousands separator rules. |
| **HIGH** | Seed & Width Auditor | `caps_terminology_precision` | `lesson.md line 3` | Non-CAPS number-set terminology 'negative whole numbers' found in lesson.md line 3: 'Integers include both positive and negative whole numbers as well as zero. In Grade 9 algebra and equa...'. SA CAPS defines whole numbers as N0 = {0, 1, 2, ...} and natural numbers as N = {1, 2, 3, ...}. | Replace 'negative whole numbers' with 'negative integers' at lesson.md line 3 (in blueprints/gr9_int_001/ or its generator) to obey SA CAPS number-set definitions. |
| **MEDIUM** | Adversarial Grader | `example_concept_mismatch` | `bodmas_kcc_and_division (KP=2, seed=10, worked_example)` | Identical answer spoiler in generator's worked_example (gr9_int_001): worked_example canonical answer '14' equals the active practice answer ['14']. | Ensure generator's worked_example (gr9_int_001) excludes candidates whose final canonical answer equals the active practice answer for task 'bodmas_kcc_and_division'. |
| **MEDIUM** | CAPS Examiner | `step_gap` | `task_id: int_add_subtract_or_mul_div_two_terms (seed 1)` | Worked solution skips the intermediate Keep-Change-Change (KCC) addition step when simplifying $9 - (-12)$. | Insert the intermediate step '$9 - (-12) = 9 + 12$' before showing '$9 + 12 = 21$' in the worked solution. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `lesson.md line 111` | Display equation ($$...$$) is 110 chars (> 95 mobile width limit): 15 \times (-10 + 4) - 4 \times (-3 - 7) - 2 \times (-5 - 6) = 15 \times (-6) - 4 \times (-10) - 2 \t... | Split or shorten the display equation at lesson.md line 111 into <= 95 chars per line to prevent horizontal mobile overflow. |
