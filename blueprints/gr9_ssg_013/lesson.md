# Enlargements and Reductions on the Cartesian Plane

## Why This Matters
Map makers, architects, and graphic designers resize shapes every day while keeping every angle and proportion exact. Unlike translations, reflections, and rotations (which produce congruent images), an **enlargement** or **reduction** centred at the origin $O(0\ ;\ 0)$ produces a **similar** image: every angle stays equal, all side lengths scale by the exact **scale factor $k$**, perimeter scales by $k$, and area scales by $k^2$. Always write coordinates in South African semicolon form $(x\ ;\ y)$, use a decimal comma ($,$) whenever a decimal appears, and keep strictly one equals sign ($=$) per line in your working.

---

## Key Vocabulary

- **Enlargement**: A transformation through the origin $O(0\ ;\ 0)$ with scale factor $k > 1$ that stretches every coordinate outward from the origin using $(x\ ;\ y) \to (kx\ ;\ ky)$.
- **Reduction**: A transformation through the origin $O(0\ ;\ 0)$ with scale factor $0 < k < 1$ (such as dividing by $2$, $3$, $4$, or $5$) that shrinks every coordinate inward toward the origin using $(x\ ;\ y) \to (kx\ ;\ ky)$ or $(x\ ;\ y) \to \left(\dfrac{x}{d}\ ;\ \dfrac{y}{d}\right)$.
- **Scale Factor ($k$)**: The constant positive multiplier comparing an image coordinate (or side length) to its corresponding pre-image coordinate (or side length): $k = \dfrac{x'}{x}$ (and $k = \dfrac{y'}{y}$ for non-zero coordinates).
- **Centre of Enlargement (Origin)**: The fixed point $O(0\ ;\ 0)$ (marked with a cross on the Cartesian plane) from which dashed rays pass through every pre-image vertex and its matching image vertex.
- **Similar Figures**: Two shapes with equal corresponding angles and proportional corresponding side lengths — every enlargement or reduction produces an image similar to the pre-image.

---

## Core Rules and Scaling Summary

| Property | Enlargement ($k > 1$) | Reduction ($0 < k < 1$, dividing by $d$) |
| :--- | :---: | :---: |
| **Coordinate mapping rule** | $(x\ ;\ y) \to (kx\ ;\ ky)$ | $(x\ ;\ y) \to \left(\dfrac{x}{d}\ ;\ \dfrac{y}{d}\right)$ |
| **Side lengths** | Multiply by $k$ | Multiply by $k$ (divide by $d$) |
| **Perimeter** | $\text{Perimeter}' = k \times \text{Perimeter}$ | $\text{Perimeter}' = \dfrac{\text{Perimeter}}{d}$ |
| **Area** | $\text{Area}' = k^2 \times \text{Area}$ | $\text{Area}' = \dfrac{\text{Area}}{d^2}$ |
| **Angles** | Remain unchanged | Remain unchanged |

