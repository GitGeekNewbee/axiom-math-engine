# Layer 1 Verification Audit Report

## Audit Summary

- **Total Nodes Scanned:** 43
- **Nodes Passed (Zero Findings):** 23
- **Nodes Flagged:** 20
- **Seeds Sampled per Tier:** 50 (200 per node across KP1–KP4)
- **Unique Flagged (Node, Tier, Guard) Rows:** 28

## Guard Breakdown

| Guard | Flagged Nodes | Flagged Node-Tier Rows |
| --- | ---: | ---: |
| `prompt_skeleton_diversity` | 20 | 28 |

## Flagged Nodes Summary

| Node | Tier | Guard | Occurrences | Concrete Example / Metric |
| --- | --- | --- | ---: | --- |
| `gr9_alg_001` | KP3 | `prompt_skeleton_diversity` | 1 | unique=1, top_share=100.0% (50/50) |
| `gr9_alg_002` | KP3 | `prompt_skeleton_diversity` | 1 | unique=1, top_share=100.0% (50/50) |
| `gr9_alg_004` | KP3 | `prompt_skeleton_diversity` | 1 | unique=1, top_share=100.0% (50/50) |
| `gr9_alg_005` | KP3 | `prompt_skeleton_diversity` | 1 | unique=1, top_share=100.0% (50/50) |
| `gr9_alg_006` | KP3 | `prompt_skeleton_diversity` | 1 | unique=1, top_share=100.0% (50/50) |
| `gr9_alg_007` | KP3 | `prompt_skeleton_diversity` | 1 | unique=1, top_share=100.0% (50/50) |
| `gr9_alg_009` | KP3 | `prompt_skeleton_diversity` | 1 | unique=1, top_share=100.0% (50/50) |
| `gr9_alg_010` | KP3 | `prompt_skeleton_diversity` | 1 | unique=1, top_share=100.0% (50/50) |
| `gr9_alg_013` | KP3 | `prompt_skeleton_diversity` | 1 | unique=1, top_share=100.0% (50/50) |
| `gr9_fin_001` | KP3 | `prompt_skeleton_diversity` | 1 | unique=1, top_share=100.0% (50/50) |
| `gr9_fin_002` | KP3 | `prompt_skeleton_diversity` | 1 | unique=1, top_share=100.0% (50/50) |
| `gr9_fin_003` | KP1 | `prompt_skeleton_diversity` | 1 | unique=1, top_share=100.0% (50/50) |
| `gr9_fin_003` | KP2 | `prompt_skeleton_diversity` | 1 | unique=1, top_share=100.0% (50/50) |
| `gr9_fin_003` | KP3 | `prompt_skeleton_diversity` | 1 | unique=1, top_share=100.0% (50/50) |
| `gr9_fin_005` | KP3 | `prompt_skeleton_diversity` | 1 | unique=1, top_share=100.0% (50/50) |
| `gr9_fin_006` | KP1 | `prompt_skeleton_diversity` | 1 | unique=1, top_share=100.0% (50/50) |
| `gr9_fin_006` | KP2 | `prompt_skeleton_diversity` | 1 | unique=1, top_share=100.0% (50/50) |
| `gr9_fin_006` | KP3 | `prompt_skeleton_diversity` | 1 | unique=1, top_share=100.0% (50/50) |
| `gr9_fnc_002` | KP1 | `prompt_skeleton_diversity` | 1 | unique=3, top_share=86.0% (43/50) |
| `gr9_num_002` | KP1 | `prompt_skeleton_diversity` | 1 | unique=1, top_share=100.0% (50/50) |
| `gr9_num_002` | KP2 | `prompt_skeleton_diversity` | 1 | unique=1, top_share=100.0% (50/50) |
| `gr9_pat_002` | KP3 | `prompt_skeleton_diversity` | 1 | unique=2, top_share=94.0% (47/50) |
| `gr9_rat_002` | KP2 | `prompt_skeleton_diversity` | 1 | unique=1, top_share=100.0% (50/50) |
| `gr9_rat_002` | KP3 | `prompt_skeleton_diversity` | 1 | unique=1, top_share=100.0% (50/50) |
| `gr9_rat_003` | KP1 | `prompt_skeleton_diversity` | 1 | unique=1, top_share=100.0% (50/50) |
| `gr9_rat_003` | KP3 | `prompt_skeleton_diversity` | 1 | unique=1, top_share=100.0% (50/50) |
| `gr9_rat_004` | KP2 | `prompt_skeleton_diversity` | 1 | unique=1, top_share=100.0% (50/50) |
| `gr9_rat_004` | KP3 | `prompt_skeleton_diversity` | 1 | unique=1, top_share=100.0% (50/50) |

## Clean Nodes Passing All Gates

- `gr9_alg_003`
- `gr9_alg_008`
- `gr9_alg_011`
- `gr9_alg_012`
- `gr9_equ_001`
- `gr9_equ_002`
- `gr9_equ_003`
- `gr9_equ_004`
- `gr9_equ_005`
- `gr9_exp_001`
- `gr9_exp_002`
- `gr9_exp_003`
- `gr9_exp_004`
- `gr9_fin_004`
- `gr9_fnc_001`
- `gr9_int_001`
- `gr9_int_002`
- `gr9_num_001`
- `gr9_num_003`
- `gr9_num_004`
- `gr9_pat_001`
- `gr9_pat_003`
- `gr9_rat_001`
