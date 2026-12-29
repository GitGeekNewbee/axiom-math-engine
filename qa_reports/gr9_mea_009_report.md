# Axiom QA Swarm Report: `gr9_mea_009`

**Title:** Pythagoras in Composite 2D Figures and Measurement  
**Grade / CAPS Phase:** Grade 9 — Senior Phase (Grades 7–9)  
**Verdict:** `INSPECT`  
**Audited:** 2026-12-29 13:41  
**Runtime:** 30.43s

## Executive Scorecard

| Metric | Value |
| :--- | :--- |
| **Verdict** | **INSPECT** |
| Deterministic Pass (Agents 1 & 2) | `PASS` |
| Blind Solver Agreement (Agent 3) | `100.0%` (0/0) |
| Unique Answer Ratio (200 seeds) | `0.510` (H = 6.46 bits, max share = 3.5%) |
| EFAL Grade-Level Fit (Agent 4) | `appropriate` |
| CAPS Learning Gain Score (Agent 5) | `5 / 5` |
| Issue Counts (Crit / High / Med / Low) | `0` / `9` / `0` / `1` |

## Agent 1: Adversarial Grader (Deterministic)

- Valid SA Variants Tested: **64** (False Negatives: **0**)
- Echo / False-Positive Attacks Tested: **0** (False Positives: **0**)
- Spec Traps Verified: **4 / 4**

| Trap ID | Status | Task ID | Synthesized Input | Notes |
| :--- | :---: | :--- | :--- | :--- |
| `added_instead_of_subtracted_shorter_side` | `PASS` | `pyth_bridge_find_outer_leg` | `41,79` | Exact expected feedback triggered |
| `forgot_square_root` | `PASS` | `pyth_bridge_find_outer_hyp` | `625` | Exact expected feedback triggered |
| `forgot_to_halve_isosceles_base` | `PASS` | `pyth_isosceles_triangle_area` | `413,61` | Exact expected feedback triggered |
| `included_internal_edge_in_perimeter` | `PASS` | `pyth_composite_rect_tri_perimeter` | `66` | Exact expected feedback triggered |

## Agent 2: Seed & Diversity + Mobile Width Auditor (200 Seeds)

- Unique Answer Ratio: `0.510` | Shannon Entropy: `6.46` bits | Max Single-Answer Share: `3.5%`
- 5-Streak Duplicate Prompt Collisions: **0**
- Anti-Spoiler Collisions vs `lesson.md`: **94**
- Mastery Streak FSM Simulation: **PASS**
- Mobile KaTeX Width Overflows (> 95 chars): **0**

## Agent 3: Blind Solver (`gemini-3.5-flash-lite`, 0 Stripped Seeds)

| Seed | Task ID | Blind Solver Answer | Target Answer | Match | Notes |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `pyth_bridge_find_outer_hyp` | `VISUAL_REQUIRED` | `25` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 2 | `pyth_bridge_find_outer_leg` | `VISUAL_REQUIRED` | `36` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 1 | `pyth_composite_rect_tri_perimeter` | `VISUAL_REQUIRED` | `54` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 2 | `pyth_isosceles_triangle_area` | `VISUAL_REQUIRED` | `1080` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 1 | `pyth_shaded_cutout_surd_area` | `VISUAL_REQUIRED` | `141,29` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 2 | `pyth_composite_surd_perimeter` | `VISUAL_REQUIRED` | `55,04` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 1 | `pyth_context_ladder_shift` | `VISUAL_REQUIRED` | `2,18` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 2 | `pyth_context_field_shortcut_and_mast` | `VISUAL_REQUIRED` | `30` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 15 | `pyth_bridge_find_outer_hyp` | `VISUAL_REQUIRED` | `39` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 16 | `pyth_bridge_find_outer_leg` | `VISUAL_REQUIRED` | `10` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 15 | `pyth_composite_rect_tri_perimeter` | `VISUAL_REQUIRED` | `90` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |
| 16 | `pyth_isosceles_triangle_area` | `VISUAL_REQUIRED` | `540` | `VISUAL_REQUIRED` | Skipped text-only blind solve: item requires diagram_spec visual. |

## Agent 4: Grade-Adaptive EFAL Learner Persona (Grade 9)

- Grade-Level Fit: `appropriate`
- Flags Raised: **0** (Jargon: 0, Clarity: 0, Cognitive Leaps: 0)

## Agent 5: Grade-Adaptive CAPS & Direct Instruction Examiner (Grade 9)

- Learning Gain Score: **5 / 5**
- Flags Raised: **1** (CAPS Notation: 1, Depth & Scaffolding: 0, Distractors & Solutions: 0)

