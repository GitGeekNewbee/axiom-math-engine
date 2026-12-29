# Area and Perimeter of a Kite

## Why This Matters
Traditional flying kites, aerodynamic sails, and decorative mosaic tiles all use the **kite** shape. Unlike a rhombus, a kite is **asymmetric** along its main axis: only **one** diagonal is bisected into equal halves, while the main diagonal splits into two **unequal** segments.

---

## Key Vocabulary

- **Kite**: A quadrilateral with two distinct pairs of equal **adjacent** sides (short pair $a$, long pair $b$).
- **Main Diagonal ($d_1$)**: The line of symmetry joining the two vertices where equal sides meet. It is **not** bisected; it splits into unequal segments $p$ and $q$ ($d_1 = p + q$).
- **Cross Diagonal ($d_2$)**: The diagonal cut into two equal halves at $90^\circ$ by the main diagonal ($d_2 = 2 \times \text{half}$).
- **Perimeter ($P$)**: The total distance around all four outer edges ($P = 2(a + b)$).

---

## Core Concepts and Formulas

### 1. Area of a Kite
Because the diagonals of a kite intersect at $90^\circ$, the area is half the product of the two full diagonals:

$$A = \dfrac{1}{2} d_1 d_2$$

- Never multiply the outer adjacent sides $a$ and $b$ to find area.
- Remember the symmetry difference:
  - Main diagonal: **add** the two unequal segments ($d_1 = p + q$).
  - Cross diagonal: **double** the bisected half ($d_2 = 2 \times \text{half}$).

### 2. Perimeter of a Kite
A kite has two equal short sides $a$ and two equal long sides $b$:

$$P = 2(a + b)$$

### 3. Double Pythagoras on a Kite
The perpendicular diagonals divide a kite into two pairs of right-angled triangles sharing the same cross-diagonal half-leg. Apply Pythagoras **twice** — once for the upper segment $p$ and once for the lower segment $q$ — before adding $d_1 = p + q$.

| Calculation | Formula | Key Reminder |
| :--- | :--- | :--- |
| Area | $A = \dfrac{1}{2} d_1 d_2$ | Use full diagonals, not outer sides |
| Main diagonal | $d_1 = p + q$ | Add unequal segments (never double $p$ or $q$) |
| Cross diagonal | $d_2 = 2 \times \text{half}$ | Double the bisected half |
| Perimeter | $P = 2(a + b)$ | Double $(a + b)$ so all four sides are included |

---

