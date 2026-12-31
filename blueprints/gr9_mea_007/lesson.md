# Volume and Capacity of a Right Cylinder

## Why This Matters
Municipal rainwater tanks, petrol drums, cold-drink cans, and borehole storage silos are all built as **right circular cylinders**. Calculating their **volume** and converting it accurately into **liquid capacity** (millilitres and litres) tells you exactly how much water, fuel, or food a container holds.

---

## Key Vocabulary

- **Volume ($V$)**: The amount of three-dimensional space inside a solid object, measured in cubic units ($\text{mm}^3$, $\text{cm}^3$, or $\text{m}^3$).
- **Capacity**: The maximum amount of liquid a container can hold, measured in millilitres ($\text{ml}$) or litres ($\ell$).
- **Base Area ($A_{\text{base}}$)**: The area of the flat circular base of a cylinder, given by $A_{\text{base}} = \pi r^2$.
- **Radius ($r$)**: The distance from the centre of the circular base to its outer rim.
- **Diameter ($d$)**: The straight distance right across the circular base through its centre ($r = d \div 2$).
- **Perpendicular Height ($h$)**: The straight vertical distance between the bottom and top circular bases, measured at $90^\circ$ to the base.

---

## Core Concepts and Rules

### 1. Volume Formula for a Right Circular Cylinder
Just like every right prism, the volume of a right circular cylinder equals its **base area multiplied by its perpendicular height**:

$$V = \text{Area of circular base} \times \text{perpendicular height}$$

$$V = \pi r^2 h$$

- Always **square the radius** ($r^2 = r \times r$) before multiplying by $\pi$ and $h$.
- If the diagram gives the **diameter** ($d$), always halve it first ($r = d \div 2$).
- If measurements use mixed units ($\text{mm}$ and $\text{cm}$, or $\text{cm}$ and $\text{m}$), convert all lengths into the **same unit** before substituting.

### 2. South African CAPS Liquid Capacity Conversions
| Volume in Cubic Units | Equivalent Liquid Capacity | Conversion Rule |
| :--- | :--- | :--- |
| $1\text{ cm}^3$ | $1\text{ ml}$ | Same numeric value |
| $1\ 000\text{ cm}^3$ | $1\text{ litre}$ ($1\ \ell$) | Divide $\text{cm}^3$ by $1\ 000$ |
| $1\text{ m}^3$ | $1\ 000\text{ litres}$ ($1\ 000\ \ell$) | Multiply $\text{m}^3$ by $1\ 000$ |

### 3. Reverse-Solving Unknown Dimensions
From $V = \pi r^2 h$, keep brackets around the denominator on your calculator:
- **Unknown height**: $h = \dfrac{V}{\pi r^2}$
- **Unknown radius**: $r = \sqrt{\dfrac{V}{\pi h}}$

Always use the **$\pi$ key** on your calculator, keep full precision during intermediate steps, and round only your final answer to **$2$ decimal places** using a **decimal comma**.

---

## Worked Example 1: Volume of a Right Cylinder Given Radius
Calculate the volume of a right circular cylinder with radius $r = 5\text{ cm}$ and height $h = 13\text{ cm}$. Use the $\pi$ key on your calculator and round to $2$ decimal places.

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

$$V = \pi r^2 h$$

$$V = \pi(5)^2(13)$$

$$V = 325\pi$$

$$V \approx 1\ 021{,}02\text{ cm}^3$$

---

## Worked Example 2: Volume Given Diameter
A right circular cylinder has diameter $d = 14\text{ cm}$ and height $h = 11\text{ cm}$. Calculate its volume (in cm³), rounded to $2$ decimal places.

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

Halve the diameter first to find the radius:

$$r = \dfrac{14}{2}$$

$$r = 7\text{ cm}$$

Substitute $r = 7\text{ cm}$ and $h = 11\text{ cm}$ into the volume formula:

$$V = \pi r^2 h$$

