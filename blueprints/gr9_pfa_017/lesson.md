# Sketching and Interpreting Straight-Line Graphs

In Grade 9 CAPS, you can sketch any straight-line graph accurately in your exercise book using **three core methods** — the **table method**, the **dual-intercept method**, and the **gradient–intercept method** — as well as recognise **special horizontal and vertical lines**. Once two straight lines are sketched on the same Cartesian plane, you can read and verify their **point of intersection** $(x\ ;\ y)$ where both equations are satisfied simultaneously.

Always draw a quick labelled sketch on paper before entering your final answer, and write strictly **one equals sign ($=$) per line** in every algebraic calculation.

## Key Vocabulary

- **Table Method:** Choosing at least three input ($x$) values, substituting each into $y = mx + c$ to find its matching output ($y$) value, plotting the ordered pairs $(x\ ;\ y)$ on the Cartesian plane, and joining them with a straight ruler line.
- **Dual-Intercept Method:** Finding the **$y$-intercept** (set $x = 0$) and the **$x$-intercept** (set $y = 0$), plotting both intercepts on the axes, and drawing the straight line through them.
- **Gradient–Intercept Method:** Plotting the **$y$-intercept** $(0\ ;\ c)$ directly from $y = mx + c$, then stepping horizontally by the run ($\Delta x$) and vertically by the rise ($\Delta y$) from the gradient $m = \dfrac{\Delta y}{\Delta x}$ to locate a second point.
- **Horizontal Line ($y = c$):** A flat straight line parallel to the $x$-axis passing through $(0\ ;\ c)$ with gradient $m = 0$.
- **Vertical Line ($x = k$):** An upright straight line parallel to the $y$-axis passing through $(k\ ;\ 0)$ with an **undefined** gradient.
- **Point of Intersection $(x\ ;\ y)$:** The exact ordered pair where two non-parallel straight lines cross on the Cartesian plane. At this point, both graphs share the same $x$-value and the same $y$-value, so $f(x) = g(x)$.

## Core Rules and Step-by-Step Methods

1. **Method 1 — Sketching With the Table Method:**
   - Choose simple domain values (for example, $x \in \{-1\ ;\ 0\ ;\ 1\ ;\ 2\}$).
   - Substitute each $x$-value into $y = mx + c$ on paper to complete the table.
   - Plot each ordered pair $(x\ ;\ y)$ — moving **horizontally ($x$) first** and **vertically ($y$) second** — then draw a straight line with arrowheads at both ends and label the line.
2. **Method 2 — Sketching With the Dual-Intercept Method:**
   - Ideal for standard form $ax + by = c$ or $y = mx + c$ when $c \neq 0$.
   - Set $x = 0$ to find the $y$-intercept $(0\ ;\ y_{\text{int}})$.
   - Set $y = 0$ to find the $x$-intercept $(x_{\text{int}}\ ;\ 0)$.
   - Plot both intercepts on the axes and rule a straight line through them.
3. **Method 3 — Sketching With the Gradient–Intercept Method:**
   - Write the equation in $y = mx + c$ form and plot the $y$-intercept $(0\ ;\ c)$.
   - Express the gradient as a fraction $m = \dfrac{\Delta y}{\Delta x}$ (for an integer $m$, write $m = \dfrac{m}{1}$).
   - From $(0\ ;\ c)$, step right by $\Delta x$ units and up (if $\Delta y > 0$) or down (if $\Delta y < 0$) by $|\Delta y|$ units to plot the next point $(0 + \Delta x\ ;\ c + \Delta y)$.
4. **Special Lines and Points of Intersection:**
   - A horizontal line $y = c$ and a vertical line $x = k$ always intersect at the exact point $(k\ ;\ c)$.
   - For two general lines $f(x) = m_1 x + c_1$ and $g(x) = m_2 x + c_2$ ($m_1 \neq m_2$), read their crossing point $(x\ ;\ y)$ from the Cartesian plane and verify it algebraically by solving $f(x) = g(x)$ on paper.

## Worked Example 1: Sketching a Straight Line With the Table Method

Complete a table of values and sketch the straight line $y = 2x - 1$ on the Cartesian plane.

