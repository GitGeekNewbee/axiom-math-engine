### `gr9_fin_001/lesson.md`
```markdown
# Profit, Loss, Discount and VAT ($15\%$)

Percentage calculations appear everywhere in South African commerce: shops mark up stock to make a profit, offer percentage discounts during sales, and add $15\%$ Value Added Tax (VAT) at the till. Knowing how to increase, decrease, and **reverse** a percentage accurately protects you from one of the biggest traps in Financial Mathematics.

## Key Vocabulary

- **Cost Price ($CP$):** The original price a business pays to buy or manufacture an item.
- **Selling Price ($SP$):** The price at which the business sells the item to a customer.
- **Profit and Loss:** If $SP > CP$, the business makes a **profit** ($\text{Profit} = SP - CP$). If $SP < CP$, the business suffers a **loss** ($\text{Loss} = CP - SP$).
- **Percentage Profit or Loss:** Profit or loss expressed as a percentage of the **cost price** ($CP$):
  $$\text{Percentage Profit or Loss} = \frac{\text{Profit or Loss}}{\text{Cost Price}} \times 100$$
- **Discount:** A percentage reduction subtracted from the marked price before you pay.
- **Value Added Tax (VAT):** A South African government tax of **$15\%$** added to the price of most goods and services. The price **excluding VAT** is $100\%$, and the price **including VAT** is $115\%$ (or $1,15$ times the original price).

## Core Rules and Step-by-Step Method

### 1. Percentage Increase and Adding $15\%$ VAT
To increase an original value by $p\%$, multiply by $\left(1 + \frac{p}{100}\right)$:

$$\text{New Value} = \text{Original Value} \times \left(1 + \frac{\%\text{ increase}}{100}\right)$$

For **$15\%$ VAT**, the multiplier is $1 + \frac{15}{100} = 1,15$:

$$\text{Price Including VAT} = \text{Price Excluding VAT} \times 1,15$$

### 2. Percentage Decrease and Discount
To decrease an original value by $p\%$, multiply by $\left(1 - \frac{p}{100}\right)$:

$$\text{New Value} = \text{Original Value} \times \left(1 - \frac{\%\text{ decrease}}{100}\right)$$

### 3. Reversing a Percentage Increase (Removing $15\%$ VAT)
When you are given the **final** VAT-inclusive price and asked to find the **original** price excluding VAT, you must **divide** by $\left(1 + \frac{15}{100}\right) = 1,15$:

$$\text{Original Value} = \frac{\text{Final Value}}{1 + \frac{\%\text{ increase}}{100}}$$

$$\text{Price Excluding VAT} = \frac{\text{Price Including VAT}}{1,15}$$

## Worked Example 1: Percentage Profit and Percentage Discount

(a) A trader buys a jacket for $\text{R}400$ and sells it for $\text{R}500$. Calculate the percentage profit.  
(b) A pair of sneakers marked at $\text{R}850$ is on sale at a $12\%$ discount. Calculate the sale price.

**Solution:**

**(a)**

| Working Steps | Variable Ledger |
| :--- | :--- |
| **Step 1:** Calculate the Rand profit: | $CP = \text{R}400$ |
| $\text{Profit} = 500 - 400$ | $SP = \text{R}500$ |
| $\text{Profit} = \text{R}100$ | $\text{Profit} = ?$ |
| **Step 2:** Divide profit by the **cost price** and multiply by $100$: | $\%\text{ Profit} = ?$ |
| $\%\text{ Profit} = \frac{100}{400} \times 100$ | |
| $\%\text{ Profit} = 25\%$ | |

The trader makes a **$25\%$ profit**.

**(b)**

| Working Steps | Variable Ledger |
| :--- | :--- |
| **Step 1:** Apply the percentage decrease formula: | $\text{Marked Price} = \text{R}850$ |
| $\text{Sale Price} = 850 \times \left(1 - \frac{12}{100}\right)$ | $\text{Discount} = 12\%$ |
| $\text{Sale Price} = 850 \times 0,88$ | $\text{Sale Price} = ?$ |
| $\text{Sale Price} = \text{R}748,00$ | |

The sale price of the sneakers is **$\text{R}748,00$**.

## Worked Example 2: Adding $15\%$ VAT to a Price

A bicycle costs $\text{R}2\,500$ excluding VAT. Calculate the price of the bicycle including $15\%$ VAT.

**Solution:**

| Working Steps | Variable Ledger |
| :--- | :--- |
| **Step 1:** Multiply by $\left(1 + \frac{15}{100}\right) = 1,15$: | $\text{Price (excl. VAT)} = \text{R}2\,500$ |
| $\text{Price (incl. VAT)} = 2\,500 \times 1,15$ | $\text{VAT rate} = 15\%$ |
| $\text{Price (incl. VAT)} = \text{R}2\,875,00$ | $\text{Price (incl. VAT)} = ?$ |

The price of the bicycle including VAT is **$\text{R}2\,875,00$**.

## Worked Example 3: Removing $15\%$ VAT From a VAT-Inclusive Price

A customer pays $\text{R}22\,425$ for a refrigerator, including $15\%$ VAT. Calculate the price of the refrigerator excluding VAT.

**Solution:**

| Working Steps | Variable Ledger |
| :--- | :--- |
| **Step 1:** Because $\text{R}22\,425$ already equals $115\%$, divide by $1,15$: | $\text{Price (incl. VAT)} = \text{R}22\,425$ |
| $\text{Price (excl. VAT)} = \frac{22\,425}{1 + \frac{15}{100}}$ | $\text{VAT rate} = 15\%$ |
| $\text{Price (excl. VAT)} = \frac{22\,425}{1,15}$ | $\text{Price (excl. VAT)} = ?$ |
| $\text{Price (excl. VAT)} = \text{R}19\,500,00$ | |

The price of the refrigerator excluding VAT is **$\text{R}19\,500,00$**. *(Check: $19\,500 \times 1,15 = 22\,425$!)*

## Watch Out: Common Mistakes

### Trap 1: Subtracting $15\%$ Directly to Remove VAT
- **Incorrect:** Removing $15\%$ VAT from $\text{R}22\,425$ by calculating $22\,425 \times \left(1 - \frac{15}{100}\right) = 22\,425 \times 0,85 = \text{R}19\,061,25$.
- **Correct:** $\frac{22\,425}{1,15} = \text{R}19\,500,00$.
- **Why this happens:** Adding $15\%$ takes $15\%$ of the **smaller** original price, whereas subtracting $15\%$ takes $15\%$ of the **larger** VAT-inclusive price—giving a number that is too small. You can prove this by checking forward: $19\,061,25 \times 1,15 = \text{R}21\,920,44 \neq \text{R}22\,425$. Always **divide** by $1,15$ to remove VAT!

### Trap 2: Dividing Profit or Loss by the Selling Price Instead of the Cost Price
- **Incorrect:** Calculating percentage profit on a $\text{R}400$ jacket sold for $\text{R}500$ as $\frac{100}{500} \times 100 = 20\%$.
- **Correct:** $\frac{100}{400} \times 100 = 25\%$.
- **Why this happens:** Percentage profit or loss is **always** measured against what the business originally paid—the **cost price** ($CP$), never the selling price ($SP$).

### Trap 3: Multiplying by $1,15$ Instead of Dividing by $1,15$
- **Incorrect:** Finding the original price before VAT for $\text{R}155\,250$ by doing $155\,250 \times 1,15 = \text{R}178\,537,50$.
- **Correct:** $\frac{155\,250}{1,15} = \text{R}135\,000,00$.
- **Why this happens:** When removing VAT, the price **excluding** VAT must always be **smaller** than the price including VAT!
```

### `gr9_fin_001/spec.json`
```json
{
  "node_id": "gr9_fin_001",
  "title": "Profit, Loss, Discount and VAT",
  "grade": 9,
  "term": 1,
  "topic": "Financial Mathematics",
  "generator_module": "generators.grade9.profit_loss_discount_vat",
  "working_mode": "single_answer",
  "mastery_streak_required": 5,
  "streak_reset_policy": "hard_reset",
  "review_reps_required": 2,
  "grading_mode": "per_task",
  "calculator_policy": "allowed",
  "difficulty_ladder": {
    "q1_q2_fluency": {
      "tasks": [
        {
          "task_id": "fin_add_vat_15_percent",
          "ui_input_type": "math_input",
          "grading_mode": "currency_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "price_excl": {"min": 200, "max": 4500, "step": 50},
            "price_incl": {"derived": "round(price_excl * 1.15, 2)"},
            "price_incl_sa": {"derived": "format_sa_decimal(price_incl, 2)"},
            "constraints": []
          },
          "prompt_template": "An item costs $\\text{R}[[price_excl]]$ excluding VAT. Calculate the price in Rands including $15\\%$ VAT.",
          "target_answer": "[[price_incl_sa]]",
          "variable_ledger_template": [
            "Price (excl. VAT) = R[[price_excl]]",
            "VAT rate = 15%",
            "Price (incl. VAT) = ?"
          ],
          "solution_steps_template": [
            "$\\text{Price (incl. VAT)} = [[price_excl]] \\times \\left(1 + \\frac{15}{100}\\right)$",
            "$\\text{Price (incl. VAT)} = [[price_excl]] \\times 1,15$",
            "$\\text{Price (incl. VAT)} = \\text{R}[[price_incl_sa]]$"
          ]
        },
        {
          "task_id": "fin_apply_percentage_discount",
          "ui_input_type": "math_input",
          "grading_mode": "currency_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "marked": {"min": 350, "max": 3200, "step": 50},
            "disc": {"choices": [10, 12, 15, 20, 25]},
            "factor_sa": {"derived": "format_sa_decimal(1 - disc / 100, 2)"},
            "sale": {"derived": "round(marked * (1 - disc / 100), 2)"},
            "sale_sa": {"derived": "format_sa_decimal(sale, 2)"},
            "constraints": []
          },
          "prompt_template": "A jacket marked at $\\text{R}[[marked]]$ is discounted by $[[disc]]\\%$. Calculate the new sale price in Rands.",
          "target_answer": "[[sale_sa]]",
          "variable_ledger_template": [
            "Marked price = R[[marked]]",
            "Discount = [[disc]]%",
            "Sale price = ?"
          ],
          "solution_steps_template": [
            "$\\text{Sale Price} = [[marked]] \\times \\left(1 - \\frac{[[disc]]}{100}\\right)$",
            "$\\text{Sale Price} = [[marked]] \\times [[factor_sa]]$",
            "$\\text{Sale Price} = \\text{R}[[sale_sa]]$"
          ]
        }
      ]
    },
    "q3_q4_standard": {
      "tasks": [
        {
          "task_id": "fin_percentage_profit_or_loss",
          "ui_input_type": "math_input",
          "grading_mode": "numeric_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.01},
          "parameters": {
            "cp": {"min": 200, "max": 1200, "step": 50},
            "pct": {"choices": [10, 15, 20, 25, 30, 35]},
            "outcome": {"choices": ["profit", "loss"]},
            "diff": {"derived": "int(round(cp * pct / 100))"},
            "sp": {"derived": "cp + diff if outcome == 'profit' else cp - diff"},
            "constraints": ["diff > 0", "sp > 0"]
          },
          "prompt_template": "A shopkeeper buys goods for $\\text{R}[[cp]]$ and sells them for $\\text{R}[[sp]]$. Calculate the percentage [[outcome]].",
          "target_answer": "[[pct]]",
          "variable_ledger_template": [
            "Cost Price (CP) = R[[cp]]",
            "Selling Price (SP) = R[[sp]]",
            "Amount of [[outcome]] = R[[diff]]",
            "Percentage [[outcome]] = ?"
          ],
          "solution_steps_template": [
            "$\\text{Amount of } [[outcome]] = [[diff]]$",
            "$\\%\\text{ } [[outcome]] = \\frac{[[diff]]}{[[cp]]} \\times 100$",
            "$\\%\\text{ } [[outcome]] = [[pct]]\\%$"
          ]
        },
        {
          "task_id": "fin_remove_vat_15_percent",
          "ui_input_type": "math_input",
          "grading_mode": "currency_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "price_excl": {"min": 1200, "max": 24000, "step": 200},
            "price_incl": {"derived": "round(price_excl * 1.15, 2)"},
            "price_incl_sa": {"derived": "format_sa_decimal(price_incl, 2).replace(',00', '')"},
            "price_excl_sa": {"derived": "format_sa_decimal(price_excl, 2)"},
            "constraints": []
          },
          "prompt_template": "A customer pays $\\text{R}[[price_incl_sa]]$ for an appliance, including $15\\%$ VAT. Calculate the price excluding VAT in Rands.",
          "target_answer": "[[price_excl_sa]]",
          "variable_ledger_template": [
            "Price (incl. VAT) = R[[price_incl_sa]]",
            "VAT rate = 15%",
            "Price (excl. VAT) = ?"
          ],
          "solution_steps_template": [
            "$\\text{Price (excl. VAT)} = \\frac{[[price_incl_sa]]}{1 + \\frac{15}{100}}$",
            "$\\text{Price (excl. VAT)} = \\frac{[[price_incl_sa]]}{1,15}$",
            "$\\text{Price (excl. VAT)} = \\text{R}[[price_excl_sa]]$"
          ]
        }
      ]
    },
    "q5_watch_out_trap": {
      "tasks": [
        {
          "task_id": "fin_remove_vat_trap_non_round",
          "ui_input_type": "math_input",
          "grading_mode": "currency_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "price_incl": {"min": 1450, "max": 28500, "step": 25},
            "price_excl": {"derived": "round(price_incl / 1.15, 2)"},
            "price_excl_sa": {"derived": "format_sa_decimal(price_excl, 2)"},
            "constraints": ["price_incl % 23 != 0"]
          },
          "prompt_template": "A television costs $\\text{R}[[price_incl]]$ including $15\\%$ VAT. Calculate the original price excluding VAT, rounded to two decimal places.",
          "target_answer": "[[price_excl_sa]]",
          "variable_ledger_template": [
            "Price (incl. VAT) = R[[price_incl]]",
            "VAT rate = 15%",
            "Price (excl. VAT) = ?"
          ],
          "solution_steps_template": [
            "Remember not to subtract $15\\%$ directly; divide by $1,15$ instead.",
            "$\\text{Price (excl. VAT)} = \\frac{[[price_incl]]}{1,15}$",
            "$\\text{Price (excl. VAT)} = \\text{R}[[price_excl_sa]]$"
          ]
        }
      ]
    }
  },
  "trap_diagnostics": [
    {
      "trap_id": "subtracted_15_percent_to_remove_vat",
      "applies_to_tasks": ["fin_remove_vat_15_percent", "fin_remove_vat_trap_non_round"],
      "trigger_condition": "abs(submitted_val - (price_incl * 0.85)) <= 0.10",
      "feedback": "Do not subtract 15% from the VAT-inclusive price! The VAT-inclusive price represents 115% of the original price, so divide by 1,15 instead of multiplying by 0,85."
    },
    {
      "trap_id": "multiplied_by_1_15_instead_of_dividing",
      "applies_to_tasks": ["fin_remove_vat_15_percent", "fin_remove_vat_trap_non_round"],
      "trigger_condition": "abs(submitted_val - (price_incl * 1.15)) <= 0.10",
      "feedback": "Check the direction! The price excluding VAT must be smaller than the price including VAT, so you should divide by 1,15 rather than multiply."
    },
    {
      "trap_id": "divided_profit_by_selling_price",
      "applies_to_tasks": ["fin_percentage_profit_or_loss"],
      "trigger_condition": "abs(submitted_val - ((diff / sp) * 100)) <= 0.10",
      "feedback": "Percentage profit or loss is always calculated as a percentage of the Cost Price (CP), not the Selling Price (SP)!"
    }
  ],
  "prerequisite_ids": ["gr9_rat_001"],
  "fire_credit_weights": {
    "gr9_rat_001": 0.25
  },
  "is_diagnostic_anchor": true
}
```

