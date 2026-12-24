# Extending and Classifying Number Patterns

A number pattern (or sequence) follows a hidden rule from one term to the next. In Grade 9 CAPS Mathematics, patterns appear both as **numeric lists** (separated by semicolons) and as **visual figures** built from matchsticks, square tiles, or dots. Before you write an algebraic formula, you must count carefully, recognise how the pattern grows or shrinks, and classify it accurately.

## Key Vocabulary (EFAL Key Cards)

- **Sequence:** An ordered list of numbers separated by semicolons (for example, $3; 7; 11; 15; \dots$).
- **Term ($T_n$):** One number in the sequence. $T_1$ is the first term (or Figure 1), $T_2$ is the second term (Figure 2), and $T_n$ is the term in position $n$.
- **Visual Pattern:** A sequence of diagrams (Figure 1, Figure 2, Figure 3, ...) made from matchsticks, tiles, or dots. Counting the items in each figure turns the diagram into a numeric sequence.
- **Linear (Constant Difference) Sequence:** A pattern where you add or subtract the **same number** ($d$) each time: $d = T_2 - T_1 = T_3 - T_2$.
- **Geometric (Constant Ratio) Sequence:** A pattern where you multiply or divide by the **same number** ($r$) each time: $r = \frac{T_2}{T_1} = \frac{T_3}{T_2}$.
- **Non-Linear (Neither) Sequence:** A pattern with neither a constant difference nor a constant ratio—such as triangular dots ($1; 3; 6; 10; \dots$), square tile grids ($1; 4; 9; 16; \dots$), increasing differences, or Fibonacci-style sums.

## Core Rules and Step-by-Step Method

Follow these steps whenever you analyse or extend a numeric or visual pattern:

1. **Convert visual figures into a sequence:** Count the matchsticks, tiles, or dots in Figure 1, Figure 2, and Figure 3 carefully and write them as $T_1; T_2; T_3; \dots$
2. **Test for a constant difference first:** Calculate $T_2 - T_1$ and $T_3 - T_2$.
   - If the differences are equal, the pattern is **linear** with constant difference $d$. Add $d$ to the last term to find the next figure or term.
3. **If differences are not equal, test for a constant ratio:** Calculate $\frac{T_2}{T_1}$ and $\frac{T_3}{T_2}$.
   - If the ratios are equal, the pattern is **geometric** with constant ratio $r$. Multiply the last term by $r$ to find the next term.
4. **If neither is constant, identify the non-linear structure:**
   - **Triangular dots or increasing differences:** Check how much the first difference grows each step (for example, $+2; +3; +4; \dots$ or $+3; +5; +7; \dots$).
   - **Square tile or dot grids:** Compare each figure's count against $1; 4; 9; 16; \dots$ ($n^2$).
   - **Fibonacci-style:** Check whether each term equals the sum of the two terms before it ($T_1 + T_2 = T_3$).

## Worked Example 1: Extending Linear Numeric and Visual Patterns

(a) Find the next term in the linear sequence $-5; -8; -11; -14; \dots$  
(b) A matchstick pattern of joined pentagons uses $5$ matchsticks in Figure 1, $9$ in Figure 2, and $13$ in Figure 3. How many matchsticks are needed for Figure 4?

**Solution:**

**(a)** Subtract carefully with negative integers:

$$d = -8 - (-5)$$

$$d = -3$$

Add $-3$ to the fourth term $-14$:

$$T_5 = -14 + (-3)$$

$$T_5 = -17$$

**(b)** List the visual counts as a sequence: $5; 9; 13; \dots$ Check consecutive differences: $9 - 5 = 4$ and $13 - 9 = 4$. The constant difference is $d = 4$, so Figure 4 adds $4$ more matchsticks:

$$T_4 = 13 + 4$$

$$T_4 = 17$$

## Worked Example 2: Geometric Sequences and Classification

Find the next term in each sequence and classify it:

(a) $2; 6; 18; 54; \dots$  
(b) $81; 27; 9; 3; \dots$

**Solution:**

**(a)** Check the ratio between consecutive terms:

$$r = \frac{6}{2}$$

$$r = 3$$

Because $\frac{18}{6} = 3$ and $\frac{54}{18} = 3$, this sequence has a **constant ratio** (geometric):

$$T_5 = 54 \times 3$$

$$T_5 = 162$$

**(b)** Check the ratio when terms shrink:

$$r = \frac{27}{81}$$

$$r = \frac{1}{3}$$

Multiply $3$ by $\frac{1}{3}$ (the same as dividing by $3$):

$$T_5 = 3 \times \frac{1}{3}$$

$$T_5 = 1$$

## Worked Example 3: Visual Non-Linear Patterns and Growing Differences

Find the next term in each non-linear pattern:

(a) A triangular dot pattern has $1$ dot in Figure 1, $3$ dots in Figure 2, and $6$ dots in Figure 3. How many dots are in Figure 4?  
(b) Find the next term in $2; 5; 7; 12; 19; \dots$

**Solution:**

**(a)** Look at the differences between consecutive figures: $3 - 1 = 2$ and $6 - 3 = 3$. Each new row adds $1$ more dot than before, so the next increase is $4$:

$$T_4 = 6 + 4$$

$$T_4 = 10$$

Because neither the differences ($2; 3; 4$) nor the ratios are constant, this visual pattern is classified as **Neither**.

**(b)** Notice that $2 + 5 = 7$, $5 + 7 = 12$, and $7 + 12 = 19$ (Fibonacci-style):

$$T_6 = 12 + 19$$

$$T_6 = 31$$

## Watch Out: Common Mistakes

### Trap 1: Subtracting in the Wrong Order ($T_1 - T_2$)
- **Incorrect:** Finding $d$ for $-5; -8; -11; \dots$ as $-5 - (-8) = +3$.
- **Correct:** Always calculate $T_2 - T_1 = -8 - (-5) = -3$, so the sequence decreases by $3$.
- **Why this happens:** Subtracting backwards flips the sign of $d$. Always do **second term minus first term**.

### Trap 2: Assuming a Visual or Numeric Pattern Is Linear After Checking Only Two Terms
- **Incorrect:** Seeing triangular dot figures $1; 3; 6; \dots$, noticing $3 - 1 = 2$, and predicting $6 + 2 = 8$.
- **Correct:** Check both pairs: $3 - 1 = 2$ and $6 - 3 = 3$. Because the differences grow ($+2; +3; +4$), Figure 4 has $6 + 4 = 10$ dots.
- **Why this happens:** Always verify at least **two** consecutive pairs before deciding whether a pattern has a constant difference, a constant ratio, or a growing difference.
