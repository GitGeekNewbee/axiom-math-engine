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
