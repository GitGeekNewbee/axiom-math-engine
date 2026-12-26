# Gradient and Special Lines

In Grade 9 CAPS, the **gradient** ($m$) of a straight-line graph measures both its **steepness** and its **direction** (whether the line rises or falls from left to right). By reading coordinate pairs accurately in South African $(x\ ;\ y)$ form and applying the gradient formula on paper — strictly one equals sign ($=$) per line — you can analyse any sloping, horizontal, or vertical straight line.

## Key Vocabulary

- **Coordinate Pair $(x\ ;\ y)$:** An ordered pair locating a point on the Cartesian plane. Always read and write the **horizontal $x$-value** (input / domain) first, followed by a semicolon, then the **vertical $y$-value** (output / range) second.
- **Gradient ($m$):** The constant rate of vertical change ($\Delta y$, called the **rise**) divided by horizontal change ($\Delta x$, called the **run**) between any two distinct points on a straight line:
  $$m = \dfrac{y_2 - y_1}{x_2 - x_1}$$
- **Positive Gradient ($m > 0$):** A straight line that slopes **upwards** from left to right (as $x$ increases, $y$ increases).
- **Negative Gradient ($m < 0$):** A straight line that slopes **downwards** from left to right (as $x$ increases, $y$ decreases).
- **Horizontal Line ($y = c$):** A flat straight line parallel to the $x$-axis where every point has the same $y$-value $c$. Its gradient is $m = 0$.
- **Vertical Line ($x = k$):** An upright straight line parallel to the $y$-axis where every point has the same $x$-value $k$. Its gradient is **undefined** because $\Delta x = 0$ and division by $0$ is undefined.
- **Steepness ($|m|$):** How steeply a line rises or falls. A line with a larger absolute value $|m|$ is steeper, regardless of whether $m$ is positive or negative.

## Core Rules and Step-by-Step Method

1. **Always Read $(x\ ;\ y)$ in the Correct Order:**
   - **On a Cartesian graph:** Move horizontally along the $x$-axis first to read $x$, then move vertically parallel to the $y$-axis to read $y$.
   - **In a table of values:** Each column gives one ordered pair $(x\ ;\ y)$ — take the input $x$-value (domain) first and the matching output $y$-value (range) second.
2. **Calculating Gradient From Two Points:**
   - Label the two points $(x_1\ ;\ y_1)$ and $(x_2\ ;\ y_2)$.
   - Substitute into $m = \dfrac{y_2 - y_1}{x_2 - x_1}$, keeping vertical change ($\Delta y$) in the **numerator** and horizontal change ($\Delta x$) in the **denominator**.
   - Place negative numbers in brackets when subtracting, for example $5 - (-3)$ becomes $5 + 3$, giving $8$.
   - Simplify the fraction completely (or write an exact terminating decimal with a South African decimal comma, such as $-0{,}5$).
3. **Recognising Special Lines:**
   - **Horizontal line:** All $y$-coordinates are identical ($y_2 - y_1 = 0$), so the numerator is $0$, giving $m = 0$ and the equation $y = c$.
   - **Vertical line:** All $x$-coordinates are identical ($x_2 - x_1 = 0$), so the denominator is $0$. The gradient is **undefined** and the equation is $x = k$.
4. **Comparing Steepness and Solving for an Unknown Coordinate:**
   - Compare steepness using $|m|$ (for example, $m = -3$ is steeper than $m = 2$ because $|-3| > |2|$).
   - To find an unknown coordinate $k$, substitute the known gradient $m$ and coordinates into $m = \dfrac{y_2 - y_1}{x_2 - x_1}$ and solve the linear equation step by step on paper.

## Worked Example 1: Reading Coordinates and Calculating a Positive Gradient From a Graph

