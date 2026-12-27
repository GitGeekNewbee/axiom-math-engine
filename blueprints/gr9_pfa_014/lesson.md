# The Cartesian Plane, Plotting Points, and the Table Method

In Grade 9 CAPS, the **Cartesian plane** connects algebraic rules, input–output tables, and straight-line graphs. Every column in an input–output table becomes an **ordered pair** $(x\ ;\ y)$ that locates one exact point on the coordinate grid. Always remember the golden rule: **horizontal $x$-value (independent variable / domain) first, vertical $y$-value (dependent variable / range) second**. Work step by step on paper with strictly one equals sign ($=$) per line, write coordinates in South African semicolon form $(x\ ;\ y)$, and use a decimal comma ($,$) whenever a decimal appears.

## The Cartesian Plane and Quadrants I–IV

The Cartesian plane is formed by two perpendicular number lines that intersect at right angles at the **origin** $O(0\ ;\ 0)$. The horizontal number line is the **$x$-axis**, and the vertical number line is the **$y$-axis**. Together they divide the plane into **four quadrants**, numbered anticlockwise starting from the top-right:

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
  "lines": [],
  "points": [
    {
      "id": "origin",
      "x": 0.0,
      "y": 0.0,
      "label": "O(0 ; 0)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "accent",
      "labelOffset": {
        "dx": 34.75,
        "dy": -9.92
      },
      "labelX": 215.75,
      "labelY": 147.08,
      "labelHalo": true
    }
  ],
  "annotations": [
    {
      "type": "callout",
      "id": "q1",
      "text": "Quadrant I",
      "position": {
        "x": 254.32,
        "y": 75.72
      },
      "labelHalo": true,
      "colorRole": "primary"
    },
    {
      "type": "callout",
      "id": "q2",
      "text": "Quadrant II",
      "position": {
        "x": 107.68,
        "y": 75.72
      },
      "labelHalo": true,
      "colorRole": "secondary"
    },
    {
      "type": "callout",
      "id": "q3",
      "text": "Quadrant III",
      "position": {
        "x": 107.68,
        "y": 238.28
      },
      "labelHalo": true,
      "colorRole": "accent"
    },
    {
      "type": "callout",
      "id": "q4",
      "text": "Quadrant IV",
      "position": {
        "x": 254.32,
        "y": 238.28
      },
      "labelHalo": true,
      "colorRole": "muted"
    }
  ],
  "altText": "The Cartesian plane showing the horizontal x-axis, vertical y-axis, origin O(0 ; 0), and Quadrants I, II, III, and IV."
}
```

| Region | $x$-Coordinate Sign | $y$-Coordinate Sign | Sign Pattern | Example Point |
| :--- | :---: | :---: | :---: | :---: |
| **Quadrant I** | Positive ($x > 0$) | Positive ($y > 0$) | $(+\ ;\ +)$ | $(3\ ;\ 2)$ |
| **Quadrant II** | Negative ($x < 0$) | Positive ($y > 0$) | $(-\ ;\ +)$ | $(-3\ ;\ 2)$ |
| **Quadrant III** | Negative ($x < 0$) | Negative ($y < 0$) | $(-\ ;\ -)$ | $(-3\ ;\ -2)$ |
| **Quadrant IV** | Positive ($x > 0$) | Negative ($y < 0$) | $(+\ ;\ -)$ | $(3\ ;\ -2)$ |
| **$x$-axis** | Any non-zero $x$ | Zero ($y = 0$) | $(a\ ;\ 0)$ | $(4\ ;\ 0)$ |
| **$y$-axis** | Zero ($x = 0$) | Any non-zero $y$ | $(0\ ;\ b)$ | $(0\ ;\ -4)$ |
| **Origin** | Zero ($x = 0$) | Zero ($y = 0$) | $(0\ ;\ 0)$ | $O(0\ ;\ 0)$ |

## Key Vocabulary

- **Cartesian Plane:** The flat coordinate grid formed by the horizontal $x$-axis and the vertical $y$-axis intersecting at right angles at the origin $O(0\ ;\ 0)$.
- **$x$-Axis:** The horizontal axis representing the **independent variable** (input / **domain**). Positive $x$-values lie to the right of the origin and negative $x$-values lie to the left.
- **$y$-Axis:** The vertical axis representing the **dependent variable** (output / **range**). Positive $y$-values lie above the origin and negative $y$-values lie below.
- **Origin $(0\ ;\ 0)$:** The starting reference point where the $x$-axis and $y$-axis intersect.
- **Quadrants (I, II, III, IV):** The four regions of the Cartesian plane numbered anticlockwise from the top-right (Quadrant I) to the bottom-right (Quadrant IV).
- **Ordered Pair $(x\ ;\ y)$:** Two numbers separated by a semicolon that locate one exact point: the horizontal **$x$-coordinate** comes first and the vertical **$y$-coordinate** comes second.
- **Table Method:** A systematic way to draw a straight-line graph by choosing suitable domain values ($x$), substituting each $x$-value into the linear equation to calculate its range value ($y$), writing the ordered pairs $(x\ ;\ y)$, plotting them, and joining them with a straight line.

## Core Rules and Step-by-Step Method

1. **Reading and Plotting Coordinates $(x\ ;\ y)$ Across All Four Quadrants and Axes:**
   - Always start at the origin $O(0\ ;\ 0)$.
   - Move **horizontally** first (right for positive $x$, left for negative $x$).
   - Move **vertically** second (up for positive $y$, down for negative $y$).
   - **Never swap $(x\ ;\ y)$ into $(y\ ;\ x)$:** a point on the $x$-axis always has $y = 0$, written $(a\ ;\ 0)$, and a point on the $y$-axis always has $x = 0$, written $(0\ ;\ b)$.
2. **Using the Table Method for Integer Linear Equations:**
   - If the equation is not yet in standard form $y = mx + c$ (for example, $y - 3x = -2$), isolate $y$ first so it reads $y = 3x - 2$.
   - Choose simple consecutive integer domain values such as $x \in \{-2\ ;\ -1\ ;\ 0\ ;\ 1\ ;\ 2\}$.
   - Substitute each $x$-value in brackets into the rule, evaluate $y$ with strictly one equals sign per line, and pair them as $(x\ ;\ y)$.
3. **Choosing Smart $x$-Values for Fractional Gradients:**
   - When the equation contains a fraction — such as $y = \dfrac{1}{2}x + 2$, $y = \dfrac{1}{3}x + 1$, or $y = \dfrac{x - 4}{2}$ — choose $x$-values that are **multiples of the denominator**.
   - For denominator $2$, choose $x \in \{-2\ ;\ 0\ ;\ 2\}$ (or $\{-4\ ;\ -2\ ;\ 0\ ;\ 2\}$). For denominator $3$, choose $x \in \{-3\ ;\ 0\ ;\ 3\}$.
   - Choosing multiples of the denominator clears the fraction immediately and gives clean integer $y$-values that are easy to plot accurately on grid intersections.
4. **Matching a Completed Table to Its Straight-Line Graph:**
   - Check at least two ordered pairs from the table (especially the point where $x = 0$) against each plotted line.
   - Every ordered pair $(x\ ;\ y)$ in the table must lie directly on the matching straight line.

## Worked Example 1: Reading Coordinates and Identifying Quadrants or Axes

Use the Cartesian plane below to write down the coordinates of points $A$, $B$, $C$, and $D$ in South African $(x\ ;\ y)$ form and state which quadrant or axis each point lies on.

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
  "lines": [],
  "points": [
    {
      "id": "pt_a",
      "x": -3.0,
      "y": 2.0,
      "label": "A(-3 ; 2)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 0.0,
        "dy": -20.92
      },
      "labelX": 96.4,
      "labelY": 85.28,
      "labelHalo": true
    },
    {
      "id": "pt_b",
      "x": 0.0,
      "y": -4.0,
      "label": "B(0 ; -4)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 36.58,
        "dy": -9.92
      },
      "labelX": 217.58,
      "labelY": 248.68,
      "labelHalo": true
    },
    {
      "id": "pt_c",
      "x": 4.0,
      "y": 0.0,
      "label": "C(4 ; 0)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "accent",
      "labelOffset": {
        "dx": 0.0,
        "dy": -20.92
      },
      "labelX": 293.8,
      "labelY": 136.08,
      "labelHalo": true
    },
    {
      "id": "pt_d",
      "x": 2.0,
      "y": -3.0,
      "label": "D(2 ; -3)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 0.0,
        "dy": -20.92
      },
      "labelX": 237.4,
      "labelY": 212.28,
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "Cartesian plane showing points A(-3 ; 2) in Quadrant II, B(0 ; -4) on the y-axis, C(4 ; 0) on the x-axis, and D(2 ; -3) in Quadrant IV."
}
```

