# Determining the Equation of a Straight Line

In Grade 9 CAPS, every non-vertical straight line can be written in **standard gradient–intercept form**, $y = mx + c$, where $m$ is the **gradient** (rate of change) and $c$ is the **$y$-intercept**. Whether you are given a graph on the Cartesian plane, a gradient and one point, two points, or a table of values, you can determine the exact equation step by step on paper.

Always work in your exercise book first: write $y = mx + c$, calculate $m$, substitute a known point $(x\ ;\ y)$ to solve for $c$ with strictly **one equals sign ($=$) per line**, and then write your final equation clearly.

## Key Vocabulary

- **Standard Form ($y = mx + c$):** The equation of a straight line showing its gradient $m$ (multiplying $x$) and its $y$-intercept $c$ (the constant term where the line crosses the $y$-axis).
- **Gradient ($m$):** The steepness and direction of a straight line, calculated from any two distinct points $(x_1\ ;\ y_1)$ and $(x_2\ ;\ y_2)$ using $m = \dfrac{y_2 - y_1}{x_2 - x_1} = \dfrac{\Delta y}{\Delta x}$.
- **$y$-Intercept ($c$):** The $y$-value where the straight line crosses the vertical $y$-axis, at the point $(0\ ;\ c)$. When the line passes through the origin $(0\ ;\ 0)$, $c = 0$ and the equation simplifies to $y = mx$.
- **$x$-Intercept:** The point $(a\ ;\ 0)$ where the straight line crosses the horizontal $x$-axis (where $y = 0$).
- **Horizontal Line ($y = c$):** A flat line parallel to the $x$-axis with gradient $m = 0$. Every point on the line has the same $y$-coordinate $c$.
- **Vertical Line ($x = k$):** An upright line parallel to the $y$-axis with an **undefined** gradient. Every point on the line has the same $x$-coordinate $k$.

## Core Rules and Step-by-Step Methods

1. **Method 1 — Determining $y = mx + c$ Directly From a Graph:**
   - Read the $y$-intercept $(0\ ;\ c)$ directly from where the line crosses the $y$-axis to find $c$.
   - Choose a second clear grid point $(x_2\ ;\ y_2)$ on the line and calculate $m = \dfrac{y_2 - y_1}{x_2 - x_1}$.
   - Substitute $m$ and $c$ into $y = mx + c$.
2. **Method 2 — Determining $y = mx + c$ Given Gradient $m$ and One Point $(x_1\ ;\ y_1)$:**
   - Write $y = mx + c$ and substitute the known gradient $m$.
   - Substitute the coordinates $x = x_1$ and $y = y_1$ into the equation, using brackets around negative values.
   - Solve for $c$ with one equals sign per line, then write the final equation $y = mx + c$.
3. **Method 3 — Determining $y = mx + c$ From Two Points or a Table of Values:**
   - Select two distinct ordered pairs $(x_1\ ;\ y_1)$ and $(x_2\ ;\ y_2)$ from the prompt or table.
   - Calculate the gradient $m = \dfrac{y_2 - y_1}{x_2 - x_1}$.
   - Substitute $m$ and either point into $y = mx + c$ to solve for $c$, then write the complete equation.
4. **Method 4 — Special Lines and Intercept Problems:**
   - A **horizontal line** through $(a\ ;\ b)$ is parallel to the $x$-axis and has equation $y = b$.
   - A **vertical line** through $(a\ ;\ b)$ is parallel to the $y$-axis and has equation $x = a$.
   - When given two intercepts $(a\ ;\ 0)$ and $(0\ ;\ b)$, you already know $c = b$, and $m = \dfrac{b - 0}{0 - a} = -\dfrac{b}{a}$.

## Worked Example 1: Determining $y = mx + c$ Directly From a Graph

