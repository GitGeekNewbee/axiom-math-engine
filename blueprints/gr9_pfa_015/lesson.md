# Standard Form ($y = mx + c$), Gradient, and the Gradient-Intercept Method

In Grade 9 CAPS, **standard form** of a straight-line equation is always **$y = mx + c$**. Every non-vertical straight line can be written in this exact form so you can immediately read its **gradient ($m$)** and its **$y$-intercept ($c$)**, then sketch the graph quickly using the **Gradient-Intercept Method**. Always work step by step on paper with strictly one equals sign ($=$) per line, write coordinates in South African semicolon form $(x\ ;\ y)$, and use a decimal comma ($,$) whenever a decimal appears.

## Key Vocabulary

- **Standard Form of a Straight Line ($y = mx + c$):** The canonical Grade 9 CAPS form of a linear equation where $y$ is isolated on the left-hand side with coefficient $1$. Here $m$ is the **gradient** and $c$ is the **$y$-intercept** value.
- **Gradient ($m$):** The measure of steepness and direction of a straight line:
  $$m = \dfrac{\text{change in } y}{\text{change in } x}$$
  $$m = \dfrac{\text{rise}}{\text{run}}$$
  $$m = \dfrac{\Delta y}{\Delta x}$$
  $$m = \dfrac{y_2 - y_1}{x_2 - x_1}$$
- **$y$-Intercept ($c$):** The point $(0\ ;\ c)$ where the straight line cuts the vertical $y$-axis (where $x = 0$).
- **Equation Not Yet in Standard Form:** A linear equation where $y$ is not yet isolated with coefficient $1$ (for example, $-4x + 6 + 2y = 0$, $3y = -2x + 9$, or $4y - x = 8$). Always rewrite it into $y = mx + c$ before reading $m$ and $c$.
- **Gradient-Intercept Method:** A fast sketching method that starts by plotting the $y$-intercept $(0\ ;\ c)$ and then stepping from $(0\ ;\ c)$ using the gradient $m = \dfrac{\text{rise}}{\text{run}} = \dfrac{\Delta y}{\Delta x}$ to locate the next point.

## The Four Gradient Types

