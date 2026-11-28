# Simple Interest ($A = P(1 + in)$ and $SI = \frac{P \cdot r \cdot t}{100}$)

When you invest money in a savings account or take out a loan, the bank pays or charges **interest**. With **simple interest**, interest is calculated **only on the original amount** invested or borrowed—so you earn or pay the exact same Rand amount of interest every year.

## Key Vocabulary

- **Principal ($P$):** The original amount of money invested or borrowed.
- **Interest Rate ($r$ or $i$):** The annual percentage rate, written either as a percentage $r$ (such as $7,5\%$) or as a **decimal** $i = \frac{r}{100}$ (such as $0,075$). Notice the difference: *"p.a."* stands for *per annum* (per year).
- **Time Period ($n$ or $t$):** The duration of the investment or loan, measured in **years**. If given in months, always convert to years by dividing by $12$: $n = \frac{\text{months}}{12}$.
- **Simple Interest ($SI$ or $I$):** The extra interest money earned or paid: $SI = A - P$.
- **Accumulated / Final Amount ($A$):** The total money at the end of the period, combining the original Principal and the Simple Interest ($A = P + SI$).

## Core Rules and Step-by-Step Method

### 1. Choosing the Right Simple Interest Formula
- **Interest-only formula:** Use this when asked only for the interest earned or paid:
  $$SI = \frac{P \times r \times t}{100}$$
  *(Equivalently, $SI = P \times i \times n$, where $i = \frac{r}{100}$.)*
- **Final / Accumulated Amount formula:** Use this when asked for the total final amount $A$, or when solving backwards for $P$, $i$, or $n$:
  $$A = P(1 + in)$$
- **Connecting $A$, $P$, and $SI$:**
  $$A = P + SI \quad \text{and} \quad SI = A - P$$

### 2. Step-by-Step Method
1. **Build your Variable Ledger first:** Write $A =$, $P =$, $i =$, $n =$ (with `?` for the unknown).
2. **Convert units before substituting:**
   - Convert the percentage rate to a decimal: $i = \frac{r}{100}$ (for example, $7,5\% = 0,075$; $16\frac{1}{2}\% = 0,165$).
   - Convert any months to years: $n = \text{years} + \frac{\text{months}}{12}$.
3. **Substitute and follow BODMAS:** Inside $A = P(1 + in)$, **multiply $i \times n$ first**, add $1$, and then multiply by $P$.
4. **Solving backwards for $r$, $n$, or $P$:**
   - To find **$P$**: divide $A$ by $(1 + in)$, giving $P = \frac{A}{1 + in}$.
   - To find **$i$** or **$n$**: first divide both sides by $P$ ($\frac{A}{P} = 1 + in$), subtract $1$, and then divide by $n$ (to get $i$) or by $i$ (to get $n$). Finally, multiply $i$ by $100$ to write the rate as a percentage!

## Worked Example 1: Finding Interest Earned and Final Amount

(a) A student invests $\text{R}8\,000$ into a savings account that pays $6\%$ simple interest per annum. What is the interest earned and the final amount after $5$ years?  
(b) You invest $\text{R}50\,000$ for $6$ years at $7,5\%$ p.a. simple interest. Calculate the final accumulated amount.

**Solution:**

**(a)**

| Working Steps | Variable Ledger |
| :--- | :--- |
| **Step 1:** Calculate Simple Interest using $I = \frac{P \times r \times t}{100}$: | $P = \text{R}8\,000$ |
| $I = \frac{8\,000 \times 6 \times 5}{100}$ | $r = 6\%$ |
| $I = \text{R}2\,400$ | $t = 5\text{ years}$ |
| **Step 2:** Find the final amount using $A = P + I$: | $I = ?$ |
| $A = 8\,000 + 2\,400$ | $A = ?$ |
| $A = \text{R}10\,400$ | |

The student earns **$\text{R}2\,400$** in interest and has a final amount of **$\text{R}10\,400$**.

**(b)**

| Working Steps | Variable Ledger |
| :--- | :--- |
| **Step 1:** Write the formula and substitute: | $A = ?$ |
| $A = P(1 + in)$ | $P = \text{R}50\,000$ |
| $A = 50\,000(1 + (0,075)(6))$ | $i = 7,5\% = 0,075$ |
| $A = 50\,000(1 + 0,45)$ | $n = 6\text{ years}$ |
| $A = 50\,000(1,45)$ | |
| $A = \text{R}72\,500$ | |

You will have a total amount of **$\text{R}72\,500$**.

## Worked Example 2: Converting Months to Years

What is the final amount if $\text{R}1\,350$ is invested at $15\frac{1}{4}\%$ p.a. simple interest for $3\text{ years and } 2\text{ months}$?

**Solution:**