| $x$ (input) | $-1$ | $0$ | $1$ | $2$ |
| :--- | :---: | :---: | :---: | :---: |
| $y$ (output) | $-3$ | $-1$ | $1$ | $3$ |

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
      "arrows": true,
      "highlightId": "line_1"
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
      "colorRole": "secondary",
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
      "x": 2.0,
      "y": 3.0,
      "label": "(2 ; 3)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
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
  "altText": "Cartesian plane showing the straight line y = 2x - 1 sketched through plotted table points (-1 ; -3), (0 ; -1), and (2 ; 3)."
}
```

**Solution:**

1. Substitute each domain value $x$ into $y = 2x - 1$ on paper:
   - For $x = -1$:
     $$y = 2(-1) - 1$$
     $$y = -3$$
   - For $x = 0$:
     $$y = 2(0) - 1$$
     $$y = -1$$
   - For $x = 2$:
     $$y = 2(2) - 1$$
     $$y = 3$$
2. Plot the ordered pairs $(-1\ ;\ -3)$, $(0\ ;\ -1)$, and $(2\ ;\ 3)$ — moving horizontally first, then vertically.
3. Rule a straight line through all plotted points, add arrowheads at both ends, and label the graph $y = 2x - 1$.

## Worked Example 2: Sketching With the Dual-Intercept Method

Sketch the straight line $2x + 3y = 6$ using its $x$- and $y$-intercepts.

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
      "id": "line_2",
      "slope": -0.6667,
      "yIntercept": 2.0,
      "points": [
        {
          "x": -4.5,
          "y": 5.0
        },
        {
          "x": 5.0,
          "y": -1.3333
        }
      ],
      "label": "2x + 3y = 6",
      "labelPosition": {
        "x": 238.74,
        "y": 187.73
      },
      "labelHalo": true,
      "leaderTo": {
        "x": 261.26,
        "y": 157.87
      },
      "style": "solid",
      "colorRole": "primary",
      "arrows": true,
      "highlightId": "line_2"
    }
  ],
  "points": [
    {
      "id": "y_int",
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
      "highlightId": "y_int"
    },
    {
      "id": "x_int",
      "x": 3.0,
      "y": 0.0,
      "label": "(3 ; 0)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 11.4,
        "dy": -19.33
      },
      "labelX": 277.0,
      "labelY": 137.67,
      "labelHalo": true,
      "highlightId": "x_int"
    }
  ],
  "annotations": [],
  "altText": "Cartesian plane showing the straight line 2x + 3y = 6 sketched using its y-intercept (0 ; 2) and x-intercept (3 ; 0)."
}
```

**Solution:**

1. Find the $y$-intercept by substituting $x = 0$:
   $$2(0) + 3y = 6$$
   $$3y = 6$$
   $$y = 2$$
   The $y$-intercept is $(0\ ;\ 2)$.
2. Find the $x$-intercept by substituting $y = 0$:
   $$2x + 3(0) = 6$$
   $$2x = 6$$
   $$x = 3$$
   The $x$-intercept is $(3\ ;\ 0)$.
3. Plot $(0\ ;\ 2)$ on the $y$-axis and $(3\ ;\ 0)$ on the $x$-axis, then rule the straight line through both intercepts.

## Worked Example 3: Sketching With the Gradient–Intercept Method

