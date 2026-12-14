# Interior Angles of Polygons

Every closed polygon can be split into triangles by drawing diagonals from **one** corner. Because each triangle has an interior angle sum of $180^\circ$, this simple pattern unlocks the interior angle sum of any $n$-sided polygon. In Grade 9 CAPS, you will use this rule to find angle sums, find the number of sides $n$, calculate interior angles of regular polygons, and find missing angles in irregular quadrilaterals and pentagons.

## Key Vocabulary (EFAL Key Cards)

- **Polygon ($n$-gon):** A closed flat shape made of $n$ straight sides ($n \ge 3$).
- **Interior Angle:** An angle sitting inside a polygon where two adjacent sides meet.
- **Regular Polygon:** A polygon whose sides are all equal and whose interior angles are all equal.
- **Irregular Polygon:** A polygon whose sides or interior angles are not all equal.
- **Triangle Decomposition (Splitting Into Triangles):** Splitting a shape into triangles by drawing diagonals from one corner.
- **Quadrilateral:** A $4$-sided polygon whose interior angles always add up to $360^\circ$.
- **Pentagon:** A $5$-sided polygon whose interior angles always add up to $540^\circ$.
- **Hexagon:** A $6$-sided polygon whose interior angles always add up to $720^\circ$.
- **Heptagon:** A $7$-sided polygon whose interior angles always add up to $900^\circ$.
- **Octagon:** An $8$-sided polygon whose interior angles always add up to $1\,080^\circ$.

## Core Rules and Step-by-Step Method

### 1. The Triangle-Splitting Pattern
Draw all diagonals from **one single vertex** of an $n$-sided polygon. You always get $(n - 2)$ triangles, and each triangle contributes $180^\circ$:

| Polygon Name | Sides ($n$) | Triangles ($n - 2$) | Interior Sum Formula | Interior Angle Sum |
| :--- | :---: | :---: | :---: | :---: |
| Quadrilateral | $4$ | $2$ | $2 \times 180^\circ$ | $360^\circ$ |
| Pentagon | $5$ | $3$ | $3 \times 180^\circ$ | $540^\circ$ |
| Hexagon | $6$ | $4$ | $4 \times 180^\circ$ | $720^\circ$ |
| Heptagon | $7$ | $5$ | $5 \times 180^\circ$ | $900^\circ$ |
| Octagon | $8$ | $6$ | $6 \times 180^\circ$ | $1\,080^\circ$ |

### 2. Canonical SA CAPS Polygon Reasons
Write each reason in brackets on the **same line** as your geometric equation:

1. **Sum of interior angles of an $n$-gon:** `sum of int. ∠s of n-gon = (n - 2) × 180°`
2. **Sum of interior angles of a quadrilateral ($360^\circ$):** `sum of int. ∠s of quad = 360°`
3. **Sum of interior angles of a pentagon ($540^\circ$):** `sum of int. ∠s of pentagon = 540°`
4. **Equal interior angles in a regular polygon:** `regular polygon: equal int. ∠s`
   - First find the total sum $S = (n - 2) \times 180^\circ$, then divide by $n$ equal angles:
     - Regular pentagon ($n = 5$): $540^\circ \div 5 = 108^\circ$
     - Regular hexagon ($n = 6$): $720^\circ \div 6 = 120^\circ$
     - Regular octagon ($n = 8$): $1\,080^\circ \div 8 = 135^\circ$

### 3. Finding $n$ From a Given Angle Sum $S$
1. Write $(n - 2) \times 180^\circ = S$ with its same-line reason.
2. Divide both sides by $180^\circ$ to find $(n - 2)$.
3. Add $2$ to find the number of sides $n$.

## Worked Example 1: Interior Angle Sum of a Hexagon

Calculate the sum $S$ of the interior angles of a hexagon ($n = 6$) by splitting it into triangles from one vertex.

**Solution:**

1. Substitute $n = 6$ into the triangle-splitting formula:
   $$S = (6 - 2) \times 180^\circ \quad (\text{int. }\angle\text{s of }n\text{-gon})$$
2. Simplify inside the bracket ($6 - 2$ gives $4$ triangles):
   $$S = 4 \times 180^\circ$$
3. Multiply to find the total interior sum:
   $$S = 720^\circ$$

**Twin Practice Check:** Calculate the sum $S$ of the interior angles of an octagon ($n = 8$).
*(Triangles: $8 - 2$ gives $6$ triangles; $S = 6 \times 180^\circ$; final answer: $S = 1\,080^\circ$.)*

