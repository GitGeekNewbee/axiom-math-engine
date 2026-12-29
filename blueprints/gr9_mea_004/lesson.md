# Area and Perimeter of a Trapezium

## Why This Matters
Irrigation canals, bridge cross-sections, garden beds, and roof gables are shaped like **trapeziums**. Reading the **parallel-arrow markings** accurately — even when the trapezium is rotated onto its side — and using brackets carefully in $A = \dfrac{1}{2}(a + b)h$ prevents the most common measurement errors in Grade 9 examinations.

---

## Key Vocabulary

- **Trapezium**: A quadrilateral with **at least one pair of opposite sides parallel** (marked with matching parallel arrows).
- **Parallel Sides ($a$ and $b$)**: The two sides carrying matching parallel arrows. They may run horizontally or vertically when rotated.
- **Perpendicular Height ($h$)**: The perpendicular distance between the two parallel sides, marked with a $90^\circ$ right-angle square.
- **Right-Angled Trapezium**: A trapezium where one non-parallel side meets both parallel sides at $90^\circ$, so that side IS the height $h$.
- **Isosceles Trapezium**: A trapezium whose two non-parallel slant sides are equal in length (marked with matching tick marks).
- **Perimeter ($P$)**: The sum of all four outer sides ($P = a + b + s_1 + s_2$).

---

## Core Concepts and Formulas

### 1. Area of a Trapezium
Average the two parallel sides and multiply by the perpendicular distance between them:

$$A = \dfrac{1}{2}(a + b)h$$

- **Always add** the parallel sides inside brackets first (BODMAS) — never multiply $a \times b$ and never omit the brackets!
- **Always use perpendicular height $h$** (marked with $90^\circ$) — never use a slanted side $s$.

### 2. Rotated Trapeziums and Parallel Arrows
Do not assume the parallel sides are always at the top and bottom. If the parallel arrows sit on the **left and right vertical sides**, then those two vertical sides are $a$ and $b$, and the horizontal perpendicular distance between them is $h$.

### 3. Reverse-Solving and Pythagoras
- Double the area first to clear the fraction: $2A = (a + b)h$.
- When $h$ is unknown, drop a perpendicular altitude to cut off a right-angled triangle:
  - Right-angled trapezium: triangle base $= b - a$.
  - Isosceles trapezium: each end triangle base $= \dfrac{b - a}{2}$.

| Calculation | Formula | Key Reminder |
| :--- | :--- | :--- |
| Area | $A = \dfrac{1}{2}(a + b)h$ | Add $(a + b)$ inside brackets before multiplying |
| Perimeter | $P = a + b + s_1 + s_2$ | Convert all units first; ignore internal height $h$ |
| Missing height | $h = \dfrac{2A}{a + b}$ | Double area $A$ before dividing by $(a + b)$ |
| Missing parallel side | $b = \dfrac{2A}{h} - a$ | Find $(a + b)$ first, then subtract $a$ |

---

