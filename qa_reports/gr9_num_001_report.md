# Axiom QA Swarm Report: `gr9_num_001`

**Title:** Classifying Real, Irrational, Non-Real and Undefined Numbers  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Runtime:** 27.28s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.035` (H = 2.54 bits, max share = 36.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `7` / `9` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **102** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **36** (False Positives: **0**)
- Spec Traps Verified: **4 / 4**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `zero_numerator_as_undefined` | `PASS` | `classify_recurring_decimal_or_zero_numerator` | `Undefined` | Exact expected feedback triggered |
| `terminating_decimal_as_irrational` | `PASS` | `classify_terminating_pi_lookalike` | `Q'` | Exact expected feedback triggered |
| `odd_root_negative_as_non_real` | `PASS` | `classify_non_real_vs_odd_root_negative` | `Non-Real` | Exact expected feedback triggered |
| `zero_included_in_natural_numbers` | `PASS` | `classify_signed_integer` | `N` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.035` | Shannon Entropy: `2.54` bits | Max Single-Answer Share: `36.0%`
- 5-Streak Duplicate Prompt Collisions: **7**
- Anti-Spoiler Collisions vs `lesson.md`: **12**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **9**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `classify_signed_integer` | `N; N0; Z; Q; R` | `N; N0; Z; Q; R` | `PASS` | 5 is a natural number, whole number, integer, rational number, and real number. |
| 2 | `classify_fraction_or_terminating_decimal` | `Q; R` | `Q; R` | `PASS` | 19/4 = 4.75, which is a rational number and a real number. |
| 3 | `classify_basic_irrational_surd` | `Q'; R` | `Q'; R` | `PASS` | sqrt(30) is a non-perfect square, hence an irrational number and real number. |
| 1 | `classify_simplifiable_root_quotient` | `N; N0; Z; Q; R` | `N; N0; Z; Q; R` | `PASS` | sqrt(100/4) = sqrt(25) = 5, which belongs to N, N0, Z, Q, R. |
| 2 | `classify_root_in_denominator` | `Q; R` | `Q; R` | `PASS` | 1 / sqrt(16) = 1/4 = 0.25, which is a rational and real number. |
| 3 | `classify_recurring_decimal_or_zero_numerator` | `N0; Z; Q; R` | `N0; Z; Q; R` | `PASS` | 0/13 = 0, which is a whole number, integer, rational, and real number. |
| 1 | `classify_non_real_vs_odd_root_negative` | `Non-Real` | `Non-Real` | `PASS` | Square root of a negative number in the real number system is non-real. |
| 2 | `classify_division_by_zero` | `Undefined` | `Undefined` | `PASS` | Division by zero is undefined. |
| 3 | `classify_terminating_pi_lookalike` | `Q; R` | `Q; R` | `PASS` | 3.1415 is a terminating decimal, hence rational and real. |
| 16 | `classify_signed_integer` | `Z; Q; R` | `Z; Q; R` | `PASS` | -15 is an integer, rational number, and real number. |
| 23 | `classify_fraction_or_terminating_decimal` | `Q; R` | `Q; R` | `PASS` | 2.25 is a terminating decimal (9/4), hence rational and real. |
| 45 | `classify_basic_irrational_surd` | `Q'; R` | `Q'; R` | `PASS` | sqrt(27) = 3*sqrt(3), which is irrational and real. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=2, seeds 10..14` | Duplicate prompt detected within a 5-seed window at KP=2: 'Simplify first, then select all number sets to which $\\dfrac{1}{\\sqrt{16}}$ belongs.' | Expand parameter pool or add anti-repeat seed diversity for KP=2 in 'gr9_num_001' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=3, seeds 3..7` | Duplicate prompt detected within a 5-seed window at KP=3: 'Select all number sets to which $3,1415$ belongs.' | Expand parameter pool or add anti-repeat seed diversity for KP=3 in 'gr9_num_001' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `classify_basic_irrational_surd (KP=1, seed=45) vs ## Worked Example 3: Distinguishing Irrational, Non-Real and Undefined Values` | Generated prompt expression '\sqrt{27}' collides with worked example expression in lesson.md (## Worked Example 3: Distinguishing Irrational, Non-Real and Undefined Values). | Add a parameter constraint in 'gr9_num_001' (classify_basic_irrational_surd) to exclude the worked example expression '\sqrt{27}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `classify_non_real_vs_odd_root_negative (KP=3, seed=8) vs ## Worked Example 1: Classifying Expressions After Simplifying` | Generated prompt expression '\sqrt[3]{-8}' collides with worked example expression in lesson.md (## Worked Example 1: Classifying Expressions After Simplifying). | Add a parameter constraint in 'gr9_num_001' (classify_non_real_vs_odd_root_negative) to exclude the worked example expression '\sqrt[3]{-8}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `classify_non_real_vs_odd_root_negative (KP=4, seed=7) vs ## Worked Example 3: Distinguishing Irrational, Non-Real and Undefined Values` | Generated prompt expression '\sqrt{-9}' collides with worked example expression in lesson.md (## Worked Example 3: Distinguishing Irrational, Non-Real and Undefined Values). | Add a parameter constraint in 'gr9_num_001' (classify_non_real_vs_odd_root_negative) to exclude the worked example expression '\sqrt{-9}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `classify_root_in_denominator (KP=2, seed=22) vs ## Worked Example 1: Classifying Expressions After Simplifying` | Generated prompt expression '\frac{1}{\sqrt{4}}' collides with worked example expression in lesson.md (## Worked Example 1: Classifying Expressions After Simplifying). | Add a parameter constraint in 'gr9_num_001' (classify_root_in_denominator) to exclude the worked example expression '\frac{1}{\sqrt{4}}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `classify_simplifiable_root_quotient (KP=2, seed=13) vs ## Worked Example 1: Classifying Expressions After Simplifying` | Generated prompt expression '\sqrt{\frac{12}{3}}' collides with worked example expression in lesson.md (## Worked Example 1: Classifying Expressions After Simplifying). | Add a parameter constraint in 'gr9_num_001' (classify_simplifiable_root_quotient) to exclude the worked example expression '\sqrt{\frac{12}{3}}' from lesson.md. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `classify_fraction_or_terminating_decimal solution step 3 (e.g. seed=2)` | Solution step is 98 chars (> 95 mobile width limit): Since it is not a whole number, it does not belong to $\mathbb{N}, \mathbb{N}_0,$ or $\mathbb{Z}$. | Break solution step 3 in 'classify_fraction_or_terminating_decimal' into shorter mobile-friendly lines (<= 95 characters each) in blueprints/gr9_num_001/spec.json. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `classify_non_real_vs_odd_root_negative solution step 1 (e.g. seed=4)` | Solution step is 110 chars (> 95 mobile width limit): Check the root index on $\sqrt[3]{-125}$: this is an odd root (cube root) of a negative number, so i... | Break solution step 1 in 'classify_non_real_vs_odd_root_negative' into shorter mobile-friendly lines (<= 95 characters each) in blueprints/gr9_num_001/spec.json. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `classify_non_real_vs_odd_root_negative solution step 2 (e.g. seed=1)` | Solution step is 112 chars (> 95 mobile width limit): No real number multiplied by itself can give a negative value because $(-)\times(-) = +$ and $(+)\ti... | Break solution step 2 in 'classify_non_real_vs_odd_root_negative' into shorter mobile-friendly lines (<= 95 characters each) in blueprints/gr9_num_001/spec.json. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `classify_recurring_decimal_or_zero_numerator solution step 2 (e.g. seed=4)` | Solution step is 123 chars (> 95 mobile width limit): Every recurring decimal can be written as a fraction $\dfrac{a}{b}$ of integers ($b \neq 0$), and it... | Break solution step 2 in 'classify_recurring_decimal_or_zero_numerator' into shorter mobile-friendly lines (<= 95 characters each) in blueprints/gr9_num_001/spec.json. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `classify_recurring_decimal_or_zero_numerator solution step 3 (e.g. seed=3)` | Solution step is 104 chars (> 95 mobile width limit): Zero starts in Whole Numbers ($\mathbb{N}_0$), not Natural Numbers ($\mathbb{N}$), and is not Undefi... | Break solution step 3 in 'classify_recurring_decimal_or_zero_numerator' into shorter mobile-friendly lines (<= 95 characters each) in blueprints/gr9_num_001/spec.json. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `classify_root_in_denominator solution step 3 (e.g. seed=2)` | Solution step is 119 chars (> 95 mobile width limit): Since $\dfrac{1}{4}$ is a simplified fraction of integers with $4 \neq 0$, it belongs to $\mathbb{Q}... | Break solution step 3 in 'classify_root_in_denominator' into shorter mobile-friendly lines (<= 95 characters each) in blueprints/gr9_num_001/spec.json. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `classify_signed_integer solution step 2 (e.g. seed=4)` | Solution step is 139 chars (> 95 mobile width limit): It starts in Integers ($\mathbb{Z}$) and can be written as $\dfrac{-10}{1}$, so it is also Rational ... | Break solution step 2 in 'classify_signed_integer' into shorter mobile-friendly lines (<= 95 characters each) in blueprints/gr9_num_001/spec.json. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `classify_simplifiable_root_quotient solution step 4 (e.g. seed=1)` | Solution step is 118 chars (> 95 mobile width limit): Since $5$ is a positive counting number, it belongs to $\mathbb{N}, \mathbb{N}_0, \mathbb{Z}, \mathb... | Break solution step 4 in 'classify_simplifiable_root_quotient' into shorter mobile-friendly lines (<= 95 characters each) in blueprints/gr9_num_001/spec.json. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `classify_terminating_pi_lookalike solution step 3 (e.g. seed=3)` | Solution step is 112 chars (> 95 mobile width limit): Every terminating decimal can be written as a fraction $\dfrac{a}{b}$ with $a, b \in \mathbb{Z}$ and... | Break solution step 3 in 'classify_terminating_pi_lookalike' into shorter mobile-friendly lines (<= 95 characters each) in blueprints/gr9_num_001/spec.json. |