Always trace a straight line **from left to right** to categorise its gradient:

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
      "id": "line_pos",
      "slope": 1.0,
      "yIntercept": 2.0,
      "points": [
        {
          "x": -5.0,
          "y": -3.0
        },
        {
          "x": 3.0,
          "y": 5.0
        }
      ],
      "label": "A",
      "labelPosition": {
        "x": 226.88,
        "y": 87.99
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "primary",
      "arrows": true
    },
    {
      "id": "line_neg",
      "slope": -1.0,
      "yIntercept": -2.0,
      "points": [
        {
          "x": -5.0,
          "y": 3.0
        },
        {
          "x": 3.0,
          "y": -5.0
        }
      ],
      "label": "B",
      "labelPosition": {
        "x": 226.88,
        "y": 226.01
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "secondary",
      "arrows": true
    },
    {
      "id": "line_zero",
      "slope": 0.0,
      "yIntercept": -4.0,
      "points": [
        {
          "x": -5.0,
          "y": -4.0
        },
        {
          "x": 5.0,
          "y": -4.0
        }
      ],
      "label": "C",
      "labelPosition": {
        "x": 259.96,
        "y": 239.04
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "accent",
      "arrows": true
    },
    {
      "id": "line_undef",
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
      "label": "D",
      "labelPosition": {
        "x": 311.74,
        "y": 85.88
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "muted",
      "arrows": true
    }
  ],
  "points": [],
  "annotations": [],
  "altText": "Cartesian plane illustrating all four gradient types: Line A rises left to right (positive), Line B falls left to right (negative), Line C is horizontal (zero), and Line D is vertical (undefined)."
}
```

| Line on Graph | Visual Direction (Left to Right) | Gradient Type | Example Equation |
| :--- | :--- | :---: | :---: |
| **Line $A$** | Rises upward from left to right | **Positive** ($m > 0$) | $y = x + 2$ |
| **Line $B$** | Falls downward from left to right | **Negative** ($m < 0$) | $y = -x - 2$ |
| **Line $C$** | Completely flat (horizontal) | **Zero** ($m = 0$) | $y = -4$ |
| **Line $D$** | Straight up and down (vertical) | **Undefined** ($\Delta x = 0$) | $x = 4$ |

## Core Rules and Step-by-Step Method

1. **Reading $m$ and $c$ Directly From Standard Form ($y = mx + c$):**
   - The coefficient multiplying $x$ is the **gradient $m$** (remember: in $y = x + 3$, $m = 1$; in $y = -x + 3$, $m = -1$).
   - The constant term is **$c$**, giving the **$y$-intercept $(0\ ;\ c)$** (if there is no constant term, such as $y = 2x$, then $c = 0$ and the line passes through the origin $(0\ ;\ 0)$).
2. **Calculating Gradient From a Graph or Two Points:**
   - Choose two exact grid points $A(x_1\ ;\ y_1)$ and $B(x_2\ ;\ y_2)$ on the line.
   - Substitute into $m = \dfrac{y_2 - y_1}{x_2 - x_1}$ (always keeping the subtraction order consistent) and simplify to an integer or simplest fraction.
3. **Rewriting Equations Not Yet in Standard Form Into $y = mx + c$:**
   - Move the $x$-term and constant term to the right-hand side (applying inverse operations cleanly).
   - Divide **every term** on both sides by the coefficient of $y$ so the equation reads $y = mx + c$.
   - Only read $m$ and $c$ **after** the equation is in standard form $y = mx + c$.
4. **Sketching With the Gradient-Intercept Method:**
   - **Step 1:** Rewrite the equation into standard form $y = mx + c$ (if needed).
   - **Step 2:** Plot the $y$-intercept $(0\ ;\ c)$ on the vertical $y$-axis.
   - **Step 3:** Write $m$ as a fraction $\dfrac{\text{rise}}{\text{run}} = \dfrac{\Delta y}{\Delta x}$ (for an integer such as $m = 2$, write $\dfrac{2}{1}$). From $(0\ ;\ c)$, move right by $\Delta x$ and up/down by $\Delta y$ to plot the next point, then draw the straight line through both points.

## Worked Example 1: Reading $m$ and $c$ From Standard Form ($y = mx + c$)

Identify the gradient $m$ and the $y$-intercept $(0\ ;\ c)$ of each straight line:
- (a) $y = -x + 4$
- (b) $y = \dfrac{3}{2}x$

**Solution:**

1. For $y = -x + 4$, compare with $y = mx + c$:
   - The coefficient of $x$ is $-1$, so $m = -1$ (negative gradient).
   - The constant term is $+4$, so $c = 4$ and the $y$-intercept is $(0\ ;\ 4)$.
2. For $y = \dfrac{3}{2}x$, compare with $y = mx + c$:
   - The coefficient of $x$ is $\dfrac{3}{2}$ (or $1{,}5$), so $m = \dfrac{3}{2}$ (positive gradient).
   - There is no constant term, so $c = 0$ and the $y$-intercept is $(0\ ;\ 0)$.

## Worked Example 2: Calculating Gradient From a Graph and Two Points

Calculate the exact gradient $m$ of the straight line passing through $A(0\ ;\ -1)$ and $B(3\ ;\ 1)$.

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
      "id": "line_g",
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
      "label": "y = 2/3x - 1",
      "labelPosition": {
        "x": 81.71,
        "y": 204.41
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "primary",
      "arrows": true
    }
  ],
  "points": [
    {
      "id": "pt_a",
      "x": 0.0,
      "y": -1.0,
      "label": "A(0 ; -1)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": -48.78,
        "dy": -39.54
      },
      "labelX": 132.22,
      "labelY": 142.86,
      "leaderTo": {
        "x": 175.95,
        "y": 178.31
      },
      "labelHalo": true
    },
    {
      "id": "pt_b",
      "x": 3.0,
      "y": 1.0,
      "label": "B(3 ; 1)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": -12.25,
        "dy": -19.33
      },
      "labelX": 253.35,
      "labelY": 112.27,
      "labelHalo": true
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
      "colorRole": "accent"
    }
  ],
  "altText": "Cartesian plane showing straight line through A(0 ; -1) and B(3 ; 1) with a gradient triangle showing run \u0394x = 3 and rise \u0394y = 2."
}
```

**Solution:**

1. Identify $(x_1\ ;\ y_1) = (0\ ;\ -1)$ and $(x_2\ ;\ y_2) = (3\ ;\ 1)$.
2. Substitute into the gradient formula with strictly one equals sign per line:
   $$m = \dfrac{y_2 - y_1}{x_2 - x_1}$$
   $$m = \dfrac{1 - (-1)}{3 - 0}$$
   $$m = \dfrac{2}{3}$$
3. Because $m = \dfrac{2}{3} > 0$, the line rises $2$ units for every $3$ units moved to the right.

## Worked Example 3: Rewriting Equations Not Yet in Standard Form Into $y = mx + c$

Rewrite each equation into standard form $y = mx + c$ and state its gradient $m$ and $y$-intercept $(0\ ;\ c)$:

### Part A: $-4x + 6 + 2y = 0$

1. Isolate the $2y$-term on the left-hand side:
   $$2y = 4x - 6$$
2. Divide every term by $2$:
   $$y = 2x - 3$$
3. Read $m$ and $c$: gradient $m = 2$ and $y$-intercept $(0\ ;\ -3)$.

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
      "id": "line_std",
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
      "arrows": true
    }
  ],
  "points": [
    {
      "id": "pt_c",
      "x": 0.0,
      "y": -3.0,
      "label": "(0 ; -3)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": -48.75,
        "dy": 0.0
      },
      "labelX": 132.25,
      "labelY": 233.2,
      "leaderTo": {
        "x": 174.5,
        "y": 233.2
      },
      "labelHalo": true
    },
    {
      "id": "pt_next",
      "x": 1.0,
      "y": -1.0,
      "label": "(1 ; -1)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 0.0,
        "dy": -55.92
      },
      "labelX": 209.2,
      "labelY": 126.48,
      "leaderTo": {
        "x": 209.2,
        "y": 175.9
      },
      "labelHalo": true
    }
  ],
  "annotations": [
    {
      "type": "gradient_triangle",
      "id": "tri_2",
      "fromPoint": {
        "x": 0.0,
        "y": -3.0
      },
      "toPoint": {
        "x": 1.0,
        "y": -1.0
      },
      "corner": "horizontal_first",
      "riseLabel": "\u0394y = 2",
      "runLabel": "\u0394x = 1",
      "riseLabelPosition": {
        "x": 243.45,
        "y": 207.8
      },
      "runLabelPosition": {
        "x": 200.74,
        "y": 251.31
      },
      "labelHalo": true,
      "showRightAngle": true,
      "colorRole": "accent"
    }
  ],
  "altText": "Cartesian plane showing y = 2x - 3 plotted from y-intercept (0 ; -3) by stepping run \u0394x = 1 and rise \u0394y = 2 to (1 ; -1)."
}
```

### Part B: $3y = -2x + 9$

1. Divide every term by $3$:
   $$y = -\dfrac{2}{3}x + 3$$
2. Read $m$ and $c$: gradient $m = -\dfrac{2}{3}$ and $y$-intercept $(0\ ;\ 3)$.

### Part C: $4y - x = 8$

1. Add $x$ to both sides:
   $$4y = x + 8$$
2. Divide every term by $4$:
   $$y = \dfrac{1}{4}x + 2$$
3. Read $m$ and $c$: gradient $m = \dfrac{1}{4}$ (or $0{,}25$) and $y$-intercept $(0\ ;\ 2)$.

## Worked Example 4: Sketching With the Gradient-Intercept Method

Use the Gradient-Intercept Method to find the $y$-intercept and the next plotted point for $y = -\dfrac{2}{3}x + 3$.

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
      "id": "line_negf",
      "slope": -0.6667,
      "yIntercept": 3.0,
      "points": [
        {
          "x": -3.0,
          "y": 5.0
        },
        {
          "x": 5.0,
          "y": -0.3333
        }
      ],
      "label": "y = -2/3x + 3",
      "labelPosition": {
        "x": 108.7,
        "y": 75.72
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "primary",
      "arrows": true
    }
  ],
  "points": [
    {
      "id": "pt_yint",
      "x": 0.0,
      "y": 3.0,
      "label": "(0 ; 3)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": -43.22,
        "dy": 14.51
      },
      "labelX": 137.78,
      "labelY": 95.31,
      "leaderTo": {
        "x": 174.84,
        "y": 82.87
      },
      "labelHalo": true
    },
    {
      "id": "pt_step",
      "x": 3.0,
      "y": 1.0,
      "label": "(3 ; 1)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": -31.57,
        "dy": 9.92
      },
      "labelX": 234.03,
      "labelY": 141.52,
      "labelHalo": true
    }
  ],
  "annotations": [
    {
      "type": "gradient_triangle",
      "id": "tri_3",
      "fromPoint": {
        "x": 0.0,
        "y": 3.0
      },
      "toPoint": {
        "x": 3.0,
        "y": 1.0
      },
      "corner": "horizontal_first",
      "riseLabel": "\u0394y = -2",
      "runLabel": "\u0394x = 3",
      "riseLabelPosition": {
        "x": 302.89,
        "y": 106.2
      },
      "runLabelPosition": {
        "x": 223.3,
        "y": 62.69
      },
      "labelHalo": true,
      "showRightAngle": true,
      "colorRole": "accent"
    }
  ],
  "altText": "Cartesian plane showing y = -2/3x + 3 plotted from y-intercept (0 ; 3) by stepping run \u0394x = 3 right and rise \u0394y = -2 down to (3 ; 1)."
}
```

