# Proving Straight Lines and Parallel Lines (Converse Rules)

In the previous lessons, you **used** straight lines and parallel lines to find unknown angles. Now you work in reverse (**converse**): you **use given angles to prove** whether three points lie on a straight line or whether two lines are parallel. **NB:** In a converse proof, diagrams must **never** show parallel arrows on lines that you are still trying to prove parallel!

## Key Vocabulary (EFAL Key Cards)

- **Converse Rule:** A reverse geometric test that uses known angle sizes to prove a line property (straightness or parallelism).
- **Collinear Points:** Three or more points that lie on the exact same straight line.
- **Prove Straight Line (`adj. ∠s supp.`):** If two adjacent angles on a common arm add up to $180^\circ$, their outer arms form a straight line.
- **Prove Parallel via Corresponding Angles (`corr. ∠s =`):** If corresponding angles (**F**-shape) are equal, then the two lines are parallel.
- **Prove Parallel via Alternate Angles (`alt. ∠s =`):** If alternate angles (**Z**-shape or **N**-shape) are equal, then the two lines are parallel.
- **Prove Parallel via Co-Interior Angles (`co-int. ∠s supp.`):** If co-interior angles (**U**-shape) add up to $180^\circ$, then the two lines are parallel.
- **Non-Example (Counterexample):** A diagram where the required sum is not $180^\circ$ or the required angles are not equal, proving that the line is **not** straight or the lines are **not** parallel.

## Core Rules and Step-by-Step Method

### 1. Proving Three Points Form a Straight Line
Add the adjacent angles along the supposed line (for example, $KML$ at vertex $M$):
- If $\angle KMN + \angle NML = 180^\circ$, conclude **$KML$ is a straight line** with CAPS reason `adj. ∠s supp.`.
- If $\angle KMN + \angle NML \ne 180^\circ$, conclude **$KML$ is not a straight line**.

### 2. Proving Two Lines Are Parallel ($AB \parallel CD$)
Notice that converse reasons **never** write `; AB // CD` inside the brackets because $AB \parallel CD$ is the conclusion you are proving! Show any **one** of these three tests:

1. **Corresponding angles equal:** Conclude $AB \parallel CD$ (`corr. ∠s =`)
2. **Alternate angles equal:** Conclude $AB \parallel CD$ (`alt. ∠s =`)
3. **Co-interior angles sum to $180^\circ$:** Conclude $AB \parallel CD$ (`co-int. ∠s supp.`)

If the test fails (for example, co-interior angles add up to $174^\circ \ne 180^\circ$, or alternate angles are $64^\circ \ne 72^\circ$), conclude **$AB$ is not parallel to $CD$**.

### 3. Two-Step and Algebraic Converse Method
1. **Never assume parallelism first:** Check that no parallel arrows are marked on the lines being tested.
2. **Calculate any missing angle first:** Use straight-line rules (`∠s on a str. line`, `vert. opp. ∠s`) or solve for $x$ to find the actual degree sizes of the test pair.
3. **Compare and state the exact converse reason:** Verify equality or a $180^\circ$ sum, then write the conclusion with its SA CAPS converse reason on the same line.

## Worked Example 1: Proving a Straight Line (and a Non-Example)

