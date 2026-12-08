# Axiom QA Swarm — Wave 4A Close-Out Triage Dashboard

**Wave Scope:** Wave 4A — Grade 9 Algebraic Equations (`gr9_equ_001`–`gr9_equ_005`)  
**Audited Nodes:** 5  
**QA Swarm LLM Model Executed:** `gemini-3.5-flash-lite` (fallback model on `2026-12-08`; **no** `gemini-3.6-flash` or `gemini-3.8-flash` Wave 4A run has been executed on disk)  
**Deterministic Verification Status:** `5 / 5` `PASS` (`validate_blueprint.py`, `lint_blueprint.py`, 200-seed `verify_node.py`, and Swarm Agents 1–2)  
**Raw `gemini-3.5-flash-lite` Swarm Summary:** `SHIP`: **2** (`gr9_equ_004`, `gr9_equ_005`) | `INSPECT`: **0** | `BLOCK`: **3** (`gr9_equ_001`, `gr9_equ_002`, `gr9_equ_003` — all 6 flags verified by SymPy as `flash-lite` solver errors)  
**Post-SymPy-Audit Release Status:** `SHIP`: **5** | `INSPECT`: **0** | `BLOCK`: **0**  
**Synced:** `2026-12-08` *(Earlier single-node Wave 3C `gemini-3.8-flash` run for `gr9_alg_002` from `2026-12-05` remains archived in [gr9_alg_002_report.md](gr9_alg_002_report.md).)*

## Deterministic Verification Gates (Verified on Disk)

| Gate | Command / Scope | Execution Mode | Result | Verified Details |
| :--- | :--- | :---: | :---: | :--- |
| Blueprint Schema Validation | `scripts\validate_blueprint.py gr9_equ_001..005` | Deterministic | **PASS** | `5/5` nodes passed (`0` errors, `0` warnings) |
| Full Curriculum Linter | `scripts\lint_blueprint.py blueprints` | Deterministic | **PASS** | `43/43` compiled blueprints passed (`Total issues: 0`) |
| 200-Seed Node & Layer 1 Audit | `scripts\verify_node.py gr9_equ_001..005 --seeds 200` | Deterministic | **PASS** | `5/5` nodes passed across `800` seeds per node (KP1–KP4), `0` flagged |
| Swarm Agents 1 & 2 (Grader, Traps, Diversity, Width) | `qa_reports/gr9_equ_001_report.md`–`gr9_equ_005_report.md` | Deterministic | **PASS** | `5/5` nodes passed (`0` false negatives, `0` false positives, `15/15` traps triggered, `0` 5-streak duplicates, `0` anti-spoiler collisions, `0` mobile KaTeX overflows `> 95` chars) |

## Wave 4A QA Swarm Triage Table

| Node ID | Grade | Swarm Model | Raw Swarm Verdict | Post-SymPy Status | Det. Pass | Blind Solver (`flash-lite`) | Unique Ratio | Crit / High / Med / Low | Learning Gain | Grade Fit | Report |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `gr9_equ_001` | 9 | `gemini-3.5-flash-lite` | `BLOCK` | **SHIP (SymPy-Verified)** | `PASS` | `83,3%` (`10/12`) | `0,710` (`H = 7,03` bits, max `1,5%`) | `2 / 0 / 0 / 0` | `5/5` | `appropriate` | [gr9_equ_001_report.md](gr9_equ_001_report.md) |
| `gr9_equ_002` | 9 | `gemini-3.5-flash-lite` | `BLOCK` | **SHIP (SymPy-Verified)** | `PASS` | `91,7%` (`11/12`) | `0,715` (`H = 7,03` bits, max `1,5%`) | `1 / 0 / 0 / 0` | `5/5` | `appropriate` | [gr9_equ_002_report.md](gr9_equ_002_report.md) |
| `gr9_equ_003` | 9 | `gemini-3.5-flash-lite` | `BLOCK` | **SHIP (SymPy-Verified)** | `PASS` | `75,0%` (`9/12`) | `0,430` (`H = 5,95` bits, max `6,3%`) | `3 / 0 / 0 / 0` | `5/5` | `appropriate` | [gr9_equ_003_report.md](gr9_equ_003_report.md) |
| `gr9_equ_004` | 9 | `gemini-3.5-flash-lite` | **SHIP** | **SHIP** | `PASS` | `100,0%` (`12/12`) | `0,505` (`H = 6,31` bits, max `3,5%`) | `0 / 0 / 0 / 0` | `5/5` | `appropriate` | [gr9_equ_004_report.md](gr9_equ_004_report.md) |
| `gr9_equ_005` | 9 | `gemini-3.5-flash-lite` | **SHIP** | **SHIP** | `PASS` | `100,0%` (`12/12`) | `0,520` (`H = 6,56` bits, max `2,0%`) | `0 / 0 / 0 / 0` | `5/5` | `appropriate` | [gr9_equ_005_report.md](gr9_equ_005_report.md) |

