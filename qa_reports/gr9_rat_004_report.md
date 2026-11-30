# Axiom QA Swarm Report: `gr9_rat_004`

**Title:** Indirect (Inverse) Proportion and the Constant Product  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Runtime:** 3.07s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.430` (H = 6.13 bits, max share = 4.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `6` / `1` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **35** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **0** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `used_direct_proportion_instead_of_indirect` | `PASS` | `indirect_prop_workers_and_days` | `43,75` | Exact expected feedback triggered |
| `used_quotient_for_k` | `PASS` | `indirect_prop_table_k_and_missing` | `3; 6; 3` | Exact expected feedback triggered |
| `named_graph_straight_line` | `PASS` | `indirect_prop_decimal_pressure_and_graph` | `96; 80; straight line` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.430` | Shannon Entropy: `6.13` bits | Max Single-Answer Share: `4.0%`
- 5-Streak Duplicate Prompt Collisions: **32**
- Anti-Spoiler Collisions vs `lesson.md`: **9**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `indirect_prop_table_k_and_missing` | `48; 6; 3` | `48; 6; 3` | `PASS` | k = 4 * 12 = 48; when x = 8, y = 48/8 = 6; when x = 16, y = 48/16 = 3. |
| 3 | `indirect_prop_workers_and_days` | `28,00` | `28` | `PASS` | Total worker-days = 12 * 35 = 420. For 15 workers, days = 420 / 15 = 28. |
| 1 | `indirect_prop_speed_and_decimal_time` | `360,00; 3,00` | `360; 3` | `PASS` | Distance = 80 * 4,5 = 360; Time at 120 km/h = 360 / 120 = 3. |
| 1 | `indirect_prop_decimal_pressure_and_graph` | `96,00; 80,00; Hyperbola` | `96; 80; Hyperbola` | `PASS` | k = 0,4 * 240 = 96; Pressure at 1,2 m^3 = 96 / 1,2 = 80; Inverse proportion graph is a Hyperbola. |
| 20 | `indirect_prop_table_k_and_missing` | `24; 6; 3` | `24; 6; 3` | `PASS` | k = 2 * 12 = 24; when x = 4, y = 24/4 = 6; when x = 8, y = 24/8 = 3. |
| 12 | `indirect_prop_workers_and_days` | `16,00` | `16` | `PASS` | Total worker-days = 16 * 30 = 480. For 30 workers, days = 480 / 30 = 16. |
| 8 | `indirect_prop_speed_and_decimal_time` | `405,00; 3,38` | `405; 3,38` | `PASS` | Distance = 90 * 4,5 = 405; Time at 120 km/h = 405 / 120 = 3,375 rounds to 3,38. |
| 8 | `indirect_prop_decimal_pressure_and_graph` | `216,00; 180,00; Hyperbola` | `216; 180; Hyperbola` | `PASS` | k = 0,6 * 360 = 216; Pressure at 1,2 m^3 = 216 / 1,2 = 180; Graph is Hyperbola. |
| 38 | `indirect_prop_table_k_and_missing` | `48; 12; 6` | `48; 12; 6` | `PASS` | k = 2 * 24 = 48; when x = 4, y = 48/4 = 12; when x = 8, y = 48/8 = 6. |
| 25 | `indirect_prop_workers_and_days` | `63,00` | `63` | `PASS` | Total worker-days = 18 * 35 = 630. For 10 workers, days = 630 / 10 = 63. |
| 15 | `indirect_prop_speed_and_decimal_time` | `315,00; 4,20` | `315; 4,2` | `PASS` | Distance = 90 * 3,5 = 315; Time at 75 km/h = 315 / 75 = 4,2. |
| 15 | `indirect_prop_decimal_pressure_and_graph` | `144,00; 90,00; Hyperbola` | `144; 90; Hyperbola` | `PASS` | k = 0,4 * 360 = 144; Pressure at 1,6 m^3 = 144 / 1,6 = 90; Graph is Hyperbola. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **1** (Jargon: 1, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=1, seeds 37..41` | Duplicate prompt detected within a 5-seed window at KP=1: 'In an indirect proportion, when $x = 2$, $y = 24$. (a) Calculate the constant product $k = xy$. (b) Find $y$ w' | Expand parameter pool or add anti-repeat seed diversity for KP=1 in 'gr9_rat_004' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=2, seeds 1..5` | Duplicate prompt detected within a 5-seed window at KP=2: 'A bus travelling at an average speed of $75\\text{ km/h}$ takes $4,5\\text{ hours}$ to complete a journey. (a) C' | Expand parameter pool or add anti-repeat seed diversity for KP=2 in 'gr9_rat_004' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=3, seeds 5..9` | Duplicate prompt detected within a 5-seed window at KP=3: 'For a gas at constant temperature, volume ($\\text{m}^3$) and pressure ($\\text{kPa}$) are inversely proportiona' | Expand parameter pool or add anti-repeat seed diversity for KP=3 in 'gr9_rat_004' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=4, seeds 20..24` | Duplicate prompt detected within a 5-seed window at KP=4: 'A bus travelling at an average speed of $100\\text{ km/h}$ takes $4,5\\text{ hours}$ to complete a journey. (a) ' | Expand parameter pool or add anti-repeat seed diversity for KP=4 in 'gr9_rat_004' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `indirect_prop_speed_and_decimal_time (KP=2, seed=38) vs ## Worked Example 1: Speed and Time on a Journey` | Generated word problem shares identical numbers {4,5,80,90} with worked example in lesson.md (## Worked Example 1: Speed and Time on a Journey). | Add a parameter constraint in 'gr9_rat_004' (indirect_prop_speed_and_decimal_time) to exclude the worked example number combination {4,5,80,90}. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `indirect_prop_table_k_and_missing (KP=1, seed=1) vs ## Worked Example 2: Completing a Table Using $k = xy$` | Generated word problem shares identical numbers {12,4,8} with worked example in lesson.md (## Worked Example 2: Completing a Table Using $k = xy$). | Add a parameter constraint in 'gr9_rat_004' (indirect_prop_table_k_and_missing) to exclude the worked example number combination {12,4,8}. |
| **MEDIUM** | EFAL Learner Persona | `efal_jargon` | `lesson.md Key Vocabulary` | The term 'hyperbola' is introduced in the key vocabulary and used in the text, but its definition might still feel a bit abstract for a Grade 9 EFAL learner without a visual ASCII or text-based description of what a curved graph looks like near the axes. | Add a simple sentence in the Key Vocabulary entry for Hyperbola explaining: 'It is a curved line that never touches the straight lines of the page (the axes).' |
