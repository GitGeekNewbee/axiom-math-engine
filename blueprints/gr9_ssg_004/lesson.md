# Similar Triangles: Conditions, Order and Proportional Ratios

## Why This Matters

Architects, mapmakers, and photographers use **similar triangles** every time they enlarge or shrink a shape without distorting its angles—from scale house plans and road maps to smartphone camera zoom. In Grade 9 South African CAPS Geometry, proving $\triangle PQR \mid\mid\mid \triangle XYZ$ tells you two powerful facts immediately: every pair of corresponding angles is **equal**, and every pair of corresponding sides shares the **exact same scale factor $k$** ($\mid\mid\mid \triangle\text{s}$).

---

## Key Vocabulary (EFAL Key Cards)

- **Similar ($\mid\mid\mid$)**: Having the **exact same shape**, even if the sizes are different. One triangle is an exact enlargement or reduction of the other (possibly turned or flipped).
- **Equiangular**: Having all three pairs of corresponding interior angles equal. In SA CAPS, the short reason for equiangular triangles is $\angle\angle\angle$.
- **Proportional Sides**: Corresponding sides whose lengths divide to give the **exact same constant ratio**. In SA CAPS, the short reason is $\text{sides in prop.}$.
- **Scale Factor ($k$)**: The constant number you **multiply** every side of the first triangle by to obtain the matching side of the second triangle. If $k = 1$, the triangles are **both congruent and similar**.
- **Corresponding Vertices**: Vertices that match each other in the exact same position in a similarity statement. In $\triangle PQR \mid\mid\mid \triangle YZX$, $P \leftrightarrow Y$, $Q \leftrightarrow Z$, and $R \leftrightarrow X$.
- **Cross-Multiplication**: Clearing two equal fractions by multiplying diagonally across the equals sign (from $\dfrac{a}{w} = \dfrac{b}{c}$ to $bw = ac$).
- **Deduction ("Hence Deduce")**: A fact that follows straight after proving similarity, justified on the **exact same line** with reason $\mid\mid\mid \triangle\text{s}$.

---

## Core Rules: Testing and Proving Similarity in SA CAPS

For **triangles only**, you do **not** need to check both angles and sides. Either one of these two conditions is enough to prove two triangles similar:

1. **Equiangular Triangles ($\angle\angle\angle$)**: All three pairs of corresponding angles are equal. *(Tip: if two pairs of angles are equal, the third pair is automatically equal because $\text{sum of }\angle\text{s in }\triangle$ is $180^\circ$.)*
2. **Corresponding Sides in Proportion ($\text{sides in prop.}$)**: Pair the **shortest-to-shortest**, **middle-to-middle**, and **longest-to-longest** sides. If all three ratios equal the same scale factor $k$, the triangles are similar.

> **Congruent vs Similar:** Every pair of **congruent** triangles ($\equiv$) is automatically **similar** ($\mid\mid\mid$) with scale factor $k = 1$. However, similar triangles are **not** necessarily congruent because their sizes can differ ($k \neq 1$).

> **Formal SA CAPS Proof Format:** Always write the statement and its bracketed reason on the **exact same line** (never in a two-column table):
>
> - Always open unnumbered by naming both triangles: $\text{In } \triangle\dots \text{ and } \triangle\dots:$
> - Write **3 numbered statement lines**, each with its same-line reason: $\text{Statement} \quad (\text{Reason})$
> - Conclude on Line 4 with exact matching vertex order: $\therefore \triangle\dots \mid\mid\mid \triangle\dots \quad (\angle\angle\angle)$ or $\therefore \triangle\dots \mid\mid\mid \triangle\dots \quad (\text{sides in prop.})$
> - Equal angles or proportional sides deduced from similarity: $\angle P = \angle X \quad (\mid\mid\mid \triangle\text{s})$ or $\dfrac{PQ}{XY} = \dfrac{QR}{YZ} = \dfrac{PR}{XZ} \quad (\mid\mid\mid \triangle\text{s})$

---

## Worked Example 1: Testing Similarity via Equiangular Triangles and Vertex Order (KP 1)