---

### `gr9_fin_002/lesson.md`
```markdown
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
| $r = 0,08 \times 100 = 8\%$ | |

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
```

### `gr9_fin_002/spec.json`
```json
{
  "node_id": "gr9_fin_002",
  "title": "Simple Interest",
  "grade": 9,
  "term": 1,
  "topic": "Financial Mathematics",
  "generator_module": "generators.grade9.simple_interest",
  "working_mode": "single_answer",
  "mastery_streak_required": 5,
  "streak_reset_policy": "hard_reset",
  "review_reps_required": 2,
  "grading_mode": "per_task",
  "calculator_policy": "allowed",
  "difficulty_ladder": {
    "q1_q2_fluency": {
      "tasks": [
        {
          "task_id": "si_find_final_amount_a",
          "ui_input_type": "math_input",
          "grading_mode": "currency_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "p": {"min": 2000, "max": 50000, "step": 1000},
            "r": {"choices": [6, 7.5, 8, 9, 10, 11, 12]},
            "n": {"min": 2, "max": 7, "step": 1},
            "r_sa": {"derived": "format_sa_decimal(r, 1).replace(',0', '')"},
            "i_dec": {"derived": "r / 100"},
            "i_sa": {"derived": "format_sa_decimal(i_dec, 3).rstrip('0').rstrip(',')"},
            "a_val": {"derived": "round(p * (1 + i_dec * n), 2)"},
            "a_sa": {"derived": "format_sa_decimal(a_val, 2)"},
            "constraints": []
          },
          "prompt_template": "You invest $\\text{R}[[p]]$ for $[[n]]$ years at $[[r_sa]]\\%$ per annum simple interest. Calculate the final accumulated amount in Rands.",
          "target_answer": "[[a_sa]]",
          "variable_ledger_template": [
            "A = ?",
            "P = R[[p]]",
            "i = [[r_sa]]% = [[i_sa]]",
            "n = [[n]] years"
          ],
          "solution_steps_template": [
            "$A = P(1 + in)$",
            "$A = [[p]](1 + ([[i_sa]])([[n]]))$",
            "$A = \\text{R}[[a_sa]]$"
          ]
        },
        {
          "task_id": "si_find_interest_only",
          "ui_input_type": "math_input",
          "grading_mode": "currency_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "p": {"min": 2000, "max": 18000, "step": 500},
            "r": {"min": 5, "max": 14, "step": 1},
            "t": {"min": 2, "max": 6, "step": 1},
            "si_val": {"derived": "round((p * r * t) / 100, 2)"},
            "si_sa": {"derived": "format_sa_decimal(si_val, 2)"},
            "constraints": []
          },
          "prompt_template": "A student invests $\\text{R}[[p]]$ in an account paying $[[r]]\\%$ simple interest per annum. Calculate only the total interest earned after $[[t]]$ years in Rands.",
          "target_answer": "[[si_sa]]",
          "variable_ledger_template": [
            "P = R[[p]]",
            "r = [[r]]%",
            "t = [[t]] years",
            "SI = ?"
          ],
          "solution_steps_template": [
            "$SI = \\frac{P \\times r \\times t}{100}$",
            "$SI = \\frac{([[p]])([[r]])([[t]])}{100}$",
            "$SI = \\text{R}[[si_sa]]$"
          ]
        }
      ]
    },
    "q3_q4_standard": {
      "tasks": [
        {
          "task_id": "si_solve_for_rate_r",
          "ui_input_type": "math_input",
          "grading_mode": "numeric_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.01},
          "parameters": {
            "p": {"min": 3000, "max": 12000, "step": 500},
            "r": {"min": 5, "max": 14, "step": 1},
            "n": {"min": 3, "max": 6, "step": 1},
            "i_dec": {"derived": "r / 100"},
            "i_sa": {"derived": "format_sa_decimal(i_dec, 2)"},
            "a_val": {"derived": "int(round(p * (1 + i_dec * n)))"},
            "ratio_sa": {"derived": "format_sa_decimal(round(a_val / p, 4), 4).rstrip('0').rstrip(',')"},
            "diff_sa": {"derived": "format_sa_decimal(round(a_val / p - 1, 4), 4).rstrip('0').rstrip(',')"},
            "constraints": ["(p * r * n) % 100 == 0"]
          },
          "prompt_template": "Calculate the annual simple interest rate (as a percentage) if $\\text{R}[[p]]$ is invested for $[[n]]$ years and accumulates to $\\text{R}[[a_val]]$.",
          "target_answer": "[[r]]",
          "variable_ledger_template": [
            "A = R[[a_val]]",
            "P = R[[p]]",
            "i = ?",
            "n = [[n]] years"
          ],
          "solution_steps_template": [
            "$A = P(1 + in)$",
            "$[[a_val]] = [[p]](1 + [[n]]i)$",
            "$\\frac{[[a_val]]}{[[p]]} = 1 + [[n]]i$",
            "$[[ratio_sa]] = 1 + [[n]]i$",
            "$[[diff_sa]] = [[n]]i$",
            "$i = [[i_sa]]$",
            "$r = [[r]]\\%$"
          ]
        },
        {
          "task_id": "si_solve_for_time_n",
          "ui_input_type": "math_input",
          "grading_mode": "numeric_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.01},
          "parameters": {
            "p": {"min": 4000, "max": 15000, "step": 1000},
            "r": {"choices": [8, 10, 12, 15]},
            "n": {"min": 2, "max": 7, "step": 1},
            "i_dec": {"derived": "r / 100"},
            "i_sa": {"derived": "format_sa_decimal(i_dec, 2)"},
            "a_val": {"derived": "int(round(p * (1 + i_dec * n)))"},
            "ratio_sa": {"derived": "format_sa_decimal(round(a_val / p, 4), 4).rstrip('0').rstrip(',')"},
            "diff_sa": {"derived": "format_sa_decimal(round(a_val / p - 1, 4), 4).rstrip('0').rstrip(',')"},
            "constraints": ["(p * r * n) % 100 == 0"]
          },
          "prompt_template": "How many years will it take $\\text{R}[[p]]$ to accumulate to $\\text{R}[[a_val]]$ at $[[r]]\\%$ per annum simple interest?",
          "target_answer": "[[n]]",
          "variable_ledger_template": [
            "A = R[[a_val]]",
            "P = R[[p]]",
            "i = [[i_sa]]",
            "n = ?"
          ],
          "solution_steps_template": [
            "$A = P(1 + in)$",
            "$[[a_val]] = [[p]](1 + [[i_sa]]n)$",
            "$[[ratio_sa]] = 1 + [[i_sa]]n$",
            "$[[diff_sa]] = [[i_sa]]n$",
            "$n = [[n]]\\text{ years}$"
          ]
        },
        {
          "task_id": "si_solve_for_principal_p",
          "ui_input_type": "math_input",
          "grading_mode": "currency_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "p": {"min": 3000, "max": 20000, "step": 500},
            "r": {"choices": [6, 8, 10, 12]},
            "n": {"min": 3, "max": 5, "step": 1},
            "i_dec": {"derived": "r / 100"},
            "i_sa": {"derived": "format_sa_decimal(i_dec, 2)"},
            "factor_sa": {"derived": "format_sa_decimal(1 + i_dec * n, 2)"},
            "a_val": {"derived": "int(round(p * (1 + i_dec * n)))"},
            "p_sa": {"derived": "format_sa_decimal(p, 2)"},
            "constraints": ["(p * r * n) % 100 == 0"]
          },
          "prompt_template": "What principal amount in Rands must be invested at $[[r]]\\%$ per annum simple interest for $[[n]]$ years to accumulate to $\\text{R}[[a_val]]$?",
          "target_answer": "[[p_sa]]",
          "variable_ledger_template": [
            "A = R[[a_val]]",
            "P = ?",
            "i = [[i_sa]]",
            "n = [[n]] years"
          ],
          "solution_steps_template": [
            "$A = P(1 + in)$",
            "$[[a_val]] = P(1 + ([[i_sa]])([[n]]))$",
            "$[[a_val]] = P([[factor_sa]])$",
            "$P = \\frac{[[a_val]]}{[[factor_sa]]}$",
            "$P = \\text{R}[[p_sa]]$"
          ]
        }
      ]
    },
    "q5_watch_out_trap": {
      "tasks": [
        {
          "task_id": "si_months_to_years_trap",
          "ui_input_type": "math_input",
          "grading_mode": "currency_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "p": {"min": 1200, "max": 6000, "step": 150},
            "r": {"choices": [10.5, 12.25, 15.25, 16.5]},
            "yrs": {"min": 2, "max": 4, "step": 1},
            "mths": {"choices": [2, 3, 4, 6, 8, 9]},
            "r_sa": {"derived": "format_sa_decimal(r, 2).rstrip('0').rstrip(',')"},
            "i_dec": {"derived": "r / 100"},
            "i_sa": {"derived": "format_sa_decimal(i_dec, 4).rstrip('0').rstrip(',')"},
            "n_exact": {"derived": "yrs + mths / 12"},
            "a_val": {"derived": "round(p * (1 + i_dec * n_exact), 2)"},
            "a_sa": {"derived": "format_sa_decimal(a_val, 2)"},
            "constraints": []
          },
          "prompt_template": "Calculate the final amount in Rands if $\\text{R}[[p]]$ is invested at $[[r_sa]]\\%$ per annum simple interest for $[[yrs]]$ years and $[[mths]]$ months. Round to two decimal places.",
          "target_answer": "[[a_sa]]",
          "variable_ledger_template": [
            "A = ?",
            "P = R[[p]]",
            "i = [[i_sa]]",
            "n = [[yrs]] + [[mths]]/12 years"
          ],
          "solution_steps_template": [
            "Convert months to years by dividing by $12$: $n = [[yrs]]\\frac{[[mths]]}{12}$.",
            "$A = P(1 + in)$",
            "$A = [[p]]\\left(1 + ([[i_sa]])\\left([[yrs]]\\frac{[[mths]]}{12}\\right)\\right)$",
            "$A = \\text{R}[[a_sa]]$"
          ]
        }
      ]
    }
  },
  "trap_diagnostics": [
    {
      "trap_id": "forgot_percent_to_decimal_in_a_formula",
      "applies_to_tasks": ["si_find_final_amount_a"],
      "trigger_condition": "abs(submitted_val - p * (1 + r * n)) <= 1.0",
      "feedback": "Always convert the percentage rate r into a decimal (i = r / 100) before substituting into A = P(1 + in)!"
    },
    {
      "trap_id": "returned_a_instead_of_si_or_vice_versa",
      "applies_to_tasks": ["si_find_final_amount_a", "si_find_interest_only"],
      "trigger_condition": "(task_id == 'si_find_interest_only' and abs(submitted_val - (p + si_val)) <= 0.05) or (task_id == 'si_find_final_amount_a' and abs(submitted_val - (a_val - p)) <= 0.05)",
      "feedback": "Check whether the question asked for the interest only (SI) or the final accumulated amount (A = P + SI)!"
    },
    {
      "trap_id": "decimal_months_used_instead_of_twelfths",
      "applies_to_tasks": ["si_months_to_years_trap"],
      "trigger_condition": "abs(submitted_val - round(p * (1 + i_dec * (yrs + mths / 10)), 2)) <= 0.05",
      "feedback": "Remember that there are 12 months in a year, not 10! Convert months to years using fractions of 12 (months / 12)."
    }
  ],
  "prerequisite_ids": ["gr9_fin_001"],
  "fire_credit_weights": {
    "gr9_fin_001": 0.25
  },
  "is_diagnostic_anchor": true
}
```

