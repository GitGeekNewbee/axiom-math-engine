# Difference of Two Squares (`DOTS`)

In Wave 3C you saw that multiplying "Twins With a Mood"—$(a + b)(a - b)$—cancels the middle terms and leaves $a^2 - b^2$. **Difference of Two Squares** (`DOTS`) runs that pattern in reverse: given a subtraction of two perfect squares, you factorise straight back into $(a + b)(a - b)$. Work each step on pen and paper, and **always check for an HCF first**!

## Key Vocabulary (EFAL Key Cards)

- **Difference of Two Squares (`DOTS`):** The factorisation identity $a^2 - b^2 = (a + b)(a - b)$, applicable only to a **two-term subtraction** of perfect squares.
- **Perfect Square Term:** A term whose numerical coefficient is a perfect square ($1; 4; 9; 16; 25; 36; 49; 64; 81; 100; 121; 144$) and whose variable exponents are **even** (since $\sqrt{x^{2k}} = x^k$).
- **Sum of Two Squares (`SOTS`):** An addition of two squares such as $y^2 + 36$ or $x^2 + 4$. A sum of two squares **cannot** be factorised over the real numbers!
- **Repeated `DOTS`:** Factorising a $4^{\text{th}}$-power difference like $x^4 - 16$ twice: first into $(x^2 + 4)(x^2 - 4)$, and then factorising the remaining difference $(x^2 - 4)$ into $(x + 2)(x - 2)$.

## Core Rules and Step-by-Step Method

### 1. The Three-Point `DOTS` Test
Before applying `DOTS`, check all three conditions:
1. Must have **two terms**.
2. The terms must be separated by a **minus sign**.
3. **Both** terms must be **perfect squares** (take the **square root** of the number, and **divide** the variable exponent by $2$).

### 2. Mandatory Factorisation Sequence
1. **First look for an HCF!** (If the leading term is negative, take out a negative HCF too.)
2. Apply $a^2 - b^2 = (a + b)(a - b)$ to the binomial inside the bracket.
3. **Check every resulting bracket:** Can any bracket be factorised again? Keep any **sum** of squares $(x^2 + c)$ untouched, and factorise any remaining **difference** of squares $(x^2 - c)$ completely!

## Worked Example 1: Pure Difference of Two Squares

Factorise completely:

(a) $x^2 - 16$  
(b) $49m^2 - 64n^2$

**Solution:**

**(a)** Both terms are perfect squares ($\sqrt{x^2} = x$ and $\sqrt{16} = 4$) separated by a minus:

$$x^2 - 16 = (x + 4)(x - 4)$$

**(b)** Take the square root of each coefficient ($\sqrt{49} = 7$ and $\sqrt{64} = 8$):

$$49m^2 - 64n^2 = (7m + 8n)(7m - 8n)$$

**Twin Practice Check:** Factorise $81a^2 - 121b^2$. *(Final answer: $(9a + 11b)(9a - 11b)$.)*

## Worked Example 2: Mandatory HCF First Before `DOTS`

Factorise completely:

(a) $3x^2 - 27$  
(b) $32a^3 - 50ab^6$

**Solution:**

**(a)** Neither $3$ nor $27$ is a perfect square—extract $\text{HCF} = 3$ first!

$$3x^2 - 27 = 3(x^2 - 9)$$

$$3x^2 - 27 = 3(x + 3)(x - 3)$$

**(b)** Extract $\text{HCF} = 2a$ first, then take square roots ($\sqrt{16a^2} = 4a$ and $\sqrt{25b^6} = 5b^3$):

$$32a^3 - 50ab^6 = 2a(16a^2 - 25b^6)$$

$$32a^3 - 50ab^6 = 2a(4a + 5b^3)(4a - 5b^3)$$

**Twin Practice Check:** Factorise $2x^2 - 50$. *(Step 1: $2(x^2 - 25)$, final answer: $2(x + 5)(x - 5)$.)*

## Worked Example 3: Repeated `DOTS`

Factorise completely: $x^4 - 16$

**Solution:**

First take $\sqrt{x^4} = x^2$ and $\sqrt{16} = 4$:

$$x^4 - 16 = (x^2 + 4)(x^2 - 4)$$

Now check both brackets: $(x^2 + 4)$ is a sum of squares (cannot factorise further), whereas $(x^2 - 4)$ is another `DOTS`!

$$x^4 - 16 = (x^2 + 4)(x + 2)(x - 2)$$

**Twin Practice Check:** Factorise $-2x^4 + 32$. *(Step 1: $-2(x^4 - 16)$, step 2: $-2(x^2 + 4)(x^2 - 4)$, final answer: $-2(x^2 + 4)(x + 2)(x - 2)$.)*

## Worked Example 4: Recognising a Sum of Two Squares (`SOTS`)

Determine whether $y^2 + 36$ can be factorised over the real numbers.

**Solution:**

- Is there an HCF other than $1$? **No.**
- Are the two squares separated by a minus sign? **No**, there is a $+$ sign between them.
- Therefore, $y^2 + 36$ is a **sum of two squares** and **cannot be factorised** over the real numbers (it remains $y^2 + 36$).

## Watch Out: Common Mistakes

### Trap 1: Attempting to Factorise a Sum of Two Squares ($x^2 + 9$)
- **Incorrect:** Factorising $x^2 + 9$ as $(x + 3)(x + 3)$ or $(x + 3)(x - 3)$.
- **Correct:** $x^2 + 9$ is **not factorisable** over the real numbers! Check by expanding: $(x + 3)(x + 3) = x^2 + 6x + 9 \neq x^2 + 9$.
- **Why this happens:** Ignoring the second `DOTS` test (the terms must be separated by a **minus**).

### Trap 2: Halving Coefficients Instead of Taking Square Roots
- **Incorrect:** Factorising $9x^2 - 16$ as $(4{,}5x + 8)(4{,}5x - 8)$.
- **Correct:** Take the **square root** of the numbers ($\sqrt{9} = 3$, $\sqrt{16} = 4$): $(3x + 4)(3x - 4)$.
- **Why this happens:** Mixing up the exponent rule (divide exponents by $2$) with the coefficient rule (take the square root of the number!).

### Trap 3: Forgetting to Extract the HCF First
- **Incorrect:** Stopping at $(4x + 8)(4x - 8)$ for $16x^2 - 64$ instead of extracting $16$ first.
- **Correct:** $16x^2 - 64 = 16(x^2 - 4) = 16(x + 2)(x - 2)$.
- **Why this happens:** Skipping the golden rule: **always look for the HCF first!**