Rays $MK$, $MN$, and $ML$ meet at point $M$. Given $\angle KMN = 102^\circ$ and $\angle NML = 78^\circ$, prove whether $KML$ is a straight line.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Rays MK, MN, and ML meeting at M with adjacent angles 102 degrees and 78 degrees summing to 180 degrees.",
  "points": {
    "K": {
      "x": 64.69,
      "y": 194.4,
      "label": "K",
      "labelOffset": {
        "dx": -18.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "M": {
      "x": 210.85,
      "y": 194.4,
      "label": "M",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.0
      },
      "showDot": true
    },
    "L": {
      "x": 357.01,
      "y": 194.4,
      "label": "L",
      "labelOffset": {
        "dx": 16.31,
        "dy": 7.61
      },
      "showDot": false
    },
    "N": {
      "x": 238.32,
      "y": 65.21,
      "label": "N",
      "labelOffset": {
        "dx": 3.74,
        "dy": -17.61
      },
      "showDot": false
    }
  },
  "segments": [
    {
      "from": "M",
      "to": "K",
      "style": "solid",
      "arrows": "end",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_mk"
    },
    {
      "from": "M",
      "to": "L",
      "style": "solid",
      "arrows": "end",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_ml"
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
      "label": "102°",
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
      "label": "78°",
      "labelRadius": 32.3,
      "highlight": false,
      "id": "a_nml"
    }
  ]
}
```

**Solution:**

1. Add the adjacent angles at point $M$:
   $$\angle KMN + \angle NML = 102^\circ + 78^\circ$$
2. Simplify the sum:
   $$\angle KMN + \angle NML = 180^\circ$$
3. State the conclusion with its SA CAPS converse reason on the same line:
   $$\therefore \ KML \text{ is a straight line} \quad (\text{adj. }\angle\text{s supp.})$$

**Non-Example Check:** If $\angle KMN = 102^\circ$ and $\angle NML = 74^\circ$, then $102^\circ + 74^\circ = 176^\circ \ne 180^\circ$, so $KML$ is **not** a straight line.

## Worked Example 2: Proving Lines Parallel Using Co-Interior Angles

Lines $AB$ and $CD$ are cut by transversal $EF$ at $P$ and $Q$ (notice there are no parallel arrows). Given $\angle BPQ = 118^\circ$ and $\angle PQD = 62^\circ$, prove whether $AB \parallel CD$.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Two lines AB and CD without parallel arrows cut by transversal EF with co-interior angles 118 degrees and 62 degrees.",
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
      "ray1": "B",
      "ray2": "Q",
      "kind": "arc",
      "arcCount": 0,
      "radius": 30.0,
      "label": "118°",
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
      "label": "62°",
      "labelRadius": 43.0,
      "highlight": false,
      "id": "a_pqd"
    }
  ]
}
```

**Solution:**

1. Identify $\angle BPQ$ and $\angle PQD$ as a co-interior (**U**-shape) pair and add them:
   $$\angle BPQ + \angle PQD = 118^\circ + 62^\circ$$
2. Simplify the sum:
   $$\angle BPQ + \angle PQD = 180^\circ$$
3. State the parallel conclusion with its SA CAPS converse reason:
   $$\therefore \ AB \parallel CD \quad (\text{co-int. }\angle\text{s supp.})$$

**Non-Example Check:** If $\angle BPQ = 118^\circ$ and $\angle PQD = 58^\circ$, then $118^\circ + 58^\circ = 176^\circ \ne 180^\circ$, so $AB$ is **not** parallel to $CD$.

## Worked Example 3: Two-Step Converse Proof (Straight Line Then Alternate Angles)

