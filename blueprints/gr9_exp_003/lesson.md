# Negative Exponents and Roots of Powers

When an exponent turns negative—or when a power sits inside a square root or cube root—you can still write every final answer cleanly using **positive exponents** only. The secret is understanding reciprocals for negative exponents and exponent division for roots.

## Key Vocabulary (EFAL Key Cards)

- **Reciprocal:** Flipping a fraction upside down (turning numerator and denominator around). For example, the reciprocal of $\frac{2}{3}$ is $\frac{3}{2}$, and the reciprocal of $x^2$ is $\frac{1}{x^2}$.
- **Negative Exponent Law ($a^{-n} = \frac{1}{a^n}$):** A negative exponent shows the **reciprocal**. To make a negative exponent positive, move **only that base** across the fraction line (from top to bottom, or from bottom to top).
- **Root Index ($n$ in $\sqrt[n]{\phantom{x}}$):** The small number in the hook of the root sign ($2$ for a square root $\sqrt{\phantom{x}}$, $3$ for a cube root $\sqrt[3]{\phantom{x}}$).
- **Root of a Power Law ($\sqrt[n]{a^m} = a^{m \div n}$):** To remove a root around an algebraic power, **divide** the exponent $m$ by the root index $n$.

## Core Rules and Step-by-Step Method

### 1. Working With Negative Exponents
1. **Only move bases with negative exponents:** Numbers or variables with a **positive** exponent stay exactly where they are! For example, in $2x^{-3}$, the $2$ has an invisible exponent of $+1$, so $2$ stays on top while $x^{-3}$ moves down:
   $$2x^{-3} = \frac{2}{x^3}$$
2. **Negative exponent in the denominator:** Moving a negative power from the bottom to the top makes its exponent positive:
   $$\frac{1}{a^{-3}} = a^3 \quad \text{and} \quad \frac{-2}{x^{-3}} = -2x^3$$
3. **Negative exponent on a fraction:** Flip the fraction upside down and make the exponent positive:
   $$\left(\frac{a}{b}\right)^{-n} = \left(\frac{b}{a}\right)^n$$
   $$\left(\frac{a}{b}\right)^{-n} = \frac{b^n}{a^n}$$
4. **Simplify using exponent laws first, then flip negative exponents last:** In products or fractions, add or subtract exponents carefully using integer rules, then move any remaining negative powers across the fraction line.

### 2. Simplifying Roots of Powers ($\sqrt[n]{a^m} = a^{m \div n}$)
1. Take the ordinary square root or cube root of any **number coefficient** in front (for example, $\sqrt{36} = 6$).
2. For each letter power inside the root, **divide its exponent by the root index** (divide by $2$ for $\sqrt{\phantom{x}}$, divide by $3$ for $\sqrt[3]{\phantom{x}}$). Never take the square root of the exponent itself!

## Worked Example 1: Negative Exponents and Fractions

Simplify and write all answers with **positive exponents**:

(a) $\left(\frac{2}{3}\right)^{-2}$  
(b) $2a^{-3}b^2 \times 3a^4 b^{-5}$  
(c) $(2x^{-2}y^3)^2$

**Solution:**

**(a)** Flip the fraction and make the exponent positive, then square both numerator and denominator:

$$\left(\frac{2}{3}\right)^{-2} = \left(\frac{3}{2}\right)^2$$

$$\left(\frac{2}{3}\right)^{-2} = \frac{9}{4}$$

**(b)** Multiply $2 \times 3 = 6$ and add exponents on matching bases, then move $b^{-3}$ to the denominator:

$$2a^{-3}b^2 \times 3a^4 b^{-5} = 6a^{-3+4} b^{2-5}$$

$$2a^{-3}b^2 \times 3a^4 b^{-5} = 6a^1 b^{-3}$$

$$2a^{-3}b^2 \times 3a^4 b^{-5} = \frac{6a}{b^3}$$

**(c)** Multiply every exponent inside by $2$ (including $2^1$), then move $x^{-4}$ to the denominator:

$$(2x^{-2}y^3)^2 = 2^2 x^{-4} y^6$$

$$(2x^{-2}y^3)^2 = \frac{4y^6}{x^4}$$

## Worked Example 2: Dividing Expressions With Negative Exponents

Simplify and leave your answer with positive exponents:

$$\frac{24x^{-2}y^3}{6x^2 y^{-1}}$$

**Solution:**

Divide $24 \div 6 = 4$, subtract bottom exponents from top exponents carefully ($-2 - 2 = -4$ and $3 - (-1) = 4$), and move $x^{-4}$ to the bottom:

$$\frac{24x^{-2}y^3}{6x^2 y^{-1}} = 4x^{-2 - 2} y^{3 - (-1)}$$

$$\frac{24x^{-2}y^3}{6x^2 y^{-1}} = 4x^{-4} y^4$$

$$\frac{24x^{-2}y^3}{6x^2 y^{-1}} = \frac{4y^4}{x^4}$$

## Worked Example 3: Simplifying Roots of Algebraic Powers

Simplify (assuming all variables are positive):

(a) $\sqrt{x^{10}}$  
(b) $\sqrt[3]{y^{15}}$  
(c) $\sqrt{36x^2 y^{50}}$

**Solution:**

**(a)** Divide the exponent $10$ by the hidden square-root index $2$:

$$\sqrt{x^{10}} = x^{10 \div 2}$$

$$\sqrt{x^{10}} = x^5$$

**(b)** Divide the exponent $15$ by the cube-root index $3$:

$$\sqrt[3]{y^{15}} = y^{15 \div 3}$$

$$\sqrt[3]{y^{15}} = y^5$$

**(c)** Take $\sqrt{36} = 6$, and divide each exponent by $2$:

$$\sqrt{36x^2 y^{50}} = 6 x^{2 \div 2} y^{50 \div 2}$$

$$\sqrt{36x^2 y^{50}} = 6xy^{25}$$

## Watch Out: Common Mistakes

### Trap 1: Moving a Coefficient Along With a Negative-Exponent Variable
- **Incorrect:** Simplifying $2x^{-3}$ as $\frac{1}{2x^3}$ (or $6a b^{-3}$ as $\frac{1}{6ab^3}$).
- **Correct:** $2x^{-3} = \frac{2}{x^3}$, and $6ab^{-3} = \frac{6a}{b^3}$.
- **Why this happens:** Treating $2x^{-3}$ as $(2x)^{-3}$. Only the base directly carrying the negative exponent moves across the fraction line!

### Trap 2: Taking the Square Root of the Exponent Instead of Dividing by $2$
- **Incorrect:** Simplifying $\sqrt{x^{16}}$ as $x^4$ (because $\sqrt{16} = 4$).
- **Correct:** $\sqrt{x^{16}} = x^{16 \div 2} = x^8$.
- **Why this happens:** Applying the number rule ($\sqrt{16} = 4$) to an exponent! Always **divide** the exponent by the root index ($2$ for square root, $3$ for cube root).
