# Factorising by Highest Common Factor (Monomial HCF)

Factorising is the exact reverse of expanding brackets: instead of multiplying out to remove brackets, you rewrite a sum or difference of terms as a **product of factors**. Keep a pen and paper next to your screen so you can divide each term cleanly by the Highest Common Factor (HCF) and check your answer by multiplying back.

## Key Vocabulary (EFAL Key Cards)

- **Factorisation:** Writing an algebraic expression as a **product** of its factors (for example, rewriting $3x + 6$ as $3(x + 2)$).
- **Highest Common Factor (HCF):** The largest number and the **lowest power** of each common variable that divides evenly into **every** term of the expression.
- **Leading Term:** The first term of a polynomial when written in descending powers of the variable. When the leading term is negative, we extract a **negative HCF**.
- **Placeholder $1$:** When a term matches the HCF exactly, dividing it by the HCF leaves **$1$** (or **$-1$**), never $0$ (because $\frac{x}{x} = 1$).

## Core Rules and Step-by-Step Method

**Always begin factorising by looking for the HCF!** Scan the expression for three things in order:

1. **Numbers:** Find the largest whole number that divides into every coefficient. If the leading term is negative, include the minus sign in the HCF (for example, $-6x$ instead of $6x$).
2. **Variables:** Include every variable letter that appears in **every** term, raised to its **lowest exponent**.
3. **Bracket — $\text{HCF}(\text{what is left})$:** On pen and paper, divide **each** original term by the HCF to write what stays inside the bracket.
4. **Two quick checks:**
   - Look inside the bracket: the remaining terms must share **no further common factor** other than $1$.
   - Multiply your HCF back into the bracket mentally to confirm you recover the exact original expression.

## Worked Example 1: Monomial HCF With a Placeholder $1$

Factorise completely:

(a) $3x + 6$  
(b) $x^2 + x$

**Solution:**

**(a)** The numerical HCF of $3$ and $6$ is $3$ (no variable is common to both terms). Divide each term by $3$ ($\frac{3x}{3} = x$ and $\frac{6}{3} = 2$):

$$3x + 6 = 3(x + 2)$$

**(b)** Both terms share $x$ with lowest exponent $1$, so $\text{HCF} = x$. Divide each term by $x$ ($\frac{x^2}{x} = x$ and $\frac{x}{x} = 1$):

$$x^2 + x = x(x + 1)$$

**Twin Practice Check:** Factorise $a^2 + a$. *(Final step: $a^2 + a = a(a + 1)$.)*

## Worked Example 2: Multi-Variable Numerical and Letter HCF

Factorise completely: $6a^2 b + 9ab^2$

**Solution:**

1. Numerical HCF of $6$ and $9$ is $3$.
2. Common variables with lowest exponents are $a^1$ and $b^1$, so $\text{HCF} = 3ab$.
3. Divide each term by $3ab$ on paper: $\frac{6a^2 b}{3ab} = 2a$ and $\frac{9ab^2}{3ab} = 3b$.

$$6a^2 b + 9ab^2 = 3ab(2a + 3b)$$

**Twin Practice Check:** Factorise $10p^2 q + 15pq^2$. *(Final step: $10p^2 q + 15pq^2 = 5pq(2p + 3q)$.)*

## Worked Example 3: Extracting HCF From a Trinomial

Factorise completely: $5x^3 - 10x^2 + 15x$

**Solution:**

1. Numerical HCF of $5$, $10$, and $15$ is $5$.
2. Every term contains $x$, and the lowest power is $x^1$, so $\text{HCF} = 5x$.
3. Divide all three terms by $5x$ ($\frac{5x^3}{5x} = x^2$, $\frac{-10x^2}{5x} = -2x$, $\frac{15x}{5x} = +3$):

$$5x^3 - 10x^2 + 15x = 5x(x^2 - 2x + 3)$$

**Twin Practice Check:** Factorise $4m^3 - 8m^2 + 12m$. *(Final step: $4m^3 - 8m^2 + 12m = 4m(m^2 - 2m + 3)$.)*

## Worked Example 4: Extracting a Negative Leading HCF

Factorise completely: $-6x^2 + 18x$

**Solution:**

1. Because the leading term $-6x^2$ is negative, take out a negative HCF: $\text{HCF} = -6x$.
2. Divide each term by $-6x$, watching the signs carefully ($\frac{-6x^2}{-6x} = +x$ and $\frac{+18x}{-6x} = -3$):

$$-6x^2 + 18x = -6x(x - 3)$$

Check by multiplying back: $-6x(x) = -6x^2$ and $-6x(-3) = +18x$.

**Twin Practice Check:** Factorise $-12x^3 + 4x^2 - 8x$. *(Final step: $-12x^3 + 4x^2 - 8x = -4x(3x^2 - x + 2)$.)*

## Watch Out: Common Mistakes

### Trap 1: Dropping the Placeholder $1$ ($\frac{x}{x} = 0$)
- **Incorrect:** Factorising $x^2 + x$ as $x(x)$ or $x(x + 0)$.
- **Correct:** $x^2 + x = x(x + 1)$.
- **Why this happens:** Crossing out $x$ in $\frac{x}{x}$ makes learners think nothing is left, forgetting that any non-zero term divided by itself equals **$1$**.

### Trap 2: Leaving a Partial Common Factor Inside the Bracket
- **Incorrect:** Factorising $6a^2 b + 9ab^2$ as $3(2a^2 b + 3ab^2)$ or $ab(6a + 9b)$.
- **Correct:** Extract **both** the numerical HCF ($3$) and every common variable ($ab$): $3ab(2a + 3b)$.
- **Why this happens:** Stopping as soon as one factor is removed instead of scanning for both numbers and variables.

### Trap 3: Sign Errors When Extracting a Negative HCF
- **Incorrect:** Factorising $-6x^2 + 18x$ as $-6x(x + 3)$ or $-12x^3 + 4x^2 - 8x$ as $-4x(3x^2 - x - 2)$.
- **Correct:** Taking out a negative HCF flips **every** sign inside the bracket: $-6x(x - 3)$ and $-4x(3x^2 - x + 2)$.
- **Why this happens:** Forgetting that dividing a positive by a negative gives a negative, and dividing a negative by a negative gives a positive.
