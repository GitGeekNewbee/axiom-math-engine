# Effect of Scaling Dimensions on Volume and Surface Area

## Why This Matters
When an engineer doubles the length, breadth, and height of a shipping container—or doubles the radius of a cylindrical water tank—the container does **not** simply hold twice as much. Understanding how multiplying dimensions by a **scale factor** ($k$) changes **surface area** ($k^2$) and **volume** ($k^3$) prevents costly mistakes in packaging, construction, and water storage.

---

## Key Vocabulary

- **Scale Factor ($k$)**: The number by which one or more linear dimensions (length, breadth, height, or radius) are multiplied ($k > 1$ enlarges the solid; $0 < k < 1$ reduces it).
- **Uniform Scaling**: Multiplying **every** linear dimension of a 3D solid by the same scale factor $k$ so the new solid has the exact same shape (similar 3D solid).
- **Single-Dimension Scaling**: Multiplying only **one** linear dimension (for example, only length $l$ or only height $h$) while keeping the other dimensions unchanged.
- **Surface Area Scaling ($k^2$)**: Under uniform scaling by $k$, surface area (2D) is multiplied by $k^2$.
- **Volume Scaling ($k^3$)**: Under uniform scaling by $k$, volume (3D) is multiplied by $k^3$.

---

## Core Concepts and Rules

### 1. Summary Table: How Dimension Scaling Affects Surface Area and Volume
| Scaling Applied (Factor $k$) | Effect on Volume ($V$) | Effect on Surface Area ($SA$) |
| :--- | :--- | :--- |
| **1 dimension** of a prism (e.g. $l \to kl$) | Multiplied by $k$ | Recalculate faces (not simple $k$) |
| **2 dimensions** of a prism (e.g. $l \to kl$, $b \to kb$) | Multiplied by $k^2$ | Recalculate faces |
| **Height only** of a cylinder ($h \to kh$) | Multiplied by $k$ | Curved wall $\times k$; bases unchanged |
| **Radius only** of a cylinder ($r \to kr$) | Multiplied by $k^2$ | Bases $\times k^2$; curved wall $\times k$ |
| **All dimensions** of a prism or cylinder ($	imes k$) | Multiplied by $k^3$ | Multiplied by $k^2$ |

### 2. Why Radius Scaling Is Stronger Than Height Scaling on a Cylinder
Look closely at the cylinder volume formula:

$$V = \pi r^2 h$$

- Height $h$ has exponent $1$: multiplying $h$ by $k$ multiplies volume by **$k$**.
- Radius $r$ has exponent $2$: multiplying $r$ by $k$ multiplies volume by **$k^2$** (doubling $r$ multiplies volume by $4$; tripling $r$ multiplies volume by $9$).
- Multiplying **both** $r$ and $h$ by $k$ multiplies volume by $k^2 \times k = k^3$.

### 3. Combined Changes and Reverse Deductions
- When dimensions change by different factors, **multiply** the factors together (squaring the radius factor for a cylinder). For instance, doubling one prism edge and halving another multiplies volume by $2 \times 0{,}5 = 1$ (unchanged), whereas doubling a cylinder's radius and halving its height multiplies volume by $2^2 \times 0{,}5 = 2$.
- When given original and uniformly scaled volumes, find linear scale factor $k$ using $k^3 = \dfrac{V_{\text{new}}}{V_1}$, and then scale surface area by $k^2$.

---

## Worked Example 1: Doubling All Dimensions of a Rectangular Prism
A rectangular prism has original dimensions $l = 5\text{ cm}$, $b = 3\text{ cm}$, and $h = 2\text{ cm}$ (original volume $V_1 = 30\text{ cm}^3$ and surface area $SA_1 = 62\text{ cm}^2$). All three dimensions are doubled ($k = 2$). Calculate the new volume and new surface area.