Lines $AB$ and $CD$ are cut by transversal $EF$ at $P$ and $Q$. Given $\angle EPB = 112^\circ$ and $\angle PQC = 68^\circ$, calculate $x = \angle BPQ$ and prove whether $AB \parallel CD$.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Lines AB and CD without parallel arrows cut by transversal EF with angle EPB equal to 112 degrees, adjacent angle x, and alternate angle PQC equal to 68 degrees.",
  "points": {
    "A": {
      "x": 82.83,
      "y": 88.19,
      "label": "A",
      "labelOffset": {
        "dx": -16.31,
        "dy": -7.61
      },
      "showDot": false
    },
    "B": {
      "x": 337.17,
      "y": 88.19,
      "label": "B",
      "labelOffset": {
        "dx": 16.31,
        "dy": -7.61
      },
      "showDot": false
    },
    "C": {
      "x": 82.83,
      "y": 171.81,
      "label": "C",
      "labelOffset": {
        "dx": -16.31,
        "dy": 7.61
      },
      "showDot": false
    },
    "D": {
      "x": 337.17,
      "y": 171.81,
      "label": "D",
      "labelOffset": {
        "dx": 16.31,
        "dy": 7.61
      },
      "showDot": false
    },
    "E": {
      "x": 190.64,
      "y": 51.04,
      "label": "E",
      "labelOffset": {
        "dx": -6.74,
        "dy": -16.69
      },
      "showDot": false
    },
    "F": {
      "x": 254.44,
      "y": 208.96,
      "label": "F",
      "labelOffset": {
        "dx": 6.74,
        "dy": 16.69
      },
      "showDot": false
    },
    "P": {
      "x": 205.64,
      "y": 88.19,
      "label": "P",
      "labelOffset": {
        "dx": -10.07,
        "dy": 14.92
      },
      "showDot": true
    },
    "Q": {
      "x": 239.43,
      "y": 171.81,
      "label": "Q",
      "labelOffset": {
        "dx": -10.07,
        "dy": 14.92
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
      "label": "112°",
      "labelRadius": 32.0,
      "highlight": false,
      "id": "a_epb"
    },
    {
      "vertex": "P",
      "ray1": "B",
      "ray2": "Q",
      "kind": "arc",
      "arcCount": 0,
      "radius": 28.0,
      "label": "x",
      "labelRadius": 23.8,
      "highlight": false,
      "id": "a_bpq"
    },
    {
      "vertex": "Q",
      "ray1": "P",
      "ray2": "C",
      "kind": "arc",
      "arcCount": 0,
      "radius": 28.86,
      "label": "68°",
      "labelRadius": 36.86,
      "highlight": false,
      "id": "a_pqc"
    }
  ]
}
```

**Solution:**

1. Find $x = \angle BPQ$ using straight line $EPQF$:
   $$x + 112^\circ = 180^\circ \quad (\angle\text{s on a str. line})$$
2. Subtract $112^\circ$ from both sides:
   $$x = 68^\circ$$
3. Compare alternate angles $\angle BPQ$ and $\angle PQC$: both equal $68^\circ$.
4. Conclude parallelism using the converse reason on the same line:
   $$\therefore \ AB \parallel CD \quad (\text{alt. }\angle\text{s} =)$$

*Alternative Valid Path:* Find $\angle PQD = 112^\circ \ (\angle\text{s on a str. line})$ first, then compare corresponding angles $\angle EPB = \angle PQD = 112^\circ$ to conclude $AB \parallel CD \ (\text{corr. }\angle\text{s} =)$.

## Worked Example 4: Algebraic Converse Proof

Lines $AB$ and $CD$ are cut by transversal $EF$ with corresponding angles $\angle EPB = 2x + 15^\circ$ and $\angle PQD = x + 45^\circ$. Find the value of $x$ that makes $AB \parallel CD$, and state the converse reason.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Lines AB and CD without parallel arrows cut by transversal EF with corresponding angles 2x plus 15 degrees and x plus 45 degrees.",
  "points": {
    "A": {
      "x": 85.28,
      "y": 89.0,
      "label": "A",
      "labelOffset": {
        "dx": -16.31,
        "dy": -7.61
      },
      "showDot": false
    },
    "B": {
      "x": 334.72,
      "y": 89.0,
      "label": "B",
      "labelOffset": {
        "dx": 16.31,
        "dy": -7.61
      },
      "showDot": false
    },
    "C": {
      "x": 85.28,
      "y": 171.0,
      "label": "C",
      "labelOffset": {
        "dx": -16.31,
        "dy": 7.61
      },
      "showDot": false
    },
    "D": {
      "x": 334.72,
      "y": 171.0,
      "label": "D",
      "labelOffset": {
        "dx": 16.31,
        "dy": 7.61
      },
      "showDot": false
    },
    "E": {
      "x": 215.9,
      "y": 51.04,
      "label": "E",
      "labelOffset": {
        "dx": 4.66,
        "dy": -17.39
      },
      "showDot": false
    },
    "F": {
      "x": 173.58,
      "y": 208.96,
      "label": "F",
      "labelOffset": {
        "dx": -4.66,
        "dy": 17.39
      },
      "showDot": false
    },
    "P": {
      "x": 205.73,
      "y": 89.0,
      "label": "P",
      "labelOffset": {
        "dx": -10.96,
        "dy": -14.28
      },
      "showDot": true
    },
    "Q": {
      "x": 183.76,
      "y": 171.0,
      "label": "Q",
      "labelOffset": {
        "dx": 10.96,
        "dy": 14.28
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
      "label": "2x + 15°",
      "labelRadius": null,
      "highlight": false,
      "id": "a_epb",
      "labelAnchor": {
        "x": 254.65,
        "y": 57.84
      },
      "leaderTo": {
        "x": 213.28,
        "y": 83.2
      }
    },
    {
      "vertex": "Q",
      "ray1": "P",
      "ray2": "D",
      "kind": "arc",
      "arcCount": 0,
      "radius": 27.17,
      "label": "x + 45°",
      "labelRadius": null,
      "highlight": false,
      "id": "a_pqd",
      "labelAnchor": {
        "x": 229.45,
        "y": 141.89
      },
      "leaderTo": {
        "x": 198.42,
        "y": 159.75
      }
    }
  ]
}
```

