# Scientific Notation

Scientists and economists often work with enormous numbers like $450\ 000\ 000$ or tiny decimals like $0{,}0000045$. **Scientific notation** writes any positive number neatly in the form $a \times 10^n$ so you can read its size immediately from the exponent $n$.

## Key Vocabulary (EFAL Key Cards)

- **Scientific Notation:** Writing a number in the form $a \times 10^n$, where $1 \le a < 10$ (the **mantissa** $a$ has exactly **one non-zero digit** before the decimal comma) and $n$ is an integer.
- **Standard Notation:** The ordinary way of writing a number (for example, $89\ 000$ or $0{,}0045$).
- **Mantissa ($a$):** The decimal factor in front of $\times 10^n$, which must always satisfy $1 \le a < 10$ (such as $4{,}5$, not $45$ or $0{,}45$).
- **Positive Exponent ($10^n, n > 0$):** Represents a **large** number greater than or equal to $10$ (comma shifts right to return to standard notation).
- **Negative Exponent ($10^{-n}, n > 0$):** Represents a **small** decimal between $0$ and $1$ (comma shifts left to return to standard notation).

## Core Rules and Step-by-Step Method

### 1. Standard Notation to Scientific Notation
1. **Place the decimal comma** immediately after the **first non-zero digit** (from the left) so that $1 \le a < 10$. Drop unnecessary trailing zeros at the end of a decimal.
2. **Count how many places** the decimal comma moved from its original position:
   - If the original number is **large ($\ge 10$)**, the exponent $n$ is **positive**.
   - If the original number is **small ($< 1$)**, the exponent $n$ is **negative**.
   - If the number is already between $1$ and $10$ (like $9$), the exponent is $0$: $9 \times 10^0$.

### 2. Scientific Notation to Standard Notation
1. Look at the sign of the exponent $n$:
   - **Positive $n$:** Move the decimal comma **$n$ places to the right** (adding zeros as placeholders where needed).
   - **Negative $n$:** Move the decimal comma **$|n|$ places to the left** (adding zeros after the decimal comma).

## Worked Example 1: Large Numbers to Scientific Notation and Back

(a) Write $560\ 000$ in scientific notation.  
(b) Write $450\ 000\ 000$ in scientific notation.  
(c) Convert $5{,}01 \times 10^7$ to standard notation.

**Solution:**

**(a)** Place the comma after the first non-zero digit ($5$ to get $5{,}6$). Counting from the end of $560\ 000$ back to $5{,}6$ is $5$ places:

$$560\ 000 = 5{,}6 \times 10^5$$

**(b)** Place the comma after $4$ ($4{,}5$). Counting from the end of $450\ 000\ 000$ back to $4{,}5$ is $8$ places:

$$450\ 000\ 000 = 4{,}5 \times 10^8$$

**(c)** Move the comma $7$ places to the right from $5{,}01$ (the digits $0$ and $1$ take $2$ places, followed by $5$ zeros):

$$5{,}01 \times 10^7 = 50\ 100\ 000$$

## Worked Example 2: Small Decimals ($< 1$) to Scientific Notation and Back

(a) Write $0{,}00032$ in scientific notation.  
(b) Write $0{,}0000045$ in scientific notation.  
(c) Convert $4{,}5 \times 10^{-3}$ to standard notation.

**Solution:**

**(a)** Move the comma right until it sits after $3$ ($3{,}2$). It jumps $4$ places, and since $0{,}00032 < 1$, the exponent is negative:

$$0{,}00032 = 3{,}2 \times 10^{-4}$$

**(b)** Move the comma right until it sits after $4$ ($4{,}5$). It jumps $6$ places:

$$0{,}0000045 = 4{,}5 \times 10^{-6}$$

**(c)** Move the comma $3$ places to the left from $4{,}5$:

$$4{,}5 \times 10^{-3} = 0{,}0045$$

## Worked Example 3: Zero Exponent and Decimal Shifting

Evaluate or convert each expression:

(a) $9 \times 10^0$  
(b) $1{,}005 \times 10^2$

**Solution:**

**(a)** Anything (non-zero) to the power of $0$ equals $1$:

$$9 \times 10^0 = 9 \times 1$$

$$9 \times 10^0 = 9$$

**(b)** Move the comma $2$ places to the right:

$$1{,}005 \times 10^2 = 100{,}5$$

## Watch Out: Common Mistakes

### Trap 1: Choosing a Mantissa Outside $[1; 10)$
- **Incorrect:** Writing $560\ 000$ as $56 \times 10^4$ or $0{,}56 \times 10^6$.
- **Correct:** $5{,}6 \times 10^5$.
- **Why this happens:** Scientific notation requires **strictly one non-zero digit** before the decimal comma ($1 \le a < 10$).

### Trap 2: Using a Positive Exponent for Decimals Less Than $1$
- **Incorrect:** Writing $0{,}00032 = 3{,}2 \times 10^4$.
- **Correct:** $0{,}00032 = 3{,}2 \times 10^{-4}$.
- **Why this happens:** Learners count $4$ jumps without checking that numbers smaller than $1$ always have a **negative** exponent!

### Trap 3: Counting Zeros Instead of Comma Jumps (Off-by-One Shift)
- **Incorrect:** Writing $560\ 000 = 5{,}6 \times 10^4$ (because there are $4$ zeros) or $0{,}00032 = 3{,}2 \times 10^{-3}$ (counting $3$ zeros after the comma).
- **Correct:** Count how many **places the decimal comma jumps**, not how many zeros you see!