Sketch the straight line $y = \dfrac{2}{3}x - 1$ using its $y$-intercept and gradient.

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
      "id": "line_3",
      "slope": 0.6667,
      "yIntercept": -1.0,
      "points": [
        {
          "x": -5.0,
          "y": -4.3333
        },
        {
          "x": 5.0,
          "y": 2.3333
        }
      ],
      "labelHalo": true,
      "style": "solid",
      "colorRole": "primary",
      "arrows": true,
      "highlightId": "line_3"
    }
  ],
  "points": [
    {
      "id": "pt_c",
      "x": 0.0,
      "y": -1.0,
      "label": "(0 ; -1)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 25.32,
        "dy": -51.67
      },
      "labelX": 206.32,
      "labelY": 130.73,
      "leaderTo": {
        "x": 183.86,
        "y": 176.56
      },
      "labelHalo": true,
      "highlightId": "pt_c"
    },
    {
      "id": "pt_next",
      "x": 3.0,
      "y": 1.0,
      "label": "(3 ; 1)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": -11.16,
        "dy": -19.33
      },
      "labelX": 254.44,
      "labelY": 112.27,
      "labelHalo": true,
      "highlightId": "pt_next"
    }
  ],
  "annotations": [
    {
      "type": "gradient_triangle",
      "id": "tri_1",
      "fromPoint": {
        "x": 0.0,
        "y": -1.0
      },
      "toPoint": {
        "x": 3.0,
        "y": 1.0
      },
      "corner": "horizontal_first",
      "riseLabel": "\u0394y = 2",
      "runLabel": "\u0394x = 3",
      "riseLabelPosition": {
        "x": 299.85,
        "y": 146.84
      },
      "runLabelPosition": {
        "x": 223.3,
        "y": 200.51
      },
      "labelHalo": true,
      "showRightAngle": true,
      "colorRole": "accent",
      "highlightId": "tri_1"
    }
  ],
  "altText": "Cartesian plane showing the straight line y = (2/3)x - 1 sketched from y-intercept (0 ; -1) with run \u0394x = 3 and rise \u0394y = 2 to (3 ; 1)."
}
```

**Solution:**

1. Read the $y$-intercept directly from $y = mx + c$: $c = -1$, so start by plotting $(0\ ;\ -1)$.
2. Read the gradient $m = \dfrac{2}{3}$, which gives a horizontal run of $\Delta x = 3$ (right $3$ units) and a vertical rise of $\Delta y = 2$ (up $2$ units).
3. Step from $(0\ ;\ -1)$ to find the next point:
   $$x = 0 + 3$$
   $$x = 3$$
   $$y = -1 + 2$$
   $$y = 1$$
   Plot the second point $(3\ ;\ 1)$ and rule a straight line through $(0\ ;\ -1)$ and $(3\ ;\ 1)$.

## Worked Example 4: Special Lines on the Same Cartesian Plane

Sketch the horizontal line $y = 2$ and the vertical line $x = -3$ on the same set of axes, and state their point of intersection.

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
      "yIntercept": 2.0,
      "points": [
        {
          "x": -5.0,
          "y": 2.0
        },
        {
          "x": 5.0,
          "y": 2.0
        }
      ],
      "label": "y = 2",
      "labelPosition": {
        "x": 259.96,
        "y": 125.76
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "primary",
      "arrows": true,
      "highlightId": "line_h"
    },
    {
      "id": "line_v",
      "verticalX": -3.0,
      "points": [
        {
          "x": -3.0,
          "y": -5.0
        },
        {
          "x": -3.0,
          "y": 5.0
        }
      ],
      "label": "x = -3",
      "labelPosition": {
        "x": 66.94,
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
      "id": "pt_int",
      "x": -3.0,
      "y": 2.0,
      "label": "P(-3 ; 2)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "accent",
      "labelOffset": {
        "dx": 36.58,
        "dy": -9.92
      },
      "labelX": 132.98,
      "labelY": 96.28,
      "labelHalo": true,
      "highlightId": "pt_int"
    }
  ],
  "annotations": [],
  "altText": "Cartesian plane showing horizontal line y = 2 and vertical line x = -3 intersecting at P(-3 ; 2)."
}
```

**Solution:**

1. For $y = 2$, draw a horizontal line parallel to the $x$-axis passing through $(0\ ;\ 2)$ — every point on this line has $y = 2$.
2. For $x = -3$, draw a vertical line parallel to the $y$-axis passing through $(-3\ ;\ 0)$ — every point on this line has $x = -3$.
3. Where the two lines cross, $x = -3$ and $y = 2$ simultaneously, so the point of intersection is $P(-3\ ;\ 2)$.

## Worked Example 5: Reading and Verifying a Point of Intersection

