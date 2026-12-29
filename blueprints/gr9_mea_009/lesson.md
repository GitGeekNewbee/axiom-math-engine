# Pythagoras in Composite 2D Figures and Measurement

## Why This Matters
Real-world buildings, roof trusses, sports fields, radio masts, and sheet-metal cut-outs rarely consist of a single isolated triangle. Engineers and surveyors link multiple right-angled triangles together, calculate missing outer boundaries, find altitudes of symmetrical shapes, and keep exact square roots through intermediate steps before rounding once at the end.

---

## Key Vocabulary

- **Composite 2D Figure**: A flat shape formed by joining two or more basic shapes (such as rectangles and triangles) or by cutting one shape out of another.
- **Bridge Side**: A shared internal edge connecting two adjacent right-angled triangles; solving for it unlocks the second triangle.
- **Internal Seam**: A dashed interior line where two sub-shapes meet. It is used to calculate area or missing lengths, **never** added to the outer perimeter.
- **Perpendicular Altitude**: A $90^\circ$ height segment; in an isosceles triangle, the altitude from the apex bisects (halves) the base.
- **Exact Surd Intermediate**: Keeping a non-integer square root such as $\sqrt{45}$ unrounded during intermediate steps so rounding happens only once at the end.

---

## Core Concepts and Formulas

### 1. Back-to-Back Right-Angled Triangles (Bridge Chains)
Start in the right-angled triangle with **two known sides**:
- Find a **hypotenuse** by adding squares: $c^2 = a^2 + b^2 \quad (\text{Pythagoras})$.
- Find a **shorter side** by subtracting squares: $a^2 = c^2 - b^2 \quad (\text{Pythagoras})$.
- Carry the bridge length into the second triangle to solve for the final unknown side.

### 2. Composite Perimeter and Isosceles Triangle Area
- **Composite perimeter**: Calculate any missing slanted outer edge using Pythagoras, then add **only the outer boundary edges** (never include dashed internal seams).
- **Isosceles triangle area**: Halve the full base first ($m = \dfrac{B}{2}$), find altitude $h$ from $h^2 = s^2 - m^2 \quad (\text{Pythagoras})$, then compute $A = \dfrac{1}{2}Bh$.

### 3. Shaded Cut-Outs and Unrounded Surd Intermediates
- Compute $A_{\text{shaded}} = A_{\text{outer}} - A_{\text{cut-out}}$.
- Keep non-integer square roots exact (unrounded) until the very last calculation, then round once to $2$ decimal places (`ROUND_HALF_UP`) using a South African decimal comma ($,$).

### 4. Contextual 2D Measurement Problems
- **Shifted ladders**: The ladder length stays constant as the hypotenuse in both right-angled triangles.
- **Field shortcuts**: Compare walking along two adjacent sides ($L + W$) with walking diagonally ($\sqrt{L^2 + W^2}$).
- **Guy-wire masts**: Apply Pythagoras separately to the left and right triangles sharing the vertical mast height.

| Problem Type | First Step | Key Guard |
| :--- | :--- | :--- |
| Back-to-back triangles | Solve triangle with 2 known sides for bridge $y$ | Subtract when finding a shorter side |
| Composite perimeter | Use Pythagoras for missing outer edge | Exclude dashed internal seams |
| Isosceles triangle area | Halve full base: $m = B \div 2$ | Never substitute full base $B$ into Pythagoras |
| Shaded cut-out (surd) | Keep $\sqrt{\cdot}$ exact until final step | Round once to $2$ decimal places (decimal comma) |

---