```solid-diagram
{
  "version": "1.0",
  "kind": "solid",
  "viewBox": {
    "width": 440,
    "height": 260
  },
  "scene": "comparison",
  "solidType": "rectangular_prism",
  "notToScale": true,
  "faces": [
    {
      "id": "orig_front",
      "points": [
        {
          "x": 96.0,
          "y": 198.0
        },
        {
          "x": 158.0,
          "y": 198.0
        },
        {
          "x": 158.0,
          "y": 140.0
        },
        {
          "x": 96.0,
          "y": 140.0
        }
      ],
      "fillRole": "front"
    },
    {
      "id": "orig_top",
      "points": [
        {
          "x": 96.0,
          "y": 140.0
        },
        {
          "x": 158.0,
          "y": 140.0
        },
        {
          "x": 178.0,
          "y": 122.0
        },
        {
          "x": 116.0,
          "y": 122.0
        }
      ],
      "fillRole": "top"
    },
    {
      "id": "orig_side",
      "points": [
        {
          "x": 158.0,
          "y": 198.0
        },
        {
          "x": 178.0,
          "y": 180.0
        },
        {
          "x": 178.0,
          "y": 122.0
        },
        {
          "x": 158.0,
          "y": 140.0
        }
      ],
      "fillRole": "side"
    },
    {
      "id": "scaled_front",
      "points": [
        {
          "x": 240.0,
          "y": 198.0
        },
        {
          "x": 318.0,
          "y": 198.0
        },
        {
          "x": 318.0,
          "y": 122.0
        },
        {
          "x": 240.0,
          "y": 122.0
        }
      ],
      "fillRole": "accent"
    },
    {
      "id": "scaled_top",
      "points": [
        {
          "x": 240.0,
          "y": 122.0
        },
        {
          "x": 318.0,
          "y": 122.0
        },
        {
          "x": 344.0,
          "y": 98.0
        },
        {
          "x": 266.0,
          "y": 98.0
        }
      ],
      "fillRole": "top"
    },
    {
      "id": "scaled_side",
      "points": [
        {
          "x": 318.0,
          "y": 198.0
        },
        {
          "x": 344.0,
          "y": 174.0
        },
        {
          "x": 344.0,
          "y": 98.0
        },
        {
          "x": 318.0,
          "y": 122.0
        }
      ],
      "fillRole": "side"
    }
  ],
  "ellipses": [],
  "edges": [
    {
      "id": "arrow_scale",
      "x1": 193.0,
      "y1": 152.0,
      "x2": 225.0,
      "y2": 152.0,
      "style": "dimension",
      "strokeRole": "accent",
      "arrows": "end",
      "tickMarks": 0
    },
    {
      "id": "orig_hd",
      "x1": 116.0,
      "y1": 180.0,
      "x2": 96.0,
      "y2": 198.0,
      "style": "dashed",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_hb",
      "x1": 116.0,
      "y1": 180.0,
      "x2": 178.0,
      "y2": 180.0,
      "style": "dashed",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_hv",
      "x1": 116.0,
      "y1": 180.0,
      "x2": 116.0,
      "y2": 122.0,
      "style": "dashed",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_fb",
      "x1": 96.0,
      "y1": 198.0,
      "x2": 158.0,
      "y2": 198.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_fr",
      "x1": 158.0,
      "y1": 198.0,
      "x2": 158.0,
      "y2": 140.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_ft",
      "x1": 158.0,
      "y1": 140.0,
      "x2": 96.0,
      "y2": 140.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_fl",
      "x1": 96.0,
      "y1": 140.0,
      "x2": 96.0,
      "y2": 198.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_tl",
      "x1": 96.0,
      "y1": 140.0,
      "x2": 116.0,
      "y2": 122.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_tr",
      "x1": 158.0,
      "y1": 140.0,
      "x2": 178.0,
      "y2": 122.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_bt",
      "x1": 116.0,
      "y1": 122.0,
      "x2": 178.0,
      "y2": 122.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_br",
      "x1": 158.0,
      "y1": 198.0,
      "x2": 178.0,
      "y2": 180.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_bvr",
      "x1": 178.0,
      "y1": 180.0,
      "x2": 178.0,
      "y2": 122.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_h_ext_top",
      "x1": 92.0,
      "y1": 140.0,
      "x2": 84.0,
      "y2": 140.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_h_ext_bot",
      "x1": 92.0,
      "y1": 198.0,
      "x2": 84.0,
      "y2": 198.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_h_dim",
      "x1": 88.0,
      "y1": 140.0,
      "x2": 88.0,
      "y2": 198.0,
      "style": "dimension",
      "strokeRole": "accent",
      "arrows": "both",
      "tickMarks": 0
    },
    {
      "id": "scaled_hd",
      "x1": 266.0,
      "y1": 174.0,
      "x2": 240.0,
      "y2": 198.0,
      "style": "dashed",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_hb",
      "x1": 266.0,
      "y1": 174.0,
      "x2": 344.0,
      "y2": 174.0,
      "style": "dashed",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_hv",
      "x1": 266.0,
      "y1": 174.0,
      "x2": 266.0,
      "y2": 98.0,
      "style": "dashed",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_fb",
      "x1": 240.0,
      "y1": 198.0,
      "x2": 318.0,
      "y2": 198.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_fr",
      "x1": 318.0,
      "y1": 198.0,
      "x2": 318.0,
      "y2": 122.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_ft",
      "x1": 318.0,
      "y1": 122.0,
      "x2": 240.0,
      "y2": 122.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_fl",
      "x1": 240.0,
      "y1": 122.0,
      "x2": 240.0,
      "y2": 198.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_tl",
      "x1": 240.0,
      "y1": 122.0,
      "x2": 266.0,
      "y2": 98.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_tr",
      "x1": 318.0,
      "y1": 122.0,
      "x2": 344.0,
      "y2": 98.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_bt",
      "x1": 266.0,
      "y1": 98.0,
      "x2": 344.0,
      "y2": 98.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_br",
      "x1": 318.0,
      "y1": 198.0,
      "x2": 344.0,
      "y2": 174.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_bvr",
      "x1": 344.0,
      "y1": 174.0,
      "x2": 344.0,
      "y2": 98.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_h_ext_top",
      "x1": 348.0,
      "y1": 98.0,
      "x2": 356.0,
      "y2": 98.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_h_ext_bot",
      "x1": 348.0,
      "y1": 174.0,
      "x2": 356.0,
      "y2": 174.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_h_dim",
      "x1": 352.0,
      "y1": 98.0,
      "x2": 352.0,
      "y2": 174.0,
      "style": "dimension",
      "strokeRole": "accent",
      "arrows": "both",
      "tickMarks": 0
    }
  ],
  "markers": [],
  "labels": [
    {
      "id": "title_orig",
      "x": 132.0,
      "y": 24.0,
      "text": "Original",
      "role": "title",
      "labelHalo": false
    },
    {
      "id": "title_scaled",
      "x": 292.0,
      "y": 24.0,
      "text": "All Dims \u00d7 2",
      "role": "title",
      "labelHalo": false
    },
    {
      "id": "lbl_orig_l",
      "x": 127.0,
      "y": 224.0,
      "text": "5 cm",
      "role": "dimension",
      "labelHalo": true,
      "fontSize": 11.0
    },
    {
      "id": "lbl_orig_b",
      "x": 188.0,
      "y": 200.0,
      "text": "3 cm",
      "role": "dimension",
      "labelHalo": true,
      "leaderTo": {
        "x": 168.0,
        "y": 189.0
      },
      "fontSize": 11.0
    },
    {
      "id": "lbl_orig_h",
      "x": 50.0,
      "y": 169.0,
      "text": "2 cm",
      "role": "dimension",
      "labelHalo": true,
      "fontSize": 11.0
    },
    {
      "id": "lbl_scaled_l",
      "x": 279.0,
      "y": 224.0,
      "text": "10 cm",
      "role": "dimension",
      "labelHalo": true,
      "fontSize": 11.0
    },
    {
      "id": "lbl_scaled_b",
      "x": 360.0,
      "y": 200.0,
      "text": "6 cm",
      "role": "dimension",
      "labelHalo": true,
      "leaderTo": {
        "x": 331.0,
        "y": 186.0
      },
      "fontSize": 11.0
    },
    {
      "id": "lbl_scaled_h",
      "x": 390.0,
      "y": 136.0,
      "text": "4 cm",
      "role": "dimension",
      "labelHalo": true,
      "fontSize": 11.0
    }
  ],
  "altText": "Side-by-side comparison of Original and All Dims \u00d7 2 rectangular prisms showing how scaling dimensions changes the solid."
}
```

**Solution:**

Check with the scaling rules ($k = 2$):

$$V_{\text{new}} = 2^3 \times V_1$$

$$V_{\text{new}} = 8 \times 30$$

$$V_{\text{new}} = 240\text{ cm}^3$$

Check by direct multiplication ($10 \times 6 \times 4$ gives $240\text{ cm}^3$). Now find the new surface area:

$$SA_{\text{new}} = 2^2 \times SA_1$$

$$SA_{\text{new}} = 4 \times 62$$

$$SA_{\text{new}} = 248\text{ cm}^2$$

---

## Worked Example 2: Doubling Only the Radius of a Right Cylinder
A right circular cylinder has original radius $r = 3\text{ cm}$ and height $h = 7\text{ cm}$ (original volume $V_1 = 63\pi \approx 197{,}92\text{ cm}^3$). Only its radius is doubled to $6\text{ cm}$ while its height remains $7\text{ cm}$. Calculate the new volume.

