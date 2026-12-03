# Dividing Polynomials by Monomials and Mixed Simplification

When a polynomial in the numerator is divided by a **single-term monomial** in the denominator, you can split the fraction so that **every** term on top is divided by that denominator. Remembering the "Butterfly Split", keeping $1$ when identical terms cancel, and never cancelling illegally across $+$ or $-$ signs will keep your simplifications exact.

## Key Vocabulary (EFAL Key Cards)

- **Monomial Denominator:** A single term at the bottom of an algebraic fraction (such as $2x^2$ or $3ab^3$), with no $+$ or $-$ signs separating terms.
- **Butterfly Split (Term-by-Term Division):** Splitting $\frac{A + B - C}{D}$ into separate fractions $\frac{A}{D} + \frac{B}{D} - \frac{C}{D}$ so that every term in the numerator is divided by the monomial $D$.
- **Self-Cancellation Rule ($\frac{M}{M} = 1$):** Any non-zero term divided by itself equals **$1$** (never $0$, and never the leftover letters!).
- **Illegal Cancellation Trap:** Cancelling the denominator into **only one** term of a sum (for example, cancelling $2x$ into $4x^2$ in $\frac{4x^2 + 2x}{2x}$ while leaving $+2x$ untouched).

## Core Rules and Step-by-Step Method

### 1. Dividing a Polynomial by a Monomial
1. **Check the denominator first:** Make sure the denominator is a **single monomial** ($1$ term). If the denominator has two or more terms separated by $+$ or $-$ (such as $x^2 - 2x$), you **cannot** split the denominator—that requires factorisation!
2. **Split every numerator term over the denominator:**
   $$\frac{A + B - C}{D} = \frac{A}{D} + \frac{B}{D} - \frac{C}{D}$$
3. **Simplify each fraction separately:**
   - Divide signs and coefficients.
   - Apply the Quotient Law of Exponents ($\frac{a^m}{a^n} = a^{m-n}$), keeping positive exponents in the numerator or denominator where the larger power sits.
   - Remember that $\frac{-3ab^3}{3ab^3} = -1$.

### 2. Mixed Simplification (Division + Distribution)
1. Split and simplify the algebraic fraction first (BODMAS).
2. Expand any remaining brackets (watching minus signs in front of brackets!).
3. Collect like terms in descending powers of the variable.

## Worked Example 1: Butterfly Split With Positive and Denominator Leftovers

Simplify $\frac{8x^3 - 12x^2 - 4}{2x^2}$ ($x \neq 0$).

**Solution:**

Split all three numerator terms over $2x^2$:

$$\frac{8x^3 - 12x^2 - 4}{2x^2} = \frac{8x^3}{2x^2} - \frac{12x^2}{2x^2} - \frac{4}{2x^2}$$

Simplify each fraction (notice $x^2$ stays in the denominator of the third term):

$$\frac{8x^3 - 12x^2 - 4}{2x^2} = 4x - 6 - \frac{2}{x^2}$$

**Twin Practice Check:** Simplify $\frac{12x^5 - 9x^3 + 3x^2}{3x^2}$. *(Faded intermediate step: $\frac{12x^5}{3x^2} - \frac{9x^3}{3x^2} + \frac{3x^2}{3x^2}$, final answer: $4x^3 - 3x + 1$.)*

## Worked Example 2: Multi-Variable Monomial Division and Self-Cancellation

Simplify $\frac{9a^3 b^5 + 24a^2 b^8 - 3ab^3}{3ab^3}$ ($a \neq 0, b \neq 0$).

**Solution:**

Split all three terms over $3ab^3$:

$$\frac{9a^3 b^5 + 24a^2 b^8 - 3ab^3}{3ab^3} = \frac{9a^3 b^5}{3ab^3} + \frac{24a^2 b^8}{3ab^3} - \frac{3ab^3}{3ab^3}$$

Simplify each term—note carefully that $\frac{-3ab^3}{3ab^3} = -1$:

$$\frac{9a^3 b^5 + 24a^2 b^8 - 3ab^3}{3ab^3} = 3a^2 b^2 + 8ab^5 - 1$$

**Twin Practice Check:** Simplify $\frac{10a^4 b^3 - 15a^2 b^6 + 5ab^2}{5ab^2}$. *(Faded intermediate step: $\frac{10a^4 b^3}{5ab^2} - \frac{15a^2 b^6}{5ab^2} + \frac{5ab^2}{5ab^2}$, final answer: $2a^3 b - 3ab^4 + 1$.)*

## Worked Example 3: Mixed Simplification (Division Plus Bracket Distribution)

Simplify $\frac{6x^3 - 9x^2}{3x} - 2(x^2 - 3x)$ ($x \neq 0$).

**Solution:**

Split the fraction and distribute $-2$ in the same pass:

$$\frac{6x^3 - 9x^2}{3x} - 2(x^2 - 3x) = \frac{6x^3}{3x} - \frac{9x^2}{3x} - 2x^2 + 6x$$

$$\frac{6x^3 - 9x^2}{3x} - 2(x^2 - 3x) = 2x^2 - 3x - 2x^2 + 6x$$

Collect like terms ($2x^2 - 2x^2 = 0$):

$$\frac{6x^3 - 9x^2}{3x} - 2(x^2 - 3x) = 3x$$

**Twin Practice Check:** Simplify $\frac{8x^3 + 4x^2}{2x} - 3(x^2 - x)$. *(Faded intermediate step: $4x^2 + 2x - 3x^2 + 3x$, final answer: $x^2 + 5x$.)*

## Watch Out: Common Mistakes

### Trap 1: Illegal Cancellation Into Only One Term ($\frac{4x^2 + 2x}{2x} = 2x + 2x$)
- **Incorrect:** Cancelling $2x$ only into $4x^2$ to write $2x + 2x = 4x$, or cancelling $2x$ with $+2x$ to leave $4x^2$.
- **Correct:** Divide **both** terms by $2x$: $\frac{4x^2}{2x} + \frac{2x}{2x} = 2x + 1$.
- **Why this happens:** A fraction bar groups the entire numerator together, so the denominator must divide **every** term on top!

### Trap 2: Turning a Self-Cancelling Term Into $0$ Instead of $1$
- **Incorrect:** Simplifying $\frac{9a^3 b^5 - 3ab^3}{3ab^3}$ as $3a^2 b^2$ (dropping the $-1$).
- **Correct:** $\frac{-3ab^3}{3ab^3} = -1$, so the answer is $3a^2 b^2 - 1$.
- **Why this happens:** Crossing out identical terms makes them look like they "disappear", when in division any non-zero term divided by itself equals **$1$**.