**Solution:**

1. **Point $A$:** Start at $O(0\ ;\ 0)$, move $3$ units left ($x = -3$) and $2$ units up ($y = 2$):
   $$A(-3\ ;\ 2)$$
   Since $x < 0$ and $y > 0$, point $A$ lies in **Quadrant II**.
2. **Point $B$:** Move $0$ units horizontally ($x = 0$) and $4$ units down ($y = -4$):
   $$B(0\ ;\ -4)$$
   Since $x = 0$ and $y \neq 0$, point $B$ lies on the **$y$-axis**.
3. **Point $C$:** Move $4$ units right ($x = 4$) and $0$ units vertically ($y = 0$):
   $$C(4\ ;\ 0)$$
   Since $y = 0$ and $x \neq 0$, point $C$ lies on the **$x$-axis**.
4. **Point $D$:** Move $2$ units right ($x = 2$) and $3$ units down ($y = -3$):
   $$D(2\ ;\ -3)$$
   Since $x > 0$ and $y < 0$, point $D$ lies in **Quadrant IV**.

> **Common Mistake to Avoid:** Do not swap the $x$- and $y$-values on the axes! Point $B$ lies on the vertical $y$-axis, so its horizontal $x$-value is $0$: $B(0\ ;\ -4)$, never $(-4\ ;\ 0)$.

