# Straight-Line Angle Rules (Naming Angles, Adjacent, Vertically Opposite & Revolution)

Euclidean Geometry builds every calculation on exact angle relationships. In South African CAPS exams, every geometric equation must carry its accepted reason in brackets on the **same line**, and every angle answer must include the degree symbol ($^\circ$). In this lesson, you will master angle notation, perpendicular complementary angles, angles on a straight line, vertically opposite angles, and angles around a point.

## Key Vocabulary (EFAL Key Cards)

- **Ray:** A straight line path that starts at one fixed endpoint and continues forever in one direction (shown by one arrow).
- **Vertex:** The corner point where two rays or line segments meet; its capital letter always sits in the middle of a three-letter angle name.
- **LHS (Left-Hand Side):** The expression written to the left of the equals sign ($=$) in an equation.
- **RHS (Right-Hand Side):** The expression written to the right of the equals sign ($=$) in an equation.
- **3-Letter and Numbered Angle Notation:** An angle with vertex $B$ and arms $BA$ and $BC$ is written as $\angle ABC$ or $A\hat{B}C$; numbered angles at a shared vertex are written as $\hat{O}_1$ and $\hat{O}_2$.
- **Adjacent Angles:** Two angles that share a common vertex and one common arm without overlapping.
- **Complementary Angles:** Two angles whose sum is $90^\circ$ (memory hook: **C** $\to 90^\circ$).
- **Perpendicular Lines ($\perp$):** Two lines that meet at a $90^\circ$ right angle, marked with a small square at the corner.
- **Supplementary Angles:** Two angles whose sum is $180^\circ$ (memory hook: **S** $\to 180^\circ$).
- **Vertically Opposite Angles:** Equal angles directly across from each other where two straight lines intersect.
- **Revolution (Angles Around a Point):** A full turn around one point totalling $360^\circ$.

## Core Rules and Step-by-Step Method

### 1. Naming Angles Clearly
Always place the **vertex letter in the middle** of a three-letter name: write $\angle PQS$ or $P\hat{Q}S$ when $Q$ is the corner. When several rays meet at one point $O$, diagrams may label numbered angles such as $\hat{O}_1$, $\hat{O}_2$, $\hat{O}_3$, and $\hat{O}_4$.

### 2. The Four Straight-Line Angle Rules
1. **Perpendicular corner (adjacent complementary angles):** Sum to $90^\circ$ — `adj. compl. ∠s`
2. **Angles on a straight line:** Sum to $180^\circ$ — `∠s on a str. line`
3. **Vertically opposite angles (two crossing straight lines):** Always equal — `vert. opp. ∠s`
4. **Angles around a point (full revolution):** Sum to $360^\circ$ — `∠s around a pt`

### 3. Three-Step Problem Method
1. **Inspect the diagram markings:** Look for a $90^\circ$ square, a straight line, crossing straight lines, or a full point. Only equal angles carry matching arcs.
2. **Write Step 1 with a same-line CAPS reason:** Place the geometric equation and its reason in brackets on the same line.
3. **Solve neatly with units:** Keep strictly one equals sign per line, simplify the $\text{LHS}$ and $\text{RHS}$, and include $^\circ$ on every angle answer.

## Worked Example 1: Naming Angles and Perpendicular Complementary Corner

