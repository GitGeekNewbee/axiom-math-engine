# Area and Perimeter of a Parallelogram

## Why This Matters
Builders, tilers, and landscape designers often work with slanted patios, paving strips, and roof panels shaped like **parallelograms**. Understanding why a parallelogram's area depends on its **perpendicular height** (and never its slanted side) lets you calculate exact surface areas, paving costs, and border lengths accurately.

---

## Key Vocabulary

- **Parallelogram**: A four-sided figure (quadrilateral) with two pairs of opposite sides parallel and equal in length.
- **Base ($b$)**: Any chosen outer side of the parallelogram on which the perpendicular height stands.
- **Perpendicular Height ($h$)**: The shortest distance between two parallel bases, meeting the base (or its dashed extension) at a $90^\circ$ right angle.
- **Slant Side ($s$)**: The slanted outer edge adjacent to the base. It is used for **perimeter**, never for **area**.
- **Perimeter ($P$)**: The total distance around the four outer edges of the shape, measured in linear units ($\text{mm}$, $\text{cm}$, $\text{m}$).
- **Area ($A$)**: The amount of flat surface covered inside the shape, measured in square units ($\text{mm}^2$, $\text{cm}^2$, $\text{m}^2$).

---

## Core Concepts and Formulas

### 1. Area of a Parallelogram
If you slice off the right-angled triangle at one end of a parallelogram and slide it to the opposite end, it forms a rectangle with the same base $b$ and perpendicular height $h$:

$$A = b \times h$$

- Always look for the **$90^\circ$ right-angle square** to locate $h$.
- The perpendicular height may be drawn **inside** the parallelogram or **outside** on a dashed base extension.

### 2. Perimeter of a Parallelogram
Opposite sides of a parallelogram are equal, so:

$$P = 2(b + s)$$

- Use only the **outer** sides $b$ and $s$. Never include the internal dashed height $h$ in the perimeter.

### 3. Unit Conversion Before Substituting
Never mix millimetres, centimetres, and metres in the same formula:
- $10\text{ mm} = 1\text{ cm}$ (divide by $10$ to convert $\text{mm}$ to $\text{cm}$)
- $100\text{ cm} = 1\text{ m}$ (divide by $100$ to convert $\text{cm}$ to $\text{m}$)

### 4. Reverse-Solving and Two-Altitude Equivalence
- To find a missing height or base from a given area $A$, divide: $h = \dfrac{A}{b}$ or $b = \dfrac{A}{h}$.
- Because one parallelogram has only one area, its two base-height pairs satisfy $b_1 \times h_1 = b_2 \times h_2$.

| Calculation | Formula | Key Reminder |
| :--- | :--- | :--- |
| Area | $A = b \times h$ | Use perpendicular height $h$ ($90^\circ$), not slant side $s$ |
| Perimeter | $P = 2(b + s)$ | Add outer sides only; ignore internal height $h$ |
| Missing height | $h = \dfrac{A}{b}$ | Divide area by base (never multiply) |
| Two altitudes | $b_1 \times h_1 = b_2 \times h_2$ | Both base-height pairs produce the same area |

---

