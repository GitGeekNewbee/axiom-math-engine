# Parallel Lines, Perpendicular Lines, and Testing Points ($\text{LHS} = \text{RHS}$)

Once you can read the gradient $m$ and $y$-intercept $c$ of a straight line in standard form $y = mx + c$, you can compare two straight lines without even plotting them. You can also test algebraically whether any given point $(x\ ;\ y)$ lies on a straight line by checking whether its Left-Hand Side ($\text{LHS}$) equals its Right-Hand Side ($\text{RHS}$).

Always write coordinates in South African semicolon form $(x\ ;\ y)$, use a decimal comma ($,$) whenever a decimal appears, and keep strictly one equals sign ($=$) per line in your working.

## Key Vocabulary

- **Standard Form ($y = mx + c$):** The standard form of a straight-line equation in Grade 9 CAPS, where $m$ is the gradient (steepness and direction) and $c$ is the $y$-intercept $(0\ ;\ c)$.
- **Parallel Lines ($\parallel$):** Two distinct straight lines that have the exact same steepness and direction, so they never intersect. Their gradients are equal ($m_1 = m_2$) and their $y$-intercepts are different ($c_1 \neq c_2$).
- **Perpendicular Lines ($\perp$):** Two straight lines that intersect at a right angle ($90^\circ$). For slanted lines, the product of their gradients is $-1$ ($m_1 \times m_2 = -1$). Every horizontal line ($y = c$) is also perpendicular to every vertical line ($x = k$).
- **Negative Reciprocal:** The gradient formed by switching the sign and flipping the fraction of $m_1$, written as $m_2 = -\dfrac{1}{m_1}$.
- **Testing a Point ($\text{LHS} = \text{RHS}$):** Substituting the coordinates of a point $(x\ ;\ y)$ into the Left-Hand Side ($\text{LHS}$) and Right-Hand Side ($\text{RHS}$) of a linear equation separately. If $\text{LHS} = \text{RHS}$, the point satisfies the equation and lies on the line.

## Parallel Lines ($m_1 = m_2$, $c_1 \neq c_2$)

Two slanted straight lines are **parallel** when they have the **exact same gradient** and **different $y$-intercepts**:

$$m_1 = m_2 \quad \text{and} \quad c_1 \neq c_2$$

Two distinct vertical lines such as $x = -2$ and $x = 4$ are also parallel because both are parallel to the $y$-axis. Two distinct horizontal lines such as $y = 3$ and $y = -1$ both have gradient $m = 0$, so they are also parallel.

```cartesian-diagram
{"version":"1.0","kind":"cartesian","viewBox":{"width":360,"height":320},"plotArea":{"x":40.0,"y":30.0,"width":282.0,"height":254.0},"domain":{"xMin":-4.0,"xMax":4.0,"yMin":-5.0,"yMax":5.0,"xStep":1.0,"yStep":1.0},"axes":{"xLabel":"x","yLabel":"y","originLabel":"0","arrows":true,"showGrid":true,"showMinorGrid":false,"showTickLabels":true,"tickLabelHalo":true,"xTickStep":1.0,"yTickStep":1.0},"lines":[{"id":"line_1","slope":2.0,"yIntercept":1.0,"points":[{"x":-3.0,"y":-5.0},{"x":2.0,"y":5.0}],"label":"y = 2x + 1","labelPosition":{"x":76.7,"y":212.31},"labelHalo":true,"style":"solid","colorRole":"primary","arrows":true},{"id":"line_2","slope":2.0,"yIntercept":-3.0,"points":[{"x":-1.0,"y":-5.0},{"x":4.0,"y":5.0}],"label":"y = 2x - 3","labelPosition":{"x":302.22,"y":127.09},"labelHalo":true,"style":"solid","colorRole":"secondary","arrows":true}],"points":[{"id":"p1","x":0.0,"y":1.0,"label":"(0 ; 1)","showCoords":true,"marker":"filled","colorRole":"primary","labelOffset":{"dx":29.18,"dy":0.0},"labelX":210.18,"labelY":131.6,"labelHalo":true},{"id":"p2","x":0.0,"y":-3.0,"label":"(0 ; -3)","showCoords":true,"marker":"filled","colorRole":"secondary","labelOffset":{"dx":25.99,"dy":18.33},"labelX":206.99,"labelY":251.53,"labelHalo":true}],"annotations":[],"altText":"Cartesian plane showing parallel straight lines y = 2x + 1 and y = 2x - 3 with equal gradient 2 and distinct y-intercepts (0 ; 1) and (0 ; -3)."}
```

