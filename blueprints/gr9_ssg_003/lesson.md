# Congruent Triangles: Conditions, Proofs and Deductions

## Why This Matters

Engineers, builders, and designers rely on **congruent triangles** whenever two triangular parts must fit together with the exact same shape and exact same size—from roof trusses and steel bridges to folded origami panels. In Grade 9 South African CAPS Geometry, proving two triangles congruent unlocks a powerful shortcut: once you prove $\triangle ABC \equiv \triangle DEF$, every remaining pair of corresponding sides and angles is automatically equal ($\equiv \triangle\text{s}$).

---

## Key Vocabulary (EFAL Key Cards)

- **Congruent ($\equiv$)**: Having the **exact same shape and exact same size**. If you cut out one triangle, it fits perfectly on top of the other after turning (rotating) or flipping (reflecting).
- **Corresponding Vertices**: Vertices that match each other in the exact same position in a congruence statement. In $\triangle ABC \equiv \triangle EFD$, $A \leftrightarrow E$, $B \leftrightarrow F$, and $C \leftrightarrow D$.
- **Included Angle**: An interior angle that sits **directly between** two named sides (for example, $\angle B$ is included between sides $AB$ and $BC$).
- **Non-Included Angle**: An angle that does **not** sit between two marked sides. Two sides and a non-included angle ($\text{ASS}$) do **not** guarantee congruence.
- **Hypotenuse**: The longest side of a right-angled triangle, always located **directly opposite** the $90^\circ$ right angle.
- **Common Side**: A single line segment shared as a side by both triangles in a joined figure (written as $AB = AB \quad (\text{Common side})$).
- **Deduction ("Hence Deduce")**: A conclusion that follows immediately from a congruence proof you just completed, justified on the same line with reason $\equiv \triangle\text{s}$.
- **LHS (Left-Hand Side)** and **RHS (Right-Hand Side)**: In algebra equations, the expressions on the left and right of $=$. In triangle congruence, **RHS** stands for **Right angle, Hypotenuse, Side**.

---

## Core Rules: The Four Valid SA CAPS Congruence Conditions

To prove two triangles congruent, you never need to check all six parts (3 sides and 3 angles). You only need **one** of these four minimal SA CAPS conditions:

1. **SSS (Side, Side, Side)**: All three pairs of corresponding sides are equal.
2. **SAS (Side, Included Angle, Side)**: Two pairs of corresponding sides are equal, **and** the **included angle** directly between them is equal.
3. **AAS (Angle, Angle, Side)**: Two pairs of corresponding angles are equal, **and** one corresponding pair of sides is equal. *(SA CAPS accepts both $\text{AAS}$ and $\text{ASA}$ under $\text{AAS}$.)*
4. **RHS (Right Angle, Hypotenuse, Side)**: Both triangles contain a $90^\circ$ right angle, their **hypotenuses** (opposite $90^\circ$) are equal, **and** one other pair of corresponding sides is equal.

> **Formal SA CAPS Proof Format:** Always write the statement and its bracketed reason on the **exact same line** (never in a two-column table):
>
> - Always open unnumbered by naming both triangles: $\text{In } \triangle\dots \text{ and } \triangle\dots:$
> - Write **3 numbered equal-part lines**, each with its same-line reason: $\text{Statement} \quad (\text{Reason})$
> - Conclude on Line 4 with exact matching vertex order: $\therefore \triangle\dots \equiv \triangle\dots \quad (\text{SSS/SAS/AAS/RHS})$

---

## Worked Example 1: Identifying a Valid Congruence Condition and Vertex Order (KP 1)