```solid-diagram
{
  "version": "1.0",
  "kind": "solid",
  "viewBox": {
    "width": 440,
    "height": 260
  },
  "scene": "comparison",
  "solidType": "cylinder",
  "notToScale": true,
  "faces": [
    {
      "id": "orig_body",
      "points": [
        {
          "x": 108.0,
          "y": 98.0
        },
        {
          "x": 168.0,
          "y": 98.0
        },
        {
          "x": 168.0,
          "y": 212.0
        },
        {
          "x": 108.0,
          "y": 212.0
        }
      ],
      "fillRole": "front",
      "opacity": 0.25
    },
    {
      "id": "scaled_body",
      "points": [
        {
          "x": 234.0,
          "y": 98.0
        },
        {
          "x": 334.0,
          "y": 98.0
        },
        {
          "x": 334.0,
          "y": 212.0
        },
        {
          "x": 234.0,
          "y": 212.0
        }
      ],
      "fillRole": "accent",
      "opacity": 0.22
    }
  ],
  "ellipses": [
    {
      "id": "orig_bot",
      "cx": 138.0,
      "cy": 212.0,
      "rx": 30.0,
      "ry": 11.0,
      "fillRole": "base",
      "strokeStyle": "front_solid_back_dashed",
      "strokeRole": "primary"
    },
    {
      "id": "orig_top",
      "cx": 138.0,
      "cy": 98.0,
      "rx": 30.0,
      "ry": 11.0,
      "fillRole": "top",
      "strokeStyle": "solid",
      "strokeRole": "primary"
    },
    {
      "id": "scaled_bot",
      "cx": 284.0,
      "cy": 212.0,
      "rx": 50.0,
      "ry": 17.0,
      "fillRole": "base",
      "strokeStyle": "front_solid_back_dashed",
      "strokeRole": "primary"
    },
    {
      "id": "scaled_top",
      "cx": 284.0,
      "cy": 98.0,
      "rx": 50.0,
      "ry": 17.0,
      "fillRole": "top",
      "strokeStyle": "solid",
      "strokeRole": "primary"
    }
  ],
  "edges": [
    {
      "id": "arrow_scale",
      "x1": 185.0,
      "y1": 155.0,
      "x2": 217.0,
      "y2": 155.0,
      "style": "dimension",
      "strokeRole": "accent",
      "arrows": "end",
      "tickMarks": 0
    },
    {
      "id": "orig_left",
      "x1": 108.0,
      "y1": 98.0,
      "x2": 108.0,
      "y2": 212.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_right",
      "x1": 168.0,
      "y1": 98.0,
      "x2": 168.0,
      "y2": 212.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_rad",
      "x1": 138.0,
      "y1": 98.0,
      "x2": 168.0,
      "y2": 98.0,
      "style": "solid",
      "strokeRole": "accent",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_h_ext_top",
      "x1": 104.0,
      "y1": 98.0,
      "x2": 95.0,
      "y2": 98.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_h_ext_bot",
      "x1": 104.0,
      "y1": 212.0,
      "x2": 95.0,
      "y2": 212.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_h_dim",
      "x1": 99.0,
      "y1": 98.0,
      "x2": 99.0,
      "y2": 212.0,
      "style": "dimension",
      "strokeRole": "accent",
      "arrows": "both",
      "tickMarks": 0
    },
    {
      "id": "scaled_left",
      "x1": 234.0,
      "y1": 98.0,
      "x2": 234.0,
      "y2": 212.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_right",
      "x1": 334.0,
      "y1": 98.0,
      "x2": 334.0,
      "y2": 212.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_rad",
      "x1": 284.0,
      "y1": 98.0,
      "x2": 334.0,
      "y2": 98.0,
      "style": "solid",
      "strokeRole": "accent",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_h_ext_top",
      "x1": 338.0,
      "y1": 98.0,
      "x2": 347.0,
      "y2": 98.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_h_ext_bot",
      "x1": 338.0,
      "y1": 212.0,
      "x2": 347.0,
      "y2": 212.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_h_dim",
      "x1": 343.0,
      "y1": 98.0,
      "x2": 343.0,
      "y2": 212.0,
      "style": "dimension",
      "strokeRole": "accent",
      "arrows": "both",
      "tickMarks": 0
    }
  ],
  "markers": [
    {
      "id": "orig_centre",
      "kind": "dot",
      "x": 138.0,
      "y": 98.0,
      "size": 3.2
    },
    {
      "id": "scaled_centre",
      "kind": "dot",
      "x": 284.0,
      "y": 98.0,
      "size": 3.2
    }
  ],
  "labels": [
    {
      "id": "title_orig",
      "x": 138.0,
      "y": 24.0,
      "text": "Original",
      "role": "title",
      "labelHalo": false
    },
    {
      "id": "title_scaled",
      "x": 284.0,
      "y": 24.0,
      "text": "Radius \u00d7 2",
      "role": "title",
      "labelHalo": false
    },
    {
      "id": "lbl_orig_r",
      "x": 150.0,
      "y": 56.0,
      "text": "r = 3 cm",
      "role": "dimension",
      "labelHalo": true,
      "leaderTo": {
        "x": 153.0,
        "y": 98.0
      },
      "fontSize": 11.0
    },
    {
      "id": "lbl_orig_h",
      "x": 50.0,
      "y": 155.0,
      "text": "h = 7 cm",
      "role": "dimension",
      "labelHalo": true,
      "fontSize": 11.0
    },
    {
      "id": "lbl_scaled_r",
      "x": 298.0,
      "y": 56.0,
      "text": "r = 6 cm",
      "role": "dimension",
      "labelHalo": true,
      "leaderTo": {
        "x": 309.0,
        "y": 98.0
      },
      "fontSize": 11.0
    },
    {
      "id": "lbl_scaled_h",
      "x": 390.0,
      "y": 155.0,
      "text": "h = 7 cm",
      "role": "dimension",
      "labelHalo": true,
      "fontSize": 11.0
    }
  ],
  "altText": "Side-by-side comparison of Original and Radius \u00d7 2 cylinders showing how scaling dimensions changes the solid."
}
```

**Solution:**

Because $r$ is squared in $V = \pi r^2 h$ and $h$ is unchanged:

$$V_{\text{new}} = 2^2 \times V_1$$

$$V_{\text{new}} = 4 \times 63\pi$$

$$V_{\text{new}} = 252\pi$$

$$V_{\text{new}} \approx 791{,}68\text{ cm}^3$$

Notice that doubling **only the height** would have multiplied volume by $2$, whereas doubling **only the radius** multiplies volume by $4$!

---

## Worked Example 3: Tripling All Dimensions — Surface Area vs Volume
A closed rectangular prism has original surface area $SA_1 = 55\text{ cm}^2$ and original volume $V_1 = 25\text{ cm}^3$. All three of its dimensions are tripled ($k = 3$). Calculate its new surface area and new volume.

