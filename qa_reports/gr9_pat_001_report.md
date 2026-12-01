# Axiom QA Swarm Report: `gr9_pat_001`

**Title:** Extending and Classifying Number Patterns  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `SHIP`  
**Runtime:** 3.08s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **SHIP** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.405` (H = 6.04 bits, max share = 3.8%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `0` / `0` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **60** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **20** (False Positives: **0**)
- Spec Traps Verified: **2 / 2**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `subtracted_backwards_t1_minus_t2` | `PASS` | `pat_extend_linear` | `16` | Exact expected feedback triggered |
| `treated_nonlinear_as_linear` | `PASS` | `pat_extend_geometric` | `174` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.405` | Shannon Entropy: `6.04` bits | Max Single-Answer Share: `3.8%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `pat_extend_linear` | `30` | `30` | `PASS` | The constant difference is 7. 23 + 7 = 30. |
| 1 | `pat_extend_geometric` | `486` | `486` | `PASS` | The constant ratio is 3. 162 * 3 = 486. |
| 2 | `pat_classify_sequence_mcq` | `D` | `Constant difference` | `PASS` | The sequence has a constant difference of -5, making it an arithmetic sequence. |
| 1 | `pat_extend_fibonacci_style` | `54` | `54` | `PASS` | Each term is the sum of the two preceding terms. 21 + 33 = 54. |
| 2 | `pat_extend_increasing_difference` | `28` | `28` | `PASS` | Differences are +2, +4, +6. Next difference is +8, so 20 + 8 = 28. |
| 8 | `pat_extend_linear` | `-36` | `-36` | `PASS` | The constant difference is -6. -30 - 6 = -36. |
| 15 | `pat_extend_geometric` | `3` | `3` | `PASS` | Multiply by 1/3 each time. 9 * (1/3) = 3. |
| 16 | `pat_classify_sequence_mcq` | `A` | `Constant ratio` | `PASS` | Each term is multiplied by 2, giving a constant ratio. |
| 15 | `pat_extend_fibonacci_style` | `43` | `43` | `PASS` | Each term is the sum of the two preceding terms. 16 + 27 = 43. |
| 16 | `pat_extend_increasing_difference` | `41` | `41` | `PASS` | Differences are +4, +7, +10. Next difference is +13, so 28 + 13 = 41. |
| 15 | `pat_extend_linear` | `27` | `27` | `PASS` | The constant difference is 8. 19 + 8 = 27. |
| 29 | `pat_extend_geometric` | `243` | `243` | `PASS` | The constant ratio is 3. 81 * 3 = 243. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

No issues found. Ready to ship.