**Solution:**

1. For $AB \parallel CD$, the corresponding (**F**-shape) angles must be equal:
   $$2x + 15^\circ = x + 45^\circ \quad (\text{corr. }\angle\text{s} =)$$
2. Subtract $x$ from both sides:
   $$x + 15^\circ = 45^\circ$$
3. Subtract $15^\circ$ from both sides:
   $$x = 30^\circ$$
4. Check by substituting $x = 30^\circ$: both corresponding angles equal $75^\circ$, so $AB \parallel CD \ (\text{corr. }\angle\text{s} =)$.

**Twin Practice Check:** Co-interior angles between $PQ$ and $RS$ measure $3k + 10^\circ$ and $2k + 20^\circ$. Find $k$ so that $PQ \parallel RS$.
*(Equation: $5k + 30^\circ = 180^\circ \ (\text{co-int. }\angle\text{s supp.})$; final answer: $k = 30^\circ$.)*

## Watch Out: Common Mistakes

### Trap 1: Drawing or Assuming Parallel Arrows Before Proving

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Unproved lines AB and CD without parallel arrows cut by transversal EF with unequal alternate angles 64 degrees and 72 degrees.",
  "points": {
    "A": {
      "x": 63.39,
      "y": 89.19,
      "label": "A",
      "labelOffset": {
        "dx": -16.31,
        "dy": -7.61
      },
      "showDot": false
    },
    "B": {
      "x": 322.47,
      "y": 89.19,
      "label": "B",
      "labelOffset": {
        "dx": 16.31,
        "dy": -7.61
      },
      "showDot": false
    },
    "C": {
      "x": 100.9,
      "y": 188.72,
      "label": "C",
      "labelOffset": {
        "dx": -15.1,
        "dy": 9.8
      },
      "showDot": false
    },
    "D": {
      "x": 355.71,
      "y": 152.91,
      "label": "D",
      "labelOffset": {
        "dx": 17.21,
        "dy": 5.26
      },
      "showDot": false
    },
    "E": {
      "x": 171.38,
      "y": 54.09,
      "label": "E",
      "labelOffset": {
        "dx": -7.89,
        "dy": -16.18
      },
      "showDot": false
    },
    "F": {
      "x": 245.42,
      "y": 205.91,
      "label": "F",
      "labelOffset": {
        "dx": 7.89,
        "dy": 16.18
      },
      "showDot": false
    },
    "P": {
      "x": 188.5,
      "y": 89.19,
      "label": "P",
      "labelOffset": {
        "dx": 9.54,
        "dy": -15.26
      },
      "showDot": false
    },
    "Q": {
      "x": 228.31,
      "y": 170.81,
      "label": "Q",
      "labelOffset": {
        "dx": -8.45,
        "dy": 15.89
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
      "ray1": "B",
      "ray2": "Q",
      "kind": "arc",
      "arcCount": 0,
      "radius": 29.06,
      "label": "64°",
      "labelRadius": 42.06,
      "highlight": false,
      "id": "a_bpq"
    },
    {
      "vertex": "Q",
      "ray1": "P",
      "ray2": "C",
      "kind": "arc",
      "arcCount": 0,
      "radius": 29.06,
      "label": "72°",
      "labelRadius": 37.06,
      "highlight": false,
      "id": "a_pqc"
    }
  ]
}
```

- **Incorrect:** Assuming $AB \parallel CD$ from the sketch before testing the angle measurements.
- **Correct:** Never draw or assume parallel arrows on unproved lines. Here the alternate angles are $64^\circ$ and $72^\circ$ ($64^\circ \ne 72^\circ$), so $AB$ is **not** parallel to $CD$.

### Trap 2: Using a Forward Reason Instead of a Converse Reason

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Lines AB and CD without parallel arrows cut by transversal EF showing equal alternate angles of 58 degrees used to prove AB parallel to CD.",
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
      "x": 183.34,
      "y": 51.04,
      "label": "E",
      "labelOffset": {
        "dx": -9.54,
        "dy": -15.26
      },
      "showDot": false
    },
    "F": {
      "x": 282.02,
      "y": 208.96,
      "label": "F",
      "labelOffset": {
        "dx": 9.54,
        "dy": 15.26
      },
      "showDot": false
    },
    "P": {
      "x": 205.46,
      "y": 86.44,
      "label": "P",
      "labelOffset": {
        "dx": 8.73,
        "dy": -15.74
      },
      "showDot": true
    },
    "Q": {
      "x": 259.9,
      "y": 173.56,
      "label": "Q",
      "labelOffset": {
        "dx": -8.73,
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
      "ray1": "B",
      "ray2": "Q",
      "kind": "arc",
      "arcCount": 1,
      "radius": 30.0,
      "label": "58°",
      "labelRadius": 46.0,
      "highlight": false,
      "id": "a_bpq",
      "equalGroup": "alt_eq"
    },
    {
      "vertex": "Q",
      "ray1": "P",
      "ray2": "C",
      "kind": "arc",
      "arcCount": 1,
      "radius": 30.0,
      "label": "58°",
      "labelRadius": 46.0,
      "highlight": false,
      "id": "a_pqc",
      "equalGroup": "alt_eq"
    }
  ]
}
```

