# 2D Nets of 3D Objects

## Why This Matters
Cardboard cereal boxes, cylindrical tin cans, and triangular chocolate packages all start as flat sheets cut into **2D nets** before being folded into 3D containers. Visualising how a 2D net folds into a 3D solid—and connecting the net's edge lengths to the solid's 3D dimensions—prepares you directly to calculate **surface area** in Grade 9 Measurement.

---

## Key Vocabulary

- **2D Net**: A flat, connected two-dimensional pattern of shapes that folds along interior fold lines (without overlapping) to form a 3D solid.
- **Fold Line (Crease)**: A dashed interior line inside a net where two adjacent faces bend to form an edge of the 3D solid.
- **Cut Edge (Outer Perimeter)**: A solid exterior boundary line of a net that meets another outer edge when folded.
- **Congruent Faces**: Two faces that have the exact same shape and dimensions (for example, opposite faces of a rectangular prism or the two circular bases of a closed cylinder).
- **Closed Container vs Open-Top Container**: A closed cylinder net includes **$2$ circular bases** (top and bottom), whereas an open-top cylinder net includes only **$1$ circular base**.
- **Circumference ($C$)**: The distance around a circle, $C = 2\pi r$ (or $\pi d$). In a cylinder net, the length of the curved-surface rectangle equals the base circumference.

---

## Core Concepts and Rules

### 1. Component 2D Shapes of Common 3D Nets
Every 3D solid unfolds into a specific set of flat 2D shapes:

| 3D Object | Exact 2D Shapes in Its Net | Interior Fold Lines |
| :--- | :--- | :--- |
| Closed right circular cylinder | $2$ congruent circles and $1$ rectangle | $2$ contact curves |
| Open-top cylinder | $1$ circle and $1$ rectangle | $1$ contact curve |
| Cube | $6$ congruent squares | $5$ dashed fold lines |
| Rectangular prism (cuboid) | $6$ rectangles ($3$ congruent opposite pairs) | $5$ dashed fold lines |
| Right triangular prism | $2$ congruent triangles and $3$ rectangles | $4$ dashed fold lines |
| Square-based pyramid | $1$ square and $4$ congruent isosceles triangles | $4$ dashed fold lines |
| Triangular-based pyramid (tetrahedron) | $4$ congruent triangles | $3$ dashed fold lines |

### 2. Testing Whether a 2D Net Is Valid
Having the right number of shapes is **not enough**. A valid net must satisfy two geometric checks:
1. **No overlapping faces**: When folded at $90^\circ$ (or the required fold angle between adjoining faces), no two faces may land in the same 3D position.
2. **No uncovered gap**: Every face of the target closed 3D solid must be covered.

- **Cube net rule**: Any $6$-square arrangement that contains a **$2 \times 2$ square block** (such as a $2 \times 3$ rectangle) is **invalid**—faces collide and leave an open side. Valid cube nets include the **cross**, **T-shape**, and **staircase** patterns (there are $11$ valid cube nets in total).
- **Closed cylinder net rule**: The two congruent circles must be attached to **opposite** sides of the rectangle. Putting both circles on the **same** side causes them to overlap at one end while leaving the opposite end open.

### 3. Connecting 2D Net Dimensions to 3D Solid Dimensions
- **Matching joined edges**: Any two outer edges that glue together during folding must have the **exact same length**.
- **Cylinder net rectangle**:
  - Width of the rectangle equals the cylinder's perpendicular **height** ($h$).
  - Length of the rectangle equals the circular base's **circumference**:
    $$L = 2\pi r$$
- **Rectangular prism net**:
  - The $4$-face horizontal central strip alternates breadth and length ($b, l, b, l$), so its total horizontal span is:
    $$W = 2(l + b)$$
  - The vertical span across the top flap, central wall, and bottom flap ($b, h, b$) is:
    $$H_{\text{net}} = h + 2b$$

---

## Worked Example 1: Matching a 2D Net to Its 3D Solid
Examine the 2D net shown below (triangle base $7\text{ cm}$ and rectangle length $11\text{ cm}$). Identify the 3D solid it folds into and list its component 2D shapes.