$$V = \pi(7)^2(11)$$

$$V = 539\pi$$

$$V \approx 1\ 693{,}32\text{ cm}^3$$

---

## Worked Example 3: Converting Volume to Capacity in Litres
An open-top cylindrical water jug has internal radius $r = 6\text{ cm}$ and height $h = 15\text{ cm}$. Calculate how many **litres** of water it can hold, rounded to $2$ decimal places.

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

First calculate the volume in $\text{cm}^3$:

$$V = \pi r^2 h$$

$$V = \pi(6)^2(15)$$

$$V = 540\pi$$

$$V \approx 1\ 696{,}46\text{ cm}^3$$

Now convert $\text{cm}^3$ to litres by dividing the unrounded value by $1\ 000$ ($1\ 000\text{ cm}^3 = 1\text{ litre}$):

$$\text{Capacity} = \dfrac{540\pi}{1\ 000}$$

$$\text{Capacity} \approx 1{,}70\text{ litres}$$

---

## Worked Example 4: Reverse-Solving the Base Radius From Volume
A right circular cylinder has volume $1\ 922{,}65\text{ cm}^3$ and perpendicular height $h = 17\text{ cm}$. Calculate its base radius $r$ (in cm), rounded to $2$ decimal places.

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
      "text": "r = ?",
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
  "altText": "3D diagram of a closed right circular cylinder with radius r = ? and perpendicular height h = 17 cm."
}
```

**Solution:**

Start with the cylinder volume formula and isolate $r^2$:

$$V = \pi r^2 h$$

$$1\ 922{,}65 = \pi r^2(17)$$

$$r^2 = \dfrac{1\ 922{,}65}{17\pi}$$

$$r^2 \approx 36$$

Take the positive square root to find radius $r$:

$$r = \sqrt{36}$$

$$r = 6\text{ cm}$$

---

## Watch Out! Common Mistakes to Avoid

### Mistake 1: Substituting Diameter Directly Instead of Radius
For a cylinder with diameter $d = 18\text{ cm}$ and height $h = 19\text{ cm}$, forgetting to halve $d$ squares $18$ instead of $9$—multiplying the volume by **$4$** ($19\ 339{,}64\text{ cm}^3$ instead of the correct $4\ 834{,}91\text{ cm}^3$). Always find $r = d \div 2$ first!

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

### Mistake 2: Forgetting to Square the Radius or Using Curved Surface Area
For a cylinder with radius $r = 4\text{ cm}$ and height $h = 13\text{ cm}$:
- **Correct volume**: $\pi(4)^2(13) \approx 653{,}45\text{ cm}^3$.
- **Un-squared radius trap**: Computing $\pi(4)(13) \approx 163{,}36$ forgets to square $r$.
- **Curved surface area trap**: Computing $2\pi(4)(13) \approx 326{,}73\text{ cm}^2$ finds curved wall area, not volume.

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
      "text": "h = 13 cm",
      "role": "dimension",
      "labelHalo": true
    }
  ],
  "altText": "3D diagram of a closed right circular cylinder with radius r = 4 cm and perpendicular height h = 13 cm."
}
```

### Mistake 3: Factor-of-1 000 Capacity Conversion Errors
A cylindrical jug with radius $r = 7\text{ cm}$ and height $h = 15\text{ cm}$ has volume $2\ 309{,}07\text{ cm}^3$. In millilitres that is $2\ 309{,}07\text{ ml}$, but in **litres** you must divide by $1\ 000$ to get $2{,}31\text{ litres}$. Conversely, when starting from $\text{m}^3$, you must **multiply** by $1\ 000$ to convert to litres ($1\text{ m}^3 = 1\ 000\text{ litres}$).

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
      "text": "h = 15 cm",
      "role": "dimension",
      "labelHalo": true
    }
  ],
  "altText": "3D diagram of a open-top right circular cylinder with radius r = 7 cm and perpendicular height h = 15 cm."
}
```
