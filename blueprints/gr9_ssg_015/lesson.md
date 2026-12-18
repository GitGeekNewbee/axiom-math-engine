# Proving and Applying Similar Triangles (Nested, Bowtie, Flipped and Indirect Measurement)

## Why This Matters

Land surveyors measure the width of a flowing river without stepping into the water, and foresters calculate the height of a towering tree from its shadow on flat ground. Both techniques rely on **proving triangles similar** ($\angle\angle\angle$) inside real geometric configurations—nested parallel triangles, parallel bowties, and flipped right-angled triangles—and then applying proportional side ratios ($\mid\mid\mid \triangle\text{s}$) or combining them with the **Theorem of Pythagoras**.

---

## Key Vocabulary (EFAL Key Cards)

- **Nested Parallel Triangles**: A smaller triangle tucked inside a larger triangle sharing one apex angle, with an internal line segment drawn **parallel** to the outer base ($ST \parallel QR$).
- **Bowtie (Hourglass) Triangles**: Two triangles meeting at a single central crossing vertex where two straight lines intersect, forming vertically opposite angles at the centre and alternate angles when the outer bases are parallel.
- **Flipped (Non-Parallel) Overlapping Triangles**: Two triangles sharing one common angle where the inner line is **not** parallel to the outer base; the matching equal angle sits on the opposite side, reversing the vertex order ($\triangle PQR \mid\mid\mid \triangle PTS$).
- **Transversal**: A straight line that cuts across two other lines (such as the straight lines passing through the centre of a bowtie).
- **Common Angle ($\text{Common }\angle$)**: A single angle that belongs to both overlapping triangles at the exact same vertex.
- **Vertically Opposite Angles ($\text{vert. opp. }\angle\text{s}$)**: Equal opposite angles formed where two straight lines cross each other.
- **Corresponding and Alternate Angles**: Equal angle pairs created by parallel lines ($\text{corr. }\angle\text{s; }ST \parallel QR$ for F-shapes; $\text{alt. }\angle\text{s; }PQ \parallel RS$ for Z-shapes).
- **Third Angle of a Triangle ($\text{3rd }\angle\text{ of }\triangle$)**: When two pairs of angles in two triangles are already equal, the third pair must automatically be equal because angles in every triangle sum to $180^\circ$.
- **Split-Segment Trap**: The common mistake of pairing only the lower trapezium piece ($SQ$) instead of the **full triangle side** ($PQ = PS + SQ$) when calculating parallel bases in nested triangles.
- **Indirect Measurement**: Calculating a hard-to-reach height or distance (such as a tree, flagpole, or river width) by setting up similar triangles on the ground.
- **Theorem of Pythagoras ($\text{Pythagoras}$)**: In any right-angled triangle, the square of the hypotenuse equals the sum of the squares of the two shorter sides.

---

## Core Rules: Proving and Applying Similar Triangles in SA CAPS

### 1. The Exact 4-Line SA CAPS $\angle\angle\angle$ Proof Format

Always write every mathematical statement and its bracketed SA CAPS reason on the **exact same line** (never in a two-column table):

1. Open by naming the two triangles: $\text{In }\triangle\dots\text{ and }\triangle\dots\text{:}$
2. State **three pairs of equal angles**, each with its same-line reason:
   - **Nested parallel ($ST \parallel QR$):** $\text{Common }\angle$, then $\text{corr. }\angle\text{s; }ST \parallel QR$, then the second $\text{corr. }\angle\text{s; }ST \parallel QR$ (or $\text{3rd }\angle\text{ of }\triangle$).
   - **Bowtie parallel ($PQ \parallel RS$):** $\text{vert. opp. }\angle\text{s}$, then $\text{alt. }\angle\text{s; }PQ \parallel RS$, then the second $\text{alt. }\angle\text{s; }PQ \parallel RS$ (or $\text{3rd }\angle\text{ of }\triangle$).
   - **Flipped non-parallel or right-angled:** $\text{Common }\angle$, then $\text{Given}$ (equal dot or $90^\circ$ right angles), then $\text{3rd }\angle\text{ of }\triangle$.
3. Conclude in **strict corresponding vertex order**: $\therefore \triangle\dots \mid\mid\mid \triangle\dots \quad (\angle\angle\angle)$

### 2. Applying Proportional Sides After Proving Similarity

- **Nested parallel triangles:** Always add the two pieces to get the full triangle side ($PQ = PS + SQ$) before using $\dfrac{PS}{PQ} = \dfrac{ST}{QR}$ ($\mid\mid\mid \triangle\text{s}$).
- **Parallel bowties:** Stay on the **exact same straight transversal** through the centre ($PT$ pairs with $RT$, and $QT$ pairs with $ST$).
- **Flipped triangles:** Read matching sides directly from the similarity statement ($\triangle PQR \mid\mid\mid \triangle PTS$ pairs $PQ$ with $PT$ and $PR$ with $PS$).
- **Indirect measurement & Pythagoras capstones:** Keep all lengths in the **same metric unit** (for example, metres $\text{m}$), match vertical-to-vertical and horizontal-to-horizontal, and apply $\text{Pythagoras}$ first whenever a right-angled triangle has two known sides before scaling with $\mid\mid\mid \triangle\text{s}$.

---

## Worked Example 1: Formal Proof for Nested Parallel Triangles (KP 1)

