# Quadratic Equations Solved by Factorisation

In a quadratic equation, the highest exponent of the variable is $2$. Unlike linear equations, you do **not** isolate $x$ by moving constants away from $x^2$. Instead, you **set the equation to zero** ($ax^2 + bx + c = 0$), **factorise completely**, and use the **Zero-Product Property**: if two factors multiply to $0$, at least one of those factors must equal $0$. In South African CAPS notation, write both zero-product equations side by side separated by **or**, and conclude with $\therefore$ for both roots in any order.

## Key Vocabulary (EFAL Key Cards)

- **Quadratic Equation (Standard Form):** An equation of degree $2$ written in the form $ax^2 + bx + c = 0$ (where $a \neq 0$).
- **Zero-Product Property:** The rule stating that if the product $A \times B$ equals $0$, then $A = 0 \quad \text{or} \quad B = 0$.
- **Pre-Factorised Equation:** An equation already written as a product of factors equal to zero, such as $(2x + 1)(x - 3) = 0$.
- **Monomial HCF Factorisation:** Taking out a shared variable or number factor after setting a two-term equation to zero, factoring $x^2 - 12x$ into $x(x - 12) = 0$.
- **Difference of Two Squares:** Factorising a binomial difference of squares using $A^2 - B^2 = (A + B)(A - B)$ once the equation is set to zero.
- **Repeated Root:** A single distinct solution obtained when both bracket factors are identical, such as $(x - 7)(x - 7) = 0$ giving $x = 7$.

## Core Rules and Step-by-Step Method

### 1. Four-Step CAPS Method for Quadratic Equations
1. **Set to zero:** Expand any brackets on the $\text{LHS}$ and move all terms to one side so the equation reads $ax^2 + bx + c = 0$. (If every term shares a non-zero numerical $\text{HCF}$, such as $2$ in $2x^2 - 18x - 44 = 0$, you may divide both sides by $2 \neq 0$ to simplify the coefficients.)
2. **Factorise fully:** Check for a $\text{HCF}$ first, then Difference of Two Squares (2 terms), or Quadratic Trinomial (3 terms).
3. **Set both factors to zero on the same line:** Write `$A = 0 \quad \text{or} \quad B = 0$`.
4. **Solve each linear equation using $\therefore$** to state both roots cleanly (order does not matter; place any minus sign in front of a fraction, such as $-\frac{1}{2}$).

> **NB — Never Divide Both Sides by $x$!** In an equation like $x^2 = 12x$, dividing both sides by $x$ silently deletes the valid solution of $0$.
> Always rearrange to $x^2 - 12x = 0$ and factor out $x$.

## Worked Example 1: Pre-Factorised Products Set to Zero

Solve for $x$:

$$(2x + 1)(x - 3) = 0$$

**Solution:**

1. The equation is already factorised and set to zero. Apply the Zero-Product Property to both factors on the same line:
   $$2x + 1 = 0 \quad \text{or} \quad x - 3 = 0$$
2. Solve each linear equation using $\therefore$:
   $$\therefore 2x = -1 \quad \text{or} \quad x = 3$$
   $$\therefore x = -\frac{1}{2} \quad \text{or} \quad x = 3$$

*(Note: Decimals in pre-factorised brackets work the exact same way, so $(x + 0{,}5)(x - 5) = 0$ gives $x = -0{,}5 \quad \text{or} \quad x = 5$.)*

**Twin Practice Check:** Solve $(x - 3)(x + 5) = 0$.
*(Zero-product step: $x - 3 = 0 \quad \text{or} \quad x + 5 = 0$.)*
*(Final answer: $\therefore x = 3 \quad \text{or} \quad x = -5$.)*

## Worked Example 2: Monomial HCF After Setting to Zero

Solve for $x$:

$$x^2 = 12x$$

**Solution:**

1. Set the equation to zero by subtracting $12x$ from both sides:
   $$x^2 - 12x = 0$$
2. Factorise using $\text{HCF} = x$:
   $$x(x - 12) = 0$$
3. Set both factors to zero on the same line and solve using $\therefore$:
   $$x = 0 \quad \text{or} \quad x - 12 = 0$$
   $$\therefore x = 0 \quad \text{or} \quad x = 12$$

