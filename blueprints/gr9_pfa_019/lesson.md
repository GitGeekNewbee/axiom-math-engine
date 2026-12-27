# Determining the Equation of a Straight Line

This capstone lesson brings together everything you have mastered in Term 3 Linear Graphs: reading intercepts, calculating gradients, working with special horizontal and vertical lines, and applying parallel and perpendicular gradient rules. Given a graph, a table of values, two points, or a geometric relationship, you will determine the exact equation of a straight line in standard form $y = mx + c$ (or as a special line $y = c$ or $x = k$).

Always write coordinates in South African semicolon form $(x\ ;\ y)$, use a decimal comma ($,$) whenever a decimal appears, and keep strictly one equals sign ($=$) per line in your working.

## Key Vocabulary

- **Standard Form ($y = mx + c$):** The standard form of a slanted straight-line equation in Grade 9 CAPS, where $m$ is the gradient and $c$ is the $y$-intercept $(0\ ;\ c)$.
- **Gradient Formula ($m = \dfrac{y_2 - y_1}{x_2 - x_1}$):** The exact ratio of vertical change ($\Delta y$) to horizontal change ($\Delta x$) between any two distinct points $(x_1\ ;\ y_1)$ and $(x_2\ ;\ y_2)$ on a line.
- **Substitution Method:** Replacing $x$ and $y$ in $y = mx + c$ with the coordinates of a known point $(x_1\ ;\ y_1)$ after finding $m$, so you can solve for the unknown $y$-intercept $c$.
- **Special Lines ($y = c$ and $x = k$):** A horizontal line through $(a\ ;\ b)$ has gradient $0$ and equation $y = b$; a vertical line through $(a\ ;\ b)$ has an undefined gradient and equation $x = a$.
- **Integrated Multi-Line Graph:** A single Cartesian plane displaying multiple related lines (such as parallel lines $f$ and $g$ together with a horizontal or vertical special line $h$), where information from one line helps determine equations and intercepts of another.

## Method 1: Using the $y$-Intercept and Another Point (or Graph / Two Intercepts)

Whenever you are given a graph (or two points) where the **$y$-intercept $(0\ ;\ c)$** is already visible, you already know $c$ immediately:

1. Read $c$ directly from the $y$-intercept $(0\ ;\ c)$.
2. Calculate the gradient $m = \dfrac{y_2 - y_1}{x_2 - x_1}$ using $(0\ ;\ c)$ and the second marked point.
3. Substitute $m$ and $c$ into standard form $y = mx + c$.

### Worked Example 1a: From a Graph With $(0\ ;\ 3)$ and $(2\ ;\ 7)$

Determine the equation of the straight line passing through $(0\ ;\ 3)$ and $(2\ ;\ 7)$.

1. Read the $y$-intercept directly from $(0\ ;\ 3)$:
   $$c = 3$$
2. Calculate the gradient between $(0\ ;\ 3)$ and $(2\ ;\ 7)$:
   $$m = \dfrac{7 - 3}{2 - 0}$$
   $$m = \dfrac{4}{2}$$
   $$m = 2$$
3. Substitute $m = 2$ and $c = 3$ into $y = mx + c$:
   $$y = 2x + 3$$

```cartesian-diagram
{"version":"1.0","kind":"cartesian","viewBox":{"width":360,"height":320},"plotArea":{"x":40.0,"y":30.0,"width":282.0,"height":254.0},"domain":{"xMin":-3.0,"xMax":4.0,"yMin":-2.0,"yMax":8.0,"xStep":1.0,"yStep":1.0},"axes":{"xLabel":"x","yLabel":"y","originLabel":"0","arrows":true,"showGrid":true,"showMinorGrid":false,"showTickLabels":true,"tickLabelHalo":true,"xTickStep":2.0,"yTickStep":2.0},"lines":[{"id":"l1","slope":2.0,"yIntercept":3.0,"points":[{"x":-2.5,"y":-2.0},{"x":2.5,"y":8.0}],"label":"y = 2x + 3","labelPosition":{"x":252.48,"y":103.33},"labelHalo":true,"style":"solid","colorRole":"primary","arrows":true}],"points":[{"id":"p1","x":0.0,"y":3.0,"label":"(0 ; 3)","showCoords":true,"marker":"filled","colorRole":"accent","labelOffset":{"dx":24.59,"dy":18.33},"labelX":185.45,"labelY":175.33,"labelHalo":true},{"id":"p2","x":2.0,"y":7.0,"label":"(2 ; 7)","showCoords":true,"marker":"filled","colorRole":"primary","labelOffset":{"dx":13.31,"dy":23.95},"labelX":254.74,"labelY":79.35,"labelHalo":true}],"annotations":[],"altText":"Cartesian plane showing straight line y = 2x + 3 passing through y-intercept (0 ; 3) and (2 ; 7)."}
```

