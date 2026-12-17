# Theorem of Pythagoras and Its Converse

## Why This Matters
Whenever a builder checks that the corner of a brick wall is truly square ($90^\circ$), or a surveyor calculates the straight-line distance across a field, they rely on the **Theorem of Pythagoras**. In Grade 9 Euclidean Geometry, Pythagoras connects the side lengths of every right-angled triangle and lets us prove—using its **converse**—whether a triangle with three known sides actually contains a right angle.

---

## Key Vocabulary (EFAL Key Cards)

- **Right-Angled Triangle**: A triangle containing one interior angle equal to $90^\circ$, marked on a diagram with a small square corner symbol.
- **Hypotenuse ($c$)**: The **longest side** of a right-angled triangle. It always sits directly opposite the $90^\circ$ right angle.
- **Shorter Sides (Legs, $a$ and $b$)**: The two sides that meet to form the $90^\circ$ right angle.
- **Pythagorean Triple**: A set of three positive whole numbers $(a; b; c)$ satisfying $a^2 + b^2 = c^2$, such as $(3; 4; 5)$, $(5; 12; 13)$, $(8; 15; 17)$, and $(7; 24; 25)$.
- **Surd**: An exact irrational square root such as $\sqrt{41}$ or $\sqrt{74}$ that cannot be written as an exact whole number or terminating decimal.
- **Converse**: The reverse statement of a theorem. While Pythagoras starts with a $90^\circ$ angle to relate the side lengths, the **converse of Pythagoras** starts with three side lengths and tests whether the triangle is right-angled.
- **LHS (Left-Hand Side)**: The expression written to the left of an equals sign ($=$). In a converse proof, we set $\text{LHS} = c^2$ using the longest side.
- **RHS (Right-Hand Side)**: The expression written to the right of an equals sign ($=$). In a converse proof, we set $\text{RHS} = a^2 + b^2$ using the two shorter sides.

---

## Core Concepts and SA CAPS Reasons

### 1. Identifying the Hypotenuse
Before writing any equation, **find the $90^\circ$ square marker** and point straight across the triangle to the side opposite it. That side is always the hypotenuse ($c$), no matter how the triangle is rotated on the page.

### 2. The Theorem of Pythagoras
In any right-angled triangle with hypotenuse $c$ and shorter sides $a$ and $b$:

$$c^2 = a^2 + b^2 \quad (\text{Pythagoras})$$

- **Finding the hypotenuse** (add the squares): $c^2 = a^2 + b^2$, then take the positive square root $c = \sqrt{a^2 + b^2}$.
- **Finding a shorter side / leg** (subtract the squares): $a^2 = c^2 - b^2$, then take the positive square root $a = \sqrt{c^2 - b^2}$.
- Always write the SA CAPS reason `Pythagoras` on the same line in brackets next to your first geometric equation.
- Lengths use linear units such as $\text{cm}$, $\text{m}$, or $\text{mm}$ (never a degree symbol $^\circ$).

### 3. Exact Surd Form vs Rounded Decimal Form
When $c^2$ or $a^2$ is not a perfect square:
- **Exact surd form**: Leave the answer under the root sign, for example $x = \sqrt{74}\text{ cm}$ (typed as `sqrt(74)`).
- **Rounded decimal form**: Use your calculator and round to $2$ decimal places using the South African **decimal comma**, for example $\sqrt{74} \approx 8{,}60\text{ cm}$.

### 4. Converse of the Theorem of Pythagoras
Suppose a triangle has three given side lengths, with $c$ as the **longest side** and $a$, $b$ as the two shorter sides. Do **not** assume a right angle or draw a $90^\circ$ square before proving it! Instead, test $\text{LHS}$ and $\text{RHS}$ separately:

1. Calculate $\text{LHS} = c^2$.
2. Calculate $\text{RHS} = a^2 + b^2$.
3. Compare $\text{LHS}$ and $\text{RHS}$:
   - If $\text{LHS} = \text{RHS}$, the triangle **is right-angled** at the angle opposite the longest side $c$ ($\text{converse of Pythagoras}$).
   - If $\text{LHS} \neq \text{RHS}$, the triangle is **not right-angled** ($\text{converse of Pythagoras}$).