**Twin Practice Check:** Solve $x^2 - 5x = 0$.
*(Factored form: $x(x - 5) = 0$; zero-product step: $x = 0 \quad \text{or} \quad x - 5 = 0$.)*
*(Final answer: $\therefore x = 0 \quad \text{or} \quad x = 5$.)*

## Worked Example 3: Difference of Two Squares

Solve for $x$:

$$25x^2 - 16 = 0$$

**Solution:**

1. Recognise $25x^2$ as $(5x)^2$ and $16$ as $4^2$, separated by a minus sign. Factorise using Difference of Two Squares:
   $$(5x + 4)(5x - 4) = 0$$
2. Set both factors to zero on the same line:
   $$5x + 4 = 0 \quad \text{or} \quad 5x - 4 = 0$$
3. Solve both linear equations using $\therefore$:
   $$\therefore 5x = -4 \quad \text{or} \quad 5x = 4$$
   $$\therefore x = -\frac{4}{5} \quad \text{or} \quad x = \frac{4}{5}$$

**Twin Practice Check:** Solve $x^2 = 64$.
*(Standard form: $x^2 - 64 = 0$; factored form: $(x + 8)(x - 8) = 0$.)*
*(Final answer: $\therefore x = -8 \quad \text{or} \quad x = 8$.)*

## Worked Example 4: Expanding and Rearranging Quadratic Trinomials

Solve for $x$:

$$x(x + 10) = -21$$

**Solution:**

1. The $\text{RHS}$ is **not** zero! Expand the bracket first and add $21$ to both sides to set the equation to zero:
   $$x^2 + 10x = -21$$
   $$x^2 + 10x + 21 = 0$$
2. Factorise the monic trinomial (find two numbers that multiply to $+21$ and add to $+10$, namely $+7$ and $+3$):
   $$(x + 7)(x + 3) = 0$$
3. Set both factors to zero on the same line and solve using $\therefore$:
   $$x + 7 = 0 \quad \text{or} \quad x + 3 = 0$$
   $$\therefore x = -7 \quad \text{or} \quad x = -3$$

**Twin Practice Check:** Solve $x^2 - 14x + 49 = 0$.
*(Factored form: $(x - 7)(x - 7) = 0$; zero-product step: $x - 7 = 0 \quad \text{or} \quad x - 7 = 0$.)*
*(Repeated root: $\therefore x = 7$.)*

## Watch Out: Common Mistakes

### Trap 1: Dividing Both Sides by $x$ Instead of Factoring Out $x$
- **Incorrect:** Solving $x^2 = 12x$ by dividing by $x$ to leave only $x = 12$.
- **Correct:** Subtract $12x$ to get $x^2 - 12x = 0$, factor out $x$, and keep both roots: $x = 0 \quad \text{or} \quad x = 12$.
- **Why this happens:** Treating a variable factor like a non-zero constant (whereas dividing out $2 \neq 0$ in $2x^2 - 18x - 44 = 0$ is valid).

### Trap 2: Using the Zero-Product Property When the $\text{RHS}$ Is Not Zero
- **Incorrect:** Seeing $x(x + 10) = -21$ and setting each factor equal to $-21$.
- **Correct:** Expand and rearrange to $x^2 + 10x + 21 = 0$ **before** factorising into $(x + 7)(x + 3) = 0$.
- **Why this happens:** Applying the Zero-Product Property to a non-zero product.

### Trap 3: Dropping the Negative Root in $x^2 = k^2$
- **Incorrect:** Solving $x^2 = 64$ and recording only $x = 8$.
- **Correct:** Rearrange to $x^2 - 64 = 0$, factorise with Difference of Two Squares, and record both roots: $x = -8 \quad \text{or} \quad x = 8$.
- **Why this happens:** Taking only the principal positive square root instead of factorising with Difference of Two Squares.

### Trap 4: Forgetting to Flip the Sign When Solving $(x + a) = 0$
- **Incorrect:** From $(x + 7)(x + 3) = 0$, writing $x = 7 \quad \text{or} \quad x = 3$.
- **Correct:** Solve $x + 7 = 0 \quad \text{or} \quad x + 3 = 0$ to obtain $\therefore x = -7 \quad \text{or} \quad x = -3$.
- **Why this happens:** Reading the numbers inside the brackets directly as the roots without solving the linear step.
