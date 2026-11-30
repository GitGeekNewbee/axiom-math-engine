# Axiom QA Swarm Report: `gr9_num_004`

**Title:** Prime Factorisation (Ladder Method), HCF and LCM  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Runtime:** 2.95s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.300` (H = 5.12 bits, max share = 17.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `4` / `5` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **168** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **27** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `swapped_hcf_and_lcm_rules` | `PASS` | `hcf_two_numbers` | `2450` | Exact expected feedback triggered |
| `dropped_non_common_factor_in_lcm` | `PASS` | `lcm_two_numbers` | `49` | Exact expected feedback triggered |
| `used_composite_or_one_in_prime_factorisation` | `PASS` | `prime_factorise_exponential` | `90` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.300` | Shannon Entropy: `5.12` bits | Max Single-Answer Share: `17.0%`
- 5-Streak Duplicate Prompt Collisions: **20**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **5**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 3 | `prime_factorise_exponential` | `2 * 3^2 * 5` | `2 * 3^2 * 5` | `PASS` | 90 = 2 * 45 = 2 * 3^2 * 5. |
| 5 | `hcf_two_numbers` | `2` | `2` | `PASS` | 98 = 2 * 7^2, 50 = 2 * 5^2. Common prime is 2. |
| 1 | `lcm_two_numbers` | `150` | `150` | `PASS` | 15 = 3 * 5, 50 = 2 * 5^2. LCM = 2 * 3 * 25 = 150. |
| 2 | `hcf_three_numbers` | `15` | `15` | `PASS` | 75 = 3 * 5^2, 135 = 3^3 * 5, 30 = 2 * 3 * 5. HCF = 3 * 5 = 15. |
| 1 | `lcm_three_numbers` | `60` | `60` | `PASS` | 10 = 2 * 5, 15 = 3 * 5, 20 = 2^2 * 5. LCM = 2^2 * 3 * 5 = 60. |
| 7 | `lcm_asymmetric_unique_factors` | `180` | `180` | `PASS` | 90 = 2 * 3^2 * 5, 20 = 2^2 * 5. LCM = 2^2 * 3^2 * 5 = 180. |
| 3 | `hcf_single_common_prime` | `2` | `2` | `PASS` | 6 = 2 * 3, 50 = 2 * 5^2. HCF = 2. |
| 1 | `prime_factorise_with_larger_primes` | `3 * 7 * 11` | `3 * 7 * 11` | `PASS` | 231 / 3 = 77; 77 / 7 = 11. Prime factorisation is 3 * 7 * 11. |
| 23 | `prime_factorise_exponential` | `2^2 * 3^2 * 5` | `2^2 * 3^2 * 5` | `PASS` | 180 = 4 * 45 = 2^2 * 3^2 * 5. |
| 26 | `hcf_two_numbers` | `35` | `35` | `PASS` | 70 = 2 * 5 * 7, 105 = 3 * 5 * 7. HCF = 5 * 7 = 35. |
| 21 | `lcm_two_numbers` | `216` | `216` | `PASS` | 54 = 2 * 3^3, 24 = 2^3 * 3. LCM = 2^3 * 3^3 = 8 * 27 = 216. |
| 16 | `hcf_three_numbers` | `5` | `5` | `PASS` | 40 = 2^3 * 5, 75 = 3 * 5^2, 25 = 5^2. HCF = 5. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=2, seeds 14..18` | Duplicate prompt detected within a 5-seed window at KP=2: 'Find the LCM of $15$, $25$, and $30$ using prime factorisation.' | Expand parameter pool or add anti-repeat seed diversity for KP=2 in 'gr9_num_004' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=3, seeds 1..5` | Duplicate prompt detected within a 5-seed window at KP=3: 'Find the HCF of $6$ and $50$ using prime factorisation.' | Expand parameter pool or add anti-repeat seed diversity for KP=3 in 'gr9_num_004' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=4, seeds 32..36` | Duplicate prompt detected within a 5-seed window at KP=4: 'Find the LCM of $10$, $20$, and $40$ using prime factorisation.' | Expand parameter pool or add anti-repeat seed diversity for KP=4 in 'gr9_num_004' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `low_entropy` | `gr9_num_004 (non-MCQ answer pool)` | Answer '5' appears in 34/200 (17.0%) of non-MCQ seeds (> 15% threshold). | Widen parameter ranges or rebalance task selection in 'gr9_num_004' so no single non-MCQ answer exceeds 15% of generated seeds. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `hcf_three_numbers solution step 1 (e.g. seed=37)` | Solution step is 104 chars (> 95 mobile width limit): Use the Ladder Method to write $135$, $125$, and $105$ as products of prime factors in exponential f... | Break solution step 1 in 'hcf_three_numbers' into shorter mobile-friendly lines (<= 95 characters each) in blueprints/gr9_num_004/spec.json. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `hcf_three_numbers solution step 2 (e.g. seed=2)` | Solution step is 102 chars (> 95 mobile width limit): Identify only the prime bases that appear in all three numbers and pick the smallest exponent of eac... | Break solution step 2 in 'hcf_three_numbers' into shorter mobile-friendly lines (<= 95 characters each) in blueprints/gr9_num_004/spec.json. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `lcm_asymmetric_unique_factors solution step 2 (e.g. seed=7)` | Solution step is 111 chars (> 95 mobile width limit): Include every unique prime factor (even $3$, which appears only in $90$) and take the highest expone... | Break solution step 2 in 'lcm_asymmetric_unique_factors' into shorter mobile-friendly lines (<= 95 characters each) in blueprints/gr9_num_004/spec.json. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `lcm_three_numbers solution step 1 (e.g. seed=1)` | Solution step is 101 chars (> 95 mobile width limit): Use the Ladder Method to write $10$, $15$, and $20$ as products of prime factors in exponential form... | Break solution step 1 in 'lcm_three_numbers' into shorter mobile-friendly lines (<= 95 characters each) in blueprints/gr9_num_004/spec.json. |
| **MEDIUM** | Seed & Width Auditor | `mobile_katex_overflow` | `prime_factorise_exponential solution step 1 (e.g. seed=4)` | Solution step is 106 chars (> 95 mobile width limit): Start dividing $140$ by the smallest prime factor ($2$, then $3$, then $5$, then $7$) until you reac... | Break solution step 1 in 'prime_factorise_exponential' into shorter mobile-friendly lines (<= 95 characters each) in blueprints/gr9_num_004/spec.json. |
