# Area and Perimeter of a Rhombus

## Why This Matters
Diamond-shaped paving tiles, steel security gates, and kite-frame brackets are built from **rhombuses**. Because a rhombus is both a special parallelogram (all four sides equal) and a shape with **perpendicular bisecting diagonals**, we have two powerful area formulas that connect directly to the Theorem of Pythagoras.

---

## Key Vocabulary

- **Rhombus**: A parallelogram with all four sides equal in length.
- **Diagonals ($d_1$ and $d_2$)**: The two straight lines joining opposite vertices. In a rhombus, they bisect each other at $90^\circ$.
- **Half-Diagonal**: The segment from the centre $O$ to one vertex, equal to half of the full diagonal ($\dfrac{d_1}{2}$ or $\dfrac{d_2}{2}$).
- **Perpendicular Height ($h$)**: The shortest distance between two opposite parallel sides of a rhombus. It is always shorter than the side length $s$.
- **Perimeter ($P$)**: The total distance around all four equal outer sides ($P = 4s$).

---

## Core Concepts and Formulas

### 1. Two Area Formulas for a Rhombus
- **Diagonal formula** (using full diagonals $d_1$ and $d_2$):
  $$A = \dfrac{1}{2} d_1 d_2$$
- **Base-height formula** (because a rhombus is a parallelogram with base $b = s$):
  $$A = b \times h$$

### 2. Perimeter of a Rhombus
Because all four outer sides have equal length $s$:

$$P = 4s$$

### 3. Working With Half-Diagonals and Pythagoras
- When a diagram labels segments from the centre $O$ to the vertices, **double both** to find full diagonals $d_1$ and $d_2$ before substituting into $A = \dfrac{1}{2} d_1 d_2$.
- Each quarter of a rhombus is a right-angled triangle with hypotenuse $s$ and legs $\dfrac{d_1}{2}$ and $\dfrac{d_2}{2}$. After finding an unknown half-diagonal by Pythagoras, **double it** to obtain the full diagonal!

| Calculation | Formula | Key Reminder |
| :--- | :--- | :--- |
| Area (diagonals) | $A = \dfrac{1}{2} d_1 d_2$ | Use **full** diagonals and remember the $\dfrac{1}{2}$ |
| Area (base and height) | $A = b \times h$ | Use perpendicular height $h$, never $s \times s$ |
| Perimeter | $P = 4s$ | Multiply one equal side length by $4$ |
| Missing diagonal | $d_2 = \dfrac{2A}{d_1}$ | Double the area first before dividing by $d_1$ |

---