| Rule Name | Algebraic Statement | SA CAPS Reason |
| :--- | :--- | :--- |
| Finding the hypotenuse | $c^2 = a^2 + b^2$ | `(Pythagoras)` |
| Finding a shorter side | $a^2 = c^2 - b^2$ | `(Pythagoras)` |
| Proving a right angle from $3$ sides | Compute $\text{LHS} = c^2$ and $\text{RHS} = a^2 + b^2$; if $\text{LHS} = \text{RHS}$, the angle is $90^\circ$ | `(converse of Pythagoras)` |

---

## Worked Example 1: Finding the Hypotenuse With a Pythagorean Triple
In right-angled $\triangle ABC$, $\angle B = 90^\circ$, $AB = 6\text{ cm}$, and $BC = 8\text{ cm}$. Calculate hypotenuse $x = AC$ with reason.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Right-angled triangle ABC with right angle at B, AB equal to 6 cm, BC equal to 8 cm, and unknown hypotenuse AC labelled x.",
  "points": {
    "A": {
      "x": 116.26,
      "y": 51.56,
      "label": "A",
      "labelOffset": {
        "dx": -8.05,
        "dy": -16.1
      },
      "showDot": true
    },
    "B": {
      "x": 116.26,
      "y": 209.48,
      "label": "B",
      "labelOffset": {
        "dx": -12.73,
        "dy": 12.73
      },
      "showDot": true
    },
    "C": {
      "x": 326.82,
      "y": 209.48,
      "label": "C",
      "labelOffset": {
        "dx": 17.08,
        "dy": 5.69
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
        "dx": -26.32,
        "dy": 0.0
      },
      "id": "s_v"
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
      "label": "8 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": 15.05
      },
      "id": "s_h"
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
      "label": "x",
      "labelOffset": {
        "dx": 10.91,
        "dy": -14.54
      },
      "id": "s_hyp"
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
      "vertex": "B",
      "ray1": "A",
      "ray2": "C",
      "kind": "right",
      "arcCount": 0,
      "radius": 15.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "a_right"
    }
  ]
}
```

**Solution:**
1. Identify the hypotenuse opposite $\angle B = 90^\circ$: it is $AC = x$.
2. Write the Theorem of Pythagoras with the same-line SA CAPS reason:
   $$x^2 = 6^2 + 8^2 \quad (\text{Pythagoras})$$
3. Evaluate both squares:
   $$x^2 = 36 + 64$$
4. Add the squares on the $\text{RHS}$:
   $$x^2 = 100$$
5. Take the positive square root (length is always positive):
   $$x = \sqrt{100}$$
   $$x = 10\text{ cm}$$

---

## Worked Example 2: Finding a Shorter Side (Subtraction)
In right-angled $\triangle DEF$, $\angle E = 90^\circ$, hypotenuse $DF = 17\text{ cm}$, and $DE = 8\text{ cm}$. Calculate shorter side $x = EF$ with reason.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Right-angled triangle DEF with right angle at E, hypotenuse DF equal to 17 cm, leg DE equal to 8 cm, and unknown shorter side EF labelled x.",
  "points": {
    "D": {
      "x": 77.05,
      "y": 53.23,
      "label": "D",
      "labelOffset": {
        "dx": -9.26,
        "dy": -15.43
      },
      "showDot": true
    },
    "E": {
      "x": 77.05,
      "y": 207.14,
      "label": "E",
      "labelOffset": {
        "dx": -12.73,
        "dy": 12.73
      },
      "showDot": true
    },
    "F": {
      "x": 365.65,
      "y": 207.14,
      "label": "F",
      "labelOffset": {
        "dx": 17.46,
        "dy": 4.37
      },
      "showDot": true
    }
  },
  "segments": [
    {
      "from": "D",
      "to": "E",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "8 cm",
      "labelOffset": {
        "dx": -26.32,
        "dy": 0.0
      },
      "id": "s_v"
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
      "label": "x",
      "labelOffset": {
        "dx": 0.0,
        "dy": 15.05
      },
      "id": "s_h"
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
      "label": "17 cm",
      "labelOffset": {
        "dx": 12.43,
        "dy": -23.32
      },
      "id": "s_hyp"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "D",
        "E",
        "F"
      ],
      "fill": "rgba(59, 130, 246, 0.08)"
    }
  ],
  "angles": [
    {
      "vertex": "E",
      "ray1": "D",
      "ray2": "F",
      "kind": "right",
      "arcCount": 0,
      "radius": 15.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "a_right"
    }
  ]
}
```

