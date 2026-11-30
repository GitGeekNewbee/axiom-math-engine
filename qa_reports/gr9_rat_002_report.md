# Axiom QA Swarm Report: `gr9_rat_002`

**Title:** Rate and Speed-Distance-Time Calculations  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Runtime:** 15.41s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (12/12) |
| Unique Answer Ratio (200 seeds) | `0.630` (H = 6.77 bits, max share = 3.0%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `4` / `0` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **48** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **0** (False Positives: **0**)
- Spec Traps Verified: **3 / 3**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `decimal_hours_read_as_minutes` | `PASS` | `dst_time_to_hours_and_minutes` | `4,83; 4; 83` | Exact expected feedback triggered |
| `inverted_speed_time_formula` | `PASS` | `dst_minutes_to_hours_speed` | `0,60; 0,008333` | Exact expected feedback triggered |
| `forgot_minutes_or_ml_unit_conversion` | `PASS` | `dst_minutes_to_hours_speed` | `0,60; 2` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.630` | Shannon Entropy: `6.77` bits | Max Single-Answer Share: `3.0%`
- 5-Streak Duplicate Prompt Collisions: **6**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `dst_minutes_to_hours_speed` | `0,60; 120,00` | `0,60; 120` | `PASS` | 36 minutes = 0,6 hours. Speed = 72 / 0,6 = 120 km/h. |
| 2 | `dst_find_distance` | `300,00` | `300` | `PASS` | Distance = speed Å— time = 60 Å— 5 = 300 km. |
| 1 | `dst_time_to_hours_and_minutes` | `4,83; 4; 50` | `4,83; 4; 50` | `PASS` | Time = 464 / 96 = 4,833... hours = 4 hours and 50 minutes. |
| 1 | `unit_rate_ml_to_litres_and_bundle` | `0,25; 28,00; 42,00` | `0,25; 28,00; 42,00` | `PASS` | 250 ml = 0,25 L. Cost per L = 7 / 0,25 = 28. Cost for 1,5 L = 28 Å— 1,5 = 42. |
| 13 | `dst_minutes_to_hours_speed` | `0,80; 90,00` | `0,80; 90` | `PASS` | 48 minutes = 0,8 hours. Speed = 72 / 0,8 = 90 km/h. |
| 22 | `dst_find_distance` | `210,00` | `210` | `PASS` | Distance = 70 Å— 3 = 210 km. |
| 8 | `dst_time_to_hours_and_minutes` | `3,83; 3; 50` | `3,83; 3; 50` | `PASS` | Time = 345 / 90 = 3,833... hours = 3 hours and 50 minutes. |
| 8 | `unit_rate_ml_to_litres_and_bundle` | `0,75; 36,00; 108,00` | `0,75; 36,00; 108,00` | `PASS` | 750 ml = 0,75 L. Cost per L = 27 / 0,75 = 36. Cost for 3 L = 36 Å— 3 = 108. |
| 24 | `dst_minutes_to_hours_speed` | `0,40; 110,00` | `0,40; 110` | `PASS` | 24 minutes = 0,4 hours. Speed = 44 / 0,4 = 110 km/h. |
| 41 | `dst_find_distance` | `300,00` | `300` | `PASS` | Distance = 100 Å— 3 = 300 km. |
| 15 | `dst_time_to_hours_and_minutes` | `6,75; 6; 45` | `6,75; 6; 45` | `PASS` | Time = 540 / 80 = 6,75 hours = 6 hours and 45 minutes. |
| 15 | `unit_rate_ml_to_litres_and_bundle` | `0,50; 30,00; 75,00` | `0,5; 30,00; 75,00` | `PASS` | 500 ml = 0,5 L. Cost per L = 15 / 0,5 = 30. Cost for 2,5 L = 30 Å— 2,5 = 75. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=1, seeds 24..28` | Duplicate prompt detected within a 5-seed window at KP=1: 'A car travels $21\\text{ km}$ in $18\\text{ minutes}$. (a) Convert $18\\text{ minutes}$ to hours. (b) Calculate t' | Expand parameter pool or add anti-repeat seed diversity for KP=1 in 'gr9_rat_002' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=2, seeds 23..27` | Duplicate prompt detected within a 5-seed window at KP=2: 'A train travels non-stop at an average speed of $72\\text{ km/h}$ over a distance of $180\\text{ km}$. (a) Calcu' | Expand parameter pool or add anti-repeat seed diversity for KP=2 in 'gr9_rat_002' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=3, seeds 7..11` | Duplicate prompt detected within a 5-seed window at KP=3: 'A $750\\text{ m}\\ell$ can of juice costs $\\text{R}27,00$. (a) Convert $750\\text{ m}\\ell$ to litres. (b) Determi' | Expand parameter pool or add anti-repeat seed diversity for KP=3 in 'gr9_rat_002' so no identical prompt repeats within 5 consecutive seeds. |
| **HIGH** | Seed & Width Auditor | `duplicate_prompt_streak` | `KP=4, seeds 34..38` | Duplicate prompt detected within a 5-seed window at KP=4: 'A $750\\text{ m}\\ell$ can of juice costs $\\text{R}33,00$. (a) Convert $750\\text{ m}\\ell$ to litres. (b) Determi' | Expand parameter pool or add anti-repeat seed diversity for KP=4 in 'gr9_rat_002' so no identical prompt repeats within 5 consecutive seeds. |