## Prioritized Findings

| Severity | Agent | Category | Location | Summary | Fix Instruction |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `pyth_bridge_find_outer_hyp (KP=1, seed=1) vs ## Worked Example 4: Shaded Cut-Out With Unrounded Surd Intermediate` | Generated prompt expression 'EF=9\text{cm}' collides with worked example expression in lesson.md (## Worked Example 4: Shaded Cut-Out With Unrounded Surd Intermediate). | Add a parameter constraint in 'gr9_mea_009' (pyth_bridge_find_outer_hyp) to exclude the worked example expression 'EF=9\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `pyth_bridge_find_outer_hyp (KP=1, seed=7) vs ## Worked Example 1: Back-to-Back Right-Angled Triangles` | Generated prompt expression '\angleQ=90^\circ' collides with worked example expression in lesson.md (## Worked Example 1: Back-to-Back Right-Angled Triangles). | Add a parameter constraint in 'gr9_mea_009' (pyth_bridge_find_outer_hyp) to exclude the worked example expression '\angleQ=90^\circ' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `pyth_bridge_find_outer_hyp (KP=1, seed=7) vs ## Worked Example 1: Back-to-Back Right-Angled Triangles` | Generated prompt expression '\angleR=90^\circ' collides with worked example expression in lesson.md (## Worked Example 1: Back-to-Back Right-Angled Triangles). | Add a parameter constraint in 'gr9_mea_009' (pyth_bridge_find_outer_hyp) to exclude the worked example expression '\angleR=90^\circ' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `pyth_composite_rect_tri_perimeter (KP=2, seed=39) vs ## Worked Example 2: Composite Perimeter Without Internal Seam` | Generated prompt expression 'PT=8\text{cm}' collides with worked example expression in lesson.md (## Worked Example 2: Composite Perimeter Without Internal Seam). | Add a parameter constraint in 'gr9_mea_009' (pyth_composite_rect_tri_perimeter) to exclude the worked example expression 'PT=8\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `pyth_composite_rect_tri_perimeter (KP=2, seed=39) vs ## Worked Example 2: Composite Perimeter Without Internal Seam` | Generated prompt expression 'QU=6\text{cm}' collides with worked example expression in lesson.md (## Worked Example 2: Composite Perimeter Without Internal Seam). | Add a parameter constraint in 'gr9_mea_009' (pyth_composite_rect_tri_perimeter) to exclude the worked example expression 'QU=6\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `pyth_composite_surd_perimeter (KP=3, seed=24) vs ## Worked Example 2: Composite Perimeter Without Internal Seam` | Generated prompt expression 'PT=8\text{cm}' collides with worked example expression in lesson.md (## Worked Example 2: Composite Perimeter Without Internal Seam). | Add a parameter constraint in 'gr9_mea_009' (pyth_composite_surd_perimeter) to exclude the worked example expression 'PT=8\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `pyth_composite_surd_perimeter (KP=3, seed=44) vs ## Worked Example 2: Composite Perimeter Without Internal Seam` | Generated prompt expression 'QU=6\text{cm}' collides with worked example expression in lesson.md (## Worked Example 2: Composite Perimeter Without Internal Seam). | Add a parameter constraint in 'gr9_mea_009' (pyth_composite_surd_perimeter) to exclude the worked example expression 'QU=6\text{cm}' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `pyth_isosceles_triangle_area (KP=2, seed=2) vs ## Worked Example 3: Isosceles Triangle Altitude and Area` | Generated prompt expression '\text{cm}^2' collides with worked example expression in lesson.md (## Worked Example 3: Isosceles Triangle Altitude and Area). | Add a parameter constraint in 'gr9_mea_009' (pyth_isosceles_triangle_area) to exclude the worked example expression '\text{cm}^2' from lesson.md. |
| **HIGH** | Seed & Width Auditor | `anti_spoiler_collision` | `pyth_shaded_cutout_surd_area (KP=3, seed=1) vs ## Worked Example 3: Isosceles Triangle Altitude and Area` | Generated prompt expression '\text{cm}^2' collides with worked example expression in lesson.md (## Worked Example 3: Isosceles Triangle Altitude and Area). | Add a parameter constraint in 'gr9_mea_009' (pyth_shaded_cutout_surd_area) to exclude the worked example expression '\text{cm}^2' from lesson.md. |
| **LOW** | CAPS Examiner | `caps_notation` | `lesson.md Key Vocabulary` | Key Vocabulary defines Composite 2D Figure using informal phrasing rather than strict CAPS spatial terminology. | Ensure terminology aligns strictly with South African CAPS Senior Phase mathematics terminology. |
