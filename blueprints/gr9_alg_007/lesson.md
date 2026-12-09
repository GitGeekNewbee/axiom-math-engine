# Common Bracket, Sign-Change and Grouping in Pairs

Sometimes the highest common factor is not a single monomial, but an entire **binomial bracket** like $(x + y)$ or $(a - 3b)$. When a $4$-term expression has no common factor across all four terms, we split it into two pairs, mini-factorise each pair, and extract the matching bracket. Work each intermediate step out neatly on pen and paper before typing your lines.

## Key Vocabulary (EFAL Key Cards)

- **Common Bracket Factorisation:** Extracting an identical binomial bracket shared by two terms: $a(x + y) + b(x + y) = (x + y)(a + b)$.
- **Sign-Change Rule:** Reversing a subtraction bracket flips the sign directly in front of it: $(b - a) = -(a - b)$. Note that **addition is commutative**, so $(b + a) = (a + b)$ requires **no** sign change!
- **Grouping in Pairs ("Divide and Conquer"):** A three-step method for $4$-term expressions with no overall HCF: group the first two terms and last two terms, mini-factorise each pair, and then big-factorise out the common bracket.
- **Commutative Factor Order:** Multiplying brackets in either order is algebraically identical: $(x + 3)(x - 2) = (x - 2)(x + 3)$.

## Core Rules and Step-by-Step Method

### 1. Extracting a Common Bracket
1. Underline the identical bracket shared by both terms.
2. Pull the common bracket to the front, and place the leftover outside terms inside a second bracket:
   $$a(x + y) + b(x + y) = (x + y)(a + b)$$
3. If one bracket is squared—such as $(x - 1)^2 - (x - 1)$—write it out as $(x - 1)(x - 1) - 1(x - 1)$ on paper first so you never lose the $-1$!

### 2. The Sign-Change Rule: $(b - a) = -(a - b)$
1. Check whether the two brackets are **additions** or **subtractions**:
   - **Addition:** $(m + n)$ and $(n + m)$ are already identical—just rewrite $(n + m)$ as $(m + n)$ with **no** sign change!
   - **Subtraction:** $(b - a)$ and $(a - b)$ are opposites. Rewrite $(b - a)$ as $-(a - b)$ and **reverse the sign outside** that term ($+$ becomes $-$, and $-$ becomes $+$).
2. Extract the matching bracket.

### 3. Grouping in Pairs (4-Term Expressions)
1. **Always check for an overall numerical/variable HCF across all 4 terms first!**
2. **Step 1 — Divide and Conquer:** Pair the first two terms and the last two terms.
3. **Step 2 — Mini-factorise:** Extract the HCF from each pair (if the third term is negative, take out a **negative** HCF from the second pair so the brackets match!).
4. **Step 3 — Big Factorise:** Extract the common bracket, then inspect both brackets to confirm no numerical HCF was left behind.

## Worked Example 1: Common Binomial Bracket and Squared Bracket

Factorise completely:

(a) $2x(a - 3b) - y(a - 3b)$  
(b) $(x - 1)^2 - (x - 1)$

**Solution:**

**(a)** Pull out the shared bracket $(a - 3b)$:

$$2x(a - 3b) - y(a - 3b) = (a - 3b)(2x - y)$$

**(b)** Rewrite $(x - 1)^2$ as $(x - 1)(x - 1)$ and include the invisible $-1$:

$$(x - 1)^2 - (x - 1) = (x - 1)(x - 1) - 1(x - 1)$$

$$(x - 1)^2 - (x - 1) = (x - 1)[(x - 1) - 1]$$

$$(x - 1)^2 - (x - 1) = (x - 1)(x - 2)$$

**Twin Practice Check:** Factorise $(x + 7)^2 - 2(x + 7)$. *(Step 1: $(x + 7)(x + 7 - 2)$, final answer: $(x + 7)(x + 5)$.)*

