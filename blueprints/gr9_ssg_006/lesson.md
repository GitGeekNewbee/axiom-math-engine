# Geometric Properties of 3D Objects

## Why This Matters
Engineers, architects, and packaging designers analyse **three-dimensional (3D) objects** every day—from cylindrical water tanks and spherical storage domes to prism-shaped boxes and pyramidal roofs. Knowing how to categorise 3D solids by their flat faces, curved surfaces, edges, vertices, cross-sections, and **Euler's formula** builds the geometric foundation for 2D nets, surface area, and volume.

---

## Key Vocabulary

- **Face ($F$)**: A flat 2D polygonal surface that forms part of the boundary of a polyhedron.
- **Edge ($E$)**: A straight line segment where two flat faces meet.
- **Vertex ($V$, plural: vertices)**: A sharp corner point where three or more edges meet.
- **Curved Surface**: A smooth, non-flat surface (such as the wrap-around wall of a cylinder or the boundary of a sphere) that cannot be made from flat polygons.
- **Polyhedron (plural: polyhedra)**: A closed 3D solid whose faces are **all flat polygons** joined along straight edges (for example, cubes, prisms, and pyramids).
- **Non-Polyhedron**: A 3D solid that has at least one **curved surface** (for example, spheres and cylinders).
- **Right Prism**: A polyhedron with **two congruent parallel polygonal bases** joined by rectangular lateral faces perpendicular to the bases.
- **Right Pyramid**: A polyhedron with **one polygonal base** and triangular lateral faces meeting at a single top point called the **apex**.
- **Cross-Section**: The flat 2D shape revealed when a plane slices straight through a 3D solid.
- **Euler's Formula**: The relationship $F + V - E = 2$ (equivalently $F + V = E + 2$), which holds for every convex polyhedron.

---

## Core Concepts and Rules

### 1. Categorising Polyhedra vs Non-Polyhedra
- **Polyhedra** (flat polygonal faces only):
  - **Cube**: $6$ congruent square faces, $8$ vertices, $12$ edges.
  - **Rectangular prism (cuboid)**: $6$ rectangular faces ($3$ congruent opposite pairs), $8$ vertices, $12$ edges.
  - **Right triangular prism**: $2$ congruent triangular bases and $3$ rectangular lateral faces ($5$ faces, $6$ vertices, $9$ edges).
  - **Square-based pyramid**: $1$ square base and $4$ triangular faces meeting at an apex ($5$ faces, $5$ vertices, $8$ edges).
  - **Triangular-based pyramid (tetrahedron)**: $4$ triangular faces, $4$ vertices, $6$ edges.
- **Non-polyhedra** (curved surfaces):
  - **Closed right circular cylinder**: $2$ congruent flat circular bases and $1$ curved lateral surface ($0$ vertices).
  - **Sphere**: $1$ continuous curved surface, $0$ flat faces, $0$ edges, and $0$ vertices. Every point on the surface is the same distance (radius $r$) from the centre.

### 2. Counting Rules for Any $n$-Gonal Prism or Pyramid
When the base polygon has $n$ sides (for example, $n = 5$ for a pentagon or $n = 6$ for a hexagon):

| 3D Polyhedron | Faces ($F$) | Vertices ($V$) | Edges ($E$) | Euler Check ($F + V - E$) |
| :--- | :--- | :--- | :--- | :--- |
| $n$-gonal right prism | $n + 2$ | $2n$ | $3n$ | $(n + 2) + 2n - 3n$ equals $2$ |
| $n$-gonal right pyramid | $n + 1$ | $n + 1$ | $2n$ | $(n + 1) + (n + 1) - 2n$ equals $2$ |

### 3. Euler's Formula for Convex Polyhedra
For every convex polyhedron (prisms, pyramids, cubes, tetrahedra, octahedra):

$$F + V - E = 2$$