## Worked Example 2: Finding the Number of Sides $n$

The sum of the interior angles of a polygon is $900^\circ$. Determine the number of sides $n$ with reason.

**Solution:**

1. Set the interior angle sum formula equal to $900^\circ$:
   $$(n - 2) \times 180^\circ = 900^\circ \ (\text{int. }\angle\text{s of }n\text{-gon})$$
2. Divide both sides by $180^\circ$:
   $$n - 2 = \frac{900^\circ}{180^\circ}$$
   $$n - 2 = 5$$
3. Add $2$ to both sides:
   $$n = 7$$

**Twin Practice Check:** The sum of the interior angles of a polygon is $1\,080^\circ$. Find $n$.
*(Divide $1\,080^\circ$ by $180^\circ$ to get $n - 2 = 6$; final answer: $n = 8$.)*

## Worked Example 3: Interior Angle of a Regular Pentagon

Calculate the size of one interior angle $x$ of a regular pentagon ($n = 5$).

**Solution:**

1. Find the sum of all five interior angles:
   $$S = (5 - 2) \times 180^\circ \quad (\text{int. }\angle\text{s of }n\text{-gon})$$
   $$S = 540^\circ$$
2. Divide the total sum by $5$ because all five interior angles are equal:
   $$x = \frac{540^\circ}{5} \quad (\text{regular polygon: equal int. }\angle\text{s})$$
   $$x = 108^\circ$$

**Twin Practice Check:** Calculate one interior angle $x$ of a regular octagon ($n = 8$).
*(Total sum: $1\,080^\circ$; divide by $8$; final answer: $x = 135^\circ$.)*

**Algebraic Angle Note:** If one angle of a regular hexagon is $2x + 12^\circ$, set it equal
to $120^\circ$ first, then solve step by step:
$$2x + 12^\circ = 120^\circ \ (\text{regular polygon: equal int. }\angle\text{s})$$
$$2x = 108^\circ$$
$$x = 54^\circ$$

## Worked Example 4: Missing Angle in an Irregular Pentagon

Irregular pentagon $PQRST$ has four interior angles measuring $110^\circ$, $104^\circ$, $118^\circ$, and $96^\circ$. Find the fifth interior angle $x$ with reason.

**Solution:**

1. Add the four given interior angles:
   $$110^\circ + 104^\circ + 118^\circ + 96^\circ = 428^\circ$$
2. Set the sum of all five angles equal to $540^\circ$:
   $$x + 428^\circ = 540^\circ \quad (\text{sum of int. }\angle\text{s of pentagon})$$
3. Subtract $428^\circ$ from both sides:
   $$x = 540^\circ - 428^\circ$$
   $$x = 112^\circ$$

**Twin Practice Check:** Irregular quadrilateral $ABCD$ has angles $2x + 12^\circ$, $x + 18^\circ$, $104^\circ$, and $82^\circ$. Solve for $x$.
*(Equation: $3x + 216^\circ = 360^\circ \ (\text{sum of int. }\angle\text{s of quad})$; final answer: $x = 48^\circ$.)*

## Watch Out: Common Mistakes

### Trap 1: Forgetting to Subtract $2$ in $(n - 2) \times 180^\circ$
- **Incorrect:** Calculating the angle sum of a hexagon ($n = 6$) as $6 \times 180^\circ$ ($1\,080^\circ$).
- **Correct:** Subtract $2$ first to count the triangles: $(6 - 2) \times 180^\circ$ gives $720^\circ$.
- **Why this happens:** Multiplying the number of sides directly by $180^\circ$ instead of the number of triangles.

### Trap 2: Stopping at $n - 2$ When Finding the Number of Sides
- **Incorrect:** Dividing $900^\circ \div 180^\circ$ and writing $n = 5$.
- **Correct:** Dividing by $180^\circ$ gives $n - 2 = 5$, so add $2$ to get $n = 7$ sides.
- **Why this happens:** Forgetting that $n - 2$ counts the triangles, not the sides.

### Trap 3: Giving the Total Sum Instead of One Angle for a Regular Polygon
- **Incorrect:** Writing $720^\circ$ as the size of one interior angle of a regular hexagon.
- **Correct:** Divide the total sum $720^\circ$ by $6$ equal angles to get $120^\circ$.
- **Why this happens:** Stopping after Step 1 without dividing by the number of sides $n$.
