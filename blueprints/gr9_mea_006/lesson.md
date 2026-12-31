# Surface Area of a Right Cylinder

## Why This Matters
Metal food tins, cylindrical rainwater tanks, paint drums, and steel pipes are manufactured from flat sheets of metal or cardboard. Knowing how to calculate the **surface area** of a right circular cylinder lets you work out how much material, paper label, or paint is needed—whether the cylinder is completely closed, open at the top, or hollow at both ends.

---

## Key Vocabulary

- **Right Circular Cylinder**: A 3D object with two parallel congruent circular bases joined by a smooth curved surface perpendicular to the bases.
- **Radius ($r$)**: The distance from the centre of a circular base to its edge.
- **Diameter ($d$)**: The straight distance right across a circular base through its centre ($d = 2r$, so $r = d \div 2$).
- **Perpendicular Height ($h$)**: The straight distance between the two circular bases, measured at $90^\circ$ to the bases.
- **Curved Surface Area ($A_{\text{curved}}$)**: The area of the rolled side wall only (the paper label around a tin), excluding the circular ends.
- **Total Surface Area ($SA$)**: The combined area of every outer surface of the cylinder, measured in square units ($\text{mm}^2$, $\text{cm}^2$, or $\text{m}^2$).

---

## Core Concepts and Rules

### 1. From the 2D Cylinder Net to the Surface Area Formula
In **2D Nets of 3D Objects**, you saw that a closed right circular cylinder unfolds into:
- **$2$ congruent circular bases**, each with area $\pi r^2$, giving $2\pi r^2$ in total.
- **$1$ curved-surface rectangle**, whose width is height $h$ and whose length wraps once around the circular rim—equal to the **circumference** $2\pi r$—giving rectangle area $2\pi rh$.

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
      "text": "r = 5 cm",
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
      "text": "h = 13 cm",
      "role": "dimension",
      "labelHalo": true
    },
    {
      "id": "lbl_circumference",
      "x": 200.0,
      "y": 130.0,
      "text": "length = 2\u03c0r",
      "role": "dimension",
      "labelHalo": true,
      "fontSize": 12.0
    }
  ],
  "altText": "2D net of a closed right cylinder showing two congruent circles of radius 5 cm and a central rectangle of length 2\u03c0r and height 13 cm."
}
```

Adding the faces together gives the three cylinder surface area formulas you need in Grade 9 CAPS:

| Cylinder Type | Number of Circular Bases | Surface Area Formula |
| :--- | :--- | :--- |
| Closed cylinder (sealed top and bottom) | $2$ circles + curved wall | $SA = 2\pi r^2 + 2\pi rh$ |
| Open-top cylinder (tin, mug, or bucket without lid) | $1$ circle + curved wall | $SA = \pi r^2 + 2\pi rh$ |
| Hollow tube or curved label (open at both ends) | $0$ circles + curved wall | $SA = 2\pi rh$ |

### 2. Calculator Precision and SA CAPS Rounding Rules
- Always use the **$\pi$ key** on your calculator (never shorten $\pi$ to $3{,}14$ in intermediate steps).
- Keep full calculator precision until the very last step, then round your final answer to **$2$ decimal places** using a **decimal comma** (for example, $565{,}49\text{ cm}^2$).
- Always check whether the diagram gives **diameter ($d$)** or **radius ($r$)**, and convert mixed units (such as $\text{cm}$ and $\text{m}$) to matching units before substituting.

---

## Worked Example 1: Closed Right Cylinder Given Radius
Calculate the total surface area of a closed right circular cylinder with radius $r = 5\text{ cm}$ and height $h = 13\text{ cm}$. Use the $\pi$ key on your calculator and round to $2$ decimal places.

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
      "text": "h = 13 cm",
      "role": "dimension",
      "labelHalo": true
    }
  ],
  "altText": "3D diagram of a closed right circular cylinder with radius r = 5 cm and perpendicular height h = 13 cm."
}
```

**Solution:**

$$SA = 2\pi r^2 + 2\pi rh$$