In $\triangle PQR$, point $S$ lies on $PQ$, point $T$ lies on $PR$, and $ST \parallel QR$. Prove formally that $\triangle PST \mid\mid\mid \triangle PQR$.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Nested triangles PST and PQR with segment ST parallel to base QR and zero spoiler angle arcs.",
  "points": {
    "P": {
      "x": 177.65,
      "y": 55.27,
      "label": "P",
      "labelOffset": {
        "dx": -2.4,
        "dy": -17.84
      },
      "showDot": true
    },
    "Q": {
      "x": 96.51,
      "y": 213.19,
      "label": "Q",
      "labelOffset": {
        "dx": -15.36,
        "dy": 9.38
      },
      "showDot": true
    },
    "R": {
      "x": 322.37,
      "y": 213.19,
      "label": "R",
      "labelOffset": {
        "dx": 16.48,
        "dy": 7.25
      },
      "showDot": true
    },
    "S": {
      "x": 135.45,
      "y": 137.38,
      "label": "S",
      "labelOffset": {
        "dx": -16.01,
        "dy": -8.23
      },
      "showDot": true
    },
    "T": {
      "x": 252.89,
      "y": 137.38,
      "label": "T",
      "labelOffset": {
        "dx": 13.27,
        "dy": -12.16
      },
      "showDot": true
    }
  },
  "segments": [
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
      "id": "seg_ad"
    },
    {
      "from": "S",
      "to": "Q",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_db"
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
      "id": "seg_ae"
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
      "id": "seg_ec"
    },
    {
      "from": "S",
      "to": "T",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_de",
      "parallelMarkT": 0.5
    },
    {
      "from": "Q",
      "to": "R",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_bc",
      "parallelMarkT": 0.5
    }
  ],
  "polygons": [
    {
      "vertices": [
        "P",
        "Q",
        "R"
      ],
      "fill": "rgba(59, 130, 246, 0.06)"
    },
    {
      "vertices": [
        "P",
        "S",
        "T"
      ],
      "fill": "rgba(16, 185, 129, 0.10)"
    }
  ],
  "angles": []
}
```

*Diagram not drawn to scale.*

**Solution:**

1. Name both triangles and match the three equal angle pairs with same-line SA CAPS reasons:
   $$\text{In }\triangle PST\text{ and }\triangle PQR\text{:}$$
   $$\angle P = \angle P \quad (\text{Common }\angle)$$
   $$\angle PST = \angle PQR \quad (\text{corr. }\angle\text{s; }ST \parallel QR)$$
   $$\angle PTS = \angle PRQ \quad (\text{corr. }\angle\text{s; }ST \parallel QR)$$
2. Conclude similarity in exact corresponding vertex order ($P \leftrightarrow P$, $S \leftrightarrow Q$, $T \leftrightarrow R$):
   $$\therefore \triangle PST \mid\mid\mid \triangle PQR \quad (\angle\angle\angle)$$

*(Note: $\text{3rd }\angle\text{ of }\triangle$ is also an accepted SA CAPS reason on the third angle statement once two pairs of equal angles have been proved.)*

---

## Worked Example 2: Formal Proof for Parallel Bowtie Triangles (KP 1)

Straight lines $PR$ and $QS$ intersect at $T$, and $PQ \parallel RS$. Prove formally that $\triangle PQT \mid\mid\mid \triangle RST$.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Bowtie triangles PQT and RST meeting at T with parallel bases PQ and RS and zero angle spoilers.",
  "points": {
    "P": {
      "x": 138.91,
      "y": 179.69,
      "label": "P",
      "labelOffset": {
        "dx": -17.99,
        "dy": 0.47
      },
      "showDot": true
    },
    "Q": {
      "x": 191.71,
      "y": 208.96,
      "label": "Q",
      "labelOffset": {
        "dx": 8.26,
        "dy": 15.99
      },
      "showDot": true
    },
    "T": {
      "x": 199.16,
      "y": 142.04,
      "label": "T",
      "labelOffset": {
        "dx": -15.24,
        "dy": -9.58
      },
      "showDot": true
    },
    "S": {
      "x": 209.28,
      "y": 51.04,
      "label": "S",
      "labelOffset": {
        "dx": -8.26,
        "dy": -15.99
      },
      "showDot": true
    },
    "R": {
      "x": 281.09,
      "y": 90.85,
      "label": "R",
      "labelOffset": {
        "dx": 17.99,
        "dy": -0.47
      },
      "showDot": true
    }
  },
  "segments": [
    {
      "from": "T",
      "to": "P",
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
      "from": "T",
      "to": "Q",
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
      "id": "seg_ec"
    },
    {
      "from": "T",
      "to": "S",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_dc"
    },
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
      "id": "seg_ab",
      "parallelMarkT": 0.5
    },
    {
      "from": "S",
      "to": "R",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_de",
      "parallelMarkT": 0.5
    }
  ],
  "polygons": [
    {
      "vertices": [
        "P",
        "Q",
        "T"
      ],
      "fill": "rgba(59, 130, 246, 0.08)"
    },
    {
      "vertices": [
        "R",
        "S",
        "T"
      ],
      "fill": "rgba(16, 185, 129, 0.08)"
    }
  ],
  "angles": []
}
```

*Diagram not drawn to scale.*

**Solution:**

1. Identify vertically opposite angles at $T$ and both pairs of alternate interior angles formed by $PQ \parallel RS$:
   $$\text{In }\triangle PQT\text{ and }\triangle RST\text{:}$$
   $$\angle PTQ = \angle RTS \quad (\text{vert. opp. }\angle\text{s})$$
   $$\angle P = \angle R \quad (\text{alt. }\angle\text{s; }PQ \parallel RS)$$
   $$\angle Q = \angle S \quad (\text{alt. }\angle\text{s; }PQ \parallel RS)$$
2. Match equal angles ($P \leftrightarrow R$, $Q \leftrightarrow S$, $T \leftrightarrow T$) to write the reversed vertex order:
   $$\therefore \triangle PQT \mid\mid\mid \triangle RST \quad (\angle\angle\angle)$$

---

## Worked Example 3: Formal Proof for Flipped Non-Parallel Triangles (KP 1)