```solid-diagram
{
  "version": "1.0",
  "kind": "solid",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "scene": "net_2d",
  "solidType": "triangular_prism",
  "notToScale": true,
  "faces": [
    {
      "id": "face_rect_1",
      "points": [
        {
          "x": 104.0,
          "y": 82.0
        },
        {
          "x": 172.0,
          "y": 82.0
        },
        {
          "x": 172.0,
          "y": 178.0
        },
        {
          "x": 104.0,
          "y": 178.0
        }
      ],
      "fillRole": "net"
    },
    {
      "id": "face_rect_2",
      "points": [
        {
          "x": 172.0,
          "y": 82.0
        },
        {
          "x": 240.0,
          "y": 82.0
        },
        {
          "x": 240.0,
          "y": 178.0
        },
        {
          "x": 172.0,
          "y": 178.0
        }
      ],
      "fillRole": "base"
    },
    {
      "id": "face_rect_3",
      "points": [
        {
          "x": 240.0,
          "y": 82.0
        },
        {
          "x": 308.0,
          "y": 82.0
        },
        {
          "x": 308.0,
          "y": 178.0
        },
        {
          "x": 240.0,
          "y": 178.0
        }
      ],
      "fillRole": "net"
    },
    {
      "id": "face_tri_top",
      "points": [
        {
          "x": 172.0,
          "y": 82.0
        },
        {
          "x": 240.0,
          "y": 82.0
        },
        {
          "x": 206.0,
          "y": 23.11
        }
      ],
      "fillRole": "net"
    },
    {
      "id": "face_tri_bot",
      "points": [
        {
          "x": 172.0,
          "y": 178.0
        },
        {
          "x": 240.0,
          "y": 178.0
        },
        {
          "x": 206.0,
          "y": 236.89
        }
      ],
      "fillRole": "net"
    }
  ],
  "ellipses": [],
  "edges": [
    {
      "id": "outer_tl",
      "x1": 104.0,
      "y1": 82.0,
      "x2": 172.0,
      "y2": 82.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "outer_tri_tl",
      "x1": 172.0,
      "y1": 82.0,
      "x2": 206.0,
      "y2": 23.11,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 1
    },
    {
      "id": "outer_tri_tr",
      "x1": 240.0,
      "y1": 82.0,
      "x2": 206.0,
      "y2": 23.11,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 1
    },
    {
      "id": "outer_tr",
      "x1": 240.0,
      "y1": 82.0,
      "x2": 308.0,
      "y2": 82.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "outer_right",
      "x1": 308.0,
      "y1": 82.0,
      "x2": 308.0,
      "y2": 178.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "outer_br",
      "x1": 308.0,
      "y1": 178.0,
      "x2": 240.0,
      "y2": 178.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "outer_tri_br",
      "x1": 240.0,
      "y1": 178.0,
      "x2": 206.0,
      "y2": 236.89,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 1
    },
    {
      "id": "outer_tri_bl",
      "x1": 172.0,
      "y1": 178.0,
      "x2": 206.0,
      "y2": 236.89,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 1
    },
    {
      "id": "outer_bl",
      "x1": 172.0,
      "y1": 178.0,
      "x2": 104.0,
      "y2": 178.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "outer_left",
      "x1": 104.0,
      "y1": 178.0,
      "x2": 104.0,
      "y2": 82.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "fold_v1",
      "x1": 172.0,
      "y1": 82.0,
      "x2": 172.0,
      "y2": 178.0,
      "style": "fold",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "fold_v2",
      "x1": 240.0,
      "y1": 82.0,
      "x2": 240.0,
      "y2": 178.0,
      "style": "fold",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "fold_top_tri",
      "x1": 172.0,
      "y1": 82.0,
      "x2": 240.0,
      "y2": 82.0,
      "style": "fold",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "fold_bot_tri",
      "x1": 172.0,
      "y1": 178.0,
      "x2": 240.0,
      "y2": 178.0,
      "style": "fold",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    }
  ],
  "markers": [],
  "labels": [
    {
      "id": "lbl_base",
      "x": 138.0,
      "y": 60.0,
      "text": "7 cm",
      "role": "dimension",
      "labelHalo": true,
      "leaderTo": {
        "x": 138.0,
        "y": 82.0
      }
    },
    {
      "id": "lbl_length",
      "x": 354.0,
      "y": 130.0,
      "text": "11 cm",
      "role": "dimension",
      "labelHalo": true
    }
  ],
  "altText": "2D net of a right triangular prism showing three rectangular side faces and two congruent triangular end flaps with base 7 cm and length 11 cm."
}
```

**Solution:**
1. Count the 2D shapes in the net: **$3$ side-by-side rectangles** and **$2$ congruent triangular end flaps** on opposite edges of the middle rectangle.
2. Visualise folding along the $4$ dashed interior fold lines: the $3$ rectangles wrap around the three edges of each triangle, and the $2$ triangles form two parallel congruent bases.
3. Therefore, this net folds into a **right triangular prism**.

---

## Worked Example 2: Analysing a Square-Based Pyramid Net
Examine the 2D net shown with central square edge $9\text{ cm}$ and triangular face altitude $s = 13\text{ cm}$. Count the faces of each type and describe how the net folds.

