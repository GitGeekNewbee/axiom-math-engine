# Special Products: Squaring Binomials and Difference of Two Squares

Two binomial patterns occur so frequently in Grade 9 algebra and factorisation that you should recognise them on sight: **squaring a binomial** using **Square–Double–Square** (`S-D-S`) and multiplying **identical brackets with opposite signs** ("Twins With a Mood"), which creates a **Difference of Two Squares**.

## Key Vocabulary (EFAL Key Cards)

- **Square of a Binomial ($(T_1 \pm T_2)^2$):** A binomial multiplied by itself: $(T_1 \pm T_2)(T_1 \pm T_2)$. Its expansion always produces a **three-term** trinomial: $T_1^2 \pm 2(T_1)(T_2) + T_2^2$.
- **Square–Double–Square (`S-D-S`):** The classroom shortcut for squaring a binomial: **S**quare the first term, **D**ouble the product of the two terms (keeping the sign), and **S**quare the last term (always positive!).
- **Difference of Two Squares:** The two-term product $(a + b)(a - b) = a^2 - b^2$ formed when two brackets have identical terms except one has $+$ and the other has $-$ ("Twins With a Mood"). The middle Outer and Inner terms cancel out completely ($-ab + ab = 0$).

## Core Rules and Step-by-Step Method

### 1. Squaring a Binomial — Square–Double–Square (`S-D-S`)
For $(T_1 \pm T_2)^2$:
1. **Square the first term:** $T_1^2$ (remember to square the coefficient too: $(3x)^2 = 9x^2$).
2. **Double the product:** $\pm 2(T_1)(T_2)$ — keep the sign from inside the bracket!
3. **Square the last term:** $+T_2^2$ — the last term is **always positive**, even when the bracket has a minus sign!

### 2. Product of a Sum and Difference ("Twins With a Mood")
For $(a + b)(a - b)$ or $(a - b)(a + b)$:
1. Confirm the two brackets contain the **exact same** two terms with opposite middle signs.
2. Square the first term, write a **minus sign**, and square the second term:
   $$(a + b)(a - b) = a^2 - b^2$$

### 3. Negative Sign Outside a Special Product ($-(a - b)^2$)
**Keep brackets around the expanded special product first**, and only distribute the outer minus sign on the next line!

## Worked Example 1: Squaring Binomials Using `S-D-S`

Expand and simplify:

(a) $(x + 4)^2$  
(b) $(3x - 2)^2$  
(c) $(2x - y)^2$

**Solution:**

**(a)** Square $x$, double $x \times 4$ ($+8x$), square $4$ ($+16$):

$$(x + 4)^2 = x^2 + 8x + 16$$

**(b)** Square $3x$ ($9x^2$), double $(3x)(-2)$ ($-12x$), square $-2$ ($+4$):

$$(3x - 2)^2 = 9x^2 - 12x + 4$$

**(c)** Square $2x$ ($4x^2$), double $(2x)(-y)$ ($-4xy$), square $-y$ ($+y^2$):

$$(2x - y)^2 = 4x^2 - 4xy + y^2$$

**Twin Practice Check:** Expand $(2x + 3)^2$. *(Faded intermediate step: $(2x)^2 + 2(2x)(3) + 3^2$, final answer: $4x^2 + 12x + 9$.)*

## Worked Example 2: Product of a Sum and Difference

Expand and simplify:

(a) $(x + 7)(x - 7)$  
(b) $(3x - 4)(3x + 4)$  
(c) $(2a + 5b)(2a - 5b)$

**Solution:**

**(a)** Identical terms, opposite signs:

$$(x + 7)(x - 7) = x^2 - 49$$

**(b)** Square $3x$ and subtract the square of $4$:

$$(3x - 4)(3x + 4) = 9x^2 - 16$$

**(c)** Square $2a$ and subtract the square of $5b$:

$$(2a + 5b)(2a - 5b) = 4a^2 - 25b^2$$

**Twin Practice Check:** Expand $(4a - 3b)(4a + 3b)$. *(Faded intermediate step: $(4a)^2 - (3b)^2$, final answer: $16a^2 - 9b^2$.)*

## Worked Example 3: Minus Sign in Front of a Special Product

Simplify each expression in descending powers of $x$:

(a) $-(x - 5)^2$  
(b) $2[x - (x + 2)(x - 2)]$

**Solution:**

**(a)** Expand $(x - 5)^2$ inside brackets first, then distribute $-1$:

$$-(x - 5)^2 = -(x^2 - 10x + 25)$$

$$-(x - 5)^2 = -x^2 + 10x - 25$$

**(b)** Expand $(x + 2)(x - 2) = x^2 - 4$ inside brackets first, distribute $-1$, then distribute $2$:

$$2[x - (x + 2)(x - 2)] = 2[x - (x^2 - 4)]$$

$$2[x - (x + 2)(x - 2)] = 2(x - x^2 + 4)$$

$$2[x - (x + 2)(x - 2)] = -2x^2 + 2x + 8$$

**Twin Practice Check:** Simplify $-(x - 6)^2$. *(Faded intermediate step: $-(x^2 - 12x + 36)$, final answer: $-x^2 + 12x - 36$.)*

## Watch Out: Common Mistakes

### Trap 1: Dropping the Middle Term in $(x + a)^2 = x^2 + a^2$
- **Incorrect:** Writing $(x + 4)^2 = x^2 + 16$ or $(3x - 2)^2 = 9x^2 - 4$.
- **Correct:** Always include the doubled middle product: $(x + 4)^2 = x^2 + 8x + 16$ and $(3x - 2)^2 = 9x^2 - 12x + 4$.
- **Why this happens:** Exponents do **not** distribute across addition or subtraction! Squaring a binomial always produces **three** terms.

### Trap 2: Sign Errors on $-(a - b)^2$
- **Incorrect:** Bringing the minus sign inside the square to write $-(x - 5)^2 = (-x + 5)^2 = x^2 - 10x + 25$, or only negating $x^2$ to get $-x^2 - 10x + 25$.
- **Correct:** Expand inside brackets first ($-(x^2 - 10x + 25)$), then flip **every** sign to get $-x^2 + 10x - 25$.
- **Why this happens:** By BODMAS, the square comes **before** multiplying by $-1$ in front.
