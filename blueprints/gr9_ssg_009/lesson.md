# Parallel Lines Cut by a Transversal

When a straight transversal cuts across two **parallel** lines, it creates three predictable angle patterns. **NB:** Never assume two lines are parallel just because they look straight or evenly spaced — matching arrow marks (such as $>$ or $\gg$) must appear on both lines, or the question must state $AB \parallel CD$. Always name the parallel lines inside your SA CAPS reason, and always include $^\circ$ on angle answers.

## Key Vocabulary (EFAL Key Cards)

- **Parallel Lines ($\parallel$):** Straight lines in the same plane that remain the same distance apart and carry matching arrow marks on diagrams.
- **Transversal:** A straight line that cuts across two or more other lines.
- **Corresponding Angles (F-Shape):** Equal angles sitting in matching corners on the same side of the transversal (`corr. ∠s; AB // CD`).
- **Alternate Angles (Z-Shape or N-Shape):** Equal angles sitting on opposite sides of the transversal inside the parallel lines (`alt. ∠s; AB // CD`).
- **Co-Interior Angles (U-Shape):** Angles inside the parallel lines on the same side of the transversal that add up to $180^\circ$ (`co-int. ∠s; AB // CD`).
- **Auxiliary Construction Line:** An extra dashed parallel line drawn through a zigzag corner (crook) to split an unknown angle into two alternate angles.

## Core Rules and Step-by-Step Method

### 1. Check the Parallel Arrows First
Before using any parallel-line rule, verify that matching arrows are drawn on the lines (for example, $AB \parallel CD$). If there are no arrows and no given statement of parallelism, you **cannot** use corresponding, alternate, or co-interior rules.

### 2. Visual F, Z/N, and U Pattern Recognition
Trace the parallel lines and transversal to recognise the letter pattern, and always include the parallel-line names in your CAPS reason:

1. **F-Shape — Corresponding Angles Are Equal:** `corr. ∠s; AB // CD`
2. **Z-Shape or N-Shape — Alternate Angles Are Equal:** `alt. ∠s; AB // CD`
3. **U-Shape — Co-Interior Angles Add Up to $180^\circ$:** `co-int. ∠s; AB // CD`

### 3. Multi-Path Reasoning and Auxiliary Lines
- Many parallel-line problems have **more than one valid path**. For example, you may find a co-interior angle directly using `co-int. ∠s; AB // CD`, or find a corresponding angle first (`corr. ∠s; AB // CD`) and then use `∠s on a str. line`. Both paths are fully accepted when every step has its correct CAPS reason.
- For a **zigzag crook** between $AB \parallel CD$, draw a named dashed auxiliary line (such as $MN \parallel AB \parallel CD$) through the vertex, name the parallel lines in **both** alternate-angle steps, and add the two parts.

## Worked Example 1: Corresponding (F-Shape) and Alternate (Z-Shape) Angles