Inspect $\triangle PQR$ and $\triangle XYZ$ below, where $PQ = 7\text{ cm}$, $QR = 10\text{ cm}$, $\angle Q = 58^\circ$, $XY = 7\text{ cm}$, $YZ = 10\text{ cm}$, and $\angle Y = 58^\circ$. State the valid SA CAPS congruence condition and exact corresponding vertex order.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Two separate triangles PQR and XYZ, with the second rotated or reflected, displaying minimal side and angle markings.",
  "points": {
    "P": {
      "x": 87.79,
      "y": 181.45,
      "label": "P",
      "labelOffset": {
        "dx": -5.57,
        "dy": 17.12
      },
      "showDot": true
    },
    "Q": {
      "x": 63.3,
      "y": 82.99,
      "label": "Q",
      "labelOffset": {
        "dx": -12.27,
        "dy": -13.17
      },
      "showDot": true
    },
    "R": {
      "x": 165.53,
      "y": 116.28,
      "label": "R",
      "labelOffset": {
        "dx": 17.67,
        "dy": -3.42
      },
      "showDot": true
    },
    "X": {
      "x": 340.2,
      "y": 77.97,
      "label": "X",
      "labelOffset": {
        "dx": 7.11,
        "dy": -16.54
      },
      "showDot": true
    },
    "Y": {
      "x": 355.63,
      "y": 178.24,
      "label": "Y",
      "labelOffset": {
        "dx": 11.02,
        "dy": 14.23
      },
      "showDot": true
    },
    "Z": {
      "x": 256.85,
      "y": 135.8,
      "label": "Z",
      "labelOffset": {
        "dx": -17.91,
        "dy": 1.8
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
      "label": "7 cm",
      "labelOffset": {
        "dx": -27.7,
        "dy": 6.89
      },
      "id": "seg_ab"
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
        "dx": 7.08,
        "dy": -21.75
      },
      "id": "seg_bc"
    },
    {
      "from": "P",
      "to": "R",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_ac"
    },
    {
      "from": "X",
      "to": "Y",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "7 cm",
      "labelOffset": {
        "dx": 27.56,
        "dy": -4.24
      },
      "id": "seg_de"
    },
    {
      "from": "Y",
      "to": "Z",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "10 cm",
      "labelOffset": {
        "dx": -9.79,
        "dy": 22.79
      },
      "id": "seg_ef"
    },
    {
      "from": "X",
      "to": "Z",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_df"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "P",
        "Q",
        "R"
      ],
      "fill": "rgba(14, 165, 233, 0.08)"
    },
    {
      "vertices": [
        "X",
        "Y",
        "Z"
      ],
      "fill": "rgba(245, 158, 11, 0.08)"
    }
  ],
  "angles": [
    {
      "vertex": "Q",
      "ray1": "P",
      "ray2": "R",
      "kind": "arc",
      "arcCount": 0,
      "radius": 20.0,
      "label": "58°",
      "labelRadius": null,
      "highlight": false,
      "id": "ang_b",
      "labelAnchor": {
        "x": 31.99,
        "y": 96.26
      },
      "leaderTo": {
        "x": 72.57,
        "y": 92.94
      }
    },
    {
      "vertex": "Y",
      "ray1": "X",
      "ray2": "Z",
      "kind": "arc",
      "arcCount": 0,
      "radius": 20.0,
      "label": "58°",
      "labelRadius": null,
      "highlight": false,
      "id": "ang_e",
      "labelAnchor": {
        "x": 388.01,
        "y": 167.89
      },
      "leaderTo": {
        "x": 347.29,
        "y": 167.49
      }
    }
  ]
}
```

**Solution:**

1. Compare the two marked pairs of sides: $PQ = XY$ ($7\text{ cm}$) and $QR = YZ$ ($10\text{ cm}$).
2. Check where the equal $58^\circ$ angle sits: $\angle Q$ lies **directly between** $PQ$ and $QR$, and $\angle Y$ lies **directly between** $XY$ and $YZ$.
3. Trace matching vertices ($P \leftrightarrow X$, $Q \leftrightarrow Y$, $R \leftrightarrow Z$) and state the condition:
   $$\therefore \triangle PQR \equiv \triangle XYZ \quad (\text{SAS})$$

## Worked Example 2: Formal 4-Line SA CAPS Standard Proof on a Shared-Side Diagram (KP 2)

In the figure below, triangles $\triangle KLM$ and $\triangle KLN$ share solid side $KL$, with $KM = KN$ (single tick) and $LM = LN$ (double tick). Prove that $\triangle KLM \equiv \triangle KLN$.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Two triangles KLM and KLN sharing solid common side KL with minimal congruence markings.",
  "points": {
    "K": {
      "x": 254.14,
      "y": 154.39,
      "label": "K",
      "labelOffset": {
        "dx": 14.46,
        "dy": 10.72
      },
      "showDot": true
    },
    "L": {
      "x": 142.86,
      "y": 71.91,
      "label": "L",
      "labelOffset": {
        "dx": -14.46,
        "dy": -10.72
      },
      "showDot": true
    },
    "M": {
      "x": 277.27,
      "y": 49.2,
      "label": "M",
      "labelOffset": {
        "dx": 13.04,
        "dy": -12.41
      },
      "showDot": true
    },
    "N": {
      "x": 160.22,
      "y": 207.13,
      "label": "N",
      "labelOffset": {
        "dx": -8.08,
        "dy": 16.08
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
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_common"
    },
    {
      "from": "K",
      "to": "M",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_ac",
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
      "id": "seg_ad",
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
      "id": "seg_bc",
      "tickMarkT": 0.5
    },
    {
      "from": "L",
      "to": "N",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 2,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_bd",
      "tickMarkT": 0.5
    }
  ],
  "polygons": [
    {
      "vertices": [
        "K",
        "L",
        "M"
      ],
      "fill": "rgba(14, 165, 233, 0.08)"
    },
    {
      "vertices": [
        "K",
        "L",
        "N"
      ],
      "fill": "rgba(245, 158, 11, 0.08)"
    }
  ],
  "angles": []
}
```

**Solution:**

$\text{In } \triangle KLM \text{ and } \triangle KLN:$

1. $KM = KN \quad (\text{Given})$
2. $LM = LN \quad (\text{Given})$
3. $KL = KL \quad (\text{Common side})$
4. $\therefore \triangle KLM \equiv \triangle KLN \quad (\text{SSS})$

## Worked Example 3: Parallel-Line Bowtie and Parallelogram-Diagonal Proofs (KP 3)