- **Incorrect:** Writing $AB \parallel CD \ (\text{alt. }\angle\text{s; }AB \parallel CD)$ — that assumes $AB \parallel CD$ inside the reason you are using to prove it!
- **Correct:** Use the converse reason without `; AB // CD`: write $AB \parallel CD \ (\text{alt. }\angle\text{s} =)$.

### Trap 3: Claiming a Straight Line or Parallel Lines When the Sum Is Not $180^\circ$

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Bent line PQR with ray QS forming adjacent angles 104 degrees and 68 degrees whose sum is 172 degrees, not 180 degrees.",
  "points": {
    "P": {
      "x": 64.29,
      "y": 170.83,
      "label": "P",
      "labelOffset": {
        "dx": -17.21,
        "dy": 5.26
      },
      "showDot": false
    },
    "Q": {
      "x": 209.74,
      "y": 191.27,
      "label": "Q",
      "labelOffset": {
        "dx": -1.26,
        "dy": 17.96
      },
      "showDot": true
    },
    "R": {
      "x": 356.61,
      "y": 191.27,
      "label": "R",
      "labelOffset": {
        "dx": 16.31,
        "dy": 7.61
      },
      "showDot": false
    },
    "S": {
      "x": 259.75,
      "y": 67.46,
      "label": "S",
      "labelOffset": {
        "dx": 6.74,
        "dy": -16.69
      },
      "showDot": false
    }
  },
  "segments": [
    {
      "from": "Q",
      "to": "P",
      "style": "solid",
      "arrows": "end",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_qp"
    },
    {
      "from": "Q",
      "to": "R",
      "style": "solid",
      "arrows": "end",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_qr"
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
      "label": "104°",
      "labelRadius": 32.3,
      "highlight": false,
      "id": "a_pqs"
    },
    {
      "vertex": "Q",
      "ray1": "S",
      "ray2": "R",
      "kind": "arc",
      "arcCount": 0,
      "radius": 38.0,
      "label": "68°",
      "labelRadius": 38.0,
      "highlight": false,
      "id": "a_sqr"
    }
  ]
}
```

- **Incorrect:** Writing $PQR$ is a straight line because $104^\circ$ and $68^\circ$ look close to a straight line.
- **Correct:** Always add the angles first: $104^\circ + 68^\circ = 172^\circ \ne 180^\circ$, so $PQR$ is **not** a straight line.
