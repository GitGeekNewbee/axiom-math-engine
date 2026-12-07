# Multiplying and Dividing Algebraic Fractions

Multiplying and dividing algebraic fractions follows the exact same structure as numerical fractions: multiply straight across for multiplication, and invert the divisor (Keep, Change, Flip) for division. The secret to keeping every calculation clean and error-free is to **flip before you factorise** and **factorise before you multiply**, so that every common factor cancels out before the expressions grow large.

## Key Vocabulary (EFAL Key Cards)

- **Dividend:** The first fraction in a division problem (the fraction being divided). It always stays unchanged.
- **Divisor:** The second fraction in a division problem (the fraction immediately after $\div$). You invert this fraction to turn division into multiplication.
- **Reciprocal (Inverted Fraction):** The fraction formed by swapping the numerator and denominator of the divisor (for example, the reciprocal of $\frac{2x + 8}{9x^2}$ is $\frac{9x^2}{2x + 8}$).
- **Diagonal and Vertical Cancellation:** Dividing out identical factors either within the same fraction (vertically) or across a multiplication sign (diagonally) — **never** across a division sign.
- **Sign-Change Rule:** Rewriting a reversed subtraction $(a - x)$ as $-(x - a)$ by pulling out a factor of $-1$ so it matches $(x - a)$ and cancels cleanly.
- **Monic Trinomial:** A three-term quadratic expression of the form $x^2 + bx + c$ where the coefficient in front of $x^2$ is $1$ (for example, $x^2 + 5x + 6$).

## Core Rules and Step-by-Step Method

### 1. Classroom Memory Hook: "Flip Before You Factorise!"
- If the operation is $\div$, **immediately** rewrite it as $\times$ by inverting the **second** fraction (the divisor). Never cancel anything while a $\div$ sign is still present.

### 2. Four-Step CAPS Method for Multiplying and Dividing Fractions
1. **Flip (for division only):** Keep the first fraction, change $\div$ to $\times$, and invert the second fraction.
2. **Factorise completely:** Factorise every numerator and every denominator using Monomial HCF, Sign-Change, Difference of Two Squares, or trinomials of the form $x^2 + bx + c$ (monic trinomials).
3. **Cancel identical factors:** Cancel any matching numerical, variable, or bracket factors vertically (top-to-bottom) or diagonally across the $\times$ sign. Use exponent laws $\frac{x^m}{x^n} = x^{m - n}$ on remaining powers.
4. **Multiply straight across and check:** Multiply the remaining numerator factors together and the remaining denominator factors together, checking that no common factor remains.

## Worked Example 1: Multiplication With Monomial HCF and Common Binomials

Simplify completely (where $x \neq 0, -3$):

$$\frac{2x + 6}{5x} \times \frac{10x^2}{x + 3}$$

**Solution:**

1. Factorise $2x + 6$ by extracting $\text{HCF} = 2$:

$$\frac{2x + 6}{5x} \times \frac{10x^2}{x + 3} = \frac{2(x + 3)}{5x} \times \frac{10x^2}{x + 3}$$

2. Cancel the identical binomial $(x + 3)$ diagonally, and cancel $5x$ into $10x^2$ (using $\frac{10}{5} = 2$ and $\frac{x^2}{x} = x$):

$$\frac{2(x + 3)}{5x} \times \frac{10x^2}{x + 3} = 2 \times 2x$$

$$2 \times 2x = 4x$$

Final answer: $4x$ (where $x \neq 0, -3$).

**Twin Practice Check:** Simplify $\frac{3a - 12}{4a} \times \frac{8a^2}{a - 4}$ ($a \neq 0, 4$). *(Factored step: $\frac{3(a - 4)}{4a} \times \frac{8a^2}{a - 4}$; final answer: $6a$.)*

## Worked Example 2: Division Combining Difference of Two Squares and Monomial HCF

Simplify completely (where $x \neq 0, -4$):

$$\frac{x^2 - 16}{3x} \div \frac{2x + 8}{9x^2}$$

**Solution:**

1. **Flip before you factorise:** Keep the first fraction, change $\div$ to $\times$, and invert the divisor:

$$\frac{x^2 - 16}{3x} \div \frac{2x + 8}{9x^2} = \frac{x^2 - 16}{3x} \times \frac{9x^2}{2x + 8}$$

2. Factorise $x^2 - 16$ using Difference of Two Squares and extract $\text{HCF} = 2$ from $2x + 8$:

$$= \frac{(x + 4)(x - 4)}{3x} \times \frac{9x^2}{2(x + 4)}$$

3. Cancel $(x + 4)$ diagonally and simplify $\frac{9x^2}{3x} = 3x$, then multiply the remaining factors:

$$\frac{(x + 4)(x - 4)}{3x} \times \frac{9x^2}{2(x + 4)} = \frac{3x(x - 4)}{2}$$

Final answer: $\frac{3x(x - 4)}{2}$ (where $x \neq 0, -4$).

**Twin Practice Check:** Simplify $\frac{y^2 - 25}{4y} \div \frac{3y - 15}{8y^2}$ ($y \neq 0, 5$). *(Inverted and factored: $\frac{(y + 5)(y - 5)}{4y} \times \frac{8y^2}{3(y - 5)}$; final answer: $\frac{2y(y + 5)}{3}$.)*

