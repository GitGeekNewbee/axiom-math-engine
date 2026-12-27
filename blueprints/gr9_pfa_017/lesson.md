# Special Lines and Points of Intersection

Some straight lines appear so frequently in Grade 9 CAPS graphs that you should recognise their equations and gradients immediately without needing a table of values. In this lesson, you will master all **four special-line families**, read mixed special lines plotted on the same Cartesian plane, and determine the exact **point of intersection** where two straight lines cross.

Always write coordinates in South African semicolon form $(x\ ;\ y)$, use a decimal comma ($,$) whenever a decimal appears, and keep strictly one equals sign ($=$) per line in your working.

## Key Vocabulary

- **Line Through the Origin ($y = mx$):** A straight line with constant term $c = 0$ that passes directly through $(0\ ;\ 0)$.
- **$45^\circ$ Diagonal Lines ($y = x$ and $y = -x$):** The two special lines through the origin with gradient $m = 1$ (where every point satisfies $y = x$) and gradient $m = -1$ (where every point satisfies $y = -x$), each making a $45^\circ$ angle with the axes.
- **Horizontal Line ($y = c$):** A flat straight line parallel to the $x$-axis. Every point on the line has the same $y$-coordinate $c$, and its gradient is **zero** ($m = 0$).
- **Vertical Line ($x = k$):** An upright straight line parallel to the $y$-axis. Every point on the line has the same $x$-coordinate $k$, and its gradient is **undefined** (because $\Delta x = 0$ and division by $0$ is undefined).
- **Point of Intersection:** The exact ordered pair $(x\ ;\ y)$ where two straight lines cross on the Cartesian plane. At this point, both equations give the exact same $y$-value for the same $x$-value.

## The Four Special-Line Families

### 1. Lines Through the Origin ($y = mx$)

