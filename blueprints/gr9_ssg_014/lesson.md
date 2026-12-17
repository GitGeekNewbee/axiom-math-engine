# Interior Angles of Polygons

## Why This Matters
Honeycomb cells are regular hexagons ($120^\circ$ per corner), stop signs are regular octagons ($135^\circ$ per corner), and architects design floor tilings using the exact interior angles of polygons. In Grade 9 CAPS Geometry, we unlock every $n$-sided polygon's **interior angle sum** by splitting it into triangles from a single vertex.

---

## Key Vocabulary (EFAL Key Cards)

- **Polygon ($n$-gon)**: A closed flat ($2\text{D}$) shape bounded by $n$ straight sides, where $n \ge 3$.
- **Convex Polygon**: A polygon in which every interior angle is strictly less than $180^\circ$ and all diagonals lie inside the shape.
- **Regular Polygon**: A polygon with **all sides equal** and **all interior angles equal**.
- **Irregular Polygon**: A polygon whose sides and/or interior angles are **not** all equal.
- **Diagonal**: A straight line segment joining two non-adjacent vertices of a polygon.
- **Pentagon / Hexagon / Heptagon**: Polygons with $5$, $6$, and $7$ sides respectively.
- **Octagon / Nonagon**: Polygons with $8$ and $9$ sides respectively.
- **Decagon**: A polygon with **$10$ sides**, which splits into $10 - 2 = 8$ triangles with an interior angle sum of $1\,440^\circ$ (and $144^\circ$ per interior angle when regular).
- **Dodecagon**: A polygon with $12$ sides (interior angle sum $1\,800^\circ$).
- **LHS (Left-Hand Side)** and **RHS (Right-Hand Side)**: The expressions on the left and right sides of an equals sign ($=$) in an equation.

---

## Core Formulae and SA CAPS Reasons

### 1. Triangle Decomposition Formula (Grade 9 CAPS Interior Angles)
Pick **one vertex** of any convex $n$-sided polygon and draw all possible diagonals from that vertex to the other non-adjacent vertices:
- You draw $(n - 3)$ diagonals.
- Those diagonals split the polygon into **$(n - 2)$ triangles**.
- Because the interior angles of each triangle sum to $180^\circ$, the sum $S$ of all interior angles of an $n$-gon is:

$$
\begin{aligned}
S &= (n - 2) \times 180^\circ \\
&\ (\text{sum of int. }\angle\text{s of }n\text{-gon} = (n - 2) \times 180^\circ)
\end{aligned}
$$

### 2. One Interior Angle of a Regular Polygon
In a **regular $n$-gon**, all $n$ interior angles are equal (`regular polygon: equal int. ∠s`), so each interior angle measures:

$$\text{Each interior angle} = \dfrac{(n - 2) \times 180^\circ}{n}$$

### 3. Quick Reference Table of Polygons (SA Space Thousands Separator)

| Sides ($n$) | Polygon Name | Triangles ($n - 2$) | Interior Angle Sum ($S$) | Regular Interior Angle |
| :--- | :--- | :--- | :--- | :--- |
| $3$ | Triangle | $1$ | $180^\circ$ | $60^\circ$ |
| $4$ | Quadrilateral | $2$ | $360^\circ$ | $90^\circ$ |
| $5$ | Pentagon | $3$ | $540^\circ$ | $108^\circ$ |
| $6$ | Hexagon | $4$ | $720^\circ$ | $120^\circ$ |
| $7$ | Heptagon | $5$ | $900^\circ$ | $\approx 128,57^\circ$ |
| $8$ | Octagon | $6$ | $1\,080^\circ$ | $135^\circ$ |
| $9$ | Nonagon | $7$ | $1\,260^\circ$ | $140^\circ$ |
| $10$ | **Decagon** | $8$ | $1\,440^\circ$ | $144^\circ$ |
| $12$ | Dodecagon | $10$ | $1\,800^\circ$ | $150^\circ$ |

*(Remember South African notation: use a **space** as the thousands separator—e.g. $1\,080^\circ$ and $1\,440^\circ$—and always include the degree symbol $^\circ$ on angle answers, but **never** on the side count $n$.)*

---