In $\triangle PQR$, $\angle P = 45^\circ$ and $\angle Q = 65^\circ$. In $\triangle XYZ$, $\angle X = 45^\circ$ and $\angle Z = 70^\circ$. Test whether $\triangle PQR$ and $\triangle XYZ$ are similar, state the exact vertex order, and write the three-way proportional side ratio statement.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Triangles PQR and XYZ with P=45 degrees, Q=65 degrees, X=45 degrees, and Z=70 degrees.",
  "points": {
    "P": {
      "x": 88.13,
      "y": 70.39,
      "label": "P",
      "labelOffset": {
        "dx": -2.94,
        "dy": -17.76
      },
      "showDot": true
    },
    "Q": {
      "x": 62.57,
      "y": 180.23,
      "label": "Q",
      "labelOffset": {
        "dx": -12.86,
        "dy": 12.59
      },
      "showDot": true
    },
    "R": {
      "x": 145.6,
      "y": 162.72,
      "label": "R",
      "labelOffset": {
        "dx": 16.56,
        "dy": 7.06
      },
      "showDot": true
    },
    "X": {
      "x": 354.89,
      "y": 170.95,
      "label": "X",
      "labelOffset": {
        "dx": 15.4,
        "dy": 9.32
      },
      "showDot": true
    },
    "Y": {
      "x": 267.95,
      "y": 157.69,
      "label": "Y",
      "labelOffset": {
        "dx": -16.47,
        "dy": 7.27
      },
      "showDot": true
    },
    "Z": {
      "x": 304.64,
      "y": 102.61,
      "label": "Z",
      "labelOffset": {
        "dx": -0.42,
        "dy": -18.0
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
      "from": "X",
      "to": "Y",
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
      "from": "Y",
      "to": "Z",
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
      "vertex": "P",
      "ray1": "Q",
      "ray2": "R",
      "kind": "arc",
      "arcCount": 0,
      "radius": 20.0,
      "label": "45°",
      "labelRadius": null,
      "highlight": false,
      "id": "ang_a",
      "marker": "none",
      "labelAnchor": {
        "x": 114.4,
        "y": 48.81
      },
      "leaderTo": {
        "x": 90.35,
        "y": 83.81
      }
    },
    {
      "vertex": "Q",
      "ray1": "P",
      "ray2": "R",
      "kind": "arc",
      "arcCount": 0,
      "radius": 20.0,
      "label": "65°",
      "labelRadius": null,
      "highlight": false,
      "id": "ang_b",
      "marker": "none",
      "labelAnchor": {
        "x": 76.62,
        "y": 211.19
      },
      "leaderTo": {
        "x": 72.29,
        "y": 170.71
      }
    },
    {
      "vertex": "X",
      "ray1": "Y",
      "ray2": "Z",
      "kind": "arc",
      "arcCount": 0,
      "radius": 20.0,
      "label": "45°",
      "labelRadius": null,
      "highlight": false,
      "id": "ang_d",
      "marker": "none",
      "labelAnchor": {
        "x": 360.11,
        "y": 204.55
      },
      "leaderTo": {
        "x": 343.25,
        "y": 163.91
      }
    },
    {
      "vertex": "Z",
      "ray1": "X",
      "ray2": "Y",
      "kind": "arc",
      "arcCount": 0,
      "radius": 20.0,
      "label": "70°",
      "labelRadius": null,
      "highlight": false,
      "id": "ang_f",
      "marker": "none",
      "labelAnchor": {
        "x": 274.81,
        "y": 86.3
      },
      "leaderTo": {
        "x": 304.96,
        "y": 116.21
      }
    }
  ]
}
```

**Solution:**

1. Calculate the missing third angle $\angle R$ in $\triangle PQR$:
   $$\angle R + 45^\circ + 65^\circ = 180^\circ \quad (\text{sum of }\angle\text{s in }\triangle)$$
   $$\angle R + 110^\circ = 180^\circ$$
   $$\angle R = 70^\circ$$
2. Compare all three pairs of corresponding angles:
   - $\angle P = 45^\circ$ matches $\angle X = 45^\circ$ ($P \leftrightarrow X$)
   - $\angle R = 70^\circ$ matches $\angle Z = 70^\circ$ ($R \leftrightarrow Z$)
   - Therefore the remaining angles also match: $\angle Q = \angle Y$ ($\text{sum of }\angle\text{s in }\triangle$, both $65^\circ$)
3. Write the similarity statement and matching three-way side ratios in exact vertex order:
   $$\therefore \triangle PQR \mid\mid\mid \triangle XYZ \quad (\angle\angle\angle)$$
   $$\dfrac{PQ}{XY} = \dfrac{QR}{YZ} = \dfrac{PR}{XZ} \quad (\mid\mid\mid \triangle\text{s})$$

---

## Worked Example 2: Testing Similarity via Sides in Proportion (KP 1)

Triangle $\triangle PQR$ has sides $4\text{ cm}$, $6\text{ cm}$, and $8\text{ cm}$. Triangle $\triangle XYZ$ has sides $6\text{ cm}$, $9\text{ cm}$, and $12\text{ cm}$. Test whether the two triangles are similar.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Triangles PQR with sides 4, 6, 8 cm and XYZ with proportional sides 6, 9, 12 cm.",
  "points": {
    "P": {
      "x": 351.52,
      "y": 83.62,
      "label": "P",
      "labelOffset": {
        "dx": 9.12,
        "dy": -15.52
      },
      "showDot": true
    },
    "Q": {
      "x": 300.56,
      "y": 120.99,
      "label": "Q",
      "labelOffset": {
        "dx": -17.3,
        "dy": -4.96
      },
      "showDot": true
    },
    "R": {
      "x": 335.73,
      "y": 209.04,
      "label": "R",
      "labelOffset": {
        "dx": 2.29,
        "dy": 17.85
      },
      "showDot": true
    },
    "X": {
      "x": 66.53,
      "y": 196.05,
      "label": "X",
      "labelOffset": {
        "dx": -10.82,
        "dy": 14.38
      },
      "showDot": true
    },
    "Y": {
      "x": 131.28,
      "y": 159.04,
      "label": "Y",
      "labelOffset": {
        "dx": 16.63,
        "dy": 6.88
      },
      "showDot": true
    },
    "Z": {
      "x": 101.78,
      "y": 51.11,
      "label": "Z",
      "labelOffset": {
        "dx": -0.25,
        "dy": -18.0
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
      "label": "4 cm",
      "labelOffset": {
        "dx": -15.68,
        "dy": -21.38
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
      "label": "6 cm",
      "labelOffset": {
        "dx": -27.05,
        "dy": 10.81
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
      "label": "8 cm",
      "labelOffset": {
        "dx": 27.43,
        "dy": 3.45
      },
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
      "label": "6 cm",
      "labelOffset": {
        "dx": 12.43,
        "dy": 21.73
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
      "label": "9 cm",
      "labelOffset": {
        "dx": 27.66,
        "dy": -7.56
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
      "label": "12 cm",
      "labelOffset": {
        "dx": -31.35,
        "dy": -7.62
      },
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
  "angles": []
}
```

**Solution:**

1. Sort each triangle's sides from **shortest to longest**:
   - $\triangle PQR$: $4\text{ cm}$ (shortest), $6\text{ cm}$ (middle), $8\text{ cm}$ (longest)
   - $\triangle XYZ$: $6\text{ cm}$ (shortest), $9\text{ cm}$ (middle), $12\text{ cm}$ (longest)
2. Divide each corresponding pair (second triangle over first triangle):
   $$\dfrac{XY}{PQ} = \dfrac{6}{4}$$
   $$\dfrac{XY}{PQ} = 1{,}5$$
   $$\dfrac{YZ}{QR} = \dfrac{9}{6}$$
   $$\dfrac{YZ}{QR} = 1{,}5$$
   $$\dfrac{XZ}{PR} = \dfrac{12}{8}$$
   $$\dfrac{XZ}{PR} = 1{,}5$$
3. All three ratios equal the same scale factor $k = 1{,}5$:
   $$\therefore \triangle PQR \mid\mid\mid \triangle XYZ \quad (\text{sides in prop.})$$