## Worked Example 1: Direct Area With Outer-Side Distractors
Kite $KLMN$ has full diagonals $KM = 15\text{ cm}$ and $LN = 10\text{ cm}$, with adjacent sides $a = 7\text{ cm}$ and $b = 11\text{ cm}$. Calculate the area $A$ (in $\text{cm}^2$).

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Kite KLMN with adjacent sides 7 cm and 11 cm and dashed perpendicular diagonals KM and LN.",
  "points": {
    "K": {
      "x": 310.81,
      "y": 130.0,
      "label": "K",
      "labelOffset": {
        "dx": 18.0,
        "dy": 0.0
      },
      "showDot": true
    },
    "L": {
      "x": 238.91,
      "y": 51.04,
      "label": "L",
      "labelOffset": {
        "dx": 2.52,
        "dy": -17.82
      },
      "showDot": true
    },
    "M": {
      "x": 110.47,
      "y": 130.0,
      "label": "M",
      "labelOffset": {
        "dx": -18.0,
        "dy": 0.0
      },
      "showDot": true
    },
    "N": {
      "x": 238.91,
      "y": 208.96,
      "label": "N",
      "labelOffset": {
        "dx": 2.52,
        "dy": 17.82
      },
      "showDot": true
    },
    "O": {
      "x": 238.91,
      "y": 130.0,
      "label": "O",
      "labelOffset": {
        "dx": 12.73,
        "dy": 12.73
      },
      "showDot": true
    }
  },
  "segments": [
    {
      "from": "K",
      "to": "L",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "7 cm",
      "labelOffset": {
        "dx": 20.97,
        "dy": -19.09
      },
      "id": "seg_short_top",
      "tickMarkT": 0.5
    },
    {
      "from": "K",
      "to": "N",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_short_bot",
      "tickMarkT": 0.5
    },
    {
      "from": "L",
      "to": "M",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 2,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "11 cm",
      "labelOffset": {
        "dx": -14.09,
        "dy": -22.93
      },
      "id": "seg_long_top",
      "tickMarkT": 0.5
    },
    {
      "from": "N",
      "to": "M",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 2,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_long_bot",
      "tickMarkT": 0.5
    },
    {
      "from": "K",
      "to": "O",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "labelHalo": true,
      "id": "seg_main_short"
    },
    {
      "from": "O",
      "to": "M",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "labelHalo": true,
      "id": "seg_main_long"
    },
    {
      "from": "O",
      "to": "L",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "labelHalo": true,
      "id": "seg_cross_top"
    },
    {
      "from": "O",
      "to": "N",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_cross_bot"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "K",
        "L",
        "M",
        "N"
      ],
      "fill": "rgba(168, 85, 247, 0.08)"
    }
  ],
  "angles": [
    {
      "vertex": "O",
      "ray1": "L",
      "ray2": "M",
      "kind": "right",
      "arcCount": 0,
      "radius": 11.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_centre_right"
    }
  ]
}
```

**Solution:**
1. Ignore the outer side lengths ($7\text{ cm}$ and $11\text{ cm}$) and use the diagonal formula:
   $$A = \dfrac{1}{2} d_1 d_2$$
2. Substitute both full diagonals:
   $$A = \dfrac{1}{2} \times 15 \times 10$$
   $$A = 15 \times 5$$
   $$A = 75\text{ cm}^2$$

---

## Worked Example 2: Asymmetric Main Segments and Bisected Cross Diagonal
In kite $EFGH$, the main diagonal splits into $p = 4\text{ cm}$ and $q = 10\text{ cm}$, and half of the bisected cross diagonal is $5\text{ cm}$. Calculate the area $A$ (in $\text{cm}^2$).

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Kite EFGH with unequal main-diagonal segments 4 cm and 10 cm and bisected cross-diagonal half 5 cm.",
  "points": {
    "E": {
      "x": 103.22,
      "y": 130.0,
      "label": "E",
      "labelOffset": {
        "dx": -18.0,
        "dy": 0.0
      },
      "showDot": true
    },
    "F": {
      "x": 178.1,
      "y": 51.04,
      "label": "F",
      "labelOffset": {
        "dx": -2.64,
        "dy": -17.81
      },
      "showDot": true
    },
    "G": {
      "x": 316.78,
      "y": 130.0,
      "label": "G",
      "labelOffset": {
        "dx": 18.0,
        "dy": 0.0
      },
      "showDot": true
    },
    "H": {
      "x": 178.1,
      "y": 208.96,
      "label": "H",
      "labelOffset": {
        "dx": -2.64,
        "dy": 17.81
      },
      "showDot": true
    },
    "O": {
      "x": 178.1,
      "y": 130.0,
      "label": "O",
      "labelOffset": {
        "dx": -12.73,
        "dy": -12.73
      },
      "showDot": true
    }
  },
  "segments": [
    {
      "from": "E",
      "to": "F",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_short_top",
      "tickMarkT": 0.5
    },
    {
      "from": "E",
      "to": "H",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_short_bot",
      "tickMarkT": 0.5
    },
    {
      "from": "F",
      "to": "G",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 2,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_long_top",
      "tickMarkT": 0.5
    },
    {
      "from": "H",
      "to": "G",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 2,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_long_bot",
      "tickMarkT": 0.5
    },
    {
      "from": "E",
      "to": "O",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "4 cm",
      "labelOffset": {
        "dx": 12.0,
        "dy": 12.0
      },
      "labelHalo": true,
      "id": "seg_main_short"
    },
    {
      "from": "O",
      "to": "G",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "10 cm",
      "labelOffset": {
        "dx": -4.0,
        "dy": 0.0
      },
      "labelHalo": true,
      "id": "seg_main_long"
    },
    {
      "from": "O",
      "to": "F",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "5 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "labelHalo": true,
      "id": "seg_cross_top"
    },
    {
      "from": "O",
      "to": "H",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_cross_bot"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "E",
        "F",
        "G",
        "H"
      ],
      "fill": "rgba(168, 85, 247, 0.08)"
    }
  ],
  "angles": [
    {
      "vertex": "O",
      "ray1": "F",
      "ray2": "G",
      "kind": "right",
      "arcCount": 0,
      "radius": 11.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_centre_right"
    }
  ]
}
```

