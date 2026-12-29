# Effect of Scaling 2D Dimensions on Perimeter and Area

## Why This Matters
Architects, printers, landscapers, and builders regularly enlarge or reduce scale plans of rooms, gardens, posters, and tiles. If you double the length and breadth of a patio, you need **twice** as much border edging, but **four times** as many tiles and **four times** as much paint. Understanding how scaling affects perimeter ($\times k$) differently from area ($\times k^2$) prevents costly budgeting mistakes.

---

## Key Vocabulary

- **Scale Factor ($k$)**: The positive number by which linear dimensions are multiplied ($k > 1$ enlarges a figure; $0 < k < 1$ reduces it).
- **Uniform Scaling**: Multiplying **every** linear dimension of a 2D figure (length, breadth, base, perpendicular height, or radius) by the same scale factor $k$.
- **Perimeter ($P$)**: The one-dimensional outer boundary length of a polygon (or **circumference** $C$ of a circle), measured in linear units ($\text{cm}$, $\text{m}$).
- **Area ($A$)**: The two-dimensional flat surface covered inside a figure, measured in square units ($\text{cm}^2$, $\text{m}^2$).
- **Percentage Increase**: The extra percentage above the original $100\%$, calculated as $(k^2 - 1) \times 100\%$ for uniform area enlargement.

---

## Core Concepts and Formulas

### 1. Uniform Scaling of All Dimensions
When **all** linear dimensions of a rectangle, triangle, parallelogram, or circle are multiplied by scale factor $k$:
- **Perimeter (1D)** scales linearly by $k$:
  $$P_{\text{new}} = k \times P$$
- **Area (2D)** scales by the square of the scale factor, $k^2$:
  $$A_{\text{new}} = k^2 \times A$$

### 2. Single-Dimension vs Both-Dimensions Scaling
- If **only one** dimension (base or height) is multiplied by $k$ while the other stays unchanged, area scales linearly by $k$: $A_{\text{new}} = k \times A$.
- If **only the length** of a rectangle is multiplied by $k$, the whole perimeter does **not** multiply by $k$ — substitute the new length and unchanged breadth directly: $P_{\text{new}} = 2(kl + w)$.

### 3. Independent Scale Factors and Finding $k$ From Area Ratio
- If one dimension is multiplied by $k_1$ and the perpendicular dimension by $k_2$:
  $$A_{\text{new}} = k_1 \times k_2 \times A$$
- If all dimensions scale uniformly by an unknown factor $k$, find $k$ from the area ratio:
  $$k = \sqrt{\dfrac{A_{\text{new}}}{A_{\text{old}}}}$$

### 4. Percentage Increase in Area and Scaled Budgets
- Enlarging all dimensions by $k > 1$ makes the new area $k^2 \times 100\%$ of the original, so the **percentage increase** is $(k^2 - 1) \times 100\%$ (doubling gives $300\%$, not $400\%$).
- Painting and tiling budgets depend on **area** ($\times k^2$); fencing and edging budgets depend on **perimeter** ($\times k$).

| Change to 2D Figure | Effect on Perimeter | Effect on Area |
| :--- | :--- | :--- |
| All dimensions $\times k$ | $\times k$ | $\times k^2$ |
| Only one dimension $\times k$ | Recalculate $2(kl + w)$ | $\times k$ |
| Length $\times k_1$, breadth $\times k_2$ | Recalculate $2(k_1 l + k_2 w)$ | $\times (k_1 \times k_2)$ |
| All dimensions $\times 2$ | Increases by $100\%$ | Increases by $300\%$ |

---

