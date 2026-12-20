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
- **Sum of Angles in a Triangle ($\text{sum of }\angle\text{s in }\triangle$ / $\text{3rd }\angle\text{ of }\triangle$)**: When two pairs of angles in two triangles are already equal, the third pair must automatically be equal because interior angles in every triangle sum to $180^\circ$.
- **Split-Segment Trap**: The common mistake of pairing only the lower trapezium piece ($SQ$) instead of the **full triangle side** ($PQ = PS + SQ$) when calculating parallel bases in nested triangles.
- **Indirect Measurement**: Calculating a hard-to-reach height or distance (such as a tree, flagpole, or river width) by setting up similar triangles on the ground.
- **Theorem of Pythagoras ($\text{Pythagoras}$)**: In any right-angled triangle, the square of the hypotenuse equals the sum of the squares of the two shorter sides.

---

## Core Rules: Proving and Applying Similar Triangles in SA CAPS

### 1. Complex Topologies and Corresponding Setup (KP 1)

- **Nested parallel ($ST \parallel QR$):** $\triangle PST \mid\mid\mid \triangle PQR$. Always compare **full triangle sides** ($PQ = PS + SQ$) in $\dfrac{PS}{PQ} = \dfrac{ST}{QR}$—never the split-segment trap $\dfrac{PS}{SQ} = \dfrac{ST}{QR}$.
- **Bowtie parallel ($PQ \parallel RS$ crossing at $T$):** Alternate angles give the crossed vertex order $\triangle PQT \mid\mid\mid \triangle RST$, pairing segments along the **exact same straight transversal** ($PT$ with $RT$, and $QT$ with $ST$).
- **Flipped non-parallel ($\angle PQR = \angle PTS$ with common $\angle P$):** Reversed vertex order $\triangle PQR \mid\mid\mid \triangle PTS$ pairs $PQ$ with $PT$ and $PR$ with $PS$.

### 2. The Exact SA CAPS $\angle\angle\angle$ Proof Format (KP 2 and KP 3)

Always write every mathematical statement and its bracketed SA CAPS reason on the **exact same line** (never in a two-column table):

- Always open **unnumbered** by naming both triangles: $\text{In } \triangle\dots \text{ and } \triangle\dots:$
- Write **3 numbered statement lines**, each with its same-line reason:
  - **Nested parallel ($ST \parallel QR$):** $\text{Common }\angle$, then $\text{corr. }\angle\text{s; }ST \parallel QR$, then the second $\text{corr. }\angle\text{s; }ST \parallel QR$ (or $\text{sum of }\angle\text{s in }\triangle$ / $\text{3rd }\angle\text{ of }\triangle$).
  - **Bowtie parallel ($PQ \parallel RS$):** $\text{vert. opp. }\angle\text{s}$, then $\text{alt. }\angle\text{s; }PQ \parallel RS$, then the second $\text{alt. }\angle\text{s; }PQ \parallel RS$ (or $\text{sum of }\angle\text{s in }\triangle$ / $\text{3rd }\angle\text{ of }\triangle$).
  - **Flipped non-parallel or right-angled:** $\text{Common }\angle$, then $\text{Given}$ (equal dot or $90^\circ$ right angles), then $\text{sum of }\angle\text{s in }\triangle$ (also accepting $\text{3rd }\angle\text{ of }\triangle$).
- Conclude on Line 4 in **strict corresponding vertex order**: $\therefore \triangle\dots \mid\mid\mid \triangle\dots \quad (\angle\angle\angle)$

### 3. Finding Unknowns From Complex Similarity (KP 4)

- **Nested parallel triangles:** Add the pieces to obtain the full side ($PQ = PS + SQ$) before writing $\dfrac{PS}{PQ} = \dfrac{ST}{QR}$ ($\mid\mid\mid \triangle\text{s}$); subtract to find a lower sub-segment ($SQ = PQ - PS$).
- **Indirect measurement & Pythagoras capstones:** Keep all lengths in the **same metric unit** (for example, metres $\text{m}$), match vertical-to-vertical and horizontal-to-horizontal, and apply $\text{Pythagoras}$ first whenever a right-angled triangle has two known sides before scaling with $\mid\mid\mid \triangle\text{s}$.

---

## Worked Example 1: Valid Full-Side Ratio vs Split-Segment Trap (KP 1)