In the diagram, $OP \perp OQ$ so $\angle POQ = 90^\circ$. Ray $OS$ divides $\angle POQ$ into $\angle POS = 34^\circ$ and $\angle SOQ = x$. Find the value of $x$ with a reason.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Right angle POQ split by ray OS into adjacent complementary angles 34 degrees and x.",
  "points": {
    "O": {
      "x": 129.25,
      "y": 210.75,
      "label": "O",
      "labelOffset": {
        "dx": -12.73,
        "dy": 12.73
      },
      "showDot": true
    },
    "P": {
      "x": 287.17,
      "y": 210.75,
      "label": "P",
      "labelOffset": {
        "dx": 16.31,
        "dy": 7.61
      },
      "showDot": false
    },
    "Q": {
      "x": 129.25,
      "y": 52.83,
      "label": "Q",
      "labelOffset": {
        "dx": -7.61,
        "dy": -16.31
      },
      "showDot": false
    },
    "S": {
      "x": 254.93,
      "y": 125.98,
      "label": "S",
      "labelOffset": {
        "dx": 14.92,
        "dy": -10.07
      },
      "showDot": false
    }
  },
  "segments": [
    {
      "from": "O",
      "to": "P",
      "style": "solid",
      "arrows": "end",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_op"
    },
    {
      "from": "O",
      "to": "Q",
      "style": "solid",
      "arrows": "end",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_oq"
    },
    {
      "from": "O",
      "to": "S",
      "style": "solid",
      "arrows": "end",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_os"
    }
  ],
  "polygons": [],
  "angles": [
    {
      "vertex": "O",
      "ray1": "P",
      "ray2": "Q",
      "kind": "right",
      "arcCount": 0,
      "radius": 16.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "a_poq"
    },
    {
      "vertex": "O",
      "ray1": "P",
      "ray2": "S",
      "kind": "arc",
      "arcCount": 0,
      "radius": 35.21,
      "label": "34°",
      "labelRadius": null,
      "highlight": false,
      "id": "a_pos",
      "labelAnchor": {
        "x": 199.26,
        "y": 189.35
      },
      "leaderTo": {
        "x": 152.15,
        "y": 203.75
      }
    },
    {
      "vertex": "O",
      "ray1": "S",
      "ray2": "Q",
      "kind": "arc",
      "arcCount": 0,
      "radius": 38.0,
      "label": "x",
      "labelRadius": 32.3,
      "highlight": false,
      "id": "a_soq"
    }
  ]
}
```

**Solution:**

1. Notice the right-angle square at vertex $O$, showing adjacent complementary angles:
   $$x + 34^\circ = 90^\circ \quad (\text{adj. compl. }\angle\text{s})$$
2. Subtract $34^\circ$ from both sides:
   $$x = 90^\circ - 34^\circ$$
3. Simplify to obtain the final angle with its degree symbol:
   $$x = 56^\circ$$

**Twin Practice Check:** Perpendicular rays $BA \perp BC$ are split by ray $BD$ into $\angle ABD = 28^\circ$ and $\angle DBC = y$.
*(Equation: $y + 28^\circ = 90^\circ \ (\text{adj. compl. }\angle\text{s})$; final answer: $y = 62^\circ$.)*

## Worked Example 2: Three Angles on a Straight Line

On straight line $PQR$, rays $QS$ and $QT$ meet at vertex $Q$. Angle $\angle PQS = 44^\circ$, $\angle SQT = 90^\circ$, and $\angle TQR = x$. Calculate $x$ with a reason.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Straight line PQR with rays QS and QT forming angles 44 degrees, a right angle of 90 degrees, and x.",
  "points": {
    "P": {
      "x": 63.84,
      "y": 171.17,
      "label": "P",
      "labelOffset": {
        "dx": -16.31,
        "dy": 7.61
      },
      "showDot": false
    },
    "Q": {
      "x": 210.0,
      "y": 171.17,
      "label": "Q",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.0
      },
      "showDot": true
    },
    "R": {
      "x": 356.16,
      "y": 171.17,
      "label": "R",
      "labelOffset": {
        "dx": 16.31,
        "dy": 7.61
      },
      "showDot": false
    },
    "S": {
      "x": 116.12,
      "y": 80.52,
      "label": "S",
      "labelOffset": {
        "dx": -17.02,
        "dy": -5.86
      },
      "showDot": false
    },
    "T": {
      "x": 300.65,
      "y": 77.29,
      "label": "T",
      "labelOffset": {
        "dx": 16.8,
        "dy": -6.45
      },
      "showDot": false
    }
  },
  "segments": [
    {
      "from": "P",
      "to": "R",
      "style": "solid",
      "arrows": "both",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_pr"
    },
    {
      "from": "Q",
      "to": "S",
      "style": "solid",
      "arrows": "end",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_qs"
    },
    {
      "from": "Q",
      "to": "T",
      "style": "solid",
      "arrows": "end",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_qt"
    }
  ],
  "polygons": [],
  "angles": [
    {
      "vertex": "Q",
      "ray1": "P",
      "ray2": "S",
      "kind": "arc",
      "arcCount": 0,
      "radius": 38.0,
      "label": "44°",
      "labelRadius": 56.0,
      "highlight": false,
      "id": "a_pqs"
    },
    {
      "vertex": "Q",
      "ray1": "S",
      "ray2": "T",
      "kind": "right",
      "arcCount": 0,
      "radius": 16.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "a_sqt"
    },
    {
      "vertex": "Q",
      "ray1": "T",
      "ray2": "R",
      "kind": "arc",
      "arcCount": 0,
      "radius": 38.0,
      "label": "x",
      "labelRadius": 42.0,
      "highlight": false,
      "id": "a_tqr"
    }
  ]
}
```

