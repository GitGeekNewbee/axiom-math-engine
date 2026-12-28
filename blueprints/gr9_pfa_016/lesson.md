# The Dual-Intercept Method

Only **two** points are needed to draw a unique straight line. The **Dual-Intercept Method** is one of the fastest ways to sketch a straight-line graph in Grade 9 CAPS because **"Dual"** means **two**: you find the **$y$-intercept** where the line cuts the vertical $y$-axis and the **$x$-intercept** where the line cuts the horizontal $x$-axis, plot both points, and rule the straight line through them.

Always write coordinates in South African semicolon form $(x\ ;\ y)$, use a decimal comma ($,$) whenever a decimal appears, and keep strictly one equals sign ($=$) per line in your working.

## Key Vocabulary

- **Dual-Intercept Method:** A sketching method that uses the **two** axis intercepts — the $y$-intercept $(0\ ;\ b)$ and the $x$-intercept $(a\ ;\ 0)$ — to plot a straight line without needing a full table of values.
- **$y$-Intercept:** The point $(0\ ;\ b)$ where the straight line crosses the vertical $y$-axis. Every point on the $y$-axis has $x = 0$, so substitute **$x = 0$** and solve for $y$.
- **$x$-Intercept:** The point $(a\ ;\ 0)$ where the straight line crosses the horizontal $x$-axis. Every point on the $x$-axis has $y = 0$, so substitute **$y = 0$** and solve for $x$.
- **Standard Form of a Straight Line ($y = mx + c$):** The canonical Grade 9 CAPS straight-line form where $y$ is isolated with coefficient $1$.
- **Rearranged Linear Equation (Not Yet in Standard Form):** A linear equation such as $2y - 4x = 8$, $x - y = 4$, $x + 3y = 9$, or $1 - y = x$ where $y$ is not yet isolated. With the Dual-Intercept Method, you can substitute $x = 0$ and $y = 0$ **directly** without needing to rewrite into $y = mx + c$ first.

## The Three-Step Dual-Intercept Method

1. **Find the $y$-intercept:** Let $x = 0$ in the equation and solve for $y$. Write the point as $(0\ ;\ b)$.
2. **Find the $x$-intercept:** Let $y = 0$ in the equation and solve for $x$. Write the point as $(a\ ;\ 0)$.
3. **Plot and draw:** Plot both $(0\ ;\ b)$ on the $y$-axis and $(a\ ;\ 0)$ on the $x$-axis, then use a ruler to draw the straight line extending through both intercepts with arrows at both ends.

## Worked Example 1: Equation Already in Standard Form ($y = mx + c$)

Sketch the straight line $y = x + 3$ using the Dual-Intercept Method.

**Solution:**

1. **$y$-intercept** (let $x = 0$):
   $$y = 0 + 3$$
   $$y = 3$$
   The $y$-intercept is $(0\ ;\ 3)$.
2. **$x$-intercept** (let $y = 0$):
   $$0 = x + 3$$
   $$-3 = x$$
   $$x = -3$$
   The $x$-intercept is $(-3\ ;\ 0)$.