## Worked Example 1: Area Using Full Diagonals
Rhombus $KLMN$ has full diagonals $KM = 10\text{ cm}$ and $LN = 14\text{ cm}$. Calculate the area $A$ (in $\text{cm}^2$).

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Rhombus KLMN with four equal sides and dashed perpendicular diagonals KM and LN meeting at centre O.",
  "points": {
    "K": {
      "x": 210.0,
      "y": 51.04,
      "label": "K",
      "labelOffset": {
        "dx": 0.0,
        "dy": -18.0
      },
      "showDot": true
    },
    "L": {
      "x": 326.93,
      "y": 130.0,
      "label": "L",
      "labelOffset": {
        "dx": 18.0,
        "dy": 0.0
      },
      "showDot": true
    },
    "M": {
      "x": 210.0,
      "y": 208.96,
      "label": "M",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.0
      },
      "showDot": true
    },
    "N": {
      "x": 93.07,
      "y": 130.0,
      "label": "N",
      "labelOffset": {
        "dx": -18.0,
        "dy": 0.0
      },
      "showDot": true
    },
    "O": {
      "x": 210.0,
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
        "dx": 14.57,
        "dy": -21.58
      },
      "id": "seg_side_tr",
      "tickMarkT": 0.5
    },
    {
      "from": "L",
      "to": "M",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_side_br",
      "tickMarkT": 0.5
    },
    {
      "from": "M",
      "to": "N",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_side_bl",
      "tickMarkT": 0.5
    },
    {
      "from": "N",
      "to": "K",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_side_tl",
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
      "id": "seg_diag_top"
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
      "id": "seg_diag_bot"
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
      "id": "seg_diag_right"
    },
    {
      "from": "N",
      "to": "O",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_diag_left"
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
      "fill": "rgba(16, 185, 129, 0.08)"
    }
  ],
  "angles": [
    {
      "vertex": "O",
      "ray1": "K",
      "ray2": "L",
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
1. Write the rhombus diagonal area formula:
   $$A = \dfrac{1}{2} d_1 d_2$$
2. Substitute both full diagonals:
   $$A = \dfrac{1}{2} \times 10 \times 14$$
   $$A = 5 \times 14$$
   $$A = 70\text{ cm}^2$$

---

## Worked Example 2: Area From Labelled Half-Diagonals
In rhombus $PQRT$, the diagonals bisect at $O$ with half-diagonals $PO = 4\text{ cm}$ and $QO = 7\text{ cm}$. Calculate the area $A$ (in $\text{cm}^2$).

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Rhombus PQRT with half-diagonals PO equal to 4 cm and QO equal to 7 cm meeting at 90 degrees at O.",
  "points": {
    "P": {
      "x": 210.0,
      "y": 51.04,
      "label": "P",
      "labelOffset": {
        "dx": 0.0,
        "dy": -18.0
      },
      "showDot": true
    },
    "Q": {
      "x": 326.91,
      "y": 130.0,
      "label": "Q",
      "labelOffset": {
        "dx": 18.0,
        "dy": 0.0
      },
      "showDot": true
    },
    "R": {
      "x": 210.0,
      "y": 208.96,
      "label": "R",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.0
      },
      "showDot": true
    },
    "T": {
      "x": 93.09,
      "y": 130.0,
      "label": "T",
      "labelOffset": {
        "dx": -18.0,
        "dy": 0.0
      },
      "showDot": true
    },
    "O": {
      "x": 210.0,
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
      "from": "P",
      "to": "Q",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_side_tr",
      "tickMarkT": 0.5
    },
    {
      "from": "Q",
      "to": "R",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_side_br",
      "tickMarkT": 0.5
    },
    {
      "from": "R",
      "to": "T",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_side_bl",
      "tickMarkT": 0.5
    },
    {
      "from": "T",
      "to": "P",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_side_tl",
      "tickMarkT": 0.5
    },
    {
      "from": "P",
      "to": "O",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "4 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "labelHalo": true,
      "id": "seg_diag_top"
    },
    {
      "from": "O",
      "to": "R",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_diag_bot"
    },
    {
      "from": "O",
      "to": "Q",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "7 cm",
      "labelOffset": {
        "dx": -4.0,
        "dy": 0.0
      },
      "labelHalo": true,
      "id": "seg_diag_right"
    },
    {
      "from": "T",
      "to": "O",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_diag_left"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "P",
        "Q",
        "R",
        "T"
      ],
      "fill": "rgba(16, 185, 129, 0.08)"
    }
  ],
  "angles": [
    {
      "vertex": "O",
      "ray1": "P",
      "ray2": "Q",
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
1. Double each half-diagonal to obtain the full diagonal lengths:
   $$d_1 = 2 \times 4$$
   $$d_1 = 8\text{ cm}$$
   $$d_2 = 2 \times 7$$
   $$d_2 = 14\text{ cm}$$
2. Substitute the full diagonals into the area formula:
   $$A = \dfrac{1}{2} \times 8 \times 14$$
   $$A = 56\text{ cm}^2$$

---

## Worked Example 3: Equating Both Area Formulas to Find Height
Rhombus $EFGJ$ has full diagonals $d_1 = 6\text{ cm}$, $d_2 = 8\text{ cm}$, and side length $s = 5\text{ cm}$. Calculate its perpendicular height $h$ (in $\text{cm}$).

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Rhombus EFGJ with side length 5 cm and unknown dashed perpendicular height h.",
  "points": {
    "E": {
      "x": 340.42,
      "y": 208.96,
      "label": "E",
      "labelOffset": {
        "dx": 15.4,
        "dy": 9.32
      },
      "showDot": true
    },
    "F": {
      "x": 162.19,
      "y": 208.96,
      "label": "F",
      "labelOffset": {
        "dx": -9.32,
        "dy": 15.4
      },
      "showDot": true
    },
    "G": {
      "x": 79.58,
      "y": 51.04,
      "label": "G",
      "labelOffset": {
        "dx": -15.4,
        "dy": -9.32
      },
      "showDot": true
    },
    "J": {
      "x": 257.81,
      "y": 51.04,
      "label": "J",
      "labelOffset": {
        "dx": 9.32,
        "dy": -15.4
      },
      "showDot": true
    },
    "F1": {
      "x": 257.81,
      "y": 208.96,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    }
  },
  "segments": [
    {
      "from": "F",
      "to": "E",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "5 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": 15.05
      },
      "id": "seg_base",
      "parallelMarkT": 0.2,
      "tickMarkT": 0.38
    },
    {
      "from": "F",
      "to": "G",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_side_right",
      "tickMarkT": 0.5
    },
    {
      "from": "G",
      "to": "J",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_top",
      "parallelMarkT": 0.39,
      "tickMarkT": 0.61
    },
    {
      "from": "E",
      "to": "J",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_side_left",
      "tickMarkT": 0.5
    },
    {
      "from": "J",
      "to": "F1",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "h",
      "labelOffset": {
        "dx": 14.0,
        "dy": 0.0
      },
      "labelHalo": true,
      "id": "seg_altitude"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "E",
        "F",
        "G",
        "J"
      ],
      "fill": "rgba(16, 185, 129, 0.08)"
    }
  ],
  "angles": [
    {
      "vertex": "F1",
      "ray1": "J",
      "ray2": "F",
      "kind": "right",
      "arcCount": 0,
      "radius": 12.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_right"
    }
  ]
}
```

**Solution:**
1. Find the area using the diagonals:
   $$A = \dfrac{1}{2} \times 6 \times 8$$
   $$A = 24\text{ cm}^2$$
2. Equate to $A = b \times h$ with $b = 5\text{ cm}$:
   $$24 = 5 \times h$$
   $$h = \dfrac{24}{5}$$
   $$h = 4{,}8\text{ cm}$$

---

## Worked Example 4: Rhombus + Pythagoras
Rhombus $KLMN$ has side $s = 13\text{ cm}$ and full diagonal $KM = 10\text{ cm}$. Use Pythagoras to find the second diagonal and calculate the area $A$ (in $\text{cm}^2$).

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Rhombus KLMN with side 13 cm, half-diagonal KO equal to 5 cm, and unknown half-diagonal x.",
  "points": {
    "K": {
      "x": 210.0,
      "y": 51.04,
      "label": "K",
      "labelOffset": {
        "dx": 0.0,
        "dy": -18.0
      },
      "showDot": true
    },
    "L": {
      "x": 322.45,
      "y": 130.0,
      "label": "L",
      "labelOffset": {
        "dx": 18.0,
        "dy": 0.0
      },
      "showDot": true
    },
    "M": {
      "x": 210.0,
      "y": 208.96,
      "label": "M",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.0
      },
      "showDot": true
    },
    "N": {
      "x": 97.55,
      "y": 130.0,
      "label": "N",
      "labelOffset": {
        "dx": -18.0,
        "dy": 0.0
      },
      "showDot": true
    },
    "O": {
      "x": 210.0,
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
      "from": "K",
      "to": "L",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "13 cm",
      "labelOffset": {
        "dx": 16.37,
        "dy": -23.31
      },
      "id": "seg_side_tr",
      "tickMarkT": 0.5
    },
    {
      "from": "L",
      "to": "M",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_side_br",
      "tickMarkT": 0.5
    },
    {
      "from": "M",
      "to": "N",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_side_bl",
      "tickMarkT": 0.5
    },
    {
      "from": "N",
      "to": "K",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_side_tl",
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
        "dx": 0.0,
        "dy": 0.0
      },
      "labelHalo": true,
      "id": "seg_diag_top"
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
      "id": "seg_diag_bot"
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
      "label": "x",
      "labelOffset": {
        "dx": -4.0,
        "dy": 0.0
      },
      "labelHalo": true,
      "id": "seg_diag_right"
    },
    {
      "from": "N",
      "to": "O",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_diag_left"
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
      "fill": "rgba(16, 185, 129, 0.08)"
    }
  ],
  "angles": [
    {
      "vertex": "O",
      "ray1": "K",
      "ray2": "L",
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
1. Halve diagonal $KM = 10\text{ cm}$ because diagonals of a rhombus bisect each other:
   $$KO = 5\text{ cm}$$
2. Apply Pythagoras in right-angled $\triangle KOL$ (diagonals meet at $90^\circ$):
   $$x^2 + 5^2 = 13^2 \quad (\text{Pythagoras})$$
   $$x^2 = 169 - 25$$
   $$x^2 = 144$$
   $$x = 12\text{ cm}$$
3. Double $x$ to obtain the full second diagonal $d_2$:
   $$d_2 = 2 \times 12$$
   $$d_2 = 24\text{ cm}$$
4. Calculate the area using both full diagonals:
   $$A = \dfrac{1}{2} \times 10 \times 24$$
   $$A = 120\text{ cm}^2$$

---

## Watch Out: Common Mistakes

### Trap 1: Using Half-Diagonals as Full Diagonals (or Squaring the Side)
In rhombus $PQRT$ below, the half-diagonals are $3\text{ cm}$ and $4\text{ cm}$, and the side is $5\text{ cm}$.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Rhombus PQRT with half-diagonals 3 cm and 4 cm and side length 5 cm.",
  "points": {
    "P": {
      "x": 210.0,
      "y": 51.04,
      "label": "P",
      "labelOffset": {
        "dx": 0.0,
        "dy": -18.0
      },
      "showDot": true
    },
    "Q": {
      "x": 335.25,
      "y": 130.0,
      "label": "Q",
      "labelOffset": {
        "dx": 18.0,
        "dy": 0.0
      },
      "showDot": true
    },
    "R": {
      "x": 210.0,
      "y": 208.96,
      "label": "R",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.0
      },
      "showDot": true
    },
    "T": {
      "x": 84.75,
      "y": 130.0,
      "label": "T",
      "labelOffset": {
        "dx": -18.0,
        "dy": 0.0
      },
      "showDot": true
    },
    "O": {
      "x": 210.0,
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
      "from": "P",
      "to": "Q",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "5 cm",
      "labelOffset": {
        "dx": 13.67,
        "dy": -21.68
      },
      "id": "seg_side_tr",
      "tickMarkT": 0.5
    },
    {
      "from": "Q",
      "to": "R",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_side_br",
      "tickMarkT": 0.5
    },
    {
      "from": "R",
      "to": "T",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_side_bl",
      "tickMarkT": 0.5
    },
    {
      "from": "T",
      "to": "P",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_side_tl",
      "tickMarkT": 0.5
    },
    {
      "from": "P",
      "to": "O",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "3 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "labelHalo": true,
      "id": "seg_diag_top"
    },
    {
      "from": "O",
      "to": "R",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_diag_bot"
    },
    {
      "from": "O",
      "to": "Q",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "4 cm",
      "labelOffset": {
        "dx": -4.0,
        "dy": 0.0
      },
      "labelHalo": true,
      "id": "seg_diag_right"
    },
    {
      "from": "T",
      "to": "O",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_diag_left"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "P",
        "Q",
        "R",
        "T"
      ],
      "fill": "rgba(16, 185, 129, 0.08)"
    }
  ],
  "angles": [
    {
      "vertex": "O",
      "ray1": "P",
      "ray2": "Q",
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

- **Wrong**: Substituting half-diagonals directly ($\dfrac{1}{2} \times 3 \times 4 = 6\text{ cm}^2$) or squaring the side ($5 \times 5 = 25\text{ cm}^2$).
- **Correct**: Double both half-diagonals first ($d_1 = 6\text{ cm}$, $d_2 = 8\text{ cm}$):
  $$A = \dfrac{1}{2} \times 6 \times 8$$
  $$A = 24\text{ cm}^2$$

### Trap 2: Forgetting to Double the Pythagoras Result (or Forgetting the $\dfrac{1}{2}$)
- Pythagoras inside one right-angled triangle gives only **half** of the second diagonal. Always multiply by $2$ before substituting into $A = \dfrac{1}{2} d_1 d_2$.
- Never omit the $\dfrac{1}{2}$ when multiplying the full diagonals.