## Worked Example 1: Uniform Scaling of Perimeter
A rectangle has perimeter $P = 26\text{ cm}$. All its dimensions are multiplied by scale factor $k = 3$. Calculate the new perimeter $P_{\text{new}}$ (in $\text{cm}$).

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Original rectangle with perimeter 26 cm scaled uniformly by factor 3.",
  "points": {
    "P0": {
      "x": 84.0,
      "y": 184.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "P1": {
      "x": 156.0,
      "y": 184.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "P2": {
      "x": 156.0,
      "y": 128.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "P3": {
      "x": 84.0,
      "y": 128.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "Q0": {
      "x": 242.0,
      "y": 184.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "Q1": {
      "x": 340.0,
      "y": 184.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "Q2": {
      "x": 340.0,
      "y": 102.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "Q3": {
      "x": 242.0,
      "y": 102.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "AR1": {
      "x": 186.0,
      "y": 142.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "AR2": {
      "x": 218.0,
      "y": 142.0,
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
      "from": "P0",
      "to": "P1",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "b",
      "labelOffset": {
        "dx": 0.0,
        "dy": 16.0
      },
      "id": "seg_orig_len"
    },
    {
      "from": "P1",
      "to": "P2",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_orig_right"
    },
    {
      "from": "P3",
      "to": "P2",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_orig_top"
    },
    {
      "from": "P0",
      "to": "P3",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "h",
      "labelOffset": {
        "dx": -28.0,
        "dy": 0.0
      },
      "id": "seg_orig_wid"
    },
    {
      "from": "Q0",
      "to": "Q1",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "3b",
      "labelOffset": {
        "dx": 0.0,
        "dy": 16.0
      },
      "id": "seg_new_len"
    },
    {
      "from": "Q1",
      "to": "Q2",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "3h",
      "labelOffset": {
        "dx": 28.0,
        "dy": 0.0
      },
      "id": "seg_new_wid"
    },
    {
      "from": "Q3",
      "to": "Q2",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_new_top"
    },
    {
      "from": "Q0",
      "to": "Q3",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_new_left"
    },
    {
      "from": "AR1",
      "to": "AR2",
      "style": "solid",
      "arrows": "end",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_arrow"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "P0",
        "P1",
        "P2",
        "P3"
      ],
      "fill": "rgba(59, 130, 246, 0.09)"
    },
    {
      "vertices": [
        "Q0",
        "Q1",
        "Q2",
        "Q3"
      ],
      "fill": "rgba(16, 185, 129, 0.09)"
    }
  ],
  "angles": [
    {
      "vertex": "P0",
      "ray1": "P3",
      "ray2": "P1",
      "kind": "right",
      "arcCount": 0,
      "radius": 9.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_r1"
    },
    {
      "vertex": "Q0",
      "ray1": "Q3",
      "ray2": "Q1",
      "kind": "right",
      "arcCount": 0,
      "radius": 9.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_r2"
    }
  ],
  "captions": [
    {
      "x": 120.0,
      "y": 232.0,
      "text": "P = 26 cm"
    },
    {
      "x": 291.0,
      "y": 232.0,
      "text": "Scaled (x3)"
    }
  ]
}
```

**Solution:**
1. Perimeter is a one-dimensional length, so it scales linearly by $k$:
   $$P_{\text{new}} = k \times P$$
   $$P_{\text{new}} = 3 \times 26$$
   $$P_{\text{new}} = 78\text{ cm}$$

---

## Worked Example 2: Uniform Scaling of Area (Circle)
A circle has area $A = 20\text{ cm}^2$. Its radius is doubled ($k = 2$). Calculate the new area $A_{\text{new}}$ (in $\text{cm}^2$).

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Original circle with area 20 square cm with radius doubled.",
  "points": {
    "O1": {
      "x": 104.0,
      "y": 126.0,
      "label": "O",
      "labelOffset": {
        "dx": -14.0,
        "dy": 14.0
      },
      "showDot": true
    },
    "R1": {
      "x": 142.0,
      "y": 126.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "O2": {
      "x": 312.0,
      "y": 126.0,
      "label": "O'",
      "labelOffset": {
        "dx": -16.0,
        "dy": 14.0
      },
      "showDot": true
    },
    "R2": {
      "x": 368.0,
      "y": 126.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "AR1": {
      "x": 184.0,
      "y": 126.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "AR2": {
      "x": 222.0,
      "y": 126.0,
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
      "from": "O1",
      "to": "R1",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "r",
      "labelOffset": {
        "dx": 8.0,
        "dy": -18.0
      },
      "labelHalo": true,
      "id": "seg_orig_r"
    },
    {
      "from": "O2",
      "to": "R2",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "2r",
      "labelOffset": {
        "dx": 8.0,
        "dy": -18.0
      },
      "labelHalo": true,
      "id": "seg_new_r"
    },
    {
      "from": "AR1",
      "to": "AR2",
      "style": "solid",
      "arrows": "end",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_arrow"
    }
  ],
  "polygons": [],
  "angles": [],
  "dots": [
    {
      "x": 104.0,
      "y": 126.0,
      "r": 38.0,
      "fill": "rgba(59, 130, 246, 0.10)",
      "stroke": "#1d4ed8"
    },
    {
      "x": 312.0,
      "y": 126.0,
      "r": 56.0,
      "fill": "rgba(16, 185, 129, 0.12)",
      "stroke": "#047857"
    }
  ],
  "captions": [
    {
      "x": 104.0,
      "y": 222.0,
      "text": "A = 20 cm2"
    },
    {
      "x": 312.0,
      "y": 222.0,
      "text": "Scaled (x2)"
    }
  ]
}
```

**Solution:**
1. Area is two-dimensional, so doubling the radius multiplies area by $k^2$:
   $$A_{\text{new}} = k^2 \times A$$
   $$A_{\text{new}} = 2^2 \times 20$$
   $$A_{\text{new}} = 4 \times 20$$
   $$A_{\text{new}} = 80\text{ cm}^2$$

---

## Worked Example 3: Scaling Only One Dimension
A triangle has base $b = 10\text{ cm}$ and perpendicular height $h = 6\text{ cm}$. Only the base is tripled ($k = 3$), while the height stays $6\text{ cm}$. Calculate the new area $A_{\text{new}}$ (in $\text{cm}^2$).

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Triangle with base 10 cm and height 6 cm where only base is tripled to 30 cm.",
  "points": {
    "A1": {
      "x": 84.0,
      "y": 186.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "B1": {
      "x": 156.0,
      "y": 186.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "C1": {
      "x": 84.0,
      "y": 122.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "A2": {
      "x": 274.0,
      "y": 186.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "B2": {
      "x": 380.0,
      "y": 186.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "C2": {
      "x": 274.0,
      "y": 90.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "AR1": {
      "x": 186.0,
      "y": 146.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "AR2": {
      "x": 214.0,
      "y": 146.0,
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
      "from": "A1",
      "to": "B1",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "10 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": 16.0
      },
      "id": "seg_orig_base"
    },
    {
      "from": "A1",
      "to": "C1",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "6 cm",
      "labelOffset": {
        "dx": -28.0,
        "dy": 0.0
      },
      "id": "seg_orig_height"
    },
    {
      "from": "B1",
      "to": "C1",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_orig_hyp"
    },
    {
      "from": "A2",
      "to": "B2",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "30 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": 16.0
      },
      "id": "seg_new_base"
    },
    {
      "from": "A2",
      "to": "C2",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "6 cm",
      "labelOffset": {
        "dx": -28.0,
        "dy": 0.0
      },
      "id": "seg_new_height"
    },
    {
      "from": "B2",
      "to": "C2",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_new_hyp"
    },
    {
      "from": "AR1",
      "to": "AR2",
      "style": "solid",
      "arrows": "end",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_arrow"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "A1",
        "B1",
        "C1"
      ],
      "fill": "rgba(59, 130, 246, 0.10)"
    },
    {
      "vertices": [
        "A2",
        "B2",
        "C2"
      ],
      "fill": "rgba(16, 185, 129, 0.10)"
    }
  ],
  "angles": [
    {
      "vertex": "A1",
      "ray1": "C1",
      "ray2": "B1",
      "kind": "right",
      "arcCount": 0,
      "radius": 10.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_r1"
    },
    {
      "vertex": "A2",
      "ray1": "C2",
      "ray2": "B2",
      "kind": "right",
      "arcCount": 0,
      "radius": 10.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_r2"
    }
  ],
  "captions": [
    {
      "x": 120.0,
      "y": 232.0,
      "text": "Original"
    },
    {
      "x": 327.0,
      "y": 232.0,
      "text": "Base x3 only"
    }
  ]
}
```

**Solution:**
1. Calculate the original triangle area first:
   $$A = \dfrac{1}{2} \times 10 \times 6$$
   $$A = 30\text{ cm}^2$$
2. Because only the base changed by $3$ (not the height), multiply area by $3$:
   $$A_{\text{new}} = 3 \times 30$$
   $$A_{\text{new}} = 90\text{ cm}^2$$

---

## Worked Example 4: Independent Scale Factors Without Side Lengths
A rectangle has area $A = 24\text{ cm}^2$. Its length is tripled ($k_1 = 3$) and its breadth is doubled ($k_2 = 2$). Calculate the new area $A_{\text{new}}$ (in $\text{cm}^2$).

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Rectangle with area 24 square cm whose length is tripled and breadth is doubled.",
  "points": {
    "P0": {
      "x": 84.0,
      "y": 184.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "P1": {
      "x": 156.0,
      "y": 184.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "P2": {
      "x": 156.0,
      "y": 128.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "P3": {
      "x": 84.0,
      "y": 128.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "Q0": {
      "x": 242.0,
      "y": 184.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "Q1": {
      "x": 340.0,
      "y": 184.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "Q2": {
      "x": 340.0,
      "y": 102.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "Q3": {
      "x": 242.0,
      "y": 102.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "AR1": {
      "x": 186.0,
      "y": 142.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "AR2": {
      "x": 218.0,
      "y": 142.0,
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
      "from": "P0",
      "to": "P1",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "b",
      "labelOffset": {
        "dx": 0.0,
        "dy": 16.0
      },
      "id": "seg_orig_len"
    },
    {
      "from": "P1",
      "to": "P2",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_orig_right"
    },
    {
      "from": "P3",
      "to": "P2",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_orig_top"
    },
    {
      "from": "P0",
      "to": "P3",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "h",
      "labelOffset": {
        "dx": -28.0,
        "dy": 0.0
      },
      "id": "seg_orig_wid"
    },
    {
      "from": "Q0",
      "to": "Q1",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "3b",
      "labelOffset": {
        "dx": 0.0,
        "dy": 16.0
      },
      "id": "seg_new_len"
    },
    {
      "from": "Q1",
      "to": "Q2",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "2h",
      "labelOffset": {
        "dx": 28.0,
        "dy": 0.0
      },
      "id": "seg_new_wid"
    },
    {
      "from": "Q3",
      "to": "Q2",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_new_top"
    },
    {
      "from": "Q0",
      "to": "Q3",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_new_left"
    },
    {
      "from": "AR1",
      "to": "AR2",
      "style": "solid",
      "arrows": "end",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_arrow"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "P0",
        "P1",
        "P2",
        "P3"
      ],
      "fill": "rgba(59, 130, 246, 0.09)"
    },
    {
      "vertices": [
        "Q0",
        "Q1",
        "Q2",
        "Q3"
      ],
      "fill": "rgba(16, 185, 129, 0.09)"
    }
  ],
  "angles": [
    {
      "vertex": "P0",
      "ray1": "P3",
      "ray2": "P1",
      "kind": "right",
      "arcCount": 0,
      "radius": 9.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_r1"
    },
    {
      "vertex": "Q0",
      "ray1": "Q3",
      "ray2": "Q1",
      "kind": "right",
      "arcCount": 0,
      "radius": 9.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_r2"
    }
  ],
  "captions": [
    {
      "x": 120.0,
      "y": 232.0,
      "text": "A = 24 cm2"
    },
    {
      "x": 291.0,
      "y": 232.0,
      "text": "x3 and x2"
    }
  ]
}
```

**Solution:**
1. Multiply the two independent scale factors together ($3 \times 2 = 6$, never $3 + 2$):
   $$A_{\text{new}} = k_1 \times k_2 \times A$$
   $$A_{\text{new}} = 3 \times 2 \times 24$$
   $$A_{\text{new}} = 6 \times 24$$
   $$A_{\text{new}} = 144\text{ cm}^2$$

---

## Watch Out: Common Mistakes

### Trap 1: Confusing the New Area Factor With Percentage Increase
When all dimensions of a figure are doubled ($k = 2$), the new area is $4$ times the original ($400\%$), not a $400\%$ increase.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Rectangle doubled in both dimensions showing area becomes 4 times original (300% increase).",
  "points": {
    "P0": {
      "x": 84.0,
      "y": 184.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "P1": {
      "x": 156.0,
      "y": 184.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "P2": {
      "x": 156.0,
      "y": 128.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "P3": {
      "x": 84.0,
      "y": 128.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "Q0": {
      "x": 242.0,
      "y": 184.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "Q1": {
      "x": 340.0,
      "y": 184.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "Q2": {
      "x": 340.0,
      "y": 102.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "Q3": {
      "x": 242.0,
      "y": 102.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "AR1": {
      "x": 186.0,
      "y": 142.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": false
    },
    "AR2": {
      "x": 218.0,
      "y": 142.0,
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
      "from": "P0",
      "to": "P1",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "b",
      "labelOffset": {
        "dx": 0.0,
        "dy": 16.0
      },
      "id": "seg_orig_len"
    },
    {
      "from": "P1",
      "to": "P2",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_orig_right"
    },
    {
      "from": "P3",
      "to": "P2",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_orig_top"
    },
    {
      "from": "P0",
      "to": "P3",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "h",
      "labelOffset": {
        "dx": -28.0,
        "dy": 0.0
      },
      "id": "seg_orig_wid"
    },
    {
      "from": "Q0",
      "to": "Q1",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "2b",
      "labelOffset": {
        "dx": 0.0,
        "dy": 16.0
      },
      "id": "seg_new_len"
    },
    {
      "from": "Q1",
      "to": "Q2",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "2h",
      "labelOffset": {
        "dx": 28.0,
        "dy": 0.0
      },
      "id": "seg_new_wid"
    },
    {
      "from": "Q3",
      "to": "Q2",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_new_top"
    },
    {
      "from": "Q0",
      "to": "Q3",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_new_left"
    },
    {
      "from": "AR1",
      "to": "AR2",
      "style": "solid",
      "arrows": "end",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_arrow"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "P0",
        "P1",
        "P2",
        "P3"
      ],
      "fill": "rgba(59, 130, 246, 0.09)"
    },
    {
      "vertices": [
        "Q0",
        "Q1",
        "Q2",
        "Q3"
      ],
      "fill": "rgba(16, 185, 129, 0.09)"
    }
  ],
  "angles": [
    {
      "vertex": "P0",
      "ray1": "P3",
      "ray2": "P1",
      "kind": "right",
      "arcCount": 0,
      "radius": 9.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_r1"
    },
    {
      "vertex": "Q0",
      "ray1": "Q3",
      "ray2": "Q1",
      "kind": "right",
      "arcCount": 0,
      "radius": 9.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_r2"
    }
  ],
  "captions": [
    {
      "x": 120.0,
      "y": 232.0,
      "text": "Original (100%)"
    },
    {
      "x": 291.0,
      "y": 232.0,
      "text": "Scaled (x2)"
    }
  ]
}
```

- **Wrong**: Saying doubling all dimensions increases area by $400\%$ (or by $100\%$).
- **Correct**: Subtract the original $100\%$ from $k^2 \times 100\%$:
  $$\text{Increase} = (2^2 - 1) \times 100\%$$
  $$\text{Increase} = 3 \times 100\%$$
  $$\text{Increase} = 300\%$$

### Trap 2: Scaling Area Linearly or Scaling Perimeter by $k^2$
- **Wrong**: Multiplying area by $k$ when all dimensions scale by $k$, or multiplying perimeter by $k^2$.
- **Correct**: Perimeter and fencing costs scale by $k$; area and painting or tiling costs scale by $k^2$.
