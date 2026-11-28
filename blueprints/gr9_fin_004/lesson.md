# Compound Interest ($A = P(1 + i)^n$) and Growth Comparison

Unlike simple interest—which calculates interest only on the original principal—**compound interest** calculates **"interest on interest"**. Each period's interest is added onto the accumulated total, so the money grows faster and faster over time in a curved growth pattern called **compound growth**.

## Key Vocabulary

- **Compound Interest ($CI$):** Interest calculated on the **accumulated amount** (the original principal plus all previously earned interest). We calculate the Rand interest earned as $CI = A - P$.
- **Compound Interest Formula:** $A = P(1 + i)^n$, where $A$ is the final accumulated amount, $P$ is the principal, $i = \frac{r}{100}$ is the interest rate per compounding period (as a decimal), and $n$ is the **total number of compounding periods**.
- **Compounded Annually:** Interest is added **once** a year ($i$ stays $\frac{r}{100}$, and $n$ equals the number of years).
- **Compounded Half-Yearly:** Interest is added **twice** a year (every $6$ months). Multiply the years $n$ by $2$, and divide the annual rate $i$ by $2$.

## Core Rules and Step-by-Step Method

### 1. Comparing Simple vs. Compound Growth
- **Simple Interest:** $A = P(1 + in)$ — adds the **same** Rand amount every year (straight-line growth).
- **Compound Interest:** $A = P(1 + i)^n$ — notice that $n$ is now an **exponent**! Over more than $1$ year at the same rate, compound interest always earns **more** than simple interest.

### 2. Step-by-Step Method
1. **Set up your Variable Ledger:** List $A =$, $P =$, $i =$, $n =$.
2. **Check the compounding frequency:**
   - **Annually:** $i = \frac{r}{100}$ and $n = \text{years}$.
   - **Half-yearly:** Divide $i$ by $2$ and multiply $n$ by $2$.
3. **Substitute into $A = P(1 + i)^n$:** Add $(1 + i)$ inside the bracket, raise it to the power $n$ first (BODMAS!), and then multiply by $P$.
4. **Find Compound Interest earned (when asked):**
   $$CI = A - P$$
5. **Round to two decimal places** (nearest cent) only at the very end.

## Worked Example 1: Annual Compounding and Compound Interest Earned

Invest $\text{R}5\,000$ at $8\%$ p.a. compounded annually for $5$ years.  
(a) Calculate the final accumulated amount $A$.  
(b) Calculate the compound interest earned ($CI$).

**Solution:**

| Working Steps | Variable Ledger |
| :--- | :--- |
| **(a)** Substitute into $A = P(1 + i)^n$: | $A = ?$ |
| $A = 5\,000(1 + 0,08)^5$ | $P = \text{R}5\,000$ |
| $A = 5\,000(1,08)^5$ | $i = 8\% = 0,08$ |
| $A = \text{R}7\,346,64$ | $n = 5\text{ years}$ |
| **(b)** Subtract $P$ from $A$ to find the interest earned: | $CI = ?$ |
| $CI = 7\,346,64 - 5\,000$ | |
| $CI = \text{R}2\,346,64$ | |

The final amount after $5$ years is **$\text{R}7\,346,64$**, and the compound interest earned is **$\text{R}2\,346,64$**.

## Worked Example 2: Comparing Simple Interest vs. Compound Interest

Compare the final amounts if $\text{R}5\,000$ is invested for $5$ years at $8\%$ p.a.:  
(a) using Simple Interest, and  
(b) using Compound Interest (compounded annually).  
Which option earns more, and by how much?

**Solution:**

| Working Steps | Variable Ledger |
| :--- | :--- |
| **(a)** Simple Interest: | $P = \text{R}5\,000$ |
| $A_{\text{SI}} = 5\,000(1 + (0,08)(5))$ | $i = 0,08$ |
| $A_{\text{SI}} = 5\,000(1,40)$ | $n = 5\text{ years}$ |
| $A_{\text{SI}} = \text{R}7\,000,00$ | $A_{\text{SI}} = ?$ |
| **(b)** Compound Interest (from Example 1): | $A_{\text{CI}} = ?$ |
| $A_{\text{CI}} = 5\,000(1 + 0,08)^5$ | |
| $A_{\text{CI}} = \text{R}7\,346,64$ | |
| **Difference:** $7\,346,64 - 7\,000,00 = \text{R}346,64$ | |

**Compound interest** is better and earns **$\text{R}346,64$ more** over the $5$ years.

## Worked Example 3: Half-Yearly Compounding Comparison

Which investment is better?  
(a) $\text{R}60\,000$ invested for $5$ years at $8\%$ p.a. simple interest, or  
(b) $\text{R}60\,000$ invested for $4$ years at $5\%$ p.a. compound interest, compounded half-yearly.

**Solution:**

| Working Steps | Variable Ledger |
| :--- | :--- |
| **(a)** Option A (Simple Interest): | Option A: $P = \text{R}60\,000$, $i = 0,08$, $n = 5$ |
| $A = 60\,000(1 + (0,08)(5))$ | Option B: $P = \text{R}60\,000$ |
| $A = \text{R}84\,000,00$ | $i = 5\% \div 2 = 2,5\% = 0,025$ |
| **(b)** Option B (Compound Interest, half-yearly): | $n = 4 \times 2 = 8\text{ periods}$ |
| $A = 60\,000(1 + 0,025)^8$ | |
| $A = 60\,000(1,025)^8$ | |
| $A = \text{R}73\,104,17$ | |

**Option A** ($\text{R}84\,000,00$) is the better investment because its higher rate ($8\%$) and longer term ($5$ years) beat Option B ($\text{R}73\,104,17$).

## Watch Out: Common Mistakes

### Trap 1: Using $A = P(1 + in)$ When the Question States "Compounded"
- **Incorrect:** Calculating $\text{R}5\,000$ at $8\%$ p.a. compounded annually for $5$ years as $5\,000(1 + (0,08)(5)) = \text{R}7\,000$.
- **Correct:** Whenever you see the word **compounded**, $n$ goes in the **exponent**: $5\,000(1 + 0,08)^5 = \text{R}7\,346,64$.
- **Why this happens:** Forgetting to look for the keyword *"simple"* vs. *"compounded"* causes learners to grab the wrong formula.

### Trap 2: Forgetting to Adjust Both $i$ and $n$ for Half-Yearly Compounding
- **Incorrect:** For $5\%$ p.a. compounded half-yearly for $4$ years, using $i = 0,05$ and $n = 4$ (or doubling $n = 8$ without halving $i$).
- **Correct:** For half-yearly compounding, **divide $i$ by $2$** ($0,05 \div 2 = 0,025$) **and multiply $n$ by $2$** ($4 \times 2 = 8$).
- **Why this happens:** Learners remember to double the number of periods ($n = 8$) but forget that each half-year only earns half of the annual rate!

### Trap 3: Multiplying $P$ by $(1 + i)$ Before Applying the Exponent $n$
- **Incorrect:** Calculating $(5\,000 \times 1,08)^5$ instead of $5\,000 \times (1,08)^5$.
- **Correct:** Follow BODMAS: compute $(1,08)^5$ **first**, and then multiply by $5\,000$.
- **Why this happens:** Leaving out brackets or typing left-to-right on a calculator raises $5\,000$ to the power $5$ too!