Determine the equation of the straight line shown on the Cartesian plane below in the form $y = mx + c$.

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
      "id": "line_1",
      "slope": 3.0,
      "yIntercept": -2.0,
      "points": [
        {
          "x": -1.0,
          "y": -5.0
        },
        {
          "x": 2.3333,
          "y": 5.0
        }
      ],
      "labelHalo": true,
      "style": "solid",
      "colorRole": "primary",
      "arrows": true,
      "highlightId": "line_1"
    }
  ],
  "points": [
    {
      "id": "pt_c",
      "x": 0.0,
      "y": -2.0,
      "label": "(0 ; -2)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": -48.75,
        "dy": 0.0
      },
      "labelX": 132.25,
      "labelY": 207.8,
      "leaderTo": {
        "x": 174.5,
        "y": 207.8
      },
      "labelHalo": true,
      "highlightId": "pt_c"
    },
    {
      "id": "pt_b",
      "x": 2.0,
      "y": 4.0,
      "label": "(2 ; 4)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 29.78,
        "dy": 0.0
      },
      "labelX": 267.18,
      "labelY": 55.4,
      "labelHalo": true,
      "highlightId": "pt_b"
    }
  ],
  "annotations": [
    {
      "type": "gradient_triangle",
      "id": "tri_1",
      "fromPoint": {
        "x": 0.0,
        "y": -2.0
      },
      "toPoint": {
        "x": 2.0,
        "y": 4.0
      },
      "corner": "horizontal_first",
      "riseLabel": "\u0394y = 6",
      "runLabel": "\u0394x = 2",
      "riseLabelPosition": {
        "x": 271.65,
        "y": 131.6
      },
      "runLabelPosition": {
        "x": 209.2,
        "y": 225.91
      },
      "labelHalo": true,
      "showRightAngle": true,
      "colorRole": "accent",
      "highlightId": "tri_1"
    }
  ],
  "altText": "Cartesian plane showing a straight line passing through y-intercept (0 ; -2) and (2 ; 4) with run \u0394x = 2 and rise \u0394y = 6."
}
```

**Solution:**

1. Read the $y$-intercept from the $y$-axis: the line crosses at $(0\ ;\ -2)$, so $c = -2$.
2. Calculate the gradient $m$ using $(0\ ;\ -2)$ and $(2\ ;\ 4)$:
   $$m = \dfrac{4 - (-2)}{2 - 0}$$
   $$m = \dfrac{6}{2}$$
   $$m = 3$$
3. Substitute $m = 3$ and $c = -2$ into $y = mx + c$:
   $$y = 3x - 2$$

## Worked Example 2: Determining $y = mx + c$ Given Gradient and One Point

Determine the equation of the straight line with gradient $m = -2$ that passes through the point $P(1\ ;\ 3)$.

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
    "xMin": -3.0,
    "xMax": 5.0,
    "yMin": -2.0,
    "yMax": 6.0,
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
      "id": "line_2",
      "slope": -2.0,
      "yIntercept": 5.0,
      "points": [
        {
          "x": -0.5,
          "y": 6.0
        },
        {
          "x": 3.5,
          "y": -2.0
        }
      ],
      "label": "y = -2x + 5",
      "labelPosition": {
        "x": 267.11,
        "y": 189.53
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "primary",
      "arrows": true,
      "highlightId": "line_2"
    }
  ],
  "points": [
    {
      "id": "pt_p",
      "x": 1.0,
      "y": 3.0,
      "label": "P(1 ; 3)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "accent",
      "labelOffset": {
        "dx": 26.17,
        "dy": -18.33
      },
      "labelX": 207.17,
      "labelY": 106.92,
      "labelHalo": true,
      "highlightId": "pt_p"
    },
    {
      "id": "pt_c",
      "x": 0.0,
      "y": 5.0,
      "label": "(0 ; 5)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 29.78,
        "dy": 0.0
      },
      "labelX": 175.53,
      "labelY": 61.75,
      "labelHalo": true,
      "highlightId": "pt_c"
    }
  ],
  "annotations": [],
  "altText": "Cartesian plane showing the straight line y = -2x + 5 passing through P(1 ; 3) with y-intercept (0 ; 5)."
}
```

**Solution:**

1. Write the standard form and substitute $m = -2$:
   $$y = -2x + c$$
2. Substitute $P(1\ ;\ 3)$ (so $x = 1$ and $y = 3$) and solve for $c$:
   $$3 = -2(1) + c$$
   $$3 = -2 + c$$
   $$c = 5$$
3. Write the final equation in $y = mx + c$ form:
   $$y = -2x + 5$$

## Worked Example 3: Determining $y = mx + c$ From Two Points (or a Table of Values)

