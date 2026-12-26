# Intercepts of Straight-Line Graphs

In Grade 9 CAPS, every non-horizontal and non-vertical straight line crosses both axes of the Cartesian plane. The two crossing points — the **$x$-intercept** and the **$y$-intercept** — let you read, analyse, and sketch any straight-line graph quickly and accurately. Always work step by step on paper with strictly one equals sign ($=$) per line, write coordinates in South African semicolon form $(x\ ;\ y)$, and use a decimal comma ($,$) whenever a decimal appears.

## Key Vocabulary

- **Cartesian Plane:** The flat coordinate grid formed by the horizontal $x$-axis and the vertical $y$-axis meeting at right angles at the origin $O(0\ ;\ 0)$.
- **Origin ($O$):** The reference point $(0\ ;\ 0)$ where the $x$-axis and $y$-axis cross.
- **Coordinate Pair $(x\ ;\ y)$:** An ordered pair locating a point on the Cartesian plane: the horizontal $x$-value comes first, followed by a semicolon, then the vertical $y$-value.
- **$x$-Intercept:** The point $(x\ ;\ 0)$ where a straight-line graph crosses the horizontal $x$-axis. Every point on the $x$-axis has $y = 0$.
- **$y$-Intercept:** The point $(0\ ;\ y)$ where a straight-line graph crosses the vertical $y$-axis. Every point on the $y$-axis has $x = 0$.
- **Gradient-Intercept Form ($y = mx + c$):** The standard Grade 9 linear equation where $m$ is the gradient (steepness) and $c$ is the $y$-intercept value.
- **Standard Form ($ax + by = c$ or $ax + by + d = 0$):** An algebraic form of a straight-line equation where the $x$- and $y$-terms appear on the same side of the equals sign.

## Core Rules and Step-by-Step Method

1. **Reading Intercepts From a Graph:**
   - Follow the straight line to where it crosses the **horizontal $x$-axis** to read $(x\ ;\ 0)$.
   - Follow the straight line to where it crosses the **vertical $y$-axis** to read $(0\ ;\ y)$.
2. **Calculating Intercepts From $y = mx + c$:**
   - **To find the $y$-intercept:** Substitute $x = 0$ into $y = mx + c$. The $mx$ term becomes $0$, leaving $y = c$.
   - **To find the $x$-intercept:** Substitute $y = 0$ into $y = mx + c$, isolate the $x$-term, and divide by $m$.
3. **Calculating Intercepts From Standard Form ($ax + by = c$ or $ax + by + d = 0$):**
   - **To find the $x$-intercept:** Substitute $y = 0$ directly so the $y$-term disappears, then solve for $x$.
   - **To find the $y$-intercept:** Substitute $x = 0$ directly so the $x$-term disappears, then solve for $y$.
   - Watch negative coefficients carefully when moving terms across $=$ or dividing.
4. **Applying and Interpreting Intercepts:**
   - If a question gives an $x$-intercept of $a$, substitute $(a\ ;\ 0)$ into the equation to solve for an unknown parameter ($c$ or $k$).
   - Distances from the origin $O(0\ ;\ 0)$ to an intercept are always positive: $OA = |x\text{-intercept}|$ and $OB = |y\text{-intercept}|$.
   - In a real-life linear graph, the $y$-intercept is the starting value (at $x = 0$) and the $x$-intercept is when the quantity reaches $0$ (at $y = 0$).

## Worked Example 1: Reading $x$- and $y$-Intercepts From a Straight-Line Graph

Use the Cartesian plane below to write down the coordinates of the $x$-intercept and the $y$-intercept of the straight line $y = 2x - 4$ in South African $(x\ ;\ y)$ form.

