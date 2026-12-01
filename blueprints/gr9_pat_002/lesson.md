# Finding the General Term ($T_n = dn + c$)

Once you recognise a linear sequence, you should not have to list $100$ numbers by hand to find $T_{100}$. By finding the **general term** $T_n = dn + c$, you create a rule that jumps straight to any term in the sequence—or works backwards to find which position equals a given number.

## Key Vocabulary (EFAL Key Cards)

- **General Term ($T_n$):** An algebraic formula in terms of $n$ that calculates any term in the sequence directly.
- **Term Position ($n$):** The counting number showing a term's place in the sequence ($n = 1; 2; 3; \dots$). $n$ must always be a **positive integer**.
- **Constant Difference ($d$):** The fixed amount added each step ($d = T_2 - T_1$), which becomes the coefficient of $n$ in $T_n = dn + c$.
- **Adjustment Constant ($c$):** The fixed number added or subtracted after $dn$ so that the formula matches $T_1$ when $n = 1$.

## Core Rules and Step-by-Step Method

Follow these three steps for **every** linear sequence:

1. **Step 1 — Find the constant difference $d$:**
   $$d = T_2 - T_1$$
2. **Step 2 — Substitute $T_1$ and $n = 1$ into $T_n = dn + c$ to solve for $c$:**
   $$T_1 = d(1) + c$$
3. **Step 3 — Write the general rule:**
   $$T_n = dn + c$$

To find **which term** equals a value $k$, set $k = dn + c$, isolate $dn$, and solve for $n$.

## Worked Example 1: Finding $T_n = dn + c$ (Positive Difference)

Determine the general term $T_n$ of the sequence $5; 9; 13; 17; \dots$

**Solution:**

1. Find $d$:
   $$d = 9 - 5$$
   $$d = 4$$
2. Substitute $T_1 = 5$ and $n = 1$ into $T_n = dn + c$:
   $$5 = 4(1) + c$$
   $$c = 1$$
3. Write the general rule:
   $$T_n = 4n + 1$$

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
- **Incorrect:** Writing $T_n = 4n + 5$ for $5; 9; 13; 17; \dots$ because $T_1 = 5$.
- **Correct:** Check with $n = 1$: $4(1) + 5 = 9 \neq 5$. Always solve $T_1 = d(1) + c$ to get $c = 5 - 4 = 1$, giving $T_n = 4n + 1$.
- **Why this happens:** Confusing $c$ (the "$0^{\text{th}}$ term") with $T_1$ (the first term).