---

### `gr9_fin_003/lesson.md`
```markdown
# Hire Purchase Agreements

When someone buys a television, refrigerator, or cellphone on credit and pays it off in monthly instalments, they sign a **Hire Purchase (HP)** agreement. In South Africa, Hire Purchase loans **always** use **Simple Interest**, and interest is charged only on the **remaining balance** after subtracting the cash deposit.

## Key Vocabulary

- **Cash Price:** The full upfront price of the item if bought immediately with cash.
- **Deposit:** An upfront percentage (or fixed Rand amount) paid immediately at the till before the loan begins.
- **New Principal / Balance ($P$):** The loan amount still owed after subtracting the deposit from the cash price ($P = \text{Cash Price} - \text{Deposit}$).
- **Monthly Instalment:** The equal amount paid each month until the loan and its simple interest are completely paid off ($\text{Monthly Instalment} = \frac{A}{n \times 12}$).
- **Total HP Price Paid:** The total money the buyer ends up paying altogether, including the upfront deposit and all monthly instalments ($\text{Total HP Price} = \text{Deposit} + A$).
- **Extra Interest Paid:** The extra money paid because of financing ($\text{Extra Interest} = A - P$, which also equals $\text{Total HP Price} - \text{Cash Price}$).

## Core Rules and Step-by-Step Method

Follow these steps in order for **every** Hire Purchase problem:

1. **Calculate the Deposit:**
   $$\text{Deposit} = \frac{\%\text{ deposit}}{100} \times \text{Cash Price}$$
2. **Calculate the New Principal (Balance):** Subtract the deposit from the cash price:
   $$P = \text{Cash Price} - \text{Deposit}$$
3. **Calculate the Final Loan Amount ($A$) using Simple Interest:** Apply $A = P(1 + in)$ to the **balance $P$ only** (never to the original cash price!):
   $$A = P(1 + in)$$
4. **Calculate the Monthly Instalment:** Convert the loan years $n$ into months ($n \times 12$) and divide $A$ by the total number of months:
   $$\text{Monthly Instalment} = \frac{A}{n \times 12}$$
5. **Calculate Total HP Price Paid and Extra Interest Paid (when asked):**
   $$\text{Total HP Price} = \text{Deposit} + A$$
   $$\text{Extra Interest Paid} = A - P$$

## Worked Example 1: Standard Four-Step Hire Purchase Calculation

A young professional buys a television with a cash price of $\text{R}15\,000$ on a Hire Purchase agreement. He pays a $5\%$ deposit, and the balance is paid off over $4$ years at a simple interest rate of $11\%$ p.a. Calculate:  
(a) the deposit,  
(b) the balance financed,  
(c) the final loan amount to be paid, and  
(d) the monthly instalment.

**Solution:**

| Working Steps | Variable Ledger |
| :--- | :--- |
| **(a)** Calculate the $5\%$ deposit: | $\text{Cash Price} = \text{R}15\,000$ |
| $\text{Deposit} = \frac{5}{100} \times 15\,000$ | $\text{Deposit } \% = 5\%$ |
| $\text{Deposit} = \text{R}750$ | $\text{Deposit} = ?$ |
| **(b)** Subtract the deposit to get the new Principal $P$: | $P = ?$ |
| $P = 15\,000 - 750$ | $i = 11\% = 0,11$ |
| $P = \text{R}14\,250$ | $n = 4\text{ years} = 48\text{ months}$ |
| **(c)** Calculate $A$ on the balance $P$ using Simple Interest: | $A = ?$ |
| $A = P(1 + in)$ | $\text{Monthly Instalment} = ?$ |
| $A = 14\,250(1 + (0,11)(4))$ | |
| $A = 14\,250(1,44)$ | |
| $A = \text{R}20\,520$ | |
| **(d)** Divide $A$ by $4 \times 12 = 48\text{ months}$: | |
| $\text{Monthly Instalment} = \frac{20\,520}{48}$ | |
| $\text{Monthly Instalment} = \text{R}427,50$ | |

The deposit is **$\text{R}750$**, the balance is **$\text{R}14\,250$**, the final loan amount is **$\text{R}20\,520$**, and the monthly instalment is **$\text{R}427,50$**.

## Worked Example 2: Total HP Price Paid and Extra Interest Paid

Continuing from Worked Example 1, calculate:  
(a) the total Hire Purchase price paid for the television, and  
(b) the total interest paid on the Hire Purchase agreement.

**Solution:**

| Working Steps | Variable Ledger |
| :--- | :--- |
| **(a)** Add the upfront deposit back onto the final loan amount $A$: | $\text{Deposit} = \text{R}750$ |
| $\text{Total HP Price} = 750 + 20\,520$ | $A = \text{R}20\,520$ |
| $\text{Total HP Price} = \text{R}21\,270$ | $P = \text{R}14\,250$ |
| **(b)** Subtract the loan balance $P$ from $A$: | $\text{Cash Price} = \text{R}15\,000$ |
| $\text{Interest Paid} = 20\,520 - 14\,250$ | $\text{Total HP Price} = ?$ |
| $\text{Interest Paid} = \text{R}6\,270$ | $\text{Interest Paid} = ?$ |

*(Check: $\text{Total HP Price} - \text{Cash Price} = 21\,270 - 15\,000 = \text{R}6\,270$, which matches!)*

In total, he pays **$\text{R}21\,270$** for the television, which includes **$\text{R}6\,270$** in interest.

## Worked Example 3: Higher Interest Hire Purchase With Fractional Rounding

A smartphone has a cash price of $\text{R}9\,500$. A deposit of $10\%$ is required, and the balance is financed over $3$ years at a simple interest rate of $12\%$ p.a. Calculate the deposit, the final loan amount, and the monthly instalment (rounded to the nearest cent).

**Solution:**

| Working Steps | Variable Ledger |
| :--- | :--- |
| **Step 1:** Deposit: | $\text{Cash Price} = \text{R}9\,500$ |
| $\text{Deposit} = \frac{10}{100} \times 9\,500 = \text{R}950$ | $\text{Deposit} = ?$ |
| **Step 2:** New Principal $P$: | $P = ?$ |
| $P = 9\,500 - 950 = \text{R}8\,550$ | $i = 0,12$ |
| **Step 3:** Final Loan Amount $A$: | $n = 3\text{ years} = 36\text{ months}$ |
| $A = 8\,550(1 + (0,12)(3))$ | $A = ?$ |
| $A = 8\,550(1,36)$ | $\text{Monthly Instalment} = ?$ |
| $A = \text{R}11\,628,00$ | |
| **Step 4:** Monthly Instalment: | |
| $\text{Monthly Instalment} = \frac{11\,628}{36}$ | |
| $\text{Monthly Instalment} = \text{R}323,00$ | |

The deposit is **$\text{R}950$**, the final loan amount is **$\text{R}11\,628,00$**, and the monthly instalment is **$\text{R}323,00$**.

## Watch Out: Common Mistakes

### Trap 1: Calculating Interest on the Full Cash Price Instead of Subtracting the Deposit First
- **Incorrect:** Using $P = \text{R}15\,000$ in $A = P(1 + in)$ to get $15\,000(1,44) = \text{R}21\,600$.
- **Correct:** Subtract the deposit first ($P = 15\,000 - 750 = \text{R}14\,250$), then calculate $A = 14\,250(1,44) = \text{R}20\,520$.
- **Why this happens:** Skipping Step 2 charges the customer interest on money they already paid upfront as a deposit!

### Trap 2: Using Compound Interest Instead of Simple Interest
- **Incorrect:** Calculating $A = 14\,250(1 + 0,11)^4 = \text{R}21\,632,50$.
- **Correct:** Hire Purchase agreements **always** use Simple Interest: $A = 14\,250(1 + (0,11)(4)) = \text{R}20\,520$.
- **Why this happens:** Both formulas start with $A = P(\dots)$, so learners put $n$ in the exponent instead of multiplying $i \times n$ inside the bracket.

### Trap 3: Forgetting the Deposit When Calculating the Total HP Price Paid
- **Incorrect:** Saying the total HP price paid for the television is $\text{R}20\,520$ (which is only $A$, the loan repayments).
- **Correct:** $\text{Total HP Price} = \text{Deposit} + A = 750 + 20\,520 = \text{R}21\,270$.
- **Why this happens:** Because $A$ is called the "Final Amount" of the loan, learners forget that the customer also handed over the cash deposit on day one!
```