**Solution:**
1. Identify the hypotenuse opposite $\angle E = 90^\circ$: it is $DF = 17\text{ cm}$. We are solving for a shorter side, so we must **subtract**!
2. Write the Theorem of Pythagoras with the same-line SA CAPS reason:
   $$x^2 + 8^2 = 17^2 \quad (\text{Pythagoras})$$
   $$x^2 = 17^2 - 8^2$$
3. Evaluate both squares:
   $$x^2 = 289 - 64$$
4. Subtract on the $\text{RHS}$:
   $$x^2 = 225$$
5. Take the positive square root:
   $$x = \sqrt{225}$$
   $$x = 15\text{ cm}$$

---

## Worked Example 3: Non-Integer Hypotenuse (Exact Surd and Decimal-Comma Rounding)
In right-angled $\triangle PQR$, $\angle Q = 90^\circ$, $PQ = 5\text{ cm}$, and $QR = 7\text{ cm}$. Calculate hypotenuse $x = PR$ in exact surd form and correct to $2$ decimal places.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Right-angled triangle PQR with right angle at Q, PQ equal to 5 cm, QR equal to 7 cm, and unknown hypotenuse PR labelled x.",
  "points": {
    "P": {
      "x": 110.96,
      "y": 51.51,
      "label": "P",
      "labelOffset": {
        "dx": -8.24,
        "dy": -16.0
      },
      "showDot": true
    },
    "Q": {
      "x": 110.96,
      "y": 209.44,
      "label": "Q",
      "labelOffset": {
        "dx": -12.73,
        "dy": 12.73
      },
      "showDot": true
    },
    "R": {
      "x": 332.06,
      "y": 209.44,
      "label": "R",
      "labelOffset": {
        "dx": 17.14,
        "dy": 5.49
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
      "label": "5 cm",
      "labelOffset": {
        "dx": -26.32,
        "dy": 0.0
      },
      "id": "s_v"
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
      "label": "7 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": 15.05
      },
      "id": "s_h"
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
      "label": "x",
      "labelOffset": {
        "dx": 10.56,
        "dy": -14.79
      },
      "id": "s_hyp"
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
      "vertex": "Q",
      "ray1": "P",
      "ray2": "R",
      "kind": "right",
      "arcCount": 0,
      "radius": 15.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "a_right"
    }
  ]
}
```

**Solution:**
1. Write the Theorem of Pythagoras:
   $$x^2 = 5^2 + 7^2 \quad (\text{Pythagoras})$$
2. Evaluate both squares:
   $$x^2 = 25 + 49$$
3. Add on the $\text{RHS}$:
   $$x^2 = 74$$
4. Exact surd form:
   $$x = \sqrt{74}\text{ cm}$$
5. Rounded to $2$ decimal places (South African decimal comma):
   $$x \approx 8{,}60\text{ cm}$$

---

## Worked Example 4: Proving a Right Angle Using the Converse of Pythagoras
Triangle $KLM$ has sides $KL = 9\text{ cm}$, $LM = 12\text{ cm}$, and $KM = 15\text{ cm}$. Prove whether $\triangle KLM$ is right-angled, and if so, name the $90^\circ$ angle.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Triangle KLM with KL equal to 9 cm, LM equal to 12 cm, and KM equal to 15 cm, with no right-angle marker drawn before testing the converse.",
  "points": {
    "K": {
      "x": 62.71,
      "y": 201.55,
      "label": "K",
      "labelOffset": {
        "dx": -16.1,
        "dy": 8.05
      },
      "showDot": true
    },
    "L": {
      "x": 167.95,
      "y": 61.22,
      "label": "L",
      "labelOffset": {
        "dx": -2.55,
        "dy": -17.82
      },
      "showDot": true
    },
    "M": {
      "x": 355.03,
      "y": 201.55,
      "label": "M",
      "labelOffset": {
        "dx": 17.08,
        "dy": 5.69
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
      "label": "9 cm",
      "labelOffset": {
        "dx": -23.11,
        "dy": -17.33
      },
      "id": "s_ab"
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
      "label": "12 cm",
      "labelOffset": {
        "dx": 17.37,
        "dy": -23.16
      },
      "id": "s_bc"
    },
    {
      "from": "K",
      "to": "M",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "15 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": 15.05
      },
      "id": "s_ac"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "K",
        "L",
        "M"
      ],
      "fill": "rgba(59, 130, 246, 0.08)"
    }
  ],
  "angles": []
}
```