## Worked Example 1: Back-to-Back Right-Angled Triangles
In composite figure $PQRT$, $\angle Q = 90^\circ$ and $\angle R = 90^\circ$. Given $PQ = 4\text{ cm}$, $QR = 3\text{ cm}$, and $RT = 12\text{ cm}$, use bridge side $PR = y$ to calculate $PT = x$ (in $\text{cm}$).

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Joined right-angled triangles PQR and PRT sharing bridge side PR = y, with PQ = 4 cm, QR = 3 cm, RT = 12 cm, and unknown PT = x.",
  "points": {
    "P": {
      "x": 142.67,
      "y": 210.29,
      "label": "P",
      "labelOffset": {
        "dx": -14.62,
        "dy": 10.5
      },
      "showDot": true
    },
    "Q": {
      "x": 251.78,
      "y": 210.29,
      "label": "Q",
      "labelOffset": {
        "dx": 12.73,
        "dy": 12.73
      },
      "showDot": true
    },
    "R": {
      "x": 251.78,
      "y": 119.92,
      "label": "R",
      "labelOffset": {
        "dx": 16.93,
        "dy": -6.1
      },
      "showDot": true
    },
    "T": {
      "x": 195.85,
      "y": 52.36,
      "label": "T",
      "labelOffset": {
        "dx": -3.28,
        "dy": -17.7
      },
      "showDot": true
    }
  },
  "segments": [
    {
      "from": "Q",
      "to": "R",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "3 cm",
      "labelOffset": {
        "dx": 26.32,
        "dy": 0.0
      },
      "id": "seg_t1_leg1"
    },
    {
      "from": "Q",
      "to": "P",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "4 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": 15.05
      },
      "id": "seg_t1_leg2"
    },
    {
      "from": "P",
      "to": "R",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "y",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "labelHalo": true,
      "id": "seg_bridge"
    },
    {
      "from": "R",
      "to": "T",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "12 cm",
      "labelOffset": {
        "dx": 24.36,
        "dy": -20.17
      },
      "id": "seg_t2_leg"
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
      "label": "x",
      "labelOffset": {
        "dx": -14.78,
        "dy": -4.98
      },
      "id": "seg_t2_hyp"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "P",
        "Q",
        "R"
      ],
      "fill": "rgba(59, 130, 246, 0.08)"
    },
    {
      "vertices": [
        "P",
        "R",
        "T"
      ],
      "fill": "rgba(16, 185, 129, 0.08)"
    }
  ],
  "angles": [
    {
      "vertex": "Q",
      "ray1": "R",
      "ray2": "P",
      "kind": "right",
      "arcCount": 0,
      "radius": 11.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_right_1"
    },
    {
      "vertex": "R",
      "ray1": "P",
      "ray2": "T",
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
1. Find bridge side $PR = y$ in $\triangle PQR$:
   $$y^2 = 3^2 + 4^2 \quad (\text{Pythagoras})$$
   $$y^2 = 25$$
   $$y = 5\text{ cm}$$
2. Carry $y = 5\text{ cm}$ into $\triangle PRT$:
   $$x^2 = 5^2 + 12^2 \quad (\text{Pythagoras})$$
   $$x^2 = 169$$
   $$x = 13\text{ cm}$$

---

## Worked Example 2: Composite Perimeter Without Internal Seam
Composite figure $PQRTU$ joins rectangle $PQRT$ ($PQ = 11\text{ cm}$, $PT = 8\text{ cm}$) to right-angled $\triangle QRU$ ($QU = 6\text{ cm}$) along dashed internal seam $QR$. Calculate the outer perimeter $P$ (in $\text{cm}$).

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Composite figure PQRTU joining rectangle PQRT (11 cm by 8 cm) along dashed seam QR to right-angled triangle QRU with base 6 cm.",
  "points": {
    "P": {
      "x": 75.8,
      "y": 197.77,
      "label": "P",
      "labelOffset": {
        "dx": -12.73,
        "dy": 12.73
      },
      "showDot": true
    },
    "Q": {
      "x": 257.2,
      "y": 197.77,
      "label": "Q",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.0
      },
      "showDot": true
    },
    "R": {
      "x": 257.2,
      "y": 60.47,
      "label": "R",
      "labelOffset": {
        "dx": 7.76,
        "dy": -16.24
      },
      "showDot": true
    },
    "T": {
      "x": 75.8,
      "y": 60.47,
      "label": "T",
      "labelOffset": {
        "dx": -12.73,
        "dy": -12.73
      },
      "showDot": true
    },
    "U": {
      "x": 368.12,
      "y": 197.77,
      "label": "U",
      "labelOffset": {
        "dx": 16.24,
        "dy": 7.76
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
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "11 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": 15.05
      },
      "id": "seg_rect_bot"
    },
    {
      "from": "T",
      "to": "R",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_rect_top"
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
      "label": "8 cm",
      "labelOffset": {
        "dx": -26.32,
        "dy": 0.0
      },
      "id": "seg_rect_left"
    },
    {
      "from": "Q",
      "to": "R",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_internal_seam"
    },
    {
      "from": "Q",
      "to": "U",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "6 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": 15.05
      },
      "id": "seg_tri_base"
    },
    {
      "from": "R",
      "to": "U",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "s",
      "labelOffset": {
        "dx": 13.81,
        "dy": -11.16
      },
      "id": "seg_tri_hyp"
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
    },
    {
      "vertices": [
        "Q",
        "U",
        "R"
      ],
      "fill": "rgba(16, 185, 129, 0.09)"
    }
  ],
  "angles": [
    {
      "vertex": "P",
      "ray1": "T",
      "ray2": "Q",
      "kind": "right",
      "arcCount": 0,
      "radius": 11.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_rect_bl"
    },
    {
      "vertex": "Q",
      "ray1": "R",
      "ray2": "U",
      "kind": "right",
      "arcCount": 0,
      "radius": 11.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_tri_right"
    }
  ]
}
```

**Solution:**
1. Find the missing slanted outer edge $RU = s$:
   $$s^2 = 6^2 + 8^2 \quad (\text{Pythagoras})$$
   $$s^2 = 100$$
   $$s = 10\text{ cm}$$
2. Add only the five outer edges (exclude dashed seam $QR = 8\text{ cm}$):
   $$P = 11 + 6 + 10 + 11 + 8$$
   $$P = 46\text{ cm}$$

---

## Worked Example 3: Isosceles Triangle Altitude and Area
Isosceles $\triangle PQR$ has equal slant sides $PQ = PR = 13\text{ cm}$ and full base $QR = 10\text{ cm}$. Find perpendicular altitude $h$, then calculate the area $A$ (in $\text{cm}^2$).

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Isosceles triangle PQR with equal slant sides 13 cm, full base 10 cm, and dashed altitude h.",
  "points": {
    "P": {
      "x": 210.0,
      "y": 52.51,
      "label": "P",
      "labelOffset": {
        "dx": 0.0,
        "dy": -18.0
      },
      "showDot": true
    },
    "Q": {
      "x": 118.45,
      "y": 210.44,
      "label": "Q",
      "labelOffset": {
        "dx": -15.6,
        "dy": 8.99
      },
      "showDot": true
    },
    "R": {
      "x": 301.55,
      "y": 210.44,
      "label": "R",
      "labelOffset": {
        "dx": 15.6,
        "dy": 8.99
      },
      "showDot": true
    },
    "M": {
      "x": 210.0,
      "y": 210.44,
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
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "13 cm",
      "labelOffset": {
        "dx": -28.17,
        "dy": -16.33
      },
      "id": "seg_slant_left",
      "tickMarkT": 0.5
    },
    {
      "from": "R",
      "to": "P",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_slant_right",
      "tickMarkT": 0.5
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
      "label": "10 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": 15.05
      },
      "id": "seg_full_base"
    },
    {
      "from": "P",
      "to": "M",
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
        "Q",
        "R",
        "P"
      ],
      "fill": "rgba(168, 85, 247, 0.08)"
    }
  ],
  "angles": [
    {
      "vertex": "M",
      "ray1": "P",
      "ray2": "R",
      "kind": "right",
      "arcCount": 0,
      "radius": 11.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_right"
    }
  ]
}
```

