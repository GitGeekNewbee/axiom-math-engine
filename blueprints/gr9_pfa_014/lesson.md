# Plotting Coordinates From Tables on the Cartesian Plane

In Grade 9 CAPS, the **Cartesian plane** is the bridge between input–output tables, algebraic equations, and straight-line graphs. Every input–output pair from a table becomes an **ordered pair** $(x\ ;\ y)$ that locates one exact point on the coordinate grid. Always remember the golden rule: **horizontal $x$-value (input / domain) first, vertical $y$-value (output / range) second**. Work step by step on paper with strictly one equals sign ($=$) per line, write coordinates in South African semicolon form $(x\ ;\ y)$, and use a decimal comma ($,$) whenever a decimal appears.

## Key Vocabulary

- **Cartesian Plane:** The flat coordinate grid formed by the horizontal $x$-axis and the vertical $y$-axis intersecting at right angles at the origin $O(0\ ;\ 0)$.
- **Origin ($O$):** The starting reference point $(0\ ;\ 0)$ where the $x$-axis and $y$-axis cross.
- **Ordered Pair / Coordinates $(x\ ;\ y)$:** Two numbers separated by a semicolon that locate a point: the horizontal **$x$-coordinate** comes first and the vertical **$y$-coordinate** comes second.
- **Quadrants (I, II, III, IV):** The four regions formed by the axes, numbered anticlockwise starting from the top-right:
  - Quadrant I: $(+\ ;\ +)$
  - Quadrant II: $(-\ ;\ +)$
  - Quadrant III: $(-\ ;\ -)$
  - Quadrant IV: $(+\ ;\ -)$
- **Domain ($x$-Values):** The set of input values placed in the top row of an input–output table and measured along the horizontal $x$-axis.
- **Range ($y$-Values):** The set of output values placed in the bottom row of an input–output table and measured along the vertical $y$-axis.
- **Point on a Line:** A coordinate pair $(x\ ;\ y)$ lies on a straight line if substituting $x$ and $y$ into the equation makes the left-hand side equal to the right-hand side.
- **Translation:** Sliding a point horizontally (changing $x$: right adds, left subtracts) and vertically (changing $y$: up adds, down subtracts) on the Cartesian plane.

## Core Rules and Step-by-Step Method

1. **Reading and Plotting Coordinates Across All Four Quadrants and Axes:**
   - Always start at the origin $O(0\ ;\ 0)$.
   - Move **horizontally** first (right for positive $x$, left for negative $x$).
   - Move **vertically** second (up for positive $y$, down for negative $y$).
   - **Never swap $(x\ ;\ y)$ into $(y\ ;\ x)$:** a point on the $x$-axis always has $y = 0$, written $(a\ ;\ 0)$, and a point on the $y$-axis always has $x = 0$, written $(0\ ;\ b)$.
2. **Turning an Input–Output Table Into Ordered Pairs:**
   - Each column in a table pairs one domain input $x$ with its matching range output $y$.
   - Substitute $x$ into the linear rule (for example, $y = 2x - 1$) to calculate $y$, keeping strictly one equals sign per line.
   - Write each completed column as a South African ordered pair $(x\ ;\ y)$ ready to plot.
3. **Connecting Plotted Points, Tables, and Equations:**
   - To read a missing $y$-value from a graph for a given $x$, locate $x$ on the horizontal axis, move vertically to the plotted point, and read across to the $y$-axis.
   - When points come from a linear rule $y = mx + c$, they line up along a single straight line.
4. **Checking Points on a Line and Translating Points:**
   - To find a missing coordinate $k$ in $(k\ ;\ y)$ or $(x\ ;\ k)$ on a line $y = mx + c$, substitute the known coordinate into the equation and solve step by step.
   - To translate a point $P(x\ ;\ y)$ horizontally by $a$ units and vertically by $b$ units, add $a$ to $x$ (right $+$, left $-$) and add $b$ to $y$ (up $+$, down $-$).