Use the straight-line graph below to read the coordinates of $A$ and $B$ and calculate the gradient $m$.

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
      "yIntercept": 0.0,
      "points": [
        {
          "x": -3.0,
          "y": -6.0
        },
        {
          "x": 3.0,
          "y": 6.0
        }
      ],
      "label": "y = 2x",
      "labelPosition": {
        "x": 266.87,
        "y": 105.64
      },
      "labelHalo": true,
      "leaderTo": {
        "x": 231.04,
        "y": 87.25
      },
      "style": "solid",
      "colorRole": "primary",
      "arrows": true,
      "highlightId": "line_main"
    }
  ],
  "points": [
    {
      "id": "pt_a",
      "x": -1.0,
      "y": -2.0,
      "label": "A(-1 ; -2)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": -40.97,
        "dy": 0.0
      },
      "labelX": 111.83,
      "labelY": 199.33,
      "labelHalo": true,
      "highlightId": "pt_a"
    },
    {
      "id": "pt_b",
      "x": 2.0,
      "y": 4.0,
      "label": "B(2 ; 4)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": -26.6,
        "dy": -18.33
      },
      "labelX": 210.8,
      "labelY": 54.0,
      "labelHalo": true,
      "highlightId": "pt_b"
    }
  ],
  "annotations": [
    {
      "type": "gradient_triangle",
      "id": "tri_grad",
      "fromPoint": {
        "x": -1.0,
        "y": -2.0
      },
      "toPoint": {
        "x": 2.0,
        "y": 4.0
      },
      "corner": "horizontal_first",
      "riseLabel": "Δy = 6",
      "runLabel": "Δx = 3",
      "riseLabelPosition": {
        "x": 271.65,
        "y": 135.83
      },
      "runLabelPosition": {
        "x": 212.02,
        "y": 217.45
      },
      "labelHalo": true,
      "showRightAngle": true,
      "colorRole": "accent",
      "highlightId": "grad_tri"
    }
  ],
  "altText": "Cartesian plane showing a straight line passing through A(-1 ; -2) and B(2 ; 4) with a right-angled gradient triangle showing run Δx = 3 and rise Δy = 6."
}
```

**Solution:**

1. Read each point as $(x\ ;\ y)$ — horizontal $x$-value first, vertical $y$-value second:
   - Point $A$ is $1$ unit left and $2$ units down: $A(-1\ ;\ -2)$.
   - Point $B$ is $2$ units right and $4$ units up: $B(2\ ;\ 4)$.
2. Use the gradient triangle ($\Delta x = 3$ and $\Delta y = 6$) or substitute into the gradient formula:
   $$m = \dfrac{y_2 - y_1}{x_2 - x_1}$$
   $$m = \dfrac{4 - (-2)}{2 - (-1)}$$
   $$m = \dfrac{4 + 2}{2 + 1}$$
   $$m = \dfrac{6}{3}$$
   $$m = 2$$
3. Check the direction: the line slopes upwards from left to right, which matches a positive gradient $m = 2$.

## Worked Example 2: Calculating a Negative Fractional Gradient From a Graph

Read the coordinates of $A$ and $B$ on the straight-line graph below and calculate the gradient $m$.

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
      "slope": -0.5,
      "yIntercept": 2.0,
      "points": [
        {
          "x": -5.0,
          "y": 4.5
        },
        {
          "x": 5.0,
          "y": -0.5
        }
      ],
      "labelHalo": true,
      "style": "solid",
      "colorRole": "primary",
      "arrows": true,
      "highlightId": "line_main"
    }
  ],
  "points": [
    {
      "id": "pt_a",
      "x": -2.0,
      "y": 3.0,
      "label": "A(-2 ; 3)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": -13.24,
        "dy": 19.33
      },
      "labelX": 111.36,
      "labelY": 100.13,
      "labelHalo": true,
      "highlightId": "pt_a"
    },
    {
      "id": "pt_b",
      "x": 2.0,
      "y": 1.0,
      "label": "B(2 ; 1)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 49.01,
        "dy": 0.0
      },
      "labelX": 286.41,
      "labelY": 131.6,
      "leaderTo": {
        "x": 243.9,
        "y": 131.6
      },
      "labelHalo": true,
      "highlightId": "pt_b"
    }
  ],
  "annotations": [
    {
      "type": "gradient_triangle",
      "id": "tri_grad",
      "fromPoint": {
        "x": -2.0,
        "y": 3.0
      },
      "toPoint": {
        "x": 2.0,
        "y": 1.0
      },
      "corner": "horizontal_first",
      "riseLabel": "Δy = -2",
      "runLabel": "Δx = 4",
      "riseLabelPosition": {
        "x": 274.69,
        "y": 106.2
      },
      "runLabelPosition": {
        "x": 214.84,
        "y": 62.69
      },
      "labelHalo": true,
      "showRightAngle": true,
      "colorRole": "accent",
      "highlightId": "grad_tri"
    }
  ],
  "altText": "Cartesian plane showing a downward-sloping straight line passing through A(-2 ; 3) and B(2 ; 1) with a gradient triangle showing run Δx = 4 and rise Δy = -2."
}
```