Rearranging gives:
- Finding edges: $E = F + V - 2$
- Finding faces: $F = E - V + 2$
- Finding vertices: $V = E - F + 2$

> **Important**: Euler's formula applies **only to polyhedra** (flat polygonal faces). It does **not** apply to spheres or cylinders.

### 4. 2D Cross-Sections of 3D Solids
- **Sphere**: Any flat plane cut through a sphere produces a **circle**.
- **Cylinder**: A cut **parallel** to the base produces a **circle** congruent to the base; a vertical cut **perpendicular** to the base through the central axis produces a **rectangle**.
- **Right prism**: Any cut **parallel** to the base produces a polygon **congruent** to the base (uniform cross-section).
- **Right pyramid**: A cut **parallel** to the base produces a **smaller similar copy** of the base; a vertical cut through the apex and opposite base midpoints produces an **isosceles triangle**.

---

## Worked Example 1: Describing Surfaces and Cross-Sections of a Cylinder
Examine the closed right circular cylinder shown with radius $r = 5\text{ cm}$ and height $h = 11\text{ cm}$. Describe its surfaces, state whether it is a polyhedron, and identify the cross-section formed by slicing parallel to its base.

```solid-diagram
{
  "version": "1.0",
  "kind": "solid",
  "viewBox": {
    "width": 400,
    "height": 260
  },
  "scene": "solid_3d",
  "solidType": "cylinder",
  "notToScale": true,
  "faces": [
    {
      "id": "face_body",
      "points": [
        {
          "x": 110.0,
          "y": 68.0
        },
        {
          "x": 242.0,
          "y": 68.0
        },
        {
          "x": 242.0,
          "y": 206.0
        },
        {
          "x": 110.0,
          "y": 206.0
        }
      ],
      "fillRole": "front",
      "opacity": 0.28
    }
  ],
  "ellipses": [
    {
      "id": "ellipse_bottom",
      "cx": 176.0,
      "cy": 206.0,
      "rx": 66.0,
      "ry": 21.0,
      "fillRole": "base",
      "strokeStyle": "front_solid_back_dashed",
      "strokeRole": "primary"
    },
    {
      "id": "ellipse_top",
      "cx": 176.0,
      "cy": 68.0,
      "rx": 66.0,
      "ry": 21.0,
      "fillRole": "top",
      "strokeStyle": "solid",
      "strokeRole": "primary"
    }
  ],
  "edges": [
    {
      "id": "edge_left",
      "x1": 110.0,
      "y1": 68.0,
      "x2": 110.0,
      "y2": 206.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_right",
      "x1": 242.0,
      "y1": 68.0,
      "x2": 242.0,
      "y2": 206.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "ext_h_top",
      "x1": 248.0,
      "y1": 68.0,
      "x2": 266.0,
      "y2": 68.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "ext_h_bot",
      "x1": 248.0,
      "y1": 206.0,
      "x2": 266.0,
      "y2": 206.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "dim_height",
      "x1": 260.0,
      "y1": 68.0,
      "x2": 260.0,
      "y2": 206.0,
      "style": "dimension",
      "strokeRole": "accent",
      "arrows": "both",
      "tickMarks": 0
    },
    {
      "id": "edge_axis",
      "x1": 176.0,
      "y1": 68.0,
      "x2": 176.0,
      "y2": 206.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "dim_radius",
      "x1": 176.0,
      "y1": 68.0,
      "x2": 242.0,
      "y2": 68.0,
      "style": "solid",
      "strokeRole": "accent",
      "arrows": "none",
      "tickMarks": 0
    }
  ],
  "markers": [
    {
      "id": "marker_top_centre",
      "kind": "dot",
      "x": 176.0,
      "y": 68.0,
      "size": 3.2
    },
    {
      "id": "marker_bot_centre",
      "kind": "dot",
      "x": 176.0,
      "y": 206.0,
      "size": 3.2
    },
    {
      "id": "marker_axis_ra",
      "kind": "right_angle",
      "x": 176.0,
      "y": 206.0,
      "dx1": 0.0,
      "dy1": -1.0,
      "dx2": 1.0,
      "dy2": 0.0,
      "size": 9.0
    }
  ],
  "labels": [
    {
      "id": "lbl_radius",
      "x": 210.32,
      "y": 25.0,
      "text": "r = 5 cm",
      "role": "dimension",
      "labelHalo": true,
      "leaderTo": {
        "x": 209.0,
        "y": 68.0
      }
    },
    {
      "id": "lbl_height",
      "x": 320.0,
      "y": 137.0,
      "text": "h = 11 cm",
      "role": "dimension",
      "labelHalo": true
    }
  ],
  "altText": "3D diagram of a closed right circular cylinder with radius 5 cm and height 11 cm."
}
```