## Worked Example 1: Reading Coordinates Across Quadrants and Axes

Use the Cartesian plane below to write down the coordinates of points $A$, $B$, and $C$ in South African $(x\ ;\ y)$ form.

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
    }
  ],
  "annotations": [],
  "altText": "Cartesian plane showing points A(-3 ; 2) in Quadrant II, B(0 ; -4) on the y-axis, and C(4 ; 0) on the x-axis."
}
```

**Solution:**

1. **Point $A$ (Quadrant II):** Start at $O(0\ ;\ 0)$, move $3$ units left ($x = -3$) and $2$ units up ($y = 2$):
   $$A(-3\ ;\ 2)$$
2. **Point $B$ (on the $y$-axis):** Move $0$ units horizontally ($x = 0$) and $4$ units down ($y = -4$):
   $$B(0\ ;\ -4)$$
3. **Point $C$ (on the $x$-axis):** Move $4$ units right ($x = 4$) and $0$ units vertically ($y = 0$):
   $$C(4\ ;\ 0)$$

> **Common Mistake to Avoid:** Do not swap the $x$- and $y$-values on the axes! Point $B$ lies on the vertical $y$-axis, so its horizontal $x$-value is $0$: $B(0\ ;\ -4)$, not $(-4\ ;\ 0)$.

## Worked Example 2: From an Input–Output Table to Plotted Ordered Pairs

Complete the missing output value for $x = 2$ in the table for the linear rule $y = 2x - 1$, write the ordered pair $(x\ ;\ y)$, and visualise all four points on the Cartesian plane.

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
      "style": "dashed",
      "colorRole": "muted",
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
  "altText": "Cartesian plane showing plotted table points (-1 ; -3), (0 ; -1), (1 ; 1), and (2 ; 3) lying along y = 2x - 1."
}
```

Notice how all four table columns — $(-1\ ;\ -3)$, $(0\ ;\ -1)$, $(1\ ;\ 1)$, and $(2\ ;\ 3)$ — lie perfectly on the straight line $y = 2x - 1$.

## Worked Example 3: Reading a Missing Table Value From Plotted Points