Determine the equation of the straight line passing through $A(-2\ ;\ 5)$ and $B(2\ ;\ -3)$.

| $x$ (input) | $-2$ | $0$ | $1$ | $2$ |
| :--- | :---: | :---: | :---: | :---: |
| $y$ (output) | $5$ | $1$ | $-1$ | $-3$ |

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
    "xMin": -4.0,
    "xMax": 4.0,
    "yMin": -4.0,
    "yMax": 6.0,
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
      "id": "line_3",
      "slope": -2.0,
      "yIntercept": 1.0,
      "points": [
        {
          "x": -2.5,
          "y": 6.0
        },
        {
          "x": 2.5,
          "y": -4.0
        }
      ],
      "label": "y = -2x + 1",
      "labelPosition": {
        "x": 269.15,
        "y": 212.31
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "primary",
      "arrows": true,
      "highlightId": "line_3"
    }
  ],
  "points": [
    {
      "id": "pt_a",
      "x": -2.0,
      "y": 5.0,
      "label": "A(-2 ; 5)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": -28.0,
        "dy": 18.33
      },
      "labelX": 82.5,
      "labelY": 73.73,
      "labelHalo": true,
      "highlightId": "pt_a"
    },
    {
      "id": "pt_b",
      "x": 2.0,
      "y": -3.0,
      "label": "B(2 ; -3)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 28.0,
        "dy": -18.33
      },
      "labelX": 279.5,
      "labelY": 240.27,
      "labelHalo": true,
      "highlightId": "pt_b"
    },
    {
      "id": "pt_c",
      "x": 0.0,
      "y": 1.0,
      "label": "(0 ; 1)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 29.18,
        "dy": 0.0
      },
      "labelX": 210.18,
      "labelY": 157.0,
      "labelHalo": true,
      "highlightId": "pt_c"
    }
  ],
  "annotations": [],
  "altText": "Cartesian plane showing the straight line y = -2x + 1 passing through A(-2 ; 5), y-intercept (0 ; 1), and B(2 ; -3)."
}
```

**Solution:**

1. Calculate the gradient $m$ using $A(-2\ ;\ 5)$ and $B(2\ ;\ -3)$:
   $$m = \dfrac{-3 - 5}{2 - (-2)}$$
   $$m = \dfrac{-8}{4}$$
   $$m = -2$$
2. Substitute $m = -2$ and point $B(2\ ;\ -3)$ into $y = mx + c$:
   $$-3 = -2(2) + c$$
   $$-3 = -4 + c$$
   $$c = 1$$
3. Write the final equation:
   $$y = -2x + 1$$

## Worked Example 4: Equations of Special Lines Through a Given Point

Determine the equations of the horizontal line and the vertical line that both pass through the point $P(2\ ;\ -3)$.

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
      "id": "line_h",
      "slope": 0.0,
      "yIntercept": -3.0,
      "points": [
        {
          "x": -5.0,
          "y": -3.0
        },
        {
          "x": 5.0,
          "y": -3.0
        }
      ],
      "label": "y = -3",
      "labelPosition": {
        "x": 102.04,
        "y": 252.76
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "primary",
      "arrows": true,
      "highlightId": "line_h"
    },
    {
      "id": "line_v",
      "verticalX": 2.0,
      "points": [
        {
          "x": 2.0,
          "y": -5.0
        },
        {
          "x": 2.0,
          "y": 5.0
        }
      ],
      "label": "x = 2",
      "labelPosition": {
        "x": 264.67,
        "y": 85.88
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "secondary",
      "arrows": true,
      "highlightId": "line_v"
    }
  ],
  "points": [
    {
      "id": "pt_p",
      "x": 2.0,
      "y": -3.0,
      "label": "P(2 ; -3)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "accent",
      "labelOffset": {
        "dx": 36.58,
        "dy": -9.92
      },
      "labelX": 273.98,
      "labelY": 223.28,
      "labelHalo": true,
      "highlightId": "pt_p"
    }
  ],
  "annotations": [],
  "altText": "Cartesian plane showing horizontal line y = -3 and vertical line x = 2 passing through P(2 ; -3)."
}
```

**Solution:**

1. **Horizontal line** (parallel to the $x$-axis): every point on this line keeps the constant $y$-coordinate $-3$, so its equation is:
   $$y = -3$$