In $\triangle PQR$, $S$ lies on $PQ$, $T$ lies on $PR$, and $ST \parallel QR$, with $PS = 4\text{ cm}$, $SQ = 6\text{ cm}$, $ST = 6\text{ cm}$, and $QR = 15\text{ cm}$. Verify why $\dfrac{PS}{PQ} = \dfrac{ST}{QR}$ is valid while $\dfrac{PS}{SQ} = \dfrac{ST}{QR}$ fails.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Nested parallel triangles PST and PQR with PS=4 cm, SQ=6 cm, ST=6 cm, QR=15 cm showing full side PQ = 10 cm.",
  "points": {
    "P": {
      "x": 178.75,
      "y": 50.93,
      "label": "P",
      "labelOffset": {
        "dx": -2.4,
        "dy": -17.84
      },
      "showDot": true
    },
    "Q": {
      "x": 97.61,
      "y": 208.86,
      "label": "Q",
      "labelOffset": {
        "dx": -15.36,
        "dy": 9.38
      },
      "showDot": true
    },
    "R": {
      "x": 323.47,
      "y": 208.86,
      "label": "R",
      "labelOffset": {
        "dx": 16.48,
        "dy": 7.25
      },
      "showDot": true
    },
    "S": {
      "x": 142.24,
      "y": 121.99,
      "label": "S",
      "labelOffset": {
        "dx": -16.01,
        "dy": -8.23
      },
      "showDot": true
    },
    "T": {
      "x": 243.87,
      "y": 121.99,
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
      "label": "4 cm",
      "labelOffset": {
        "dx": -26.02,
        "dy": -13.37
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
        "dx": -26.02,
        "dy": -13.37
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
        "dx": -8.0,
        "dy": -15.05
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

**Solution:**

1. Because $ST \parallel QR$, the small top triangle is similar to the full outer triangle:
   $$\triangle PST \mid\mid\mid \triangle PQR \quad (\angle\angle\angle)$$
2. Compute the **full side** $PQ$ of $\triangle PQR$:
   $$PQ = 4 + 6$$
   $$PQ = 10\text{ cm}$$
3. Compare the full-side ratio with the parallel-base ratio:
   $$\dfrac{PS}{PQ} = \dfrac{4}{10}$$
   $$\dfrac{ST}{QR} = \dfrac{6}{15}$$
   Both simplify to $0{,}4$, whereas the split-segment trap $\dfrac{PS}{SQ} = \dfrac{4}{6}$ gives $0{,}67 \neq 0{,}4$.

---

## Worked Example 2: Formal Proof for Nested Parallel Triangles (KP 2)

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
      "x": 217.13,
      "y": 55.46,
      "label": "P",
      "labelOffset": {
        "dx": 0.59,
        "dy": -17.99
      },
      "showDot": true
    },
    "Q": {
      "x": 116.34,
      "y": 213.37,
      "label": "Q",
      "labelOffset": {
        "dx": -15.79,
        "dy": 8.65
      },
      "showDot": true
    },
    "R": {
      "x": 303.96,
      "y": 213.37,
      "label": "R",
      "labelOffset": {
        "dx": 15.49,
        "dy": 9.16
      },
      "showDot": true
    },
    "S": {
      "x": 164.73,
      "y": 137.58,
      "label": "S",
      "labelOffset": {
        "dx": -15.17,
        "dy": -9.68
      },
      "showDot": true
    },
    "T": {
      "x": 262.29,
      "y": 137.58,
      "label": "T",
      "labelOffset": {
        "dx": 15.77,
        "dy": -8.67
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

**Solution:**

$\text{In } \triangle PST \text{ and } \triangle PQR:$

1. $\angle P = \angle P \quad (\text{Common }\angle)$
2. $\angle PST = \angle PQR \quad (\text{corr. }\angle\text{s; }ST \parallel QR)$
3. $\angle PTS = \angle PRQ \quad (\text{corr. }\angle\text{s; }ST \parallel QR)$
4. $\therefore \triangle PST \mid\mid\mid \triangle PQR \quad (\angle\angle\angle)$

*(Note: Both $\text{sum of }\angle\text{s in }\triangle$ and $\text{3rd }\angle\text{ of }\triangle$ are also accepted SA CAPS reasons on Line 3 once two pairs of equal angles have been proved.)*

---

## Worked Example 3: Formal Proof for Parallel Bowtie Triangles (KP 2)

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
  "altText": "Bowtie triangles PQT and RST meeting at T with parallel bases PQ and RS and zero spoiler angle arcs.",
  "points": {
    "P": {
      "x": 150.03,
      "y": 182.82,
      "label": "P",
      "labelOffset": {
        "dx": -17.91,
        "dy": 1.75
      },
      "showDot": true
    },
    "Q": {
      "x": 201.09,
      "y": 208.96,
      "label": "Q",
      "labelOffset": {
        "dx": 9.57,
        "dy": 15.25
      },
      "showDot": true
    },
    "T": {
      "x": 199.59,
      "y": 143.71,
      "label": "T",
      "labelOffset": {
        "dx": 16.29,
        "dy": 7.66
      },
      "showDot": true
    },
    "S": {
      "x": 197.46,
      "y": 51.04,
      "label": "S",
      "labelOffset": {
        "dx": -9.57,
        "dy": -15.25
      },
      "showDot": true
    },
    "R": {
      "x": 269.97,
      "y": 88.17,
      "label": "R",
      "labelOffset": {
        "dx": 17.91,
        "dy": -1.75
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

**Solution:**

$\text{In } \triangle PQT \text{ and } \triangle RST:$

1. $\angle PTQ = \angle RTS \quad (\text{vert. opp. }\angle\text{s})$
2. $\angle P = \angle R \quad (\text{alt. }\angle\text{s; }PQ \parallel RS)$
3. $\angle Q = \angle S \quad (\text{alt. }\angle\text{s; }PQ \parallel RS)$
4. $\therefore \triangle PQT \mid\mid\mid \triangle RST \quad (\angle\angle\angle)$

*(Note: Match equal angles $P \leftrightarrow R$, $Q \leftrightarrow S$, and $T \leftrightarrow T$ for the crossed vertex order. On Line 3, $\text{sum of }\angle\text{s in }\triangle$ and $\text{3rd }\angle\text{ of }\triangle$ are also accepted.)*

---

## Worked Example 4: Formal Proof for Flipped Non-Parallel Triangles (KP 3)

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
      "x": 331.0,
      "y": 125.29,
      "label": "P",
      "labelOffset": {
        "dx": 17.95,
        "dy": -1.28
      },
      "showDot": true
    },
    "Q": {
      "x": 84.69,
      "y": 48.43,
      "label": "Q",
      "labelOffset": {
        "dx": -13.64,
        "dy": -11.75
      },
      "showDot": true
    },
    "R": {
      "x": 161.18,
      "y": 206.34,
      "label": "R",
      "labelOffset": {
        "dx": -5.95,
        "dy": 16.99
      },
      "showDot": true
    },
    "S": {
      "x": 237.63,
      "y": 96.15,
      "label": "S",
      "labelOffset": {
        "dx": 5.36,
        "dy": -17.18
      },
      "showDot": true
    },
    "T": {
      "x": 209.97,
      "y": 183.05,
      "label": "T",
      "labelOffset": {
        "dx": 7.75,
        "dy": 16.24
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

**Solution:**

$\text{In } \triangle PQR \text{ and } \triangle PTS:$

1. $\angle P = \angle P \quad (\text{Common }\angle)$
2. $\angle PQR = \angle PTS \quad (\text{Given})$
3. $\angle PRQ = \angle PST \quad (\text{sum of }\angle\text{s in }\triangle)$
4. $\therefore \triangle PQR \mid\mid\mid \triangle PTS \quad (\angle\angle\angle)$

*(Note: On Line 3, SA CAPS also accepts $\text{3rd }\angle\text{ of }\triangle$. Because $ST$ is not parallel to $QR$, the matching vertex order is flipped: $P \leftrightarrow P$, $Q \leftrightarrow T$, $R \leftrightarrow S$.)*

---

## Worked Example 5: Formal Proof for Flipped Right-Angled Triangles (KP 3)

In $\triangle PQR$, $S$ lies on $PQ$ and $T$ lies on $PR$ with $\angle PQR = 90^\circ$ and $\angle PTS = 90^\circ$. Prove formally that $\triangle PQR \mid\mid\mid \triangle PTS$.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Flipped overlapping right-angled triangles PQR and PTS sharing angle P with right angles at Q and T.",
  "points": {
    "P": {
      "x": 92.85,
      "y": 207.89,
      "label": "P",
      "labelOffset": {
        "dx": -17.24,
        "dy": 5.18
      },
      "showDot": true
    },
    "Q": {
      "x": 331.66,
      "y": 207.89,
      "label": "Q",
      "labelOffset": {
        "dx": 12.73,
        "dy": 12.73
      },
      "showDot": true
    },
    "R": {
      "x": 331.66,
      "y": 49.96,
      "label": "R",
      "labelOffset": {
        "dx": 8.52,
        "dy": -15.85
      },
      "showDot": true
    },
    "S": {
      "x": 240.07,
      "y": 207.89,
      "label": "S",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.0
      },
      "showDot": true
    },
    "T": {
      "x": 195.28,
      "y": 140.15,
      "label": "T",
      "labelOffset": {
        "dx": -9.93,
        "dy": -15.01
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
      "kind": "right",
      "arcCount": 0,
      "radius": 12.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_right_b"
    },
    {
      "vertex": "T",
      "ray1": "P",
      "ray2": "S",
      "kind": "right",
      "arcCount": 0,
      "radius": 11.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_right_e"
    }
  ]
}
```

**Solution:**

$\text{In } \triangle PQR \text{ and } \triangle PTS:$

1. $\angle P = \angle P \quad (\text{Common }\angle)$
2. $\angle PQR = \angle PTS \quad (\text{Given})$
3. $\angle PRQ = \angle PST \quad (\text{sum of }\angle\text{s in }\triangle)$
4. $\therefore \triangle PQR \mid\mid\mid \triangle PTS \quad (\angle\angle\angle)$

*(Note: Both given angles equal $90^\circ$, and on Line 3 SA CAPS also accepts $\text{3rd }\angle\text{ of }\triangle$.)*

---

## Worked Example 6: Nested Parallel Triangles — Finding a Parallel Base Using the Full Side (KP 4)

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
      "x": 206.39,
      "y": 51.01,
      "label": "P",
      "labelOffset": {
        "dx": -0.43,
        "dy": -17.99
      },
      "showDot": true
    },
    "Q": {
      "x": 127.53,
      "y": 208.93,
      "label": "Q",
      "labelOffset": {
        "dx": -15.31,
        "dy": 9.47
      },
      "showDot": true
    },
    "R": {
      "x": 294.87,
      "y": 208.93,
      "label": "R",
      "labelOffset": {
        "dx": 15.53,
        "dy": 9.1
      },
      "showDot": true
    },
    "S": {
      "x": 171.7,
      "y": 120.49,
      "label": "S",
      "labelOffset": {
        "dx": -16.1,
        "dy": -8.04
      },
      "showDot": true
    },
    "T": {
      "x": 245.32,
      "y": 120.49,
      "label": "T",
      "labelOffset": {
        "dx": 15.7,
        "dy": -8.8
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
        "dx": -26.17,
        "dy": -13.06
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
        "dx": -26.17,
        "dy": -13.07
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

## Worked Example 7: Nested Parallel Triangles — Finding the Lower Sub-Segment (KP 4)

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
      "x": 194.36,
      "y": 50.98,
      "label": "P",
      "labelOffset": {
        "dx": -1.43,
        "dy": -17.94
      },
      "showDot": true
    },
    "Q": {
      "x": 117.52,
      "y": 208.91,
      "label": "Q",
      "labelOffset": {
        "dx": -15.26,
        "dy": 9.55
      },
      "showDot": true
    },
    "R": {
      "x": 305.14,
      "y": 208.91,
      "label": "R",
      "labelOffset": {
        "dx": 15.97,
        "dy": 8.3
      },
      "showDot": true
    },
    "S": {
      "x": 160.55,
      "y": 120.48,
      "label": "S",
      "labelOffset": {
        "dx": -16.19,
        "dy": -7.88
      },
      "showDot": true
    },
    "T": {
      "x": 243.09,
      "y": 120.48,
      "label": "T",
      "labelOffset": {
        "dx": 14.74,
        "dy": -10.34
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
        "dx": -26.29,
        "dy": -12.79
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
        "dx": -26.29,
        "dy": -12.79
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

## Worked Example 8: Bowtie Parallel Triangles — Staying on the Same Transversal (KP 4)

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
      "x": 148.2,
      "y": 183.05,
      "label": "P",
      "labelOffset": {
        "dx": -17.95,
        "dy": 1.29
      },
      "showDot": true
    },
    "Q": {
      "x": 194.65,
      "y": 208.96,
      "label": "Q",
      "labelOffset": {
        "dx": 8.63,
        "dy": 15.8
      },
      "showDot": true
    },
    "T": {
      "x": 198.65,
      "y": 144.51,
      "label": "T",
      "labelOffset": {
        "dx": 15.88,
        "dy": 8.47
      },
      "showDot": true
    },
    "S": {
      "x": 204.47,
      "y": 51.04,
      "label": "S",
      "labelOffset": {
        "dx": -8.63,
        "dy": -15.8
      },
      "showDot": true
    },
    "R": {
      "x": 271.81,
      "y": 88.6,
      "label": "R",
      "labelOffset": {
        "dx": 17.95,
        "dy": -1.29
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
        "dx": -16.23,
        "dy": -21.24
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
        "dx": 26.97,
        "dy": 1.67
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
        "dx": 16.23,
        "dy": 21.24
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
        "dx": -26.97,
        "dy": -1.68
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

**Solution:**

1. Because $PQ \parallel RS$, $\triangle PQT \mid\mid\mid \triangle RST$. Pair segments along the **exact same straight transversals** ($ST$ with $QT$ along line $QS$, and $RT$ with $PT$ along line $PR$):
   $$\dfrac{w}{8} = \dfrac{9}{6} \quad (\mid\mid\mid \triangle\text{s})$$
2. Cross-multiply and divide by $6$:
   $$6w = 72$$
   $$w = 12\text{ cm}$$

---

## Worked Example 9: Flipped Non-Parallel Triangles — Matching Reversed Sides (KP 4)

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
  "altText": "Flipped similar triangles PQR and PTS with PS=8 cm, SQ=7 cm, PT=6 cm, and unknown full side PR=w cm.",
  "points": {
    "P": {
      "x": 264.49,
      "y": 206.56,
      "label": "P",
      "labelOffset": {
        "dx": 5.9,
        "dy": 17.01
      },
      "showDot": true
    },
    "Q": {
      "x": 128.88,
      "y": 48.66,
      "label": "Q",
      "labelOffset": {
        "dx": -16.35,
        "dy": -7.53
      },
      "showDot": true
    },
    "R": {
      "x": 271.16,
      "y": 48.88,
      "label": "R",
      "labelOffset": {
        "dx": 13.0,
        "dy": -12.45
      },
      "showDot": true
    },
    "S": {
      "x": 209.56,
      "y": 142.61,
      "label": "S",
      "labelOffset": {
        "dx": -13.66,
        "dy": 11.73
      },
      "showDot": true
    },
    "T": {
      "x": 269.19,
      "y": 95.49,
      "label": "T",
      "labelOffset": {
        "dx": 17.98,
        "dy": 0.76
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
        "dx": -21.65,
        "dy": 18.6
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
        "dx": -21.65,
        "dy": 18.6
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
        "dx": 26.78,
        "dy": 1.13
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

## Worked Example 10: Indirect Measurement — Sun-Shadow Height Calculation (KP 4)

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
  "altText": "Two upright right-angled sun-shadow triangles PQR (1,6 m height, 2 m shadow) and STU (unknown height h m, 7,5 m shadow).",
  "points": {
    "P": {
      "x": 109.12,
      "y": 118.74,
      "label": "P",
      "labelOffset": {
        "dx": -5.45,
        "dy": -17.16
      },
      "showDot": true
    },
    "Q": {
      "x": 109.12,
      "y": 208.54,
      "label": "Q",
      "labelOffset": {
        "dx": -12.73,
        "dy": 12.73
      },
      "showDot": true
    },
    "R": {
      "x": 172.58,
      "y": 208.54,
      "label": "R",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.0
      },
      "showDot": true
    },
    "S": {
      "x": 227.01,
      "y": 50.62,
      "label": "S",
      "labelOffset": {
        "dx": -5.45,
        "dy": -17.16
      },
      "showDot": true
    },
    "T": {
      "x": 227.01,
      "y": 208.54,
      "label": "T",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.0
      },
      "showDot": true
    },
    "U": {
      "x": 338.61,
      "y": 208.54,
      "label": "U",
      "labelOffset": {
        "dx": 15.98,
        "dy": 8.28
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

**Solution:**

1. Check that every length is in the same metric unit (metres $\text{m}$), then pair vertical height with vertical height and shadow with shadow:
   $$\dfrac{h}{1{,}6} = \dfrac{7{,}5}{2} \quad (\mid\mid\mid \triangle\text{s})$$
2. Cross-multiply to clear the denominators:
   $$2h = 12$$
3. Divide both sides by $2$:
   $$h = 6\text{ m}$$

---

## Worked Example 11: Indirect Measurement — Surveying River Width with a Right-Angled Bowtie (KP 4)

To measure the width $w = PQ$ of a river safely from one bank, surveyors place stakes forming two right-angled triangles meeting at $T$ with $\angle Q = 90^\circ$ and $\angle S = 90^\circ$, so $\triangle PQT \mid\mid\mid \triangle RST$ ($\angle\angle\angle$). Given $QT = 24\text{ m}$, $ST = 9\text{ m}$, and $RS = 12\text{ m}$, calculate the river width $w$.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Surveying right-angled bowtie triangles PQT and RST across a river with QT=24 m, ST=9 m, RS=12 m, and unknown river width PQ=w m.",
  "points": {
    "P": {
      "x": 124.31,
      "y": 51.04,
      "label": "P",
      "labelOffset": {
        "dx": -7.04,
        "dy": -16.57
      },
      "showDot": true
    },
    "Q": {
      "x": 124.31,
      "y": 115.5,
      "label": "Q",
      "labelOffset": {
        "dx": -12.73,
        "dy": 12.73
      },
      "showDot": true
    },
    "T": {
      "x": 191.11,
      "y": 115.5,
      "label": "T",
      "labelOffset": {
        "dx": 6.74,
        "dy": -16.69
      },
      "showDot": true
    },
    "S": {
      "x": 287.97,
      "y": 115.5,
      "label": "S",
      "labelOffset": {
        "dx": 12.73,
        "dy": -12.73
      },
      "showDot": true
    },
    "R": {
      "x": 287.97,
      "y": 208.96,
      "label": "R",
      "labelOffset": {
        "dx": 7.04,
        "dy": 16.57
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

**Solution:**

1. Pair the perpendicular widths ($PQ$ with $RS$) and the straight bank segments along line $QTS$ ($QT$ with $ST$):
   $$\dfrac{w}{12} = \dfrac{24}{9} \quad (\mid\mid\mid \triangle\text{s})$$
2. Cross-multiply and divide by $9$:
   $$9w = 288$$
   $$w = 32\text{ m}$$

---

## Worked Example 12: Pythagoras and Similar Triangles Capstone (KP 4)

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
  "altText": "Two similar right-angled triangles PQR (legs 6 cm and 8 cm) and STU (leg ST=15 cm and unknown hypotenuse SU=w cm).",
  "points": {
    "P": {
      "x": 75.34,
      "y": 104.97,
      "label": "P",
      "labelOffset": {
        "dx": -8.28,
        "dy": -15.98
      },
      "showDot": true
    },
    "Q": {
      "x": 75.34,
      "y": 162.93,
      "label": "Q",
      "labelOffset": {
        "dx": -12.73,
        "dy": 12.73
      },
      "showDot": true
    },
    "R": {
      "x": 157.53,
      "y": 162.93,
      "label": "R",
      "labelOffset": {
        "dx": 17.16,
        "dy": 5.44
      },
      "showDot": true
    },
    "S": {
      "x": 265.72,
      "y": 95.68,
      "label": "S",
      "labelOffset": {
        "dx": -8.28,
        "dy": -15.98
      },
      "showDot": true
    },
    "T": {
      "x": 265.72,
      "y": 167.58,
      "label": "T",
      "labelOffset": {
        "dx": -12.73,
        "dy": 12.73
      },
      "showDot": true
    },
    "U": {
      "x": 367.66,
      "y": 167.58,
      "label": "U",
      "labelOffset": {
        "dx": 17.16,
        "dy": 5.44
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
        "dx": 15.15,
        "dy": -21.48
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
  "altText": "Parallel bowtie PQT and RST with aligned parallel arrows on PQ and RS and zero pre-marked angle arcs.",
  "points": {
    "P": {
      "x": 146.16,
      "y": 68.41,
      "label": "P",
      "labelOffset": {
        "dx": -17.58,
        "dy": -3.87
      },
      "showDot": true
    },
    "Q": {
      "x": 201.02,
      "y": 51.04,
      "label": "Q",
      "labelOffset": {
        "dx": 10.77,
        "dy": -14.42
      },
      "showDot": true
    },
    "T": {
      "x": 199.81,
      "y": 117.39,
      "label": "T",
      "labelOffset": {
        "dx": -16.53,
        "dy": 7.12
      },
      "showDot": true
    },
    "S": {
      "x": 198.15,
      "y": 208.96,
      "label": "S",
      "labelOffset": {
        "dx": -10.77,
        "dy": 14.43
      },
      "showDot": true
    },
    "R": {
      "x": 273.84,
      "y": 184.99,
      "label": "R",
      "labelOffset": {
        "dx": 17.58,
        "dy": 3.87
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
  "altText": "Nested parallel triangles PST and PQR showing why lower trapezium side SQ=6 cm must be added to PS=4 cm to form full side PQ=10 cm.",
  "points": {
    "P": {
      "x": 189.63,
      "y": 50.98,
      "label": "P",
      "labelOffset": {
        "dx": -1.58,
        "dy": -17.93
      },
      "showDot": true
    },
    "Q": {
      "x": 103.3,
      "y": 208.9,
      "label": "Q",
      "labelOffset": {
        "dx": -15.48,
        "dy": 9.18
      },
      "showDot": true
    },
    "R": {
      "x": 316.24,
      "y": 208.9,
      "label": "R",
      "labelOffset": {
        "dx": 16.23,
        "dy": 7.79
      },
      "showDot": true
    },
    "S": {
      "x": 150.78,
      "y": 122.04,
      "label": "S",
      "labelOffset": {
        "dx": -15.79,
        "dy": -8.63
      },
      "showDot": true
    },
    "T": {
      "x": 246.6,
      "y": 122.04,
      "label": "T",
      "labelOffset": {
        "dx": 14.04,
        "dy": -11.26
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
        "dx": -25.66,
        "dy": -14.03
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
        "dx": -25.66,
        "dy": -14.03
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
  "altText": "Parallel bowtie PQT and RST highlighting same-transversal pairs PT with RT and QT with ST.",
  "points": {
    "P": {
      "x": 133.44,
      "y": 51.04,
      "label": "P",
      "labelOffset": {
        "dx": -3.5,
        "dy": -17.66
      },
      "showDot": true
    },
    "Q": {
      "x": 109.08,
      "y": 119.07,
      "label": "Q",
      "labelOffset": {
        "dx": -14.54,
        "dy": 10.61
      },
      "showDot": true
    },
    "T": {
      "x": 192.49,
      "y": 116.29,
      "label": "T",
      "labelOffset": {
        "dx": 7.02,
        "dy": -16.57
      },
      "showDot": true
    },
    "S": {
      "x": 310.92,
      "y": 112.33,
      "label": "S",
      "labelOffset": {
        "dx": 14.54,
        "dy": -10.61
      },
      "showDot": true
    },
    "R": {
      "x": 276.34,
      "y": 208.96,
      "label": "R",
      "labelOffset": {
        "dx": 3.5,
        "dy": 17.66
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
        "dx": 21.04,
        "dy": -19.04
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
        "dx": 0.53,
        "dy": 15.81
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
        "dx": -21.04,
        "dy": 19.04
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
        "dx": -0.53,
        "dy": -15.94
      },
      "id": "seg_dc"
    },
    {
      "from": "Q",
      "to": "P",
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
      "from": "R",
      "to": "S",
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
  "altText": "Upright shadow triangles PQR and STU demonstrating matching vertical heights and horizontal shadows in metres.",
  "points": {
    "P": {
      "x": 96.75,
      "y": 113.72,
      "label": "P",
      "labelOffset": {
        "dx": -5.68,
        "dy": -17.08
      },
      "showDot": true
    },
    "Q": {
      "x": 96.75,
      "y": 208.5,
      "label": "Q",
      "labelOffset": {
        "dx": -12.73,
        "dy": 12.73
      },
      "showDot": true
    },
    "R": {
      "x": 167.7,
      "y": 208.5,
      "label": "R",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.0
      },
      "showDot": true
    },
    "S": {
      "x": 232.65,
      "y": 50.58,
      "label": "S",
      "labelOffset": {
        "dx": -5.68,
        "dy": -17.08
      },
      "showDot": true
    },
    "T": {
      "x": 232.65,
      "y": 208.5,
      "label": "T",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.0
      },
      "showDot": true
    },
    "U": {
      "x": 350.85,
      "y": 208.5,
      "label": "U",
      "labelOffset": {
        "dx": 16.1,
        "dy": 8.06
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