**Solution:**

1. Read the horizontal $x$-coordinate first and the vertical $y$-coordinate second for each point:
   - $A(-2\ ;\ 3)$ and $B(2\ ;\ 1)$.
2. Apply the gradient formula:
   $$m = \dfrac{y_2 - y_1}{x_2 - x_1}$$
   $$m = \dfrac{1 - 3}{2 - (-2)}$$
   $$m = \dfrac{-2}{4}$$
   $$m = -\dfrac{1}{2}$$
   $$m = -0{,}5$$
3. Check the direction: the line slopes downwards from left to right, confirming the negative gradient.

## Worked Example 3: Calculating Gradient From a Table of Values

The table below shows input ($x$) and output ($y$) values for a straight line. Calculate the gradient $m$.

| $x$ (input) | $-2$ | $0$ | $2$ | $4$ |
| :--- | :---: | :---: | :---: | :---: |
| $y$ (output) | $7$ | $3$ | $-1$ | $-5$ |

**Solution:**

1. Extract any two ordered pairs $(x\ ;\ y)$ from the columns — $x$ first, $y$ second:
   - First point: $(-2\ ;\ 7)$
   - Second point: $(2\ ;\ -1)$
2. Substitute into the gradient formula, placing brackets around negative values:
   $$m = \dfrac{y_2 - y_1}{x_2 - x_1}$$
   $$m = \dfrac{-1 - 7}{2 - (-2)}$$
   $$m = \dfrac{-8}{2 + 2}$$
   $$m = \dfrac{-8}{4}$$
   $$m = -2$$

## Worked Example 4: Special Lines (Horizontal and Vertical)

### Part A: Horizontal Line ($y = 3$)

