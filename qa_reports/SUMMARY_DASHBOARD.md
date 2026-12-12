# Axiom QA Swarm — Master Triage Dashboard

**Audited Nodes:** 5  
**Model:** `gemini-3.5-flash-lite`  
**Generated:** 2026-12-11 16:50:38  
**Triage Summary:** `SHIP`: **0** | `INSPECT`: **4** | `BLOCK`: **1**

## Triage Table

| Node ID | Grade | Verdict | Det. Pass | Blind Solver | Unique Ratio | Crit | High | Med | Low | Learning Gain | Grade Fit | Report |
| :--- | :---: | :---: | :---: | :---: | :---: | ---: | ---: | ---: | ---: | :---: | :---: | :--- |
| `gr9_fnc_001` | 9 | **INSPECT** | PASS | 100.0% | 0.595 | 0 | 3 | 4 | 0 | 5/5 | `appropriate` | [gr9_fnc_001_report.md](gr9_fnc_001_report.md) |
| `gr9_fnc_002` | 9 | **INSPECT** | PASS | 100.0% | 0.485 | 0 | 3 | 3 | 0 | 5/5 | `appropriate` | [gr9_fnc_002_report.md](gr9_fnc_002_report.md) |
| `gr9_pat_001` | 9 | **INSPECT** | PASS | 100.0% | 0.405 | 0 | 7 | 9 | 0 | 5/5 | `appropriate` | [gr9_pat_001_report.md](gr9_pat_001_report.md) |
| `gr9_pat_002` | 9 | **INSPECT** | PASS | 100.0% | 0.845 | 0 | 6 | 6 | 0 | 5/5 | `appropriate` | [gr9_pat_002_report.md](gr9_pat_002_report.md) |
| `gr9_pat_003` | 9 | **BLOCK** | PASS | 91.7% | 0.375 | 1 | 10 | 10 | 0 | 5/5 | `appropriate` | [gr9_pat_003_report.md](gr9_pat_003_report.md) |

## Blocking Issues (`BLOCK`)

### `gr9_pat_003` — Geometric and Non-Linear Patterns (Det: `PASS`, Blind Solver: `91.7%`, Critical: `1`)
- **[CRITICAL | Blind Solver | `blind_solver_mismatch`]** `figure_table_find_figure_number (KP=2, seed=16)`: Blind Solver computed '30' vs target ['29'] (VALUE_MISMATCH: Expression is not mathematically equivalent to the solution.). Prompt: 'A visual pattern follows the table below:\n\n| Figure ($n$) | $1$ | $2$ | $3$ | $4$ |\n| :--- | :---: | :---: | :---: | :---: |\n| Beads ($T_n$) | $9$ | $15$ | $21$ | $27$ |\n\nWhich figure number ($n$) has $177$ beads?'. Reasoning: T_n = 6n + 3 = 177 -> 6n = 174 -> n = 30.  
  *Fix:* Audit the prompt wording, target_answer formula, or grading acceptance for 'figure_table_find_figure_number' (seed=16) to resolve the discrepancy between independent answer '30' and target ['29'].