```solid-diagram
{
  "version": "1.0",
  "kind": "solid",
  "viewBox": {
    "width": 440,
    "height": 260
  },
  "scene": "comparison",
  "solidType": "rectangular_prism",
  "notToScale": true,
  "faces": [
    {
      "id": "orig_front",
      "points": [
        {
          "x": 96.0,
          "y": 198.0
        },
        {
          "x": 158.0,
          "y": 198.0
        },
        {
          "x": 158.0,
          "y": 140.0
        },
        {
          "x": 96.0,
          "y": 140.0
        }
      ],
      "fillRole": "front"
    },
    {
      "id": "orig_top",
      "points": [
        {
          "x": 96.0,
          "y": 140.0
        },
        {
          "x": 158.0,
          "y": 140.0
        },
        {
          "x": 178.0,
          "y": 122.0
        },
        {
          "x": 116.0,
          "y": 122.0
        }
      ],
      "fillRole": "top"
    },
    {
      "id": "orig_side",
      "points": [
        {
          "x": 158.0,
          "y": 198.0
        },
        {
          "x": 178.0,
          "y": 180.0
        },
        {
          "x": 178.0,
          "y": 122.0
        },
        {
          "x": 158.0,
          "y": 140.0
        }
      ],
      "fillRole": "side"
    },
    {
      "id": "scaled_front",
      "points": [
        {
          "x": 240.0,
          "y": 198.0
        },
        {
          "x": 318.0,
          "y": 198.0
        },
        {
          "x": 318.0,
          "y": 122.0
        },
        {
          "x": 240.0,
          "y": 122.0
        }
      ],
      "fillRole": "accent"
    },
    {
      "id": "scaled_top",
      "points": [
        {
          "x": 240.0,
          "y": 122.0
        },
        {
          "x": 318.0,
          "y": 122.0
        },
        {
          "x": 344.0,
          "y": 98.0
        },
        {
          "x": 266.0,
          "y": 98.0
        }
      ],
      "fillRole": "top"
    },
    {
      "id": "scaled_side",
      "points": [
        {
          "x": 318.0,
          "y": 198.0
        },
        {
          "x": 344.0,
          "y": 174.0
        },
        {
          "x": 344.0,
          "y": 98.0
        },
        {
          "x": 318.0,
          "y": 122.0
        }
      ],
      "fillRole": "side"
    }
  ],
  "ellipses": [],
  "edges": [
    {
      "id": "arrow_scale",
      "x1": 193.0,
      "y1": 152.0,
      "x2": 225.0,
      "y2": 152.0,
      "style": "dimension",
      "strokeRole": "accent",
      "arrows": "end",
      "tickMarks": 0
    },
    {
      "id": "orig_hd",
      "x1": 116.0,
      "y1": 180.0,
      "x2": 96.0,
      "y2": 198.0,
      "style": "dashed",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_hb",
      "x1": 116.0,
      "y1": 180.0,
      "x2": 178.0,
      "y2": 180.0,
      "style": "dashed",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_hv",
      "x1": 116.0,
      "y1": 180.0,
      "x2": 116.0,
      "y2": 122.0,
      "style": "dashed",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_fb",
      "x1": 96.0,
      "y1": 198.0,
      "x2": 158.0,
      "y2": 198.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_fr",
      "x1": 158.0,
      "y1": 198.0,
      "x2": 158.0,
      "y2": 140.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_ft",
      "x1": 158.0,
      "y1": 140.0,
      "x2": 96.0,
      "y2": 140.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_fl",
      "x1": 96.0,
      "y1": 140.0,
      "x2": 96.0,
      "y2": 198.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_tl",
      "x1": 96.0,
      "y1": 140.0,
      "x2": 116.0,
      "y2": 122.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_tr",
      "x1": 158.0,
      "y1": 140.0,
      "x2": 178.0,
      "y2": 122.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_bt",
      "x1": 116.0,
      "y1": 122.0,
      "x2": 178.0,
      "y2": 122.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_br",
      "x1": 158.0,
      "y1": 198.0,
      "x2": 178.0,
      "y2": 180.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_bvr",
      "x1": 178.0,
      "y1": 180.0,
      "x2": 178.0,
      "y2": 122.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_h_ext_top",
      "x1": 92.0,
      "y1": 140.0,
      "x2": 84.0,
      "y2": 140.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_h_ext_bot",
      "x1": 92.0,
      "y1": 198.0,
      "x2": 84.0,
      "y2": 198.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_h_dim",
      "x1": 88.0,
      "y1": 140.0,
      "x2": 88.0,
      "y2": 198.0,
      "style": "dimension",
      "strokeRole": "accent",
      "arrows": "both",
      "tickMarks": 0
    },
    {
      "id": "scaled_hd",
      "x1": 266.0,
      "y1": 174.0,
      "x2": 240.0,
      "y2": 198.0,
      "style": "dashed",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_hb",
      "x1": 266.0,
      "y1": 174.0,
      "x2": 344.0,
      "y2": 174.0,
      "style": "dashed",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_hv",
      "x1": 266.0,
      "y1": 174.0,
      "x2": 266.0,
      "y2": 98.0,
      "style": "dashed",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_fb",
      "x1": 240.0,
      "y1": 198.0,
      "x2": 318.0,
      "y2": 198.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_fr",
      "x1": 318.0,
      "y1": 198.0,
      "x2": 318.0,
      "y2": 122.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_ft",
      "x1": 318.0,
      "y1": 122.0,
      "x2": 240.0,
      "y2": 122.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_fl",
      "x1": 240.0,
      "y1": 122.0,
      "x2": 240.0,
      "y2": 198.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_tl",
      "x1": 240.0,
      "y1": 122.0,
      "x2": 266.0,
      "y2": 98.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_tr",
      "x1": 318.0,
      "y1": 122.0,
      "x2": 344.0,
      "y2": 98.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_bt",
      "x1": 266.0,
      "y1": 98.0,
      "x2": 344.0,
      "y2": 98.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_br",
      "x1": 318.0,
      "y1": 198.0,
      "x2": 344.0,
      "y2": 174.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_bvr",
      "x1": 344.0,
      "y1": 174.0,
      "x2": 344.0,
      "y2": 98.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_h_ext_top",
      "x1": 348.0,
      "y1": 98.0,
      "x2": 356.0,
      "y2": 98.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_h_ext_bot",
      "x1": 348.0,
      "y1": 174.0,
      "x2": 356.0,
      "y2": 174.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_h_dim",
      "x1": 352.0,
      "y1": 98.0,
      "x2": 352.0,
      "y2": 174.0,
      "style": "dimension",
      "strokeRole": "accent",
      "arrows": "both",
      "tickMarks": 0
    }
  ],
  "markers": [],
  "labels": [
    {
      "id": "title_orig",
      "x": 132.0,
      "y": 24.0,
      "text": "Original",
      "role": "title",
      "labelHalo": false
    },
    {
      "id": "title_scaled",
      "x": 292.0,
      "y": 24.0,
      "text": "All Dims \u00d7 3",
      "role": "title",
      "labelHalo": false
    },
    {
      "id": "lbl_orig_l",
      "x": 127.0,
      "y": 224.0,
      "text": "l",
      "role": "dimension",
      "labelHalo": true,
      "fontSize": 11.0
    },
    {
      "id": "lbl_orig_b",
      "x": 188.0,
      "y": 200.0,
      "text": "b",
      "role": "dimension",
      "labelHalo": true,
      "leaderTo": {
        "x": 168.0,
        "y": 189.0
      },
      "fontSize": 11.0
    },
    {
      "id": "lbl_orig_h",
      "x": 50.0,
      "y": 169.0,
      "text": "h",
      "role": "dimension",
      "labelHalo": true,
      "fontSize": 11.0
    },
    {
      "id": "lbl_scaled_l",
      "x": 279.0,
      "y": 224.0,
      "text": "3l",
      "role": "dimension",
      "labelHalo": true,
      "fontSize": 11.0
    },
    {
      "id": "lbl_scaled_b",
      "x": 360.0,
      "y": 200.0,
      "text": "3b",
      "role": "dimension",
      "labelHalo": true,
      "leaderTo": {
        "x": 331.0,
        "y": 186.0
      },
      "fontSize": 11.0
    },
    {
      "id": "lbl_scaled_h",
      "x": 390.0,
      "y": 136.0,
      "text": "3h",
      "role": "dimension",
      "labelHalo": true,
      "fontSize": 11.0
    }
  ],
  "altText": "Side-by-side comparison of Original and All Dims \u00d7 3 rectangular prisms showing how scaling dimensions changes the solid."
}
```

**Solution:**

Scale surface area by $k^2 = 3^2 = 9$:

$$SA_{\text{new}} = 3^2 \times 55$$

$$SA_{\text{new}} = 9 \times 55$$

$$SA_{\text{new}} = 495\text{ cm}^2$$

Scale volume by $k^3 = 3^3 = 27$:

$$V_{\text{new}} = 3^3 \times 25$$