### Worked Example 1: Writing a Parallel Line With a Given $y$-Intercept

Write the equation of the straight line parallel to $y = 2x + 1$ that has $y$-intercept $(0\ ;\ -3)$.

1. Read the gradient from $y = 2x + 1$:
   $$m_1 = 2$$
2. Because parallel lines share the same gradient:
   $$m_2 = 2$$
3. Substitute $m = 2$ and the new $y$-intercept $c = -3$ into standard form $y = mx + c$:
   $$y = 2x - 3$$

## Perpendicular Lines ($m_1 \times m_2 = -1$)

Two slanted straight lines are **perpendicular** when the product of their gradients is $-1$:

$$m_1 \times m_2 = -1$$

A fast classroom rule to find the perpendicular gradient is **"switch the sign and flip the fraction"**:

- If $m_1 = 2$ (which is $\dfrac{2}{1}$), switch the sign and flip the fraction to get $m_2 = -\dfrac{1}{2}$ (or $-0{,}5$). Check: $2 \times \left(-\dfrac{1}{2}\right) = -1$.
- If $m_1 = -\dfrac{3}{4}$, switch the sign and flip the fraction to get $m_2 = \dfrac{4}{3}$. Check: $-\dfrac{3}{4} \times \dfrac{4}{3} = -1$.

```cartesian-diagram
{"version":"1.0","kind":"cartesian","viewBox":{"width":360,"height":320},"plotArea":{"x":40.0,"y":30.0,"width":282.0,"height":254.0},"domain":{"xMin":-4.0,"xMax":6.0,"yMin":-4.0,"yMax":6.0,"xStep":1.0,"yStep":1.0},"axes":{"xLabel":"x","yLabel":"y","originLabel":"0","arrows":true,"showGrid":true,"showMinorGrid":false,"showTickLabels":true,"tickLabelHalo":true,"xTickStep":2.0,"yTickStep":2.0},"lines":[{"id":"line_1","slope":2.0,"yIntercept":-1.0,"points":[{"x":-1.5,"y":-4.0},{"x":3.5,"y":6.0}],"label":"y = 2x - 1","labelPosition":{"x":254.84,"y":96.16},"labelHalo":true,"style":"solid","colorRole":"primary","arrows":true},{"id":"line_2","slope":-0.5,"yIntercept":4.0,"points":[{"x":-4.0,"y":6.0},{"x":6.0,"y":1.0}],"label":"y = -0,5x + 4","labelPosition":{"x":244.47,"y":156.4},"labelHalo":true,"style":"solid","colorRole":"secondary","arrows":true}],"points":[{"id":"inter","x":2.0,"y":3.0,"label":"(2 ; 3)","showCoords":true,"marker":"filled","colorRole":"accent","labelOffset":{"dx":15.22,"dy":28.57},"labelX":224.42,"labelY":134.77,"labelHalo":true}],"annotations":[],"altText":"Cartesian plane showing perpendicular straight lines y = 2x - 1 and y = -0,5x + 4 intersecting at right angles at (2 ; 3)."}
```

### Special Perpendicular Lines: Horizontal and Vertical

Every **horizontal line** ($y = c$, gradient $0$) is perpendicular to every **vertical line** ($x = k$, undefined gradient). They meet at a $90^\circ$ angle at $(k\ ;\ c)$, even though you cannot multiply $0$ by an undefined gradient.

```cartesian-diagram
{"version":"1.0","kind":"cartesian","viewBox":{"width":360,"height":320},"plotArea":{"x":40.0,"y":30.0,"width":282.0,"height":254.0},"domain":{"xMin":-5.0,"xMax":5.0,"yMin":-5.0,"yMax":5.0,"xStep":1.0,"yStep":1.0},"axes":{"xLabel":"x","yLabel":"y","originLabel":"0","arrows":true,"showGrid":true,"showMinorGrid":false,"showTickLabels":true,"tickLabelHalo":true,"xTickStep":1.0,"yTickStep":1.0},"lines":[{"id":"line_h","slope":0.0,"yIntercept":2.0,"points":[{"x":-5.0,"y":2.0},{"x":5.0,"y":2.0}],"label":"y = 2","labelPosition":{"x":259.96,"y":125.76},"labelHalo":true,"style":"solid","colorRole":"primary","arrows":true},{"id":"line_v","verticalX":-3.0,"points":[{"x":-3.0,"y":-5.0},{"x":-3.0,"y":5.0}],"label":"x = -3","labelPosition":{"x":66.94,"y":85.88},"labelHalo":true,"style":"solid","colorRole":"secondary","arrows":true}],"points":[{"id":"inter","x":-3.0,"y":2.0,"label":"(-3 ; 2)","showCoords":true,"marker":"filled","colorRole":"accent","labelOffset":{"dx":25.99,"dy":-18.33},"labelX":122.39,"labelY":87.87,"labelHalo":true}],"annotations":[],"altText":"Cartesian plane showing horizontal line y = 2 and vertical line x = -3 intersecting perpendicularly at (-3 ; 2)."}
```

