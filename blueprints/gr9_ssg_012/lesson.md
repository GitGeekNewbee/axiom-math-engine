# Rotations About the Origin and Identifying Transformation Rules

## Why This Matters
Rotating a point or polygon around the origin $O(0\ ;\ 0)$ is a core Grade 9 CAPS Transformation Geometry skill used in engineering, computer graphics, and navigation. Because rotations are **rigid transformations**, distances from the origin and all angles inside the shape remain completely unchanged. Always track which **quadrant** a point lands in, write coordinates in South African semicolon form $(x\ ;\ y)$, and use strictly one equals sign ($=$) per line in your working.

---

## Key Vocabulary

- **Rotation**: Turning a point or figure through a specified angle (such as $90^\circ$, $180^\circ$, $270^\circ$, or $360^\circ$) about a fixed **centre of rotation** in a given direction.
- **Centre of Rotation**: The fixed point around which a figure turns. In Grade 9 CAPS, rotations take place about the **origin** $O(0\ ;\ 0)$, marked with a cross on the Cartesian plane.
- **Clockwise Rotation**: Turning in the same direction as the hands of a clock (for example, from Quadrant I into Quadrant IV for a $90^\circ$ turn).
- **Anti-Clockwise Rotation**: Turning in the opposite direction to the hands of a clock (for example, from Quadrant I into Quadrant II for a $90^\circ$ turn).
- **Equivalent Rotations**: Two rotations about the origin that produce the exact same final image — for example, $270^\circ$ anti-clockwise equals $90^\circ$ clockwise, and $270^\circ$ clockwise equals $90^\circ$ anti-clockwise.
- **Coordinate Mapping Rule**: A general algebraic formula written as $(x\ ;\ y) \to (x'\ ;\ y')$ that describes how any point $(x\ ;\ y)$ transforms under a specific rigid transformation.
- **Inverse Transformation**: The reverse transformation that maps an image $P'(x'\ ;\ y')$ back to its original pre-image $P(x\ ;\ y)$.

---

## Core Rotation Rules About the Origin $O(0\ ;\ 0)$

| Rotation About the Origin | Equivalent Rotation | Coordinate Mapping Rule | Quadrant I $(+\ ;\ +)$ Maps To |
| :--- | :--- | :---: | :--- |
| **$90^\circ$ clockwise** | $270^\circ$ anti-clockwise | $(x\ ;\ y) \to (y\ ;\ -x)$ | Quadrant IV $(+\ ;\ -)$ |
| **$90^\circ$ anti-clockwise** | $270^\circ$ clockwise | $(x\ ;\ y) \to (-y\ ;\ x)$ | Quadrant II $(-\ ;\ +)$ |
| **$180^\circ$** (either direction) | $180^\circ$ clockwise or anti-clockwise | $(x\ ;\ y) \to (-x\ ;\ -y)$ | Quadrant III $(-\ ;\ -)$ |
| **$360^\circ$** (full turn) | Identity (no net change) | $(x\ ;\ y) \to (x\ ;\ y)$ | Quadrant I $(+\ ;\ +)$ |

### How to Identify a Single Rigid Transformation Without Guessing
1. **Check for a translation first:** Does every vertex shift by the exact same $(+a\ ;\ +b)$? If different vertices have different displacements, it is **not** a translation.
2. **Check if the coordinates stayed in order or swapped:**
   - Same order $(x\ ;\ y)$ with one sign flipped: reflection in the $x$-axis gives $(x\ ;\ -y)$; reflection in the $y$-axis gives $(-x\ ;\ y)$.
   - Same order $(x\ ;\ y)$ with **both** signs flipped: $180^\circ$ rotation about the origin gives $(-x\ ;\ -y)$.
   - Swapped order $(y\ ;\ x)$ with no sign change: reflection in $y = x$.
   - Swapped order $(-y\ ;\ -x)$ with both signs negated: reflection in $y = -x$.
   - Swapped order with **one** sign negated: $90^\circ$ clockwise gives $(y\ ;\ -x)$; $90^\circ$ anti-clockwise gives $(-y\ ;\ x)$.
