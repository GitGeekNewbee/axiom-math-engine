# Translations and Reflections on the Cartesian Plane

## Why This Matters
Architects, game designers, and pattern makers move and mirror shapes on a coordinate grid every day. In Grade 9 CAPS Transformation Geometry, a **rigid transformation** slides or flips a figure across the Cartesian plane without changing its size or shape, so the image is always **congruent** to the pre-image. Always write coordinates in South African semicolon form $(x\ ;\ y)$, label image vertices with primes ($A'$, $B'$, $C'$, or $A''$ after a second step), and keep strictly one equals sign ($=$) per line in your working.

---

## Key Vocabulary

- **Pre-Image (Object)**: The original point or geometric figure before a transformation is applied (for example, $A$ or $\triangle ABC$).
- **Image**: The new point or figure produced after a transformation, labelled with prime notation ($A'$, $B'$, $C'$) after one step and double-prime notation ($A''$, $B''$, $C''$) after two steps.
- **Rigid Transformation (Isometry)**: A transformation (translation, reflection, or rotation) that preserves all side lengths and angle sizes, so the image is congruent to the pre-image.
- **Translation**: Sliding every point of a figure by the same horizontal distance ($a$ units right or left) and the same vertical distance ($b$ units up or down), written as $(x\ ;\ y) \to (x + a\ ;\ y + b)$.
- **Reflection**: Flipping a point or figure across a straight **mirror line** (line of reflection) so that each image point lies at the exact same perpendicular distance on the opposite side of the mirror line.
- **Mirror Line (Line of Reflection)**: The straight line across which a figure is reflected, such as the $x$-axis, the $y$-axis, the diagonal lines $y = x$ and $y = -x$, or a vertical/horizontal line $x = k$ or $y = k$.
- **Glide Reflection**: A two-step combined rigid transformation consisting of a translation followed by a reflection in a mirror line (or a reflection followed by a translation).

---

## Core Rules and Coordinate Summary

| Transformation | Coordinate Rule | Key Geometric Property |
| :--- | :---: | :--- |
| **Translation** ($a$ right/left, $b$ up/down) | $(x\ ;\ y) \to (x + a\ ;\ y + b)$ | Right adds to $x$, left subtracts; up adds to $y$, down subtracts |
| **Reflection in the $x$-axis** | $(x\ ;\ y) \to (x\ ;\ -y)$ | $x$ stays unchanged; $y$ changes sign (equal distance from $x$-axis) |
| **Reflection in the $y$-axis** | $(x\ ;\ y) \to (-x\ ;\ y)$ | $y$ stays unchanged; $x$ changes sign (equal distance from $y$-axis) |
| **Reflection in the line $y = x$** | $(x\ ;\ y) \to (y\ ;\ x)$ | Swap the $x$- and $y$-coordinates without changing signs |
| **Reflection in the line $y = -x$** | $(x\ ;\ y) \to (-y\ ;\ -x)$ | Swap the $x$- and $y$-coordinates and negate both |
| **Reflection in vertical line $x = k$** | $(x\ ;\ y) \to (2k - x\ ;\ y)$ | $y$ stays unchanged; image sits the same horizontal distance across $x = k$ |
| **Reflection in horizontal line $y = k$** | $(x\ ;\ y) \to (x\ ;\ 2k - y)$ | $x$ stays unchanged; image sits the same vertical distance across $y = k$ |

### Step-by-Step Method for Combined Rigid Transformations
1. Apply the **first** transformation to $(x\ ;\ y)$ to obtain the intermediate image $(x'\ ;\ y')$.
2. Apply the **second** transformation to $(x'\ ;\ y')$ — never back to the original $(x\ ;\ y)$ — to obtain the final image $(x''\ ;\ y'')$.
3. Notice that **order matters** whenever a translation and a reflection act along the same axis, so always follow the stated sequence carefully.

---

## Worked Example 1: Translating a Triangle on the Cartesian Plane

Triangle $ABC$ has vertices $A(-3\ ;\ 1)$, $B(-1\ ;\ 1)$, and $C(-2\ ;\ 4)$. Translate $\triangle ABC$ **$5$ units right and $3$ units down** using the rule $(x\ ;\ y) \to (x + 5\ ;\ y - 3)$, and find the image coordinates $A'$, $B'$, and $C'$.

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
      "y": 1.0,
      "label": "A(-3 ; 1)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": -27.57,
        "dy": -18.33
      },
      "labelX": 68.83,
      "labelY": 113.27,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_b",
      "x": -1.0,
      "y": 1.0,
      "label": "B",
      "showCoords": false,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": -13.76,
        "dy": 14.79
      },
      "labelX": 139.04,
      "labelY": 146.39,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_c",
      "x": -2.0,
      "y": 4.0,
      "label": "C",
      "showCoords": false,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 19.46,
        "dy": 0.0
      },
      "labelX": 144.06,
      "labelY": 55.4,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_ap",
      "x": 2.0,
      "y": -2.0,
      "label": "A'(2 ; -2)",
      "showCoords": true,
      "marker": "ring",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 0.0,
        "dy": 20.92
      },
      "labelX": 237.4,
      "labelY": 228.72,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_bp",
      "x": 4.0,
      "y": -2.0,
      "label": "B'",
      "showCoords": false,
      "marker": "ring",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 14.79,
        "dy": -14.79
      },
      "labelX": 308.59,
      "labelY": 193.01,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_cp",
      "x": 3.0,
      "y": 1.0,
      "label": "C'",
      "showCoords": false,
      "marker": "ring",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 14.79,
        "dy": -14.79
      },
      "labelX": 280.39,
      "labelY": 116.81,
      "pinLabel": false,
      "labelHalo": true
    }
  ],
  "polygons": [
    {
      "id": "poly_abc",
      "vertices": [
        {
          "x": -3.0,
          "y": 1.0
        },
        {
          "x": -1.0,
          "y": 1.0
        },
        {
          "x": -2.0,
          "y": 4.0
        }
      ],
      "style": "solid",
      "colorRole": "primary",
      "fillOpacity": 0.14,
      "strokeWidth": 2.0,
      "labelHalo": true
    },
    {
      "id": "poly_abc_img",
      "vertices": [
        {
          "x": 2.0,
          "y": -2.0
        },
        {
          "x": 4.0,
          "y": -2.0
        },
        {
          "x": 3.0,
          "y": 1.0
        }
      ],
      "style": "dashed",
      "colorRole": "secondary",
      "fillOpacity": 0.16,
      "strokeWidth": 2.0,
      "labelHalo": true
    }
  ],
  "vectors": [
    {
      "id": "vec_a",
      "fromPoint": {
        "x": -3.0,
        "y": 1.0
      },
      "toPoint": {
        "x": 2.0,
        "y": -2.0
      },
      "style": "dashed",
      "colorRole": "accent",
      "arrowEnd": true,
      "strokeWidth": 1.5,
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "Triangle ABC translated 5 units right and 3 units down to dashed image triangle A'B'C', with translation vector from A(-3 ; 1) to A'(2 ; -2)."
}
```

**Solution:**
1. Identify the horizontal and vertical shifts: $5$ units right means add $5$ to $x$, and $3$ units down means subtract $3$ from $y$.
2. Apply $(x\ ;\ y) \to (x + 5\ ;\ y - 3)$ to vertex $A(-3\ ;\ 1)$:
   $$x' = -3 + 5$$
   $$x' = 2$$
   $$y' = 1 - 3$$
   $$y' = -2$$
   So $A'(2\ ;\ -2)$.
3. Repeat for vertices $B(-1\ ;\ 1)$ and $C(-2\ ;\ 4)$:
   - $B'(-1 + 5\ ;\ 1 - 3)$ gives $B'(4\ ;\ -2)$.
   - $C'(-2 + 5\ ;\ 4 - 3)$ gives $C'(3\ ;\ 1)$.
4. Check the diagram: the dashed translation arrow moves $A(-3\ ;\ 1)$ to $A'(2\ ;\ -2)$, and $\triangle A'B'C'$ is congruent to $\triangle ABC$.

---

## Worked Example 2: Reflecting a Triangle in the $x$-Axis

Reflect $\triangle PQR$ with vertices $P(1\ ;\ 2)$, $Q(4\ ;\ 1)$, and $R(2\ ;\ 4)$ across the **$x$-axis**, and state the coordinates of $P'$, $Q'$, and $R'$.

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
      "x": 1.0,
      "y": 2.0,
      "label": "P(1 ; 2)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 0.0,
        "dy": 20.92
      },
      "labelX": 209.2,
      "labelY": 127.12,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_q",
      "x": 4.0,
      "y": 1.0,
      "label": "Q",
      "showCoords": false,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 19.46,
        "dy": 0.0
      },
      "labelX": 313.26,
      "labelY": 131.6,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_r",
      "x": 2.0,
      "y": 4.0,
      "label": "R",
      "showCoords": false,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": -19.46,
        "dy": 0.0
      },
      "labelX": 217.94,
      "labelY": 55.4,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_pp",
      "x": 1.0,
      "y": -2.0,
      "label": "P'(1 ; -2)",
      "showCoords": true,
      "marker": "ring",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": -82.45,
        "dy": 0.0
      },
      "labelX": 126.75,
      "labelY": 207.8,
      "pinLabel": false,
      "leaderTo": {
        "x": 202.7,
        "y": 207.8
      },
      "labelHalo": true
    },
    {
      "id": "pt_qp",
      "x": 4.0,
      "y": -1.0,
      "label": "Q'",
      "showCoords": false,
      "marker": "ring",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 14.79,
        "dy": 14.79
      },
      "labelX": 308.59,
      "labelY": 197.19,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_rp",
      "x": 2.0,
      "y": -4.0,
      "label": "R'",
      "showCoords": false,
      "marker": "ring",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 14.79,
        "dy": 14.79
      },
      "labelX": 252.19,
      "labelY": 273.39,
      "pinLabel": false,
      "labelHalo": true
    }
  ],
  "polygons": [
    {
      "id": "poly_pqr",
      "vertices": [
        {
          "x": 1.0,
          "y": 2.0
        },
        {
          "x": 4.0,
          "y": 1.0
        },
        {
          "x": 2.0,
          "y": 4.0
        }
      ],
      "style": "solid",
      "colorRole": "primary",
      "fillOpacity": 0.14,
      "strokeWidth": 2.0,
      "labelHalo": true
    },
    {
      "id": "poly_pqr_img",
      "vertices": [
        {
          "x": 1.0,
          "y": -2.0
        },
        {
          "x": 4.0,
          "y": -1.0
        },
        {
          "x": 2.0,
          "y": -4.0
        }
      ],
      "style": "dashed",
      "colorRole": "secondary",
      "fillOpacity": 0.16,
      "strokeWidth": 2.0,
      "labelHalo": true
    }
  ],
  "vectors": [],
  "annotations": [],
  "altText": "Triangle PQR reflected across the horizontal x-axis to form dashed image triangle P'Q'R', showing P(1 ; 2) mapped to P'(1 ; -2)."
}
```

**Solution:**
1. Recall the rule for reflection in the horizontal $x$-axis: the $x$-coordinate stays the same and the $y$-coordinate changes sign, $(x\ ;\ y) \to (x\ ;\ -y)$.
2. Apply the rule to vertex $P(1\ ;\ 2)$:
   $$x' = 1$$
   $$y' = -2$$
   So $P'(1\ ;\ -2)$.
3. Apply the same rule to $Q(4\ ;\ 1)$ and $R(2\ ;\ 4)$:
   - $Q'(4\ ;\ -1)$
   - $R'(2\ ;\ -4)$
4. Check the equal-distance property: $P(1\ ;\ 2)$ lies $2$ units above the $x$-axis, and $P'(1\ ;\ -2)$ lies $2$ units below the $x$-axis.

---

## Worked Example 3: Reflecting in the Diagonal Line $y = x$ and Horizontal Line $y = 2$

**(a)** Reflect $\triangle KLM$ with $K(1\ ;\ 4)$, $L(3\ ;\ 4)$, and $M(1\ ;\ 2)$ in the dashed diagonal mirror line $y = x$.
**(b)** Reflect the separate point $T(2\ ;\ 5)$ in the horizontal mirror line $y = 2$.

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
      "id": "mirror_yx",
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
        "x": 120.48,
        "y": 245.12
      },
      "labelHalo": true,
      "style": "dashed",
      "colorRole": "accent",
      "arrows": true
    }
  ],
  "points": [
    {
      "id": "pt_k",
      "x": 1.0,
      "y": 4.0,
      "label": "K(1 ; 4)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 12.25,
        "dy": -19.33
      },
      "labelX": 221.45,
      "labelY": 36.07,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_l",
      "x": 3.0,
      "y": 4.0,
      "label": "L",
      "showCoords": false,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 17.98,
        "dy": -8.01
      },
      "labelX": 283.58,
      "labelY": 47.39,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_m",
      "x": 1.0,
      "y": 2.0,
      "label": "M",
      "showCoords": false,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": -20.15,
        "dy": 0.0
      },
      "labelX": 189.05,
      "labelY": 106.2,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_kp",
      "x": 4.0,
      "y": 1.0,
      "label": "K'(4 ; 1)",
      "showCoords": true,
      "marker": "ring",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 30.74,
        "dy": -21.87
      },
      "labelX": 324.54,
      "labelY": 109.73,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_lp",
      "x": 4.0,
      "y": 3.0,
      "label": "L'",
      "showCoords": false,
      "marker": "ring",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 14.79,
        "dy": -14.79
      },
      "labelX": 308.59,
      "labelY": 66.01,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_mp",
      "x": 2.0,
      "y": 1.0,
      "label": "M'",
      "showCoords": false,
      "marker": "ring",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 15.28,
        "dy": 14.79
      },
      "labelX": 252.68,
      "labelY": 146.39,
      "pinLabel": false,
      "labelHalo": true
    }
  ],
  "polygons": [
    {
      "id": "poly_klm",
      "vertices": [
        {
          "x": 1.0,
          "y": 4.0
        },
        {
          "x": 3.0,
          "y": 4.0
        },
        {
          "x": 1.0,
          "y": 2.0
        }
      ],
      "style": "solid",
      "colorRole": "primary",
      "fillOpacity": 0.14,
      "strokeWidth": 2.0,
      "labelHalo": true
    },
    {
      "id": "poly_klm_img",
      "vertices": [
        {
          "x": 4.0,
          "y": 1.0
        },
        {
          "x": 4.0,
          "y": 3.0
        },
        {
          "x": 2.0,
          "y": 1.0
        }
      ],
      "style": "dashed",
      "colorRole": "secondary",
      "fillOpacity": 0.16,
      "strokeWidth": 2.0,
      "labelHalo": true
    }
  ],
  "vectors": [],
  "annotations": [],
  "altText": "Triangle KLM reflected in the dashed diagonal line y = x to form dashed image triangle K'L'M', with K(1 ; 4) mapping to K'(4 ; 1)."
}
```

**Solution:**
1. **(a)** Reflection in $y = x$ swaps the two coordinates: $(x\ ;\ y) \to (y\ ;\ x)$.
   - $K(1\ ;\ 4) \to K'(4\ ;\ 1)$
   - $L(3\ ;\ 4) \to L'(4\ ;\ 3)$
   - $M(1\ ;\ 2) \to M'(2\ ;\ 1)$
2. **(b)** For point $T(2\ ;\ 5)$ reflected in the horizontal line $y = 2$:
   - The $x$-coordinate stays unchanged: $x' = 2$.
   - Count the vertical distance from $y = 5$ to the mirror line $y = 2$:
     $$d = 5 - 2$$
     $$d = 3$$
   - Step $3$ units on the opposite side (below $y = 2$):
     $$y' = 2 - 3$$
     $$y' = -1$$
   - Therefore $T'(2\ ;\ -1)$.

---

## Worked Example 4: Combined Rigid Transformations (Glide Reflection)

Point $S(-4\ ;\ 3)$ is translated **$6$ units right** to form $S'$, and then $S'$ is **reflected in the $x$-axis** to form $S''$. Find the coordinates of $S''$ and write the single combined mapping rule.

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
      "id": "pt_s",
      "x": -4.0,
      "y": 3.0,
      "label": "S(-4 ; 3)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 13.24,
        "dy": -19.33
      },
      "labelX": 81.44,
      "labelY": 61.47,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_sp",
      "x": 2.0,
      "y": 3.0,
      "label": "S'(2 ; 3)",
      "showCoords": true,
      "marker": "hollow",
      "colorRole": "accent",
      "labelOffset": {
        "dx": 0.0,
        "dy": -20.92
      },
      "labelX": 237.4,
      "labelY": 59.88,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_spp",
      "x": 2.0,
      "y": -3.0,
      "label": "S''(2 ; -3)",
      "showCoords": true,
      "marker": "ring",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 0.0,
        "dy": 20.92
      },
      "labelX": 237.4,
      "labelY": 254.12,
      "pinLabel": false,
      "labelHalo": true
    }
  ],
  "polygons": [],
  "vectors": [
    {
      "id": "vec_step1",
      "fromPoint": {
        "x": -4.0,
        "y": 3.0
      },
      "toPoint": {
        "x": 2.0,
        "y": 3.0
      },
      "style": "dashed",
      "colorRole": "accent",
      "arrowEnd": true,
      "strokeWidth": 1.5,
      "labelHalo": true
    },
    {
      "id": "vec_step2",
      "fromPoint": {
        "x": 2.0,
        "y": 3.0
      },
      "toPoint": {
        "x": 2.0,
        "y": -3.0
      },
      "style": "dashed",
      "colorRole": "muted",
      "arrowEnd": true,
      "strokeWidth": 1.5,
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "Two-step glide reflection mapping S(-4 ; 3) right 6 units to S'(2 ; 3), then reflecting across the x-axis to S''(2 ; -3)."
}
```