In the diagram, $AB \parallel CD$ is cut by transversal $EF$ at $P$ and $Q$. Given $\angle EPB = 62^\circ$, find $x = \angle PQD$ and $y = \angle APQ$ with reasons.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Parallel lines AB and CD cut by transversal EF showing corresponding angles 62 degrees and x, and alternate angle y.",
  "points": {
    "A": {
      "x": 79.91,
      "y": 87.23,
      "label": "A",
      "labelOffset": {
        "dx": -16.31,
        "dy": -7.61
      },
      "showDot": false
    },
    "B": {
      "x": 340.09,
      "y": 87.23,
      "label": "B",
      "labelOffset": {
        "dx": 16.31,
        "dy": -7.61
      },
      "showDot": false
    },
    "C": {
      "x": 79.91,
      "y": 172.77,
      "label": "C",
      "labelOffset": {
        "dx": -16.31,
        "dy": 7.61
      },
      "showDot": false
    },
    "D": {
      "x": 340.09,
      "y": 172.77,
      "label": "D",
      "labelOffset": {
        "dx": 16.31,
        "dy": 7.61
      },
      "showDot": false
    },
    "E": {
      "x": 224.79,
      "y": 51.04,
      "label": "E",
      "labelOffset": {
        "dx": 8.45,
        "dy": -15.89
      },
      "showDot": false
    },
    "F": {
      "x": 140.82,
      "y": 208.96,
      "label": "F",
      "labelOffset": {
        "dx": -8.45,
        "dy": 15.89
      },
      "showDot": false
    },
    "P": {
      "x": 205.55,
      "y": 87.23,
      "label": "P",
      "labelOffset": {
        "dx": -9.27,
        "dy": -15.43
      },
      "showDot": true
    },
    "Q": {
      "x": 160.07,
      "y": 172.77,
      "label": "Q",
      "labelOffset": {
        "dx": 9.27,
        "dy": 15.43
      },
      "showDot": true
    }
  },
  "segments": [
    {
      "from": "A",
      "to": "B",
      "style": "solid",
      "arrows": "both",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_ab",
      "parallelMarkT": 0.72
    },
    {
      "from": "C",
      "to": "D",
      "style": "solid",
      "arrows": "both",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_cd",
      "parallelMarkT": 0.64
    },
    {
      "from": "E",
      "to": "F",
      "style": "solid",
      "arrows": "both",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_ef"
    }
  ],
  "polygons": [],
  "angles": [
    {
      "vertex": "P",
      "ray1": "E",
      "ray2": "B",
      "kind": "arc",
      "arcCount": 1,
      "radius": 14.0,
      "label": "62°",
      "labelRadius": null,
      "highlight": false,
      "id": "a_epb",
      "equalGroup": "f_eq",
      "labelAnchor": {
        "x": 240.69,
        "y": 66.11
      },
      "leaderTo": {
        "x": 213.71,
        "y": 82.33
      }
    },
    {
      "vertex": "Q",
      "ray1": "P",
      "ray2": "D",
      "kind": "arc",
      "arcCount": 1,
      "radius": 30.0,
      "label": "x",
      "labelRadius": 40.0,
      "highlight": false,
      "id": "a_pqd",
      "equalGroup": "f_eq"
    },
    {
      "vertex": "P",
      "ray1": "A",
      "ray2": "Q",
      "kind": "arc",
      "arcCount": 1,
      "radius": 30.0,
      "label": "y",
      "labelRadius": 40.0,
      "highlight": false,
      "id": "a_apq",
      "equalGroup": "f_eq"
    }
  ]
}
```

**Solution:**

1. Trace the **F**-shape on the right of transversal $EF$ to find $x$:
   $$x = 62^\circ \quad (\text{corr. }\angle\text{s; }AB \parallel CD)$$
2. Trace the **Z**-shape between $AB \parallel CD$ using $x = 62^\circ$ (or use vertically opposite angles at $P$) to find $y$:
   $$y = 62^\circ \quad (\text{alt. }\angle\text{s; }AB \parallel CD)$$

**Twin Practice Check:** Lines $PQ \parallel RS$ are cut by transversal $TU$ with an acute angle of $54^\circ$. Find its corresponding angle $a$ and alternate angle $b$.
*(Answers: $a = 54^\circ \ (\text{corr. }\angle\text{s; }PQ \parallel RS)$ and $b = 54^\circ \ (\text{alt. }\angle\text{s; }PQ \parallel RS)$.)*

## Worked Example 2: Co-Interior Angles (U-Shape) and Multi-Path Reasoning

In the diagram, $AB \parallel CD$ is cut by transversal $EF$. Co-interior angles inside the **U**-shape are $\angle BPQ = 116^\circ$ and $\angle PQD = x$. Calculate $x$ with a reason.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Parallel lines AB and CD cut by transversal EF with unequal co-interior angles 116 degrees and x.",
  "points": {
    "A": {
      "x": 80.96,
      "y": 87.58,
      "label": "A",
      "labelOffset": {
        "dx": -16.31,
        "dy": -7.61
      },
      "showDot": false
    },
    "B": {
      "x": 339.04,
      "y": 87.58,
      "label": "B",
      "labelOffset": {
        "dx": 16.31,
        "dy": -7.61
      },
      "showDot": false
    },
    "C": {
      "x": 80.96,
      "y": 172.42,
      "label": "C",
      "labelOffset": {
        "dx": -16.31,
        "dy": 7.61
      },
      "showDot": false
    },
    "D": {
      "x": 339.04,
      "y": 172.42,
      "label": "D",
      "labelOffset": {
        "dx": 16.31,
        "dy": 7.61
      },
      "showDot": false
    },
    "E": {
      "x": 223.41,
      "y": 51.04,
      "label": "E",
      "labelOffset": {
        "dx": 7.89,
        "dy": -16.18
      },
      "showDot": false
    },
    "F": {
      "x": 146.37,
      "y": 208.96,
      "label": "F",
      "labelOffset": {
        "dx": -7.89,
        "dy": 16.18
      },
      "showDot": false
    },
    "P": {
      "x": 205.58,
      "y": 87.58,
      "label": "P",
      "labelOffset": {
        "dx": -9.54,
        "dy": -15.27
      },
      "showDot": true
    },
    "Q": {
      "x": 164.2,
      "y": 172.42,
      "label": "Q",
      "labelOffset": {
        "dx": 9.54,
        "dy": 15.27
      },
      "showDot": true
    }
  },
  "segments": [
    {
      "from": "A",
      "to": "B",
      "style": "solid",
      "arrows": "both",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_ab",
      "parallelMarkT": 0.69
    },
    {
      "from": "C",
      "to": "D",
      "style": "solid",
      "arrows": "both",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_cd",
      "parallelMarkT": 0.61
    },
    {
      "from": "E",
      "to": "F",
      "style": "solid",
      "arrows": "both",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_ef"
    }
  ],
  "polygons": [],
  "angles": [
    {
      "vertex": "P",
      "ray1": "B",
      "ray2": "Q",
      "kind": "arc",
      "arcCount": 0,
      "radius": 30.0,
      "label": "116°",
      "labelRadius": 30.0,
      "highlight": false,
      "id": "a_bpq"
    },
    {
      "vertex": "Q",
      "ray1": "P",
      "ray2": "D",
      "kind": "arc",
      "arcCount": 0,
      "radius": 30.0,
      "label": "x",
      "labelRadius": 30.0,
      "highlight": false,
      "id": "a_pqd"
    }
  ]
}
```

