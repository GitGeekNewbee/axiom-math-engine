# Parallel and Perpendicular Lines

In Grade 9 CAPS, you can tell immediately whether two straight lines on the Cartesian plane are **parallel**, **perpendicular**, or **neither** by comparing their gradients ($m_1$ and $m_2$). Once you know the gradient relationship, you can also determine the exact equation of a new parallel or perpendicular line passing through any given point $P(x_1\ ;\ y_1)$.

Always work in your exercise book first: rearrange every equation into standard form $y = mx + c$ so you can read $m_1$ accurately, apply $m_2 = m_1$ (parallel) or $m_1 \times m_2 = -1$ (perpendicular), substitute the given point $(x_1\ ;\ y_1)$ to solve for $c$ with strictly **one equals sign ($=$) per line**, and then write your final equation clearly.

## Key Vocabulary

- **Parallel Lines ($\parallel$):** Two distinct straight lines in the same plane that never intersect because they have the **exact same gradient** ($m_1 = m_2$) and different $y$-intercepts ($c_1 \neq c_2$). Any two distinct vertical lines ($x = k_1$ and $x = k_2$) are also parallel.
- **Perpendicular Lines ($\perp$):** Two straight lines that intersect at a right angle ($90^\circ$). For two slanted lines, the product of their gradients equals $-1$: $m_1 \times m_2 = -1$.
- **Negative Reciprocal ($m_2 = -\dfrac{1}{m_1}$):** The gradient of a line perpendicular to a slanted line with non-zero gradient $m_1$. To form the negative reciprocal, invert the fraction and change its sign (for example, $\dfrac{2}{3}$ becomes $-\dfrac{3}{2}$).
- **Standard Form ($y = mx + c$):** The gradient–intercept form of a straight line. You must always isolate $y$ with coefficient $1$ before reading the gradient $m$.
- **Special Perpendicular Pair:** Every horizontal line ($y = c$, gradient $m = 0$) is perpendicular to every vertical line ($x = k$, undefined gradient).

## Core Rules and Step-by-Step Methods

1. **Rule 1 — Testing Whether Two Lines Are Parallel, Perpendicular, or Neither:**
   - First rewrite both equations in standard form $y = mx + c$ (unless one or both are horizontal $y = c$ or vertical $x = k$).
   - **Parallel:** $m_1 = m_2$ with $c_1 \neq c_2$ (or both lines are vertical, $x = k_1$ and $x = k_2$ with $k_1 \neq k_2$).
   - **Perpendicular:** $m_1 \times m_2 = -1$ (or one line is horizontal $y = c$ and the other is vertical $x = k$).
   - **Neither:** The gradients are neither equal nor negative reciprocals of each other.
2. **Rule 2 — Finding a Parallel or Perpendicular Gradient (and Unknown $k$):**
   - For a **parallel** line, keep the gradient identical: $m_2 = m_1$.
   - For a **perpendicular** line, take the negative reciprocal: $m_2 = -\dfrac{1}{m_1}$ (check that $m_1 \times m_2 = -1$).
   - To find an unknown coefficient $k$, write both equations in $y = mx + c$ form, set up $m_1 = m_2$ or $m_1 \times m_2 = -1$, and solve for $k$ with one equals sign per line.
3. **Rule 3 — Determining the Equation of a Parallel Line Through $P(x_1\ ;\ y_1)$:**
   - Read $m_1$ from the given line and set $m_2 = m_1$.
   - Substitute $m_2$ and $P(x_1\ ;\ y_1)$ into $y = mx + c$ to solve for $c$.
   - For special lines: a line parallel to $y = c_1$ through $(a\ ;\ b)$ is $y = b$; a line parallel to $x = k_1$ through $(a\ ;\ b)$ is $x = a$.