## Rewrite Into Standard Form ($y = mx + c$) First

Never read the coefficient of $x$ as the gradient until $y$ is completely isolated on its own! If an equation is not yet in standard form (for example, $3y + 2x = 6$), rewrite it into $y = mx + c$ **first**, then compare gradients.

### Worked Example 2: Rewriting Before Comparing Gradients

Determine whether $3y + 2x = 6$ and $y = \dfrac{3}{2}x - 2$ are parallel, perpendicular, or neither.

1. Rewrite the rearranged equation $3y + 2x = 6$ into standard form $y = mx + c$:
   $$3y + 2x = 6$$
   $$3y = -2x + 6$$
   $$y = -\dfrac{2}{3}x + 2$$
2. Read both gradients:
   $$m_1 = -\dfrac{2}{3}$$
   $$m_2 = \dfrac{3}{2}$$
3. Multiply the two gradients to test for perpendicularity:
   $$m_1 \times m_2 = -\dfrac{2}{3} \times \dfrac{3}{2}$$
   $$m_1 \times m_2 = -1$$
4. Because $m_1 \times m_2 = -1$, the two lines are **perpendicular**.

```cartesian-diagram
{"version":"1.0","kind":"cartesian","viewBox":{"width":360,"height":320},"plotArea":{"x":40.0,"y":30.0,"width":282.0,"height":254.0},"domain":{"xMin":-5.0,"xMax":5.0,"yMin":-5.0,"yMax":5.0,"xStep":1.0,"yStep":1.0},"axes":{"xLabel":"x","yLabel":"y","originLabel":"0","arrows":true,"showGrid":true,"showMinorGrid":false,"showTickLabels":true,"tickLabelHalo":true,"xTickStep":1.0,"yTickStep":1.0},"lines":[{"id":"line_1","slope":-0.6667,"yIntercept":2.0,"points":[{"x":-4.5,"y":5.0},{"x":5.0,"y":-1.3333}],"label":"3y + 2x = 6","labelPosition":{"x":92.84,"y":90.79},"labelHalo":true,"style":"solid","colorRole":"primary","arrows":true},{"id":"line_2","slope":1.5,"yIntercept":-2.0,"points":[{"x":-2.0,"y":-5.0},{"x":4.6667,"y":5.0}],"label":"y = 1,5x - 2","labelPosition":{"x":233.32,"y":69.28},"labelHalo":true,"style":"solid","colorRole":"secondary","arrows":true}],"points":[{"id":"p1","x":0.0,"y":2.0,"label":"(0 ; 2)","showCoords":true,"marker":"filled","colorRole":"primary","labelOffset":{"dx":24.59,"dy":-18.33},"labelX":205.59,"labelY":87.87,"labelHalo":true},{"id":"p2","x":0.0,"y":-2.0,"label":"(0 ; -2)","showCoords":true,"marker":"filled","colorRole":"secondary","labelOffset":{"dx":25.99,"dy":18.33},"labelX":206.99,"labelY":226.13,"labelHalo":true}],"annotations":[],"altText":"Cartesian plane showing perpendicular lines 3y + 2x = 6 and y = 1,5x - 2 with y-intercepts (0 ; 2) and (0 ; -2)."}
```

### Worked Example 3: Solving for an Unknown Gradient Parameter $k$

The straight line $y = 3x + 1$ is perpendicular to $y = kx - 4$. Determine the value of $k$.

1. Read the two gradients:
   $$m_1 = 3$$
   $$m_2 = k$$
2. Apply the perpendicular gradient rule $m_1 \times m_2 = -1$:
   $$3 \times k = -1$$
   $$k = -\dfrac{1}{3}$$

## Testing Whether a Point Lies on a Line ($\text{LHS} = \text{RHS}$)

A point $(x\ ;\ y)$ lies on a straight line if and only if its coordinates **satisfy the equation**. Always calculate the **Left-Hand Side ($\text{LHS}$)** and the **Right-Hand Side ($\text{RHS}$)** **separately** — never assume they are equal before you finish substituting!