**(a) Parallel-Line Bowtie Proof:** Straight lines $AOC$ and $BOD$ intersect at $O$, with $AB \parallel DC$ (parallel arrows) and $OA = OC$ (single tick). Prove that $\triangle AOB \equiv \triangle COD$. Notice that the diagram gives **no** dot spoilers on vertically opposite or alternate angles—you must spot them from the geometry!

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Two triangles AOB and COD meeting at central vertex O where straight lines AOC and BOD cross.",
  "points": {
    "A": {
      "x": 298.96,
      "y": 109.78,
      "label": "A",
      "labelOffset": {
        "dx": 17.29,
        "dy": 5.02
      },
      "showDot": true
    },
    "B": {
      "x": 240.62,
      "y": 51.04,
      "label": "B",
      "labelOffset": {
        "dx": -3.68,
        "dy": -17.62
      },
      "showDot": true
    },
    "O": {
      "x": 210.0,
      "y": 130.0,
      "label": "O",
      "labelOffset": {
        "dx": -11.76,
        "dy": -13.62
      },
      "showDot": true
    },
    "C": {
      "x": 121.04,
      "y": 150.22,
      "label": "C",
      "labelOffset": {
        "dx": -17.29,
        "dy": -5.02
      },
      "showDot": true
    },
    "D": {
      "x": 179.38,
      "y": 208.96,
      "label": "D",
      "labelOffset": {
        "dx": 3.68,
        "dy": 17.62
      },
      "showDot": true
    }
  },
  "segments": [
    {
      "from": "O",
      "to": "A",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_oa",
      "tickMarkT": 0.5
    },
    {
      "from": "O",
      "to": "C",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_oc",
      "tickMarkT": 0.5
    },
    {
      "from": "O",
      "to": "B",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_ob"
    },
    {
      "from": "O",
      "to": "D",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_od"
    },
    {
      "from": "B",
      "to": "A",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_ab",
      "parallelMarkT": 0.5
    },
    {
      "from": "C",
      "to": "D",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_dc",
      "parallelMarkT": 0.5
    }
  ],
  "polygons": [
    {
      "vertices": [
        "A",
        "B",
        "O"
      ],
      "fill": "rgba(14, 165, 233, 0.08)"
    },
    {
      "vertices": [
        "C",
        "D",
        "O"
      ],
      "fill": "rgba(245, 158, 11, 0.08)"
    }
  ],
  "angles": []
}
```

**Solution (a):**

$\text{In } \triangle AOB \text{ and } \triangle COD:$

1. $\angle AOB = \angle COD \quad (\text{vert. opp. }\angle\text{s})$
2. $\angle BAO = \angle DCO \quad (\text{alt. }\angle\text{s; }AB \parallel DC)$
3. $OA = OC \quad (\text{Given})$
4. $\therefore \triangle AOB \equiv \triangle COD \quad (\text{AAS})$

**(b) Parallelogram-Diagonal Proof:** In parallelogram $WXYZ$ ($WX \parallel ZY$ and $WZ \parallel XY$) split by diagonal $WY$, prove that $\triangle WXY \equiv \triangle YZW$.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Quadrilateral WXYZ split by solid diagonal WY into triangles WXY and YZW with aligned parallel chevrons.",
  "points": {
    "W": {
      "x": 155.41,
      "y": 129.68,
      "label": "W",
      "labelOffset": {
        "dx": -17.28,
        "dy": -5.03
      },
      "showDot": true
    },
    "X": {
      "x": 243.5,
      "y": 51.04,
      "label": "X",
      "labelOffset": {
        "dx": 5.03,
        "dy": -17.28
      },
      "showDot": true
    },
    "Y": {
      "x": 265.87,
      "y": 130.31,
      "label": "Y",
      "labelOffset": {
        "dx": 17.28,
        "dy": 5.03
      },
      "showDot": true
    },
    "Z": {
      "x": 177.78,
      "y": 208.96,
      "label": "Z",
      "labelOffset": {
        "dx": -5.03,
        "dy": 17.28
      },
      "showDot": true
    }
  },
  "segments": [
    {
      "from": "W",
      "to": "X",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_ab",
      "parallelMarkT": 0.5
    },
    {
      "from": "Z",
      "to": "Y",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_dc",
      "parallelMarkT": 0.5
    },
    {
      "from": "W",
      "to": "Z",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 2,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_da",
      "parallelMarkT": 0.5
    },
    {
      "from": "X",
      "to": "Y",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 2,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_cb",
      "parallelMarkT": 0.5
    },
    {
      "from": "W",
      "to": "Y",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_common"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "W",
        "X",
        "Y"
      ],
      "fill": "rgba(14, 165, 233, 0.08)"
    },
    {
      "vertices": [
        "W",
        "Y",
        "Z"
      ],
      "fill": "rgba(245, 158, 11, 0.08)"
    }
  ],
  "angles": []
}
```

**Solution (b):**

$\text{In } \triangle WXY \text{ and } \triangle YZW:$

1. $WX = ZY \quad (\text{opp. sides of }\parallel\text{gram})$
2. $XY = ZW \quad (\text{opp. sides of }\parallel\text{gram})$
3. $WY = WY \quad (\text{Common side})$
4. $\therefore \triangle WXY \equiv \triangle YZW \quad (\text{SSS})$

## Worked Example 4: Direct Equality From Given Congruence (KP 4)

