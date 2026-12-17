# Quadrilaterals and Their Diagonals

## Why This Matters
Quadrilaterals appear everywhere—from roof trusses and tile patterns to bridges and sports fields. Once you recognise the **family hierarchy** of special quadrilaterals and the exact properties of their sides, interior angles, and **diagonals**, you can solve complex Grade 9 CAPS riders in two or three neat algebraic steps.

---

## Key Vocabulary (EFAL Key Cards)

- **Quadrilateral**: Any closed four-sided polygon. The four interior angles of every quadrilateral always add up to $360^\circ$.
- **Diagonal**: A straight line segment joining two opposite (non-adjacent) vertices inside a polygon.
- **Bisect**: To cut a line segment or an angle into **two exactly equal halves**.
- **Perpendicular ($\perp$)**: Two lines or diagonals that meet at a $90^\circ$ right angle.
- **Consecutive Angles**: Two interior angles that sit next to each other along the same side of a polygon (also called adjacent interior angles). In a parallelogram, consecutive angles are co-interior and sum to $180^\circ$.
- **Trapezium**: A quadrilateral with **one pair of opposite sides parallel**. Co-interior angles between the parallel sides add up to $180^\circ$.
- **Parallelogram ($\parallel\text{gram}$)**: A quadrilateral with **both pairs of opposite sides parallel**.
- **Rectangle**: A parallelogram with four $90^\circ$ interior corners and equal diagonals.
- **Rhombus**: A parallelogram with four equal sides; its diagonals bisect each other at $90^\circ$ and bisect the interior vertex angles.
- **Square**: Both a rectangle and a rhombus—four equal sides, four $90^\circ$ corners, and equal perpendicular diagonals that bisect vertex angles into $45^\circ$ halves.
- **Kite**: A quadrilateral with two distinct pairs of **equal adjacent sides**. Its diagonals meet at $90^\circ$, and one pair of opposite angles (between the unequal sides) is equal.
- **LHS (Left-Hand Side)** and **RHS (Right-Hand Side)**: The expressions on the left and right of an equals sign ($=$) in an equation.

---

## The Quadrilateral Family Tree