### `gr9_fin_003/spec.json`
```json
{
  "node_id": "gr9_fin_003",
  "title": "Hire Purchase Agreements",
  "grade": 9,
  "term": 1,
  "topic": "Financial Mathematics",
  "generator_module": "generators.grade9.hire_purchase",
  "working_mode": "multi_part_scenario",
  "mastery_streak_required": 3,
  "streak_reset_policy": "soft_decrement",
  "review_reps_required": 2,
  "grading_mode": "currency_rounded",
  "calculator_policy": "allowed",
  "difficulty_ladder": {
    "scenario_1_standard": {
      "tasks": [
        {
          "task_id": "hp_four_step_standard",
          "ui_input_type": "multi_part_inputs",
          "grading_mode": "currency_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "cash_price": {"min": 6000, "max": 20000, "step": 1000},
            "dep_pct": {"choices": [10, 15, 20]},
            "r": {"choices": [10, 12, 14, 15]},
            "years": {"min": 2, "max": 4, "step": 1},
            "months": {"derived": "years * 12"},
            "deposit": {"derived": "round(cash_price * dep_pct / 100, 2)"},
            "balance_p": {"derived": "round(cash_price - deposit, 2)"},
            "i_dec": {"derived": "r / 100"},
            "i_sa": {"derived": "format_sa_decimal(i_dec, 2)"},
            "final_a": {"derived": "round(balance_p * (1 + i_dec * years), 2)"},
            "monthly": {"derived": "round(final_a / months, 2)"},
            "deposit_sa": {"derived": "format_sa_decimal(deposit, 2)"},
            "balance_p_sa": {"derived": "format_sa_decimal(balance_p, 2)"},
            "final_a_sa": {"derived": "format_sa_decimal(final_a, 2)"},
            "monthly_sa": {"derived": "format_sa_decimal(monthly, 2)"},
            "constraints": ["round((balance_p * (1 + i_dec * years)) * 100) % months == 0"]
          },
          "prompt_template": "A customer buys a lounge suite with a cash price of $\\text{R}[[cash_price]]$ on a Hire Purchase agreement. She pays a $[[dep_pct]]\\%$ deposit, and the balance is financed over $[[years]]$ years at $[[r]]\\%$ per annum simple interest. Calculate in Rands: (a) the deposit, (b) the balance financed ($P$), (c) the final loan amount ($A$), and (d) the monthly instalment.",
          "target_answer": ["[[deposit_sa]]", "[[balance_p_sa]]", "[[final_a_sa]]", "[[monthly_sa]]"],
          "variable_ledger_template": [
            "Cash Price = R[[cash_price]]",
            "Deposit % = [[dep_pct]]%",
            "Deposit = ?",
            "Balance (P) = ?",
            "i = [[i_sa]]",
            "n = [[years]] years ([[months]] months)",
            "Final Loan Amount (A) = ?",
            "Monthly instalment = ?"
          ],
          "solution_steps_template": [
            "(a) $\\text{Deposit} = \\frac{[[dep_pct]]}{100} \\times [[cash_price]]$",
            "$\\text{Deposit} = \\text{R}[[deposit_sa]]$",
            "(b) $P = [[cash_price]] - [[deposit_sa]]$",
            "$P = \\text{R}[[balance_p_sa]]$",
            "(c) $A = P(1 + in)$",
            "$A = [[balance_p_sa]](1 + ([[i_sa]])([[years]]))$",
            "$A = \\text{R}[[final_a_sa]]$",
            "(d) $\\text{Monthly instalment} = \\frac{[[final_a_sa]]}{[[months]]}$",
            "$\\text{Monthly instalment} = \\text{R}[[monthly_sa]]$"
          ]
        }
      ]
    },
    "scenario_2_fractional_or_rounding": {
      "tasks": [
        {
          "task_id": "hp_rounding_monthly_instalment",
          "ui_input_type": "multi_part_inputs",
          "grading_mode": "currency_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "cash_price": {"min": 7500, "max": 24500, "step": 500},
            "dep_pct": {"choices": [5, 10, 12, 15]},
            "r": {"choices": [11, 13, 16, 17, 18]},
            "years": {"min": 3, "max": 5, "step": 1},
            "months": {"derived": "years * 12"},
            "deposit": {"derived": "round(cash_price * dep_pct / 100, 2)"},
            "balance_p": {"derived": "round(cash_price - deposit, 2)"},
            "i_dec": {"derived": "r / 100"},
            "i_sa": {"derived": "format_sa_decimal(i_dec, 2)"},
            "final_a": {"derived": "round(balance_p * (1 + i_dec * years), 2)"},
            "monthly": {"derived": "round(final_a / months, 2)"},
            "deposit_sa": {"derived": "format_sa_decimal(deposit, 2)"},
            "final_a_sa": {"derived": "format_sa_decimal(final_a, 2)"},
            "monthly_sa": {"derived": "format_sa_decimal(monthly, 2)"},
            "constraints": []
          },
          "prompt_template": "A television has a cash price of $\\text{R}[[cash_price]]$. A buyer signs a Hire Purchase agreement requiring a $[[dep_pct]]\\%$ deposit, with the remaining balance paid over $[[years]]$ years at $[[r]]\\%$ p.a. simple interest. Calculate in Rands (rounded to two decimal places): (a) the deposit, (b) the final loan amount ($A$), and (c) the monthly instalment.",
          "target_answer": ["[[deposit_sa]]", "[[final_a_sa]]", "[[monthly_sa]]"],
          "variable_ledger_template": [
            "Cash Price = R[[cash_price]]",
            "Deposit = ?",
            "P = R[[cash_price]] - Deposit",
            "i = [[i_sa]]",
            "n = [[years]] years ([[months]] months)",
            "A = ?",
            "Monthly instalment = ?"
          ],
          "solution_steps_template": [
            "(a) $\\text{Deposit} = \\frac{[[dep_pct]]}{100} \\times [[cash_price]]$",
            "$\\text{Deposit} = \\text{R}[[deposit_sa]]$",
            "(b) $P = [[cash_price]] - [[deposit_sa]]$",
            "$A = P(1 + ([[i_sa]])([[years]]))$",
            "$A = \\text{R}[[final_a_sa]]$",
            "(c) $\\text{Monthly instalment} = \\frac{[[final_a_sa]]}{[[months]]}$",
            "$\\text{Monthly instalment} = \\text{R}[[monthly_sa]]$"
          ]
        }
      ]
    },
    "scenario_3_exam_twist": {
      "tasks": [
        {
          "task_id": "hp_total_paid_and_extra_interest",
          "ui_input_type": "multi_part_inputs",
          "grading_mode": "currency_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "cash_price": {"min": 8000, "max": 22000, "step": 1000},
            "dep_pct": {"choices": [5, 10, 15]},
            "r": {"choices": [11, 12, 14, 15, 18]},
            "years": {"min": 3, "max": 4, "step": 1},
            "months": {"derived": "years * 12"},
            "deposit": {"derived": "round(cash_price * dep_pct / 100, 2)"},
            "balance_p": {"derived": "round(cash_price - deposit, 2)"},
            "i_dec": {"derived": "r / 100"},
            "i_sa": {"derived": "format_sa_decimal(i_dec, 2)"},
            "final_a": {"derived": "round(balance_p * (1 + i_dec * years), 2)"},
            "monthly": {"derived": "round(final_a / months, 2)"},
            "total_hp": {"derived": "round(deposit + final_a, 2)"},
            "extra_int": {"derived": "round(final_a - balance_p, 2)"},
            "deposit_sa": {"derived": "format_sa_decimal(deposit, 2)"},
            "balance_p_sa": {"derived": "format_sa_decimal(balance_p, 2)"},
            "final_a_sa": {"derived": "format_sa_decimal(final_a, 2)"},
            "monthly_sa": {"derived": "format_sa_decimal(monthly, 2)"},
            "total_hp_sa": {"derived": "format_sa_decimal(total_hp, 2)"},
            "extra_int_sa": {"derived": "format_sa_decimal(extra_int, 2)"},
            "constraints": []
          },
          "prompt_template": "A laptop with a cash price of $\\text{R}[[cash_price]]$ is bought on Hire Purchase with a $[[dep_pct]]\\%$ deposit and the balance financed over $[[years]]$ years at $[[r]]\\%$ p.a. simple interest. Calculate in Rands: (a) the monthly instalment, (b) the total HP price paid (including the deposit), and (c) the extra interest paid above the cash price.",
          "target_answer": ["[[monthly_sa]]", "[[total_hp_sa]]", "[[extra_int_sa]]"],
          "variable_ledger_template": [
            "Cash Price = R[[cash_price]]",
            "Deposit = R[[deposit_sa]]",
            "Balance (P) = R[[balance_p_sa]]",
            "Final Loan Amount (A) = R[[final_a_sa]]",
            "Monthly instalment = ?",
            "Total HP price = ?",
            "Extra interest paid = ?"
          ],
          "solution_steps_template": [
            "$\\text{Deposit} = \\text{R}[[deposit_sa]]$",
            "$P = [[cash_price]] - [[deposit_sa]]$",
            "$P = \\text{R}[[balance_p_sa]]$",
            "$A = [[balance_p_sa]](1 + ([[i_sa]])([[years]]))$",
            "$A = \\text{R}[[final_a_sa]]$",
            "(a) $\\text{Monthly instalment} = \\frac{[[final_a_sa]]}{[[months]]}$",
            "$\\text{Monthly instalment} = \\text{R}[[monthly_sa]]$",
            "(b) $\\text{Total HP Price} = [[deposit_sa]] + [[final_a_sa]]$",
            "$\\text{Total HP Price} = \\text{R}[[total_hp_sa]]$",
            "(c) $\\text{Extra Interest} = [[total_hp_sa]] - [[cash_price]]$",
            "$\\text{Extra Interest} = \\text{R}[[extra_int_sa]]$"
          ]
        }
      ]
    }
  },
  "trap_diagnostics": [
    {
      "trap_id": "did_not_subtract_deposit_before_interest",
      "applies_to_tasks": ["hp_four_step_standard", "hp_rounding_monthly_instalment", "hp_total_paid_and_extra_interest"],
      "trigger_condition": "abs(submitted_a - round(cash_price * (1 + i_dec * years), 2)) <= 0.10",
      "feedback": "Always subtract the deposit from the cash price first to find the balance P! Interest is never charged on the deposit you paid upfront."
    },
    {
      "trap_id": "used_compound_interest_for_hp",
      "applies_to_tasks": ["hp_four_step_standard", "hp_rounding_monthly_instalment", "hp_total_paid_and_extra_interest"],
      "trigger_condition": "abs(submitted_a - round(balance_p * ((1 + i_dec) ** years), 2)) <= 0.10",
      "feedback": "Hire Purchase agreements always use Simple Interest A = P(1 + in), never Compound Interest A = P(1 + i)^n!"
    },
    {
      "trap_id": "forgot_deposit_in_total_hp_price",
      "applies_to_tasks": ["hp_total_paid_and_extra_interest"],
      "trigger_condition": "abs(submitted_total_hp - final_a) <= 0.10",
      "feedback": "Remember that the Total HP Price includes both the final loan repayments (A) and the cash deposit paid at the start: Total HP = Deposit + A."
    }
  ],
  "prerequisite_ids": ["gr9_fin_002"],
  "fire_credit_weights": {
    "gr9_fin_002": 0.4
  },
  "is_diagnostic_anchor": false
}
```

---

### `gr9_fin_004/lesson.md`
```markdown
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
```