$$SA = 2\pi(5)^2 + 2\pi(5)(13)$$

$$SA = 50\pi + 130\pi$$

$$SA = 180\pi$$

$$SA \approx 565{,}49\text{ cm}^2$$

---

## Worked Example 2: Closed Right Cylinder Given Diameter
A closed right circular cylinder has diameter $d = 14\text{ cm}$ and height $h = 11\text{ cm}$. Calculate its total surface area (in cm²), rounded to $2$ decimal places.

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
      "id": "dim_diameter",
      "x1": 110.0,
      "y1": 68.0,
      "x2": 242.0,
      "y2": 68.0,
      "style": "dimension",
      "strokeRole": "accent",
      "arrows": "both",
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
      "id": "lbl_diameter",
      "x": 176.0,
      "y": 25.0,
      "text": "d = 14 cm",
      "role": "dimension",
      "labelHalo": true,
      "leaderTo": {
        "x": 176.0,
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
  "altText": "3D diagram of a closed right circular cylinder with diameter d = 14 cm and perpendicular height h = 11 cm."
}
```

**Solution:**

First halve the diameter to find the radius:

$$r = \dfrac{14}{2}$$

$$r = 7\text{ cm}$$

Now substitute $r = 7\text{ cm}$ and $h = 11\text{ cm}$ into the closed cylinder formula:

$$SA = 2\pi r^2 + 2\pi rh$$

$$SA = 2\pi(7)^2 + 2\pi(7)(11)$$

$$SA = 98\pi + 154\pi$$

$$SA = 252\pi$$

$$SA \approx 791{,}68\text{ cm}^2$$

---

## Worked Example 3: Open-Top Cylindrical Tin
An open-top cylindrical metal tin (no lid) has radius $r = 6\text{ cm}$ and height $h = 15\text{ cm}$. Calculate its external surface area (in cm²), rounded to $2$ decimal places.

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
      "fillRole": "open",
      "strokeStyle": "solid",
      "strokeRole": "primary"
    },
    {
      "id": "ellipse_top_inner",
      "cx": 176.0,
      "cy": 68.0,
      "rx": 58.0,
      "ry": 17.5,
      "fillRole": "none",
      "strokeStyle": "dashed",
      "strokeRole": "muted"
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
      "text": "r = 6 cm",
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
      "text": "h = 15 cm",
      "role": "dimension",
      "labelHalo": true
    }
  ],
  "altText": "3D diagram of a open-top right circular cylinder with radius r = 6 cm and perpendicular height h = 15 cm."
}
```

**Solution:**

Because the top is open, include only **$1$ circular base** plus the curved wall:

$$SA = \pi r^2 + 2\pi rh$$

$$SA = \pi(6)^2 + 2\pi(6)(15)$$

$$SA = 36\pi + 180\pi$$

$$SA = 216\pi$$

$$SA \approx 678{,}58\text{ cm}^2$$

---

