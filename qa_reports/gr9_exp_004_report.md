# Axiom QA Swarm Report: `gr9_exp_004`

**Title:** Solving Exponential Equations  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Runtime:** 3.30s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.330` (H = 5.77 bits, max share = 4.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `3` / `0` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **76** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **16** (False Positives: **0**)
- Spec Traps Verified: **2 / 2**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `multiplied_coefficient_into_base` | `PASS` | `exp_eq_with_coefficient` | `15^x = 1 5^{x} = 5^{3} 3` | Exact expected feedback triggered |
| `forgot_negative_exponent_on_fraction` | `PASS` | `exp_eq_fraction_negative_exponent` | `2^{x} = \dfrac{1}{2^{4}} 2^{x} = 2^{-4} x = 4` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.330` | Shannon Entropy: `5.77` bits | Max Single-Answer Share: `4.0%`
- 5-Streak Duplicate Prompt Collisions: **33**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `exp_eq_basic_or_linear_exponent` | `3^x = 3^5 x = 5 x = 5` | `3^{x} = 3^{5}; x = 5; 5` | `PASS` | 3^x = 243 rewrites as 3^x = 3^5, so x = 5. |
| 1 | `exp_eq_fraction_negative_exponent` | `2^x = 1/2^4 2^x = 2^(-4) x = -4` | `2^{x} = \dfrac{1}{2^{4}}; 2^{x} = 2^{-4}; -4` | `PASS` | 2^x = 1/16 becomes 2^x = 1/2^4 = 2^(-4), giving x = -4. |
| 2 | `exp_eq_with_coefficient` | `5^x = 125 5^x = 5^3 x = 3` | `5^{x} = 125; 5^{x} = 5^{3}; 3` | `PASS` | 3 * 5^x = 375 gives 5^x = 125 = 5^3, so x = 3. |
| 1 | `exp_eq_change_both_bases` | `(2^2)^(x + 2) = 2^3 2^(2x + 4) = 2^3 2x + 4 = 3 x = -1/2` | `(2^{2})^{x + 2} = 2^{3}; 2^{2x + 4} = 2^{3}; 2x + 4 = 3; -1/2` | `PASS` | 4^(x+2) = 8 becomes (2^2)^(x+2) = 2^3, yielding 2x+4 = 3, so x = -1/2. |
| 8 | `exp_eq_basic_or_linear_exponent` | `2^(x + 3) = 2^4 x + 3 = 4 x = 1` | `2^{x + 3} = 2^{4}; x + 3 = 4; 1` | `PASS` | 2^(x+3) = 16 = 2^4, so x + 3 = 4, giving x = 1. |
| 15 | `exp_eq_fraction_negative_exponent` | `2^x = 1/2^2 2^x = 2^(-2) x = -2` | `2^{x} = \dfrac{1}{2^{2}}; 2^{x} = 2^{-2}; -2` | `PASS` | 2^x = 1/4 = 1/2^2 = 2^(-2), giving x = -2. |
| 16 | `exp_eq_with_coefficient` | `3^(x - 1) = 27 3^(x - 1) = 3^3 x = 4` | `3^{x - 1} = 27; 3^{x - 1} = 3^{3}; 4` | `PASS` | 2 * 3^(x-1) = 54 gives 3^(x-1) = 27 = 3^3, so x - 1 = 3, giving x = 4. |
| 8 | `exp_eq_change_both_bases` | `(3^2)^(x - 1) = 3^3 3^(2x - 2) = 3^3 2x - 2 = 3 x = 5/2` | `(3^{2})^{x - 1} = 3^{3}; 3^{2x - 2} = 3^{3}; 2x - 2 = 3; 5/2` | `PASS` | 9^(x-1) = 27 becomes (3^2)^(x-1) = 3^3, yielding 2x-2 = 3, so x = 5/2. |
| 15 | `exp_eq_basic_or_linear_exponent` | `2^(x - 1) = 2^5 x - 1 = 5 x = 6` | `2^{x - 1} = 2^{5}; x - 1 = 5; 6` | `PASS` | 2^(x-1) = 32 = 2^5, so x - 1 = 5, giving x = 6. |
| 29 | `exp_eq_fraction_negative_exponent` | `2^x = 1/2^3 2^x = 2^(-3) x = -3` | `2^{x} = \dfrac{1}{2^{3}}; 2^{x} = 2^{-3}; -3` | `PASS` | 2^x = 1/8 = 1/2^3 = 2^(-3), giving x = -3. |
| 30 | `exp_eq_with_coefficient` | `2^x = 16 2^x = 2^4 x = 4` | `2^{x} = 16; 2^{x} = 2^{4}; 4` | `PASS` | 5 * 2^x = 80 gives 2^x = 16 = 2^4, so x = 4. |
| 15 | `exp_eq_change_both_bases` | `(2^2)^(x + 2) = 2^3 2^(2x + 4) = 2^3 2x + 4 = 3 x = -1/2` | `(2^{2})^{x + 2} = 2^{3}; 2^{2x + 4} = 2^{3}; 2x + 4 = 3; -1/2` | `PASS` | 4^(x+2) = 8 becomes (2^2)^(x+2) = 2^3, yielding 2x+4 = 3, so x = -1/2. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=1, seeds 1..5` | Duplicate prompt detected within a 5-seed window at KP=1: 'Solve for $x$ step by step: $3^{x} = 243$' | Expand parameter pool or add anti-repeat seed diversity for KP=1 in 'gr9_exp_004' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=2, seeds 6..10` | Duplicate prompt detected within a 5-seed window at KP=2: 'Solve for $x$ step by step: $2 \\cdot 3^{x} = 54$' | Expand parameter pool or add anti-repeat seed diversity for KP=2 in 'gr9_exp_004' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=3, seeds 4..8` | Duplicate prompt detected within a 5-seed window at KP=3: 'Solve for $x$ step by step by changing both bases: $9^{x - 1} = 27$' | Expand parameter pool or add anti-repeat seed diversity for KP=3 in 'gr9_exp_004' so no identical prompt repeats within 5 consecutive seeds. |
