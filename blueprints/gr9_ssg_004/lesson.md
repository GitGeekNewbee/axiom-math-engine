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

## Core Rules: Testing Similarity in SA CAPS

For **triangles only**, you do **not** need to check both angles and sides. Either one of these two conditions is enough to prove two triangles similar:

1. **Equiangular Triangles ($\angle\angle\angle$)**: All three pairs of corresponding angles are equal. *(Tip: if two pairs of angles are equal, the third pair is automatically equal because $\text{sum of }\angle\text{s in }\triangle$ is $180^\circ$.)*
2. **Corresponding Sides in Proportion ($\text{sides in prop.}$)**: Pair the **shortest-to-shortest**, **middle-to-middle**, and **longest-to-longest** sides. If all three ratios equal the same scale factor $k$, the triangles are similar.

> **Congruent vs Similar:** Every pair of **congruent** triangles ($\equiv$) is automatically **similar** ($\mid\mid\mid$) with scale factor $k = 1$. However, similar triangles are **not** necessarily congruent because their sizes can differ ($k \neq 1$).

> **Formal SA CAPS Format:** Always write the statement and its bracketed reason on the **exact same line**:
>
> - Similarity condition: $\therefore \triangle PQR \mid\mid\mid \triangle XYZ \quad (\angle\angle\angle)$ or $\therefore \triangle PQR \mid\mid\mid \triangle XYZ \quad (\text{sides in prop.})$
> - Equal angles or proportional sides from similarity: $\angle P = \angle X \quad (\mid\mid\mid \triangle\text{s})$ or $\dfrac{PQ}{XY} = \dfrac{QR}{YZ} = \dfrac{PR}{XZ} \quad (\mid\mid\mid \triangle\text{s})$

---

## Worked Example 1: Testing Similarity via Equiangular Triangles (KP 1)

