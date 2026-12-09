# Prime Factorisation (Ladder Method), HCF and LCM

Prime numbers are the building blocks of all whole numbers. Once you know how to break any composite number down into its prime factors using the **Ladder Method**, finding the Highest Common Factor (HCF) and Lowest Common Multiple (LCM) of two or even three large numbers becomes fast, neat, and reliable.

## Key Vocabulary

- **Multiples ($M_n$):** Numbers found by multiplying a given number by natural numbers ($1; 2; 3; \dots$). For example, $M_8 = \{8; 16; 24; 32; \dots\}$ because $1 \times 8 = 8$, $2 \times 8 = 16$, $3 \times 8 = 24$, and so on.
- **Factors ($F_n$):** Numbers that divide into a given number evenly without leaving a remainder. **Important:** Always find factors in **pairs** so you do not miss any. For example, $F_{24} = \{1; 2; 3; 4; 6; 8; 12; 24\}$ (from $1 \times 24$, $2 \times 12$, $3 \times 8$, $4 \times 6$).
- **Prime Number:** A number with **only two factors**: $1$ and itself. The first five prime numbers are $2; 3; 5; 7; 11$.
- **Composite Number:** A number with **more than two factors**. The first five composite numbers are $4; 6; 8; 9; 10$.
- **Divisor:** The number you divide by in a division calculation. In the Ladder Method, each prime divisor is written in the left column.
- **Quotient:** The result you get after dividing one number by another. In the Ladder Method, each quotient is written underneath in the right column.
- **The Number $1$:** Note that $1$ is **neither** a prime number **nor** a composite number, because it only has one factor.
- **Prime Factorisation:** Breaking down a composite number into a unique product of prime numbers that multiply together to give the original number.
- **Highest Common Factor (HCF):** The largest whole number that divides into all the given numbers without a remainder.
- **Lowest Common Multiple (LCM):** The smallest positive whole number that all the given numbers divide into without a remainder.

## Core Rules and Step-by-Step Method

### 1. Prime Factorisation Using the Ladder Method
1. Write the number at the top right of a vertical ladder line.
2. **Start with the smallest prime factor** ($2$, then $3$, then $5$, then $7$, then $11$, then $13$, etc.) that divides into the number with no remainder.
3. Write that prime divisor on the left and the quotient underneath on the right.
4. Repeat until you reach **$1$** at the bottom of the ladder.
5. Write the prime factors on the left as a product in **exponential form** (for example, write $2 \times 2 \times 3 \times 3 \times 7$ in exponential form as $2^2 \times 3^2 \times 7$).

### 2. Classroom Memory Hooks: HCF vs. LCM
Once every number is prime-factorised and written in exponential form, compare the powers using these two memory hooks:

- **HCF:** *"Common factors, smallest power"*
  1. Find the prime factors of each number using the Ladder Method.
  2. Write each prime factorisation in exponential form (use an invisible exponent of $1$, such as $3^1$, where helpful).
  3. Identify **only the prime factors that appear in every number** (**common factors**), and choose the **lowest (smallest) exponent** for each.
  4. Multiply those chosen powers together to calculate the HCF.

- **LCM:** *"All unique factors, highest powers"*
  1. Find the prime factors of each number using the Ladder Method.
  2. Write each prime factorisation in exponential form.
  3. List **every unique prime number** that appears in *any* of the numbers (both common and other factors).
  4. Circle the **highest exponent** for each unique prime number.
  5. Multiply those chosen powers together to calculate the LCM.

## Worked Example 1: Prime Factorisation Using the Ladder Method

Write $252$ as a product of its prime factors in exponential form.

**Solution:**

Divide repeatedly starting with the smallest prime factor ($2$):

| Prime Divisor | Quotient |
| :---: | :---: |
| $2$ | $252$ |
| $2$ | $126$ |
| $3$ | $63$ |
| $3$ | $21$ |
| $7$ | $7$ |
| | $1$ |

List the prime divisors from the left column:

$$252 = 2 \times 2 \times 3 \times 3 \times 7$$

Write in exponential form:

$$252 = 2^2 \times 3^2 \times 7$$

## Worked Example 2: Finding Both the HCF and LCM of Two Numbers

Find the HCF and LCM of $24$ and $60$, and of $15$ and $40$.

**Solution:**

**(a) HCF of $24$ and $60$:**

Use the Ladder Method for each number:

- $24 \div 2 = 12$, $12 \div 2 = 6$, $6 \div 2 = 3$, $3 \div 3 = 1$, so:
  $$24 = 2^3 \times 3^1$$
- $60 \div 2 = 30$, $30 \div 2 = 15$, $15 \div 3 = 5$, $5 \div 5 = 1$, so:
  $$60 = 2^2 \times 3^1 \times 5^1$$

Apply the HCF rule (*"Common factors, smallest power"*):
- The primes common to **both** $24$ and $60$ are $2$ and $3$ ($5$ is not in $24$, so leave it out).
- Smallest power of $2$ is $2^2$; smallest power of $3$ is $3^1$.

