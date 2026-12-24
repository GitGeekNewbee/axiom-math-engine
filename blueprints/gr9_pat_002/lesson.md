# Finding the General Term ($T_n = dn + c$)

Once you recognise a linear sequence—whether written as numbers or drawn as matchsticks and dots—you should not have to count $50$ figures by hand to find Figure $50$. By deriving the **general term** $T_n = dn + c$, you create an algebraic formula that jumps straight to any figure or works backwards to find which figure uses a given number of matchsticks or dots.

## Key Vocabulary (EFAL Key Cards)

- **General Term ($T_n$):** An algebraic formula in terms of $n$ that calculates any term in the sequence directly.
- **Term Position / Figure Number ($n$):** The counting number showing a term's place in the sequence ($n = 1; 2; 3; \dots$). $n$ must always be a **positive integer**.
- **Constant Difference ($d$):** The fixed group added each step ($d = T_2 - T_1$), such as the extra matchsticks or dots added to build the next figure. It becomes the coefficient of $n$ in $T_n = dn + c$.
- **Adjustment Constant ($c$):** The fixed starting number (for example, the shared closing matchstick or fixed starting dots) added or subtracted after $dn$ so the formula matches Figure $1$ ($T_1$) when $n = 1$.

## Core Rules and Step-by-Step Method

Follow these three steps for **every** linear numeric or visual pattern:

1. **Step 1 — Find the constant difference $d$:**
   $$d = T_2 - T_1$$
2. **Step 2 — Substitute $T_1$ and $n = 1$ into $T_n = dn + c$ to solve for $c$:**
   $$T_1 = d(1) + c$$
3. **Step 3 — Write the general rule:**
   $$T_n = dn + c$$

- **To evaluate a specific term or figure ($T_k$):** Substitute $n = k$ into $T_n = dn + c$.
- **To find which term or figure equals a given total:** Set $T_n$ equal to the given total, isolate $dn$, and divide by $d$ to solve for $n$.

## Worked Example 1: Visual Matchstick and Dot Structure ($d$ vs $c$)

A visual pattern of joined squares made of matchsticks has $4$ matchsticks in Figure $1$, $7$ matchsticks in Figure $2$, and $10$ matchsticks in Figure $3$.  
(a) Determine the general rule $T_n = dn + c$.  
(b) How many matchsticks are needed for Figure $15$?  
(c) Which figure uses $31$ matchsticks?

**Solution:**

**(a)** Each new square shares one vertical side, so every new figure adds a **group of $3$ matchsticks** ($d = 7 - 4 = 3$), starting from **$1$ fixed closing stick** on the left ($c = 1$):

$$d = 7 - 4$$

$$d = 3$$

Substitute $T_1 = 4$ and $n = 1$:

$$4 = 3(1) + c$$

$$c = 1$$

$$T_n = 3n + 1$$

**(b)** Substitute $n = 15$:

$$T_{15} = 3(15) + 1$$

$$T_{15} = 46$$

**(c)** Set $T_n = 31$ and solve for $n$:

$$31 = 3n + 1$$

$$30 = 3n$$

$$n = 10$$

Figure **$10$** uses $31$ matchsticks.

## Worked Example 2: Negative Difference and Finding $T_{80}$

Consider the pattern $-5; -8; -11; -14; \dots$  
(a) Determine the general term $T_n$.  
(b) Determine the $80^{\text{th}}$ term ($T_{80}$).

**Solution:**

**(a)** Find $d$ and $c$:

$$d = -8 - (-5)$$

$$d = -3$$

Substitute $T_1 = -5$ and $n = 1$:

$$-5 = -3(1) + c$$

$$-5 + 3 = c$$

$$c = -2$$

$$T_n = -3n - 2$$

**(b)** Substitute $n = 80$ into $T_n = -3n - 2$:

$$T_{80} = -3(80) - 2$$

$$T_{80} = -240 - 2$$

$$T_{80} = -242$$

## Worked Example 3: Finding Which Term Equals a Given Value

In the sequence $3; 7; 11; 15; \dots$, the general term is $T_n = 4n - 1$. Which term in the sequence is equal to $119$?

**Solution:**

Substitute $T_n = 119$ into $T_n = 4n - 1$ and solve for $n$:

$$119 = 4n - 1$$

$$120 = 4n$$

$$n = 30$$

Therefore, the **$30^{\text{th}}$ term** ($T_{30}$) is equal to $119$.

## Watch Out: Common Mistakes

### Trap 1: Confusing $T_{80}$ (Find the Term) With $T_n = 80$ (Find $n$)
- **Incorrect:** Finding $T_{80}$ by solving $80 = -3n - 2$.
- **Correct:** "$80^{\text{th}}$ term" means $n = 80$, so substitute $80$ in place of $n$: $T_{80} = -3(80) - 2 = -242$.
- **Why this happens:** Mixing up the term's **position** ($n$) with the term's **value** ($T_n$).

### Trap 2: Setting $c = T_1$ Without Subtracting $d$
- **Incorrect:** Writing $T_n = 3n + 4$ for the square matchstick pattern $4; 7; 10; \dots$ because Figure $1$ has $4$ matchsticks.
- **Correct:** Check with $n = 1$: $3(1) + 4 = 7 \neq 4$. Always solve $T_1 = d(1) + c$ to get $c = 4 - 3 = 1$, giving $T_n = 3n + 1$.
- **Why this happens:** Confusing $c$ (the fixed starting constant before the first added group) with $T_1$ (the entire first figure).