4. **Rule 4 — Determining the Equation of a Perpendicular Line Through $P(x_1\ ;\ y_1)$:**
   - Find $m_1$ from the reference line (from its equation, two points, or a graph).
   - Calculate $m_2 = -\dfrac{1}{m_1}$, substitute $m_2$ and $P(x_1\ ;\ y_1)$ into $y = mx + c$ to solve for $c$, and write the full equation.
   - For special lines: a line perpendicular to horizontal $y = c_1$ through $(a\ ;\ b)$ is vertical $x = a$; a line perpendicular to vertical $x = k_1$ through $(a\ ;\ b)$ is horizontal $y = b$.

## Worked Example 1: Identifying Parallel Lines ($m_1 = m_2$)

Classify the relationship between the straight lines $y = 2x + 1$ and $2y = 4x - 6$ as **parallel**, **perpendicular**, or **neither**.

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
      "yIntercept": 1.0,
      "points": [
        {
          "x": -3.0,
          "y": -5.0
        },
        {
          "x": 2.0,
          "y": 5.0
        }
      ],
      "label": "y = 2x + 1",
      "labelPosition": {
        "x": 91.74,
        "y": 217.84
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "primary",
      "arrows": true
    },
    {
      "id": "line_2",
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
        "x": 297.65,
        "y": 96.16
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "secondary",
      "arrows": true
    }
  ],
  "points": [],
  "annotations": [],
  "altText": "Cartesian plane showing parallel straight lines y = 2x + 1 and y = 2x - 3 with equal gradient m = 2."
}
```

**Solution:**

1. Read the gradient of the first line directly from $y = 2x + 1$:
   $$m_1 = 2$$
2. Rearrange the second equation $2y = 4x - 6$ into $y = mx + c$ form by dividing every term by $2$:
   $$2y = 4x - 6$$
   $$y = 2x - 3$$
   $$m_2 = 2$$
3. Compare the gradients and $y$-intercepts: both gradients are $2$ ($m_1 = m_2$) and the $y$-intercepts are different ($1 \neq -3$), so the two lines are **parallel**.

## Worked Example 2: Identifying Perpendicular Lines ($m_1 \times m_2 = -1$)

Classify the relationship between the straight lines $y = 2x - 1$ and $y = -0{,}5x + 4$ as **parallel**, **perpendicular**, or **neither**.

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
    "xMax": 6.0,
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
      "id": "line_1",
      "slope": 2.0,
      "yIntercept": -1.0,
      "points": [
        {
          "x": -1.5,
          "y": -4.0
        },
        {
          "x": 3.5,
          "y": 6.0
        }
      ],
      "label": "y = 2x - 1",
      "labelPosition": {
        "x": 188.13,
        "y": 245.2
      },
      "labelHalo": true,
      "leaderTo": {
        "x": 144.34,
        "y": 229.15
      },
      "style": "solid",
      "colorRole": "primary",
      "arrows": true
    },
    {
      "id": "line_2",
      "slope": -0.5,
      "yIntercept": 4.0,
      "points": [
        {
          "x": -4.0,
          "y": 6.0
        },
        {
          "x": 6.0,
          "y": 1.0
        }
      ],
      "label": "y = -0,5x + 4",
      "labelPosition": {
        "x": 244.47,
        "y": 156.4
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
      "y": 3.0,
      "label": "P(2 ; 3)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "accent",
      "labelOffset": {
        "dx": 39.37,
        "dy": -11.83
      },
      "labelX": 248.57,
      "labelY": 94.37,
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "Cartesian plane showing perpendicular straight lines y = 2x - 1 and y = -0,5x + 4 intersecting at P(2 ; 3)."
}
```

**Solution:**

1. Read both gradients directly from $y = mx + c$:
   $$m_1 = 2$$
   $$m_2 = -0{,}5$$
2. Write $-0{,}5$ as an exact fraction ($-\dfrac{1}{2}$) and test the product $m_1 \times m_2$:
   $$m_1 \times m_2 = 2 \times \left(-\dfrac{1}{2}\right)$$
   $$m_1 \times m_2 = -1$$
3. Because $m_1 \times m_2 = -1$, the two lines intersect at $90^\circ$ and are **perpendicular**.

## Worked Example 3: Horizontal and Vertical Perpendicular Lines