## Worked Example 2: The Table Method for an Integer Linear Equation

Complete the missing output value for $x = 2$ in the table for the linear rule $y = 2x - 1$, write the ordered pair $(x\ ;\ y)$, and plot all four points on the Cartesian plane.

| $x$ (domain) | $-1$ | $0$ | $1$ | $2$ |
| :--- | :---: | :---: | :---: | :---: |
| $y$ (range) | $-3$ | $-1$ | $1$ | ? |

**Solution:**

1. Substitute $x = 2$ into $y = 2x - 1$:
   $$y = 2(2) - 1$$
   $$y = 4 - 1$$
   $$y = 3$$
2. Pair the input $x = 2$ first and the output $y = 3$ second:
   $$(2\ ;\ 3)$$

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
      "id": "line_ex2",
      "slope": 2.0,
      "yIntercept": -1.0,
      "points": [
        {
          "x": -2.0,
          "y": -5.0
        },
        {
          "x": 3.0,
          "y": 5.0
        }
      ],
      "label": "y = 2x - 1",
      "labelPosition": {
        "x": 274.19,
        "y": 99.07
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "primary",
      "arrows": true
    }
  ],
  "points": [
    {
      "id": "p1",
      "x": -1.0,
      "y": -3.0,
      "label": "(-1 ; -3)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": -26.96,
        "dy": -18.33
      },
      "labelX": 125.84,
      "labelY": 214.87,
      "labelHalo": true
    },
    {
      "id": "p2",
      "x": 0.0,
      "y": -1.0,
      "label": "(0 ; -1)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 25.56,
        "dy": 18.33
      },
      "labelX": 206.56,
      "labelY": 200.73,
      "labelHalo": true
    },
    {
      "id": "p3",
      "x": 1.0,
      "y": 1.0,
      "label": "(1 ; 1)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 28.57,
        "dy": 0.0
      },
      "labelX": 237.77,
      "labelY": 131.6,
      "labelHalo": true
    },
    {
      "id": "p4",
      "x": 2.0,
      "y": 3.0,
      "label": "(2 ; 3)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 29.78,
        "dy": 0.0
      },
      "labelX": 267.18,
      "labelY": 80.8,
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "Cartesian plane showing plotted table points (-1 ; -3), (0 ; -1), (1 ; 1), and (2 ; 3) joined by the straight line y = 2x - 1."
}
```

All four ordered pairs — $(-1\ ;\ -3)$, $(0\ ;\ -1)$, $(1\ ;\ 1)$, and $(2\ ;\ 3)$ — lie on the straight line $y = 2x - 1$.

## Worked Example 3: The Table Method for a Fractional Gradient (Multiples of the Denominator)

Use the Table Method to calculate the missing value for $x = 2$ in the table for $y = \dfrac{1}{2}x + 2$. Notice that the domain values $x \in \{-4\ ;\ -2\ ;\ 0\ ;\ 2\}$ are all **multiples of the denominator $2$**.

| $x$ (domain) | $-4$ | $-2$ | $0$ | $2$ |
| :--- | :---: | :---: | :---: | :---: |
| $y$ (range) | $0$ | $1$ | $2$ | ? |

**Solution:**

1. Substitute $x = 2$ into $y = \dfrac{1}{2}x + 2$:
   $$y = \dfrac{1}{2}(2) + 2$$
   $$y = 1 + 2$$
   $$y = 3$$
2. Write the ordered pair ready for plotting:
   $$(2\ ;\ 3)$$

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
    "yMin": -4.0,
    "yMax": 6.0,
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
      "id": "line_ex3",
      "slope": 0.5,
      "yIntercept": 2.0,
      "points": [
        {
          "x": -6.0,
          "y": -1.0
        },
        {
          "x": 6.0,
          "y": 5.0
        }
      ],
      "label": "y = 1/2x + 2",
      "labelPosition": {
        "x": 241.36,
        "y": 62.74
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "primary",
      "arrows": true
    }
  ],
  "points": [
    {
      "id": "f1",
      "x": -4.0,
      "y": 0.0,
      "label": "(-4 ; 0)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": -12.15,
        "dy": -19.33
      },
      "labelX": 74.85,
      "labelY": 163.07,
      "labelHalo": true
    },
    {
      "id": "f2",
      "x": -2.0,
      "y": 1.0,
      "label": "(-2 ; 1)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": -11.92,
        "dy": -19.33
      },
      "labelX": 122.08,
      "labelY": 137.67,
      "labelHalo": true
    },
    {
      "id": "f3",
      "x": 0.0,
      "y": 2.0,
      "label": "(0 ; 2)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": -24.59,
        "dy": -18.33
      },
      "labelX": 156.41,
      "labelY": 113.27,
      "labelHalo": true
    },
    {
      "id": "f4",
      "x": 2.0,
      "y": 3.0,
      "label": "(2 ; 3)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": -11.4,
        "dy": -19.33
      },
      "labelX": 216.6,
      "labelY": 86.87,
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "Cartesian plane showing plotted table points (-4 ; 0), (-2 ; 1), (0 ; 2), and (2 ; 3) along y = 1/2x + 2 using multiples of 2."
}
```

