# AXIOM MATH ENGINE — AUTONOMOUS AGENT OPERATING RULES

## 1. Frozen Core Infrastructure (Do Not Modify)
The following files are verified and locked. **Never** edit, overwrite, or refactor them:
- `C:\Users\Hagan\Desktop\axiom-math-engine\app\main.py`
- `C:\Users\Hagan\Desktop\axiom-math-engine\app\db\session.py`
- `C:\Users\Hagan\Desktop\axiom-math-engine\app\db\models.py`
- `C:\Users\Hagan\Desktop\axiom-math-engine\app\api\practice.py`
- `C:\Users\Hagan\Desktop\axiom-math-engine\app\notation\sa_lexer.py`
- `C:\Users\Hagan\Desktop\axiom-math-engine\app\notation\ast_forms.py`
- `C:\Users\Hagan\Desktop\axiom-math-engine\app\generators\base.py`
- `C:\Users\Hagan\Desktop\axiom-math-engine\app\generators\algebraic\exponents_prototype.py`
- `C:\Users\Hagan\Desktop\axiom-math-engine\verify_node.py`
- `C:\Users\Hagan\Desktop\axiom-frontend\components\LessonPlayer.tsx`

## 2. Server & Directory Discipline
- **Never** start, stop, or restart `uvicorn` or `npm run dev`. Both servers are already running in dedicated user terminals.
- **Never** create nested `src/` or `axiom-frontend/` folders inside `axiom-math-engine`.
- **Full File Replacements Only**: Always write complete, top-to-bottom files without truncation or placeholders.
- **Permitted File Modifications Only**:
  1. Creating or updating generator modules in `C:\Users\Hagan\Desktop\axiom-math-engine\app\generators\algebraic\`.
  2. Importing new generator modules inside `get_generator_for_node()` in `C:\Users\Hagan\Desktop\axiom-math-engine\app\generators\registry.py`.
  3. Adding new `<option>` entries to the Node `<select>` dropdown in `C:\Users\Hagan\Desktop\axiom-frontend\app\page.tsx`.

## 3. Master Archetype Standard (`exponents_prototype.py`)
Every node generator must mirror the exact 4-KP architecture of `gr8_nor_008` in `app/generators/algebraic/exponents_prototype.py`:
- **4 Knowledge Points (`cognitive_level` 1, 2, 3, 4)**:
  - KP 1: Foundational / numerical base cases and core notation traps.
  - KP 2: Symbolic / single-variable algebraic cases.
  - KP 3: Monomials with positive and negative coefficients and sign rules.
  - KP 4: Multi-step, multi-variable, or mixed-operation synthesis.
- **InteractiveWorkedExample on Every KP**:
  - `rule_summary_sa_latex`: Clear CAPS rule explanation using Title Case headings (never all-caps). Keep parentheses inside `$ ... $` delimiters so line breaks never strand brackets.
  - `example_prompt_sa_latex`: Uses distinct numbers/variables from the active problem and distinct exponents (`m != n`).
  - `modelled_steps`: 1 to 2 explicit transformation steps with short explanations.
  - `faded_step_prompt_latex`: Must contain `\square` and pair with `faded_step_canonical_answer`.
- **4 Unique Multiple-Choice Options (`mc_options`)**:
  - 1 canonical answer + 3 misconception distractors verified via `_build_shuffled_mc_options` with zero collisions across all seeds.
- **Targeted `misconception_diagnostics` Dictionary**:
  - Keyed by both raw unevaluated SymPy strings and `str(sympy.simplify(...))` strings, returning specific diagnostic explanations without raw double-asterisks or redundant Socratic spoilers.
- **2 `SocraticStepServerOnly` Steps**:
  - Step 0: Prompts for the intermediate sub-step and lists the intermediate expression in `expected_sub_answer_exprs` so the interactive sub-step grader in `practice.py` can validate it directly.
  - Step 1: Prompts for the final combined expression.
- **South African CAPS Notation Compliance**:
  - Use `\times` for numerical multiplication and `\cdot` for algebraic variable multiplication.
  - Always wrap negative second factors in brackets after an operator, e.g. `-6 \times (-3) = 18`, never `-6 \times -3`.
  - Use a decimal comma (`,`) instead of a decimal point (`.`) in all display strings and answers.
  - Never use all-capital letters for words in headings or labels.

## 4. Mandatory 200-Seed Quality Gate (`verify_node.py`)
A node is not complete until it passes all 5 automated quality gates across 200 seeds (50 seeds x 4 KPs):
```powershell
cd C:\Users\Hagan\Desktop\axiom-math-engine
.\.venv\Scripts\python.exe verify_node.py <node_id>