The straight lines $f(x) = x + 1$ and $g(x) = -x + 5$ are sketched below. Read their point of intersection $P$ from the graph and verify your answer algebraically.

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
    "xMin": -2.0,
    "xMax": 6.0,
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
      "id": "line_f",
      "slope": 1.0,
      "yIntercept": 1.0,
      "points": [
        {
          "x": -2.0,
          "y": -1.0
        },
        {
          "x": 5.0,
          "y": 6.0
        }
      ],
      "label": "y = x + 1",
      "labelPosition": {
        "x": 258.93,
        "y": 100.35
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "primary",
      "arrows": true,
      "highlightId": "line_f"
    },
    {
      "id": "line_g",
      "slope": -1.0,
      "yIntercept": 5.0,
      "points": [
        {
          "x": -1.0,
          "y": 6.0
        },
        {
          "x": 6.0,
          "y": -1.0
        }
      ],
      "label": "y = -x + 5",
      "labelPosition": {
        "x": 295.46,
        "y": 181.9
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "secondary",
      "arrows": true,
      "highlightId": "line_g"
    }
  ],
  "points": [
    {
      "id": "pt_p",
      "x": 2.0,
      "y": 3.0,
      "label": "P(2 ; 3)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "accent",
      "labelOffset": {
        "dx": 37.61,
        "dy": 0.0
      },
      "labelX": 218.61,
      "labelY": 125.25,
      "labelHalo": true,
      "highlightId": "pt_p"
    }
  ],
  "annotations": [],
  "altText": "Cartesian plane showing straight lines y = x + 1 and y = -x + 5 intersecting at P(2 ; 3)."
}
```

**Solution:**

1. **Graphical Reading:** Locate where the two lines cross at point $P$. Move horizontally along the $x$-axis to $x = 2$, then vertically to $y = 3$. The point of intersection is $P(2\ ;\ 3)$.
2. **Algebraic Verification ($f(x) = g(x)$):**
   $$x + 1 = -x + 5$$
   $$2x + 1 = 5$$
   $$2x = 4$$
   $$x = 2$$
3. Substitute $x = 2$ into $y = x + 1$ to confirm $y$:
   $$y = 2 + 1$$
   $$y = 3$$
   Both methods confirm the exact point of intersection $(2\ ;\ 3)$.

## Watch Out: Common Mistakes

### Trap 1: Swapping $x$ and $y$ When Plotting or Reading Intersection Coordinates
- **Incorrect:** Plotting or reading the intersection of $y = 2$ and $x = -3$ as $(2\ ;\ -3)$.
- **Correct:** Always write the horizontal $x$-coordinate first and the vertical $y$-coordinate second: $(-3\ ;\ 2)$.
- **Why this happens:** Writing the numbers in the order the equations were mentioned instead of $(x\ ;\ y)$ order.

### Trap 2: Confusing Run ($\Delta x$) and Rise ($\Delta y$) in the Gradient–Intercept Method
- **Incorrect:** For $m = \dfrac{2}{3}$, stepping right $2$ units and up $3$ units from $(0\ ;\ -1)$ to get $(2\ ;\ 2)$.
- **Correct:** The numerator is the vertical rise ($\Delta y = 2$, up $2$) and the denominator is the horizontal run ($\Delta x = 3$, right $3$), giving $(3\ ;\ 1)$.
- **Why this happens:** Applying the numerator horizontally because $x$ comes first in $(x\ ;\ y)$. Remember: **rise over run**.

### Trap 3: Plotting Both Intercepts as One Combined Point
- **Incorrect:** For $2x + 3y = 6$ (where $x$-intercept is $3$ and $y$-intercept is $2$), plotting the single point $(3\ ;\ 2)$.
- **Correct:** The two intercepts are two separate points on the axes: $(3\ ;\ 0)$ on the $x$-axis and $(0\ ;\ 2)$ on the $y$-axis.
- **Why this happens:** Combining the two intercept numbers into a single ordered pair instead of keeping the zero coordinate for each axis.

### Trap 4: Mixing Up Horizontal ($y = c$) and Vertical ($x = k$) Special Lines
- **Incorrect:** Drawing $x = -3$ as a horizontal line because the $x$-axis is horizontal.
- **Correct:** Every point on $x = -3$ has $x$-coordinate $-3$, which forms a **vertical** line crossing the $x$-axis at $(-3\ ;\ 0)$.
- **Why this happens:** Confusing the direction of the axis with the direction of the line that cuts across it.