## Worked Example 1: Sum of Interior Angles of a Hexagon
Calculate the sum $S$ of the interior angles of a hexagon ($n = 6$) by splitting it into triangles from one vertex.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Hexagon ABCDEF split from vertex A by 3 dashed diagonals into 4 triangles.",
  "points": {
    "A": {
      "x": 210.0,
      "y": 51.04,
      "label": "A",
      "labelOffset": {
        "dx": 0.0,
        "dy": -18.0
      },
      "showDot": true
    },
    "B": {
      "x": 278.39,
      "y": 90.52,
      "label": "B",
      "labelOffset": {
        "dx": 15.59,
        "dy": -9.0
      },
      "showDot": true
    },
    "C": {
      "x": 278.39,
      "y": 169.48,
      "label": "C",
      "labelOffset": {
        "dx": 15.59,
        "dy": 9.0
      },
      "showDot": true
    },
    "D": {
      "x": 210.0,
      "y": 208.96,
      "label": "D",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.0
      },
      "showDot": true
    },
    "E": {
      "x": 141.62,
      "y": 169.48,
      "label": "E",
      "labelOffset": {
        "dx": -15.59,
        "dy": 9.0
      },
      "showDot": true
    },
    "F": {
      "x": 141.62,
      "y": 90.52,
      "label": "F",
      "labelOffset": {
        "dx": -15.59,
        "dy": -9.0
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
      "id": "s_0"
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
      "id": "s_1"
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
      "id": "s_2"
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
      "label": null,
      "labelOffset": null,
      "id": "s_3"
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
      "id": "s_4"
    },
    {
      "from": "F",
      "to": "A",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_5"
    },
    {
      "from": "A",
      "to": "C",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "d_2"
    },
    {
      "from": "A",
      "to": "D",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "d_3"
    },
    {
      "from": "A",
      "to": "E",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "d_4"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "A",
        "B",
        "C",
        "D",
        "E",
        "F"
      ],
      "fill": "rgba(16, 185, 129, 0.08)"
    }
  ],
  "angles": []
}
```

**Solution:**
1. Substitute $n = 6$ into the interior angle sum formula with its same-line SA CAPS reason:
   $$
   \begin{aligned}
   S &= (6 - 2) \times 180^\circ \\
   &\ (\text{sum of int. }\angle\text{s of }n\text{-gon} = (n - 2) \times 180^\circ)
   \end{aligned}
   $$
2. Simplify the bracket (a hexagon splits into $4$ triangles):
   $$S = 4 \times 180^\circ$$
3. Multiply and include the degree symbol:
   $$S = 720^\circ$$

---

## Worked Example 2: Finding the Number of Sides $n$ From the Interior Sum
The sum of the interior angles of a convex polygon is $1\,080^\circ$. Find the number of sides $n$ with reason.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Octagon ABCDEFGH split from vertex A into 6 triangles, giving an interior angle sum of 1 080 degrees.",
  "points": {
    "A": {
      "x": 210.0,
      "y": 51.04,
      "label": "A",
      "labelOffset": {
        "dx": 0.0,
        "dy": -18.0
      },
      "showDot": true
    },
    "B": {
      "x": 265.83,
      "y": 74.17,
      "label": "B",
      "labelOffset": {
        "dx": 12.73,
        "dy": -12.73
      },
      "showDot": true
    },
    "C": {
      "x": 288.96,
      "y": 130.0,
      "label": "C",
      "labelOffset": {
        "dx": 18.0,
        "dy": 0.0
      },
      "showDot": true
    },
    "D": {
      "x": 265.83,
      "y": 185.83,
      "label": "D",
      "labelOffset": {
        "dx": 12.73,
        "dy": 12.73
      },
      "showDot": true
    },
    "E": {
      "x": 210.0,
      "y": 208.96,
      "label": "E",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.0
      },
      "showDot": true
    },
    "F": {
      "x": 154.17,
      "y": 185.83,
      "label": "F",
      "labelOffset": {
        "dx": -12.73,
        "dy": 12.73
      },
      "showDot": true
    },
    "G": {
      "x": 131.04,
      "y": 130.0,
      "label": "G",
      "labelOffset": {
        "dx": -18.0,
        "dy": 0.0
      },
      "showDot": true
    },
    "H": {
      "x": 154.17,
      "y": 74.17,
      "label": "H",
      "labelOffset": {
        "dx": -12.73,
        "dy": -12.73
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
      "id": "s_0"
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
      "id": "s_1"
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
      "id": "s_2"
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
      "label": null,
      "labelOffset": null,
      "id": "s_3"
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
      "id": "s_4"
    },
    {
      "from": "F",
      "to": "G",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_5"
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
      "id": "s_6"
    },
    {
      "from": "H",
      "to": "A",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_7"
    },
    {
      "from": "A",
      "to": "C",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "d_2"
    },
    {
      "from": "A",
      "to": "D",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "d_3"
    },
    {
      "from": "A",
      "to": "E",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "d_4"
    },
    {
      "from": "A",
      "to": "F",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "d_5"
    },
    {
      "from": "A",
      "to": "G",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "d_6"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "A",
        "B",
        "C",
        "D",
        "E",
        "F",
        "G",
        "H"
      ],
      "fill": "rgba(16, 185, 129, 0.08)"
    }
  ],
  "angles": []
}
```

