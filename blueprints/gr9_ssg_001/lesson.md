# Triangles and Exterior Angle of a Triangle

Triangles are the building blocks of Euclidean Geometry. In Grade 9 CAPS, you classify every triangle by both its **sides** and its **angles**, then apply four core triangle theorems to calculate missing angles, find equal sides, and solve algebraic equations. Always write the accepted South African CAPS reason in brackets on the **same line** as your equation, and include the degree symbol ($^\circ$) on every angle answer.

## Key Vocabulary (EFAL Key Cards)

- **LHS (Left-Hand Side):** The expression written to the left of the equals sign ($=$) in an equation.
- **RHS (Right-Hand Side):** The expression written to the right of the equals sign ($=$) in an equation.
- **Equilateral Triangle:** A triangle with three equal sides (three matching tick marks) and three $60^\circ$ interior angles.
- **Isosceles Triangle:** A triangle with two equal sides (two matching tick marks) and two equal opposite base angles.
- **Scalene Triangle:** A triangle with three sides of different lengths and three interior angles of different sizes.
- **Acute-Angled Triangle:** A triangle in which all three interior angles are acute (each less than $90^\circ$).
- **Right-Angled Triangle:** A triangle with one $90^\circ$ right angle marked by a small square at the corner.
- **Obtuse-Angled Triangle:** A triangle with one obtuse interior angle (greater than $90^\circ$ and less than $180^\circ$).
- **Interior Angles:** The three angles inside a triangle; they always add up to $180^\circ$.
- **Base Angles:** The two equal angles sitting directly opposite the equal sides of an isosceles triangle.
- **Apex Angle:** The single angle sitting between the two equal sides of an isosceles triangle.
- **Converse Theorem:** Reversing an isosceles rule: equal interior angles mean the sides opposite them are equal.
- **Exterior Angle:** The outside angle formed when one side of a triangle is extended straight out.
- **Interior Opposite Angles:** The two inside angles not touching the exterior angle; their sum equals the exterior angle.

## Core Rules and Step-by-Step Method

### 1. Classifying Triangles by Sides and by Angles
Every triangle has **two** classifications — one by its side lengths and one by its largest interior angle:

| Classification by Sides | Equal Sides | Classification by Angles | Angle Sizes |
| :--- | :--- | :--- | :--- |
| **Equilateral** | All $3$ sides equal | **Acute-angled** | All $3$ angles $< 90^\circ$ |
| **Isosceles** | Exactly $2$ sides equal | **Right-angled** | One angle $= 90^\circ$ |
| **Scalene** | $0$ equal sides (all different) | **Obtuse-angled** | One angle $> 90^\circ$ |

### 2. The Four Grade 9 CAPS Triangle Theorems
Write each exact canonical SA CAPS reason in brackets on the **same line** as your geometric statement:

1. **Interior angles of a triangle add up to $180^\circ$:** `sum of ∠s in △`
2. **Equilateral triangle angles each measure $60^\circ$:** `equilateral △` *(you may also write $3(\text{angle}) = 180^\circ$ with `sum of ∠s in △`)*
3. **Isosceles triangle base angles are equal:** `∠s opp. equal sides` or `base ∠s of isos. △` *(both are accepted as interchangeable equivalents in SA CAPS and Axiom)*.
   - **NB:** Never assume a triangle is isosceles without equal-side ticks!
4. **Converse (equal angles give equal opposite sides):** `sides opp. equal ∠s`
5. **Exterior angle equals the sum of the two opposite interior angles:** `ext. ∠ of △`

### 3. Three-Step Strategy for Triangle Diagrams
1. **Check all markings first:** Spot equal-side ticks, $90^\circ$ right-angle squares, matching arcs on equal angles, or an extended straight side.
2. **Match each equal side to its opposite angle:** Draw a mental arrow straight across the triangle from each ticked side.
3. **Write Step 1 with its same-line reason:** Solve step by step with strictly one equals sign per line, simplifying the $\text{LHS}$ and $\text{RHS}$ neatly, and include $^\circ$ on every angle answer.