---

## Worked Example 3: Formal 4-Line Equiangular ($\angle\angle\angle$) Similarity Proof (KP 2)

The rotated triangles below have $\angle P = 52^\circ$, $\angle Q = 68^\circ$, $\angle Y = 52^\circ$, and $\angle Z = 68^\circ$. Complete the formal 4-line SA CAPS proof that $\triangle PQR \mid\mid\mid \triangle YZX$.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Rotated similar triangles PQR and YZX with matching given angles 52 degrees and 68 degrees.",
  "points": {
    "P": {
      "x": 354.31,
      "y": 85.84,
      "label": "P",
      "labelOffset": {
        "dx": 14.0,
        "dy": -11.31
      },
      "showDot": true
    },
    "Q": {
      "x": 247.37,
      "y": 110.4,
      "label": "Q",
      "labelOffset": {
        "dx": -16.8,
        "dy": -6.47
      },
      "showDot": true
    },
    "R": {
      "x": 304.54,
      "y": 192.26,
      "label": "R",
      "labelOffset": {
        "dx": 1.55,
        "dy": 17.93
      },
      "showDot": true
    },
    "Y": {
      "x": 69.74,
      "y": 76.29,
      "label": "Y",
      "labelOffset": {
        "dx": -6.49,
        "dy": -16.79
      },
      "showDot": true
    },
    "Z": {
      "x": 132.49,
      "y": 134.51,
      "label": "Z",
      "labelOffset": {
        "dx": 17.79,
        "dy": 2.77
      },
      "showDot": true
    },
    "X": {
      "x": 61.98,
      "y": 167.59,
      "label": "X",
      "labelOffset": {
        "dx": -10.29,
        "dy": 14.77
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
      "from": "Y",
      "to": "Z",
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
      "from": "Z",
      "to": "X",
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
      "from": "Y",
      "to": "X",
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
        "Y",
        "Z",
        "X"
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
      "label": "52°",
      "labelRadius": null,
      "highlight": false,
      "id": "ang_a",
      "marker": "none",
      "labelAnchor": {
        "x": 337.85,
        "y": 56.08
      },
      "leaderTo": {
        "x": 343.72,
        "y": 94.4
      }
    },
    {
      "vertex": "Q",
      "ray1": "P",
      "ray2": "R",
      "kind": "arc",
      "arcCount": 0,
      "radius": 20.0,
      "label": "68°",
      "labelRadius": null,
      "highlight": false,
      "id": "ang_b",
      "marker": "none",
      "labelAnchor": {
        "x": 220.92,
        "y": 131.76
      },
      "leaderTo": {
        "x": 260.07,
        "y": 115.29
      }
    },
    {
      "vertex": "Y",
      "ray1": "Z",
      "ray2": "X",
      "kind": "arc",
      "arcCount": 0,
      "radius": 20.0,
      "label": "52°",
      "labelRadius": null,
      "highlight": false,
      "id": "ang_d",
      "marker": "none",
      "labelAnchor": {
        "x": 91.07,
        "y": 49.81
      },
      "leaderTo": {
        "x": 74.65,
        "y": 88.98
      }
    },
    {
      "vertex": "Z",
      "ray1": "Y",
      "ray2": "X",
      "kind": "arc",
      "arcCount": 0,
      "radius": 20.0,
      "label": "68°",
      "labelRadius": null,
      "highlight": false,
      "id": "ang_e",
      "marker": "none",
      "labelAnchor": {
        "x": 150.08,
        "y": 163.61
      },
      "leaderTo": {
        "x": 119.05,
        "y": 132.41
      }
    }
  ]
}
```

**Solution:**

$\text{In } \triangle PQR \text{ and } \triangle YZX:$

1. $\angle P = \angle Y \quad (\text{Given})$
2. $\angle Q = \angle Z \quad (\text{Given})$
3. $\angle R = \angle X \quad (\text{sum of }\angle\text{s in }\triangle)$
4. $\therefore \triangle PQR \mid\mid\mid \triangle YZX \quad (\angle\angle\angle)$

*(Note: For Line 3, SA CAPS also accepts $\text{3rd }\angle\text{ of }\triangle$. If the second triangle gives a different pair of angles, first subtract from $180^\circ$ using $\text{sum of }\angle\text{s in }\triangle$ to match all three pairs.)*

---

## Worked Example 4: Formal 4-Line Proportional Sides ($\text{sides in prop.}$) Similarity Proof (KP 3)

In $\triangle PQR$, $PQ = 3\text{ cm}$, $QR = 5\text{ cm}$, and $PR = 6\text{ cm}$. In $\triangle XYZ$, $XY = 6\text{ cm}$, $YZ = 10\text{ cm}$, and $XZ = 12\text{ cm}$. Complete the formal 4-line SA CAPS proof that $\triangle PQR \mid\mid\mid \triangle XYZ$.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Triangles PQR with sides 3, 5, 6 cm and XYZ with proportional sides 6, 10, 12 cm.",
  "points": {
    "P": {
      "x": 154.58,
      "y": 130.2,
      "label": "P",
      "labelOffset": {
        "dx": 17.73,
        "dy": 3.09
      },
      "showDot": true
    },
    "Q": {
      "x": 116.35,
      "y": 100.33,
      "label": "Q",
      "labelOffset": {
        "dx": -1.59,
        "dy": -17.93
      },
      "showDot": true
    },
    "R": {
      "x": 62.41,
      "y": 160.58,
      "label": "R",
      "labelOffset": {
        "dx": -15.06,
        "dy": 9.86
      },
      "showDot": true
    },
    "X": {
      "x": 241.95,
      "y": 108.64,
      "label": "X",
      "labelOffset": {
        "dx": -14.16,
        "dy": -11.12
      },
      "showDot": true
    },
    "Y": {
      "x": 265.0,
      "y": 161.05,
      "label": "Y",
      "labelOffset": {
        "dx": -7.09,
        "dy": 16.55
      },
      "showDot": true
    },
    "Z": {
      "x": 354.73,
      "y": 128.56,
      "label": "Z",
      "labelOffset": {
        "dx": 17.93,
        "dy": -1.55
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
      "label": "3 cm",
      "labelOffset": {
        "dx": 16.53,
        "dy": -21.16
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
      "label": "5 cm",
      "labelOffset": {
        "dx": -21.17,
        "dy": -18.95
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
      "label": "6 cm",
      "labelOffset": {
        "dx": 6.81,
        "dy": 20.65
      },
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
      "label": "6 cm",
      "labelOffset": {
        "dx": -26.73,
        "dy": 11.75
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
        "dx": 8.03,
        "dy": 22.18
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
      "label": "12 cm",
      "labelOffset": {
        "dx": 3.41,
        "dy": -19.3
      },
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
  "angles": []
}
```