**Solution:**
1. **First step (translate $6$ units right):** Add $6$ to $x$ while keeping $y$ unchanged:
   $$x' = -4 + 6$$
   $$x' = 2$$
   $$y' = 3$$
   So the intermediate image is $S'(2\ ;\ 3)$.
2. **Second step (reflect $S'$ in the $x$-axis):** Keep $x'$ unchanged and negate $y'$:
   $$x'' = 2$$
   $$y'' = -3$$
   So the final image is $S''(2\ ;\ -3)$.
3. **Combined coordinate rule:** Track a general point $(x\ ;\ y) \to (x + 6\ ;\ y) \to (x + 6\ ;\ -y)$:
   $$(x\ ;\ y) \to (x + 6\ ;\ -y)$$

---

## Watch Out: Common Mistakes

### Trap 1: Adding or Subtracting in the Wrong Direction During a Translation
Moving **left** subtracts from $x$ and moving **down** subtracts from $y$. Always double-check negative starting coordinates carefully.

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
    "yMin": -6.0,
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
    "xTickStep": 2.0,
    "yTickStep": 2.0
  },
  "lines": [],
  "points": [
    {
      "id": "pt_d",
      "x": -2.0,
      "y": 3.0,
      "label": "D(-2 ; 3)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": -13.24,
        "dy": -19.33
      },
      "labelX": 120.76,
      "labelY": 74.17,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_dp",
      "x": -6.0,
      "y": 1.0,
      "label": "D'(-6 ; 1)",
      "showCoords": true,
      "marker": "ring",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 0.0,
        "dy": -20.92
      },
      "labelX": 40.0,
      "labelY": 114.91,
      "pinLabel": false,
      "labelHalo": true
    }
  ],
  "polygons": [],
  "vectors": [
    {
      "id": "vec_d",
      "fromPoint": {
        "x": -2.0,
        "y": 3.0
      },
      "toPoint": {
        "x": -6.0,
        "y": 1.0
      },
      "style": "dashed",
      "colorRole": "accent",
      "arrowEnd": true,
      "strokeWidth": 1.6,
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "Translation of D(-2 ; 3) by 4 units left and 2 units down to D'(-6 ; 1), illustrating subtracting for left and down."
}
```

- **Wrong**: Translating $D(-2\ ;\ 3)$ by $4$ units left and $2$ units down and adding to get $(2\ ;\ 5)$.
- **Correct**: Subtract $4$ from $x$ and subtract $2$ from $y$: $D'(-2 - 4\ ;\ 3 - 2)$ gives $D'(-6\ ;\ 1)$.

### Trap 2: Negating the Wrong Coordinate When Reflecting in an Axis
A reflection across the **$y$-axis** flips a point horizontally (left $\leftrightarrow$ right), so the **$x$-coordinate** changes sign while $y$ stays fixed.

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
      "id": "pt_e",
      "x": 3.0,
      "y": -2.0,
      "label": "E(3 ; -2)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 0.0,
        "dy": -20.92
      },
      "labelX": 265.6,
      "labelY": 186.88,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_ep",
      "x": -3.0,
      "y": -2.0,
      "label": "E'(-3 ; -2)",
      "showCoords": true,
      "marker": "ring",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 0.0,
        "dy": -20.92
      },
      "labelX": 96.4,
      "labelY": 186.88,
      "pinLabel": false,
      "labelHalo": true
    }
  ],
  "polygons": [],
  "vectors": [
    {
      "id": "vec_e",
      "fromPoint": {
        "x": 3.0,
        "y": -2.0
      },
      "toPoint": {
        "x": -3.0,
        "y": -2.0
      },
      "style": "dashed",
      "colorRole": "accent",
      "arrowEnd": true,
      "strokeWidth": 1.5,
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "Reflection of E(3 ; -2) in the y-axis to E'(-3 ; -2), showing only the x-coordinate changes sign."
}
```

- **Wrong**: Reflecting $E(3\ ;\ -2)$ in the $y$-axis and negating $y$ to get $(3\ ;\ 2)$.
- **Correct**: Flip $x$ and keep $y$ unchanged: $E'(-3\ ;\ -2)$.

### Trap 3: Forgetting to Negate Both Coordinates When Reflecting in $y = -x$
Reflecting in $y = x$ swaps coordinates to $(y\ ;\ x)$, whereas reflecting in $y = -x$ **both swaps and negates** both coordinates to $(-y\ ;\ -x)$.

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
      "id": "mirror_neg_yx",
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
      "style": "dashed",
      "colorRole": "accent",
      "arrows": true
    }
  ],
  "points": [
    {
      "id": "pt_n",
      "x": 1.0,
      "y": 3.0,
      "label": "N(1 ; 3)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 0.0,
        "dy": -20.92
      },
      "labelX": 209.2,
      "labelY": 59.88,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_np",
      "x": -3.0,
      "y": -1.0,
      "label": "N'(-3 ; -1)",
      "showCoords": true,
      "marker": "ring",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 0.0,
        "dy": 20.92
      },
      "labelX": 96.4,
      "labelY": 203.32,
      "pinLabel": false,
      "labelHalo": true
    }
  ],
  "polygons": [],
  "vectors": [
    {
      "id": "vec_n",
      "fromPoint": {
        "x": 1.0,
        "y": 3.0
      },
      "toPoint": {
        "x": -3.0,
        "y": -1.0
      },
      "style": "dashed",
      "colorRole": "muted",
      "arrowEnd": true,
      "strokeWidth": 1.4,
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "Reflection of N(1 ; 3) in the dashed line y = -x to N'(-3 ; -1), both swapping and negating the coordinates."
}
```

- **Wrong**: Reflecting $N(1\ ;\ 3)$ in $y = -x$ and writing $(3\ ;\ 1)$ or $(-1\ ;\ -3)$.
- **Correct**: Swap and negate both values: $N'(-3\ ;\ -1)$.

---

## Quick Check Before You Practise

- Did you write every coordinate pair in South African semicolon form $(x\ ;\ y)$?
- Did you check which coordinate changes sign across the $x$-axis versus the $y$-axis?
- For combined transformations, did you apply Step 2 to the intermediate image $P'$ rather than the original point $P$?
- Did you write strictly one equals sign ($=$) per line in your working?