**Solution:**

1. The equation $y = -\dfrac{2}{3}x + 3$ is already in standard form $y = mx + c$:
   - $y$-intercept: $c = 3$, so plot $(0\ ;\ 3)$ first.
   - Gradient: $m = \dfrac{-2}{3}$, which means **run $\Delta x = 3$ right** and **rise $\Delta y = -2$ down**.
2. Step once from $(0\ ;\ 3)$:
   $$x = 0 + 3$$
   $$x = 3$$
   $$y = 3 - 2$$
   $$y = 1$$
3. Plot the second point $(3\ ;\ 1)$ and draw the straight line through $(0\ ;\ 3)$ and $(3\ ;\ 1)$.

## Watch Out: Common Grade 9 Errors

- **Reading $m$ and $c$ before isolating $y$:** In $3y = -2x + 9$, the gradient is **not** $-2$ and the $y$-intercept is **not** $9$. Always divide every term by the coefficient of $y$ first so the equation is in standard form $y = mx + c$.
- **Inverting rise and run:** Gradient is always $\dfrac{\text{rise}}{\text{run}} = \dfrac{\Delta y}{\Delta x} = \dfrac{y_2 - y_1}{x_2 - x_1}$, never $\dfrac{\Delta x}{\Delta y}$.
- **Forgetting to divide the constant term:** When dividing $2y = 4x - 6$ by $2$, divide **both** $4x$ and $-6$ by $2$ to get $y = 2x - 3$.
- **Confusing zero and undefined gradients:** A horizontal line ($y = c$) has a **zero** gradient ($m = 0$), while a vertical line ($x = k$) has an **undefined** gradient (division by $0$).

## Quick Check Before You Practise

- Is the equation in standard form **$y = mx + c$** (with $y$ alone on the left)?
- Did you put vertical change $\Delta y$ in the numerator and horizontal change $\Delta x$ in the denominator?
- Did you write coordinates in South African semicolon form $(x\ ;\ y)$ and use a decimal comma ($,$) for any decimal?
- Did you keep strictly **one equals sign per line** in your paper working?