$$\text{HCF} = 2^2 \times 3$$

$$\text{HCF} = 12$$

**(b) HCF and LCM of $15$ and $40$:**

Prime factorise both numbers:

$$15 = 3^1 \times 5^1$$

$$40 = 2^3 \times 5^1$$

For the **HCF** (*common factors, smallest power*): only $5$ appears in both lists, with smallest power $5^1$:

$$\text{HCF} = 5$$

For the **LCM** (*all unique factors, highest powers*): the unique primes are $2$, $3$, and $5$, with highest powers $2^3$, $3^1$, and $5^1$:

$$\text{LCM} = 2^3 \times 3 \times 5$$

$$\text{LCM} = 8 \times 3 \times 5$$

$$\text{LCM} = 120$$

## Worked Example 3: HCF and LCM of Three Numbers

(a) Find the HCF of $60$, $90$, and $150$.  
(b) Find the LCM of $10$, $15$, and $25$.  
(c) Find the HCF and LCM of $50$ and $120$.

**Solution:**

**(a)** Prime factorise $60$, $90$, and $150$:

$$60 = 2^2 \times 3^1 \times 5^1$$

$$90 = 2^1 \times 3^2 \times 5^1$$

$$150 = 2^1 \times 3^1 \times 5^2$$

All three primes ($2$, $3$, and $5$) appear in every number. Pick the **smallest power** of each ($2^1$, $3^1$, $5^1$):

$$\text{HCF} = 2 \times 3 \times 5$$

$$\text{HCF} = 30$$

**(b)** Prime factorise $10$, $15$, and $25$:

$$10 = 2^1 \times 5^1$$

$$15 = 3^1 \times 5^1$$

$$25 = 5^2$$

List **every unique prime** ($2$, $3$, and $5$) and pick the **highest power** of each ($2^1$, $3^1$, $5^2$):

$$\text{LCM} = 2^1 \times 3^1 \times 5^2$$

$$\text{LCM} = 2 \times 3 \times 25$$

$$\text{LCM} = 150$$

**(c)** Prime factorise $50$ and $120$:

$$50 = 2^1 \times 5^2$$

$$120 = 2^3 \times 3^1 \times 5^1$$

For the **HCF** (*common factors, smallest power*):

$$\text{HCF} = 2^1 \times 5^1$$

$$\text{HCF} = 10$$

For the **LCM** (*all unique factors, highest powers*):

$$\text{LCM} = 2^3 \times 3^1 \times 5^2$$

$$\text{LCM} = 8 \times 3 \times 25$$

$$\text{LCM} = 600$$

## Watch Out: Common Mistakes

### Trap 1: Mixing Up the HCF and LCM Power Rules
- **Incorrect:** Using the highest powers for HCF or the lowest powers for LCM (or leaving non-common factors out of the LCM, such as finding the LCM of $60 = 2^2 \times 3 \times 5$ and $80 = 2^4 \times 5$ as $8 \times 5 = 40$).
- **Correct:** For $60 = 2^2 \times 3 \times 5$ and $80 = 2^4 \times 5$:
  - Using the HCF rule (*common, smallest*):
    $$\text{HCF} = 2^2 \times 5$$
    $$\text{HCF} = 20$$
  - Using the LCM rule (*all unique factors, highest powers*):
    $$\text{LCM} = 2^4 \times 3 \times 5$$
    $$\text{LCM} = 240$$
  Notice that $40$ cannot even be a multiple of $60$!
- **Why this happens:** Learners reverse the two rules. Always do a quick sanity check: the **HCF** can never be larger than the smallest given number, and the **LCM** can never be smaller than the largest given number!

### Trap 2: Treating $1$ as a Prime Number or Leaving Composite Factors in the Ladder
- **Incorrect:** Dividing by $4$ or $6$ in the ladder (writing $24 = 4 \times 6$), or including $1$ in a prime factorisation ($15 = 1 \times 3 \times 5$).
- **Correct:** Only prime numbers ($2; 3; 5; 7; 11; \dots$) may sit on the left side of the ladder, and $1$ is never a prime factor. Thus $24 = 2^3 \times 3$ and $15 = 3 \times 5$.
- **Why this happens:** Learners use familiar times-table factors like $4$ or $6$ instead of dividing by the smallest prime factor, or mistakenly think $1$ is prime.

### Trap 3: Dropping a Factor When Listing Factors of a Composite Number
- **Incorrect:** Listing $F_{36} = \{1; 3; 4; 9; 12; 18; 36\}$ and missing $2$ and $6$.
- **Correct:** List factors in **pairs** from the outside inwards: $1 \times 36$, $2 \times 18$, $3 \times 12$, $4 \times 9$, $6 \times 6$, giving $F_{36} = \{1; 2; 3; 4; 6; 9; 12; 18; 36\}$.
- **Why this happens:** Jumping straight from $1$ to $3$ without checking $2$ causes missed factor pairs. Always test $1, 2, 3, 4, \dots$ in order until the pair meets in the middle.