**Solution:**
1. Set the interior angle sum formula equal to $1\,080^\circ$:
   $$
   \begin{aligned}
   (n - 2) \times 180^\circ &= 1\,080^\circ \\
   &\ (\text{sum of int. }\angle\text{s of }n\text{-gon} = (n - 2) \times 180^\circ)
   \end{aligned}
   $$
2. Divide both sides by $180^\circ$ to find the number of triangles:
   $$n - 2 = \dfrac{1\,080^\circ}{180^\circ}$$
   $$n - 2 = 6$$
3. Add $2$ to both sides to recover $n$:
   $$n = 8$$
   The polygon is an **octagon** ($8$ sides—no degree symbol on $n$).

---

## Worked Example 3: One Interior Angle of a Regular Pentagon
Calculate the size of one interior angle $x$ of a regular pentagon ($n = 5$) with reason.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Regular pentagon PQRST with five equal sides and one interior angle labelled x at vertex P.",
  "points": {
    "P": {
      "x": 210.0,
      "y": 52.76,
      "label": "P",
      "labelOffset": {
        "dx": 0.0,
        "dy": -18.0
      },
      "showDot": true
    },
    "Q": {
      "x": 293.02,
      "y": 113.08,
      "label": "Q",
      "labelOffset": {
        "dx": 17.12,
        "dy": -5.56
      },
      "showDot": true
    },
    "R": {
      "x": 261.31,
      "y": 210.68,
      "label": "R",
      "labelOffset": {
        "dx": 10.58,
        "dy": 14.56
      },
      "showDot": true
    },
    "S": {
      "x": 158.69,
      "y": 210.68,
      "label": "S",
      "labelOffset": {
        "dx": -10.58,
        "dy": 14.56
      },
      "showDot": true
    },
    "T": {
      "x": 126.98,
      "y": 113.08,
      "label": "T",
      "labelOffset": {
        "dx": -17.12,
        "dy": -5.56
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
      "id": "s_0",
      "tickMarkT": 0.51
    },
    {
      "from": "Q",
      "to": "R",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_1",
      "tickMarkT": 0.5
    },
    {
      "from": "R",
      "to": "S",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_2",
      "tickMarkT": 0.5
    },
    {
      "from": "S",
      "to": "T",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_3",
      "tickMarkT": 0.5
    },
    {
      "from": "T",
      "to": "P",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_4",
      "tickMarkT": 0.49
    }
  ],
  "polygons": [
    {
      "vertices": [
        "P",
        "Q",
        "R",
        "S",
        "T"
      ],
      "fill": "rgba(16, 185, 129, 0.08)"
    }
  ],
  "angles": [
    {
      "vertex": "P",
      "ray1": "T",
      "ray2": "Q",
      "kind": "arc",
      "arcCount": 0,
      "radius": 22.0,
      "label": "x",
      "labelRadius": 22.0,
      "highlight": true,
      "id": "a_p"
    }
  ]
}
```

**Solution:**
1. Find the total sum of all $5$ interior angles:
   $$
   \begin{aligned}
   S &= (5 - 2) \times 180^\circ \\
   &\ (\text{sum of int. }\angle\text{s of }n\text{-gon} = (n - 2) \times 180^\circ)
   \end{aligned}
   $$
   $$S = 540^\circ$$
2. Divide equally among all $5$ equal interior angles:
   $$x = \dfrac{540^\circ}{5} \quad (\text{regular polygon: equal int. }\angle\text{s})$$
   $$x = 108^\circ$$

---

## Worked Example 4: Missing Interior Angle in an Irregular Pentagon
Irregular pentagon $PQRST$ has four interior angles of $110^\circ$, $104^\circ$, $118^\circ$, and $96^\circ$. Calculate the fifth angle $x$ with reason.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Irregular pentagon PQRST with interior angles 110 degrees, 104 degrees, 118 degrees, 96 degrees, and unknown angle x at T.",
  "points": {
    "P": {
      "x": 168.93,
      "y": 210.59,
      "label": "P",
      "labelOffset": {
        "dx": -10.32,
        "dy": 14.75
      },
      "showDot": true
    },
    "Q": {
      "x": 260.91,
      "y": 210.59,
      "label": "Q",
      "labelOffset": {
        "dx": 11.08,
        "dy": 14.18
      },
      "showDot": true
    },
    "R": {
      "x": 284.06,
      "y": 117.77,
      "label": "R",
      "labelOffset": {
        "dx": 17.21,
        "dy": -5.26
      },
      "showDot": true
    },
    "S": {
      "x": 211.76,
      "y": 52.67,
      "label": "S",
      "labelOffset": {
        "dx": 0.0,
        "dy": -18.0
      },
      "showDot": true
    },
    "T": {
      "x": 136.2,
      "y": 120.69,
      "label": "T",
      "labelOffset": {
        "dx": -17.47,
        "dy": -4.35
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
      "id": "s_0"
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
      "id": "s_1"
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
      "id": "s_2"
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
      "id": "s_3"
    },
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
      "id": "s_4"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "P",
        "Q",
        "R",
        "S",
        "T"
      ],
      "fill": "rgba(16, 185, 129, 0.08)"
    }
  ],
  "angles": [
    {
      "vertex": "P",
      "ray1": "T",
      "ray2": "Q",
      "kind": "arc",
      "arcCount": 0,
      "radius": 18.0,
      "label": "110°",
      "labelRadius": 31.0,
      "highlight": false,
      "id": "a_0"
    },
    {
      "vertex": "Q",
      "ray1": "P",
      "ray2": "R",
      "kind": "arc",
      "arcCount": 0,
      "radius": 18.0,
      "label": "104°",
      "labelRadius": 31.0,
      "highlight": false,
      "id": "a_1"
    },
    {
      "vertex": "R",
      "ray1": "Q",
      "ray2": "S",
      "kind": "arc",
      "arcCount": 0,
      "radius": 18.0,
      "label": "118°",
      "labelRadius": 31.0,
      "highlight": false,
      "id": "a_2"
    },
    {
      "vertex": "S",
      "ray1": "R",
      "ray2": "T",
      "kind": "arc",
      "arcCount": 0,
      "radius": 18.0,
      "label": "96°",
      "labelRadius": 31.0,
      "highlight": false,
      "id": "a_3"
    },
    {
      "vertex": "T",
      "ray1": "S",
      "ray2": "P",
      "kind": "arc",
      "arcCount": 0,
      "radius": 18.0,
      "label": "x",
      "labelRadius": 21.0,
      "highlight": true,
      "id": "a_4"
    }
  ]
}
```