In $\triangle PQR$, $\angle P = 45^\circ$ and $\angle Q = 65^\circ$. In $\triangle XYZ$, $\angle X = 45^\circ$ and $\angle Z = 70^\circ$. Test whether $\triangle PQR$ and $\triangle XYZ$ are similar, and state the SA CAPS reason.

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
      "x": 239.86,
      "y": 140.84,
      "label": "P",
      "labelOffset": {
        "dx": -17.55,
        "dy": 3.98
      },
      "showDot": true
    },
    "Q": {
      "x": 348.5,
      "y": 159.45,
      "label": "Q",
      "labelOffset": {
        "dx": 13.33,
        "dy": 12.1
      },
      "showDot": true
    },
    "R": {
      "x": 326.65,
      "y": 79.45,
      "label": "R",
      "labelOffset": {
        "dx": 6.08,
        "dy": -16.94
      },
      "showDot": true
    },
    "X": {
      "x": 56.18,
      "y": 181.59,
      "label": "X",
      "labelOffset": {
        "dx": -8.44,
        "dy": 15.9
      },
      "showDot": true
    },
    "Y": {
      "x": 64.35,
      "y": 96.01,
      "label": "Y",
      "labelOffset": {
        "dx": -8.19,
        "dy": -16.03
      },
      "showDot": true
    },
    "Z": {
      "x": 120.12,
      "y": 128.79,
      "label": "Z",
      "labelOffset": {
        "dx": 17.94,
        "dy": -1.43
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
      "radius": 24.0,
      "label": "45°",
      "labelRadius": 54.0,
      "highlight": false,
      "id": "ang_a"
    },
    {
      "vertex": "Q",
      "ray1": "P",
      "ray2": "R",
      "kind": "arc",
      "arcCount": 0,
      "radius": 24.0,
      "label": "65°",
      "labelRadius": null,
      "highlight": false,
      "id": "ang_b",
      "labelAnchor": {
        "x": 364.38,
        "y": 120.57
      },
      "leaderTo": {
        "x": 336.41,
        "y": 148.48
      }
    },
    {
      "vertex": "X",
      "ray1": "Y",
      "ray2": "Z",
      "kind": "arc",
      "arcCount": 0,
      "radius": 24.0,
      "label": "45°",
      "labelRadius": 54.0,
      "highlight": false,
      "id": "ang_d"
    },
    {
      "vertex": "Z",
      "ray1": "X",
      "ray2": "Y",
      "kind": "arc",
      "arcCount": 0,
      "radius": 20.7,
      "label": "70°",
      "labelRadius": null,
      "highlight": false,
      "id": "ang_f",
      "labelAnchor": {
        "x": 104.04,
        "y": 93.59
      },
      "leaderTo": {
        "x": 106.09,
        "y": 129.91
      }
    }
  ]
}
```

*Diagram not drawn to scale.*

**Solution:**

1. Calculate the missing third angle $\angle R$ in $\triangle PQR$:
   $$\angle R + 45^\circ + 65^\circ = 180^\circ \quad (\text{sum of }\angle\text{s in }\triangle)$$
   $$\angle R + 110^\circ = 180^\circ$$
   $$\angle R = 70^\circ$$
2. Compare all three angles between the two triangles:
   - $\angle P = \angle X = 45^\circ$
   - $\angle R = \angle Z = 70^\circ$
   - Therefore the remaining angles also match: $\angle Q = \angle Y = 65^\circ$ ($\text{3rd }\angle\text{ of }\triangle$)
3. All three corresponding angles are equal:
   $$\therefore \triangle PQR \mid\mid\mid \triangle XYZ \quad (\angle\angle\angle)$$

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
      "x": 252.98,
      "y": 100.64,
      "label": "P",
      "labelOffset": {
        "dx": -14.11,
        "dy": -11.18
      },
      "showDot": true
    },
    "Q": {
      "x": 278.8,
      "y": 148.52,
      "label": "Q",
      "labelOffset": {
        "dx": -7.29,
        "dy": 16.46
      },
      "showDot": true
    },
    "R": {
      "x": 358.02,
      "y": 128.98,
      "label": "R",
      "labelOffset": {
        "dx": 18.0,
        "dy": 0.2
      },
      "showDot": true
    },
    "X": {
      "x": 99.52,
      "y": 68.99,
      "label": "X",
      "labelOffset": {
        "dx": 2.66,
        "dy": -17.8
      },
      "showDot": true
    },
    "Y": {
      "x": 65.7,
      "y": 123.55,
      "label": "Y",
      "labelOffset": {
        "dx": -17.9,
        "dy": 1.87
      },
      "showDot": true
    },
    "Z": {
      "x": 132.26,
      "y": 193.11,
      "label": "Z",
      "labelOffset": {
        "dx": 8.8,
        "dy": 15.7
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
        "dx": -25.74,
        "dy": 13.88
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
        "dx": 4.86,
        "dy": 19.69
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
        "dx": 5.39,
        "dy": -19.99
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
        "dx": -24.79,
        "dy": -15.37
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
        "dx": -20.36,
        "dy": 19.48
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
        "dx": 31.29,
        "dy": -8.25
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

*Diagram not drawn to scale.*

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

## Worked Example 3: Corresponding Vertex Order and Proportional Ratios (KP 2)

The rotated triangles below have $\angle P = \angle Y = 52^\circ$, $\angle Q = \angle Z = 68^\circ$, and $\angle R = \angle X = 60^\circ$. Write the exact similarity statement starting with $\triangle PQR$ and the full three-way proportional side ratio statement.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Rotated similar triangles PQR and YZX with matching angles 52, 68, and 60 degrees.",
  "points": {
    "P": {
      "x": 83.44,
      "y": 76.6,
      "label": "P",
      "labelOffset": {
        "dx": -4.71,
        "dy": -17.37
      },
      "showDot": true
    },
    "Q": {
      "x": 62.13,
      "y": 188.0,
      "label": "Q",
      "labelOffset": {
        "dx": -12.69,
        "dy": 12.77
      },
      "showDot": true
    },
    "R": {
      "x": 163.38,
      "y": 168.0,
      "label": "R",
      "labelOffset": {
        "dx": 17.04,
        "dy": 5.81
      },
      "showDot": true
    },
    "Y": {
      "x": 310.86,
      "y": 96.76,
      "label": "Y",
      "labelOffset": {
        "dx": -1.11,
        "dy": -17.97
      },
      "showDot": true
    },
    "Z": {
      "x": 354.45,
      "y": 173.73,
      "label": "Z",
      "labelOffset": {
        "dx": 16.11,
        "dy": 8.02
      },
      "showDot": true
    },
    "X": {
      "x": 274.64,
      "y": 184.27,
      "label": "X",
      "labelOffset": {
        "dx": -14.28,
        "dy": 10.96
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
      "radius": 24.0,
      "label": "52°",
      "labelRadius": 48.0,
      "highlight": false,
      "id": "ang_a"
    },
    {
      "vertex": "Q",
      "ray1": "P",
      "ray2": "R",
      "kind": "arc",
      "arcCount": 0,
      "radius": 24.0,
      "label": "68°",
      "labelRadius": 37.0,
      "highlight": false,
      "id": "ang_b"
    },
    {
      "vertex": "R",
      "ray1": "P",
      "ray2": "Q",
      "kind": "arc",
      "arcCount": 0,
      "radius": 24.0,
      "label": "60°",
      "labelRadius": null,
      "highlight": false,
      "id": "ang_c",
      "labelAnchor": {
        "x": 131.77,
        "y": 195.65
      },
      "leaderTo": {
        "x": 147.93,
        "y": 162.73
      }
    },
    {
      "vertex": "Y",
      "ray1": "Z",
      "ray2": "X",
      "kind": "arc",
      "arcCount": 0,
      "radius": 24.0,
      "label": "52°",
      "labelRadius": 54.0,
      "highlight": false,
      "id": "ang_d"
    },
    {
      "vertex": "Z",
      "ray1": "Y",
      "ray2": "X",
      "kind": "arc",
      "arcCount": 0,
      "radius": 24.0,
      "label": "68°",
      "labelRadius": null,
      "highlight": false,
      "id": "ang_e",
      "labelAnchor": {
        "x": 359.19,
        "y": 132.0
      },
      "leaderTo": {
        "x": 339.84,
        "y": 166.45
      }
    },
    {
      "vertex": "X",
      "ray1": "Y",
      "ray2": "Z",
      "kind": "arc",
      "arcCount": 0,
      "radius": 24.0,
      "label": "60°",
      "labelRadius": null,
      "highlight": false,
      "id": "ang_f",
      "labelAnchor": {
        "x": 313.45,
        "y": 200.33
      },
      "leaderTo": {
        "x": 287.58,
        "y": 174.33
      }
    }
  ]
}
```