3. **Working backwards from image $P'$ to pre-image $P$:** Reverse the transformation direction!
   - Inverse of $90^\circ$ clockwise is **$90^\circ$ anti-clockwise**.
   - Inverse of $90^\circ$ anti-clockwise is **$90^\circ$ clockwise**.
   - Reflections and $180^\circ$ rotations are **self-inverse** (applying the same rule again returns to $P$).
   - Inverse of translating by $(+a\ ;\ +b)$ is translating by $(-a\ ;\ -b)$.

---

## Worked Example 1: Rotating a Triangle $90^\circ$ Clockwise About the Origin

Rotate $\triangle ABC$ with vertices $A(1\ ;\ 4)$, $B(4\ ;\ 2)$, and $C(2\ ;\ 1)$ through **$90^\circ$ clockwise** about the origin $O(0\ ;\ 0)$. Also state the image of $P(3\ ;\ 1)$ under a **$90^\circ$ anti-clockwise** rotation about the origin.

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
      "id": "centre_o",
      "x": 0.0,
      "y": 0.0,
      "showCoords": false,
      "marker": "cross",
      "colorRole": "accent",
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_a",
      "x": 1.0,
      "y": 4.0,
      "label": "A(1 ; 4)",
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
      "id": "pt_b",
      "x": 4.0,
      "y": 2.0,
      "label": "B",
      "showCoords": false,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 19.46,
        "dy": 0.0
      },
      "labelX": 313.26,
      "labelY": 106.2,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_c",
      "x": 2.0,
      "y": 1.0,
      "label": "C",
      "showCoords": false,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": -19.46,
        "dy": 0.0
      },
      "labelX": 217.94,
      "labelY": 131.6,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_ap",
      "x": 4.0,
      "y": -1.0,
      "label": "A'(4 ; -1)",
      "showCoords": true,
      "marker": "ring",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 28.6,
        "dy": 18.33
      },
      "labelX": 322.4,
      "labelY": 200.73,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_bp",
      "x": 2.0,
      "y": -4.0,
      "label": "B'",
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
    },
    {
      "id": "pt_cp",
      "x": 1.0,
      "y": -2.0,
      "label": "C'",
      "showCoords": false,
      "marker": "ring",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 0.0,
        "dy": -20.92
      },
      "labelX": 209.2,
      "labelY": 186.88,
      "pinLabel": false,
      "labelHalo": true
    }
  ],
  "polygons": [
    {
      "id": "poly_abc",
      "vertices": [
        {
          "x": 1.0,
          "y": 4.0
        },
        {
          "x": 4.0,
          "y": 2.0
        },
        {
          "x": 2.0,
          "y": 1.0
        }
      ],
      "style": "solid",
      "colorRole": "primary",
      "fillOpacity": 0.14,
      "strokeWidth": 2.0,
      "labelHalo": true
    },
    {
      "id": "poly_abc_rot",
      "vertices": [
        {
          "x": 4.0,
          "y": -1.0
        },
        {
          "x": 2.0,
          "y": -4.0
        },
        {
          "x": 1.0,
          "y": -2.0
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
      "id": "ray_oa",
      "fromPoint": {
        "x": 0.0,
        "y": 0.0
      },
      "toPoint": {
        "x": 1.0,
        "y": 4.0
      },
      "style": "dashed",
      "colorRole": "muted",
      "arrowEnd": false,
      "labelHalo": true
    },
    {
      "id": "ray_oap",
      "fromPoint": {
        "x": 0.0,
        "y": 0.0
      },
      "toPoint": {
        "x": 4.0,
        "y": -1.0
      },
      "style": "dashed",
      "colorRole": "muted",
      "arrowEnd": false,
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "Triangle ABC rotated 90 degrees clockwise about the origin O(0 ; 0) to dashed image triangle A'B'C', with A(1 ; 4) mapping to A'(4 ; -1)."
}
```

**Solution:**
1. Use the $90^\circ$ clockwise rule $(x\ ;\ y) \to (y\ ;\ -x)$ on each vertex of $\triangle ABC$:
   - For $A(1\ ;\ 4)$:
     $$x' = 4$$
     $$y' = -1$$
     So $A'(4\ ;\ -1)$.
   - For $B(4\ ;\ 2)$: $B'(2\ ;\ -4)$.
   - For $C(2\ ;\ 1)$: $C'(1\ ;\ -2)$.
2. Quadrant check: $\triangle ABC$ started in Quadrant I $(+\ ;\ +)$ and turned one quarter-turn clockwise into Quadrant IV $(+\ ;\ -)$.
3. For $P(3\ ;\ 1)$ rotated $90^\circ$ anti-clockwise, apply $(x\ ;\ y) \to (-y\ ;\ x)$:
   $$x' = -1$$
   $$y' = 3$$
   So $P'(-1\ ;\ 3)$ in Quadrant II.

---

## Worked Example 2: $180^\circ$ and $270^\circ$ Rotations About the Origin

**(a)** Rotate $\triangle PQR$ with $P(-4\ ;\ 1)$, $Q(-1\ ;\ 3)$, and $R(-2\ ;\ 1)$ through **$180^\circ$** about the origin $O(0\ ;\ 0)$.
**(b)** Rotate $K(-3\ ;\ 2)$ through **$270^\circ$ anti-clockwise** about the origin.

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
      "id": "centre_o",
      "x": 0.0,
      "y": 0.0,
      "showCoords": false,
      "marker": "cross",
      "colorRole": "accent",
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_p",
      "x": -4.0,
      "y": 1.0,
      "label": "P(-4 ; 1)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": -13.01,
        "dy": -19.33
      },
      "labelX": 55.19,
      "labelY": 112.27,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_q",
      "x": -1.0,
      "y": 3.0,
      "label": "Q",
      "showCoords": false,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": -17.98,
        "dy": -8.01
      },
      "labelX": 134.82,
      "labelY": 72.79,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_r",
      "x": -2.0,
      "y": 1.0,
      "label": "R",
      "showCoords": false,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 19.46,
        "dy": 0.0
      },
      "labelX": 144.06,
      "labelY": 131.6,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_pp",
      "x": 4.0,
      "y": -1.0,
      "label": "P'(4 ; -1)",
      "showCoords": true,
      "marker": "ring",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 15.48,
        "dy": 23.95
      },
      "labelX": 309.28,
      "labelY": 206.35,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_qp",
      "x": 1.0,
      "y": -3.0,
      "label": "Q'",
      "showCoords": false,
      "marker": "ring",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 8.01,
        "dy": 19.33
      },
      "labelX": 217.21,
      "labelY": 252.53,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_rp",
      "x": 2.0,
      "y": -1.0,
      "label": "R'",
      "showCoords": false,
      "marker": "ring",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": -19.33,
        "dy": 8.01
      },
      "labelX": 218.07,
      "labelY": 190.41,
      "pinLabel": false,
      "labelHalo": true
    }
  ],
  "polygons": [
    {
      "id": "poly_pqr",
      "vertices": [
        {
          "x": -4.0,
          "y": 1.0
        },
        {
          "x": -1.0,
          "y": 3.0
        },
        {
          "x": -2.0,
          "y": 1.0
        }
      ],
      "style": "solid",
      "colorRole": "primary",
      "fillOpacity": 0.14,
      "strokeWidth": 2.0,
      "labelHalo": true
    },
    {
      "id": "poly_pqr_rot",
      "vertices": [
        {
          "x": 4.0,
          "y": -1.0
        },
        {
          "x": 1.0,
          "y": -3.0
        },
        {
          "x": 2.0,
          "y": -1.0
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
      "id": "ray_p",
      "fromPoint": {
        "x": -4.0,
        "y": 1.0
      },
      "toPoint": {
        "x": 4.0,
        "y": -1.0
      },
      "style": "dashed",
      "colorRole": "muted",
      "arrowEnd": false,
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "Triangle PQR rotated 180 degrees about the origin O(0 ; 0) to dashed image triangle P'Q'R', with P(-4 ; 1) mapping to P'(4 ; -1)."
}
```

**Solution:**
1. **(a)** Apply the $180^\circ$ rule $(x\ ;\ y) \to (-x\ ;\ -y)$ (negate both coordinates):
   - $P(-4\ ;\ 1) \to P'(4\ ;\ -1)$
   - $Q(-1\ ;\ 3) \to Q'(1\ ;\ -3)$
   - $R(-2\ ;\ 1) \to R'(2\ ;\ -1)$
   Notice $\triangle PQR$ moved diagonally across the origin from Quadrant II into Quadrant IV.
2. **(b)** Recognise the equivalence: **$270^\circ$ anti-clockwise is identical to $90^\circ$ clockwise**, so $(x\ ;\ y) \to (y\ ;\ -x)$.
   - Substitute $K(-3\ ;\ 2)$:
     $$x' = 2$$
     $$y' = -(-3)$$
     $$y' = 3$$
   - Therefore $K'(2\ ;\ 3)$.

---

## Worked Example 3: Identifying a Single Rigid Transformation From a Diagram

Examine $\triangle KLM$ with $K(1\ ;\ 3)$, $L(4\ ;\ 3)$, $M(1\ ;\ 5)$ and its dashed image $\triangle K'L'M'$ with $K'(-3\ ;\ 1)$, $L'(-3\ ;\ 4)$, $M'(-5\ ;\ 1)$. Identify the single rigid transformation mapping $\triangle KLM$ onto $\triangle K'L'M'$.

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
      "id": "centre_o",
      "x": 0.0,
      "y": 0.0,
      "showCoords": false,
      "marker": "cross",
      "colorRole": "accent",
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_k",
      "x": 1.0,
      "y": 3.0,
      "label": "K(1 ; 3)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 12.25,
        "dy": 19.33
      },
      "labelX": 216.75,
      "labelY": 112.83,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_l",
      "x": 4.0,
      "y": 3.0,
      "label": "L",
      "showCoords": false,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 19.46,
        "dy": 0.0
      },
      "labelX": 294.46,
      "labelY": 93.5,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_m",
      "x": 1.0,
      "y": 5.0,
      "label": "M",
      "showCoords": false,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 18.62,
        "dy": -8.01
      },
      "labelX": 223.12,
      "labelY": 43.16,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_kp",
      "x": -3.0,
      "y": 1.0,
      "label": "K'(-3 ; 1)",
      "showCoords": true,
      "marker": "ring",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 0.0,
        "dy": 55.93
      },
      "labelX": 110.5,
      "labelY": 191.76,
      "pinLabel": false,
      "leaderTo": {
        "x": 110.5,
        "y": 142.33
      },
      "labelHalo": true
    },
    {
      "id": "pt_lp",
      "x": -3.0,
      "y": 4.0,
      "label": "L'",
      "showCoords": false,
      "marker": "ring",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 19.33,
        "dy": -8.0
      },
      "labelX": 129.83,
      "labelY": 64.33,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_mp",
      "x": -5.0,
      "y": 1.0,
      "label": "M'",
      "showCoords": false,
      "marker": "ring",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": -8.27,
        "dy": -19.33
      },
      "labelX": 55.23,
      "labelY": 116.5,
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
          "y": 3.0
        },
        {
          "x": 4.0,
          "y": 3.0
        },
        {
          "x": 1.0,
          "y": 5.0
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
          "x": -3.0,
          "y": 1.0
        },
        {
          "x": -3.0,
          "y": 4.0
        },
        {
          "x": -5.0,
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
  "altText": "Triangle KLM in Quadrant I rotated 90 degrees anti-clockwise about the origin to dashed image triangle K'L'M' in Quadrant II."
}
```

**Solution:**
1. Compare $K(1\ ;\ 3) \to K'(-3\ ;\ 1)$: the $x$- and $y$-values swapped positions, and the new first coordinate is negated ($-3 = -y$), while the new second coordinate equals $x$ ($1 = x$).
2. Verify the same rule $(x\ ;\ y) \to (-y\ ;\ x)$ on the other vertices:
   - $L(4\ ;\ 3) \to (-3\ ;\ 4)$, which matches $L'$.
   - $M(1\ ;\ 5) \to (-5\ ;\ 1)$, which matches $M'$.
3. Quadrant check: Quadrant I moved one quarter-turn anti-clockwise into Quadrant II. Therefore the transformation is a **$90^\circ$ anti-clockwise rotation about the origin**.

---

## Worked Example 4: Writing a Symbolic Mapping Rule and Working Backwards to Pre-Image

**(a)** Write the exact coordinate mapping rule for translating any point **$4$ units left and $5$ units up**.
**(b)** Image point $T'(5\ ;\ -2)$ was formed by rotating pre-image $T(x\ ;\ y)$ through **$90^\circ$ clockwise** about the origin $O(0\ ;\ 0)$. Determine the original coordinates of $T$.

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
      "id": "centre_o",
      "x": 0.0,
      "y": 0.0,
      "showCoords": false,
      "marker": "cross",
      "colorRole": "accent",
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_t",
      "x": 2.0,
      "y": 5.0,
      "label": "T(2 ; 5)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 0.0,
        "dy": 20.92
      },
      "labelX": 228.0,
      "labelY": 72.09,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_tp",
      "x": 5.0,
      "y": -2.0,
      "label": "T'(5 ; -2)",
      "showCoords": true,
      "marker": "ring",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": -13.8,
        "dy": 19.33
      },
      "labelX": 284.7,
      "labelY": 218.66,
      "pinLabel": false,
      "labelHalo": true
    }
  ],
  "polygons": [],
  "vectors": [
    {
      "id": "ray_ot",
      "fromPoint": {
        "x": 0.0,
        "y": 0.0
      },
      "toPoint": {
        "x": 2.0,
        "y": 5.0
      },
      "style": "dashed",
      "colorRole": "muted",
      "arrowEnd": false,
      "labelHalo": true
    },
    {
      "id": "ray_otp",
      "fromPoint": {
        "x": 0.0,
        "y": 0.0
      },
      "toPoint": {
        "x": 5.0,
        "y": -2.0
      },
      "style": "dashed",
      "colorRole": "muted",
      "arrowEnd": false,
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "Pre-image T(2 ; 5) and its 90-degree clockwise rotated image T'(5 ; -2) about the origin O(0 ; 0)."
}
```