```solid-diagram
{
  "version": "1.0",
  "kind": "solid",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "scene": "net_2d",
  "solidType": "square_pyramid",
  "notToScale": true,
  "faces": [
    {
      "id": "face_square_base",
      "points": [
        {
          "x": 170.0,
          "y": 96.0
        },
        {
          "x": 238.0,
          "y": 96.0
        },
        {
          "x": 238.0,
          "y": 164.0
        },
        {
          "x": 170.0,
          "y": 164.0
        }
      ],
      "fillRole": "base"
    },
    {
      "id": "face_tri_top",
      "points": [
        {
          "x": 170.0,
          "y": 96.0
        },
        {
          "x": 238.0,
          "y": 96.0
        },
        {
          "x": 204.0,
          "y": 30.0
        }
      ],
      "fillRole": "net"
    },
    {
      "id": "face_tri_right",
      "points": [
        {
          "x": 238.0,
          "y": 96.0
        },
        {
          "x": 238.0,
          "y": 164.0
        },
        {
          "x": 304.0,
          "y": 130.0
        }
      ],
      "fillRole": "net"
    },
    {
      "id": "face_tri_bot",
      "points": [
        {
          "x": 238.0,
          "y": 164.0
        },
        {
          "x": 170.0,
          "y": 164.0
        },
        {
          "x": 204.0,
          "y": 230.0
        }
      ],
      "fillRole": "net"
    },
    {
      "id": "face_tri_left",
      "points": [
        {
          "x": 170.0,
          "y": 164.0
        },
        {
          "x": 170.0,
          "y": 96.0
        },
        {
          "x": 104.0,
          "y": 130.0
        }
      ],
      "fillRole": "net"
    }
  ],
  "ellipses": [],
  "edges": [
    {
      "id": "fold_top",
      "x1": 170.0,
      "y1": 96.0,
      "x2": 238.0,
      "y2": 96.0,
      "style": "fold",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "fold_right",
      "x1": 238.0,
      "y1": 96.0,
      "x2": 238.0,
      "y2": 164.0,
      "style": "fold",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "fold_bot",
      "x1": 238.0,
      "y1": 164.0,
      "x2": 170.0,
      "y2": 164.0,
      "style": "fold",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "fold_left",
      "x1": 170.0,
      "y1": 164.0,
      "x2": 170.0,
      "y2": 96.0,
      "style": "fold",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "outer_tl",
      "x1": 170.0,
      "y1": 96.0,
      "x2": 204.0,
      "y2": 30.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 1
    },
    {
      "id": "outer_tr",
      "x1": 238.0,
      "y1": 96.0,
      "x2": 204.0,
      "y2": 30.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 1
    },
    {
      "id": "outer_rt",
      "x1": 238.0,
      "y1": 96.0,
      "x2": 304.0,
      "y2": 130.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 1
    },
    {
      "id": "outer_rb",
      "x1": 238.0,
      "y1": 164.0,
      "x2": 304.0,
      "y2": 130.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 1
    },
    {
      "id": "outer_br",
      "x1": 238.0,
      "y1": 164.0,
      "x2": 204.0,
      "y2": 230.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 1
    },
    {
      "id": "outer_bl",
      "x1": 170.0,
      "y1": 164.0,
      "x2": 204.0,
      "y2": 230.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 1
    },
    {
      "id": "outer_lb",
      "x1": 170.0,
      "y1": 164.0,
      "x2": 104.0,
      "y2": 130.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 1
    },
    {
      "id": "outer_lt",
      "x1": 170.0,
      "y1": 96.0,
      "x2": 104.0,
      "y2": 130.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 1
    },
    {
      "id": "edge_slant_alt",
      "x1": 238.0,
      "y1": 130.0,
      "x2": 304.0,
      "y2": 130.0,
      "style": "dashed",
      "strokeRole": "accent",
      "arrows": "none",
      "tickMarks": 0
    }
  ],
  "markers": [
    {
      "id": "marker_slant_ra",
      "kind": "right_angle",
      "x": 238.0,
      "y": 130.0,
      "dx1": 1.0,
      "dy1": 0.0,
      "dx2": 0.0,
      "dy2": -1.0,
      "size": 8.0
    }
  ],
  "labels": [
    {
      "id": "lbl_base",
      "x": 106.0,
      "y": 214.0,
      "text": "base = 9 cm",
      "role": "dimension",
      "labelHalo": true,
      "leaderTo": {
        "x": 204.0,
        "y": 164.0
      },
      "fontSize": 11.5
    },
    {
      "id": "lbl_slant",
      "x": 354.0,
      "y": 92.0,
      "text": "s = 13 cm",
      "role": "dimension",
      "labelHalo": true,
      "leaderTo": {
        "x": 271.0,
        "y": 130.0
      }
    }
  ],
  "altText": "2D net of a square-based pyramid showing a central square base of 9 cm and four congruent isosceles triangles with slant height 13 cm."
}
```

**Solution:**
1. Identify the central shaded polygon: **$1$ square base** of side $9\text{ cm}$.
2. Count the radiating flaps: **$4$ congruent isosceles triangles** attached along the $4$ dashed edges of the square.
3. Total faces: $1 + 4$ gives $5$ faces in total. When folded upward, the tips of all $4$ triangles meet at a single top **apex**, and $s = 13\text{ cm}$ becomes the **slant height** of each triangular face.

---

## Worked Example 3: Verifying a Valid Staircase Cube Net
Determine whether the staircase pattern of $6$ congruent squares shown below folds into a closed cube.