In $\triangle PQR$, $S$ lies on $PQ$ and $T$ lies on $PR$ such that $\angle PQR = \angle PTS$ (note that $ST$ is **not** parallel to $QR$). Prove formally that $\triangle PQR \mid\mid\mid \triangle PTS$.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Flipped overlapping triangles PQR and PTS sharing angle P with non-parallel segment ST and one equal-angle dot pair at Q and T.",
  "points": {
    "P": {
      "x": 91.23,
      "y": 212.09,
      "label": "P",
      "labelOffset": {
        "dx": -14.13,
        "dy": 11.15
      },
      "showDot": true
    },
    "Q": {
      "x": 325.15,
      "y": 153.76,
      "label": "Q",
      "labelOffset": {
        "dx": 17.75,
        "dy": 3.01
      },
      "showDot": true
    },
    "R": {
      "x": 173.22,
      "y": 54.17,
      "label": "R",
      "labelOffset": {
        "dx": -4.56,
        "dy": -17.41
      },
      "showDot": true
    },
    "S": {
      "x": 182.46,
      "y": 189.34,
      "label": "S",
      "labelOffset": {
        "dx": 4.36,
        "dy": 17.47
      },
      "showDot": true
    },
    "T": {
      "x": 149.93,
      "y": 99.03,
      "label": "T",
      "labelOffset": {
        "dx": -15.98,
        "dy": -8.29
      },
      "showDot": true
    }
  },
  "segments": [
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
      "id": "seg_ad"
    },
    {
      "from": "S",
      "to": "Q",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_db"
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
      "id": "seg_ae"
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
      "id": "seg_ec"
    },
    {
      "from": "S",
      "to": "T",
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
    }
  ],
  "polygons": [
    {
      "vertices": [
        "P",
        "Q",
        "R"
      ],
      "fill": "rgba(59, 130, 246, 0.06)"
    },
    {
      "vertices": [
        "P",
        "S",
        "T"
      ],
      "fill": "rgba(245, 158, 11, 0.10)"
    }
  ],
  "angles": [
    {
      "vertex": "Q",
      "ray1": "P",
      "ray2": "R",
      "kind": "arc",
      "arcCount": 1,
      "radius": 19.0,
      "label": null,
      "labelRadius": null,
      "highlight": true,
      "id": "ang_b_dot",
      "marker": "dot",
      "equalGroup": "eq_flip"
    },
    {
      "vertex": "T",
      "ray1": "P",
      "ray2": "S",
      "kind": "arc",
      "arcCount": 1,
      "radius": 18.0,
      "label": null,
      "labelRadius": null,
      "highlight": true,
      "id": "ang_e_dot",
      "marker": "dot",
      "equalGroup": "eq_flip"
    }
  ]
}
```

*Diagram not drawn to scale.*

**Solution:**

1. Use the shared apex angle, the marked given pair, and the remaining third angle:
   $$\text{In }\triangle PQR\text{ and }\triangle PTS\text{:}$$
   $$\angle P = \angle P \quad (\text{Common }\angle)$$
   $$\angle PQR = \angle PTS \quad (\text{Given})$$
   $$\angle PRQ = \angle PST \quad (\text{3rd }\angle\text{ of }\triangle)$$
2. Write the flipped corresponding vertex order ($P \leftrightarrow P$, $Q \leftrightarrow T$, $R \leftrightarrow S$):
   $$\therefore \triangle PQR \mid\mid\mid \triangle PTS \quad (\angle\angle\angle)$$

---

## Worked Example 4: Nested Parallel Triangles — Finding a Parallel Base Using the Full Side (KP 2)

In $\triangle PQR$, $ST \parallel QR$ with $PS = 4\text{ cm}$, $SQ = 6\text{ cm}$, and $ST = 6\text{ cm}$. Calculate the length of the outer base $w = QR$.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Nested parallel triangles PST and PQR with PS=4 cm, SQ=6 cm, ST=6 cm, and unknown outer base QR=w cm.",
  "points": {
    "P": {
      "x": 192.86,
      "y": 50.97,
      "label": "P",
      "labelOffset": {
        "dx": -1.74,
        "dy": -17.92
      },
      "showDot": true
    },
    "Q": {
      "x": 125.19,
      "y": 208.9,
      "label": "Q",
      "labelOffset": {
        "dx": -15.03,
        "dy": 9.91
      },
      "showDot": true
    },
    "R": {
      "x": 300.6,
      "y": 208.9,
      "label": "R",
      "labelOffset": {
        "dx": 15.92,
        "dy": 8.41
      },
      "showDot": true
    },
    "S": {
      "x": 163.09,
      "y": 120.46,
      "label": "S",
      "labelOffset": {
        "dx": -16.55,
        "dy": -7.09
      },
      "showDot": true
    },
    "T": {
      "x": 240.27,
      "y": 120.46,
      "label": "T",
      "labelOffset": {
        "dx": 14.87,
        "dy": -10.14
      },
      "showDot": true
    }
  },
  "segments": [
    {
      "from": "P",
      "to": "S",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "4 cm",
      "labelOffset": {
        "dx": -26.82,
        "dy": -11.49
      },
      "id": "seg_ad"
    },
    {
      "from": "S",
      "to": "Q",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "6 cm",
      "labelOffset": {
        "dx": -26.82,
        "dy": -11.49
      },
      "id": "seg_db"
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
      "id": "seg_ae"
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
      "id": "seg_ec"
    },
    {
      "from": "S",
      "to": "T",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "6 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.05
      },
      "id": "seg_de",
      "parallelMarkT": 0.5
    },
    {
      "from": "Q",
      "to": "R",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "w cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.05
      },
      "id": "seg_bc",
      "parallelMarkT": 0.5
    }
  ],
  "polygons": [
    {
      "vertices": [
        "P",
        "Q",
        "R"
      ],
      "fill": "rgba(59, 130, 246, 0.06)"
    },
    {
      "vertices": [
        "P",
        "S",
        "T"
      ],
      "fill": "rgba(16, 185, 129, 0.10)"
    }
  ],
  "angles": []
}
```

*Diagram not drawn to scale.*

**Solution:**

1. First calculate the **full side** $PQ$ of the larger triangle $\triangle PQR$:
   $$PQ = 4 + 6$$
   $$PQ = 10\text{ cm}$$
2. Since $ST \parallel QR$, $\triangle PST \mid\mid\mid \triangle PQR$. Set up the full-side ratio with $w$ in the numerator:
   $$\dfrac{w}{6} = \dfrac{10}{4} \quad (\mid\mid\mid \triangle\text{s})$$
3. Multiply both sides by $6$ and simplify:
   $$w = \dfrac{60}{4}$$
   $$w = 15\text{ cm}$$

---

## Worked Example 5: Nested Parallel Triangles — Finding the Lower Sub-Segment (KP 2)