### Worked Example 4: Testing a Point Using $\text{LHS}$ and $\text{RHS}$ Separately

Test whether $P(4\ ;\ 7)$ and $Q(2\ ;\ 4)$ lie on the straight line $y = 3x - 5$.

**Test $P(4\ ;\ 7)$ (here $x = 4$ and $y = 7$):**
1. Evaluate the Left-Hand Side:
   $$\text{LHS} = y$$
   $$\text{LHS} = 7$$
2. Evaluate the Right-Hand Side:
   $$\text{RHS} = 3x - 5$$
   $$\text{RHS} = 3(4) - 5$$
   $$\text{RHS} = 12 - 5$$
   $$\text{RHS} = 7$$
3. Compare: $\text{LHS} = \text{RHS}$, so $P(4\ ;\ 7)$ satisfies the equation and **lies on the line** (`yes`).

**Test $Q(2\ ;\ 4)$ (here $x = 2$ and $y = 4$):**
1. Evaluate the Left-Hand Side:
   $$\text{LHS} = 4$$
2. Evaluate the Right-Hand Side:
   $$\text{RHS} = 3(2) - 5$$
   $$\text{RHS} = 6 - 5$$
   $$\text{RHS} = 1$$
3. Compare: $\text{LHS} \neq \text{RHS}$ (since $4 \neq 1$), so $Q(2\ ;\ 4)$ **does not lie on the line** (`no`).

```cartesian-diagram
{"version":"1.0","kind":"cartesian","viewBox":{"width":360,"height":320},"plotArea":{"x":40.0,"y":30.0,"width":282.0,"height":254.0},"domain":{"xMin":-2.0,"xMax":6.0,"yMin":-6.0,"yMax":8.0,"xStep":1.0,"yStep":1.0},"axes":{"xLabel":"x","yLabel":"y","originLabel":"0","arrows":true,"showGrid":true,"showMinorGrid":false,"showTickLabels":true,"tickLabelHalo":true,"xTickStep":2.0,"yTickStep":2.0},"lines":[{"id":"line_1","slope":3.0,"yIntercept":-5.0,"points":[{"x":-0.3333,"y":-6.0},{"x":4.3333,"y":8.0}],"label":"y = 3x - 5","labelPosition":{"x":264.84,"y":100.86},"labelHalo":true,"style":"solid","colorRole":"primary","arrows":true}],"points":[{"id":"p_on","x":4.0,"y":7.0,"label":"P(4 ; 7)","showCoords":true,"marker":"filled","colorRole":"accent","labelOffset":{"dx":26.6,"dy":18.33},"labelX":278.1,"labelY":66.47,"labelHalo":true},{"id":"p_off","x":2.0,"y":4.0,"label":"Q(2 ; 4)","showCoords":true,"marker":"hollow","colorRole":"secondary","labelOffset":{"dx":0.0,"dy":-20.92},"labelX":181.0,"labelY":81.65,"labelHalo":true}],"annotations":[],"altText":"Cartesian plane showing straight line y = 3x - 5 with point P(4 ; 7) lying on the line and point Q(2 ; 4) lying off the line."}
```

### Worked Example 5: Finding a Missing Coordinate $k$

The point $(k\ ;\ 10)$ lies on the straight line $y = 2x - 4$. Determine the value of $k$.

1. Because the point lies on the line, substitute $x = k$ and $y = 10$ into $\text{LHS} = \text{RHS}$:
   $$10 = 2k - 4$$
   $$14 = 2k$$
   $$k = 7$$

## Watch Out

- **Isolate $y$ before reading the gradient:** In $2y = 6x - 4$, the gradient is $3$, not $6$. Always rewrite equations not yet in standard form into $y = mx + c$ before comparing gradients.
- **Perpendicular means switch the sign and flip the fraction:** Changing the sign alone ($2 \to -2$) or flipping alone ($2 \to \dfrac{1}{2}$) does not give $m_1 \times m_2 = -1$. Both steps are required.
- **Keep $\text{LHS}$ and $\text{RHS}$ separate when testing a point:** Do not write $7 = 3(4) - 5$ at the start before you know whether the point lies on the line. Compute $\text{LHS}$ and $\text{RHS}$ separately, then conclude whether $\text{LHS} = \text{RHS}$.
- **Use South African notation:** Write coordinates with a semicolon $(x\ ;\ y)$ and decimals with a comma (for example, $-0{,}5$, never a decimal point).