$$V_{\text{new}} = 27 \times 25$$

$$V_{\text{new}} = 675\text{ cm}^3$$

---

## Worked Example 4: Combined Scaling — Doubling Radius and Halving Height
A right circular cylinder has original volume $V_1 = 50\text{ cm}^3$. Its radius is doubled ($2r$) and its height is halved ($\dfrac{1}{2}h$). Calculate its new volume $V_{\text{new}}$.

```solid-diagram
{
  "version": "1.0",
  "kind": "solid",
  "viewBox": {
    "width": 440,
    "height": 260
  },
  "scene": "comparison",
  "solidType": "cylinder",
  "notToScale": true,
  "faces": [
    {
      "id": "orig_body",
      "points": [
        {
          "x": 108.0,
          "y": 86.0
        },
        {
          "x": 168.0,
          "y": 86.0
        },
        {
          "x": 168.0,
          "y": 212.0
        },
        {
          "x": 108.0,
          "y": 212.0
        }
      ],
      "fillRole": "front",
      "opacity": 0.25
    },
    {
      "id": "scaled_body",
      "points": [
        {
          "x": 234.0,
          "y": 144.0
        },
        {
          "x": 334.0,
          "y": 144.0
        },
        {
          "x": 334.0,
          "y": 212.0
        },
        {
          "x": 234.0,
          "y": 212.0
        }
      ],
      "fillRole": "accent",
      "opacity": 0.22
    }
  ],
  "ellipses": [
    {
      "id": "orig_bot",
      "cx": 138.0,
      "cy": 212.0,
      "rx": 30.0,
      "ry": 11.0,
      "fillRole": "base",
      "strokeStyle": "front_solid_back_dashed",
      "strokeRole": "primary"
    },
    {
      "id": "orig_top",
      "cx": 138.0,
      "cy": 86.0,
      "rx": 30.0,
      "ry": 11.0,
      "fillRole": "top",
      "strokeStyle": "solid",
      "strokeRole": "primary"
    },
    {
      "id": "scaled_bot",
      "cx": 284.0,
      "cy": 212.0,
      "rx": 50.0,
      "ry": 17.0,
      "fillRole": "base",
      "strokeStyle": "front_solid_back_dashed",
      "strokeRole": "primary"
    },
    {
      "id": "scaled_top",
      "cx": 284.0,
      "cy": 144.0,
      "rx": 50.0,
      "ry": 17.0,
      "fillRole": "top",
      "strokeStyle": "solid",
      "strokeRole": "primary"
    }
  ],
  "edges": [
    {
      "id": "arrow_scale",
      "x1": 185.0,
      "y1": 163.5,
      "x2": 217.0,
      "y2": 163.5,
      "style": "dimension",
      "strokeRole": "accent",
      "arrows": "end",
      "tickMarks": 0
    },
    {
      "id": "orig_left",
      "x1": 108.0,
      "y1": 86.0,
      "x2": 108.0,
      "y2": 212.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_right",
      "x1": 168.0,
      "y1": 86.0,
      "x2": 168.0,
      "y2": 212.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_rad",
      "x1": 138.0,
      "y1": 86.0,
      "x2": 168.0,
      "y2": 86.0,
      "style": "solid",
      "strokeRole": "accent",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_h_ext_top",
      "x1": 104.0,
      "y1": 86.0,
      "x2": 95.0,
      "y2": 86.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_h_ext_bot",
      "x1": 104.0,
      "y1": 212.0,
      "x2": 95.0,
      "y2": 212.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_h_dim",
      "x1": 99.0,
      "y1": 86.0,
      "x2": 99.0,
      "y2": 212.0,
      "style": "dimension",
      "strokeRole": "accent",
      "arrows": "both",
      "tickMarks": 0
    },
    {
      "id": "scaled_left",
      "x1": 234.0,
      "y1": 144.0,
      "x2": 234.0,
      "y2": 212.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_right",
      "x1": 334.0,
      "y1": 144.0,
      "x2": 334.0,
      "y2": 212.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_rad",
      "x1": 284.0,
      "y1": 144.0,
      "x2": 334.0,
      "y2": 144.0,
      "style": "solid",
      "strokeRole": "accent",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_h_ext_top",
      "x1": 338.0,
      "y1": 144.0,
      "x2": 347.0,
      "y2": 144.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_h_ext_bot",
      "x1": 338.0,
      "y1": 212.0,
      "x2": 347.0,
      "y2": 212.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_h_dim",
      "x1": 343.0,
      "y1": 144.0,
      "x2": 343.0,
      "y2": 212.0,
      "style": "dimension",
      "strokeRole": "accent",
      "arrows": "both",
      "tickMarks": 0
    }
  ],
  "markers": [
    {
      "id": "orig_centre",
      "kind": "dot",
      "x": 138.0,
      "y": 86.0,
      "size": 3.2
    },
    {
      "id": "scaled_centre",
      "kind": "dot",
      "x": 284.0,
      "y": 144.0,
      "size": 3.2
    }
  ],
  "labels": [
    {
      "id": "title_orig",
      "x": 138.0,
      "y": 24.0,
      "text": "Original",
      "role": "title",
      "labelHalo": false
    },
    {
      "id": "title_scaled",
      "x": 284.0,
      "y": 24.0,
      "text": "r \u00d7 2, h \u00f7 2",
      "role": "title",
      "labelHalo": false
    },
    {
      "id": "lbl_orig_r",
      "x": 150.0,
      "y": 50.0,
      "text": "r",
      "role": "dimension",
      "labelHalo": true,
      "leaderTo": {
        "x": 153.0,
        "y": 86.0
      },
      "fontSize": 11.0
    },
    {
      "id": "lbl_orig_h",
      "x": 50.0,
      "y": 149.0,
      "text": "h",
      "role": "dimension",
      "labelHalo": true,
      "fontSize": 11.0
    },
    {
      "id": "lbl_scaled_r",
      "x": 298.0,
      "y": 96.0,
      "text": "2r",
      "role": "dimension",
      "labelHalo": true,
      "leaderTo": {
        "x": 309.0,
        "y": 144.0
      },
      "fontSize": 11.0
    },
    {
      "id": "lbl_scaled_h",
      "x": 390.0,
      "y": 178.0,
      "text": "0,5h",
      "role": "dimension",
      "labelHalo": true,
      "fontSize": 11.0
    }
  ],
  "altText": "Side-by-side comparison of Original and r \u00d7 2, h \u00f7 2 cylinders showing how scaling dimensions changes the solid."
}
```

**Solution:**

Substitute $2r$ and $0{,}5h$ into $V = \pi r^2 h$:

$$V_{\text{new}} = 2^2 \times 0{,}5 \times V_1$$

$$V_{\text{new}} = 4 \times 0{,}5 \times 50$$

$$V_{\text{new}} = 2 \times 50$$

$$V_{\text{new}} = 100\text{ cm}^3$$

Doubling the radius and halving the height do **not** cancel out on a cylinder because radius is squared!

---

## Watch Out! Common Mistakes to Avoid

### Mistake 1: Assuming Doubling All Dimensions Only Doubles Volume
If a rectangular prism with volume $V_1 = 35\text{ cm}^3$ has all three dimensions doubled, multiplying by $2$ gives $70\text{ cm}^3$—which is wrong! Each of the three dimensions doubles ($2 \times 2 \times 2$), so the volume is multiplied by **$8$**, giving $280\text{ cm}^3$.