```solid-diagram
{
  "version": "1.0",
  "kind": "solid",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "scene": "net_2d",
  "solidType": "cube",
  "notToScale": true,
  "faces": [
    {
      "id": "face_sq_0",
      "points": [
        {
          "x": 94.0,
          "y": 43.0
        },
        {
          "x": 152.0,
          "y": 43.0
        },
        {
          "x": 152.0,
          "y": 101.0
        },
        {
          "x": 94.0,
          "y": 101.0
        }
      ],
      "fillRole": "net"
    },
    {
      "id": "face_sq_1",
      "points": [
        {
          "x": 152.0,
          "y": 43.0
        },
        {
          "x": 210.0,
          "y": 43.0
        },
        {
          "x": 210.0,
          "y": 101.0
        },
        {
          "x": 152.0,
          "y": 101.0
        }
      ],
      "fillRole": "net"
    },
    {
      "id": "face_sq_2",
      "points": [
        {
          "x": 152.0,
          "y": 101.0
        },
        {
          "x": 210.0,
          "y": 101.0
        },
        {
          "x": 210.0,
          "y": 159.0
        },
        {
          "x": 152.0,
          "y": 159.0
        }
      ],
      "fillRole": "net"
    },
    {
      "id": "face_sq_3",
      "points": [
        {
          "x": 210.0,
          "y": 101.0
        },
        {
          "x": 268.0,
          "y": 101.0
        },
        {
          "x": 268.0,
          "y": 159.0
        },
        {
          "x": 210.0,
          "y": 159.0
        }
      ],
      "fillRole": "net"
    },
    {
      "id": "face_sq_4",
      "points": [
        {
          "x": 210.0,
          "y": 159.0
        },
        {
          "x": 268.0,
          "y": 159.0
        },
        {
          "x": 268.0,
          "y": 217.0
        },
        {
          "x": 210.0,
          "y": 217.0
        }
      ],
      "fillRole": "net"
    },
    {
      "id": "face_sq_5",
      "points": [
        {
          "x": 268.0,
          "y": 159.0
        },
        {
          "x": 326.0,
          "y": 159.0
        },
        {
          "x": 326.0,
          "y": 217.0
        },
        {
          "x": 268.0,
          "y": 217.0
        }
      ],
      "fillRole": "net"
    }
  ],
  "ellipses": [],
  "edges": [
    {
      "id": "edge_outer_0",
      "x1": 94.0,
      "y1": 43.0,
      "x2": 94.0,
      "y2": 101.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_outer_1",
      "x1": 94.0,
      "y1": 43.0,
      "x2": 152.0,
      "y2": 43.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_outer_2",
      "x1": 94.0,
      "y1": 101.0,
      "x2": 152.0,
      "y2": 101.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_fold_3",
      "x1": 152.0,
      "y1": 43.0,
      "x2": 152.0,
      "y2": 101.0,
      "style": "fold",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_outer_4",
      "x1": 152.0,
      "y1": 43.0,
      "x2": 210.0,
      "y2": 43.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_outer_5",
      "x1": 152.0,
      "y1": 101.0,
      "x2": 152.0,
      "y2": 159.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_fold_6",
      "x1": 152.0,
      "y1": 101.0,
      "x2": 210.0,
      "y2": 101.0,
      "style": "fold",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_outer_7",
      "x1": 152.0,
      "y1": 159.0,
      "x2": 210.0,
      "y2": 159.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_outer_8",
      "x1": 210.0,
      "y1": 43.0,
      "x2": 210.0,
      "y2": 101.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_fold_9",
      "x1": 210.0,
      "y1": 101.0,
      "x2": 210.0,
      "y2": 159.0,
      "style": "fold",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_outer_10",
      "x1": 210.0,
      "y1": 101.0,
      "x2": 268.0,
      "y2": 101.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_outer_11",
      "x1": 210.0,
      "y1": 159.0,
      "x2": 210.0,
      "y2": 217.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_fold_12",
      "x1": 210.0,
      "y1": 159.0,
      "x2": 268.0,
      "y2": 159.0,
      "style": "fold",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_outer_13",
      "x1": 210.0,
      "y1": 217.0,
      "x2": 268.0,
      "y2": 217.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_outer_14",
      "x1": 268.0,
      "y1": 101.0,
      "x2": 268.0,
      "y2": 159.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_fold_15",
      "x1": 268.0,
      "y1": 159.0,
      "x2": 268.0,
      "y2": 217.0,
      "style": "fold",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_outer_16",
      "x1": 268.0,
      "y1": 159.0,
      "x2": 326.0,
      "y2": 159.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_outer_17",
      "x1": 268.0,
      "y1": 217.0,
      "x2": 326.0,
      "y2": 217.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_outer_18",
      "x1": 326.0,
      "y1": 159.0,
      "x2": 326.0,
      "y2": 217.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    }
  ],
  "markers": [],
  "labels": [],
  "altText": "Valid staircase 2D net of a cube consisting of 6 congruent squares with dashed interior fold lines."
}
```

**Solution:**
1. Count the squares: there are $6$ congruent squares joined by $5$ dashed interior fold lines.
2. Check for forbidden $2 \times 2$ clusters: no four squares share an interior corner.
3. Visualise folding each step at $90^\circ$: each square rotates onto a distinct side of the cube without overlap. Therefore, the staircase pattern is a **valid cube net**.

---

## Worked Example 4: Connecting Net Dimensions to a 3D Cylinder and Prism
**(a)** An open-top cylindrical tin has base radius $r = 5\text{ cm}$ and height $h = 13\text{ cm}$. Calculate the length $L$ of the curved-surface rectangle in its 2D net (rounded to $2$ decimal places).