### `gr9_fin_004/spec.json`
```json
{
  "node_id": "gr9_fin_004",
  "title": "Compound Interest and Growth Comparison",
  "grade": 9,
  "term": 1,
  "topic": "Financial Mathematics",
  "generator_module": "generators.grade9.compound_interest",
  "working_mode": "single_answer",
  "mastery_streak_required": 5,
  "streak_reset_policy": "hard_reset",
  "review_reps_required": 2,
  "grading_mode": "per_task",
  "calculator_policy": "allowed",
  "difficulty_ladder": {
    "q1_q2_fluency": {
      "tasks": [
        {
          "task_id": "ci_annual_final_amount",
          "ui_input_type": "math_input",
          "grading_mode": "currency_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "p": {"min": 2000, "max": 25000, "step": 1000},
            "r": {"choices": [5, 6, 7, 8, 9, 10, 12]},
            "n": {"min": 2, "max": 6, "step": 1},
            "i_dec": {"derived": "r / 100"},
            "i_sa": {"derived": "format_sa_decimal(i_dec, 2)"},
            "a_val": {"derived": "round(p * ((1 + i_dec) ** n), 2)"},
            "a_sa": {"derived": "format_sa_decimal(a_val, 2)"},
            "constraints": []
          },
          "prompt_template": "Calculate the final accumulated amount in Rands if $\\text{R}[[p]]$ is invested for $[[n]]$ years at $[[r]]\\%$ per annum compounded annually.",
          "target_answer": "[[a_sa]]",
          "variable_ledger_template": [
            "A = ?",
            "P = R[[p]]",
            "i = [[i_sa]]",
            "n = [[n]] years"
          ],
          "solution_steps_template": [
            "$A = P(1 + i)^n$",
            "$A = [[p]](1 + [[i_sa]])^{[[n]]}$",
            "$A = \\text{R}[[a_sa]]$"
          ]
        },
        {
          "task_id": "ci_interest_earned",
          "ui_input_type": "math_input",
          "grading_mode": "currency_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "p": {"min": 3000, "max": 18000, "step": 1000},
            "r": {"choices": [6, 7, 8, 9, 10]},
            "n": {"min": 3, "max": 5, "step": 1},
            "i_dec": {"derived": "r / 100"},
            "i_sa": {"derived": "format_sa_decimal(i_dec, 2)"},
            "a_val": {"derived": "round(p * ((1 + i_dec) ** n), 2)"},
            "a_sa": {"derived": "format_sa_decimal(a_val, 2)"},
            "ci_val": {"derived": "round(a_val - p, 2)"},
            "ci_sa": {"derived": "format_sa_decimal(ci_val, 2)"},
            "constraints": []
          },
          "prompt_template": "An amount of $\\text{R}[[p]]$ is invested at $[[r]]\\%$ p.a. compounded annually for $[[n]]$ years. Calculate the compound interest earned (CI) in Rands.",
          "target_answer": "[[ci_sa]]",
          "variable_ledger_template": [
            "P = R[[p]]",
            "i = [[i_sa]]",
            "n = [[n]] years",
            "A = ?",
            "CI = ?"
          ],
          "solution_steps_template": [
            "$A = [[p]](1 + [[i_sa]])^{[[n]]}$",
            "$A = \\text{R}[[a_sa]]$",
            "$CI = A - P$",
            "$CI = [[a_sa]] - [[p]]$",
            "$CI = \\text{R}[[ci_sa]]$"
          ]
        }
      ]
    },
    "q3_q4_standard": {
      "tasks": [
        {
          "task_id": "ci_vs_si_identical_period_difference",
          "ui_input_type": "math_input",
          "grading_mode": "currency_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "p": {"min": 4000, "max": 20000, "step": 1000},
            "r": {"choices": [6, 8, 9, 10, 12]},
            "n": {"min": 3, "max": 6, "step": 1},
            "i_dec": {"derived": "r / 100"},
            "i_sa": {"derived": "format_sa_decimal(i_dec, 2)"},
            "a_si": {"derived": "round(p * (1 + i_dec * n), 2)"},
            "a_ci": {"derived": "round(p * ((1 + i_dec) ** n), 2)"},
            "diff": {"derived": "round(a_ci - a_si, 2)"},
            "a_si_sa": {"derived": "format_sa_decimal(a_si, 2)"},
            "a_ci_sa": {"derived": "format_sa_decimal(a_ci, 2)"},
            "diff_sa": {"derived": "format_sa_decimal(diff, 2)"},
            "constraints": []
          },
          "prompt_template": "Compare investing $\\text{R}[[p]]$ for $[[n]]$ years at $[[r]]\\%$ p.a. using Simple Interest versus Compound Interest (compounded annually). How many more Rands does Compound Interest yield?",
          "target_answer": "[[diff_sa]]",
          "variable_ledger_template": [
            "P = R[[p]]",
            "i = [[i_sa]]",
            "n = [[n]] years",
            "A (Simple) = ?",
            "A (Compound) = ?",
            "Difference = ?"
          ],
          "solution_steps_template": [
            "$A_{\\text{SI}} = [[p]](1 + ([[i_sa]])([[n]]))$",
            "$A_{\\text{SI}} = \\text{R}[[a_si_sa]]$",
            "$A_{\\text{CI}} = [[p]](1 + [[i_sa]])^{[[n]]}$",
            "$A_{\\text{CI}} = \\text{R}[[a_ci_sa]]$",
            "$\\text{Difference} = [[a_ci_sa]] - [[a_si_sa]]$",
            "$\\text{Difference} = \\text{R}[[diff_sa]]$"
          ]
        }
      ]
    },
    "q5_watch_out_trap": {
      "tasks": [
        {
          "task_id": "ci_half_yearly_compounding",
          "ui_input_type": "math_input",
          "grading_mode": "currency_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "p": {"min": 8000, "max": 60000, "step": 2000},
            "r": {"choices": [5, 6, 8, 10, 12]},
            "years": {"min": 2, "max": 5, "step": 1},
            "i_half": {"derived": "(r / 100) / 2"},
            "i_half_sa": {"derived": "format_sa_decimal(i_half, 3).rstrip('0').rstrip(',')"},
            "n_periods": {"derived": "years * 2"},
            "a_val": {"derived": "round(p * ((1 + i_half) ** n_periods), 2)"},
            "a_sa": {"derived": "format_sa_decimal(a_val, 2)"},
            "constraints": []
          },
          "prompt_template": "Invest $\\text{R}[[p]]$ at $[[r]]\\%$ per annum compounded half-yearly for $[[years]]$ years. Calculate the final amount in Rands.",
          "target_answer": "[[a_sa]]",
          "variable_ledger_template": [
            "A = ?",
            "P = R[[p]]",
            "i = [[r]]% / 2 = [[i_half_sa]]",
            "n = [[years]] x 2 = [[n_periods]] periods"
          ],
          "solution_steps_template": [
            "For half-yearly compounding, divide $i$ by $2$ and multiply $n$ by $2$.",
            "$A = [[p]](1 + [[i_half_sa]])^{[[n_periods]]}$",
            "$A = \\text{R}[[a_sa]]$"
          ]
        },
        {
          "task_id": "ci_vs_si_decision_comparison",
          "ui_input_type": "single_select_mcq",
          "grading_mode": "symbolic_exact",
          "rounding": null,
          "parameters": {
            "p": {"choices": [40000, 50000, 60000]},
            "r_si": {"choices": [8, 9, 10]},
            "n_si": {"choices": [5, 6]},
            "r_ci": {"choices": [5, 6]},
            "n_ci": {"choices": [4]},
            "a_si": {"derived": "round(p * (1 + (r_si / 100) * n_si), 2)"},
            "a_ci": {"derived": "round(p * ((1 + (r_ci / 100) / 2) ** (n_ci * 2)), 2)"},
            "a_si_sa": {"derived": "format_sa_decimal(a_si, 2)"},
            "a_ci_sa": {"derived": "format_sa_decimal(a_ci, 2)"},
            "winner": {"derived": "'Option A (Simple Interest)' if a_si > a_ci else 'Option B (Compound Interest)'"},
            "choices": ["Option A (Simple Interest)", "Option B (Compound Interest)"],
            "constraints": ["abs(a_si - a_ci) > 500"]
          },
          "prompt_template": "Which investment yields the larger final amount for $\\text{R}[[p]]$: Option A ($[[n_si]]$ years at $[[r_si]]\\%$ p.a. simple interest) or Option B ($[[n_ci]]$ years at $[[r_ci]]\\%$ p.a. compound interest, compounded half-yearly)?",
          "target_answer": "[[winner]]",
          "solution_steps_template": [
            "Option A: $A = \\text{R}[[a_si_sa]]$",
            "Option B: $A = \\text{R}[[a_ci_sa]]$",
            "Compare the two final amounts: [[winner]] is better."
          ]
        }
      ]
    }
  },
  "trap_diagnostics": [
    {
      "trap_id": "used_simple_interest_for_compounding",
      "applies_to_tasks": ["ci_annual_final_amount", "ci_interest_earned", "ci_half_yearly_compounding"],
      "trigger_condition": "abs(submitted_val - round(p * (1 + (r / 100) * n), 2)) <= 0.10",
      "feedback": "Notice the word 'compounded'! For compound interest, n must be an exponent: A = P(1 + i)^n, not A = P(1 + in)."
    },
    {
      "trap_id": "forgot_half_yearly_rate_or_period_adjustment",
      "applies_to_tasks": ["ci_half_yearly_compounding"],
      "trigger_condition": "abs(submitted_val - round(p * ((1 + r / 100) ** years), 2)) <= 0.10 or abs(submitted_val - round(p * ((1 + r / 100) ** (years * 2)), 2)) <= 0.10",
      "feedback": "For half-yearly compounding, remember both adjustments: divide the annual rate i by 2 AND multiply the number of years n by 2!"
    },
    {
      "trap_id": "returned_a_instead_of_ci",
      "applies_to_tasks": ["ci_interest_earned"],
      "trigger_condition": "abs(submitted_val - a_val) <= 0.05",
      "feedback": "You calculated the final accumulated amount A! Now subtract the original principal P to find only the compound interest earned (CI = A - P)."
    }
  ],
  "prerequisite_ids": ["gr9_fin_002"],
  "fire_credit_weights": {
    "gr9_fin_002": 0.3
  },
  "is_diagnostic_anchor": true
}
```

---