**Solution:**

1. **Direct Path (U-Shape):** Co-interior angles between $AB \parallel CD$ are supplementary:
   $$x + 116^\circ = 180^\circ \quad (\text{co-int. }\angle\text{s; }AB \parallel CD)$$
2. Subtract $116^\circ$ from both sides:
   $$x = 180^\circ - 116^\circ$$
3. Simplify and include the degree symbol:
   $$x = 64^\circ$$

*Alternative Valid Path:* Find $\angle EPB = 64^\circ \ (\angle\text{s on a str. line})$, then conclude $x = 64^\circ \ (\text{corr. }\angle\text{s; }AB \parallel CD)$.

**Twin Practice Check:** Lines $KL \parallel MN$ have co-interior angles $73^\circ$ and $k$.
*(Equation: $k + 73^\circ = 180^\circ \ (\text{co-int. }\angle\text{s; }KL \parallel MN)$; final answer: $k = 107^\circ$.)*

## Worked Example 3: Algebraic Co-Interior Angles

In the diagram, $AB \parallel CD$ is cut by transversal $EF$. Co-interior angles measure $2x + 10^\circ$ and $x + 20^\circ$. Solve for $x$ with a reason.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Parallel lines AB and CD cut by transversal EF with co-interior angles 2x plus 10 degrees and x plus 20 degrees.",
  "points": {
    "A": {
      "x": 83.64,
      "y": 88.46,
      "label": "A",
      "labelOffset": {
        "dx": -16.31,
        "dy": -7.61
      },
      "showDot": false
    },
    "B": {
      "x": 336.36,
      "y": 88.46,
      "label": "B",
      "labelOffset": {
        "dx": 16.31,
        "dy": -7.61
      },
      "showDot": false
    },
    "C": {
      "x": 83.64,
      "y": 171.54,
      "label": "C",
      "labelOffset": {
        "dx": -16.31,
        "dy": 7.61
      },
      "showDot": false
    },
    "D": {
      "x": 336.36,
      "y": 171.54,
      "label": "D",
      "labelOffset": {
        "dx": 16.31,
        "dy": 7.61
      },
      "showDot": false
    },
    "E": {
      "x": 219.29,
      "y": 51.04,
      "label": "E",
      "labelOffset": {
        "dx": 6.16,
        "dy": -16.91
      },
      "showDot": false
    },
    "F": {
      "x": 161.82,
      "y": 208.96,
      "label": "F",
      "labelOffset": {
        "dx": -6.16,
        "dy": 16.91
      },
      "showDot": false
    },
    "P": {
      "x": 205.67,
      "y": 88.46,
      "label": "P",
      "labelOffset": {
        "dx": -10.32,
        "dy": -14.74
      },
      "showDot": true
    },
    "Q": {
      "x": 175.43,
      "y": 171.54,
      "label": "Q",
      "labelOffset": {
        "dx": 10.33,
        "dy": 14.74
      },
      "showDot": true
    }
  },
  "segments": [
    {
      "from": "A",
      "to": "B",
      "style": "solid",
      "arrows": "both",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_ab",
      "parallelMarkT": 0.69
    },
    {
      "from": "C",
      "to": "D",
      "style": "solid",
      "arrows": "both",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_cd",
      "parallelMarkT": 0.63
    },
    {
      "from": "E",
      "to": "F",
      "style": "solid",
      "arrows": "both",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_ef"
    }
  ],
  "polygons": [],
  "angles": [
    {
      "vertex": "P",
      "ray1": "B",
      "ray2": "Q",
      "kind": "arc",
      "arcCount": 0,
      "radius": 28.29,
      "label": "2x + 10°",
      "labelRadius": 52.29,
      "highlight": false,
      "id": "a_bpq"
    },
    {
      "vertex": "Q",
      "ray1": "P",
      "ray2": "D",
      "kind": "arc",
      "arcCount": 0,
      "radius": 28.29,
      "label": "x + 20°",
      "labelRadius": null,
      "highlight": false,
      "id": "a_pqd",
      "labelAnchor": {
        "x": 225.94,
        "y": 158.01
      },
      "leaderTo": {
        "x": 191.19,
        "y": 160.51
      }
    }
  ]
}
```

**Solution:**

1. Trace the **U**-shape and set the sum of the co-interior angles equal to $180^\circ$:
   $$
   \begin{aligned}
   (2x + 10^\circ) + (x + 20^\circ) &= 180^\circ \\
   &\quad (\text{co-int. }\angle\text{s; }AB \parallel CD)
   \end{aligned}
   $$
2. Collect like terms on the $\text{LHS}$:
   $$3x + 30^\circ = 180^\circ$$
3. Subtract $30^\circ$ from both sides:
   $$3x = 150^\circ$$
4. Divide both sides by $3$:
   $$x = 50^\circ$$

**Twin Practice Check:** Lines $PQ \parallel RS$ have equal alternate angles $3m - 40^\circ$ and $2m - 10^\circ$.
*(Equation: $3m - 40^\circ = 2m - 10^\circ \ (\text{alt. }\angle\text{s; }PQ \parallel RS)$; final answer: $m = 30^\circ$.)*

## Worked Example 4: Zigzag Crook With a Named Auxiliary Parallel Line

Lines $AB \parallel CD$ form an interior crook at point $G$, with $\angle BPG = 42^\circ$ and $\angle DQG = 56^\circ$. Calculate $x = \angle PGQ$ with full reasons.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Parallel lines AB and CD with interior crook PGQ and dashed auxiliary line MN parallel to AB and CD through G.",
  "points": {
    "A": {
      "x": 64.48,
      "y": 59.92,
      "label": "A",
      "labelOffset": {
        "dx": -16.31,
        "dy": -7.61
      },
      "showDot": false
    },
    "B": {
      "x": 356.8,
      "y": 59.92,
      "label": "B",
      "labelOffset": {
        "dx": 16.31,
        "dy": -7.61
      },
      "showDot": false
    },
    "C": {
      "x": 64.48,
      "y": 200.08,
      "label": "C",
      "labelOffset": {
        "dx": -16.31,
        "dy": 7.61
      },
      "showDot": false
    },
    "D": {
      "x": 356.8,
      "y": 200.08,
      "label": "D",
      "labelOffset": {
        "dx": 16.31,
        "dy": 7.61
      },
      "showDot": false
    },
    "P": {
      "x": 135.56,
      "y": 59.92,
      "label": "P",
      "labelOffset": {
        "dx": 0.0,
        "dy": -18.0
      },
      "showDot": false
    },
    "Q": {
      "x": 155.58,
      "y": 200.08,
      "label": "Q",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.0
      },
      "showDot": false
    },
    "G": {
      "x": 206.83,
      "y": 124.09,
      "label": "G",
      "labelOffset": {
        "dx": 6.45,
        "dy": -16.8
      },
      "showDot": false
    },
    "M": {
      "x": 64.48,
      "y": 124.09,
      "label": "M",
      "labelOffset": {
        "dx": -18.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "N": {
      "x": 356.8,
      "y": 124.09,
      "label": "N",
      "labelOffset": {
        "dx": 18.0,
        "dy": 0.0
      },
      "showDot": false
    }
  },
  "segments": [
    {
      "from": "A",
      "to": "B",
      "style": "solid",
      "arrows": "both",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_ab",
      "parallelMarkT": 0.57
    },
    {
      "from": "C",
      "to": "D",
      "style": "solid",
      "arrows": "both",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_cd",
      "parallelMarkT": 0.6
    },
    {
      "from": "M",
      "to": "N",
      "style": "dashed",
      "arrows": "both",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_mn",
      "parallelMarkT": 0.69
    },
    {
      "from": "P",
      "to": "G",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_pg"
    },
    {
      "from": "Q",
      "to": "G",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_qg"
    }
  ],
  "polygons": [],
  "angles": [
    {
      "vertex": "P",
      "ray1": "B",
      "ray2": "G",
      "kind": "arc",
      "arcCount": 0,
      "radius": 30.69,
      "label": "42°",
      "labelRadius": null,
      "highlight": false,
      "id": "a_bpg",
      "labelAnchor": {
        "x": 189.42,
        "y": 80.59
      },
      "leaderTo": {
        "x": 155.04,
        "y": 67.4
      }
    },
    {
      "vertex": "Q",
      "ray1": "D",
      "ray2": "G",
      "kind": "arc",
      "arcCount": 0,
      "radius": 29.33,
      "label": "56°",
      "labelRadius": 47.33,
      "highlight": false,
      "id": "a_dqg"
    },
    {
      "vertex": "G",
      "ray1": "P",
      "ray2": "Q",
      "kind": "arc",
      "arcCount": 0,
      "radius": 28.0,
      "label": "x",
      "labelRadius": null,
      "highlight": false,
      "id": "a_pgq",
      "labelAnchor": {
        "x": 158.77,
        "y": 137.87
      },
      "leaderTo": {
        "x": 187.93,
        "y": 126.41
      }
    }
  ]
}
```

