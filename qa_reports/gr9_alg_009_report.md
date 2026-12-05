# Axiom QA Swarm Report: `gr9_alg_009`

**Title:** Factorising Quadratic Trinomials  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Runtime:** 89.46s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.535` (H = 6.27 bits, max share = 5.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `0` / `2` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **48** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **16** (False Positives: **0**)
- Spec Traps Verified: **2 / 2**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `dropped_extracted_hcf` | `PASS` | `tri_hcf_first_monic` | `5(x^2 + 8x + 7) (x + 1)*(x + 7)` | Exact expected feedback triggered |
| `wrong_sign_pair_for_c` | `PASS` | `tri_monic_same_signs` | `x^2 + 8*x - 7` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.535` | Shannon Entropy: `6.27` bits | Max Single-Answer Share: `5.0%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **1**

## Agent 3: Blind Solver (`gemini-3.8-flash`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `tri_monic_same_signs` | `(x + 1)(x + 7)` | `(x + 7)(x + 1)` | `PASS` | The numbers 1 and 7 multiply to 7 and add to 8. |
| 2 | `tri_monic_opposite_signs` | `(x + 4)(x - 1)` | `(x + 4)(x - 1)` | `PASS` | The numbers 4 and -1 multiply to -4 and add to 3. |
| 1 | `tri_hcf_first_monic` | `5(x^2 + 8x + 7) 5(x + 1)(x + 7)` | `5(x^2 + 8x + 7); 5(x + 7)(x + 1)` | `PASS` | Extract the HCF of 5 first, then factorise the remaining monic trinomial. |
| 1 | `tri_neg_leading_reordered` | `-(x^2 - 2x - 3) -(x - 3)(x + 1)` | `-(x^2 - 2x - 3); -(x - 3)(x + 1)` | `PASS` | Reorder terms to -x^2 + 2x + 3, factor out -1, then factorise the trinomial. |
| 15 | `tri_monic_same_signs` | `(x - 4)(x - 6)` | `(x - 6)(x - 4)` | `PASS` | The numbers -4 and -6 multiply to 24 and add to -10. |
| 16 | `tri_monic_opposite_signs` | `(x - 7)(x + 3)` | `(x - 7)(x + 3)` | `PASS` | The numbers -7 and 3 multiply to -21 and add to -4. |
| 8 | `tri_hcf_first_monic` | `3(x^2 + 8x + 7) 3(x + 1)(x + 7)` | `3(x^2 + 8x + 7); 3(x + 7)(x + 1)` | `PASS` | Extract the HCF of 3 first, then factorise the remaining monic trinomial. |
| 8 | `tri_neg_leading_reordered` | `-(x^2 - 3x - 10) -(x - 5)(x + 2)` | `-(x^2 - 3x - 10); -(x - 5)(x + 2)` | `PASS` | Reorder terms to -x^2 + 3x + 10, factor out -1, then factorise the trinomial. |
| 29 | `tri_monic_same_signs` | `(x + 3)(x + 7)` | `(x + 7)(x + 3)` | `PASS` | The numbers 3 and 7 multiply to 21 and add to 10. |
| 30 | `tri_monic_opposite_signs` | `(x + 4)(x - 2)` | `(x + 4)(x - 2)` | `PASS` | The numbers 4 and -2 multiply to -8 and add to 2. |
| 15 | `tri_hcf_first_monic` | `3(x^2 + x - 12) 3(x + 4)(x - 3)` | `3(x^2 + x - 12); 3(x + 4)(x - 3)` | `PASS` | Extract the HCF of 3 first, then factorise the remaining monic trinomial. |
| 15 | `tri_neg_leading_reordered` | `-(x^2 - 4x - 12) -(x - 6)(x + 2)` | `-(x^2 - 4x - 12); -(x - 6)(x + 2)` | `PASS` | Reorder terms to -x^2 + 4x + 12, factor out -1, then factorise the trinomial. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **1** (Jargon: 1, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **MEDIUM** | EFAL Learner Persona | `efal_jargon` | `lesson.md` | The acronym 'F-O-I-L' is used repeatedly throughout the lesson without being spelled out or defined in the Key Vocabulary section. | Spell out 'F-O-I-L (First, Outer, Inner, Last)' upon its first occurrence in the main text and add an entry defining F-O-I-L in the Key Vocabulary (EFAL Key Cards) section. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `tri_monic_opposite_signs solution step 1 (e.g. seed=4)` | Solution step is 122 chars (> 95 mobile width limit): Because the constant term is $-18 < 0$, the brackets have opposite signs and the larger factor takes... | Break solution step 1 in 'tri_monic_opposite_signs' into shorter mobile-friendly lines (<= 95 characters each) in blueprints/gr9_alg_009/spec.json. |