In $\triangle PQR$, $ST \parallel QR$ with $PS = 6\text{ cm}$, $ST = 8\text{ cm}$, and $QR = 20\text{ cm}$. Calculate the lower sub-segment $w = SQ$.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Nested parallel triangles PST and PQR with PS=6 cm, ST=8 cm, QR=20 cm, and unknown lower segment SQ=w cm.",
  "points": {
    "P": {
      "x": 216.92,
      "y": 51.02,
      "label": "P",
      "labelOffset": {
        "dx": 0.58,
        "dy": -17.99
      },
      "showDot": true
    },
    "Q": {
      "x": 119.25,
      "y": 208.92,
      "label": "Q",
      "labelOffset": {
        "dx": -15.72,
        "dy": 8.76
      },
      "showDot": true
    },
    "R": {
      "x": 301.04,
      "y": 208.92,
      "label": "R",
      "labelOffset": {
        "dx": 15.43,
        "dy": 9.26
      },
      "showDot": true
    },
    "S": {
      "x": 173.95,
      "y": 120.5,
      "label": "S",
      "labelOffset": {
        "dx": -15.31,
        "dy": -9.47
      },
      "showDot": true
    },
    "T": {
      "x": 253.94,
      "y": 120.5,
      "label": "T",
      "labelOffset": {
        "dx": 15.89,
        "dy": -8.46
      },
      "showDot": true
    }
  },
  "segments": [
    {
      "from": "P",
      "to": "S",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "6 cm",
      "labelOffset": {
        "dx": -24.81,
        "dy": -15.34
      },
      "id": "seg_ad"
    },
    {
      "from": "S",
      "to": "Q",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "w cm",
      "labelOffset": {
        "dx": -24.81,
        "dy": -15.35
      },
      "id": "seg_db"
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
      "id": "seg_ae"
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
      "id": "seg_ec"
    },
    {
      "from": "S",
      "to": "T",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "8 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.05
      },
      "id": "seg_de",
      "parallelMarkT": 0.5
    },
    {
      "from": "Q",
      "to": "R",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "20 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.05
      },
      "id": "seg_bc",
      "parallelMarkT": 0.5
    }
  ],
  "polygons": [
    {
      "vertices": [
        "P",
        "Q",
        "R"
      ],
      "fill": "rgba(59, 130, 246, 0.06)"
    },
    {
      "vertices": [
        "P",
        "S",
        "T"
      ],
      "fill": "rgba(16, 185, 129, 0.10)"
    }
  ],
  "angles": []
}
```

*Diagram not drawn to scale.*

**Solution:**

1. Use $\triangle PST \mid\mid\mid \triangle PQR$ to calculate the **full side** $PQ$ first:
   $$\dfrac{PQ}{6} = \dfrac{20}{8} \quad (\mid\mid\mid \triangle\text{s})$$
   $$PQ = \dfrac{120}{8}$$
   $$PQ = 15\text{ cm}$$
2. Subtract the upper segment $PS$ from the full side $PQ$ to find $SQ$:
   $$w = 15 - 6$$
   $$w = 9\text{ cm}$$

*(Alternative method: You can also write the full side directly as $6 + w$ and solve $\dfrac{6}{6 + w} = \dfrac{8}{20}$, which gives $8(6 + w) = 120$ and $w = 9\text{ cm}$.)*

---

## Worked Example 6: Bowtie Parallel Triangles — Staying on the Same Transversal (KP 3)

In the parallel bowtie figure, straight lines $PR$ and $QS$ intersect at $T$ with $PQ \parallel RS$. Given $PT = 6\text{ cm}$, $QT = 8\text{ cm}$, and $RT = 9\text{ cm}$, calculate $w = ST$.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Parallel bowtie triangles PQT and RST meeting at T with PT=6 cm, QT=8 cm, RT=9 cm, and unknown ST=w cm.",
  "points": {
    "P": {
      "x": 146.41,
      "y": 176.54,
      "label": "P",
      "labelOffset": {
        "dx": -18.0,
        "dy": -0.12
      },
      "showDot": true
    },
    "Q": {
      "x": 196.77,
      "y": 208.96,
      "label": "Q",
      "labelOffset": {
        "dx": 8.35,
        "dy": 15.94
      },
      "showDot": true
    },
    "T": {
      "x": 198.97,
      "y": 143.7,
      "label": "T",
      "labelOffset": {
        "dx": 15.59,
        "dy": 8.99
      },
      "showDot": true
    },
    "S": {
      "x": 202.07,
      "y": 51.04,
      "label": "S",
      "labelOffset": {
        "dx": -8.36,
        "dy": -15.94
      },
      "showDot": true
    },
    "R": {
      "x": 273.6,
      "y": 97.06,
      "label": "R",
      "labelOffset": {
        "dx": 18.0,
        "dy": 0.12
      },
      "showDot": true
    }
  },
  "segments": [
    {
      "from": "T",
      "to": "P",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "6 cm",
      "labelOffset": {
        "dx": -13.55,
        "dy": -21.69
      },
      "id": "seg_ac"
    },
    {
      "from": "T",
      "to": "Q",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "8 cm",
      "labelOffset": {
        "dx": 26.7,
        "dy": 0.9
      },
      "id": "seg_bc"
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
      "label": "9 cm",
      "labelOffset": {
        "dx": 13.56,
        "dy": 21.69
      },
      "id": "seg_ec"
    },
    {
      "from": "T",
      "to": "S",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "w cm",
      "labelOffset": {
        "dx": -26.69,
        "dy": -0.89
      },
      "id": "seg_dc"
    },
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
      "id": "seg_ab",
      "parallelMarkT": 0.5
    },
    {
      "from": "S",
      "to": "R",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_de",
      "parallelMarkT": 0.5
    }
  ],
  "polygons": [
    {
      "vertices": [
        "P",
        "Q",
        "T"
      ],
      "fill": "rgba(59, 130, 246, 0.08)"
    },
    {
      "vertices": [
        "R",
        "S",
        "T"
      ],
      "fill": "rgba(16, 185, 129, 0.08)"
    }
  ],
  "angles": []
}
```

*Diagram not drawn to scale.*

**Solution:**

1. Because $PQ \parallel RS$, $\triangle PQT \mid\mid\mid \triangle RST$. Pair segments along the **exact same straight transversals** ($ST$ with $QT$ along line $QS$, and $RT$ with $PT$ along line $PR$):
   $$\dfrac{w}{8} = \dfrac{9}{6} \quad (\mid\mid\mid \triangle\text{s})$$
2. Cross-multiply and divide by $6$:
   $$6w = 72$$
   $$w = 12\text{ cm}$$

---

## Worked Example 7: Flipped Non-Parallel Triangles — Matching Reversed Sides (KP 3)