| Working Steps | Variable Ledger |
| :--- | :--- |
| **Step 1:** Convert the mixed percentage and months in the ledger: | $A = ?$ |
| **Step 2:** Substitute into $A = P(1 + in)$: | $P = \text{R}1\,350$ |
| $A = 1\,350\left(1 + (0,1525)\left(3\frac{2}{12}\right)\right)$ | $i = 15,25\% = 0,1525$ |
| $A = 1\,350\left(1 + 0,1525 \times \frac{38}{12}\right)$ | $n = 3\frac{2}{12}\text{ years} = \frac{38}{12}\text{ years}$ |
| $A = 2\,001,9375$ | |
| $A = \text{R}2\,001,94$ | |

The final amount after $3\text{ years and } 2\text{ months}$ is **$\text{R}2\,001,94$**.

## Worked Example 3: Solving Backwards for Interest Rate ($r$), Time ($n$), and Principal ($P$)

(a) Calculate the simple interest rate if $\text{R}5\,000$ is invested for $4$ years and the final amount received is $\text{R}6\,600$.  
(b) How many **months** will it take $\text{R}2\,400$ to earn $\text{R}360$ in simple interest at $12\%$ p.a.?  
(c) What principal amount $P$ must be invested at $8\%$ p.a. simple interest for $5$ years to accumulate to $\text{R}14\,000$?

**Solution:**

**(a)**

| Working Steps | Variable Ledger |
| :--- | :--- |
| $A = P(1 + in)$ | $A = \text{R}6\,600$ |
| $6\,600 = 5\,000(1 + 4i)$ | $P = \text{R}5\,000$ |
| $\frac{6\,600}{5\,000} = 1 + 4i$ | $i = ?$ |
| $1,32 = 1 + 4i$ | $n = 4\text{ years}$ |
| $0,32 = 4i$ | |
| $\frac{0,32}{4} = i$ | |
| $i = 0,08$ | |
| $r = 0,08 \times 100$ | |
| $r = 8\%$ | |

The simple interest rate is **$8\%$ per annum**.

**(b)**

| Working Steps | Variable Ledger |
| :--- | :--- |
| $SI = P \times i \times n$ | $SI = \text{R}360$ |
| $360 = (2\,400)(0,12)n$ | $P = \text{R}2\,400$ |
| $360 = 288n$ | $i = 12\% = 0,12$ |
| $\frac{360}{288} = n$ | $n = ?$ |
| $n = 1,25\text{ years}$ | |
| $\text{Months} = 1,25 \times 12$ | |
| $\text{Months} = 15\text{ months}$ | |

It will take **$15\text{ months}$** ($1\text{ year and } 3\text{ months}$).

**(c)**

| Working Steps | Variable Ledger |
| :--- | :--- |
| $A = P(1 + in)$ | $A = \text{R}14\,000$ |
| $14\,000 = P(1 + (0,08)(5))$ | $P = ?$ |
| $14\,000 = P(1,4)$ | $i = 0,08$ |
| $P = \frac{14\,000}{1,4}$ | $n = 5\text{ years}$ |
| $P = \text{R}10\,000$ | |

A principal amount of **$\text{R}10\,000$** must be invested.

## Watch Out: Common Mistakes

### Trap 1: Forgetting to Convert the Percentage Rate $r$ to a Decimal $i$
- **Incorrect:** Substituting $8$ instead of $0,08$ into $A = P(1 + in)$: $5\,000(1 + (8)(5)) = \text{R}205\,000$.
- **Correct:** Divide the percentage by $100$ first ($i = \frac{8}{100} = 0,08$): $5\,000(1 + (0,08)(5)) = \text{R}7\,000$.
- **Why this happens:** Mixing up the two formulas: $r$ (as a percentage) is only used when there is a $\div 100$ underneath ($\frac{Prt}{100}$). Inside $A = P(1 + in)$, $i$ **must** be a decimal!

### Trap 2: Confusing Interest Earned ($SI$) With the Final Amount ($A$)
- **Incorrect:** When asked for the **interest earned** on $\text{R}8\,000$ at $6\%$ for $5$ years, giving $\text{R}10\,400$ (which is $A$), or when asked for the **final amount**, giving $\text{R}2\,400$ (which is $SI$).
- **Correct:** Read carefully: $A = P + SI$ is the total final amount ($\text{R}10\,400$), whereas $SI = A - P$ is only the interest earned ($\text{R}2\,400$).
- **Why this happens:** Learners substitute into whichever formula they remember first without checking whether the question asks for *"interest only"* or *"final accumulated amount"*.

### Trap 3: Substituting Months Directly for $n$ Without Dividing by $12$
- **Incorrect:** Using $n = 15$ for $15\text{ months}$, or $n = 3,2$ for $3\text{ years and } 2\text{ months}$.
- **Correct:** Divide months by $12$: $15\text{ months} = \frac{15}{12} = 1,25\text{ years}$, and $3\text{ years and } 2\text{ months} = 3\frac{2}{12}\text{ years}$.
- **Why this happens:** Because the interest rate is *per annum* (per year), $n$ must always be in **years**—and a year has $12$ months, not $10$!