**Solution:**

1. Write the straight-line angle sum with its CAPS reason on the same line:
   $$x + 44^\circ + 90^\circ = 180^\circ \quad (\angle\text{s on a str. line})$$
2. Add the known angles on the $\text{LHS}$:
   $$x + 134^\circ = 180^\circ$$
3. Subtract $134^\circ$ from both sides:
   $$x = 46^\circ$$

**Twin Practice Check:** On straight line $ABC$, rays $BD$ and $BE$ form angles $37^\circ$, $90^\circ$, and $k$.
*(Equation: $k + 37^\circ + 90^\circ = 180^\circ \ (\angle\text{s on a str. line})$; final answer: $k = 53^\circ$.)*

## Worked Example 3: Vertically Opposite Angles With Algebra

Straight lines $AB$ and $CD$ intersect at point $O$. Vertically opposite angles are $\angle AOC = 3x - 20^\circ$ and $\angle BOD = 2x + 15^\circ$. Solve for $x$ with a reason.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Straight lines AB and CD intersecting at O with equal vertically opposite angles 3x minus 20 degrees and 2x plus 15 degrees.",
  "points": {
    "O": {
      "x": 210.0,
      "y": 130.0,
      "label": "O",
      "labelOffset": {
        "dx": 12.16,
        "dy": -13.27
      },
      "showDot": true
    },
    "A": {
      "x": 124.13,
      "y": 130.0,
      "label": "A",
      "labelOffset": {
        "dx": -18.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "B": {
      "x": 295.87,
      "y": 130.0,
      "label": "B",
      "labelOffset": {
        "dx": 18.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "C": {
      "x": 203.09,
      "y": 51.04,
      "label": "C",
      "labelOffset": {
        "dx": -1.57,
        "dy": -17.93
      },
      "showDot": false
    },
    "D": {
      "x": 216.91,
      "y": 208.96,
      "label": "D",
      "labelOffset": {
        "dx": 1.57,
        "dy": 17.93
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
    }
  ],
  "polygons": [],
  "angles": [
    {
      "vertex": "O",
      "ray1": "A",
      "ray2": "C",
      "kind": "arc",
      "arcCount": 1,
      "radius": 25.36,
      "label": "3x - 20°",
      "labelRadius": null,
      "highlight": false,
      "id": "a_aoc",
      "equalGroup": "vo",
      "labelAnchor": {
        "x": 167.71,
        "y": 91.25
      },
      "leaderTo": {
        "x": 197.29,
        "y": 118.35
      }
    },
    {
      "vertex": "O",
      "ray1": "B",
      "ray2": "D",
      "kind": "arc",
      "arcCount": 1,
      "radius": 25.36,
      "label": "2x + 15°",
      "labelRadius": null,
      "highlight": false,
      "id": "a_bod",
      "equalGroup": "vo",
      "labelAnchor": {
        "x": 253.66,
        "y": 158.9
      },
      "leaderTo": {
        "x": 222.71,
        "y": 141.65
      }
    }
  ]
}
```

**Solution:**

1. Equal vertically opposite angles carry matching single arcs, so set them equal:
   $$3x - 20^\circ = 2x + 15^\circ \quad (\text{vert. opp. }\angle\text{s})$$
2. Subtract $2x$ from both sides:
   $$x - 20^\circ = 15^\circ$$
3. Add $20^\circ$ to both sides:
   $$x = 35^\circ$$

**Twin Practice Check:** Straight lines $PQ$ and $RS$ cross at $O$ with $\hat{O}_1 = 4k - 10^\circ$ and vertically opposite angle $\hat{O}_3 = 2k + 36^\circ$.
*(Equation: $4k - 10^\circ = 2k + 36^\circ \ (\text{vert. opp. }\angle\text{s})$; final answer: $k = 23^\circ$.)*

## Worked Example 4: Angles Around a Point (Revolution With Algebra)

Four rays $OA$, $OB$, $OC$, and $OD$ meet at point $O$, forming angles $110^\circ$, $90^\circ$, $2x + 10^\circ$, and $x + 30^\circ$. Find the value of $x$ with a reason.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Four rays meeting around point O forming angles 110 degrees, 90 degrees, 2x plus 10 degrees, and x plus 30 degrees.",
  "points": {
    "O": {
      "x": 206.92,
      "y": 130.01,
      "label": "O",
      "labelOffset": {
        "dx": 10.33,
        "dy": -14.74
      },
      "showDot": true
    },
    "A": {
      "x": 290.96,
      "y": 130.01,
      "label": "A",
      "labelOffset": {
        "dx": 18.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "B": {
      "x": 178.19,
      "y": 51.04,
      "label": "B",
      "labelOffset": {
        "dx": -6.15,
        "dy": -16.92
      },
      "showDot": false
    },
    "C": {
      "x": 127.96,
      "y": 158.75,
      "label": "C",
      "labelOffset": {
        "dx": -16.91,
        "dy": 6.16
      },
      "showDot": false
    },
    "D": {
      "x": 235.66,
      "y": 208.97,
      "label": "D",
      "labelOffset": {
        "dx": 6.16,
        "dy": 16.91
      },
      "showDot": false
    }
  },
  "segments": [
    {
      "from": "O",
      "to": "A",
      "style": "solid",
      "arrows": "end",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_oa"
    },
    {
      "from": "O",
      "to": "B",
      "style": "solid",
      "arrows": "end",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_ob"
    },
    {
      "from": "O",
      "to": "C",
      "style": "solid",
      "arrows": "end",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_oc"
    },
    {
      "from": "O",
      "to": "D",
      "style": "solid",
      "arrows": "end",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_od"
    }
  ],
  "polygons": [],
  "angles": [
    {
      "vertex": "O",
      "ray1": "A",
      "ray2": "B",
      "kind": "arc",
      "arcCount": 0,
      "radius": 26.89,
      "label": "110°",
      "labelRadius": 50.89,
      "highlight": false,
      "id": "a_aob"
    },
    {
      "vertex": "O",
      "ray1": "B",
      "ray2": "C",
      "kind": "right",
      "arcCount": 0,
      "radius": 15.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "a_boc"
    },
    {
      "vertex": "O",
      "ray1": "C",
      "ray2": "D",
      "kind": "arc",
      "arcCount": 0,
      "radius": 26.89,
      "label": "2x + 10°",
      "labelRadius": 56.89,
      "highlight": false,
      "id": "a_cod"
    },
    {
      "vertex": "O",
      "ray1": "D",
      "ray2": "A",
      "kind": "arc",
      "arcCount": 0,
      "radius": 26.89,
      "label": "x + 30°",
      "labelRadius": null,
      "highlight": false,
      "id": "a_doa",
      "labelAnchor": {
        "x": 255.36,
        "y": 153.63
      },
      "leaderTo": {
        "x": 221.9,
        "y": 140.5
      }
    }
  ]
}
```

**Solution:**

1. All angles meeting around point $O$ complete one revolution of $360^\circ$:
   $$
   \begin{aligned}
   (2x + 10^\circ) + (x + 30^\circ) + 110^\circ + 90^\circ &= 360^\circ \\
   &\quad (\angle\text{s around a pt})
   \end{aligned}
   $$
2. Collect like terms on the $\text{LHS}$:
   $$3x + 240^\circ = 360^\circ$$
3. Subtract $240^\circ$ from both sides:
   $$3x = 120^\circ$$
4. Divide both sides by $3$:
   $$x = 40^\circ$$

**Twin Practice Check:** Three angles around point $M$ measure $145^\circ$, $95^\circ$, and $2p$.
*(Equation: $2p + 145^\circ + 95^\circ = 360^\circ \ (\angle\text{s around a pt})$; final answer: $p = 60^\circ$.)*

## Watch Out: Common Mistakes

### Trap 1: Placing the Wrong Letter in the Middle When Naming Angles

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Vertex B with rays BA, BD, and BC showing angle ABD equal to 52 degrees and angle DBC equal to 66 degrees.",
  "points": {
    "B": {
      "x": 158.02,
      "y": 206.66,
      "label": "B",
      "labelOffset": {
        "dx": -9.27,
        "dy": 15.43
      },
      "showDot": true
    },
    "A": {
      "x": 344.02,
      "y": 206.66,
      "label": "A",
      "labelOffset": {
        "dx": 16.31,
        "dy": 7.61
      },
      "showDot": false
    },
    "C": {
      "x": 74.05,
      "y": 48.74,
      "label": "C",
      "labelOffset": {
        "dx": -14.38,
        "dy": -10.83
      },
      "showDot": false
    },
    "D": {
      "x": 268.13,
      "y": 65.73,
      "label": "D",
      "labelOffset": {
        "dx": 11.08,
        "dy": -14.18
      },
      "showDot": false
    }
  },
  "segments": [
    {
      "from": "B",
      "to": "A",
      "style": "solid",
      "arrows": "end",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_ba"
    },
    {
      "from": "B",
      "to": "C",
      "style": "solid",
      "arrows": "end",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_bc"
    },
    {
      "from": "B",
      "to": "D",
      "style": "solid",
      "arrows": "end",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_bd"
    }
  ],
  "polygons": [],
  "angles": [
    {
      "vertex": "B",
      "ray1": "A",
      "ray2": "D",
      "kind": "arc",
      "arcCount": 0,
      "radius": 38.0,
      "label": "52°",
      "labelRadius": 51.0,
      "highlight": false,
      "id": "a_abd"
    },
    {
      "vertex": "B",
      "ray1": "D",
      "ray2": "C",
      "kind": "arc",
      "arcCount": 0,
      "radius": 38.0,
      "label": "66°",
      "labelRadius": 42.0,
      "highlight": false,
      "id": "a_dbc"
    }
  ]
}
```

- **Incorrect:** Calling the $52^\circ$ angle $\angle BAD$ or $\angle BDA$ when $B$ is the vertex.
- **Correct:** Always keep the vertex letter in the middle: write $\angle ABD = 52^\circ$ and $\angle DBC = 66^\circ$.

### Trap 2: Swapping $90^\circ$, $180^\circ$, and $360^\circ$ Angle Sums

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Three angles meeting around point O measuring 130 degrees, 125 degrees, and x, completing a 360 degree revolution.",
  "points": {
    "O": {
      "x": 190.5,
      "y": 119.08,
      "label": "O",
      "labelOffset": {
        "dx": 7.61,
        "dy": -16.31
      },
      "showDot": true
    },
    "A": {
      "x": 281.68,
      "y": 119.08,
      "label": "A",
      "labelOffset": {
        "dx": 18.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "B": {
      "x": 131.89,
      "y": 49.25,
      "label": "B",
      "labelOffset": {
        "dx": -11.57,
        "dy": -13.79
      },
      "showDot": false
    },
    "C": {
      "x": 166.89,
      "y": 207.15,
      "label": "C",
      "labelOffset": {
        "dx": -4.66,
        "dy": 17.39
      },
      "showDot": false
    }
  },
  "segments": [
    {
      "from": "O",
      "to": "A",
      "style": "solid",
      "arrows": "end",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_oa"
    },
    {
      "from": "O",
      "to": "B",
      "style": "solid",
      "arrows": "end",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_ob"
    },
    {
      "from": "O",
      "to": "C",
      "style": "solid",
      "arrows": "end",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_oc"
    }
  ],
  "polygons": [],
  "angles": [
    {
      "vertex": "O",
      "ray1": "A",
      "ray2": "B",
      "kind": "arc",
      "arcCount": 0,
      "radius": 29.17,
      "label": "130°",
      "labelRadius": 47.17,
      "highlight": false,
      "id": "a_aob"
    },
    {
      "vertex": "O",
      "ray1": "B",
      "ray2": "C",
      "kind": "arc",
      "arcCount": 0,
      "radius": 29.17,
      "label": "125°",
      "labelRadius": 29.17,
      "highlight": false,
      "id": "a_boc"
    },
    {
      "vertex": "O",
      "ray1": "C",
      "ray2": "A",
      "kind": "arc",
      "arcCount": 0,
      "radius": 29.18,
      "label": "x",
      "labelRadius": 24.8,
      "highlight": false,
      "id": "a_coa"
    }
  ]
}
```

- **Incorrect:** Writing $x + 130^\circ + 125^\circ = 180^\circ$ for angles meeting all the way around point $O$.
- **Correct:** Check the total turn first: a right corner is $90^\circ$, a straight line is $180^\circ$, and a full point is $360^\circ$, so $x + 130^\circ + 125^\circ = 360^\circ \ (\angle\text{s around a pt})$, giving $x = 105^\circ$.

### Trap 3: Setting Adjacent Angles on a Straight Line Equal

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Straight line KML with ray MN creating unequal adjacent supplementary angles 128 degrees and x.",
  "points": {
    "K": {
      "x": 63.84,
      "y": 179.28,
      "label": "K",
      "labelOffset": {
        "dx": -18.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "M": {
      "x": 210.0,
      "y": 179.28,
      "label": "M",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.0
      },
      "showDot": true
    },
    "L": {
      "x": 356.16,
      "y": 179.28,
      "label": "L",
      "labelOffset": {
        "dx": 18.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "N": {
      "x": 289.99,
      "y": 76.9,
      "label": "N",
      "labelOffset": {
        "dx": 11.08,
        "dy": -14.18
      },
      "showDot": false
    }
  },
  "segments": [
    {
      "from": "K",
      "to": "L",
      "style": "solid",
      "arrows": "both",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_kl"
    },
    {
      "from": "M",
      "to": "N",
      "style": "solid",
      "arrows": "end",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_mn"
    }
  ],
  "polygons": [],
  "angles": [
    {
      "vertex": "M",
      "ray1": "K",
      "ray2": "N",
      "kind": "arc",
      "arcCount": 0,
      "radius": 38.0,
      "label": "128°",
      "labelRadius": 32.3,
      "highlight": false,
      "id": "a_kmn"
    },
    {
      "vertex": "M",
      "ray1": "N",
      "ray2": "L",
      "kind": "arc",
      "arcCount": 0,
      "radius": 38.0,
      "label": "x",
      "labelRadius": 38.0,
      "highlight": false,
      "id": "a_nml"
    }
  ]
}
```

- **Incorrect:** Writing $x = 128^\circ$ for adjacent angles on straight line $KML$, or forgetting the degree symbol and writing $52$ instead of $52^\circ$.
- **Correct:** Unequal adjacent angles on a straight line do not have matching arcs; they add up to $180^\circ$, so $x + 128^\circ = 180^\circ \ (\angle\text{s on a str. line})$, giving $x = 52^\circ$.