2. **Vertical line** (parallel to the $y$-axis): every point on this line keeps the constant $x$-coordinate $2$, so its equation is:
   $$x = 2$$

## Worked Example 5: Determining $y = mx + c$ From Two Intercepts

A straight line crosses the $x$-axis at $(4\ ;\ 0)$ and the $y$-axis at $(0\ ;\ 2)$. Determine its equation in the form $y = mx + c$.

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
      "id": "line_5",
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
      "label": "y = -0,5x + 2",
      "labelPosition": {
        "x": 275.45,
        "y": 114.42
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "primary",
      "arrows": true,
      "highlightId": "line_5"
    }
  ],
  "points": [
    {
      "id": "pt_y",
      "x": 0.0,
      "y": 2.0,
      "label": "(0 ; 2)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 24.59,
        "dy": -18.33
      },
      "labelX": 205.59,
      "labelY": 87.87,
      "labelHalo": true,
      "highlightId": "pt_y"
    },
    {
      "id": "pt_x",
      "x": 4.0,
      "y": 0.0,
      "label": "(4 ; 0)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 0.0,
        "dy": -20.92
      },
      "labelX": 293.8,
      "labelY": 136.08,
      "labelHalo": true,
      "highlightId": "pt_x"
    }
  ],
  "annotations": [],
  "altText": "Cartesian plane showing the straight line y = -0,5x + 2 passing through y-intercept (0 ; 2) and x-intercept (4 ; 0)."
}
```

**Solution:**

1. Read the $y$-intercept directly from $(0\ ;\ 2)$: $c = 2$.
2. Calculate the gradient $m$ using $(4\ ;\ 0)$ and $(0\ ;\ 2)$:
   $$m = \dfrac{2 - 0}{0 - 4}$$
   $$m = \dfrac{2}{-4}$$
   $$m = -0{,}5$$
3. Write the final equation using South African decimal-comma notation (or an equivalent exact fraction):
   $$y = -0{,}5x + 2$$

## Watch Out: Common Mistakes

### Trap 1: Swapping the Gradient ($m$) and the $y$-Intercept ($c$)
- **Incorrect:** Finding $m = 3$ and $c = -2$, then writing $y = -2x + 3$.
- **Correct:** In $y = mx + c$, the gradient $m$ always multiplies $x$, and the $y$-intercept $c$ is the constant term: $y = 3x - 2$.
- **Why this happens:** Placing the two numbers in the order they were read from the graph instead of matching each symbol to its position in $y = mx + c$.

### Trap 2: Sign Errors When Substituting Negative Coordinates
- **Incorrect:** For $A(-2\ ;\ 5)$ and $B(2\ ;\ -3)$, writing $\Delta x = 2 - 2$ (giving $0$) instead of subtracting the negative coordinate.
- **Correct:** Always place negative coordinates in brackets when subtracting or multiplying: $2 - (-2)$ becomes $2 + 2$, which gives $4$.
- **Why this happens:** Dropping the minus sign of a negative coordinate after the subtraction symbol in $y_2 - y_1$ or $x_2 - x_1$.

### Trap 3: Forgetting to Write $y =$ or Mixing Up Horizontal and Vertical Lines
- **Incorrect:** Writing only `3x - 2` (an expression, not an equation), or writing $x = -3$ for the horizontal line through $P(2\ ;\ -3)$.
- **Correct:** Always include the full equation with an equals sign ($y = 3x - 2$). A horizontal line through $(2\ ;\ -3)$ has constant $y$-value, so $y = -3$; a vertical line has constant $x$-value, so $x = 2$.
- **Why this happens:** Stopping after finding the right-hand side or confusing the direction of an axis with the line parallel to it.

### Trap 4: Using an Anglo Decimal Point Instead of a South African Decimal Comma
- **Incorrect:** Writing $y = -0.5x + 2$ or coordinates `(4, 0)`.
- **Correct:** In South African CAPS notation, always use a decimal comma ($y = -0{,}5x + 2$ or equivalent fraction $y = -\dfrac{1}{2}x + 2$) and semicolons in coordinates $(4\ ;\ 0)$.
- **Why this happens:** Mixing international calculator notation with South African CAPS exam notation.