**Solution:**
1. Count the flat and curved surfaces: the closed cylinder has **$2$ congruent flat circular bases** and **$1$ smooth curved lateral surface** (with $0$ vertices).
2. Classify as polyhedron or non-polyhedron: because it has a curved surface and circular bases (not polygons), a cylinder is a **non-polyhedron**, and Euler's formula does not apply to it.
3. Identify the parallel cross-section: slicing parallel to the circular base reveals a **circle congruent to the base**.

---

## Worked Example 2: Counting Faces, Vertices, and Edges of a Triangular Prism
Examine the right triangular prism shown (triangle base $7\text{ cm}$, triangle height $5\text{ cm}$, prism length $13\text{ cm}$). Calculate $F$, $V$, and $E$, and verify Euler's formula.

```solid-diagram
{
  "version": "1.0",
  "kind": "solid",
  "viewBox": {
    "width": 400,
    "height": 260
  },
  "scene": "solid_3d",
  "solidType": "triangular_prism",
  "notToScale": true,
  "faces": [
    {
      "id": "face_front_tri",
      "points": [
        {
          "x": 78.0,
          "y": 206.0
        },
        {
          "x": 212.0,
          "y": 206.0
        },
        {
          "x": 145.0,
          "y": 104.0
        }
      ],
      "fillRole": "front"
    },
    {
      "id": "face_roof_right",
      "points": [
        {
          "x": 212.0,
          "y": 206.0
        },
        {
          "x": 286.0,
          "y": 160.0
        },
        {
          "x": 219.0,
          "y": 58.0
        },
        {
          "x": 145.0,
          "y": 104.0
        }
      ],
      "fillRole": "side"
    }
  ],
  "ellipses": [],
  "edges": [
    {
      "id": "edge_hidden_depth",
      "x1": 78.0,
      "y1": 206.0,
      "x2": 152.0,
      "y2": 160.0,
      "style": "dashed",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_hidden_back_base",
      "x1": 152.0,
      "y1": 160.0,
      "x2": 286.0,
      "y2": 160.0,
      "style": "dashed",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_hidden_back_left",
      "x1": 152.0,
      "y1": 160.0,
      "x2": 219.0,
      "y2": 58.0,
      "style": "dashed",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_front_base",
      "x1": 78.0,
      "y1": 206.0,
      "x2": 212.0,
      "y2": 206.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_front_right",
      "x1": 212.0,
      "y1": 206.0,
      "x2": 145.0,
      "y2": 104.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_front_left",
      "x1": 145.0,
      "y1": 104.0,
      "x2": 78.0,
      "y2": 206.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_top_ridge",
      "x1": 145.0,
      "y1": 104.0,
      "x2": 219.0,
      "y2": 58.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_bottom_right_depth",
      "x1": 212.0,
      "y1": 206.0,
      "x2": 286.0,
      "y2": 160.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_back_right",
      "x1": 286.0,
      "y1": 160.0,
      "x2": 219.0,
      "y2": 58.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_tri_altitude",
      "x1": 145.0,
      "y1": 104.0,
      "x2": 145.0,
      "y2": 206.0,
      "style": "dashed",
      "strokeRole": "accent",
      "arrows": "none",
      "tickMarks": 0
    }
  ],
  "markers": [
    {
      "id": "marker_tri_ra",
      "kind": "right_angle",
      "x": 145.0,
      "y": 206.0,
      "dx1": 1.0,
      "dy1": 0.0,
      "dx2": 0.0,
      "dy2": -1.0,
      "size": 9.0
    }
  ],
  "labels": [
    {
      "id": "lbl_base",
      "x": 145.0,
      "y": 228.0,
      "text": "7 cm",
      "role": "dimension",
      "labelHalo": true
    },
    {
      "id": "lbl_tri_height",
      "x": 145.0,
      "y": 159.0,
      "text": "5 cm",
      "role": "dimension",
      "labelHalo": true
    },
    {
      "id": "lbl_length",
      "x": 297.0,
      "y": 199.0,
      "text": "13 cm",
      "role": "dimension",
      "labelHalo": true
    }
  ],
  "altText": "3D diagram of a right triangular prism with base 7 cm, triangle height 5 cm, and length 13 cm."
}
```