**Solution:**

$\text{In } \triangle PQR \text{ and } \triangle XYZ:$

1. $\dfrac{XY}{PQ} = 2 \quad (\text{Given})$
2. $\dfrac{YZ}{QR} = 2 \quad (\text{Given})$
3. $\dfrac{XZ}{PR} = 2 \quad (\text{Given})$
4. $\therefore \triangle PQR \mid\mid\mid \triangle XYZ \quad (\text{sides in prop.})$

---

## Worked Example 5: Deducing Unknown Angles from Given Similarity (KP 4)

You are given that $\triangle PQR \mid\mid\mid \triangle YZX$, with $\angle P = 51^\circ$ and $\angle Z = 63^\circ$. Calculate (a) $\angle Y$ in one step, and (b) $w = \angle X$ using the triangle angle sum.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Similar triangles PQR and YZX with angle P=51 degrees, angle Z=63 degrees, and unknown angle X=w.",
  "points": {
    "P": {
      "x": 163.36,
      "y": 174.83,
      "label": "P",
      "labelOffset": {
        "dx": 12.19,
        "dy": 13.24
      },
      "showDot": true
    },
    "Q": {
      "x": 131.81,
      "y": 72.43,
      "label": "Q",
      "labelOffset": {
        "dx": 4.47,
        "dy": -17.44
      },
      "showDot": true
    },
    "R": {
      "x": 66.39,
      "y": 135.89,
      "label": "R",
      "labelOffset": {
        "dx": -17.66,
        "dy": 3.47
      },
      "showDot": true
    },
    "Y": {
      "x": 342.79,
      "y": 173.2,
      "label": "Y",
      "labelOffset": {
        "dx": 4.43,
        "dy": 17.45
      },
      "showDot": true
    },
    "Z": {
      "x": 289.36,
      "y": 108.93,
      "label": "Z",
      "labelOffset": {
        "dx": -17.04,
        "dy": -5.79
      },
      "showDot": true
    },
    "X": {
      "x": 358.71,
      "y": 93.27,
      "label": "X",
      "labelOffset": {
        "dx": 12.56,
        "dy": -12.89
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
      "from": "Y",
      "to": "Z",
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
      "from": "Z",
      "to": "X",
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
      "from": "Y",
      "to": "X",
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
        "Y",
        "Z",
        "X"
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
      "label": "51°",
      "labelRadius": null,
      "highlight": false,
      "id": "ang_a",
      "marker": "none",
      "labelAnchor": {
        "x": 147.73,
        "y": 205.02
      },
      "leaderTo": {
        "x": 154.15,
        "y": 164.82
      }
    },
    {
      "vertex": "Z",
      "ray1": "Y",
      "ray2": "X",
      "kind": "arc",
      "arcCount": 0,
      "radius": 20.0,
      "label": "63°",
      "labelRadius": null,
      "highlight": false,
      "id": "ang_e",
      "marker": "none",
      "labelAnchor": {
        "x": 277.05,
        "y": 77.24
      },
      "leaderTo": {
        "x": 302.24,
        "y": 113.31
      }
    },
    {
      "vertex": "X",
      "ray1": "Y",
      "ray2": "Z",
      "kind": "arc",
      "arcCount": 0,
      "radius": 20.0,
      "label": "w",
      "labelRadius": null,
      "highlight": true,
      "id": "ang_f",
      "marker": "none",
      "labelAnchor": {
        "x": 349.49,
        "y": 60.54
      },
      "leaderTo": {
        "x": 349.22,
        "y": 103.01
      }
    }
  ]
}
```

**Solution:**

1. Read the vertex order from $\triangle PQR \mid\mid\mid \triangle YZX$: $P \leftrightarrow Y$, $Q \leftrightarrow Z$, and $R \leftrightarrow X$.
2. Part (a) — Transfer corresponding angle $\angle P$ directly to $\angle Y$:
   $$\angle Y = 51^\circ \quad (\mid\mid\mid \triangle\text{s})$$
3. Part (b) — Use the interior angle sum of $\triangle YZX$ to calculate $w = \angle X$:
   $$w + 51^\circ + 63^\circ = 180^\circ \quad (\text{sum of }\angle\text{s in }\triangle)$$
   $$w + 114^\circ = 180^\circ$$
   $$w = 66^\circ$$

---

## Worked Example 6: Calculating an Unknown Side in the Numerator (KP 4)

Given $\triangle PQR \mid\mid\mid \triangle XYZ$ with $PQ = w\text{ cm}$, $XY = 8\text{ cm}$, $QR = 9\text{ cm}$, and $YZ = 6\text{ cm}$, calculate $w$ with its SA CAPS reason.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Similar triangles PQR and XYZ with PQ=w cm, QR=9 cm, XY=8 cm, and YZ=6 cm.",
  "points": {
    "P": {
      "x": 315.54,
      "y": 185.95,
      "label": "P",
      "labelOffset": {
        "dx": 1.6,
        "dy": 17.93
      },
      "showDot": true
    },
    "Q": {
      "x": 351.83,
      "y": 79.99,
      "label": "Q",
      "labelOffset": {
        "dx": 13.97,
        "dy": -11.35
      },
      "showDot": true
    },
    "R": {
      "x": 262.75,
      "y": 91.07,
      "label": "R",
      "labelOffset": {
        "dx": -16.05,
        "dy": -8.15
      },
      "showDot": true
    },
    "X": {
      "x": 59.51,
      "y": 147.88,
      "label": "X",
      "labelOffset": {
        "dx": -14.44,
        "dy": 10.75
      },
      "showDot": true
    },
    "Y": {
      "x": 144.73,
      "y": 128.75,
      "label": "Y",
      "labelOffset": {
        "dx": 16.98,
        "dy": 5.96
      },
      "showDot": true
    },
    "Z": {
      "x": 101.0,
      "y": 74.07,
      "label": "Z",
      "labelOffset": {
        "dx": -1.46,
        "dy": -17.94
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
      "label": "w cm",
      "labelOffset": {
        "dx": 27.4,
        "dy": 9.39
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
      "label": "9 cm",
      "labelOffset": {
        "dx": -2.2,
        "dy": -17.7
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
      "label": "8 cm",
      "labelOffset": {
        "dx": 4.35,
        "dy": 19.38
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
      "label": "6 cm",
      "labelOffset": {
        "dx": 22.44,
        "dy": -17.95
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
  "angles": []
}
```