```cartesian-diagram
{
  "version": "1.0",
  "kind": "cartesian",
  "viewBox": {
    "width": 360,
    "height": 320
  },
  "plotArea": {
    "x": 40.0,
    "y": 30.0,
    "width": 282.0,
    "height": 254.0
  },
  "domain": {
    "xMin": -5.0,
    "xMax": 5.0,
    "yMin": -6.0,
    "yMax": 6.0,
    "xStep": 1.0,
    "yStep": 2.0
  },
  "axes": {
    "xLabel": "x",
    "yLabel": "y",
    "originLabel": "0",
    "arrows": true,
    "showGrid": true,
    "showMinorGrid": false,
    "showTickLabels": true,
    "tickLabelHalo": true,
    "xTickStep": 1.0,
    "yTickStep": 2.0
  },
  "lines": [
    {
      "id": "line_main",
      "slope": 2.0,
      "yIntercept": -4.0,
      "points": [
        {
          "x": -1.0,
          "y": -6.0
        },
        {
          "x": 5.0,
          "y": 6.0
        }
      ],
      "label": "y = 2x - 4",
      "labelPosition": {
        "x": 247.46,
        "y": 70.56
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "primary",
      "arrows": true,
      "highlightId": "line_main"
    }
  ],
  "points": [
    {
      "id": "pt_x_int",
      "x": 2.0,
      "y": 0.0,
      "label": "(2 ; 0)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": -13.31,
        "dy": -23.95
      },
      "labelX": 224.09,
      "labelY": 133.05,
      "labelHalo": true,
      "highlightId": "x_intercept"
    },
    {
      "id": "pt_y_int",
      "x": 0.0,
      "y": -4.0,
      "label": "(0 ; -4)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": -25.99,
        "dy": -18.33
      },
      "labelX": 155.01,
      "labelY": 223.34,
      "labelHalo": true,
      "highlightId": "y_intercept"
    }
  ],
  "annotations": [],
  "altText": "Cartesian plane showing a straight line crossing the x-axis at (2 ; 0) and the y-axis at (0 ; -4)."
}
```

**Solution:**

1. Follow the straight line until it crosses the horizontal $x$-axis. It crosses at $2$ on the $x$-axis, where $y = 0$:
   $$x\text{-intercept} = (2\ ;\ 0)$$
2. Follow the straight line until it crosses the vertical $y$-axis. It crosses at $-4$ on the $y$-axis, where $x = 0$:
   $$y\text{-intercept} = (0\ ;\ -4)$$

## Worked Example 2: Calculating Intercepts From $y = mx + c$ (With a Decimal-Comma Intercept)

Calculate the $x$-intercept and the $y$-intercept of the straight line $y = 2x - 3$.

```cartesian-diagram
{
  "version": "1.0",
  "kind": "cartesian",
  "viewBox": {
    "width": 360,
    "height": 320
  },
  "plotArea": {
    "x": 40.0,
    "y": 30.0,
    "width": 282.0,
    "height": 254.0
  },
  "domain": {
    "xMin": -5.0,
    "xMax": 5.0,
    "yMin": -5.0,
    "yMax": 5.0,
    "xStep": 1.0,
    "yStep": 1.0
  },
  "axes": {
    "xLabel": "x",
    "yLabel": "y",
    "originLabel": "0",
    "arrows": true,
    "showGrid": true,
    "showMinorGrid": false,
    "showTickLabels": true,
    "tickLabelHalo": true,
    "xTickStep": 1.0,
    "yTickStep": 1.0
  },
  "lines": [
    {
      "id": "line_main",
      "slope": 2.0,
      "yIntercept": -3.0,
      "points": [
        {
          "x": -1.0,
          "y": -5.0
        },
        {
          "x": 4.0,
          "y": 5.0
        }
      ],
      "label": "y = 2x - 3",
      "labelPosition": {
        "x": 227.91,
        "y": 75.6
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "primary",
      "arrows": true,
      "highlightId": "line_main"
    }
  ],
  "points": [
    {
      "id": "pt_x_int",
      "x": 1.5,
      "y": 0.0,
      "label": "(1,5 ; 0)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 39.93,
        "dy": -11.83
      },
      "labelX": 263.23,
      "labelY": 145.17,
      "labelHalo": true,
      "highlightId": "x_intercept"
    },
    {
      "id": "pt_y_int",
      "x": 0.0,
      "y": -3.0,
      "label": "(0 ; -3)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 25.99,
        "dy": 18.33
      },
      "labelX": 206.99,
      "labelY": 251.53,
      "labelHalo": true,
      "highlightId": "y_intercept"
    }
  ],
  "annotations": [],
  "altText": "Cartesian plane showing a straight line crossing the x-axis at (1,5 ; 0) and the y-axis at (0 ; -3)."
}
```

**Solution:**

1. **For the $y$-intercept, substitute $x = 0$:**
   $$y = 2(0) - 3$$
   $$y = -3$$
   The $y$-intercept is $(0\ ;\ -3)$.
2. **For the $x$-intercept, substitute $y = 0$:**
   $$0 = 2x - 3$$
   $$2x = 3$$
   $$x = \dfrac{3}{2}$$
   $$x = 1{,}5$$
   The $x$-intercept is $(1{,}5\ ;\ 0)$.