## Worked Example 2: Applying the Sign-Change Rule

Factorise completely:

(a) $x(a - b) + y(b - a)$  
(b) $5(x - 2) - a(2 - x)$

**Solution:**

**(a)** Replace $(b - a)$ with $-(a - b)$, flipping $+y$ to $-y$:

$$x(a - b) + y(b - a) = x(a - b) - y(a - b)$$

$$x(a - b) + y(b - a) = (a - b)(x - y)$$

**(b)** Replace $(2 - x)$ with $-(x - 2)$, flipping $-a$ to $+a$:

$$5(x - 2) - a(2 - x) = 5(x - 2) + a(x - 2)$$

$$5(x - 2) - a(2 - x) = (x - 2)(5 + a)$$

**Twin Practice Check:** Factorise $k(m - n) + 3(n - m)$. *(Step 1: $k(m - n) - 3(m - n)$, final answer: $(m - n)(k - 3)$.)*

## Worked Example 3: Grouping Four Terms in Pairs

Factorise completely: $x^2 + 3x - 2x - 6$

**Solution:**

1. Pair $(x^2 + 3x)$ and $(-2x - 6)$.
2. Mini-factorise $x$ from the first pair and $-2$ from the second pair:
   $$x^2 + 3x - 2x - 6 = x(x + 3) - 2(x + 3)$$
3. Extract the common bracket $(x + 3)$:
   $$x^2 + 3x - 2x - 6 = (x + 3)(x - 2)$$

**Twin Practice Check:** Factorise $ax + ay + bx + by$. *(Step 1: $a(x + y) + b(x + y)$, final answer: $(x + y)(a + b)$.)*

## Worked Example 4: Grouping With Overall HCF Check

Factorise completely: $4ax - 4bx + 6ay - 6by$

**Solution:**

Notice all four terms are even ($\text{HCF} = 2$), or extract $2$ after grouping:

$$4ax - 4bx + 6ay - 6by = 4x(a - b) + 6y(a - b)$$

$$4ax - 4bx + 6ay - 6by = (a - b)(4x + 6y)$$

Inspect $(4x + 6y)$: both terms still share a factor of $2$, so factor out $2$:

$$4ax - 4bx + 6ay - 6by = 2(a - b)(2x + 3y)$$

**Twin Practice Check:** Factorise $4ay^2 - 8a + 12by^2 - 24b$. *(Final answer: $4(y^2 - 2)(a + 3b)$.)*

## Watch Out: Common Mistakes

### Trap 1: Changing the Sign on an Addition Bracket $(a + b)$ vs. $(b + a)$
- **Incorrect:** Rewriting $m(m + n) - 8(n + m)$ as $m(m + n) + 8(m + n)$.
- **Correct:** Addition is commutative, so $(n + m) = (m + n)$ with **no** sign change: $m(m + n) - 8(m + n) = (m + n)(m - 8)$.
- **Why this happens:** Applying the subtraction sign-change rule $(b - a) = -(a - b)$ blindly to addition!

### Trap 2: Forgetting to Reverse the Outside Sign After Rewriting $(b - a)$
- **Incorrect:** Writing $5(x - 2) - a(2 - x) = 5(x - 2) - a(x - 2) = (x - 2)(5 - a)$.
- **Correct:** Reversing $(2 - x)$ to $(x - 2)$ flips $-a$ to $+a$, giving $(x - 2)(5 + a)$.
- **Why this happens:** Swapping the terms inside $(2 - x)$ without multiplying the outside coefficient by $-1$.

### Trap 3: Stopping After Pairing Without Extracting the Common Bracket
- **Incorrect:** Stopping at $x(x + 3) - 2(x + 3)$ and leaving a subtraction between two terms.
- **Correct:** Complete the final step to write a product of factors: $(x + 3)(x - 2)$.
- **Why this happens:** Forgetting that factorised form must be a single **product** with no outer $+$ or $-$ separating terms.