```solid-diagram
{
  "version": "1.0",
  "kind": "solid",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "scene": "net_2d",
  "solidType": "cylinder",
  "notToScale": true,
  "faces": [
    {
      "id": "face_curved_rect",
      "points": [
        {
          "x": 104.0,
          "y": 114.0
        },
        {
          "x": 296.0,
          "y": 114.0
        },
        {
          "x": 296.0,
          "y": 184.0
        },
        {
          "x": 104.0,
          "y": 184.0
        }
      ],
      "fillRole": "net"
    }
  ],
  "ellipses": [
    {
      "id": "circle_base_1",
      "cx": 200.0,
      "cy": 80.0,
      "rx": 34.0,
      "ry": 34.0,
      "fillRole": "base",
      "strokeStyle": "solid",
      "strokeRole": "primary"
    }
  ],
  "edges": [
    {
      "id": "rect_top",
      "x1": 104.0,
      "y1": 114.0,
      "x2": 296.0,
      "y2": 114.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "rect_right",
      "x1": 296.0,
      "y1": 114.0,
      "x2": 296.0,
      "y2": 184.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "rect_bot",
      "x1": 296.0,
      "y1": 184.0,
      "x2": 104.0,
      "y2": 184.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "rect_left",
      "x1": 104.0,
      "y1": 184.0,
      "x2": 104.0,
      "y2": 114.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_radius",
      "x1": 200.0,
      "y1": 80.0,
      "x2": 234.0,
      "y2": 80.0,
      "style": "solid",
      "strokeRole": "accent",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "ext_h_top",
      "x1": 304.0,
      "y1": 114.0,
      "x2": 318.0,
      "y2": 114.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "ext_h_bot",
      "x1": 304.0,
      "y1": 184.0,
      "x2": 318.0,
      "y2": 184.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "dim_height",
      "x1": 312.0,
      "y1": 114.0,
      "x2": 312.0,
      "y2": 184.0,
      "style": "dimension",
      "strokeRole": "accent",
      "arrows": "both",
      "tickMarks": 0
    },
    {
      "id": "dim_circumference",
      "x1": 106.0,
      "y1": 149.0,
      "x2": 294.0,
      "y2": 149.0,
      "style": "dimension",
      "strokeRole": "accent",
      "arrows": "both",
      "tickMarks": 0
    }
  ],
  "markers": [
    {
      "id": "marker_rad_centre",
      "kind": "dot",
      "x": 200.0,
      "y": 80.0,
      "size": 3.2
    }
  ],
  "labels": [
    {
      "id": "lbl_radius",
      "x": 302.0,
      "y": 74.0,
      "text": "r = 5 cm",
      "role": "dimension",
      "labelHalo": true,
      "leaderTo": {
        "x": 218.7,
        "y": 80.0
      }
    },
    {
      "id": "lbl_height",
      "x": 362.0,
      "y": 149.0,
      "text": "h = 13 cm",
      "role": "dimension",
      "labelHalo": true
    },
    {
      "id": "lbl_circumference",
      "x": 200.0,
      "y": 149.0,
      "text": "length = 2πr",
      "role": "dimension",
      "labelHalo": true,
      "fontSize": 12.0
    }
  ],
  "altText": "2D net of an open-top cylinder showing one circular base of radius 5 cm and a central rectangle of height 13 cm and length 2πr."
}
```

**(b)** A rectangular prism net has length $l = 11\text{ cm}$, breadth $b = 5\text{ cm}$, and height $h = 7\text{ cm}$. Calculate the total horizontal span $W$ of its $4$-face central strip.

```solid-diagram
{
  "version": "1.0",
  "kind": "solid",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "scene": "net_2d",
  "solidType": "rectangular_prism",
  "notToScale": true,
  "faces": [
    {
      "id": "face_left_side",
      "points": [
        {
          "x": 48.0,
          "y": 98.0
        },
        {
          "x": 98.0,
          "y": 98.0
        },
        {
          "x": 98.0,
          "y": 160.0
        },
        {
          "x": 48.0,
          "y": 160.0
        }
      ],
      "fillRole": "net"
    },
    {
      "id": "face_base",
      "points": [
        {
          "x": 98.0,
          "y": 98.0
        },
        {
          "x": 186.0,
          "y": 98.0
        },
        {
          "x": 186.0,
          "y": 160.0
        },
        {
          "x": 98.0,
          "y": 160.0
        }
      ],
      "fillRole": "base"
    },
    {
      "id": "face_right_side",
      "points": [
        {
          "x": 186.0,
          "y": 98.0
        },
        {
          "x": 236.0,
          "y": 98.0
        },
        {
          "x": 236.0,
          "y": 160.0
        },
        {
          "x": 186.0,
          "y": 160.0
        }
      ],
      "fillRole": "net"
    },
    {
      "id": "face_top_cover",
      "points": [
        {
          "x": 236.0,
          "y": 98.0
        },
        {
          "x": 324.0,
          "y": 98.0
        },
        {
          "x": 324.0,
          "y": 160.0
        },
        {
          "x": 236.0,
          "y": 160.0
        }
      ],
      "fillRole": "net"
    },
    {
      "id": "face_back_flap",
      "points": [
        {
          "x": 98.0,
          "y": 48.0
        },
        {
          "x": 186.0,
          "y": 48.0
        },
        {
          "x": 186.0,
          "y": 98.0
        },
        {
          "x": 98.0,
          "y": 98.0
        }
      ],
      "fillRole": "net"
    },
    {
      "id": "face_front_flap",
      "points": [
        {
          "x": 98.0,
          "y": 160.0
        },
        {
          "x": 186.0,
          "y": 160.0
        },
        {
          "x": 186.0,
          "y": 210.0
        },
        {
          "x": 98.0,
          "y": 210.0
        }
      ],
      "fillRole": "net"
    }
  ],
  "ellipses": [],
  "edges": [
    {
      "id": "outer_1",
      "x1": 48.0,
      "y1": 98.0,
      "x2": 98.0,
      "y2": 98.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "outer_2",
      "x1": 98.0,
      "y1": 98.0,
      "x2": 98.0,
      "y2": 48.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "outer_3",
      "x1": 98.0,
      "y1": 48.0,
      "x2": 186.0,
      "y2": 48.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "outer_4",
      "x1": 186.0,
      "y1": 48.0,
      "x2": 186.0,
      "y2": 98.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "outer_5",
      "x1": 186.0,
      "y1": 98.0,
      "x2": 324.0,
      "y2": 98.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "outer_6",
      "x1": 324.0,
      "y1": 98.0,
      "x2": 324.0,
      "y2": 160.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "outer_7",
      "x1": 324.0,
      "y1": 160.0,
      "x2": 186.0,
      "y2": 160.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "outer_8",
      "x1": 186.0,
      "y1": 160.0,
      "x2": 186.0,
      "y2": 210.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "outer_9",
      "x1": 186.0,
      "y1": 210.0,
      "x2": 98.0,
      "y2": 210.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "outer_10",
      "x1": 98.0,
      "y1": 210.0,
      "x2": 98.0,
      "y2": 160.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "outer_11",
      "x1": 98.0,
      "y1": 160.0,
      "x2": 48.0,
      "y2": 160.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "outer_12",
      "x1": 48.0,
      "y1": 160.0,
      "x2": 48.0,
      "y2": 98.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "fold_1",
      "x1": 98.0,
      "y1": 98.0,
      "x2": 98.0,
      "y2": 160.0,
      "style": "fold",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "fold_2",
      "x1": 186.0,
      "y1": 98.0,
      "x2": 186.0,
      "y2": 160.0,
      "style": "fold",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "fold_3",
      "x1": 236.0,
      "y1": 98.0,
      "x2": 236.0,
      "y2": 160.0,
      "style": "fold",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "fold_4",
      "x1": 98.0,
      "y1": 98.0,
      "x2": 186.0,
      "y2": 98.0,
      "style": "fold",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "fold_5",
      "x1": 98.0,
      "y1": 160.0,
      "x2": 186.0,
      "y2": 160.0,
      "style": "fold",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    }
  ],
  "markers": [],
  "labels": [
    {
      "id": "lbl_length",
      "x": 142.0,
      "y": 230.0,
      "text": "11 cm",
      "role": "dimension",
      "labelHalo": true
    },
    {
      "id": "lbl_breadth",
      "x": 73.0,
      "y": 76.0,
      "text": "5 cm",
      "role": "dimension",
      "labelHalo": true,
      "leaderTo": {
        "x": 73.0,
        "y": 98.0
      }
    },
    {
      "id": "lbl_height",
      "x": 368.0,
      "y": 129.0,
      "text": "7 cm",
      "role": "dimension",
      "labelHalo": true
    }
  ],
  "altText": "2D net of a rectangular prism showing six rectangles with length 11 cm, breadth 5 cm, and height 7 cm."
}
```

