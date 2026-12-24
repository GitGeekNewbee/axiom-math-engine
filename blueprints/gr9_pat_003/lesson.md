# Geometric and Non-Linear Patterns

Not every pattern grows by adding a constant difference. Sequences that multiply by a constant ratio—as well as visual matchstick, dot, and square-tile patterns—require general rules such as $T_n = a \cdot r^{n-1}$ and $T_n = n^2 \pm c$. In Grade 9 CAPS Mathematics, you must be able to derive these rules, evaluate any term $T_k$, and work backwards to solve for the position $n$ using power matching or square roots.

## Key Vocabulary (EFAL Key Cards)

- **Geometric General Term ($T_n = a \cdot r^{n-1}$):** The formula for a geometric sequence, where $a = T_1$ is the first term and $r = \frac{T_2}{T_1}$ is the constant ratio.
- **Exponent Shift ($n - 1$):** Because $T_1$ has not been multiplied by $r$ yet ($r^0 = 1$), term $n$ is multiplied by $r$ only $n - 1$ times.
- **Power Matching:** Rewriting a number as a power with the same base (for example, $81 = 3^4$) so you can equate exponents and solve for $n$ without a calculator or logarithms.
- **Square Number Pattern ($n^2$):** The sequence $1; 4; 9; 16; 25; \dots$, representing an $n \times n$ grid of square tiles or dots.
- **Shifted Square Pattern ($T_n = n^2 \pm c$):** A pattern formed by adding or subtracting a fixed constant $c$ from every square number (for example, an $n \times n$ tile grid plus $3$ extra tiles gives $T_n = n^2 + 3$).

## Core Rules and Step-by-Step Method

### 1. Geometric Sequences ($T_n = a \cdot r^{n-1}$)
1. Identify the first term $a = T_1$ and constant ratio $r = \frac{T_2}{T_1}$ (including unit fractions like $\frac{1}{2}$ or $\frac{1}{3}$ when terms shrink).
2. Write $T_n = a \cdot r^{n-1}$. By BODMAS, **never** multiply $a$ and $r$ into $(ar)^{n-1}$.
3. **To evaluate $T_k$:** Substitute $n = k$ so the exponent is $k - 1$, calculate $r^{k-1}$ first, then multiply by $a$.
4. **To solve for $n$ given a term value $T_n$:** Divide both sides by $a$ to isolate $r^{n-1}$, rewrite the right-hand side as a power of $r$, equate the exponents, and add $1$ to find $n$.

### 2. Visual Diagrams and Shifted Square Patterns ($T_n = n^2 \pm c$)
1. Count Figures 1 to 3 carefully from the diagram (matchsticks, dots, or square tiles).
2. If first differences are constant ($d$), use the linear rule $T_n = dn + c$.
3. If first differences grow ($+3; +5; +7; \dots$), compare each term with $n^2$ ($1; 4; 9; 16; 25$) to write $T_n = n^2 + c$ or $T_n = n^2 - c$.
4. **To solve for figure number $n$ in $n^2 \pm c = T_n$:** Isolate $n^2$ by adding or subtracting $c$, then take the positive square root ($n > 0$).

## Worked Example 1: Geometric Rule, Evaluating $T_6$, and Solving for $n$

(a) For the geometric sequence $3; 6; 12; 24; \dots$, write the general term $T_n$ and calculate $T_6$.  
(b) In the geometric sequence $2; 6; 18; \dots$, which term ($n$) is equal to $162$?

**Solution:**

**(a)** Here $a = 3$ and $r = \frac{6}{3} = 2$:

$$T_n = 3 \cdot 2^{n-1}$$

Substitute $n = 6$:

$$T_6 = 3 \cdot 2^{6-1}$$

$$T_6 = 3 \cdot 2^5$$

$$T_6 = 3 \times 32$$

$$T_6 = 96$$

**(b)** Here $a = 2$ and $r = \frac{6}{2} = 3$, so $T_n = 2 \cdot 3^{n-1}$. Set $T_n = 162$ and divide by $2$:

$$2 \cdot 3^{n-1} = 162$$

$$3^{n-1} = 81$$

Rewrite $81$ as a power of $3$ ($3^4 = 81$):

$$3^{n-1} = 3^4$$

$$n - 1 = 4$$

$$n = 5$$

Therefore, the **$5^{\text{th}}$ term** ($T_5$) is equal to $162$.

## Worked Example 2: Visual Square-Tile Grid ($T_n = n^2 + c$) and Solving for $n$

A visual pattern of square tiles shows an $n \times n$ square plus $3$ extra tiles attached to the side: Figure $1$ has $4$ tiles, Figure $2$ has $7$ tiles, and Figure $3$ has $12$ tiles.  
(a) Determine the general rule $T_n$.  
(b) Which figure has $67$ square tiles?

**Solution:**

**(a)** Compare the counts $4; 7; 12$ against the square numbers $1; 4; 9$: each figure has $3$ more tiles than $n^2$:

$$T_n = n^2 + 3$$

**(b)** Set $T_n = 67$ and isolate $n^2$:

$$n^2 + 3 = 67$$

$$n^2 = 64$$

Since figure number $n$ must be positive, take the positive square root of $64$:

$$n = 8$$

Figure **$8$** has $67$ square tiles.

## Worked Example 3: Shrinking Geometric Sequences (Unit-Fraction Ratio)

Write the general term $T_n$ for the sequence $81; 27; 9; 3; \dots$

**Solution:**

Identify $a = 81$ and calculate the ratio $r = \frac{27}{81} = \frac{1}{3}$:

$$T_n = 81 \cdot \left(\frac{1}{3}\right)^{n-1}$$

## Watch Out: Common Mistakes

### Trap 1: Multiplying $a$ and $r$ Together ($3 \cdot 2^{n-1} = 6^{n-1}$)
- **Incorrect:** Writing $T_n = 6^{n-1}$ for $3; 6; 12; 24; \dots$
- **Correct:** Keep $a$ and $r$ separate: $T_n = 3 \cdot 2^{n-1}$.
- **Why this happens:** Ignoring BODMAS: only $r$ has the exponent $n - 1$, so $a$ cannot multiply $r$. Check with $n = 3$: $6^{3-1} = 6^2 = 36 \neq 12$!

### Trap 2: Using $r^n$ Instead of $r^{n-1}$
- **Incorrect:** Writing $T_n = 3 \cdot 2^n$ (which gives $T_1 = 3 \cdot 2^1 = 6$, skipping $3$!).
- **Correct:** Always use $n - 1$ in the exponent: $T_n = a \cdot r^{n-1}$.
- **Why this happens:** Forgetting that $T_1$ uses $r^0 = 1$, so the exponent must be $0$ when $n = 1$. When solving $3^{n-1} = 3^4$, remember $n - 1 = 4$ gives $n = 5$, not $n = 4$!
