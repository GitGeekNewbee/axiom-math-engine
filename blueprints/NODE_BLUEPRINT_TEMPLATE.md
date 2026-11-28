# Node Blueprint: [Node ID — e.g., gr8_nor_012]
**Title:** [Title Case — e.g., Quotient Rule of Exponents]  
**CAPS Alignment:** Grade [8–9] • Term [1–4] • [Topic]  
**Prerequisite Node IDs (1–2 max):** `[node_id_1]`, `[node_id_2]`  
**KP Count:** [2–4] *(Never pad to 4 if the skill only has 2–3 real cognitive steps)*  
**Calculator Policy:** [Allowed / Not Allowed]  
**Mixed-Review Eligible KPs:** [e.g., KP 2, KP 3, KP 4] *(Skip trivial KP 1 by default)*  
**Mixed-Review Weight:** [1 (Fast Drill) / 3 (Multi-Part Scenario)]  
**Mastery Requirement:** [3 Consecutive Unassisted (Single) / 2 Consecutive Unassisted (Multi-Part Scenario)]  

---

## 1. Conceptual Bridge (Shown Once at Start of Node)
*No hard word or line cap. Provide a clear, thorough explanation and expanded-form proof showing WHY the rule works for a solo learner at home, modeled on the 2026 Grade 9 Class Notebook.*
- **Why It Works:** [e.g., Full expanded-form demonstration + clear explanation connecting prior knowledge to the new rule.]

## 2. EFAL Vocabulary, Engelmann Direct Instruction & Locked Wording
*Pair formal CAPS terminology with clear plain-English definitions. Use Engelmann's Direct Instruction principles: minimal-difference contrasts and locked action verbs.*
- **[Formal CAPS Term 1]:** [Plain-English EFAL definition — e.g., **Coefficient** — the front number multiplying a variable.]
- **[Formal CAPS Term 2]:** [Plain-English EFAL definition]
- **Locked Action Verbs:** [e.g., *Rewrite, Replace, Isolate, Subtract, Cancel* — zero synonyms, zero phrasal verbs like "put back in".]

---

## 3. Knowledge Point Specs (Repeat for Each KP 1 to N)

### KP [X]: [Short Skill Name — e.g., Dividing Terms with Coefficients]
- **Faded Step (`Try Final Step`):** [Yes / No — select **No** for trivial 1-step rules]
- **Paper Prompt Required:** [Yes / No — **Yes** for any multi-step KP]
- **Prompt Heading:** [Exact wording — e.g., *Simplify, writing your answer with positive exponents:*]

#### A. Key Rule Card & Engelmann Contrasts
*No hard length cap. State the rule clearly, followed by minimal-difference non-examples where visual traps occur.*
- [Rule explanation in clear SA/British English]
- **Watch Out (Engelmann Minimal-Difference Contrasts):**
  - [e.g., $(4y)^0 = 1$, whereas $4y^0 = 4$]
  - [e.g., $(-3)^2 = 9$, whereas $-3^2 = -9$]

#### B. Worked Examples (Two-Column Notebook)
*No hard cap on explanation length or number of worked examples — include as many varied examples (Basic, Negative/Sign Variation, Multi-Variable/Exam-Level) as needed to teach the KP thoroughly.*
*Formatting Rules: 1-to-1 row alignment (left text explains ONLY what happens on the right). Strictly ONE `=` per line in the right column. Zero `⇒` arrows. Use SA decimal commas (`3,2`) and thousands spaces (`900 000`). For Euclidean Geometry, write the formal CAPS reason on the SAME line as the statement.*

**Worked Example 1 (Core Pattern):** `[Exact problem]`

| Step | Steps to Follow (Black Pen) | What You Write (Blue Pen) |
| :--- | :--- | :--- |
| **1** | [Clear explanation of the exact atomic step] | `[Line 1 — max one = sign]` |
| **2** | [Clear explanation — use brackets `(...)` for substitutions] | `[Line 2 — max one = sign]` |
| **3** | [Final atomic action] | `[Final answer line]` |

*(Repeat Worked Example table for Example 2, Example 3, etc. as required)*

#### C. Variation & Edge-Case Table (Generator Rules)
| Parameter | Allowed Pool / Range | Banned / Edge Cases |
| :--- | :--- | :--- |
| [e.g., Coefficients] | [e.g., `-9` to `9`, divisible pairs] | [Ban `0`, `1`, `-1`] |
| [e.g., Variables] | [e.g., `a, b, m, n, p, q, x, y`] | [Randomise which variable cancels] |
| [e.g., Exponents] | [e.g., `2` to `8`, top > bottom] | [Ban equal exponents unless KP 4] |
- **Anti-Collision Rule:** Twin Worked Example must differ from the active practice problem in [e.g., leading digit / base / variable]. Never repeat a `problem_latex` within the same stage.

#### D. SymPy Grading & Form Contract
- **Grading Mode:** [`symbolic_exact` / `currency_rounded` (dual-path CAPS intermediate vs. final rounding `±0,02`)]
- **Canonical Form:** [e.g., Simplified fraction with positive exponents: `\frac{27y^6}{x^6}` or `R1 452,35`]
- **Input Prefix (Equations Only):** [e.g., Static `{var} =` prefix; strip `{var}=` if typed]
- **Accepted Equivalents:** [e.g., `4a^3b^2` or `4*a^3*b^2`]
- **Rejected Unsimplified Forms:** [e.g., Negative exponents like `27x^{-6}y^6` $\rightarrow$ Form Error: *"Your math is right, but rewrite your answer with positive exponents."*]

#### E. Multi-Part Scenario Structure (If Applicable — e.g., Financial Literacy / Geometry)
*For full-length 4–5 sentence CAPS exam problems, break into sequential sub-questions `(a)`, `(b)`, `(c)` from the same scenario text. Lock in the canonical value of `(a)` on screen once solved/corrected before unlocking `(b)` so one early slip never cascades.*
- **Scenario Context:** [4–5 sentence authentic SA context]
- **Part (a):** [Question + Canonical Answer]
- **Part (b):** [Question using locked Part (a) value + Canonical Answer]
- **Part (c):** [Question using locked Part (b) value + Canonical Answer]

#### F. Misconception & Diagnostic Rules (2–3 Required per KP)
*Never leak the final answer on Attempt 1. Always inspect the learner's actual input.*

| Predictable Student Error | Detection Condition | Targeted Feedback (Plain Grade 8/9 English) |
| :--- | :--- | :--- |
| [e.g., Added exponents instead of multiplying] | [e.g., Student exponent = `a + b` instead of `a * b`] | *"Check the bracket — multiply the exponents, don't add them."* |
| [e.g., Dropped negative sign] | [e.g., `student == -expected`] | *"Check your sign when multiplying or dividing negative numbers."* |
| [e.g., Missed implicit exponent `1`] | [e.g., Variable exponent off by `1`] | *"A variable with no written exponent has an exponent of $1$."* |