## Worked Example 1: Direct Area With Slant-Side Distractor
Trapezium $PQRT$ has parallel sides $a = 7\text{ cm}$ and $b = 13\text{ cm}$, dashed perpendicular height $h = 6\text{ cm}$, and slant side $s = 8\text{ cm}$. Calculate the area $A$ (in $\text{cm}^2$).

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Trapezium PQRT with parallel sides 7 cm and 13 cm, dashed perpendicular height 6 cm, and slant side 8 cm.",
  "points": {
    "P": {
      "x": 356.61,
      "y": 203.49,
      "label": "P",
      "labelOffset": {
        "dx": 14.71,
        "dy": 10.37
      },
      "showDot": true
    },
    "Q": {
      "x": 64.29,
      "y": 203.49,
      "label": "Q",
      "labelOffset": {
        "dx": -15.61,
        "dy": 8.97
      },
      "showDot": true
    },
    "R": {
      "x": 148.17,
      "y": 59.51,
      "label": "R",
      "labelOffset": {
        "dx": -8.97,
        "dy": -15.61
      },
      "showDot": true
    },
    "T": {
      "x": 305.2,
      "y": 59.51,
      "label": "T",
      "labelOffset": {
        "dx": 10.37,
        "dy": -14.71
      },
      "showDot": true
    },
    "F1": {
      "x": 305.2,
      "y": 203.49,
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
      "from": "Q",
      "to": "P",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "13 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": 15.05
      },
      "id": "seg_par_bottom",
      "parallelMarkT": 0.46
    },
    {
      "from": "R",
      "to": "T",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "7 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": -18.05
      },
      "id": "seg_par_top",
      "parallelMarkT": 0.5
    },
    {
      "from": "P",
      "to": "T",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_left"
    },
    {
      "from": "Q",
      "to": "R",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "8 cm",
      "labelOffset": {
        "dx": -25.24,
        "dy": -14.71
      },
      "id": "seg_right"
    },
    {
      "from": "T",
      "to": "F1",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "6 cm",
      "labelOffset": {
        "dx": -26.32,
        "dy": 0.0
      },
      "labelHalo": true,
      "id": "seg_altitude"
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
      "fill": "rgba(245, 158, 11, 0.08)"
    }
  ],
  "angles": [
    {
      "vertex": "F1",
      "ray1": "T",
      "ray2": "Q",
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
1. Write the trapezium area formula with brackets:
   $$A = \dfrac{1}{2}(a + b)h$$
2. Substitute parallel sides $7\text{ cm}$ and $13\text{ cm}$ and height $6\text{ cm}$ (ignore slant side $8\text{ cm}$):
   $$A = \dfrac{1}{2}(7 + 13) \times 6$$
3. Add inside the brackets first:
   $$A = \dfrac{1}{2} \times 20 \times 6$$
   $$A = 10 \times 6$$
   $$A = 60\text{ cm}^2$$

---

## Worked Example 2: Rotated Trapezium (Vertical Parallel Sides)
Rotated trapezium $KLMN$ has vertical parallel sides $a = 6\text{ cm}$ and $b = 12\text{ cm}$, horizontal perpendicular height $h = 5\text{ cm}$, and slant side $s = 7\text{ cm}$. Calculate the area $A$ (in $\text{cm}^2$).

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Rotated trapezium KLMN with vertical parallel sides 6 cm and 12 cm, horizontal perpendicular height 5 cm, and slant side 7 cm.",
  "points": {
    "K": {
      "x": 156.04,
      "y": 50.72,
      "label": "K",
      "labelOffset": {
        "dx": -11.42,
        "dy": -13.92
      },
      "showDot": true
    },
    "L": {
      "x": 156.04,
      "y": 208.64,
      "label": "L",
      "labelOffset": {
        "dx": -10.58,
        "dy": 14.56
      },
      "showDot": true
    },
    "M": {
      "x": 271.69,
      "y": 171.05,
      "label": "M",
      "labelOffset": {
        "dx": 14.56,
        "dy": 10.58
      },
      "showDot": true
    },
    "N": {
      "x": 271.69,
      "y": 73.77,
      "label": "N",
      "labelOffset": {
        "dx": 13.92,
        "dy": -11.42
      },
      "showDot": true
    },
    "F1": {
      "x": 156.04,
      "y": 73.77,
      "label": "",
      "labelOffset": {
        "dx": 16.0,
        "dy": 0.0
      },
      "showDot": false
    }
  },
  "segments": [
    {
      "from": "K",
      "to": "L",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "12 cm",
      "labelOffset": {
        "dx": -30.18,
        "dy": 0.0
      },
      "id": "seg_par_bottom",
      "parallelMarkT": 0.56
    },
    {
      "from": "N",
      "to": "M",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "6 cm",
      "labelOffset": {
        "dx": 26.32,
        "dy": 0.0
      },
      "id": "seg_par_top",
      "parallelMarkT": 0.5
    },
    {
      "from": "K",
      "to": "N",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_left"
    },
    {
      "from": "L",
      "to": "M",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "7 cm",
      "labelOffset": {
        "dx": 6.7,
        "dy": 20.61
      },
      "id": "seg_right"
    },
    {
      "from": "N",
      "to": "F1",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "5 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": 15.05
      },
      "labelHalo": true,
      "id": "seg_altitude"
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
      "fill": "rgba(245, 158, 11, 0.08)"
    }
  ],
  "angles": [
    {
      "vertex": "F1",
      "ray1": "N",
      "ray2": "L",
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
1. Follow the parallel arrows to identify $a = 6\text{ cm}$ and $b = 12\text{ cm}$, and the $90^\circ$ square for $h = 5\text{ cm}$.
2. Substitute into the area formula:
   $$A = \dfrac{1}{2}(6 + 12) \times 5$$
   $$A = \dfrac{1}{2} \times 18 \times 5$$
   $$A = 9 \times 5$$
   $$A = 45\text{ cm}^2$$

---

## Worked Example 3: Reverse-Solving an Unknown Parallel Side
Trapezium $DEFG$ has area $A = 88\text{ cm}^2$, perpendicular height $h = 8\text{ cm}$, and top parallel side $a = 7\text{ cm}$. Calculate bottom parallel side $b$ (in $\text{cm}$).

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Trapezium DEFG with top parallel side 7 cm, perpendicular height 8 cm, and unknown bottom parallel side b.",
  "points": {
    "D": {
      "x": 356.59,
      "y": 207.35,
      "label": "D",
      "labelOffset": {
        "dx": 14.49,
        "dy": 10.68
      },
      "showDot": true
    },
    "E": {
      "x": 64.26,
      "y": 207.35,
      "label": "E",
      "labelOffset": {
        "dx": -15.34,
        "dy": 9.42
      },
      "showDot": true
    },
    "F": {
      "x": 141.11,
      "y": 55.65,
      "label": "F",
      "labelOffset": {
        "dx": -9.42,
        "dy": -15.34
      },
      "showDot": true
    },
    "G": {
      "x": 309.5,
      "y": 55.65,
      "label": "G",
      "labelOffset": {
        "dx": 10.68,
        "dy": -14.49
      },
      "showDot": true
    },
    "F1": {
      "x": 309.5,
      "y": 207.35,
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
      "from": "E",
      "to": "D",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "b",
      "labelOffset": {
        "dx": 0.0,
        "dy": 15.05
      },
      "id": "seg_par_bottom",
      "parallelMarkT": 0.47
    },
    {
      "from": "F",
      "to": "G",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "7 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": -18.05
      },
      "id": "seg_par_top",
      "parallelMarkT": 0.5
    },
    {
      "from": "D",
      "to": "G",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_left"
    },
    {
      "from": "E",
      "to": "F",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_right"
    },
    {
      "from": "G",
      "to": "F1",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "8 cm",
      "labelOffset": {
        "dx": -26.32,
        "dy": 0.0
      },
      "labelHalo": true,
      "id": "seg_altitude"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "D",
        "E",
        "F",
        "G"
      ],
      "fill": "rgba(245, 158, 11, 0.08)"
    }
  ],
  "angles": [
    {
      "vertex": "F1",
      "ray1": "G",
      "ray2": "E",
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
1. Substitute into the area formula:
   $$88 = \dfrac{1}{2}(7 + b) \times 8$$
2. Simplify $\dfrac{1}{2} \times 8 = 4$:
   $$88 = 4(7 + b)$$
3. Divide both sides by $4$:
   $$7 + b = 22$$
4. Subtract $7$ to isolate $b$:
   $$b = 22 - 7$$
   $$b = 15\text{ cm}$$

---

## Worked Example 4: Isosceles Trapezium + Pythagoras
Isosceles trapezium $PQRT$ has parallel sides $a = 8\text{ cm}$ and $b = 18\text{ cm}$, and equal slant sides $s = 13\text{ cm}$. Drop a perpendicular altitude to find $h$ by Pythagoras, then calculate the area $A$ (in $\text{cm}^2$).

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Isosceles trapezium PQRT with parallel sides 8 cm and 18 cm, equal slant sides 13 cm, and dashed unknown height h.",
  "points": {
    "P": {
      "x": 63.26,
      "y": 204.35,
      "label": "P",
      "labelOffset": {
        "dx": -15.05,
        "dy": 9.88
      },
      "showDot": true
    },
    "Q": {
      "x": 355.58,
      "y": 204.35,
      "label": "Q",
      "labelOffset": {
        "dx": 15.05,
        "dy": 9.88
      },
      "showDot": true
    },
    "R": {
      "x": 292.51,
      "y": 58.66,
      "label": "R",
      "labelOffset": {
        "dx": 9.88,
        "dy": -15.05
      },
      "showDot": true
    },
    "T": {
      "x": 126.33,
      "y": 58.66,
      "label": "T",
      "labelOffset": {
        "dx": -9.88,
        "dy": -15.05
      },
      "showDot": true
    },
    "F1": {
      "x": 126.33,
      "y": 204.35,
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
      "from": "P",
      "to": "Q",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "18 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": 15.05
      },
      "id": "seg_par_bottom",
      "parallelMarkT": 0.56
    },
    {
      "from": "T",
      "to": "R",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "8 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": -18.05
      },
      "id": "seg_par_top",
      "parallelMarkT": 0.5
    },
    {
      "from": "P",
      "to": "T",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_left",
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
      "label": "13 cm",
      "labelOffset": {
        "dx": 30.04,
        "dy": -13.0
      },
      "id": "seg_right",
      "tickMarkT": 0.5
    },
    {
      "from": "T",
      "to": "F1",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "h",
      "labelOffset": {
        "dx": -14.0,
        "dy": 0.0
      },
      "labelHalo": true,
      "id": "seg_altitude"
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
      "fill": "rgba(245, 158, 11, 0.08)"
    }
  ],
  "angles": [
    {
      "vertex": "F1",
      "ray1": "T",
      "ray2": "Q",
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
1. Because the trapezium is isosceles, the excess base splits equally at both ends:
   $$\text{Triangle base} = \dfrac{18 - 8}{2}$$
   $$\text{Triangle base} = 5\text{ cm}$$
2. Apply Pythagoras in the right-angled triangle:
   $$h^2 + 5^2 = 13^2 \quad (\text{Pythagoras})$$
   $$h^2 = 169 - 25$$
   $$h^2 = 144$$
   $$h = 12\text{ cm}$$
3. Substitute $a = 8\text{ cm}$, $b = 18\text{ cm}$, and $h = 12\text{ cm}$ into the area formula:
   $$A = \dfrac{1}{2}(8 + 18) \times 12$$
   $$A = 13 \times 12$$
   $$A = 156\text{ cm}^2$$

---

## Watch Out: Common Mistakes

### Trap 1: Multiplying Parallel Sides or Forgetting Brackets
In right-angled trapezium $KLMN$ below, $a = 6\text{ cm}$, $b = 14\text{ cm}$, $h = 5\text{ cm}$, and slant side $s = 9\text{ cm}$.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Right-angled trapezium KLMN with parallel sides 6 cm and 14 cm, perpendicular side 5 cm, and slant side 9 cm.",
  "points": {
    "K": {
      "x": 75.88,
      "y": 207.79,
      "label": "K",
      "labelOffset": {
        "dx": -12.73,
        "dy": 12.73
      },
      "showDot": true
    },
    "L": {
      "x": 368.2,
      "y": 207.79,
      "label": "L",
      "labelOffset": {
        "dx": 16.08,
        "dy": 8.08
      },
      "showDot": true
    },
    "M": {
      "x": 252.47,
      "y": 52.21,
      "label": "M",
      "labelOffset": {
        "dx": 8.08,
        "dy": -16.08
      },
      "showDot": true
    },
    "N": {
      "x": 75.88,
      "y": 52.21,
      "label": "N",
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
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "14 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.05
      },
      "id": "seg_par_bottom",
      "parallelMarkT": 0.5
    },
    {
      "from": "N",
      "to": "M",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "6 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": -18.05
      },
      "id": "seg_par_top",
      "parallelMarkT": 0.5
    },
    {
      "from": "K",
      "to": "N",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "5 cm",
      "labelOffset": {
        "dx": -26.32,
        "dy": 0.0
      },
      "id": "seg_left"
    },
    {
      "from": "L",
      "to": "M",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "9 cm",
      "labelOffset": {
        "dx": 23.19,
        "dy": -17.25
      },
      "id": "seg_right"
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
      "fill": "rgba(245, 158, 11, 0.08)"
    }
  ],
  "angles": [
    {
      "vertex": "K",
      "ray1": "N",
      "ray2": "L",
      "kind": "right",
      "arcCount": 0,
      "radius": 12.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_right_left"
    }
  ]
}
```

- **Wrong (multiplying $a$ and $b$)**: $\dfrac{1}{2} \times 6 \times 14 \times 5 = 210\text{ cm}^2$.
- **Wrong (forgetting brackets)**: $\dfrac{1}{2} \times 6 + 14 \times 5 = 73\text{ cm}^2$.
- **Wrong (using slant side $9\text{ cm}$)**: $\dfrac{1}{2}(6 + 14) \times 9 = 90\text{ cm}^2$.
- **Correct**: Add $(a + b)$ inside brackets first, then multiply by perpendicular height $5\text{ cm}$ and halve:
  $$A = \dfrac{1}{2}(6 + 14) \times 5$$
  $$A = 10 \times 5$$
  $$A = 50\text{ cm}^2$$

### Trap 2: Forgetting the $\dfrac{1}{2}$ Factor
- Without $\dfrac{1}{2}$, $(a + b)h$ gives the area of **two** identical trapeziums placed together. Always halve $(a + b)h$.
