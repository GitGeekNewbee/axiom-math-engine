# Algebraic Language, Substitution and Like Terms

Algebra uses letters to represent unknown or changing numbers so that one expression can describe infinitely many calculations. Before you can simplify expressions or solve equations, you must read algebraic conventions accurately, substitute negative numbers inside brackets, and collect **like terms** without altering their exponents.

## Key Vocabulary (EFAL Key Cards)

- **Variable:** A letter (such as $x$, $y$, or $a$) that represents an unknown or changing number.
- **Constant Term:** A term with a fixed numerical value and no variable attached (such as $+2$ in $-3x^4 + 5x^3 - 2x^2 - 8x + 2$).
- **Coefficient:** The number (including its sign) multiplied directly in front of a variable. In $-3x^4$, the coefficient of $x^4$ is $-3$.
- **Monomial, Binomial, Trinomial, Polynomial:** Expressions classified by how many terms they have (separated by $+$ and $-$ signs outside brackets or fraction bars): $1$ term is a **monomial**, $2$ terms a **binomial**, $3$ terms a **trinomial**, and more than $3$ terms a **polynomial**.
- **Degree of a Polynomial:** The highest exponent of the variable in the expression (for example, $-5x^3 - 8x + 6$ has degree $3$).
- **Like Terms:** Terms that have the **exact same variable bases with the exact same exponents**, even if the letters appear in a different order (for example, $2s^2 t$ and $3ts^2$ are like terms, whereas $5a^2 y$ and $7ay^2$ are **unlike terms**).

## Core Rules and Step-by-Step Method

### 1. Standard CAPS Algebraic Conventions
- Write $3 \times x$ as $3x$, $a \times b$ as $ab$, $x \div 2$ as $\frac{x}{2}$, and $1 \times x$ as $x$ (never write $1x$ in a final answer).
- Write variables in **alphabetical order** (write $2ab$, not $2ba$) and arrange final polynomials in **descending powers** of the variable (highest exponent down to the constant term).
- A bracketed expression like $(2x^2 + x + 3)$ or a single fraction like $\frac{2x^2 + x + 3}{x + 3}$ counts as **$1$ term**.

### 2. Substitution With Negative Numbers
1. Replace every variable with an empty pair of **brackets** first.
2. Write the given value inside each bracket.
3. Follow BODMAS: evaluate exponents first, then multiply, then add or subtract.

### 3. Collecting Like Terms
1. Group terms that share the exact same variable letters and exponents (remember: $cat = tac = act$, so $10ab$ and $2ba$ are like terms).
2. Add or subtract **only the coefficients**; keep the variable and its exponent completely unchanged.
3. Never combine unlike terms (leave $5a + 8b$ as $5a + 8b$, never $13ab$).

## Worked Example 1: Polynomial Anatomy and Substitution

Consider the polynomial $-3x^4 + 5x^3 - 2x^2 - 8x + 2$.  
(a) State the coefficient of the $1^{\text{st}}$ term, the constant term, and the degree.  
(b) Evaluate $2x^2 - 10$ when $x = -4$.

**Solution:**

**(a)**
- Coefficient of the $1^{\text{st}}$ term ($-3x^4$): **$-3$**
- Constant term: **$2$**
- Highest exponent (degree): **$4$** (arranged in descending powers of $x$).

**(b)** Substitute $x = -4$ inside brackets and apply BODMAS:

$$2x^2 - 10 = 2(-4)^2 - 10$$

$$2x^2 - 10 = 2(16) - 10$$

$$2x^2 - 10 = 32 - 10$$

$$2x^2 - 10 = 22$$

**Twin Practice Check:** Evaluate $3x^2 - 7$ when $x = -3$. *(Faded intermediate step: $3(9) - 7 = 27 - 7$, final answer: $20$.)*

## Worked Example 2: Collecting Like Terms With Alphabetical Order

Simplify each expression in descending powers of the variable:

(a) $4x^2 - 3x + 2x^2 + 5x$  
(b) $10ab - 4a + 2ba - a$

**Solution:**

**(a)** Draw a matching coloured box around each family of like terms, **always including each term's coefficient and leading sign** (blue for the $x^2$ terms, green for the $x$ terms):

$$\fcolorbox{#2563eb}{#dbeafe}{\(\color{#1e3a8a}4x^2\)} \; \fcolorbox{#059669}{#d1fae5}{\(\color{#065f46}-3x\)} \; \fcolorbox{#2563eb}{#dbeafe}{\(\color{#1e3a8a}+2x^2\)} \; \fcolorbox{#059669}{#d1fae5}{\(\color{#065f46}+5x\)}$$

Group the matching boxed like terms side by side, then combine each group:

$$= 4x^2 + 2x^2 - 3x + 5x$$

$$= 6x^2 + 2x$$

**(b)** Rewrite $2ba$ alphabetically as $2ab$ and show the invisible coefficient in $-a = -1a$, then box each family of like terms together with its sign (blue for the $ab$ terms, green for the $a$ terms):

$$\fcolorbox{#2563eb}{#dbeafe}{\(\color{#1e3a8a}10ab\)} \; \fcolorbox{#059669}{#d1fae5}{\(\color{#065f46}-4a\)} \; \fcolorbox{#2563eb}{#dbeafe}{\(\color{#1e3a8a}+2ab\)} \; \fcolorbox{#059669}{#d1fae5}{\(\color{#065f46}-1a\)}$$

Group the matching boxed like terms side by side, then simplify each group:

$$= 10ab + 2ab - 4a - 1a$$

$$= 12ab - 5a$$

**Twin Practice Check:** Simplify $7xy - 3x + 4yx - x$. *(Rewrite $4yx$ as $4xy$ and $-x$ as $-1x$, box like terms with their signs, then group: $= 7xy + 4xy - 3x - 1x$; final answer: $11xy - 4x$.)*

## Worked Example 3: Substitution Contrast and Bracket Signs

Evaluate $x + y^2$ versus $(x + y)^2$ when $x = -2$ and $y = -3$.

**Solution:**

For $x + y^2$:

$$x + y^2 = (-2) + (-3)^2$$

$$x + y^2 = -2 + 9$$

$$x + y^2 = 7$$

For $(x + y)^2$:

$$(x + y)^2 = [(-2) + (-3)]^2$$

$$(x + y)^2 = (-5)^2$$

$$(x + y)^2 = 25$$

## Watch Out: Common Mistakes

### Trap 1: Adding Exponents When Collecting Like Terms ($x + x = x^2$)
- **Incorrect:** Simplifying $-4a - a$ as $-5a^2$ or $4x^2 + 2x^2$ as $6x^4$.
- **Correct:** $-4a - a = -5a$, and $4x^2 + 2x^2 = 6x^2$.
- **Why this happens:** Exponents only change when **multiplying** or **dividing** powers, never when adding or subtracting like terms!

### Trap 2: Combining Unlike Terms Into One Term
- **Incorrect:** Simplifying $7a + 3b - 2a + 5b = 5a + 8b$ further to $13ab$.
- **Correct:** Stop at $5a + 8b$ because $a$ and $b$ are unlike terms.
- **Why this happens:** Learners expect every simplification to end in a single term. Only multiply letters when the operation between them is multiplication.

### Trap 3: Dropping Brackets Around Negative Substitutions
- **Incorrect:** Substituting $x = -4$ into $2x^2 - 10$ as $2 \times -4^2 - 10 = -32 - 10 = -42$.
- **Correct:** Always wrap negative inputs in brackets: $2(-4)^2 - 10 = 2(16) - 10 = 22$.
- **Why this happens:** Without brackets, the square does not apply to the minus sign.
