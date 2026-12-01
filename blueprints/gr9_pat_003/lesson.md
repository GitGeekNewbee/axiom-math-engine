# Geometric and Non-Linear Patterns

Not every pattern grows by adding a constant difference. Sequences that multiply by a constant ratio—as well as square-number and visual-figure patterns—require different general rules. Knowing how to spot $T_n = a \cdot r^{n-1}$ versus $T_n = n^2 \pm c$ lets you model exponential and quadratic growth cleanly.

## Key Vocabulary (EFAL Key Cards)

- **Geometric General Term ($T_n = a \cdot r^{n-1}$):** The formula for a geometric sequence, where $a = T_1$ is the first term and $r = \frac{T_2}{T_1}$ is the constant ratio.
- **Exponent Shift ($n - 1$):** Because $T_1$ has not been multiplied by $r$ yet ($r^0 = 1$), term $n$ is multiplied by $r$ only $n - 1$ times.
- **Square Number Pattern ($n^2$):** The sequence $1; 4; 9; 16; 25; \dots$, where $T_n = n^2$.
- **Shifted Square Pattern ($T_n = n^2 \pm c$):** A sequence formed by adding or subtracting a constant $c$ from every square number (for example, $2; 5; 10; 17; 26; \dots$ is $n^2 + 1$).

## Core Rules and Step-by-Step Method

### 1. Geometric Sequences ($T_n = a \cdot r^{n-1}$)
1. Identify the first term $a = T_1$.
2. Find the constant ratio $r = \frac{T_2}{T_1}$ (check that $\frac{T_3}{T_2}$ matches).
3. Write the general rule $T_n = a \cdot r^{n-1}$. Keep $a$ and $r$ separate (remember BODMAS: **never** multiply $a \times r$ together into $(ar)^{n-1}$!).
4. To evaluate a specific term like $T_6$, substitute $n = 6$ so the exponent is $6 - 1 = 5$.

### 2. Visual / Figure Tables and Shifted Squares
1. For a **figure table**, check the first differences in $T_n$ as Figure $n$ increases by $1$. If the difference is constant ($d$), use $T_n = dn + c$.
2. If first differences are **not** constant, compare each term $T_n$ directly against $n^2$ ($1; 4; 9; 16; 25; \dots$) to spot $T_n = n^2 + c$ or $T_n = n^2 - c$.

## Worked Example 1: Geometric General Term and Evaluating $T_6$

Consider the geometric sequence $3; 6; 12; 24; \dots$  
(a) Determine the general term $T_n$.  
(b) Calculate the $6^{\text{th}}$ term ($T_6$).

**Solution:**

**(a)** Identify $a = 3$ and $r = \frac{6}{3} = 2$:

$$T_n = 3 \cdot 2^{n-1}$$

**(b)** Substitute $n = 6$:

$$T_6 = 3 \cdot 2^{6-1}$$

$$T_6 = 3 \cdot 2^5$$

$$T_6 = 3 \times 32$$

$$T_6 = 96$$

## Worked Example 2: Visual / Figure Pattern Table

Look at the table showing the number of beads in each figure:

| Figure ($n$) | $1$ | $2$ | $3$ | $4$ |
| :--- | :---: | :---: | :---: | :---: |
| Number of beads ($T_n$) | $4$ | $7$ | $10$ | $13$ |

(a) Find the general rule $T_n$.  
(b) Which figure has $61$ beads?

**Solution:**

**(a)** The constant difference is $d = 7 - 4 = 3$, and $4 = 3(1) + c$ gives $c = 1$:

$$T_n = 3n + 1$$

**(b)** Set $T_n = 61$ and solve for $n$:

$$61 = 3n + 1$$

$$60 = 3n$$

$$n = 20$$

Figure **$20$** has $61$ beads.

## Worked Example 3: Shifted Squares and Fractional Ratios

Find the general term $T_n$ for each pattern:

(a) $2; 5; 10; 17; 26; \dots$ and $-4; -1; 4; 11; 20; \dots$  
(b) $81; 27; 9; 3; \dots$

**Solution:**

**(a)** First differences are $3; 5; 7; 9$ (not constant). Compare each term to $n^2$ ($1; 4; 9; 16; 25$):
- For $2; 5; 10; 17; 26; \dots$, every term is $1$ more than $n^2$:

$$T_n = n^2 + 1$$

- For $-4; -1; 4; 11; 20; \dots$, every term is $5$ less than $n^2$ (for example, $1 - 5 = -4$ and $4 - 5 = -1$):

$$T_n = n^2 - 5$$

**(b)** Here $a = 81$ and $r = \frac{27}{81} = \frac{1}{3}$:

$$T_n = 81 \cdot \left(\frac{1}{3}\right)^{n-1}$$

## Watch Out: Common Mistakes

### Trap 1: Multiplying $a$ and $r$ Together ($3 \cdot 2^{n-1} = 6^{n-1}$)
- **Incorrect:** Writing $T_n = 6^{n-1}$ for $3; 6; 12; 24; \dots$
- **Correct:** Keep $a$ and $r$ separate: $T_n = 3 \cdot 2^{n-1}$.
- **Why this happens:** Ignoring BODMAS: only $r$ has the exponent $n - 1$, so $a$ cannot multiply $r$. Check with $n = 3$: $6^{3-1} = 6^2 = 36 \neq 12$!

### Trap 2: Using $r^n$ Instead of $r^{n-1}$
- **Incorrect:** Writing $T_n = 3 \cdot 2^n$ (which gives $T_1 = 3 \cdot 2^1 = 6$, skipping $3$!).
- **Correct:** Always use $n - 1$ in the exponent: $T_n = a \cdot r^{n-1}$.
- **Why this happens:** Forgetting that $T_1$ uses $r^0 = 1$, so the exponent must be $0$ when $n = 1$.