### `gr9_fin_005/lesson.md`
```markdown
# Exchange Rates and Foreign Currency Conversions

When South Africans travel overseas or shop online from international stores, they must convert between **South African Rands ($\text{R}$ / $\text{ZAR}$)** and foreign currencies such as **US Dollars ($\$$ / $\text{USD}$)**, **Euros (€ / $\text{EUR}$)**, or **British Pounds (£ / $\text{GBP}$)**. Knowing when to **multiply** and when to **divide** by the exchange rate prevents costly mistakes.

## Key Vocabulary

- **Exchange Rate:** The price of $1$ unit of one currency measured in another currency.
- **Direct Quote (Foreign to Rand):** Gives the Rand cost of $1$ foreign unit, such as $\$1 = \text{R}18,45$ or $£1 = \text{R}23,60$.
- **Inverse Quote (Rand to Foreign):** Gives the foreign value of $\text{R}1$, such as $\text{R}1 = \$0,054$ or $\text{R}1 = \$0,064$.
- **Currency Codes:** $\text{ZAR}$ (South African Rand, $\text{R}$), $\text{USD}$ (US Dollar, $\$$), $\text{EUR}$ (Euro, €), and $\text{GBP}$ (British Pound, £).

## Core Rules and Step-by-Step Method

Never guess whether to multiply or divide! Use the **"Unit $= 1$" Anchor Rule** or set up a **Direct Proportion** ($\frac{\text{Rands}}{\text{Foreign}}$):

### Method 1: The "Unit $= 1$" Anchor Rule
1. Look at whichever currency has the **$1$** next to it in the given rate (for example, $\text{R}1 = \$0,064$ or $\$1 = \text{R}18,45$).
2. **Converting FROM the "$1$" currency to the other currency:** **Multiply** by the exchange rate.
   - Example: Given $\text{R}1 = \$0,064$, converting $\text{R}12\,000$ to Dollars starts from the $\text{R}1$ side $\rightarrow 12\,000 \times 0,064 = \$768,00$.
   - Example: Given $\$1 = \text{R}18,45$, converting $\$500$ to Rands starts from the $\$1$ side $\rightarrow 500 \times 18,45 = \text{R}9\,225,00$.
3. **Converting TO the "$1$" currency from the other currency:** **Divide** by the exchange rate.
   - Example: Given $\text{R}1 = \$0,064$, converting $\$500$ to Rands goes towards the $\text{R}1$ side $\rightarrow \frac{500}{0,064} = \text{R}7\,812,50$.
   - Example: Given $\$1 = \text{R}18,45$, converting $\text{R}18\,450$ to Dollars goes towards the $\$1$ side $\rightarrow \frac{18\,450}{18,45} = \$1\,000,00$.

### Method 2: Direct Proportion Check ($\frac{\text{Rands}}{\text{Foreign}}$)
Set up equal fractions with matching rows and cross-multiply. Your answer will always match Method 1!

## Worked Example 1: Using an Inverse Quote ($\text{R}1 = \$0,064$)

Given the exchange rate $\text{R}1,00 = \$0,064$:  
(a) If you have $\text{R}12\,000$, how many US Dollars ($\$$) can you buy?  
(b) A television costs $\$500$. What is the price in Rands?

**Solution:**

**(a)**

| Working Steps | Variable Ledger |
| :--- | :--- |
| **Step 1:** We start with Rands (the "$1$" side), so **multiply**: | Rate: $\text{R}1,00 = \$0,064$ |
| $\text{Amount in } \$ = 12\,000 \times 0,064$ | $\text{Rands} = \text{R}12\,000$ |
| $\text{Amount in } \$ = \$768,00$ | $\text{Dollars} = ?$ |

You can buy **$\$768,00$**.

**(b)**

| Working Steps | Variable Ledger |
| :--- | :--- |
| **Step 1:** We convert from Dollars back to Rands (towards the "$1$" side), so **divide**: | Rate: $\text{R}1,00 = \$0,064$ |
| $\text{Price in Rands} = \frac{500}{0,064}$ | $\text{Dollars} = \$500$ |
| $\text{Price in Rands} = \text{R}7\,812,50$ | $\text{Rands} = ?$ |

*(Alternatively, first find the Rand value of $\$1$: $\frac{\text{R}1,00}{0,064} = \text{R}15,625$, then multiply $500 \times 15,625 = \text{R}7\,812,50$.)*

The television costs **$\text{R}7\,812,50$**.

## Worked Example 2: Using a Direct Quote ($\$1 = \text{R}18,45$ and $€1 = \text{R}20,10$)

(a) Given $\$1 = \text{R}18,45$, how much does a pair of headphones costing $\$120$ cost in Rands?  
(b) Given $€1 = \text{R}20,10$, how many Euros can a tourist buy with $\text{R}15\,075$?

**Solution:**

**(a)**

| Working Steps | Variable Ledger |
| :--- | :--- |
| **Step 1:** Starting from the $\$1$ side, **multiply**: | Rate: $\$1 = \text{R}18,45$ |
| $\text{Cost in Rands} = 120 \times 18,45$ | $\text{Dollars} = \$120$ |
| $\text{Cost in Rands} = \text{R}2\,214,00$ | $\text{Rands} = ?$ |

The headphones cost **$\text{R}2\,214,00$**.

**(b)**

| Working Steps | Variable Ledger |
| :--- | :--- |
| **Step 1:** Converting towards the $€1$ side, **divide**: | Rate: $€1 = \text{R}20,10$ |
| $\text{Amount in Euros} = \frac{15\,075}{20,10}$ | $\text{Rands} = \text{R}15\,075$ |
| $\text{Amount in Euros} = €750,00$ | $\text{Euros} = ?$ |

The tourist can buy **$€750,00$**.

## Worked Example 3: Comparing Direct Quotes Between Currencies

A textbook costs $£45$ in London or $\$58$ in New York. Given $£1 = \text{R}23,60$ and $\$1 = \text{R}18,45$, which option is cheaper in Rands, and by how much?

**Solution:**

| Working Steps | Variable Ledger |
| :--- | :--- |
| **Step 1:** Convert $£45$ to Rands: | $£1 = \text{R}23,60$, Price $= £45$ |
| $\text{London price} = 45 \times 23,60$ | $\$1 = \text{R}18,45$, Price $= \$58$ |
| $\text{London price} = \text{R}1\,062,00$ | Difference $= ?$ |
| **Step 2:** Convert $\$58$ to Rands: | |
| $\text{New York price} = 58 \times 18,45$ | |
| $\text{New York price} = \text{R}1\,070,10$ | |
| **Step 3:** Subtract to find the difference: | |
| $\text{Difference} = 1\,070,10 - 1\,062,00$ | |
| $\text{Difference} = \text{R}8,10$ | |

The **London price (£45)** is cheaper by **$\text{R}8,10$**.

## Watch Out: Common Mistakes

### Trap 1: Multiplying When You Should Divide (and Vice Versa)
- **Incorrect:** Given $\text{R}1 = \$0,064$, converting $\$500$ to Rands by multiplying $500 \times 0,064 = \text{R}32,00$.
- **Correct:** $\frac{500}{0,064} = \text{R}7\,812,50$.
- **Why this happens:** Memorising "Rands to Dollars = multiply" fails whenever the exchange rate is written the other way around ($\$1 = \text{R}18,45$ vs. $\text{R}1 = \$0,054$). Always do a **sanity check**: one US Dollar is worth roughly $\text{R}15$–$\text{R}19$, so $\$500$ must equal **thousands** of Rands, never $\text{R}32$!

### Trap 2: Rounding an Intermediate Inverse Rate Too Early
- **Incorrect:** Converting $\text{R}1 = \$0,054$ to $\$1 = \frac{1}{0,054} \approx \text{R}18,52$ and multiplying by $1\,000$ to get $\text{R}18\,520,00$ instead of $\frac{1\,000}{0,054} = \text{R}18\,518,52$.
- **Correct:** Divide directly by $0,054$ ($\frac{1\,000}{0,054} = \text{R}18\,518,52$) so you do not introduce a rounding error.
- **Why this happens:** Rounding the reciprocal $\frac{1}{0,054}$ before multiplying shifts the answer by more than a Rand!

### Trap 3: Comparing Foreign Prices Without Converting to the Same Currency
- **Incorrect:** Saying $£45$ is cheaper than $\$58$ simply because $45 < 58$.
- **Correct:** Convert both amounts to Rands first ($£45 = \text{R}1\,062,00$ and $\$58 = \text{R}1\,070,10$) before comparing.
- **Why this happens:** Pounds, Dollars, and Euros have different values per unit; only amounts in the **same currency** can be compared directly.
```

### `gr9_fin_005/spec.json`
```json
{
  "node_id": "gr9_fin_005",
  "title": "Exchange Rates and Foreign Currency Conversions",
  "grade": 9,
  "term": 1,
  "topic": "Financial Mathematics",
  "generator_module": "generators.grade9.exchange_rates",
  "working_mode": "single_answer",
  "mastery_streak_required": 5,
  "streak_reset_policy": "hard_reset",
  "review_reps_required": 2,
  "grading_mode": "currency_rounded",
  "calculator_policy": "allowed",
  "difficulty_ladder": {
    "q1_q2_fluency": {
      "tasks": [
        {
          "task_id": "fx_direct_quote_foreign_to_zar",
          "ui_input_type": "math_input",
          "grading_mode": "currency_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "currency": {"choices": ["USD", "EUR", "GBP"]},
            "symbol": {"derived": "'$' if currency == 'USD' else ('€' if currency == 'EUR' else '£')"},
            "rate": {"derived": "18.45 if currency == 'USD' else (20.15 if currency == 'EUR' else 23.60)"},
            "rate_sa": {"derived": "format_sa_decimal(rate, 2)"},
            "foreign_amt": {"min": 50, "max": 600, "step": 25},
            "zar_amt": {"derived": "round(foreign_amt * rate, 2)"},
            "zar_sa": {"derived": "format_sa_decimal(zar_amt, 2)"},
            "constraints": []
          },
          "prompt_template": "Given the exchange rate $[[symbol]]1 = \\text{R}[[rate_sa]]$, calculate the cost in Rands of an item priced at $[[symbol]][[foreign_amt]]$.",
          "target_answer": "[[zar_sa]]",
          "variable_ledger_template": [
            "Rate: [[symbol]]1 = R[[rate_sa]]",
            "Foreign amount = [[symbol]][[foreign_amt]]",
            "Amount in Rands = ?"
          ],
          "solution_steps_template": [
            "Converting from the $1$-unit side to Rands, multiply by the exchange rate:",
            "$\\text{Amount in Rands} = [[foreign_amt]] \\times [[rate_sa]]$",
            "$\\text{Amount in Rands} = \\text{R}[[zar_sa]]$"
          ]
        },
        {
          "task_id": "fx_inverse_quote_zar_to_foreign",
          "ui_input_type": "math_input",
          "grading_mode": "currency_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "rate_usd": {"choices": [0.054, 0.058, 0.064]},
            "rate_sa": {"derived": "format_sa_decimal(rate_usd, 3)"},
            "zar_amt": {"min": 2000, "max": 15000, "step": 500},
            "usd_amt": {"derived": "round(zar_amt * rate_usd, 2)"},
            "usd_sa": {"derived": "format_sa_decimal(usd_amt, 2)"},
            "constraints": []
          },
          "prompt_template": "Given $\\text{R}1,00 = \\$[[rate_sa]]$, how many US Dollars (rounded to two decimal places) can you buy with $\\text{R}[[zar_amt]]$?",
          "target_answer": "[[usd_sa]]",
          "variable_ledger_template": [
            "Rate: R1,00 = $[[rate_sa]]",
            "Rands = R[[zar_amt]]",
            "Dollars = ?"
          ],
          "solution_steps_template": [
            "Converting from the $\\text{R}1$ side to US Dollars, multiply by $[[rate_sa]]$:",
            "$\\text{Dollars} = [[zar_amt]] \\times [[rate_sa]]$",
            "$\\text{Dollars} = \\$[[usd_sa]]$"
          ]
        }
      ]
    },
    "q3_q4_standard": {
      "tasks": [
        {
          "task_id": "fx_direct_quote_zar_to_foreign_divide",
          "ui_input_type": "math_input",
          "grading_mode": "currency_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "currency": {"choices": ["USD", "EUR", "GBP"]},
            "symbol": {"derived": "'$' if currency == 'USD' else ('€' if currency == 'EUR' else '£')"},
            "rate": {"derived": "18.50 if currency == 'USD' else (20.10 if currency == 'EUR' else 23.50)"},
            "rate_sa": {"derived": "format_sa_decimal(rate, 2)"},
            "zar_amt": {"min": 5000, "max": 25000, "step": 500},
            "foreign_amt": {"derived": "round(zar_amt / rate, 2)"},
            "foreign_sa": {"derived": "format_sa_decimal(foreign_amt, 2)"},
            "constraints": []
          },
          "prompt_template": "Given $[[symbol]]1 = \\text{R}[[rate_sa]]$, how many [[currency]] (rounded to two decimal places) can a tourist buy with $\\text{R}[[zar_amt]]$?",
          "target_answer": "[[foreign_sa]]",
          "variable_ledger_template": [
            "Rate: [[symbol]]1 = R[[rate_sa]]",
            "Rands = R[[zar_amt]]",
            "Amount in [[currency]] = ?"
          ],
          "solution_steps_template": [
            "Converting towards the $1$-unit side ($[[symbol]]1$), divide by $[[rate_sa]]$:",
            "$\\text{Amount in } [[currency]] = \\frac{[[zar_amt]]}{[[rate_sa]]}$",
            "$\\text{Amount in } [[currency]] = [[symbol]][[foreign_sa]]$"
          ]
        },
        {
          "task_id": "fx_inverse_quote_foreign_to_zar_divide",
          "ui_input_type": "math_input",
          "grading_mode": "currency_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "rate_usd": {"choices": [0.054, 0.056, 0.064]},
            "rate_sa": {"derived": "format_sa_decimal(rate_usd, 3)"},
            "usd_amt": {"min": 250, "max": 1200, "step": 50},
            "zar_amt": {"derived": "round(usd_amt / rate_usd, 2)"},
            "zar_sa": {"derived": "format_sa_decimal(zar_amt, 2)"},
            "constraints": []
          },
          "prompt_template": "Given $\\text{R}1,00 = \\$[[rate_sa]]$, calculate the Rand price of a television costing $\\$[[usd_amt]]$ (rounded to two decimal places).",
          "target_answer": "[[zar_sa]]",
          "variable_ledger_template": [
            "Rate: R1,00 = $[[rate_sa]]",
            "Dollars = $[[usd_amt]]",
            "Price in Rands = ?"
          ],
          "solution_steps_template": [
            "Converting from US Dollars towards the $\\text{R}1$ side, divide directly by $[[rate_sa]]$:",
            "$\\text{Price in Rands} = \\frac{[[usd_amt]]}{[[rate_sa]]}$",
            "$\\text{Price in Rands} = \\text{R}[[zar_sa]]$"
          ]
        }
      ]
    },
    "q5_watch_out_trap": {
      "tasks": [
        {
          "task_id": "fx_compare_two_foreign_prices_in_zar",
          "ui_input_type": "math_input",
          "grading_mode": "currency_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "gbp_rate": {"choices": [23.40, 23.60, 23.80]},
            "usd_rate": {"choices": [18.45, 18.55, 18.75]},
            "gbp_price": {"min": 40, "max": 85, "step": 5},
            "usd_price": {"min": 52, "max": 115, "step": 3},
            "gbp_rate_sa": {"derived": "format_sa_decimal(gbp_rate, 2)"},
            "usd_rate_sa": {"derived": "format_sa_decimal(usd_rate, 2)"},
            "gbp_zar": {"derived": "round(gbp_price * gbp_rate, 2)"},
            "usd_zar": {"derived": "round(usd_price * usd_rate, 2)"},
            "diff": {"derived": "round(abs(gbp_zar - usd_zar), 2)"},
            "gbp_zar_sa": {"derived": "format_sa_decimal(gbp_zar, 2)"},
            "usd_zar_sa": {"derived": "format_sa_decimal(usd_zar, 2)"},
            "diff_sa": {"derived": "format_sa_decimal(diff, 2)"},
            "constraints": ["abs(gbp_zar - usd_zar) >= 5.0"]
          },
          "prompt_template": "A camera lens costs $£[[gbp_price]]$ in the UK or $\\$[[usd_price]]$ in the USA. Given $£1 = \\text{R}[[gbp_rate_sa]]$ and $\\$1 = \\text{R}[[usd_rate_sa]]$, calculate the absolute price difference between the two options in Rands.",
          "target_answer": "[[diff_sa]]",
          "variable_ledger_template": [
            "UK Price = £[[gbp_price]] at £1 = R[[gbp_rate_sa]]",
            "USA Price = $[[usd_price]] at $1 = R[[usd_rate_sa]]",
            "Price difference in Rands = ?"
          ],
          "solution_steps_template": [
            "$\\text{UK price in Rands} = [[gbp_price]] \\times [[gbp_rate_sa]]$",
            "$\\text{UK price in Rands} = \\text{R}[[gbp_zar_sa]]$",
            "$\\text{USA price in Rands} = [[usd_price]] \\times [[usd_rate_sa]]$",
            "$\\text{USA price in Rands} = \\text{R}[[usd_zar_sa]]$",
            "$\\text{Difference} = \\text{R}[[diff_sa]]$"
          ]
        }
      ]
    }
  },
  "trap_diagnostics": [
    {
      "trap_id": "multiplied_instead_of_dividing_fx",
      "applies_to_tasks": ["fx_direct_quote_zar_to_foreign_divide", "fx_inverse_quote_foreign_to_zar_divide"],
      "trigger_condition": "(task_id == 'fx_direct_quote_zar_to_foreign_divide' and abs(submitted_val - round(zar_amt * rate, 2)) <= 1.0) or (task_id == 'fx_inverse_quote_foreign_to_zar_divide' and abs(submitted_val - round(usd_amt * rate_usd, 2)) <= 0.10)",
      "feedback": "Check the direction of your conversion! When converting towards the currency marked '1' (like R1 or $1), you must divide by the exchange rate, not multiply."
    },
    {
      "trap_id": "divided_instead_of_multiplying_fx",
      "applies_to_tasks": ["fx_direct_quote_foreign_to_zar", "fx_inverse_quote_zar_to_foreign"],
      "trigger_condition": "(task_id == 'fx_direct_quote_foreign_to_zar' and abs(submitted_val - round(foreign_amt / rate, 2)) <= 0.10) or (task_id == 'fx_inverse_quote_zar_to_foreign' and abs(submitted_val - round(zar_amt / rate_usd, 2)) <= 10.0)",
      "feedback": "Check which side has the '1'! Because you are converting FROM the 1-unit side to the other currency, multiply by the exchange rate."
    },
    {
      "trap_id": "subtracted_raw_foreign_amounts",
      "applies_to_tasks": ["fx_compare_two_foreign_prices_in_zar"],
      "trigger_condition": "abs(submitted_val - abs(gbp_price - usd_price)) <= 0.05",
      "feedback": "You cannot subtract Pounds and Dollars directly! Convert both foreign prices into South African Rands first before finding the difference."
    }
  ],
  "prerequisite_ids": ["gr9_rat_003"],
  "fire_credit_weights": {
    "gr9_rat_003": 0.35
  },
  "is_diagnostic_anchor": false
}
```