**Solution:**
1. Notice there is **no $90^\circ$ square marker** on the diagram because we have not proved it yet. Identify the longest side: $KM = 15\text{ cm}$.
2. Calculate $\text{LHS}$ using the longest side:
   $$\text{LHS} = KM^2$$
   $$\text{LHS} = 15^2$$
   $$\text{LHS} = 225$$
3. Calculate $\text{RHS}$ using the two shorter sides:
   $$\text{RHS} = KL^2 + LM^2$$
   $$\text{RHS} = 9^2 + 12^2$$
   $$\text{RHS} = 81 + 144$$
   $$\text{RHS} = 225$$
4. Compare and conclude with the SA CAPS reason:
   $$\text{LHS} = \text{RHS}$$
   $$\therefore \angle L = 90^\circ \quad (\text{converse of Pythagoras})$$
   Therefore, $\triangle KLM$ is right-angled at $\angle L$ (opposite the longest side $KM$).

---

## Watch Out: Common Mistakes

### Trap 1: Adding Instead of Subtracting When Finding a Shorter Side
Learners often see two numbers in a Pythagoras question and automatically add their squares, even when the hypotenuse is already given.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Right-angled triangle ABC with right angle at B, hypotenuse AC equal to 13 cm, leg AB equal to 5 cm, and unknown shorter side BC labelled x.",
  "points": {
    "A": {
      "x": 76.99,
      "y": 63.75,
      "label": "A",
      "labelOffset": {
        "dx": -9.71,
        "dy": -15.15
      },
      "showDot": true
    },
    "B": {
      "x": 76.99,
      "y": 196.35,
      "label": "B",
      "labelOffset": {
        "dx": -12.73,
        "dy": 12.73
      },
      "showDot": true
    },
    "C": {
      "x": 365.59,
      "y": 196.35,
      "label": "C",
      "labelOffset": {
        "dx": 17.58,
        "dy": 3.85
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
      "label": "5 cm",
      "labelOffset": {
        "dx": -26.32,
        "dy": 0.0
      },
      "id": "s_v"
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
      "label": "x",
      "labelOffset": {
        "dx": 0.0,
        "dy": 15.05
      },
      "id": "s_h"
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
      "label": "13 cm",
      "labelOffset": {
        "dx": 10.56,
        "dy": -22.99
      },
      "id": "s_hyp"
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
      "vertex": "B",
      "ray1": "A",
      "ray2": "C",
      "kind": "right",
      "arcCount": 0,
      "radius": 15.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "a_right"
    }
  ]
}
```

- **Wrong**: Adding the squares gives $x^2 = 13^2 + 5^2$, then $x^2 = 194$, and $x \approx 13{,}93\text{ cm}$ (impossible—a shorter side can never be longer than the hypotenuse $13\text{ cm}$!).
- **Correct**: Always locate the hypotenuse opposite the $90^\circ$ corner first. Since $AC = 13\text{ cm}$ is the hypotenuse, subtract:
  $$x^2 = 13^2 - 5^2 \quad (\text{Pythagoras})$$
  $$x^2 = 169 - 25$$
  $$x^2 = 144$$
  $$x = 12\text{ cm}$$

### Trap 2: Forgetting to Take the Square Root (or Adding Sides Without Squaring)
Stopping at $x^2$—or adding $3 + 4 = 7$ without squaring—are the two fastest ways to lose marks.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Right-angled triangle PQR with right angle at Q, PQ equal to 3 cm, QR equal to 4 cm, and hypotenuse PR labelled x.",
  "points": {
    "P": {
      "x": 116.26,
      "y": 51.56,
      "label": "P",
      "labelOffset": {
        "dx": -8.05,
        "dy": -16.1
      },
      "showDot": true
    },
    "Q": {
      "x": 116.26,
      "y": 209.48,
      "label": "Q",
      "labelOffset": {
        "dx": -12.73,
        "dy": 12.73
      },
      "showDot": true
    },
    "R": {
      "x": 326.82,
      "y": 209.48,
      "label": "R",
      "labelOffset": {
        "dx": 17.08,
        "dy": 5.69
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
        "dx": -26.32,
        "dy": 0.0
      },
      "id": "s_v"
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
        "dx": 0.0,
        "dy": 15.05
      },
      "id": "s_h"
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
      "label": "x",
      "labelOffset": {
        "dx": 10.91,
        "dy": -14.54
      },
      "id": "s_hyp"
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
      "vertex": "Q",
      "ray1": "P",
      "ray2": "R",
      "kind": "right",
      "arcCount": 0,
      "radius": 15.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "a_right"
    }
  ]
}
```