## Worked Example 1: Sum of Interior Angles of a Triangle

In $\triangle PQR$, $\angle P$ is $64^\circ$ and $\angle Q$ is $48^\circ$. Find $x = \angle R$ with reason.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Triangle PQR with interior angles 64 degrees at P, 48 degrees at Q, and unknown x at R.",
  "points": {
    "P": {
      "x": 99.81,
      "y": 213.1,
      "label": "P",
      "labelOffset": {
        "dx": -15.26,
        "dy": 9.54
      },
      "showDot": true
    },
    "Q": {
      "x": 319.01,
      "y": 213.1,
      "label": "Q",
      "labelOffset": {
        "dx": 16.44,
        "dy": 7.32
      },
      "showDot": true
    },
    "R": {
      "x": 176.83,
      "y": 55.18,
      "label": "R",
      "labelOffset": {
        "dx": -2.5,
        "dy": -17.82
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
    },
    {
      "from": "R",
      "to": "P",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_rp"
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
      "label": "64°",
      "labelRadius": 42.0,
      "highlight": false,
      "id": "a_p"
    },
    {
      "vertex": "Q",
      "ray1": "P",
      "ray2": "R",
      "kind": "arc",
      "arcCount": 0,
      "radius": 24.0,
      "label": "48°",
      "labelRadius": 54.0,
      "highlight": false,
      "id": "a_q"
    },
    {
      "vertex": "R",
      "ray1": "P",
      "ray2": "Q",
      "kind": "arc",
      "arcCount": 0,
      "radius": 24.0,
      "label": "x",
      "labelRadius": 28.0,
      "highlight": true,
      "id": "a_r"
    }
  ]
}
```

**Solution:**

1. Write the interior angle sum with its same-line reason:
   $$x + 64^\circ + 48^\circ = 180^\circ \quad (\text{sum of }\angle\text{s in }\triangle)$$
2. Add the two known angles on the $\text{LHS}$:
   $$x + 112^\circ = 180^\circ$$
3. Subtract $112^\circ$ from both sides:
   $$x = 68^\circ$$

**Twin Practice Check:** In right-angled $\triangle DEF$, $\angle E$ is $90^\circ$ and $\angle D$ is $38^\circ$. Find $k = \angle F$.
*(Equation: $k + 90^\circ + 38^\circ = 180^\circ \ (\text{sum of }\angle\text{s in }\triangle)$; final answer: $k = 52^\circ$.)*

## Worked Example 2: Finding Base Angles of an Isosceles Triangle

In $\triangle ABC$, side $AB$ equals side $AC$ and apex angle $\angle A$ is $52^\circ$. Find base angle $x = \angle B$ with reasons.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Isosceles triangle ABC with equal sides AB and AC, apex angle 52 degrees at A, and base angle x at B.",
  "points": {
    "A": {
      "x": 210.0,
      "y": 55.27,
      "label": "A",
      "labelOffset": {
        "dx": 0.0,
        "dy": -18.0
      },
      "showDot": true
    },
    "B": {
      "x": 132.97,
      "y": 213.19,
      "label": "B",
      "labelOffset": {
        "dx": -15.27,
        "dy": 9.54
      },
      "showDot": true
    },
    "C": {
      "x": 287.03,
      "y": 213.19,
      "label": "C",
      "labelOffset": {
        "dx": 15.27,
        "dy": 9.54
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
      "id": "s_ab",
      "tickMarkT": 0.5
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
      "id": "s_ac",
      "tickMarkT": 0.5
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
      "id": "s_bc"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "A",
        "B",
        "C"
      ],
      "fill": "rgba(59, 130, 246, 0.08)"
    }
  ],
  "angles": [
    {
      "vertex": "A",
      "ray1": "B",
      "ray2": "C",
      "kind": "arc",
      "arcCount": 0,
      "radius": 24.0,
      "label": "52°",
      "labelRadius": 48.0,
      "highlight": false,
      "id": "a_a"
    },
    {
      "vertex": "B",
      "ray1": "A",
      "ray2": "C",
      "kind": "arc",
      "arcCount": 1,
      "radius": 24.0,
      "label": "x",
      "labelRadius": 34.0,
      "highlight": true,
      "id": "a_b",
      "equalGroup": "base_eq"
    },
    {
      "vertex": "C",
      "ray1": "A",
      "ray2": "B",
      "kind": "arc",
      "arcCount": 1,
      "radius": 24.0,
      "label": "x",
      "labelRadius": 34.0,
      "highlight": false,
      "id": "a_c",
      "equalGroup": "base_eq"
    }
  ]
}
```