---

### `gr9_fin_006/lesson.md`
```markdown
# Inflation, Budgets and Combined Financial Scenarios

In real life and in Grade 9 examinations, financial decisions rarely involve just one formula on its own. You might need to project how **inflation** increases prices over several years, balance a monthly **household budget** to see if there is a surplus or deficit, or combine **exchange rates**, **discounts/VAT**, **Hire Purchase**, and **compound savings** in one scenario.

## Key Vocabulary

- **Inflation:** The general rise in the prices of goods and services over time, reducing the purchasing power of money. Inflation is calculated using the **compound growth formula**:
  $$A = P(1 + i)^n$$
  where $P$ is the current price, $i$ is the annual inflation rate as a decimal, and $n$ is the number of years.
- **Budget:** A financial plan comparing **Total Income** against **Total Expenses** over a fixed period (usually one month).
- **Fixed vs. Variable Expenses:** **Fixed expenses** stay the same each month (such as rent or a monthly Hire Purchase instalment), whereas **variable expenses** change depending on usage (such as groceries, electricity, or petrol).
- **Surplus vs. Deficit:**
  - If $\text{Total Income} > \text{Total Expenses}$, the budget has a **surplus** ($\text{Surplus} = \text{Income} - \text{Expenses}$).
  - If $\text{Total Income} < \text{Total Expenses}$, the budget has a **deficit** ($\text{Deficit} = \text{Expenses} - \text{Income}$).

## Core Rules and Step-by-Step Method

### 1. Calculating Future Prices Under Inflation
1. Write $A = P(1 + i)^n$ (because each year's inflation builds on the previous year's higher price, **never** use simple interest for inflation!).
2. Convert the inflation percentage $r$ into a decimal $i = \frac{r}{100}$.
3. Evaluate $(1 + i)^n$ first, then multiply by the current price $P$.

### 2. Checking a Household Budget
1. Sum all sources of monthly **Income**.
2. Sum all **Expenses** (both fixed and variable).
3. Calculate $\text{Balance} = \text{Total Income} - \text{Total Expenses}$:
   - Positive $\rightarrow$ **Surplus** (money left over to save).
   - Negative $\rightarrow$ **Deficit** (overspending—expenses must be cut or covered by credit).

### 3. Tackling Combined Multi-Step Scenarios
Read the full scenario and break it into sequential sub-parts using a Variable Ledger:
- **Order of discount and VAT:** Apply a percentage discount first, and then add $15\%$ VAT ($\times 1,15$) to the discounted price (or remove VAT $\div 1,15$ if asked for the pre-VAT price).
- **Importing + HP or Savings:** Convert the foreign price to Rands first, then apply the Hire Purchase or Compound Interest steps in Rands.

## Worked Example 1: Inflation Over Time

A loaf of bread currently costs $\text{R}18,50$. If the average annual inflation rate is $6\%$ p.a., what will a loaf of bread cost in $4$ years' time? Round your answer to the nearest cent.

**Solution:**

| Working Steps | Variable Ledger |
| :--- | :--- |
| **Step 1:** Inflation uses the compound growth formula: | $P = \text{R}18,50$ |
| $A = P(1 + i)^n$ | $i = 6\% = 0,06$ |
| **Step 2:** Substitute and evaluate the power first: | $n = 4\text{ years}$ |
| $A = 18,50(1 + 0,06)^4$ | $A = ?$ |
| $A = 18,50(1,06)^4$ | |
| $A = 23,3558\dots$ | |
| $A = \text{R}23,36$ | |

In $4$ years' time, the loaf of bread will cost **$\text{R}23,36$**.

## Worked Example 2: Monthly Household Budget Surplus or Deficit

Thandi earns a net monthly salary of $\text{R}18\,500$ plus $\text{R}1\,500$ from tutoring. Her monthly expenses are: Rent $\text{R}7\,200$, Groceries $\text{R}4\,800$, Transport $\text{R}2\,400$, Electricity and Water $\text{R}1\,650$, and Cellphone and Data $\text{R}850$.  
(a) Calculate her total monthly income and total monthly expenses.  
(b) Does Thandi have a surplus or a deficit, and by how much?  
(c) Can she afford a new Hire Purchase laptop instalment of $\text{R}650$ per month without going into deficit?

**Solution:**

| Working Steps | Variable Ledger |
| :--- | :--- |
| **(a)** Total Monthly Income: | Salary $= \text{R}18\,500$ |
| $\text{Income} = 18\,500 + 1\,500$ | Tutoring $= \text{R}1\,500$ |
| $\text{Income} = \text{R}20\,000$ | Expenses $= \text{R}7\,200 + \text{R}4\,800 + \text{R}2\,400 + \text{R}1\,650 + \text{R}850$ |
| Total Monthly Expenses: | New HP instalment $= \text{R}650$ |
| $\text{Expenses} = 7\,200 + 4\,800 + 2\,400 + 1\,650 + 850$ | |
| $\text{Expenses} = \text{R}16\,900$ | |
| **(b)** Balance $= \text{Income} - \text{Expenses}$: | |
| $\text{Balance} = 20\,000 - 16\,900$ | |
| $\text{Balance} = \text{R}3\,100$ (Surplus) | |
| **(c)** Remaining surplus after laptop instalment: | |
| $\text{New Surplus} = 3\,100 - 650$ | |
| $\text{New Surplus} = \text{R}2\,450$ | |

Thandi has a monthly **surplus of $\text{R}3\,100$**, so **yes**, she can afford the $\text{R}650$ instalment and still have a **$\text{R}2\,450$ surplus**.

## Worked Example 3: Combined Exchange Rate, Discount/VAT and Hire Purchase

A designer wants to buy a tablet priced at $\$400$ online (excluding VAT). The exchange rate is $\$1 = \text{R}18,50$, and she receives a $10\%$ discount before $15\%$ South African import VAT is added.  
(a) Convert $\$400$ to Rands.  
(b) Apply the $10\%$ discount, then add $15\%$ VAT to find the cash price in Rands.  
(c) If she instead pays a $20\%$ deposit on that Rand cash price and finances the balance over $2$ years at $12\%$ p.a. simple interest, calculate her monthly instalment.

**Solution:**

| Working Steps | Variable Ledger |
| :--- | :--- |
| **(a)** Convert $\$400$ to Rands: | Foreign price $= \$400$ |
| $\text{Rand Price} = 400 \times 18,50$ | Rate: $\$1 = \text{R}18,50$ |
| $\text{Rand Price} = \text{R}7\,400,00$ | Discount $= 10\%$ |
| **(b)** Apply $10\%$ discount: | VAT $= 15\%$ |
| $\text{Discounted Price} = 7\,400 \times 0,90$ | HP Deposit $= 20\%$ |
| $\text{Discounted Price} = \text{R}6\,660,00$ | HP Rate $i = 0,12$, $n = 2\text{ years}$ ($24\text{ months}$) |
| Add $15\%$ VAT: | |
| $\text{Cash Price (incl. VAT)} = 6\,660 \times 1,15$ | |
| $\text{Cash Price (incl. VAT)} = \text{R}7\,659,00$ | |
| **(c)** Hire Purchase calculation on $\text{R}7\,659,00$: | |
| $\text{Deposit} = 0,20 \times 7\,659$ | |
| $\text{Deposit} = \text{R}1\,531,80$ | |
| $P = 7\,659,00 - 1\,531,80$ | |
| $P = \text{R}6\,127,20$ | |
| $A = 6\,127,20(1 + (0,12)(2))$ | |
| $A = 6\,127,20(1,24)$ | |
| $A = \text{R}7\,597,728$ | |
| $\text{Monthly Instalment} = \frac{7\,597,728}{24}$ | |
| $\text{Monthly Instalment} = \text{R}316,57$ | |

The converted base price is **$\text{R}7\,400,00$**, the cash price after discount and VAT is **$\text{R}7\,659,00$**, and her monthly Hire Purchase instalment is **$\text{R}316,57$**.

## Watch Out: Common Mistakes

### Trap 1: Using Simple Interest Instead of Compound Interest for Inflation
- **Incorrect:** Calculating $4$ years of $6\%$ inflation on $\text{R}18,50$ as $18,50(1 + (0,06)(4)) = \text{R}22,94$.
- **Correct:** Inflation compounds every year, so use $A = P(1 + i)^n$: $18,50(1,06)^4 = \text{R}23,36$.
- **Why this happens:** Because inflation is a percentage growth rate, learners sometimes grab the simple interest formula by habit instead of recognising that inflation compounds year on year.

### Trap 2: Combining Discount and VAT Percentages Into One Net Percentage ($+5\%$)
- **Incorrect:** Thinking a $10\%$ discount followed by $+15\%$ VAT is the same as adding $15\% - 10\% = +5\%$ ($7\,400 \times 1,05 = \text{R}7\,770,00$).
- **Correct:** Multiply sequentially: $7\,400 \times 0,90 \times 1,15 = \text{R}7\,659,00$.
- **Why this happens:** VAT ($15\%$) is calculated on the **discounted** price ($\text{R}6\,660$), not on the original price ($\text{R}7\,400$). Percentage multipliers multiply together ($0,90 \times 1,15 = 1,035$), they never add or subtract!

### Trap 3: Leaving an Item Out of a Budget or Confusing Surplus With Deficit
- **Incorrect:** Reporting $\text{Expenses} - \text{Income}$ without checking which is larger, or forgetting a secondary income stream like tutoring.
- **Correct:** Always add **all** income items together, add **all** expense items together, and check: Income $>$ Expenses means **surplus**; Income $<$ Expenses means **deficit**.
- **Why this happens:** Rushing through a list of numbers in a word problem causes one income or expense item to be skipped.
```