In $\triangle PQR$, $S$ lies on $PQ$ and $T$ lies on $PR$ with $\angle PQR = \angle PTS$ (not parallel), so $\triangle PQR \mid\mid\mid \triangle PTS$. Given $PS = 8\text{ cm}$, $SQ = 7\text{ cm}$, and $PT = 6\text{ cm}$, calculate the full length $w = PR$.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Flipped similar triangles PQR and PTS with PS=8 cm, SQ=7 cm, PT=6 cm, and equal angle dots at Q and T.",
  "points": {
    "P": {
      "x": 88.97,
      "y": 212.11,
      "label": "P",
      "labelOffset": {
        "dx": -14.17,
        "dy": 11.09
      },
      "showDot": true
    },
    "Q": {
      "x": 327.43,
      "y": 152.66,
      "label": "Q",
      "labelOffset": {
        "dx": 17.77,
        "dy": 2.89
      },
      "showDot": true
    },
    "R": {
      "x": 172.58,
      "y": 54.2,
      "label": "R",
      "labelOffset": {
        "dx": -4.61,
        "dy": -17.4
      },
      "showDot": true
    },
    "S": {
      "x": 176.03,
      "y": 190.41,
      "label": "S",
      "labelOffset": {
        "dx": 4.35,
        "dy": 17.47
      },
      "showDot": true
    },
    "T": {
      "x": 146.71,
      "y": 103.06,
      "label": "T",
      "labelOffset": {
        "dx": -15.91,
        "dy": -8.42
      },
      "showDot": true
    }
  },
  "segments": [
    {
      "from": "P",
      "to": "S",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "8 cm",
      "labelOffset": {
        "dx": 4.92,
        "dy": 19.73
      },
      "id": "seg_ad"
    },
    {
      "from": "S",
      "to": "Q",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "7 cm",
      "labelOffset": {
        "dx": 4.92,
        "dy": 19.73
      },
      "id": "seg_db"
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
      "label": "6 cm",
      "labelOffset": {
        "dx": -25.85,
        "dy": -13.69
      },
      "id": "seg_ae"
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
      "id": "seg_ec"
    },
    {
      "from": "S",
      "to": "T",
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
    }
  ],
  "polygons": [
    {
      "vertices": [
        "P",
        "Q",
        "R"
      ],
      "fill": "rgba(59, 130, 246, 0.06)"
    },
    {
      "vertices": [
        "P",
        "S",
        "T"
      ],
      "fill": "rgba(245, 158, 11, 0.10)"
    }
  ],
  "angles": [
    {
      "vertex": "Q",
      "ray1": "P",
      "ray2": "R",
      "kind": "arc",
      "arcCount": 1,
      "radius": 19.0,
      "label": null,
      "labelRadius": null,
      "highlight": true,
      "id": "ang_b_dot",
      "marker": "dot",
      "equalGroup": "eq_flip"
    },
    {
      "vertex": "T",
      "ray1": "P",
      "ray2": "S",
      "kind": "arc",
      "arcCount": 1,
      "radius": 18.0,
      "label": null,
      "labelRadius": null,
      "highlight": true,
      "id": "ang_e_dot",
      "marker": "dot",
      "equalGroup": "eq_flip"
    }
  ]
}
```

*Diagram not drawn to scale.*

**Solution:**

1. Calculate the full side $PQ$ first:
   $$PQ = 8 + 7$$
   $$PQ = 15\text{ cm}$$
2. Read the **flipped** matching side pairs directly from $\triangle PQR \mid\mid\mid \triangle PTS$ ($PR$ pairs with $PS$, and $PQ$ pairs with $PT$):
   $$\dfrac{w}{8} = \dfrac{15}{6} \quad (\mid\mid\mid \triangle\text{s})$$
3. Cross-multiply and divide by $6$:
   $$6w = 120$$
   $$w = 20\text{ cm}$$

---

## Worked Example 8: Indirect Measurement — Sun-Shadow Height Calculation (KP 4)

At the same time of day on flat ground, a learner who is $1{,}6\text{ m}$ tall casts a $2\text{ m}$ shadow while a nearby tree casts a $7{,}5\text{ m}$ shadow. Both stand vertically ($90^\circ$) and the sun's rays are parallel, so $\triangle PQR \mid\mid\mid \triangle STU$. Calculate the height $h$ of the tree in metres.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Two upright right-angled sun-shadow triangles PQR (1,6 m height, 2 m shadow) and STU (h m height, 7,5 m shadow) with parallel dashed sun rays.",
  "points": {
    "P": {
      "x": 97.61,
      "y": 113.26,
      "label": "P",
      "labelOffset": {
        "dx": -5.7,
        "dy": -17.08
      },
      "showDot": true
    },
    "Q": {
      "x": 97.61,
      "y": 208.5,
      "label": "Q",
      "labelOffset": {
        "dx": -12.73,
        "dy": 12.73
      },
      "showDot": true
    },
    "R": {
      "x": 169.1,
      "y": 208.5,
      "label": "R",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.0
      },
      "showDot": true
    },
    "S": {
      "x": 231.46,
      "y": 50.58,
      "label": "S",
      "labelOffset": {
        "dx": -5.7,
        "dy": -17.08
      },
      "showDot": true
    },
    "T": {
      "x": 231.46,
      "y": 208.5,
      "label": "T",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.0
      },
      "showDot": true
    },
    "U": {
      "x": 349.99,
      "y": 208.5,
      "label": "U",
      "labelOffset": {
        "dx": 16.1,
        "dy": 8.05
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
      "label": "1,6 m",
      "labelOffset": {
        "dx": -28.09,
        "dy": 0.0
      },
      "id": "seg_h1"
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
      "label": "2 m",
      "labelOffset": {
        "dx": 0.0,
        "dy": 15.05
      },
      "id": "seg_s1"
    },
    {
      "from": "P",
      "to": "R",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_ray1",
      "parallelMarkT": 0.5
    },
    {
      "from": "R",
      "to": "T",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_ground"
    },
    {
      "from": "S",
      "to": "T",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "h m",
      "labelOffset": {
        "dx": -21.33,
        "dy": 0.0
      },
      "id": "seg_h2"
    },
    {
      "from": "T",
      "to": "U",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "7,5 m",
      "labelOffset": {
        "dx": 0.0,
        "dy": 15.05
      },
      "id": "seg_s2"
    },
    {
      "from": "S",
      "to": "U",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_ray2",
      "parallelMarkT": 0.5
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
        "S",
        "T",
        "U"
      ],
      "fill": "rgba(16, 185, 129, 0.08)"
    }
  ],
  "angles": [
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
      "id": "ang_right_b"
    },
    {
      "vertex": "T",
      "ray1": "S",
      "ray2": "U",
      "kind": "right",
      "arcCount": 0,
      "radius": 13.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_right_e"
    }
  ]
}
```

*Diagram not drawn to scale.*

**Solution:**