You are given that $\triangle ABC \equiv \triangle EFD$, with $AB = 9\text{ cm}$, $BC = 13\text{ cm}$, $\angle A = 47^\circ$, and $\angle B = 69^\circ$. Notice that the second triangle is rotated and flipped, so alphabetical matching ($A \leftrightarrow D$) is **wrong**. Find $k = EF$ and $w = \angle F$ with reasons.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Two separate triangles ABC and EFD, with the second rotated or reflected, displaying minimal side and angle markings.",
  "points": {
    "A": {
      "x": 147.45,
      "y": 87.5,
      "label": "A",
      "labelOffset": {
        "dx": 10.06,
        "dy": -14.93
      },
      "showDot": true
    },
    "B": {
      "x": 68.42,
      "y": 137.92,
      "label": "B",
      "labelOffset": {
        "dx": -17.99,
        "dy": -0.62
      },
      "showDot": true
    },
    "C": {
      "x": 129.75,
      "y": 183.26,
      "label": "C",
      "labelOffset": {
        "dx": 6.6,
        "dy": 16.74
      },
      "showDot": true
    },
    "E": {
      "x": 287.48,
      "y": 83.65,
      "label": "E",
      "labelOffset": {
        "dx": -8.42,
        "dy": -15.91
      },
      "showDot": true
    },
    "F": {
      "x": 360.74,
      "y": 142.15,
      "label": "F",
      "labelOffset": {
        "dx": 17.95,
        "dy": 1.29
      },
      "showDot": true
    },
    "D": {
      "x": 294.93,
      "y": 180.74,
      "label": "D",
      "labelOffset": {
        "dx": -8.34,
        "dy": 15.95
      },
      "showDot": true
    }
  },
  "segments": [
    {
      "from": "A",
      "to": "B",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "9 cm",
      "labelOffset": {
        "dx": -13.82,
        "dy": -21.67
      },
      "id": "seg_ab"
    },
    {
      "from": "B",
      "to": "C",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "13 cm",
      "labelOffset": {
        "dx": -17.15,
        "dy": 23.2
      },
      "id": "seg_bc"
    },
    {
      "from": "A",
      "to": "C",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_ac"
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
      "label": "k cm",
      "labelOffset": {
        "dx": 16.83,
        "dy": -21.07
      },
      "id": "seg_de"
    },
    {
      "from": "F",
      "to": "D",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_ef"
    },
    {
      "from": "E",
      "to": "D",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_df"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "A",
        "B",
        "C"
      ],
      "fill": "rgba(14, 165, 233, 0.08)"
    },
    {
      "vertices": [
        "E",
        "F",
        "D"
      ],
      "fill": "rgba(245, 158, 11, 0.08)"
    }
  ],
  "angles": [
    {
      "vertex": "A",
      "ray1": "B",
      "ray2": "C",
      "kind": "arc",
      "arcCount": 0,
      "radius": 20.0,
      "label": "47°",
      "labelRadius": null,
      "highlight": false,
      "id": "ang_a",
      "labelAnchor": {
        "x": 127.45,
        "y": 60.0
      },
      "leaderTo": {
        "x": 139.85,
        "y": 98.78
      }
    },
    {
      "vertex": "B",
      "ray1": "A",
      "ray2": "C",
      "kind": "arc",
      "arcCount": 0,
      "radius": 20.0,
      "label": "69°",
      "labelRadius": null,
      "highlight": false,
      "id": "ang_b",
      "labelAnchor": {
        "x": 47.47,
        "y": 111.13
      },
      "leaderTo": {
        "x": 82.01,
        "y": 138.39
      }
    },
    {
      "vertex": "F",
      "ray1": "E",
      "ray2": "D",
      "kind": "arc",
      "arcCount": 0,
      "radius": 20.0,
      "label": "w",
      "labelRadius": null,
      "highlight": true,
      "id": "ang_e",
      "labelAnchor": {
        "x": 380.67,
        "y": 169.7
      },
      "leaderTo": {
        "x": 347.17,
        "y": 141.18
      }
    }
  ]
}
```

**Solution:**

1. Read the vertex correspondence directly from $\triangle ABC \equiv \triangle EFD$:
   - First letters match: $A \leftrightarrow E$
   - Second letters match: $B \leftrightarrow F$
   - Third letters match: $C \leftrightarrow D$
2. Match side $EF$ (letters 1 and 2) to side $AB$ (letters 1 and 2):
   $$EF = AB \quad (\equiv \triangle\text{s})$$
   $$k = 9\text{ cm}$$
3. Match $\angle F$ (middle letter) to $\angle B$ (middle letter):
   $$\angle F = \angle B \quad (\equiv \triangle\text{s})$$
   $$w = 69^\circ$$

## Worked Example 5: Prove and "Hence Deduce" an Unknown Side (KP 4)

In $\triangle PQR$, altitude $PS \perp QR$ (so $\angle PSQ = 90^\circ$ and $\angle PSR = 90^\circ$), $PQ = PR$, and $QS = 8\text{ cm}$.
**Part 1:** Prove that $\triangle PQS \equiv \triangle PRS$.
**Part 2:** Hence deduce the length $m = SR$ with reason.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Triangle PQR split by solid perpendicular altitude PS meeting QR at a 90° right angle at S.",
  "points": {
    "P": {
      "x": 283.34,
      "y": 180.32,
      "label": "P",
      "labelOffset": {
        "dx": 16.32,
        "dy": 7.59
      },
      "showDot": true
    },
    "Q": {
      "x": 218.98,
      "y": 54.37,
      "label": "Q",
      "labelOffset": {
        "dx": -0.34,
        "dy": -18.0
      },
      "showDot": true
    },
    "R": {
      "x": 145.57,
      "y": 212.29,
      "label": "R",
      "labelOffset": {
        "dx": -13.98,
        "dy": 11.34
      },
      "showDot": true
    },
    "S": {
      "x": 182.28,
      "y": 133.33,
      "label": "S",
      "labelOffset": {
        "dx": -16.32,
        "dy": -7.59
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
      "id": "seg_hyp_1",
      "tickMarkT": 0.5
    },
    {
      "from": "P",
      "to": "R",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_hyp_2",
      "tickMarkT": 0.5
    },
    {
      "from": "Q",
      "to": "S",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "8 cm",
      "labelOffset": {
        "dx": -26.5,
        "dy": -12.32
      },
      "id": "seg_base_1"
    },
    {
      "from": "S",
      "to": "R",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "m cm",
      "labelOffset": {
        "dx": -27.96,
        "dy": -13.0
      },
      "id": "seg_base_2"
    },
    {
      "from": "P",
      "to": "S",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_common"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "P",
        "Q",
        "S"
      ],
      "fill": "rgba(14, 165, 233, 0.08)"
    },
    {
      "vertices": [
        "P",
        "R",
        "S"
      ],
      "fill": "rgba(245, 158, 11, 0.08)"
    }
  ],
  "angles": [
    {
      "vertex": "S",
      "ray1": "P",
      "ray2": "R",
      "kind": "right",
      "arcCount": 0,
      "radius": 14.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_right"
    }
  ]
}
```

**Solution:**