**Solution:**

1. Angles opposite the equal ticked sides $AB$ and $AC$ are equal:
   $$\angle C = x \quad (\angle\text{s opp. equal sides})$$
2. Sum all three interior angles of $\triangle ABC$ to $180^\circ$:
   $$x + x + 52^\circ = 180^\circ \quad (\text{sum of }\angle\text{s in }\triangle)$$
3. Collect like terms on the $\text{LHS}$ and subtract $52^\circ$ from both sides:
   $$2x = 128^\circ$$
4. Divide both sides by $2$:
   $$x = 64^\circ$$

*(Note: Using `base ∠s of isos. △` in Step 1 is equally valid.)*

**Twin Practice Check:** In $\triangle KLM$, side $KL$ equals side $KM$ and base angle $\angle L$ is $66^\circ$. Find apex angle $x = \angle K$.
*(First step: $\angle M = 66^\circ \ (\angle\text{s opp. equal sides})$; final answer: $x = 48^\circ$.)*

## Worked Example 3: Missing Interior Angle From an Exterior Angle

In $\triangle PQR$, side $QR$ extends to $S$ with exterior angle $\angle PRS$ of $118^\circ$. If $\angle P$ is $54^\circ$, find $x = \angle Q$ with reason.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Triangle PQR with side QR extended to S, exterior angle PRS equal to 118 degrees, angle P equal to 54 degrees, and unknown x at Q.",
  "points": {
    "P": {
      "x": 169.03,
      "y": 51.04,
      "label": "P",
      "labelOffset": {
        "dx": -0.31,
        "dy": -18.0
      },
      "showDot": true
    },
    "Q": {
      "x": 92.0,
      "y": 208.96,
      "label": "Q",
      "labelOffset": {
        "dx": -15.27,
        "dy": 9.54
      },
      "showDot": true
    },
    "R": {
      "x": 252.99,
      "y": 208.96,
      "label": "R",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.0
      },
      "showDot": true
    },
    "S": {
      "x": 326.96,
      "y": 208.96,
      "label": "S",
      "labelOffset": {
        "dx": 16.31,
        "dy": 7.61
      },
      "showDot": false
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
      "id": "s_pq"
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
      "id": "s_pr"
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
    },
    {
      "from": "R",
      "to": "S",
      "style": "solid",
      "arrows": "end",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_rs"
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
    }
  ],
  "angles": [
    {
      "vertex": "P",
      "ray1": "Q",
      "ray2": "R",
      "kind": "arc",
      "arcCount": 0,
      "radius": 22.0,
      "label": "54°",
      "labelRadius": 52.0,
      "highlight": false,
      "id": "a_p"
    },
    {
      "vertex": "Q",
      "ray1": "P",
      "ray2": "R",
      "kind": "arc",
      "arcCount": 0,
      "radius": 22.0,
      "label": "x",
      "labelRadius": 26.0,
      "highlight": true,
      "id": "a_q"
    },
    {
      "vertex": "R",
      "ray1": "P",
      "ray2": "S",
      "kind": "arc",
      "arcCount": 0,
      "radius": 23.67,
      "label": "118°",
      "labelRadius": 27.67,
      "highlight": false,
      "id": "a_ext"
    }
  ]
}
```

**Solution:**

1. Set the sum of the two opposite interior angles equal to the exterior angle:
   $$x + 54^\circ = 118^\circ \quad (\text{ext. }\angle\text{ of }\triangle)$$
2. Subtract $54^\circ$ from both sides:
   $$x = 118^\circ - 54^\circ$$
3. Simplify to find $x$:
   $$x = 64^\circ$$

**Twin Practice Check:** In $\triangle DEF$, side $EF$ extends to $G$ with $\angle D$ of $46^\circ$ and $\angle E$ of $68^\circ$. Find $k = \angle DFG$.
*(Equation: $k = 46^\circ + 68^\circ \ (\text{ext. }\angle\text{ of }\triangle)$; final answer: $k = 114^\circ$.)*

## Worked Example 4: Algebraic Exterior-Angle Equation

In $\triangle ABC$, side $BC$ extends to $D$ with exterior angle $\angle ACD$ of $3x + 24^\circ$. Opposite interior angles $\angle A$ and $\angle B$ are $x + 32^\circ$ and $x + 28^\circ$. Solve for $x$ with reason.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Triangle ABC with side BC extended to D, interior angles x plus 32 degrees at A and x plus 28 degrees at B, and exterior angle 3x plus 24 degrees at C.",
  "points": {
    "A": {
      "x": 133.05,
      "y": 58.43,
      "label": "A",
      "labelOffset": {
        "dx": -2.51,
        "dy": -17.82
      },
      "showDot": true
    },
    "B": {
      "x": 63.32,
      "y": 201.39,
      "label": "B",
      "labelOffset": {
        "dx": -15.26,
        "dy": 9.54
      },
      "showDot": true
    },
    "C": {
      "x": 261.78,
      "y": 201.39,
      "label": "C",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.0
      },
      "showDot": true
    },
    "D": {
      "x": 355.64,
      "y": 201.39,
      "label": "D",
      "labelOffset": {
        "dx": 16.31,
        "dy": 7.61
      },
      "showDot": false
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
      "id": "s_ab"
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
      "id": "s_ac"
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
      "id": "s_bc"
    },
    {
      "from": "C",
      "to": "D",
      "style": "solid",
      "arrows": "end",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_cd"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "A",
        "B",
        "C"
      ],
      "fill": "rgba(59, 130, 246, 0.08)"
    }
  ],
  "angles": [
    {
      "vertex": "A",
      "ray1": "B",
      "ray2": "C",
      "kind": "arc",
      "arcCount": 0,
      "radius": 22.0,
      "label": "x + 32°",
      "labelRadius": null,
      "highlight": false,
      "id": "a_a",
      "labelAnchor": {
        "x": 142.23,
        "y": 123.79
      },
      "leaderTo": {
        "x": 135.13,
        "y": 73.24
      }
    },
    {
      "vertex": "B",
      "ray1": "A",
      "ray2": "C",
      "kind": "arc",
      "arcCount": 0,
      "radius": 22.0,
      "label": "x + 28°",
      "labelRadius": null,
      "highlight": false,
      "id": "a_b",
      "labelAnchor": {
        "x": 116.77,
        "y": 174.15
      },
      "leaderTo": {
        "x": 76.01,
        "y": 193.46
      }
    },
    {
      "vertex": "C",
      "ray1": "A",
      "ray2": "D",
      "kind": "arc",
      "arcCount": 0,
      "radius": 24.0,
      "label": "3x + 24°",
      "labelRadius": 42.0,
      "highlight": true,
      "id": "a_ext"
    }
  ]
}
```