## Worked Example 3: Calculating Intercepts From Standard Form ($ax + by = c$)

Determine the $x$-intercept and the $y$-intercept of the straight line $3x - 2y = 12$.

```cartesian-diagram
{
  "version": "1.0",
  "kind": "cartesian",
  "viewBox": {
    "width": 360,
    "height": 320
  },
  "plotArea": {
    "x": 40.0,
    "y": 30.0,
    "width": 282.0,
    "height": 254.0
  },
  "domain": {
    "xMin": -6.0,
    "xMax": 6.0,
    "yMin": -8.0,
    "yMax": 8.0,
    "xStep": 2.0,
    "yStep": 2.0
  },
  "axes": {
    "xLabel": "x",
    "yLabel": "y",
    "originLabel": "0",
    "arrows": true,
    "showGrid": true,
    "showMinorGrid": false,
    "showTickLabels": true,
    "tickLabelHalo": true,
    "xTickStep": 2.0,
    "yTickStep": 2.0
  },
  "lines": [
    {
      "id": "line_main",
      "slope": 1.5,
      "yIntercept": -6.0,
      "points": [
        {
          "x": -1.3333,
          "y": -8.0
        },
        {
          "x": 6.0,
          "y": 3.0
        }
      ],
      "label": "3x - 2y = 12",
      "labelPosition": {
        "x": 237.14,
        "y": 248.22
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "primary",
      "arrows": true,
      "highlightId": "line_main"
    }
  ],
  "points": [
    {
      "id": "pt_x_int",
      "x": 4.0,
      "y": 0.0,
      "label": "(4 ; 0)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": -13.31,
        "dy": -23.95
      },
      "labelX": 261.69,
      "labelY": 133.05,
      "labelHalo": true,
      "highlightId": "x_intercept"
    },
    {
      "id": "pt_y_int",
      "x": 0.0,
      "y": -6.0,
      "label": "(0 ; -6)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 25.99,
        "dy": 18.33
      },
      "labelX": 206.99,
      "labelY": 270.58,
      "labelHalo": true,
      "highlightId": "y_intercept"
    }
  ],
  "annotations": [],
  "altText": "Cartesian plane showing a straight line crossing the x-axis at (4 ; 0) and the y-axis at (0 ; -6)."
}
```

**Solution:**

1. **For the $x$-intercept, substitute $y = 0$:**
   $$3x - 2(0) = 12$$
   $$3x = 12$$
   $$x = 4$$
   The $x$-intercept is $(4\ ;\ 0)$.
2. **For the $y$-intercept, substitute $x = 0$:**
   $$3(0) - 2y = 12$$
   $$-2y = 12$$
   $$y = -6$$
   The $y$-intercept is $(0\ ;\ -6)$.

## Worked Example 4: Standard Form With Zero on the Right-Hand Side ($ax + by + d = 0$)

Calculate the $y$-intercept of the straight line $2x + 4y - 10 = 0$.

**Solution:**

1. Substitute $x = 0$ directly into the equation:
   $$2(0) + 4y - 10 = 0$$
2. Simplify and move $-10$ across the equals sign:
   $$4y - 10 = 0$$
   $$4y = 10$$
3. Divide both sides by $4$ and write the terminating decimal with a South African decimal comma:
   $$y = \dfrac{10}{4}$$
   $$y = 2{,}5$$

## Worked Example 5: Applying Intercepts to Area and Unknown Parameters

### Part A: Area of $\triangle OAB$ Formed With the Axes

The straight line $y = -2x + 6$ cuts the $x$-axis at $A$ and the $y$-axis at $B$. Calculate the area of $\triangle OAB$, where $O$ is the origin $(0\ ;\ 0)$.