**Part 1 (Formal Proof):**

$\text{In } \triangle PQS \text{ and } \triangle PRS:$

1. $\angle PSQ = \angle PSR \quad (\text{Given, both }90^\circ)$
2. $PQ = PR \quad (\text{Given})$
3. $PS = PS \quad (\text{Common side})$
4. $\therefore \triangle PQS \equiv \triangle PRS \quad (\text{RHS})$

**Part 2 (Deduction):**

5. $SR = QS \quad (\equiv \triangle\text{s})$
6. $m = 8\text{ cm}$

## Worked Example 6: Algebraic Equations and Angle-Sum Deductions via Congruent Triangles (KP 4)

**(a) Algebraic Side Equation:** Given $\triangle ABC \equiv \triangle ABD$ with $BC = (2x - 5)\text{ cm}$ and $BD = 13\text{ cm}$, solve for $x$ with reason.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Two triangles ABC and ABD sharing solid common side AB with minimal congruence markings.",
  "points": {
    "A": {
      "x": 160.19,
      "y": 114.34,
      "label": "A",
      "labelOffset": {
        "dx": -15.12,
        "dy": -9.77
      },
      "showDot": true
    },
    "B": {
      "x": 256.05,
      "y": 176.32,
      "label": "B",
      "labelOffset": {
        "dx": 15.11,
        "dy": 9.77
      },
      "showDot": true
    },
    "C": {
      "x": 136.27,
      "y": 210.83,
      "label": "C",
      "labelOffset": {
        "dx": -12.49,
        "dy": 12.96
      },
      "showDot": true
    },
    "D": {
      "x": 238.38,
      "y": 52.92,
      "label": "D",
      "labelOffset": {
        "dx": 6.7,
        "dy": -16.71
      },
      "showDot": true
    }
  },
  "segments": [
    {
      "from": "A",
      "to": "B",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_common"
    },
    {
      "from": "A",
      "to": "C",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_ac",
      "tickMarkT": 0.5
    },
    {
      "from": "A",
      "to": "D",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_ad",
      "tickMarkT": 0.5
    },
    {
      "from": "B",
      "to": "C",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 2,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "2x - 5 cm",
      "labelOffset": {
        "dx": 7.28,
        "dy": 25.27
      },
      "id": "seg_bc",
      "tickMarkT": 0.5
    },
    {
      "from": "B",
      "to": "D",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 2,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "13 cm",
      "labelOffset": {
        "dx": 31.3,
        "dy": -4.48
      },
      "id": "seg_bd",
      "tickMarkT": 0.5
    }
  ],
  "polygons": [
    {
      "vertices": [
        "A",
        "B",
        "C"
      ],
      "fill": "rgba(14, 165, 233, 0.08)"
    },
    {
      "vertices": [
        "A",
        "B",
        "D"
      ],
      "fill": "rgba(245, 158, 11, 0.08)"
    }
  ],
  "angles": []
}
```

**Solution (a):**

1. Set the corresponding sides equal:
   $$2x - 5 = 13 \quad (\equiv \triangle\text{s})$$
2. Add $5$ to both sides:
   $$2x = 18$$
3. Divide both sides by $2$:
   $$x = 9$$

**(b) Congruence Transfer + Triangle Angle Sum:** Given $\triangle PQR \equiv \triangle MNO$ with $\angle P = 53^\circ$ and $\angle N = 64^\circ$, calculate $w = \angle O$ with reasons.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Two separate triangles PQR and MNO, with the second rotated or reflected, displaying minimal side and angle markings.",
  "points": {
    "P": {
      "x": 351.2,
      "y": 133.39,
      "label": "P",
      "labelOffset": {
        "dx": 17.6,
        "dy": 3.76
      },
      "showDot": true
    },
    "Q": {
      "x": 258.13,
      "y": 157.36,
      "label": "Q",
      "labelOffset": {
        "dx": -12.4,
        "dy": 13.04
      },
      "showDot": true
    },
    "R": {
      "x": 275.38,
      "y": 72.96,
      "label": "R",
      "labelOffset": {
        "dx": -6.14,
        "dy": -16.92
      },
      "showDot": true
    },
    "M": {
      "x": 58.88,
      "y": 81.33,
      "label": "M",
      "labelOffset": {
        "dx": -12.62,
        "dy": -12.84
      },
      "showDot": true
    },
    "N": {
      "x": 149.77,
      "y": 112.59,
      "label": "N",
      "labelOffset": {
        "dx": 17.54,
        "dy": -4.06
      },
      "showDot": true
    },
    "O": {
      "x": 88.86,
      "y": 173.54,
      "label": "O",
      "labelOffset": {
        "dx": -4.2,
        "dy": 17.5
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
      "label": null,
      "labelOffset": null,
      "id": "seg_ab"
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
      "label": null,
      "labelOffset": null,
      "id": "seg_bc"
    },
    {
      "from": "P",
      "to": "R",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_ac"
    },
    {
      "from": "M",
      "to": "N",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_de"
    },
    {
      "from": "N",
      "to": "O",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_ef"
    },
    {
      "from": "M",
      "to": "O",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_df"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "P",
        "Q",
        "R"
      ],
      "fill": "rgba(14, 165, 233, 0.08)"
    },
    {
      "vertices": [
        "M",
        "N",
        "O"
      ],
      "fill": "rgba(245, 158, 11, 0.08)"
    }
  ],
  "angles": [
    {
      "vertex": "P",
      "ray1": "Q",
      "ray2": "R",
      "kind": "arc",
      "arcCount": 0,
      "radius": 20.0,
      "label": "53°",
      "labelRadius": null,
      "highlight": false,
      "id": "ang_a",
      "labelAnchor": {
        "x": 367.13,
        "y": 163.43
      },
      "leaderTo": {
        "x": 337.9,
        "y": 130.55
      }
    },
    {
      "vertex": "N",
      "ray1": "M",
      "ray2": "O",
      "kind": "arc",
      "arcCount": 0,
      "radius": 20.0,
      "label": "64°",
      "labelRadius": null,
      "highlight": false,
      "id": "ang_e",
      "labelAnchor": {
        "x": 176.93,
        "y": 133.04
      },
      "leaderTo": {
        "x": 136.52,
        "y": 115.65
      }
    },
    {
      "vertex": "O",
      "ray1": "M",
      "ray2": "N",
      "kind": "arc",
      "arcCount": 0,
      "radius": 20.0,
      "label": "w",
      "labelRadius": null,
      "highlight": true,
      "id": "ang_f",
      "labelAnchor": {
        "x": 104.04,
        "y": 203.96
      },
      "leaderTo": {
        "x": 92.03,
        "y": 160.31
      }
    }
  ]
}
```