**Solution:**
1. Add the four known interior angles:
   $$110^\circ + 104^\circ + 118^\circ + 96^\circ = 428^\circ$$
2. Set the total sum equal to $540^\circ$ with the SA CAPS reason:
   $$x + 428^\circ = 540^\circ \quad (\text{sum of int. }\angle\text{s of pentagon} = 540^\circ)$$
3. Subtract $428^\circ$ from both sides:
   $$x = 540^\circ - 428^\circ$$
   $$x = 112^\circ$$

---

## Watch Out: Common Mistakes

### Trap 1: Forgetting the "$- 2$" (or Forgetting to Add "$2$" Back When Finding $n$)
A **decagon** ($n = 10$) splits into **$8$ triangles**, not $10$ triangles!

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Decagon with 10 sides decomposed from vertex A by 7 dashed diagonals into 8 triangles.",
  "points": {
    "A": {
      "x": 210.0,
      "y": 66.07,
      "label": "A",
      "labelOffset": {
        "dx": 0.0,
        "dy": -18.0
      },
      "showDot": true
    },
    "B": {
      "x": 256.41,
      "y": 81.15,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": true
    },
    "C": {
      "x": 285.09,
      "y": 120.62,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": true
    },
    "D": {
      "x": 285.09,
      "y": 169.43,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": true
    },
    "E": {
      "x": 256.41,
      "y": 208.9,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": true
    },
    "F": {
      "x": 210.0,
      "y": 223.99,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": true
    },
    "G": {
      "x": 163.59,
      "y": 208.9,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": true
    },
    "H": {
      "x": 134.91,
      "y": 169.43,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": true
    },
    "J": {
      "x": 134.91,
      "y": 120.62,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
      },
      "showDot": true
    },
    "K": {
      "x": 163.59,
      "y": 81.15,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": -16.0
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
      "id": "s_0"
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
      "id": "s_1"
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
      "id": "s_2"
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
      "label": null,
      "labelOffset": null,
      "id": "s_3"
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
      "id": "s_4"
    },
    {
      "from": "F",
      "to": "G",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_5"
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
      "id": "s_6"
    },
    {
      "from": "H",
      "to": "J",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_7"
    },
    {
      "from": "J",
      "to": "K",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_8"
    },
    {
      "from": "K",
      "to": "A",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_9"
    },
    {
      "from": "A",
      "to": "C",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "d_2"
    },
    {
      "from": "A",
      "to": "D",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "d_3"
    },
    {
      "from": "A",
      "to": "E",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "d_4"
    },
    {
      "from": "A",
      "to": "F",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "d_5"
    },
    {
      "from": "A",
      "to": "G",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "d_6"
    },
    {
      "from": "A",
      "to": "H",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "d_7"
    },
    {
      "from": "A",
      "to": "J",
      "style": "dashed",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "d_8"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "A",
        "B",
        "C",
        "D",
        "E",
        "F",
        "G",
        "H",
        "J",
        "K"
      ],
      "fill": "rgba(16, 185, 129, 0.08)"
    }
  ],
  "angles": []
}
```

- **Wrong**: Multiplying $10 \times 180^\circ = 1\,800^\circ$ for a decagon, or stopping at $n - 2 = 8$ when solving $(n - 2) \times 180^\circ = 1\,440^\circ$.
- **Correct**: Subtract $2$ first for the angle sum: $(10 - 2) \times 180^\circ = 8 \times 180^\circ = 1\,440^\circ$. When finding $n$ from $1\,440^\circ$, divide by $180^\circ$ to get $n - 2 = 8$, then **add $2$** to get $n = 10$.

### Trap 2: Giving the Total Sum Instead of One Interior Angle of a Regular Polygon
When asked for **one** interior angle of a regular hexagon, finding $720^\circ$ is only Step 1!

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Regular hexagon ABCDEF with six equal sides and one interior angle labelled x at A.",
  "points": {
    "A": {
      "x": 210.0,
      "y": 51.04,
      "label": "A",
      "labelOffset": {
        "dx": 0.0,
        "dy": -18.0
      },
      "showDot": true
    },
    "B": {
      "x": 278.39,
      "y": 90.52,
      "label": "B",
      "labelOffset": {
        "dx": 15.59,
        "dy": -9.0
      },
      "showDot": true
    },
    "C": {
      "x": 278.39,
      "y": 169.48,
      "label": "C",
      "labelOffset": {
        "dx": 15.59,
        "dy": 9.0
      },
      "showDot": true
    },
    "D": {
      "x": 210.0,
      "y": 208.96,
      "label": "D",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.0
      },
      "showDot": true
    },
    "E": {
      "x": 141.62,
      "y": 169.48,
      "label": "E",
      "labelOffset": {
        "dx": -15.59,
        "dy": 9.0
      },
      "showDot": true
    },
    "F": {
      "x": 141.62,
      "y": 90.52,
      "label": "F",
      "labelOffset": {
        "dx": -15.59,
        "dy": -9.0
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
      "id": "s_0",
      "tickMarkT": 0.54
    },
    {
      "from": "B",
      "to": "C",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_1",
      "tickMarkT": 0.5
    },
    {
      "from": "C",
      "to": "D",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_2",
      "tickMarkT": 0.5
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
      "id": "s_3",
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
      "id": "s_4",
      "tickMarkT": 0.5
    },
    {
      "from": "F",
      "to": "A",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_5",
      "tickMarkT": 0.46
    }
  ],
  "polygons": [
    {
      "vertices": [
        "A",
        "B",
        "C",
        "D",
        "E",
        "F"
      ],
      "fill": "rgba(16, 185, 129, 0.08)"
    }
  ],
  "angles": [
    {
      "vertex": "A",
      "ray1": "F",
      "ray2": "B",
      "kind": "arc",
      "arcCount": 0,
      "radius": 22.0,
      "label": "x",
      "labelRadius": 18.7,
      "highlight": true,
      "id": "a_a"
    }
  ]
}
```