When $c = 0$, the standard-form equation $y = mx + c$ simplifies to **$y = mx$** (for example, $y = 2x$ or $y = -3x$). Because both the $x$-intercept and $y$-intercept are $(0\ ;\ 0)$, the Dual-Intercept Method cannot be used on its own. Instead, start at $(0\ ;\ 0)$ and step right by $1$ and vertically by the gradient $m$ (for example, $y = 2x$ steps from $(0\ ;\ 0)$ to $(1\ ;\ 2)$, while $y = -3x$ steps from $(0\ ;\ 0)$ to $(1\ ;\ -3)$).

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
      "id": "line_2x",
      "slope": 2.0,
      "yIntercept": 0.0,
      "points": [
        {
          "x": -2.5,
          "y": -5.0
        },
        {
          "x": 2.5,
          "y": 5.0
        }
      ],
      "label": "y = 2x",
      "labelPosition": {
        "x": 249.31,
        "y": 96.16
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "primary",
      "arrows": true
    },
    {
      "id": "line_neg3x",
      "slope": -3.0,
      "yIntercept": 0.0,
      "points": [
        {
          "x": -1.6667,
          "y": 5.0
        },
        {
          "x": 1.6667,
          "y": -5.0
        }
      ],
      "label": "y = -3x",
      "labelPosition": {
        "x": 236.51,
        "y": 222.82
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "secondary",
      "arrows": true
    }
  ],
  "points": [
    {
      "id": "origin",
      "x": 0.0,
      "y": 0.0,
      "label": "(0 ; 0)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "accent",
      "labelOffset": {
        "dx": 36.75,
        "dy": -11.83
      },
      "labelX": 217.75,
      "labelY": 145.17,
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "Lines through the origin y = 2x and y = -3x meeting at (0 ; 0)."
}
```

### 2. The $45^\circ$ Diagonal Lines ($y = x$ and $y = -x$)

- **$y = x$:** Passes through $(0\ ;\ 0)$ at a $45^\circ$ angle in Quadrants I and III, with gradient **$m = 1$**. Every point has equal coordinates: $(-3\ ;\ -3)$, $(0\ ;\ 0)$, $(3\ ;\ 3)$.
- **$y = -x$:** Passes through $(0\ ;\ 0)$ at a $45^\circ$ angle in Quadrants II and IV, with gradient **$m = -1$**. Every point has opposite signs: $(-3\ ;\ 3)$, $(0\ ;\ 0)$, $(3\ ;\ -3)$.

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
      "id": "line_x",
      "slope": 1.0,
      "yIntercept": 0.0,
      "points": [
        {
          "x": -5.0,
          "y": -5.0
        },
        {
          "x": 5.0,
          "y": 5.0
        }
      ],
      "label": "y = x",
      "labelPosition": {
        "x": 278.4,
        "y": 102.88
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "primary",
      "arrows": true
    },
    {
      "id": "line_negx",
      "slope": -1.0,
      "yIntercept": 0.0,
      "points": [
        {
          "x": -5.0,
          "y": 5.0
        },
        {
          "x": 5.0,
          "y": -5.0
        }
      ],
      "label": "y = -x",
      "labelPosition": {
        "x": 240.54,
        "y": 245.12
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "secondary",
      "arrows": true
    }
  ],
  "points": [
    {
      "id": "origin",
      "x": 0.0,
      "y": 0.0,
      "label": "(0 ; 0)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "accent",
      "labelOffset": {
        "dx": 59.85,
        "dy": -21.4
      },
      "labelX": 240.85,
      "labelY": 135.6,
      "leaderTo": {
        "x": 187.12,
        "y": 154.81
      },
      "labelHalo": true
    },
    {
      "id": "pt_pos",
      "x": 3.0,
      "y": 3.0,
      "label": "(3 ; 3)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": -11.4,
        "dy": -19.33
      },
      "labelX": 254.2,
      "labelY": 61.47,
      "labelHalo": true
    },
    {
      "id": "pt_neg",
      "x": -3.0,
      "y": 3.0,
      "label": "(-3 ; 3)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": -14.07,
        "dy": 23.95
      },
      "labelX": 82.33,
      "labelY": 104.75,
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "The 45-degree diagonal lines y = x and y = -x passing through the origin (0 ; 0)."
}
```

### 3. Horizontal Lines ($y = c$) and Vertical Lines ($x = k$)

| Special Line | Equation Form | Direction | Gradient ($m$) | Example |
| :--- | :---: | :--- | :---: | :---: |
| **Horizontal line** | $y = c$ | Parallel to the $x$-axis | **$0$** (zero) | $y = 3$, $y = -2$, $y = -3$ |
| **Vertical line** | $x = k$ | Parallel to the $y$-axis | **Undefined** | $x = 4$, $x = -1$, $x = -3$ |

Notice that where the vertical line $x = 4$ crosses the horizontal line $y = -2$, the $x$-coordinate must be $4$ and the $y$-coordinate must be $-2$, so their point of intersection is immediately **$(4\ ;\ -2)$**:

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
      "id": "line_y3",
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
        "y": 61.24
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "primary",
      "arrows": true
    },
    {
      "id": "line_yn2",
      "slope": 0.0,
      "yIntercept": -2.0,
      "points": [
        {
          "x": -5.0,
          "y": -2.0
        },
        {
          "x": 5.0,
          "y": -2.0
        }
      ],
      "label": "y = -2",
      "labelPosition": {
        "x": 259.96,
        "y": 227.36
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "secondary",
      "arrows": true
    },
    {
      "id": "line_x4",
      "verticalX": 4.0,
      "points": [
        {
          "x": 4.0,
          "y": -5.0
        },
        {
          "x": 4.0,
          "y": 5.0
        }
      ],
      "label": "x = 4",
      "labelPosition": {
        "x": 321.07,
        "y": 228.12
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "accent",
      "arrows": true
    },
    {
      "id": "line_xn1",
      "verticalX": -1.0,
      "points": [
        {
          "x": -1.0,
          "y": -5.0
        },
        {
          "x": -1.0,
          "y": 5.0
        }
      ],
      "label": "x = -1",
      "labelPosition": {
        "x": 124.0,
        "y": 228.12
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "muted",
      "arrows": true
    }
  ],
  "points": [
    {
      "id": "pt_hv",
      "x": 4.0,
      "y": -2.0,
      "label": "(4 ; -2)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "accent",
      "labelOffset": {
        "dx": -25.99,
        "dy": -18.33
      },
      "labelX": 267.81,
      "labelY": 189.47,
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "Horizontal lines y = 3 and y = -2 (gradient 0) and vertical lines x = 4 and x = -1 (undefined gradient), showing x = 4 and y = -2 meeting at (4 ; -2)."
}
```

## Worked Example 1: Reading Mixed Special Lines on One Cartesian Plane

Analyse the three labelled special lines ($A$, $B$, and $C$) on the Cartesian plane below and write the exact equation of each line.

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
      "id": "line_a",
      "slope": -1.0,
      "yIntercept": 0.0,
      "points": [
        {
          "x": -5.0,
          "y": 5.0
        },
        {
          "x": 5.0,
          "y": -5.0
        }
      ],
      "label": "A",
      "labelPosition": {
        "x": 249.05,
        "y": 241.4
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "primary",
      "arrows": true
    },
    {
      "id": "line_b",
      "slope": 0.0,
      "yIntercept": 1.0,
      "points": [
        {
          "x": -5.0,
          "y": 1.0
        },
        {
          "x": 5.0,
          "y": 1.0
        }
      ],
      "label": "B",
      "labelPosition": {
        "x": 259.96,
        "y": 112.04
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "secondary",
      "arrows": true
    },
    {
      "id": "line_c",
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
      "label": "C",
      "labelPosition": {
        "x": 78.46,
        "y": 85.88
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "accent",
      "arrows": true
    }
  ],
  "points": [],
  "annotations": [],
  "altText": "Mixed special lines on one Cartesian plane: Line A (y = -x), Line B (y = 1), and Line C (x = -3)."
}
```

**Solution:**

1. **Line $A$** passes through the origin $(0\ ;\ 0)$ and falls at a $45^\circ$ angle through $(-2\ ;\ 2)$ and $(2\ ;\ -2)$, so its equation is:
   $$y = -x$$
2. **Line $B$** is horizontal (parallel to the $x$-axis) and every point on it has $y$-coordinate $1$, so its equation is:
   $$y = 1$$
3. **Line $C$** is vertical (parallel to the $y$-axis) and every point on it has $x$-coordinate $-3$, so its equation is:
   $$x = -3$$

## Worked Example 2: Finding the Point of Intersection ($y = x$ and $y = -x + 4$)

Sketch $y = x$ and $y = -x + 4$ on the same Cartesian plane and determine their exact point of intersection $P$.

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
      "id": "line_f",
      "slope": 1.0,
      "yIntercept": 0.0,
      "points": [
        {
          "x": -5.0,
          "y": -5.0
        },
        {
          "x": 5.0,
          "y": 5.0
        }
      ],
      "label": "y = x",
      "labelPosition": {
        "x": 241.52,
        "y": 68.88
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "primary",
      "arrows": true
    },
    {
      "id": "line_g",
      "slope": -1.0,
      "yIntercept": 4.0,
      "points": [
        {
          "x": -1.0,
          "y": 5.0
        },
        {
          "x": 5.0,
          "y": -1.0
        }
      ],
      "label": "y = -x + 4",
      "labelPosition": {
        "x": 312.52,
        "y": 127.42
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "secondary",
      "arrows": true
    }
  ],
  "points": [
    {
      "id": "pt_p",
      "x": 2.0,
      "y": 2.0,
      "label": "P(2 ; 2)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "accent",
      "labelOffset": {
        "dx": 37.61,
        "dy": 0.0
      },
      "labelX": 275.01,
      "labelY": 106.2,
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "Straight lines y = x and y = -x + 4 intersecting at point P(2 ; 2)."
}
```

**Solution:**

1. **Read from the graph:** The two straight lines cross at $x = 2$ and $y = 2$, giving $P(2\ ;\ 2)$.
2. **Verify algebraically** (set the two $y$-expressions equal, with one equals sign per line):
   $$x = -x + 4$$
   $$2x = 4$$
   $$x = 2$$
3. Substitute $x = 2$ back into $y = x$:
   $$y = 2$$
4. Check in the second equation $y = -x + 4$:
   $$y = -(2) + 4$$
   $$y = 2$$
   Both equations agree, confirming the point of intersection is **$P(2\ ;\ 2)$**.

## Watch Out: Common Errors to Avoid

- **Swapping $y = c$ and $x = k$:** A horizontal line is parallel to the $x$-axis, but its equation is **$y = c$** (because every point has the same $y$-value). A vertical line is parallel to the $y$-axis, and its equation is **$x = k$** (because every point has the same $x$-value).
- **Confusing gradient $0$ with undefined:** A flat horizontal line has gradient **$0$**; a vertical line has an **undefined** gradient.
- **Swapping coordinates at an intersection:** Always write the horizontal $x$-value first and the vertical $y$-value second in $(x\ ;\ y)$ form — for example, $x = 4$ and $y = -2$ meet at $(4\ ;\ -2)$, not $(-2\ ;\ 4)$.

## Quick Check Before Practising

1. State the gradient of $y = -x$, $y = -3$, and $x = -1$.
2. Write the equation of the line parallel to the $y$-axis passing through $(-3\ ;\ 5)$.
3. Where do $x = 4$ and $y = -2$ intersect?