## Worked Example 3: Multiplication With Trinomials ($x^2 + bx + c$) and a Sign-Change Reversal

Simplify completely (where $x \neq 4, -2$):

$$\frac{x^2 + 5x + 6}{4 - x} \times \frac{x - 4}{x + 2}$$

**Solution:**

1. Factorise the trinomial $x^2 + 5x + 6 = (x + 3)(x + 2)$:

$$= \frac{(x + 3)(x + 2)}{4 - x} \times \frac{x - 4}{x + 2}$$

2. Apply the sign-change rule $4 - x = -(x - 4)$ so the diagonal factors match:

$$= \frac{(x + 3)(x + 2)}{-(x - 4)} \times \frac{x - 4}{x + 2}$$

3. Cancel $(x + 2)$ and $(x - 4)$ diagonally, keeping the factor of $-1$ in the denominator:

$$\frac{(x + 3)(x + 2)}{-(x - 4)} \times \frac{x - 4}{x + 2} = -(x + 3)$$

$$-(x + 3) = -x - 3$$

Final answer: $-x - 3$ (where $x \neq 4, -2$).

**Twin Practice Check:** Simplify $\frac{x^2 - 7x + 10}{3 - x} \times \frac{x - 3}{x - 5}$ ($x \neq 3, 5$). *(Sign-change step: $\frac{(x - 5)(x - 2)}{-(x - 3)} \times \frac{x - 3}{x - 5}$; final answer: $-x + 2$.)*

## Worked Example 4: Division Combining HCF-First Trinomial, Difference of Two Squares and Exponent Laws

Simplify completely (where $x \neq 0, \pm 3, -2$):

$$\frac{2x^2 + 10x + 12}{x^2 - 9} \div \frac{4x^2 + 8x}{x^4 - 3x^3}$$

**Solution:**

1. Invert the divisor immediately:

$$= \frac{2x^2 + 10x + 12}{x^2 - 9} \times \frac{x^4 - 3x^3}{4x^2 + 8x}$$

2. Extract all HCFs ($2$, $x^3$, and $4x$) and factorise the inner trinomial and Difference of Two Squares:

$$= \frac{2(x + 3)(x + 2)}{(x + 3)(x - 3)} \times \frac{x^3(x - 3)}{4x(x + 2)}$$

3. Cancel $(x + 3)$, $(x + 2)$, and $(x - 3)$, reduce $\frac{2}{4}$ to $\frac{1}{2}$, and apply the quotient law to simplify $\frac{x^3}{x} = x^2$:

$$\frac{2(x + 3)(x + 2)}{(x + 3)(x - 3)} \times \frac{x^3(x - 3)}{4x(x + 2)} = \frac{x^2}{2}$$

Final answer: $\frac{x^2}{2}$ (where $x \neq 0, \pm 3, -2$).

**Twin Practice Check:** Simplify $\frac{3x^2 - 3x - 18}{x^2 - 4} \div \frac{9x^2 - 27x}{x^4 - 2x^3}$ ($x \neq 0, \pm 2, 3$). *(Inverted and factored: $\frac{3(x - 3)(x + 2)}{(x + 2)(x - 2)} \times \frac{x^3(x - 2)}{9x(x - 3)}$; final answer: $\frac{x^2}{3}$.)*

## Watch Out: Common Mistakes

### Trap 1: Inverting the Dividend Instead of the Divisor
- **Incorrect:** Rewriting $\frac{x^2 - 16}{3x} \div \frac{2x + 8}{9x^2}$ as $\frac{3x}{x^2 - 16} \times \frac{2x + 8}{9x^2}$, which flips the entire final answer upside down.
- **Correct:** Keep the **first** fraction untouched and invert only the **second** fraction: $\frac{x^2 - 16}{3x} \times \frac{9x^2}{2x + 8}$.
- **Why this happens:** Rushing the Keep, Change, Flip step and inverting whichever fraction looks simpler.

### Trap 2: Cancelling Factors Before Inverting a Division Problem
- **Incorrect:** Cancelling diagonally across a $\div$ sign before switching to $\times$.
- **Correct:** Always write the inverted multiplication line first; only cancel once a $\times$ sign connects the fractions.
- **Why this happens:** Treating $\div$ like $\times$ by visual habit. Diagonal cancellation only works when the fractions are being multiplied.

### Trap 3: Dropping the Negative Sign on a Sign-Change Reversal
- **Incorrect:** Cancelling $(x - 4)$ with $(4 - x)$ in $\frac{(x + 3)(x + 2)}{4 - x} \times \frac{x - 4}{x + 2}$ and writing $x + 3$.
- **Correct:** Replace $4 - x$ with $-(x - 4)$ first so the $-1$ stays visible and produces $-(x + 3) = -x - 3$.
- **Why this happens:** Crossing out opposite binomials too fast without writing out the extracted $-1$.

### Trap 4: Adding Exponents Instead of Subtracting When Cancelling Powers
- **Incorrect:** Simplifying $\frac{x^3}{x}$ as $x^4$ instead of $x^2$.
- **Correct:** When one power is in the numerator and the other is in the denominator, subtract exponents ($3 - 1$) to get $\frac{x^3}{x^1} = x^2$.
- **Why this happens:** Confusing the multiplication law ($x^3 \times x^1 = x^4$) with the division law ($\frac{x^3}{x^1} = x^2$).