3. Plot $(-3\ ;\ 0)$ and $(0\ ;\ 3)$ and draw the straight line through them:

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
      "slope": 1.0,
      "yIntercept": 3.0,
      "points": [
        {
          "x": -5.0,
          "y": -2.0
        },
        {
          "x": 2.0,
          "y": 5.0
        }
      ],
      "label": "y = x + 3",
      "labelPosition": {
        "x": 110.19,
        "y": 190.14
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "primary",
      "arrows": true
    }
  ],
  "points": [
    {
      "id": "x_int",
      "x": -3.0,
      "y": 0.0,
      "label": "(-3 ; 0)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "accent",
      "labelOffset": {
        "dx": -14.07,
        "dy": -23.95
      },
      "labelX": 82.33,
      "labelY": 133.05,
      "labelHalo": true
    },
    {
      "id": "y_int",
      "x": 0.0,
      "y": 3.0,
      "label": "(0 ; 3)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 24.59,
        "dy": 18.33
      },
      "labelX": 205.59,
      "labelY": 99.13,
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "Straight line y = x + 3 plotted via the Dual-Intercept Method through x-intercept (-3 ; 0) and y-intercept (0 ; 3)."
}
```

## Worked Example 2: Decimal-Comma Intercept From Standard Form

Determine both intercepts and sketch $y = -2x + 3$ using the Dual-Intercept Method.

**Solution:**

1. **$y$-intercept** (let $x = 0$):
   $$y = -2(0) + 3$$
   $$y = 3$$
   The $y$-intercept is $(0\ ;\ 3)$.
2. **$x$-intercept** (let $y = 0$):
   $$0 = -2x + 3$$
   $$2x = 3$$
   $$x = \dfrac{3}{2}$$
   $$x = 1{,}5$$
   The $x$-intercept is $(1{,}5\ ;\ 0)$.
3. Plot $(1{,}5\ ;\ 0)$ and $(0\ ;\ 3)$ and draw the straight line through them:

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
    "yMax": 4.0,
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
      "id": "line_4",
      "slope": -2.0,
      "yIntercept": 3.0,
      "points": [
        {
          "x": -0.5,
          "y": 4.0
        },
        {
          "x": 3.5,
          "y": -4.0
        }
      ],
      "label": "y = -2x + 3",
      "labelPosition": {
        "x": 230.25,
        "y": 241.31
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "primary",
      "arrows": true
    }
  ],
  "points": [
    {
      "id": "x_int",
      "x": 1.5,
      "y": 0.0,
      "label": "(1,5 ; 0)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "accent",
      "labelOffset": {
        "dx": 27.02,
        "dy": -18.33
      },
      "labelX": 260.9,
      "labelY": 138.67,
      "labelHalo": true
    },
    {
      "id": "y_int",
      "x": 0.0,
      "y": 3.0,
      "label": "(0 ; 3)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 29.78,
        "dy": 0.0
      },
      "labelX": 210.78,
      "labelY": 61.75,
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "Straight line y = -2x + 3 plotted via the Dual-Intercept Method through decimal x-intercept (1,5 ; 0) and y-intercept (0 ; 3)."
}
```

## Worked Example 3: Equation Not Yet in Standard Form ($2y - 4x = 8$)

Sketch the rearranged linear equation $2y - 4x = 8$ using the Dual-Intercept Method. Notice that you do **not** need to rewrite it into standard form $y = mx + c$ first — substitute $x = 0$ and $y = 0$ directly.

**Solution:**

1. **$y$-intercept** (let $x = 0$):
   $$2y - 4(0) = 8$$
   $$2y = 8$$
   $$y = 4$$
   The $y$-intercept is $(0\ ;\ 4)$.
2. **$x$-intercept** (let $y = 0$):
   $$2(0) - 4x = 8$$
   $$-4x = 8$$
   $$x = -2$$
   The $x$-intercept is $(-2\ ;\ 0)$.
3. Plot $(-2\ ;\ 0)$ and $(0\ ;\ 4)$ and draw the straight line through them:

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
      "slope": 2.0,
      "yIntercept": 4.0,
      "points": [
        {
          "x": -4.5,
          "y": -5.0
        },
        {
          "x": 0.5,
          "y": 5.0
        }
      ],
      "label": "2y - 4x = 8",
      "labelPosition": {
        "x": 121.78,
        "y": 72.69
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "primary",
      "arrows": true
    }
  ],
  "points": [
    {
      "id": "x_int",
      "x": -2.0,
      "y": 0.0,
      "label": "(-2 ; 0)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "accent",
      "labelOffset": {
        "dx": -25.99,
        "dy": -18.33
      },
      "labelX": 98.61,
      "labelY": 138.67,
      "labelHalo": true
    },
    {
      "id": "y_int",
      "x": 0.0,
      "y": 4.0,
      "label": "(0 ; 4)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 29.78,
        "dy": 0.0
      },
      "labelX": 210.78,
      "labelY": 55.4,
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "Straight line 2y - 4x = 8 plotted via the Dual-Intercept Method through x-intercept (-2 ; 0) and y-intercept (0 ; 4)."
}
```

## Worked Example 4: Watching Negative Signs ($x - y = 4$, $x + 3y = 9$, and $1 - y = x$)

Sketch $x - y = 4$ using the Dual-Intercept Method, paying close attention to the minus sign in front of $y$.

**Solution:**

1. **$y$-intercept** (let $x = 0$):
   $$0 - y = 4$$
   $$-y = 4$$
   $$y = -4$$
   The $y$-intercept is $(0\ ;\ -4)$.
2. **$x$-intercept** (let $y = 0$):
   $$x - 0 = 4$$
   $$x = 4$$
   The $x$-intercept is $(4\ ;\ 0)$.
3. Plot $(4\ ;\ 0)$ and $(0\ ;\ -4)$ and rule the straight line through them:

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
      "slope": 1.0,
      "yIntercept": -4.0,
      "points": [
        {
          "x": -1.0,
          "y": -5.0
        },
        {
          "x": 5.0,
          "y": 1.0
        }
      ],
      "label": "x - y = 4",
      "labelPosition": {
        "x": 316.13,
        "y": 192.53
      },
      "labelHalo": true,
      "leaderTo": {
        "x": 287.03,
        "y": 167.1
      },
      "style": "solid",
      "colorRole": "primary",
      "arrows": true
    }
  ],
  "points": [
    {
      "id": "x_int",
      "x": 4.0,
      "y": 0.0,
      "label": "(4 ; 0)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "accent",
      "labelOffset": {
        "dx": -11.4,
        "dy": -19.33
      },
      "labelX": 282.4,
      "labelY": 137.67,
      "labelHalo": true
    },
    {
      "id": "y_int",
      "x": 0.0,
      "y": -4.0,
      "label": "(0 ; -4)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 33.96,
        "dy": 9.92
      },
      "labelX": 214.96,
      "labelY": 268.52,
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "Straight line x - y = 4 plotted via the Dual-Intercept Method through x-intercept (4 ; 0) and y-intercept (0 ; -4)."
}
```

