# Determining Algebraic Rules From Tables and Flow Diagrams

In Grade 9, you will often be given a table of input ($x$) and output ($y$) values—or a flow diagram with a missing rule—and asked to write the algebraic equation connecting $y$ and $x$. Using your $T_n = dn + c$ method for constant differences makes linear rules effortless, and checking differences immediately reveals when a rule is **quadratic** ($y = x^2 \pm c$).

## Key Vocabulary (EFAL Key Cards)

- **Linear Rule ($y = mx + c$):** A function whose outputs change by a **constant difference** $m$ every time $x$ increases by $1$.
- **Gradient / Multiplier ($m$):** The constant rate of change in $y$ when $x$ increases by $1$ ($m = y_2 - y_1$ for consecutive inputs).
- **Constant Term / $y$-Intercept ($c$):** The value of $y$ when the input $x = 0$ (found either directly from the $x = 0$ column of a table, or by solving $y = mx + c$ at $x = 1$).
- **Quadratic Rule ($y = x^2 \pm c$):** A non-linear rule where first differences are **not** constant, and outputs follow the square numbers $1; 4; 9; 16; \dots$ shifted by a constant $c$.

## Core Rules and Step-by-Step Method

1. **Check whether $x$ increases by $1$ each column** ($1; 2; 3; 4$ or $-2; -1; 0; 1; 2$).
2. **Calculate the first differences between consecutive $y$-values:**
  - **If the differences are equal ($m$):** The rule is linear ($y = mx + c$).
    - If $x = 0$ is in the table, its $y$-value **is** $c$ immediately!
    - Otherwise, substitute the $(x; y)$ pair for $x = 1$ into $y = mx + c$ to solve for $c$.
  - **If the differences are not equal:** Compare each $y$-value against $x^2$ ($1; 4; 9; 16; \dots$) to find the constant shift $c$ in $y = x^2 + c$.

## Worked Example 1: Finding a Linear Rule ($x = 1; 2; 3; 4$)

Determine the algebraic rule $y = mx + c$ for this table:

| Input ($x$) | $1$ | $2$ | $3$ | $4$ |
| :--- | :---: | :---: | :---: | :---: |
| Output ($y$) | $5$ | $8$ | $11$ | $14$ |

**Solution:**

1. As $x$ increases by $1$, $y$ increases by $8 - 5 = 3$, so $m = 3$.
2. Substitute $(1; 5)$ into $y = 3x + c$:
   $$5 = 3(1) + c$$
   $$c = 2$$
3. Write the rule:
   $$y = 3x + 2$$

## Worked Example 2: Tables With Negative Inputs and Negative $m$

Determine the equation $y = mx + c$ represented by the table:

| Input ($x$) | $-2$ | $-1$ | $0$ | $1$ | $2$ |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Output ($y$) | $7$ | $5$ | $3$ | $1$ | $-1$ |

**Solution:**

1. Find the constant change $m$ as $x$ increases by $1$:
   $$m = 5 - 7$$
   $$m = -2$$
2. Read $c$ directly from the $x = 0$ column: when $x = 0$, $y = 3$, so $c = 3$.
3. Write the rule:
   $$y = -2x + 3$$

## Worked Example 3: Identifying a Quadratic Rule From a Table

Determine the algebraic rule connecting $y$ and $x$:

| Input ($x$) | $1$ | $2$ | $3$ | $4$ |
| :--- | :---: | :---: | :---: | :---: |
| Output ($y$) | $3$ | $6$ | $11$ | $18$ |

**Solution:**

1. Check first differences: $6 - 3 = 3$, $11 - 6 = 5$, and $18 - 11 = 7$. Because the differences are **not constant**, this rule is **not** linear.
2. Compare each output with $x^2$ ($1; 4; 9; 16$): every output is $2$ more than $x^2$ ($1 + 2 = 3$, $4 + 2 = 6$, $9 + 2 = 11$, $16 + 2 = 18$).
3. Write the rule:
   $$y = x^2 + 2$$

## Watch Out: Common Mistakes

### Trap 1: Forgetting the Constant Shift $c$ (Writing $y = 3x$ Instead of $y = 3x + 2$)
- **Incorrect:** Stopping after finding $m = 3$ and writing $y = 3x$.
- **Correct:** Test $x = 1$: $3(1) = 3 \neq 5$, so add $c = 2$ to get $y = 3x + 2$.
- **Why this happens:** Forgetting to test the formula against the first column of the table!

### Trap 2: Trying to Force $y = mx + c$ Onto a Quadratic Table
- **Incorrect:** Seeing $3; 6; 11; 18$, taking $6 - 3 = 3$, and writing $y = 3x$.
- **Correct:** Check at least two differences ($6 - 3 = 3$ vs. $11 - 6 = 5$). Since they differ, compare with $x^2$ to find $y = x^2 + 2$.
- **Why this happens:** Never checking whether the first difference stays constant across the entire table.