**Solution:**
1. Identify the base polygon: the prism has two congruent parallel triangular bases, so $n = 3$.
2. Apply the $n$-gonal prism formulas (including the $3$ dashed hidden back edges):
   $$F = 3 + 2$$
   $$F = 5$$
   $$V = 2 \times 3$$
   $$V = 6$$
   $$E = 3 \times 3$$
   $$E = 9$$
3. Verify Euler's formula:
   $$F + V - E = 5 + 6 - 9$$
   $$F + V - E = 2$$

---

## Worked Example 3: Applying Euler's Formula to a Polyhedron
Examine the square-based pyramid shown (square base edge $9\text{ cm}$, vertical height $12\text{ cm}$). Suppose you count $F = 5$ faces and $V = 5$ vertices. Use Euler's formula to calculate the exact number of edges $E$.

```solid-diagram
{
  "version": "1.0",
  "kind": "solid",
  "viewBox": {
    "width": 400,
    "height": 260
  },
  "scene": "solid_3d",
  "solidType": "square_pyramid",
  "notToScale": true,
  "faces": [
    {
      "id": "face_front",
      "points": [
        {
          "x": 96.0,
          "y": 206.0
        },
        {
          "x": 232.0,
          "y": 206.0
        },
        {
          "x": 192.0,
          "y": 46.0
        }
      ],
      "fillRole": "front"
    },
    {
      "id": "face_right",
      "points": [
        {
          "x": 232.0,
          "y": 206.0
        },
        {
          "x": 288.0,
          "y": 162.0
        },
        {
          "x": 192.0,
          "y": 46.0
        }
      ],
      "fillRole": "side"
    }
  ],
  "ellipses": [],
  "edges": [
    {
      "id": "edge_hidden_left",
      "x1": 96.0,
      "y1": 206.0,
      "x2": 152.0,
      "y2": 162.0,
      "style": "dashed",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_hidden_back",
      "x1": 152.0,
      "y1": 162.0,
      "x2": 288.0,
      "y2": 162.0,
      "style": "dashed",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_hidden_back_slant",
      "x1": 152.0,
      "y1": 162.0,
      "x2": 192.0,
      "y2": 46.0,
      "style": "dashed",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_front_base",
      "x1": 96.0,
      "y1": 206.0,
      "x2": 232.0,
      "y2": 206.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 1
    },
    {
      "id": "edge_right_base",
      "x1": 232.0,
      "y1": 206.0,
      "x2": 288.0,
      "y2": 162.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 1
    },
    {
      "id": "edge_front_left_slant",
      "x1": 96.0,
      "y1": 206.0,
      "x2": 192.0,
      "y2": 46.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_front_right_slant",
      "x1": 232.0,
      "y1": 206.0,
      "x2": 192.0,
      "y2": 46.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_back_right_slant",
      "x1": 288.0,
      "y1": 162.0,
      "x2": 192.0,
      "y2": 46.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_height",
      "x1": 192.0,
      "y1": 46.0,
      "x2": 192.0,
      "y2": 184.0,
      "style": "dashed",
      "strokeRole": "accent",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_base_apothem",
      "x1": 192.0,
      "y1": 184.0,
      "x2": 260.0,
      "y2": 184.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    }
  ],
  "markers": [
    {
      "id": "marker_base_centre",
      "kind": "dot",
      "x": 192.0,
      "y": 184.0,
      "size": 3.2
    },
    {
      "id": "marker_height_ra",
      "kind": "right_angle",
      "x": 192.0,
      "y": 184.0,
      "dx1": 0.0,
      "dy1": -1.0,
      "dx2": 1.0,
      "dy2": 0.0,
      "size": 9.0
    }
  ],
  "labels": [
    {
      "id": "lbl_base",
      "x": 164.0,
      "y": 228.0,
      "text": "9 cm",
      "role": "dimension",
      "labelHalo": true
    },
    {
      "id": "lbl_height",
      "x": 190.0,
      "y": 119.0,
      "text": "h = 12 cm",
      "role": "dimension",
      "labelHalo": true
    }
  ],
  "altText": "3D diagram of a square-based pyramid with square base edge 9 cm and vertical height 12 cm."
}
```