**Solution (b):**

1. Transfer corresponding angle $\angle P$ to $\angle M$:
   $$\angle M = 53^\circ \quad (\equiv \triangle\text{s})$$
2. Sum the three interior angles of $\triangle MNO$ to $180^\circ$:
   $$w + 53^\circ + 64^\circ = 180^\circ \quad (\text{sum of }\angle\text{s in }\triangle)$$
3. Combine the known angles and subtract from $180^\circ$:
   $$w + 117^\circ = 180^\circ$$
   $$w = 63^\circ$$

---

## Watch Out! Common Grade 9 Traps

### Trap 1: Confusing Valid SAS with Invalid $\text{ASS}$ (Non-Included Angle)

Always check whether the marked equal angle sits **directly between** the two marked equal sides. On $\triangle ABC$ below, $\angle A$ is included between $AB$ and $AC$ (**valid SAS**). On $\triangle DEF$, $\angle D$ sits **outside** the corner between $DE$ and $EF$ (**invalid $\text{ASS}$**—does **not** guarantee congruence!).

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Comparison of valid SAS on triangle ABC (marked angle A lies strictly between ticked sides AB and AC) versus invalid ASS on triangle DEF (marked angle D is not between ticked sides DE and EF).",
  "points": {
    "A": {
      "x": 65.42,
      "y": 171.98,
      "label": "A",
      "labelOffset": {
        "dx": -15.89,
        "dy": 8.45
      },
      "showDot": true
    },
    "B": {
      "x": 163.51,
      "y": 171.98,
      "label": "B",
      "labelOffset": {
        "dx": 15.1,
        "dy": 9.8
      },
      "showDot": true
    },
    "C": {
      "x": 124.51,
      "y": 84.37,
      "label": "C",
      "labelOffset": {
        "dx": 1.57,
        "dy": -17.93
      },
      "showDot": true
    },
    "D": {
      "x": 261.79,
      "y": 160.43,
      "label": "D",
      "labelOffset": {
        "dx": -17.3,
        "dy": 4.96
      },
      "showDot": true
    },
    "E": {
      "x": 357.74,
      "y": 180.84,
      "label": "E",
      "labelOffset": {
        "dx": 12.73,
        "dy": 12.73
      },
      "showDot": true
    },
    "F": {
      "x": 337.8,
      "y": 87.05,
      "label": "F",
      "labelOffset": {
        "dx": 5.26,
        "dy": -17.21
      },
      "showDot": true
    }
  },
  "segments": [
    {
      "from": "A",
      "to": "B",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_ab",
      "tickMarkT": 0.55
    },
    {
      "from": "A",
      "to": "C",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 2,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_ac",
      "tickMarkT": 0.54
    },
    {
      "from": "B",
      "to": "C",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_bc"
    },
    {
      "from": "D",
      "to": "E",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_de",
      "tickMarkT": 0.55
    },
    {
      "from": "E",
      "to": "F",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 2,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_ef",
      "tickMarkT": 0.5
    },
    {
      "from": "D",
      "to": "F",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_df"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "A",
        "B",
        "C"
      ],
      "fill": "rgba(16, 185, 129, 0.09)"
    },
    {
      "vertices": [
        "D",
        "E",
        "F"
      ],
      "fill": "rgba(239, 68, 68, 0.09)"
    }
  ],
  "angles": [
    {
      "vertex": "A",
      "ray1": "B",
      "ray2": "C",
      "kind": "arc",
      "arcCount": 1,
      "radius": 19.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_sas",
      "marker": "dot",
      "equalGroup": "eq_48"
    },
    {
      "vertex": "D",
      "ray1": "E",
      "ray2": "F",
      "kind": "arc",
      "arcCount": 1,
      "radius": 19.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_ass",
      "marker": "dot",
      "equalGroup": "eq_48"
    }
  ]
}
```

### Trap 2: Thinking AAA Proves Congruence

Two triangles with all three pairs of angles equal ($\text{AAA}$) have the **same shape**, but one can be an enlargement of the other (for example, bases $6\text{ cm}$ and $9\text{ cm}$). $\text{AAA}$ proves **similarity**, never congruence!

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Two separate triangles ABC and DEF, with the second rotated or reflected, displaying minimal side and angle markings.",
  "points": {
    "A": {
      "x": 62.01,
      "y": 103.48,
      "label": "A",
      "labelOffset": {
        "dx": -12.17,
        "dy": -13.26
      },
      "showDot": true
    },
    "B": {
      "x": 140.66,
      "y": 137.63,
      "label": "B",
      "labelOffset": {
        "dx": 17.8,
        "dy": -2.67
      },
      "showDot": true
    },
    "C": {
      "x": 88.43,
      "y": 182.28,
      "label": "C",
      "labelOffset": {
        "dx": -4.8,
        "dy": 17.35
      },
      "showDot": true
    },
    "D": {
      "x": 303.66,
      "y": 78.35,
      "label": "D",
      "labelOffset": {
        "dx": -1.1,
        "dy": -17.97
      },
      "showDot": true
    },
    "E": {
      "x": 264.05,
      "y": 184.37,
      "label": "E",
      "labelOffset": {
        "dx": -14.28,
        "dy": 10.96
      },
      "showDot": true
    },
    "F": {
      "x": 354.34,
      "y": 175.65,
      "label": "F",
      "labelOffset": {
        "dx": 15.82,
        "dy": 8.58
      },
      "showDot": true
    }
  },
  "segments": [
    {
      "from": "A",
      "to": "B",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "6 cm",
      "labelOffset": {
        "dx": 9.3,
        "dy": -21.41
      },
      "id": "seg_ab"
    },
    {
      "from": "B",
      "to": "C",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_bc"
    },
    {
      "from": "A",
      "to": "C",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_ac"
    },
    {
      "from": "D",
      "to": "E",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "9 cm",
      "labelOffset": {
        "dx": -27.22,
        "dy": -10.17
      },
      "id": "seg_de"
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
      "id": "seg_ef"
    },
    {
      "from": "D",
      "to": "F",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_df"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "A",
        "B",
        "C"
      ],
      "fill": "rgba(14, 165, 233, 0.08)"
    },
    {
      "vertices": [
        "D",
        "E",
        "F"
      ],
      "fill": "rgba(245, 158, 11, 0.08)"
    }
  ],
  "angles": [
    {
      "vertex": "A",
      "ray1": "B",
      "ray2": "C",
      "kind": "arc",
      "arcCount": 1,
      "radius": 18.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_a",
      "marker": "dot",
      "equalGroup": "eq_a"
    },
    {
      "vertex": "D",
      "ray1": "E",
      "ray2": "F",
      "kind": "arc",
      "arcCount": 1,
      "radius": 18.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_d",
      "marker": "dot",
      "equalGroup": "eq_a"
    },
    {
      "vertex": "B",
      "ray1": "A",
      "ray2": "C",
      "kind": "arc",
      "arcCount": 2,
      "radius": 18.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_b",
      "marker": "cross",
      "equalGroup": "eq_b"
    },
    {
      "vertex": "E",
      "ray1": "D",
      "ray2": "F",
      "kind": "arc",
      "arcCount": 2,
      "radius": 18.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_e",
      "marker": "cross",
      "equalGroup": "eq_b"
    },
    {
      "vertex": "C",
      "ray1": "A",
      "ray2": "B",
      "kind": "arc",
      "arcCount": 3,
      "radius": 18.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_c",
      "equalGroup": "eq_c"
    },
    {
      "vertex": "F",
      "ray1": "D",
      "ray2": "E",
      "kind": "arc",
      "arcCount": 3,
      "radius": 18.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_f",
      "equalGroup": "eq_c"
    }
  ]
}
```

