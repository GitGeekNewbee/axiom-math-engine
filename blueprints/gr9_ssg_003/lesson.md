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
> - Start with $\text{In }\triangle\dots\text{ and }\triangle\dots\text{:}$
> - Write **3 numbered equal-part lines**, each with its same-line reason: $\text{Statement} \quad (\text{Reason})$
> - Conclude on Line 4 with exact matching vertex order: $\therefore \triangle\dots \equiv \triangle\dots \quad (\text{SSS/SAS/AAS/RHS})$

---

## Worked Example 1: Identifying a Valid Congruence Condition (KP 1)

Inspect $\triangle PQR$ and $\triangle XYZ$ below, where $PQ = 7\text{ cm}$, $QR = 10\text{ cm}$, $\angle Q = 58^\circ$, $XY = 7\text{ cm}$, $YZ = 10\text{ cm}$, and $\angle Y = 58^\circ$. State the valid SA CAPS congruence condition.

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
      "x": 253.23,
      "y": 104.9,
      "label": "P",
      "labelOffset": {
        "dx": -17.08,
        "dy": -5.69
      },
      "showDot": true
    },
    "Q": {
      "x": 352.76,
      "y": 93.42,
      "label": "Q",
      "labelOffset": {
        "dx": 14.64,
        "dy": -10.47
      },
      "showDot": true
    },
    "R": {
      "x": 318.11,
      "y": 166.3,
      "label": "R",
      "labelOffset": {
        "dx": 3.3,
        "dy": 17.69
      },
      "showDot": true
    },
    "X": {
      "x": 146.81,
      "y": 81.47,
      "label": "X",
      "labelOffset": {
        "dx": 13.84,
        "dy": -11.51
      },
      "showDot": true
    },
    "Y": {
      "x": 104.08,
      "y": 172.08,
      "label": "Y",
      "labelOffset": {
        "dx": 1.18,
        "dy": 17.96
      },
      "showDot": true
    },
    "Z": {
      "x": 60.44,
      "y": 104.21,
      "label": "Z",
      "labelOffset": {
        "dx": -16.78,
        "dy": -6.52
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
        "dx": -2.02,
        "dy": -17.53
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
        "dx": 29.55,
        "dy": 14.05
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
        "dx": 26.44,
        "dy": 12.47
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
        "dx": -27.24,
        "dy": 17.52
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
      "labelRadius": 44.0,
      "highlight": false,
      "id": "ang_b"
    },
    {
      "vertex": "Y",
      "ray1": "X",
      "ray2": "Z",
      "kind": "arc",
      "arcCount": 0,
      "radius": 20.0,
      "label": "58°",
      "labelRadius": 44.0,
      "highlight": false,
      "id": "ang_e"
    }
  ]
}
```

**Solution:**

1. Compare the two marked pairs of sides: $PQ = XY$ ($7\text{ cm}$) and $QR = YZ$ ($10\text{ cm}$).
2. Check where the equal $58^\circ$ angle sits: $\angle Q$ lies **directly between** $PQ$ and $QR$, and $\angle Y$ lies **directly between** $XY$ and $YZ$.
3. Because we have two pairs of equal sides and the **included** angle between them:
   $$\therefore \triangle PQR \equiv \triangle XYZ \quad (\text{SAS})$$

## Worked Example 2: Corresponding Vertex Order and Direct Equality (KP 2)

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
      "x": 287.95,
      "y": 191.28,
      "label": "A",
      "labelOffset": {
        "dx": -4.23,
        "dy": 17.5
      },
      "showDot": true
    },
    "B": {
      "x": 270.49,
      "y": 91.24,
      "label": "B",
      "labelOffset": {
        "dx": -12.59,
        "dy": -12.86
      },
      "showDot": true
    },
    "C": {
      "x": 351.57,
      "y": 107.15,
      "label": "C",
      "labelOffset": {
        "dx": 16.82,
        "dy": -6.42
      },
      "showDot": true
    },
    "E": {
      "x": 59.25,
      "y": 67.51,
      "label": "E",
      "labelOffset": {
        "dx": -7.63,
        "dy": -16.3
      },
      "showDot": true
    },
    "F": {
      "x": 135.39,
      "y": 134.7,
      "label": "F",
      "labelOffset": {
        "dx": 17.87,
        "dy": 2.17
      },
      "showDot": true
    },
    "D": {
      "x": 62.16,
      "y": 172.95,
      "label": "D",
      "labelOffset": {
        "dx": -9.11,
        "dy": 15.52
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
        "dx": -27.63,
        "dy": 4.82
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
        "dx": 3.86,
        "dy": -19.68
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
        "dx": 18.17,
        "dy": -20.59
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
        "x": 301.59,
        "y": 134.92
      },
      "leaderTo": {
        "x": 291.15,
        "y": 178.06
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
        "x": 289.5,
        "y": 51.56
      },
      "leaderTo": {
        "x": 280.01,
        "y": 100.96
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
      "labelRadius": 28.0,
      "highlight": true,
      "id": "ang_e"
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

## Worked Example 3: Formal 4-Line SA CAPS Proof on a Shared-Side Diagram (KP 3)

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
      "x": 228.42,
      "y": 207.1,
      "label": "K",
      "labelOffset": {
        "dx": 6.96,
        "dy": 16.6
      },
      "showDot": true
    },
    "L": {
      "x": 163.74,
      "y": 52.91,
      "label": "L",
      "labelOffset": {
        "dx": -6.96,
        "dy": -16.6
      },
      "showDot": true
    },
    "M": {
      "x": 91.97,
      "y": 210.83,
      "label": "M",
      "labelOffset": {
        "dx": -15.0,
        "dy": 9.95
      },
      "showDot": true
    },
    "N": {
      "x": 326.7,
      "y": 112.36,
      "label": "N",
      "labelOffset": {
        "dx": 17.61,
        "dy": -3.73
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

$\text{In }\triangle KLM\text{ and }\triangle KLN\text{:}$

1. $KM = KN \quad (\text{Given})$
2. $LM = LN \quad (\text{Given})$
3. $KL = KL \quad (\text{Common side})$
4. $\therefore \triangle KLM \equiv \triangle KLN \quad (\text{SSS})$

## Worked Example 4: Formal 4-Line SA CAPS Proof on a Parallel-Line Bowtie Diagram (KP 3)

Straight lines $AOC$ and $BOD$ intersect at $O$, with $AB \parallel DC$ (parallel arrows) and $OA = OC$ (single tick). Prove that $\triangle AOB \equiv \triangle COD$. Notice that the diagram gives **no** dot spoilers on vertically opposite or alternate angles—you must spot them from the geometry!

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
      "x": 231.64,
      "y": 208.96,
      "label": "A",
      "labelOffset": {
        "dx": 12.58,
        "dy": 12.88
      },
      "showDot": true
    },
    "B": {
      "x": 163.21,
      "y": 188.46,
      "label": "B",
      "labelOffset": {
        "dx": -17.18,
        "dy": 5.36
      },
      "showDot": true
    },
    "O": {
      "x": 210.0,
      "y": 130.0,
      "label": "O",
      "labelOffset": {
        "dx": -17.63,
        "dy": -3.64
      },
      "showDot": true
    },
    "C": {
      "x": 188.36,
      "y": 51.04,
      "label": "C",
      "labelOffset": {
        "dx": -12.58,
        "dy": -12.88
      },
      "showDot": true
    },
    "D": {
      "x": 256.79,
      "y": 71.54,
      "label": "D",
      "labelOffset": {
        "dx": 17.18,
        "dy": -5.36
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

**Solution:**

$\text{In }\triangle AOB\text{ and }\triangle COD\text{:}$

1. $\angle AOB = \angle COD \quad (\text{vert. opp. }\angle\text{s})$
2. $\angle BAO = \angle DCO \quad (\text{alt. }\angle\text{s; }AB \parallel DC)$
3. $OA = OC \quad (\text{Given})$
4. $\therefore \triangle AOB \equiv \triangle COD \quad (\text{AAS})$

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
      "x": 128.77,
      "y": 48.9,
      "label": "P",
      "labelOffset": {
        "dx": -14.36,
        "dy": -10.86
      },
      "showDot": true
    },
    "Q": {
      "x": 170.1,
      "y": 204.3,
      "label": "Q",
      "labelOffset": {
        "dx": -3.47,
        "dy": 17.66
      },
      "showDot": true
    },
    "R": {
      "x": 289.54,
      "y": 46.38,
      "label": "R",
      "labelOffset": {
        "dx": 16.05,
        "dy": -8.14
      },
      "showDot": true
    },
    "S": {
      "x": 229.83,
      "y": 125.34,
      "label": "S",
      "labelOffset": {
        "dx": 14.36,
        "dy": 10.86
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
        "dx": 23.02,
        "dy": 17.42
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
        "dx": 24.15,
        "dy": 18.27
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

$\text{In }\triangle PQS\text{ and }\triangle PRS\text{:}$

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
      "x": 264.09,
      "y": 139.0,
      "label": "A",
      "labelOffset": {
        "dx": 16.63,
        "dy": 6.9
      },
      "showDot": true
    },
    "B": {
      "x": 167.08,
      "y": 98.77,
      "label": "B",
      "labelOffset": {
        "dx": -16.63,
        "dy": -6.9
      },
      "showDot": true
    },
    "C": {
      "x": 271.59,
      "y": 49.57,
      "label": "C",
      "labelOffset": {
        "dx": 10.27,
        "dy": -14.78
      },
      "showDot": true
    },
    "D": {
      "x": 206.09,
      "y": 207.5,
      "label": "D",
      "labelOffset": {
        "dx": -3.21,
        "dy": 17.71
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
        "dx": -13.6,
        "dy": -28.88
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
        "dx": -30.74,
        "dy": 11.03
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
      "x": 342.94,
      "y": 175.96,
      "label": "P",
      "labelOffset": {
        "dx": 5.42,
        "dy": 17.16
      },
      "showDot": true
    },
    "Q": {
      "x": 358.2,
      "y": 79.38,
      "label": "Q",
      "labelOffset": {
        "dx": 11.8,
        "dy": -13.59
      },
      "showDot": true
    },
    "R": {
      "x": 274.4,
      "y": 105.04,
      "label": "R",
      "labelOffset": {
        "dx": -17.43,
        "dy": -4.5
      },
      "showDot": true
    },
    "M": {
      "x": 65.88,
      "y": 89.67,
      "label": "M",
      "labelOffset": {
        "dx": -14.59,
        "dy": -10.54
      },
      "showDot": true
    },
    "N": {
      "x": 111.29,
      "y": 176.26,
      "label": "N",
      "labelOffset": {
        "dx": -1.36,
        "dy": 17.95
      },
      "showDot": true
    },
    "O": {
      "x": 163.2,
      "y": 105.65,
      "label": "O",
      "labelOffset": {
        "dx": 16.67,
        "dy": -6.79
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
      "labelRadius": 50.0,
      "highlight": false,
      "id": "ang_a"
    },
    {
      "vertex": "N",
      "ray1": "M",
      "ray2": "O",
      "kind": "arc",
      "arcCount": 0,
      "radius": 20.0,
      "label": "64°",
      "labelRadius": 44.0,
      "highlight": false,
      "id": "ang_e"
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
        "x": 137.69,
        "y": 77.49
      },
      "leaderTo": {
        "x": 150.61,
        "y": 110.78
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

### Trap 1: Confusing Valid SAS with Invalid $	ext{ASS}$ (Non-Included Angle)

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
      "x": 65.48,
      "y": 162.59,
      "label": "A",
      "labelOffset": {
        "dx": -16.44,
        "dy": 7.32
      },
      "showDot": true
    },
    "B": {
      "x": 163.46,
      "y": 162.59,
      "label": "B",
      "labelOffset": {
        "dx": 15.43,
        "dy": 9.27
      },
      "showDot": true
    },
    "C": {
      "x": 127.09,
      "y": 94.18,
      "label": "C",
      "labelOffset": {
        "dx": 2.2,
        "dy": -17.87
      },
      "showDot": true
    },
    "D": {
      "x": 261.95,
      "y": 151.04,
      "label": "D",
      "labelOffset": {
        "dx": -17.61,
        "dy": 3.74
      },
      "showDot": true
    },
    "E": {
      "x": 357.8,
      "y": 171.41,
      "label": "E",
      "labelOffset": {
        "dx": 13.16,
        "dy": 12.28
      },
      "showDot": true
    },
    "F": {
      "x": 336.44,
      "y": 96.92,
      "label": "F",
      "labelOffset": {
        "dx": 5.86,
        "dy": -17.02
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
      "tickMarkT": 0.56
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
      "x": 284.28,
      "y": 156.69,
      "label": "A",
      "labelOffset": {
        "dx": -13.16,
        "dy": 12.28
      },
      "showDot": true
    },
    "B": {
      "x": 316.02,
      "y": 81.85,
      "label": "B",
      "labelOffset": {
        "dx": -2.51,
        "dy": -17.82
      },
      "showDot": true
    },
    "C": {
      "x": 356.5,
      "y": 131.8,
      "label": "C",
      "labelOffset": {
        "dx": 17.3,
        "dy": 4.96
      },
      "showDot": true
    },
    "D": {
      "x": 153.56,
      "y": 180.78,
      "label": "D",
      "labelOffset": {
        "dx": 9.65,
        "dy": 15.2
      },
      "showDot": true
    },
    "E": {
      "x": 64.18,
      "y": 121.41,
      "label": "E",
      "labelOffset": {
        "dx": -17.98,
        "dy": -0.81
      },
      "showDot": true
    },
    "F": {
      "x": 138.82,
      "y": 81.03,
      "label": "F",
      "labelOffset": {
        "dx": 8.06,
        "dy": -16.1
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
        "dx": -26.86,
        "dy": -11.39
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
        "dx": -14.35,
        "dy": 21.61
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
      "x": 252.41,
      "y": 149.01,
      "label": "A",
      "labelOffset": {
        "dx": -17.4,
        "dy": 4.61
      },
      "showDot": true
    },
    "B": {
      "x": 354.81,
      "y": 156.46,
      "label": "B",
      "labelOffset": {
        "dx": 11.77,
        "dy": 13.62
      },
      "showDot": true
    },
    "C": {
      "x": 360.62,
      "y": 76.45,
      "label": "C",
      "labelOffset": {
        "dx": 9.04,
        "dy": -15.56
      },
      "showDot": true
    },
    "P": {
      "x": 145.29,
      "y": 65.11,
      "label": "P",
      "labelOffset": {
        "dx": 8.89,
        "dy": -15.65
      },
      "showDot": true
    },
    "Q": {
      "x": 68.3,
      "y": 133.04,
      "label": "Q",
      "labelOffset": {
        "dx": -17.96,
        "dy": -1.12
      },
      "showDot": true
    },
    "R": {
      "x": 121.36,
      "y": 193.19,
      "label": "R",
      "labelOffset": {
        "dx": 4.79,
        "dy": 17.35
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
      "tickMarkT": 0.47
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
      "tickMarkT": 0.56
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
      "tickMarkT": 0.47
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
      "tickMarkT": 0.56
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
      "x": 357.85,
      "y": 183.2,
      "label": "A",
      "labelOffset": {
        "dx": 12.85,
        "dy": 12.6
      },
      "showDot": true
    },
    "B": {
      "x": 260.66,
      "y": 145.02,
      "label": "B",
      "labelOffset": {
        "dx": -17.7,
        "dy": 3.3
      },
      "showDot": true
    },
    "C": {
      "x": 319.53,
      "y": 90.96,
      "label": "C",
      "labelOffset": {
        "dx": 3.88,
        "dy": -17.58
      },
      "showDot": true
    },
    "E": {
      "x": 114.45,
      "y": 82.09,
      "label": "E",
      "labelOffset": {
        "dx": 1.99,
        "dy": -17.89
      },
      "showDot": true
    },
    "F": {
      "x": 144.4,
      "y": 182.13,
      "label": "F",
      "labelOffset": {
        "dx": 13.52,
        "dy": 11.89
      },
      "showDot": true
    },
    "D": {
      "x": 65.52,
      "y": 169.17,
      "label": "D",
      "labelOffset": {
        "dx": -16.22,
        "dy": 7.8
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
      "x": 252.44,
      "y": 208.96,
      "label": "G",
      "labelOffset": {
        "dx": -0.55,
        "dy": 17.99
      },
      "showDot": true
    },
    "H": {
      "x": 292.52,
      "y": 144.19,
      "label": "H",
      "labelOffset": {
        "dx": 16.41,
        "dy": -7.39
      },
      "showDot": true
    },
    "T": {
      "x": 210.0,
      "y": 130.0,
      "label": "T",
      "labelOffset": {
        "dx": 10.52,
        "dy": -14.61
      },
      "showDot": true
    },
    "J": {
      "x": 167.56,
      "y": 51.04,
      "label": "J",
      "labelOffset": {
        "dx": 0.55,
        "dy": -17.99
      },
      "showDot": true
    },
    "K": {
      "x": 127.48,
      "y": 115.81,
      "label": "K",
      "labelOffset": {
        "dx": -16.41,
        "dy": 7.39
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
