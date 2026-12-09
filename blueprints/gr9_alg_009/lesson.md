# Factorising Quadratic Trinomials

A monic quadratic trinomial has the standard form $x^2 + bx + c$. Factorising it into two binomial brackets $(x + p)(x + q)$ is the reverse of F-O-I-L expansion: you search for two integers $p$ and $q$ that **multiply to give $c$** and **add to give $b$**. Work your factor pairs out on pen and paper and always check your brackets by mental F-O-I-L!

## Key Vocabulary (EFAL Key Cards)

- **Monic Quadratic Trinomial ($x^2 + bx + c$):** A three-term polynomial of degree $2$ arranged in descending powers of $x$ whose leading coefficient is $1$.
- **Factor Pair of $c$:** Two integers whose product equals the constant term $c$ and whose sum equals the middle coefficient $b$.
- **Sign Pattern of Brackets:** The signs inside $(x \pm p)(x \pm q)$, determined directly by the signs of $c$ and $b$.
- **HCF-First Trinomial ($a(x^2 + bx + c)$ or $-(x^2 + bx + c)$):** A Grade 9 trinomial whose leading coefficient $a \neq 1$ (or $-1$) divides evenly into all three terms, leaving a monic trinomial once extracted.

## Core Rules and Step-by-Step Method

### 1. The Sign-Pattern Table for $x^2 + bx + c$

| Last Term ($c$) | Middle Term ($b$) | Signs of Brackets | Meaning |
| :--- | :--- | :---: | :--- |
| Positive ($+$) | Positive ($+$) | $(+)(+)$ | Both factors are positive; they **add** to $+b$. |
| Positive ($+$) | Negative ($-$) | $(-)(-)$ | Both factors are negative; they **add** to $-b$. |
| Negative ($-$) | Positive or Negative | $(+)(-)$ | Opposite signs; their **difference** gives $b$, and the **larger** factor takes the sign of $b$. |

### 2. Four-Step CAPS Grade 9 Trinomial Method
1. **Reorder in descending powers** of the variable ($x^2$, then $x$, then constant) if the terms are scrambled.
2. **Always extract the HCF first** (or $-1$ if the $x^2$ term is negative) and **keep that HCF outside** in your final answer!
3. **List factor pairs of $c$** on paper and pick the pair whose signed sum equals $b$.
4. **Check by mental F-O-I-L:** Confirm $(x + p)(x + q) = x^2 + (p + q)x + pq$ (remember that $(x + p)(x + q)$ and $(x + q)(x + p)$ are equivalent!).

## Worked Example 1: Positive Constant ($c > 0$)

Factorise completely:

(a) $x^2 + 5x + 6$  
(b) $a^2 - 13a + 30$

**Solution:**

**(a)** Because $c = +6 > 0$ and $b = +5 > 0$, both brackets are $(+)(+)$. Factors of $6$ adding to $5$ are $+3$ and $+2$:

$$x^2 + 5x + 6 = (x + 3)(x + 2)$$

**(b)** Because $c = +30 > 0$ and $b = -13 < 0$, both brackets are $(-)(-)$. Factors of $30$ adding to $-13$ are $-10$ and $-3$:

$$a^2 - 13a + 30 = (a - 10)(a - 3)$$

**Twin Practice Check:** Factorise $x^2 - 8x + 15$. *(Final answer: $(x - 5)(x - 3)$.)*

## Worked Example 2: Negative Constant ($c < 0$)

Factorise completely:

(a) $y^2 - 8y - 20$  
(b) $b^2 + b - 12$

**Solution:**

**(a)** Because $c = -20 < 0$, brackets have opposite signs $(+)(-)$. Since $b = -8 < 0$, the larger factor is negative ($-10$ and $+2$, since $-10 + 2 = -8$):

$$y^2 - 8y - 20 = (y - 10)(y + 2)$$

**(b)** Opposite signs with $b = +1 > 0$, so the larger factor is positive ($+4$ and $-3$, since $4 - 3 = +1$):

$$b^2 + b - 12 = (b + 4)(b - 3)$$

**Twin Practice Check:** Factorise $a^2 + 5a - 14$. *(Final answer: $(a + 7)(a - 2)$.)*

## Worked Example 3: Extracting HCF First Before Factorising

Factorise completely: $2x^2 + 10x + 12$

**Solution:**

1. Extract $\text{HCF} = 2$ from all three terms to reveal a monic trinomial:
   $$2x^2 + 10x + 12 = 2(x^2 + 5x + 6)$$
2. Factorise $x^2 + 5x + 6$ while keeping $2$ in front:
   $$2x^2 + 10x + 12 = 2(x + 3)(x + 2)$$

**Twin Practice Check:** Factorise $3x^2 - 3x - 18$. *(Step 1: $3(x^2 - x - 6)$, final answer: $3(x - 3)(x + 2)$.)*

## Worked Example 4: Reordering Descending Powers and Negative Leading Term

Factorise completely:

(a) $15 + 2x - x^2$  
(b) $-10 + 3p + p^2$

**Solution:**

**(a)** Reorder into descending powers of $x$ first, then factor out $-1$:

$$15 + 2x - x^2 = -x^2 + 2x + 15$$

$$15 + 2x - x^2 = -(x^2 - 2x - 15)$$

Factorise $x^2 - 2x - 15$ ($-5$ and $+3$ multiply to $-15$ and add to $-2$):

$$15 + 2x - x^2 = -(x - 5)(x + 3)$$

**(b)** Reorder into descending powers of $p$:

$$-10 + 3p + p^2 = p^2 + 3p - 10$$

$$-10 + 3p + p^2 = (p + 5)(p - 2)$$

**Twin Practice Check:** Factorise $-x^2 + x + 12$. *(Step 1: $-(x^2 - x - 12)$, final answer: $-(x - 4)(x + 3)$.)*

## Watch Out: Common Mistakes

### Trap 1: Dropping the Extracted HCF From the Final Answer
- **Incorrect:** Factorising $2x^2 + 10x + 12$ by writing $2(x^2 + 5x + 6)$ and then writing only $(x + 3)(x + 2)$ as the final answer.
- **Correct:** Keep the $2$ in front on every line: $2(x + 3)(x + 2)$.
- **Why this happens:** Focusing so closely on the trinomial inside the bracket that the outside HCF gets left behind.

### Trap 2: Confusing Sign Rules When $c > 0$ vs. $c < 0$
- **Incorrect:** Factorising $x^2 - 5x + 6$ as $(x - 6)(x + 1)$ (which multiplies to $-6$, not $+6$!).
- **Correct:** Since $c = +6 > 0$ and $b = -5 < 0$, both signs must be negative: $(x - 3)(x - 2)$.
- **Why this happens:** Looking only at $6 - 1 = 5$ without checking that $(-6)(+1) = -6 \neq +6$. Always check the **Last** product by mental F-O-I-L!

### Trap 3: Failing to Reorder Into Descending Powers Before Factorising
- **Incorrect:** Trying to read $b$ and $c$ directly from $-10 + 3p + p^2$ without putting $p^2$ first.
- **Correct:** Always rewrite in standard form $p^2 + 3p - 10$ before selecting factor pairs.
- **Why this happens:** Treating the first number written ($-10$) as the leading term instead of the $p^2$ term.
