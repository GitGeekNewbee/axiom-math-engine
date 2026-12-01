# Extending and Classifying Number Patterns

A number pattern (or sequence) follows a hidden rule from one term to the next. Before you can write an algebraic formula for a pattern, you must first **recognise** how the sequence grows or shrinks—by adding a constant difference, multiplying by a constant ratio, or following a special non-linear rule.

## Key Vocabulary (EFAL Key Cards)

- **Sequence:** An ordered list of numbers separated by semicolons (for example, $3; 7; 11; 15; \dots$).
- **Term ($T_n$):** One number in the sequence. $T_1$ is the first term, $T_2$ is the second term, and $T_n$ is the term in position $n$.
- **Linear (Constant Difference) Sequence:** A pattern where you add or subtract the **same number** ($d$) each time: $d = T_2 - T_1 = T_3 - T_2$.
- **Geometric (Constant Ratio) Sequence:** A pattern where you multiply or divide by the **same number** ($r$) each time: $r = \frac{T_2}{T_1} = \frac{T_3}{T_2}$.
- **Fibonacci-Style Sequence:** A pattern where each new term is found by **adding the previous two terms** together ($T_n = T_{n-1} + T_{n-2}$).

## Core Rules and Step-by-Step Method

Follow these steps whenever you analyse or extend a number pattern:

1. **Test for a constant difference first:** Calculate $T_2 - T_1$ and $T_3 - T_2$.
  - If the differences are equal, the sequence is **linear** with constant difference $d$. Add $d$ to the last given term to find the next term.
2. **If differences are not equal, test for a constant ratio:** Calculate $\frac{T_2}{T_1}$ and $\frac{T_3}{T_2}$.
  - If the ratios are equal, the sequence is **geometric** with constant ratio $r$. Multiply the last given term by $r$ to find the next term.
3. **If neither is constant, look for special rules:**
  - **Fibonacci-style:** Check if $T_1 + T_2 = T_3$ and $T_2 + T_3 = T_4$.
  - **Increasing differences:** Look at the pattern of the first differences themselves (for example, $+4; +6; +8; +10; \dots$).

## Worked Example 1: Extending Linear Sequences

Find the next term in each linear sequence:

(a) $4; 9; 14; 19; \dots$  
(b) $-5; -8; -11; -14; \dots$

**Solution:**

**(a)** Find the constant difference $d$:

$$d = 9 - 4$$

$$d = 5$$

Add $5$ to the last term $19$:

$$T_5 = 19 + 5$$

$$T_5 = 24$$

**(b)** Subtract carefully with negative integers:

$$d = -8 - (-5)$$

$$d = -3$$

Add $-3$ to the last term $-14$:

$$T_5 = -14 + (-3)$$

$$T_5 = -17$$

## Worked Example 2: Geometric Sequences and Classification

Find the next term in each sequence and classify it:

(a) $2; 6; 18; 54; \dots$  
(b) $81; 27; 9; 3; \dots$

**Solution:**

**(a)** Check the ratio between consecutive terms:

$$r = \frac{6}{2}$$

$$r = 3$$

Because $\frac{18}{6} = 3$ and $\frac{54}{18} = 3$, this is a **geometric** sequence.

$$T_5 = 54 \times 3$$

$$T_5 = 162$$

**(b)** Check the ratio when the terms shrink:

$$r = \frac{27}{81}$$

$$r = \frac{1}{3}$$

Multiply $3$ by $\frac{1}{3}$ (which is the same as dividing by $3$):

$$T_5 = 3 \times \frac{1}{3}$$

$$T_5 = 1$$

## Worked Example 3: Fibonacci-Style and Increasing-Difference Patterns

Find the next term in each non-linear sequence:

(a) $2; 5; 7; 12; 19; \dots$  
(b) $2; 6; 12; 20; 30; \dots$

**Solution:**

**(a)** Notice that $2 + 5 = 7$, $5 + 7 = 12$, and $7 + 12 = 19$. Add the last two terms:

$$T_6 = 12 + 19$$

$$T_6 = 31$$

**(b)** Look at the differences between consecutive terms: $6 - 2 = 4$, $12 - 6 = 6$, $20 - 12 = 8$, and $30 - 20 = 10$. The differences increase by $2$ each time, so the next difference is $10 + 2 = 12$:

$$T_6 = 30 + 12$$

$$T_6 = 42$$

## Watch Out: Common Mistakes

### Trap 1: Subtracting in the Wrong Order ($T_1 - T_2$)
- **Incorrect:** Finding $d$ for $-5; -8; -11; \dots$ as $-5 - (-8) = +3$.
- **Correct:** Always calculate $T_2 - T_1 = -8 - (-5) = -3$, so the sequence decreases by $3$.
- **Why this happens:** Subtracting backwards flips the sign of $d$. Always do **second term minus first term**.

### Trap 2: Assuming a Sequence Is Linear After Checking Only Two Terms
- **Incorrect:** Seeing $2; 6; 18; \dots$, noticing $6 - 2 = 4$, and writing $18 + 4 = 22$.
- **Correct:** Check $18 - 6 = 12 \neq 4$, then test the ratio $\frac{6}{2} = 3$ and $\frac{18}{6} = 3$, giving $18 \times 3 = 54$.
- **Why this happens:** Always verify at least **two** pairs of terms before deciding whether a pattern has a constant difference or a constant ratio.
