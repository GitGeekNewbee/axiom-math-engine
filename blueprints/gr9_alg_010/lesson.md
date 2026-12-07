# Simplifying Algebraic Fractions by Factorisation

An algebraic fraction is a quotient of two algebraic expressions, such as $\frac{x^2 + 5x + 6}{x^2 - 4}$. Just as you simplify a numerical fraction by dividing out a common **factor**:

$$\frac{6}{9} = \frac{2 \times 3}{3 \times 3}$$

$$\frac{2 \times 3}{3 \times 3} = \frac{2}{3}$$

you simplify algebraic fractions by factorising the numerator and denominator completely and cancelling **identical factors**. Remember the golden classroom rule: **never cancel terms separated by $+$ or $-$ — only cancel identical factors**.

## Key Vocabulary (EFAL Key Cards)

- **Algebraic Fraction:** A fraction whose numerator, denominator, or both contain algebraic expressions with variables.
- **Factor vs. Term:** Terms are joined by $+$ or $-$ signs (for example, $x^2$ and $-9$ in $x^2 - 9$). Factors are multiplied together (for example, $(x + 3)$ and $(x - 3)$ in $(x + 3)(x - 3)$).
- **Cancelling Identical Factors:** Dividing both the numerator and the denominator by the same non-zero factor to leave $1$ in its place.
- **Denominator Restriction (Excluded Value):** Any value of the variable that makes the original denominator equal to $0$. Because division by $0$ is undefined, we exclude those values (for example, $x \neq 3$).
- **Sign-Change Factor:** Rewriting a reversed subtraction $(a - x)$ as $-(x - a)$ so that it matches $(x - a)$ and can cancel cleanly.
- **Monic Trinomial:** A three-term quadratic expression of the form $x^2 + bx + c$ where the coefficient in front of $x^2$ is $1$ (for example, $x^2 + 5x + 6$).

## Core Rules and Step-by-Step Method

### 1. The Golden Rule of Algebraic Fractions
- **More than one term? Factorise!** A fraction bar acts like invisible brackets holding the entire numerator together and the entire denominator together.
- You may **only** cancel identical factors in a product $\frac{(\;\;)\times(\;\;)}{(\;\;)\times(\;\;)}$. You may **never** cancel individual terms across $+$ or $-$ signs.

### 2. Four-Step CAPS Simplification Method
1. **State the denominator restriction(s):** Set the original denominator equal to $0$ to find which value(s) of the variable make the fraction undefined.
2. **Extract any HCF first** from the numerator and from the denominator (including $-1$ when a reversed binomial like $3 - x$ appears).
3. **Factorise completely** using Grade 9 methods: Monomial HCF, Sign-Change, Difference of Two Squares, or Monic Quadratic Trinomials.
4. **Cancel identical factors** (both numerical HCFs and identical brackets) and write the remaining simplified fraction clearly.

## Worked Example 1: Monomial HCF Over a Monomial Denominator

Simplify completely and state the restriction on $x$:

$$\frac{3x^2 - 6x}{3x}$$

**Solution:**

1. The denominator $3x$ equals $0$ when $x = 0$, so the restriction is $x \neq 0$.
2. Because the numerator has two terms separated by $-$, extract $\text{HCF} = 3x$ first:

$$\frac{3x^2 - 6x}{3x} = \frac{3x(x - 2)}{3x}$$

3. Cancel the identical factor $3x$ from the numerator and denominator:

$$\frac{3x(x - 2)}{3x} = x - 2$$

Final answer: $x - 2$, where $x \neq 0$.

**Twin Practice Check:** Simplify $\frac{4a^2 + 12a}{4a}$ ($a \neq 0$). *(Factored form: $\frac{4a(a + 3)}{4a}$; final answer: $a + 3$.)*

## Worked Example 2: Difference of Two Squares Over a Sign-Change Binomial

Simplify completely and state the restriction on $x$:

$$\frac{x^2 - 9}{3 - x}$$

**Solution:**

1. Set the denominator equal to $0$: $3 - x = 0$ gives $x = 3$, so the restriction is $x \neq 3$.
2. Factorise the numerator using Difference of Two Squares:

$$\frac{x^2 - 9}{3 - x} = \frac{(x + 3)(x - 3)}{3 - x}$$

3. Notice that $3 - x$ is the reverse of $x - 3$. Apply the sign-change rule $3 - x = -(x - 3)$:

$$\frac{(x + 3)(x - 3)}{3 - x} = \frac{(x + 3)(x - 3)}{-(x - 3)}$$

4. Cancel the identical factor $(x - 3)$ and keep the negative sign:

$$\frac{(x + 3)(x - 3)}{-(x - 3)} = -(x + 3)$$

$$-(x + 3) = -x - 3$$

Final answer: $-x - 3$ (or $-(x + 3)$), where $x \neq 3$.

**Twin Practice Check:** Simplify $\frac{y^2 - 16}{4 - y}$ ($y \neq 4$). *(Sign-change step: $\frac{(y + 4)(y - 4)}{-(y - 4)}$; final answer: $-y - 4$.)*

## Worked Example 3: Monic Quadratic Trinomial Over Difference of Two Squares

Simplify completely and state the restrictions on $x$:

$$\frac{x^2 + 5x + 6}{x^2 - 4}$$