```cartesian-diagram
{
  "version": "1.0",
  "kind": "cartesian",
  "viewBox": {
    "width": 360,
    "height": 320
  },
  "plotArea": {
    "x": 40.0,
    "y": 30.0,
    "width": 282.0,
    "height": 254.0
  },
  "domain": {
    "xMin": -5.0,
    "xMax": 5.0,
    "yMin": -8.0,
    "yMax": 8.0,
    "xStep": 1.0,
    "yStep": 2.0
  },
  "axes": {
    "xLabel": "x",
    "yLabel": "y",
    "originLabel": "0",
    "arrows": true,
    "showGrid": true,
    "showMinorGrid": false,
    "showTickLabels": true,
    "tickLabelHalo": true,
    "xTickStep": 1.0,
    "yTickStep": 2.0
  },
  "lines": [
    {
      "id": "line_main",
      "slope": -2.0,
      "yIntercept": 6.0,
      "points": [
        {
          "x": -1.0,
          "y": 8.0
        },
        {
          "x": 5.0,
          "y": -4.0
        }
      ],
      "label": "y = -2x + 6",
      "labelPosition": {
        "x": 250.66,
        "y": 197.42
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "primary",
      "arrows": true,
      "highlightId": "line_main"
    }
  ],
  "points": [
    {
      "id": "pt_x_int",
      "x": 3.0,
      "y": 0.0,
      "label": "A(3 ; 0)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 14.39,
        "dy": -23.95
      },
      "labelX": 279.99,
      "labelY": 133.05,
      "labelHalo": true,
      "highlightId": "x_intercept"
    },
    {
      "id": "pt_y_int",
      "x": 0.0,
      "y": 6.0,
      "label": "B(0 ; 6)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 34.75,
        "dy": -9.92
      },
      "labelX": 215.75,
      "labelY": 51.83,
      "labelHalo": true,
      "highlightId": "y_intercept"
    }
  ],
  "annotations": [],
  "altText": "Cartesian plane showing a straight line crossing the x-axis at (3 ; 0) and the y-axis at (0 ; 6)."
}
```

**Solution:**

1. Find the $x$-intercept $A$ by setting $y = 0$:
   $$0 = -2x + 6$$
   $$2x = 6$$
   $$x = 3$$
   So $A(3\ ;\ 0)$ and $OA = 3$ units.
2. Find the $y$-intercept $B$ by setting $x = 0$:
   $$y = -2(0) + 6$$
   $$y = 6$$
   So $B(0\ ;\ 6)$ and $OB = 6$ units.
3. Because the $x$-axis and $y$-axis meet at $90^\circ$, $\triangle OAB$ is right-angled at $O$:
   $$\text{Area of }\triangle OAB = \dfrac{1}{2} \times OA \times OB$$
   $$\text{Area of }\triangle OAB = \dfrac{1}{2} \times 3 \times 6$$
   $$\text{Area of }\triangle OAB = 9\text{ square units}$$

### Part B: Finding an Unknown Constant $c$ From a Given Intercept

The straight line $y = 2x + c$ has an $x$-intercept of $3$. Calculate the value of $c$.

**Solution:**

1. An $x$-intercept of $3$ means the line passes through $(3\ ;\ 0)$.
2. Substitute $x = 3$ and $y = 0$ into $y = 2x + c$:
   $$0 = 2(3) + c$$
   $$0 = 6 + c$$
   $$c = -6$$

## Watch Out: Common Mistakes

### Trap 1: Swapping the Coordinates in $(x\ ;\ y)$ Form
- **Incorrect:** Writing the $x$-intercept at $2$ on the $x$-axis as $(0\ ;\ 2)$, or using a comma as in $(2, 0)$.
- **Correct:** Always write $(x\ ;\ y)$ with a semicolon: on the $x$-axis $y = 0$, so the $x$-intercept is $(2\ ;\ 0)$.
- **Why this happens:** Forgetting that the first number is always the horizontal $x$-value and the second number is always the vertical $y$-value.

### Trap 2: Reading the Constant $c$ as the $x$-Intercept
- **Incorrect:** Looking at $y = 2x - 6$ and claiming the $x$-intercept is $-6$.
- **Correct:** The constant $-6$ is the **$y$-intercept** (when $x = 0$). For the $x$-intercept, substitute $y = 0$ to solve $0 = 2x - 6$, giving $x = 3$.
- **Why this happens:** Confusing the constant term $c$ with the $x$-intercept instead of substituting $y = 0$.

### Trap 3: Forgetting to Flip the Sign When Moving a Term Across $=$
- **Incorrect:** Solving $0 = 2x - 6$ as $2x = -6$, giving $x = -3$.
- **Correct:** Add $6$ to both sides so $2x = 6$, then divide by $2$ to obtain $x = 3$.
- **Why this happens:** Moving a term across the equals sign without applying the inverse operation.

### Trap 4: Using a Negative Value for Distance From the Origin
- **Incorrect:** Finding an $x$-intercept of $-4$ and stating the distance from the origin is $-4$ units.
- **Correct:** Distance is always positive, so the distance from $O(0\ ;\ 0)$ to $(-4\ ;\ 0)$ is $|-4| = 4$ units.
- **Why this happens:** Confusing a point’s signed coordinate with its positive length from the origin.