### Worked Example 1b: From Two Intercepts $(0\ ;\ 2)$ and $(4\ ;\ 0)$

Determine the equation of the straight line with $y$-intercept $(0\ ;\ 2)$ and $x$-intercept $(4\ ;\ 0)$.

1. Read $c$ from the $y$-intercept $(0\ ;\ 2)$:
   $$c = 2$$
2. Calculate the gradient using $(0\ ;\ 2)$ and $(4\ ;\ 0)$:
   $$m = \dfrac{0 - 2}{4 - 0}$$
   $$m = \dfrac{-2}{4}$$
   $$m = -\dfrac{1}{2}$$
3. Substitute $m = -\dfrac{1}{2}$ (or $-0{,}5$) and $c = 2$ into $y = mx + c$:
   $$y = -\dfrac{1}{2}x + 2$$

```cartesian-diagram
{"version":"1.0","kind":"cartesian","viewBox":{"width":360,"height":320},"plotArea":{"x":40.0,"y":30.0,"width":282.0,"height":254.0},"domain":{"xMin":-3.0,"xMax":5.0,"yMin":-3.0,"yMax":5.0,"xStep":1.0,"yStep":1.0},"axes":{"xLabel":"x","yLabel":"y","originLabel":"0","arrows":true,"showGrid":true,"showMinorGrid":false,"showTickLabels":true,"tickLabelHalo":true,"xTickStep":1.0,"yTickStep":1.0},"lines":[{"id":"l1","slope":-0.5,"yIntercept":2.0,"points":[{"x":-3.0,"y":3.5},{"x":5.0,"y":-0.5}],"label":"y = -0,5x + 2","labelPosition":{"x":275.45,"y":149.35},"labelHalo":true,"style":"solid","colorRole":"primary","arrows":true}],"points":[{"id":"p1","x":0.0,"y":2.0,"label":"(0 ; 2)","showCoords":true,"marker":"filled","colorRole":"accent","labelOffset":{"dx":24.59,"dy":-18.33},"labelX":170.34,"labelY":106.92,"labelHalo":true},{"id":"p2","x":4.0,"y":0.0,"label":"(4 ; 0)","showCoords":true,"marker":"filled","colorRole":"primary","labelOffset":{"dx":0.0,"dy":-20.92},"labelX":286.75,"labelY":167.83,"labelHalo":true}],"annotations":[],"altText":"Cartesian plane showing straight line y = -0,5x + 2 passing through (0 ; 2) and (4 ; 0)."}
```

## Method 2: Using Gradient $m$ and One Point $(x_1\ ;\ y_1)$

When you know the gradient $m$ and one point $(x_1\ ;\ y_1)$ that is not on the $y$-axis, substitute $m$, $x_1$, and $y_1$ into $y = mx + c$ to solve for $c$.

### Worked Example 2: Gradient $m = 3$ Through $(1\ ;\ 5)$

Determine the equation of the straight line with gradient $m = 3$ that passes through $(1\ ;\ 5)$.

1. Write standard form and substitute $m = 3$:
   $$y = 3x + c$$
2. Substitute the point $(1\ ;\ 5)$ (so $x = 1$ and $y = 5$):
   $$5 = 3(1) + c$$
   $$5 = 3 + c$$
   $$c = 2$$
3. Write the final equation in standard form:
   $$y = 3x + 2$$

```cartesian-diagram
{"version":"1.0","kind":"cartesian","viewBox":{"width":360,"height":320},"plotArea":{"x":40.0,"y":30.0,"width":282.0,"height":254.0},"domain":{"xMin":-3.0,"xMax":4.0,"yMin":-4.0,"yMax":8.0,"xStep":1.0,"yStep":1.0},"axes":{"xLabel":"x","yLabel":"y","originLabel":"0","arrows":true,"showGrid":true,"showMinorGrid":false,"showTickLabels":true,"tickLabelHalo":true,"xTickStep":2.0,"yTickStep":2.0},"lines":[{"id":"l1","slope":3.0,"yIntercept":2.0,"points":[{"x":-2.0,"y":-4.0},{"x":2.0,"y":8.0}],"label":"y = 3x + 2","labelPosition":{"x":229.2,"y":126.02},"labelHalo":true,"style":"solid","colorRole":"primary","arrows":true}],"points":[{"id":"p1","x":1.0,"y":5.0,"label":"(1 ; 5)","showCoords":true,"marker":"filled","colorRole":"accent","labelOffset":{"dx":29.18,"dy":0.0},"labelX":230.32,"labelY":93.5,"labelHalo":true},{"id":"p2","x":0.0,"y":2.0,"label":"(0 ; 2)","showCoords":true,"marker":"filled","colorRole":"secondary","labelOffset":{"dx":29.77,"dy":0.0},"labelX":190.63,"labelY":157.0,"labelHalo":true}],"annotations":[],"altText":"Cartesian plane showing straight line y = 3x + 2 with gradient 3 passing through (1 ; 5) and y-intercept (0 ; 2)."}
```

