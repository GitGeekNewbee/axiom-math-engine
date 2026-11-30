# Solving Exponential Equations

In an **exponential equation**, the unknown variable $x$ sits up in the **exponent** (such as $2^x = 32$ or $4^{x+1} = 32$). Because $x$ is in the exponent, we cannot divide by $2$ to solve it—instead, we prime factorise until both sides share the **exact same base**, and then equate the exponents.

## Key Vocabulary (EFAL Key Cards)

- **Exponential Equation:** An equation where the unknown variable appears in the exponent (power).
- **Equal Base, Equal Exponent Rule:** If $a^x = a^n$ (with $a > 0$ and $a \neq 1$), then **$x = n$**. Once the bases on both sides are identical, their exponents must be equal.
- **Coefficient:** A number multiplying a power in front (such as $2$ in $2 \cdot 3^x = 162$). You must divide both sides by the coefficient **before** rewriting the base.
- **Negative Exponent Flip:** Rewriting a unit fraction like $\frac{1}{125} = \frac{1}{5^3}$ as $5^{-3}$ so that both sides share the same base $5$ in the numerator.

## Core Rules and Step-by-Step Method

Follow these steps in order to solve any Grade 9 exponential equation:

1. **Isolate the exponential term (if there is a coefficient or added constant):**
   - For $2 \cdot 3^x = 162$, **divide both sides by $2$ first** ($3^x = 81$). Never multiply $2 \times 3$ to get $6^x$!
2. **Prime factorise any composite numbers (using the Ladder Method):**
   - Rewrite numbers like $32 = 2^5$, $27 = 3^3$, or $4 = 2^2$.
   - If the equation has a decimal like $0{,}001$, write it as a fraction first ($\frac{1}{1\ 000} = \frac{1}{10^3} = 10^{-3}$).
   - If the right-hand side is $1$, rewrite it as the left base to the power $0$ ($a^0 = 1$).
3. **Rewrite fractions using negative exponents** ($\frac{1}{a^k} = a^{-k}$) and **multiply exponents** if you changed both bases ($(a^k)^{x+c} = a^{kx+kc}$).
4. **Equal base, Equal exponent:** Drop the matching bases and set the exponents equal to each other.
5. **Solve the resulting linear equation** for $x$.

## Worked Example 1: Basic and Expression-in-Exponent Equations

Solve for $x$ step by step:

(a) $2^x = 32$  
(b) $3^{x - 1} = 27$  
(c) $6^{x - 3} = 1$

**Solution:**

**(a)** Prime factorise $32 = 2^5$:

$$2^x = 2^5$$

$$x = 5$$

**(b)** Prime factorise $27 = 3^3$, then equate exponents:

$$3^{x - 1} = 3^3$$

$$x - 1 = 3$$

$$x = 4$$

**(c)** Write $1$ as $6^0$ so both sides have base $6$:

$$6^{x - 3} = 6^0$$

$$x - 3 = 0$$

$$x = 3$$

## Worked Example 2: Fractions, Decimals and Coefficients

Solve for $x$ step by step:

(a) $5^x = \frac{1}{125}$  
(b) $10^x = 0{,}001$  
(c) $2 \cdot 3^x = 162$

**Solution:**

**(a)** Rewrite $125 = 5^3$, then apply the negative exponent law:

$$5^x = \frac{1}{5^3}$$

$$5^x = 5^{-3}$$

$$x = -3$$

**(b)** Convert the decimal $0{,}001$ into a fraction $\frac{1}{1\ 000}$:

$$10^x = \frac{1}{1\ 000}$$

$$10^x = \frac{1}{10^3}$$

$$10^x = 10^{-3}$$

$$x = -3$$

**(c)** Divide both sides by the coefficient $2$ **first**, then prime factorise $81 = 3^4$:

$$\frac{2 \cdot 3^x}{2} = \frac{162}{2}$$

$$3^x = 81$$

$$3^x = 3^4$$

$$x = 4$$

## Worked Example 3: Changing Both Bases

Solve for $x$ step by step:

$$4^{x + 1} = 32$$

**Solution:**

Notice that $32$ is not a clean power of $4$, so rewrite **both** $4 = 2^2$ and $32 = 2^5$ using base $2$:

$$(2^2)^{x + 1} = 2^5$$

$$2^{2x + 2} = 2^5$$

Now drop the equal bases and equate exponents:

$$2x + 2 = 5$$

$$2x = 3$$

$$x = \frac{3}{2}$$

## Watch Out: Common Mistakes

### Trap 1: Multiplying the Coefficient Into the Base ($2 \cdot 3^x = 6^x$)
- **Incorrect:** Simplifying $2 \cdot 3^x = 162$ as $6^x = 162$.
- **Correct:** Divide both sides by $2$ first to isolate $3^x$: $3^x = \frac{162}{2} = 81$, so $3^x = 3^4$ and $x = 4$.
- **Why this happens:** Ignoring BODMAS: exponents come before multiplication, so $2$ cannot multiply $3$ while $3$ has an exponent $x$!

### Trap 2: Forgetting the Negative Sign When Rewriting a Fraction
- **Incorrect:** Solving $5^x = \frac{1}{125}$ as $5^x = 5^3$, giving $x = 3$.
- **Correct:** $\frac{1}{125} = \frac{1}{5^3} = 5^{-3}$, so $x = -3$.
- **Why this happens:** Rewriting $125 = 5^3$ without moving it out of the denominator loses the negative exponent.