Classify the relationship between $y = 2$ and $x = -3$, and state their point of intersection.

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
      "arrows": true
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
      "arrows": true
    }
  ],
  "points": [
    {
      "id": "pt_p",
      "x": -3.0,
      "y": 2.0,
      "label": "(-3 ; 2)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "accent",
      "labelOffset": {
        "dx": 25.99,
        "dy": -18.33
      },
      "labelX": 122.39,
      "labelY": 87.87,
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "Cartesian plane showing horizontal line y = 2 perpendicular to vertical line x = -3 intersecting at (-3 ; 2)."
}
```

**Solution:**

1. Recognise each special line:
   - $y = 2$ is a **horizontal** line (gradient $m_1 = 0$).
   - $x = -3$ is a **vertical** line (gradient $m_2$ is undefined).
2. Every horizontal line meets every vertical line at a right angle ($90^\circ$), so the two lines are **perpendicular**.
3. Their point of intersection keeps $x = -3$ and $y = 2$, giving $(-3\ ;\ 2)$.

## Worked Example 4: Determining the Equation of a Parallel Line Through a Point

Determine the equation of the straight line parallel to $y = -3x + 2$ that passes through $P(1\ ;\ -4)$.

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
      "id": "line_ref",
      "slope": -3.0,
      "yIntercept": 2.0,
      "points": [
        {
          "x": -1.0,
          "y": 5.0
        },
        {
          "x": 2.3333,
          "y": -5.0
        }
      ],
      "label": "y = -3x + 2",
      "labelPosition": {
        "x": 283.02,
        "y": 216.89
      },
      "labelHalo": true,
      "style": "dashed",
      "colorRole": "secondary",
      "arrows": true
    },
    {
      "id": "line_par",
      "slope": -3.0,
      "yIntercept": -1.0,
      "points": [
        {
          "x": -2.0,
          "y": 5.0
        },
        {
          "x": 1.3333,
          "y": -5.0
        }
      ],
      "label": "y = -3x - 1",
      "labelPosition": {
        "x": 98.14,
        "y": 94.59
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "primary",
      "arrows": true
    }
  ],
  "points": [
    {
      "id": "pt_p",
      "x": 1.0,
      "y": -4.0,
      "label": "P(1 ; -4)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "accent",
      "labelOffset": {
        "dx": 0.0,
        "dy": 37.92
      },
      "labelX": 216.25,
      "labelY": 296.52,
      "leaderTo": {
        "x": 216.25,
        "y": 265.1
      },
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "Cartesian plane showing reference line y = -3x + 2 and parallel line y = -3x - 1 passing through P(1 ; -4)."
}
```

**Solution:**

1. Read the gradient of the given line $y = -3x + 2$:
   $$m_1 = -3$$
2. Because parallel lines share the same gradient:
   $$m_2 = -3$$
3. Substitute $m_2 = -3$ and $P(1\ ;\ -4)$ into $y = mx + c$ and solve for $c$:
   $$-4 = -3(1) + c$$
   $$-4 = -3 + c$$
   $$c = -1$$
4. Write the final equation in $y = mx + c$ form:
   $$y = -3x - 1$$

## Worked Example 5: Determining the Equation of a Perpendicular Line Through a Point

Determine the equation of the straight line perpendicular to $y = \dfrac{2}{3}x - 2$ that passes through $P(2\ ;\ 1)$.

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
    "xMax": 6.0,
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
      "id": "line_ref",
      "slope": 0.6667,
      "yIntercept": -2.0,
      "points": [
        {
          "x": -3.0,
          "y": -4.0
        },
        {
          "x": 6.0,
          "y": 2.0
        }
      ],
      "label": "y = (2/3)x - 2",
      "labelPosition": {
        "x": 253.0,
        "y": 113.63
      },
      "labelHalo": true,
      "leaderTo": {
        "x": 282.12,
        "y": 152.07
      },
      "style": "dashed",
      "colorRole": "secondary",
      "arrows": true
    },
    {
      "id": "line_perp",
      "slope": -1.5,
      "yIntercept": 4.0,
      "points": [
        {
          "x": -1.3333,
          "y": 6.0
        },
        {
          "x": 5.3333,
          "y": -4.0
        }
      ],
      "label": "y = -1,5x + 4",
      "labelPosition": {
        "x": 221.39,
        "y": 244.72
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "primary",
      "arrows": true
    }
  ],
  "points": [
    {
      "id": "pt_p",
      "x": 2.0,
      "y": 1.0,
      "label": "P(2 ; 1)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "accent",
      "labelOffset": {
        "dx": 26.17,
        "dy": -18.33
      },
      "labelX": 235.37,
      "labelY": 138.67,
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "Cartesian plane showing reference line y = (2/3)x - 2 and perpendicular line y = -1,5x + 4 passing through P(2 ; 1)."
}
```

**Solution:**

1. Read the gradient of the reference line:
   $$m_1 = \dfrac{2}{3}$$
2. Calculate the perpendicular gradient using $m_1 \times m_2 = -1$ (invert and change the sign):
   $$m_2 = -\dfrac{3}{2}$$
   $$m_2 = -1{,}5$$
3. Substitute $m_2 = -1{,}5$ and $P(2\ ;\ 1)$ into $y = mx + c$ and solve for $c$:
   $$1 = -1{,}5(2) + c$$
   $$1 = -3 + c$$
   $$c = 4$$
4. Write the final equation clearly using South African decimal-comma notation (or the equivalent exact fraction $y = -\dfrac{3}{2}x + 4$):
   $$y = -1{,}5x + 4$$

## Watch Out: Common Mistakes

### Trap 1: Comparing Coefficients Before Isolating $y$
- **Incorrect:** Looking at $2y = 4x - 6$ and $y = 4x + 1$, seeing $4$ in front of $x$ in both equations, and concluding they are parallel.
- **Correct:** Divide $2y = 4x - 6$ by $2$ first to get $y = 2x - 3$. Because $m_1 = 2$ and $m_2 = 4$, the lines are **neither** parallel nor perpendicular.
- **Why this happens:** Reading the coefficient of $x$ before rewriting the equation in standard $y = mx + c$ form.

### Trap 2: Forgetting the Negative Sign or Forgetting to Invert for Perpendicular Lines
- **Incorrect:** Saying the line perpendicular to $y = 2x + 1$ has gradient $m_2 = -2$ (forgot to invert) or $m_2 = \dfrac{1}{2}$ (forgot to change the sign).
- **Correct:** Perpendicular slanted lines require **both** inversion and a sign change so that $m_1 \times m_2 = -1$: for $m_1 = 2$, $m_2 = -\dfrac{1}{2}$ (which is $-0{,}5$).
- **Why this happens:** Doing only half of the negative-reciprocal rule instead of checking that $m_1 \times m_2 = -1$.

### Trap 3: Keeping the Old $y$-Intercept When Finding a New Line
- **Incorrect:** Finding the line parallel to $y = -3x + 2$ through $P(1\ ;\ -4)$ and writing $y = -3x + 2$ or $y = -3x - 4$.
- **Correct:** Parallel lines share only the **gradient** ($m_2 = m_1$). You must substitute the new point $P(1\ ;\ -4)$ into $y = -3x + c$ to calculate the new $y$-intercept ($c = -1$), giving $y = -3x - 1$.
- **Why this happens:** Assuming the $y$-coordinate of $P$ is automatically the $y$-intercept, or copying $c$ from the original line.

### Trap 4: Mixing Up Horizontal and Vertical Special Lines
- **Incorrect:** Writing $y = 5$ for the line perpendicular to $y = 3$ through $P(5\ ;\ -2)$.
- **Correct:** A line perpendicular to horizontal $y = 3$ must be **vertical** ($x = k$). Passing through $P(5\ ;\ -2)$ fixes the $x$-coordinate at $5$, giving $x = 5$.
- **Why this happens:** Copying the variable $y$ from the reference line instead of switching between horizontal ($y = c$) and vertical ($x = k$) for perpendicular special lines.
