# Equations With Variables in the Denominator and Restrictions

Division by zero is **undefined** in mathematics. Whenever an equation has a variable in a denominator (such as $\frac{4}{x}$ or $\frac{x}{x - 2}$), your very first step must be to apply the **Zero-Denominator Test** and state the **domain restriction** showing which value of $x$ would make any denominator equal to $0$. Next, apply the South African board method: write every whole number over $1$, multiply every term by $\frac{\text{LCD}}{1}$ with cancellation, solve the resulting linear equation, and check your candidate answer against the restriction — if it equals a restricted value, there is **No Solution**.

## Key Vocabulary (EFAL Key Cards)

- **Undefined Expression:** Any fraction whose denominator equals $0$ (for example, $\frac{2}{0}$ is undefined, so $\frac{x}{x - 2}$ is undefined when $x = 2$).
- **Zero-Denominator Test:** Setting each denominator containing $x$ equal to $0$ and solving for $x$ to discover which value causes division by zero and must be excluded.
- **Domain Restriction:** A condition stated on Line 1 before solving showing which value(s) $x$ cannot equal (for example, $x \neq 0$ or $x \neq 2$).
- **Algebraic LCD:** The smallest algebraic expression that every denominator divides into evenly (for example, the $\text{LCD}$ of $2x$, $x$, and $4$ is $4x$).
- **Extraneous Root (No Solution):** A candidate answer produced by solving the cleared equation that violates the domain restriction, leaving the original equation with **No Solution**.

## Core Rules and Step-by-Step Method

### 1. Why Do Restrictions Exist? The Zero-Denominator Test
Before clearing denominators, ask: **Which value of $x$ would turn any denominator into $0$?**

- For $\frac{4}{x}$: set the denominator $x = 0$. Substituting $x = 0$ gives $\frac{4}{0}$, which is **undefined**, therefore $x \neq 0$.
- For $\frac{x}{x - 2}$: set the denominator $x - 2 = 0$ and solve to get $x = 2$. Substituting $x = 2$ gives $\frac{2}{0}$, which is **undefined**, therefore $x \neq 2$.
- For $\frac{2}{x + 1}$: set the denominator $x + 1 = 0$ and solve to get $x = -1$. Substituting $x = -1$ gives $\frac{2}{0}$, which is **undefined**, therefore $x \neq -1$.

### 2. Four-Step CAPS Method for Variables in the Denominator
1. **Run the Zero-Denominator Test and state the restriction on Line 1:** Solve $\text{denominator} = 0$ to find the excluded value and write $x \neq k$.
2. **Write every whole-number term as a fraction over $1$** (for example, $2 = \frac{2}{1}$ or $-1 = -\frac{1}{1}$).
3. **Multiply every term on both sides by $\frac{\text{LCD}}{1}$ and cancel denominators to $1$**, wrapping binomial numerators and multiplied binomials in brackets.
4. **Solve and check the restriction:** Solve the resulting linear equation, then compare your candidate root with the restriction. If the candidate equals the restricted value, reject it and conclude **No Solution**.

> **Egg-on-Table Hook:** Remember $0 \div 3 = 0$ is valid (like an egg on a table), whereas $3 \div 0$ is **undefined** (like a table balancing on an egg!).
> If solving gives $x = 0$ when $x \neq 0$ is a restriction, the candidate root is rejected and the equation has **No Solution**.

## Worked Example 1: Monomial Variable in the Denominator

Solve for $x$:

$$\frac{4}{x} + 2 = \frac{10}{x}$$

**Solution:**

1. **Zero-Denominator Test:** Setting $x = 0$ makes $\frac{4}{0}$ and $\frac{10}{0}$, which are undefined. Therefore state the restriction first:
   $$x \neq 0$$
2. Write the whole-number term $2$ as a fraction over $1$:
   $$\frac{4}{x} + \frac{2}{1} = \frac{10}{x}$$