Find the gradient and equation of the horizontal straight line passing through $A(-3\ ;\ 3)$ and $B(2\ ;\ 3)$.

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
      "id": "line_horiz",
      "slope": 0.0,
      "yIntercept": 3.0,
      "points": [
        {
          "x": -5.0,
          "y": 3.0
        },
        {
          "x": 5.0,
          "y": 3.0
        }
      ],
      "label": "y = 3",
      "labelPosition": {
        "x": 259.96,
        "y": 100.36
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "primary",
      "arrows": true,
      "highlightId": "line_horiz"
    }
  ],
  "points": [
    {
      "id": "pt_a",
      "x": -3.0,
      "y": 3.0,
      "label": "A(-3 ; 3)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 0.0,
        "dy": -20.92
      },
      "labelX": 96.4,
      "labelY": 59.88,
      "labelHalo": true,
      "highlightId": "pt_a"
    },
    {
      "id": "pt_b",
      "x": 2.0,
      "y": 3.0,
      "label": "B(2 ; 3)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 0.0,
        "dy": -20.92
      },
      "labelX": 237.4,
      "labelY": 59.88,
      "labelHalo": true,
      "highlightId": "pt_b"
    }
  ],
  "annotations": [],
  "altText": "Cartesian plane showing the horizontal line y = 3 passing through A(-3 ; 3) and B(2 ; 3) with gradient 0."
}
```

**Solution:**

1. Notice that both points have the same $y$-value ($y = 3$).
2. Calculate the gradient:
   $$m = \dfrac{3 - 3}{2 - (-3)}$$
   $$m = \dfrac{0}{5}$$
   $$m = 0$$
3. Because every point on this horizontal line has $y = 3$, its equation is $y = 3$.

### Part B: Vertical Line ($x = -2$)

Find the gradient and equation of the vertical straight line passing through $P(-2\ ;\ -3)$ and $Q(-2\ ;\ 2)$.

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
      "id": "line_vert",
      "verticalX": -2.0,
      "points": [
        {
          "x": -2.0,
          "y": -5.0
        },
        {
          "x": -2.0,
          "y": 5.0
        }
      ],
      "label": "x = -2",
      "labelPosition": {
        "x": 95.14,
        "y": 202.72
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "secondary",
      "arrows": true,
      "highlightId": "line_vert"
    }
  ],
  "points": [
    {
      "id": "pt_p",
      "x": -2.0,
      "y": -3.0,
      "label": "P(-2 ; -3)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": -41.57,
        "dy": 0.0
      },
      "labelX": 83.03,
      "labelY": 233.2,
      "labelHalo": true,
      "highlightId": "pt_p"
    },
    {
      "id": "pt_q",
      "x": -2.0,
      "y": 2.0,
      "label": "Q(-2 ; 2)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": -36.58,
        "dy": -9.92
      },
      "labelX": 88.02,
      "labelY": 96.28,
      "labelHalo": true,
      "highlightId": "pt_q"
    }
  ],
  "annotations": [],
  "altText": "Cartesian plane showing the vertical line x = -2 passing through P(-2 ; -3) and Q(-2 ; 2) with undefined gradient."
}
```

**Solution:**

1. Notice that both points have the same $x$-value ($x = -2$).
2. Substitute into the gradient formula:
   $$m = \dfrac{2 - (-3)}{-2 - (-2)}$$
   $$m = \dfrac{5}{0}$$
3. Because division by $0$ is undefined, the gradient is **undefined**.
4. Because every point on this vertical line has $x = -2$, its equation is $x = -2$.

## Worked Example 5: Steepness and Solving for an Unknown Coordinate

### Part A: Comparing Steepness on the Cartesian Plane