- **Wrong**: Writing $x = 25\text{ cm}$ (that is $x^2$, not $x$!) or adding without squaring to get $x = 7\text{ cm}$.
- **Correct**: Keep the square on $x^2$ until the final step, then take the positive square root:
  $$x^2 = 3^2 + 4^2 \quad (\text{Pythagoras})$$
  $$x^2 = 9 + 16$$
  $$x^2 = 25$$
  $$x = \sqrt{25}$$
  $$x = 5\text{ cm}$$

### Trap 3: Assuming a Triangle Is Right-Angled Before Proving the Converse
In a converse question, never set $c^2 = a^2 + b^2$ as a single equation at the start, and never assume the $90^\circ$ square is already there.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Triangle RST with RS equal to 6 cm, ST equal to 9 cm, and RT equal to 12 cm, drawn without a right-angle square before proving whether it is right-angled.",
  "points": {
    "R": {
      "x": 63.39,
      "y": 184.44,
      "label": "R",
      "labelOffset": {
        "dx": -16.53,
        "dy": 7.11
      },
      "showDot": true
    },
    "S": {
      "x": 163.88,
      "y": 78.3,
      "label": "S",
      "labelOffset": {
        "dx": -2.76,
        "dy": -17.79
      },
      "showDot": true
    },
    "T": {
      "x": 355.71,
      "y": 184.44,
      "label": "T",
      "labelOffset": {
        "dx": 17.43,
        "dy": 4.5
      },
      "showDot": true
    }
  },
  "segments": [
    {
      "from": "R",
      "to": "S",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "6 cm",
      "labelOffset": {
        "dx": -20.49,
        "dy": -19.4
      },
      "id": "s_ab"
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
      "label": "9 cm",
      "labelOffset": {
        "dx": 12.02,
        "dy": -21.73
      },
      "id": "s_bc"
    },
    {
      "from": "R",
      "to": "T",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "12 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": 15.05
      },
      "id": "s_ac"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "R",
        "S",
        "T"
      ],
      "fill": "rgba(59, 130, 246, 0.08)"
    }
  ],
  "angles": []
}
```

- **Wrong**: Writing $12^2 = 6^2 + 9^2$ as if it were already true.
- **Correct**: Compute $\text{LHS}$ and $\text{RHS}$ separately:
  $$\text{LHS} = 12^2$$
  $$\text{LHS} = 144$$
  $$\text{RHS} = 6^2 + 9^2$$
  $$\text{RHS} = 36 + 81$$
  $$\text{RHS} = 117$$
  Since $\text{LHS} \neq \text{RHS}$, $\triangle RST$ is **not right-angled** `(converse of Pythagoras)`.

---

## Quick Check Summary
- Opposite the $90^\circ$ square marker $\longrightarrow$ **hypotenuse** ($c$).
- Finding the hypotenuse $\longrightarrow$ **add** squares: $c^2 = a^2 + b^2$ `(Pythagoras)`.
- Finding a shorter side $\longrightarrow$ **subtract** squares: $a^2 = c^2 - b^2$ `(Pythagoras)`.
- Always take the positive square root at the end, and use the SA decimal comma when rounding (e.g. $8{,}60\text{ cm}$).
- Proving a right angle from $3$ sides $\longrightarrow$ compare $\text{LHS} = c^2$ with $\text{RHS} = a^2 + b^2$ separately `(converse of Pythagoras)`.