### Trap 3: Calling Two Equal Legs Around 90 Degrees "RHS"

Do **not** write $\text{RHS}$ just because you see a $90^\circ$ square! Look at $\triangle ABC$ and $\triangle PQR$ below: the two equal marked sides are the **legs** forming the $90^\circ$ angle, and the **hypotenuses** ($AC$ and $PR$) are unmarked. That is **valid SAS** (two sides and the included $90^\circ$ angle), **not** $\text{RHS}$!

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Two separate triangles ABC and PQR, with the second rotated or reflected, displaying minimal side and angle markings.",
  "points": {
    "A": {
      "x": 105.99,
      "y": 184.86,
      "label": "A",
      "labelOffset": {
        "dx": 2.48,
        "dy": 17.83
      },
      "showDot": true
    },
    "B": {
      "x": 64.83,
      "y": 103.82,
      "label": "B",
      "labelOffset": {
        "dx": -17.11,
        "dy": -5.58
      },
      "showDot": true
    },
    "C": {
      "x": 128.15,
      "y": 71.66,
      "label": "C",
      "labelOffset": {
        "dx": 10.85,
        "dy": -14.36
      },
      "showDot": true
    },
    "P": {
      "x": 357.16,
      "y": 83.11,
      "label": "P",
      "labelOffset": {
        "dx": 15.12,
        "dy": -9.76
      },
      "showDot": true
    },
    "Q": {
      "x": 301.01,
      "y": 154.6,
      "label": "Q",
      "labelOffset": {
        "dx": 2.15,
        "dy": 17.87
      },
      "showDot": true
    },
    "R": {
      "x": 245.16,
      "y": 110.72,
      "label": "R",
      "labelOffset": {
        "dx": -17.6,
        "dy": -3.79
      },
      "showDot": true
    }
  },
  "segments": [
    {
      "from": "A",
      "to": "B",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_ab",
      "tickMarkT": 0.46
    },
    {
      "from": "B",
      "to": "C",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 2,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_bc",
      "tickMarkT": 0.57
    },
    {
      "from": "A",
      "to": "C",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_ac"
    },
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
      "id": "seg_de",
      "tickMarkT": 0.46
    },
    {
      "from": "Q",
      "to": "R",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 2,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_ef",
      "tickMarkT": 0.57
    },
    {
      "from": "P",
      "to": "R",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_df"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "A",
        "B",
        "C"
      ],
      "fill": "rgba(14, 165, 233, 0.08)"
    },
    {
      "vertices": [
        "P",
        "Q",
        "R"
      ],
      "fill": "rgba(245, 158, 11, 0.08)"
    }
  ],
  "angles": [
    {
      "vertex": "B",
      "ray1": "A",
      "ray2": "C",
      "kind": "right",
      "arcCount": 0,
      "radius": 13.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_right_1"
    },
    {
      "vertex": "Q",
      "ray1": "P",
      "ray2": "R",
      "kind": "right",
      "arcCount": 0,
      "radius": 13.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_right_2"
    }
  ]
}
```

### Trap 4: Matching Vertices Alphabetically Instead of by Markings

When the second triangle is rotated or flipped, never guess $\triangle ABC \equiv \triangle DEF$ alphabetically! Follow the tick marks below: $A$ sits between the 1-tick and 3-tick sides, which matches $E$ (not $D$). Therefore $\triangle ABC \equiv \triangle EFD$.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Two separate triangles ABC and EFD, with the second rotated or reflected, displaying minimal side and angle markings.",
  "points": {
    "A": {
      "x": 355.82,
      "y": 178.94,
      "label": "A",
      "labelOffset": {
        "dx": 12.45,
        "dy": 13.0
      },
      "showDot": true
    },
    "B": {
      "x": 319.35,
      "y": 82.66,
      "label": "B",
      "labelOffset": {
        "dx": 3.2,
        "dy": -17.71
      },
      "showDot": true
    },
    "C": {
      "x": 267.99,
      "y": 141.21,
      "label": "C",
      "labelOffset": {
        "dx": -17.56,
        "dy": 3.97
      },
      "showDot": true
    },
    "E": {
      "x": 156.58,
      "y": 123.04,
      "label": "E",
      "labelOffset": {
        "dx": 17.74,
        "dy": -3.08
      },
      "showDot": true
    },
    "F": {
      "x": 70.07,
      "y": 178.89,
      "label": "F",
      "labelOffset": {
        "dx": -7.94,
        "dy": 16.16
      },
      "showDot": true
    },
    "D": {
      "x": 63.5,
      "y": 101.28,
      "label": "D",
      "labelOffset": {
        "dx": -11.77,
        "dy": -13.62
      },
      "showDot": true
    }
  },
  "segments": [
    {
      "from": "A",
      "to": "B",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_ab",
      "tickMarkT": 0.5
    },
    {
      "from": "B",
      "to": "C",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 2,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_bc",
      "tickMarkT": 0.5
    },
    {
      "from": "A",
      "to": "C",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 3,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_ac",
      "tickMarkT": 0.5
    },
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
      "id": "seg_de",
      "tickMarkT": 0.5
    },
    {
      "from": "F",
      "to": "D",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 2,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_ef",
      "tickMarkT": 0.5
    },
    {
      "from": "E",
      "to": "D",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 3,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_df",
      "tickMarkT": 0.5
    }
  ],
  "polygons": [
    {
      "vertices": [
        "A",
        "B",
        "C"
      ],
      "fill": "rgba(14, 165, 233, 0.08)"
    },
    {
      "vertices": [
        "E",
        "F",
        "D"
      ],
      "fill": "rgba(245, 158, 11, 0.08)"
    }
  ],
  "angles": []
}
```

