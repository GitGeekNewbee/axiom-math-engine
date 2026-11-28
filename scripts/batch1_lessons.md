# Generating Batch 1 Lesson Materials

---

## You

[Attachment: 2026 Grade 9 Class Notes Section 1.pdf]

Using the attached **2026 Grade 9 Class Notes Section 1.pdf** (pages 1–14) and your pinned System Instructions, generate the complete `<node_id>/lesson.md` and `<node_id>/spec.json` files for **Batch 1 (the first 5 nodes of Wave 1)**.

### Wave 1 Master Node ID Registry (Use these exact IDs for `node_id` and `prerequisite_ids`)
- `gr9_num_001`: Classifying Real, Irrational, Non-Real and Undefined Numbers ($\mathbb{N}, \mathbb{N}_0, \mathbb{Z}, \mathbb{Q}, \mathbb{Q}', \mathbb{R}$) — *Pages 1–3* (Prerequisites: `[]`)
- `gr9_num_002`: Bounding Irrational Surds Between Consecutive Integers — *Pages 4, 14, 20* (Prerequisites: `["gr9_num_001"]`)
- `gr9_num_003`: Number Properties and Distributive Bracket Traps — *Pages 5–6* (Prerequisites: `["gr9_num_001"]`)
- `gr9_num_004`: Prime Factorisation (Ladder Method), HCF and LCM — *Pages 7–12, 15, 35* (Prerequisites: `["gr9_num_001"]`)
- `gr9_rat_001`: Dividing and Scaling Quantities in a Given Ratio — *Pages 12–15* (Prerequisites: `["gr9_num_004"]`)
- `gr9_rat_002`: Rate and Speed-Distance-Time Calculations — *Pages 16–17*
- `gr9_rat_003`: Direct Proportion and the Constant Ratio ($k = \frac{y}{x}$) — *Pages 18–20, 24*
- `gr9_rat_004`: Indirect (Inverse) Proportion and the Constant Product ($k = xy$) — *Pages 20–25*
- `gr9_int_001`: Integer Operations and Order of Operations (BODMAS) — *Pages 34, 36–39, 42*
- `gr9_int_002`: Squares, Cubes, Roots and Bracket-Sign Traps — *Pages 36, 39–41*

### Batch 1 Deliverables Required Now
Produce the complete, unabridged `lesson.md` and `spec.json` for these 5 nodes in order:
1. `gr9_num_001` (Pages 1–3 of the PDF)
2. `gr9_num_002` (Pages 4, 14, 20 of the PDF)
3. `gr9_num_003` (Pages 5–6 of the PDF)
4. `gr9_num_004` (Pages 7–12, 15, 35 of the PDF)
5. `gr9_rat_001` (Pages 12–15 of the PDF)

Ensure every example, memory hook (such as the Ladder Method, *"Common factors, smallest power"* vs. *"All unique factors, highest powers"*, and ratio sum-back checks), and classroom trap from those exact notebook pages is faithfully preserved.

[Attachment: 2026 Grade 9 Class Notes Section 1.pdf]

Using the attached **2026 Grade 9 Class Notes Section 1.pdf** (pages 1–14) and your pinned System Instructions, generate the complete `<node_id>/lesson.md` and `<node_id>/spec.json` files for **Batch 1 (the first 5 nodes of Wave 1)**.

### Wave 1 Master Node ID Registry (Use these exact IDs for `node_id` and `prerequisite_ids`)
- `gr9_num_001`: Classifying Real, Irrational, Non-Real and Undefined Numbers ($\mathbb{N}, \mathbb{N}_0, \mathbb{Z}, \mathbb{Q}, \mathbb{Q}', \mathbb{R}$) — *Pages 1–3* (Prerequisites: `[]`)
- `gr9_num_002`: Bounding Irrational Surds Between Consecutive Integers — *Pages 4, 14, 20* (Prerequisites: `["gr9_num_001"]`)
- `gr9_num_003`: Number Properties and Distributive Bracket Traps — *Pages 5–6* (Prerequisites: `["gr9_num_001"]`)
- `gr9_num_004`: Prime Factorisation (Ladder Method), HCF and LCM — *Pages 7–12, 15, 35* (Prerequisites: `["gr9_num_001"]`)
- `gr9_rat_001`: Dividing and Scaling Quantities in a Given Ratio — *Pages 12–15* (Prerequisites: `["gr9_num_004"]`)
- `gr9_rat_002`: Rate and Speed-Distance-Time Calculations — *Pages 16–17*
- `gr9_rat_003`: Direct Proportion and the Constant Ratio ($k = \frac{y}{x}$) — *Pages 18–20, 24*
- `gr9_rat_004`: Indirect (Inverse) Proportion and the Constant Product ($k = xy$) — *Pages 20–25*
- `gr9_int_001`: Integer Operations and Order of Operations (BODMAS) — *Pages 34, 36–39, 42*
- `gr9_int_002`: Squares, Cubes, Roots and Bracket-Sign Traps — *Pages 36, 39–41*

### Batch 1 Deliverables Required Now
Produce the complete, unabridged `lesson.md` and `spec.json` for these 5 nodes in order:
1. `gr9_num_001` (Pages 1–3 of the PDF)
2. `gr9_num_002` (Pages 4, 14, 20 of the PDF)
3. `gr9_num_003` (Pages 5–6 of the PDF)
4. `gr9_num_004` (Pages 7–12, 15, 35 of the PDF)
5. `gr9_rat_001` (Pages 12–15 of the PDF)

Ensure every example, memory hook (such as the Ladder Method, *"Common factors, smallest power"* vs. *"All unique factors, highest powers"*, and ratio sum-back checks), and classroom trap from those exact notebook pages is faithfully preserved.

---

## AI Studio

### `gr9_num_001/lesson.md`
```markdown
# Classifying Real, Irrational, Non-Real and Undefined Numbers

Every number you work with in Grade 9 Mathematics belongs to a family of numbers. Learning to recognise which family a number belongs to helps you decide whether it can be written as a fraction, whether it is a clean decimal, or whether a calculation breaks the rules of arithmetic.

## Key Vocabulary

- **Natural Numbers ($\mathbb{N}$):** The counting numbers starting from $1$ and continuing to infinity ($\infty$). We write $\mathbb{N} = \{1; 2; 3; \dots; \infty\}$. Note that $0$ is **not** a natural number.
- **Whole Numbers ($\mathbb{N}_0$):** All the natural numbers together with zero. We write $\mathbb{N}_0 = \{0; 1; 2; 3; \dots; \infty\}$.
- **Integers ($\mathbb{Z}$):** All positive and negative whole numbers, including zero (the symbol $\mathbb{Z}$ comes from the German word *Zahlen*, meaning numbers). We write $\mathbb{Z} = \{-\infty; \dots; -3; -2; -1; 0; 1; 2; 3; \dots; \infty\}$.
- **Rational Numbers ($\mathbb{Q}$):** Any number that can be written as a fraction $\frac{a}{b}$, where $a$ and $b$ are integers and the denominator $b$ is not equal to zero. Formally, $\mathbb{Q} = \left\{\frac{a}{b}; \, a, b \in \mathbb{Z}; \, b \neq 0\right\}$. This includes integers, fractions, terminating decimals (decimals that stop), and recurring decimals (decimals that repeat forever in a pattern).
- **Irrational Numbers ($\mathbb{Q}'$):** Numbers whose decimal form **never stops** (non-terminating) and **never repeats in a pattern** (non-recurring). They cannot be written as $\frac{a}{b}$ using integers. Examples include $\pi$, $\sqrt{8}$, and $\sqrt[3]{9}$.
- **Real Numbers ($\mathbb{R}$):** All rational and irrational numbers combined. Every number on the number line is a real number.
- **Non-Real Numbers:** Calculations that do not produce a real number on the number line, such as taking an **even root** (like a square root) of a negative number, for example $\sqrt{-2}$, $\sqrt{-9}$, or $\sqrt{-16}$.
- **Undefined:** Any division by zero, such as $\frac{6}{0}$. Dividing by zero has no mathematical meaning.

## Core Rules and Step-by-Step Method

Think of the Real Number System ($\mathbb{R}$) as nested boxes inside one another:

- Every **Natural Number ($\mathbb{N}$)** is also a **Whole Number ($\mathbb{N}_0$)**, an **Integer ($\mathbb{Z}$)**, a **Rational Number ($\mathbb{Q}$)**, and a **Real Number ($\mathbb{R}$)**.
- Every **Rational Number ($\mathbb{Q}$)** and every **Irrational Number ($\mathbb{Q}'$)** is a **Real Number ($\mathbb{R}$)**, but a number can never be both rational and irrational at the same time.
- **Non-Real** and **Undefined** values sit completely outside the Real Number System ($\mathbb{R}$).

Follow these steps whenever you classify a number:

1. **Simplify first:** Never judge a number by how it looks before simplifying! Evaluate any square roots, cube roots, or fractions first. For example, $\sqrt{16}$ simplifies to $4$, and $\sqrt{\frac{12}{3}}$ simplifies to $\sqrt{4}$, which equals $2$.
2. **Check for Non-Real or Undefined traps:**
   - Is there a **zero in the denominator** (bottom of a fraction), such as $\frac{6}{0}$? If yes, it is **Undefined**.
   - Is there a **negative number inside a square root** (or any even root), such as $\sqrt{-9}$? Because $(-) \times (-) = +$ and $(+) \times (+) = +$, no real number multiplied by itself can give a negative answer. Therefore, it is **Non-Real**.
   - Be careful with cube roots: $\sqrt[3]{-8} = -2$ because $(-2) \times (-2) \times (-2) = -8$. An odd root of a negative number **is** real!
3. **Decide between Rational ($\mathbb{Q}$) and Irrational ($\mathbb{Q}'$):**
   - If the simplified number is an integer, a fraction $\frac{a}{b}$, a **terminating decimal** (such as $0,12 = \frac{12}{100}$ or $3,1415$), or a **recurring decimal** (such as $12,\overline{23}$ or $1,2\dot{7}$), it belongs to **$\mathbb{Q}$** and **$\mathbb{R}$**.
   - If it is a square root of a non-perfect square (such as $\sqrt{5}$ or $\sqrt{18}$), a cube root of a non-perfect cube (such as $\sqrt[3]{9}$), a multiple of $\pi$ (such as $4\pi$), or a non-terminating, non-recurring decimal (such as $0,2943\dots$), it belongs to **$\mathbb{Q}'$** and **$\mathbb{R}$**.
4. **If it is Rational ($\mathbb{Q}$), check the inner sets ($\mathbb{Z}$, $\mathbb{N}_0$, $\mathbb{N}$):**
   - Is it a whole number (no leftover fraction or decimal)? If yes, it is in **$\mathbb{Z}$**.
   - Is it $0$ or positive? If yes, it is in **$\mathbb{N}_0$**.
   - Is it $1$ or greater (strictly positive)? If yes, it is in **$\mathbb{N}$**.

## Worked Example 1: Classifying Expressions After Simplifying

Classify each of the following numbers into all sets to which they belong ($\mathbb{N}, \mathbb{N}_0, \mathbb{Z}, \mathbb{Q}, \mathbb{Q}', \mathbb{R}$, Non-Real, or Undefined):

(a) $\sqrt{\frac{12}{3}}$  
(b) $\frac{1}{\sqrt{4}}$  
(c) $\sqrt[3]{-8}$

**Solution:**

**(a)** Simplify the expression under the root first:

$$\sqrt{\frac{12}{3}} = \sqrt{4}$$

$$\sqrt{4} = 2$$

Since $2$ is a positive counting number, it belongs to **$\mathbb{N}$, $\mathbb{N}_0$, $\mathbb{Z}$, $\mathbb{Q}$, and $\mathbb{R}$**.

**(b)** Simplify the denominator first:

$$\frac{1}{\sqrt{4}} = \frac{1}{2}$$

Since $\frac{1}{2}$ is a fraction in the form $\frac{a}{b}$ with integers $1$ and $2$, and it is not a whole number, it belongs to **$\mathbb{Q}$ and $\mathbb{R}$**.

**(c)** Evaluate the cube root:

$$\sqrt[3]{-8} = -2$$

Because $(-2) \times (-2) \times (-2) = -8$, this is a real negative integer. It belongs to **$\mathbb{Z}$, $\mathbb{Q}$, and $\mathbb{R}$**. (It is not in $\mathbb{N}$ or $\mathbb{N}_0$ because it is negative.)

## Worked Example 2: Decimals, Roots and Fractions Involving Zero

Classify each of the following numbers into all sets to which they belong:

(a) $3,1415$  
(b) $12,\overline{23}$  
(c) $\frac{0}{8}$  
(d) $4\pi$

**Solution:**

**(a)** Look closely at $3,1415$. There are no dots ($\dots$) after the last digit, so this decimal stops. It is a **terminating decimal**:

$$3,1415 = \frac{31\,415}{10\,000}$$

Because it can be written as a fraction of integers, $3,1415$ is **not** $\pi$. It belongs to **$\mathbb{Q}$ and $\mathbb{R}$**.

**(b)** The bar over $23$ in $12,\overline{23}$ (also written $12,\dot{2}\dot{3}$) means the digits $23$ repeat forever: $12,232323\dots$. Every **recurring decimal** can be written as a fraction, so it belongs to **$\mathbb{Q}$ and $\mathbb{R}$**.

**(c)** Simplify the fraction first:

$$\frac{0}{8} = 0$$

Zero divided by $8$ is $0$. Zero is not a counting number ($\mathbb{N}$), so it starts in Whole Numbers. It belongs to **$\mathbb{N}_0$, $\mathbb{Z}$, $\mathbb{Q}$, and $\mathbb{R}$**.

**(d)** Because $\pi$ is a non-terminating, non-recurring decimal, multiplying it by $4$ still produces a non-terminating, non-recurring decimal. Therefore, $4\pi$ belongs to **$\mathbb{Q}'$ and $\mathbb{R}$**.

## Worked Example 3: Distinguishing Irrational, Non-Real and Undefined Values

Classify each of the following expressions:

(a) $\sqrt{27}$  
(b) $\sqrt{-9}$  
(c) $\frac{6}{0}$

**Solution:**

**(a)** Check whether $27$ is a perfect square. Since $5^2 = 25$ and $6^2 = 36$, $27$ is not a perfect square. Notice that the root is a **square root**, not a cube root ($\sqrt[3]{27} = 3$, whereas $\sqrt{27}$ is irrational). Therefore, $\sqrt{27}$ belongs to **$\mathbb{Q}'$ and $\mathbb{R}$**.

**(b)** Here we are asked for the square root of a negative number, $-9$. Since no real number squared equals $-9$, $\sqrt{-9}$ is **Non-Real**. (On a calculator, this gives a *Math Error*.)

**(c)** Here $0$ is in the denominator. Anything divided by zero is **Undefined**.

## Watch Out: Common Mistakes

### Trap 1: Confusing $\frac{0}{8}$ with $\frac{8}{0}$
- **Incorrect:** Thinking $\frac{0}{8}$ is undefined because it contains a zero.
- **Correct:** $\frac{0}{8} = 0$, which belongs to $\mathbb{N}_0, \mathbb{Z}, \mathbb{Q}, \mathbb{R}$. Only when $0$ is in the **denominator** (such as $\frac{8}{0}$) is the fraction **Undefined**.
- **Why this happens:** Learners see zero in a fraction and jump to "undefined" without checking whether zero is on top (numerator) or at the bottom (denominator). Remember: *$0$ on top is $0$; $0$ underneath is undefined.*

### Trap 2: Treating Terminating Decimals Like $3,1415$ as Irrational ($\mathbb{Q}'$)
- **Incorrect:** Classifying $3,1415$ as $\mathbb{Q}'$ because it looks like $\pi$.
- **Correct:** $3,1415$ is **Rational ($\mathbb{Q}$)** and **Real ($\mathbb{R}$)** because the decimal stops. Only $\pi$ (or $3,14159265\dots$ with dots showing it continues without repeating) is irrational.
- **Why this happens:** Memorising $\pi \approx 3,1415$ causes learners to confuse a rounded approximation with $\pi$ itself. Every decimal that stops is rational.

### Trap 3: Assuming Every Root With a Minus Sign Is Non-Real
- **Incorrect:** Classifying $\sqrt[3]{-8}$ as Non-Real.
- **Correct:** $\sqrt[3]{-8} = -2$, which belongs to $\mathbb{Z}, \mathbb{Q}, \mathbb{R}$. Only **even** roots (like $\sqrt{-8}$) of negative numbers are **Non-Real**.
- **Why this happens:** Learners forget to check the root index ($2$ for square root vs. $3$ for cube root). Three negative numbers multiplied together give a negative number, so cube roots of negative numbers always exist!
```

### `gr9_num_001/spec.json`
```json
{
  "node_id": "gr9_num_001",
  "title": "Classifying Real, Irrational, Non-Real and Undefined Numbers",
  "grade": 9,
  "topic": "The Real Number System",
  "working_mode": "single_answer",
  "mastery_streak_required": 5,
  "streak_reset_policy": "hard_reset",
  "review_reps_required": 2,
  "grading_mode": "set_classification",
  "calculator_policy": "forbidden",
  "difficulty_ladder": {
    "q1_q2_fluency": {
      "description": "Direct classification of un-nested integers, simple fractions, terminating decimals, zero, and basic irrational surds/pi.",
      "item_types": [
        "positive_integer_e_g_14",
        "negative_integer_e_g_-10",
        "zero_0",
        "simple_fraction_e_g_3/4_or_11/7",
        "terminating_decimal_e_g_0,12",
        "basic_irrational_e_g_sqrt(5)_or_pi"
      ],
      "target_sets": ["N", "N0", "Z", "Q", "Q'", "R"]
    },
    "q3_q4_standard": {
      "description": "Expressions requiring simplification before classification, recurring decimals, cube roots, and fractions with zero numerator.",
      "item_types": [
        "perfect_square_root_e_g_sqrt(16)",
        "perfect_cube_root_e_g_cbrt(27)_or_cbrt(64)",
        "fraction_under_root_e_g_sqrt(12/3)",
        "root_in_denominator_e_g_1/sqrt(4)",
        "fraction_of_roots_e_g_sqrt(4)/sqrt(9)",
        "recurring_decimal_e_g_12,23_bar_or_1,27_bar",
        "zero_divided_by_integer_e_g_0/8",
        "multiple_of_pi_e_g_4*pi"
      ],
      "target_sets": ["N", "N0", "Z", "Q", "Q'", "R"]
    },
    "q5_watch_out_trap": {
      "description": "Diagnostic trap items contrasting Non-Real even roots, real odd roots of negatives, division by zero, and terminating approximations of pi.",
      "item_types": [
        "even_root_of_negative_e_g_sqrt(-9)_or_sqrt(-16)",
        "odd_root_of_negative_e_g_cbrt(-8)",
        "division_by_zero_e_g_6/0",
        "terminating_pi_approximation_e_g_3,1415",
        "non_perfect_square_lookalike_e_g_sqrt(27)_or_sqrt(18)"
      ],
      "target_sets": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"]
    }
  },
  "trap_diagnostics": [
    {
      "trap_id": "zero_numerator_as_undefined",
      "trigger_pattern": "classified_as == 'Undefined' when numerator == 0 and denominator != 0 (e.g., 0/8)",
      "feedback": "Check where the zero is! Zero divided by a non-zero number (0/8) equals 0, which is a Whole Number (N0), Integer (Z), Rational (Q), and Real (R). Division is only Undefined when 0 is in the denominator."
    },
    {
      "trap_id": "terminating_decimal_as_irrational",
      "trigger_pattern": "'Q\\'' in selected_sets when expression is a terminating decimal like 3,1415",
      "feedback": "Look closely at 3,1415: it stops after four decimal places. Every terminating decimal can be written as a fraction (31 415 / 10 000), so it is Rational (Q), not pi!"
    },
    {
      "trap_id": "odd_root_negative_as_non_real",
      "trigger_pattern": "classified_as == 'Non-Real' when expression is an odd root of a negative integer (e.g., cbrt(-8))",
      "feedback": "Check the root index! Only even roots (like square roots) of negative numbers are Non-Real. For a cube root, (-2) x (-2) x (-2) = -8, so cbrt(-8) = -2, which is a Real Integer (Z, Q, R)."
    },
    {
      "trap_id": "zero_included_in_natural_numbers",
      "trigger_pattern": "'N' in selected_sets when simplified_value == 0",
      "feedback": "Remember that Natural Numbers (N) start at 1: {1; 2; 3; ...}. Zero belongs to Whole Numbers (N0), Integers (Z), Rational Numbers (Q), and Real Numbers (R), but not N."
    }
  ],
  "prerequisite_ids": [],
  "fire_credit_weights": {},
  "is_diagnostic_anchor": true
}
```

---

### `gr9_num_002/lesson.md`
```markdown
# Bounding Irrational Surds Between Consecutive Integers

An irrational square root such as $\sqrt{13}$ or $\sqrt{40}$ cannot be written as an exact whole number or fraction, and you are often asked to estimate its position **without a calculator**. By comparing it to the nearest perfect squares, you can find the exact two consecutive integers between which the irrational number lies.

## Key Vocabulary

- **Surd:** An unresolved root (such as $\sqrt{13}$, $\sqrt{40}$, or $\sqrt{98}$) whose value is an irrational number.
- **Perfect Square:** A number formed by multiplying an integer by itself, such as $1, 4, 9, 16, 25, 36, 49, 64, 81, 100, 121, 144$.
- **Consecutive Integers:** Integers that follow directly one after the other on the number line without any gaps, such as $3$ and $4$, or $9$ and $10$.
- **Inequality Sign ($<$):** The symbol $<$ means **"is less than"**. When we write $3 < \sqrt{13} < 4$, we read it as "$3$ is less than $\sqrt{13}$, and $\sqrt{13}$ is less than $4$" — meaning $\sqrt{13}$ lies between $3$ and $4$.

## Core Rules and Step-by-Step Method

Keep the first twelve perfect squares ready in your memory:

$$1^2 = 1, \quad 2^2 = 4, \quad 3^2 = 9, \quad 4^2 = 16, \quad 5^2 = 25, \quad 6^2 = 36$$
$$7^2 = 49, \quad 8^2 = 64, \quad 9^2 = 81, \quad 10^2 = 100, \quad 11^2 = 121, \quad 12^2 = 144$$

To find between which two consecutive integers an irrational square root $\sqrt{n}$ lies, follow these three steps:

1. **Find the nearest perfect squares:** Identify the perfect square just smaller than $n$ and the perfect square just larger than $n$.
2. **Write the $\sqrt{\phantom{x}}$ sign around all three numbers:** Place them in order from smallest to largest using $<$ signs:
   $$\sqrt{\text{smaller perfect square}} < \sqrt{n} < \sqrt{\text{larger perfect square}}$$
3. **Simplify the perfect squares:** Take the square root of the outer two numbers to reveal the two consecutive integers:
   $$\text{lower integer} < \sqrt{n} < \text{upper integer}$$

## Worked Example 1: Bounding $\sqrt{13}$

Find between which two consecutive integers $\sqrt{13}$ lies.

**Solution:**

1. Look for the perfect squares directly below and above $13$. Since $3^2 = 9$ and $4^2 = 16$, the nearest perfect squares are $9$ and $16$.
2. Write the $\sqrt{\phantom{x}}$ sign over each number in order:
   $$\sqrt{9} < \sqrt{13} < \sqrt{16}$$
3. Simplify the perfect squares ($\sqrt{9} = 3$ and $\sqrt{16} = 4$):
   $$3 < \sqrt{13} < 4$$

Therefore, $\sqrt{13}$ lies between **$3$ and $4$** on the number line. (Notice that $13$ is slightly closer to $16$ than to $9$, so $\sqrt{13}$ sits just past halfway between $3$ and $4$.)

## Worked Example 2: Bounding $\sqrt{40}$ and $\sqrt{8}$

Determine between which two consecutive integers each surd lies:

(a) $\sqrt{40}$  
(b) $\sqrt{8}$

**Solution:**

**(a)** For $\sqrt{40}$:
- The nearest perfect squares around $40$ are $36$ ($6^2$) and $49$ ($7^2$).
- Write the square root inequality:
  $$\sqrt{36} < \sqrt{40} < \sqrt{49}$$
- Simplify the perfect squares:
  $$6 < \sqrt{40} < 7$$

Therefore, $\sqrt{40}$ lies between **$6$ and $7$**.

**(b)** For $\sqrt{8}$:
- The nearest perfect squares around $8$ are $4$ ($2^2$) and $9$ ($3^2$).
- Write the square root inequality:
  $$\sqrt{4} < \sqrt{8} < \sqrt{9}$$
- Simplify the perfect squares:
  $$2 < \sqrt{8} < 3$$

Therefore, $\sqrt{8}$ lies between **$2$ and $3$** (and sits very close to $3$, because $8$ is right next to $9$).

## Worked Example 3: Bounding $\sqrt{98}$ and $\sqrt{50}$

Determine between which two consecutive integers each surd lies:

(a) $\sqrt{98}$  
(b) $\sqrt{50}$

**Solution:**

**(a)** Since $9 \times 9 = 81$ and $10 \times 10 = 100$, the nearest perfect squares around $98$ are $81$ and $100$:

$$\sqrt{81} < \sqrt{98} < \sqrt{100}$$

$$9 < \sqrt{98} < 10$$

Therefore, $\sqrt{98}$ lies between **$9$ and $10$**.

**(b)** Since $7^2 = 49$ and $8^2 = 64$, the nearest perfect squares around $50$ are $49$ and $64$:

$$\sqrt{49} < \sqrt{50} < \sqrt{64}$$

$$7 < \sqrt{50} < 8$$

Therefore, $\sqrt{50}$ lies between **$7$ and $8$**.

## Watch Out: Common Mistakes

### Trap 1: Forgetting to Simplify the Outer Square Roots
- **Incorrect:** Answering that $\sqrt{40}$ lies between $36$ and $49$.
- **Correct:** $36 < 40 < 49$ compares the numbers *inside* the roots. You must take the square root of each perfect square: $\sqrt{36} = 6$ and $\sqrt{49} = 7$, so $\sqrt{40}$ lies between **$6$ and $7$**.
- **Why this happens:** Learners stop at Step 1 and read off the perfect squares instead of taking their square roots in Step 3.

### Trap 2: Using the Consecutive Integers Around the Radicand Instead of Perfect Squares
- **Incorrect:** Writing $12 < \sqrt{13} < 14$ and saying $\sqrt{13}$ lies between $12$ and $14$.
- **Correct:** $12$ and $14$ are not perfect squares, and $\sqrt{13}$ is nowhere near $12$. Always bracket $13$ between the **perfect squares** $9$ and $16$, giving $3 < \sqrt{13} < 4$.
- **Why this happens:** Learners confuse "between which two consecutive integers does $13$ lie" with "between which two consecutive integers does $\sqrt{13}$ lie".

### Trap 3: Reversing the Inequality Sign or Writing an Equals Sign Before the Inequality
- **Incorrect:** Writing $= 3 > \sqrt{13} > 4$.
- **Correct:** Write $3 < \sqrt{13} < 4$ with no $=$ sign in front.
- **Why this happens:** Some learners mix up $<$ ("less than") and $>$ ("greater than"). Check your sentence from left to right: $3$ is smaller than $\sqrt{13}$, and $\sqrt{13}$ is smaller than $4$, so the narrow point of $<$ always points towards the smaller number.
```

### `gr9_num_002/spec.json`
```json
{
  "node_id": "gr9_num_002",
  "title": "Bounding Irrational Surds Between Consecutive Integers",
  "grade": 9,
  "topic": "The Real Number System",
  "working_mode": "single_answer",
  "mastery_streak_required": 5,
  "streak_reset_policy": "hard_reset",
  "review_reps_required": 2,
  "grading_mode": "symbolic_exact",
  "calculator_policy": "forbidden",
  "difficulty_ladder": {
    "q1_q2_fluency": {
      "description": "Irrational square roots bounded by small perfect squares (1 to 49), such as sqrt(8), sqrt(11), sqrt(13), sqrt(40).",
      "radicand_range": [2, 48],
      "exclude_perfect_squares": true,
      "root_index": 2,
      "expected_response_format": "consecutive_integer_bounds (k, k+1) or inequality k < sqrt(n) < k+1"
    },
    "q3_q4_standard": {
      "description": "Irrational square roots bounded by larger perfect squares (49 to 144), including numbers very close to a boundary such as sqrt(50) and sqrt(98).",
      "radicand_range": [50, 143],
      "exclude_perfect_squares": true,
      "root_index": 2,
      "expected_response_format": "consecutive_integer_bounds (k, k+1) or inequality k < sqrt(n) < k+1"
    },
    "q5_watch_out_trap": {
      "description": "Surds just above or below a perfect square (e.g., sqrt(98), sqrt(50), sqrt(120)) plus inequality direction checks where learners often forget to take square roots or reverse <.",
      "radicand_range": [10, 195],
      "near_boundary_offset": [1, 2],
      "exclude_perfect_squares": true,
      "root_index": 2,
      "expected_response_format": "inequality k < sqrt(n) < k+1"
    }
  },
  "trap_diagnostics": [
    {
      "trap_id": "forgot_to_take_square_root",
      "trigger_pattern": "submitted_bounds == (k^2, (k+1)^2)",
      "feedback": "You found the nearest perfect squares, which is Step 1! Now complete Step 3 by simplifying those square roots: sqrt(k^2) = k and sqrt((k+1)^2) = k+1."
    },
    {
      "trap_id": "bounded_radicand_directly",
      "trigger_pattern": "submitted_bounds == (n - 1, n + 1)",
      "feedback": "Be careful: you bounded the number inside the root (n) instead of sqrt(n). Bracket n between the nearest perfect squares first, then take their square roots."
    },
    {
      "trap_id": "reversed_inequality_sign",
      "trigger_pattern": "submitted_expression == f'{k} > sqrt({n}) > {k+1}'",
      "feedback": "Check the direction of your inequality signs! Since k is smaller than sqrt(n) and sqrt(n) is smaller than k+1, the narrow point of '<' must face the smaller number: k < sqrt(n) < k+1."
    }
  ],
  "prerequisite_ids": ["gr9_num_001"],
  "fire_credit_weights": {
    "gr9_num_001": 1.0
  },
  "is_diagnostic_anchor": false
}
```

---

### `gr9_num_003/lesson.md`
```markdown
# Number Properties and Distributive Bracket Traps

Before solving equations or simplifying algebra, you need to know the fundamental rules that govern how real numbers behave when we add, multiply, group, or remove brackets. Understanding these properties also protects you from one of the most common algebra mistakes: multiplying across a bracket when there is actually a $+$ sign outside it.

## Key Vocabulary

- **Identity Element for Multiplication ($1$):** The number $1$, because anything multiplied by $1$ stays the same: $a \times 1 = a$.
- **Identity Element for Addition ($0$):** The number $0$, because anything with $0$ added to it stays the same: $a + 0 = a$.
- **Multiplicative Property of Zero:** Multiplying any real number by $0$ always gives $0$: $a \times 0 = 0$.
- **Commutative Property:** The rule that when adding or multiplying two numbers, the order does not change the answer: $a + b = b + a$ and $a \times b = b \times a$.
- **Associative Property:** The rule that when adding or multiplying three or more numbers, how you group them with brackets does not change the answer: $(a + b) + c = a + (b + c)$ and $(a \cdot b) \times c = a \cdot (b \times c)$. (Remember that a raised dot $\cdot$ means multiply.)
- **Distributive Property (Multiplication over Addition):** When a value sits directly outside a bracket (multiplying the bracket), **every** term inside the bracket must be multiplied by that outside value: $a(b + c) = ab + ac$.

## Core Rules and Step-by-Step Method

### 1. Special Rules for $1$ and $0$
- **Multiplication identity:** $a \times 1 = a$ and $1 \times a = a$.
- **Addition identity:** $a + 0 = a$ and $0 + a = a$.
- **Zero multiplication:** $a \times 0 = 0$ and $0 \times a = 0$.
- **Division by zero:** $\frac{a}{0} = \text{undefined}$ (never divide by $0$), whereas $\frac{0}{a} = 0$ for any $a \neq 0$.

### 2. Commutative and Associative Properties
- **Commutative** means **swapping the order** ($a + b = b + a$, $a \times b = b \times a$). Note that subtraction and division are **not** commutative: $5 - 2 \neq 2 - 5$ and $8 \div 2 \neq 2 \div 8$.
- **Associative** means **moving the brackets** without changing the order of the numbers: $(a + b) + c = a + (b + c)$ and $(a \times b) \times c = a \times (b \times c)$. Note that subtraction and division are **not** associative either.

### 3. The Distributive Property Step-by-Step
1. **Check the operation directly in front of (or behind) the bracket:**
   - If there is **no $+$ or $-$ sign** between a term and the bracket—for example $a(b + c)$ or $(b + c)a$—that means **multiplication**.
   - If there **is** a $+$ sign directly in front of the bracket—for example $a + (b + c)$—you are **adding**, not multiplying by $a$!
2. **Draw distribution arcs when multiplying:** Multiply the outside term by the **first** term inside the bracket, and then multiply the outside term by the **second** term inside the bracket:
   $$a(b + c) = ab + ac$$
   $$(b + c)a = ab + ac$$
3. **If there is a $+$ sign before the bracket:** Think of an invisible $1$ multiplying the bracket: $a + 1(b + c) = a + b + c$.

## Worked Example 1: Identifying Number Properties and Zero Rules

State the result or identify the property shown in each statement:

(a) $17 + 0$  
(b) $25 \times 1$  
(c) $984 \times 0$  
(d) $(3 + 7) + 5 = 3 + (7 + 5)$  
(e) $4 \times 9 = 9 \times 4$

**Solution:**

**(a)** $17 + 0 = 17$. This uses the **identity element for addition** ($0$).

**(b)** $25 \times 1 = 25$. This uses the **identity element for multiplication** ($1$).

**(c)** $984 \times 0 = 0$. This uses the **multiplicative property of zero**.

**(d)** The order of $3$, $7$, and $5$ stayed the same, and only the grouping brackets moved. This is the **associative property of addition**.

**(e)** The order of $4$ and $9$ swapped around the multiplication sign. This is the **commutative property of multiplication**.

## Worked Example 2: Expanding Using the Distributive Property

Use the distributive property to expand and simplify each expression:

(a) $4(x + 5)$  
(b) $(y + 3) \cdot 6$  
(c) $a(b + c)$

**Solution:**

**(a)** Multiply $4$ by both $x$ and $5$:

$$4(x + 5) = 4 \times x + 4 \times 5$$

$$4(x + 5) = 4x + 20$$

**(b)** Even when the outside factor $6$ is written on the right-hand side of the bracket, it still multiplies every term inside:

$$(y + 3) \cdot 6 = y \times 6 + 3 \times 6$$

$$(y + 3) \cdot 6 = 6y + 18$$

**(c)** Multiply $a$ by both $b$ and $c$:

$$a(b + c) = ab + ac$$

## Worked Example 3: Contrasting $a(b + c)$ with $a + (b + c)$

Simplify both expressions and explain the difference:

(a) $5(x + 2)$  
(b) $5 + (x + 2)$

**Solution:**

**(a)** There is no addition or subtraction sign between $5$ and the bracket, so $5$ multiplies every term inside:

$$5(x + 2) = 5x + 10$$

**(b)** There is a $+$ sign between $5$ and the bracket, so $5$ is **added** to $(x + 2)$—there is only an invisible $+1$ multiplying the bracket:

$$5 + (x + 2) = 5 + x + 2$$

$$5 + (x + 2) = x + 7$$

Notice how completely different $5x + 10$ and $x + 7$ are!

## Watch Out: Common Mistakes

### Trap 1: Distributing Over Addition When There Is a $+$ Sign Outside the Bracket
- **Incorrect:** $a + (b + c) = ab + ac$, or $3 + (x + 4) = 3x + 12$.
- **Correct:** $a + (b + c) = a + b + c$, and $3 + (x + 4) = x + 7$.
- **Why this happens:** Once learners practise the distributive property, they automatically draw distribution arcs from whatever sits in front of a bracket. Always check what is between the outside term and the bracket: a $+$ sign means **add**, not multiply!

### Trap 2: Only Multiplying the First Term Inside the Bracket
- **Incorrect:** $a(b + c) = ab + c$, or $4(x + 5) = 4x + 5$.
- **Correct:** $a(b + c) = ab + ac$, and $4(x + 5) = 4x + 20$.
- **Why this happens:** Learners multiply the outside number by the first term and forget to multiply the second term inside the bracket. Remember the rule: **everything** inside the bracket is multiplied by the value outside.

### Trap 3: Mixing Up $a + 0$ and $a \times 0$
- **Incorrect:** Thinking $15 + 0 = 0$ or $15 \times 0 = 15$.
- **Correct:** $15 + 0 = 15$ (zero is the additive identity), whereas $15 \times 0 = 0$ (multiplicative property of zero).
- **Why this happens:** Rushing past the operation sign ($+$ vs. $\times$) causes learners to confuse the additive identity with multiplication by zero.
```

### `gr9_num_003/spec.json`
```json
{
  "node_id": "gr9_num_003",
  "title": "Number Properties and Distributive Bracket Traps",
  "grade": 9,
  "topic": "Properties of Real Numbers",
  "working_mode": "single_answer",
  "mastery_streak_required": 5,
  "streak_reset_policy": "hard_reset",
  "review_reps_required": 2,
  "grading_mode": "symbolic_exact",
  "calculator_policy": "forbidden",
  "difficulty_ladder": {
    "q1_q2_fluency": {
      "description": "Direct application of additive/multiplicative identities, multiplicative property of zero, commutative/associative property identification, and basic left-hand distribution a(b + c).",
      "item_types": [
        "identity_element_e_g_x+0_or_x*1",
        "zero_product_e_g_a*0",
        "property_identification_commutative_or_associative",
        "simple_left_distribution_e_g_3(x+4)"
      ]
    },
    "q3_q4_standard": {
      "description": "Right-hand distribution (b + c)a, symbolic distribution a(b + c), and combining like terms after basic distribution.",
      "item_types": [
        "right_hand_distribution_e_g_(x+5)*4",
        "symbolic_distribution_e_g_a(b+c)_or_(b+c)a",
        "distribute_and_add_e_g_2(x+3)+4"
      ]
    },
    "q5_watch_out_trap": {
      "description": "Bracket-sign contrast traps: a + (b + c) vs. a(b + c), division by zero vs. zero divided by a, and distribution where learners commonly drop the second product.",
      "item_types": [
        "addition_outside_bracket_e_g_5+(x+2)_or_a+(b+c)",
        "zero_division_trap_e_g_7/0_vs_0/7",
        "multi_term_distribution_e_g_6(2x+5)"
      ]
    }
  },
  "trap_diagnostics": [
    {
      "trap_id": "distributed_across_plus_sign",
      "trigger_pattern": "for a + (b + c), learner answers a*b + a*c",
      "feedback": "Stop and check the sign directly before the bracket! In a + (b + c), there is a '+' sign between a and the bracket, so you are adding, not multiplying by a. Think of it as a + 1(b + c) = a + b + c."
    },
    {
      "trap_id": "dropped_second_term_distribution",
      "trigger_pattern": "for a*(b + c), learner answers a*b + c",
      "feedback": "You multiplied the first term inside the bracket, but forgot the second term! Every term inside the bracket must be multiplied by the value outside: a(b + c) = ab + ac."
    },
    {
      "trap_id": "zero_identity_confusion",
      "trigger_pattern": "for a + 0 learner answers 0, or for a * 0 learner answers a",
      "feedback": "Check the operation! Adding 0 keeps a number the same (a + 0 = a), while multiplying by 0 always gives 0 (a x 0 = 0)."
    }
  ],
  "prerequisite_ids": ["gr9_num_001"],
  "fire_credit_weights": {
    "gr9_num_001": 1.0
  },
  "is_diagnostic_anchor": false
}
```

---

### `gr9_num_004/lesson.md`
```markdown
# Prime Factorisation (Ladder Method), HCF and LCM

Prime numbers are the building blocks of all whole numbers. Once you know how to break any composite number down into its prime factors using the **Ladder Method**, finding the Highest Common Factor (HCF) and Lowest Common Multiple (LCM) of two or even three large numbers becomes fast, neat, and reliable.

## Key Vocabulary

- **Multiples ($M_n$):** Numbers found by multiplying a given number by natural numbers ($1; 2; 3; \dots$). For example, $M_8 = \{8; 16; 24; 32; \dots\}$ because $1 \times 8 = 8$, $2 \times 8 = 16$, $3 \times 8 = 24$, and so on.
- **Factors ($F_n$):** Numbers that divide into a given number evenly without leaving a remainder. **Important:** Always find factors in **pairs** so you do not miss any. For example, $F_{24} = \{1; 2; 3; 4; 6; 8; 12; 24\}$ (from $1 \times 24$, $2 \times 12$, $3 \times 8$, $4 \times 6$).
- **Prime Number:** A number with **only two factors**: $1$ and itself. The first five prime numbers are $2; 3; 5; 7; 11$.
- **Composite Number:** A number with **more than two factors**. The first five composite numbers are $4; 6; 8; 9; 10$.
- **The Number $1$:** Note that $1$ is **neither** a prime number **nor** a composite number, because it only has one factor.
- **Prime Factorisation:** Breaking down a composite number into a unique product of prime numbers that multiply together to give the original number.
- **Highest Common Factor (HCF):** The largest whole number that divides into all the given numbers without a remainder.
- **Lowest Common Multiple (LCM):** The smallest positive whole number that all the given numbers divide into without a remainder.

## Core Rules and Step-by-Step Method

### 1. Prime Factorisation Using the Ladder Method
1. Write the number at the top right of a vertical ladder line.
2. **Start with the smallest prime factor** ($2$, then $3$, then $5$, then $7$, then $11$, then $13$, etc.) that divides into the number with no remainder.
3. Write that prime divisor on the left and the quotient underneath on the right.
4. Repeat until you reach **$1$** at the bottom of the ladder.
5. Write the prime factors on the left as a product in **exponential form** (for example, $2 \times 2 \times 3 \times 3 \times 7 = 2^2 \times 3^2 \times 7$).

### 2. Classroom Memory Hooks: HCF vs. LCM
Once every number is prime-factorised and written in exponential form, compare the powers using these two memory hooks:

- **HCF:** *"Common factors, smallest power"*
  1. Find the prime factors of each number using the Ladder Method.
  2. Write each prime factorisation in exponential form (use an invisible exponent of $1$, such as $3^1$, where helpful).
  3. Identify **only the prime factors that appear in every number** (**common factors**), and choose the **lowest (smallest) exponent** for each.
  4. Multiply those chosen powers together to calculate the HCF.

- **LCM:** *"All unique factors, highest powers"*
  1. Find the prime factors of each number using the Ladder Method.
  2. Write each prime factorisation in exponential form.
  3. List **every unique prime number** that appears in *any* of the numbers (both common and other factors).
  4. Circle the **highest exponent** for each unique prime number.
  5. Multiply those chosen powers together to calculate the LCM.

## Worked Example 1: Prime Factorisation Using the Ladder Method

Write $252$ as a product of its prime factors in exponential form.

**Solution:**

Divide repeatedly starting with the smallest prime factor ($2$):

| Prime Divisor | Quotient |
| :---: | :---: |
| $2$ | $252$ |
| $2$ | $126$ |
| $3$ | $63$ |
| $3$ | $21$ |
| $7$ | $7$ |
| | $1$ |

List the prime divisors from the left column:

$$252 = 2 \times 2 \times 3 \times 3 \times 7$$

Write in exponential form:

$$252 = 2^2 \times 3^2 \times 7$$

## Worked Example 2: Finding Both the HCF and LCM of Two Numbers

Find the HCF and LCM of $24$ and $60$, and of $15$ and $40$.

**Solution:**

**(a) HCF of $24$ and $60$:**

Use the Ladder Method for each number:

- $24 \div 2 = 12$, $12 \div 2 = 6$, $6 \div 2 = 3$, $3 \div 3 = 1$, so:
  $$24 = 2^3 \times 3^1$$
- $60 \div 2 = 30$, $30 \div 2 = 15$, $15 \div 3 = 5$, $5 \div 5 = 1$, so:
  $$60 = 2^2 \times 3^1 \times 5^1$$

Apply the HCF rule (*"Common factors, smallest power"*):
- The primes common to **both** $24$ and $60$ are $2$ and $3$ ($5$ is not in $24$, so leave it out).
- Smallest power of $2$ is $2^2$; smallest power of $3$ is $3^1$.

$$\text{HCF} = 2^2 \times 3$$

$$\text{HCF} = 12$$

**(b) HCF and LCM of $15$ and $40$:**

Prime factorise both numbers:

$$15 = 3^1 \times 5^1$$

$$40 = 2^3 \times 5^1$$

For the **HCF** (*common factors, smallest power*): only $5$ appears in both lists, with smallest power $5^1$:

$$\text{HCF} = 5$$

For the **LCM** (*all unique factors, highest powers*): the unique primes are $2$, $3$, and $5$, with highest powers $2^3$, $3^1$, and $5^1$:

$$\text{LCM} = 2^3 \times 3 \times 5$$

$$\text{LCM} = 8 \times 3 \times 5$$

$$\text{LCM} = 120$$

## Worked Example 3: HCF and LCM of Three Numbers

(a) Find the HCF of $60$, $90$, and $150$.  
(b) Find the LCM of $10$, $15$, and $25$.  
(c) Find the HCF and LCM of $50$ and $120$.

**Solution:**

**(a)** Prime factorise $60$, $90$, and $150$:

$$60 = 2^2 \times 3^1 \times 5^1$$

$$90 = 2^1 \times 3^2 \times 5^1$$

$$150 = 2^1 \times 3^1 \times 5^2$$

All three primes ($2$, $3$, and $5$) appear in every number. Pick the **smallest power** of each ($2^1$, $3^1$, $5^1$):

$$\text{HCF} = 2 \times 3 \times 5$$

$$\text{HCF} = 30$$

**(b)** Prime factorise $10$, $15$, and $25$:

$$10 = 2^1 \times 5^1$$

$$15 = 3^1 \times 5^1$$

$$25 = 5^2$$

List **every unique prime** ($2$, $3$, and $5$) and pick the **highest power** of each ($2^1$, $3^1$, $5^2$):

$$\text{LCM} = 2^1 \times 3^1 \times 5^2$$

$$\text{LCM} = 2 \times 3 \times 25$$

$$\text{LCM} = 150$$

**(c)** Prime factorise $50$ and $120$:

$$50 = 2^1 \times 5^2$$

$$120 = 2^3 \times 3^1 \times 5^1$$

For the **HCF** (*common factors, smallest power*):

$$\text{HCF} = 2^1 \times 5^1$$

$$\text{HCF} = 10$$

For the **LCM** (*all unique factors, highest powers*):

$$\text{LCM} = 2^3 \times 3^1 \times 5^2$$

$$\text{LCM} = 8 \times 3 \times 25$$

$$\text{LCM} = 600$$

## Watch Out: Common Mistakes

### Trap 1: Mixing Up the HCF and LCM Power Rules
- **Incorrect:** Using the highest powers for HCF or the lowest powers for LCM (or leaving non-common factors out of the LCM, such as finding the LCM of $60 = 2^2 \times 3 \times 5$ and $80 = 2^4 \times 5$ as $8 \times 5 = 40$).
- **Correct:** For $60$ and $80$, $\text{HCF} = 2^2 \times 5 = 20$ (*common, smallest*), whereas $\text{LCM} = 2^4 \times 3 \times 5 = 240$ (*all unique factors, highest powers*). Notice that $40$ cannot even be a multiple of $60$!
- **Why this happens:** Learners reverse the two rules. Always do a quick sanity check: the **HCF** can never be larger than the smallest given number, and the **LCM** can never be smaller than the largest given number!

### Trap 2: Treating $1$ as a Prime Number or Leaving Composite Factors in the Ladder
- **Incorrect:** Dividing by $4$ or $6$ in the ladder (writing $24 = 4 \times 6$), or including $1$ in a prime factorisation ($15 = 1 \times 3 \times 5$).
- **Correct:** Only prime numbers ($2; 3; 5; 7; 11; \dots$) may sit on the left side of the ladder, and $1$ is never a prime factor. Thus $24 = 2^3 \times 3$ and $15 = 3 \times 5$.
- **Why this happens:** Learners use familiar times-table factors like $4$ or $6$ instead of dividing by the smallest prime factor, or mistakenly think $1$ is prime.

### Trap 3: Dropping a Factor When Listing Factors of a Composite Number
- **Incorrect:** Listing $F_{36} = \{1; 3; 4; 9; 12; 18; 36\}$ and missing $2$ and $6$.
- **Correct:** List factors in **pairs** from the outside inwards: $1 \times 36$, $2 \times 18$, $3 \times 12$, $4 \times 9$, $6 \times 6$, giving $F_{36} = \{1; 2; 3; 4; 6; 9; 12; 18; 36\}$.
- **Why this happens:** Jumping straight from $1$ to $3$ without checking $2$ causes missed factor pairs. Always test $1, 2, 3, 4, \dots$ in order until the pair meets in the middle.
```

### `gr9_num_004/spec.json`
```json
{
  "node_id": "gr9_num_004",
  "title": "Prime Factorisation (Ladder Method), HCF and LCM",
  "grade": 9,
  "topic": "Whole Numbers, Factors and Multiples",
  "working_mode": "single_answer",
  "mastery_streak_required": 5,
  "streak_reset_policy": "hard_reset",
  "review_reps_required": 2,
  "grading_mode": "symbolic_exact",
  "calculator_policy": "forbidden",
  "difficulty_ladder": {
    "q1_q2_fluency": {
      "description": "Prime factorisation in exponential form for 2-digit and small 3-digit composite numbers, plus HCF or LCM of two straightforward 2-digit numbers.",
      "task_types": [
        "prime_factorise_exponential_e_g_252_or_60",
        "hcf_two_numbers_e_g_12_and_18_or_24_and_60",
        "lcm_two_numbers_e_g_12_and_18_or_15_and_40"
      ],
      "number_range": [10, 260]
    },
    "q3_q4_standard": {
      "description": "HCF and LCM of two larger numbers (e.g., 50 and 120; 75 and 105; 60 and 80) and three numbers (e.g., 60, 90 and 150; 10, 15 and 25).",
      "task_types": [
        "hcf_three_numbers_e_g_60_90_150",
        "lcm_three_numbers_e_g_10_15_25_or_10_15_20",
        "hcf_and_lcm_pair_e_g_50_and_120"
      ],
      "number_range": [10, 180]
    },
    "q5_watch_out_trap": {
      "description": "Numbers with non-overlapping prime factors or asymmetric exponents (e.g., 60 and 80; 15 and 40; or prime factorisation with primes 11 and 13) designed to catch HCF/LCM rule swaps and dropped unique factors.",
      "task_types": [
        "lcm_with_unique_factor_drop_risk_e_g_60_and_80",
        "coprime_or_single_common_prime_hcf_e_g_15_and_40",
        "larger_ladder_prime_factorisation_e_g_1430"
      ],
      "number_range": [15, 1500]
    }
  },
  "trap_diagnostics": [
    {
      "trap_id": "swapped_hcf_and_lcm_rules",
      "trigger_pattern": "asked for HCF and learner submits LCM, or asked for LCM and learner submits HCF",
      "feedback": "Check which one was asked! HCF uses 'Common factors, smallest power' (always <= the smallest number). LCM uses 'All unique factors, highest powers' (always >= the largest number)."
    },
    {
      "trap_id": "dropped_non_common_factor_in_lcm",
      "trigger_pattern": "when finding LCM, learner multiplies only common primes (e.g., 40 instead of 240 for LCM of 60 and 80)",
      "feedback": "Remember the LCM rule: 'All unique factors, highest powers'. You must include prime factors that appear in only one of the numbers (like 3 in 60 = 2^2 x 3 x 5) and take the highest power of every prime!"
    },
    {
      "trap_id": "used_composite_or_one_in_prime_factorisation",
      "trigger_pattern": "submitted product contains 1 or a composite factor such as 4, 6, 8, 9",
      "feedback": "In prime factorisation, every base must be a prime number (2, 3, 5, 7, 11, ...). Break down any composite numbers further, and never include 1 as a prime factor."
    }
  ],
  "prerequisite_ids": ["gr9_num_001"],
  "fire_credit_weights": {
    "gr9_num_001": 1.0
  },
  "is_diagnostic_anchor": true
}
```

---

### `gr9_rat_001/lesson.md`
```markdown
# Dividing and Scaling Quantities in a Given Ratio

A ratio compares two or more quantities that have the **same unit**. In Grade 9, you use ratios in three key ways: simplifying ratios (including ratios containing fractions or mixed numbers), sharing a total quantity into parts, and increasing or decreasing a price or measurement in a given ratio.

## Key Vocabulary

- **Ratio ($a : b$):** A comparison between two or more quantities measured in the same unit, written with a colon (read as "$a$ to $b$").
- **Simplest Form:** A ratio written using the smallest possible whole numbers that share no common factor other than $1$ (just like simplifying a fraction).
- **Lowest Common Denominator (LCD):** The smallest common multiple of the denominators of two or more fractions, used to clear fractions when simplifying a ratio.
- **Total Parts:** The sum of all the numbers in a ratio. For the ratio $3 : 2$, there are $3 + 2 = 5$ total parts.
- **Scale Factor Fraction:** The fraction used to increase ($\frac{\text{Large Number}}{\text{Small Number}}$) or decrease ($\frac{\text{Small Number}}{\text{Large Number}}$) a quantity in a given ratio.

## Core Rules and Step-by-Step Method

### 1. Simplifying Ratios (Including Fractions and Mixed Numbers)
1. If there are mixed numbers, convert them to **improper fractions** first (for example, $1\frac{1}{2} = \frac{3}{2}$).
2. Find the **LCD** of all denominators.
3. Multiply every term in the ratio by the **LCD** to remove the fractions.
4. Divide all resulting whole numbers by their **HCF** until the ratio is in simplest form.

### 2. Dividing (Sharing) a Quantity in a Given Ratio
1. **Add the parts** of the ratio to find the **total parts**.
2. **Find the value of $1$ part** by dividing the total quantity by the total parts:
   $$\text{Value of } 1 \text{ part} = \frac{\text{Total Quantity}}{\text{Total Parts}}$$
3. **Multiply** the value of $1$ part by each share in the ratio (equivalently, calculate $\frac{\text{Share}}{\text{Total Parts}} \times \text{Total Quantity}$).
4. **Sum-Back Check:** Add all your calculated shares together. They **must** equal the original total quantity!

### 3. Increasing and Decreasing a Quantity in a Ratio
- **To increase** a value in a given ratio, multiply by the fraction that is **greater than $1$**:
  $$\text{New Value} = \frac{\text{Large Number}}{\text{Small Number}} \times \text{Original Value}$$
- **To decrease** a value in a given ratio, multiply by the fraction that is **less than $1$**:
  $$\text{New Value} = \frac{\text{Small Number}}{\text{Large Number}} \times \text{Original Value}$$

Notice the word clue: **increase** means the answer must get **bigger** (large number on top), and **decrease** means the answer must get **smaller** (small number on top).

## Worked Example 1: Dividing Money and Sharing in a Three-Part Ratio

(a) Divide $\text{R}60$ in the ratio $3 : 2$.  
(b) Share $69$ apples between horses, pigs, and goats in the ratio $15 : 5 : 3$.

**Solution:**

**(a)**

| Working Steps | Variable Ledger |
| :--- | :--- |
| **Step 1:** Calculate the total parts: | Total amount $= \text{R}60$ |
| $\text{Total parts} = 3 + 2$ | Ratio $= 3 : 2$ |
| $\text{Total parts} = 5$ | Value of $1$ part $= ?$ |
| **Step 2:** Find the value of $1$ part: | First share $= ?$ |
| $\text{Value of } 1 \text{ part} = \frac{60}{5}$ | Second share $= ?$ |
| $\text{Value of } 1 \text{ part} = \text{R}12$ | |
| **Step 3:** Calculate each share: | |
| $\text{First share} = 3 \times 12$ | |
| $\text{First share} = \text{R}36$ | |
| $\text{Second share} = 2 \times 12$ | |
| $\text{Second share} = \text{R}24$ | |
| **Step 4:** Perform the sum-back check: | |
| $36 + 24 = 60$ | |

The $\text{R}60$ is divided into **$\text{R}36$ and $\text{R}24$**.

**(b)**

| Working Steps | Variable Ledger |
| :--- | :--- |
| **Step 1:** Calculate the total parts: | Total apples $= 69$ |
| $\text{Total parts} = 15 + 5 + 3$ | Ratio (horses : pigs : goats) $= 15 : 5 : 3$ |
| $\text{Total parts} = 23$ | Value of $1$ part $= ?$ |
| **Step 2:** Find the value of $1$ part: | Horses' share $= ?$ |
| $\text{Value of } 1 \text{ part} = \frac{69}{23}$ | Pigs' share $= ?$ |
| $\text{Value of } 1 \text{ part} = 3 \text{ apples}$ | Goats' share $= ?$ |
| **Step 3:** Multiply to find each share: | |
| $\text{Horses} = 15 \times 3 = 45 \text{ apples}$ | |
| $\text{Pigs} = 5 \times 3 = 15 \text{ apples}$ | |
| $\text{Goats} = 3 \times 3 = 9 \text{ apples}$ | |
| **Step 4:** Perform the sum-back check: | |
| $45 + 15 + 9 = 69$ | |

The horses receive **$45$ apples**, the pigs receive **$15$ apples**, and the goats receive **$9$ apples**.

## Worked Example 2: Increasing and Decreasing Prices in a Ratio

(a) Increase $58$ in the ratio $4 : 5$.  
(b) The current price of petrol is $\text{R}11,90$ per litre. It is increased in the ratio $3 : 2$. What will the new price be?  
(c) The current price of oil is $\text{R}24$ per litre and it decreases in the ratio $3 : 4$. What will the new price be?

**Solution:**

**(a)** To **increase** $58$ in the ratio $4 : 5$, put the **large number** on top ($5$) and the **small number** underneath ($4$):

$$\text{New value} = \frac{5}{4} \times 58$$

$$\text{New value} = 72,5$$

Increasing $58$ in the ratio $4 : 5$ gives **$72,5$**.

**(b)**

| Working Steps | Variable Ledger |
| :--- | :--- |
| **Step 1:** Identify the operation: **increase**. | Current price $= \text{R}11,90\text{ per litre}$ |
| Put the large number ($3$) over the small number ($2$): | Ratio $= 3 : 2$ |
| $\text{New price} = \frac{3}{2} \times 11,90$ | Direction $=$ Increase |
| $\text{New price} = 17,85$ | New price $= ?$ |

The new price of petrol will be **$\text{R}17,85$ per litre**.

**(c)**

| Working Steps | Variable Ledger |
| :--- | :--- |
| **Step 1:** Identify the operation: **decrease**. | Current price $= \text{R}24\text{ per litre}$ |
| Put the small number ($3$) over the large number ($4$): | Ratio $= 3 : 4$ |
| $\text{New price} = \frac{3}{4} \times 24$ | Direction $=$ Decrease |
| $\text{New price} = 18$ | New price $= ?$ |

The new price of oil will be **$\text{R}18$ per litre**.

## Worked Example 3: Simplifying Ratios With Fractions and Mixed Numbers

Simplify each ratio to its simplest whole-number form:

(a) $\frac{2}{3} : \frac{5}{6}$  
(b) $1\frac{1}{2} : 2\frac{1}{4}$

**Solution:**

**(a)** The denominators are $3$ and $6$, so the **LCD** is $6$. Multiply both fractions by $6$:

$$\frac{2}{3} \times 6 : \frac{5}{6} \times 6$$

$$4 : 5$$

Since $4$ and $5$ share no common factor other than $1$, the simplest form is **$4 : 5$**.

**(b)** First convert the mixed numbers to improper fractions:

$$1\frac{1}{2} : 2\frac{1}{4} = \frac{3}{2} : \frac{9}{4}$$

The denominators are $2$ and $4$, so the **LCD** is $4$. Multiply both fractions by $4$:

$$\frac{3}{2} \times 4 : \frac{9}{4} \times 4$$

$$6 : 9$$

Now divide both numbers by their HCF, which is $3$:

$$\frac{6}{3} : \frac{9}{3}$$

$$2 : 3$$

The simplest form is **$2 : 3$**.

## Watch Out: Common Mistakes

### Trap 1: Flipping the Fraction When Increasing or Decreasing in a Ratio
- **Incorrect:** Calculating an **increase** of $58$ in the ratio $4 : 5$ as $\frac{4}{5} \times 58 = 46,4$.
- **Correct:** $\frac{5}{4} \times 58 = 72,5$.
- **Why this happens:** Learners simply write the first number over the second number ($4$ over $5$) without checking whether the question asks to **increase** or **decrease**. Always check your answer: if it says *increase*, your answer must be **larger** than what you started with!

### Trap 2: Dividing by One of the Ratio Parts Instead of the Total Parts
- **Incorrect:** Dividing $\text{R}60$ in the ratio $3 : 2$ by calculating $\frac{60}{3} = 20$ and $\frac{60}{2} = 30$.
- **Correct:** Add the parts first ($3 + 2 = 5$), find $1$ part ($\frac{60}{5} = \text{R}12$), and multiply ($3 \times 12 = \text{R}36$ and $2 \times 12 = \text{R}24$).
- **Why this happens:** Learners forget that the $\text{R}60$ represents **all** parts combined. Doing the **sum-back check** ($20 + 30 = 50 \neq 60$) immediately catches this error!

### Trap 3: Leaving Fractional Ratios Unsimplified or Converting Only One Side
- **Incorrect:** Simplifying $\frac{2}{3} : \frac{5}{6}$ by multiplying only $\frac{2}{3}$ by $2$ to get $\frac{4}{6} : \frac{5}{6}$ and stopping, or forgetting to divide $6 : 9$ by $3$.
- **Correct:** Multiply **both** sides by the LCD ($6$) to clear all denominators ($4 : 5$), and always divide by the HCF ($3$) at the end ($6 : 9 \rightarrow 2 : 3$).
- **Why this happens:** Learners stop as soon as the denominators match, forgetting that a simplified ratio must contain only whole numbers with an HCF of $1$.
```

### `gr9_rat_001/spec.json`
```json
{
  "node_id": "gr9_rat_001",
  "title": "Dividing and Scaling Quantities in a Given Ratio",
  "grade": 9,
  "topic": "Ratio, Rate and Proportion",
  "working_mode": "single_answer",
  "mastery_streak_required": 5,
  "streak_reset_policy": "hard_reset",
  "review_reps_required": 2,
  "grading_mode": "symbolic_exact",
  "calculator_policy": "allowed",
  "difficulty_ladder": {
    "q1_q2_fluency": {
      "description": "Dividing an amount in a 2-part whole-number ratio (e.g., R60 in 3:2) and basic increasing/decreasing of whole numbers in a ratio.",
      "task_types": [
        "divide_in_2_part_ratio_e_g_R60_in_3:2",
        "increase_or_decrease_integer_in_ratio_e_g_R24_decrease_3:4"
      ]
    },
    "q3_q4_standard": {
      "description": "Sharing in a 3-part ratio (e.g., 69 apples in 15:5:3), scaling decimal currency prices (e.g., R11,90 in 3:2), and simplifying ratios with fractions (e.g., 2/3 : 5/6).",
      "task_types": [
        "divide_in_3_part_ratio_e_g_69_in_15:5:3",
        "scale_decimal_price_in_ratio_e_g_R11,90_increase_3:2",
        "simplify_fraction_ratio_e_g_2/3:5/6"
      ]
    },
    "q5_watch_out_trap": {
      "description": "Mixed-number ratio simplification requiring LCD and final HCF reduction (e.g., 1 1/2 : 2 1/4), plus order-reversed increase/decrease traps (e.g., increase 58 in ratio 4:5 or decrease 58 in ratio 3:2 rounded to 2 decimal places).",
      "task_types": [
        "simplify_mixed_number_ratio_e_g_1_1/2:2_1/4",
        "increase_in_ascending_ratio_e_g_58_in_4:5",
        "decrease_in_descending_ratio_with_rounding_e_g_58_in_3:2"
      ]
    }
  },
  "trap_diagnostics": [
    {
      "trap_id": "inverted_scale_fraction",
      "trigger_pattern": "when increasing a value V in ratio a:b (a < b), learner submits (a/b)*V; or when decreasing V in ratio a:b (a > b), learner submits (a/b)*V",
      "feedback": "Check whether the question asked to increase or decrease! To increase, the larger number must go in the numerator (Large / Small). To decrease, the smaller number must go in the numerator (Small / Large)."
    },
    {
      "trap_id": "divided_by_single_part_instead_of_total",
      "trigger_pattern": "when sharing T in ratio a:b, learner submits T/a or T/b",
      "feedback": "Before dividing the total quantity, add all the parts in the ratio together (a + b) to get the total number of parts. Always check that your final shares add back up to the original total!"
    },
    {
      "trap_id": "unreduced_ratio_after_lcd",
      "trigger_pattern": "submitted ratio matches (m*a):(m*b) where gcd(m*a, m*b) > 1 (e.g., 6:9 instead of 2:3)",
      "feedback": "You cleared the fractions correctly using the LCD, but your ratio is not yet in simplest form! Divide both numbers by their HCF to reduce the ratio completely."
    }
  ],
  "prerequisite_ids": ["gr9_num_004"],
  "fire_credit_weights": {
    "gr9_num_004": 1.0
  },
  "is_diagnostic_anchor": true
}
```

---

## You

Keep all 5 `lesson.md` files from Batch 1 unchanged. Regenerate ONLY the 5 `spec.json` files (`gr9_num_001` through `gr9_rat_001`) so that every file conforms strictly to the updated **Strict JSON Compiler Addendum** in your System Instructions:
- Valid JSON syntax (decimal points in JSON numbers, decimal commas in display strings, double-escaped LaTeX backslashes).
- Explicit `term`, `generator_module`, and strict `calculator_policy` (ensure `gr9_num_001`, `gr9_num_002`, and `gr9_num_003` have `"calculator_policy": "forbidden"`).
- Realistic `fire_credit_weights` (`{}` for `gr9_num_001`, and `0.1`–`0.5` fractional overlap for child nodes).
- Complete per-task `ui_input_type`, `grading_mode`, `rounding`, numeric `parameters` + `constraints`, `prompt_template`, and `solution_steps_template` inside every tier of `difficulty_ladder`.

---

## AI Studio

### `gr9_num_001/spec.json`
```json
{
  "node_id": "gr9_num_001",
  "title": "Classifying Real, Irrational, Non-Real and Undefined Numbers",
  "grade": 9,
  "term": 1,
  "topic": "The Real Number System",
  "generator_module": "generators.grade9.real_number_classification",
  "working_mode": "single_answer",
  "mastery_streak_required": 5,
  "streak_reset_policy": "hard_reset",
  "review_reps_required": 2,
  "grading_mode": "set_classification",
  "calculator_policy": "forbidden",
  "difficulty_ladder": {
    "q1_q2_fluency": {
      "tasks": [
        {
          "task_id": "classify_signed_integer",
          "ui_input_type": "multi_select_chips",
          "grading_mode": "set_classification",
          "rounding": null,
          "parameters": {
            "n": {"min": -25, "max": 25, "step": 1},
            "choices": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"],
            "constraints": []
          },
          "prompt_template": "Select all number sets to which ${n}$ belongs.",
          "solution_steps_template": [
            "Check whether ${n}$ is positive, zero, or negative.",
            "If ${n} > 0$, it belongs to $\\mathbb{N}, \\mathbb{N}_0, \\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$.",
            "If ${n} = 0$, it starts in Whole Numbers and belongs to $\\mathbb{N}_0, \\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$.",
            "If ${n} < 0$, it starts in Integers and belongs to $\\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$."
          ]
        },
        {
          "task_id": "classify_fraction_or_terminating_decimal",
          "ui_input_type": "multi_select_chips",
          "grading_mode": "set_classification",
          "rounding": null,
          "parameters": {
            "num": {"min": 1, "max": 19, "step": 1},
            "den": {"choices": [2, 4, 5, 8, 10, 20, 25]},
            "display_form": {"choices": ["fraction", "terminating_decimal"]},
            "expr_latex": {"derived": "frac_or_sa_decimal(num, den, display_form)"},
            "choices": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"],
            "constraints": ["gcd(num, den) == 1", "num % den != 0"]
          },
          "prompt_template": "Select all number sets to which ${expr_latex}$ belongs.",
          "solution_steps_template": [
            "Write the number in fraction form $\\frac{a}{b}$ with integers $a$ and $b$ ($b \\neq 0$).",
            "${expr_latex} = \\frac{{num}}{{den}}$",
            "Since it is not a whole number, it does not belong to $\\mathbb{N}, \\mathbb{N}_0,$ or $\\mathbb{Z}$.",
            "Therefore, it belongs to $\\mathbb{Q}$ and $\\mathbb{R}$."
          ]
        },
        {
          "task_id": "classify_basic_irrational_surd",
          "ui_input_type": "multi_select_chips",
          "grading_mode": "set_classification",
          "rounding": null,
          "parameters": {
            "n": {"min": 2, "max": 30, "step": 1},
            "choices": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"],
            "constraints": ["not is_perfect_square(n)"]
          },
          "prompt_template": "Select all number sets to which $\\sqrt{{n}}$ belongs.",
          "solution_steps_template": [
            "Check whether ${n}$ is a perfect square.",
            "Since ${n}$ is not a perfect square, $\\sqrt{{n}}$ is a non-terminating, non-recurring decimal.",
            "Therefore, $\\sqrt{{n}}$ belongs to $\\mathbb{Q}'$ and $\\mathbb{R}$."
          ]
        }
      ]
    },
    "q3_q4_standard": {
      "tasks": [
        {
          "task_id": "classify_simplifiable_root_quotient",
          "ui_input_type": "multi_select_chips",
          "grading_mode": "set_classification",
          "rounding": null,
          "parameters": {
            "k": {"min": 2, "max": 5, "step": 1},
            "s": {"min": 2, "max": 6, "step": 1},
            "num": {"derived": "k * s * s"},
            "choices": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"],
            "constraints": []
          },
          "prompt_template": "Simplify first, then select all number sets to which $\\sqrt{\\frac{{num}}{{k}}}$ belongs.",
          "solution_steps_template": [
            "Simplify the fraction inside the square root first:",
            "$\\sqrt{\\frac{{num}}{{k}}} = \\sqrt{{s}^2}$",
            "$\\sqrt{{s}^2} = {s}$",
            "Since ${s}$ is a positive counting number, it belongs to $\\mathbb{N}, \\mathbb{N}_0, \\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$."
          ]
        },
        {
          "task_id": "classify_root_in_denominator",
          "ui_input_type": "multi_select_chips",
          "grading_mode": "set_classification",
          "rounding": null,
          "parameters": {
            "s": {"min": 2, "max": 7, "step": 1},
            "sq": {"derived": "s * s"},
            "choices": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"],
            "constraints": []
          },
          "prompt_template": "Simplify first, then select all number sets to which $\\frac{1}{\\sqrt{{sq}}}$ belongs.",
          "solution_steps_template": [
            "Evaluate the square root in the denominator:",
            "$\\frac{1}{\\sqrt{{sq}}} = \\frac{1}{{s}}$",
            "Since $\\frac{1}{{s}}$ is a simplified fraction of integers with ${s} \\neq 0$, it belongs to $\\mathbb{Q}$ and $\\mathbb{R}$."
          ]
        },
        {
          "task_id": "classify_recurring_decimal_or_zero_numerator",
          "ui_input_type": "multi_select_chips",
          "grading_mode": "set_classification",
          "rounding": null,
          "parameters": {
            "whole": {"min": 0, "max": 12, "step": 1},
            "rep": {"min": 12, "max": 89, "step": 1},
            "den": {"min": 2, "max": 19, "step": 1},
            "variant": {"choices": ["recurring_decimal", "zero_over_den"]},
            "expr_latex": {"derived": "f'{whole},\\\\overline{{{rep}}}' if variant == 'recurring_decimal' else f'\\\\frac{{0}}{{{den}}}'"},
            "choices": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"],
            "constraints": ["rep % 11 != 0"]
          },
          "prompt_template": "Select all number sets to which ${expr_latex}$ belongs.",
          "solution_steps_template": [
            "For a recurring decimal ${whole},\\overline{{rep}}$, the repeating pattern means it can be written as $\\frac{a}{b}$, so it belongs to $\\mathbb{Q}$ and $\\mathbb{R}$.",
            "For $\\frac{0}{{den}}$, zero divided by any non-zero integer equals $0$.",
            "$\\frac{0}{{den}} = 0$",
            "Zero belongs to $\\mathbb{N}_0, \\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$ (and not $\\mathbb{N}$)."
          ]
        }
      ]
    },
    "q5_watch_out_trap": {
      "tasks": [
        {
          "task_id": "classify_non_real_vs_odd_root_negative",
          "ui_input_type": "multi_select_chips",
          "grading_mode": "set_classification",
          "rounding": null,
          "parameters": {
            "base": {"min": 2, "max": 5, "step": 1},
            "rad_even": {"min": 2, "max": 25, "step": 1},
            "rad_odd": {"derived": "base * base * base"},
            "root_type": {"choices": ["even_square_root", "odd_cube_root"]},
            "expr_latex": {"derived": "f'\\\\sqrt{{-{rad_even}}}' if root_type == 'even_square_root' else f'\\\\sqrt[3]{{-{rad_odd}}}'"},
            "choices": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"],
            "constraints": []
          },
          "prompt_template": "Select the correct classification for ${expr_latex}$.",
          "solution_steps_template": [
            "Check the root index on ${expr_latex}$.",
            "An even root (square root) of a negative number has no real solution because $(-) \\times (-) = +$ and $(+) \\times (+) = +$, so $\\sqrt{-{rad_even}}$ is Non-Real.",
            "An odd root (cube root) of a negative number is real: $\\sqrt[3]{-{rad_odd}} = -{base}$, which belongs to $\\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$."
          ]
        },
        {
          "task_id": "classify_division_by_zero",
          "ui_input_type": "multi_select_chips",
          "grading_mode": "set_classification",
          "rounding": null,
          "parameters": {
            "num": {"min": 1, "max": 24, "step": 1},
            "choices": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"],
            "constraints": []
          },
          "prompt_template": "Select the correct classification for $\\frac{{num}}{0}$.",
          "solution_steps_template": [
            "Inspect the denominator of $\\frac{{num}}{0}$.",
            "The denominator is $0$, and division by zero is not permitted in mathematics.",
            "Therefore, $\\frac{{num}}{0}$ is Undefined."
          ]
        },
        {
          "task_id": "classify_terminating_pi_lookalike",
          "ui_input_type": "multi_select_chips",
          "grading_mode": "set_classification",
          "rounding": null,
          "parameters": {
            "decimal_str": {"choices": ["3,1415", "3,14", "3,142", "3,1416"]},
            "choices": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"],
            "constraints": []
          },
          "prompt_template": "Select all number sets to which ${decimal_str}$ belongs.",
          "solution_steps_template": [
            "Check whether ${decimal_str}$ continues forever without repeating, or stops.",
            "There are no ellipsis dots ($\\dots$), so ${decimal_str}$ is a terminating decimal.",
            "Every terminating decimal can be written as a fraction $\\frac{a}{b}$ with $a, b \\in \\mathbb{Z}$ and $b \\neq 0$.",
            "Therefore, ${decimal_str}$ belongs to $\\mathbb{Q}$ and $\\mathbb{R}$ (it is not $\\pi$)."
          ]
        }
      ]
    }
  },
  "trap_diagnostics": [
    {
      "trap_id": "zero_numerator_as_undefined",
      "applies_to_tasks": ["classify_recurring_decimal_or_zero_numerator"],
      "trigger_condition": "variant == 'zero_over_den' and 'Undefined' in selected_sets",
      "feedback": "Check where the zero is! Zero divided by a non-zero number equals 0, which belongs to N0, Z, Q, and R. Division is only Undefined when 0 is in the denominator."
    },
    {
      "trap_id": "terminating_decimal_as_irrational",
      "applies_to_tasks": ["classify_terminating_pi_lookalike", "classify_fraction_or_terminating_decimal"],
      "trigger_condition": "\"Q'\" in selected_sets",
      "feedback": "Look closely at the decimal: it stops and has no trailing dots (...). Every terminating decimal can be written as a fraction of integers, so it is Rational (Q), not irrational!"
    },
    {
      "trap_id": "odd_root_negative_as_non_real",
      "applies_to_tasks": ["classify_non_real_vs_odd_root_negative"],
      "trigger_condition": "root_type == 'odd_cube_root' and 'Non-Real' in selected_sets",
      "feedback": "Check the root index! Only even roots (such as square roots) of negative numbers are Non-Real. A cube root of a negative number is negative and Real (Z, Q, R)."
    },
    {
      "trap_id": "zero_included_in_natural_numbers",
      "applies_to_tasks": ["classify_signed_integer", "classify_recurring_decimal_or_zero_numerator"],
      "trigger_condition": "simplified_value == 0 and 'N' in selected_sets",
      "feedback": "Remember that Natural Numbers (N) start at 1: {1; 2; 3; ...}. Zero starts in Whole Numbers (N0) and also belongs to Z, Q, and R, but not N."
    }
  ],
  "prerequisite_ids": [],
  "fire_credit_weights": {},
  "is_diagnostic_anchor": true
}
```

### `gr9_num_002/spec.json`
```json
{
  "node_id": "gr9_num_002",
  "title": "Bounding Irrational Surds Between Consecutive Integers",
  "grade": 9,
  "term": 1,
  "topic": "The Real Number System",
  "generator_module": "generators.grade9.surd_bounding",
  "working_mode": "single_answer",
  "mastery_streak_required": 5,
  "streak_reset_policy": "hard_reset",
  "review_reps_required": 2,
  "grading_mode": "integer_bounds",
  "calculator_policy": "forbidden",
  "difficulty_ladder": {
    "q1_q2_fluency": {
      "tasks": [
        {
          "task_id": "bound_small_square_root",
          "ui_input_type": "two_box_bounds",
          "grading_mode": "integer_bounds",
          "rounding": null,
          "parameters": {
            "k": {"min": 1, "max": 6, "step": 1},
            "n": {"min": 2, "max": 48, "step": 1},
            "low_sq": {"derived": "k * k"},
            "high_sq": {"derived": "(k + 1) * (k + 1)"},
            "k_next": {"derived": "k + 1"},
            "constraints": ["k * k < n", "n < (k + 1) * (k + 1)"]
          },
          "prompt_template": "Between which two consecutive integers does $\\sqrt{{n}}$ lie? Enter the lower and upper integers.",
          "solution_steps_template": [
            "Find the nearest perfect squares below and above ${n}$, which are ${low_sq}$ and ${high_sq}$.",
            "Write the square root inequality: $\\sqrt{{low_sq}} < \\sqrt{{n}} < \\sqrt{{high_sq}}$.",
            "Simplify the perfect squares: ${k} < \\sqrt{{n}} < {k_next}$.",
            "Therefore, $\\sqrt{{n}}$ lies between ${k}$ and ${k_next}$."
          ]
        }
      ]
    },
    "q3_q4_standard": {
      "tasks": [
        {
          "task_id": "bound_medium_square_root",
          "ui_input_type": "two_box_bounds",
          "grading_mode": "integer_bounds",
          "rounding": null,
          "parameters": {
            "k": {"min": 7, "max": 11, "step": 1},
            "n": {"min": 50, "max": 143, "step": 1},
            "low_sq": {"derived": "k * k"},
            "high_sq": {"derived": "(k + 1) * (k + 1)"},
            "k_next": {"derived": "k + 1"},
            "constraints": ["k * k < n", "n < (k + 1) * (k + 1)"]
          },
          "prompt_template": "Determine the two consecutive integers between which $\\sqrt{{n}}$ lies.",
          "solution_steps_template": [
            "Identify the nearest perfect squares around ${n}$: ${k}^2 = {low_sq}$ and ${k_next}^2 = {high_sq}$.",
            "Write the inequality with square roots: $\\sqrt{{low_sq}} < \\sqrt{{n}} < \\sqrt{{high_sq}}$.",
            "Simplify the outer square roots: ${k} < \\sqrt{{n}} < {k_next}$.",
            "Therefore, $\\sqrt{{n}}$ lies between ${k}$ and ${k_next}$."
          ]
        }
      ]
    },
    "q5_watch_out_trap": {
      "tasks": [
        {
          "task_id": "bound_near_boundary_surd",
          "ui_input_type": "two_box_bounds",
          "grading_mode": "integer_bounds",
          "rounding": null,
          "parameters": {
            "boundary": {"min": 3, "max": 13, "step": 1},
            "offset": {"choices": [-2, -1, 1, 2]},
            "n": {"derived": "boundary * boundary + offset"},
            "k": {"derived": "boundary - 1 if offset < 0 else boundary"},
            "k_next": {"derived": "k + 1"},
            "low_sq": {"derived": "k * k"},
            "high_sq": {"derived": "(k + 1) * (k + 1)"},
            "constraints": ["not is_perfect_square(n)", "k * k < n", "n < (k + 1) * (k + 1)"]
          },
          "prompt_template": "Without using a calculator, find the two consecutive integers between which $\\sqrt{{n}}$ lies.",
          "solution_steps_template": [
            "Notice that ${n}$ sits very close to the perfect square ${boundary}^2$, so check both sides carefully.",
            "The nearest perfect squares enclosing ${n}$ are ${low_sq}$ and ${high_sq}$.",
            "$\\sqrt{{low_sq}} < \\sqrt{{n}} < \\sqrt{{high_sq}}$",
            "${k} < \\sqrt{{n}} < {k_next}$"
          ]
        },
        {
          "task_id": "select_correct_surd_inequality",
          "ui_input_type": "single_select_mcq",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "k": {"min": 3, "max": 10, "step": 1},
            "n": {"min": 10, "max": 120, "step": 1},
            "low_sq": {"derived": "k * k"},
            "high_sq": {"derived": "(k + 1) * (k + 1)"},
            "k_next": {"derived": "k + 1"},
            "n_minus_1": {"derived": "n - 1"},
            "n_plus_1": {"derived": "n + 1"},
            "choices": [
              "${k} < \\sqrt{{n}} < {k_next}$",
              "${low_sq} < \\sqrt{{n}} < {high_sq}$",
              "${n_minus_1} < \\sqrt{{n}} < {n_plus_1}$",
              "${k} > \\sqrt{{n}} > {k_next}$"
            ],
            "constraints": ["k * k < n", "n < (k + 1) * (k + 1)"]
          },
          "prompt_template": "Which statement correctly shows the two consecutive integers between which $\\sqrt{{n}}$ lies?",
          "solution_steps_template": [
            "Bracket ${n}$ between the nearest perfect squares: ${low_sq} < {n} < {high_sq}$.",
            "Take the square root of each part: $\\sqrt{{low_sq}} < \\sqrt{{n}} < \\sqrt{{high_sq}}$.",
            "Simplify the perfect squares: ${k} < \\sqrt{{n}} < {k_next}$."
          ]
        }
      ]
    }
  },
  "trap_diagnostics": [
    {
      "trap_id": "forgot_to_take_square_root",
      "applies_to_tasks": ["bound_small_square_root", "bound_medium_square_root", "bound_near_boundary_surd", "select_correct_surd_inequality"],
      "trigger_condition": "lower_bound == k*k and upper_bound == (k + 1)*(k + 1)",
      "feedback": "You found the nearest perfect squares, which is Step 1! Now complete Step 3 by taking the square root of both outer numbers to get consecutive integers."
    },
    {
      "trap_id": "bounded_radicand_directly",
      "applies_to_tasks": ["bound_small_square_root", "bound_medium_square_root", "bound_near_boundary_surd", "select_correct_surd_inequality"],
      "trigger_condition": "lower_bound == n - 1 and upper_bound == n + 1",
      "feedback": "Careful: you bounded the number inside the root instead of the square root itself! Bracket the radicand between perfect squares first, then simplify their square roots."
    },
    {
      "trap_id": "reversed_inequality_sign",
      "applies_to_tasks": ["select_correct_surd_inequality"],
      "trigger_condition": "selected_choice == f'${k} > \\\\sqrt{{{n}}} > {k_next}$'",
      "feedback": "Check the direction of the inequality signs! Because the lower integer is smaller than the surd, use the less-than symbol (<) pointing towards the smaller number."
    }
  ],
  "prerequisite_ids": ["gr9_num_001"],
  "fire_credit_weights": {
    "gr9_num_001": 0.25
  },
  "is_diagnostic_anchor": false
}
```

### `gr9_num_003/spec.json`
```json
{
  "node_id": "gr9_num_003",
  "title": "Number Properties and Distributive Bracket Traps",
  "grade": 9,
  "term": 1,
  "topic": "Properties of Real Numbers",
  "generator_module": "generators.grade9.number_properties_and_distribution",
  "working_mode": "single_answer",
  "mastery_streak_required": 5,
  "streak_reset_policy": "hard_reset",
  "review_reps_required": 2,
  "grading_mode": "symbolic_exact",
  "calculator_policy": "forbidden",
  "difficulty_ladder": {
    "q1_q2_fluency": {
      "tasks": [
        {
          "task_id": "evaluate_identity_or_zero_rule",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 2, "max": 95, "step": 1},
            "rule_type": {"choices": ["plus_zero", "times_one", "times_zero"]},
            "expr_latex": {"derived": "f'{a} + 0' if rule_type == 'plus_zero' else (f'{a} \\\\times 1' if rule_type == 'times_one' else f'{a} \\\\times 0')"},
            "expected": {"derived": "a if rule_type in ['plus_zero', 'times_one'] else 0"},
            "constraints": []
          },
          "prompt_template": "Evaluate: ${expr_latex}$",
          "solution_steps_template": [
            "Check the operation and whether $0$ or $1$ is used.",
            "${expr_latex} = {expected}$"
          ]
        },
        {
          "task_id": "identify_number_property",
          "ui_input_type": "single_select_mcq",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 2, "max": 12, "step": 1},
            "b": {"min": 2, "max": 12, "step": 1},
            "c": {"min": 2, "max": 12, "step": 1},
            "target_property": {"choices": ["Commutative Property", "Associative Property", "Distributive Property", "Identity Element for Addition"]},
            "choices": ["Commutative Property", "Associative Property", "Distributive Property", "Identity Element for Addition"],
            "constraints": ["a != b", "b != c", "a != c"]
          },
          "prompt_template": "Which number property is illustrated by the statement generated for $a={a}, b={b}, c={c}$?",
          "solution_steps_template": [
            "Compare the left-hand side and right-hand side to see whether order changed (Commutative), grouping brackets moved (Associative), a bracket was multiplied out (Distributive), or $0$ was added (Identity).",
            "The property shown is {target_property}."
          ]
        },
        {
          "task_id": "expand_left_distribution",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 2, "max": 9, "step": 1},
            "b": {"min": 1, "max": 12, "step": 1},
            "var": {"choices": ["x", "y", "m", "p"]},
            "prod": {"derived": "a * b"},
            "constraints": []
          },
          "prompt_template": "Expand using the distributive property: ${a}({var} + {b})$",
          "solution_steps_template": [
            "Multiply every term inside the bracket by ${a}$:",
            "${a}({var} + {b}) = {a} \\times {var} + {a} \\times {b}$",
            "${a}({var} + {b}) = {a}{var} + {prod}$"
          ]
        }
      ]
    },
    "q3_q4_standard": {
      "tasks": [
        {
          "task_id": "expand_right_distribution",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 2, "max": 9, "step": 1},
            "b": {"min": 1, "max": 12, "step": 1},
            "var": {"choices": ["x", "y", "a", "k"]},
            "prod": {"derived": "a * b"},
            "constraints": ["var != 'a' or a != 1"]
          },
          "prompt_template": "Expand using the distributive property: $({var} + {b}){a}$",
          "solution_steps_template": [
            "Even when ${a}$ is written on the right of the bracket, multiply every term inside by ${a}$:",
            "$({var} + {b}){a} = {var} \\times {a} + {b} \\times {a}$",
            "$({var} + {b}){a} = {a}{var} + {prod}$"
          ]
        },
        {
          "task_id": "expand_and_collect_like_terms",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 2, "max": 7, "step": 1},
            "b": {"min": 1, "max": 9, "step": 1},
            "c": {"min": 1, "max": 15, "step": 1},
            "var": {"choices": ["x", "y", "n"]},
            "ab": {"derived": "a * b"},
            "const_sum": {"derived": "a * b + c"},
            "constraints": []
          },
          "prompt_template": "Expand and simplify: ${a}({var} + {b}) + {c}$",
          "solution_steps_template": [
            "First multiply ${a}$ into the bracket:",
            "${a}({var} + {b}) + {c} = {a}{var} + {ab} + {c}$",
            "Collect the constant like terms:",
            "${a}({var} + {b}) + {c} = {a}{var} + {const_sum}$"
          ]
        }
      ]
    },
    "q5_watch_out_trap": {
      "tasks": [
        {
          "task_id": "simplify_addition_outside_bracket",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 2, "max": 12, "step": 1},
            "b": {"min": 1, "max": 12, "step": 1},
            "var": {"choices": ["x", "y", "m"]},
            "const_sum": {"derived": "a + b"},
            "constraints": []
          },
          "prompt_template": "Simplify carefully: ${a} + ({var} + {b})$",
          "solution_steps_template": [
            "Notice the $+$ sign between ${a}$ and the bracket, so ${a}$ does not multiply the bracket.",
            "${a} + ({var} + {b}) = {a} + {var} + {b}$",
            "${a} + ({var} + {b}) = {var} + {const_sum}$"
          ]
        },
        {
          "task_id": "evaluate_zero_division_contrast",
          "ui_input_type": "single_select_mcq",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 2, "max": 25, "step": 1},
            "form": {"choices": ["zero_over_a", "a_over_zero"]},
            "expr_latex": {"derived": "f'\\\\frac{{0}}{{{a}}}' if form == 'zero_over_a' else f'\\\\frac{{{a}}}{{0}}'"},
            "choices": ["$0$", "${a}$", "Undefined", "$1$"],
            "constraints": []
          },
          "prompt_template": "Evaluate ${expr_latex}$:",
          "solution_steps_template": [
            "Check whether $0$ is in the numerator or the denominator.",
            "Zero divided by a non-zero number equals $0$, whereas any number divided by $0$ is Undefined."
          ]
        },
        {
          "task_id": "expand_coefficient_inside_bracket",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 2, "max": 8, "step": 1},
            "coeff": {"min": 2, "max": 5, "step": 1},
            "b": {"min": 1, "max": 9, "step": 1},
            "var": {"choices": ["x", "y"]},
            "first_coeff": {"derived": "a * coeff"},
            "second_const": {"derived": "a * b"},
            "constraints": []
          },
          "prompt_template": "Expand and simplify: ${a}({coeff}{var} + {b})$",
          "solution_steps_template": [
            "Multiply both ${coeff}{var}$ and ${b}$ by ${a}$:",
            "${a}({coeff}{var} + {b}) = {a} \\times {coeff}{var} + {a} \\times {b}$",
            "${a}({coeff}{var} + {b}) = {first_coeff}{var} + {second_const}$"
          ]
        }
      ]
    }
  },
  "trap_diagnostics": [
    {
      "trap_id": "distributed_across_plus_sign",
      "applies_to_tasks": ["simplify_addition_outside_bracket"],
      "trigger_condition": "submitted_expr == a * var + a * b",
      "feedback": "Check the sign in front of the bracket! In a + (x + b), there is a '+' sign between a and the bracket, so you are adding, not multiplying by a."
    },
    {
      "trap_id": "dropped_second_term_distribution",
      "applies_to_tasks": ["expand_left_distribution", "expand_right_distribution", "expand_coefficient_inside_bracket"],
      "trigger_condition": "submitted_expr == a * coeff * var + b (or a * var + b)",
      "feedback": "You multiplied the first term inside the bracket, but forgot to multiply the second term! Multiply every term inside the bracket by the number outside."
    },
    {
      "trap_id": "zero_identity_confusion",
      "applies_to_tasks": ["evaluate_identity_or_zero_rule"],
      "trigger_condition": "(rule_type == 'plus_zero' and submitted_expr == 0) or (rule_type == 'times_zero' and submitted_expr == a)",
      "feedback": "Check the operation sign! Adding 0 keeps a number the same (a + 0 = a), while multiplying by 0 always produces 0 (a x 0 = 0)."
    }
  ],
  "prerequisite_ids": ["gr9_num_001"],
  "fire_credit_weights": {
    "gr9_num_001": 0.2
  },
  "is_diagnostic_anchor": false
}
```

### `gr9_num_004/spec.json`
```json
{
  "node_id": "gr9_num_004",
  "title": "Prime Factorisation (Ladder Method), HCF and LCM",
  "grade": 9,
  "term": 1,
  "topic": "Whole Numbers, Factors and Multiples",
  "generator_module": "generators.grade9.prime_factorisation_hcf_lcm",
  "working_mode": "single_answer",
  "mastery_streak_required": 5,
  "streak_reset_policy": "hard_reset",
  "review_reps_required": 2,
  "grading_mode": "symbolic_exact",
  "calculator_policy": "forbidden",
  "difficulty_ladder": {
    "q1_q2_fluency": {
      "tasks": [
        {
          "task_id": "prime_factorise_exponential",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "e2": {"min": 1, "max": 3, "step": 1},
            "e3": {"min": 0, "max": 2, "step": 1},
            "e5": {"min": 0, "max": 2, "step": 1},
            "e7": {"min": 0, "max": 1, "step": 1},
            "n": {"derived": "(2 ** e2) * (3 ** e3) * (5 ** e5) * (7 ** e7)"},
            "constraints": ["24 <= n <= 360", "e2 + e3 + e5 + e7 >= 3"]
          },
          "prompt_template": "Use the Ladder Method to write ${n}$ as a product of its prime factors in exponential form.",
          "solution_steps_template": [
            "Start dividing ${n}$ by the smallest prime factor ($2$, then $3$, then $5$, then $7$) until you reach $1$.",
            "Group repeated prime factors using exponents.",
            "${n} = 2^{e2} \\times 3^{e3} \\times 5^{e5} \\times 7^{e7}$ (omitting any prime with exponent $0$)."
          ]
        },
        {
          "task_id": "hcf_two_numbers",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 12, "max": 120, "step": 1},
            "b": {"min": 12, "max": 120, "step": 1},
            "hcf": {"derived": "gcd(a, b)"},
            "constraints": ["a != b", "gcd(a, b) > 1", "max_prime_factor(a) <= 7", "max_prime_factor(b) <= 7"]
          },
          "prompt_template": "Find the HCF of ${a}$ and ${b}$ using prime factorisation.",
          "solution_steps_template": [
            "Write ${a}$ and ${b}$ in prime factor exponential form using the Ladder Method.",
            "Apply the HCF rule: common factors, smallest power.",
            "$\\text{HCF} = {hcf}$"
          ]
        },
        {
          "task_id": "lcm_two_numbers",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 10, "max": 60, "step": 1},
            "b": {"min": 10, "max": 60, "step": 1},
            "lcm_val": {"derived": "lcm(a, b)"},
            "constraints": ["a != b", "lcm(a, b) <= 240", "max_prime_factor(a) <= 5", "max_prime_factor(b) <= 5"]
          },
          "prompt_template": "Find the LCM of ${a}$ and ${b}$ using prime factorisation.",
          "solution_steps_template": [
            "Write ${a}$ and ${b}$ in prime factor exponential form using the Ladder Method.",
            "Apply the LCM rule: all unique factors, highest powers.",
            "$\\text{LCM} = {lcm_val}$"
          ]
        }
      ]
    },
    "q3_q4_standard": {
      "tasks": [
        {
          "task_id": "hcf_three_numbers",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 20, "max": 150, "step": 5},
            "b": {"min": 20, "max": 150, "step": 5},
            "c": {"min": 20, "max": 150, "step": 5},
            "hcf": {"derived": "gcd(gcd(a, b), c)"},
            "constraints": ["len({a, b, c}) == 3", "gcd(gcd(a, b), c) >= 5", "max_prime_factor(a) <= 7", "max_prime_factor(b) <= 7", "max_prime_factor(c) <= 7"]
          },
          "prompt_template": "Find the HCF of ${a}$, ${b}$, and ${c}$ using prime factorisation.",
          "solution_steps_template": [
            "Use the Ladder Method to write ${a}$, ${b}$, and ${c}$ as products of prime factors in exponential form.",
            "Identify only the prime bases that appear in all three numbers and pick the smallest exponent of each.",
            "$\\text{HCF} = {hcf}$"
          ]
        },
        {
          "task_id": "lcm_three_numbers",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 10, "max": 45, "step": 5},
            "b": {"min": 10, "max": 45, "step": 5},
            "c": {"min": 10, "max": 45, "step": 5},
            "lcm_val": {"derived": "lcm(lcm(a, b), c)"},
            "constraints": ["len({a, b, c}) == 3", "lcm(lcm(a, b), c) <= 360", "max_prime_factor(a) <= 5", "max_prime_factor(b) <= 5", "max_prime_factor(c) <= 5"]
          },
          "prompt_template": "Find the LCM of ${a}$, ${b}$, and ${c}$ using prime factorisation.",
          "solution_steps_template": [
            "Use the Ladder Method to write ${a}$, ${b}$, and ${c}$ as products of prime factors in exponential form.",
            "List every unique prime factor and choose the highest exponent for each.",
            "$\\text{LCM} = {lcm_val}$"
          ]
        }
      ]
    },
    "q5_watch_out_trap": {
      "tasks": [
        {
          "task_id": "lcm_asymmetric_unique_factors",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 15, "max": 90, "step": 5},
            "b": {"min": 16, "max": 96, "step": 4},
            "lcm_val": {"derived": "lcm(a, b)"},
            "constraints": ["a != b", "a % 3 == 0", "b % 3 != 0", "v2(b) > v2(a)", "max_prime_factor(a) <= 5", "max_prime_factor(b) <= 5"]
          },
          "prompt_template": "Calculate the LCM of ${a}$ and ${b}$ using prime factorisation.",
          "solution_steps_template": [
            "Prime factorise ${a}$ and ${b}$ into exponential form.",
            "Include every unique prime factor (even $3$, which appears only in ${a}$) and take the highest exponent of each.",
            "$\\text{LCM} = {lcm_val}$"
          ]
        },
        {
          "task_id": "hcf_single_common_prime",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "p_common": {"choices": [2, 3, 5]},
            "q1": {"choices": [3, 7]},
            "q2": {"choices": [2, 5]},
            "e1": {"min": 1, "max": 2, "step": 1},
            "e2": {"min": 2, "max": 3, "step": 1},
            "a": {"derived": "p_common * (q1 ** e1)"},
            "b": {"derived": "p_common * (q2 ** e2)"},
            "constraints": ["q1 != q2", "p_common != q1", "p_common != q2"]
          },
          "prompt_template": "Find the HCF of ${a}$ and ${b}$ using prime factorisation.",
          "solution_steps_template": [
            "Prime factorise ${a}$ and ${b}$ using the Ladder Method.",
            "Select only the common prime factor ${p_common}$ with its smallest exponent ($1$).",
            "$\\text{HCF} = {p_common}$"
          ]
        },
        {
          "task_id": "prime_factorise_with_larger_primes",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "p1": {"choices": [2, 3]},
            "p2": {"choices": [3, 5, 7]},
            "p3": {"choices": [11, 13]},
            "n": {"derived": "p1 * p2 * p3"},
            "constraints": ["p1 < p2", "p2 < p3"]
          },
          "prompt_template": "Write ${n}$ as a product of its prime factors using the Ladder Method.",
          "solution_steps_template": [
            "Divide ${n}$ by the smallest prime factor ${p1}$, then ${p2}$, and finally ${p3}$.",
            "${n} = {p1} \\times {p2} \\times {p3}$"
          ]
        }
      ]
    }
  },
  "trap_diagnostics": [
    {
      "trap_id": "swapped_hcf_and_lcm_rules",
      "applies_to_tasks": ["hcf_two_numbers", "lcm_two_numbers", "hcf_three_numbers", "lcm_three_numbers", "hcf_single_common_prime"],
      "trigger_condition": "(asked_metric == 'HCF' and submitted_val == lcm(inputs)) or (asked_metric == 'LCM' and submitted_val == gcd(inputs))",
      "feedback": "Check which one was asked! HCF uses 'Common factors, smallest power' (at most the smallest given number). LCM uses 'All unique factors, highest powers' (at least the largest given number)."
    },
    {
      "trap_id": "dropped_non_common_factor_in_lcm",
      "applies_to_tasks": ["lcm_two_numbers", "lcm_three_numbers", "lcm_asymmetric_unique_factors"],
      "trigger_condition": "submitted_val < max(inputs) or (submitted_val % a != 0 or submitted_val % b != 0)",
      "feedback": "Remember the LCM rule: 'All unique factors, highest powers'. You must include prime factors that appear in only one number and take the highest exponent of every prime."
    },
    {
      "trap_id": "used_composite_or_one_in_prime_factorisation",
      "applies_to_tasks": ["prime_factorise_exponential", "prime_factorise_with_larger_primes"],
      "trigger_condition": "product_equals_n and contains_non_prime_base(submitted_expr)",
      "feedback": "In prime factorisation, every base must be a prime number (2, 3, 5, 7, 11, 13, ...). Break down any composite bases further, and never include 1 as a prime factor."
    }
  ],
  "prerequisite_ids": ["gr9_num_001"],
  "fire_credit_weights": {
    "gr9_num_001": 0.15
  },
  "is_diagnostic_anchor": true
}
```

### `gr9_rat_001/spec.json`
```json
{
  "node_id": "gr9_rat_001",
  "title": "Dividing and Scaling Quantities in a Given Ratio",
  "grade": 9,
  "term": 1,
  "topic": "Ratio, Rate and Proportion",
  "generator_module": "generators.grade9.ratios_divide_and_scale",
  "working_mode": "single_answer",
  "mastery_streak_required": 5,
  "streak_reset_policy": "hard_reset",
  "review_reps_required": 2,
  "grading_mode": "symbolic_exact",
  "calculator_policy": "allowed",
  "difficulty_ladder": {
    "q1_q2_fluency": {
      "tasks": [
        {
          "task_id": "divide_amount_two_part_ratio",
          "ui_input_type": "multi_part_inputs",
          "grading_mode": "currency_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "a": {"min": 2, "max": 7, "step": 1},
            "b": {"min": 2, "max": 7, "step": 1},
            "unit_val": {"min": 5, "max": 25, "step": 1},
            "total_parts": {"derived": "a + b"},
            "total": {"derived": "unit_val * (a + b)"},
            "share_1": {"derived": "a * unit_val"},
            "share_2": {"derived": "b * unit_val"},
            "constraints": ["gcd(a, b) == 1", "a != b", "total % (a + b) == 0"]
          },
          "prompt_template": "Divide $\\text{R}{total}$ in the ratio ${a} : {b}$. Enter the first and second shares in Rands.",
          "variable_ledger_template": [
            "Total amount = R{total}",
            "Ratio = {a} : {b}",
            "Total parts = {total_parts}",
            "Value of 1 part = ?",
            "First share = ?",
            "Second share = ?"
          ],
          "solution_steps_template": [
            "Total parts = {a} + {b} = {total_parts}",
            "$\\text{Value of } 1 \\text{ part} = \\frac{{total}}{{total_parts}}$",
            "$\\text{Value of } 1 \\text{ part} = \\text{R}{unit_val}$",
            "$\\text{First share} = {a} \\times {unit_val} = \\text{R}{share_1}$",
            "$\\text{Second share} = {b} \\times {unit_val} = \\text{R}{share_2}$",
            "$\\text{Check: } {share_1} + {share_2} = {total}$"
          ]
        },
        {
          "task_id": "scale_integer_in_ratio",
          "ui_input_type": "math_input",
          "grading_mode": "numeric_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.01},
          "parameters": {
            "direction": {"choices": ["increase", "decrease"]},
            "small": {"min": 2, "max": 7, "step": 1},
            "large": {"min": 3, "max": 9, "step": 1},
            "k": {"min": 4, "max": 20, "step": 1},
            "original": {"derived": "small * k if direction == 'increase' else large * k"},
            "num": {"derived": "large if direction == 'increase' else small"},
            "den": {"derived": "small if direction == 'increase' else large"},
            "ratio_str": {"derived": "f'{small}:{large}' if direction == 'increase' else f'{small}:{large}'"},
            "result": {"derived": "(num * original) / den"},
            "constraints": ["gcd(small, large) == 1", "small < large"]
          },
          "prompt_template": "{direction} ${original}$ in the ratio ${ratio_str}$.",
          "solution_steps_template": [
            "Because we must {direction} the value, place ${num}$ in the numerator and ${den}$ in the denominator.",
            "$\\text{New value} = \\frac{{num}}{{den}} \\times {original}$",
            "$\\text{New value} = {result}$"
          ]
        }
      ]
    },
    "q3_q4_standard": {
      "tasks": [
        {
          "task_id": "share_three_part_ratio",
          "ui_input_type": "multi_part_inputs",
          "grading_mode": "numeric_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.01},
          "parameters": {
            "a": {"min": 3, "max": 15, "step": 1},
            "b": {"min": 2, "max": 9, "step": 1},
            "c": {"min": 2, "max": 7, "step": 1},
            "unit_val": {"min": 2, "max": 12, "step": 1},
            "total_parts": {"derived": "a + b + c"},
            "total": {"derived": "unit_val * (a + b + c)"},
            "share_a": {"derived": "a * unit_val"},
            "share_b": {"derived": "b * unit_val"},
            "share_c": {"derived": "c * unit_val"},
            "constraints": ["gcd(gcd(a, b), c) == 1", "total % (a + b + c) == 0"]
          },
          "prompt_template": "Share ${total}$ apples between three groups in the ratio ${a} : {b} : {c}$. Enter the three shares in order.",
          "variable_ledger_template": [
            "Total apples = {total}",
            "Ratio = {a} : {b} : {c}",
            "Total parts = {total_parts}",
            "Value of 1 part = ?",
            "Shares = ?, ?, ?"
          ],
          "solution_steps_template": [
            "$\\text{Total parts} = {a} + {b} + {c}$",
            "$\\text{Total parts} = {total_parts}$",
            "$\\text{Value of } 1 \\text{ part} = \\frac{{total}}{{total_parts}}$",
            "$\\text{Value of } 1 \\text{ part} = {unit_val}$",
            "$\\text{Shares: } {share_a}, {share_b}, \\text{ and } {share_c} \\text{ apples}$",
            "$\\text{Check: } {share_a} + {share_b} + {share_c} = {total}$"
          ]
        },
        {
          "task_id": "scale_decimal_price_in_ratio",
          "ui_input_type": "math_input",
          "grading_mode": "currency_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "direction": {"choices": ["increase", "decrease"]},
            "r_first": {"min": 2, "max": 9, "step": 1},
            "r_second": {"min": 2, "max": 9, "step": 1},
            "price_cents": {"min": 850, "max": 4550, "step": 10},
            "price_sa": {"derived": "format_sa_decimal(price_cents / 100, 2)"},
            "num": {"derived": "max(r_first, r_second) if direction == 'increase' else min(r_first, r_second)"},
            "den": {"derived": "min(r_first, r_second) if direction == 'increase' else max(r_first, r_second)"},
            "new_price_sa": {"derived": "format_sa_decimal(round((num * price_cents / 100) / den, 2), 2)"},
            "constraints": ["gcd(r_first, r_second) == 1", "r_first != r_second"]
          },
          "prompt_template": "The current price of fuel is $\\text{R}{price_sa}$ per litre. If the price undergoes a {direction} in the ratio ${r_first} : {r_second}$, calculate the new price per litre in Rands.",
          "variable_ledger_template": [
            "Current price = R{price_sa} per litre",
            "Ratio = {r_first} : {r_second}",
            "Direction = {direction}",
            "New price = ?"
          ],
          "solution_steps_template": [
            "To {direction} the price, use the ratio fraction $\\frac{{num}}{{den}}$.",
            "$\\text{New price} = \\frac{{num}}{{den}} \\times {price_sa}$",
            "$\\text{New price} = \\text{R}{new_price_sa}$"
          ]
        },
        {
          "task_id": "simplify_fraction_ratio",
          "ui_input_type": "math_input",
          "grading_mode": "ratio_exact",
          "rounding": null,
          "parameters": {
            "n1": {"min": 1, "max": 5, "step": 1},
            "d1": {"min": 2, "max": 6, "step": 1},
            "n2": {"min": 1, "max": 7, "step": 1},
            "d2": {"min": 3, "max": 9, "step": 1},
            "lcd": {"derived": "lcm(d1, d2)"},
            "raw_a": {"derived": "n1 * (lcd // d1)"},
            "raw_b": {"derived": "n2 * (lcd // d2)"},
            "hcf": {"derived": "gcd(raw_a, raw_b)"},
            "simp_a": {"derived": "raw_a // hcf"},
            "simp_b": {"derived": "raw_b // hcf"},
            "constraints": ["gcd(n1, d1) == 1", "gcd(n2, d2) == 1", "d1 != d2", "n1 < d1", "n2 < d2", "n1 * d2 != n2 * d1"]
          },
          "prompt_template": "Write the ratio $\\frac{{n1}}{{d1}} : \\frac{{n2}}{{d2}}$ in simplest whole-number form.",
          "solution_steps_template": [
            "Find the LCD of ${d1}$ and ${d2}$, which is ${lcd}$.",
            "Multiply both sides by ${lcd}$: ${raw_a} : {raw_b}$.",
            "Divide both numbers by their HCF (${hcf}$): ${simp_a} : {simp_b}$."
          ]
        }
      ]
    },
    "q5_watch_out_trap": {
      "tasks": [
        {
          "task_id": "simplify_mixed_number_ratio",
          "ui_input_type": "math_input",
          "grading_mode": "ratio_exact",
          "rounding": null,
          "parameters": {
            "w1": {"min": 1, "max": 3, "step": 1},
            "n1": {"min": 1, "max": 3, "step": 1},
            "d1": {"choices": [2, 3, 4]},
            "w2": {"min": 1, "max": 4, "step": 1},
            "n2": {"min": 1, "max": 3, "step": 1},
            "d2": {"choices": [3, 4, 5, 6]},
            "imp1": {"derived": "w1 * d1 + n1"},
            "imp2": {"derived": "w2 * d2 + n2"},
            "lcd": {"derived": "lcm(d1, d2)"},
            "raw_a": {"derived": "imp1 * (lcd // d1)"},
            "raw_b": {"derived": "imp2 * (lcd // d2)"},
            "hcf": {"derived": "gcd(raw_a, raw_b)"},
            "simp_a": {"derived": "raw_a // hcf"},
            "simp_b": {"derived": "raw_b // hcf"},
            "constraints": ["gcd(n1, d1) == 1", "gcd(n2, d2) == 1", "n1 < d1", "n2 < d2", "gcd(raw_a, raw_b) > 1", "simp_a != simp_b"]
          },
          "prompt_template": "Simplify the ratio ${w1}\\frac{{n1}}{{d1}} : {w2}\\frac{{n2}}{{d2}}$ to its simplest whole-number form.",
          "solution_steps_template": [
            "Convert both mixed numbers to improper fractions: $\\frac{{imp1}}{{d1}} : \\frac{{imp2}}{{d2}}$.",
            "Multiply both sides by the LCD (${lcd}$): ${raw_a} : {raw_b}$.",
            "Divide both whole numbers by their HCF (${hcf}$): ${simp_a} : {simp_b}$."
          ]
        },
        {
          "task_id": "scale_trap_ascending_or_rounded",
          "ui_input_type": "math_input",
          "grading_mode": "numeric_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.01},
          "parameters": {
            "direction": {"choices": ["increase", "decrease"]},
            "small": {"min": 2, "max": 6, "step": 1},
            "large": {"min": 3, "max": 7, "step": 1},
            "value": {"min": 25, "max": 95, "step": 1},
            "num": {"derived": "large if direction == 'increase' else small"},
            "den": {"derived": "small if direction == 'increase' else large"},
            "ratio_str": {"derived": "f'{small}:{large}' if direction == 'increase' else f'{large}:{small}'"},
            "result_sa": {"derived": "format_sa_decimal(round((num * value) / den, 2), 2)"},
            "constraints": ["gcd(small, large) == 1", "small < large", "(direction == 'increase' and value % small != 0) or (direction == 'decrease' and value % large != 0)"]
          },
          "prompt_template": "Calculate the result when ${value}$ undergoes a {direction} in the ratio ${ratio_str}$. Round your answer to two decimal places if necessary.",
          "variable_ledger_template": [
            "Original value = {value}",
            "Ratio = {ratio_str}",
            "Direction = {direction}",
            "New value = ?"
          ],
          "solution_steps_template": [
            "Identify the correct fraction to {direction} the value: $\\frac{{num}}{{den}}$.",
            "$\\text{New value} = \\frac{{num}}{{den}} \\times {value}$",
            "$\\text{New value} = {result_sa}$"
          ]
        }
      ]
    }
  },
  "trap_diagnostics": [
    {
      "trap_id": "inverted_scale_fraction",
      "applies_to_tasks": ["scale_integer_in_ratio", "scale_decimal_price_in_ratio", "scale_trap_ascending_or_rounded"],
      "trigger_condition": "abs(submitted_value - (den / num) * original_value) <= 0.05",
      "feedback": "Check whether the question asked for an increase or a decrease! To increase, put the larger number on top (Large / Small). To decrease, put the smaller number on top (Small / Large)."
    },
    {
      "trap_id": "divided_by_single_part_instead_of_total",
      "applies_to_tasks": ["divide_amount_two_part_ratio", "share_three_part_ratio"],
      "trigger_condition": "submitted_share_1 == total / a or submitted_share_2 == total / b",
      "feedback": "Before dividing the total quantity, add all the parts in the ratio together to get the total number of parts. Always perform a sum-back check to confirm your shares add back up to the original total."
    },
    {
      "trap_id": "unreduced_ratio_after_lcd",
      "applies_to_tasks": ["simplify_fraction_ratio", "simplify_mixed_number_ratio"],
      "trigger_condition": "submitted_ratio == f'{raw_a}:{raw_b}' and gcd(raw_a, raw_b) > 1",
      "feedback": "You cleared the fractions correctly using the LCD, but your ratio is not yet in simplest form! Divide both numbers by their HCF to reduce the ratio completely."
    }
  ],
  "prerequisite_ids": ["gr9_num_004"],
  "fire_credit_weights": {
    "gr9_num_004": 0.35
  },
  "is_diagnostic_anchor": true
}
```

---

## You

Update ONLY the 5 spec.json files from Batch 1 to apply Rule 6: switch to [[param]] placeholders, add target_answer to every task, set top-level grading_mode to "per_task" where mixed, fix capitalised prompt starts, and ensure strictly one '=' per line in solution_steps_template.

---

## AI Studio

### `gr9_num_001/spec.json`
```json
{
  "node_id": "gr9_num_001",
  "title": "Classifying Real, Irrational, Non-Real and Undefined Numbers",
  "grade": 9,
  "term": 1,
  "topic": "The Real Number System",
  "generator_module": "generators.grade9.real_number_classification",
  "working_mode": "single_answer",
  "mastery_streak_required": 5,
  "streak_reset_policy": "hard_reset",
  "review_reps_required": 2,
  "grading_mode": "set_classification",
  "calculator_policy": "forbidden",
  "difficulty_ladder": {
    "q1_q2_fluency": {
      "tasks": [
        {
          "task_id": "classify_signed_integer",
          "ui_input_type": "multi_select_chips",
          "grading_mode": "set_classification",
          "rounding": null,
          "parameters": {
            "n": {"min": -25, "max": 25, "step": 1},
            "expected_sets": {"derived": "['N', 'N0', 'Z', 'Q', 'R'] if n > 0 else (['N0', 'Z', 'Q', 'R'] if n == 0 else ['Z', 'Q', 'R'])"},
            "choices": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"],
            "constraints": []
          },
          "prompt_template": "Select all number sets to which $[[n]]$ belongs.",
          "target_answer": "[[expected_sets]]",
          "solution_steps_template": [
            "Check whether $[[n]]$ is positive, zero, or negative.",
            "If $[[n]] > 0$, it belongs to $\\mathbb{N}, \\mathbb{N}_0, \\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$.",
            "If $[[n]] = 0$, it starts in Whole Numbers and belongs to $\\mathbb{N}_0, \\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$.",
            "If $[[n]] < 0$, it starts in Integers and belongs to $\\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$."
          ]
        },
        {
          "task_id": "classify_fraction_or_terminating_decimal",
          "ui_input_type": "multi_select_chips",
          "grading_mode": "set_classification",
          "rounding": null,
          "parameters": {
            "num": {"min": 1, "max": 19, "step": 1},
            "den": {"choices": [2, 4, 5, 8, 10, 20, 25]},
            "display_form": {"choices": ["fraction", "terminating_decimal"]},
            "expr_latex": {"derived": "frac_or_sa_decimal(num, den, display_form)"},
            "expected_sets": {"derived": "['Q', 'R']"},
            "choices": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"],
            "constraints": ["gcd(num, den) == 1", "num % den != 0"]
          },
          "prompt_template": "Select all number sets to which $[[expr_latex]]$ belongs.",
          "target_answer": "[[expected_sets]]",
          "solution_steps_template": [
            "Write the number in fraction form $\\frac{a}{b}$ with integers $a$ and $b$ ($b \\neq 0$).",
            "$[[expr_latex]] = \\frac{[[num]]}{[[den]]}$",
            "Since it is not a whole number, it does not belong to $\\mathbb{N}, \\mathbb{N}_0,$ or $\\mathbb{Z}$.",
            "Therefore, it belongs to $\\mathbb{Q}$ and $\\mathbb{R}$."
          ]
        },
        {
          "task_id": "classify_basic_irrational_surd",
          "ui_input_type": "multi_select_chips",
          "grading_mode": "set_classification",
          "rounding": null,
          "parameters": {
            "n": {"min": 2, "max": 30, "step": 1},
            "expected_sets": {"derived": "[\"Q'\", 'R']"},
            "choices": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"],
            "constraints": ["not is_perfect_square(n)"]
          },
          "prompt_template": "Select all number sets to which $\\sqrt{[[n]]}$ belongs.",
          "target_answer": "[[expected_sets]]",
          "solution_steps_template": [
            "Check whether $[[n]]$ is a perfect square.",
            "Since $[[n]]$ is not a perfect square, $\\sqrt{[[n]]}$ is a non-terminating, non-recurring decimal.",
            "Therefore, $\\sqrt{[[n]]}$ belongs to $\\mathbb{Q}'$ and $\\mathbb{R}$."
          ]
        }
      ]
    },
    "q3_q4_standard": {
      "tasks": [
        {
          "task_id": "classify_simplifiable_root_quotient",
          "ui_input_type": "multi_select_chips",
          "grading_mode": "set_classification",
          "rounding": null,
          "parameters": {
            "k": {"min": 2, "max": 5, "step": 1},
            "s": {"min": 2, "max": 6, "step": 1},
            "num": {"derived": "k * s * s"},
            "expected_sets": {"derived": "['N', 'N0', 'Z', 'Q', 'R']"},
            "choices": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"],
            "constraints": []
          },
          "prompt_template": "Simplify first, then select all number sets to which $\\sqrt{\\frac{[[num]]}{[[k]]}}$ belongs.",
          "target_answer": "[[expected_sets]]",
          "solution_steps_template": [
            "Simplify the fraction inside the square root first:",
            "$\\sqrt{\\frac{[[num]]}{[[k]]}} = \\sqrt{[[s]]^2}$",
            "$\\sqrt{[[s]]^2} = [[s]]$",
            "Since $[[s]]$ is a positive counting number, it belongs to $\\mathbb{N}, \\mathbb{N}_0, \\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$."
          ]
        },
        {
          "task_id": "classify_root_in_denominator",
          "ui_input_type": "multi_select_chips",
          "grading_mode": "set_classification",
          "rounding": null,
          "parameters": {
            "s": {"min": 2, "max": 7, "step": 1},
            "sq": {"derived": "s * s"},
            "expected_sets": {"derived": "['Q', 'R']"},
            "choices": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"],
            "constraints": []
          },
          "prompt_template": "Simplify first, then select all number sets to which $\\frac{1}{\\sqrt{[[sq]]}}$ belongs.",
          "target_answer": "[[expected_sets]]",
          "solution_steps_template": [
            "Evaluate the square root in the denominator:",
            "$\\frac{1}{\\sqrt{[[sq]]}} = \\frac{1}{[[s]]}$",
            "Since $\\frac{1}{[[s]]}$ is a simplified fraction of integers with $[[s]] \\neq 0$, it belongs to $\\mathbb{Q}$ and $\\mathbb{R}$."
          ]
        },
        {
          "task_id": "classify_recurring_decimal_or_zero_numerator",
          "ui_input_type": "multi_select_chips",
          "grading_mode": "set_classification",
          "rounding": null,
          "parameters": {
            "whole": {"min": 0, "max": 12, "step": 1},
            "rep": {"min": 12, "max": 89, "step": 1},
            "den": {"min": 2, "max": 19, "step": 1},
            "variant": {"choices": ["recurring_decimal", "zero_over_den"]},
            "expr_latex": {"derived": "f'{whole},\\\\overline{{{rep}}}' if variant == 'recurring_decimal' else f'\\\\frac{{0}}{{{den}}}'"},
            "expected_sets": {"derived": "['Q', 'R'] if variant == 'recurring_decimal' else ['N0', 'Z', 'Q', 'R']"},
            "choices": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"],
            "constraints": ["rep % 11 != 0"]
          },
          "prompt_template": "Select all number sets to which $[[expr_latex]]$ belongs.",
          "target_answer": "[[expected_sets]]",
          "solution_steps_template": [
            "For a recurring decimal $[[whole]],\\overline{[[rep]]}$, the repeating pattern means it can be written as $\\frac{a}{b}$, so it belongs to $\\mathbb{Q}$ and $\\mathbb{R}$.",
            "For $\\frac{0}{[[den]]}$, zero divided by any non-zero integer equals $0$.",
            "$\\frac{0}{[[den]]} = 0$",
            "Zero belongs to $\\mathbb{N}_0, \\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$ (and not $\\mathbb{N}$)."
          ]
        }
      ]
    },
    "q5_watch_out_trap": {
      "tasks": [
        {
          "task_id": "classify_non_real_vs_odd_root_negative",
          "ui_input_type": "multi_select_chips",
          "grading_mode": "set_classification",
          "rounding": null,
          "parameters": {
            "base": {"min": 2, "max": 5, "step": 1},
            "rad_even": {"min": 2, "max": 25, "step": 1},
            "rad_odd": {"derived": "base * base * base"},
            "root_type": {"choices": ["even_square_root", "odd_cube_root"]},
            "expr_latex": {"derived": "f'\\\\sqrt{{-{rad_even}}}' if root_type == 'even_square_root' else f'\\\\sqrt[3]{{-{rad_odd}}}'"},
            "expected_sets": {"derived": "['Non-Real'] if root_type == 'even_square_root' else ['Z', 'Q', 'R']"},
            "choices": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"],
            "constraints": []
          },
          "prompt_template": "Select the correct classification for $[[expr_latex]]$.",
          "target_answer": "[[expected_sets]]",
          "solution_steps_template": [
            "Check the root index on $[[expr_latex]]$.",
            "An even root (square root) of a negative number has no real solution because $(-) \\times (-) = +$ and $(+) \\times (+) = +$, so $\\sqrt{-[[rad_even]]}$ is Non-Real.",
            "An odd root (cube root) of a negative number is real: $\\sqrt[3]{-[[rad_odd]]} = -[[base]]$, which belongs to $\\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$."
          ]
        },
        {
          "task_id": "classify_division_by_zero",
          "ui_input_type": "multi_select_chips",
          "grading_mode": "set_classification",
          "rounding": null,
          "parameters": {
            "num": {"min": 1, "max": 24, "step": 1},
            "expected_sets": {"derived": "['Undefined']"},
            "choices": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"],
            "constraints": []
          },
          "prompt_template": "Select the correct classification for $\\frac{[[num]]}{0}$.",
          "target_answer": "[[expected_sets]]",
          "solution_steps_template": [
            "Inspect the denominator of $\\frac{[[num]]}{0}$.",
            "The denominator is $0$, and division by zero is not permitted in mathematics.",
            "Therefore, $\\frac{[[num]]}{0}$ is Undefined."
          ]
        },
        {
          "task_id": "classify_terminating_pi_lookalike",
          "ui_input_type": "multi_select_chips",
          "grading_mode": "set_classification",
          "rounding": null,
          "parameters": {
            "decimal_str": {"choices": ["3,1415", "3,14", "3,142", "3,1416"]},
            "expected_sets": {"derived": "['Q', 'R']"},
            "choices": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"],
            "constraints": []
          },
          "prompt_template": "Select all number sets to which $[[decimal_str]]$ belongs.",
          "target_answer": "[[expected_sets]]",
          "solution_steps_template": [
            "Check whether $[[decimal_str]]$ continues forever without repeating, or stops.",
            "There are no ellipsis dots ($\\dots$), so $[[decimal_str]]$ is a terminating decimal.",
            "Every terminating decimal can be written as a fraction $\\frac{a}{b}$ with $a, b \\in \\mathbb{Z}$ and $b \\neq 0$.",
            "Therefore, $[[decimal_str]]$ belongs to $\\mathbb{Q}$ and $\\mathbb{R}$ (it is not $\\pi$)."
          ]
        }
      ]
    }
  },
  "trap_diagnostics": [
    {
      "trap_id": "zero_numerator_as_undefined",
      "applies_to_tasks": ["classify_recurring_decimal_or_zero_numerator"],
      "trigger_condition": "variant == 'zero_over_den' and 'Undefined' in selected_sets",
      "feedback": "Check where the zero is! Zero divided by a non-zero number equals 0, which belongs to N0, Z, Q, and R. Division is only Undefined when 0 is in the denominator."
    },
    {
      "trap_id": "terminating_decimal_as_irrational",
      "applies_to_tasks": ["classify_terminating_pi_lookalike", "classify_fraction_or_terminating_decimal"],
      "trigger_condition": "\"Q'\" in selected_sets",
      "feedback": "Look closely at the decimal: it stops and has no trailing dots (...). Every terminating decimal can be written as a fraction of integers, so it is Rational (Q), not irrational!"
    },
    {
      "trap_id": "odd_root_negative_as_non_real",
      "applies_to_tasks": ["classify_non_real_vs_odd_root_negative"],
      "trigger_condition": "root_type == 'odd_cube_root' and 'Non-Real' in selected_sets",
      "feedback": "Check the root index! Only even roots (such as square roots) of negative numbers are Non-Real. A cube root of a negative number is negative and Real (Z, Q, R)."
    },
    {
      "trap_id": "zero_included_in_natural_numbers",
      "applies_to_tasks": ["classify_signed_integer", "classify_recurring_decimal_or_zero_numerator"],
      "trigger_condition": "simplified_value == 0 and 'N' in selected_sets",
      "feedback": "Remember that Natural Numbers (N) start at 1: {1; 2; 3; ...}. Zero starts in Whole Numbers (N0) and also belongs to Z, Q, and R, but not N."
    }
  ],
  "prerequisite_ids": [],
  "fire_credit_weights": {},
  "is_diagnostic_anchor": true
}
```

### `gr9_num_002/spec.json`
```json
{
  "node_id": "gr9_num_002",
  "title": "Bounding Irrational Surds Between Consecutive Integers",
  "grade": 9,
  "term": 1,
  "topic": "The Real Number System",
  "generator_module": "generators.grade9.surd_bounding",
  "working_mode": "single_answer",
  "mastery_streak_required": 5,
  "streak_reset_policy": "hard_reset",
  "review_reps_required": 2,
  "grading_mode": "per_task",
  "calculator_policy": "forbidden",
  "difficulty_ladder": {
    "q1_q2_fluency": {
      "tasks": [
        {
          "task_id": "bound_small_square_root",
          "ui_input_type": "two_box_bounds",
          "grading_mode": "integer_bounds",
          "rounding": null,
          "parameters": {
            "k": {"min": 1, "max": 6, "step": 1},
            "n": {"min": 2, "max": 48, "step": 1},
            "low_sq": {"derived": "k * k"},
            "high_sq": {"derived": "(k + 1) * (k + 1)"},
            "k_next": {"derived": "k + 1"},
            "constraints": ["k * k < n", "n < (k + 1) * (k + 1)"]
          },
          "prompt_template": "Between which two consecutive integers does $\\sqrt{[[n]]}$ lie? Enter the lower and upper integers.",
          "target_answer": ["[[k]]", "[[k_next]]"],
          "solution_steps_template": [
            "Find the nearest perfect squares below and above $[[n]]$, which are $[[low_sq]]$ and $[[high_sq]]$.",
            "Write the square root inequality: $\\sqrt{[[low_sq]]} < \\sqrt{[[n]]} < \\sqrt{[[high_sq]]}$.",
            "Simplify the perfect squares: $[[k]] < \\sqrt{[[n]]} < [[k_next]]$.",
            "Therefore, $\\sqrt{[[n]]}$ lies between $[[k]]$ and $[[k_next]]$."
          ]
        }
      ]
    },
    "q3_q4_standard": {
      "tasks": [
        {
          "task_id": "bound_medium_square_root",
          "ui_input_type": "two_box_bounds",
          "grading_mode": "integer_bounds",
          "rounding": null,
          "parameters": {
            "k": {"min": 7, "max": 11, "step": 1},
            "n": {"min": 50, "max": 143, "step": 1},
            "low_sq": {"derived": "k * k"},
            "high_sq": {"derived": "(k + 1) * (k + 1)"},
            "k_next": {"derived": "k + 1"},
            "constraints": ["k * k < n", "n < (k + 1) * (k + 1)"]
          },
          "prompt_template": "Determine the two consecutive integers between which $\\sqrt{[[n]]}$ lies.",
          "target_answer": ["[[k]]", "[[k_next]]"],
          "solution_steps_template": [
            "Identify the nearest perfect squares around $[[n]]$:",
            "$[[k]]^2 = [[low_sq]]$",
            "$[[k_next]]^2 = [[high_sq]]$",
            "Write the inequality with square roots: $\\sqrt{[[low_sq]]} < \\sqrt{[[n]]} < \\sqrt{[[high_sq]]}$.",
            "Simplify the outer square roots: $[[k]] < \\sqrt{[[n]]} < [[k_next]]$.",
            "Therefore, $\\sqrt{[[n]]}$ lies between $[[k]]$ and $[[k_next]]$."
          ]
        }
      ]
    },
    "q5_watch_out_trap": {
      "tasks": [
        {
          "task_id": "bound_near_boundary_surd",
          "ui_input_type": "two_box_bounds",
          "grading_mode": "integer_bounds",
          "rounding": null,
          "parameters": {
            "boundary": {"min": 3, "max": 13, "step": 1},
            "offset": {"choices": [-2, -1, 1, 2]},
            "n": {"derived": "boundary * boundary + offset"},
            "k": {"derived": "boundary - 1 if offset < 0 else boundary"},
            "k_next": {"derived": "k + 1"},
            "low_sq": {"derived": "k * k"},
            "high_sq": {"derived": "(k + 1) * (k + 1)"},
            "constraints": ["not is_perfect_square(n)", "k * k < n", "n < (k + 1) * (k + 1)"]
          },
          "prompt_template": "Without using a calculator, find the two consecutive integers between which $\\sqrt{[[n]]}$ lies.",
          "target_answer": ["[[k]]", "[[k_next]]"],
          "solution_steps_template": [
            "Notice that $[[n]]$ sits very close to the perfect square $[[boundary]]^2$, so check both sides carefully.",
            "The nearest perfect squares enclosing $[[n]]$ are $[[low_sq]]$ and $[[high_sq]]$.",
            "$\\sqrt{[[low_sq]]} < \\sqrt{[[n]]} < \\sqrt{[[high_sq]]}$",
            "$[[k]] < \\sqrt{[[n]]} < [[k_next]]$"
          ]
        },
        {
          "task_id": "select_correct_surd_inequality",
          "ui_input_type": "single_select_mcq",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "k": {"min": 3, "max": 10, "step": 1},
            "n": {"min": 10, "max": 120, "step": 1},
            "low_sq": {"derived": "k * k"},
            "high_sq": {"derived": "(k + 1) * (k + 1)"},
            "k_next": {"derived": "k + 1"},
            "n_minus_1": {"derived": "n - 1"},
            "n_plus_1": {"derived": "n + 1"},
            "choices": [
              "$[[k]] < \\sqrt{[[n]]} < [[k_next]]$",
              "$[[low_sq]] < \\sqrt{[[n]]} < [[high_sq]]$",
              "$[[n_minus_1]] < \\sqrt{[[n]]} < [[n_plus_1]]$",
              "$[[k]] > \\sqrt{[[n]]} > [[k_next]]$"
            ],
            "constraints": ["k * k < n", "n < (k + 1) * (k + 1)"]
          },
          "prompt_template": "Which statement correctly shows the two consecutive integers between which $\\sqrt{[[n]]}$ lies?",
          "target_answer": "$[[k]] < \\sqrt{[[n]]} < [[k_next]]$",
          "solution_steps_template": [
            "Bracket $[[n]]$ between the nearest perfect squares: $[[low_sq]] < [[n]] < [[high_sq]]$.",
            "Take the square root of each part: $\\sqrt{[[low_sq]]} < \\sqrt{[[n]]} < \\sqrt{[[high_sq]]}$.",
            "Simplify the perfect squares: $[[k]] < \\sqrt{[[n]]} < [[k_next]]$."
          ]
        }
      ]
    }
  },
  "trap_diagnostics": [
    {
      "trap_id": "forgot_to_take_square_root",
      "applies_to_tasks": ["bound_small_square_root", "bound_medium_square_root", "bound_near_boundary_surd", "select_correct_surd_inequality"],
      "trigger_condition": "lower_bound == k*k and upper_bound == (k + 1)*(k + 1)",
      "feedback": "You found the nearest perfect squares, which is Step 1! Now complete Step 3 by taking the square root of both outer numbers to get consecutive integers."
    },
    {
      "trap_id": "bounded_radicand_directly",
      "applies_to_tasks": ["bound_small_square_root", "bound_medium_square_root", "bound_near_boundary_surd", "select_correct_surd_inequality"],
      "trigger_condition": "lower_bound == n - 1 and upper_bound == n + 1",
      "feedback": "Careful: you bounded the number inside the root instead of the square root itself! Bracket the radicand between perfect squares first, then simplify their square roots."
    },
    {
      "trap_id": "reversed_inequality_sign",
      "applies_to_tasks": ["select_correct_surd_inequality"],
      "trigger_condition": "selected_choice == f'${k} > \\\\sqrt{{{n}}} > {k_next}$'",
      "feedback": "Check the direction of the inequality signs! Because the lower integer is smaller than the surd, use the less-than symbol (<) pointing towards the smaller number."
    }
  ],
  "prerequisite_ids": ["gr9_num_001"],
  "fire_credit_weights": {
    "gr9_num_001": 0.25
  },
  "is_diagnostic_anchor": false
}
```

### `gr9_num_003/spec.json`
```json
{
  "node_id": "gr9_num_003",
  "title": "Number Properties and Distributive Bracket Traps",
  "grade": 9,
  "term": 1,
  "topic": "Properties of Real Numbers",
  "generator_module": "generators.grade9.number_properties_and_distribution",
  "working_mode": "single_answer",
  "mastery_streak_required": 5,
  "streak_reset_policy": "hard_reset",
  "review_reps_required": 2,
  "grading_mode": "symbolic_exact",
  "calculator_policy": "forbidden",
  "difficulty_ladder": {
    "q1_q2_fluency": {
      "tasks": [
        {
          "task_id": "evaluate_identity_or_zero_rule",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 2, "max": 95, "step": 1},
            "rule_type": {"choices": ["plus_zero", "times_one", "times_zero"]},
            "expr_latex": {"derived": "f'{a} + 0' if rule_type == 'plus_zero' else (f'{a} \\\\times 1' if rule_type == 'times_one' else f'{a} \\\\times 0')"},
            "expected": {"derived": "a if rule_type in ['plus_zero', 'times_one'] else 0"},
            "constraints": []
          },
          "prompt_template": "Evaluate: $[[expr_latex]]$",
          "target_answer": "[[expected]]",
          "solution_steps_template": [
            "Check the operation and whether $0$ or $1$ is used.",
            "$[[expr_latex]] = [[expected]]$"
          ]
        },
        {
          "task_id": "identify_number_property",
          "ui_input_type": "single_select_mcq",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 2, "max": 12, "step": 1},
            "b": {"min": 2, "max": 12, "step": 1},
            "c": {"min": 2, "max": 12, "step": 1},
            "target_property": {"choices": ["Commutative Property", "Associative Property", "Distributive Property", "Identity Element for Addition"]},
            "statement_latex": {"derived": "f'{a} + {b} = {b} + {a}' if target_property == 'Commutative Property' else (f'({a} + {b}) + {c} = {a} + ({b} + {c})' if target_property == 'Associative Property' else (f'{a}({b} + {c}) = {a}({b}) + {a}({c})' if target_property == 'Distributive Property' else f'{a} + 0 = {a}'))"},
            "choices": ["Commutative Property", "Associative Property", "Distributive Property", "Identity Element for Addition"],
            "constraints": ["a != b", "b != c", "a != c"]
          },
          "prompt_template": "Which number property is illustrated by $[[statement_latex]]$?",
          "target_answer": "[[target_property]]",
          "solution_steps_template": [
            "Compare the left-hand side and right-hand side to see whether order changed (Commutative), grouping brackets moved (Associative), a bracket was multiplied out (Distributive), or $0$ was added (Identity).",
            "The property shown is [[target_property]]."
          ]
        },
        {
          "task_id": "expand_left_distribution",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 2, "max": 9, "step": 1},
            "b": {"min": 1, "max": 12, "step": 1},
            "var": {"choices": ["x", "y", "m", "p"]},
            "prod": {"derived": "a * b"},
            "constraints": []
          },
          "prompt_template": "Expand using the distributive property: $[[a]]([[var]] + [[b]])$",
          "target_answer": "[[a]][[var]] + [[prod]]",
          "solution_steps_template": [
            "Multiply every term inside the bracket by $[[a]]$:",
            "$[[a]]([[var]] + [[b]]) = [[a]] \\times [[var]] + [[a]] \\times [[b]]$",
            "$[[a]]([[var]] + [[b]]) = [[a]][[var]] + [[prod]]$"
          ]
        }
      ]
    },
    "q3_q4_standard": {
      "tasks": [
        {
          "task_id": "expand_right_distribution",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 2, "max": 9, "step": 1},
            "b": {"min": 1, "max": 12, "step": 1},
            "var": {"choices": ["x", "y", "a", "k"]},
            "prod": {"derived": "a * b"},
            "constraints": ["var != 'a' or a != 1"]
          },
          "prompt_template": "Expand using the distributive property: $([[var]] + [[b]])[[a]]$",
          "target_answer": "[[a]][[var]] + [[prod]]",
          "solution_steps_template": [
            "Even when $[[a]]$ is written on the right of the bracket, multiply every term inside by $[[a]]$:",
            "$([[var]] + [[b]])[[a]] = [[var]] \\times [[a]] + [[b]] \\times [[a]]$",
            "$([[var]] + [[b]])[[a]] = [[a]][[var]] + [[prod]]$"
          ]
        },
        {
          "task_id": "expand_and_collect_like_terms",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 2, "max": 7, "step": 1},
            "b": {"min": 1, "max": 9, "step": 1},
            "c": {"min": 1, "max": 15, "step": 1},
            "var": {"choices": ["x", "y", "n"]},
            "ab": {"derived": "a * b"},
            "const_sum": {"derived": "a * b + c"},
            "constraints": []
          },
          "prompt_template": "Expand and simplify: $[[a]]([[var]] + [[b]]) + [[c]]$",
          "target_answer": "[[a]][[var]] + [[const_sum]]",
          "solution_steps_template": [
            "First multiply $[[a]]$ into the bracket:",
            "$[[a]]([[var]] + [[b]]) + [[c]] = [[a]][[var]] + [[ab]] + [[c]]$",
            "Collect the constant like terms:",
            "$[[a]]([[var]] + [[b]]) + [[c]] = [[a]][[var]] + [[const_sum]]$"
          ]
        }
      ]
    },
    "q5_watch_out_trap": {
      "tasks": [
        {
          "task_id": "simplify_addition_outside_bracket",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 2, "max": 12, "step": 1},
            "b": {"min": 1, "max": 12, "step": 1},
            "var": {"choices": ["x", "y", "m"]},
            "const_sum": {"derived": "a + b"},
            "constraints": []
          },
          "prompt_template": "Simplify carefully: $[[a]] + ([[var]] + [[b]])$",
          "target_answer": "[[var]] + [[const_sum]]",
          "solution_steps_template": [
            "Notice the $+$ sign between $[[a]]$ and the bracket, so $[[a]]$ does not multiply the bracket.",
            "$[[a]] + ([[var]] + [[b]]) = [[a]] + [[var]] + [[b]]$",
            "$[[a]] + ([[var]] + [[b]]) = [[var]] + [[const_sum]]$"
          ]
        },
        {
          "task_id": "evaluate_zero_division_contrast",
          "ui_input_type": "single_select_mcq",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 2, "max": 25, "step": 1},
            "form": {"choices": ["zero_over_a", "a_over_zero"]},
            "expr_latex": {"derived": "f'\\\\frac{{0}}{{{a}}}' if form == 'zero_over_a' else f'\\\\frac{{{a}}}{{0}}'"},
            "expected_choice": {"derived": "'$0$' if form == 'zero_over_a' else 'Undefined'"},
            "choices": ["$0$", "$[[a]]$", "Undefined", "$1$"],
            "constraints": []
          },
          "prompt_template": "Evaluate $[[expr_latex]]$.",
          "target_answer": "[[expected_choice]]",
          "solution_steps_template": [
            "Check whether $0$ is in the numerator or the denominator.",
            "Zero divided by a non-zero number equals $0$, whereas any number divided by $0$ is Undefined."
          ]
        },
        {
          "task_id": "expand_coefficient_inside_bracket",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 2, "max": 8, "step": 1},
            "coeff": {"min": 2, "max": 5, "step": 1},
            "b": {"min": 1, "max": 9, "step": 1},
            "var": {"choices": ["x", "y"]},
            "first_coeff": {"derived": "a * coeff"},
            "second_const": {"derived": "a * b"},
            "constraints": []
          },
          "prompt_template": "Expand and simplify: $[[a]]([[coeff]][[var]] + [[b]])$",
          "target_answer": "[[first_coeff]][[var]] + [[second_const]]",
          "solution_steps_template": [
            "Multiply both $[[coeff]][[var]]$ and $[[b]]$ by $[[a]]$:",
            "$[[a]]([[coeff]][[var]] + [[b]]) = [[a]] \\times [[coeff]][[var]] + [[a]] \\times [[b]]$",
            "$[[a]]([[coeff]][[var]] + [[b]]) = [[first_coeff]][[var]] + [[second_const]]$"
          ]
        }
      ]
    }
  },
  "trap_diagnostics": [
    {
      "trap_id": "distributed_across_plus_sign",
      "applies_to_tasks": ["simplify_addition_outside_bracket"],
      "trigger_condition": "submitted_expr == a * var + a * b",
      "feedback": "Check the sign in front of the bracket! In a + (x + b), there is a '+' sign between a and the bracket, so you are adding, not multiplying by a."
    },
    {
      "trap_id": "dropped_second_term_distribution",
      "applies_to_tasks": ["expand_left_distribution", "expand_right_distribution", "expand_coefficient_inside_bracket"],
      "trigger_condition": "submitted_expr == a * coeff * var + b (or a * var + b)",
      "feedback": "You multiplied the first term inside the bracket, but forgot to multiply the second term! Multiply every term inside the bracket by the number outside."
    },
    {
      "trap_id": "zero_identity_confusion",
      "applies_to_tasks": ["evaluate_identity_or_zero_rule"],
      "trigger_condition": "(rule_type == 'plus_zero' and submitted_expr == 0) or (rule_type == 'times_zero' and submitted_expr == a)",
      "feedback": "Check the operation sign! Adding 0 keeps a number the same (a + 0 = a), while multiplying by 0 always produces 0 (a x 0 = 0)."
    }
  ],
  "prerequisite_ids": ["gr9_num_001"],
  "fire_credit_weights": {
    "gr9_num_001": 0.2
  },
  "is_diagnostic_anchor": false
}
```

### `gr9_num_004/spec.json`
```json
{
  "node_id": "gr9_num_004",
  "title": "Prime Factorisation (Ladder Method), HCF and LCM",
  "grade": 9,
  "term": 1,
  "topic": "Whole Numbers, Factors and Multiples",
  "generator_module": "generators.grade9.prime_factorisation_hcf_lcm",
  "working_mode": "single_answer",
  "mastery_streak_required": 5,
  "streak_reset_policy": "hard_reset",
  "review_reps_required": 2,
  "grading_mode": "symbolic_exact",
  "calculator_policy": "forbidden",
  "difficulty_ladder": {
    "q1_q2_fluency": {
      "tasks": [
        {
          "task_id": "prime_factorise_exponential",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "e2": {"min": 1, "max": 3, "step": 1},
            "e3": {"min": 0, "max": 2, "step": 1},
            "e5": {"min": 0, "max": 2, "step": 1},
            "e7": {"min": 0, "max": 1, "step": 1},
            "n": {"derived": "(2 ** e2) * (3 ** e3) * (5 ** e5) * (7 ** e7)"},
            "expected_factorisation": {"derived": "format_prime_factorisation_latex(e2, e3, e5, e7)"},
            "constraints": ["24 <= n <= 360", "e2 + e3 + e5 + e7 >= 3"]
          },
          "prompt_template": "Use the Ladder Method to write $[[n]]$ as a product of its prime factors in exponential form.",
          "target_answer": "[[expected_factorisation]]",
          "solution_steps_template": [
            "Start dividing $[[n]]$ by the smallest prime factor ($2$, then $3$, then $5$, then $7$) until you reach $1$.",
            "Group repeated prime factors using exponents.",
            "$[[n]] = [[expected_factorisation]]$"
          ]
        },
        {
          "task_id": "hcf_two_numbers",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 12, "max": 120, "step": 1},
            "b": {"min": 12, "max": 120, "step": 1},
            "hcf": {"derived": "gcd(a, b)"},
            "constraints": ["a != b", "gcd(a, b) > 1", "max_prime_factor(a) <= 7", "max_prime_factor(b) <= 7"]
          },
          "prompt_template": "Find the HCF of $[[a]]$ and $[[b]]$ using prime factorisation.",
          "target_answer": "[[hcf]]",
          "solution_steps_template": [
            "Write $[[a]]$ and $[[b]]$ in prime factor exponential form using the Ladder Method.",
            "Apply the HCF rule: common factors, smallest power.",
            "$\\text{HCF} = [[hcf]]$"
          ]
        },
        {
          "task_id": "lcm_two_numbers",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 10, "max": 60, "step": 1},
            "b": {"min": 10, "max": 60, "step": 1},
            "lcm_val": {"derived": "lcm(a, b)"},
            "constraints": ["a != b", "lcm(a, b) <= 240", "max_prime_factor(a) <= 5", "max_prime_factor(b) <= 5"]
          },
          "prompt_template": "Find the LCM of $[[a]]$ and $[[b]]$ using prime factorisation.",
          "target_answer": "[[lcm_val]]",
          "solution_steps_template": [
            "Write $[[a]]$ and $[[b]]$ in prime factor exponential form using the Ladder Method.",
            "Apply the LCM rule: all unique factors, highest powers.",
            "$\\text{LCM} = [[lcm_val]]$"
          ]
        }
      ]
    },
    "q3_q4_standard": {
      "tasks": [
        {
          "task_id": "hcf_three_numbers",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 20, "max": 150, "step": 5},
            "b": {"min": 20, "max": 150, "step": 5},
            "c": {"min": 20, "max": 150, "step": 5},
            "hcf": {"derived": "gcd(gcd(a, b), c)"},
            "constraints": ["len({a, b, c}) == 3", "gcd(gcd(a, b), c) >= 5", "max_prime_factor(a) <= 7", "max_prime_factor(b) <= 7", "max_prime_factor(c) <= 7"]
          },
          "prompt_template": "Find the HCF of $[[a]]$, $[[b]]$, and $[[c]]$ using prime factorisation.",
          "target_answer": "[[hcf]]",
          "solution_steps_template": [
            "Use the Ladder Method to write $[[a]]$, $[[b]]$, and $[[c]]$ as products of prime factors in exponential form.",
            "Identify only the prime bases that appear in all three numbers and pick the smallest exponent of each.",
            "$\\text{HCF} = [[hcf]]$"
          ]
        },
        {
          "task_id": "lcm_three_numbers",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 10, "max": 45, "step": 5},
            "b": {"min": 10, "max": 45, "step": 5},
            "c": {"min": 10, "max": 45, "step": 5},
            "lcm_val": {"derived": "lcm(lcm(a, b), c)"},
            "constraints": ["len({a, b, c}) == 3", "lcm(lcm(a, b), c) <= 360", "max_prime_factor(a) <= 5", "max_prime_factor(b) <= 5", "max_prime_factor(c) <= 5"]
          },
          "prompt_template": "Find the LCM of $[[a]]$, $[[b]]$, and $[[c]]$ using prime factorisation.",
          "target_answer": "[[lcm_val]]",
          "solution_steps_template": [
            "Use the Ladder Method to write $[[a]]$, $[[b]]$, and $[[c]]$ as products of prime factors in exponential form.",
            "List every unique prime factor and choose the highest exponent for each.",
            "$\\text{LCM} = [[lcm_val]]$"
          ]
        }
      ]
    },
    "q5_watch_out_trap": {
      "tasks": [
        {
          "task_id": "lcm_asymmetric_unique_factors",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 15, "max": 90, "step": 5},
            "b": {"min": 16, "max": 96, "step": 4},
            "lcm_val": {"derived": "lcm(a, b)"},
            "constraints": ["a != b", "a % 3 == 0", "b % 3 != 0", "v2(b) > v2(a)", "max_prime_factor(a) <= 5", "max_prime_factor(b) <= 5"]
          },
          "prompt_template": "Calculate the LCM of $[[a]]$ and $[[b]]$ using prime factorisation.",
          "target_answer": "[[lcm_val]]",
          "solution_steps_template": [
            "Prime factorise $[[a]]$ and $[[b]]$ into exponential form.",
            "Include every unique prime factor (even $3$, which appears only in $[[a]]$) and take the highest exponent of each.",
            "$\\text{LCM} = [[lcm_val]]$"
          ]
        },
        {
          "task_id": "hcf_single_common_prime",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "p_common": {"choices": [2, 3, 5]},
            "q1": {"choices": [3, 7]},
            "q2": {"choices": [2, 5]},
            "e1": {"min": 1, "max": 2, "step": 1},
            "e2": {"min": 2, "max": 3, "step": 1},
            "a": {"derived": "p_common * (q1 ** e1)"},
            "b": {"derived": "p_common * (q2 ** e2)"},
            "constraints": ["q1 != q2", "p_common != q1", "p_common != q2"]
          },
          "prompt_template": "Find the HCF of $[[a]]$ and $[[b]]$ using prime factorisation.",
          "target_answer": "[[p_common]]",
          "solution_steps_template": [
            "Prime factorise $[[a]]$ and $[[b]]$ using the Ladder Method.",
            "Select only the common prime factor $[[p_common]]$ with its smallest exponent ($1$).",
            "$\\text{HCF} = [[p_common]]$"
          ]
        },
        {
          "task_id": "prime_factorise_with_larger_primes",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "p1": {"choices": [2, 3]},
            "p2": {"choices": [3, 5, 7]},
            "p3": {"choices": [11, 13]},
            "n": {"derived": "p1 * p2 * p3"},
            "constraints": ["p1 < p2", "p2 < p3"]
          },
          "prompt_template": "Write $[[n]]$ as a product of its prime factors using the Ladder Method.",
          "target_answer": "[[p1]] \\times [[p2]] \\times [[p3]]",
          "solution_steps_template": [
            "Divide $[[n]]$ by the smallest prime factor $[[p1]]$, then $[[p2]]$, and finally $[[p3]]$.",
            "$[[n]] = [[p1]] \\times [[p2]] \\times [[p3]]$"
          ]
        }
      ]
    }
  },
  "trap_diagnostics": [
    {
      "trap_id": "swapped_hcf_and_lcm_rules",
      "applies_to_tasks": ["hcf_two_numbers", "lcm_two_numbers", "hcf_three_numbers", "lcm_three_numbers", "hcf_single_common_prime"],
      "trigger_condition": "(asked_metric == 'HCF' and submitted_val == lcm(inputs)) or (asked_metric == 'LCM' and submitted_val == gcd(inputs))",
      "feedback": "Check which one was asked! HCF uses 'Common factors, smallest power' (at most the smallest given number). LCM uses 'All unique factors, highest powers' (at least the largest given number)."
    },
    {
      "trap_id": "dropped_non_common_factor_in_lcm",
      "applies_to_tasks": ["lcm_two_numbers", "lcm_three_numbers", "lcm_asymmetric_unique_factors"],
      "trigger_condition": "submitted_val < max(inputs) or (submitted_val % a != 0 or submitted_val % b != 0)",
      "feedback": "Remember the LCM rule: 'All unique factors, highest powers'. You must include prime factors that appear in only one number and take the highest exponent of every prime."
    },
    {
      "trap_id": "used_composite_or_one_in_prime_factorisation",
      "applies_to_tasks": ["prime_factorise_exponential", "prime_factorise_with_larger_primes"],
      "trigger_condition": "product_equals_n and contains_non_prime_base(submitted_expr)",
      "feedback": "In prime factorisation, every base must be a prime number (2, 3, 5, 7, 11, 13, ...). Break down any composite bases further, and never include 1 as a prime factor."
    }
  ],
  "prerequisite_ids": ["gr9_num_001"],
  "fire_credit_weights": {
    "gr9_num_001": 0.15
  },
  "is_diagnostic_anchor": true
}
```

### `gr9_rat_001/spec.json`
```json
{
  "node_id": "gr9_rat_001",
  "title": "Dividing and Scaling Quantities in a Given Ratio",
  "grade": 9,
  "term": 1,
  "topic": "Ratio, Rate and Proportion",
  "generator_module": "generators.grade9.ratios_divide_and_scale",
  "working_mode": "single_answer",
  "mastery_streak_required": 5,
  "streak_reset_policy": "hard_reset",
  "review_reps_required": 2,
  "grading_mode": "per_task",
  "calculator_policy": "allowed",
  "difficulty_ladder": {
    "q1_q2_fluency": {
      "tasks": [
        {
          "task_id": "divide_amount_two_part_ratio",
          "ui_input_type": "multi_part_inputs",
          "grading_mode": "currency_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "a": {"min": 2, "max": 7, "step": 1},
            "b": {"min": 2, "max": 7, "step": 1},
            "unit_val": {"min": 5, "max": 25, "step": 1},
            "total_parts": {"derived": "a + b"},
            "total": {"derived": "unit_val * (a + b)"},
            "share_1": {"derived": "a * unit_val"},
            "share_2": {"derived": "b * unit_val"},
            "constraints": ["gcd(a, b) == 1", "a != b", "total % (a + b) == 0"]
          },
          "prompt_template": "Divide $\\text{R}[[total]]$ in the ratio $[[a]] : [[b]]$. Enter the first and second shares in Rands.",
          "target_answer": ["[[share_1]]", "[[share_2]]"],
          "variable_ledger_template": [
            "Total amount = R[[total]]",
            "Ratio = [[a]] : [[b]]",
            "Total parts = [[total_parts]]",
            "Value of 1 part = ?",
            "First share = ?",
            "Second share = ?"
          ],
          "solution_steps_template": [
            "$\\text{Total parts} = [[a]] + [[b]]$",
            "$\\text{Total parts} = [[total_parts]]$",
            "$\\text{Value of } 1 \\text{ part} = \\frac{[[total]]}{[[total_parts]]}$",
            "$\\text{Value of } 1 \\text{ part} = \\text{R}[[unit_val]]$",
            "$\\text{First share} = [[a]] \\times [[unit_val]]$",
            "$\\text{First share} = \\text{R}[[share_1]]$",
            "$\\text{Second share} = [[b]] \\times [[unit_val]]$",
            "$\\text{Second share} = \\text{R}[[share_2]]$",
            "$\\text{Check: } [[share_1]] + [[share_2]] = [[total]]$"
          ]
        },
        {
          "task_id": "scale_integer_in_ratio",
          "ui_input_type": "math_input",
          "grading_mode": "numeric_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.01},
          "parameters": {
            "direction": {"choices": ["increase", "decrease"]},
            "small": {"min": 2, "max": 7, "step": 1},
            "large": {"min": 3, "max": 9, "step": 1},
            "k": {"min": 4, "max": 20, "step": 1},
            "original": {"derived": "small * k if direction == 'increase' else large * k"},
            "num": {"derived": "large if direction == 'increase' else small"},
            "den": {"derived": "small if direction == 'increase' else large"},
            "ratio_str": {"derived": "f'{small}:{large}'"},
            "result": {"derived": "(num * original) // den"},
            "constraints": ["gcd(small, large) == 1", "small < large"]
          },
          "prompt_template": "Calculate the result when $[[original]]$ undergoes a [[direction]] in the ratio $[[ratio_str]]$.",
          "target_answer": "[[result]]",
          "solution_steps_template": [
            "Because we must [[direction]] the value, place $[[num]]$ in the numerator and $[[den]]$ in the denominator.",
            "$\\text{New value} = \\frac{[[num]]}{[[den]]} \\times [[original]]$",
            "$\\text{New value} = [[result]]$"
          ]
        }
      ]
    },
    "q3_q4_standard": {
      "tasks": [
        {
          "task_id": "share_three_part_ratio",
          "ui_input_type": "multi_part_inputs",
          "grading_mode": "numeric_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.01},
          "parameters": {
            "a": {"min": 3, "max": 15, "step": 1},
            "b": {"min": 2, "max": 9, "step": 1},
            "c": {"min": 2, "max": 7, "step": 1},
            "unit_val": {"min": 2, "max": 12, "step": 1},
            "total_parts": {"derived": "a + b + c"},
            "total": {"derived": "unit_val * (a + b + c)"},
            "share_a": {"derived": "a * unit_val"},
            "share_b": {"derived": "b * unit_val"},
            "share_c": {"derived": "c * unit_val"},
            "constraints": ["gcd(gcd(a, b), c) == 1", "total % (a + b + c) == 0"]
          },
          "prompt_template": "Share $[[total]]$ apples between three groups in the ratio $[[a]] : [[b]] : [[c]]$. Enter the three shares in order.",
          "target_answer": ["[[share_a]]", "[[share_b]]", "[[share_c]]"],
          "variable_ledger_template": [
            "Total apples = [[total]]",
            "Ratio = [[a]] : [[b]] : [[c]]",
            "Total parts = [[total_parts]]",
            "Value of 1 part = ?",
            "Shares = ?, ?, ?"
          ],
          "solution_steps_template": [
            "$\\text{Total parts} = [[a]] + [[b]] + [[c]]$",
            "$\\text{Total parts} = [[total_parts]]$",
            "$\\text{Value of } 1 \\text{ part} = \\frac{[[total]]}{[[total_parts]]}$",
            "$\\text{Value of } 1 \\text{ part} = [[unit_val]]$",
            "$\\text{First share} = [[a]] \\times [[unit_val]]$",
            "$\\text{First share} = [[share_a]]$",
            "$\\text{Second share} = [[b]] \\times [[unit_val]]$",
            "$\\text{Second share} = [[share_b]]$",
            "$\\text{Third share} = [[c]] \\times [[unit_val]]$",
            "$\\text{Third share} = [[share_c]]$",
            "$\\text{Check: } [[share_a]] + [[share_b]] + [[share_c]] = [[total]]$"
          ]
        },
        {
          "task_id": "scale_decimal_price_in_ratio",
          "ui_input_type": "math_input",
          "grading_mode": "currency_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "direction": {"choices": ["increase", "decrease"]},
            "r_first": {"min": 2, "max": 9, "step": 1},
            "r_second": {"min": 2, "max": 9, "step": 1},
            "price_cents": {"min": 850, "max": 4550, "step": 10},
            "price_sa": {"derived": "format_sa_decimal(price_cents / 100, 2)"},
            "num": {"derived": "max(r_first, r_second) if direction == 'increase' else min(r_first, r_second)"},
            "den": {"derived": "min(r_first, r_second) if direction == 'increase' else max(r_first, r_second)"},
            "new_price_sa": {"derived": "format_sa_decimal(round((num * price_cents / 100) / den, 2), 2)"},
            "constraints": ["gcd(r_first, r_second) == 1", "r_first != r_second"]
          },
          "prompt_template": "The current price of fuel is $\\text{R}[[price_sa]]$ per litre. If the price undergoes a [[direction]] in the ratio $[[r_first]] : [[r_second]]$, calculate the new price per litre in Rands.",
          "target_answer": "[[new_price_sa]]",
          "variable_ledger_template": [
            "Current price = R[[price_sa]] per litre",
            "Ratio = [[r_first]] : [[r_second]]",
            "Direction = [[direction]]",
            "New price = ?"
          ],
          "solution_steps_template": [
            "To [[direction]] the price, use the ratio fraction $\\frac{[[num]]}{[[den]]}$.",
            "$\\text{New price} = \\frac{[[num]]}{[[den]]} \\times [[price_sa]]$",
            "$\\text{New price} = \\text{R}[[new_price_sa]]$"
          ]
        },
        {
          "task_id": "simplify_fraction_ratio",
          "ui_input_type": "math_input",
          "grading_mode": "ratio_exact",
          "rounding": null,
          "parameters": {
            "n1": {"min": 1, "max": 5, "step": 1},
            "d1": {"min": 2, "max": 6, "step": 1},
            "n2": {"min": 1, "max": 7, "step": 1},
            "d2": {"min": 3, "max": 9, "step": 1},
            "lcd": {"derived": "lcm(d1, d2)"},
            "raw_a": {"derived": "n1 * (lcd // d1)"},
            "raw_b": {"derived": "n2 * (lcd // d2)"},
            "hcf": {"derived": "gcd(raw_a, raw_b)"},
            "simp_a": {"derived": "raw_a // hcf"},
            "simp_b": {"derived": "raw_b // hcf"},
            "constraints": ["gcd(n1, d1) == 1", "gcd(n2, d2) == 1", "d1 != d2", "n1 < d1", "n2 < d2", "n1 * d2 != n2 * d1"]
          },
          "prompt_template": "Write the ratio $\\frac{[[n1]]}{[[d1]]} : \\frac{[[n2]]}{[[d2]]}$ in simplest whole-number form.",
          "target_answer": "[[simp_a]]:[[simp_b]]",
          "solution_steps_template": [
            "Find the LCD of $[[d1]]$ and $[[d2]]$, which is $[[lcd]]$.",
            "Multiply both sides by $[[lcd]]$: $[[raw_a]] : [[raw_b]]$.",
            "Divide both numbers by their HCF ($[[hcf]]$): $[[simp_a]] : [[simp_b]]$."
          ]
        }
      ]
    },
    "q5_watch_out_trap": {
      "tasks": [
        {
          "task_id": "simplify_mixed_number_ratio",
          "ui_input_type": "math_input",
          "grading_mode": "ratio_exact",
          "rounding": null,
          "parameters": {
            "w1": {"min": 1, "max": 3, "step": 1},
            "n1": {"min": 1, "max": 3, "step": 1},
            "d1": {"choices": [2, 3, 4]},
            "w2": {"min": 1, "max": 4, "step": 1},
            "n2": {"min": 1, "max": 3, "step": 1},
            "d2": {"choices": [3, 4, 5, 6]},
            "imp1": {"derived": "w1 * d1 + n1"},
            "imp2": {"derived": "w2 * d2 + n2"},
            "lcd": {"derived": "lcm(d1, d2)"},
            "raw_a": {"derived": "imp1 * (lcd // d1)"},
            "raw_b": {"derived": "imp2 * (lcd // d2)"},
            "hcf": {"derived": "gcd(raw_a, raw_b)"},
            "simp_a": {"derived": "raw_a // hcf"},
            "simp_b": {"derived": "raw_b // hcf"},
            "constraints": ["gcd(n1, d1) == 1", "gcd(n2, d2) == 1", "n1 < d1", "n2 < d2", "gcd(raw_a, raw_b) > 1", "simp_a != simp_b"]
          },
          "prompt_template": "Simplify the ratio $[[w1]]\\frac{[[n1]]}{[[d1]]} : [[w2]]\\frac{[[n2]]}{[[d2]]}$ to its simplest whole-number form.",
          "target_answer": "[[simp_a]]:[[simp_b]]",
          "solution_steps_template": [
            "Convert both mixed numbers to improper fractions: $\\frac{[[imp1]]}{[[d1]]} : \\frac{[[imp2]]}{[[d2]]}$.",
            "Multiply both sides by the LCD ($[[lcd]]$): $[[raw_a]] : [[raw_b]]$.",
            "Divide both whole numbers by their HCF ($[[hcf]]$): $[[simp_a]] : [[simp_b]]$."
          ]
        },
        {
          "task_id": "scale_trap_ascending_or_rounded",
          "ui_input_type": "math_input",
          "grading_mode": "numeric_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.01},
          "parameters": {
            "direction": {"choices": ["increase", "decrease"]},
            "small": {"min": 2, "max": 6, "step": 1},
            "large": {"min": 3, "max": 7, "step": 1},
            "value": {"min": 25, "max": 95, "step": 1},
            "num": {"derived": "large if direction == 'increase' else small"},
            "den": {"derived": "small if direction == 'increase' else large"},
            "ratio_str": {"derived": "f'{small}:{large}' if direction == 'increase' else f'{large}:{small}'"},
            "result_sa": {"derived": "format_sa_decimal(round((num * value) / den, 2), 2)"},
            "constraints": ["gcd(small, large) == 1", "small < large", "(direction == 'increase' and value % small != 0) or (direction == 'decrease' and value % large != 0)"]
          },
          "prompt_template": "Calculate the result when $[[value]]$ undergoes a [[direction]] in the ratio $[[ratio_str]]$. Round your answer to two decimal places if necessary.",
          "target_answer": "[[result_sa]]",
          "variable_ledger_template": [
            "Original value = [[value]]",
            "Ratio = [[ratio_str]]",
            "Direction = [[direction]]",
            "New value = ?"
          ],
          "solution_steps_template": [
            "Identify the correct fraction to [[direction]] the value: $\\frac{[[num]]}{[[den]]}$.",
            "$\\text{New value} = \\frac{[[num]]}{[[den]]} \\times [[value]]$",
            "$\\text{New value} = [[result_sa]]$"
          ]
        }
      ]
    }
  },
  "trap_diagnostics": [
    {
      "trap_id": "inverted_scale_fraction",
      "applies_to_tasks": ["scale_integer_in_ratio", "scale_decimal_price_in_ratio", "scale_trap_ascending_or_rounded"],
      "trigger_condition": "abs(submitted_value - (den / num) * original_value) <= 0.05",
      "feedback": "Check whether the question asked for an increase or a decrease! To increase, put the larger number on top (Large / Small). To decrease, put the smaller number on top (Small / Large)."
    },
    {
      "trap_id": "divided_by_single_part_instead_of_total",
      "applies_to_tasks": ["divide_amount_two_part_ratio", "share_three_part_ratio"],
      "trigger_condition": "submitted_share_1 == total / a or submitted_share_2 == total / b",
      "feedback": "Before dividing the total quantity, add all the parts in the ratio together to get the total number of parts. Always perform a sum-back check to confirm your shares add back up to the original total."
    },
    {
      "trap_id": "unreduced_ratio_after_lcd",
      "applies_to_tasks": ["simplify_fraction_ratio", "simplify_mixed_number_ratio"],
      "trigger_condition": "submitted_ratio == f'{raw_a}:{raw_b}' and gcd(raw_a, raw_b) > 1",
      "feedback": "You cleared the fractions correctly using the LCD, but your ratio is not yet in simplest form! Divide both numbers by their HCF to reduce the ratio completely."
    }
  ],
  "prerequisite_ids": ["gr9_num_004"],
  "fire_credit_weights": {
    "gr9_num_004": 0.35
  },
  "is_diagnostic_anchor": true
}
```

---

## You

Update ONLY the 5 spec.json files from Batch 1 to apply Rule 6: switch to [[param]] placeholders, add target_answer to every task, set top-level grading_mode to "per_task" where mixed, fix capitalised prompt starts, and ensure strictly one '=' per line in solution_steps_template.

---

## AI Studio

### `gr9_num_001/spec.json`
```json
{
  "node_id": "gr9_num_001",
  "title": "Classifying Real, Irrational, Non-Real and Undefined Numbers",
  "grade": 9,
  "term": 1,
  "topic": "The Real Number System",
  "generator_module": "generators.grade9.real_number_classification",
  "working_mode": "single_answer",
  "mastery_streak_required": 5,
  "streak_reset_policy": "hard_reset",
  "review_reps_required": 2,
  "grading_mode": "set_classification",
  "calculator_policy": "forbidden",
  "difficulty_ladder": {
    "q1_q2_fluency": {
      "tasks": [
        {
          "task_id": "classify_signed_integer",
          "ui_input_type": "multi_select_chips",
          "grading_mode": "set_classification",
          "rounding": null,
          "parameters": {
            "n": {"min": -25, "max": 25, "step": 1},
            "expected_sets": {"derived": "['N', 'N0', 'Z', 'Q', 'R'] if n > 0 else (['N0', 'Z', 'Q', 'R'] if n == 0 else ['Z', 'Q', 'R'])"},
            "choices": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"],
            "constraints": []
          },
          "prompt_template": "Select all number sets to which $[[n]]$ belongs.",
          "target_answer": "[[expected_sets]]",
          "solution_steps_template": [
            "Check whether $[[n]]$ is positive, zero, or negative.",
            "If $[[n]] > 0$, it belongs to $\\mathbb{N}, \\mathbb{N}_0, \\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$.",
            "If $[[n]] = 0$, it starts in Whole Numbers and belongs to $\\mathbb{N}_0, \\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$.",
            "If $[[n]] < 0$, it starts in Integers and belongs to $\\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$."
          ]
        },
        {
          "task_id": "classify_fraction_or_terminating_decimal",
          "ui_input_type": "multi_select_chips",
          "grading_mode": "set_classification",
          "rounding": null,
          "parameters": {
            "num": {"min": 1, "max": 19, "step": 1},
            "den": {"choices": [2, 4, 5, 8, 10, 20, 25]},
            "display_form": {"choices": ["fraction", "terminating_decimal"]},
            "expr_latex": {"derived": "frac_or_sa_decimal(num, den, display_form)"},
            "expected_sets": {"derived": "['Q', 'R']"},
            "choices": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"],
            "constraints": ["gcd(num, den) == 1", "num % den != 0"]
          },
          "prompt_template": "Select all number sets to which $[[expr_latex]]$ belongs.",
          "target_answer": "[[expected_sets]]",
          "solution_steps_template": [
            "Write the number in fraction form $\\frac{a}{b}$ with integers $a$ and $b$ ($b \\neq 0$).",
            "$[[expr_latex]] = \\frac{[[num]]}{[[den]]}$",
            "Since it is not a whole number, it does not belong to $\\mathbb{N}, \\mathbb{N}_0,$ or $\\mathbb{Z}$.",
            "Therefore, it belongs to $\\mathbb{Q}$ and $\\mathbb{R}$."
          ]
        },
        {
          "task_id": "classify_basic_irrational_surd",
          "ui_input_type": "multi_select_chips",
          "grading_mode": "set_classification",
          "rounding": null,
          "parameters": {
            "n": {"min": 2, "max": 30, "step": 1},
            "expected_sets": {"derived": "[\"Q'\", 'R']"},
            "choices": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"],
            "constraints": ["not is_perfect_square(n)"]
          },
          "prompt_template": "Select all number sets to which $\\sqrt{[[n]]}$ belongs.",
          "target_answer": "[[expected_sets]]",
          "solution_steps_template": [
            "Check whether $[[n]]$ is a perfect square.",
            "Since $[[n]]$ is not a perfect square, $\\sqrt{[[n]]}$ is a non-terminating, non-recurring decimal.",
            "Therefore, $\\sqrt{[[n]]}$ belongs to $\\mathbb{Q}'$ and $\\mathbb{R}$."
          ]
        }
      ]
    },
    "q3_q4_standard": {
      "tasks": [
        {
          "task_id": "classify_simplifiable_root_quotient",
          "ui_input_type": "multi_select_chips",
          "grading_mode": "set_classification",
          "rounding": null,
          "parameters": {
            "k": {"min": 2, "max": 5, "step": 1},
            "s": {"min": 2, "max": 6, "step": 1},
            "num": {"derived": "k * s * s"},
            "expected_sets": {"derived": "['N', 'N0', 'Z', 'Q', 'R']"},
            "choices": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"],
            "constraints": []
          },
          "prompt_template": "Simplify first, then select all number sets to which $\\sqrt{\\frac{[[num]]}{[[k]]}}$ belongs.",
          "target_answer": "[[expected_sets]]",
          "solution_steps_template": [
            "Simplify the fraction inside the square root first:",
            "$\\sqrt{\\frac{[[num]]}{[[k]]}} = \\sqrt{[[s]]^2}$",
            "$\\sqrt{[[s]]^2} = [[s]]$",
            "Since $[[s]]$ is a positive counting number, it belongs to $\\mathbb{N}, \\mathbb{N}_0, \\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$."
          ]
        },
        {
          "task_id": "classify_root_in_denominator",
          "ui_input_type": "multi_select_chips",
          "grading_mode": "set_classification",
          "rounding": null,
          "parameters": {
            "s": {"min": 2, "max": 7, "step": 1},
            "sq": {"derived": "s * s"},
            "expected_sets": {"derived": "['Q', 'R']"},
            "choices": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"],
            "constraints": []
          },
          "prompt_template": "Simplify first, then select all number sets to which $\\frac{1}{\\sqrt{[[sq]]}}$ belongs.",
          "target_answer": "[[expected_sets]]",
          "solution_steps_template": [
            "Evaluate the square root in the denominator:",
            "$\\frac{1}{\\sqrt{[[sq]]}} = \\frac{1}{[[s]]}$",
            "Since $\\frac{1}{[[s]]}$ is a simplified fraction of integers with $[[s]] \\neq 0$, it belongs to $\\mathbb{Q}$ and $\\mathbb{R}$."
          ]
        },
        {
          "task_id": "classify_recurring_decimal_or_zero_numerator",
          "ui_input_type": "multi_select_chips",
          "grading_mode": "set_classification",
          "rounding": null,
          "parameters": {
            "whole": {"min": 0, "max": 12, "step": 1},
            "rep": {"min": 12, "max": 89, "step": 1},
            "den": {"min": 2, "max": 19, "step": 1},
            "variant": {"choices": ["recurring_decimal", "zero_over_den"]},
            "expr_latex": {"derived": "f'{whole},\\\\overline{{{rep}}}' if variant == 'recurring_decimal' else f'\\\\frac{{0}}{{{den}}}'"},
            "expected_sets": {"derived": "['Q', 'R'] if variant == 'recurring_decimal' else ['N0', 'Z', 'Q', 'R']"},
            "choices": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"],
            "constraints": ["rep % 11 != 0"]
          },
          "prompt_template": "Select all number sets to which $[[expr_latex]]$ belongs.",
          "target_answer": "[[expected_sets]]",
          "solution_steps_template": [
            "For a recurring decimal $[[whole]],\\overline{[[rep]]}$, the repeating pattern means it can be written as $\\frac{a}{b}$, so it belongs to $\\mathbb{Q}$ and $\\mathbb{R}$.",
            "For $\\frac{0}{[[den]]}$, zero divided by any non-zero integer equals $0$.",
            "$\\frac{0}{[[den]]} = 0$",
            "Zero belongs to $\\mathbb{N}_0, \\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$ (and not $\\mathbb{N}$)."
          ]
        }
      ]
    },
    "q5_watch_out_trap": {
      "tasks": [
        {
          "task_id": "classify_non_real_vs_odd_root_negative",
          "ui_input_type": "multi_select_chips",
          "grading_mode": "set_classification",
          "rounding": null,
          "parameters": {
            "base": {"min": 2, "max": 5, "step": 1},
            "rad_even": {"min": 2, "max": 25, "step": 1},
            "rad_odd": {"derived": "base * base * base"},
            "root_type": {"choices": ["even_square_root", "odd_cube_root"]},
            "expr_latex": {"derived": "f'\\\\sqrt{{-{rad_even}}}' if root_type == 'even_square_root' else f'\\\\sqrt[3]{{-{rad_odd}}}'"},
            "expected_sets": {"derived": "['Non-Real'] if root_type == 'even_square_root' else ['Z', 'Q', 'R']"},
            "choices": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"],
            "constraints": []
          },
          "prompt_template": "Select the correct classification for $[[expr_latex]]$.",
          "target_answer": "[[expected_sets]]",
          "solution_steps_template": [
            "Check the root index on $[[expr_latex]]$.",
            "An even root (square root) of a negative number has no real solution because multiplying two negatives gives a positive and multiplying two positives gives a positive, so $\\sqrt{-[[rad_even]]}$ is Non-Real.",
            "An odd root (cube root) of a negative number is real:",
            "$\\sqrt[3]{-[[rad_odd]]} = -[[base]]$",
            "Therefore, $- [[base]]$ belongs to $\\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$."
          ]
        },
        {
          "task_id": "classify_division_by_zero",
          "ui_input_type": "multi_select_chips",
          "grading_mode": "set_classification",
          "rounding": null,
          "parameters": {
            "num": {"min": 1, "max": 24, "step": 1},
            "expected_sets": {"derived": "['Undefined']"},
            "choices": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"],
            "constraints": []
          },
          "prompt_template": "Select the correct classification for $\\frac{[[num]]}{0}$.",
          "target_answer": "[[expected_sets]]",
          "solution_steps_template": [
            "Inspect the denominator of $\\frac{[[num]]}{0}$.",
            "The denominator is $0$, and division by zero is not permitted in mathematics.",
            "Therefore, $\\frac{[[num]]}{0}$ is Undefined."
          ]
        },
        {
          "task_id": "classify_terminating_pi_lookalike",
          "ui_input_type": "multi_select_chips",
          "grading_mode": "set_classification",
          "rounding": null,
          "parameters": {
            "decimal_str": {"choices": ["3,1415", "3,14", "3,142", "3,1416"]},
            "expected_sets": {"derived": "['Q', 'R']"},
            "choices": ["N", "N0", "Z", "Q", "Q'", "R", "Non-Real", "Undefined"],
            "constraints": []
          },
          "prompt_template": "Select all number sets to which $[[decimal_str]]$ belongs.",
          "target_answer": "[[expected_sets]]",
          "solution_steps_template": [
            "Check whether $[[decimal_str]]$ continues forever without repeating, or stops.",
            "There are no ellipsis dots ($\\dots$), so $[[decimal_str]]$ is a terminating decimal.",
            "Every terminating decimal can be written as a fraction $\\frac{a}{b}$ with $a, b \\in \\mathbb{Z}$ and $b \\neq 0$.",
            "Therefore, $[[decimal_str]]$ belongs to $\\mathbb{Q}$ and $\\mathbb{R}$ (it is not $\\pi$)."
          ]
        }
      ]
    }
  },
  "trap_diagnostics": [
    {
      "trap_id": "zero_numerator_as_undefined",
      "applies_to_tasks": ["classify_recurring_decimal_or_zero_numerator"],
      "trigger_condition": "variant == 'zero_over_den' and 'Undefined' in selected_sets",
      "feedback": "Check where the zero is! Zero divided by a non-zero number equals 0, which belongs to N0, Z, Q, and R. Division is only Undefined when 0 is in the denominator."
    },
    {
      "trap_id": "terminating_decimal_as_irrational",
      "applies_to_tasks": ["classify_terminating_pi_lookalike", "classify_fraction_or_terminating_decimal"],
      "trigger_condition": "\"Q'\" in selected_sets",
      "feedback": "Look closely at the decimal: it stops and has no trailing dots (...). Every terminating decimal can be written as a fraction of integers, so it is Rational (Q), not irrational!"
    },
    {
      "trap_id": "odd_root_negative_as_non_real",
      "applies_to_tasks": ["classify_non_real_vs_odd_root_negative"],
      "trigger_condition": "root_type == 'odd_cube_root' and 'Non-Real' in selected_sets",
      "feedback": "Check the root index! Only even roots (such as square roots) of negative numbers are Non-Real. A cube root of a negative number is negative and Real (Z, Q, R)."
    },
    {
      "trap_id": "zero_included_in_natural_numbers",
      "applies_to_tasks": ["classify_signed_integer", "classify_recurring_decimal_or_zero_numerator"],
      "trigger_condition": "simplified_value == 0 and 'N' in selected_sets",
      "feedback": "Remember that Natural Numbers (N) start at 1: {1; 2; 3; ...}. Zero starts in Whole Numbers (N0) and also belongs to Z, Q, and R, but not N."
    }
  ],
  "prerequisite_ids": [],
  "fire_credit_weights": {},
  "is_diagnostic_anchor": true
}
```

### `gr9_num_002/spec.json`
```json
{
  "node_id": "gr9_num_002",
  "title": "Bounding Irrational Surds Between Consecutive Integers",
  "grade": 9,
  "term": 1,
  "topic": "The Real Number System",
  "generator_module": "generators.grade9.surd_bounding",
  "working_mode": "single_answer",
  "mastery_streak_required": 5,
  "streak_reset_policy": "hard_reset",
  "review_reps_required": 2,
  "grading_mode": "per_task",
  "calculator_policy": "forbidden",
  "difficulty_ladder": {
    "q1_q2_fluency": {
      "tasks": [
        {
          "task_id": "bound_small_square_root",
          "ui_input_type": "two_box_bounds",
          "grading_mode": "integer_bounds",
          "rounding": null,
          "parameters": {
            "k": {"min": 1, "max": 6, "step": 1},
            "n": {"min": 2, "max": 48, "step": 1},
            "low_sq": {"derived": "k * k"},
            "high_sq": {"derived": "(k + 1) * (k + 1)"},
            "k_next": {"derived": "k + 1"},
            "constraints": ["k * k < n", "n < (k + 1) * (k + 1)"]
          },
          "prompt_template": "Between which two consecutive integers does $\\sqrt{[[n]]}$ lie? Enter the lower and upper integers.",
          "target_answer": ["[[k]]", "[[k_next]]"],
          "solution_steps_template": [
            "Find the nearest perfect squares below and above $[[n]]$, which are $[[low_sq]]$ and $[[high_sq]]$.",
            "Write the square root inequality: $\\sqrt{[[low_sq]]} < \\sqrt{[[n]]} < \\sqrt{[[high_sq]]}$.",
            "Simplify the perfect squares: $[[k]] < \\sqrt{[[n]]} < [[k_next]]$.",
            "Therefore, $\\sqrt{[[n]]}$ lies between $[[k]]$ and $[[k_next]]$."
          ]
        }
      ]
    },
    "q3_q4_standard": {
      "tasks": [
        {
          "task_id": "bound_medium_square_root",
          "ui_input_type": "two_box_bounds",
          "grading_mode": "integer_bounds",
          "rounding": null,
          "parameters": {
            "k": {"min": 7, "max": 11, "step": 1},
            "n": {"min": 50, "max": 143, "step": 1},
            "low_sq": {"derived": "k * k"},
            "high_sq": {"derived": "(k + 1) * (k + 1)"},
            "k_next": {"derived": "k + 1"},
            "constraints": ["k * k < n", "n < (k + 1) * (k + 1)"]
          },
          "prompt_template": "Determine the two consecutive integers between which $\\sqrt{[[n]]}$ lies.",
          "target_answer": ["[[k]]", "[[k_next]]"],
          "solution_steps_template": [
            "Identify the nearest perfect squares around $[[n]]$:",
            "$[[k]]^2 = [[low_sq]]$",
            "$[[k_next]]^2 = [[high_sq]]$",
            "Write the inequality with square roots: $\\sqrt{[[low_sq]]} < \\sqrt{[[n]]} < \\sqrt{[[high_sq]]}$.",
            "Simplify the outer square roots: $[[k]] < \\sqrt{[[n]]} < [[k_next]]$.",
            "Therefore, $\\sqrt{[[n]]}$ lies between $[[k]]$ and $[[k_next]]$."
          ]
        }
      ]
    },
    "q5_watch_out_trap": {
      "tasks": [
        {
          "task_id": "bound_near_boundary_surd",
          "ui_input_type": "two_box_bounds",
          "grading_mode": "integer_bounds",
          "rounding": null,
          "parameters": {
            "boundary": {"min": 3, "max": 13, "step": 1},
            "offset": {"choices": [-2, -1, 1, 2]},
            "n": {"derived": "boundary * boundary + offset"},
            "k": {"derived": "boundary - 1 if offset < 0 else boundary"},
            "k_next": {"derived": "k + 1"},
            "low_sq": {"derived": "k * k"},
            "high_sq": {"derived": "(k + 1) * (k + 1)"},
            "constraints": ["not is_perfect_square(n)", "k * k < n", "n < (k + 1) * (k + 1)"]
          },
          "prompt_template": "Without using a calculator, find the two consecutive integers between which $\\sqrt{[[n]]}$ lies.",
          "target_answer": ["[[k]]", "[[k_next]]"],
          "solution_steps_template": [
            "Notice that $[[n]]$ sits very close to the perfect square $[[boundary]]^2$, so check both sides carefully.",
            "The nearest perfect squares enclosing $[[n]]$ are $[[low_sq]]$ and $[[high_sq]]$.",
            "$\\sqrt{[[low_sq]]} < \\sqrt{[[n]]} < \\sqrt{[[high_sq]]}$",
            "$[[k]] < \\sqrt{[[n]]} < [[k_next]]$"
          ]
        },
        {
          "task_id": "select_correct_surd_inequality",
          "ui_input_type": "single_select_mcq",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "k": {"min": 3, "max": 10, "step": 1},
            "n": {"min": 10, "max": 120, "step": 1},
            "low_sq": {"derived": "k * k"},
            "high_sq": {"derived": "(k + 1) * (k + 1)"},
            "k_next": {"derived": "k + 1"},
            "n_minus_1": {"derived": "n - 1"},
            "n_plus_1": {"derived": "n + 1"},
            "choices": [
              "$[[k]] < \\sqrt{[[n]]} < [[k_next]]$",
              "$[[low_sq]] < \\sqrt{[[n]]} < [[high_sq]]$",
              "$[[n_minus_1]] < \\sqrt{[[n]]} < [[n_plus_1]]$",
              "$[[k]] > \\sqrt{[[n]]} > [[k_next]]$"
            ],
            "constraints": ["k * k < n", "n < (k + 1) * (k + 1)"]
          },
          "prompt_template": "Which statement correctly shows the two consecutive integers between which $\\sqrt{[[n]]}$ lies?",
          "target_answer": "$[[k]] < \\sqrt{[[n]]} < [[k_next]]$",
          "solution_steps_template": [
            "Bracket $[[n]]$ between the nearest perfect squares: $[[low_sq]] < [[n]] < [[high_sq]]$.",
            "Take the square root of each part: $\\sqrt{[[low_sq]]} < \\sqrt{[[n]]} < \\sqrt{[[high_sq]]}$.",
            "Simplify the perfect squares: $[[k]] < \\sqrt{[[n]]} < [[k_next]]$."
          ]
        }
      ]
    }
  },
  "trap_diagnostics": [
    {
      "trap_id": "forgot_to_take_square_root",
      "applies_to_tasks": ["bound_small_square_root", "bound_medium_square_root", "bound_near_boundary_surd", "select_correct_surd_inequality"],
      "trigger_condition": "lower_bound == k*k and upper_bound == (k + 1)*(k + 1)",
      "feedback": "You found the nearest perfect squares, which is Step 1! Now complete Step 3 by taking the square root of both outer numbers to get consecutive integers."
    },
    {
      "trap_id": "bounded_radicand_directly",
      "applies_to_tasks": ["bound_small_square_root", "bound_medium_square_root", "bound_near_boundary_surd", "select_correct_surd_inequality"],
      "trigger_condition": "lower_bound == n - 1 and upper_bound == n + 1",
      "feedback": "Careful: you bounded the number inside the root instead of the square root itself! Bracket the radicand between perfect squares first, then simplify their square roots."
    },
    {
      "trap_id": "reversed_inequality_sign",
      "applies_to_tasks": ["select_correct_surd_inequality"],
      "trigger_condition": "selected_choice == f'${k} > \\\\sqrt{{{n}}} > {k_next}$'",
      "feedback": "Check the direction of the inequality signs! Because the lower integer is smaller than the surd, use the less-than symbol (<) pointing towards the smaller number."
    }
  ],
  "prerequisite_ids": ["gr9_num_001"],
  "fire_credit_weights": {
    "gr9_num_001": 0.25
  },
  "is_diagnostic_anchor": false
}
```

### `gr9_num_003/spec.json`
```json
{
  "node_id": "gr9_num_003",
  "title": "Number Properties and Distributive Bracket Traps",
  "grade": 9,
  "term": 1,
  "topic": "Properties of Real Numbers",
  "generator_module": "generators.grade9.number_properties_and_distribution",
  "working_mode": "single_answer",
  "mastery_streak_required": 5,
  "streak_reset_policy": "hard_reset",
  "review_reps_required": 2,
  "grading_mode": "symbolic_exact",
  "calculator_policy": "forbidden",
  "difficulty_ladder": {
    "q1_q2_fluency": {
      "tasks": [
        {
          "task_id": "evaluate_identity_or_zero_rule",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 2, "max": 95, "step": 1},
            "rule_type": {"choices": ["plus_zero", "times_one", "times_zero"]},
            "expr_latex": {"derived": "f'{a} + 0' if rule_type == 'plus_zero' else (f'{a} \\\\times 1' if rule_type == 'times_one' else f'{a} \\\\times 0')"},
            "expected": {"derived": "a if rule_type in ['plus_zero', 'times_one'] else 0"},
            "constraints": []
          },
          "prompt_template": "Evaluate: $[[expr_latex]]$",
          "target_answer": "[[expected]]",
          "solution_steps_template": [
            "Check the operation and whether $0$ or $1$ is used.",
            "$[[expr_latex]] = [[expected]]$"
          ]
        },
        {
          "task_id": "identify_number_property",
          "ui_input_type": "single_select_mcq",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 2, "max": 12, "step": 1},
            "b": {"min": 2, "max": 12, "step": 1},
            "c": {"min": 2, "max": 12, "step": 1},
            "target_property": {"choices": ["Commutative Property", "Associative Property", "Distributive Property", "Identity Element for Addition"]},
            "statement_latex": {"derived": "f'{a} + {b} = {b} + {a}' if target_property == 'Commutative Property' else (f'({a} + {b}) + {c} = {a} + ({b} + {c})' if target_property == 'Associative Property' else (f'{a}({b} + {c}) = {a}({b}) + {a}({c})' if target_property == 'Distributive Property' else f'{a} + 0 = {a}'))"},
            "choices": ["Commutative Property", "Associative Property", "Distributive Property", "Identity Element for Addition"],
            "constraints": ["a != b", "b != c", "a != c"]
          },
          "prompt_template": "Which number property is illustrated by $[[statement_latex]]$?",
          "target_answer": "[[target_property]]",
          "solution_steps_template": [
            "Compare the left-hand side and right-hand side to see whether order changed (Commutative), grouping brackets moved (Associative), a bracket was multiplied out (Distributive), or $0$ was added (Identity).",
            "The property shown is [[target_property]]."
          ]
        },
        {
          "task_id": "expand_left_distribution",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 2, "max": 9, "step": 1},
            "b": {"min": 1, "max": 12, "step": 1},
            "var": {"choices": ["x", "y", "m", "p"]},
            "prod": {"derived": "a * b"},
            "constraints": []
          },
          "prompt_template": "Expand using the distributive property: $[[a]]([[var]] + [[b]])$",
          "target_answer": "[[a]][[var]] + [[prod]]",
          "solution_steps_template": [
            "Multiply every term inside the bracket by $[[a]]$:",
            "$[[a]]([[var]] + [[b]]) = [[a]] \\times [[var]] + [[a]] \\times [[b]]$",
            "$[[a]]([[var]] + [[b]]) = [[a]][[var]] + [[prod]]$"
          ]
        }
      ]
    },
    "q3_q4_standard": {
      "tasks": [
        {
          "task_id": "expand_right_distribution",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 2, "max": 9, "step": 1},
            "b": {"min": 1, "max": 12, "step": 1},
            "var": {"choices": ["x", "y", "a", "k"]},
            "prod": {"derived": "a * b"},
            "constraints": ["var != 'a' or a != 1"]
          },
          "prompt_template": "Expand using the distributive property: $([[var]] + [[b]])[[a]]$",
          "target_answer": "[[a]][[var]] + [[prod]]",
          "solution_steps_template": [
            "Even when $[[a]]$ is written on the right of the bracket, multiply every term inside by $[[a]]$:",
            "$([[var]] + [[b]])[[a]] = [[var]] \\times [[a]] + [[b]] \\times [[a]]$",
            "$([[var]] + [[b]])[[a]] = [[a]][[var]] + [[prod]]$"
          ]
        },
        {
          "task_id": "expand_and_collect_like_terms",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 2, "max": 7, "step": 1},
            "b": {"min": 1, "max": 9, "step": 1},
            "c": {"min": 1, "max": 15, "step": 1},
            "var": {"choices": ["x", "y", "n"]},
            "ab": {"derived": "a * b"},
            "const_sum": {"derived": "a * b + c"},
            "constraints": []
          },
          "prompt_template": "Expand and simplify: $[[a]]([[var]] + [[b]]) + [[c]]$",
          "target_answer": "[[a]][[var]] + [[const_sum]]",
          "solution_steps_template": [
            "First multiply $[[a]]$ into the bracket:",
            "$[[a]]([[var]] + [[b]]) + [[c]] = [[a]][[var]] + [[ab]] + [[c]]$",
            "Collect the constant like terms:",
            "$[[a]]([[var]] + [[b]]) + [[c]] = [[a]][[var]] + [[const_sum]]$"
          ]
        }
      ]
    },
    "q5_watch_out_trap": {
      "tasks": [
        {
          "task_id": "simplify_addition_outside_bracket",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 2, "max": 12, "step": 1},
            "b": {"min": 1, "max": 12, "step": 1},
            "var": {"choices": ["x", "y", "m"]},
            "const_sum": {"derived": "a + b"},
            "constraints": []
          },
          "prompt_template": "Simplify carefully: $[[a]] + ([[var]] + [[b]])$",
          "target_answer": "[[var]] + [[const_sum]]",
          "solution_steps_template": [
            "Notice the $+$ sign between $[[a]]$ and the bracket, so $[[a]]$ does not multiply the bracket.",
            "$[[a]] + ([[var]] + [[b]]) = [[a]] + [[var]] + [[b]]$",
            "$[[a]] + ([[var]] + [[b]]) = [[var]] + [[const_sum]]$"
          ]
        },
        {
          "task_id": "evaluate_zero_division_contrast",
          "ui_input_type": "single_select_mcq",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 2, "max": 25, "step": 1},
            "form": {"choices": ["zero_over_a", "a_over_zero"]},
            "expr_latex": {"derived": "f'\\\\frac{{0}}{{{a}}}' if form == 'zero_over_a' else f'\\\\frac{{{a}}}{{0}}'"},
            "expected_choice": {"derived": "'$0$' if form == 'zero_over_a' else 'Undefined'"},
            "choices": ["$0$", "$[[a]]$", "Undefined", "$1$"],
            "constraints": []
          },
          "prompt_template": "Evaluate $[[expr_latex]]$.",
          "target_answer": "[[expected_choice]]",
          "solution_steps_template": [
            "Check whether $0$ is in the numerator or the denominator.",
            "Zero divided by a non-zero number equals $0$, whereas any number divided by $0$ is Undefined."
          ]
        },
        {
          "task_id": "expand_coefficient_inside_bracket",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 2, "max": 8, "step": 1},
            "coeff": {"min": 2, "max": 5, "step": 1},
            "b": {"min": 1, "max": 9, "step": 1},
            "var": {"choices": ["x", "y"]},
            "first_coeff": {"derived": "a * coeff"},
            "second_const": {"derived": "a * b"},
            "constraints": []
          },
          "prompt_template": "Expand and simplify: $[[a]]([[coeff]][[var]] + [[b]])$",
          "target_answer": "[[first_coeff]][[var]] + [[second_const]]",
          "solution_steps_template": [
            "Multiply both $[[coeff]][[var]]$ and $[[b]]$ by $[[a]]$:",
            "$[[a]]([[coeff]][[var]] + [[b]]) = [[a]] \\times [[coeff]][[var]] + [[a]] \\times [[b]]$",
            "$[[a]]([[coeff]][[var]] + [[b]]) = [[first_coeff]][[var]] + [[second_const]]$"
          ]
        }
      ]
    }
  },
  "trap_diagnostics": [
    {
      "trap_id": "distributed_across_plus_sign",
      "applies_to_tasks": ["simplify_addition_outside_bracket"],
      "trigger_condition": "submitted_expr == a * var + a * b",
      "feedback": "Check the sign in front of the bracket! In a + (x + b), there is a '+' sign between a and the bracket, so you are adding, not multiplying by a."
    },
    {
      "trap_id": "dropped_second_term_distribution",
      "applies_to_tasks": ["expand_left_distribution", "expand_right_distribution", "expand_coefficient_inside_bracket"],
      "trigger_condition": "submitted_expr == a * coeff * var + b (or a * var + b)",
      "feedback": "You multiplied the first term inside the bracket, but forgot to multiply the second term! Multiply every term inside the bracket by the number outside."
    },
    {
      "trap_id": "zero_identity_confusion",
      "applies_to_tasks": ["evaluate_identity_or_zero_rule"],
      "trigger_condition": "(rule_type == 'plus_zero' and submitted_expr == 0) or (rule_type == 'times_zero' and submitted_expr == a)",
      "feedback": "Check the operation sign! Adding 0 keeps a number the same (a + 0 = a), while multiplying by 0 always produces 0 (a x 0 = 0)."
    }
  ],
  "prerequisite_ids": ["gr9_num_001"],
  "fire_credit_weights": {
    "gr9_num_001": 0.2
  },
  "is_diagnostic_anchor": false
}
```

### `gr9_num_004/spec.json`
```json
{
  "node_id": "gr9_num_004",
  "title": "Prime Factorisation (Ladder Method), HCF and LCM",
  "grade": 9,
  "term": 1,
  "topic": "Whole Numbers, Factors and Multiples",
  "generator_module": "generators.grade9.prime_factorisation_hcf_lcm",
  "working_mode": "single_answer",
  "mastery_streak_required": 5,
  "streak_reset_policy": "hard_reset",
  "review_reps_required": 2,
  "grading_mode": "symbolic_exact",
  "calculator_policy": "forbidden",
  "difficulty_ladder": {
    "q1_q2_fluency": {
      "tasks": [
        {
          "task_id": "prime_factorise_exponential",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "e2": {"min": 1, "max": 3, "step": 1},
            "e3": {"min": 0, "max": 2, "step": 1},
            "e5": {"min": 0, "max": 2, "step": 1},
            "e7": {"min": 0, "max": 1, "step": 1},
            "n": {"derived": "(2 ** e2) * (3 ** e3) * (5 ** e5) * (7 ** e7)"},
            "expected_factorisation": {"derived": "format_prime_factorisation_latex(e2, e3, e5, e7)"},
            "constraints": ["24 <= n <= 360", "e2 + e3 + e5 + e7 >= 3"]
          },
          "prompt_template": "Use the Ladder Method to write $[[n]]$ as a product of its prime factors in exponential form.",
          "target_answer": "[[expected_factorisation]]",
          "solution_steps_template": [
            "Start dividing $[[n]]$ by the smallest prime factor ($2$, then $3$, then $5$, then $7$) until you reach $1$.",
            "Group repeated prime factors using exponents.",
            "$[[n]] = [[expected_factorisation]]$"
          ]
        },
        {
          "task_id": "hcf_two_numbers",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 12, "max": 120, "step": 1},
            "b": {"min": 12, "max": 120, "step": 1},
            "hcf": {"derived": "gcd(a, b)"},
            "constraints": ["a != b", "gcd(a, b) > 1", "max_prime_factor(a) <= 7", "max_prime_factor(b) <= 7"]
          },
          "prompt_template": "Find the HCF of $[[a]]$ and $[[b]]$ using prime factorisation.",
          "target_answer": "[[hcf]]",
          "solution_steps_template": [
            "Write $[[a]]$ and $[[b]]$ in prime factor exponential form using the Ladder Method.",
            "Apply the HCF rule: common factors, smallest power.",
            "$\\text{HCF} = [[hcf]]$"
          ]
        },
        {
          "task_id": "lcm_two_numbers",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 10, "max": 60, "step": 1},
            "b": {"min": 10, "max": 60, "step": 1},
            "lcm_val": {"derived": "lcm(a, b)"},
            "constraints": ["a != b", "lcm(a, b) <= 240", "max_prime_factor(a) <= 5", "max_prime_factor(b) <= 5"]
          },
          "prompt_template": "Find the LCM of $[[a]]$ and $[[b]]$ using prime factorisation.",
          "target_answer": "[[lcm_val]]",
          "solution_steps_template": [
            "Write $[[a]]$ and $[[b]]$ in prime factor exponential form using the Ladder Method.",
            "Apply the LCM rule: all unique factors, highest powers.",
            "$\\text{LCM} = [[lcm_val]]$"
          ]
        }
      ]
    },
    "q3_q4_standard": {
      "tasks": [
        {
          "task_id": "hcf_three_numbers",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 20, "max": 150, "step": 5},
            "b": {"min": 20, "max": 150, "step": 5},
            "c": {"min": 20, "max": 150, "step": 5},
            "hcf": {"derived": "gcd(gcd(a, b), c)"},
            "constraints": ["len({a, b, c}) == 3", "gcd(gcd(a, b), c) >= 5", "max_prime_factor(a) <= 7", "max_prime_factor(b) <= 7", "max_prime_factor(c) <= 7"]
          },
          "prompt_template": "Find the HCF of $[[a]]$, $[[b]]$, and $[[c]]$ using prime factorisation.",
          "target_answer": "[[hcf]]",
          "solution_steps_template": [
            "Use the Ladder Method to write $[[a]]$, $[[b]]$, and $[[c]]$ as products of prime factors in exponential form.",
            "Identify only the prime bases that appear in all three numbers and pick the smallest exponent of each.",
            "$\\text{HCF} = [[hcf]]$"
          ]
        },
        {
          "task_id": "lcm_three_numbers",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 10, "max": 45, "step": 5},
            "b": {"min": 10, "max": 45, "step": 5},
            "c": {"min": 10, "max": 45, "step": 5},
            "lcm_val": {"derived": "lcm(lcm(a, b), c)"},
            "constraints": ["len({a, b, c}) == 3", "lcm(lcm(a, b), c) <= 360", "max_prime_factor(a) <= 5", "max_prime_factor(b) <= 5", "max_prime_factor(c) <= 5"]
          },
          "prompt_template": "Find the LCM of $[[a]]$, $[[b]]$, and $[[c]]$ using prime factorisation.",
          "target_answer": "[[lcm_val]]",
          "solution_steps_template": [
            "Use the Ladder Method to write $[[a]]$, $[[b]]$, and $[[c]]$ as products of prime factors in exponential form.",
            "List every unique prime factor and choose the highest exponent for each.",
            "$\\text{LCM} = [[lcm_val]]$"
          ]
        }
      ]
    },
    "q5_watch_out_trap": {
      "tasks": [
        {
          "task_id": "lcm_asymmetric_unique_factors",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 15, "max": 90, "step": 5},
            "b": {"min": 16, "max": 96, "step": 4},
            "lcm_val": {"derived": "lcm(a, b)"},
            "constraints": ["a != b", "a % 3 == 0", "b % 3 != 0", "v2(b) > v2(a)", "max_prime_factor(a) <= 5", "max_prime_factor(b) <= 5"]
          },
          "prompt_template": "Calculate the LCM of $[[a]]$ and $[[b]]$ using prime factorisation.",
          "target_answer": "[[lcm_val]]",
          "solution_steps_template": [
            "Prime factorise $[[a]]$ and $[[b]]$ into exponential form.",
            "Include every unique prime factor (even $3$, which appears only in $[[a]]$) and take the highest exponent of each.",
            "$\\text{LCM} = [[lcm_val]]$"
          ]
        },
        {
          "task_id": "hcf_single_common_prime",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "p_common": {"choices": [2, 3, 5]},
            "q1": {"choices": [3, 7]},
            "q2": {"choices": [2, 5]},
            "e1": {"min": 1, "max": 2, "step": 1},
            "e2": {"min": 2, "max": 3, "step": 1},
            "a": {"derived": "p_common * (q1 ** e1)"},
            "b": {"derived": "p_common * (q2 ** e2)"},
            "constraints": ["q1 != q2", "p_common != q1", "p_common != q2"]
          },
          "prompt_template": "Find the HCF of $[[a]]$ and $[[b]]$ using prime factorisation.",
          "target_answer": "[[p_common]]",
          "solution_steps_template": [
            "Prime factorise $[[a]]$ and $[[b]]$ using the Ladder Method.",
            "Select only the common prime factor $[[p_common]]$ with its smallest exponent ($1$).",
            "$\\text{HCF} = [[p_common]]$"
          ]
        },
        {
          "task_id": "prime_factorise_with_larger_primes",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "p1": {"choices": [2, 3]},
            "p2": {"choices": [3, 5, 7]},
            "p3": {"choices": [11, 13]},
            "n": {"derived": "p1 * p2 * p3"},
            "constraints": ["p1 < p2", "p2 < p3"]
          },
          "prompt_template": "Write $[[n]]$ as a product of its prime factors using the Ladder Method.",
          "target_answer": "[[p1]] \\times [[p2]] \\times [[p3]]",
          "solution_steps_template": [
            "Divide $[[n]]$ by the smallest prime factor $[[p1]]$, then $[[p2]]$, and finally $[[p3]]$.",
            "$[[n]] = [[p1]] \\times [[p2]] \\times [[p3]]$"
          ]
        }
      ]
    }
  },
  "trap_diagnostics": [
    {
      "trap_id": "swapped_hcf_and_lcm_rules",
      "applies_to_tasks": ["hcf_two_numbers", "lcm_two_numbers", "hcf_three_numbers", "lcm_three_numbers", "hcf_single_common_prime"],
      "trigger_condition": "(asked_metric == 'HCF' and submitted_val == lcm(inputs)) or (asked_metric == 'LCM' and submitted_val == gcd(inputs))",
      "feedback": "Check which one was asked! HCF uses 'Common factors, smallest power' (at most the smallest given number). LCM uses 'All unique factors, highest powers' (at least the largest given number)."
    },
    {
      "trap_id": "dropped_non_common_factor_in_lcm",
      "applies_to_tasks": ["lcm_two_numbers", "lcm_three_numbers", "lcm_asymmetric_unique_factors"],
      "trigger_condition": "submitted_val < max(inputs) or (submitted_val % a != 0 or submitted_val % b != 0)",
      "feedback": "Remember the LCM rule: 'All unique factors, highest powers'. You must include prime factors that appear in only one number and take the highest exponent of every prime."
    },
    {
      "trap_id": "used_composite_or_one_in_prime_factorisation",
      "applies_to_tasks": ["prime_factorise_exponential", "prime_factorise_with_larger_primes"],
      "trigger_condition": "product_equals_n and contains_non_prime_base(submitted_expr)",
      "feedback": "In prime factorisation, every base must be a prime number (2, 3, 5, 7, 11, 13, ...). Break down any composite bases further, and never include 1 as a prime factor."
    }
  ],
  "prerequisite_ids": ["gr9_num_001"],
  "fire_credit_weights": {
    "gr9_num_001": 0.15
  },
  "is_diagnostic_anchor": true
}
```

### `gr9_rat_001/spec.json`
```json
{
  "node_id": "gr9_rat_001",
  "title": "Dividing and Scaling Quantities in a Given Ratio",
  "grade": 9,
  "term": 1,
  "topic": "Ratio, Rate and Proportion",
  "generator_module": "generators.grade9.ratios_divide_and_scale",
  "working_mode": "single_answer",
  "mastery_streak_required": 5,
  "streak_reset_policy": "hard_reset",
  "review_reps_required": 2,
  "grading_mode": "per_task",
  "calculator_policy": "allowed",
  "difficulty_ladder": {
    "q1_q2_fluency": {
      "tasks": [
        {
          "task_id": "divide_amount_two_part_ratio",
          "ui_input_type": "multi_part_inputs",
          "grading_mode": "currency_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "a": {"min": 2, "max": 7, "step": 1},
            "b": {"min": 2, "max": 7, "step": 1},
            "unit_val": {"min": 5, "max": 25, "step": 1},
            "total_parts": {"derived": "a + b"},
            "total": {"derived": "unit_val * (a + b)"},
            "share_1": {"derived": "a * unit_val"},
            "share_2": {"derived": "b * unit_val"},
            "constraints": ["gcd(a, b) == 1", "a != b", "total % (a + b) == 0"]
          },
          "prompt_template": "Divide $\\text{R}[[total]]$ in the ratio $[[a]] : [[b]]$. Enter the first and second shares in Rands.",
          "target_answer": ["[[share_1]]", "[[share_2]]"],
          "variable_ledger_template": [
            "Total amount = R[[total]]",
            "Ratio = [[a]] : [[b]]",
            "Total parts = [[total_parts]]",
            "Value of 1 part = ?",
            "First share = ?",
            "Second share = ?"
          ],
          "solution_steps_template": [
            "$\\text{Total parts} = [[a]] + [[b]]$",
            "$\\text{Total parts} = [[total_parts]]$",
            "$\\text{Value of } 1 \\text{ part} = \\frac{[[total]]}{[[total_parts]]}$",
            "$\\text{Value of } 1 \\text{ part} = \\text{R}[[unit_val]]$",
            "$\\text{First share} = [[a]] \\times [[unit_val]]$",
            "$\\text{First share} = \\text{R}[[share_1]]$",
            "$\\text{Second share} = [[b]] \\times [[unit_val]]$",
            "$\\text{Second share} = \\text{R}[[share_2]]$",
            "$\\text{Check: } [[share_1]] + [[share_2]] = [[total]]$"
          ]
        },
        {
          "task_id": "scale_integer_in_ratio",
          "ui_input_type": "math_input",
          "grading_mode": "numeric_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.01},
          "parameters": {
            "direction": {"choices": ["increase", "decrease"]},
            "small": {"min": 2, "max": 7, "step": 1},
            "large": {"min": 3, "max": 9, "step": 1},
            "k": {"min": 4, "max": 20, "step": 1},
            "original": {"derived": "small * k if direction == 'increase' else large * k"},
            "num": {"derived": "large if direction == 'increase' else small"},
            "den": {"derived": "small if direction == 'increase' else large"},
            "ratio_str": {"derived": "f'{small}:{large}'"},
            "result": {"derived": "(num * original) // den"},
            "constraints": ["gcd(small, large) == 1", "small < large"]
          },
          "prompt_template": "Calculate the result when $[[original]]$ undergoes a [[direction]] in the ratio $[[ratio_str]]$.",
          "target_answer": "[[result]]",
          "solution_steps_template": [
            "Because we must [[direction]] the value, place $[[num]]$ in the numerator and $[[den]]$ in the denominator.",
            "$\\text{New value} = \\frac{[[num]]}{[[den]]} \\times [[original]]$",
            "$\\text{New value} = [[result]]$"
          ]
        }
      ]
    },
    "q3_q4_standard": {
      "tasks": [
        {
          "task_id": "share_three_part_ratio",
          "ui_input_type": "multi_part_inputs",
          "grading_mode": "numeric_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.01},
          "parameters": {
            "a": {"min": 3, "max": 15, "step": 1},
            "b": {"min": 2, "max": 9, "step": 1},
            "c": {"min": 2, "max": 7, "step": 1},
            "unit_val": {"min": 2, "max": 12, "step": 1},
            "total_parts": {"derived": "a + b + c"},
            "total": {"derived": "unit_val * (a + b + c)"},
            "share_a": {"derived": "a * unit_val"},
            "share_b": {"derived": "b * unit_val"},
            "share_c": {"derived": "c * unit_val"},
            "constraints": ["gcd(gcd(a, b), c) == 1", "total % (a + b + c) == 0"]
          },
          "prompt_template": "Share $[[total]]$ apples between three groups in the ratio $[[a]] : [[b]] : [[c]]$. Enter the three shares in order.",
          "target_answer": ["[[share_a]]", "[[share_b]]", "[[share_c]]"],
          "variable_ledger_template": [
            "Total apples = [[total]]",
            "Ratio = [[a]] : [[b]] : [[c]]",
            "Total parts = [[total_parts]]",
            "Value of 1 part = ?",
            "Shares = ?, ?, ?"
          ],
          "solution_steps_template": [
            "$\\text{Total parts} = [[a]] + [[b]] + [[c]]$",
            "$\\text{Total parts} = [[total_parts]]$",
            "$\\text{Value of } 1 \\text{ part} = \\frac{[[total]]}{[[total_parts]]}$",
            "$\\text{Value of } 1 \\text{ part} = [[unit_val]]$",
            "$\\text{First share} = [[a]] \\times [[unit_val]]$",
            "$\\text{First share} = [[share_a]]$",
            "$\\text{Second share} = [[b]] \\times [[unit_val]]$",
            "$\\text{Second share} = [[share_b]]$",
            "$\\text{Third share} = [[c]] \\times [[unit_val]]$",
            "$\\text{Third share} = [[share_c]]$",
            "$\\text{Check: } [[share_a]] + [[share_b]] + [[share_c]] = [[total]]$"
          ]
        },
        {
          "task_id": "scale_decimal_price_in_ratio",
          "ui_input_type": "math_input",
          "grading_mode": "currency_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "direction": {"choices": ["increase", "decrease"]},
            "r_first": {"min": 2, "max": 9, "step": 1},
            "r_second": {"min": 2, "max": 9, "step": 1},
            "price_cents": {"min": 850, "max": 4550, "step": 10},
            "price_sa": {"derived": "format_sa_decimal(price_cents / 100, 2)"},
            "num": {"derived": "max(r_first, r_second) if direction == 'increase' else min(r_first, r_second)"},
            "den": {"derived": "min(r_first, r_second) if direction == 'increase' else max(r_first, r_second)"},
            "new_price_sa": {"derived": "format_sa_decimal(round((num * price_cents / 100) / den, 2), 2)"},
            "constraints": ["gcd(r_first, r_second) == 1", "r_first != r_second"]
          },
          "prompt_template": "The current price of fuel is $\\text{R}[[price_sa]]$ per litre. If the price undergoes a [[direction]] in the ratio $[[r_first]] : [[r_second]]$, calculate the new price per litre in Rands.",
          "target_answer": "[[new_price_sa]]",
          "variable_ledger_template": [
            "Current price = R[[price_sa]] per litre",
            "Ratio = [[r_first]] : [[r_second]]",
            "Direction = [[direction]]",
            "New price = ?"
          ],
          "solution_steps_template": [
            "To [[direction]] the price, use the ratio fraction $\\frac{[[num]]}{[[den]]}$.",
            "$\\text{New price} = \\frac{[[num]]}{[[den]]} \\times [[price_sa]]$",
            "$\\text{New price} = \\text{R}[[new_price_sa]]$"
          ]
        },
        {
          "task_id": "simplify_fraction_ratio",
          "ui_input_type": "math_input",
          "grading_mode": "ratio_exact",
          "rounding": null,
          "parameters": {
            "n1": {"min": 1, "max": 5, "step": 1},
            "d1": {"min": 2, "max": 6, "step": 1},
            "n2": {"min": 1, "max": 7, "step": 1},
            "d2": {"min": 3, "max": 9, "step": 1},
            "lcd": {"derived": "lcm(d1, d2)"},
            "raw_a": {"derived": "n1 * (lcd // d1)"},
            "raw_b": {"derived": "n2 * (lcd // d2)"},
            "hcf": {"derived": "gcd(raw_a, raw_b)"},
            "simp_a": {"derived": "raw_a // hcf"},
            "simp_b": {"derived": "raw_b // hcf"},
            "constraints": ["gcd(n1, d1) == 1", "gcd(n2, d2) == 1", "d1 != d2", "n1 < d1", "n2 < d2", "n1 * d2 != n2 * d1"]
          },
          "prompt_template": "Write the ratio $\\frac{[[n1]]}{[[d1]]} : \\frac{[[n2]]}{[[d2]]}$ in simplest whole-number form.",
          "target_answer": "[[simp_a]]:[[simp_b]]",
          "solution_steps_template": [
            "Find the LCD of $[[d1]]$ and $[[d2]]$, which is $[[lcd]]$.",
            "Multiply both sides by $[[lcd]]$: $[[raw_a]] : [[raw_b]]$.",
            "Divide both numbers by their HCF ($[[hcf]]$): $[[simp_a]] : [[simp_b]]$."
          ]
        }
      ]
    },
    "q5_watch_out_trap": {
      "tasks": [
        {
          "task_id": "simplify_mixed_number_ratio",
          "ui_input_type": "math_input",
          "grading_mode": "ratio_exact",
          "rounding": null,
          "parameters": {
            "w1": {"min": 1, "max": 3, "step": 1},
            "n1": {"min": 1, "max": 3, "step": 1},
            "d1": {"choices": [2, 3, 4]},
            "w2": {"min": 1, "max": 4, "step": 1},
            "n2": {"min": 1, "max": 3, "step": 1},
            "d2": {"choices": [3, 4, 5, 6]},
            "imp1": {"derived": "w1 * d1 + n1"},
            "imp2": {"derived": "w2 * d2 + n2"},
            "lcd": {"derived": "lcm(d1, d2)"},
            "raw_a": {"derived": "imp1 * (lcd // d1)"},
            "raw_b": {"derived": "imp2 * (lcd // d2)"},
            "hcf": {"derived": "gcd(raw_a, raw_b)"},
            "simp_a": {"derived": "raw_a // hcf"},
            "simp_b": {"derived": "raw_b // hcf"},
            "constraints": ["gcd(n1, d1) == 1", "gcd(n2, d2) == 1", "n1 < d1", "n2 < d2", "gcd(raw_a, raw_b) > 1", "simp_a != simp_b"]
          },
          "prompt_template": "Simplify the ratio $[[w1]]\\frac{[[n1]]}{[[d1]]} : [[w2]]\\frac{[[n2]]}{[[d2]]}$ to its simplest whole-number form.",
          "target_answer": "[[simp_a]]:[[simp_b]]",
          "solution_steps_template": [
            "Convert both mixed numbers to improper fractions: $\\frac{[[imp1]]}{[[d1]]} : \\frac{[[imp2]]}{[[d2]]}$.",
            "Multiply both sides by the LCD ($[[lcd]]$): $[[raw_a]] : [[raw_b]]$.",
            "Divide both whole numbers by their HCF ($[[hcf]]$): $[[simp_a]] : [[simp_b]]$."
          ]
        },
        {
          "task_id": "scale_trap_ascending_or_rounded",
          "ui_input_type": "math_input",
          "grading_mode": "numeric_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.01},
          "parameters": {
            "direction": {"choices": ["increase", "decrease"]},
            "small": {"min": 2, "max": 6, "step": 1},
            "large": {"min": 3, "max": 7, "step": 1},
            "value": {"min": 25, "max": 95, "step": 1},
            "num": {"derived": "large if direction == 'increase' else small"},
            "den": {"derived": "small if direction == 'increase' else large"},
            "ratio_str": {"derived": "f'{small}:{large}' if direction == 'increase' else f'{large}:{small}'"},
            "result_sa": {"derived": "format_sa_decimal(round((num * value) / den, 2), 2)"},
            "constraints": ["gcd(small, large) == 1", "small < large", "(direction == 'increase' and value % small != 0) or (direction == 'decrease' and value % large != 0)"]
          },
          "prompt_template": "Calculate the result when $[[value]]$ undergoes a [[direction]] in the ratio $[[ratio_str]]$. Round your answer to two decimal places if necessary.",
          "target_answer": "[[result_sa]]",
          "variable_ledger_template": [
            "Original value = [[value]]",
            "Ratio = [[ratio_str]]",
            "Direction = [[direction]]",
            "New value = ?"
          ],
          "solution_steps_template": [
            "Identify the correct fraction to [[direction]] the value: $\\frac{[[num]]}{[[den]]}$.",
            "$\\text{New value} = \\frac{[[num]]}{[[den]]} \\times [[value]]$",
            "$\\text{New value} = [[result_sa]]$"
          ]
        }
      ]
    }
  },
  "trap_diagnostics": [
    {
      "trap_id": "inverted_scale_fraction",
      "applies_to_tasks": ["scale_integer_in_ratio", "scale_decimal_price_in_ratio", "scale_trap_ascending_or_rounded"],
      "trigger_condition": "abs(submitted_value - (den / num) * original_value) <= 0.05",
      "feedback": "Check whether the question asked for an increase or a decrease! To increase, put the larger number on top (Large / Small). To decrease, put the smaller number on top (Small / Large)."
    },
    {
      "trap_id": "divided_by_single_part_instead_of_total",
      "applies_to_tasks": ["divide_amount_two_part_ratio", "share_three_part_ratio"],
      "trigger_condition": "submitted_share_1 == total / a or submitted_share_2 == total / b",
      "feedback": "Before dividing the total quantity, add all the parts in the ratio together to get the total number of parts. Always perform a sum-back check to confirm your shares add back up to the original total."
    },
    {
      "trap_id": "unreduced_ratio_after_lcd",
      "applies_to_tasks": ["simplify_fraction_ratio", "simplify_mixed_number_ratio"],
      "trigger_condition": "submitted_ratio == f'{raw_a}:{raw_b}' and gcd(raw_a, raw_b) > 1",
      "feedback": "You cleared the fractions correctly using the LCD, but your ratio is not yet in simplest form! Divide both numbers by their HCF to reduce the ratio completely."
    }
  ],
  "prerequisite_ids": ["gr9_num_004"],
  "fire_credit_weights": {
    "gr9_num_004": 0.35
  },
  "is_diagnostic_anchor": true
}
```

---

## You

Using the attached **2026 Grade 9 Class Notes Section 1.pdf** (pages 16–25 and 34–42) and all pinned System Instructions (including Rule 6), generate the complete `<node_id>/lesson.md` and `<node_id>/spec.json` files for **Batch 2 (Nodes 6–10 of Wave 1)**.

### Batch 2 Deliverables Required Now
1. `gr9_rat_002`: Rate and Speed-Distance-Time Calculations — *Pages 16–17*
   - Prerequisites: `["gr9_rat_001"]`
   - Must include the $D$-$S$-$T$ triangle rules ($D = S \times T$, $S = \frac{D}{T}$, $T = \frac{D}{S}$), mandatory minutes-to-hours conversion ($36\text{ min} = \frac{36}{60} = 0,6\text{ h}$), decimal-hours back to hours and minutes ($5,83\dot{3}\text{ h} = 5\text{ h } 50\text{ min}$), and unit price conversion ($\text{m}\ell \rightarrow \ell$).
2. `gr9_rat_003`: Direct Proportion and the Constant Ratio ($k = \frac{y}{x}$) — *Pages 18–20, 24*
   - Prerequisites: `["gr9_rat_001", "gr9_rat_002"]`
   - Must include straight-line graph properties, the constant quotient $k = \frac{y}{x}$, and **both** Method A (Unit Rate) and Method B (Proportion Cross-Multiplication) from pages 18–19.
3. `gr9_rat_004`: Indirect (Inverse) Proportion and the Constant Product ($k = xy$) — *Pages 20–25*
   - Prerequisites: `["gr9_rat_003"]`
   - Must include the hyperbola graph shape, constant product $k = xy$, missing table values, and contrast traps confusing direct ($k = \frac{y}{x}$) with indirect ($k = xy$).
4. `gr9_int_001`: Integer Operations and Order of Operations (BODMAS) — *Pages 34, 36–39, 42*
   - Prerequisites: `["gr9_num_003"]`
   - `calculator_policy`: `"forbidden"`
   - Must include same-sign vs. different-sign multiplication/division rules, implicit multiplication notation ($a(b)$, $ab$), and multi-bracket BODMAS expressions with negative numbers.
5. `gr9_int_002`: Squares, Cubes, Roots and Bracket-Sign Traps — *Pages 36, 39–41*
   - Prerequisites: `["gr9_int_001", "gr9_num_002"]`
   - `calculator_policy`: `"forbidden"`
   - Must include the notebook's signature *Watch Out* pairs: $(-3)^2 = 9$ vs. $-3^2 = -9$, $\sqrt{100 - 64} = 6$ vs. $\sqrt{100} - \sqrt{64} = 2$, $\sqrt{64 + 36} = 10$ vs. $\sqrt{64} + \sqrt{36} = 14$, and $\sqrt{-100}$ (non-real) vs. $-\sqrt{100} = -10$.

---

## AI Studio

### `gr9_rat_002/lesson.md`
```markdown
# Rate and Speed-Distance-Time Calculations

Whereas a ratio compares quantities with the **same** unit, a **rate** compares two quantities that have **different** units—such as kilometres per hour ($\text{km/h}$) or Rand per litre ($\text{R}/\ell$). In Grade 9, you will solve speed, distance, and time problems as well as unit price problems by matching units carefully before substituting into a formula.

## Key Vocabulary

- **Rate:** A comparison between two quantities measured in **different units**, such as distance ($\text{km}$) compared to time ($\text{h}$), or price ($\text{R}$) compared to volume ($\ell$).
- **Unit Rate:** A rate written for **one** unit of the second quantity, such as the price for $1\text{ litre}$ or the distance travelled in $1\text{ hour}$.
- **Average Speed ($S$):** The distance travelled per unit of time, usually measured in kilometres per hour ($\text{km/h}$).
- **Distance ($D$):** The total length travelled, usually measured in kilometres ($\text{km}$) or metres ($\text{m}$).
- **Time ($T$):** How long a journey takes, measured in hours ($\text{h}$) or minutes ($\text{min}$).

## Core Rules and Step-by-Step Method

### 1. The $D$-$S$-$T$ Triangle
Imagine a triangle with **$D$** at the top, and **$S$** and **$T$** side-by-side at the bottom:

$$\begin{array}{c}
D \\ \hline
S \mid T
\end{array}$$

Cover the quantity you want to find to read off the correct formula (**always write the formula first**):
- **Distance:** $D = S \times T$
- **Speed:** $S = \frac{D}{T}$ (or $D \div T$)
- **Time:** $T = \frac{D}{S}$ (or $D \div S$)

### 2. Mandatory Unit Conversions
Before substituting into any rate or $D$-$S$-$T$ formula, make sure the units match:
- **Minutes to hours:** Because there are $60\text{ minutes}$ in $1\text{ hour}$, divide minutes by $60$:
  $$\text{Hours} = \frac{\text{Minutes}}{60}$$
  For example, $36\text{ min} = \frac{36}{60} = 0,6\text{ h}$.
- **Decimal hours back to hours and minutes:** Keep the whole-number part as hours, and multiply **only the decimal fraction** by $60$ to get the remaining minutes. For example, for $5,8\dot{3}\text{ h}$, the whole hours are $5\text{ h}$, and $0,8\dot{3} \times 60 = 50\text{ min}$, giving $5\text{ hours and } 50\text{ minutes}$.
- **Millilitres to litres ($\text{m}\ell \rightarrow \ell$):** Because $1\,\ell = 1\,000\text{ m}\ell$, divide millilitres by $1\,000$:
  $$\text{Litres} = \frac{\text{Millilitres}}{1\,000}$$

## Worked Example 1: Converting Minutes to Hours to Find Speed

A car travels $60\text{ km}$ in $36\text{ minutes}$. Calculate the car's average speed in $\text{km/h}$.

**Solution:**

| Working Steps | Variable Ledger |
| :--- | :--- |
| **Step 1:** Convert time from minutes to hours: | $D = 60\text{ km}$ |
| $T = \frac{36}{60}$ | $T = 36\text{ min}$ |
| $T = 0,6\text{ h}$ | $T \text{ (in hours)} = ?$ |
| **Step 2:** Write the speed formula and substitute: | $S = ?$ |
| $S = \frac{D}{T}$ | |
| $S = \frac{60}{0,6}$ | |
| $S = 100\text{ km/h}$ | |

The car's average speed is **$100\text{ km/h}$**.

## Worked Example 2: Finding Distance and Converting Decimal Time

(a) What distance will a bus cover if it travels for $4\text{ hours}$ at an average speed of $100\text{ km/h}$?  
(b) How long will it take a train travelling non-stop at a speed of $72\text{ km/h}$ to cover a distance of $420\text{ km}$? Give your answer in hours and minutes.

**Solution:**

**(a)**

| Working Steps | Variable Ledger |
| :--- | :--- |
| **Step 1:** Write the distance formula: | $S = 100\text{ km/h}$ |
| $D = S \times T$ | $T = 4\text{ h}$ |
| **Step 2:** Substitute and calculate: | $D = ?$ |
| $D = 100 \times 4$ | |
| $D = 400\text{ km}$ | |

The bus will cover **$400\text{ km}$**.

**(b)**

| Working Steps | Variable Ledger |
| :--- | :--- |
| **Step 1:** Write the time formula: | $D = 420\text{ km}$ |
| $T = \frac{D}{S}$ | $S = 72\text{ km/h}$ |
| **Step 2:** Substitute and find decimal hours: | $T = ?$ |
| $T = \frac{420}{72}$ | |
| $T = 5,8\dot{3}\text{ h}$ | |
| **Step 3:** Convert the decimal part ($0,8\dot{3}$) to minutes: | |
| $\text{Minutes} = 0,8\dot{3} \times 60$ | |
| $\text{Minutes} = 50\text{ min}$ | |

The train will take **$5\text{ hours and } 50\text{ minutes}$**.

## Worked Example 3: Unit Price Conversion ($\text{m}\ell \rightarrow \ell$)

A $200\text{ m}\ell$ can of juice costs $\text{R}8,20$. Determine the cost of $1\text{ litre}$ of this juice at the same rate.

**Solution:**

| Working Steps | Variable Ledger |
| :--- | :--- |
| **Step 1:** Convert millilitres to litres: | $\text{Volume} = 200\text{ m}\ell$ |
| $\text{Volume} = \frac{200}{1\,000}$ | $\text{Volume (in litres)} = ?$ |
| $\text{Volume} = 0,2\text{ }\ell$ | $\text{Price} = \text{R}8,20$ |
| **Step 2:** Divide price by volume in litres: | $\text{Price for } 1\,\ell = ?$ |
| $\text{Unit price} = \frac{8,20}{0,2}$ | |
| $\text{Unit price} = \text{R}41,00$ | |

The cost of $1\text{ litre}$ of juice is **$\text{R}41,00$**.

## Watch Out: Common Mistakes

### Trap 1: Reading $5,8\dot{3}\text{ hours}$ as $5\text{ hours and } 83\text{ minutes}$
- **Incorrect:** Writing $5,8\dot{3}\text{ h} = 5\text{ h } 83\text{ min}$ (or $5\text{ h } 50\text{ min}$ guessed as $5\text{ h } 8\text{ min}$).
- **Correct:** Multiply the decimal part by $60$: $0,8\dot{3} \times 60 = 50\text{ min}$, so $5,8\dot{3}\text{ h} = 5\text{ hours and } 50\text{ minutes}$.
- **Why this happens:** Time is based on $60\text{ minutes}$ per hour, not $100$. Decimal hours represent tenths and hundredths of an hour, never raw minutes!

### Trap 2: Dividing Distance into Speed ($S \div D$) Instead of $D \div S$
- **Incorrect:** Calculating time as $T = S \div D$, giving $72 \div 420 = 0,17\text{ h}$.
- **Correct:** Use the $D$-$S$-$T$ triangle: $D$ is always at the top, so $T = \frac{D}{S} = \frac{420}{72} = 5,8\dot{3}\text{ h}$.
- **Why this happens:** When learners rush without writing the formula from the $D$-$S$-$T$ triangle first, they divide the numbers in the order they appear in the sentence.

### Trap 3: Forgetting to Convert Minutes to Hours Before Finding $\text{km/h}$
- **Incorrect:** Dividing $60\text{ km}$ by $36\text{ minutes}$ to get $1,67\text{ km/h}$.
- **Correct:** Convert $36\text{ min}$ to $\frac{36}{60} = 0,6\text{ h}$ first, then calculate $\frac{60}{0,6} = 100\text{ km/h}$.
- **Why this happens:** Substituting minutes into a $\text{km/h}$ calculation gives kilometres per *minute*, not per *hour*. Always check that your units match before dividing!
```

### `gr9_rat_002/spec.json`
```json
{
  "node_id": "gr9_rat_002",
  "title": "Rate and Speed-Distance-Time Calculations",
  "grade": 9,
  "term": 1,
  "topic": "Ratio, Rate and Proportion",
  "generator_module": "generators.grade9.rate_and_dst",
  "working_mode": "multi_part_scenario",
  "mastery_streak_required": 3,
  "streak_reset_policy": "soft_decrement",
  "review_reps_required": 2,
  "grading_mode": "per_task",
  "calculator_policy": "allowed",
  "difficulty_ladder": {
    "scenario_1_standard": {
      "tasks": [
        {
          "task_id": "dst_minutes_to_hours_speed",
          "ui_input_type": "multi_part_inputs",
          "grading_mode": "numeric_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.01},
          "parameters": {
            "minutes": {"choices": [12, 15, 18, 24, 30, 36, 45, 48]},
            "speed_kmh": {"min": 60, "max": 120, "step": 10},
            "hours_dec": {"derived": "round(minutes / 60, 2)"},
            "hours_sa": {"derived": "format_sa_decimal(hours_dec, 2)"},
            "distance": {"derived": "int(round(speed_kmh * (minutes / 60)))"},
            "constraints": ["(speed_kmh * minutes) % 60 == 0"]
          },
          "prompt_template": "A car travels $[[distance]]\\text{ km}$ in $[[minutes]]\\text{ minutes}$. (a) Convert $[[minutes]]\\text{ minutes}$ to hours. (b) Calculate the car's average speed in $\\text{km/h}$.",
          "target_answer": ["[[hours_sa]]", "[[speed_kmh]]"],
          "variable_ledger_template": [
            "D = [[distance]] km",
            "T = [[minutes]] min",
            "T (in hours) = ?",
            "S = ?"
          ],
          "solution_steps_template": [
            "(a) $\\text{Time (in hours)} = \\frac{[[minutes]]}{60}$",
            "$\\text{Time (in hours)} = [[hours_sa]]\\text{ h}$",
            "(b) $S = \\frac{D}{T}$",
            "$S = \\frac{[[distance]]}{[[hours_sa]]}$",
            "$S = [[speed_kmh]]\\text{ km/h}$"
          ]
        },
        {
          "task_id": "dst_find_distance",
          "ui_input_type": "math_input",
          "grading_mode": "numeric_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.01},
          "parameters": {
            "speed": {"min": 60, "max": 120, "step": 5},
            "hours": {"min": 2, "max": 6, "step": 1},
            "distance": {"derived": "speed * hours"},
            "constraints": []
          },
          "prompt_template": "What distance in $\\text{km}$ will a bus cover if it travels for $[[hours]]\\text{ hours}$ at an average speed of $[[speed]]\\text{ km/h}$?",
          "target_answer": "[[distance]]",
          "variable_ledger_template": [
            "S = [[speed]] km/h",
            "T = [[hours]] h",
            "D = ?"
          ],
          "solution_steps_template": [
            "$D = S \\times T$",
            "$D = [[speed]] \\times [[hours]]$",
            "$D = [[distance]]\\text{ km}$"
          ]
        }
      ]
    },
    "scenario_2_fractional_or_rounding": {
      "tasks": [
        {
          "task_id": "dst_time_to_hours_and_minutes",
          "ui_input_type": "multi_part_inputs",
          "grading_mode": "numeric_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "whole_h": {"min": 2, "max": 6, "step": 1},
            "rem_min": {"choices": [15, 20, 30, 40, 45, 50]},
            "speed": {"choices": [60, 72, 80, 90, 96, 120]},
            "distance": {"derived": "int(round(speed * (whole_h + rem_min / 60)))"},
            "time_dec_sa": {"derived": "format_sa_decimal(round(whole_h + rem_min / 60, 2), 2)"},
            "constraints": ["(speed * (whole_h * 60 + rem_min)) % 60 == 0"]
          },
          "prompt_template": "A train travels non-stop at an average speed of $[[speed]]\\text{ km/h}$ over a distance of $[[distance]]\\text{ km}$. (a) Calculate the time taken in decimal hours (round to two decimal places if necessary). (b) State the total time as whole hours and remaining minutes.",
          "target_answer": ["[[time_dec_sa]]", "[[whole_h]]", "[[rem_min]]"],
          "variable_ledger_template": [
            "D = [[distance]] km",
            "S = [[speed]] km/h",
            "T (decimal hours) = ?",
            "Whole hours = ?",
            "Remaining minutes = ?"
          ],
          "solution_steps_template": [
            "(a) $T = \\frac{D}{S}$",
            "$T = \\frac{[[distance]]}{[[speed]]}$",
            "$T \\approx [[time_dec_sa]]\\text{ h}$",
            "(b) Keep the whole-number part as $[[whole_h]]\\text{ hours}$.",
            "$\\text{Minutes} = \\left(\\frac{[[distance]]}{[[speed]]} - [[whole_h]]\\right) \\times 60$",
            "$\\text{Minutes} = [[rem_min]]\\text{ min}$"
          ]
        }
      ]
    },
    "scenario_3_exam_twist": {
      "tasks": [
        {
          "task_id": "unit_rate_ml_to_litres_and_bundle",
          "ui_input_type": "multi_part_inputs",
          "grading_mode": "currency_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "vol_ml": {"choices": [200, 250, 400, 500, 750]},
            "vol_l_sa": {"derived": "format_sa_decimal(vol_ml / 1000, 3).rstrip('0').rstrip(',')"},
            "price_per_l": {"min": 24, "max": 56, "step": 2},
            "can_price": {"derived": "round(price_per_l * (vol_ml / 1000), 2)"},
            "can_price_sa": {"derived": "format_sa_decimal(can_price, 2)"},
            "price_per_l_sa": {"derived": "format_sa_decimal(price_per_l, 2)"},
            "target_litres": {"choices": [1.5, 2.5, 3]},
            "target_litres_sa": {"derived": "format_sa_decimal(target_litres, 1).replace(',0', '')"},
            "bundle_price_sa": {"derived": "format_sa_decimal(round(price_per_l * target_litres, 2), 2)"},
            "constraints": ["(price_per_l * vol_ml) % 1000 == 0"]
          },
          "prompt_template": "A $[[vol_ml]]\\text{ m}\\ell$ can of juice costs $\\text{R}[[can_price_sa]]$. (a) Convert $[[vol_ml]]\\text{ m}\\ell$ to litres. (b) Determine the cost of $1\\text{ litre}$ of juice in Rands. (c) At this same rate, calculate the cost of $[[target_litres_sa]]\\text{ litres}$ of juice.",
          "target_answer": ["[[vol_l_sa]]", "[[price_per_l_sa]]", "[[bundle_price_sa]]"],
          "variable_ledger_template": [
            "Volume = [[vol_ml]] ml",
            "Volume (in litres) = ?",
            "Can price = R[[can_price_sa]]",
            "Cost of 1 litre = ?",
            "Cost of [[target_litres_sa]] litres = ?"
          ],
          "solution_steps_template": [
            "(a) $\\text{Volume in litres} = \\frac{[[vol_ml]]}{1\\,000}$",
            "$\\text{Volume in litres} = [[vol_l_sa]]\\text{ }\\ell$",
            "(b) $\\text{Price per litre} = \\frac{[[can_price_sa]]}{[[vol_l_sa]]}$",
            "$\\text{Price per litre} = \\text{R}[[price_per_l_sa]]$",
            "(c) $\\text{Cost for } [[target_litres_sa]]\\text{ }\\ell = [[price_per_l_sa]] \\times [[target_litres_sa]]$",
            "$\\text{Cost for } [[target_litres_sa]]\\text{ }\\ell = \\text{R}[[bundle_price_sa]]$"
          ]
        }
      ]
    }
  },
  "trap_diagnostics": [
    {
      "trap_id": "decimal_hours_read_as_minutes",
      "applies_to_tasks": ["dst_time_to_hours_and_minutes"],
      "trigger_condition": "submitted_minutes == round((rem_min / 60) * 100)",
      "feedback": "Be careful: there are 60 minutes in an hour, not 100! Multiply only the decimal fraction of the hour by 60 to convert it into minutes."
    },
    {
      "trap_id": "inverted_speed_time_formula",
      "applies_to_tasks": ["dst_minutes_to_hours_speed", "dst_time_to_hours_and_minutes"],
      "trigger_condition": "abs(submitted_speed - hours_dec / distance) < 0.05 or abs(submitted_time - speed / distance) < 0.05",
      "feedback": "Check the D-S-T triangle! Distance (D) always goes on top: S = D / T and T = D / S."
    },
    {
      "trap_id": "forgot_minutes_or_ml_unit_conversion",
      "applies_to_tasks": ["dst_minutes_to_hours_speed", "unit_rate_ml_to_litres_and_bundle"],
      "trigger_condition": "abs(submitted_speed - distance / minutes) < 0.05 or abs(submitted_price - can_price / vol_ml) < 0.05",
      "feedback": "Always convert your units before dividing! Divide minutes by 60 to get hours, and divide millilitres by 1 000 to get litres."
    }
  ],
  "prerequisite_ids": ["gr9_rat_001"],
  "fire_credit_weights": {
    "gr9_rat_001": 0.25
  },
  "is_diagnostic_anchor": false
}
```

---

### `gr9_rat_003/lesson.md`
```markdown
# Direct Proportion and the Constant Ratio ($k = \frac{y}{x}$)

When you buy apples at $\text{R}5$ each, buying twice as many apples costs twice as much money, and buying three times as many apples costs three times as much money. This predictable relationship is called **direct proportion**, and you can solve it using either a unit rate or cross-multiplication.

## Key Vocabulary

- **Direct Proportion:** A relationship between two quantities $x$ and $y$ where they change in the **same direction** by the **same ratio** (as $x$ increases, $y$ increases at the same rate; as $x$ decreases, $y$ decreases at the same rate).
- **Constant of Proportionality ($k$):** Also called the **constant ratio**. In direct proportion, the **quotient** $\frac{y}{x}$ is always the same constant number: $k = \frac{y}{x}$, or equivalently $y = kx$.
- **Straight-Line Graph:** When a direct proportion is drawn on a graph (starting from $(0; 0)$), the points always form a **straight line** sloping upwards from left to right.
- **Unit Rate (Method A):** Finding the constant value $k$ for **one** item or **one** unit, and then multiplying by the new quantity.
- **Cross-Multiplication (Method B):** Setting two equal ratios side-by-side ($\frac{x_1}{y_1} = \frac{x_2}{y_2}$) and multiplying diagonally to solve for the unknown $x$.

## Core Rules and Step-by-Step Method

### 1. Recognising Direct Proportion
Check a table of values $(x; y)$: if dividing $\frac{y}{x}$ gives the **exact same quotient $k$** for every pair, then $x$ and $y$ are directly proportional. For example:

| Number of Apples ($x$) | $1$ | $2$ | $3$ | $4$ | $5$ |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Total Cost in Rands ($y$) | $5$ | $10$ | $15$ | $20$ | $25$ |

Here $\frac{5}{1} = 5$, $\frac{10}{2} = 5$, $\frac{15}{3} = 5$, so $k = 5$ and $y = 5x$.

### 2. Two Methods to Solve Direct Proportion Problems
Suppose you know that $x_1$ items cost $y_1$, and you want to find the cost for $x_2$ items:

- **Method A (Unit Rate):**
  1. Calculate the constant ratio (unit rate): $k = \frac{y_1}{x_1}$.
  2. Multiply the new quantity by $k$: $\text{Value} = x_2 \times k$.
  3. **Important rounding tip:** Keep all decimal digits of $k$ on your calculator before multiplying, and only round your final answer to two decimal places at the very end!

- **Method B (Proportion Cross-Multiplication):**
  1. Write the matching labels on the left so the units stay in the same rows (for example, $\frac{\text{Items}}{\text{Cost}}$).
  2. Set up two equal fractions: $\frac{x_1}{y_1} = \frac{x_2}{\text{unknown}}$.
  3. Cross-multiply to form a simple equation and divide to solve for the unknown.

## Worked Example 1: Finding $k$ and Using Both Method A and Method B

If $9$ calculators cost $\text{R}1\,820$:  
(a) What is the constant ratio ($k$)?  
(b) How much would $12$ calculators cost?

**Solution:**

**(a)**

| Working Steps | Variable Ledger |
| :--- | :--- |
| $k = \frac{y}{x}$ | $x = 9\text{ calculators}$ |
| $k = \frac{1\,820}{9}$ | $y = \text{R}1\,820$ |
| $k = \text{R}202,22\text{ per calculator}$ | $k = ?$ |

The constant ratio is **$\text{R}202,22$ per calculator**.

**(b)** Compare **Method A** and **Method B**:

| Method A (Unit Rate) | Method B (Proportion Cross-Multiplication) |
| :--- | :--- |
| Using rounded $k = 202,22$: | $\frac{\text{No. of calculators}}{\text{Cost}} = \frac{9}{1\,820} = \frac{12}{x}$ |
| $\text{Cost} = 12 \times 202,22$ | Cross-multiply: |
| $\text{Cost} = \text{R}2\,426,64$ | $9x = 12 \times 1\,820$ |
| *(Note: using unrounded $k = \frac{1\,820}{9}$ gives $\text{R}2\,426,67$.)* | $9x = 21\,840$ |
| | $x = \frac{21\,840}{9}$ |
| | $x = \text{R}2\,426,67$ |

Notice that Method B avoids intermediate rounding error and gives the exact bank-rounded cost: $12$ calculators will cost **$\text{R}2\,426,67$**.

## Worked Example 2: Fuel Consumption Using Direct Proportion

A car uses $6,8\text{ litres}$ of petrol for every $100\text{ km}$. How far can the car travel on $24\text{ litres}$ of petrol? Round your answer to two decimal places.

**Solution:**

| Working Steps | Variable Ledger |
| :--- | :--- |
| **Step 1:** Set up matching labels ($\frac{\text{Litres}}{\text{km}}$): | $\text{Litres}_1 = 6,8\text{ }\ell$ |
| $\frac{6,8}{100} = \frac{24}{x}$ | $\text{Distance}_1 = 100\text{ km}$ |
| **Step 2:** Cross-multiply: | $\text{Litres}_2 = 24\text{ }\ell$ |
| $6,8x = 24 \times 100$ | $\text{Distance}_2 (x) = ?$ |
| $6,8x = 2\,400$ | |
| **Step 3:** Divide both sides by $6,8$: | |
| $x = \frac{2\,400}{6,8}$ | |
| $x = 352,94\text{ km}$ | |

The car can travel **$352,94\text{ km}$**.

## Worked Example 3: Converting Units Before Solving Direct Proportion

$2\text{ litres}$ of milk costs $\text{R}12,40$. Calculate the cost of $750\text{ m}\ell$ of milk.

**Solution:**

| Working Steps | Variable Ledger |
| :--- | :--- |
| **Step 1:** Convert $2\text{ litres}$ to millilitres ($2\,\ell = 2\,000\text{ m}\ell$): | $\text{Volume}_1 = 2\text{ }\ell = 2\,000\text{ m}\ell$ |
| **Step 2:** Set up the proportion ($\frac{\text{m}\ell}{\text{Cost}}$): | $\text{Cost}_1 = \text{R}12,40$ |
| $\frac{2\,000}{12,40} = \frac{750}{x}$ | $\text{Volume}_2 = 750\text{ m}\ell$ |
| **Step 3:** Cross-multiply: | $\text{Cost}_2 (x) = ?$ |
| $2\,000x = 750 \times 12,40$ | |
| $2\,000x = 9\,300$ | |
| **Step 4:** Divide both sides by $2\,000$: | |
| $x = \frac{9\,300}{2\,000}$ | |
| $x = \text{R}4,65$ | |

The cost of $750\text{ m}\ell$ of milk will be **$\text{R}4,65$**.

## Watch Out: Common Mistakes

### Trap 1: Flipping One Side of the Proportion Table
- **Incorrect:** Writing $\frac{\text{Litres}}{\text{Cost}}$ on the left as $\frac{3}{28,50}$ and flipping the right-hand side to $\frac{x}{5}$, giving $5x = 85,50$.
- **Correct:** Keep the same quantity in the same row on both sides: $\frac{3}{28,50} = \frac{5}{x}$, giving $3x = 142,50$ and $x = \text{R}47,50$.
- **Why this happens:** When learners do not write the row labels ($\frac{\text{Litres}}{\text{Cost}}$) next to their fractions, it is easy to put the unknown $x$ in the wrong row.

### Trap 2: Mixing Litres and Millilitres in the Same Proportion
- **Incorrect:** Setting up $\frac{2}{12,40} = \frac{750}{x}$ without converting $2\text{ }\ell$ to $2\,000\text{ m}\ell$.
- **Correct:** Convert both volumes to the same unit first ($2\,\ell = 2\,000\text{ m}\ell$), so $\frac{2\,000}{12,40} = \frac{750}{x}$ gives $\text{R}4,65$.
- **Why this happens:** Using $2$ and $750$ directly treats $750\text{ m}\ell$ as $750\text{ litres}$, producing an answer $1\,000$ times too large!

### Trap 3: Premature Rounding Error in Unit Rate (Method A)
- **Incorrect:** Rounding $k = \frac{1\,820}{9} = 202,222\dots$ down to $202,22$ before multiplying by $12$ and losing $3\text{ cents}$ ($\text{R}2\,426,64$).
- **Correct:** Use Method B ($\frac{9}{1\,820} = \frac{12}{x}$) or keep full precision on your calculator until the final step, giving $\text{R}2\,426,67$.
- **Why this happens:** Rounding in the middle of a calculation multiplies the small rounding error by $12$. Always round **only** your final answer.
```

### `gr9_rat_003/spec.json`
```json
{
  "node_id": "gr9_rat_003",
  "title": "Direct Proportion and the Constant Ratio",
  "grade": 9,
  "term": 1,
  "topic": "Ratio, Rate and Proportion",
  "generator_module": "generators.grade9.direct_proportion",
  "working_mode": "multi_part_scenario",
  "mastery_streak_required": 3,
  "streak_reset_policy": "soft_decrement",
  "review_reps_required": 2,
  "grading_mode": "per_task",
  "calculator_policy": "allowed",
  "difficulty_ladder": {
    "scenario_1_standard": {
      "tasks": [
        {
          "task_id": "direct_prop_unit_rate_and_cost",
          "ui_input_type": "multi_part_inputs",
          "grading_mode": "currency_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "x1": {"min": 3, "max": 9, "step": 1},
            "x2": {"min": 5, "max": 16, "step": 1},
            "unit_cents": {"min": 450, "max": 2500, "step": 50},
            "y1": {"derived": "round((x1 * unit_cents) / 100, 2)"},
            "k_sa": {"derived": "format_sa_decimal(unit_cents / 100, 2)"},
            "y1_sa": {"derived": "format_sa_decimal(y1, 2)"},
            "y2_sa": {"derived": "format_sa_decimal(round((x2 * unit_cents) / 100, 2), 2)"},
            "constraints": ["x1 != x2"]
          },
          "prompt_template": "A customer buys $[[x1]]$ notebooks for a total of $\\text{R}[[y1_sa]]$. (a) Calculate the constant ratio $k = \\frac{y}{x}$ (the price per notebook). (b) How much will $[[x2]]$ notebooks cost at the same rate?",
          "target_answer": ["[[k_sa]]", "[[y2_sa]]"],
          "variable_ledger_template": [
            "x1 = [[x1]] notebooks",
            "y1 = R[[y1_sa]]",
            "k = ?",
            "x2 = [[x2]] notebooks",
            "y2 = ?"
          ],
          "solution_steps_template": [
            "(a) $k = \\frac{y}{x}$",
            "$k = \\frac{[[y1_sa]]}{[[x1]]}$",
            "$k = \\text{R}[[k_sa]]$ per notebook",
            "(b) $\\text{Cost} = [[x2]] \\times [[k_sa]]$",
            "$\\text{Cost} = \\text{R}[[y2_sa]]$"
          ]
        }
      ]
    },
    "scenario_2_fractional_or_rounding": {
      "tasks": [
        {
          "task_id": "direct_prop_cross_multiply_rounding",
          "ui_input_type": "multi_part_inputs",
          "grading_mode": "currency_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "x1": {"choices": [6, 7, 9, 11, 13]},
            "x2": {"min": 10, "max": 20, "step": 1},
            "y1": {"min": 950, "max": 2450, "step": 25},
            "k_exact": {"derived": "y1 / x1"},
            "k_sa": {"derived": "format_sa_decimal(round(k_exact, 2), 2)"},
            "y2_exact": {"derived": "(x2 * y1) / x1"},
            "y2_sa": {"derived": "format_sa_decimal(round(y2_exact, 2), 2)"},
            "prod": {"derived": "x2 * y1"},
            "constraints": ["y1 % x1 != 0", "x2 != x1", "gcd(x1, x2) == 1"]
          },
          "prompt_template": "If $[[x1]]$ calculators cost $\\text{R}[[y1]]$: (a) Calculate the constant ratio $k = \\frac{y}{x}$ rounded to two decimal places. (b) Using proportion cross-multiplication (without intermediate rounding), calculate the exact cost of $[[x2]]$ calculators rounded to the nearest cent.",
          "target_answer": ["[[k_sa]]", "[[y2_sa]]"],
          "variable_ledger_template": [
            "x1 = [[x1]] calculators",
            "y1 = R[[y1]]",
            "k = ?",
            "x2 = [[x2]] calculators",
            "y2 = ?"
          ],
          "solution_steps_template": [
            "(a) $k = \\frac{[[y1]]}{[[x1]]}$",
            "$k \\approx \\text{R}[[k_sa]]$",
            "(b) Set up the direct proportion $\\frac{[[x1]]}{[[y1]]} = \\frac{[[x2]]}{x}$.",
            "$[[x1]]x = [[x2]] \\times [[y1]]$",
            "$[[x1]]x = [[prod]]$",
            "$x = \\frac{[[prod]]}{[[x1]]}$",
            "$x = \\text{R}[[y2_sa]]$"
          ]
        },
        {
          "task_id": "direct_prop_fuel_distance",
          "ui_input_type": "math_input",
          "grading_mode": "numeric_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "litres_100": {"choices": [5.4, 6.2, 6.8, 7.4, 8.5]},
            "litres_100_sa": {"derived": "format_sa_decimal(litres_100, 1)"},
            "litres_avail": {"min": 18, "max": 42, "step": 2},
            "prod": {"derived": "litres_avail * 100"},
            "dist_sa": {"derived": "format_sa_decimal(round(prod / litres_100, 2), 2)"},
            "constraints": []
          },
          "prompt_template": "A car uses $[[litres_100_sa]]\\text{ litres}$ of petrol for every $100\\text{ km}$. How far in $\\text{km}$ can the car travel on $[[litres_avail]]\\text{ litres}$ of petrol? Round your answer to two decimal places.",
          "target_answer": "[[dist_sa]]",
          "variable_ledger_template": [
            "Litres 1 = [[litres_100_sa]] l",
            "Distance 1 = 100 km",
            "Litres 2 = [[litres_avail]] l",
            "Distance 2 = ?"
          ],
          "solution_steps_template": [
            "Set up the direct proportion $\\frac{[[litres_100_sa]]}{100} = \\frac{[[litres_avail]]}{x}$.",
            "$[[litres_100_sa]]x = [[prod]]$",
            "$x = \\frac{[[prod]]}{[[litres_100_sa]]}$",
            "$x = [[dist_sa]]\\text{ km}$"
          ]
        }
      ]
    },
    "scenario_3_exam_twist": {
      "tasks": [
        {
          "task_id": "direct_prop_unit_conversion_and_graph",
          "ui_input_type": "multi_part_inputs",
          "grading_mode": "per_task",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "litres_1": {"choices": [1.5, 2, 2.5, 3]},
            "litres_1_sa": {"derived": "format_sa_decimal(litres_1, 1).replace(',0', '')"},
            "ml_1": {"derived": "int(round(litres_1 * 1000))"},
            "ml_2": {"choices": [450, 600, 750, 800]},
            "cost_per_l": {"choices": [6.2, 7.6, 8.4, 9.2]},
            "cost_1": {"derived": "round(litres_1 * cost_per_l, 2)"},
            "cost_1_sa": {"derived": "format_sa_decimal(cost_1, 2)"},
            "cost_2_sa": {"derived": "format_sa_decimal(round((ml_2 / 1000) * cost_per_l, 2), 2)"},
            "prod": {"derived": "round(ml_2 * cost_1, 2)"},
            "prod_sa": {"derived": "format_sa_decimal(prod, 2).replace(',00', '')"},
            "graph_shape": {"derived": "'Straight line'"},
            "constraints": []
          },
          "prompt_template": "$[[litres_1_sa]]\\text{ litres}$ of milk costs $\\text{R}[[cost_1_sa]]$. (a) Convert $[[litres_1_sa]]\\text{ litres}$ to millilitres. (b) Calculate the cost of $[[ml_2]]\\text{ m}\\ell$ of milk in Rands. (c) What shape is the graph representing this direct proportion?",
          "target_answer": ["[[ml_1]]", "[[cost_2_sa]]", "Straight line"],
          "variable_ledger_template": [
            "Volume 1 = [[litres_1_sa]] l",
            "Volume 1 (in ml) = ?",
            "Cost 1 = R[[cost_1_sa]]",
            "Volume 2 = [[ml_2]] ml",
            "Cost 2 = ?"
          ],
          "solution_steps_template": [
            "(a) $\\text{Volume}_1 = [[litres_1_sa]] \\times 1\\,000$",
            "$\\text{Volume}_1 = [[ml_1]]\\text{ m}\\ell$",
            "(b) Set up the proportion $\\frac{[[ml_1]]}{[[cost_1_sa]]} = \\frac{[[ml_2]]}{x}$.",
            "$[[ml_1]]x = [[prod_sa]]$",
            "$x = \\text{R}[[cost_2_sa]]$",
            "(c) The graph of a direct proportion is a straight line."
          ]
        }
      ]
    }
  },
  "trap_diagnostics": [
    {
      "trap_id": "flipped_proportion_fraction",
      "applies_to_tasks": ["direct_prop_cross_multiply_rounding", "direct_prop_fuel_distance", "direct_prop_unit_conversion_and_graph"],
      "trigger_condition": "abs(submitted_val - (x1 * y1 / x2)) <= 0.05",
      "feedback": "Check your proportion setup! Make sure both fractions keep the same quantity on top and the same quantity at the bottom before cross-multiplying."
    },
    {
      "trap_id": "mixed_litres_and_ml",
      "applies_to_tasks": ["direct_prop_unit_conversion_and_graph"],
      "trigger_condition": "abs(submitted_cost_2 - (ml_2 * cost_1 / litres_1)) <= 1.0",
      "feedback": "Always convert volumes to the same unit first! Convert litres to millilitres (multiply by 1 000) before setting up your direct proportion."
    },
    {
      "trap_id": "intermediate_rounding_drift",
      "applies_to_tasks": ["direct_prop_cross_multiply_rounding"],
      "trigger_condition": "abs(submitted_y2 - round(round(y1 / x1, 2) * x2, 2)) < 0.01 and abs(submitted_y2 - round(y2_exact, 2)) >= 0.02",
      "feedback": "You rounded k too early! When calculating the cost with Method B (cross-multiplication) or keeping full calculator precision until the last step, you avoid rounding drift."
    }
  ],
  "prerequisite_ids": ["gr9_rat_001", "gr9_rat_002"],
  "fire_credit_weights": {
    "gr9_rat_001": 0.25,
    "gr9_rat_002": 0.25
  },
  "is_diagnostic_anchor": true
}
```

---

### `gr9_rat_004/lesson.md`
```markdown
# Indirect (Inverse) Proportion and the Constant Product ($k = xy$)

Suppose $15$ workers can paint a school hall in $60$ days. If we hire $25$ workers instead, will the job take **more** days or **fewer** days? More workers get the job done in **fewer** days! When one quantity increases and the other quantity decreases in the exact opposite ratio, they are in **indirect (inverse) proportion**.

## Key Vocabulary

- **Indirect (Inverse) Proportion:** A relationship between two quantities $x$ and $y$ where they change in **opposite directions**: as $x$ increases, $y$ decreases (or as $x$ decreases, $y$ increases).
- **Constant Product ($k = xy$):** In indirect proportion, multiplying the two quantities always gives the **same constant number**: $k = xy$, or $y = \frac{k}{x}$.
- **Hyperbola:** The smooth, downward-sloping curved graph of an indirect proportion. As $x$ gets larger, $y$ gets closer and closer to zero without ever touching either axis.

## Core Rules and Step-by-Step Method

### 1. Comparing Direct vs. Indirect Proportion

| Feature | Direct Proportion | Indirect (Inverse) Proportion |
| :--- | :--- | :--- |
| **Direction of change** | Same direction ($\uparrow \uparrow$ or $\downarrow \downarrow$) | Opposite directions ($\uparrow \downarrow$ or $\downarrow \uparrow$) |
| **Constant formula** | Constant **quotient**: $k = \frac{y}{x}$ | Constant **product**: $k = xy$ |
| **Equation between two pairs** | $\frac{x_1}{y_1} = \frac{x_2}{y_2}$ | $x_1 \times y_1 = x_2 \times y_2$ |
| **Graph shape** | Straight line | Hyperbola (curved) |

### 2. Checking a Table for Indirect Proportion
Look at this table for the number of workers ($x$) and the time taken in hours ($y$):

| Number of Workers ($x$) | $1$ | $2$ | $4$ | $5$ |
| :--- | :---: | :---: | :---: | :---: |
| Time in Hours ($y$) | $20$ | $10$ | $5$ | $4$ |
| Product ($k = xy$) | $1 \times 20 = 20$ | $2 \times 10 = 20$ | $4 \times 5 = 20$ | $5 \times 4 = 20$ |

Every pair multiplies to $20$, confirming that $k = 20$ and the relationship is indirect proportion.

### 3. Step-by-Step Method for Solving Indirect Proportion
1. **Ask the direction question:** As the first quantity goes up, does the second quantity go **up** (direct) or **down** (indirect)?
2. **Find the constant product $k$:** Multiply the known pair together ($k = x_1 \times y_1$).
3. **Set products equal:** Write $x_1 \times y_1 = x_2 \times y_2$.
4. **Solve for the unknown** by dividing both sides by the known partner value.

## Worked Example 1: Speed and Time on a Journey

A bus travelling at an average speed of $80\text{ km/h}$ takes $4,5\text{ hours}$ to complete a journey. How long would the journey take if the bus travelled at an average speed of $90\text{ km/h}$?

**Solution:**

Notice that travelling **faster** ($\uparrow$) takes **less** time ($\downarrow$), so this is **indirect proportion**.

| Working Steps | Variable Ledger |
| :--- | :--- |
| **Step 1:** Set the two products equal ($x_1 y_1 = x_2 y_2$): | $x_1 = 80\text{ km/h}$ |
| $80 \times 4,5 = 90 \times x$ | $y_1 = 4,5\text{ h}$ |
| **Step 2:** Multiply the left-hand side to find $k$: | $x_2 = 90\text{ km/h}$ |
| $360 = 90x$ | $y_2 (x) = ?$ |
| **Step 3:** Divide both sides by $90$: | |
| $\frac{360}{90} = x$ | |
| $x = 4\text{ hours}$ | |

The journey would take **$4\text{ hours}$**.

## Worked Example 2: Completing a Table Using $k = xy$

Given that $x$ and $y$ are inversely proportional, find the missing values $a$ and $b$ in the table below:

| $x$ | $2$ | $4$ | $8$ |
| :--- | :---: | :---: | :---: |
| $y$ | $12$ | $a$ | $b$ |

**Solution:**

| Working Steps | Variable Ledger |
| :--- | :--- |
| **Step 1:** Find the constant product $k$ from the complete pair $(2; 12)$: | $x_1 = 2$, $y_1 = 12$ |
| $k = xy$ | $k = ?$ |
| $k = 2 \times 12$ | $a = ?$ (when $x = 4$) |
| $k = 24$ | $b = ?$ (when $x = 8$) |
| **Step 2:** Solve for $a$ using $4 \times a = 24$: | |
| $a = \frac{24}{4}$ | |
| $a = 6$ | |
| **Step 3:** Solve for $b$ using $8 \times b = 24$: | |
| $b = \frac{24}{8}$ | |
| $b = 3$ | |

Therefore, **$a = 6$** and **$b = 3$**. (Notice that as $x$ doubles from $2 \rightarrow 4 \rightarrow 8$, $y$ halves from $12 \rightarrow 6 \rightarrow 3$!)

## Worked Example 3: Workers and Decimal Pressure Problems

(a) $15$ workers take $60\text{ days}$ to build a wall. How long will $25$ workers take at the same pace?  
(b) At a constant temperature, a gas has a volume of $0,4\text{ m}^3$ and a pressure of $300\text{ kPa}$. What is the pressure if the volume increases to $1,6\text{ m}^3$?

**Solution:**

**(a)** More workers ($\uparrow$) take fewer days ($\downarrow$), so use **indirect proportion**:

| Working Steps | Variable Ledger |
| :--- | :--- |
| $15 \times 60 = 25 \times x$ | $x_1 = 15\text{ workers}$, $y_1 = 60\text{ days}$ |
| $900 = 25x$ | $x_2 = 25\text{ workers}$, $y_2 (x) = ?$ |
| $\frac{900}{25} = x$ | |
| $x = 36\text{ days}$ | |

$25$ workers will take **$36\text{ days}$**.

**(b)** Volume and pressure are inversely proportional ($k = xy$):

| Working Steps | Variable Ledger |
| :--- | :--- |
| $0,4 \times 300 = 1,6 \times x$ | $V_1 = 0,4\text{ m}^3$, $P_1 = 300\text{ kPa}$ |
| $120 = 1,6x$ | $V_2 = 1,6\text{ m}^3$, $P_2 (x) = ?$ |
| $\frac{120}{1,6} = x$ | |
| $x = 75\text{ kPa}$ | |

The pressure is **$75\text{ kPa}$**.

## Watch Out: Common Mistakes

### Trap 1: Using Direct Proportion ($\frac{y}{x}$) on an Indirect Proportion Word Problem
- **Incorrect:** Solving "$15$ workers take $60$ days; how long do $25$ workers take?" with $\frac{15}{60} = \frac{25}{x}$, giving $x = 100\text{ days}$.
- **Correct:** Use $x_1 y_1 = x_2 y_2$: $15 \times 60 = 25x$, giving $x = 36\text{ days}$.
- **Why this happens:** Learners automatically cross-multiply without pausing to check whether the quantities move in the same direction or opposite directions. Ask yourself: *"If more workers help, should the job take more days or fewer days?"* Because $100 > 60$, you can tell immediately that $100$ is wrong!

### Trap 2: Dividing Instead of Multiplying to Find $k$ in an Indirect Table
- **Incorrect:** Finding $k$ for $(2; 12)$ as $k = \frac{12}{2} = 6$, and then calculating $a = 6 \times 4 = 24$.
- **Correct:** In indirect proportion, $k$ is the **constant product**: $k = 2 \times 12 = 24$, so $a = \frac{24}{4} = 6$.
- **Why this happens:** Learners confuse the direct formula ($k = \frac{y}{x}$) with the indirect formula ($k = xy$). Always check whether $y$ goes up or down as $x$ increases in the table.

### Trap 3: Confusing the Straight Line and Hyperbola Graphs
- **Incorrect:** Saying that an indirect proportion graph is a straight line.
- **Correct:** A **direct proportion** forms a **straight line**, whereas an **indirect (inverse) proportion** forms a **hyperbola**.
- **Why this happens:** Both graphs represent proportions, so learners mix up their names. Remember: *Direct* goes straight in one direction (straight line); *Indirect* curves around the axes (hyperbola).
```

### `gr9_rat_004/spec.json`
```json
{
  "node_id": "gr9_rat_004",
  "title": "Indirect (Inverse) Proportion and the Constant Product",
  "grade": 9,
  "term": 1,
  "topic": "Ratio, Rate and Proportion",
  "generator_module": "generators.grade9.indirect_proportion",
  "working_mode": "multi_part_scenario",
  "mastery_streak_required": 3,
  "streak_reset_policy": "soft_decrement",
  "review_reps_required": 2,
  "grading_mode": "per_task",
  "calculator_policy": "allowed",
  "difficulty_ladder": {
    "scenario_1_standard": {
      "tasks": [
        {
          "task_id": "indirect_prop_table_k_and_missing",
          "ui_input_type": "multi_part_inputs",
          "grading_mode": "numeric_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.01},
          "parameters": {
            "x1": {"choices": [2, 3, 4]},
            "y1": {"choices": [12, 16, 18, 20, 24]},
            "k": {"derived": "x1 * y1"},
            "x2": {"derived": "x1 * 2"},
            "x3": {"derived": "x1 * 4"},
            "a": {"derived": "k // x2"},
            "b": {"derived": "k // x3"},
            "constraints": ["(x1 * y1) % (x1 * 4) == 0"]
          },
          "prompt_template": "In an indirect proportion, when $x = [[x1]]$, $y = [[y1]]$. (a) Calculate the constant product $k = xy$. (b) Find $y$ when $x = [[x2]]$. (c) Find $y$ when $x = [[x3]]$.",
          "target_answer": ["[[k]]", "[[a]]", "[[b]]"],
          "variable_ledger_template": [
            "x1 = [[x1]], y1 = [[y1]]",
            "k = ?",
            "y when x = [[x2]] -> ?",
            "y when x = [[x3]] -> ?"
          ],
          "solution_steps_template": [
            "(a) $k = x \\times y$",
            "$k = [[x1]] \\times [[y1]]$",
            "$k = [[k]]$",
            "(b) $[[x2]] \\times a = [[k]]$",
            "$a = \\frac{[[k]]}{[[x2]]}$",
            "$a = [[a]]$",
            "(c) $[[x3]] \\times b = [[k]]$",
            "$b = \\frac{[[k]]}{[[x3]]}$",
            "$b = [[b]]$"
          ]
        },
        {
          "task_id": "indirect_prop_workers_and_days",
          "ui_input_type": "math_input",
          "grading_mode": "numeric_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.01},
          "parameters": {
            "w1": {"min": 6, "max": 18, "step": 2},
            "d1": {"min": 20, "max": 60, "step": 5},
            "w2": {"min": 10, "max": 36, "step": 5},
            "k": {"derived": "w1 * d1"},
            "d2": {"derived": "k // w2"},
            "constraints": ["w1 != w2", "(w1 * d1) % w2 == 0"]
          },
          "prompt_template": "A team of $[[w1]]$ workers takes $[[d1]]$ days to complete a building project. Working at the same pace, how many days will $[[w2]]$ workers take?",
          "target_answer": "[[d2]]",
          "variable_ledger_template": [
            "Workers 1 = [[w1]]",
            "Days 1 = [[d1]]",
            "Workers 2 = [[w2]]",
            "Days 2 = ?"
          ],
          "solution_steps_template": [
            "More workers take fewer days, so use indirect proportion: $x_1 y_1 = x_2 y_2$.",
            "$[[w1]] \\times [[d1]] = [[w2]] \\times x$",
            "$[[k]] = [[w2]]x$",
            "$x = \\frac{[[k]]}{[[w2]]}$",
            "$x = [[d2]]\\text{ days}$"
          ]
        }
      ]
    },
    "scenario_2_fractional_or_rounding": {
      "tasks": [
        {
          "task_id": "indirect_prop_speed_and_decimal_time",
          "ui_input_type": "multi_part_inputs",
          "grading_mode": "numeric_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.01},
          "parameters": {
            "s1": {"choices": [60, 75, 80, 90, 100]},
            "t1": {"choices": [2.5, 3.5, 4.5]},
            "t1_sa": {"derived": "format_sa_decimal(t1, 1)"},
            "dist": {"derived": "int(round(s1 * t1))"},
            "s2": {"choices": [75, 90, 100, 120]},
            "t2": {"derived": "round(dist / s2, 2)"},
            "t2_sa": {"derived": "format_sa_decimal(t2, 2).rstrip('0').rstrip(',')"},
            "constraints": ["s1 != s2", "(dist * 100) % s2 == 0"]
          },
          "prompt_template": "A bus travelling at an average speed of $[[s1]]\\text{ km/h}$ takes $[[t1_sa]]\\text{ hours}$ to complete a journey. (a) Calculate the constant product (the total distance in $\\text{km}$). (b) How many hours would the journey take at an average speed of $[[s2]]\\text{ km/h}$?",
          "target_answer": ["[[dist]]", "[[t2_sa]]"],
          "variable_ledger_template": [
            "Speed 1 = [[s1]] km/h",
            "Time 1 = [[t1_sa]] h",
            "Constant product (Distance) = ?",
            "Speed 2 = [[s2]] km/h",
            "Time 2 = ?"
          ],
          "solution_steps_template": [
            "(a) $k = [[s1]] \\times [[t1_sa]]$",
            "$k = [[dist]]\\text{ km}$",
            "(b) $[[s2]] \\times x = [[dist]]$",
            "$x = \\frac{[[dist]]}{[[s2]]}$",
            "$x = [[t2_sa]]\\text{ hours}$"
          ]
        }
      ]
    },
    "scenario_3_exam_twist": {
      "tasks": [
        {
          "task_id": "indirect_prop_decimal_pressure_and_graph",
          "ui_input_type": "multi_part_inputs",
          "grading_mode": "per_task",
          "rounding": {"decimal_places": 2, "tolerance": 0.01},
          "parameters": {
            "v1": {"choices": [0.4, 0.5, 0.6, 0.8]},
            "p1": {"choices": [200, 240, 300, 360]},
            "v2": {"choices": [1.2, 1.5, 1.6, 2.4]},
            "v1_sa": {"derived": "format_sa_decimal(v1, 1)"},
            "v2_sa": {"derived": "format_sa_decimal(v2, 1)"},
            "k": {"derived": "int(round(v1 * p1))"},
            "p2": {"derived": "round(k / v2, 2)"},
            "p2_sa": {"derived": "format_sa_decimal(p2, 2).rstrip('0').rstrip(',')"},
            "constraints": ["v1 < v2", "int(round(v1 * p1 * 10)) % int(round(v2 * 10)) == 0"]
          },
          "prompt_template": "For a gas at constant temperature, volume ($\\text{m}^3$) and pressure ($\\text{kPa}$) are inversely proportional. When the volume is $[[v1_sa]]\\text{ m}^3$, the pressure is $[[p1]]\\text{ kPa}$. (a) Find the constant product $k$. (b) Calculate the pressure in $\\text{kPa}$ when the volume increases to $[[v2_sa]]\\text{ m}^3$. (c) Name the shape of the graph representing this relationship.",
          "target_answer": ["[[k]]", "[[p2_sa]]", "Hyperbola"],
          "variable_ledger_template": [
            "Volume 1 = [[v1_sa]] m^3",
            "Pressure 1 = [[p1]] kPa",
            "Constant product k = ?",
            "Volume 2 = [[v2_sa]] m^3",
            "Pressure 2 = ?"
          ],
          "solution_steps_template": [
            "(a) $k = [[v1_sa]] \\times [[p1]]$",
            "$k = [[k]]$",
            "(b) $[[v2_sa]] \\times x = [[k]]$",
            "$x = \\frac{[[k]]}{[[v2_sa]]}$",
            "$x = [[p2_sa]]\\text{ kPa}$",
            "(c) The graph of an indirect proportion is a hyperbola."
          ]
        }
      ]
    }
  },
  "trap_diagnostics": [
    {
      "trap_id": "used_direct_proportion_instead_of_indirect",
      "applies_to_tasks": ["indirect_prop_workers_and_days", "indirect_prop_speed_and_decimal_time", "indirect_prop_decimal_pressure_and_graph"],
      "trigger_condition": "abs(submitted_val - (w2 * d1 / w1)) <= 0.05 or abs(submitted_val - (s2 * t1 / s1)) <= 0.05",
      "feedback": "Wait! Check the direction of change: when one quantity increases here, the other must decrease. Do not cross-multiply as in direct proportion; use the constant product x1 * y1 = x2 * y2."
    },
    {
      "trap_id": "used_quotient_for_k",
      "applies_to_tasks": ["indirect_prop_table_k_and_missing", "indirect_prop_speed_and_decimal_time", "indirect_prop_decimal_pressure_and_graph"],
      "trigger_condition": "submitted_k == y1 / x1 or submitted_k == x1 / y1",
      "feedback": "Remember the difference between direct and indirect proportion: k = y / x is for direct proportion, whereas indirect proportion has a constant product k = x * y."
    },
    {
      "trap_id": "named_graph_straight_line",
      "applies_to_tasks": ["indirect_prop_decimal_pressure_and_graph"],
      "trigger_condition": "submitted_graph.lower() == 'straight line'",
      "feedback": "A straight line is the graph of a direct proportion! An indirect (inverse) proportion forms a curved graph called a hyperbola."
    }
  ],
  "prerequisite_ids": ["gr9_rat_003"],
  "fire_credit_weights": {
    "gr9_rat_003": 0.35
  },
  "is_diagnostic_anchor": false
}
```

---

### `gr9_int_001/lesson.md`
```markdown
# Integer Operations and Order of Operations (BODMAS)

Integers include both positive and negative whole numbers as well as zero. In Grade 9 algebra and equations, you will constantly add, subtract, multiply, and divide negative numbers inside multi-step expressions—so knowing the exact sign rules and BODMAS order without a calculator is essential.

## Key Vocabulary

- **Same-Sign Rule ($\times$ and $\div$):** When multiplying or dividing two integers with the **same sign** ($+$ and $+$, or $-$ and $-$), the answer is **always positive**.
- **Different-Sign Rule ($\times$ and $\div$):** When multiplying or dividing two integers with **different signs** ($+$ and $-$, or $-$ and $+$), the answer is **always negative**.
- **Implicit Multiplication:** Writing two values next to each other with brackets or letters instead of a $\times$ sign. All of $ab$, $a \cdot b$, $a(b)$, and $a \times b$ mean $a \times b$. Similarly, $\frac{a}{b} = a \div b$.
- **Keep, Change, Change (KCC):** A quick method for subtracting a negative integer: **keep** the first number, **change** subtraction to addition, and **change** the sign of the second number (for example, $3 - (-5) = 3 + 5 = 8$).
- **BODMAS:** The strict order of operations: **B**rackets, **O**rders (exponents and roots), **D**ivision and **M**ultiplication (worked strictly from **left to right**), and **A**ddition and **S**ubtraction (worked strictly from **left to right**).

## Core Rules and Step-by-Step Method

### 1. Addition and Subtraction vs. Multiplication and Division
Keep these two sign worlds completely separate:
- **Adding two negatives ("owe and owe"):** Adding two negative numbers stays negative:
  $$(-17) + (-7) = -24$$
- **Subtracting a negative (KCC):** Subtracting a negative is the same as adding a positive:
  $$3 - (-5) = 3 + 5$$
  $$3 - (-5) = 8$$
- **Multiplying or dividing two negatives:**
  $$-2 \times (-8) = 16$$
  $$\frac{-24}{-2} = 12$$
- **Multiplying or dividing different signs:**
  $$2 \times (-3) = -6$$
  $$-15 \div 3 = -5$$

### 2. Multi-Step BODMAS Order
1. **B — Brackets:** Evaluate what is **inside** each bracket first (for example, in $-8(12 - 20)$, calculate $12 - 20 = -8$ first).
2. **O — Orders:** Evaluate any exponents or roots (for example, $(9 - 3)^2 = 6^2 = 36$).
3. **DM — Division and Multiplication (left to right):** Work all $\times$ and $\div$ operations in order from left to right. Remember that a number sitting directly against a bracket like $-15(-9)$ means $-15 \times (-9)$.
4. **AS — Addition and Subtraction (left to right):** Once only $+$ and $-$ signs remain between terms, combine them from left to right.

## Worked Example 1: Multiplication, Division and Left-to-Right Chains

Evaluate each expression without a calculator:

(a) $(-2) \times (-3) \div (-1)$  
(b) $-6 \times 5 \times (-3)$  
(c) $\frac{-80}{4} \times 2$

**Solution:**

**(a)** Work multiplication and division from left to right:

$$(-2) \times (-3) \div (-1) = 6 \div (-1)$$

$$(-2) \times (-3) \div (-1) = -6$$

**(b)** Work from left to right:

$$-6 \times 5 \times (-3) = -30 \times (-3)$$

$$-6 \times 5 \times (-3) = 90$$

**(c)** Divide first, then multiply:

$$\frac{-80}{4} \times 2 = -20 \times 2$$

$$\frac{-80}{4} \times 2 = -40$$

## Worked Example 2: Brackets and Mixed BODMAS Operations

Simplify each expression without a calculator:

(a) $3 - (-10) + 4 \div (-2)$  
(b) $4 + 2(9 - 3)^2$  
(c) $-6 \times (-4 + 10 - 8)$

**Solution:**

**(a)** Do the division $4 \div (-2)$ before adding or subtracting, and apply KCC to $-(-10)$:

$$3 - (-10) + 4 \div (-2) = 3 + 10 + (-2)$$

$$3 - (-10) + 4 \div (-2) = 13 - 2$$

$$3 - (-10) + 4 \div (-2) = 11$$

**(b)** Follow BODMAS: **B**rackets first, then **O**rders (exponent), then **M**ultiply, then **A**dd:

$$4 + 2(9 - 3)^2 = 4 + 2(6)^2$$

$$4 + 2(9 - 3)^2 = 4 + 2(36)$$

$$4 + 2(9 - 3)^2 = 4 + 72$$

$$4 + 2(9 - 3)^2 = 76$$

**(c)** Simplify inside the bracket first, then multiply:

$$-6 \times (-4 + 10 - 8) = -6 \times (6 - 8)$$

$$-6 \times (-4 + 10 - 8) = -6 \times (-2)$$

$$-6 \times (-4 + 10 - 8) = 12$$

## Worked Example 3: Long Multi-Term Integer Expressions

Simplify each expression without a calculator:

(a) $15 \times (-10 + 4) - 4 \times (-3 - 7) - 2 \times (-5 - 6)$  
(b) $50 \times (6 + 14 - 10) + 30 \div (-6) - 8 \div 2$  
(c) $-6(-20) + 12(-10) - 18(-15) + 24(-50)$

**Solution:**

**(a)** Simplify inside every bracket first:

$$15 \times (-10 + 4) - 4 \times (-3 - 7) - 2 \times (-5 - 6) = 15 \times (-6) - 4 \times (-10) - 2 \times (-11)$$

Multiply each term next (watch the negative signs in $-4 \times (-10)$ and $-2 \times (-11)$):

$$15 \times (-10 + 4) - 4 \times (-3 - 7) - 2 \times (-5 - 6) = -90 + 40 + 22$$

$$15 \times (-10 + 4) - 4 \times (-3 - 7) - 2 \times (-5 - 6) = -28$$

**(b)** Brackets first, then multiplication and division, then addition and subtraction:

$$50 \times (6 + 14 - 10) + 30 \div (-6) - 8 \div 2 = 50 \times 10 + (-5) - 4$$

$$50 \times (6 + 14 - 10) + 30 \div (-6) - 8 \div 2 = 500 - 5 - 4$$

$$50 \times (6 + 14 - 10) + 30 \div (-6) - 8 \div 2 = 491$$

**(c)** Multiply each bracket term (using implicit multiplication), watching every sign carefully:

$$-6(-20) + 12(-10) - 18(-15) + 24(-50) = 120 - 120 + 270 - 1\,200$$

$$-6(-20) + 12(-10) - 18(-15) + 24(-50) = -930$$

## Watch Out: Common Mistakes

### Trap 1: Applying the "Two Negatives Make a Positive" Rule to Addition
- **Incorrect:** $(-17) + (-7) = 24$.
- **Correct:** $(-17) + (-7) = -24$.
- **Why this happens:** Learners hear "minus and minus make a plus" and apply it to addition! Only **multiplying** or **dividing** two negatives gives a positive (or subtracting a negative: $a - (-b) = a + b$). When you add two negative numbers ("owe $17$ and owe $7$"), you owe $24$.

### Trap 2: Adding Before Multiplying in BODMAS ($4 + 2(9 - 3)^2$)
- **Incorrect:** Calculating $4 + 2 = 6$ first, then multiplying $6 \times 36 = 216$.
- **Correct:** Multiply $2 \times 36 = 72$ first, and only add $4$ at the end: $4 + 72 = 76$.
- **Why this happens:** Working strictly from left to right without separating terms by $+$ and $-$ signs breaks BODMAS. Always box or underline your $\times$ and $\div$ terms before adding or subtracting!

### Trap 3: Losing the Negative Sign in Front of a Bracket Term
- **Incorrect:** Simplifying $-18(-15)$ as $-270$ instead of $+270$.
- **Correct:** Treat the subtraction sign as belonging to $-18$, so $(-18) \times (-15) = +270$.
- **Why this happens:** Ignoring the minus sign before $18$ until after multiplying causes a sign flip. Always multiply the sign directly in front of the number together with the sign inside the bracket!
```

### `gr9_int_001/spec.json`
```json
{
  "node_id": "gr9_int_001",
  "title": "Integer Operations and Order of Operations (BODMAS)",
  "grade": 9,
  "term": 1,
  "topic": "Integers and Operations",
  "generator_module": "generators.grade9.integer_bodmas",
  "working_mode": "single_answer",
  "mastery_streak_required": 5,
  "streak_reset_policy": "hard_reset",
  "review_reps_required": 2,
  "grading_mode": "symbolic_exact",
  "calculator_policy": "forbidden",
  "difficulty_ladder": {
    "q1_q2_fluency": {
      "tasks": [
        {
          "task_id": "int_add_subtract_or_mul_div_two_terms",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 2, "max": 24, "step": 1},
            "b": {"min": 2, "max": 12, "step": 1},
            "op": {"choices": ["add_two_neg", "sub_neg", "mul_two_neg", "div_diff_sign"]},
            "div_num": {"derived": "a * b"},
            "expr_latex": {"derived": "f'(-{a}) + (-{b})' if op == 'add_two_neg' else (f'{a} - (-{b})' if op == 'sub_neg' else (f'(-{a}) \\\\times (-{b})' if op == 'mul_two_neg' else f'-{div_num} \\\\div {b}'))"},
            "result": {"derived": "-(a + b) if op == 'add_two_neg' else (a + b if op == 'sub_neg' else (a * b if op == 'mul_two_neg' else -a))"},
            "constraints": []
          },
          "prompt_template": "Evaluate without a calculator: $[[expr_latex]]$",
          "target_answer": "[[result]]",
          "solution_steps_template": [
            "Apply the integer sign rule for addition, subtraction (KCC), multiplication, or division.",
            "$[[expr_latex]] = [[result]]$"
          ]
        },
        {
          "task_id": "int_implicit_bracket_product",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": -15, "max": -3, "step": 1},
            "b": {"min": 2, "max": 12, "step": 1},
            "c": {"min": 14, "max": 25, "step": 1},
            "diff": {"derived": "b - c"},
            "result": {"derived": "a * (b - c)"},
            "constraints": ["b < c"]
          },
          "prompt_template": "Simplify without a calculator: $[[a]]([[b]] - [[c]])$",
          "target_answer": "[[result]]",
          "solution_steps_template": [
            "Evaluate inside the bracket first:",
            "$[[a]]([[b]] - [[c]]) = [[a]]([[diff]])$",
            "Multiply two negative integers (same signs give positive):",
            "$[[a]]([[b]] - [[c]]) = [[result]]$"
          ]
        }
      ]
    },
    "q3_q4_standard": {
      "tasks": [
        {
          "task_id": "bodmas_mul_div_add_sub_chain",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 2, "max": 9, "step": 1},
            "b": {"min": 2, "max": 8, "step": 1},
            "c": {"min": 2, "max": 9, "step": 1},
            "d": {"min": 2, "max": 6, "step": 1},
            "div_num": {"derived": "c * d"},
            "p1": {"derived": "-a * b"},
            "p2": {"derived": "-d"},
            "result": {"derived": "-a * b + (-d)"},
            "constraints": []
          },
          "prompt_template": "Simplify without a calculator: $-[[a]] \\times [[b]] + (-[[div_num]]) \\div [[c]]$",
          "target_answer": "[[result]]",
          "solution_steps_template": [
            "Perform multiplication and division before addition:",
            "$- [[a]] \\times [[b]] = [[p1]]$",
            "$(-[[div_num]]) \\div [[c]] = [[p2]]$",
            "$[[p1]] + ([[p2]]) = [[result]]$"
          ]
        },
        {
          "task_id": "bodmas_kcc_and_division",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 3, "max": 12, "step": 1},
            "b": {"min": 4, "max": 15, "step": 1},
            "d": {"min": 2, "max": 6, "step": 1},
            "q": {"min": 2, "max": 6, "step": 1},
            "c": {"derived": "d * q"},
            "sum_ab": {"derived": "a + b"},
            "result": {"derived": "a + b - q"},
            "constraints": []
          },
          "prompt_template": "Simplify without a calculator: $[[a]] - (-[[b]]) + [[c]] \\div (-[[d]])$",
          "target_answer": "[[result]]",
          "solution_steps_template": [
            "Perform division first, and apply KCC to $-(-[[b]])$:",
            "$[[a]] - (-[[b]]) + [[c]] \\div (-[[d]]) = [[a]] + [[b]] - [[q]]$",
            "$[[a]] + [[b]] - [[q]] = [[sum_ab]] - [[q]]$",
            "$[[sum_ab]] - [[q]] = [[result]]$"
          ]
        }
      ]
    },
    "q5_watch_out_trap": {
      "tasks": [
        {
          "task_id": "bodmas_add_before_mul_and_power_trap",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 3, "max": 12, "step": 1},
            "b": {"min": 2, "max": 5, "step": 1},
            "m": {"min": 7, "max": 12, "step": 1},
            "n": {"min": 2, "max": 5, "step": 1},
            "diff": {"derived": "m - n"},
            "sq": {"derived": "(m - n) ** 2"},
            "prod": {"derived": "b * ((m - n) ** 2)"},
            "result": {"derived": "a + b * ((m - n) ** 2)"},
            "constraints": ["m > n"]
          },
          "prompt_template": "Simplify using BODMAS without a calculator: $[[a]] + [[b]]([[m]] - [[n]])^2$",
          "target_answer": "[[result]]",
          "solution_steps_template": [
            "Work brackets first, then the exponent, then multiply before adding:",
            "$[[a]] + [[b]]([[m]] - [[n]])^2 = [[a]] + [[b]]([[diff]])^2$",
            "$[[a]] + [[b]]([[diff]])^2 = [[a]] + [[b]]([[sq]])$",
            "$[[a]] + [[b]]([[sq]]) = [[a]] + [[prod]]$",
            "$[[a]] + [[prod]] = [[result]]$"
          ]
        },
        {
          "task_id": "bodmas_three_bracket_negative_terms",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "k1": {"min": 4, "max": 12, "step": 1},
            "k2": {"min": 2, "max": 8, "step": 1},
            "k3": {"min": 2, "max": 6, "step": 1},
            "b1": {"min": -8, "max": -2, "step": 1},
            "b2": {"min": -9, "max": -3, "step": 1},
            "b3": {"min": -7, "max": -2, "step": 1},
            "t1": {"derived": "k1 * b1"},
            "t2": {"derived": "-k2 * b2"},
            "t3": {"derived": "-k3 * b3"},
            "result": {"derived": "k1 * b1 - k2 * b2 - k3 * b3"},
            "constraints": []
          },
          "prompt_template": "Simplify without a calculator: $[[k1]]([[b1]]) - [[k2]]([[b2]]) - [[k3]]([[b3]])$",
          "target_answer": "[[result]]",
          "solution_steps_template": [
            "Multiply each term, paying close attention to the minus signs in front of $[[k2]]$ and $[[k3]]$:",
            "$[[k1]]([[b1]]) = [[t1]]$",
            "$- [[k2]]([[b2]]) = +[[t2]]$",
            "$- [[k3]]([[b3]]) = +[[t3]]$",
            "$[[t1]] + [[t2]] + [[t3]] = [[result]]$"
          ]
        }
      ]
    }
  },
  "trap_diagnostics": [
    {
      "trap_id": "two_negatives_added_made_positive",
      "applies_to_tasks": ["int_add_subtract_or_mul_div_two_terms"],
      "trigger_condition": "op == 'add_two_neg' and submitted_val == a + b",
      "feedback": "Be careful: 'two negatives make a positive' only applies to multiplication or division (or subtracting a negative)! When adding two negative numbers, the answer stays negative."
    },
    {
      "trap_id": "added_before_multiplying_in_bodmas",
      "applies_to_tasks": ["bodmas_add_before_mul_and_power_trap"],
      "trigger_condition": "submitted_val == (a + b) * ((m - n) ** 2)",
      "feedback": "Check BODMAS! Never add a + b before multiplying b by the squared bracket. Calculate the bracket and exponent first, multiply by b, and only add a at the very end."
    },
    {
      "trap_id": "dropped_negative_sign_before_bracket",
      "applies_to_tasks": ["bodmas_three_bracket_negative_terms"],
      "trigger_condition": "submitted_val == (k1 * b1) + (k2 * b2) + (k3 * b3)",
      "feedback": "Watch the minus signs directly in front of the brackets! Subtracting a negative product turns into addition: (-k) x (-b) = +kb."
    }
  ],
  "prerequisite_ids": ["gr9_num_003"],
  "fire_credit_weights": {
    "gr9_num_003": 0.2
  },
  "is_diagnostic_anchor": true
}
```

---

### `gr9_int_002/lesson.md`
```markdown
# Squares, Cubes, Roots and Bracket-Sign Traps

When exponents and roots appear together with negative signs and brackets, small notation differences completely change the answer. Knowing the difference between $(-3)^2$ and $-3^2$, or between $\sqrt{100 - 64}$ and $\sqrt{100} - \sqrt{64}$, is one of the most heavily tested skills in Grade 9 Mathematics.

## Key Vocabulary

- **Square ($a^2$) and Cube ($a^3$):** Raising a base to the power $2$ means multiplying it by itself ($a \times a$); raising to the power $3$ means multiplying three copies ($a \times a \times a$).
- **Square Root ($\sqrt{n}$) and Cube Root ($\sqrt[3]{n}$):** The inverse of squaring or cubing. For example, $\sqrt{16} = 4$ and $\sqrt[3]{27} = 3$.
- **Bracket-Sign Trap:** The crucial difference between $(-a)^2$, where the negative sign is **inside** the bracket and gets squared, and $-a^2$, where there are **no brackets** and only $a$ is squared while the minus sign stays in front.
- **Grouped Radicand:** An addition or subtraction inside a single root sign (such as $\sqrt{100 - 64}$ or $\sqrt{64 + 36}$), which **must** be simplified inside the root before taking the root.

## Core Rules and Step-by-Step Method

### 1. Memorise Key Squares and Cubes
Know these without a calculator:
- **Squares:** $1^2 = 1$, $2^2 = 4$, $3^2 = 9$, $4^2 = 16$, $5^2 = 25$, $6^2 = 36$, $7^2 = 49$, $8^2 = 64$, $9^2 = 81$, $10^2 = 100$, $11^2 = 121$, $12^2 = 144$.
- **Cubes:** $1^3 = 1$, $2^3 = 8$, $3^3 = 27$, $4^3 = 64$, $5^3 = 125$.

### 2. The Bracket-Sign Rules
- **Even exponent WITH brackets:** $(-3)^2 = (-3) \times (-3) = 9$ (positive!).
- **Even exponent WITHOUT brackets:** $-3^2 = -(3 \times 3) = -9$ (negative!).
- **Negative sign outside a bracket:** $-(-5)^2 = -(25) = -25$.
- **Odd exponent:** Both $(-3)^3 = (-3) \times (-3) \times (-3) = -27$ and $-3^3 = -(3 \times 3 \times 3) = -27$ are negative.

### 3. Roots With Negative Signs and Operations Inside
- **Even root of a negative number:** $\sqrt{-100}$ or $\sqrt{-4}$ is **Non-Real** (because $(-) \times (-) = +$ and $(+) \times (+) = +$).
- **Negative sign OUTSIDE a square root:** $-\sqrt{100} = -10$ and $-\sqrt{4} = -2$ (this **is** real!).
- **Odd root of a negative number:** $\sqrt[3]{-125} = -5$ because $(-5) \times (-5) \times (-5) = -125$. And $-\sqrt[3]{-8} = -(-2) = 2$.
- **Addition or subtraction inside a root:** A root sign acts like a bracket that holds $+$ and $-$ together! **Always** add or subtract inside the root first, and **never** take the root of each term separately.

## Worked Example 1: Bracket-Sign Contrasts and Mixed Powers

Evaluate each expression without a calculator:

(a) $(-3)^2$ vs. $-3^2$  
(b) $(-2)^2 - (-1)^3$  
(c) $10^2 - 5^2$

**Solution:**

**(a)**
- With brackets, the exponent $2$ applies to the minus sign too:
  $$(-3)^2 = (-3) \times (-3)$$
  $$(-3)^2 = 9$$
- Without brackets, the exponent $2$ applies **only** to $3$:
  $$-3^2 = -(3 \times 3)$$
  $$-3^2 = -9$$

**(b)** Evaluate each power carefully, then use KCC for subtracting a negative:

$$(-2)^2 - (-1)^3 = 4 - (-1)$$

$$(-2)^2 - (-1)^3 = 4 + 1$$

$$(-2)^2 - (-1)^3 = 5$$

**(c)** Square each number first, then subtract:

$$10^2 - 5^2 = 100 - 25$$

$$10^2 - 5^2 = 75$$

## Worked Example 2: Comparing Combined Roots vs. Separate Roots

Simplify each pair without a calculator and compare the answers:

(a) $\sqrt{100 - 64}$ vs. $\sqrt{100} - \sqrt{64}$  
(b) $\sqrt{64 + 36}$ vs. $\sqrt{64} + \sqrt{36}$

**Solution:**

**(a)**
- When the subtraction is **inside** one root, subtract first:
  $$\sqrt{100 - 64} = \sqrt{36}$$
  $$\sqrt{100 - 64} = 6$$
- When there are **two separate** roots, take each root first, then subtract:
  $$\sqrt{100} - \sqrt{64} = 10 - 8$$
  $$\sqrt{100} - \sqrt{64} = 2$$

**(b)**
- Add inside the single root first:
  $$\sqrt{64 + 36} = \sqrt{100}$$
  $$\sqrt{64 + 36} = 10$$
- Take each separate root first, then add:
  $$\sqrt{64} + \sqrt{36} = 8 + 6$$
  $$\sqrt{64} + \sqrt{36} = 14$$

Notice that $\sqrt{64 + 36} \neq \sqrt{64} + \sqrt{36}$ ($10 \neq 14$) and $\sqrt{100 - 64} \neq \sqrt{100} - \sqrt{64}$ ($6 \neq 2$)!

## Worked Example 3: Negative Signs Inside vs. Outside Roots

Simplify or classify each expression without a calculator:

(a) $-\sqrt{100}$ vs. $\sqrt{-100}$  
(b) $-\sqrt[3]{-8}$  
(c) $\sqrt{25} \times 9$

**Solution:**

**(a)**
- In $-\sqrt{100}$, the minus sign is **outside** the root, so take $\sqrt{100} = 10$ and keep the minus sign:
  $$-\sqrt{100} = -10$$
- In $\sqrt{-100}$, the minus sign is **inside** an even (square) root, so there is no real number that squares to $-100$. Therefore, $\sqrt{-100}$ is **Non-Real**.

**(b)** First evaluate the cube root of $-8$ ($\sqrt[3]{-8} = -2$), then apply the minus sign in front:

$$-\sqrt[3]{-8} = -(-2)$$

$$-\sqrt[3]{-8} = 2$$

**(c)** Notice that $9$ is outside the root! Evaluate $\sqrt{25} = 5$, then multiply by $9$:

$$\sqrt{25} \times 9 = 5 \times 9$$

$$\sqrt{25} \times 9 = 45$$

## Watch Out: Common Mistakes

### Trap 1: Confusing $(-3)^2$ With $-3^2$
- **Incorrect:** Thinking $-3^2 = 9$ (or $(-2)^2 = -4$).
- **Correct:** $(-3)^2 = 9$ because the brackets include the minus sign, whereas $-3^2 = -9$ because the exponent only touches $3$.
- **Why this happens:** Learners read $-3^2$ mentally as "negative three squared" instead of "the negative of three squared". Look for brackets every time!

### Trap 2: Splitting a Root Across Addition or Subtraction
- **Incorrect:** Writing $\sqrt{64 + 36} = 8 + 6 = 14$, or $\sqrt{100 - 64} = 10 - 8 = 2$.
- **Correct:** $\sqrt{64 + 36} = \sqrt{100} = 10$, and $\sqrt{100 - 64} = \sqrt{36} = 6$.
- **Why this happens:** Because $\sqrt{a \times b} = \sqrt{a} \times \sqrt{b}$ works for multiplication, learners mistakenly assume it works for $+$ and $-$. A root sign **holds $+$ and $-$ together**—never split them!

### Trap 3: Confusing $-\sqrt{100}$ With $\sqrt{-100}$
- **Incorrect:** Calling $-\sqrt{100}$ Non-Real, or thinking $\sqrt{-100} = -10$.
- **Correct:** $-\sqrt{100} = -10$ (real negative integer), whereas $\sqrt{-100}$ is **Non-Real**.
- **Why this happens:** Learners look for a minus sign near a square root without checking whether the minus is **inside** or **outside** the root roof.
```

### `gr9_int_002/spec.json`
```json
{
  "node_id": "gr9_int_002",
  "title": "Squares, Cubes, Roots and Bracket-Sign Traps",
  "grade": 9,
  "term": 1,
  "topic": "Integers, Powers and Roots",
  "generator_module": "generators.grade9.squares_cubes_roots_traps",
  "working_mode": "single_answer",
  "mastery_streak_required": 5,
  "streak_reset_policy": "hard_reset",
  "review_reps_required": 2,
  "grading_mode": "symbolic_exact",
  "calculator_policy": "forbidden",
  "difficulty_ladder": {
    "q1_q2_fluency": {
      "tasks": [
        {
          "task_id": "eval_basic_square_cube_or_root",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "base": {"min": 2, "max": 12, "step": 1},
            "cbase": {"min": 2, "max": 5, "step": 1},
            "sq": {"derived": "base * base"},
            "cb": {"derived": "cbase * cbase * cbase"},
            "kind": {"choices": ["square", "cube", "sqrt", "cbrt"]},
            "expr_latex": {"derived": "f'{base}^2' if kind == 'square' else (f'{cbase}^3' if kind == 'cube' else (f'\\\\sqrt{{{sq}}}' if kind == 'sqrt' else f'\\\\sqrt[3]{{{cb}}}'))"},
            "result": {"derived": "sq if kind == 'square' else (cb if kind == 'cube' else (base if kind == 'sqrt' else cbase))"},
            "constraints": []
          },
          "prompt_template": "Evaluate without a calculator: $[[expr_latex]]$",
          "target_answer": "[[result]]",
          "solution_steps_template": [
            "Recall the standard square, cube, or root value.",
            "$[[expr_latex]] = [[result]]$"
          ]
        },
        {
          "task_id": "eval_negative_cube_or_cbrt",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "cbase": {"min": 2, "max": 5, "step": 1},
            "cb": {"derived": "cbase * cbase * cbase"},
            "kind": {"choices": ["neg_cube_brackets", "neg_cbrt", "double_neg_cbrt"]},
            "expr_latex": {"derived": "f'(-{cbase})^3' if kind == 'neg_cube_brackets' else (f'\\\\sqrt[3]{{-{cb}}}' if kind == 'neg_cbrt' else f'-\\\\sqrt[3]{{-{cb}}}')"},
            "result": {"derived": "-cb if kind == 'neg_cube_brackets' else (-cbase if kind == 'neg_cbrt' else cbase)"},
            "constraints": []
          },
          "prompt_template": "Evaluate without a calculator: $[[expr_latex]]$",
          "target_answer": "[[result]]",
          "solution_steps_template": [
            "An odd power or odd root of a negative number stays negative.",
            "$[[expr_latex]] = [[result]]$"
          ]
        }
      ]
    },
    "q3_q4_standard": {
      "tasks": [
        {
          "task_id": "eval_bracket_vs_no_bracket_square",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "base": {"min": 2, "max": 9, "step": 1},
            "has_brackets": {"choices": [true, false]},
            "sq": {"derived": "base * base"},
            "expr_latex": {"derived": "f'(-{base})^2' if has_brackets else f'-{base}^2'"},
            "result": {"derived": "sq if has_brackets else -sq"},
            "constraints": []
          },
          "prompt_template": "Evaluate carefully without a calculator: $[[expr_latex]]$",
          "target_answer": "[[result]]",
          "solution_steps_template": [
            "Check whether the minus sign is inside brackets with the exponent $2$.",
            "$[[expr_latex]] = [[result]]$"
          ]
        },
        {
          "task_id": "eval_power_difference_kcc",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "a": {"min": 2, "max": 6, "step": 1},
            "b": {"min": 1, "max": 4, "step": 1},
            "sq_a": {"derived": "a * a"},
            "cb_b": {"derived": "b * b * b"},
            "result": {"derived": "a * a + b * b * b"},
            "constraints": []
          },
          "prompt_template": "Simplify without a calculator: $(-[[a]])^2 - (-[[b]])^3$",
          "target_answer": "[[result]]",
          "solution_steps_template": [
            "Evaluate each power separately:",
            "$(-[[a]])^2 = [[sq_a]]$",
            "$(-[[b]])^3 = -[[cb_b]]$",
            "Apply KCC to subtract the negative value:",
            "$[[sq_a]] - (-[[cb_b]]) = [[sq_a]] + [[cb_b]]$",
            "$[[sq_a]] + [[cb_b]] = [[result]]$"
          ]
        }
      ]
    },
    "q5_watch_out_trap": {
      "tasks": [
        {
          "task_id": "eval_combined_vs_split_pythagorean_root",
          "ui_input_type": "math_input",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "triple": {"choices": [[3, 4, 5], [6, 8, 10], [5, 12, 13]]},
            "variant": {"choices": ["combined_sub", "split_sub", "combined_add", "split_add"]},
            "a_sq": {"derived": "triple[0] ** 2"},
            "b_sq": {"derived": "triple[1] ** 2"},
            "c_sq": {"derived": "triple[2] ** 2"},
            "expr_latex": {"derived": "f'\\\\sqrt{{{c_sq} - {b_sq}}}' if variant == 'combined_sub' else (f'\\\\sqrt{{{c_sq}}} - \\\\sqrt{{{b_sq}}}' if variant == 'split_sub' else (f'\\\\sqrt{{{b_sq} + {a_sq}}}' if variant == 'combined_add' else f'\\\\sqrt{{{b_sq}}} + \\\\sqrt{{{a_sq}}}'))"},
            "inner_val": {"derived": "a_sq if variant == 'combined_sub' else c_sq"},
            "result": {"derived": "triple[0] if variant == 'combined_sub' else (triple[2] - triple[1] if variant == 'split_sub' else (triple[2] if variant == 'combined_add' else triple[1] + triple[0]))"},
            "constraints": []
          },
          "prompt_template": "Simplify without a calculator: $[[expr_latex]]$",
          "target_answer": "[[result]]",
          "solution_steps_template": [
            "Check whether the addition or subtraction is held inside one root sign or split into two separate roots.",
            "If inside one root, add or subtract first to get $\\sqrt{[[inner_val]]}$, then take the square root.",
            "If in separate roots, evaluate each root first, then add or subtract.",
            "$[[expr_latex]] = [[result]]$"
          ]
        },
        {
          "task_id": "contrast_neg_outside_vs_inside_sqrt",
          "ui_input_type": "single_select_mcq",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "root_val": {"min": 2, "max": 12, "step": 1},
            "sq": {"derived": "root_val * root_val"},
            "pos_type": {"choices": ["outside_minus", "inside_minus"]},
            "expr_latex": {"derived": "f'-\\\\sqrt{{{sq}}}' if pos_type == 'outside_minus' else f'\\\\sqrt{{-{sq}}}'"},
            "expected_choice": {"derived": "f'$-{root_val}$' if pos_type == 'outside_minus' else 'Non-Real'"},
            "choices": ["$[[root_val]]$", "$- [[root_val]]$", "Non-Real", "$0$"],
            "constraints": []
          },
          "prompt_template": "Evaluate or classify $[[expr_latex]]$ without a calculator.",
          "target_answer": "[[expected_choice]]",
          "solution_steps_template": [
            "Check whether the minus sign is outside the square root or inside the square root.",
            "If outside ($-\\sqrt{[[sq]]}$), evaluate $\\sqrt{[[sq]]} = [[root_val]]$ and keep the minus sign in front.",
            "If inside ($\\sqrt{-[[sq]]}$), an even root of a negative number has no real value, so it is Non-Real."
          ]
        }
      ]
    }
  },
  "trap_diagnostics": [
    {
      "trap_id": "ignored_missing_brackets_on_even_power",
      "applies_to_tasks": ["eval_bracket_vs_no_bracket_square"],
      "trigger_condition": "(not has_brackets and submitted_val == sq) or (has_brackets and submitted_val == -sq)",
      "feedback": "Watch the brackets! (-a)^2 means (-a) x (-a) = +a^2, whereas -a^2 has no brackets, so only a is squared while the minus sign stays in front: -(a x a) = -a^2."
    },
    {
      "trap_id": "split_root_across_addition_or_subtraction",
      "applies_to_tasks": ["eval_combined_vs_split_pythagorean_root"],
      "trigger_condition": "(variant == 'combined_sub' and submitted_val == triple[2] - triple[1]) or (variant == 'combined_add' and submitted_val == triple[1] + triple[0])",
      "feedback": "Never split a square root across + or -! A root sign holds addition and subtraction together, so you must simplify inside the root first before taking the square root."
    },
    {
      "trap_id": "confused_minus_inside_and_outside_sqrt",
      "applies_to_tasks": ["contrast_neg_outside_vs_inside_sqrt"],
      "trigger_condition": "(pos_type == 'outside_minus' and submitted_choice == 'Non-Real') or (pos_type == 'inside_minus' and submitted_choice == f'$-{root_val}$')",
      "feedback": "Check where the minus sign sits! -sqrt(a) is a real negative number, whereas sqrt(-a) has a negative inside an even root and is Non-Real."
    }
  ],
  "prerequisite_ids": ["gr9_int_001", "gr9_num_002"],
  "fire_credit_weights": {
    "gr9_int_001": 0.3,
    "gr9_num_002": 0.2
  },
  "is_diagnostic_anchor": true
}
```