**Solution:**
1. Add the unequal segments along the main diagonal:
   $$d_1 = 4 + 10$$
   $$d_1 = 14\text{ cm}$$
2. Double the bisected half of the cross diagonal:
   $$d_2 = 2 \times 5$$
   $$d_2 = 10\text{ cm}$$
3. Substitute both full diagonals into the area formula:
   $$A = \dfrac{1}{2} \times 14 \times 10$$
   $$A = 70\text{ cm}^2$$

---

## Worked Example 3: Reverse-Solving a Lower Main Segment
Kite $KLMN$ has area $A = 90\text{ cm}^2$, cross diagonal $d_2 = 10\text{ cm}$, and upper main segment $p = 6\text{ cm}$. Calculate lower segment $q$ (in $\text{cm}$).

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Kite KLMN with upper main segment 6 cm and unknown lower segment q.",
  "points": {
    "K": {
      "x": 314.1,
      "y": 130.0,
      "label": "K",
      "labelOffset": {
        "dx": 18.0,
        "dy": 0.0
      },
      "showDot": true
    },
    "L": {
      "x": 242.71,
      "y": 51.04,
      "label": "L",
      "labelOffset": {
        "dx": 2.76,
        "dy": -17.79
      },
      "showDot": true
    },
    "M": {
      "x": 107.19,
      "y": 130.0,
      "label": "M",
      "labelOffset": {
        "dx": -18.0,
        "dy": 0.0
      },
      "showDot": true
    },
    "N": {
      "x": 242.71,
      "y": 208.96,
      "label": "N",
      "labelOffset": {
        "dx": 2.76,
        "dy": 17.79
      },
      "showDot": true
    },
    "O": {
      "x": 242.71,
      "y": 130.0,
      "label": "O",
      "labelOffset": {
        "dx": 12.73,
        "dy": 12.73
      },
      "showDot": true
    }
  },
  "segments": [
    {
      "from": "K",
      "to": "L",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_short_top",
      "tickMarkT": 0.5
    },
    {
      "from": "K",
      "to": "N",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_short_bot",
      "tickMarkT": 0.5
    },
    {
      "from": "L",
      "to": "M",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 2,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_long_top",
      "tickMarkT": 0.5
    },
    {
      "from": "N",
      "to": "M",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 2,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_long_bot",
      "tickMarkT": 0.5
    },
    {
      "from": "K",
      "to": "O",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "6 cm",
      "labelOffset": {
        "dx": -12.0,
        "dy": -12.0
      },
      "labelHalo": true,
      "id": "seg_main_short"
    },
    {
      "from": "O",
      "to": "M",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "q",
      "labelOffset": {
        "dx": 4.0,
        "dy": 0.0
      },
      "labelHalo": true,
      "id": "seg_main_long"
    },
    {
      "from": "O",
      "to": "L",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "labelHalo": true,
      "id": "seg_cross_top"
    },
    {
      "from": "O",
      "to": "N",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_cross_bot"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "K",
        "L",
        "M",
        "N"
      ],
      "fill": "rgba(168, 85, 247, 0.08)"
    }
  ],
  "angles": [
    {
      "vertex": "O",
      "ray1": "L",
      "ray2": "M",
      "kind": "right",
      "arcCount": 0,
      "radius": 11.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_centre_right"
    }
  ]
}
```

**Solution:**
1. Find the full main diagonal $d_1$ by doubling the area and dividing by $d_2$:
   $$90 = \dfrac{1}{2} \times d_1 \times 10$$
   $$d_1 = \dfrac{180}{10}$$
   $$d_1 = 18\text{ cm}$$
2. Subtract upper segment $p = 6\text{ cm}$ to find $q$:
   $$q = 18 - 6$$
   $$q = 12\text{ cm}$$

---

## Worked Example 4: Kite + Double Pythagoras
Kite $EFGH$ has short side $a = 10\text{ cm}$, long side $b = 17\text{ cm}$, and half of the cross diagonal equal to $8\text{ cm}$. Use Pythagoras twice to find $p$ and $q$, then calculate the area $A$ (in $\text{cm}^2$).

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Kite EFGH with short side 10 cm, long side 17 cm, cross-diagonal half 8 cm, and unknown segments p and q.",
  "points": {
    "E": {
      "x": 91.27,
      "y": 130.0,
      "label": "E",
      "labelOffset": {
        "dx": -18.0,
        "dy": 0.0
      },
      "showDot": true
    },
    "F": {
      "x": 172.75,
      "y": 51.04,
      "label": "F",
      "labelOffset": {
        "dx": -2.7,
        "dy": -17.8
      },
      "showDot": true
    },
    "G": {
      "x": 328.73,
      "y": 130.0,
      "label": "G",
      "labelOffset": {
        "dx": 18.0,
        "dy": 0.0
      },
      "showDot": true
    },
    "H": {
      "x": 172.75,
      "y": 208.96,
      "label": "H",
      "labelOffset": {
        "dx": -2.7,
        "dy": 17.8
      },
      "showDot": true
    },
    "O": {
      "x": 172.75,
      "y": 130.0,
      "label": "O",
      "labelOffset": {
        "dx": -12.73,
        "dy": 12.73
      },
      "showDot": true
    }
  },
  "segments": [
    {
      "from": "E",
      "to": "F",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "10 cm",
      "labelOffset": {
        "dx": -21.27,
        "dy": -21.95
      },
      "id": "seg_short_top",
      "tickMarkT": 0.5
    },
    {
      "from": "E",
      "to": "H",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_short_bot",
      "tickMarkT": 0.5
    },
    {
      "from": "F",
      "to": "G",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 2,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "17 cm",
      "labelOffset": {
        "dx": 11.76,
        "dy": -23.22
      },
      "id": "seg_long_top",
      "tickMarkT": 0.5
    },
    {
      "from": "H",
      "to": "G",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 2,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_long_bot",
      "tickMarkT": 0.5
    },
    {
      "from": "E",
      "to": "O",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "p",
      "labelOffset": {
        "dx": 8.0,
        "dy": 0.0
      },
      "labelHalo": true,
      "id": "seg_main_short"
    },
    {
      "from": "O",
      "to": "G",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "q",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "labelHalo": true,
      "id": "seg_main_long"
    },
    {
      "from": "O",
      "to": "F",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "8 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": 12.0
      },
      "labelHalo": true,
      "id": "seg_cross_top"
    },
    {
      "from": "O",
      "to": "H",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_cross_bot"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "E",
        "F",
        "G",
        "H"
      ],
      "fill": "rgba(168, 85, 247, 0.08)"
    }
  ],
  "angles": [
    {
      "vertex": "O",
      "ray1": "F",
      "ray2": "G",
      "kind": "right",
      "arcCount": 0,
      "radius": 11.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_centre_right"
    }
  ]
}
```