Line $A$ passes through $(0\ ;\ 2)$ and $(2\ ;\ -4)$, while Line $B$ passes through $(-2\ ;\ -3)$ and $(3\ ;\ 2)$. Which line is steeper, and what is its gradient?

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
      "id": "line_a",
      "slope": -3.0,
      "yIntercept": 2.0,
      "points": [
        {
          "x": -1.3333,
          "y": 6.0
        },
        {
          "x": 2.6667,
          "y": -6.0
        }
      ],
      "label": "Line A",
      "labelPosition": {
        "x": 205.43,
        "y": 234.48
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "primary",
      "arrows": true,
      "highlightId": "line_a"
    },
    {
      "id": "line_b",
      "slope": 1.0,
      "yIntercept": -1.0,
      "points": [
        {
          "x": -5.0,
          "y": -6.0
        },
        {
          "x": 5.0,
          "y": 4.0
        }
      ],
      "label": "Line B",
      "labelPosition": {
        "x": 276.84,
        "y": 137.49
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "secondary",
      "arrows": true,
      "highlightId": "line_b"
    }
  ],
  "points": [
    {
      "id": "pt_a1",
      "x": 0.0,
      "y": 2.0,
      "label": "(0 ; 2)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 29.78,
        "dy": 0.0
      },
      "labelX": 210.78,
      "labelY": 114.67,
      "labelHalo": true
    },
    {
      "id": "pt_a2",
      "x": 2.0,
      "y": -4.0,
      "label": "(2 ; -4)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": -25.99,
        "dy": 18.33
      },
      "labelX": 211.41,
      "labelY": 260.0,
      "labelHalo": true
    },
    {
      "id": "pt_b1",
      "x": -2.0,
      "y": -3.0,
      "label": "(-2 ; -3)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": -14.82,
        "dy": -23.95
      },
      "labelX": 109.78,
      "labelY": 196.55,
      "labelHalo": true
    },
    {
      "id": "pt_b2",
      "x": 3.0,
      "y": 2.0,
      "label": "(3 ; 2)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": -11.4,
        "dy": -19.33
      },
      "labelX": 254.2,
      "labelY": 95.34,
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "Cartesian plane comparing Line A through (0 ; 2) and (2 ; -4) with gradient -3 against Line B through (-2 ; -3) and (3 ; 2) with gradient 1."
}
```

**Solution:**

1. Calculate the gradient of Line $A$:
   $$m_A = \dfrac{-4 - 2}{2 - 0}$$
   $$m_A = \dfrac{-6}{2}$$
   $$m_A = -3$$
2. Calculate the gradient of Line $B$:
   $$m_B = \dfrac{2 - (-3)}{3 - (-2)}$$
   $$m_B = \dfrac{5}{5}$$
   $$m_B = 1$$
3. Compare steepness using absolute values: $|-3| = 3$ is greater than $|1| = 1$, so **Line $A$** is steeper with gradient $-3$.

### Part B: Finding an Unknown Coordinate $k$

The straight line passing through $A(1\ ;\ 2)$ and $B(4\ ;\ k)$ has a gradient of $3$. Calculate the value of $k$.

**Solution:**

1. Substitute $m = 3$, $(x_1\ ;\ y_1) = (1\ ;\ 2)$, and $(x_2\ ;\ y_2) = (4\ ;\ k)$ into the gradient formula:
   $$3 = \dfrac{k - 2}{4 - 1}$$
2. Simplify the denominator:
   $$3 = \dfrac{k - 2}{3}$$
3. Multiply both sides by $3$:
   $$9 = k - 2$$
4. Add $2$ to both sides:
   $$k = 11$$

## Watch Out: Common Mistakes

### Trap 1: Inverting the Gradient Formula ($\dfrac{\Delta x}{\Delta y}$ Instead of $\dfrac{\Delta y}{\Delta x}$)
- **Incorrect:** Calculating $\dfrac{x_2 - x_1}{y_2 - y_1}$ for $A(-1\ ;\ -2)$ and $B(2\ ;\ 4)$ to get $\dfrac{3}{6}$, or $0{,}5$.
- **Correct:** Always divide vertical change ($\Delta y$, rise) by horizontal change ($\Delta x$, run): $\dfrac{4 - (-2)}{2 - (-1)}$ simplifies to $\dfrac{6}{3}$, giving $m = 2$.
- **Why this happens:** Putting $x$ on top because $x$ comes first in $(x\ ;\ y)$. Remember: **rise over run**.

### Trap 2: Swapping $x$ and $y$ When Reading a Graph or Table
- **Incorrect:** Reading a point $2$ units right and $4$ units up as $(4\ ;\ 2)$ instead of $(2\ ;\ 4)$.
- **Correct:** Always read the horizontal $x$-coordinate first and the vertical $y$-coordinate second in $(x\ ;\ y)$ form.
- **Why this happens:** Reading the vertical axis before the horizontal axis.

### Trap 3: Dropping a Negative Sign When Subtracting a Negative Coordinate
- **Incorrect:** Writing $4 - (-2)$ as $4 - 2$, giving $2$.
- **Correct:** Subtracting a negative adds its positive value: $4 - (-2)$ becomes $4 + 2$, giving $6$.
- **Why this happens:** Leaving out brackets around negative coordinates during substitution.

### Trap 4: Confusing a Gradient of $0$ With an Undefined Gradient
- **Incorrect:** Saying a vertical line has gradient $0$, or a horizontal line has an undefined gradient.
- **Correct:** A **horizontal** line ($y = c$) has $\Delta y = 0$, so $m = 0$. A **vertical** line ($x = k$) has $\Delta x = 0$, so the denominator is $0$ and the gradient is **undefined**.
- **Why this happens:** Mixing up zero in the numerator ($0$) with zero in the denominator (undefined).