**Solution:**

1. Pair corresponding sides keeping $\triangle PQR$ in both numerators and $\triangle XYZ$ in both denominators:
   $$\dfrac{PQ}{XY} = \dfrac{QR}{YZ} \quad (\mid\mid\mid \triangle\text{s})$$
2. Substitute the given lengths so $w$ sits cleanly in the numerator:
   $$\dfrac{w}{8} = \dfrac{9}{6} \quad (\mid\mid\mid \triangle\text{s})$$
3. Multiply both sides by $8$ to isolate $w$:
   $$w = \dfrac{9 \times 8}{6}$$
   $$w = \dfrac{72}{6}$$
   $$w = 12\text{ cm}$$

---

## Worked Example 7: Calculating an Unknown Side in the Denominator (KP 4)

Given $\triangle PQR \mid\mid\mid \triangle XYZ$ with $PQ = 6\text{ cm}$, $XY = w\text{ cm}$, $QR = 9\text{ cm}$, and $YZ = 12\text{ cm}$, calculate $w$ with its SA CAPS reason.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Similar triangles PQR and XYZ with PQ=6 cm, QR=9 cm, XY=w cm, and YZ=12 cm.",
  "points": {
    "P": {
      "x": 275.66,
      "y": 171.68,
      "label": "P",
      "labelOffset": {
        "dx": -9.31,
        "dy": 15.41
      },
      "showDot": true
    },
    "Q": {
      "x": 366.91,
      "y": 105.7,
      "label": "Q",
      "labelOffset": {
        "dx": 17.98,
        "dy": -0.9
      },
      "showDot": true
    },
    "R": {
      "x": 291.36,
      "y": 61.84,
      "label": "R",
      "labelOffset": {
        "dx": -7.85,
        "dy": -16.2
      },
      "showDot": true
    },
    "X": {
      "x": 74.59,
      "y": 197.88,
      "label": "X",
      "labelOffset": {
        "dx": -7.24,
        "dy": 16.48
      },
      "showDot": true
    },
    "Y": {
      "x": 76.26,
      "y": 65.02,
      "label": "Y",
      "labelOffset": {
        "dx": -9.61,
        "dy": -15.22
      },
      "showDot": true
    },
    "Z": {
      "x": 169.89,
      "y": 108.13,
      "label": "Z",
      "labelOffset": {
        "dx": 17.76,
        "dy": -2.9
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
      "label": "6 cm",
      "labelOffset": {
        "dx": 15.49,
        "dy": 21.42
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
      "label": "9 cm",
      "labelOffset": {
        "dx": 12.62,
        "dy": -21.73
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
      "label": "w cm",
      "labelOffset": {
        "dx": -26.47,
        "dy": -0.33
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
      "label": "12 cm",
      "labelOffset": {
        "dx": 10.59,
        "dy": -22.99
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
  "angles": []
}
```

**Solution:**

1. Write the matching ratio equation with $\triangle PQR$ on top and $\triangle XYZ$ on the bottom:
   $$\dfrac{PQ}{XY} = \dfrac{QR}{YZ} \quad (\mid\mid\mid \triangle\text{s})$$
2. Substitute the lengths — notice $w$ sits in the denominator:
   $$\dfrac{6}{w} = \dfrac{9}{12} \quad (\mid\mid\mid \triangle\text{s})$$
3. Cross-multiply to clear both denominators:
   $$9w = 6 \times 12$$
   $$9w = 72$$
4. Divide both sides by $9$:
   $$w = 8\text{ cm}$$

---

## Worked Example 8: Formal Two-Part Proof and "Hence Deduce" (KP 4)

In $\triangle PQR$, $PQ = 3\text{ cm}$, $QR = 5\text{ cm}$, $PR = 6\text{ cm}$, and $\angle P = 56^\circ$. In $\triangle XYZ$, $XY = 6\text{ cm}$, $YZ = 10\text{ cm}$, and $XZ = 12\text{ cm}$. Part 1: Prove formally that $\triangle PQR \mid\mid\mid \triangle XYZ$. Part 2: Hence deduce $w = \angle X$.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Triangles PQR (3, 5, 6 cm, angle P=56 degrees) and XYZ (6, 10, 12 cm, unknown angle X=w).",
  "points": {
    "P": {
      "x": 71.68,
      "y": 177.49,
      "label": "P",
      "labelOffset": {
        "dx": -15.04,
        "dy": 9.89
      },
      "showDot": true
    },
    "Q": {
      "x": 123.89,
      "y": 172.72,
      "label": "Q",
      "labelOffset": {
        "dx": 13.44,
        "dy": 11.97
      },
      "showDot": true
    },
    "R": {
      "x": 121.76,
      "y": 85.35,
      "label": "R",
      "labelOffset": {
        "dx": 4.22,
        "dy": -17.5
      },
      "showDot": true
    },
    "X": {
      "x": 262.86,
      "y": 96.68,
      "label": "X",
      "labelOffset": {
        "dx": -8.09,
        "dy": -16.08
      },
      "showDot": true
    },
    "Y": {
      "x": 261.32,
      "y": 158.53,
      "label": "Y",
      "labelOffset": {
        "dx": -13.45,
        "dy": 11.97
      },
      "showDot": true
    },
    "Z": {
      "x": 364.0,
      "y": 167.94,
      "label": "Z",
      "labelOffset": {
        "dx": 16.89,
        "dy": 6.22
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
      "label": "3 cm",
      "labelOffset": {
        "dx": 1.56,
        "dy": 17.05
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
      "label": "5 cm",
      "labelOffset": {
        "dx": 26.6,
        "dy": -0.65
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
      "label": "6 cm",
      "labelOffset": {
        "dx": -25.69,
        "dy": -13.97
      },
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
      "label": "6 cm",
      "labelOffset": {
        "dx": -26.6,
        "dy": -0.66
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
        "dx": -1.6,
        "dy": 17.41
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
      "label": "12 cm",
      "labelOffset": {
        "dx": 16.42,
        "dy": -23.3
      },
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
      "vertex": "P",
      "ray1": "Q",
      "ray2": "R",
      "kind": "arc",
      "arcCount": 0,
      "radius": 16.78,
      "label": "56°",
      "labelRadius": null,
      "highlight": false,
      "id": "ang_a",
      "marker": "none",
      "labelAnchor": {
        "x": 46.99,
        "y": 159.12
      },
      "leaderTo": {
        "x": 81.21,
        "y": 171.22
      }
    },
    {
      "vertex": "X",
      "ray1": "Y",
      "ray2": "Z",
      "kind": "arc",
      "arcCount": 0,
      "radius": 19.8,
      "label": "w",
      "labelRadius": null,
      "highlight": true,
      "id": "ang_d",
      "marker": "none",
      "labelAnchor": {
        "x": 229.97,
        "y": 88.91
      },
      "leaderTo": {
        "x": 268.91,
        "y": 108.71
      }
    }
  ]
}
```

**Solution:**

**Part 1 — Formal SA CAPS Proof:**

$\text{In } \triangle PQR \text{ and } \triangle XYZ:$

1. $\dfrac{XY}{PQ} = 2 \quad (\text{Given})$
2. $\dfrac{YZ}{QR} = 2 \quad (\text{Given})$
3. $\dfrac{XZ}{PR} = 2 \quad (\text{Given})$
4. $\therefore \triangle PQR \mid\mid\mid \triangle XYZ \quad (\text{sides in prop.})$

**Part 2 — Hence Deduce:**

5. $w = 56^\circ \quad (\mid\mid\mid \triangle\text{s})$

---

## Worked Example 9: Solving an Algebraic Linear Side in Similar Triangles (KP 4)

Given $\triangle PQR \mid\mid\mid \triangle XYZ$ with $PQ = (2w - 1)\text{ cm}$, $XY = 6\text{ cm}$, $QR = 15\text{ cm}$, and $YZ = 10\text{ cm}$, calculate $w$ with its SA CAPS reason.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Similar triangles PQR and XYZ with PQ=(2w-1) cm, QR=15 cm, XY=6 cm, and YZ=10 cm.",
  "points": {
    "P": {
      "x": 254.42,
      "y": 87.78,
      "label": "P",
      "labelOffset": {
        "dx": -14.72,
        "dy": -10.36
      },
      "showDot": true
    },
    "Q": {
      "x": 306.44,
      "y": 178.36,
      "label": "Q",
      "labelOffset": {
        "dx": -0.35,
        "dy": 18.0
      },
      "showDot": true
    },
    "R": {
      "x": 352.35,
      "y": 105.27,
      "label": "R",
      "labelOffset": {
        "dx": 16.46,
        "dy": -7.28
      },
      "showDot": true
    },
    "X": {
      "x": 60.02,
      "y": 149.34,
      "label": "X",
      "labelOffset": {
        "dx": -14.59,
        "dy": 10.54
      },
      "showDot": true
    },
    "Y": {
      "x": 140.05,
      "y": 134.0,
      "label": "Y",
      "labelOffset": {
        "dx": 16.9,
        "dy": 6.2
      },
      "showDot": true
    },
    "Z": {
      "x": 97.81,
      "y": 81.57,
      "label": "Z",
      "labelOffset": {
        "dx": -1.52,
        "dy": -17.94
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
      "label": "2w - 1 cm",
      "labelOffset": {
        "dx": -38.78,
        "dy": 22.27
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
      "label": "15 cm",
      "labelOffset": {
        "dx": 27.46,
        "dy": 17.25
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
      "label": "6 cm",
      "labelOffset": {
        "dx": 3.62,
        "dy": 18.88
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
        "dx": 24.71,
        "dy": -19.9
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
  "angles": []
}
```

**Solution:**

1. Set up the matching proportion from $\triangle PQR \mid\mid\mid \triangle XYZ$:
   $$\dfrac{2w - 1}{6} = \dfrac{15}{10} \quad (\mid\mid\mid \triangle\text{s})$$
2. Cross-multiply to clear the denominators:
   $$10(2w - 1) = 6 \times 15$$
   $$20w - 10 = 90$$
3. Add $10$ to both sides:
   $$20w = 100$$
4. Divide both sides by $20$:
   $$w = 5$$

---

## Watch Out: Common Mistakes in Similar Triangles

### Trap 1: The Additive Shift Trap (Adding Instead of Multiplying)

Adding the same number (for example $+3\text{ cm}$) to every side of a triangle does **not** produce a similar triangle! Look at $\triangle PQR$ ($4\text{ cm}, 5\text{ cm}, 6\text{ cm}$) and $\triangle XYZ$ ($7\text{ cm}, 8\text{ cm}, 9\text{ cm}$) below:

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Non-similar triangles PQR (4, 5, 6 cm) and XYZ (7, 8, 9 cm) formed by adding 3 cm to every side.",
  "points": {
    "P": {
      "x": 261.16,
      "y": 97.19,
      "label": "P",
      "labelOffset": {
        "dx": -14.19,
        "dy": -11.08
      },
      "showDot": true
    },
    "Q": {
      "x": 287.42,
      "y": 155.84,
      "label": "Q",
      "labelOffset": {
        "dx": -5.35,
        "dy": 17.19
      },
      "showDot": true
    },
    "R": {
      "x": 356.04,
      "y": 114.11,
      "label": "R",
      "labelOffset": {
        "dx": 17.69,
        "dy": -3.31
      },
      "showDot": true
    },
    "X": {
      "x": 152.88,
      "y": 172.12,
      "label": "X",
      "labelOffset": {
        "dx": 6.87,
        "dy": 16.64
      },
      "showDot": true
    },
    "Y": {
      "x": 163.33,
      "y": 84.3,
      "label": "Y",
      "labelOffset": {
        "dx": 12.39,
        "dy": -13.06
      },
      "showDot": true
    },
    "Z": {
      "x": 63.72,
      "y": 101.52,
      "label": "Z",
      "labelOffset": {
        "dx": -17.44,
        "dy": -4.44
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
      "label": "4 cm",
      "labelOffset": {
        "dx": -26.66,
        "dy": 11.94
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
      "label": "5 cm",
      "labelOffset": {
        "dx": 13.2,
        "dy": 21.71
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
      "label": "6 cm",
      "labelOffset": {
        "dx": 3.33,
        "dy": -18.66
      },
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
        "dx": 27.39,
        "dy": 3.26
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
      "label": "8 cm",
      "labelOffset": {
        "dx": -3.21,
        "dy": -18.57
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
      "label": "9 cm",
      "labelOffset": {
        "dx": -16.71,
        "dy": 21.11
      },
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
  "angles": []
}
```

- $\dfrac{7}{4} = 1{,}75$, while $\dfrac{8}{5} = 1{,}6$ and $\dfrac{9}{6} = 1{,}5$.
- Because the three ratios are **not** equal, $\triangle PQR$ and $\triangle XYZ$ are **not** similar. Always **divide** corresponding sides to check for a constant multiplier $k$.

### Trap 2: The Polygon Counterexample (Square vs Non-Square Rectangle)

Having equal angles alone is sufficient **only for triangles**—never for quadrilaterals or other polygons! Look at the $4\text{ cm} \times 4\text{ cm}$ square and the $4\text{ cm} \times 8\text{ cm}$ rectangle below:

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Square ABCD with 4 cm sides next to rectangle PQRS with sides 8 cm and 4 cm, both having 90 degree angles.",
  "points": {
    "A": {
      "x": 50.12,
      "y": 94.16,
      "label": "A",
      "labelOffset": {
        "dx": -12.73,
        "dy": -12.73
      },
      "showDot": true
    },
    "B": {
      "x": 124.13,
      "y": 94.16,
      "label": "B",
      "labelOffset": {
        "dx": 12.73,
        "dy": -12.73
      },
      "showDot": true
    },
    "C": {
      "x": 124.13,
      "y": 168.16,
      "label": "C",
      "labelOffset": {
        "dx": 12.73,
        "dy": 12.73
      },
      "showDot": true
    },
    "D": {
      "x": 50.12,
      "y": 168.16,
      "label": "D",
      "labelOffset": {
        "dx": -12.73,
        "dy": 12.73
      },
      "showDot": true
    },
    "P": {
      "x": 198.13,
      "y": 94.16,
      "label": "P",
      "labelOffset": {
        "dx": -12.73,
        "dy": -12.73
      },
      "showDot": true
    },
    "Q": {
      "x": 342.44,
      "y": 94.16,
      "label": "Q",
      "labelOffset": {
        "dx": 12.73,
        "dy": -12.73
      },
      "showDot": true
    },
    "R": {
      "x": 342.44,
      "y": 168.16,
      "label": "R",
      "labelOffset": {
        "dx": 12.73,
        "dy": 12.73
      },
      "showDot": true
    },
    "S": {
      "x": 198.13,
      "y": 168.16,
      "label": "S",
      "labelOffset": {
        "dx": -12.73,
        "dy": 12.73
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
      "label": "4 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": -15.05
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
      "label": "4 cm",
      "labelOffset": {
        "dx": 26.32,
        "dy": 0.0
      },
      "id": "seg_bc"
    },
    {
      "from": "C",
      "to": "D",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_cd"
    },
    {
      "from": "D",
      "to": "A",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_da"
    },
    {
      "from": "P",
      "to": "Q",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "8 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": -15.05
      },
      "id": "seg_pq"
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
      "label": "4 cm",
      "labelOffset": {
        "dx": 26.32,
        "dy": 0.0
      },
      "id": "seg_qr"
    },
    {
      "from": "R",
      "to": "S",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_rs"
    },
    {
      "from": "S",
      "to": "P",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_sp"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "A",
        "B",
        "C",
        "D"
      ],
      "fill": "rgba(14, 165, 233, 0.08)"
    },
    {
      "vertices": [
        "P",
        "Q",
        "R",
        "S"
      ],
      "fill": "rgba(245, 158, 11, 0.08)"
    }
  ],
  "angles": [
    {
      "vertex": "A",
      "ray1": "B",
      "ray2": "D",
      "kind": "right",
      "arcCount": 0,
      "radius": 11.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_a"
    },
    {
      "vertex": "B",
      "ray1": "A",
      "ray2": "C",
      "kind": "right",
      "arcCount": 0,
      "radius": 11.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_b"
    },
    {
      "vertex": "P",
      "ray1": "Q",
      "ray2": "S",
      "kind": "right",
      "arcCount": 0,
      "radius": 11.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_p"
    },
    {
      "vertex": "Q",
      "ray1": "P",
      "ray2": "R",
      "kind": "right",
      "arcCount": 0,
      "radius": 11.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_q"
    }
  ]
}
```

- Every angle in both shapes is $90^\circ$, so the two quadrilaterals are equiangular.
- Yet the side ratios do **not** match: $\dfrac{8}{4} = 2$ while $\dfrac{4}{4} = 1$. Therefore the square and rectangle are **not** similar.

### Trap 3: Matching Vertices Alphabetically on Rotated or Reflected Triangles

When the second triangle is rotated or flipped, matching letters alphabetically ($P \leftrightarrow X$, $Q \leftrightarrow Y$, $R \leftrightarrow Z$) is usually **wrong**:

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Rotated and reflected similar triangles PQR and YZX showing why alphabetical matching P to X is wrong.",
  "points": {
    "P": {
      "x": 161.73,
      "y": 80.82,
      "label": "P",
      "labelOffset": {
        "dx": 10.86,
        "dy": -14.35
      },
      "showDot": true
    },
    "Q": {
      "x": 71.53,
      "y": 134.77,
      "label": "Q",
      "labelOffset": {
        "dx": -18.0,
        "dy": -0.35
      },
      "showDot": true
    },
    "R": {
      "x": 135.82,
      "y": 176.71,
      "label": "R",
      "labelOffset": {
        "dx": 6.42,
        "dy": 16.82
      },
      "showDot": true
    },
    "Y": {
      "x": 330.88,
      "y": 175.06,
      "label": "Y",
      "labelOffset": {
        "dx": -0.54,
        "dy": 17.99
      },
      "showDot": true
    },
    "Z": {
      "x": 363.85,
      "y": 100.0,
      "label": "Z",
      "labelOffset": {
        "dx": 14.87,
        "dy": -10.14
      },
      "showDot": true
    },
    "X": {
      "x": 304.01,
      "y": 102.38,
      "label": "X",
      "labelOffset": {
        "dx": -14.97,
        "dy": -9.99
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
      "from": "Y",
      "to": "Z",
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
      "from": "Z",
      "to": "X",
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
      "from": "Y",
      "to": "X",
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
        "Y",
        "Z",
        "X"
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
      "label": "44°",
      "labelRadius": null,
      "highlight": false,
      "id": "ang_a",
      "marker": "none",
      "labelAnchor": {
        "x": 194.22,
        "y": 90.83
      },
      "leaderTo": {
        "x": 153.52,
        "y": 91.66
      }
    },
    {
      "vertex": "Q",
      "ray1": "P",
      "ray2": "R",
      "kind": "arc",
      "arcCount": 0,
      "radius": 20.0,
      "label": "64°",
      "labelRadius": null,
      "highlight": false,
      "id": "ang_b",
      "marker": "none",
      "labelAnchor": {
        "x": 49.17,
        "y": 160.38
      },
      "leaderTo": {
        "x": 85.13,
        "y": 135.04
      }
    },
    {
      "vertex": "Y",
      "ray1": "Z",
      "ray2": "X",
      "kind": "arc",
      "arcCount": 0,
      "radius": 20.0,
      "label": "44°",
      "labelRadius": null,
      "highlight": false,
      "id": "ang_d",
      "marker": "none",
      "labelAnchor": {
        "x": 300.94,
        "y": 191.17
      },
      "leaderTo": {
        "x": 331.29,
        "y": 161.47
      }
    },
    {
      "vertex": "Z",
      "ray1": "Y",
      "ray2": "X",
      "kind": "arc",
      "arcCount": 0,
      "radius": 19.16,
      "label": "64°",
      "labelRadius": null,
      "highlight": false,
      "id": "ang_e",
      "marker": "none",
      "labelAnchor": {
        "x": 350.21,
        "y": 69.77
      },
      "leaderTo": {
        "x": 353.08,
        "y": 107.34
      }
    }
  ]
}
```

- Here $\angle P = 44^\circ$ matches $\angle Y = 44^\circ$, and $\angle Q = 64^\circ$ matches $\angle Z = 64^\circ$, so the true order is $\triangle PQR \mid\mid\mid \triangle YZX$ (not $\triangle XYZ$).
- Always read vertex correspondence directly from the given similarity statement or from equal angle/sorted side markings.

### Trap 4: The Inverted Fraction Trap

When writing a proportion from $\triangle PQR \mid\mid\mid \triangle XYZ$, keep $\triangle PQR$ in **every** numerator and $\triangle XYZ$ in **every** denominator. Never flip one of the fractions upside down!

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Similar triangles PQR and XYZ illustrating how inverting one fraction in a proportion gives the wrong answer.",
  "points": {
    "P": {
      "x": 175.72,
      "y": 103.43,
      "label": "P",
      "labelOffset": {
        "dx": 17.09,
        "dy": -5.65
      },
      "showDot": true
    },
    "Q": {
      "x": 71.0,
      "y": 92.94,
      "label": "Q",
      "labelOffset": {
        "dx": -14.43,
        "dy": -10.76
      },
      "showDot": true
    },
    "R": {
      "x": 102.56,
      "y": 169.96,
      "label": "R",
      "labelOffset": {
        "dx": -3.96,
        "dy": 17.56
      },
      "showDot": true
    },
    "X": {
      "x": 363.32,
      "y": 127.76,
      "label": "X",
      "labelOffset": {
        "dx": 17.89,
        "dy": 1.98
      },
      "showDot": true
    },
    "Y": {
      "x": 285.11,
      "y": 152.7,
      "label": "Y",
      "labelOffset": {
        "dx": -11.88,
        "dy": 13.52
      },
      "showDot": true
    },
    "Z": {
      "x": 296.73,
      "y": 88.82,
      "label": "Z",
      "labelOffset": {
        "dx": -7.52,
        "dy": -16.35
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
      "label": "w cm",
      "labelOffset": {
        "dx": 1.73,
        "dy": -17.23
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
      "label": "12 cm",
      "labelOffset": {
        "dx": -30.28,
        "dy": 12.41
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
      "label": "6 cm",
      "labelOffset": {
        "dx": 6.55,
        "dy": 20.55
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
      "label": "8 cm",
      "labelOffset": {
        "dx": -27.65,
        "dy": -5.03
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
  "angles": []
}
```

- **Wrong:** $\dfrac{w}{6} = \dfrac{8}{12}$ (mixing $\triangle PQR$ on top of the left fraction with $\triangle XYZ$ on top of the right fraction gives $w = 4\text{ cm}$).
- **Right:** $\dfrac{w}{6} = \dfrac{12}{8} \quad (\mid\mid\mid \triangle\text{s})$, which gives $8w = 72$ and $w = 9\text{ cm}$.