1. Check that every length is in the same metric unit (metres $\text{m}$), then pair vertical height with vertical height and shadow with shadow:
   $$\dfrac{h}{1{,}6} = \dfrac{7{,}5}{2} \quad (\mid\mid\mid \triangle\text{s})$$
2. Cross-multiply to clear the denominators:
   $$2h = 12$$
3. Divide both sides by $2$:
   $$h = 6\text{ m}$$

---

## Worked Example 9: Indirect Measurement — Surveying River Width with a Right-Angled Bowtie (KP 4)

To measure the width $w = PQ$ of a river safely from one bank, surveyors place stakes forming two right-angled triangles meeting at $T$ with $\angle Q = \angle S = 90^\circ$, so $\triangle PQT \mid\mid\mid \triangle RST$ ($\angle\angle\angle$). Given $QT = 24\text{ m}$, $ST = 9\text{ m}$, and $RS = 12\text{ m}$, calculate the river width $w$.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Surveying right-angled bowtie triangles PQT and RST across a river with right angles at Q and S, QT=24 m, ST=9 m, RS=12 m, and unknown width PQ=w m.",
  "points": {
    "P": {
      "x": 126.37,
      "y": 51.04,
      "label": "P",
      "labelOffset": {
        "dx": -6.93,
        "dy": -16.61
      },
      "showDot": true
    },
    "Q": {
      "x": 126.37,
      "y": 115.23,
      "label": "Q",
      "labelOffset": {
        "dx": -12.73,
        "dy": 12.73
      },
      "showDot": true
    },
    "T": {
      "x": 191.22,
      "y": 115.23,
      "label": "T",
      "labelOffset": {
        "dx": 6.85,
        "dy": -16.65
      },
      "showDot": true
    },
    "S": {
      "x": 285.91,
      "y": 115.23,
      "label": "S",
      "labelOffset": {
        "dx": 12.73,
        "dy": -12.73
      },
      "showDot": true
    },
    "R": {
      "x": 285.91,
      "y": 208.96,
      "label": "R",
      "labelOffset": {
        "dx": 6.93,
        "dy": 16.61
      },
      "showDot": true
    }
  },
  "segments": [
    {
      "from": "T",
      "to": "P",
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
      "from": "T",
      "to": "Q",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "24 m",
      "labelOffset": {
        "dx": 0.0,
        "dy": 15.05
      },
      "id": "seg_bc"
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
      "id": "seg_ec"
    },
    {
      "from": "T",
      "to": "S",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "9 m",
      "labelOffset": {
        "dx": 0.0,
        "dy": -15.05
      },
      "id": "seg_dc"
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
      "label": "w m",
      "labelOffset": {
        "dx": -21.33,
        "dy": 0.0
      },
      "id": "seg_ab"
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
      "label": "12 m",
      "labelOffset": {
        "dx": 25.19,
        "dy": 0.0
      },
      "id": "seg_de"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "P",
        "Q",
        "T"
      ],
      "fill": "rgba(59, 130, 246, 0.08)"
    },
    {
      "vertices": [
        "R",
        "S",
        "T"
      ],
      "fill": "rgba(16, 185, 129, 0.08)"
    }
  ],
  "angles": [
    {
      "vertex": "Q",
      "ray1": "P",
      "ray2": "T",
      "kind": "right",
      "arcCount": 0,
      "radius": 11.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_right_b"
    },
    {
      "vertex": "S",
      "ray1": "R",
      "ray2": "T",
      "kind": "right",
      "arcCount": 0,
      "radius": 12.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_right_d"
    }
  ]
}
```

*Diagram not drawn to scale.*

**Solution:**

1. Pair the perpendicular widths ($PQ$ with $RS$) and the straight bank segments along line $QTS$ ($QT$ with $ST$):
   $$\dfrac{w}{12} = \dfrac{24}{9} \quad (\mid\mid\mid \triangle\text{s})$$
2. Cross-multiply and divide by $9$:
   $$9w = 288$$
   $$w = 32\text{ m}$$

---

## Worked Example 10: Pythagoras and Similar Triangles Capstone (KP 4)

Right-angled triangles $\triangle PQR$ ($\angle Q = 90^\circ$) and $\triangle STU$ ($\angle T = 90^\circ$) are similar ($\triangle PQR \mid\mid\mid \triangle STU$). Given $PQ = 6\text{ cm}$, $QR = 8\text{ cm}$, and $ST = 15\text{ cm}$, calculate the hypotenuse $w = SU$.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Two similar right-angled triangles PQR (legs 6 cm and 8 cm) and STU (leg 15 cm and unknown hypotenuse w cm) with right angles at Q and T.",
  "points": {
    "P": {
      "x": 75.37,
      "y": 105.41,
      "label": "P",
      "labelOffset": {
        "dx": -8.12,
        "dy": -16.06
      },
      "showDot": true
    },
    "Q": {
      "x": 75.37,
      "y": 164.53,
      "label": "Q",
      "labelOffset": {
        "dx": -12.73,
        "dy": 12.73
      },
      "showDot": true
    },
    "R": {
      "x": 155.67,
      "y": 164.53,
      "label": "R",
      "labelOffset": {
        "dx": 17.1,
        "dy": 5.62
      },
      "showDot": true
    },
    "S": {
      "x": 260.44,
      "y": 92.2,
      "label": "S",
      "labelOffset": {
        "dx": -8.12,
        "dy": -16.06
      },
      "showDot": true
    },
    "T": {
      "x": 260.44,
      "y": 171.14,
      "label": "T",
      "labelOffset": {
        "dx": -12.73,
        "dy": 12.73
      },
      "showDot": true
    },
    "U": {
      "x": 367.69,
      "y": 171.14,
      "label": "U",
      "labelOffset": {
        "dx": 17.1,
        "dy": 5.62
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
        "dx": -26.32,
        "dy": 0.0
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
      "label": "8 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": 15.05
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
      "from": "S",
      "to": "T",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "15 cm",
      "labelOffset": {
        "dx": -30.18,
        "dy": 0.0
      },
      "id": "seg_de"
    },
    {
      "from": "T",
      "to": "U",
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
      "from": "S",
      "to": "U",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "w cm",
      "labelOffset": {
        "dx": 15.73,
        "dy": -21.36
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
        "S",
        "T",
        "U"
      ],
      "fill": "rgba(245, 158, 11, 0.08)"
    }
  ],
  "angles": [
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
      "id": "ang_right_b"
    },
    {
      "vertex": "T",
      "ray1": "S",
      "ray2": "U",
      "kind": "right",
      "arcCount": 0,
      "radius": 12.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_right_e"
    },
    {
      "vertex": "P",
      "ray1": "Q",
      "ray2": "R",
      "kind": "arc",
      "arcCount": 1,
      "radius": 18.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_a_dot",
      "marker": "dot",
      "equalGroup": "eq_acute"
    },
    {
      "vertex": "S",
      "ray1": "T",
      "ray2": "U",
      "kind": "arc",
      "arcCount": 1,
      "radius": 20.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_d_dot",
      "marker": "dot",
      "equalGroup": "eq_acute"
    }
  ]
}
```