**Solution:**

1. Construct dashed auxiliary line $MN \parallel AB \parallel CD$ through point $G$ to split $x$ into upper angle $\angle PGN$ and lower angle $\angle QGN$.
2. Find the upper part using the **Z**-shape between $AB \parallel MN$:
   $$\angle PGN = 42^\circ \quad (\text{alt. }\angle\text{s; }AB \parallel MN)$$
3. Find the lower part using the **Z**-shape between $MN \parallel CD$:
   $$\angle QGN = 56^\circ \quad (\text{alt. }\angle\text{s; }MN \parallel CD)$$
4. Add both parts to calculate $x$:
   $$x = 42^\circ + 56^\circ$$
   $$x = 98^\circ$$

**Twin Practice Check:** Lines $KL \parallel MN$ form a crook at $H$ with $\angle LPH = 35^\circ$ and $\angle NQH = 49^\circ$.
*(Construct $EF \parallel KL \parallel MN$ through $H$: $x = 35^\circ + 49^\circ = 84^\circ$.)*

## Worked Example 5: Triangle Between Parallel Lines

Triangle $PQR$ sits between parallel lines $AB \parallel CD$, with $Q$ on $AB$ and base $PR$ on $CD$. Given $\angle QPR = 54^\circ$ and $\angle QRP = 48^\circ$, calculate $x = \angle PQR$ with reasons.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Parallel lines AB and CD with triangle PQR between them, base PR on CD, apex Q on AB, base angles 54 degrees and 48 degrees, and apex angle x.",
  "points": {
    "A": {
      "x": 63.84,
      "y": 75.37,
      "label": "A",
      "labelOffset": {
        "dx": -16.31,
        "dy": -7.61
      },
      "showDot": false
    },
    "B": {
      "x": 356.16,
      "y": 75.37,
      "label": "B",
      "labelOffset": {
        "dx": 16.31,
        "dy": -7.61
      },
      "showDot": false
    },
    "C": {
      "x": 63.84,
      "y": 184.63,
      "label": "C",
      "labelOffset": {
        "dx": -16.31,
        "dy": 7.61
      },
      "showDot": false
    },
    "D": {
      "x": 356.16,
      "y": 184.63,
      "label": "D",
      "labelOffset": {
        "dx": 16.31,
        "dy": 7.61
      },
      "showDot": false
    },
    "P": {
      "x": 121.12,
      "y": 184.63,
      "label": "P",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.0
      },
      "showDot": false
    },
    "Q": {
      "x": 200.5,
      "y": 75.37,
      "label": "Q",
      "labelOffset": {
        "dx": 0.0,
        "dy": -18.0
      },
      "showDot": false
    },
    "R": {
      "x": 298.88,
      "y": 184.63,
      "label": "R",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.0
      },
      "showDot": false
    }
  },
  "segments": [
    {
      "from": "A",
      "to": "B",
      "style": "solid",
      "arrows": "both",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_ab",
      "parallelMarkT": 0.68
    },
    {
      "from": "C",
      "to": "D",
      "style": "solid",
      "arrows": "both",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_cd",
      "parallelMarkT": 0.5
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
      "label": null,
      "labelOffset": null,
      "id": "s_pq"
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
      "id": "s_qr"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "P",
        "Q",
        "R"
      ],
      "fill": null
    }
  ],
  "angles": [
    {
      "vertex": "P",
      "ray1": "Q",
      "ray2": "R",
      "kind": "arc",
      "arcCount": 0,
      "radius": 32.0,
      "label": "54°",
      "labelRadius": 50.0,
      "highlight": false,
      "id": "a_qpr"
    },
    {
      "vertex": "R",
      "ray1": "Q",
      "ray2": "P",
      "kind": "arc",
      "arcCount": 0,
      "radius": 32.0,
      "label": "48°",
      "labelRadius": 56.0,
      "highlight": false,
      "id": "a_qrp"
    },
    {
      "vertex": "Q",
      "ray1": "P",
      "ray2": "R",
      "kind": "arc",
      "arcCount": 0,
      "radius": 28.0,
      "label": "x",
      "labelRadius": 23.8,
      "highlight": false,
      "id": "a_pqr"
    }
  ]
}
```

**Solution:**

1. Use the **Z**-shape on the left between $AB \parallel CD$:
   $$\angle AQP = 54^\circ \quad (\text{alt. }\angle\text{s; }AB \parallel CD)$$
2. Use the **Z**-shape on the right between $AB \parallel CD$:
   $$\angle BQR = 48^\circ \quad (\text{alt. }\angle\text{s; }AB \parallel CD)$$
3. Use angles on straight line $AQB$ to find $x$:
   $$x + 54^\circ + 48^\circ = 180^\circ \quad (\angle\text{s on a str. line})$$
4. Simplify the $\text{LHS}$ and subtract $102^\circ$ from both sides:
   $$x + 102^\circ = 180^\circ$$
   $$x = 78^\circ$$

*Alternative Valid Path:* Apply the interior angle sum of triangle $PQR$ directly: $x + 54^\circ + 48^\circ = 180^\circ \ (\angle\text{ sum of }\triangle PQR)$, giving $x = 78^\circ$.

## Watch Out: Common Mistakes

### Trap 1: Assuming Lines Are Parallel Without Arrow Marks

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Two lines AB and CD without parallel arrows cut by transversal EF showing unequal corresponding angles 74 degrees and 68 degrees.",
  "points": {
    "A": {
      "x": 78.82,
      "y": 74.36,
      "label": "A",
      "labelOffset": {
        "dx": -15.43,
        "dy": -9.27
      },
      "showDot": false
    },
    "B": {
      "x": 341.18,
      "y": 101.95,
      "label": "B",
      "labelOffset": {
        "dx": 17.02,
        "dy": -5.86
      },
      "showDot": false
    },
    "C": {
      "x": 77.19,
      "y": 171.85,
      "label": "C",
      "labelOffset": {
        "dx": -16.31,
        "dy": 7.61
      },
      "showDot": false
    },
    "D": {
      "x": 342.81,
      "y": 171.85,
      "label": "D",
      "labelOffset": {
        "dx": 16.31,
        "dy": 7.61
      },
      "showDot": false
    },
    "E": {
      "x": 224.99,
      "y": 51.04,
      "label": "E",
      "labelOffset": {
        "dx": 6.74,
        "dy": -16.69
      },
      "showDot": false
    },
    "F": {
      "x": 161.2,
      "y": 208.96,
      "label": "F",
      "labelOffset": {
        "dx": -6.74,
        "dy": 16.69
      },
      "showDot": false
    },
    "P": {
      "x": 210.0,
      "y": 88.15,
      "label": "P",
      "labelOffset": {
        "dx": -9.27,
        "dy": -15.43
      },
      "showDot": false
    },
    "Q": {
      "x": 176.19,
      "y": 171.85,
      "label": "Q",
      "labelOffset": {
        "dx": 10.07,
        "dy": 14.92
      },
      "showDot": false
    }
  },
  "segments": [
    {
      "from": "A",
      "to": "B",
      "style": "solid",
      "arrows": "both",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_ab"
    },
    {
      "from": "C",
      "to": "D",
      "style": "solid",
      "arrows": "both",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_cd"
    },
    {
      "from": "E",
      "to": "F",
      "style": "solid",
      "arrows": "both",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_ef"
    }
  ],
  "polygons": [],
  "angles": [
    {
      "vertex": "P",
      "ray1": "E",
      "ray2": "B",
      "kind": "arc",
      "arcCount": 0,
      "radius": 14.0,
      "label": "74°",
      "labelRadius": 38.0,
      "highlight": false,
      "id": "a_epb"
    },
    {
      "vertex": "Q",
      "ray1": "P",
      "ray2": "D",
      "kind": "arc",
      "arcCount": 0,
      "radius": 28.89,
      "label": "68°",
      "labelRadius": 36.89,
      "highlight": false,
      "id": "a_pqd"
    }
  ]
}
```