**Solution:**
1. Confirm that the square-based pyramid is a convex polyhedron (all $5$ faces are flat polygons: $1$ square and $4$ triangles), so Euler's formula applies.
2. Substitute $F = 5$ and $V = 5$ into Euler's formula:
   $$F + V - E = 2$$
   $$5 + 5 - E = 2$$
   $$10 - E = 2$$
   $$E = 10 - 2$$
   $$E = 8$$
3. Visual check: $4$ edges around the square base plus $4$ slant edges rising to the apex give $8$ edges in total.

---

## Worked Example 4: Spheres and Multi-Step $n$-Gonal Synthesis
**(a)** A sphere has diameter $d = 14\text{ cm}$. What 2D cross-section is obtained from any flat plane cut through this sphere?
**(b)** A right prism has $E = 24$ edges. How many faces ($F$) does it have?

```solid-diagram
{
  "version": "1.0",
  "kind": "solid",
  "viewBox": {
    "width": 400,
    "height": 260
  },
  "scene": "solid_3d",
  "solidType": "sphere",
  "notToScale": true,
  "faces": [],
  "ellipses": [
    {
      "id": "sphere_outline",
      "cx": 200.0,
      "cy": 130.0,
      "rx": 88.0,
      "ry": 88.0,
      "fillRole": "front",
      "strokeStyle": "solid",
      "strokeRole": "primary"
    },
    {
      "id": "sphere_equator",
      "cx": 200.0,
      "cy": 130.0,
      "rx": 88.0,
      "ry": 25.0,
      "fillRole": "none",
      "strokeStyle": "front_solid_back_dashed",
      "strokeRole": "muted"
    }
  ],
  "edges": [
    {
      "id": "dim_diameter",
      "x1": 112.0,
      "y1": 130.0,
      "x2": 288.0,
      "y2": 130.0,
      "style": "dimension",
      "strokeRole": "accent",
      "arrows": "both",
      "tickMarks": 0
    }
  ],
  "markers": [
    {
      "id": "sphere_centre",
      "kind": "dot",
      "x": 200.0,
      "y": 130.0,
      "size": 3.2
    }
  ],
  "labels": [
    {
      "id": "lbl_diameter",
      "x": 200.0,
      "y": 96.0,
      "text": "d = 14 cm",
      "role": "dimension",
      "labelHalo": true,
      "leaderTo": {
        "x": 200.0,
        "y": 130.0
      }
    }
  ],
  "altText": "3D diagram of a sphere with diameter 14 cm and equatorial ellipse."
}
```