*Diagram not drawn to scale.*

**Solution:**

1. Apply the Theorem of Pythagoras in $\triangle PQR$ to find its hypotenuse $PR$:
   $$PR^2 = 6^2 + 8^2 \quad (\text{Pythagoras})$$
   $$PR^2 = 36 + 64$$
   $$PR^2 = 100$$
   $$PR = 10\text{ cm}$$
2. Now scale hypotenuse $PR$ to corresponding hypotenuse $SU$ using similar triangles:
   $$\dfrac{w}{10} = \dfrac{15}{6} \quad (\mid\mid\mid \triangle\text{s})$$
   $$6w = 150$$
   $$w = 25\text{ cm}$$

---

## Watch Out: Common Grade 9 Traps

### Trap 1: Spoiler Arcs and Wrong Vertex Order on Bowtie and Flipped Proofs

In exam diagrams, vertically opposite angles at the bowtie centre and alternate or corresponding angles from parallel arrows are **never pre-marked with dots or arcs**—you must prove them from the crossing lines and parallel arrows! Also never write a bowtie or flipped similarity statement alphabetically: because $\angle P = \angle R$ and $\angle Q = \angle S$, the exact order is $\triangle PQT \mid\mid\mid \triangle RST$ (not $\triangle PQT \mid\mid\mid \triangle SRT$).

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Parallel bowtie PQT and RST with aligned parallel arrows on PQ and RS and zero angle arcs, illustrating reversed vertex order PQT ||| RST.",
  "points": {
    "P": {
      "x": 143.76,
      "y": 177.39,
      "label": "P",
      "labelOffset": {
        "dx": -18.0,
        "dy": -0.28
      },
      "showDot": true
    },
    "Q": {
      "x": 190.9,
      "y": 208.95,
      "label": "Q",
      "labelOffset": {
        "dx": 7.45,
        "dy": 16.39
      },
      "showDot": true
    },
    "T": {
      "x": 199.42,
      "y": 142.61,
      "label": "T",
      "labelOffset": {
        "dx": 15.15,
        "dy": 9.71
      },
      "showDot": true
    },
    "S": {
      "x": 211.2,
      "y": 51.04,
      "label": "S",
      "labelOffset": {
        "dx": -7.44,
        "dy": -16.39
      },
      "showDot": true
    },
    "R": {
      "x": 276.25,
      "y": 94.6,
      "label": "R",
      "labelOffset": {
        "dx": 18.0,
        "dy": 0.28
      },
      "showDot": true
    }
  },
  "segments": [
    {
      "from": "T",
      "to": "P",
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
      "from": "T",
      "to": "Q",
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
      "id": "seg_ec"
    },
    {
      "from": "T",
      "to": "S",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_dc"
    },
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
      "id": "seg_ab",
      "parallelMarkT": 0.5
    },
    {
      "from": "S",
      "to": "R",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_de",
      "parallelMarkT": 0.5
    }
  ],
  "polygons": [
    {
      "vertices": [
        "P",
        "Q",
        "T"
      ],
      "fill": "rgba(59, 130, 246, 0.08)"
    },
    {
      "vertices": [
        "R",
        "S",
        "T"
      ],
      "fill": "rgba(16, 185, 129, 0.08)"
    }
  ],
  "angles": []
}
```

*Diagram not drawn to scale.*

### Trap 2: The Nested Split-Segment Ratio Error

When $ST \parallel QR$ cuts $\triangle PQR$, writing $\dfrac{PS}{SQ} = \dfrac{ST}{QR}$ is **wrong**! The segment $SQ = 6\text{ cm}$ is a side of trapezium $SQRT$, **not** a side of $\triangle PQR$. Always add the pieces to get the full triangle side $PQ = PS + SQ = 10\text{ cm}$ and write the true full-side ratio $\dfrac{PS}{PQ} = \dfrac{ST}{QR}$ ($\dfrac{4}{10} = \dfrac{6}{15}$).

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Nested parallel triangles PST and PQR showing why lower trapezium side SQ=6 cm cannot replace full triangle side PQ=10 cm.",
  "points": {
    "P": {
      "x": 205.85,
      "y": 51.01,
      "label": "P",
      "labelOffset": {
        "dx": -0.32,
        "dy": -18.0
      },
      "showDot": true
    },
    "Q": {
      "x": 101.63,
      "y": 208.94,
      "label": "Q",
      "labelOffset": {
        "dx": -15.85,
        "dy": 8.53
      },
      "showDot": true
    },
    "R": {
      "x": 318.23,
      "y": 208.94,
      "label": "R",
      "labelOffset": {
        "dx": 16.0,
        "dy": 8.25
      },
      "showDot": true
    },
    "S": {
      "x": 158.95,
      "y": 122.07,
      "label": "S",
      "labelOffset": {
        "dx": -15.02,
        "dy": -9.91
      },
      "showDot": true
    },
    "T": {
      "x": 256.43,
      "y": 122.07,
      "label": "T",
      "labelOffset": {
        "dx": 14.67,
        "dy": -10.44
      },
      "showDot": true
    }
  },
  "segments": [
    {
      "from": "P",
      "to": "S",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "4 cm",
      "labelOffset": {
        "dx": -24.29,
        "dy": -16.03
      },
      "id": "seg_ad"
    },
    {
      "from": "S",
      "to": "Q",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "6 cm",
      "labelOffset": {
        "dx": -24.29,
        "dy": -16.03
      },
      "id": "seg_db"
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
      "id": "seg_ae"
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
      "id": "seg_ec"
    },
    {
      "from": "S",
      "to": "T",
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
      "id": "seg_de",
      "parallelMarkT": 0.5
    },
    {
      "from": "Q",
      "to": "R",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "15 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.05
      },
      "id": "seg_bc",
      "parallelMarkT": 0.5
    }
  ],
  "polygons": [
    {
      "vertices": [
        "P",
        "Q",
        "R"
      ],
      "fill": "rgba(59, 130, 246, 0.06)"
    },
    {
      "vertices": [
        "P",
        "S",
        "T"
      ],
      "fill": "rgba(16, 185, 129, 0.10)"
    }
  ],
  "angles": []
}
```