Every shape below inherits **all properties** of the shapes above it along the arrows. For example, a square inherits every property of a rectangle, a rhombus, and a parallelogram!

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 520,
    "height": 396
  },
  "notToScale": false,
  "altText": "Quadrilateral Family Tree showing Quadrilateral branching into Trapezium, Parallelogram, and Kite; Parallelogram branching into Rectangle and Rhombus; and Rectangle and Rhombus combining into Square.",
  "points": {
    "Q1": {
      "x": 232.0,
      "y": 74.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "Q2": {
      "x": 288.0,
      "y": 74.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "Q3": {
      "x": 278.0,
      "y": 46.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "Q4": {
      "x": 240.0,
      "y": 48.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "Q_LBL": {
      "x": 260.0,
      "y": 28.0,
      "label": "Quadrilateral",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "AR1_S": {
      "x": 234.0,
      "y": 80.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "AR1_E": {
      "x": 112.0,
      "y": 118.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "AR2_S": {
      "x": 260.0,
      "y": 80.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "AR2_E": {
      "x": 260.0,
      "y": 118.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "AR3_S": {
      "x": 286.0,
      "y": 80.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "AR3_E": {
      "x": 406.0,
      "y": 118.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "T1": {
      "x": 64.0,
      "y": 152.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "T2": {
      "x": 120.0,
      "y": 152.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "T3": {
      "x": 108.0,
      "y": 124.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "T4": {
      "x": 76.0,
      "y": 124.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "T_LBL": {
      "x": 92.0,
      "y": 170.0,
      "label": "Trapezium",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "P1": {
      "x": 230.0,
      "y": 152.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "P2": {
      "x": 284.0,
      "y": 152.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "P3": {
      "x": 296.0,
      "y": 124.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "P4": {
      "x": 242.0,
      "y": 124.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "P_LBL": {
      "x": 260.0,
      "y": 170.0,
      "label": "Parallelogram",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "K1": {
      "x": 428.0,
      "y": 118.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "K2": {
      "x": 454.0,
      "y": 136.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "K3": {
      "x": 428.0,
      "y": 162.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "K4": {
      "x": 402.0,
      "y": 136.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "K_LBL": {
      "x": 428.0,
      "y": 180.0,
      "label": "Kite",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "AR4_S": {
      "x": 242.0,
      "y": 188.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "AR4_E": {
      "x": 186.0,
      "y": 222.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "AR5_S": {
      "x": 278.0,
      "y": 188.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "AR5_E": {
      "x": 334.0,
      "y": 222.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "R1": {
      "x": 145.0,
      "y": 258.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "R2": {
      "x": 205.0,
      "y": 258.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "R3": {
      "x": 205.0,
      "y": 228.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "R4": {
      "x": 145.0,
      "y": 228.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "R_LBL": {
      "x": 175.0,
      "y": 276.0,
      "label": "Rectangle",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "H1": {
      "x": 345.0,
      "y": 226.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "H2": {
      "x": 375.0,
      "y": 243.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "H3": {
      "x": 345.0,
      "y": 260.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "H4": {
      "x": 315.0,
      "y": 243.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "H_LBL": {
      "x": 345.0,
      "y": 276.0,
      "label": "Rhombus",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "AR6_S": {
      "x": 186.0,
      "y": 294.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "AR6_E": {
      "x": 238.0,
      "y": 322.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "AR7_S": {
      "x": 334.0,
      "y": 294.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "AR7_E": {
      "x": 282.0,
      "y": 322.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "S1": {
      "x": 245.0,
      "y": 348.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "S2": {
      "x": 275.0,
      "y": 348.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "S3": {
      "x": 275.0,
      "y": 318.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "S4": {
      "x": 245.0,
      "y": 318.0,
      "label": "",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    },
    "S_LBL": {
      "x": 260.0,
      "y": 366.0,
      "label": "Square",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "showDot": false
    }
  },
  "segments": [
    {
      "from": "Q1",
      "to": "Q2",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "quad_b"
    },
    {
      "from": "Q2",
      "to": "Q3",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "quad_r"
    },
    {
      "from": "Q3",
      "to": "Q4",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "quad_t"
    },
    {
      "from": "Q4",
      "to": "Q1",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "quad_l"
    },
    {
      "from": "AR1_S",
      "to": "AR1_E",
      "style": "dashed",
      "arrows": "end",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "arrow_q_trap"
    },
    {
      "from": "AR2_S",
      "to": "AR2_E",
      "style": "dashed",
      "arrows": "end",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "arrow_q_para"
    },
    {
      "from": "AR3_S",
      "to": "AR3_E",
      "style": "dashed",
      "arrows": "end",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "arrow_q_kite"
    },
    {
      "from": "T1",
      "to": "T2",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "trap_b"
    },
    {
      "from": "T2",
      "to": "T3",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "trap_r"
    },
    {
      "from": "T4",
      "to": "T3",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "trap_t"
    },
    {
      "from": "T4",
      "to": "T1",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "trap_l"
    },
    {
      "from": "P1",
      "to": "P2",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "para_b"
    },
    {
      "from": "P2",
      "to": "P3",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 2,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "para_r"
    },
    {
      "from": "P4",
      "to": "P3",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "para_t"
    },
    {
      "from": "P1",
      "to": "P4",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 2,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "para_l"
    },
    {
      "from": "K1",
      "to": "K2",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "kite_tr"
    },
    {
      "from": "K1",
      "to": "K4",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "kite_tl"
    },
    {
      "from": "K2",
      "to": "K3",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 2,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "kite_br"
    },
    {
      "from": "K4",
      "to": "K3",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 2,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "kite_bl"
    },
    {
      "from": "AR4_S",
      "to": "AR4_E",
      "style": "dashed",
      "arrows": "end",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "arrow_p_rect"
    },
    {
      "from": "AR5_S",
      "to": "AR5_E",
      "style": "dashed",
      "arrows": "end",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "arrow_p_rhom"
    },
    {
      "from": "R1",
      "to": "R2",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "rect_b"
    },
    {
      "from": "R2",
      "to": "R3",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "rect_r"
    },
    {
      "from": "R3",
      "to": "R4",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "rect_t"
    },
    {
      "from": "R4",
      "to": "R1",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "rect_l"
    },
    {
      "from": "H1",
      "to": "H2",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "rhom_tr"
    },
    {
      "from": "H2",
      "to": "H3",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "rhom_br"
    },
    {
      "from": "H3",
      "to": "H4",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "rhom_bl"
    },
    {
      "from": "H4",
      "to": "H1",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "rhom_tl"
    },
    {
      "from": "AR6_S",
      "to": "AR6_E",
      "style": "dashed",
      "arrows": "end",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "arrow_r_sq"
    },
    {
      "from": "AR7_S",
      "to": "AR7_E",
      "style": "dashed",
      "arrows": "end",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "arrow_h_sq"
    },
    {
      "from": "S1",
      "to": "S2",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "sq_b"
    },
    {
      "from": "S2",
      "to": "S3",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "sq_r"
    },
    {
      "from": "S3",
      "to": "S4",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "sq_t"
    },
    {
      "from": "S4",
      "to": "S1",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 1,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "sq_l"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "Q1",
        "Q2",
        "Q3",
        "Q4"
      ],
      "fill": null
    },
    {
      "vertices": [
        "T1",
        "T2",
        "T3",
        "T4"
      ],
      "fill": null
    },
    {
      "vertices": [
        "P1",
        "P2",
        "P3",
        "P4"
      ],
      "fill": null
    },
    {
      "vertices": [
        "K1",
        "K2",
        "K3",
        "K4"
      ],
      "fill": null
    },
    {
      "vertices": [
        "R1",
        "R2",
        "R3",
        "R4"
      ],
      "fill": null
    },
    {
      "vertices": [
        "H1",
        "H2",
        "H3",
        "H4"
      ],
      "fill": null
    },
    {
      "vertices": [
        "S1",
        "S2",
        "S3",
        "S4"
      ],
      "fill": null
    }
  ],
  "angles": [
    {
      "vertex": "R1",
      "ray1": "R2",
      "ray2": "R4",
      "kind": "right",
      "arcCount": 0,
      "radius": 9.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_rect_90"
    },
    {
      "vertex": "S1",
      "ray1": "S2",
      "ray2": "S4",
      "kind": "right",
      "arcCount": 0,
      "radius": 8.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "ang_sq_90"
    }
  ]
}
```

---

## Core Properties and SA CAPS Reasons

### 1. Trapezium (One Pair of Opposite Sides Parallel)
In a trapezium $ABCD$ with $AB \parallel DC$:
- Only **one pair** of opposite sides is parallel (shown by single parallel arrows).
- The two non-parallel legs are generally unequal and not parallel—do **not** assume opposite sides or opposite angles are equal!
- Each pair of **co-interior angles** along a leg between the parallel sides adds up to $180^\circ$:
  $$\angle A + \angle D = 180^\circ \quad (\text{co-int. }\angle\text{s; }AB \parallel DC)$$

### 2. Summary of Special Quadrilaterals and Canonical Reasons

| Quadrilateral | Sides & Angles | Diagonal Properties | SA CAPS Reasons |
| :--- | :--- | :--- | :--- |
| **Trapezium** | One pair opp. sides $\parallel$; co-int. $\angle$s $= 180^\circ$ | No general bisection | `co-int. ∠s; AB // DC` |
| **Parallelogram ($\parallel\text{gram}$)** | Both pairs opp. sides $\parallel$ and equal; opp. $\angle$s equal; consecutive $\angle$s $= 180^\circ$ | Diagonals **bisect** each other | `opp. sides of ∥gram`, `opp. ∠s of ∥gram`, `diags of ∥gram bisect` |
| **Rectangle** | All $\parallel\text{gram}$ properties + four $90^\circ$ corners | Diagonals bisect and are **equal** | `∠s of rectangle = 90°`, `diags of rectangle =` |
| **Rhombus** | All $\parallel\text{gram}$ properties + four equal sides | Diagonals bisect at **$90^\circ$** and **bisect vertex $\angle$s** | `diags of rhombus bisect at 90°`, `diags of rhombus bisect ∠s` |
| **Square** | All rectangle + rhombus properties | Diagonals are **equal**, bisect at **$90^\circ$**, and bisect corners into $45^\circ$ | `diags of square = and ⊥` |
| **Kite** | Two pairs equal adjacent sides; **one pair** of opp. $\angle$s equal (where unequal sides meet) | Diagonals meet at **$90^\circ$**; symmetry diagonal bisects the shorter diagonal | `diags of kite ⊥`, `one pair opp. ∠s of kite =` |

---

## Worked Example 1: Parallelogram Diagonals Bisect Each Other
In parallelogram $PQRS$, diagonals meet at $T$. Segment $PT$ is $(2x - 3)\text{ cm}$ and $TR$ is $11\text{ cm}$. Solve for $x$ with reason.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Parallelogram PQRS with diagonals meeting at T, PT labelled 2x - 3 cm and TR labelled 11 cm.",
  "points": {
    "P": {
      "x": 63.84,
      "y": 199.72,
      "label": "P",
      "labelOffset": {
        "dx": -15.1,
        "dy": 9.8
      },
      "showDot": true
    },
    "Q": {
      "x": 294.08,
      "y": 199.72,
      "label": "Q",
      "labelOffset": {
        "dx": 9.8,
        "dy": 15.1
      },
      "showDot": true
    },
    "R": {
      "x": 356.16,
      "y": 60.28,
      "label": "R",
      "labelOffset": {
        "dx": 15.1,
        "dy": -9.8
      },
      "showDot": true
    },
    "S": {
      "x": 125.91,
      "y": 60.28,
      "label": "S",
      "labelOffset": {
        "dx": -9.8,
        "dy": -15.1
      },
      "showDot": true
    },
    "T": {
      "x": 210.0,
      "y": 130.0,
      "label": "T",
      "labelOffset": {
        "dx": 2.71,
        "dy": -21.83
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
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_pq",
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
      "id": "s_sr",
      "parallelMarkT": 0.5
    },
    {
      "from": "P",
      "to": "S",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 2,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_ps",
      "parallelMarkT": 0.5
    },
    {
      "from": "Q",
      "to": "R",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 2,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_qr",
      "parallelMarkT": 0.5
    },
    {
      "from": "P",
      "to": "T",
      "style": "internal",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "2x - 3 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "labelHalo": true,
      "id": "d_pt"
    },
    {
      "from": "T",
      "to": "R",
      "style": "internal",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": "11 cm",
      "labelOffset": {
        "dx": 0.0,
        "dy": 0.0
      },
      "labelHalo": true,
      "id": "d_tr"
    },
    {
      "from": "Q",
      "to": "T",
      "style": "internal",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "d_qt"
    },
    {
      "from": "T",
      "to": "S",
      "style": "internal",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "d_ts"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "P",
        "Q",
        "R",
        "S"
      ],
      "fill": "rgba(99, 102, 241, 0.07)"
    }
  ],
  "angles": []
}
```

**Solution:**
1. Diagonals of a parallelogram bisect each other, so $PT = TR$:
   $$2x - 3 = 11 \quad (\text{diags of }\parallel\text{gram bisect})$$
2. Add $3$ to both sides:
   $$2x = 14$$
3. Divide both sides by $2$:
   $$x = 7$$

*(Note: Because $x$ is part of a length in $\text{cm}$, do not add a degree symbol $^\circ$.)*

---

## Worked Example 2: Co-Interior Angles in a Trapezium
In trapezium $ABCD$, $AB \parallel DC$ and $\angle A$ is $68^\circ$. Calculate co-interior angle $x = \angle D$ with reason.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Trapezium ABCD with AB parallel to DC, angle A equal to 68 degrees, and unknown co-interior angle x at D.",
  "points": {
    "A": {
      "x": 67.61,
      "y": 211.31,
      "label": "A",
      "labelOffset": {
        "dx": -14.92,
        "dy": 10.07
      },
      "showDot": true
    },
    "B": {
      "x": 352.49,
      "y": 211.31,
      "label": "B",
      "labelOffset": {
        "dx": 14.82,
        "dy": 10.22
      },
      "showDot": true
    },
    "C": {
      "x": 292.43,
      "y": 53.39,
      "label": "C",
      "labelOffset": {
        "dx": 10.22,
        "dy": -14.82
      },
      "showDot": true
    },
    "D": {
      "x": 131.42,
      "y": 53.39,
      "label": "D",
      "labelOffset": {
        "dx": -10.07,
        "dy": -14.92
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
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_ab",
      "parallelMarkT": 0.5
    },
    {
      "from": "D",
      "to": "C",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_dc",
      "parallelMarkT": 0.5
    },
    {
      "from": "A",
      "to": "D",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_ad"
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
        "C",
        "D"
      ],
      "fill": "rgba(99, 102, 241, 0.07)"
    }
  ],
  "angles": [
    {
      "vertex": "A",
      "ray1": "B",
      "ray2": "D",
      "kind": "arc",
      "arcCount": 0,
      "radius": 24.0,
      "label": "68°",
      "labelRadius": 37.0,
      "highlight": false,
      "id": "a_a"
    },
    {
      "vertex": "D",
      "ray1": "A",
      "ray2": "C",
      "kind": "arc",
      "arcCount": 0,
      "radius": 24.0,
      "label": "x",
      "labelRadius": 20.4,
      "highlight": true,
      "id": "a_d"
    }
  ]
}
```

**Solution:**
1. Because $AB \parallel DC$, $\angle A$ and $\angle D$ are co-interior angles along leg $AD$:
   $$x + 68^\circ = 180^\circ \quad (\text{co-int. }\angle\text{s; }AB \parallel DC)$$
2. Subtract $68^\circ$ from both sides:
   $$x = 180^\circ - 68^\circ$$
3. Simplify and include the degree symbol:
   $$x = 112^\circ$$

---

## Worked Example 3: Equal Diagonals of a Rectangle
In rectangle $ABCD$, diagonal $AC$ is $(3x + 4)\text{ cm}$ and diagonal $BD$ is $22\text{ cm}$. Solve for $x$ with reason.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Rectangle ABCD with right-angle corners and equal diagonals AC and BD intersecting at O.",
  "points": {
    "A": {
      "x": 78.9,
      "y": 208.96,
      "label": "A",
      "labelOffset": {
        "dx": -12.73,
        "dy": 12.73
      },
      "showDot": true
    },
    "B": {
      "x": 341.1,
      "y": 208.96,
      "label": "B",
      "labelOffset": {
        "dx": 12.73,
        "dy": 12.73
      },
      "showDot": true
    },
    "C": {
      "x": 341.1,
      "y": 51.04,
      "label": "C",
      "labelOffset": {
        "dx": 12.73,
        "dy": -12.73
      },
      "showDot": true
    },
    "D": {
      "x": 78.9,
      "y": 51.04,
      "label": "D",
      "labelOffset": {
        "dx": -12.73,
        "dy": -12.73
      },
      "showDot": true
    },
    "O": {
      "x": 210.0,
      "y": 130.0,
      "label": "O",
      "labelOffset": {
        "dx": 0.0,
        "dy": -18.0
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
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_ab",
      "parallelMarkT": 0.5
    },
    {
      "from": "D",
      "to": "C",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_dc",
      "parallelMarkT": 0.5
    },
    {
      "from": "D",
      "to": "A",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 2,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_ad",
      "parallelMarkT": 0.5
    },
    {
      "from": "C",
      "to": "B",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 2,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_bc",
      "parallelMarkT": 0.5
    },
    {
      "from": "A",
      "to": "C",
      "style": "internal",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "d_ac"
    },
    {
      "from": "B",
      "to": "D",
      "style": "internal",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "d_bd"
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
      "fill": "rgba(99, 102, 241, 0.07)"
    }
  ],
  "angles": [
    {
      "vertex": "B",
      "ray1": "A",
      "ray2": "C",
      "kind": "right",
      "arcCount": 0,
      "radius": 14.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "a_r1"
    },
    {
      "vertex": "D",
      "ray1": "A",
      "ray2": "C",
      "kind": "right",
      "arcCount": 0,
      "radius": 14.0,
      "label": null,
      "labelRadius": null,
      "highlight": false,
      "id": "a_r2"
    }
  ]
}
```

**Solution:**
1. Set the two equal rectangle diagonals equal to each other:
   $$3x + 4 = 22 \quad (\text{diags of rectangle} =)$$
2. Subtract $4$ from both sides:
   $$3x = 18$$
3. Divide both sides by $3$:
   $$x = 6$$

---

## Worked Example 4: Rhombus Diagonals Bisect Vertex Angles
In rhombus $KLMN$ (four equal sides), diagonal $KM$ gives $\angle NKM$ of $32^\circ$. Find the full interior vertex angle $x = \angle NKL$ with reason.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Rhombus KLMN with four equal sides and diagonal KM dividing angle NKL into two equal halves of 32 degrees.",
  "points": {
    "K": {
      "x": 82.99,
      "y": 208.96,
      "label": "K",
      "labelOffset": {
        "dx": -15.27,
        "dy": 9.54
      },
      "showDot": true
    },
    "L": {
      "x": 258.7,
      "y": 208.96,
      "label": "L",
      "labelOffset": {
        "dx": 9.54,
        "dy": 15.27
      },
      "showDot": true
    },
    "M": {
      "x": 335.73,
      "y": 51.04,
      "label": "M",
      "labelOffset": {
        "dx": 15.27,
        "dy": -9.54
      },
      "showDot": true
    },
    "N": {
      "x": 160.02,
      "y": 51.04,
      "label": "N",
      "labelOffset": {
        "dx": -9.54,
        "dy": -15.27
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
      "id": "s_1",
      "tickMarkT": 0.5
    },
    {
      "from": "L",
      "to": "M",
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
      "from": "M",
      "to": "N",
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
      "from": "N",
      "to": "K",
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
      "from": "K",
      "to": "M",
      "style": "internal",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "d_km"
    }
  ],
  "polygons": [
    {
      "vertices": [
        "K",
        "L",
        "M",
        "N"
      ],
      "fill": "rgba(99, 102, 241, 0.07)"
    }
  ],
  "angles": [
    {
      "vertex": "K",
      "ray1": "N",
      "ray2": "M",
      "kind": "arc",
      "arcCount": 0,
      "radius": 21.8,
      "label": "32°",
      "labelRadius": null,
      "highlight": false,
      "id": "a_top",
      "labelAnchor": {
        "x": 133.71,
        "y": 152.63
      },
      "leaderTo": {
        "x": 92.91,
        "y": 197.94
      }
    },
    {
      "vertex": "K",
      "ray1": "L",
      "ray2": "M",
      "kind": "arc",
      "arcCount": 0,
      "radius": 21.8,
      "label": "32°",
      "labelRadius": null,
      "highlight": true,
      "id": "a_bot",
      "labelAnchor": {
        "x": 152.01,
        "y": 189.17
      },
      "leaderTo": {
        "x": 97.24,
        "y": 204.87
      }
    }
  ]
}
```

**Solution:**
1. A diagonal of a rhombus bisects its vertex angle into two equal halves:
   $$\angle LKM = 32^\circ \quad (\text{diags of rhombus bisect }\angle\text{s})$$
2. Add the two equal halves to find $\angle NKL$:
   $$x = 32^\circ + 32^\circ$$
3. Simplify:
   $$x = 64^\circ$$

---

## Worked Example 5: Equal Opposite Angles of a Kite
In kite $ABCD$, $AB = AD$ and $CB = CD$. If $\angle A$ is $72^\circ$ and $\angle C$ is $56^\circ$, calculate $x = \angle B$.

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Kite ABCD with AB equal to AD and CB equal to CD, angle A equal to 72 degrees, angle C equal to 56 degrees, and unknown angle x at B.",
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
      "x": 258.49,
      "y": 117.77,
      "label": "B",
      "labelOffset": {
        "dx": 17.96,
        "dy": -1.26
      },
      "showDot": true
    },
    "C": {
      "x": 210.0,
      "y": 208.96,
      "label": "C",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.0
      },
      "showDot": true
    },
    "D": {
      "x": 161.51,
      "y": 117.77,
      "label": "D",
      "labelOffset": {
        "dx": -17.96,
        "dy": -1.26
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
      "id": "s_1",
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
      "id": "s_2",
      "tickMarkT": 0.53
    },
    {
      "from": "C",
      "to": "B",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 2,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_3",
      "tickMarkT": 0.5
    },
    {
      "from": "C",
      "to": "D",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 2,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_4",
      "tickMarkT": 0.51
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
      "fill": "rgba(99, 102, 241, 0.07)"
    }
  ],
  "angles": [
    {
      "vertex": "A",
      "ray1": "B",
      "ray2": "D",
      "kind": "arc",
      "arcCount": 0,
      "radius": 22.0,
      "label": "72°",
      "labelRadius": 40.0,
      "highlight": false,
      "id": "a_a"
    },
    {
      "vertex": "C",
      "ray1": "B",
      "ray2": "D",
      "kind": "arc",
      "arcCount": 0,
      "radius": 22.0,
      "label": "56°",
      "labelRadius": 46.0,
      "highlight": false,
      "id": "a_c"
    },
    {
      "vertex": "B",
      "ray1": "A",
      "ray2": "C",
      "kind": "arc",
      "arcCount": 0,
      "radius": 22.0,
      "label": "x",
      "labelRadius": 18.7,
      "highlight": true,
      "id": "a_b"
    }
  ]
}
```

**Solution:**
1. Identify the equal pair of opposite angles where unequal sides meet ($\angle B$ and $\angle D$):
   $$\angle D = x \quad (\text{one pair opp. }\angle\text{s of kite} =)$$
2. Sum all four interior angles of quadrilateral $ABCD$ to $360^\circ$:
   $$
   \begin{aligned}
   x + x + 72^\circ + 56^\circ &= 360^\circ \\
   &\quad (\text{sum of int. }\angle\text{s of quad} = 360^\circ)
   \end{aligned}
   $$
3. Collect like terms and subtract $128^\circ$ from $360^\circ$:
   $$2x = 232^\circ$$
4. Divide by $2$:
   $$x = 116^\circ$$

---

## Watch Out: Common Mistakes

### Trap 1: Adding Opposite Angles of a Parallelogram to $180^\circ$
Learners often confuse **opposite angles** (which are equal) with **consecutive angles** (which are co-interior and add up to $180^\circ$).

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Parallelogram ABCD with opposite angles 68 degrees at A and 2x + 12 degrees at C.",
  "points": {
    "A": {
      "x": 63.84,
      "y": 203.32,
      "label": "A",
      "labelOffset": {
        "dx": -14.92,
        "dy": 10.06
      },
      "showDot": true
    },
    "B": {
      "x": 296.91,
      "y": 203.32,
      "label": "B",
      "labelOffset": {
        "dx": 10.07,
        "dy": 14.92
      },
      "showDot": true
    },
    "C": {
      "x": 356.16,
      "y": 56.68,
      "label": "C",
      "labelOffset": {
        "dx": 14.92,
        "dy": -10.07
      },
      "showDot": true
    },
    "D": {
      "x": 123.1,
      "y": 56.68,
      "label": "D",
      "labelOffset": {
        "dx": -10.06,
        "dy": -14.92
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
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_ab",
      "parallelMarkT": 0.5
    },
    {
      "from": "D",
      "to": "C",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 1,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_dc",
      "parallelMarkT": 0.5
    },
    {
      "from": "A",
      "to": "D",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 2,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_ad",
      "parallelMarkT": 0.5
    },
    {
      "from": "B",
      "to": "C",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 2,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_bc",
      "parallelMarkT": 0.5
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
      "fill": "rgba(99, 102, 241, 0.07)"
    }
  ],
  "angles": [
    {
      "vertex": "A",
      "ray1": "B",
      "ray2": "D",
      "kind": "arc",
      "arcCount": 0,
      "radius": 24.0,
      "label": "68°",
      "labelRadius": 37.0,
      "highlight": false,
      "id": "a_a"
    },
    {
      "vertex": "C",
      "ray1": "B",
      "ray2": "D",
      "kind": "arc",
      "arcCount": 0,
      "radius": 24.0,
      "label": "2x + 12°",
      "labelRadius": null,
      "highlight": true,
      "id": "a_c",
      "labelAnchor": {
        "x": 299.97,
        "y": 82.88
      },
      "leaderTo": {
        "x": 342.63,
        "y": 65.81
      }
    }
  ]
}
```

- **Wrong**: Writing $(2x + 12^\circ) + 68^\circ = 180^\circ$.
- **Correct**: Opposite angles of a parallelogram are **equal**: $2x + 12^\circ = 68^\circ$ `(opp. ∠s of ∥gram)`, giving $2x = 56^\circ$ and $x = 28^\circ$.

### Trap 2: Setting Rhombus or Square Diagonal Intersections to $180^\circ$
When diagonals cross at the centre $O$ of a rhombus or square, each angle formed at $O$ is a **$90^\circ$ right angle**, not a $180^\circ$ straight angle!

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Rhombus PQRS with four equal sides and diagonals crossing perpendicularly at O, with angle POQ labelled O1.",
  "points": {
    "P": {
      "x": 88.41,
      "y": 208.96,
      "label": "P",
      "labelOffset": {
        "dx": -15.1,
        "dy": 9.8
      },
      "showDot": true
    },
    "Q": {
      "x": 261.28,
      "y": 208.96,
      "label": "Q",
      "labelOffset": {
        "dx": 9.8,
        "dy": 15.1
      },
      "showDot": true
    },
    "R": {
      "x": 331.59,
      "y": 51.04,
      "label": "R",
      "labelOffset": {
        "dx": 15.1,
        "dy": -9.8
      },
      "showDot": true
    },
    "S": {
      "x": 158.72,
      "y": 51.04,
      "label": "S",
      "labelOffset": {
        "dx": -9.8,
        "dy": -15.1
      },
      "showDot": true
    },
    "O": {
      "x": 210.0,
      "y": 130.0,
      "label": "O",
      "labelOffset": {
        "dx": 4.57,
        "dy": -21.52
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
      "id": "s_1",
      "tickMarkT": 0.5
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
      "id": "s_2",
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
      "id": "s_3",
      "tickMarkT": 0.5
    },
    {
      "from": "S",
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
      "tickMarkT": 0.5
    },
    {
      "from": "P",
      "to": "O",
      "style": "internal",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "d_1"
    },
    {
      "from": "O",
      "to": "R",
      "style": "internal",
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
      "from": "Q",
      "to": "O",
      "style": "internal",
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
      "from": "O",
      "to": "S",
      "style": "internal",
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
        "P",
        "Q",
        "R",
        "S"
      ],
      "fill": "rgba(99, 102, 241, 0.07)"
    }
  ],
  "angles": [
    {
      "vertex": "O",
      "ray1": "P",
      "ray2": "Q",
      "kind": "arc",
      "arcCount": 0,
      "radius": 24.0,
      "label": null,
      "labelRadius": null,
      "highlight": true,
      "id": "a_o1",
      "subLabel": "1"
    }
  ]
}
```

- **Wrong**: Solving $4x - 10^\circ = 180^\circ$.
- **Correct**: Diagonals meet **perpendicularly** at $90^\circ$: $4x - 10^\circ = 90^\circ$ `(diags of rhombus bisect at 90°)`, giving $4x = 100^\circ$ and $x = 25^\circ$.

### Trap 3: Forgetting the $90^\circ$ Angle Inside a Kite Triangle (or Forgetting to Divide by $2$)
In a kite with diagonals meeting at $T$, each of the four small triangles is **right-angled** at $T$ (`diags of kite ⊥`).

```geometry-diagram
{
  "version": "1.0",
  "kind": "euclidean",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "notToScale": true,
  "altText": "Kite PQRS with diagonals meeting perpendicularly at T, half-angle QPT equal to 34 degrees, and unknown angle k at PQT.",
  "points": {
    "P": {
      "x": 210.0,
      "y": 51.04,
      "label": "P",
      "labelOffset": {
        "dx": 0.0,
        "dy": -18.0
      },
      "showDot": true
    },
    "Q": {
      "x": 254.7,
      "y": 117.3,
      "label": "Q",
      "labelOffset": {
        "dx": 17.96,
        "dy": -1.26
      },
      "showDot": true
    },
    "R": {
      "x": 210.0,
      "y": 208.96,
      "label": "R",
      "labelOffset": {
        "dx": 0.0,
        "dy": 18.0
      },
      "showDot": true
    },
    "S": {
      "x": 165.3,
      "y": 117.3,
      "label": "S",
      "labelOffset": {
        "dx": -17.96,
        "dy": -1.26
      },
      "showDot": true
    },
    "T": {
      "x": 210.0,
      "y": 117.3,
      "label": "T",
      "labelOffset": {
        "dx": -12.73,
        "dy": -12.73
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
      "id": "s_1",
      "tickMarkT": 0.5
    },
    {
      "from": "P",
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
      "tickMarkT": 0.54
    },
    {
      "from": "R",
      "to": "Q",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 2,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_3",
      "tickMarkT": 0.49
    },
    {
      "from": "R",
      "to": "S",
      "style": "solid",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 2,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "s_4",
      "tickMarkT": 0.5
    },
    {
      "from": "P",
      "to": "T",
      "style": "internal",
      "arrows": "none",
      "parallelMarks": 0,
      "tickMarks": 0,
      "extendStart": 0.0,
      "extendEnd": 0.0,
      "label": null,
      "labelOffset": null,
      "id": "d_1"
    },
    {
      "from": "T",
      "to": "R",
      "style": "internal",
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
      "from": "Q",
      "to": "T",
      "style": "internal",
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
      "from": "T",
      "to": "S",
      "style": "internal",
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
        "P",
        "Q",
        "R",
        "S"
      ],
      "fill": "rgba(99, 102, 241, 0.07)"
    }
  ],
  "angles": [
    {
      "vertex": "P",
      "ray1": "Q",
      "ray2": "T",
      "kind": "arc",
      "arcCount": 0,
      "radius": 20.39,
      "label": "34°",
      "labelRadius": null,
      "highlight": false,
      "id": "a_p",
      "labelAnchor": {
        "x": 247.41,
        "y": 59.67
      },
      "leaderTo": {
        "x": 214.05,
        "y": 64.3
      }
    },
    {
      "vertex": "Q",
      "ray1": "P",
      "ray2": "T",
      "kind": "arc",
      "arcCount": 0,
      "radius": 14.3,
      "label": "k",
      "labelRadius": 32.3,
      "highlight": true,
      "id": "a_q"
    }
  ]
}
```

- **Wrong**: Writing $k = 180^\circ - 34^\circ = 146^\circ$ (ignoring the $90^\circ$ corner at $T$).
- **Correct**: Include $\angle PTQ = 90^\circ$ (`diags of kite ⊥`), then solve $k + 90^\circ + 34^\circ = 180^\circ$ (`sum of ∠s in △`), giving $k = 56^\circ$.

---

## Quick Check Summary
- **Trapezium**: One pair of parallel sides $\longrightarrow$ co-interior angles sum to $180^\circ$ `(co-int. ∠s; AB // DC)`.
- **Parallelogram ($\parallel\text{gram}$)**: Opposite sides equal, opposite angles equal, consecutive angles sum to $180^\circ$, diagonals bisect each other.
- **Rectangle**: $90^\circ$ corners and equal diagonals (diagonals do **not** bisect corner angles!).
- **Rhombus**: Four equal sides; diagonals bisect at $90^\circ$ and bisect vertex angles.
- **Square**: Combines every rectangle and rhombus property (`diags of square = and ⊥`).
- **Kite**: Diagonals are perpendicular (`diags of kite ⊥`), and only the pair of opposite angles between unequal sides is equal.