## Method 3: Using Two General Points (Neither Is the $y$-Intercept)

When you are given two general points (or a table of values) and neither point is $(0\ ;\ c)$, combine the gradient formula with Method 2:

1. Calculate $m = \dfrac{y_2 - y_1}{x_2 - x_1}$.
2. Substitute $m$ and **either** of the two points into $y = mx + c$ to solve for $c$.
3. Write the final equation $y = mx + c$ (and mentally check with the other point!).

### Worked Example 3: Passing Through $(-1\ ;\ 5)$ and $(2\ ;\ -1)$

Determine the equation of the straight line passing through $(-1\ ;\ 5)$ and $(2\ ;\ -1)$.

1. Calculate the gradient $m$:
   $$m = \dfrac{-1 - 5}{2 - (-1)}$$
   $$m = \dfrac{-6}{3}$$
   $$m = -2$$
2. Substitute $m = -2$ and the point $(2\ ;\ -1)$ into $y = mx + c$:
   $$-1 = -2(2) + c$$
   $$-1 = -4 + c$$
   $$c = 3$$
3. Write the final equation in standard form:
   $$y = -2x + 3$$

```cartesian-diagram
{"version":"1.0","kind":"cartesian","viewBox":{"width":360,"height":320},"plotArea":{"x":40.0,"y":30.0,"width":282.0,"height":254.0},"domain":{"xMin":-4.0,"xMax":4.0,"yMin":-4.0,"yMax":6.0,"xStep":1.0,"yStep":1.0},"axes":{"xLabel":"x","yLabel":"y","originLabel":"0","arrows":true,"showGrid":true,"showMinorGrid":false,"showTickLabels":true,"tickLabelHalo":true,"xTickStep":2.0,"yTickStep":2.0},"lines":[{"id":"l1","slope":-2.0,"yIntercept":3.0,"points":[{"x":-1.5,"y":6.0},{"x":3.5,"y":-4.0}],"label":"y = -2x + 3","labelPosition":{"x":304.85,"y":212.31},"labelHalo":true,"style":"solid","colorRole":"primary","arrows":true}],"points":[{"id":"p1","x":-1.0,"y":5.0,"label":"(-1 ; 5)","showCoords":true,"marker":"filled","colorRole":"primary","labelOffset":{"dx":-25.56,"dy":18.33},"labelX":120.19,"labelY":73.73,"labelHalo":true},{"id":"p2","x":2.0,"y":-1.0,"label":"(2 ; -1)","showCoords":true,"marker":"filled","colorRole":"accent","labelOffset":{"dx":-25.56,"dy":18.33},"labelX":225.94,"labelY":226.13,"labelHalo":true}],"annotations":[],"altText":"Cartesian plane showing straight line y = -2x + 3 passing through (-1 ; 5) and (2 ; -1)."}
```

## Method 4: Parallel and Perpendicular Lines Through a Point and Integrated Multi-Line Graphs

In Grade 9 CAPS exams, you often find the gradient $m$ indirectly from a **parallel** ($m_2 = m_1$) or **perpendicular** ($m_1 \times m_2 = -1$) relationship, or by analysing several lines drawn on one Cartesian plane.

### Worked Example 4a: Perpendicular Line Through a Point

Determine the equation of the straight line perpendicular to $y = 2x - 1$ that passes through $(4\ ;\ 1)$.

1. Read the gradient of $y = 2x - 1$:
   $$m_1 = 2$$
2. Switch the sign and flip the fraction ($m_1 \times m_2 = -1$):
   $$m_2 = -\dfrac{1}{2}$$
3. Substitute $m_2 = -\dfrac{1}{2}$ and $(4\ ;\ 1)$ into $y = mx + c$:
   $$1 = -\dfrac{1}{2}(4) + c$$
   $$1 = -2 + c$$
   $$c = 3$$