**Solution:**
1. **(a)** Every point on a sphere lies equidistant from its centre, so **any** flat plane slice through the sphere produces a **circle**.
2. **(b)** An $n$-gonal right prism has $E = 3n$ edges. Solve for the base polygon side count $n$ first:
   $$3n = 24$$
   $$n = 8$$
3. Substitute $n = 8$ into the prism face rule $F = n + 2$:
   $$F = 8 + 2$$
   $$F = 10$$
   Therefore, this octagonal prism has $10$ faces.

---

## Watch Out: Common Mistakes

### Trap 1: Counting Only Visible Faces or Edges
In a 3D drawing, back faces and hidden back edges are shown with dashed lines (or hidden behind the front faces). Counting only the solid visible lines misses the back of the solid.

```solid-diagram
{
  "version": "1.0",
  "kind": "solid",
  "viewBox": {
    "width": 400,
    "height": 260
  },
  "scene": "solid_3d",
  "solidType": "rectangular_prism",
  "notToScale": true,
  "faces": [
    {
      "id": "face_front",
      "points": [
        {
          "x": 76.0,
          "y": 206.0
        },
        {
          "x": 228.0,
          "y": 206.0
        },
        {
          "x": 228.0,
          "y": 114.0
        },
        {
          "x": 76.0,
          "y": 114.0
        }
      ],
      "fillRole": "front"
    },
    {
      "id": "face_top",
      "points": [
        {
          "x": 76.0,
          "y": 114.0
        },
        {
          "x": 228.0,
          "y": 114.0
        },
        {
          "x": 280.0,
          "y": 70.0
        },
        {
          "x": 128.0,
          "y": 70.0
        }
      ],
      "fillRole": "top"
    },
    {
      "id": "face_side",
      "points": [
        {
          "x": 228.0,
          "y": 206.0
        },
        {
          "x": 280.0,
          "y": 162.0
        },
        {
          "x": 280.0,
          "y": 70.0
        },
        {
          "x": 228.0,
          "y": 114.0
        }
      ],
      "fillRole": "side"
    }
  ],
  "ellipses": [],
  "edges": [
    {
      "id": "edge_hidden_depth",
      "x1": 128.0,
      "y1": 162.0,
      "x2": 76.0,
      "y2": 206.0,
      "style": "dashed",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_hidden_bottom",
      "x1": 128.0,
      "y1": 162.0,
      "x2": 280.0,
      "y2": 162.0,
      "style": "dashed",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_hidden_vertical",
      "x1": 128.0,
      "y1": 162.0,
      "x2": 128.0,
      "y2": 70.0,
      "style": "dashed",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_front_bottom",
      "x1": 76.0,
      "y1": 206.0,
      "x2": 228.0,
      "y2": 206.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_front_right",
      "x1": 228.0,
      "y1": 206.0,
      "x2": 228.0,
      "y2": 114.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_front_top",
      "x1": 228.0,
      "y1": 114.0,
      "x2": 76.0,
      "y2": 114.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_front_left",
      "x1": 76.0,
      "y1": 114.0,
      "x2": 76.0,
      "y2": 206.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_top_left",
      "x1": 76.0,
      "y1": 114.0,
      "x2": 128.0,
      "y2": 70.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_top_right",
      "x1": 228.0,
      "y1": 114.0,
      "x2": 280.0,
      "y2": 70.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_back_top",
      "x1": 128.0,
      "y1": 70.0,
      "x2": 280.0,
      "y2": 70.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_bottom_right",
      "x1": 228.0,
      "y1": 206.0,
      "x2": 280.0,
      "y2": 162.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_back_right",
      "x1": 280.0,
      "y1": 162.0,
      "x2": 280.0,
      "y2": 70.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    }
  ],
  "markers": [],
  "labels": [
    {
      "id": "lbl_length",
      "x": 152.0,
      "y": 228.0,
      "text": "11 cm",
      "role": "dimension",
      "labelHalo": true
    },
    {
      "id": "lbl_breadth",
      "x": 298.0,
      "y": 200.0,
      "text": "5 cm",
      "role": "dimension",
      "labelHalo": true
    },
    {
      "id": "lbl_height",
      "x": 326.0,
      "y": 116.0,
      "text": "7 cm",
      "role": "dimension",
      "labelHalo": true
    }
  ],
  "altText": "3D diagram of a rectangular prism with length 11 cm, breadth 5 cm, and height 7 cm showing three dashed hidden back edges."
}
```