### `gr9_fin_006/spec.json`
```json
{
  "node_id": "gr9_fin_006",
  "title": "Inflation, Budgets and Combined Financial Scenarios",
  "grade": 9,
  "term": 1,
  "topic": "Financial Mathematics",
  "generator_module": "generators.grade9.inflation_budgets_combined",
  "working_mode": "multi_part_scenario",
  "mastery_streak_required": 3,
  "streak_reset_policy": "soft_decrement",
  "review_reps_required": 2,
  "grading_mode": "per_task",
  "calculator_policy": "allowed",
  "difficulty_ladder": {
    "scenario_1_standard": {
      "tasks": [
        {
          "task_id": "fin_budget_income_expenses_surplus",
          "ui_input_type": "multi_part_inputs",
          "grading_mode": "per_task",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "salary": {"min": 14000, "max": 24000, "step": 500},
            "side_inc": {"min": 1000, "max": 3500, "step": 500},
            "rent": {"min": 5500, "max": 8500, "step": 250},
            "food": {"min": 3500, "max": 5500, "step": 250},
            "transport": {"min": 1500, "max": 3000, "step": 250},
            "utilities": {"min": 1200, "max": 2200, "step": 100},
            "tot_inc": {"derived": "salary + side_inc"},
            "tot_exp": {"derived": "rent + food + transport + utilities"},
            "diff": {"derived": "abs(tot_inc - tot_exp)"},
            "status": {"derived": "'Surplus' if tot_inc >= tot_exp else 'Deficit'"},
            "tot_inc_sa": {"derived": "format_sa_decimal(tot_inc, 2)"},
            "tot_exp_sa": {"derived": "format_sa_decimal(tot_exp, 2)"},
            "diff_sa": {"derived": "format_sa_decimal(diff, 2)"},
            "constraints": ["tot_inc != tot_exp"]
          },
          "prompt_template": "Sipho earns a monthly salary of $\\text{R}[[salary]]$ and $\\text{R}[[side_inc]]$ from weekend work. His monthly expenses are: Rent $\\text{R}[[rent]]$, Groceries $\\text{R}[[food]]$, Transport $\\text{R}[[transport]]$, and Electricity and Water $\\text{R}[[utilities]]$. Calculate: (a) his total monthly income in Rands, (b) his total monthly expenses in Rands, (c) the Rand difference between income and expenses, and (d) state whether this is a Surplus or a Deficit.",
          "target_answer": ["[[tot_inc_sa]]", "[[tot_exp_sa]]", "[[diff_sa]]", "[[status]]"],
          "variable_ledger_template": [
            "Income = R[[salary]] + R[[side_inc]]",
            "Expenses = R[[rent]] + R[[food]] + R[[transport]] + R[[utilities]]",
            "Balance = Income - Expenses"
          ],
          "solution_steps_template": [
            "(a) $\\text{Total Income} = [[salary]] + [[side_inc]]$",
            "$\\text{Total Income} = \\text{R}[[tot_inc_sa]]$",
            "(b) $\\text{Total Expenses} = [[rent]] + [[food]] + [[transport]] + [[utilities]]$",
            "$\\text{Total Expenses} = \\text{R}[[tot_exp_sa]]$",
            "(c) $\\text{Difference} = \\text{R}[[diff_sa]]$",
            "(d) Status is [[status]]."
          ]
        }
      ]
    },
    "scenario_2_fractional_or_rounding": {
      "tasks": [
        {
          "task_id": "fin_inflation_compound_projection",
          "ui_input_type": "multi_part_inputs",
          "grading_mode": "currency_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "p_cents": {"min": 1650, "max": 8500, "step": 250},
            "p_sa": {"derived": "format_sa_decimal(p_cents / 100, 2)"},
            "r": {"choices": [5.5, 6, 6.5, 7, 7.5]},
            "r_sa": {"derived": "format_sa_decimal(r, 1).replace(',0', '')"},
            "i_dec": {"derived": "r / 100"},
            "i_sa": {"derived": "format_sa_decimal(i_dec, 3).rstrip('0').rstrip(',')"},
            "n": {"min": 3, "max": 6, "step": 1},
            "future_a": {"derived": "round((p_cents / 100) * ((1 + i_dec) ** n), 2)"},
            "increase_amt": {"derived": "round(future_a - (p_cents / 100), 2)"},
            "future_a_sa": {"derived": "format_sa_decimal(future_a, 2)"},
            "increase_amt_sa": {"derived": "format_sa_decimal(increase_amt, 2)"},
            "constraints": []
          },
          "prompt_template": "A basket of groceries currently costs $\\text{R}[[p_sa]]$. Assuming an average annual inflation rate of $[[r_sa]]\\%$ p.a.: (a) Calculate what the same basket will cost in $[[n]]$ years' time (in Rands, rounded to two decimal places). (b) By how many Rands will the price have increased?",
          "target_answer": ["[[future_a_sa]]", "[[increase_amt_sa]]"],
          "variable_ledger_template": [
            "Current Price (P) = R[[p_sa]]",
            "Inflation rate (i) = [[i_sa]]",
            "Years (n) = [[n]]",
            "Future Price (A) = ?",
            "Price increase = ?"
          ],
          "solution_steps_template": [
            "(a) $A = P(1 + i)^n$",
            "$A = [[p_sa]](1 + [[i_sa]])^{[[n]]}$",
            "$A = \\text{R}[[future_a_sa]]$",
            "(b) $\\text{Increase} = [[future_a_sa]] - [[p_sa]]$",
            "$\\text{Increase} = \\text{R}[[increase_amt_sa]]$"
          ]
        }
      ]
    },
    "scenario_3_exam_twist": {
      "tasks": [
        {
          "task_id": "fin_combined_fx_discount_vat_hp",
          "ui_input_type": "multi_part_inputs",
          "grading_mode": "currency_rounded",
          "rounding": {"decimal_places": 2, "tolerance": 0.02},
          "parameters": {
            "usd_price": {"min": 300, "max": 650, "step": 50},
            "fx_rate": {"choices": [18.2, 18.5, 18.8]},
            "fx_rate_sa": {"derived": "format_sa_decimal(fx_rate, 2)"},
            "disc_pct": {"choices": [10, 15, 20]},
            "dep_pct": {"choices": [10, 15, 20]},
            "hp_r": {"choices": [12, 14, 15]},
            "years": {"choices": [2, 3]},
            "months": {"derived": "years * 12"},
            "base_zar": {"derived": "round(usd_price * fx_rate, 2)"},
            "disc_zar": {"derived": "round(base_zar * (1 - disc_pct / 100), 2)"},
            "cash_vat": {"derived": "round(disc_zar * 1.15, 2)"},
            "deposit": {"derived": "round(cash_vat * dep_pct / 100, 2)"},
            "bal_p": {"derived": "round(cash_vat - deposit, 2)"},
            "i_hp": {"derived": "hp_r / 100"},
            "i_hp_sa": {"derived": "format_sa_decimal(i_hp, 2)"},
            "final_a": {"derived": "round(bal_p * (1 + i_hp * years), 2)"},
            "monthly": {"derived": "round(final_a / months, 2)"},
            "base_zar_sa": {"derived": "format_sa_decimal(base_zar, 2)"},
            "cash_vat_sa": {"derived": "format_sa_decimal(cash_vat, 2)"},
            "monthly_sa": {"derived": "format_sa_decimal(monthly, 2)"},
            "constraints": []
          },
          "prompt_template": "A tablet costs $\\$[[usd_price]]$ before discount and VAT, at an exchange rate of $\\$1 = \\text{R}[[fx_rate_sa]]$. A buyer receives a $[[disc_pct]]\\%$ discount and then pays $15\\%$ VAT. (a) Convert $\\$[[usd_price]]$ to Rands. (b) Calculate the discounted Rand cash price including $15\\%$ VAT. (c) If the buyer pays a $[[dep_pct]]\\%$ deposit on this VAT-inclusive cash price and finances the balance over $[[years]]$ years at $[[hp_r]]\\%$ p.a. simple interest, calculate the monthly instalment in Rands.",
          "target_answer": ["[[base_zar_sa]]", "[[cash_vat_sa]]", "[[monthly_sa]]"],
          "variable_ledger_template": [
            "USD price = $[[usd_price]], Rate = R[[fx_rate_sa]]",
            "Discount = [[disc_pct]]%, VAT = 15%",
            "HP Deposit = [[dep_pct]]%, i = [[i_hp_sa]], n = [[years]] years ([[months]] months)"
          ],
          "solution_steps_template": [
            "(a) $\\text{Base Rand Price} = [[usd_price]] \\times [[fx_rate_sa]]$",
            "$\\text{Base Rand Price} = \\text{R}[[base_zar_sa]]$",
            "(b) $\\text{Cash Price (incl. VAT)} = [[base_zar_sa]] \\times \\left(1 - \\frac{[[disc_pct]]}{100}\\right) \\times 1,15$",
            "$\\text{Cash Price (incl. VAT)} = \\text{R}[[cash_vat_sa]]$",
            "(c) Calculate the deposit, subtract from $\\text{R}[[cash_vat_sa]]$ to get $P$, apply $A = P(1 + in)$, and divide by $[[months]]$.",
            "$\\text{Monthly instalment} = \\text{R}[[monthly_sa]]$"
          ]
        }
      ]
    }
  },
  "trap_diagnostics": [
    {
      "trap_id": "used_simple_interest_for_inflation",
      "applies_to_tasks": ["fin_inflation_compound_projection"],
      "trigger_condition": "abs(submitted_future_a - round((p_cents / 100) * (1 + i_dec * n), 2)) <= 0.05",
      "feedback": "Inflation compounds year on year! Always use the compound growth formula A = P(1 + i)^n instead of simple interest A = P(1 + in)."
    },
    {
      "trap_id": "added_discount_and_vat_percentages_linearly",
      "applies_to_tasks": ["fin_combined_fx_discount_vat_hp"],
      "trigger_condition": "abs(submitted_cash_vat - round(base_zar * (1 + (15 - disc_pct) / 100), 2)) <= 0.10",
      "feedback": "Do not combine discount and VAT by subtracting percentages! Apply the discount multiplier first, and then multiply that discounted price by 1,15 for 15% VAT."
    },
    {
      "trap_id": "swapped_surplus_and_deficit_label",
      "applies_to_tasks": ["fin_budget_income_expenses_surplus"],
      "trigger_condition": "(tot_inc > tot_exp and submitted_status == 'Deficit') or (tot_inc < tot_exp and submitted_status == 'Surplus')",
      "feedback": "Check which is larger: when Total Income is greater than Total Expenses, it is a Surplus; when Total Expenses exceed Total Income, it is a Deficit."
    }
  ],
  "prerequisite_ids": ["gr9_fin_003", "gr9_fin_004", "gr9_fin_005"],
  "fire_credit_weights": {
    "gr9_fin_003": 0.2,
    "gr9_fin_004": 0.25,
    "gr9_fin_005": 0.2
  },
  "is_diagnostic_anchor": true
}
```