**Solution:**

1. Set the exterior angle equal to the sum of both opposite interior angles:
   $$3x + 24^\circ = x + 32^\circ + x + 28^\circ \ (\text{ext. }\angle\text{ of }\triangle)$$
2. Collect like terms on the $\text{RHS}$:
   $$3x + 24^\circ = 2x + 60^\circ$$
3. Subtract $2x$ and $24^\circ$ from both sides:
   $$3x - 2x = 60^\circ - 24^\circ$$
4. Simplify to find $x$:
   $$x = 36^\circ$$

**Twin Practice Check:** In equilateral $\triangle KLM$, $\angle K$ is $2x + 20^\circ$. Solve for $x$.
*(Either $2x + 20^\circ = 60^\circ \ (\text{equilateral }\triangle)$ or $3(2x + 20^\circ) = 180^\circ \ (\text{sum of }\angle\text{s in }\triangle)$; final answer: $x = 20^\circ$.)*

## Watch Out: Common Mistakes

### Trap 1: Finding the Adjacent Angle Instead of the Opposite Interior Angle

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Triangle PQR with side QR extended to S showing exterior angle 118 degrees, adjacent interior angle 62 degrees, and opposite interior angles 54 degrees and x.",
  "points": {
    "P": {
      "x": 169.03,
      "y": 51.04,
      "label": "P",
      "labelOffset": {
        "dx": -0.31,
        "dy": -18.0
      },
      "showDot": true
    },
    "Q": {
      "x": 92.0,
      "y": 208.96,
      "label": "Q",
      "labelOffset": {
        "dx": -15.27,
        "dy": 9.54
      },
      "showDot": true
    },
    "R": {
      "x": 252.99,
      "y": 208.96,
      "label": "R",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.0
      },
      "showDot": true
    },
    "S": {
      "x": 326.96,
      "y": 208.96,
      "label": "S",
      "labelOffset": {
        "dx": 16.31,
        "dy": 7.61
      },
      "showDot": false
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
      "id": "s_pq"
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
      "id": "s_pr"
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
    },
    {
      "from": "R",
      "to": "S",
      "style": "solid",
      "arrows": "end",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_rs"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "P",
        "Q",
        "R"
      ],
      "fill": "rgba(239, 68, 68, 0.07)"
    }
  ],
  "angles": [
    {
      "vertex": "P",
      "ray1": "Q",
      "ray2": "R",
      "kind": "arc",
      "arcCount": 0,
      "radius": 22.0,
      "label": "54°",
      "labelRadius": 52.0,
      "highlight": false,
      "id": "a_p"
    },
    {
      "vertex": "Q",
      "ray1": "P",
      "ray2": "R",
      "kind": "arc",
      "arcCount": 0,
      "radius": 22.0,
      "label": "x",
      "labelRadius": 26.0,
      "highlight": true,
      "id": "a_q"
    },
    {
      "vertex": "R",
      "ray1": "P",
      "ray2": "Q",
      "kind": "arc",
      "arcCount": 0,
      "radius": 20.0,
      "label": "62°",
      "labelRadius": 44.0,
      "highlight": false,
      "id": "a_adj"
    },
    {
      "vertex": "R",
      "ray1": "P",
      "ray2": "S",
      "kind": "arc",
      "arcCount": 0,
      "radius": 23.67,
      "label": "118°",
      "labelRadius": 27.67,
      "highlight": false,
      "id": "a_ext"
    }
  ]
}
```

- **Incorrect:** Using $x = 180^\circ - 118^\circ$ ($62^\circ$) when asked for opposite interior angle $\angle Q$.
- **Correct:** Subtract the known opposite interior angle from the exterior angle: $x + 54^\circ = 118^\circ \ (\text{ext. }\angle\text{ of }\triangle)$, giving $x = 64^\circ$.
- **Why this happens:** Reaching for $180^\circ$ automatically without checking whether the unknown sits adjacent to or opposite the exterior angle.

### Trap 2: Forgetting to Divide by $2$ for an Isosceles Base Angle

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Isosceles triangle ABC with apex 52 degrees and two equal base angles x at B and C sharing 128 degrees.",
  "points": {
    "A": {
      "x": 210.0,
      "y": 55.27,
      "label": "A",
      "labelOffset": {
        "dx": 0.0,
        "dy": -18.0
      },
      "showDot": true
    },
    "B": {
      "x": 132.98,
      "y": 213.19,
      "label": "B",
      "labelOffset": {
        "dx": -15.26,
        "dy": 9.54
      },
      "showDot": true
    },
    "C": {
      "x": 287.02,
      "y": 213.19,
      "label": "C",
      "labelOffset": {
        "dx": 15.26,
        "dy": 9.54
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
      "id": "s_ab",
      "tickMarkT": 0.5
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
      "id": "s_ac",
      "tickMarkT": 0.5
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
      "id": "s_bc"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "A",
        "B",
        "C"
      ],
      "fill": "rgba(239, 68, 68, 0.07)"
    }
  ],
  "angles": [
    {
      "vertex": "A",
      "ray1": "B",
      "ray2": "C",
      "kind": "arc",
      "arcCount": 0,
      "radius": 22.0,
      "label": "52°",
      "labelRadius": 52.0,
      "highlight": false,
      "id": "a_a"
    },
    {
      "vertex": "B",
      "ray1": "A",
      "ray2": "C",
      "kind": "arc",
      "arcCount": 1,
      "radius": 22.0,
      "label": "x",
      "labelRadius": 32.0,
      "highlight": true,
      "id": "a_b",
      "equalGroup": "t2_eq"
    },
    {
      "vertex": "C",
      "ray1": "A",
      "ray2": "B",
      "kind": "arc",
      "arcCount": 1,
      "radius": 22.0,
      "label": "x",
      "labelRadius": 32.0,
      "highlight": true,
      "id": "a_c",
      "equalGroup": "t2_eq"
    }
  ]
}
```