```solid-diagram
{
  "version": "1.0",
  "kind": "solid",
  "viewBox": {
    "width": 440,
    "height": 260
  },
  "scene": "comparison",
  "solidType": "rectangular_prism",
  "notToScale": true,
  "faces": [
    {
      "id": "orig_front",
      "points": [
        {
          "x": 96.0,
          "y": 198.0
        },
        {
          "x": 158.0,
          "y": 198.0
        },
        {
          "x": 158.0,
          "y": 140.0
        },
        {
          "x": 96.0,
          "y": 140.0
        }
      ],
      "fillRole": "front"
    },
    {
      "id": "orig_top",
      "points": [
        {
          "x": 96.0,
          "y": 140.0
        },
        {
          "x": 158.0,
          "y": 140.0
        },
        {
          "x": 178.0,
          "y": 122.0
        },
        {
          "x": 116.0,
          "y": 122.0
        }
      ],
      "fillRole": "top"
    },
    {
      "id": "orig_side",
      "points": [
        {
          "x": 158.0,
          "y": 198.0
        },
        {
          "x": 178.0,
          "y": 180.0
        },
        {
          "x": 178.0,
          "y": 122.0
        },
        {
          "x": 158.0,
          "y": 140.0
        }
      ],
      "fillRole": "side"
    },
    {
      "id": "scaled_front",
      "points": [
        {
          "x": 240.0,
          "y": 198.0
        },
        {
          "x": 318.0,
          "y": 198.0
        },
        {
          "x": 318.0,
          "y": 122.0
        },
        {
          "x": 240.0,
          "y": 122.0
        }
      ],
      "fillRole": "accent"
    },
    {
      "id": "scaled_top",
      "points": [
        {
          "x": 240.0,
          "y": 122.0
        },
        {
          "x": 318.0,
          "y": 122.0
        },
        {
          "x": 344.0,
          "y": 98.0
        },
        {
          "x": 266.0,
          "y": 98.0
        }
      ],
      "fillRole": "top"
    },
    {
      "id": "scaled_side",
      "points": [
        {
          "x": 318.0,
          "y": 198.0
        },
        {
          "x": 344.0,
          "y": 174.0
        },
        {
          "x": 344.0,
          "y": 98.0
        },
        {
          "x": 318.0,
          "y": 122.0
        }
      ],
      "fillRole": "side"
    }
  ],
  "ellipses": [],
  "edges": [
    {
      "id": "arrow_scale",
      "x1": 193.0,
      "y1": 152.0,
      "x2": 225.0,
      "y2": 152.0,
      "style": "dimension",
      "strokeRole": "accent",
      "arrows": "end",
      "tickMarks": 0
    },
    {
      "id": "orig_hd",
      "x1": 116.0,
      "y1": 180.0,
      "x2": 96.0,
      "y2": 198.0,
      "style": "dashed",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_hb",
      "x1": 116.0,
      "y1": 180.0,
      "x2": 178.0,
      "y2": 180.0,
      "style": "dashed",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_hv",
      "x1": 116.0,
      "y1": 180.0,
      "x2": 116.0,
      "y2": 122.0,
      "style": "dashed",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_fb",
      "x1": 96.0,
      "y1": 198.0,
      "x2": 158.0,
      "y2": 198.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_fr",
      "x1": 158.0,
      "y1": 198.0,
      "x2": 158.0,
      "y2": 140.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_ft",
      "x1": 158.0,
      "y1": 140.0,
      "x2": 96.0,
      "y2": 140.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_fl",
      "x1": 96.0,
      "y1": 140.0,
      "x2": 96.0,
      "y2": 198.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_tl",
      "x1": 96.0,
      "y1": 140.0,
      "x2": 116.0,
      "y2": 122.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_tr",
      "x1": 158.0,
      "y1": 140.0,
      "x2": 178.0,
      "y2": 122.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_bt",
      "x1": 116.0,
      "y1": 122.0,
      "x2": 178.0,
      "y2": 122.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_br",
      "x1": 158.0,
      "y1": 198.0,
      "x2": 178.0,
      "y2": 180.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_bvr",
      "x1": 178.0,
      "y1": 180.0,
      "x2": 178.0,
      "y2": 122.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_h_ext_top",
      "x1": 92.0,
      "y1": 140.0,
      "x2": 84.0,
      "y2": 140.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_h_ext_bot",
      "x1": 92.0,
      "y1": 198.0,
      "x2": 84.0,
      "y2": 198.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_h_dim",
      "x1": 88.0,
      "y1": 140.0,
      "x2": 88.0,
      "y2": 198.0,
      "style": "dimension",
      "strokeRole": "accent",
      "arrows": "both",
      "tickMarks": 0
    },
    {
      "id": "scaled_hd",
      "x1": 266.0,
      "y1": 174.0,
      "x2": 240.0,
      "y2": 198.0,
      "style": "dashed",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_hb",
      "x1": 266.0,
      "y1": 174.0,
      "x2": 344.0,
      "y2": 174.0,
      "style": "dashed",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_hv",
      "x1": 266.0,
      "y1": 174.0,
      "x2": 266.0,
      "y2": 98.0,
      "style": "dashed",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_fb",
      "x1": 240.0,
      "y1": 198.0,
      "x2": 318.0,
      "y2": 198.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_fr",
      "x1": 318.0,
      "y1": 198.0,
      "x2": 318.0,
      "y2": 122.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_ft",
      "x1": 318.0,
      "y1": 122.0,
      "x2": 240.0,
      "y2": 122.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_fl",
      "x1": 240.0,
      "y1": 122.0,
      "x2": 240.0,
      "y2": 198.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_tl",
      "x1": 240.0,
      "y1": 122.0,
      "x2": 266.0,
      "y2": 98.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_tr",
      "x1": 318.0,
      "y1": 122.0,
      "x2": 344.0,
      "y2": 98.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_bt",
      "x1": 266.0,
      "y1": 98.0,
      "x2": 344.0,
      "y2": 98.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_br",
      "x1": 318.0,
      "y1": 198.0,
      "x2": 344.0,
      "y2": 174.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_bvr",
      "x1": 344.0,
      "y1": 174.0,
      "x2": 344.0,
      "y2": 98.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_h_ext_top",
      "x1": 348.0,
      "y1": 98.0,
      "x2": 356.0,
      "y2": 98.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_h_ext_bot",
      "x1": 348.0,
      "y1": 174.0,
      "x2": 356.0,
      "y2": 174.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_h_dim",
      "x1": 352.0,
      "y1": 98.0,
      "x2": 352.0,
      "y2": 174.0,
      "style": "dimension",
      "strokeRole": "accent",
      "arrows": "both",
      "tickMarks": 0
    }
  ],
  "markers": [],
  "labels": [
    {
      "id": "title_orig",
      "x": 132.0,
      "y": 24.0,
      "text": "Original",
      "role": "title",
      "labelHalo": false
    },
    {
      "id": "title_scaled",
      "x": 292.0,
      "y": 24.0,
      "text": "All Dims \u00d7 2",
      "role": "title",
      "labelHalo": false
    },
    {
      "id": "lbl_orig_l",
      "x": 127.0,
      "y": 224.0,
      "text": "l",
      "role": "dimension",
      "labelHalo": true,
      "fontSize": 11.0
    },
    {
      "id": "lbl_orig_b",
      "x": 188.0,
      "y": 200.0,
      "text": "b",
      "role": "dimension",
      "labelHalo": true,
      "leaderTo": {
        "x": 168.0,
        "y": 189.0
      },
      "fontSize": 11.0
    },
    {
      "id": "lbl_orig_h",
      "x": 50.0,
      "y": 169.0,
      "text": "h",
      "role": "dimension",
      "labelHalo": true,
      "fontSize": 11.0
    },
    {
      "id": "lbl_scaled_l",
      "x": 279.0,
      "y": 224.0,
      "text": "2l",
      "role": "dimension",
      "labelHalo": true,
      "fontSize": 11.0
    },
    {
      "id": "lbl_scaled_b",
      "x": 360.0,
      "y": 200.0,
      "text": "2b",
      "role": "dimension",
      "labelHalo": true,
      "leaderTo": {
        "x": 331.0,
        "y": 186.0
      },
      "fontSize": 11.0
    },
    {
      "id": "lbl_scaled_h",
      "x": 390.0,
      "y": 136.0,
      "text": "2h",
      "role": "dimension",
      "labelHalo": true,
      "fontSize": 11.0
    }
  ],
  "altText": "Side-by-side comparison of Original and All Dims \u00d7 2 rectangular prisms showing how scaling dimensions changes the solid."
}
```