**Solution:**
1. **(a)** Because the net shows an **open-top** cylinder, there is only $1$ circular base. The rectangle wraps once around the circular rim, so its length equals the circumference $C = 2\pi r$:
   $$L = 2\pi r$$
   $$L = 2 \times \pi \times 5$$
   $$L = 10\pi$$
   $$L \approx 31{,}42\text{ cm}$$
2. **(b)** Along the central strip of the rectangular prism net, the four faces alternate $b$, $l$, $b$, $l$:
   $$W = 2(l + b)$$
   $$W = 2(11 + 5)$$
   $$W = 2 \times 16$$
   $$W = 32\text{ cm}$$

---

## Watch Out: Common Mistakes

### Trap 1: Assuming Any $6$ Squares Fold Into a Cube
A $2 \times 3$ rectangular grid contains $6$ congruent squares, so learners often assume it is a valid cube net.

```solid-diagram
{
  "version": "1.0",
  "kind": "solid",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "scene": "net_2d",
  "solidType": "cube",
  "notToScale": true,
  "faces": [
    {
      "id": "face_sq_0",
      "points": [
        {
          "x": 114.0,
          "y": 66.0
        },
        {
          "x": 178.0,
          "y": 66.0
        },
        {
          "x": 178.0,
          "y": 130.0
        },
        {
          "x": 114.0,
          "y": 130.0
        }
      ],
      "fillRole": "net"
    },
    {
      "id": "face_sq_1",
      "points": [
        {
          "x": 178.0,
          "y": 66.0
        },
        {
          "x": 242.0,
          "y": 66.0
        },
        {
          "x": 242.0,
          "y": 130.0
        },
        {
          "x": 178.0,
          "y": 130.0
        }
      ],
      "fillRole": "net"
    },
    {
      "id": "face_sq_2",
      "points": [
        {
          "x": 242.0,
          "y": 66.0
        },
        {
          "x": 306.0,
          "y": 66.0
        },
        {
          "x": 306.0,
          "y": 130.0
        },
        {
          "x": 242.0,
          "y": 130.0
        }
      ],
      "fillRole": "net"
    },
    {
      "id": "face_sq_3",
      "points": [
        {
          "x": 114.0,
          "y": 130.0
        },
        {
          "x": 178.0,
          "y": 130.0
        },
        {
          "x": 178.0,
          "y": 194.0
        },
        {
          "x": 114.0,
          "y": 194.0
        }
      ],
      "fillRole": "net"
    },
    {
      "id": "face_sq_4",
      "points": [
        {
          "x": 178.0,
          "y": 130.0
        },
        {
          "x": 242.0,
          "y": 130.0
        },
        {
          "x": 242.0,
          "y": 194.0
        },
        {
          "x": 178.0,
          "y": 194.0
        }
      ],
      "fillRole": "net"
    },
    {
      "id": "face_sq_5",
      "points": [
        {
          "x": 242.0,
          "y": 130.0
        },
        {
          "x": 306.0,
          "y": 130.0
        },
        {
          "x": 306.0,
          "y": 194.0
        },
        {
          "x": 242.0,
          "y": 194.0
        }
      ],
      "fillRole": "net"
    }
  ],
  "ellipses": [],
  "edges": [
    {
      "id": "edge_outer_0",
      "x1": 114.0,
      "y1": 66.0,
      "x2": 114.0,
      "y2": 130.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_outer_1",
      "x1": 114.0,
      "y1": 66.0,
      "x2": 178.0,
      "y2": 66.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_outer_2",
      "x1": 114.0,
      "y1": 130.0,
      "x2": 114.0,
      "y2": 194.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_fold_3",
      "x1": 114.0,
      "y1": 130.0,
      "x2": 178.0,
      "y2": 130.0,
      "style": "fold",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_outer_4",
      "x1": 114.0,
      "y1": 194.0,
      "x2": 178.0,
      "y2": 194.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_fold_5",
      "x1": 178.0,
      "y1": 66.0,
      "x2": 178.0,
      "y2": 130.0,
      "style": "fold",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_outer_6",
      "x1": 178.0,
      "y1": 66.0,
      "x2": 242.0,
      "y2": 66.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_fold_7",
      "x1": 178.0,
      "y1": 130.0,
      "x2": 178.0,
      "y2": 194.0,
      "style": "fold",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_fold_8",
      "x1": 178.0,
      "y1": 130.0,
      "x2": 242.0,
      "y2": 130.0,
      "style": "fold",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_outer_9",
      "x1": 178.0,
      "y1": 194.0,
      "x2": 242.0,
      "y2": 194.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_fold_10",
      "x1": 242.0,
      "y1": 66.0,
      "x2": 242.0,
      "y2": 130.0,
      "style": "fold",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_outer_11",
      "x1": 242.0,
      "y1": 66.0,
      "x2": 306.0,
      "y2": 66.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_fold_12",
      "x1": 242.0,
      "y1": 130.0,
      "x2": 242.0,
      "y2": 194.0,
      "style": "fold",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_fold_13",
      "x1": 242.0,
      "y1": 130.0,
      "x2": 306.0,
      "y2": 130.0,
      "style": "fold",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_outer_14",
      "x1": 242.0,
      "y1": 194.0,
      "x2": 306.0,
      "y2": 194.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_outer_15",
      "x1": 306.0,
      "y1": 66.0,
      "x2": 306.0,
      "y2": 130.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_outer_16",
      "x1": 306.0,
      "y1": 130.0,
      "x2": 306.0,
      "y2": 194.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    }
  ],
  "markers": [],
  "labels": [],
  "altText": "Invalid 2-by-3 rectangular arrangement of 6 congruent squares that cannot fold into a closed cube."
}
```

