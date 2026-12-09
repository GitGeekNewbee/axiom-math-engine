# Bounding Irrational Surds Between Consecutive Integers

An irrational square root such as $\sqrt{13}$ or $\sqrt{40}$ cannot be written as an exact whole number or fraction, and you are often asked to estimate its position **without a calculator**. By comparing it to the nearest perfect squares, you can find the exact two consecutive integers between which the irrational number lies.

## Key Vocabulary

- **Surd:** An unresolved root (such as $\sqrt{13}$, $\sqrt{40}$, or $\sqrt{98}$) whose value is an irrational number.
- **Radicand:** The number or expression sitting inside (underneath) a root sign. For example, in $\sqrt{13}$, the radicand is $13$.
- **Perfect Square:** A number formed by multiplying an integer by itself, such as $1, 4, 9, 16, 25, 36, 49, 64, 81, 100, 121, 144$.
- **Consecutive Integers:** Integers that follow directly one after the other on the number line without any gaps, such as $3$ and $4$, or $9$ and $10$.
- **Inequality Sign ($<$):** The symbol $<$ means **"is less than"**. When we write $3 < \sqrt{13} < 4$, we read it as "$3$ is less than $\sqrt{13}$, and $\sqrt{13}$ is less than $4$" — meaning $\sqrt{13}$ lies between $3$ and $4$.

## Core Rules and Step-by-Step Method

Keep the first twelve perfect squares ready in your memory:

| Base ($n$) | $1$ | $2$ | $3$ | $4$ | $5$ | $6$ | $7$ | $8$ | $9$ | $10$ | $11$ | $12$ |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Square ($n^2$)** | $1$ | $4$ | $9$ | $16$ | $25$ | $36$ | $49$ | $64$ | $81$ | $100$ | $121$ | $144$ |

To find between which two consecutive integers an irrational square root $\sqrt{n}$ lies, follow these three steps:

1. **Find the nearest perfect squares:** Identify the perfect square just smaller than $n$ and the perfect square just larger than $n$.
2. **Write the $\sqrt{\phantom{x}}$ sign around all three numbers:** Place them in order from smallest to largest using $<$ signs:
   $$\sqrt{\text{smaller perfect square}} < \sqrt{n} < \sqrt{\text{larger perfect square}}$$
3. **Simplify the perfect squares:** Take the square root of the outer two numbers to reveal the two consecutive integers:
   $$\text{lower integer} < \sqrt{n} < \text{upper integer}$$

## Worked Example 1: Bounding $\sqrt{13}$

Find between which two consecutive integers $\sqrt{13}$ lies.

**Solution:**

1. Look for the perfect squares directly below and above $13$. Since $3^2 = 9$ and $4^2 = 16$, the nearest perfect squares are $9$ and $16$.
2. Write the $\sqrt{\phantom{x}}$ sign over each number in order:
   $$\sqrt{9} < \sqrt{13} < \sqrt{16}$$
3. Simplify the perfect squares ($\sqrt{9} = 3$ and $\sqrt{16} = 4$):
   $$3 < \sqrt{13} < 4$$

Therefore, $\sqrt{13}$ lies between **$3$ and $4$** on the number line. (Notice that $13$ is slightly closer to $16$ than to $9$, so $\sqrt{13}$ sits just past halfway between $3$ and $4$.)

## Worked Example 2: Bounding $\sqrt{40}$ and $\sqrt{8}$

Determine between which two consecutive integers each surd lies:

(a) $\sqrt{40}$  
(b) $\sqrt{8}$

**Solution:**

**(a)** For $\sqrt{40}$:
- The nearest perfect squares around $40$ are $36$ ($6^2$) and $49$ ($7^2$).
- Write the square root inequality:
  $$\sqrt{36} < \sqrt{40} < \sqrt{49}$$
- Simplify the perfect squares:
  $$6 < \sqrt{40} < 7$$

Therefore, $\sqrt{40}$ lies between **$6$ and $7$**.

**(b)** For $\sqrt{8}$:
- The nearest perfect squares around $8$ are $4$ ($2^2$) and $9$ ($3^2$).
- Write the square root inequality:
  $$\sqrt{4} < \sqrt{8} < \sqrt{9}$$
- Simplify the perfect squares:
  $$2 < \sqrt{8} < 3$$

Therefore, $\sqrt{8}$ lies between **$2$ and $3$** (and sits very close to $3$, because $8$ is right next to $9$).

## Worked Example 3: Bounding $\sqrt{98}$ and $\sqrt{50}$

Determine between which two consecutive integers each surd lies:

(a) $\sqrt{98}$  
(b) $\sqrt{50}$

**Solution:**

**(a)** Since $9 \times 9 = 81$ and $10 \times 10 = 100$, the nearest perfect squares around $98$ are $81$ and $100$:

$$\sqrt{81} < \sqrt{98} < \sqrt{100}$$

$$9 < \sqrt{98} < 10$$

Therefore, $\sqrt{98}$ lies between **$9$ and $10$**.

**(b)** Since $7^2 = 49$ and $8^2 = 64$, the nearest perfect squares around $50$ are $49$ and $64$:

$$\sqrt{49} < \sqrt{50} < \sqrt{64}$$

$$7 < \sqrt{50} < 8$$

Therefore, $\sqrt{50}$ lies between **$7$ and $8$**.

## Watch Out: Common Mistakes

### Trap 1: Forgetting to Simplify the Outer Square Roots
- **Incorrect:** Answering that $\sqrt{40}$ lies between $36$ and $49$.
- **Correct:** $36 < 40 < 49$ compares the numbers *inside* the roots. You must take the square root of each perfect square: $\sqrt{36} = 6$ and $\sqrt{49} = 7$, so $\sqrt{40}$ lies between **$6$ and $7$**.
- **Why this happens:** Learners stop at Step 1 and read off the perfect squares instead of taking their square roots in Step 3.

### Trap 2: Using the Consecutive Integers Around the Radicand (Number Inside the Root) Instead of Perfect Squares
- **Incorrect:** Writing $12 < \sqrt{13} < 14$ and saying $\sqrt{13}$ lies between $12$ and $14$.
- **Correct:** $12$ and $14$ are not perfect squares, and $\sqrt{13}$ is nowhere near $12$. Always bracket $13$ between the **perfect squares** $9$ and $16$, giving $3 < \sqrt{13} < 4$.
- **Why this happens:** Learners confuse "between which two consecutive integers does $13$ lie" with "between which two consecutive integers does $\sqrt{13}$ lie".

### Trap 3: Reversing the Inequality Sign or Writing an Equals Sign Before the Inequality
- **Incorrect:** Writing $= 3 > \sqrt{13} > 4$.
- **Correct:** Write $3 < \sqrt{13} < 4$ with no $=$ sign in front.
- **Why this happens:** Some learners mix up $<$ ("less than") and $>$ ("greater than"). Check your sentence from left to right: $3$ is smaller than $\sqrt{13}$, and $\sqrt{13}$ is smaller than $4$, so the narrow point of $<$ always points towards the smaller number.