**Solution:**
1. **(a)** Moving $4$ units left subtracts $4$ from $x$ and moving $5$ units up adds $5$ to $y$:
   $$(x\ ;\ y) \to (x - 4\ ;\ y + 5)$$
2. **(b)** Reverse the $90^\circ$ clockwise rotation by applying its inverse, a **$90^\circ$ anti-clockwise** rotation $(x'\ ;\ y') \to (-y'\ ;\ x')$:
   $$x = -(-2)$$
   $$x = 2$$
   $$y = 5$$
   So the original pre-image is $T(2\ ;\ 5)$.
3. **Forward check:** Applying $90^\circ$ clockwise $(x\ ;\ y) \to (y\ ;\ -x)$ to $T(2\ ;\ 5)$ gives $(5\ ;\ -2) = T'$. Confirmed!

---

## Watch Out: Common Mistakes

### Trap 1: Mixing Up $90^\circ$ Clockwise and $90^\circ$ Anti-Clockwise
Both $90^\circ$ rules swap $x$ and $y$ and negate one coordinate — always check which **quadrant** the turn lands in to pick the right sign!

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
      "id": "centre_o",
      "x": 0.0,
      "y": 0.0,
      "showCoords": false,
      "marker": "cross",
      "colorRole": "accent",
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_a",
      "x": 2.0,
      "y": 5.0,
      "label": "A(2 ; 5)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 0.0,
        "dy": 20.92
      },
      "labelX": 228.0,
      "labelY": 72.09,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_cw",
      "x": 5.0,
      "y": -2.0,
      "label": "A'(5 ; -2)",
      "showCoords": true,
      "marker": "ring",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": -13.8,
        "dy": 19.33
      },
      "labelX": 284.7,
      "labelY": 218.66,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_acw",
      "x": -5.0,
      "y": 2.0,
      "label": "(-5 ; 2)",
      "showCoords": true,
      "marker": "hollow",
      "colorRole": "accent",
      "labelOffset": {
        "dx": 12.15,
        "dy": -19.33
      },
      "labelX": 75.65,
      "labelY": 95.34,
      "pinLabel": false,
      "labelHalo": true
    }
  ],
  "polygons": [],
  "vectors": [
    {
      "id": "ray_oa",
      "fromPoint": {
        "x": 0.0,
        "y": 0.0
      },
      "toPoint": {
        "x": 2.0,
        "y": 5.0
      },
      "style": "dashed",
      "colorRole": "muted",
      "arrowEnd": false,
      "labelHalo": true
    },
    {
      "id": "ray_cw",
      "fromPoint": {
        "x": 0.0,
        "y": 0.0
      },
      "toPoint": {
        "x": 5.0,
        "y": -2.0
      },
      "style": "dashed",
      "colorRole": "secondary",
      "arrowEnd": false,
      "labelHalo": true
    },
    {
      "id": "ray_acw",
      "fromPoint": {
        "x": 0.0,
        "y": 0.0
      },
      "toPoint": {
        "x": -5.0,
        "y": 2.0
      },
      "style": "dashed",
      "colorRole": "accent",
      "arrowEnd": false,
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "Comparison of rotating A(2 ; 5) by 90 degrees clockwise to A'(5 ; -2) in Quadrant IV versus 90 degrees anti-clockwise to (-5 ; 2) in Quadrant II."
}
```

- **Wrong**: Rotating $A(2\ ;\ 5)$ by $90^\circ$ clockwise and writing $(-5\ ;\ 2)$ (that lands in Quadrant II, which is anti-clockwise!).
- **Correct**: A $90^\circ$ clockwise turn from Quadrant I lands in Quadrant IV $(+\ ;\ -)$, giving $A'(5\ ;\ -2)$.

### Trap 2: Confusing a $180^\circ$ Rotation With a Reflection in the $x$-Axis
A $180^\circ$ rotation negates **both** coordinates $(x\ ;\ y) \to (-x\ ;\ -y)$ and moves diagonally across the origin, whereas reflecting in the $x$-axis only negates $y$.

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
      "id": "centre_o",
      "x": 0.0,
      "y": 0.0,
      "showCoords": false,
      "marker": "cross",
      "colorRole": "accent",
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_b",
      "x": 3.0,
      "y": 2.0,
      "label": "B(3 ; 2)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 0.0,
        "dy": -20.92
      },
      "labelX": 265.6,
      "labelY": 85.28,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_b180",
      "x": -3.0,
      "y": -2.0,
      "label": "B'(-3 ; -2)",
      "showCoords": true,
      "marker": "ring",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 0.0,
        "dy": 20.92
      },
      "labelX": 96.4,
      "labelY": 228.72,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_bx",
      "x": 3.0,
      "y": -2.0,
      "label": "(3 ; -2)",
      "showCoords": true,
      "marker": "hollow",
      "colorRole": "accent",
      "labelOffset": {
        "dx": 0.0,
        "dy": -20.92
      },
      "labelX": 265.6,
      "labelY": 186.88,
      "pinLabel": false,
      "labelHalo": true
    }
  ],
  "polygons": [],
  "vectors": [
    {
      "id": "ray_180",
      "fromPoint": {
        "x": 3.0,
        "y": 2.0
      },
      "toPoint": {
        "x": -3.0,
        "y": -2.0
      },
      "style": "dashed",
      "colorRole": "secondary",
      "arrowEnd": false,
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "Comparison of rotating B(3 ; 2) by 180 degrees to B'(-3 ; -2) in Quadrant III versus reflecting in the x-axis to (3 ; -2) in Quadrant IV."
}
```

- **Wrong**: Rotating $B(3\ ;\ 2)$ by $180^\circ$ about the origin and writing $(3\ ;\ -2)$.
- **Correct**: Negate both coordinates to land in Quadrant III: $B'(-3\ ;\ -2)$.

### Trap 3: Applying the Forward Rule Instead of the Inverse When Finding a Pre-Image
When the question gives you the **image** $S'$ and asks for the **original pre-image** $S$, you must turn in the **opposite** direction!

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
      "id": "centre_o",
      "x": 0.0,
      "y": 0.0,
      "showCoords": false,
      "marker": "cross",
      "colorRole": "accent",
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_s",
      "x": 4.0,
      "y": 2.0,
      "label": "S(4 ; 2)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 0.0,
        "dy": -20.92
      },
      "labelX": 293.8,
      "labelY": 85.28,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_sp",
      "x": -2.0,
      "y": 4.0,
      "label": "S'(-2 ; 4)",
      "showCoords": true,
      "marker": "ring",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 0.0,
        "dy": 20.92
      },
      "labelX": 124.6,
      "labelY": 76.32,
      "pinLabel": false,
      "labelHalo": true
    }
  ],
  "polygons": [],
  "vectors": [
    {
      "id": "ray_os",
      "fromPoint": {
        "x": 0.0,
        "y": 0.0
      },
      "toPoint": {
        "x": 4.0,
        "y": 2.0
      },
      "style": "dashed",
      "colorRole": "muted",
      "arrowEnd": false,
      "labelHalo": true
    },
    {
      "id": "ray_osp",
      "fromPoint": {
        "x": 0.0,
        "y": 0.0
      },
      "toPoint": {
        "x": -2.0,
        "y": 4.0
      },
      "style": "dashed",
      "colorRole": "muted",
      "arrowEnd": false,
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "Reversing a 90-degree anti-clockwise rotation from image S'(-2 ; 4) back to original pre-image S(4 ; 2) about the origin."
}
```

- **Wrong**: Given $S'(-2\ ;\ 4)$ after a $90^\circ$ anti-clockwise rotation, applying $90^\circ$ anti-clockwise again to get $(-4\ ;\ -2)$.
- **Correct**: Reverse by rotating $90^\circ$ clockwise $(x'\ ;\ y') \to (y'\ ;\ -x')$ to obtain $S(4\ ;\ 2)$, then verify forward: $S(4\ ;\ 2) \to (-2\ ;\ 4) = S'$.

---

## Quick Check Before You Practise

- Did you check the **quadrant** after every $90^\circ$, $180^\circ$, or $270^\circ$ rotation?
- Did you remember that $270^\circ$ anti-clockwise equals $90^\circ$ clockwise, and $270^\circ$ clockwise equals $90^\circ$ anti-clockwise?
- When working backwards to find a pre-image, did you verify your answer by applying the forward rule?
- Did you write coordinates in South African semicolon form $(x\ ;\ y)$ with strictly one equals sign ($=$) per line?