### Mistake 2: Assuming Scaling a Cylinder's Radius Scales Volume Linearly
If a right cylinder has original volume $V_1 = 40\text{ cm}^3$ and its radius is tripled ($3r$) with constant height, multiplying by $3$ gives $120\text{ cm}^3$—which is wrong! Because $r$ is squared in $V = \pi r^2 h$, tripling $r$ multiplies the volume by **$3^2 = 9$**, giving $360\text{ cm}^3$.

```solid-diagram
{
  "version": "1.0",
  "kind": "solid",
  "viewBox": {
    "width": 440,
    "height": 260
  },
  "scene": "comparison",
  "solidType": "cylinder",
  "notToScale": true,
  "faces": [
    {
      "id": "orig_body",
      "points": [
        {
          "x": 108.0,
          "y": 98.0
        },
        {
          "x": 168.0,
          "y": 98.0
        },
        {
          "x": 168.0,
          "y": 212.0
        },
        {
          "x": 108.0,
          "y": 212.0
        }
      ],
      "fillRole": "front",
      "opacity": 0.25
    },
    {
      "id": "scaled_body",
      "points": [
        {
          "x": 234.0,
          "y": 98.0
        },
        {
          "x": 334.0,
          "y": 98.0
        },
        {
          "x": 334.0,
          "y": 212.0
        },
        {
          "x": 234.0,
          "y": 212.0
        }
      ],
      "fillRole": "accent",
      "opacity": 0.22
    }
  ],
  "ellipses": [
    {
      "id": "orig_bot",
      "cx": 138.0,
      "cy": 212.0,
      "rx": 30.0,
      "ry": 11.0,
      "fillRole": "base",
      "strokeStyle": "front_solid_back_dashed",
      "strokeRole": "primary"
    },
    {
      "id": "orig_top",
      "cx": 138.0,
      "cy": 98.0,
      "rx": 30.0,
      "ry": 11.0,
      "fillRole": "top",
      "strokeStyle": "solid",
      "strokeRole": "primary"
    },
    {
      "id": "scaled_bot",
      "cx": 284.0,
      "cy": 212.0,
      "rx": 50.0,
      "ry": 17.0,
      "fillRole": "base",
      "strokeStyle": "front_solid_back_dashed",
      "strokeRole": "primary"
    },
    {
      "id": "scaled_top",
      "cx": 284.0,
      "cy": 98.0,
      "rx": 50.0,
      "ry": 17.0,
      "fillRole": "top",
      "strokeStyle": "solid",
      "strokeRole": "primary"
    }
  ],
  "edges": [
    {
      "id": "arrow_scale",
      "x1": 185.0,
      "y1": 155.0,
      "x2": 217.0,
      "y2": 155.0,
      "style": "dimension",
      "strokeRole": "accent",
      "arrows": "end",
      "tickMarks": 0
    },
    {
      "id": "orig_left",
      "x1": 108.0,
      "y1": 98.0,
      "x2": 108.0,
      "y2": 212.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_right",
      "x1": 168.0,
      "y1": 98.0,
      "x2": 168.0,
      "y2": 212.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_rad",
      "x1": 138.0,
      "y1": 98.0,
      "x2": 168.0,
      "y2": 98.0,
      "style": "solid",
      "strokeRole": "accent",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_h_ext_top",
      "x1": 104.0,
      "y1": 98.0,
      "x2": 95.0,
      "y2": 98.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_h_ext_bot",
      "x1": 104.0,
      "y1": 212.0,
      "x2": 95.0,
      "y2": 212.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_h_dim",
      "x1": 99.0,
      "y1": 98.0,
      "x2": 99.0,
      "y2": 212.0,
      "style": "dimension",
      "strokeRole": "accent",
      "arrows": "both",
      "tickMarks": 0
    },
    {
      "id": "scaled_left",
      "x1": 234.0,
      "y1": 98.0,
      "x2": 234.0,
      "y2": 212.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_right",
      "x1": 334.0,
      "y1": 98.0,
      "x2": 334.0,
      "y2": 212.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_rad",
      "x1": 284.0,
      "y1": 98.0,
      "x2": 334.0,
      "y2": 98.0,
      "style": "solid",
      "strokeRole": "accent",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_h_ext_top",
      "x1": 338.0,
      "y1": 98.0,
      "x2": 347.0,
      "y2": 98.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_h_ext_bot",
      "x1": 338.0,
      "y1": 212.0,
      "x2": 347.0,
      "y2": 212.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_h_dim",
      "x1": 343.0,
      "y1": 98.0,
      "x2": 343.0,
      "y2": 212.0,
      "style": "dimension",
      "strokeRole": "accent",
      "arrows": "both",
      "tickMarks": 0
    }
  ],
  "markers": [
    {
      "id": "orig_centre",
      "kind": "dot",
      "x": 138.0,
      "y": 98.0,
      "size": 3.2
    },
    {
      "id": "scaled_centre",
      "kind": "dot",
      "x": 284.0,
      "y": 98.0,
      "size": 3.2
    }
  ],
  "labels": [
    {
      "id": "title_orig",
      "x": 138.0,
      "y": 24.0,
      "text": "Original",
      "role": "title",
      "labelHalo": false
    },
    {
      "id": "title_scaled",
      "x": 284.0,
      "y": 24.0,
      "text": "Radius \u00d7 3",
      "role": "title",
      "labelHalo": false
    },
    {
      "id": "lbl_orig_r",
      "x": 150.0,
      "y": 56.0,
      "text": "r",
      "role": "dimension",
      "labelHalo": true,
      "leaderTo": {
        "x": 153.0,
        "y": 98.0
      },
      "fontSize": 11.0
    },
    {
      "id": "lbl_orig_h",
      "x": 50.0,
      "y": 155.0,
      "text": "h",
      "role": "dimension",
      "labelHalo": true,
      "fontSize": 11.0
    },
    {
      "id": "lbl_scaled_r",
      "x": 298.0,
      "y": 56.0,
      "text": "3r",
      "role": "dimension",
      "labelHalo": true,
      "leaderTo": {
        "x": 309.0,
        "y": 98.0
      },
      "fontSize": 11.0
    },
    {
      "id": "lbl_scaled_h",
      "x": 390.0,
      "y": 155.0,
      "text": "h",
      "role": "dimension",
      "labelHalo": true,
      "fontSize": 11.0
    }
  ],
  "altText": "Side-by-side comparison of Original and Radius \u00d7 3 cylinders showing how scaling dimensions changes the solid."
}
```