*Diagram not drawn to scale.*

**Solution:**

1. Match each vertex of $\triangle PQR$ to the vertex with the **exact same angle size**:
   - $P \leftrightarrow Y$ ($52^\circ$)
   - $Q \leftrightarrow Z$ ($68^\circ$)
   - $R \leftrightarrow X$ ($60^\circ$)
2. Write the similarity statement in exact matching order:
   $$\triangle PQR \mid\mid\mid \triangle YZX \quad (\angle\angle\angle)$$
3. Read matching side pairs directly from the letter positions (1st–2nd, 2nd–3rd, 1st–3rd), keeping $\triangle PQR$ in every numerator:
   $$\dfrac{PQ}{YZ} = \dfrac{QR}{ZX} = \dfrac{PR}{YX} \quad (\mid\mid\mid \triangle\text{s})$$

---

## Worked Example 4: Deducing Unknown Angles from Given Similarity (KP 2)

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
      "x": 152.3,
      "y": 80.68,
      "label": "P",
      "labelOffset": {
        "dx": 10.26,
        "dy": -14.79
      },
      "showDot": true
    },
    "Q": {
      "x": 64.87,
      "y": 130.69,
      "label": "Q",
      "labelOffset": {
        "dx": -17.99,
        "dy": -0.54
      },
      "showDot": true
    },
    "R": {
      "x": 136.54,
      "y": 177.64,
      "label": "R",
      "labelOffset": {
        "dx": 7.26,
        "dy": 16.47
      },
      "showDot": true
    },
    "Y": {
      "x": 282.84,
      "y": 100.39,
      "label": "Y",
      "labelOffset": {
        "dx": -15.48,
        "dy": -9.19
      },
      "showDot": true
    },
    "Z": {
      "x": 325.46,
      "y": 163.99,
      "label": "Z",
      "labelOffset": {
        "dx": 0.73,
        "dy": 17.99
      },
      "showDot": true
    },
    "X": {
      "x": 357.2,
      "y": 107.14,
      "label": "X",
      "labelOffset": {
        "dx": 15.92,
        "dy": -8.4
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
      "radius": 24.0,
      "label": "51°",
      "labelRadius": 48.0,
      "highlight": false,
      "id": "ang_a"
    },
    {
      "vertex": "Z",
      "ray1": "Y",
      "ray2": "X",
      "kind": "arc",
      "arcCount": 0,
      "radius": 20.84,
      "label": "63°",
      "labelRadius": 44.84,
      "highlight": false,
      "id": "ang_e"
    },
    {
      "vertex": "X",
      "ray1": "Y",
      "ray2": "Z",
      "kind": "arc",
      "arcCount": 0,
      "radius": 20.84,
      "label": "w",
      "labelRadius": null,
      "highlight": true,
      "id": "ang_f",
      "labelAnchor": {
        "x": 369.09,
        "y": 144.12
      },
      "leaderTo": {
        "x": 344.66,
        "y": 113.75
      }
    }
  ]
}
```

*Diagram not drawn to scale.*

**Solution:**

1. Read the vertex order from $\triangle PQR \mid\mid\mid \triangle YZX$: $P \leftrightarrow Y$, $Q \leftrightarrow Z$, and $R \leftrightarrow X$.
2. Part (a) — Transfer corresponding angle $\angle P$ directly to $\angle Y$:
   $$\angle Y = 51^\circ \quad (\mid\mid\mid \triangle\text{s})$$
3. Part (b) — Use the interior angle sum of $\triangle YZX$ to calculate $w = \angle X$:
   $$w + 51^\circ + 63^\circ = 180^\circ \quad (\text{sum of }\angle\text{s in }\triangle)$$
   $$w + 114^\circ = 180^\circ$$
   $$w = 66^\circ$$

---

## Worked Example 5: Calculating an Unknown Side in the Numerator (KP 3)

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
      "x": 358.22,
      "y": 123.58,
      "label": "P",
      "labelOffset": {
        "dx": 17.82,
        "dy": -2.53
      },
      "showDot": true
    },
    "Q": {
      "x": 262.76,
      "y": 96.34,
      "label": "Q",
      "labelOffset": {
        "dx": -12.06,
        "dy": -13.36
      },
      "showDot": true
    },
    "R": {
      "x": 276.68,
      "y": 174.67,
      "label": "R",
      "labelOffset": {
        "dx": -7.3,
        "dy": 16.45
      },
      "showDot": true
    },
    "X": {
      "x": 65.9,
      "y": 155.51,
      "label": "X",
      "labelOffset": {
        "dx": -14.08,
        "dy": 11.21
      },
      "showDot": true
    },
    "Y": {
      "x": 101.63,
      "y": 86.82,
      "label": "Y",
      "labelOffset": {
        "dx": -1.42,
        "dy": -17.94
      },
      "showDot": true
    },
    "Z": {
      "x": 138.56,
      "y": 136.69,
      "label": "Z",
      "labelOffset": {
        "dx": 16.97,
        "dy": 6.0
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
        "dx": 5.76,
        "dy": -20.18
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
        "dx": -27.64,
        "dy": 4.91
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
        "dx": -25.95,
        "dy": -13.5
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
        "dx": 23.23,
        "dy": -17.21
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

*Diagram not drawn to scale.*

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

## Worked Example 6: Calculating an Unknown Side in the Denominator (KP 3)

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
      "x": 352.97,
      "y": 169.52,
      "label": "P",
      "labelOffset": {
        "dx": 12.85,
        "dy": 12.61
      },
      "showDot": true
    },
    "Q": {
      "x": 313.69,
      "y": 74.88,
      "label": "Q",
      "labelOffset": {
        "dx": 2.65,
        "dy": -17.8
      },
      "showDot": true
    },
    "R": {
      "x": 264.43,
      "y": 134.71,
      "label": "R",
      "labelOffset": {
        "dx": -17.42,
        "dy": 4.52
      },
      "showDot": true
    },
    "X": {
      "x": 60.65,
      "y": 82.4,
      "label": "X",
      "labelOffset": {
        "dx": -14.75,
        "dy": -10.32
      },
      "showDot": true
    },
    "Y": {
      "x": 124.76,
      "y": 184.92,
      "label": "Y",
      "labelOffset": {
        "dx": 0.32,
        "dy": 18.0
      },
      "showDot": true
    },
    "Z": {
      "x": 170.45,
      "y": 105.69,
      "label": "Z",
      "labelOffset": {
        "dx": 16.44,
        "dy": -7.33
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
        "dx": 26.93,
        "dy": -11.18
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
        "dx": -22.13,
        "dy": -18.22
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
        "dx": -24.72,
        "dy": 15.46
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
        "dx": 28.21,
        "dy": 16.27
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

*Diagram not drawn to scale.*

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

## Worked Example 7: Formal Sides-in-Proportion Proof and Angle Deduction (KP 4)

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
      "x": 321.9,
      "y": 176.15,
      "label": "P",
      "labelOffset": {
        "dx": -5.06,
        "dy": 17.27
      },
      "showDot": true
    },
    "Q": {
      "x": 361.74,
      "y": 135.55,
      "label": "Q",
      "labelOffset": {
        "dx": 17.99,
        "dy": 0.43
      },
      "showDot": true
    },
    "R": {
      "x": 298.63,
      "y": 64.8,
      "label": "R",
      "labelOffset": {
        "dx": -8.11,
        "dy": -16.07
      },
      "showDot": true
    },
    "X": {
      "x": 69.41,
      "y": 97.23,
      "label": "X",
      "labelOffset": {
        "dx": -13.56,
        "dy": -11.84
      },
      "showDot": true
    },
    "Y": {
      "x": 93.2,
      "y": 160.02,
      "label": "Y",
      "labelOffset": {
        "dx": -7.93,
        "dy": 16.16
      },
      "showDot": true
    },
    "Z": {
      "x": 200.23,
      "y": 127.43,
      "label": "Z",
      "labelOffset": {
        "dx": 17.99,
        "dy": -0.62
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
        "dx": 20.05,
        "dy": 19.67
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
        "dx": 21.21,
        "dy": -18.92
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
        "dx": -27.69,
        "dy": 5.79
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
        "dx": -27.19,
        "dy": 10.3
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
        "dx": 6.54,
        "dy": 21.47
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
        "dx": 4.69,
        "dy": -20.32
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
      "radius": 18.2,
      "label": "56°",
      "labelRadius": null,
      "highlight": false,
      "id": "ang_a",
      "labelAnchor": {
        "x": 345.3,
        "y": 211.27
      },
      "leaderTo": {
        "x": 325.38,
        "y": 164.27
      }
    },
    {
      "vertex": "X",
      "ray1": "Y",
      "ray2": "Z",
      "kind": "arc",
      "arcCount": 0,
      "radius": 21.49,
      "label": "w",
      "labelRadius": 29.49,
      "highlight": true,
      "id": "ang_d"
    }
  ]
}
```