*Diagram not drawn to scale.*

### Trap 3: Crossing Transversals on a Bowtie Figure

In parallel bowtie $\triangle PQT \mid\mid\mid \triangle RST$, never cross over from one straight line to the other by pairing $PT = 6\text{ cm}$ with $ST = 12\text{ cm}$. Always trace along the **same straight line** through $T$: $PT$ ($6\text{ cm}$) pairs with $RT$ ($9\text{ cm}$), and $QT$ ($8\text{ cm}$) pairs with $ST$ ($12\text{ cm}$).

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Parallel bowtie PQT and RST highlighting same-transversal pairs PT with RT (line PTR) and QT with ST (line QTS).",
  "points": {
    "P": {
      "x": 147.84,
      "y": 175.53,
      "label": "P",
      "labelOffset": {
        "dx": -18.0,
        "dy": 0.2
      },
      "showDot": true
    },
    "Q": {
      "x": 204.07,
      "y": 208.96,
      "label": "Q",
      "labelOffset": {
        "dx": 9.42,
        "dy": 15.34
      },
      "showDot": true
    },
    "T": {
      "x": 199.64,
      "y": 143.15,
      "label": "T",
      "labelOffset": {
        "dx": 16.03,
        "dy": 8.19
      },
      "showDot": true
    },
    "S": {
      "x": 193.45,
      "y": 51.04,
      "label": "S",
      "labelOffset": {
        "dx": -9.42,
        "dy": -15.34
      },
      "showDot": true
    },
    "R": {
      "x": 272.16,
      "y": 97.83,
      "label": "R",
      "labelOffset": {
        "dx": 18.0,
        "dy": -0.2
      },
      "showDot": true
    }
  },
  "segments": [
    {
      "from": "T",
      "to": "P",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "6 cm",
      "labelOffset": {
        "dx": -13.56,
        "dy": -21.69
      },
      "id": "seg_ac"
    },
    {
      "from": "T",
      "to": "Q",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "8 cm",
      "labelOffset": {
        "dx": 27.55,
        "dy": 6.16
      },
      "id": "seg_bc"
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
      "label": "9 cm",
      "labelOffset": {
        "dx": 13.55,
        "dy": 21.69
      },
      "id": "seg_ec"
    },
    {
      "from": "T",
      "to": "S",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "12 cm",
      "labelOffset": {
        "dx": -30.86,
        "dy": 2.07
      },
      "id": "seg_dc"
    },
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
      "id": "seg_ab",
      "parallelMarkT": 0.5
    },
    {
      "from": "S",
      "to": "R",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_de",
      "parallelMarkT": 0.5
    }
  ],
  "polygons": [
    {
      "vertices": [
        "P",
        "Q",
        "T"
      ],
      "fill": "rgba(59, 130, 246, 0.08)"
    },
    {
      "vertices": [
        "R",
        "S",
        "T"
      ],
      "fill": "rgba(16, 185, 129, 0.08)"
    }
  ],
  "angles": []
}
```

*Diagram not drawn to scale.*

### Trap 4: Mixing Metric Units or Swapping Height and Shadow in Indirect Measurement

Always convert all measurements to the **same metric unit** (for example, convert $150\text{ cm}$ to $1{,}5\text{ m}$) before writing a proportion. Also keep **vertical heights paired with vertical heights** and **horizontal shadows paired with horizontal shadows** ($\dfrac{h}{1{,}5} = \dfrac{8}{2}$)—never mix a height and a shadow across the same side of the fraction incorrectly.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Upright shadow triangles PQR and STU demonstrating matching vertical heights with vertical heights and shadows with shadows in metres.",
  "points": {
    "P": {
      "x": 84.47,
      "y": 111.61,
      "label": "P",
      "labelOffset": {
        "dx": -6.1,
        "dy": -16.94
      },
      "showDot": true
    },
    "Q": {
      "x": 84.47,
      "y": 208.43,
      "label": "Q",
      "labelOffset": {
        "dx": -12.73,
        "dy": 12.73
      },
      "showDot": true
    },
    "R": {
      "x": 164.57,
      "y": 208.43,
      "label": "R",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.0
      },
      "showDot": true
    },
    "S": {
      "x": 232.29,
      "y": 50.51,
      "label": "S",
      "labelOffset": {
        "dx": -6.1,
        "dy": -16.94
      },
      "showDot": true
    },
    "T": {
      "x": 232.29,
      "y": 208.43,
      "label": "T",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.0
      },
      "showDot": true
    },
    "U": {
      "x": 362.94,
      "y": 208.43,
      "label": "U",
      "labelOffset": {
        "dx": 16.29,
        "dy": 7.66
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
      "label": "1,5 m",
      "labelOffset": {
        "dx": -28.09,
        "dy": 0.0
      },
      "id": "seg_h1"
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
      "label": "2 m",
      "labelOffset": {
        "dx": 0.0,
        "dy": 15.05
      },
      "id": "seg_s1"
    },
    {
      "from": "P",
      "to": "R",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_ray1",
      "parallelMarkT": 0.5
    },
    {
      "from": "R",
      "to": "T",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_ground"
    },
    {
      "from": "S",
      "to": "T",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "h m",
      "labelOffset": {
        "dx": -21.33,
        "dy": 0.0
      },
      "id": "seg_h2"
    },
    {
      "from": "T",
      "to": "U",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "8 m",
      "labelOffset": {
        "dx": 0.0,
        "dy": 15.05
      },
      "id": "seg_s2"
    },
    {
      "from": "S",
      "to": "U",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "seg_ray2",
      "parallelMarkT": 0.5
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
        "S",
        "T",
        "U"
      ],
      "fill": "rgba(16, 185, 129, 0.08)"
    }
  ],
  "angles": [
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
      "id": "ang_right_b"
    },
    {
      "vertex": "T",
      "ray1": "S",
      "ray2": "U",
      "kind": "right",
      "arcCount": 0,
      "radius": 13.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_right_e"
    }
  ]
}
```

*Diagram not drawn to scale.*