### Mistake 3: Swapping the Surface Area ($k^2$) and Volume ($k^3$) Exponents
When all dimensions of a closed cylinder with surface area $SA_1 = 70\text{ cm}^2$ are doubled ($k = 2$), its surface area is multiplied by **$2^2 = 4$** ($280\text{ cm}^2$), **not** by $2^3 = 8$ ($560\text{ cm}^2$). Always link **area (2D)** to **$k^2$** and **volume (3D)** to **$k^3$**.

```solid-diagram
{
  "version": "1.0",
  "kind": "solid",
  "viewBox": {
    "width": 440,
    "height": 260
  },
  "scene": "comparison",
  "solidType": "cylinder",
  "notToScale": true,
  "faces": [
    {
      "id": "orig_body",
      "points": [
        {
          "x": 104.0,
          "y": 110.0
        },
        {
          "x": 172.0,
          "y": 110.0
        },
        {
          "x": 172.0,
          "y": 212.0
        },
        {
          "x": 104.0,
          "y": 212.0
        }
      ],
      "fillRole": "front",
      "opacity": 0.25
    },
    {
      "id": "scaled_body",
      "points": [
        {
          "x": 240.0,
          "y": 84.0
        },
        {
          "x": 336.0,
          "y": 84.0
        },
        {
          "x": 336.0,
          "y": 212.0
        },
        {
          "x": 240.0,
          "y": 212.0
        }
      ],
      "fillRole": "accent",
      "opacity": 0.22
    }
  ],
  "ellipses": [
    {
      "id": "orig_bot",
      "cx": 138.0,
      "cy": 212.0,
      "rx": 34.0,
      "ry": 12.0,
      "fillRole": "base",
      "strokeStyle": "front_solid_back_dashed",
      "strokeRole": "primary"
    },
    {
      "id": "orig_top",
      "cx": 138.0,
      "cy": 110.0,
      "rx": 34.0,
      "ry": 12.0,
      "fillRole": "top",
      "strokeStyle": "solid",
      "strokeRole": "primary"
    },
    {
      "id": "scaled_bot",
      "cx": 288.0,
      "cy": 212.0,
      "rx": 48.0,
      "ry": 16.0,
      "fillRole": "base",
      "strokeStyle": "front_solid_back_dashed",
      "strokeRole": "primary"
    },
    {
      "id": "scaled_top",
      "cx": 288.0,
      "cy": 84.0,
      "rx": 48.0,
      "ry": 16.0,
      "fillRole": "top",
      "strokeStyle": "solid",
      "strokeRole": "primary"
    }
  ],
  "edges": [
    {
      "id": "arrow_scale",
      "x1": 190.0,
      "y1": 154.5,
      "x2": 222.0,
      "y2": 154.5,
      "style": "dimension",
      "strokeRole": "accent",
      "arrows": "end",
      "tickMarks": 0
    },
    {
      "id": "orig_left",
      "x1": 104.0,
      "y1": 110.0,
      "x2": 104.0,
      "y2": 212.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_right",
      "x1": 172.0,
      "y1": 110.0,
      "x2": 172.0,
      "y2": 212.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_rad",
      "x1": 138.0,
      "y1": 110.0,
      "x2": 172.0,
      "y2": 110.0,
      "style": "solid",
      "strokeRole": "accent",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_h_ext_top",
      "x1": 100.0,
      "y1": 110.0,
      "x2": 91.0,
      "y2": 110.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_h_ext_bot",
      "x1": 100.0,
      "y1": 212.0,
      "x2": 91.0,
      "y2": 212.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "orig_h_dim",
      "x1": 95.0,
      "y1": 110.0,
      "x2": 95.0,
      "y2": 212.0,
      "style": "dimension",
      "strokeRole": "accent",
      "arrows": "both",
      "tickMarks": 0
    },
    {
      "id": "scaled_left",
      "x1": 240.0,
      "y1": 84.0,
      "x2": 240.0,
      "y2": 212.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_right",
      "x1": 336.0,
      "y1": 84.0,
      "x2": 336.0,
      "y2": 212.0,
      "style": "solid",
      "strokeRole": "primary",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_rad",
      "x1": 288.0,
      "y1": 84.0,
      "x2": 336.0,
      "y2": 84.0,
      "style": "solid",
      "strokeRole": "accent",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_h_ext_top",
      "x1": 340.0,
      "y1": 84.0,
      "x2": 349.0,
      "y2": 84.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_h_ext_bot",
      "x1": 340.0,
      "y1": 212.0,
      "x2": 349.0,
      "y2": 212.0,
      "style": "aux",
      "strokeRole": "muted",
      "arrows": "none",
      "tickMarks": 0
    },
    {
      "id": "scaled_h_dim",
      "x1": 345.0,
      "y1": 84.0,
      "x2": 345.0,
      "y2": 212.0,
      "style": "dimension",
      "strokeRole": "accent",
      "arrows": "both",
      "tickMarks": 0
    }
  ],
  "markers": [
    {
      "id": "orig_centre",
      "kind": "dot",
      "x": 138.0,
      "y": 110.0,
      "size": 3.2
    },
    {
      "id": "scaled_centre",
      "kind": "dot",
      "x": 288.0,
      "y": 84.0,
      "size": 3.2
    }
  ],
  "labels": [
    {
      "id": "title_orig",
      "x": 138.0,
      "y": 24.0,
      "text": "Original",
      "role": "title",
      "labelHalo": false
    },
    {
      "id": "title_scaled",
      "x": 288.0,
      "y": 24.0,
      "text": "All Dims \u00d7 2",
      "role": "title",
      "labelHalo": false
    },
    {
      "id": "lbl_orig_r",
      "x": 150.0,
      "y": 68.0,
      "text": "r",
      "role": "dimension",
      "labelHalo": true,
      "leaderTo": {
        "x": 155.0,
        "y": 110.0
      },
      "fontSize": 11.0
    },
    {
      "id": "lbl_orig_h",
      "x": 50.0,
      "y": 161.0,
      "text": "h",
      "role": "dimension",
      "labelHalo": true,
      "fontSize": 11.0
    },
    {
      "id": "lbl_scaled_r",
      "x": 302.0,
      "y": 52.0,
      "text": "2r",
      "role": "dimension",
      "labelHalo": true,
      "leaderTo": {
        "x": 312.0,
        "y": 84.0
      },
      "fontSize": 11.0
    },
    {
      "id": "lbl_scaled_h",
      "x": 390.0,
      "y": 148.0,
      "text": "2h",
      "role": "dimension",
      "labelHalo": true,
      "fontSize": 11.0
    }
  ],
  "altText": "Side-by-side comparison of Original and All Dims \u00d7 2 cylinders showing how scaling dimensions changes the solid."
}
```