### Trap 5: Assuming Unmarked Parts or Forgetting Common Side and Hidden Angles

Never claim two unmarked segments are equal (for example, $GH = JK$ before proving congruence), and never skip writing a shared side explicitly as $AB = AB \quad (\text{Common side})$. On intersecting lines like the bowtie below, remember that SA CAPS diagrams will **not** place spoiler dots on vertically opposite angles ($\angle GTH = \angle JTK$)—you must spot and state $\text{vert. opp. }\angle\text{s}$ yourself!

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Two triangles GTH and JTK meeting at central vertex T where straight lines GTJ and HTK cross.",
  "points": {
    "G": {
      "x": 322.22,
      "y": 142.75,
      "label": "G",
      "labelOffset": {
        "dx": 14.47,
        "dy": 10.7
      },
      "showDot": true
    },
    "H": {
      "x": 282.31,
      "y": 51.04,
      "label": "H",
      "labelOffset": {
        "dx": 2.97,
        "dy": -17.75
      },
      "showDot": true
    },
    "T": {
      "x": 210.0,
      "y": 130.0,
      "label": "T",
      "labelOffset": {
        "dx": -6.31,
        "dy": -16.86
      },
      "showDot": true
    },
    "J": {
      "x": 97.78,
      "y": 117.25,
      "label": "J",
      "labelOffset": {
        "dx": -14.47,
        "dy": -10.7
      },
      "showDot": true
    },
    "K": {
      "x": 137.69,
      "y": 208.96,
      "label": "K",
      "labelOffset": {
        "dx": -2.97,
        "dy": 17.75
      },
      "showDot": true
    }
  },
  "segments": [
    {
      "from": "T",
      "to": "G",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_oa",
      "tickMarkT": 0.5
    },
    {
      "from": "T",
      "to": "J",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_oc",
      "tickMarkT": 0.5
    },
    {
      "from": "T",
      "to": "H",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 2,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_ob",
      "tickMarkT": 0.5
    },
    {
      "from": "T",
      "to": "K",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 2,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_od",
      "tickMarkT": 0.5
    },
    {
      "from": "G",
      "to": "H",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_ab"
    },
    {
      "from": "K",
      "to": "J",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_dc"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "G",
        "H",
        "T"
      ],
      "fill": "rgba(14, 165, 233, 0.08)"
    },
    {
      "vertices": [
        "J",
        "K",
        "T"
      ],
      "fill": "rgba(245, 158, 11, 0.08)"
    }
  ],
  "angles": []
}
```