- **Incorrect:** Writing $x = 180^\circ - 52^\circ$ to get $128^\circ$ for one base angle.
- **Correct:** Both equal base angles share $128^\circ$, so $2x = 128^\circ$, giving $x = 64^\circ$.
- **Why this happens:** Counting only one base angle instead of both equal base angles.

### Trap 3: Picking the Wrong Base Angles in a Rotated Triangle

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Rotated isosceles triangle KLM with equal sides KL and KM and equal base angles at L and M opposite the ticked sides.",
  "points": {
    "K": {
      "x": 302.62,
      "y": 203.17,
      "label": "K",
      "labelOffset": {
        "dx": 16.31,
        "dy": 7.61
      },
      "showDot": true
    },
    "L": {
      "x": 190.92,
      "y": 54.95,
      "label": "L",
      "labelOffset": {
        "dx": -1.88,
        "dy": -17.9
      },
      "showDot": true
    },
    "M": {
      "x": 117.28,
      "y": 212.88,
      "label": "M",
      "labelOffset": {
        "dx": -14.92,
        "dy": 10.07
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
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_kl",
      "tickMarkT": 0.5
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
      "id": "s_km",
      "tickMarkT": 0.5
    },
    {
      "from": "L",
      "to": "M",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_lm"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "K",
        "L",
        "M"
      ],
      "fill": "rgba(239, 68, 68, 0.07)"
    }
  ],
  "angles": [
    {
      "vertex": "K",
      "ray1": "L",
      "ray2": "M",
      "kind": "arc",
      "arcCount": 0,
      "radius": 22.0,
      "label": "56°",
      "labelRadius": 46.0,
      "highlight": false,
      "id": "a_k"
    },
    {
      "vertex": "L",
      "ray1": "K",
      "ray2": "M",
      "kind": "arc",
      "arcCount": 1,
      "radius": 22.0,
      "label": "62°",
      "labelRadius": 42.0,
      "highlight": true,
      "id": "a_l",
      "equalGroup": "t3_eq"
    },
    {
      "vertex": "M",
      "ray1": "K",
      "ray2": "L",
      "kind": "arc",
      "arcCount": 1,
      "radius": 22.0,
      "label": "62°",
      "labelRadius": 42.0,
      "highlight": true,
      "id": "a_m",
      "equalGroup": "t3_eq"
    }
  ]
}
```

- **Incorrect:** Always choosing the bottom two angles even when the equal tick marks meet at a side vertex like $K$.
- **Correct:** Match each ticked side ($KL$ and $KM$) to the angle directly **opposite** it across the triangle ($\angle M$ and $\angle L$).
- **Why this happens:** Assuming "base" always means "bottom" on a rotated figure.