- **Wrong**: Saying the $2 \times 3$ grid is valid because it has $6$ squares.
- **Correct**: The $2 \times 3$ grid contains $2 \times 2$ square clusters sharing interior corners. When folded at $90^\circ$, faces **overlap** and leave an open side—so it is an **invalid** cube net.

### Trap 2: Placing Both Cylinder Circles on the Same Side of the Rectangle
A closed cylinder needs two circular bases, but their **positions** on the net matter just as much as their count.

```solid-diagram
{
  "version": "1.0",
  "kind": "solid",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "scene": "net_2d",
  "solidType": "cylinder",
  "notToScale": true,
  "faces": [
    {
      "id": "face_curved_rect",
      "points": [
        {
          "x": 104.0,
          "y": 136.0
        },
        {
          "x": 296.0,
          "y": 136.0
        },
        {
          "x": 296.0,
          "y": 206.0
        },
        {
          "x": 104.0,
          "y": 206.0
        }
      ],
      "fillRole": "net"
    }
  ],
  "ellipses": [
    {
      "id": "circle_base_1",
      "cx": 156.0,
      "cy": 102.0,
      "rx": 34.0,
      "ry": 34.0,
      "fillRole": "base",
      "strokeStyle": "solid",
      "strokeRole": "primary"
    },
    {
      "id": "circle_base_2",
      "cx": 244.0,
      "cy": 102.0,
      "rx": 34.0,
      "ry": 34.0,
      "fillRole": "base",
      "strokeStyle": "solid",
      "strokeRole": "primary"
    }
  ],
  "edges": [
    {
      "id": "rect_top",
      "x1": 104.0,
      "y1": 136.0,
      "x2": 296.0,
      "y2": 136.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "rect_right",
      "x1": 296.0,
      "y1": 136.0,
      "x2": 296.0,
      "y2": 206.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "rect_bot",
      "x1": 296.0,
      "y1": 206.0,
      "x2": 104.0,
      "y2": 206.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "rect_left",
      "x1": 104.0,
      "y1": 206.0,
      "x2": 104.0,
      "y2": 136.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_radius",
      "x1": 244.0,
      "y1": 102.0,
      "x2": 278.0,
      "y2": 102.0,
      "style": "solid",
      "strokeRole": "accent",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "ext_h_top",
      "x1": 304.0,
      "y1": 136.0,
      "x2": 318.0,
      "y2": 136.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "ext_h_bot",
      "x1": 304.0,
      "y1": 206.0,
      "x2": 318.0,
      "y2": 206.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "dim_height",
      "x1": 312.0,
      "y1": 136.0,
      "x2": 312.0,
      "y2": 206.0,
      "style": "dimension",
      "strokeRole": "accent",
      "arrows": "both",
      "tickMarks": 0
    }
  ],
  "markers": [
    {
      "id": "marker_rad_centre",
      "kind": "dot",
      "x": 244.0,
      "y": 102.0,
      "size": 3.2
    }
  ],
  "labels": [
    {
      "id": "lbl_radius",
      "x": 348.0,
      "y": 96.0,
      "text": "r = 4 cm",
      "role": "dimension",
      "labelHalo": true,
      "leaderTo": {
        "x": 262.7,
        "y": 102.0
      }
    },
    {
      "id": "lbl_height",
      "x": 362.0,
      "y": 171.0,
      "text": "h = 9 cm",
      "role": "dimension",
      "labelHalo": true
    }
  ],
  "altText": "Invalid 2D cylinder net showing both circular bases of radius 4 cm attached to the same top edge of the rectangle."
}
```