*Diagram not drawn to scale.*

**Solution:**

**Part 1 — Formal SA CAPS Proof:**

$\text{In }\triangle PQR\text{ and }\triangle XYZ\text{:}$

1. $\dfrac{XY}{PQ} = 2 \quad (\text{Given})$
2. $\dfrac{YZ}{QR} = 2 \quad (\text{Given})$
3. $\dfrac{XZ}{PR} = 2 \quad (\text{Given})$
4. $\therefore \triangle PQR \mid\mid\mid \triangle XYZ \quad (\text{sides in prop.})$

**Part 2 — Hence Deduce:**

5. $w = 56^\circ \quad (\mid\mid\mid \triangle\text{s})$

---

## Worked Example 8: Solving an Algebraic Linear Side in Similar Triangles (KP 4)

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
      "x": 64.6,
      "y": 179.67,
      "label": "P",
      "labelOffset": {
        "dx": -13.57,
        "dy": 11.83
      },
      "showDot": true
    },
    "Q": {
      "x": 172.11,
      "y": 148.69,
      "label": "Q",
      "labelOffset": {
        "dx": 17.47,
        "dy": 4.33
      },
      "showDot": true
    },
    "R": {
      "x": 106.41,
      "y": 85.41,
      "label": "R",
      "labelOffset": {
        "dx": -3.46,
        "dy": -17.66
      },
      "showDot": true
    },
    "X": {
      "x": 347.14,
      "y": 99.04,
      "label": "X",
      "labelOffset": {
        "dx": 5.56,
        "dy": -17.12
      },
      "showDot": true
    },
    "Y": {
      "x": 287.6,
      "y": 162.87,
      "label": "Y",
      "labelOffset": {
        "dx": -17.21,
        "dy": 5.26
      },
      "showDot": true
    },
    "Z": {
      "x": 356.93,
      "y": 178.87,
      "label": "Z",
      "labelOffset": {
        "dx": 12.04,
        "dy": 13.38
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
        "dx": 7.19,
        "dy": 24.97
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
        "dx": 21.18,
        "dy": -21.99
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
        "dx": -20.68,
        "dy": -19.28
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
        "dx": -4.69,
        "dy": 20.32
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

*Diagram not drawn to scale.*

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
      "x": 265.84,
      "y": 75.7,
      "label": "P",
      "labelOffset": {
        "dx": -10.52,
        "dy": -14.6
      },
      "showDot": true
    },
    "Q": {
      "x": 274.98,
      "y": 141.73,
      "label": "Q",
      "labelOffset": {
        "dx": -9.94,
        "dy": 15.01
      },
      "showDot": true
    },
    "R": {
      "x": 355.45,
      "y": 120.06,
      "label": "R",
      "labelOffset": {
        "dx": 17.91,
        "dy": 1.77
      },
      "showDot": true
    },
    "X": {
      "x": 63.12,
      "y": 87.27,
      "label": "X",
      "labelOffset": {
        "dx": -16.48,
        "dy": -7.23
      },
      "showDot": true
    },
    "Y": {
      "x": 154.45,
      "y": 78.44,
      "label": "Y",
      "labelOffset": {
        "dx": 13.33,
        "dy": -12.1
      },
      "showDot": true
    },
    "Z": {
      "x": 134.31,
      "y": 181.36,
      "label": "Z",
      "labelOffset": {
        "dx": 4.06,
        "dy": 17.54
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
        "dx": -27.49,
        "dy": 3.81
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
        "dx": 5.38,
        "dy": 19.99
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
        "dx": 10.71,
        "dy": -21.64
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
        "dx": -1.66,
        "dy": -17.16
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
        "dx": 27.68,
        "dy": 5.42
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
        "dx": -23.02,
        "dy": 17.42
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

*Diagram not drawn to scale.*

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

*Diagram not drawn to scale.*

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
      "x": 151.46,
      "y": 80.82,
      "label": "P",
      "labelOffset": {
        "dx": 10.86,
        "dy": -14.35
      },
      "showDot": true
    },
    "Q": {
      "x": 61.26,
      "y": 134.77,
      "label": "Q",
      "labelOffset": {
        "dx": -18.0,
        "dy": -0.35
      },
      "showDot": true
    },
    "R": {
      "x": 125.55,
      "y": 176.71,
      "label": "R",
      "labelOffset": {
        "dx": 6.42,
        "dy": 16.82
      },
      "showDot": true
    },
    "Y": {
      "x": 320.61,
      "y": 175.06,
      "label": "Y",
      "labelOffset": {
        "dx": -0.54,
        "dy": 17.99
      },
      "showDot": true
    },
    "Z": {
      "x": 353.58,
      "y": 100.0,
      "label": "Z",
      "labelOffset": {
        "dx": 14.87,
        "dy": -10.14
      },
      "showDot": true
    },
    "X": {
      "x": 293.74,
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
      "radius": 24.0,
      "label": "44°",
      "labelRadius": 54.0,
      "highlight": false,
      "id": "ang_a"
    },
    {
      "vertex": "Q",
      "ray1": "P",
      "ray2": "R",
      "kind": "arc",
      "arcCount": 0,
      "radius": 24.0,
      "label": "64°",
      "labelRadius": null,
      "highlight": false,
      "id": "ang_b",
      "labelAnchor": {
        "x": 74.85,
        "y": 174.51
      },
      "leaderTo": {
        "x": 77.58,
        "y": 135.09
      }
    },
    {
      "vertex": "Y",
      "ray1": "Z",
      "ray2": "X",
      "kind": "arc",
      "arcCount": 0,
      "radius": 24.0,
      "label": "44°",
      "labelRadius": null,
      "highlight": false,
      "id": "ang_d",
      "labelAnchor": {
        "x": 322.28,
        "y": 119.08
      },
      "leaderTo": {
        "x": 321.1,
        "y": 158.75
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
      "labelAnchor": {
        "x": 368.86,
        "y": 133.87
      },
      "leaderTo": {
        "x": 342.81,
        "y": 107.34
      }
    }
  ]
}
```

*Diagram not drawn to scale.*

- Here $\angle P = \angle Y = 44^\circ$ and $\angle Q = \angle Z = 64^\circ$, so the true order is $\triangle PQR \mid\mid\mid \triangle YZX$ (not $\triangle XYZ$).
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
      "x": 363.45,
      "y": 109.14,
      "label": "P",
      "labelOffset": {
        "dx": 17.56,
        "dy": -3.94
      },
      "showDot": true
    },
    "Q": {
      "x": 264.32,
      "y": 89.22,
      "label": "Q",
      "labelOffset": {
        "dx": -13.3,
        "dy": -12.13
      },
      "showDot": true
    },
    "R": {
      "x": 287.21,
      "y": 165.83,
      "label": "R",
      "labelOffset": {
        "dx": -5.67,
        "dy": 17.08
      },
      "showDot": true
    },
    "X": {
      "x": 145.15,
      "y": 96.89,
      "label": "X",
      "labelOffset": {
        "dx": 16.77,
        "dy": -6.53
      },
      "showDot": true
    },
    "Y": {
      "x": 89.65,
      "y": 152.92,
      "label": "Y",
      "labelOffset": {
        "dx": -4.27,
        "dy": 17.49
      },
      "showDot": true
    },
    "Z": {
      "x": 71.13,
      "y": 93.36,
      "label": "Z",
      "labelOffset": {
        "dx": -14.24,
        "dy": -11.01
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
        "dx": 3.82,
        "dy": -19.03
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
        "dx": -31.14,
        "dy": 9.3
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
        "dx": 19.93,
        "dy": 19.74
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
        "dx": -27.55,
        "dy": 8.57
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

*Diagram not drawn to scale.*

- **Wrong:** $\dfrac{w}{6} = \dfrac{8}{12}$ (mixing $\triangle PQR$ on top of the left fraction with $\triangle XYZ$ on top of the right fraction gives $w = 4\text{ cm}$).
- **Right:** $\dfrac{w}{6} = \dfrac{12}{8} \quad (\mid\mid\mid \triangle\text{s})$, which gives $8w = 72$ and $w = 9\text{ cm}$.