- **Incorrect:** Seeing two horizontal-looking lines $AB$ and $CD$ with no arrows and claiming $\angle PQD = 74^\circ$ by `corr. ∠s; AB // CD`.
- **Correct:** Never assume parallelism without matching arrow marks or explicit given information. Here the corresponding angles are $74^\circ$ and $68^\circ$, so $AB$ and $CD$ are **not** parallel.

### Trap 2: Setting Co-Interior Angles Equal

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Parallel lines AB and CD cut by transversal EF showing obtuse co-interior angle 122 degrees and acute co-interior angle x.",
  "points": {
    "A": {
      "x": 77.51,
      "y": 86.44,
      "label": "A",
      "labelOffset": {
        "dx": -16.31,
        "dy": -7.61
      },
      "showDot": false
    },
    "B": {
      "x": 342.49,
      "y": 86.44,
      "label": "B",
      "labelOffset": {
        "dx": 16.31,
        "dy": -7.61
      },
      "showDot": false
    },
    "C": {
      "x": 77.51,
      "y": 173.56,
      "label": "C",
      "labelOffset": {
        "dx": -16.31,
        "dy": 7.61
      },
      "showDot": false
    },
    "D": {
      "x": 342.49,
      "y": 173.56,
      "label": "D",
      "labelOffset": {
        "dx": 16.31,
        "dy": 7.61
      },
      "showDot": false
    },
    "E": {
      "x": 227.59,
      "y": 51.04,
      "label": "E",
      "labelOffset": {
        "dx": 9.54,
        "dy": -15.26
      },
      "showDot": false
    },
    "F": {
      "x": 128.91,
      "y": 208.96,
      "label": "F",
      "labelOffset": {
        "dx": -9.54,
        "dy": 15.26
      },
      "showDot": false
    },
    "P": {
      "x": 205.46,
      "y": 86.44,
      "label": "P",
      "labelOffset": {
        "dx": -8.73,
        "dy": -15.74
      },
      "showDot": true
    },
    "Q": {
      "x": 151.02,
      "y": 173.56,
      "label": "Q",
      "labelOffset": {
        "dx": 8.73,
        "dy": 15.74
      },
      "showDot": true
    }
  },
  "segments": [
    {
      "from": "A",
      "to": "B",
      "style": "solid",
      "arrows": "both",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_ab",
      "parallelMarkT": 0.69
    },
    {
      "from": "C",
      "to": "D",
      "style": "solid",
      "arrows": "both",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_cd",
      "parallelMarkT": 0.59
    },
    {
      "from": "E",
      "to": "F",
      "style": "solid",
      "arrows": "both",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_ef"
    }
  ],
  "polygons": [],
  "angles": [
    {
      "vertex": "P",
      "ray1": "B",
      "ray2": "Q",
      "kind": "arc",
      "arcCount": 0,
      "radius": 30.0,
      "label": "122°",
      "labelRadius": 30.0,
      "highlight": false,
      "id": "a_bpq"
    },
    {
      "vertex": "Q",
      "ray1": "P",
      "ray2": "D",
      "kind": "arc",
      "arcCount": 0,
      "radius": 30.0,
      "label": "x",
      "labelRadius": 30.0,
      "highlight": false,
      "id": "a_pqd"
    }
  ]
}
```

- **Incorrect:** Writing $x = 122^\circ$ for co-interior angles inside a **U**-shape.
- **Correct:** One angle is obtuse and one is acute (no matching arcs). Co-interior angles add up to $180^\circ$: $x + 122^\circ = 180^\circ \ (\text{co-int. }\angle\text{s; }AB \parallel CD)$, giving $x = 58^\circ$.

### Trap 3: Omitting Parallel-Line Names in Reasons or Subtracting at a Zigzag Crook

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Parallel lines AB and CD with auxiliary line EF through crook G showing alternate parts 38 degrees and 47 degrees summing to x.",
  "points": {
    "A": {
      "x": 63.84,
      "y": 59.92,
      "label": "A",
      "labelOffset": {
        "dx": -16.31,
        "dy": -7.61
      },
      "showDot": false
    },
    "B": {
      "x": 356.16,
      "y": 59.92,
      "label": "B",
      "labelOffset": {
        "dx": 16.31,
        "dy": -7.61
      },
      "showDot": false
    },
    "C": {
      "x": 63.84,
      "y": 200.08,
      "label": "C",
      "labelOffset": {
        "dx": -16.31,
        "dy": 7.61
      },
      "showDot": false
    },
    "D": {
      "x": 356.16,
      "y": 200.08,
      "label": "D",
      "labelOffset": {
        "dx": 16.31,
        "dy": 7.61
      },
      "showDot": false
    },
    "P": {
      "x": 137.92,
      "y": 59.92,
      "label": "P",
      "labelOffset": {
        "dx": 0.0,
        "dy": -18.0
      },
      "showDot": false
    },
    "Q": {
      "x": 151.94,
      "y": 200.08,
      "label": "Q",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.0
      },
      "showDot": false
    },
    "G": {
      "x": 221.64,
      "y": 125.33,
      "label": "G",
      "labelOffset": {
        "dx": 5.86,
        "dy": -17.02
      },
      "showDot": false
    },
    "E": {
      "x": 63.84,
      "y": 125.33,
      "label": "E",
      "labelOffset": {
        "dx": -18.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "F": {
      "x": 356.16,
      "y": 125.33,
      "label": "F",
      "labelOffset": {
        "dx": 18.0,
        "dy": 0.0
      },
      "showDot": false
    }
  },
  "segments": [
    {
      "from": "A",
      "to": "B",
      "style": "solid",
      "arrows": "both",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_ab",
      "parallelMarkT": 0.57
    },
    {
      "from": "C",
      "to": "D",
      "style": "solid",
      "arrows": "both",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_cd",
      "parallelMarkT": 0.59
    },
    {
      "from": "E",
      "to": "F",
      "style": "dashed",
      "arrows": "both",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_ef",
      "parallelMarkT": 0.33
    },
    {
      "from": "P",
      "to": "G",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_pg"
    },
    {
      "from": "Q",
      "to": "G",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_qg"
    }
  ],
  "polygons": [],
  "angles": [
    {
      "vertex": "P",
      "ray1": "B",
      "ray2": "G",
      "kind": "arc",
      "arcCount": 0,
      "radius": 30.83,
      "label": "38°",
      "labelRadius": null,
      "highlight": false,
      "id": "a_bpg",
      "labelAnchor": {
        "x": 197.33,
        "y": 80.38
      },
      "leaderTo": {
        "x": 157.74,
        "y": 66.75
      }
    },
    {
      "vertex": "Q",
      "ray1": "D",
      "ray2": "G",
      "kind": "arc",
      "arcCount": 0,
      "radius": 32.0,
      "label": "47°",
      "labelRadius": 56.0,
      "highlight": false,
      "id": "a_dqg"
    },
    {
      "vertex": "G",
      "ray1": "P",
      "ray2": "Q",
      "kind": "arc",
      "arcCount": 0,
      "radius": 28.0,
      "label": "x",
      "labelRadius": null,
      "highlight": false,
      "id": "a_pgq",
      "labelAnchor": {
        "x": 173.7,
        "y": 139.53
      },
      "leaderTo": {
        "x": 202.66,
        "y": 126.82
      }
    }
  ]
}
```

- **Incorrect:** Writing a bare reason such as `alt. ∠s` without naming the parallel lines, or subtracting $47^\circ - 38^\circ = 9^\circ$ at crook $G$.
- **Correct:** Always name the parallel lines in every reason (`alt. ∠s; AB // EF` and `alt. ∠s; EF // CD`), and add the two split parts: $x = 38^\circ + 47^\circ = 85^\circ$.