The Cartesian plane below shows four plotted points $A$, $B$, $C$, and $D$ for the linear pattern $y = -x + 2$. Use the graph to find the missing $y$-value when $x = 2$, and identify which labelled point represents $(2\ ;\ 0)$.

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
      "id": "line_ex3",
      "slope": -1.0,
      "yIntercept": 2.0,
      "points": [
        {
          "x": -3.0,
          "y": 5.0
        },
        {
          "x": 5.0,
          "y": -3.0
        }
      ],
      "label": "y = -x + 2",
      "labelPosition": {
        "x": 244.62,
        "y": 209.95
      },
      "labelHalo": true,
      "style": "solid",
      "colorRole": "primary",
      "arrows": true
    }
  ],
  "points": [
    {
      "id": "q1",
      "x": -2.0,
      "y": 4.0,
      "label": "A(-2 ; 4)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": -15.15,
        "dy": 23.95
      },
      "labelX": 109.45,
      "labelY": 79.35,
      "labelHalo": true
    },
    {
      "id": "q2",
      "x": 0.0,
      "y": 2.0,
      "label": "B(0 ; 2)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 34.75,
        "dy": -9.92
      },
      "labelX": 215.75,
      "labelY": 96.28,
      "labelHalo": true
    },
    {
      "id": "q3",
      "x": 2.0,
      "y": 0.0,
      "label": "C(2 ; 0)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 14.39,
        "dy": -23.95
      },
      "labelX": 251.79,
      "labelY": 133.05,
      "labelHalo": true
    },
    {
      "id": "q4",
      "x": 4.0,
      "y": -2.0,
      "label": "D(4 ; -2)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": -15.15,
        "dy": 23.95
      },
      "labelX": 278.65,
      "labelY": 231.75,
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "Cartesian plane showing four collinear points A(-2 ; 4), B(0 ; 2), C(2 ; 0), and D(4 ; -2) on the line y = -x + 2."
}
```

| $x$ (domain) | $-2$ | $0$ | $2$ | $4$ |
| :--- | :---: | :---: | :---: | :---: |
| $y$ (range) | $4$ | $2$ | ? | $-2$ |

**Solution:**

1. Locate $x = 2$ on the horizontal $x$-axis.
2. The plotted point directly at $x = 2$ lies on the $x$-axis itself, so its vertical coordinate is:
   $$y = 0$$
3. That plotted point is labelled **$C$**, with coordinates $C(2\ ;\ 0)$.

## Worked Example 4: Finding a Missing Coordinate on a Line and Translating a Point

### Part A — Missing Coordinate on a Line

The point $(k\ ;\ 5)$ lies on the straight line $y = 2x - 1$. Calculate the value of $k$.

**Solution:**

1. Substitute $x = k$ and $y = 5$ into $y = 2x - 1$:
   $$5 = 2k - 1$$
2. Add $1$ to both sides:
   $$6 = 2k$$
3. Divide both sides by $2$:
   $$k = 3$$

Check: when $x = 3$, $y = 2(3) - 1 = 5$, so $(3\ ;\ 5)$ lies on the line.

### Part B — Translating a Point on the Cartesian Plane

Point $P(-2\ ;\ 3)$ is translated $4$ units right and $5$ units down to form its image $P'$. Determine the coordinates of $P'$.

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
      "id": "pt_p",
      "x": -2.0,
      "y": 3.0,
      "label": "P(-2 ; 3)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 0.0,
        "dy": -20.92
      },
      "labelX": 124.6,
      "labelY": 59.88,
      "labelHalo": true
    },
    {
      "id": "pt_p_prime",
      "x": 2.0,
      "y": -2.0,
      "label": "P'(2 ; -2)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 0.0,
        "dy": -20.92
      },
      "labelX": 237.4,
      "labelY": 186.88,
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "Cartesian plane showing point P(-2 ; 3) translated 4 units right and 5 units down to image point P'(2 ; -2)."
}
```

**Solution:**

1. Apply the horizontal shift ($4$ units right means $+4$ to $x$):
   $$x' = -2 + 4$$
   $$x' = 2$$
2. Apply the vertical shift ($5$ units down means $-5$ to $y$):
   $$y' = 3 - 5$$
   $$y' = -2$$
3. Write the image coordinates with $x$ first and $y$ second:
   $$P'(2\ ;\ -2)$$

## Watch Out: Common Grade 9 Errors

- **Swapping $(x\ ;\ y)$ into $(y\ ;\ x)$:** Always move **horizontally ($x$, input / domain) first** and **vertically ($y$, output / range) second**. For example, $(-3\ ;\ 2)$ is $3$ units left and $2$ units up, never $2$ units left and $3$ units up.
- **Confusing points on the axes:** Every point on the $x$-axis has $y = 0$, written $(a\ ;\ 0)$. Every point on the $y$-axis has $x = 0$, written $(0\ ;\ b)$.
- **Using an Anglo comma or decimal point:** In South African CAPS notation, separate coordinates with a **semicolon** $(x\ ;\ y)$ and write decimals with a **decimal comma** (for example, $(1{,}5\ ;\ 0)$).
- **Forgetting negative signs when substituting into a table:** Always put negative $x$-values in brackets when substituting into a rule (for example, $y = 2(-3) - 1$).

## Quick Check Before You Practise

- Did you write the **horizontal $x$-value first** and the **vertical $y$-value second**?
- Did you separate $x$ and $y$ with a **semicolon** $(x\ ;\ y)$ instead of a comma?
- Did you use a **decimal comma** (for example, $1{,}5$) for any decimal values?
- Did you write **one equals sign per line** in your paper working?