3. Multiply **every term** by $\frac{\text{LCD}}{1} = \frac{x}{1}$ and cancel each denominator $x$ to $1$:
   $$\frac{\cancel{x}^{1}}{1} \times \frac{4}{\cancel{x}_{1}} + \frac{x}{1} \times \frac{2}{1} = \frac{\cancel{x}^{1}}{1} \times \frac{10}{\cancel{x}_{1}}$$
4. Write the cleared linear equation:
   $$4 + 2x = 10$$
5. Subtract $4$ from both sides and divide by $2$:
   $$2x = 10 - 4$$
   $$2x = 6$$
   $$x = 3$$
6. **Check the restriction:** Since $3 \neq 0$, the solution $x = 3$ is valid.

**Twin Practice Check:** Solve $\frac{5}{2x} + \frac{1}{x} = \frac{7}{4}$.
*(Zero-Denominator Test: $2x = 0$ gives $x = 0$, so $x \neq 0$. Multiply every term by $\frac{4x}{1}$ and cancel to get $10 + 4 = 7x$, then $14 = 7x$.)*
*(Final answer: $x = 2$, valid since $2 \neq 0$.)*

## Worked Example 2: Binomial Variable in the Denominator

Solve for $x$:

$$\frac{2}{x + 1} = \frac{4}{x + 1} - 1$$

**Solution:**

1. **Zero-Denominator Test:** Solve $x + 1 = 0$ to get $x = -1$. Substituting $x = -1$ gives $\frac{2}{0}$, which is undefined. Therefore state the restriction first:
   $$x \neq -1$$
2. Write the whole-number term $1$ as a fraction over $1$:
   $$\frac{2}{x + 1} = \frac{4}{x + 1} - \frac{1}{1}$$
3. Multiply **every term** by $\frac{\text{LCD}}{1} = \frac{x + 1}{1}$ and cancel each denominator $(x + 1)$ to $1$:
   $$\frac{\cancel{(x + 1)}^{1}}{1} \times \frac{2}{\cancel{(x + 1)}_{1}} = \frac{\cancel{(x + 1)}^{1}}{1} \times \frac{4}{\cancel{(x + 1)}_{1}} - \frac{x + 1}{1} \times \frac{1}{1}$$
4. Write the cleared equation with protective brackets around $(x + 1)$:
   $$2 = 4 - 1(x + 1)$$
5. Expand the bracket carefully ($-1 \times 1 = -1$):
   $$2 = 4 - x - 1$$
6. Collect constants on the $\text{RHS}$ and solve for $x$:
   $$2 = 3 - x$$
   $$x = 3 - 2$$
   $$x = 1$$
7. **Check the restriction:** Since $1 \neq -1$, the solution $x = 1$ is valid.

**Twin Practice Check:** Solve $\frac{3}{x - 2} + 2 = \frac{7}{x - 2}$.
*(Zero-Denominator Test: $x - 2 = 0$ gives $x = 2$, so $x \neq 2$. Write $2 = \frac{2}{1}$, multiply by $\frac{x - 2}{1}$, and cancel to get $3 + 2(x - 2) = 7$, then $2x - 1 = 7$, then $2x = 8$.)*
*(Final answer: $x = 4$, valid since $4 \neq 2$.)*

## Worked Example 3: Extraneous Root ($x = 0$ Restriction)

Solve for $x$:

$$5 + \frac{8}{x} = \frac{2(x + 4)}{x}$$

**Solution:**

1. **Zero-Denominator Test:** Setting $x = 0$ gives $\frac{8}{0}$, which is undefined, therefore:
   $$x \neq 0$$
2. Write the whole-number term $5$ as $\frac{5}{1}$, multiply every term by $\frac{x}{1}$, and cancel:
   $$\frac{x}{1} \times \frac{5}{1} + \frac{\cancel{x}^{1}}{1} \times \frac{8}{\cancel{x}_{1}} = \frac{\cancel{x}^{1}}{1} \times \frac{2(x + 4)}{\cancel{x}_{1}}$$
3. Write the cleared equation and expand:
   $$5x + 8 = 2(x + 4)$$
   $$5x + 8 = 2x + 8$$