## Worked Example 1: Direct Area With Slant-Side Distractor
Parallelogram $PQRT$ has base $b = 11\text{ cm}$, internal perpendicular height $h = 4\text{ cm}$, and slant side $s = 6\text{ cm}$. Calculate the area $A$ (in $\text{cm}^2$).

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Parallelogram PQRT with base 11 cm, internal perpendicular height 4 cm, and slant side 6 cm.",
  "points": {
    "P": {
      "x": 63.85,
      "y": 192.84,
      "label": "P",
      "labelOffset": {
        "dx": -15.44,
        "dy": 9.25
      },
      "showDot": true
    },
    "Q": {
      "x": 288.87,
      "y": 192.84,
      "label": "Q",
      "labelOffset": {
        "dx": 9.25,
        "dy": 15.44
      },
      "showDot": true
    },
    "R": {
      "x": 356.16,
      "y": 67.17,
      "label": "R",
      "labelOffset": {
        "dx": 15.44,
        "dy": -9.25
      },
      "showDot": true
    },
    "T": {
      "x": 131.14,
      "y": 67.17,
      "label": "T",
      "labelOffset": {
        "dx": -9.25,
        "dy": -15.44
      },
      "showDot": true
    },
    "F1": {
      "x": 131.14,
      "y": 192.84,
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
      "label": "11 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": 15.05
      },
      "id": "seg_base",
      "parallelMarkT": 0.61
    },
    {
      "from": "Q",
      "to": "R",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 2,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "6 cm",
      "labelOffset": {
        "dx": 25.78,
        "dy": 13.81
      },
      "id": "seg_slant_right",
      "parallelMarkT": 0.5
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
      "label": null,
      "labelOffset": null,
      "id": "seg_top",
      "parallelMarkT": 0.5
    },
    {
      "from": "P",
      "to": "T",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 2,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_slant_left",
      "parallelMarkT": 0.5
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
      "label": "4 cm",
      "labelOffset": {
        "dx": 26.32,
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
      "fill": "rgba(59, 130, 246, 0.08)"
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
1. Identify the base $b = 11\text{ cm}$ and perpendicular height $h = 4\text{ cm}$ (marked with the $90^\circ$ square). Ignore slant side $s = 6\text{ cm}$.
2. Substitute into the area formula:
   $$A = b \times h$$
   $$A = 11 \times 4$$
   $$A = 44\text{ cm}^2$$

---

## Worked Example 2: External Height and Unit Conversion
Parallelogram $DEFG$ has base $b = 12\text{ cm}$, external perpendicular height $h = 50\text{ mm}$, and slant side $s = 7\text{ cm}$. Calculate the area $A$ (in $\text{cm}^2$).

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Parallelogram DEFG with base 12 cm, external perpendicular height 50 mm, and slant side 7 cm.",
  "points": {
    "D": {
      "x": 67.03,
      "y": 207.69,
      "label": "D",
      "labelOffset": {
        "dx": -15.51,
        "dy": 9.13
      },
      "showDot": true
    },
    "E": {
      "x": 227.1,
      "y": 207.69,
      "label": "E",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.0
      },
      "showDot": true
    },
    "F": {
      "x": 314.79,
      "y": 49.77,
      "label": "F",
      "labelOffset": {
        "dx": 12.73,
        "dy": -12.73
      },
      "showDot": true
    },
    "G": {
      "x": 154.72,
      "y": 49.77,
      "label": "G",
      "labelOffset": {
        "dx": -9.13,
        "dy": -15.51
      },
      "showDot": true
    },
    "F1": {
      "x": 314.79,
      "y": 207.69,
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
      "from": "D",
      "to": "E",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "12 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.05
      },
      "id": "seg_base",
      "parallelMarkT": 0.5
    },
    {
      "from": "E",
      "to": "F",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 2,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "7 cm",
      "labelOffset": {
        "dx": 18.28,
        "dy": 27.31
      },
      "id": "seg_slant_right",
      "parallelMarkT": 0.5
    },
    {
      "from": "G",
      "to": "F",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_top",
      "parallelMarkT": 0.5
    },
    {
      "from": "D",
      "to": "G",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 2,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_slant_left",
      "parallelMarkT": 0.5
    },
    {
      "from": "E",
      "to": "F1",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_ext_base"
    },
    {
      "from": "F",
      "to": "F1",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "50 mm",
      "labelOffset": {
        "dx": 33.08,
        "dy": 0.0
      },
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
      "fill": "rgba(59, 130, 246, 0.08)"
    }
  ],
  "angles": [
    {
      "vertex": "F1",
      "ray1": "F",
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
1. Convert the perpendicular height from millimetres to centimetres:
   $$50\text{ mm} = 5\text{ cm}$$
2. Substitute matching centimetre values into the area formula:
   $$A = b \times h$$
   $$A = 12 \times 5$$
   $$A = 60\text{ cm}^2$$

---

## Worked Example 3: Two-Altitude Equivalence
Parallelogram $KLMN$ has base $15\text{ cm}$ with perpendicular height $6\text{ cm}$, and slant base $10\text{ cm}$ with unknown perpendicular height $x$. Calculate $x$ (in $\text{cm}$).

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Parallelogram KLMN with base 15 cm, first height 6 cm, second base 10 cm, and unknown height x.",
  "points": {
    "K": {
      "x": 63.2,
      "y": 200.44,
      "label": "K",
      "labelOffset": {
        "dx": -15.29,
        "dy": 9.5
      },
      "showDot": true
    },
    "L": {
      "x": 285.96,
      "y": 200.44,
      "label": "L",
      "labelOffset": {
        "dx": 9.5,
        "dy": 15.29
      },
      "showDot": true
    },
    "M": {
      "x": 355.52,
      "y": 59.56,
      "label": "M",
      "labelOffset": {
        "dx": 15.29,
        "dy": -9.5
      },
      "showDot": true
    },
    "N": {
      "x": 132.77,
      "y": 59.56,
      "label": "N",
      "labelOffset": {
        "dx": -9.5,
        "dy": -15.29
      },
      "showDot": true
    },
    "F1": {
      "x": 132.77,
      "y": 200.44,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "F2": {
      "x": 311.87,
      "y": 147.98,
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
      "from": "K",
      "to": "L",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "15 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": 15.05
      },
      "id": "seg_base",
      "parallelMarkT": 0.62
    },
    {
      "from": "L",
      "to": "M",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 2,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "10 cm",
      "labelOffset": {
        "dx": 29.33,
        "dy": 14.48
      },
      "id": "seg_slant_right",
      "parallelMarkT": 0.67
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
      "label": null,
      "labelOffset": null,
      "id": "seg_top",
      "parallelMarkT": 0.5
    },
    {
      "from": "K",
      "to": "N",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 2,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_slant_left",
      "parallelMarkT": 0.5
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
      "label": "6 cm",
      "labelOffset": {
        "dx": 26.32,
        "dy": 0.0
      },
      "labelHalo": true,
      "id": "seg_altitude"
    },
    {
      "from": "N",
      "to": "F2",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "x",
      "labelOffset": {
        "dx": 7.92,
        "dy": -16.04
      },
      "labelHalo": true,
      "id": "seg_altitude_2"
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
      "fill": "rgba(59, 130, 246, 0.08)"
    }
  ],
  "angles": [
    {
      "vertex": "F1",
      "ray1": "N",
      "ray2": "L",
      "kind": "right",
      "arcCount": 0,
      "radius": 11.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_right"
    },
    {
      "vertex": "F2",
      "ray1": "N",
      "ray2": "L",
      "kind": "right",
      "arcCount": 0,
      "radius": 11.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_right_2"
    }
  ]
}
```

**Solution:**
1. Calculate the area using the first base and its matching height:
   $$A = 15 \times 6$$
   $$A = 90\text{ cm}^2$$
2. Use the same area with the second base $10\text{ cm}$:
   $$90 = 10 \times x$$
   $$x = \dfrac{90}{10}$$
   $$x = 9\text{ cm}$$

---

## Worked Example 4: Using Pythagoras to Find Height First
Parallelogram $PQRT$ has base $b = 14\text{ cm}$, slant side $s = 13\text{ cm}$, and a horizontal right-triangle leg of $5\text{ cm}$ under the altitude. Use Pythagoras to find $h$, then calculate the area $A$ (in $\text{cm}^2$).

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Parallelogram PQRT with base 14 cm, slant side 13 cm, horizontal right-triangle leg 5 cm, and unknown height h.",
  "points": {
    "P": {
      "x": 63.84,
      "y": 193.59,
      "label": "P",
      "labelOffset": {
        "dx": -15.35,
        "dy": 9.4
      },
      "showDot": true
    },
    "Q": {
      "x": 292.68,
      "y": 193.59,
      "label": "Q",
      "labelOffset": {
        "dx": 9.4,
        "dy": 15.35
      },
      "showDot": true
    },
    "R": {
      "x": 356.16,
      "y": 69.11,
      "label": "R",
      "labelOffset": {
        "dx": 15.35,
        "dy": -9.4
      },
      "showDot": true
    },
    "T": {
      "x": 127.32,
      "y": 69.11,
      "label": "T",
      "labelOffset": {
        "dx": -9.4,
        "dy": -15.35
      },
      "showDot": true
    },
    "F1": {
      "x": 127.32,
      "y": 193.59,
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
      "label": null,
      "labelOffset": null,
      "id": "seg_base",
      "parallelMarkT": 0.6
    },
    {
      "from": "Q",
      "to": "R",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 2,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_slant_right",
      "parallelMarkT": 0.5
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
      "label": "14 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": -18.05
      },
      "id": "seg_top",
      "parallelMarkT": 0.5
    },
    {
      "from": "P",
      "to": "T",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 2,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "13 cm",
      "labelOffset": {
        "dx": -29.12,
        "dy": -14.85
      },
      "id": "seg_slant_left",
      "parallelMarkT": 0.5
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
    },
    {
      "from": "P",
      "to": "F1",
      "style": "solid",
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
      "id": "seg_base_leg"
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
      "fill": "rgba(59, 130, 246, 0.08)"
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
1. Apply the Theorem of Pythagoras in the right-angled triangle:
   $$h^2 + 5^2 = 13^2 \quad (\text{Pythagoras})$$
   $$h^2 = 169 - 25$$
   $$h^2 = 144$$
   $$h = 12\text{ cm}$$
2. Multiply the full base $14\text{ cm}$ by the perpendicular height $12\text{ cm}$:
   $$A = 14 \times 12$$
   $$A = 168\text{ cm}^2$$

---

## Watch Out: Common Mistakes

### Trap 1: Using the Slant Side Instead of Perpendicular Height
In parallelogram $DEFG$ below, learners often multiply $10 \times 8 = 80\text{ cm}^2$ by mistake.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Parallelogram DEFG with base 10 cm, perpendicular height 5 cm, and slant side distractor 8 cm.",
  "points": {
    "D": {
      "x": 63.84,
      "y": 196.48,
      "label": "D",
      "labelOffset": {
        "dx": -15.49,
        "dy": 9.16
      },
      "showDot": true
    },
    "E": {
      "x": 283.03,
      "y": 196.48,
      "label": "E",
      "labelOffset": {
        "dx": 9.16,
        "dy": 15.49
      },
      "showDot": true
    },
    "F": {
      "x": 356.16,
      "y": 63.52,
      "label": "F",
      "labelOffset": {
        "dx": 15.49,
        "dy": -9.16
      },
      "showDot": true
    },
    "G": {
      "x": 136.98,
      "y": 63.52,
      "label": "G",
      "labelOffset": {
        "dx": -9.16,
        "dy": -15.49
      },
      "showDot": true
    },
    "F1": {
      "x": 136.98,
      "y": 196.48,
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
      "from": "D",
      "to": "E",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "10 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": 15.05
      },
      "id": "seg_base",
      "parallelMarkT": 0.63
    },
    {
      "from": "E",
      "to": "F",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 2,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "8 cm",
      "labelOffset": {
        "dx": 25.62,
        "dy": 14.09
      },
      "id": "seg_slant_right",
      "parallelMarkT": 0.5
    },
    {
      "from": "G",
      "to": "F",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_top",
      "parallelMarkT": 0.5
    },
    {
      "from": "D",
      "to": "G",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 2,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_slant_left",
      "parallelMarkT": 0.5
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
      "label": "5 cm",
      "labelOffset": {
        "dx": 26.32,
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
      "fill": "rgba(59, 130, 246, 0.08)"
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

- **Wrong**: Multiplying base by slant side ($10 \times 8 = 80\text{ cm}^2$).
- **Correct**: Always find the dashed line with the $90^\circ$ right-angle marker:
  $$A = 10 \times 5$$
  $$A = 50\text{ cm}^2$$

### Trap 2: Confusing Perimeter and Area (or Forgetting Unit Conversions)
- **Perimeter** measures the outer border ($P = 2(b + s)$) in linear units ($\text{cm}$ or $\text{m}$).
- **Area** measures the interior surface ($A = b \times h$) in square units ($\text{cm}^2$ or $\text{m}^2$).
- Always check whether all lengths share the same unit before calculating.