- **Wrong**: Counting only the $3$ visible faces or $9$ solid edges on this rectangular prism ($11\text{ cm} \times 5\text{ cm} \times 7\text{ cm}$).
- **Correct**: Include the bottom, back, and left faces plus the $3$ dashed back edges: a rectangular prism always has $F = 6$ faces, $V = 8$ vertices, and $E = 12$ edges.

### Trap 2: Applying Euler's Formula to Curved Non-Polyhedra
Learners sometimes try to plug a cylinder or sphere into $F + V - E = 2$ or forget the constant $2$ (writing $F + V = E$).

```solid-diagram
{
  "version": "1.0",
  "kind": "solid",
  "viewBox": {
    "width": 400,
    "height": 260
  },
  "scene": "solid_3d",
  "solidType": "cylinder",
  "notToScale": true,
  "faces": [
    {
      "id": "face_body",
      "points": [
        {
          "x": 110.0,
          "y": 68.0
        },
        {
          "x": 242.0,
          "y": 68.0
        },
        {
          "x": 242.0,
          "y": 206.0
        },
        {
          "x": 110.0,
          "y": 206.0
        }
      ],
      "fillRole": "front",
      "opacity": 0.28
    }
  ],
  "ellipses": [
    {
      "id": "ellipse_bottom",
      "cx": 176.0,
      "cy": 206.0,
      "rx": 66.0,
      "ry": 21.0,
      "fillRole": "base",
      "strokeStyle": "front_solid_back_dashed",
      "strokeRole": "primary"
    },
    {
      "id": "ellipse_top",
      "cx": 176.0,
      "cy": 68.0,
      "rx": 66.0,
      "ry": 21.0,
      "fillRole": "top",
      "strokeStyle": "solid",
      "strokeRole": "primary"
    }
  ],
  "edges": [
    {
      "id": "edge_left",
      "x1": 110.0,
      "y1": 68.0,
      "x2": 110.0,
      "y2": 206.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_right",
      "x1": 242.0,
      "y1": 68.0,
      "x2": 242.0,
      "y2": 206.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "ext_h_top",
      "x1": 248.0,
      "y1": 68.0,
      "x2": 266.0,
      "y2": 68.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "ext_h_bot",
      "x1": 248.0,
      "y1": 206.0,
      "x2": 266.0,
      "y2": 206.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "dim_height",
      "x1": 260.0,
      "y1": 68.0,
      "x2": 260.0,
      "y2": 206.0,
      "style": "dimension",
      "strokeRole": "accent",
      "arrows": "both",
      "tickMarks": 0
    },
    {
      "id": "dim_radius",
      "x1": 176.0,
      "y1": 68.0,
      "x2": 242.0,
      "y2": 68.0,
      "style": "solid",
      "strokeRole": "accent",
      "arrows": "none",
      "tickMarks": 0
    }
  ],
  "markers": [
    {
      "id": "marker_top_centre",
      "kind": "dot",
      "x": 176.0,
      "y": 68.0,
      "size": 3.2
    }
  ],
  "labels": [
    {
      "id": "lbl_radius",
      "x": 210.32,
      "y": 25.0,
      "text": "r = 4 cm",
      "role": "dimension",
      "labelHalo": true,
      "leaderTo": {
        "x": 209.0,
        "y": 68.0
      }
    },
    {
      "id": "lbl_height",
      "x": 320.0,
      "y": 137.0,
      "text": "h = 9 cm",
      "role": "dimension",
      "labelHalo": true
    }
  ],
  "altText": "3D diagram of a closed cylinder with radius 4 cm and height 9 cm illustrating a non-polyhedron with a curved surface."
}
```