### Checking a Single-Fraction Equation: $y = \dfrac{x - 4}{2}$

If the equation is written as $y = \dfrac{x - 4}{2}$, choose multiples of $2$ such as $x \in \{-2\ ;\ 0\ ;\ 2\}$:

- When $x = -2$:
  $$y = \dfrac{-2 - 4}{2}$$
  $$y = \dfrac{-6}{2}$$
  $$y = -3$$
- When $x = 0$:
  $$y = \dfrac{0 - 4}{2}$$
  $$y = -2$$
- When $x = 2$:
  $$y = \dfrac{2 - 4}{2}$$
  $$y = -1$$

Every output is a clean integer, giving $(-2\ ;\ -3)$, $(0\ ;\ -2)$, and $(2\ ;\ -1)$ ready to plot accurately.

## Watch Out: Common Grade 9 Errors

- **Swapping $(x\ ;\ y)$ into $(y\ ;\ x)$:** Always move **horizontally ($x$, domain) first** and **vertically ($y$, range) second**. For example, $(-3\ ;\ 2)$ is $3$ units left and $2$ units up, never $2$ units left and $3$ units up.
- **Confusing points on the axes:** Every point on the $x$-axis has $y = 0$, written $(a\ ;\ 0)$. Every point on the $y$-axis has $x = 0$, written $(0\ ;\ b)$.
- **Choosing awkward $x$-values for fractional gradients:** When the denominator is $2$ or $3$, choose multiples of $2$ or $3$ so that your $y$-values simplify cleanly to integers.
- **Using an Anglo comma or decimal point:** In South African CAPS notation, separate coordinates with a **semicolon** $(x\ ;\ y)$ and write decimals with a **decimal comma** (for example, $(1{,}5\ ;\ 0)$).
- **Forgetting brackets for negative inputs:** Always put negative $x$-values in brackets when substituting into a rule (for example, $y = -3(-2) + 2$).

## Quick Check Before You Practise

- Did you write the **horizontal $x$-value first** and the **vertical $y$-value second**?
- Did you separate $x$ and $y$ with a **semicolon** $(x\ ;\ y)$ instead of a comma?
- For fractional gradients, did you use **multiples of the denominator** for $x$?
- Did you write **one equals sign per line** in your paper working?