**Solution:**
1. Find upper segment $p$ in the smaller right-angled triangle:
   $$p^2 + 8^2 = 10^2 \quad (\text{Pythagoras})$$
   $$p^2 = 100 - 64$$
   $$p = 6\text{ cm}$$
2. Find lower segment $q$ in the larger right-angled triangle:
   $$q^2 + 8^2 = 17^2 \quad (\text{Pythagoras})$$
   $$q^2 = 289 - 64$$
   $$q = 15\text{ cm}$$
3. Find both full diagonals and calculate the area:
   $$d_1 = 6 + 15$$
   $$d_1 = 21\text{ cm}$$
   $$d_2 = 2 \times 8$$
   $$d_2 = 16\text{ cm}$$
   $$A = \dfrac{1}{2} \times 21 \times 16$$
   $$A = 168\text{ cm}^2$$

---

## Watch Out: Common Mistakes

### Trap 1: Doubling One Main-Diagonal Segment Instead of Adding $p + q$
In kite $KLMN$ below, $p = 5\text{ cm}$, $q = 12\text{ cm}$, and the cross-diagonal half is $6\text{ cm}$.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Kite KLMN showing asymmetric main-diagonal segments 5 cm and 12 cm with cross-diagonal half 6 cm.",
  "points": {
    "K": {
      "x": 321.64,
      "y": 130.0,
      "label": "K",
      "labelOffset": {
        "dx": 18.0,
        "dy": 0.0
      },
      "showDot": true
    },
    "L": {
      "x": 242.3,
      "y": 51.04,
      "label": "L",
      "labelOffset": {
        "dx": 2.49,
        "dy": -17.83
      },
      "showDot": true
    },
    "M": {
      "x": 99.65,
      "y": 130.0,
      "label": "M",
      "labelOffset": {
        "dx": -18.0,
        "dy": 0.0
      },
      "showDot": true
    },
    "N": {
      "x": 242.3,
      "y": 208.96,
      "label": "N",
      "labelOffset": {
        "dx": 2.49,
        "dy": 17.83
      },
      "showDot": true
    },
    "O": {
      "x": 242.3,
      "y": 130.0,
      "label": "O",
      "labelOffset": {
        "dx": 12.73,
        "dy": 12.73
      },
      "showDot": true
    }
  },
  "segments": [
    {
      "from": "K",
      "to": "L",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_short_top",
      "tickMarkT": 0.5
    },
    {
      "from": "K",
      "to": "N",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_short_bot",
      "tickMarkT": 0.5
    },
    {
      "from": "L",
      "to": "M",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 2,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_long_top",
      "tickMarkT": 0.5
    },
    {
      "from": "N",
      "to": "M",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 2,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_long_bot",
      "tickMarkT": 0.5
    },
    {
      "from": "K",
      "to": "O",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "5 cm",
      "labelOffset": {
        "dx": -16.0,
        "dy": -12.0
      },
      "labelHalo": true,
      "id": "seg_main_short"
    },
    {
      "from": "O",
      "to": "M",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "12 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "labelHalo": true,
      "id": "seg_main_long"
    },
    {
      "from": "O",
      "to": "L",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "6 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "labelHalo": true,
      "id": "seg_cross_top"
    },
    {
      "from": "O",
      "to": "N",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_cross_bot"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "K",
        "L",
        "M",
        "N"
      ],
      "fill": "rgba(168, 85, 247, 0.08)"
    }
  ],
  "angles": [
    {
      "vertex": "O",
      "ray1": "L",
      "ray2": "M",
      "kind": "right",
      "arcCount": 0,
      "radius": 11.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_centre_right"
    }
  ]
}
```

- **Wrong**: Treating the kite like a rhombus and doubling $p$ ($d_1 = 10\text{ cm}$) or doubling $q$ ($d_1 = 24\text{ cm}$).
- **Correct**: Add the two unequal main segments ($d_1 = 5 + 12 = 17\text{ cm}$) and double only the bisected cross half ($d_2 = 12\text{ cm}$):
  $$A = \dfrac{1}{2} \times 17 \times 12$$
  $$A = 102\text{ cm}^2$$

### Trap 2: Adding Adjacent Sides Only Once for Perimeter (or Multiplying Them for Area)
- For **perimeter**, remember a kite has four outer sides: $P = 2(a + b)$, not $a + b$.
- For **area**, always use $A = \dfrac{1}{2} d_1 d_2$ and never multiply $a \times b$.