- **Wrong**: Claiming this net ($r = 4\text{ cm}$, $h = 9\text{ cm}$) builds a closed cylinder because it has $2$ circles and $1$ rectangle.
- **Correct**: Because both circles attach to the **same** top edge of the rectangle, they fold on top of each other at one end and leave the opposite end completely **open**.

### Trap 3: Using Radius or Circle Area Instead of Circumference ($2\pi r$)
When finding the length of the rectangle in a cylinder net, learners sometimes substitute the radius $r$, the diameter $2r$, or the area $\pi r^2$ instead of the circumference $2\pi r$.

```solid-diagram
{
  "version": "1.0",
  "kind": "solid",
  "viewBox": {
    "width": 420,
    "height": 260
  },
  "scene": "net_2d",
  "solidType": "cylinder",
  "notToScale": true,
  "faces": [
    {
      "id": "face_curved_rect",
      "points": [
        {
          "x": 104.0,
          "y": 96.0
        },
        {
          "x": 296.0,
          "y": 96.0
        },
        {
          "x": 296.0,
          "y": 164.0
        },
        {
          "x": 104.0,
          "y": 164.0
        }
      ],
      "fillRole": "net"
    }
  ],
  "ellipses": [
    {
      "id": "circle_base_1",
      "cx": 200.0,
      "cy": 62.0,
      "rx": 34.0,
      "ry": 34.0,
      "fillRole": "base",
      "strokeStyle": "solid",
      "strokeRole": "primary"
    },
    {
      "id": "circle_base_2",
      "cx": 200.0,
      "cy": 198.0,
      "rx": 34.0,
      "ry": 34.0,
      "fillRole": "base",
      "strokeStyle": "solid",
      "strokeRole": "primary"
    }
  ],
  "edges": [
    {
      "id": "rect_top",
      "x1": 104.0,
      "y1": 96.0,
      "x2": 296.0,
      "y2": 96.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "rect_right",
      "x1": 296.0,
      "y1": 96.0,
      "x2": 296.0,
      "y2": 164.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "rect_bot",
      "x1": 296.0,
      "y1": 164.0,
      "x2": 104.0,
      "y2": 164.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "rect_left",
      "x1": 104.0,
      "y1": 164.0,
      "x2": 104.0,
      "y2": 96.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "edge_radius",
      "x1": 200.0,
      "y1": 62.0,
      "x2": 234.0,
      "y2": 62.0,
      "style": "solid",
      "strokeRole": "accent",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "ext_h_top",
      "x1": 304.0,
      "y1": 96.0,
      "x2": 318.0,
      "y2": 96.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "ext_h_bot",
      "x1": 304.0,
      "y1": 164.0,
      "x2": 318.0,
      "y2": 164.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "dim_height",
      "x1": 312.0,
      "y1": 96.0,
      "x2": 312.0,
      "y2": 164.0,
      "style": "dimension",
      "strokeRole": "accent",
      "arrows": "both",
      "tickMarks": 0
    },
    {
      "id": "dim_circumference",
      "x1": 106.0,
      "y1": 130.0,
      "x2": 294.0,
      "y2": 130.0,
      "style": "dimension",
      "strokeRole": "accent",
      "arrows": "both",
      "tickMarks": 0
    }
  ],
  "markers": [
    {
      "id": "marker_rad_centre",
      "kind": "dot",
      "x": 200.0,
      "y": 62.0,
      "size": 3.2
    }
  ],
  "labels": [
    {
      "id": "lbl_radius",
      "x": 302.0,
      "y": 56.0,
      "text": "r = 6 cm",
      "role": "dimension",
      "labelHalo": true,
      "leaderTo": {
        "x": 218.7,
        "y": 62.0
      }
    },
    {
      "id": "lbl_height",
      "x": 362.0,
      "y": 130.0,
      "text": "h = 11 cm",
      "role": "dimension",
      "labelHalo": true
    },
    {
      "id": "lbl_circumference",
      "x": 200.0,
      "y": 130.0,
      "text": "length = 2πr",
      "role": "dimension",
      "labelHalo": true,
      "fontSize": 12.0
    }
  ],
  "altText": "2D net of a closed cylinder with radius 6 cm, height 11 cm, and rectangle length labelled 2πr."
}
```

- **Wrong**: Setting the rectangle length of a cylinder with $r = 6\text{ cm}$ to $6\text{ cm}$, $12\text{ cm}$, or $\pi(6)^2 \approx 113{,}10\text{ cm}$.
- **Correct**: The rectangle wraps around the **rim** (perimeter) of the circle, so its length is always the circumference:
  $$L = 2\pi(6)$$
  $$L \approx 37{,}70\text{ cm}$$
