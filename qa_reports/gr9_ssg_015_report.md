# Axiom QA Swarm Report: `gr9_ssg_015`

**Title:** Proving and Applying Similar Triangles (Nested, Bowtie, Flipped and Indirect Measurement)  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `BLOCK`  
**Audited:** 2026-12-18 17:32  
**Runtime:** 296.71s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **BLOCK** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `41.7%` (5/12) |
| Unique Answer Ratio (200 seeds) | `0.440` (H = 6.11 bits, max share = 4.5%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `7` / `0` / `0` / `0` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **120** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **0** (False Positives: **0**)
- Spec Traps Verified: **6 / 6**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `nested_split_segment_ratio_trap` | `PASS` | `nested_find_base_full_side_sr` | `10,5` | Exact expected feedback triggered |
| `nested_forgot_subtract_top_segment` | `PASS` | `nested_find_subsegment_sr` | `9` | Exact expected feedback triggered |
| `bowtie_crossed_transversal_trap` | `PASS` | `bowtie_unknown_side_sr` | `20` | Exact expected feedback triggered |
| `flipped_parallel_mismatch_trap` | `PASS` | `flipped_unknown_side_sr` | `7` | Exact expected feedback triggered |
| `indirect_height_shadow_swap_trap` | `PASS` | `indirect_measurement_shadow_sr` | `15` | Exact expected feedback triggered |
| `capstone_forgot_similarity_scale_trap` | `PASS` | `similarity_pythagoras_capstone_sr` | `13` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.440` | Shannon Entropy: `6.11` bits | Max Single-Answer Share: `4.5%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **0**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 12 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `nested_parallel_proof_sr` | `∠AFG = ∠ACD \| corr. ∠s; FG // CD ∠AGF = ∠ADC \| corr. ∠s; FG // CD ∠A = ∠A \| Common ∠ △AFG \|\|\| △ACD \| ∠∠∠` | `[{"row_id": "r1", "statement": "$\\angle A = \\angle A$", "reason": "Common ∠"}, {"row_id": "r2", "statement": "$\\angle AFG = \\angle ACD$", "reason": "corr. ∠s; FG // CD"}, {"row_id": "r3", "statement": "$\\angle AGF = \\angle ADC$", "reason": "corr. ∠s; FG // CD"}, {"row_id": "r4", "statement": "$\\triangle AFG \\mid\\mid\\mid \\triangle ACD$", "reason": "∠∠∠"}]` | `PASS` | Nested triangle proof using corresponding angles and common angle. |
| 2 | `bowtie_parallel_proof_sr` | `∠D = ∠H \| alt. ∠s; DE // GH ∠E = ∠G \| alt. ∠s; DE // GH ∠DFE = ∠GFH \| vert. opp. ∠s △DEF \|\|\| △HGF \| ∠∠∠` | `[{"row_id": "r1", "statement": "$\\angle DFE = \\angle HFG$", "reason": "vert. opp. ∠s"}, {"row_id": "r2", "statement": "$\\angle D = \\angle H$", "reason": "alt. ∠s; DE // GH"}, {"row_id": "r3", "statement": "$\\angle E = \\angle G$", "reason": "alt. ∠s; DE // GH"}, {"row_id": "r4", "statement": "$\\triangle DEF \\mid\\mid\\mid \\triangle HGF$", "reason": "∠∠∠"}]` | `PASS` | Bowtie triangle proof using alternate interior and vertically opposite angles. |
| 3 | `flipped_common_angle_proof_sr` | `∠FGH = ∠FNL \| Given ∠F = ∠F \| Common ∠ ∠FHG = ∠FLN \| 3rd ∠ of △ △FGH \|\|\| △FNL \| ∠∠∠` | `[{"row_id": "r1", "statement": "$\\angle F = \\angle F$", "reason": "Common ∠"}, {"row_id": "r2", "statement": "$\\angle FGH = \\angle FNL$", "reason": "Given"}, {"row_id": "r3", "statement": "$\\angle FHG = \\angle FLN$", "reason": "3rd ∠ of △"}, {"row_id": "r4", "statement": "$\\triangle FGH \\mid\\mid\\mid \\triangle FNL$", "reason": "∠∠∠"}]` | `PASS` | Flipped triangle proof using given angle, common angle, and third angle. |
| 1 | `nested_find_base_full_side_sr` | `19.25 \| sides in prop.` | `19,5 \| \|\|\| △s` | `FAIL` | VALUE_MISMATCH: Both your statement and your geometric reason are incorrect. Check the diagram markings and match the SA CAPS rule to your c |
| 2 | `nested_find_subsegment_sr` | `6 \| sides in prop.` | `6 \| \|\|\| △s` | `FAIL` | REASON_MISMATCH: Your statement is correct, but your geometric reason does not match this step. Check the diagram markings and choose the ri |
| 1 | `bowtie_unknown_side_sr` | `5 \| sides in prop.` | `5 \| \|\|\| △s` | `FAIL` | REASON_MISMATCH: Your statement is correct, but your geometric reason does not match this step. Check the diagram markings and choose the ri |
| 2 | `flipped_unknown_side_sr` | `28 \| sides in prop.` | `28 \| \|\|\| △s` | `FAIL` | REASON_MISMATCH: Your statement is correct, but your geometric reason does not match this step. Check the diagram markings and choose the ri |
| 1 | `indirect_measurement_shadow_sr` | `9.6 \| sides in prop.` | `9,6 \| \|\|\| △s` | `FAIL` | REASON_MISMATCH: Your statement is correct, but your geometric reason does not match this step. Check the diagram markings and choose the ri |
| 2 | `indirect_measurement_river_bowtie_sr` | `25 \| sides in prop.` | `25 \| \|\|\| △s` | `FAIL` | REASON_MISMATCH: Your statement is correct, but your geometric reason does not match this step. Check the diagram markings and choose the ri |
| 3 | `similarity_pythagoras_capstone_sr` | `52 \| Pythagoras` | `52 \| \|\|\| △s` | `PASS` | First find hypotenuse of GHJ: JZ = sqrt(5^2 + 12^2) = 13. Then NZ using similarity ratio 20/5 = 4, so NZ = 13 * 4 = 52. |
| 22 | `nested_parallel_proof_sr` | `∠FLN = ∠FGH \| corr. ∠s; LN // GH ∠FNL = ∠FHG \| corr. ∠s; LN // GH ∠F = ∠F \| Common ∠ △FLN \|\|\| △FGH \| ∠∠∠` | `[{"row_id": "r1", "statement": "$\\angle F = \\angle F$", "reason": "Common ∠"}, {"row_id": "r2", "statement": "$\\angle FLN = \\angle FGH$", "reason": "corr. ∠s; LN // GH"}, {"row_id": "r3", "statement": "$\\angle FNL = \\angle FHG$", "reason": "corr. ∠s; LN // GH"}, {"row_id": "r4", "statement": "$\\triangle FLN \\mid\\mid\\mid \\triangle FGH$", "reason": "∠∠∠"}]` | `PASS` | Nested parallel proof using corresponding angles and common angle. |
| 23 | `bowtie_parallel_proof_sr` | `∠A = ∠G \| alt. ∠s; AC // FG ∠C = ∠F \| alt. ∠s; AC // FG ∠ADC = ∠GFD \| vert. opp. ∠s △ACD \|\|\| △GFD \| ∠∠∠` | `[{"row_id": "r1", "statement": "$\\angle ADC = \\angle GDF$", "reason": "vert. opp. ∠s"}, {"row_id": "r2", "statement": "$\\angle A = \\angle G$", "reason": "alt. ∠s; AC // FG"}, {"row_id": "r3", "statement": "$\\angle C = \\angle F$", "reason": "alt. ∠s; AC // FG"}, {"row_id": "r4", "statement": "$\\triangle ACD \\mid\\mid\\mid \\triangle GFD$", "reason": "∠∠∠"}]` | `FAIL` | STATEMENT_MISMATCH: Row 3: Your geometric reason is correct, but your statement is incorrect. Recalculate using that geometric property. \|  |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **0** (CAPS Notation: 0, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `bowtie_parallel_proof_sr (KP=1, seed=23)` | Blind Solver computed '∠A = ∠G \| alt. ∠s; AC // FG\n∠C = ∠F \| alt. ∠s; AC // FG\n∠ADC = ∠GFD \| vert. opp. ∠s\n△ACD \|\|\| △GFD \| ∠∠∠' vs target ['[{"row_id": "r1", "statement": "$\\\\angle ADC = \\\\angle GDF$", "reason": "vert. opp. ∠s"}, {"row_id": "r2", "statement": "$\\\\angle A = \\\\angle G$", "reason": "alt. ∠s; AC // FG"}, {"row_id": "r3", "statement": "$\\\\angle C = \\\\angle F$", "reason": "alt. ∠s; AC // FG"}, {"row_id": "r4", "statement": "$\\\\triangle ACD \\\\mid\\\\mid\\\\mid \\\\triangle GFD$", "reason": "∠∠∠"}]'] (STATEMENT_MISMATCH: Row 3: Your geometric reason is correct, but your statement is incorrect. Recalculate using that geometric property.). Prompt: 'In the diagram, straight lines $AG$ and $CF$ crossing at $D$ with $AC \\parallel FG$. Complete the formal SA CAPS proof that $\\triangle ACD \\mid\\mid\\mid \\triangle GFD$.'. Reasoning: Bowtie parallel proof using alternate angles and vertically opposite angles. | Audit the prompt wording, target_answer formula, or grading acceptance for 'bowtie_parallel_proof_sr' (seed=23) to resolve the discrepancy between independent answer '∠A = ∠G \| alt. ∠s; AC // FG\n∠C = ∠F \| alt. ∠s; AC // FG\n∠ADC = ∠GFD \| vert. opp. ∠s\n△ACD \|\|\| △GFD \| ∠∠∠' and target ['[{"row_id": "r1", "statement": "$\\\\angle ADC = \\\\angle GDF$", "reason": "vert. opp. ∠s"}, {"row_id": "r2", "statement": "$\\\\angle A = \\\\angle G$", "reason": "alt. ∠s; AC // FG"}, {"row_id": "r3", "statement": "$\\\\angle C = \\\\angle F$", "reason": "alt. ∠s; AC // FG"}, {"row_id": "r4", "statement": "$\\\\triangle ACD \\\\mid\\\\mid\\\\mid \\\\triangle GFD$", "reason": "∠∠∠"}]']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `bowtie_unknown_side_sr (KP=3, seed=1)` | Blind Solver computed '5 \| sides in prop.' vs target ['5 \| \|\|\| △s'] (REASON_MISMATCH: Your statement is correct, but your geometric reason does not match this step. Check the diagram markings and choose the right SA CAPS reason.). Prompt: 'In the bowtie diagram, straight lines $CK$ and $DJ$ cross at $E$ with $CD \\parallel JK$. Given $CE = 12\\text{ cm}$, $DE = 6\\text{ cm}$, and $KE = 10\\text{ cm}$, calculate $a = JE$ (in cm) and select the SA CAPS reason.'. Reasoning: Calculated JE using CD \|\| JKbowtie similarity: JE / DE = KE / CE -> JE / 6 = 10 / 12 -> JE = 5. | Audit the prompt wording, target_answer formula, or grading acceptance for 'bowtie_unknown_side_sr' (seed=1) to resolve the discrepancy between independent answer '5 \| sides in prop.' and target ['5 \| \|\|\| △s']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `flipped_unknown_side_sr (KP=3, seed=2)` | Blind Solver computed '28 \| sides in prop.' vs target ['28 \| \|\|\| △s'] (REASON_MISMATCH: Your statement is correct, but your geometric reason does not match this step. Check the diagram markings and choose the right SA CAPS reason.). Prompt: 'In $\\triangle ABC$, $D$ lies on $AB$ and $E$ lies on $AC$ with $\\angle ABC = \\angle AED$ (not parallel), so $\\triangle ABC \\mid\\mid\\mid \\triangle AED$. Given $AD = 8\\text{ cm}$, $DB = 6\\text{ cm}$, and $AE = 4\\text{ cm}$, calculate the full length $x = AC$ (in cm) and select the SA CAPS reason.'. Reasoning: Calculated AC using similarity AC / AB = AE / AD -> AC / (8 + 6) = 4 / 8 -> AC / 14 = 1/2 -> AC = 28. | Audit the prompt wording, target_answer formula, or grading acceptance for 'flipped_unknown_side_sr' (seed=2) to resolve the discrepancy between independent answer '28 \| sides in prop.' and target ['28 \| \|\|\| △s']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `indirect_measurement_river_bowtie_sr (KP=4, seed=2)` | Blind Solver computed '25 \| sides in prop.' vs target ['25 \| \|\|\| △s'] (REASON_MISMATCH: Your statement is correct, but your geometric reason does not match this step. Check the diagram markings and choose the right SA CAPS reason.). Prompt: 'To measure river width $AB = w\\text{ m}$, surveyors stake right-angled triangles $\\triangle ABD \\mid\\mid\\mid \\triangle HGD$ with $\\angle B = \\angle G = 90^\\circ$ meeting at $D$. Given $BD = 20\\text{ m}$, $GD = 12\\text{ m}$, and $GH = 15\\text{ m}$, calculate $w$ (in m) and select the SA CAPS reason.'. Reasoning: Calculated AB (w) using triangle similarity: w / GH = BD / GD -> w / 15 = 20 / 12 -> w = 25. | Audit the prompt wording, target_answer formula, or grading acceptance for 'indirect_measurement_river_bowtie_sr' (seed=2) to resolve the discrepancy between independent answer '25 \| sides in prop.' and target ['25 \| \|\|\| △s']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `indirect_measurement_shadow_sr (KP=4, seed=1)` | Blind Solver computed '9.6 \| sides in prop.' vs target ['9,6 \| \|\|\| △s'] (REASON_MISMATCH: Your statement is correct, but your geometric reason does not match this step. Check the diagram markings and choose the right SA CAPS reason.). Prompt: 'At the same time of day on flat ground, a $2{,}4\\text{ m}$ learner casts a $3\\text{ m}$ shadow while a nearby school flagpole casts a $12\\text{ m}$ shadow ($\\triangle GHJ \\mid\\mid\\mid \\triangle VWX$). Calculate the height $y$ (in m) of the school flagpole and select the SA CAPS reason.'. Reasoning: Calculated pole height y using shadow similarity: y / 12 = 2.4 / 3 -> y = 12 * 2.4 / 3 = 9.6. | Audit the prompt wording, target_answer formula, or grading acceptance for 'indirect_measurement_shadow_sr' (seed=1) to resolve the discrepancy between independent answer '9.6 \| sides in prop.' and target ['9,6 \| \|\|\| △s']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `nested_find_base_full_side_sr (KP=2, seed=1)` | Blind Solver computed '19.25 \| sides in prop.' vs target ['19,5 \| \|\|\| △s'] (VALUE_MISMATCH: Both your statement and your geometric reason are incorrect. Check the diagram markings and match the SA CAPS rule to your calculation.). Prompt: 'In $\\triangle GKL$, $NW \\parallel KL$ with $GN = 6\\text{ cm}$, $NK = 7\\text{ cm}$, and $NW = 9\\text{ cm}$. Calculate $a = KL$ (in cm) and select the SA CAPS reason.'. Reasoning: Calculated KL using proportional sides from similar nested triangles: KL = NW * (GN + NK) / GN = 9 * 13 / 6 = 19.25. | Audit the prompt wording, target_answer formula, or grading acceptance for 'nested_find_base_full_side_sr' (seed=1) to resolve the discrepancy between independent answer '19.25 \| sides in prop.' and target ['19,5 \| \|\|\| △s']. |
| **CRITICAL** | Blind Solver | `blind_solver_mismatch` | `nested_find_subsegment_sr (KP=2, seed=2)` | Blind Solver computed '6 \| sides in prop.' vs target ['6 \| \|\|\| △s'] (REASON_MISMATCH: Your statement is correct, but your geometric reason does not match this step. Check the diagram markings and choose the right SA CAPS reason.). Prompt: 'In $\\triangle HJK$, $NV \\parallel JK$ with $HN = 3\\text{ cm}$, $NV = 9\\text{ cm}$, and $JK = 27\\text{ cm}$. Calculate the lower segment $x = NJ$ (in cm) and select the SA CAPS reason.'. Reasoning: Calculated NJ using similar triangles proportion: JK / NV = HJ / HN -> 27 / 9 = (3 + x) / 3 -> 3 = (3 + x) / 3 -> x = 6. | Audit the prompt wording, target_answer formula, or grading acceptance for 'nested_find_subsegment_sr' (seed=2) to resolve the discrepancy between independent answer '6 \| sides in prop.' and target ['6 \| \|\|\| △s']. |