- **Wrong**: Writing $x = (6 - 2) \times 180^\circ = 720^\circ$ as the final answer for one angle.
- **Correct**: Divide the total sum by the number of sides $n = 6$: $x = \dfrac{720^\circ}{6} = 120^\circ$ `(regular polygon: equal int. ∠s)`.

### Trap 3: Using the Wrong Polygon Sum or Leaving Out Like Terms in an Irregular Quadrilateral
Always count the sides carefully before choosing $360^\circ$ (quadrilateral) vs $540^\circ$ (pentagon), and collect **all** $x$-terms and constant terms accurately.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Irregular quadrilateral ABCD with interior angles 2x + 12 degrees, x + 18 degrees, 104 degrees, and 82 degrees.",
  "points": {
    "A": {
      "x": 144.8,
      "y": 209.63,
      "label": "A",
      "labelOffset": {
        "dx": -10.58,
        "dy": 14.56
      },
      "showDot": true
    },
    "B": {
      "x": 318.46,
      "y": 209.63,
      "label": "B",
      "labelOffset": {
        "dx": 15.1,
        "dy": 9.8
      },
      "showDot": true
    },
    "C": {
      "x": 248.14,
      "y": 51.7,
      "label": "C",
      "labelOffset": {
        "dx": 8.45,
        "dy": -15.89
      },
      "showDot": true
    },
    "D": {
      "x": 101.87,
      "y": 77.49,
      "label": "D",
      "labelOffset": {
        "dx": -15.43,
        "dy": -9.27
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
      "id": "s_0"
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
      "id": "s_1"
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
      "id": "s_2"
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
      "id": "s_3"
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
      "fill": "rgba(16, 185, 129, 0.08)"
    }
  ],
  "angles": [
    {
      "vertex": "A",
      "ray1": "D",
      "ray2": "B",
      "kind": "arc",
      "arcCount": 0,
      "radius": 20.0,
      "label": "2x + 12°",
      "labelRadius": 50.0,
      "highlight": true,
      "id": "a_0"
    },
    {
      "vertex": "B",
      "ray1": "A",
      "ray2": "C",
      "kind": "arc",
      "arcCount": 0,
      "radius": 20.0,
      "label": "x + 18°",
      "labelRadius": null,
      "highlight": true,
      "id": "a_1",
      "labelAnchor": {
        "x": 267.25,
        "y": 182.39
      },
      "leaderTo": {
        "x": 307.04,
        "y": 202.22
      }
    },
    {
      "vertex": "C",
      "ray1": "B",
      "ray2": "D",
      "kind": "arc",
      "arcCount": 0,
      "radius": 20.0,
      "label": "104°",
      "labelRadius": 33.0,
      "highlight": false,
      "id": "a_2"
    },
    {
      "vertex": "D",
      "ray1": "C",
      "ray2": "A",
      "kind": "arc",
      "arcCount": 0,
      "radius": 20.0,
      "label": "82°",
      "labelRadius": 33.0,
      "highlight": false,
      "id": "a_3"
    }
  ]
}
```

- **Wrong**: Setting the four angles of quadrilateral $ABCD$ equal to $180^\circ$ or $540^\circ$, or writing $2x + x = 2x$.
- **Correct**: Collect $2x + x = 3x$ and $12^\circ + 18^\circ + 104^\circ + 82^\circ = 216^\circ$, then solve $3x + 216^\circ = 360^\circ$ `(sum of int. ∠s of quad = 360°)`, giving $3x = 144^\circ$ and $x = 48^\circ$.

---

## Quick Check Summary
- Interior angle sum of any $n$-gon $\longrightarrow$ $S = (n - 2) \times 180^\circ$ `(sum of int. ∠s of n-gon = (n - 2) × 180°)`.
- Finding $n$ from sum $S$ $\longrightarrow$ divide by $180^\circ$, then **add $2$** (no $^\circ$ symbol on $n$).
- One interior angle of a regular $n$-gon $\longrightarrow$ $\dfrac{(n - 2) \times 180^\circ}{n}$ `(regular polygon: equal int. ∠s)`.
- Irregular quadrilateral sum $\longrightarrow$ $360^\circ$; irregular pentagon sum $\longrightarrow$ $540^\circ$.
- Always format large angle sums with a space thousands separator ($1\,080^\circ$, $1\,440^\circ$) and include $^\circ$ on every angle answer.