## Worked Example 4: Hollow Pipe and Reverse-Solving Height
A hollow cylindrical sleeve open at both ends has radius $r = 4\text{ cm}$ and outer curved surface area $477{,}52\text{ cm}^2$. Calculate its height $h$ (in cm), rounded to $2$ decimal places.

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
      "fillRole": "open",
      "strokeStyle": "front_solid_back_dashed",
      "strokeRole": "primary"
    },
    {
      "id": "ellipse_top",
      "cx": 176.0,
      "cy": 68.0,
      "rx": 66.0,
      "ry": 21.0,
      "fillRole": "open",
      "strokeStyle": "solid",
      "strokeRole": "primary"
    },
    {
      "id": "ellipse_top_inner",
      "cx": 176.0,
      "cy": 68.0,
      "rx": 58.0,
      "ry": 17.5,
      "fillRole": "none",
      "strokeStyle": "dashed",
      "strokeRole": "muted"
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
      "text": "h = ?",
      "role": "dimension",
      "labelHalo": true
    }
  ],
  "altText": "3D diagram of a hollow cylindrical tube open at both ends with radius r = 4 cm and perpendicular height h = ?."
}
```

**Solution:**

Start with the hollow tube (curved surface) formula:

$$A_{\text{curved}} = 2\pi rh$$

$$477{,}52 = 2\pi(4)h$$

$$477{,}52 = 8\pi h$$

Divide by $(8\pi)$ using brackets around the denominator on your calculator:

$$h = \dfrac{477{,}52}{8\pi}$$

$$h \approx 19\text{ cm}$$

---

## Watch Out! Common Mistakes to Avoid

### Mistake 1: Substituting Diameter Directly as Radius
When a closed cylinder shows diameter $d = 18\text{ cm}$ and height $h = 19\text{ cm}$, substituting $18$ in place of $r$ gives $4\ 184{,}60\text{ cm}^2$—more than double the real surface area! Always calculate $r = d \div 2$ first ($r = 9\text{ cm}$), giving the correct total surface area $1\ 583{,}36\text{ cm}^2$.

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
      "id": "dim_diameter",
      "x1": 110.0,
      "y1": 68.0,
      "x2": 242.0,
      "y2": 68.0,
      "style": "dimension",
      "strokeRole": "accent",
      "arrows": "both",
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
      "id": "lbl_diameter",
      "x": 176.0,
      "y": 25.0,
      "text": "d = 18 cm",
      "role": "dimension",
      "labelHalo": true,
      "leaderTo": {
        "x": 176.0,
        "y": 68.0
      }
    },
    {
      "id": "lbl_height",
      "x": 320.0,
      "y": 137.0,
      "text": "h = 19 cm",
      "role": "dimension",
      "labelHalo": true
    }
  ],
  "altText": "3D diagram of a closed right circular cylinder with diameter d = 18 cm and perpendicular height h = 19 cm."
}
```

### Mistake 2: Using the Closed Formula for an Open-Top Container or Hollow Tube
An open-top tin with radius $r = 5\text{ cm}$ and height $h = 17\text{ cm}$ has only **$1$ circular base** ($SA = \pi(5)^2 + 2\pi(5)(17) \approx 612{,}61\text{ cm}^2$). Using $2\pi r^2 + 2\pi rh$ adds a lid that is not there ($691{,}15\text{ cm}^2$). Similarly, a hollow pipe open at both ends has **$0$ circular bases** ($SA = 2\pi rh$).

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
      "fillRole": "open",
      "strokeStyle": "solid",
      "strokeRole": "primary"
    },
    {
      "id": "ellipse_top_inner",
      "cx": 176.0,
      "cy": 68.0,
      "rx": 58.0,
      "ry": 17.5,
      "fillRole": "none",
      "strokeStyle": "dashed",
      "strokeRole": "muted"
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
      "text": "h = 17 cm",
      "role": "dimension",
      "labelHalo": true
    }
  ],
  "altText": "3D diagram of a open-top right circular cylinder with radius r = 5 cm and perpendicular height h = 17 cm."
}
```

### Mistake 3: Confusing Surface Area With Volume or Dropping the Factor of 2
For a closed cylinder with radius $r = 7\text{ cm}$ and height $h = 13\text{ cm}$:
- **Correct total surface area**: $2\pi(7)^2 + 2\pi(7)(13) \approx 879{,}65\text{ cm}^2$.
- **Volume trap**: Computing $\pi r^2 h = \pi(7)^2(13) \approx 2\ 001{,}19\text{ cm}^3$ finds volume (space inside), not surface area.
- **Dropped-2 trap**: Writing $2\pi r^2 + \pi rh$ instead of $2\pi r^2 + 2\pi rh$ gives $593{,}76\text{ cm}^2$ because the curved rectangle's length is the full circumference $2\pi r$, not $\pi r$.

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
      "text": "r = 7 cm",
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
      "text": "h = 13 cm",
      "role": "dimension",
      "labelHalo": true
    }
  ],
  "altText": "3D diagram of a closed right circular cylinder with radius r = 7 cm and perpendicular height h = 13 cm."
}
```