The exact same direct substitution works on any rearranged linear equation:
- For $x + 3y = 9$:
  - Letting $x = 0$:
    $$3y = 9$$
    $$y = 3$$
    This gives $(0\ ;\ 3)$.
  - Letting $y = 0$:
    $$x = 9$$
    This gives $(9\ ;\ 0)$.
- For $1 - y = x$:
  - Letting $x = 0$:
    $$1 - y = 0$$
    $$y = 1$$
    This gives $(0\ ;\ 1)$.
  - Letting $y = 0$:
    $$1 = x$$
    This gives $(1\ ;\ 0)$.

## Watch Out: When the Dual-Intercept Method Fails

> **Watch Out:** The Dual-Intercept Method cannot be used on lines passing through the origin ($y = mx$, where $c = 0$).

Analyse what happens if you try the Dual-Intercept Method on $y = 2x$:
- Let $x = 0$:
  $$y = 2(0)$$
  $$y = 0$$
  This gives the point $(0\ ;\ 0)$.
- Let $y = 0$:
  $$0 = 2x$$
  $$x = 0$$
  This gives the **exact same point** $(0\ ;\ 0)$!

One point is **not enough** to determine a straight line. Whenever a straight line passes through the origin ($y = mx$), you must find a **second point** using either:
- The **Table Method** (choose a convenient non-zero value such as $x = 1$, giving $y = 2$ and the point $(1\ ;\ 2)$), or
- The **Gradient-Intercept Method** (start at $(0\ ;\ 0)$ and step right by $1$ and up by $2$ to reach $(1\ ;\ 2)$).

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
    "yMax": 4.0,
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
      "id": "line_origin",
      "slope": 2.0,
      "yIntercept": 0.0,
      "points": [
        {
          "x": -2.0,
          "y": -4.0
        },
        {
          "x": 2.0,
          "y": 4.0
        }
      ],
      "label": "y = 2x",
      "labelPosition": {
        "x": 112.69,
        "y": 217.84
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "primary",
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
        "dx": -32.13,
        "dy": -9.92
      },
      "labelX": 148.87,
      "labelY": 147.08,
      "labelHalo": true
    },
    {
      "id": "second_pt",
      "x": 1.0,
      "y": 2.0,
      "label": "(1 ; 2)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 29.18,
        "dy": 0.0
      },
      "labelX": 245.43,
      "labelY": 93.5,
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "Straight line y = 2x passing through the origin (0 ; 0), showing why both intercepts coincide and a second point (1 ; 2) is required."
}
```

## Common Errors to Avoid

- **Swapping the zero in $(x\ ;\ y)$:** Always remember that an $x$-intercept lies on the $x$-axis so its $y$-coordinate is $0$: $(a\ ;\ 0)$. A $y$-intercept lies on the $y$-axis so its $x$-coordinate is $0$: $(0\ ;\ b)$.
- **Dropping a negative sign:** In equations like $x - y = 4$ or $2y - 4x = 8$, substituting $0$ leaves $-y = 4$ or $-4x = 8$ — do not lose the negative sign when dividing!
- **Using Anglo commas or decimal points:** Always write $(1{,}5\ ;\ 0)$ with a South African decimal comma and a semicolon between coordinates — never a decimal point or a comma separator between $x$ and $y$.

## Quick Check Before Practising

1. For $y = -3x + 6$, what is the $y$-intercept $(0\ ;\ b)$ and what is the $x$-intercept $(a\ ;\ 0)$?
2. For $2x - 3y = 6$, find both intercepts without rewriting into standard form.
3. Explain in one sentence why the Dual-Intercept Method cannot sketch $y = -3x$ on its own.