**Solution:**

1. Factorise the monic trinomial in the numerator ($+3$ and $+2$ multiply to $6$ and add to $5$) and factorise the denominator using Difference of Two Squares:

$$\frac{x^2 + 5x + 6}{x^2 - 4} = \frac{(x + 3)(x + 2)}{(x + 2)(x - 2)}$$

2. The denominator equals $0$ when $x + 2 = 0$ or $x - 2 = 0$, so the restrictions are $x \neq -2$ and $x \neq 2$ (written concisely as $x \neq \pm 2$).
3. Cancel the identical factor $(x + 2)$:

$$\frac{(x + 3)(x + 2)}{(x + 2)(x - 2)} = \frac{x + 3}{x - 2}$$

Final answer: $\frac{x + 3}{x - 2}$, where $x \neq \pm 2$.

*(Stop here! Do **not** cancel $x$ with $x$ in $\frac{x + 3}{x - 2}$ — those are terms joined by $+$ and $-$, not factors!)*

**Twin Practice Check:** Simplify $\frac{x^2 - 2x - 15}{x^2 - 9}$ ($x \neq \pm 3$). *(Factored form: $\frac{(x - 5)(x + 3)}{(x + 3)(x - 3)}$; final answer: $\frac{x - 5}{x - 3}$.)*

## Worked Example 4: HCF-First Trinomial Over HCF-First Difference of Two Squares

Simplify completely and state the restrictions on $x$:

$$\frac{2x^2 - 2x - 12}{4x^2 - 36}$$

**Solution:**

1. Always extract the numerical HCF from both the numerator ($\text{HCF} = 2$) and the denominator ($\text{HCF} = 4$) first:

$$\frac{2x^2 - 2x - 12}{4x^2 - 36} = \frac{2(x^2 - x - 6)}{4(x^2 - 9)}$$

2. Factorise the inner monic trinomial and Difference of Two Squares completely:

$$\frac{2(x^2 - x - 6)}{4(x^2 - 9)} = \frac{2(x - 3)(x + 2)}{4(x + 3)(x - 3)}$$

3. The denominator equals $0$ when $x = -3$ or $x = 3$, so $x \neq \pm 3$.
4. Cancel the identical factor $(x - 3)$ **and** reduce the numerical HCF $\frac{2}{4} = \frac{1}{2}$:

$$\frac{2(x - 3)(x + 2)}{4(x + 3)(x - 3)} = \frac{x + 2}{2(x + 3)}$$

Final answer: $\frac{x + 2}{2(x + 3)}$, where $x \neq \pm 3$.

**Twin Practice Check:** Simplify $\frac{3x^2 + 3x - 18}{6x^2 - 24}$ ($x \neq \pm 2$). *(Factored form: $\frac{3(x + 3)(x - 2)}{6(x + 2)(x - 2)}$; final answer: $\frac{x + 3}{2(x + 2)}$.)*

## Watch Out: Common Mistakes

### Trap 1: Cancelling Terms Across $+$ or $-$ Signs
- **Incorrect:** Cancelling $x^2$ with $x^2$ in $\frac{x^2 + 5x + 6}{x^2 - 4}$ to get $\frac{5x + 6}{-4}$, or cancelling $x$ with $x$ in $\frac{x + 3}{x - 2}$ to get $\frac{3}{-2}$.
- **Correct:** Factorise into products first: $\frac{(x + 3)(x + 2)}{(x + 2)(x - 2)} = \frac{x + 3}{x - 2}$, and stop once no identical whole factors remain.
- **Why this happens:** Treating terms joined by addition or subtraction as if they were multiplied. Test with a number like $x = 5$: $\frac{5 + 3}{5 - 2} = \frac{8}{3}$, which is completely different from $\frac{3}{-2}$!

### Trap 2: Forgetting the Negative Sign on a Sign-Change Cancellation
- **Incorrect:** Cancelling $(x - 3)$ with $(3 - x)$ in $\frac{(x + 3)(x - 3)}{3 - x}$ and writing $x + 3$.
- **Correct:** Rewrite $3 - x = -(x - 3)$ first so the factor $-1$ stays visible, giving $\frac{(x + 3)(x - 3)}{-(x - 3)} = -(x + 3)$, which expands to $-x - 3$.
- **Why this happens:** Assuming subtraction is commutative. Remember that $3 - x$ is the **opposite** of $x - 3$, so their ratio is $-1$, not $+1$.

### Trap 3: Flipping the Sign on a Denominator Restriction
- **Incorrect:** Saying $\frac{x + 2}{x - 5}$ is undefined at $x = -5$.
- **Correct:** Solve $x - 5 = 0$ to find $x = 5$ (so the restriction is $x \neq 5$).
- **Why this happens:** Reading the $-5$ directly instead of asking which value of $x$ makes the denominator equal to $0$.

### Trap 4: Leaving a Common Numerical HCF Uncancelled
- **Incorrect:** Stopping at $\frac{2(x + 2)}{4(x + 3)}$ after cancelling $(x - 3)$.
- **Correct:** Also simplify the leading numerical factors $\frac{2}{4} = \frac{1}{2}$ to obtain $\frac{x + 2}{2(x + 3)}$.
- **Why this happens:** Focusing only on the brackets and overlooking the coefficients standing outside them.