4. Write the final equation in standard form:
   $$y = -\dfrac{1}{2}x + 3$$

### Worked Example 4b: Integrated Multi-Line Exam Graph

In the Cartesian plane below, line $f$ has equation $y = 2x + 2$, line $g$ is **parallel** to line $f$ with $y$-intercept $(0\ ;\ -4)$, and line $h$ is a horizontal line passing through $(0\ ;\ 4)$.

```cartesian-diagram
{"version":"1.0","kind":"cartesian","viewBox":{"width":360,"height":320},"plotArea":{"x":40.0,"y":30.0,"width":282.0,"height":254.0},"domain":{"xMin":-5.0,"xMax":5.0,"yMin":-6.0,"yMax":6.0,"xStep":1.0,"yStep":1.0},"axes":{"xLabel":"x","yLabel":"y","originLabel":"0","arrows":true,"showGrid":true,"showMinorGrid":false,"showTickLabels":true,"tickLabelHalo":true,"xTickStep":2.0,"yTickStep":2.0},"lines":[{"id":"line_f","slope":2.0,"yIntercept":2.0,"points":[{"x":-4.0,"y":-6.0},{"x":2.0,"y":6.0}],"label":"f","labelPosition":{"x":214.22,"y":95.1},"labelHalo":true,"style":"solid","colorRole":"primary","arrows":true},{"id":"line_g","slope":2.0,"yIntercept":-4.0,"points":[{"x":-1.0,"y":-6.0},{"x":5.0,"y":6.0}],"label":"g","labelPosition":{"x":298.82,"y":95.1},"labelHalo":true,"style":"solid","colorRole":"secondary","arrows":true},{"id":"line_h","slope":0.0,"yIntercept":4.0,"points":[{"x":-5.0,"y":4.0},{"x":5.0,"y":4.0}],"label":"h","labelPosition":{"x":259.96,"y":91.89},"labelHalo":true,"style":"solid","colorRole":"accent","arrows":true}],"points":[{"id":"pt_f0","x":0.0,"y":2.0,"label":"(0 ; 2)","showCoords":true,"marker":"filled","colorRole":"primary","labelOffset":{"dx":29.78,"dy":0.0},"labelX":210.78,"labelY":114.67,"labelHalo":true},{"id":"pt_g0","x":0.0,"y":-4.0,"label":"(0 ; -4)","showCoords":true,"marker":"filled","colorRole":"secondary","labelOffset":{"dx":-25.99,"dy":-18.33},"labelX":155.01,"labelY":223.34,"labelHalo":true},{"id":"pt_a","x":2.0,"y":0.0,"label":"A","showCoords":false,"marker":"filled","colorRole":"accent","labelOffset":{"dx":-13.76,"dy":-14.79},"labelX":223.64,"labelY":142.21,"labelHalo":true}],"annotations":[],"altText":"Integrated Cartesian plane showing parallel lines f (through (0 ; 2)) and g (through (0 ; -4) and x-intercept A), plus horizontal line h at y = 4."}
```

1. **Equation of $g$:** Because $g \parallel f$, $m_g = 2$, and its $y$-intercept is $(0\ ;\ -4)$, so:
   $$y = 2x - 4$$
2. **Coordinates of $x$-intercept $A$ of line $g$:** Set $y = 0$ in $y = 2x - 4$:
   $$0 = 2x - 4$$
   $$2x = 4$$
   $$x = 2$$
   Therefore, $A$ is $(2\ ;\ 0)$.
3. **Equation of horizontal line $h$:** Every point on $h$ has $y$-coordinate $4$, so:
   $$y = 4$$

## Watch Out

- **Always write the full equation:** Do not stop after finding $c = 2$; finalise your answer as $y = 3x + 2$ (including $y =$ or $x =$).
- **Rewrite equations not yet in standard form first:** Before finding a parallel or perpendicular gradient from an equation like $2y + 4x = 6$, isolate $y$ into standard form $y = mx + c$ first.
- **Keep coordinates in $(x\ ;\ y)$ order and use brackets around negative numbers:** Substituting $(-1\ ;\ 5)$ carefully prevents sign slips when subtracting negative values in $m = \dfrac{y_2 - y_1}{x_2 - x_1}$.
- **Use South African notation:** Write coordinates with a semicolon $(x\ ;\ y)$ and decimals with a comma (for example, $y = 0{,}5x + 1$, never a decimal point).