### Step-by-Step Method for Scaling on the Cartesian Plane
1. **Enlarge or reduce coordinates:** Multiply both $x$ and $y$ by the scale factor $k$ (for a reduction by factor $d$, divide both $x$ and $y$ by $d$, writing any terminating decimal with a South African decimal comma).
2. **Determine the scale factor $k$:** Always divide **image over pre-image**:
   $$k = \dfrac{x'}{x}$$
   Verify that $\dfrac{y'}{y}$ gives the exact same value of $k$. If $k > 1$, it is an **enlargement**; if $0 < k < 1$, it is a **reduction**.
3. **Link coordinates to perimeter and area:** Read the horizontal base and vertical height directly from the plotted pre-image vertices on the grid, compute the pre-image perimeter or area, and then multiply perimeter by $k$ or area by $k^2$.

---

## Worked Example 1: Enlarging a Triangle From the Origin by Scale Factor $k = 2$

Enlarge $\triangle ABC$ with vertices $A(1\ ;\ 2)$, $B(3\ ;\ 2)$, and $C(1\ ;\ 3)$ from the origin $O(0\ ;\ 0)$ by scale factor $k = 2$, and determine the image coordinates $A'$, $B'$, and $C'$.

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
    "xMax": 8.0,
    "yMin": -2.0,
    "yMax": 8.0,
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
      "x": 1.0,
      "y": 2.0,
      "label": "A(1 ; 2)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 0.0,
        "dy": 20.92
      },
      "labelX": 124.6,
      "labelY": 203.32,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_b",
      "x": 3.0,
      "y": 2.0,
      "label": "B",
      "showCoords": false,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 17.98,
        "dy": 8.01
      },
      "labelX": 198.98,
      "labelY": 190.41,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_c",
      "x": 1.0,
      "y": 3.0,
      "label": "C",
      "showCoords": false,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": -19.46,
        "dy": 0.0
      },
      "labelX": 105.14,
      "labelY": 157.0,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_ap",
      "x": 2.0,
      "y": 4.0,
      "label": "A'(2 ; 4)",
      "showCoords": true,
      "marker": "ring",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 13.04,
        "dy": 19.33
      },
      "labelX": 165.84,
      "labelY": 150.93,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_bp",
      "x": 6.0,
      "y": 4.0,
      "label": "B'",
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
    },
    {
      "id": "pt_cp",
      "x": 2.0,
      "y": 6.0,
      "label": "C'",
      "showCoords": false,
      "marker": "ring",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 19.33,
        "dy": -8.01
      },
      "labelX": 172.13,
      "labelY": 72.79,
      "pinLabel": false,
      "labelHalo": true
    }
  ],
  "polygons": [
    {
      "id": "poly_pre",
      "vertices": [
        {
          "x": 1.0,
          "y": 2.0
        },
        {
          "x": 3.0,
          "y": 2.0
        },
        {
          "x": 1.0,
          "y": 3.0
        }
      ],
      "style": "solid",
      "colorRole": "primary",
      "fillOpacity": 0.15,
      "strokeWidth": 2.0,
      "labelHalo": true
    },
    {
      "id": "poly_img",
      "vertices": [
        {
          "x": 2.0,
          "y": 4.0
        },
        {
          "x": 6.0,
          "y": 4.0
        },
        {
          "x": 2.0,
          "y": 6.0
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
      "id": "ray_a",
      "fromPoint": {
        "x": 0.0,
        "y": 0.0
      },
      "toPoint": {
        "x": 2.0,
        "y": 4.0
      },
      "style": "dashed",
      "colorRole": "muted",
      "arrowEnd": false,
      "labelHalo": true
    },
    {
      "id": "ray_b",
      "fromPoint": {
        "x": 0.0,
        "y": 0.0
      },
      "toPoint": {
        "x": 6.0,
        "y": 4.0
      },
      "style": "dashed",
      "colorRole": "muted",
      "arrowEnd": false,
      "labelHalo": true
    },
    {
      "id": "ray_c",
      "fromPoint": {
        "x": 0.0,
        "y": 0.0
      },
      "toPoint": {
        "x": 2.0,
        "y": 6.0
      },
      "style": "dashed",
      "colorRole": "muted",
      "arrowEnd": false,
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "Triangle ABC enlarged from the origin O(0 ; 0) by scale factor 2 to dashed image triangle A'B'C', with dashed rays from O."
}
```

**Solution:**
1. Write the enlargement mapping rule for $k = 2$:
   $$(x\ ;\ y) \to (2x\ ;\ 2y)$$
2. Multiply both coordinates of each vertex by $2$:
   - For $A(1\ ;\ 2)$:
     $$x' = 2 \times 1$$
     $$x' = 2$$
     $$y' = 2 \times 2$$
     $$y' = 4$$
     So $A'(2\ ;\ 4)$.
   - For $B(3\ ;\ 2)$: $B'(6\ ;\ 4)$.
   - For $C(1\ ;\ 3)$: $C'(2\ ;\ 6)$.
3. Check the dashed rays from the origin $O(0\ ;\ 0)$: each image vertex lies twice as far from $O$ along the exact same ray.

---

## Worked Example 2: Reducing a Figure Through the Origin (Integer and Decimal Comma Coordinates)

**(a)** Reduce square $PQRS$ with $P(12\ ;\ 6)$, $Q(18\ ;\ 6)$, $R(18\ ;\ 12)$,
and $S(12\ ;\ 12)$ through the origin by dividing by $6$ ($k = \dfrac{1}{6}$).
**(b)** Reduce point $T(-15\ ;\ 9)$ through the origin by scale factor
$k = \dfrac{1}{6}$ (dividing each coordinate by $6$).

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
    "xMax": 20.0,
    "yMin": -2.0,
    "yMax": 14.0,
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
    "xTickStep": 4.0,
    "yTickStep": 4.0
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
      "x": 12.0,
      "y": 6.0,
      "label": "P(12 ; 6)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 0.0,
        "dy": 20.92
      },
      "labelX": 219.45,
      "labelY": 177.92,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_r",
      "x": 18.0,
      "y": 12.0,
      "label": "R(18 ; 12)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": -13.99,
        "dy": -19.33
      },
      "labelX": 282.37,
      "labelY": 42.42,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_pp",
      "x": 2.0,
      "y": 1.0,
      "label": "P'(2 ; 1)",
      "showCoords": true,
      "marker": "ring",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 43.48,
        "dy": 0.0
      },
      "labelX": 134.75,
      "labelY": 236.38,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_rp",
      "x": 3.0,
      "y": 2.0,
      "label": "R'",
      "showCoords": false,
      "marker": "ring",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": -8.01,
        "dy": -19.33
      },
      "labelX": 96.08,
      "labelY": 201.17,
      "pinLabel": false,
      "labelHalo": true
    }
  ],
  "polygons": [
    {
      "id": "poly_pre",
      "vertices": [
        {
          "x": 12.0,
          "y": 6.0
        },
        {
          "x": 18.0,
          "y": 6.0
        },
        {
          "x": 18.0,
          "y": 12.0
        },
        {
          "x": 12.0,
          "y": 12.0
        }
      ],
      "style": "solid",
      "colorRole": "primary",
      "fillOpacity": 0.14,
      "strokeWidth": 2.0,
      "labelHalo": true
    },
    {
      "id": "poly_img",
      "vertices": [
        {
          "x": 2.0,
          "y": 1.0
        },
        {
          "x": 3.0,
          "y": 1.0
        },
        {
          "x": 3.0,
          "y": 2.0
        },
        {
          "x": 2.0,
          "y": 2.0
        }
      ],
      "style": "dashed",
      "colorRole": "secondary",
      "fillOpacity": 0.18,
      "strokeWidth": 2.0,
      "labelHalo": true
    }
  ],
  "vectors": [
    {
      "id": "ray_p",
      "fromPoint": {
        "x": 0.0,
        "y": 0.0
      },
      "toPoint": {
        "x": 12.0,
        "y": 6.0
      },
      "style": "dashed",
      "colorRole": "muted",
      "arrowEnd": false,
      "labelHalo": true
    },
    {
      "id": "ray_r",
      "fromPoint": {
        "x": 0.0,
        "y": 0.0
      },
      "toPoint": {
        "x": 18.0,
        "y": 12.0
      },
      "style": "dashed",
      "colorRole": "muted",
      "arrowEnd": false,
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "Square PQRS reduced through the origin O(0 ; 0) by scale factor 1/6 to dashed image P'Q'R'S'."
}
```

**Solution:**
1. **(a)** Apply $(x\ ;\ y) \to \left(\dfrac{x}{6}\ ;\ \dfrac{y}{6}\right)$ to each vertex:
   - $P(12\ ;\ 6) \to P'(2\ ;\ 1)$
   - $Q(18\ ;\ 6) \to Q'(3\ ;\ 1)$
   - $R(18\ ;\ 12) \to R'(3\ ;\ 2)$
   - $S(12\ ;\ 12) \to S'(2\ ;\ 2)$
2. **(b)** Divide both coordinates of $T(-15\ ;\ 9)$ by $6$ using a decimal comma:
   $$x' = \dfrac{-15}{6}$$
   $$x' = -2{,}5$$
   $$y' = \dfrac{9}{6}$$
   $$y' = 1{,}5$$
   Therefore $T'(-2{,}5\ ;\ 1{,}5)$.

---

## Worked Example 3: Finding the Scale Factor $k$ and Writing the Symbolic Mapping Rule

**(a)** Under a scaling centred at the origin $O(0\ ;\ 0)$, point $K(1\ ;\ 3)$ maps to $K'(3\ ;\ 9)$. Identify whether this is an enlargement or a reduction, find $k$, and write the mapping rule.
**(b)** Under a separate scaling centred at $O(0\ ;\ 0)$, point $M(16\ ;\ 8)$ maps to $M'(8\ ;\ 4)$. Find $k$ and write the mapping rule.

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
    "xMax": 8.0,
    "yMin": -2.0,
    "yMax": 10.0,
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
        "dx": 0.0,
        "dy": -20.93
      },
      "labelX": 124.6,
      "labelY": 157.24,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_kp",
      "x": 3.0,
      "y": 9.0,
      "label": "K'(3 ; 9)",
      "showCoords": true,
      "marker": "ring",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 0.0,
        "dy": 20.92
      },
      "labelX": 181.0,
      "labelY": 72.09,
      "pinLabel": false,
      "labelHalo": true
    }
  ],
  "polygons": [],
  "vectors": [
    {
      "id": "ray_k",
      "fromPoint": {
        "x": 0.0,
        "y": 0.0
      },
      "toPoint": {
        "x": 3.0,
        "y": 9.0
      },
      "style": "dashed",
      "colorRole": "accent",
      "arrowEnd": true,
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "Ray from origin O(0 ; 0) through K(1 ; 3) to K'(3 ; 9) illustrating enlargement by scale factor 3."
}
```

**Solution:**
1. **(a)** Divide image coordinates by pre-image coordinates:
   $$k = \dfrac{3}{1}$$
   $$k = 3$$
   Verify with $y$: $\dfrac{9}{3}$ also equals $3$. Since $k > 1$, this is an **enlargement** with scale factor $3$:
   $$(x\ ;\ y) \to (3x\ ;\ 3y)$$
2. **(b)** Divide image over pre-image for $M(16\ ;\ 8) \to M'(8\ ;\ 4)$:
   $$k = \dfrac{8}{16}$$
   $$k = \dfrac{1}{2}$$
   Verify with $y$: $\dfrac{4}{8}$ also equals $\dfrac{1}{2}$. Since $0 < k < 1$, this is a **reduction** by factor $2$:
   $$(x\ ;\ y) \to \left(\dfrac{x}{2}\ ;\ \dfrac{y}{2}\right)$$

---

## Worked Example 4: Linking Coordinate Scaling to Perimeter and Area on the Cartesian Grid

Right-angled $\triangle DLM$ has vertices $D(1\ ;\ 1)$, $L(5\ ;\ 1)$, and $M(1\ ;\ 4)$, so its horizontal base is $4$ units, its vertical height is $3$ units, and its hypotenuse is $5$ units. It is enlarged from the origin $O(0\ ;\ 0)$ by scale factor $k = 2$ to $\triangle D'L'M'$. Calculate the perimeter and area of $\triangle D'L'M'$.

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
    "xMin": -1.0,
    "xMax": 11.0,
    "yMin": -1.0,
    "yMax": 9.0,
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
      "id": "pt_d",
      "x": 1.0,
      "y": 1.0,
      "label": "D",
      "showCoords": false,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 7.45,
        "dy": -19.33
      },
      "labelX": 94.45,
      "labelY": 213.87,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_l",
      "x": 5.0,
      "y": 1.0,
      "label": "L(5 ; 1)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 34.19,
        "dy": 9.92
      },
      "labelX": 215.19,
      "labelY": 243.12,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_m",
      "x": 1.0,
      "y": 4.0,
      "label": "M(1 ; 4)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 53.31,
        "dy": -17.57
      },
      "labelX": 140.31,
      "labelY": 139.43,
      "pinLabel": false,
      "leaderTo": {
        "x": 93.17,
        "y": 154.97
      },
      "labelHalo": true
    },
    {
      "id": "pt_dp",
      "x": 2.0,
      "y": 2.0,
      "label": "D'",
      "showCoords": false,
      "marker": "ring",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 14.79,
        "dy": 14.79
      },
      "labelX": 125.29,
      "labelY": 222.59,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_lp",
      "x": 10.0,
      "y": 2.0,
      "label": "L'",
      "showCoords": false,
      "marker": "ring",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": -14.79,
        "dy": 14.79
      },
      "labelX": 283.71,
      "labelY": 222.59,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_mp",
      "x": 2.0,
      "y": 8.0,
      "label": "M'",
      "showCoords": false,
      "marker": "ring",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 15.28,
        "dy": -14.79
      },
      "labelX": 125.78,
      "labelY": 40.61,
      "pinLabel": false,
      "labelHalo": true
    }
  ],
  "polygons": [
    {
      "id": "poly_pre",
      "vertices": [
        {
          "x": 1.0,
          "y": 1.0
        },
        {
          "x": 5.0,
          "y": 1.0
        },
        {
          "x": 1.0,
          "y": 4.0
        }
      ],
      "style": "solid",
      "colorRole": "primary",
      "fillOpacity": 0.15,
      "strokeWidth": 2.0,
      "labelHalo": true
    },
    {
      "id": "poly_img",
      "vertices": [
        {
          "x": 2.0,
          "y": 2.0
        },
        {
          "x": 10.0,
          "y": 2.0
        },
        {
          "x": 2.0,
          "y": 8.0
        }
      ],
      "style": "dashed",
      "colorRole": "secondary",
      "fillOpacity": 0.14,
      "strokeWidth": 2.0,
      "labelHalo": true
    }
  ],
  "vectors": [
    {
      "id": "ray_l",
      "fromPoint": {
        "x": 0.0,
        "y": 0.0
      },
      "toPoint": {
        "x": 10.0,
        "y": 2.0
      },
      "style": "dashed",
      "colorRole": "muted",
      "arrowEnd": false,
      "labelHalo": true
    },
    {
      "id": "ray_m",
      "fromPoint": {
        "x": 0.0,
        "y": 0.0
      },
      "toPoint": {
        "x": 2.0,
        "y": 8.0
      },
      "style": "dashed",
      "colorRole": "muted",
      "arrowEnd": false,
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "Right-angled triangle DLM enlarged by scale factor 2 from origin O(0 ; 0) to dashed triangle D'L'M', doubling perimeter and quadrupling area."
}
```

**Solution:**
1. Calculate the pre-image perimeter and area of $\triangle DLM$:
   $$P = 4 + 3 + 5$$
   $$P = 12\text{ units}$$
   $$A = \dfrac{1}{2} \times 4 \times 3$$
   $$A = 6\text{ units}^2$$
2. Scale the perimeter by $k = 2$:
   $$P' = 12 \times 2$$
   $$P' = 24\text{ units}$$
3. Scale the area by $k^2 = 2^2$:
   $$A' = 6 \times 2^2$$
   $$A' = 6 \times 4$$
   $$A' = 24\text{ units}^2$$
4. Check directly on the image grid: base $D'L'$ is $8$ units and height $D'M'$ is $6$ units, giving area $\dfrac{1}{2} \times 8 \times 6 = 24\text{ units}^2$. Confirmed!

---

## Watch Out: Common Mistakes

### Trap 1: Adding the Scale Factor $k$ Instead of Multiplying by $k$
Adding $3$ to each coordinate is a **translation**, not an enlargement! Every enlargement multiplies both $x$ and $y$ by $k$ so the image stays on the ray from the origin.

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
    "xMin": -1.0,
    "xMax": 9.0,
    "yMin": -1.0,
    "yMax": 10.0,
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
      "y": 3.0,
      "label": "A(2 ; 3)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 0.0,
        "dy": -20.93
      },
      "labelX": 124.6,
      "labelY": 170.71,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_ap",
      "x": 6.0,
      "y": 9.0,
      "label": "A'(6 ; 9)",
      "showCoords": true,
      "marker": "ring",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 0.0,
        "dy": 20.92
      },
      "labelX": 237.4,
      "labelY": 74.01,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_wrong",
      "x": 5.0,
      "y": 6.0,
      "label": "(5 ; 6)",
      "showCoords": true,
      "marker": "hollow",
      "colorRole": "accent",
      "labelOffset": {
        "dx": 0.0,
        "dy": 20.93
      },
      "labelX": 209.2,
      "labelY": 143.29,
      "pinLabel": false,
      "labelHalo": true
    }
  ],
  "polygons": [],
  "vectors": [
    {
      "id": "ray_a",
      "fromPoint": {
        "x": 0.0,
        "y": 0.0
      },
      "toPoint": {
        "x": 6.0,
        "y": 9.0
      },
      "style": "dashed",
      "colorRole": "secondary",
      "arrowEnd": true,
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "Comparison showing A(2 ; 3) enlarged by scale factor 3 lands on the ray from O at A'(6 ; 9), not at (5 ; 6)."
}
```

- **Wrong**: Enlarging $A(2\ ;\ 3)$ by $k = 3$ and adding $3$ to get $(5\ ;\ 6)$.
- **Correct**: Multiply both coordinates by $3$: $A'(2 \times 3\ ;\ 3 \times 3)$ gives $A'(6\ ;\ 9)$.

### Trap 2: Scaling Area by $k$ Instead of $k^2$
When every side length doubles ($k = 2$), **both** the length and the breadth double, so the area becomes $2 \times 2$ ($4$) times larger — never just $2$ times larger!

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
    "xMin": -1.0,
    "xMax": 9.0,
    "yMin": -1.0,
    "yMax": 9.0,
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
      "id": "pt_c",
      "x": 3.0,
      "y": 4.0,
      "label": "C(3 ; 4)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 0.0,
        "dy": -20.92
      },
      "labelX": 152.8,
      "labelY": 136.08,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_cp",
      "x": 6.0,
      "y": 8.0,
      "label": "C'(6 ; 8)",
      "showCoords": true,
      "marker": "ring",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 0.0,
        "dy": -20.92
      },
      "labelX": 237.4,
      "labelY": 34.48,
      "pinLabel": false,
      "labelHalo": true
    }
  ],
  "polygons": [
    {
      "id": "poly_pre",
      "vertices": [
        {
          "x": 1.0,
          "y": 1.0
        },
        {
          "x": 3.0,
          "y": 1.0
        },
        {
          "x": 3.0,
          "y": 4.0
        },
        {
          "x": 1.0,
          "y": 4.0
        }
      ],
      "style": "solid",
      "colorRole": "primary",
      "fillOpacity": 0.16,
      "strokeWidth": 2.0,
      "labelHalo": true
    },
    {
      "id": "poly_img",
      "vertices": [
        {
          "x": 2.0,
          "y": 2.0
        },
        {
          "x": 6.0,
          "y": 2.0
        },
        {
          "x": 6.0,
          "y": 8.0
        },
        {
          "x": 2.0,
          "y": 8.0
        }
      ],
      "style": "dashed",
      "colorRole": "secondary",
      "fillOpacity": 0.14,
      "strokeWidth": 2.0,
      "labelHalo": true
    }
  ],
  "vectors": [
    {
      "id": "ray_c",
      "fromPoint": {
        "x": 0.0,
        "y": 0.0
      },
      "toPoint": {
        "x": 6.0,
        "y": 8.0
      },
      "style": "dashed",
      "colorRole": "muted",
      "arrowEnd": false,
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "Rectangle of dimensions 2 by 3 enlarged by scale factor 2 into a 4 by 6 rectangle, showing area multiplies by 4."
}
```

- **Wrong**: Saying a $2 \times 3$ rectangle (area $6\text{ units}^2$) enlarged by $k = 2$ has image area $6 \times 2$ ($12\text{ units}^2$).
- **Correct**: Multiply the pre-image area by $k^2$: $6 \times 2^2$ gives $24\text{ units}^2$ (matching the $4 \times 6$ dashed image rectangle).

### Trap 3: Inverting the Scale Factor Ratio (Pre-Image Over Image)
Always calculate scale factor as **image divided by pre-image** ($k = \dfrac{x'}{x}$). Swapping numerator and denominator turns a reduction into a false enlargement!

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
    "xMin": -1.0,
    "xMax": 8.0,
    "yMin": -1.0,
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
      "id": "pt_n",
      "x": 6.0,
      "y": 4.0,
      "label": "N(6 ; 4)",
      "showCoords": true,
      "marker": "filled",
      "colorRole": "primary",
      "labelOffset": {
        "dx": 0.0,
        "dy": -20.92
      },
      "labelX": 259.33,
      "labelY": 81.65,
      "pinLabel": false,
      "labelHalo": true
    },
    {
      "id": "pt_np",
      "x": 3.0,
      "y": 2.0,
      "label": "N'(3 ; 2)",
      "showCoords": true,
      "marker": "ring",
      "colorRole": "secondary",
      "labelOffset": {
        "dx": 0.0,
        "dy": -20.92
      },
      "labelX": 165.33,
      "labelY": 154.22,
      "pinLabel": false,
      "labelHalo": true
    }
  ],
  "polygons": [],
  "vectors": [
    {
      "id": "ray_n",
      "fromPoint": {
        "x": 0.0,
        "y": 0.0
      },
      "toPoint": {
        "x": 6.0,
        "y": 4.0
      },
      "style": "dashed",
      "colorRole": "muted",
      "arrowEnd": false,
      "labelHalo": true
    }
  ],
  "annotations": [],
  "altText": "Point N(6 ; 4) reduced through the origin O(0 ; 0) to N'(3 ; 2), illustrating scale factor 1/2."
}
```

- **Wrong**: Writing $k = \dfrac{6}{3}$ ($2$) when $N(6\ ;\ 4)$ reduces to $N'(3\ ;\ 2)$.
- **Correct**: Divide image by pre-image: $k = \dfrac{3}{6}$, which simplifies to $\dfrac{1}{2}$ (a reduction).

---

## Quick Check Before You Practise

- Did you **multiply** (enlargement) or **divide** (reduction) both $x$ and $y$ rather than adding?
- Did you write coordinates in South African semicolon form $(x\ ;\ y)$ and use a **decimal comma** ($,$) for any decimal?
- Did you divide **image over pre-image** to calculate the scale factor $k$?
- Did you scale **perimeter by $k$** and **area by $k^2$**, with strictly one equals sign ($=$) per line?