*Note on Agent 4 (EFAL Learner Persona) and Agent 5 (CAPS & Direct Instruction Examiner):* All `5/5` Wave 4A nodes scored `appropriate` grade-level fit and `5/5` CAPS Learning Gain with `0` High, `0` Medium, and `0` Low findings under `gemini-3.5-flash-lite`.

## SymPy-Verified Blind Solver Audit

Per the `gemini-3.5-flash-lite` fallback triage rule in `BUILD_PLAYBOOK.md`, all six `CRITICAL` `blind_solver_mismatch` flags raised across `gr9_equ_001`–`gr9_equ_003` were independently verified against deterministic SymPy solutions. Every flag was confirmed to be a `gemini-3.5-flash-lite` arithmetic, rounding, or MCQ-formatting error; all six generator prompts and canonical targets are mathematically exact (`60/60` exact targets across all sampled seeds).

| Node ID | Location (`Task`, `KP`, `Seed`) | Equation Prompted | `gemini-3.5-flash-lite` Output | SymPy-Verified Target | Audit Determination |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `gr9_equ_001` | `solve_linear_negative_bracket` (KP3, seed `8`) | $16 - 2(3x + 4) = 3(x - 3)$ | `16 - 6x - 8 = 3x - 3; -9x = -11; x = 11/9` | `x = 17/9` | **False Positive (`flash-lite` error):** Mis-expanded $3(x - 3)$ as $3x - 3$ instead of $3x - 9$. SymPy confirms $x = \dfrac{17}{9}$. |
| `gr9_equ_001` | `solve_linear_nested_brackets` (KP4, seed `15`) | $2[2 - 2(x + 3)] = 5x$ | `2[2 - 2x - 6] = 5x; 2[-2 - 2x] = 5x; -4 - 4x = 5x; x = -4/9` | `x = -8/9` | **False Positive (`flash-lite` error):** Computed $2 - 6 = -2$ instead of $-4$ in Step 2. SymPy confirms $x = -\dfrac{8}{9}$. |
| `gr9_equ_002` | `solve_frac_three_terms_mixed` (KP4, seed `15`) | $\dfrac{2x - 2}{4} - \dfrac{2x - 1}{3} = 1 + \dfrac{x}{12}$ | `3(2x - 2) - 4(2x - 1) = 12 + x; 6x - 6 - 8x + 4 = 12 + x; x = -4.666` | `x = -14/3` | **False Positive (`flash-lite` truncation):** Reasoning stated $x = -\dfrac{14}{3}$, then submitted truncated decimal `-4.666`. SymPy confirms $x = -\dfrac{14}{3}$. |
| `gr9_equ_003` | `solve_var_denom_monomial_lcd` (KP1, seed `2`) | $\dfrac{7}{2x} + \dfrac{2}{x} = \dfrac{11}{4}$ | `14 + 16 = 11x; 11x = 30; x = 30/11` | `x = 2` | **False Positive (`flash-lite` error):** Multiplied $\dfrac{2}{x}$ by $4x$ as $16$ instead of $8$. SymPy confirms $x = 2$. |
| `gr9_equ_003` | `solve_var_denom_extraneous_mcq` (KP4, seed `1`) | $\dfrac{3}{x - 7} + \dfrac{x}{x - 7} = \dfrac{10}{x - 7}$ | `C` | `No Solution` | **False Positive (`flash-lite` MCQ format):** Reasoning identified extraneous root $x = 7$ (`No Solution`), then returned option letter `'C'` instead of the option text. SymPy confirms $x = 7$ violates $x \neq 7$. |
| `gr9_equ_003` | `solve_var_denom_extraneous_mcq` (KP4, seed `15`) | $\dfrac{5}{x - 4} + \dfrac{x}{x - 4} = \dfrac{11}{x - 4}$ | `C` | `x = 6` | **False Positive (`flash-lite` MCQ format):** Reasoning derived $x = 6$ (valid for $x \neq 4$) and even noted option D, yet returned `'C'`. SymPy confirms $x = 6$. |

## Blocking Issues Status

None — zero verified generator, grading, or blueprint defects remain across Wave 4A (`gr9_equ_001`–`gr9_equ_005`). Optional follow-up: re-run `scripts\qa_swarm.py --nodes gr9_equ_001 gr9_equ_002 gr9_equ_003 --model gemini-3.6-flash --concurrency 1` once API capacity stabilises if clean raw LLM reports without `flash-lite` solver noise are desired.