4. Balance $x$-terms and constants:
   $$5x - 2x = 8 - 8$$
   $$3x = 0$$
   $$x = 0$$
5. **Check the restriction:** The candidate $x = 0$ violates $x \neq 0$ because it causes division by zero, so there is **No Solution**.

**Twin Practice Check:** Solve $\frac{4}{x} + 3 = \frac{x + 4}{x}$.
*(Restriction: $x \neq 0$. Write $3 = \frac{3}{1}$ and multiply by $\frac{x}{1}$ to get $4 + 3x = x + 4$, giving $2x = 0$.)*
*(Candidate $x = 0$ violates $x \neq 0$, so **No Solution**.)*

## Worked Example 4: Extraneous Root (Binomial Restriction)

Solve for $x$:

$$\frac{x}{x - 2} - \frac{2}{x - 2} = 5$$

**Solution:**

1. **Zero-Denominator Test:** Solve $x - 2 = 0$ to get $x = 2$. Substituting $x = 2$ gives $\frac{2}{0}$, which is undefined. Therefore state the restriction first:
   $$x \neq 2$$
2. Write the whole-number term $5$ as $\frac{5}{1}$, multiply every term by $\frac{x - 2}{1}$, and cancel:
   $$\frac{\cancel{(x - 2)}^{1}}{1} \times \frac{x}{\cancel{(x - 2)}_{1}} - \frac{\cancel{(x - 2)}^{1}}{1} \times \frac{2}{\cancel{(x - 2)}_{1}} = \frac{x - 2}{1} \times \frac{5}{1}$$
3. Write the cleared equation and expand:
   $$x - 2 = 5(x - 2)$$
   $$x - 2 = 5x - 10$$
4. Balance constants to the $\text{LHS}$ and $x$-terms to the $\text{RHS}$:
   $$-2 + 10 = 5x - x$$
   $$8 = 4x$$
   $$x = 2$$
5. **Check the restriction:** Substituting $x = 2$ into $\frac{x}{x - 2}$ gives $\frac{2}{0}$ (undefined), which violates $x \neq 2$. Therefore there is **No Solution**.

**Twin Practice Check:** Solve $\frac{3}{x - 5} + \frac{x}{x - 5} = \frac{8}{x - 5}$.
*(Zero-Denominator Test: $x - 5 = 0$ gives $x = 5$, so $x \neq 5$. Multiply by $\frac{x - 5}{1}$ to get $3 + x = 8$.)*
*(Candidate $x = 5$ violates $x \neq 5$, so **No Solution**.)*

## Watch Out: Common Mistakes

### Trap 1: Accepting an Extraneous Root Without Checking the Restriction
- **Incorrect:** Solving the cleared equation to obtain a candidate value of $2$ and boxing $x = 2$ as the final answer.
- **Correct:** Check $x = 2$ against the restriction $x \neq 2$. Because substituting $2$ produces $\frac{2}{0}$ (undefined), the equation has **No Solution**.
- **Why this happens:** Forgetting Step 4 (checking the candidate root against the Zero-Denominator Test).

### Trap 2: Getting the Sign Wrong on a Binomial Restriction
- **Incorrect:** Writing $x \neq 1$ for a denominator of $(x + 1)$.
- **Correct:** Run the Zero-Denominator Test: solve $x + 1 = 0$ to get $x = -1$, therefore $x \neq -1$.
- **Why this happens:** Reading the sign inside $(x + 1)$ directly instead of solving $x + 1 = 0$.

### Trap 3: Forgetting to Multiply the Standalone Constant by $\frac{\text{LCD}}{1}$
- **Incorrect:** Clearing $\frac{4}{x} + 2 = \frac{10}{x}$ to get $4 + 2$ on the $\text{LHS}$.
- **Correct:** First rewrite $2$ as $\frac{2}{1}$, then multiply by $\frac{x}{1}$ to get $4 + 2x = 10$, which solves to $3$.
- **Why this happens:** Clearing denominators only on the fractions instead of multiplying every term on both sides by $\frac{\text{LCD}}{1}$.