- **Wrong**: Claiming that a closed cylinder ($r = 4\text{ cm}$, $h = 9\text{ cm}$) is a polyhedron because it has two flat circular ends, or using $F + V = E$ for polyhedra.
- **Correct**: Cylinders and spheres have curved surfaces, so they are **non-polyhedra** and Euler's formula does **not** apply to them. For convex polyhedra, always keep the constant $2$: $F + V - E = 2$.

### Trap 3: Confusing Prism and Pyramid Formulas (or Stopping at $n$)
Prisms have **two** bases and rectangular lateral faces ($F = n + 2$, $V = 2n$, $E = 3n$), whereas pyramids have **one** base and triangular lateral faces meeting at an apex ($F = n + 1$, $V = n + 1$, $E = 2n$).

```solid-diagram
{
  "version": "1.0",
  "kind": "solid",
  "viewBox": {
    "width": 400,
    "height": 260
  },
  "scene": "solid_3d",
  "solidType": "triangular_pyramid",
  "notToScale": true,
  "faces": [
    {
      "id": "face_front_left",
      "points": [
        {
          "x": 108.0,
          "y": 198.0
        },
        {
          "x": 224.0,
          "y": 218.0
        },
        {
          "x": 202.0,
          "y": 44.0
        }
      ],
      "fillRole": "front"
    },
    {
      "id": "face_front_right",
      "points": [
        {
          "x": 224.0,
          "y": 218.0
        },
        {
          "x": 294.0,
          "y": 166.0
        },
        {
          "x": 202.0,
          "y": 44.0
        }
      ],
      "fillRole": "side"
    }
  ],
  "ellipses": [],
  "edges": [
    {
      "id": "edge_hidden_back",
      "x1": 108.0,
      "y1": 198.0,
      "x2": 294.0,
      "y2": 166.0,
      "style": "dashed",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_front_left_base",
      "x1": 108.0,
      "y1": 198.0,
      "x2": 224.0,
      "y2": 218.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_front_right_base",
      "x1": 224.0,
      "y1": 218.0,
      "x2": 294.0,
      "y2": 166.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_left_slant",
      "x1": 108.0,
      "y1": 198.0,
      "x2": 202.0,
      "y2": 44.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_front_slant",
      "x1": 224.0,
      "y1": 218.0,
      "x2": 202.0,
      "y2": 44.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_right_slant",
      "x1": 294.0,
      "y1": 166.0,
      "x2": 202.0,
      "y2": 44.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    }
  ],
  "markers": [],
  "labels": [
    {
      "id": "lbl_edge",
      "x": 148.0,
      "y": 232.0,
      "text": "7 cm",
      "role": "dimension",
      "labelHalo": true
    }
  ],
  "altText": "3D diagram of a triangular-based pyramid (tetrahedron) with edge 7 cm showing one dashed hidden back edge."
}
```

- **Wrong**: Saying a triangular-based pyramid (tetrahedron, $n = 3$) has $9$ edges ($3 \times 3$) or $5$ faces ($3 + 2$) — those are the formulas for a triangular **prism**!
- **Correct**: For a triangular-based pyramid ($n = 3$), use the pyramid formulas: $F$ equals $3 + 1$ ($4$ faces), $V$ equals $3 + 1$ ($4$ vertices), and $E$ equals $2 \times 3$ ($6$ edges).