**Solution:**
1. Halve the full base first because the altitude bisects the base of an isosceles triangle:
   $$m = 10 \div 2$$
   $$m = 5\text{ cm}$$
2. Apply Pythagoras to find perpendicular height $h$:
   $$h^2 = 13^2 - 5^2 \quad (\text{Pythagoras})$$
   $$h^2 = 144$$
   $$h = 12\text{ cm}$$
3. Calculate the triangle area using the **full base** $10\text{ cm}$:
   $$A = \dfrac{1}{2} \times 10 \times 12$$
   $$A = 60\text{ cm}^2$$

---

## Worked Example 4: Shaded Cut-Out With Unrounded Surd Intermediate
Shaded rectangle $PQRT$ ($15\text{ cm} \times 10\text{ cm}$) has right-angled corner $\triangle ERF$ cut out, with leg $ER = 6\text{ cm}$ and hypotenuse $EF = 9\text{ cm}$. Calculate the remaining shaded area (in $\text{cm}^2$), rounded to $2$ decimal places.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Shaded rectangle PQRT (15 cm by 10 cm) with right-angled corner triangle ERF cut out (leg 6 cm, hypotenuse 9 cm).",
  "points": {
    "P": {
      "x": 94.5,
      "y": 210.44,
      "label": "P",
      "labelOffset": {
        "dx": -12.73,
        "dy": 12.73
      },
      "showDot": true
    },
    "Q": {
      "x": 355.4,
      "y": 210.44,
      "label": "Q",
      "labelOffset": {
        "dx": 12.73,
        "dy": 12.73
      },
      "showDot": true
    },
    "R": {
      "x": 355.4,
      "y": 52.51,
      "label": "R",
      "labelOffset": {
        "dx": 12.73,
        "dy": -12.73
      },
      "showDot": true
    },
    "T": {
      "x": 94.5,
      "y": 52.51,
      "label": "T",
      "labelOffset": {
        "dx": -12.73,
        "dy": -12.73
      },
      "showDot": true
    },
    "E": {
      "x": 248.82,
      "y": 52.51,
      "label": "E",
      "labelOffset": {
        "dx": 0.0,
        "dy": -18.0
      },
      "showDot": true
    },
    "F": {
      "x": 355.4,
      "y": 131.42,
      "label": "F",
      "labelOffset": {
        "dx": 18.0,
        "dy": 0.0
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
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "15 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": 15.05
      },
      "id": "seg_outer_len"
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
      "label": "10 cm",
      "labelOffset": {
        "dx": -30.18,
        "dy": 0.0
      },
      "id": "seg_outer_wid"
    },
    {
      "from": "T",
      "to": "E",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_top_rem"
    },
    {
      "from": "Q",
      "to": "F",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_right_rem"
    },
    {
      "from": "E",
      "to": "R",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "6 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": -15.05
      },
      "id": "seg_cut_leg"
    },
    {
      "from": "R",
      "to": "F",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_cut_other_leg"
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
      "label": "9 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "labelHalo": true,
      "id": "seg_cut_hyp"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "P",
        "Q",
        "F",
        "E",
        "T"
      ],
      "fill": "rgba(59, 130, 246, 0.16)"
    },
    {
      "vertices": [
        "E",
        "R",
        "F"
      ],
      "fill": "rgba(255, 255, 255, 0.92)"
    }
  ],
  "angles": [
    {
      "vertex": "P",
      "ray1": "T",
      "ray2": "Q",
      "kind": "right",
      "arcCount": 0,
      "radius": 11.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_outer_right"
    },
    {
      "vertex": "R",
      "ray1": "E",
      "ray2": "F",
      "kind": "right",
      "arcCount": 0,
      "radius": 10.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_cut_right"
    }
  ]
}
```

**Solution:**
1. Keep the unknown cut-out leg exact (unrounded) using Pythagoras:
   $$a = \sqrt{9^2 - 6^2} \quad (\text{Pythagoras})$$
   $$a = \sqrt{45}\text{ cm}$$
2. Subtract the unrounded triangle area from the full rectangle area ($150\text{ cm}^2$):
   $$A_{\text{shaded}} = 150 - \dfrac{1}{2} \times 6 \times \sqrt{45}$$
   $$A_{\text{shaded}} = 150 - 3\sqrt{45}$$
   $$A_{\text{shaded}} = 129{,}88\text{ cm}^2$$

---

## Watch Out: Common Mistakes

### Trap 1: Assuming a Ladder's Outward Slide Equals Its Downward Drop
A $25\text{ m}$ ladder stands $7\text{ m}$ from a vertical wall and its top slips $4\text{ m}$ down the wall. Learners often guess the foot slides $4\text{ m}$ outward, or add $25^2 + 20^2$ instead of subtracting.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "A 25 m ladder leaning against a vertical wall 7 m from the base slips 4 m down the wall, sliding x m outward.",
  "points": {
    "O": {
      "x": 125.44,
      "y": 208.7,
      "label": "O",
      "labelOffset": {
        "dx": -12.73,
        "dy": 12.73
      },
      "showDot": true
    },
    "T1": {
      "x": 125.44,
      "y": 50.78,
      "label": "A",
      "labelOffset": {
        "dx": -4.3,
        "dy": -17.48
      },
      "showDot": true
    },
    "T2": {
      "x": 125.44,
      "y": 113.89,
      "label": "C",
      "labelOffset": {
        "dx": -18.0,
        "dy": 0.0
      },
      "showDot": true
    },
    "F1": {
      "x": 208.24,
      "y": 208.7,
      "label": "B",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.0
      },
      "showDot": true
    },
    "F2": {
      "x": 307.26,
      "y": 208.7,
      "label": "D",
      "labelOffset": {
        "dx": 17.48,
        "dy": 4.28
      },
      "showDot": true
    }
  },
  "segments": [
    {
      "from": "O",
      "to": "T2",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_wall_lower"
    },
    {
      "from": "T2",
      "to": "T1",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "4 m",
      "labelOffset": {
        "dx": -21.33,
        "dy": 0.0
      },
      "id": "seg_wall_drop"
    },
    {
      "from": "O",
      "to": "F1",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "7 m",
      "labelOffset": {
        "dx": 0.0,
        "dy": 15.05
      },
      "id": "seg_ground_init"
    },
    {
      "from": "F1",
      "to": "F2",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "x",
      "labelOffset": {
        "dx": 0.0,
        "dy": 15.05
      },
      "id": "seg_ground_slide"
    },
    {
      "from": "T1",
      "to": "F1",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "25 m",
      "labelOffset": {
        "dx": 25.9,
        "dy": -13.58
      },
      "id": "seg_ladder_init"
    },
    {
      "from": "T2",
      "to": "F2",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_ladder_shifted"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "O",
        "F1",
        "T1"
      ],
      "fill": "rgba(59, 130, 246, 0.07)"
    },
    {
      "vertices": [
        "O",
        "F2",
        "T2"
      ],
      "fill": "rgba(245, 158, 11, 0.09)"
    }
  ],
  "angles": [
    {
      "vertex": "O",
      "ray1": "T2",
      "ray2": "F1",
      "kind": "right",
      "arcCount": 0,
      "radius": 11.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_wall_ground"
    }
  ]
}
```

- **Wrong**: Assuming $x = 4\text{ m}$, or computing $\sqrt{25^2 + 20^2}$ for the new ground leg.
- **Correct**: Solve both right-angled triangles by subtracting from the hypotenuse squared:
  $$h_1 = \sqrt{25^2 - 7^2} \quad (\text{Pythagoras})$$
  $$h_2 = 24 - 4$$
  $$d_2 = \sqrt{25^2 - 20^2} \quad (\text{Pythagoras})$$
  $$x = 15 - 7$$
  $$x = 8\text{ m}$$

### Trap 2: Forgetting to Halve an Isosceles Base, Take the Square Root, or Exclude Internal Seams
- Always halve the full base of an isosceles triangle before applying Pythagoras.
- Always take the square root of $x^2$ before stating a length or adding it to a perimeter.
- Never include dashed internal edges in the outer perimeter of a composite figure.
