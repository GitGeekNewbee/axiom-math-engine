"""Pure analytic Cartesian plane kernel, line clipping, SA CAPS formatting, and spec builders.

Pairs with ``generators.grade9._cartesian_layout`` to construct collision-free,
bounds-safe, mobile-calibrated (360 px) Grade 9 CAPS Linear Graphs ``diagram_spec``
v1.0 payloads with ``kind: "cartesian"``.
"""

from __future__ import annotations

from collections.abc import Sequence
from decimal import Decimal
from typing import TYPE_CHECKING, Any

from app.generators.cartesian_spec import (
    CARTESIAN_SPEC_KIND,
    CARTESIAN_SPEC_VERSION,
    DEFAULT_CARTESIAN_VIEWBOX_HEIGHT,
    DEFAULT_CARTESIAN_VIEWBOX_WIDTH,
    DEFAULT_PLOT_AREA_HEIGHT,
    DEFAULT_PLOT_AREA_WIDTH,
    DEFAULT_PLOT_AREA_X,
    DEFAULT_PLOT_AREA_Y,
    CartesianAnnotationSpec,
    CartesianAxesSpec,
    CartesianCalloutAnnotation,
    CartesianColorRole,
    CartesianDiagramSpec,
    CartesianDomain,
    CartesianGradientTriangleAnnotation,
    CartesianLineSpec,
    CartesianLineStyle,
    CartesianMarkerStyle,
    CartesianOffset,
    CartesianPlotArea,
    CartesianPoint2D,
    CartesianPointSpec,
    CartesianPolygonSpec,
    CartesianTextAnchor,
    CartesianVectorSpec,
    CartesianViewBox,
    check_sa_cartesian_label_notation,
    format_sa_coord,
    format_sa_number,
    round_half_up_float,
)

if TYPE_CHECKING:
    from generators.grade9._cartesian_layout import (
        solve_cartesian_layout as solve_cartesian_layout,
    )
    from generators.grade9._cartesian_layout import (
        validate_cartesian_spec as validate_cartesian_spec,
    )

Point2D = tuple[float, float]

__all__ = [
    "CARTESIAN_SPEC_KIND",
    "CARTESIAN_SPEC_VERSION",
    "DEFAULT_CARTESIAN_VIEWBOX_WIDTH",
    "DEFAULT_CARTESIAN_VIEWBOX_HEIGHT",
    "DEFAULT_PLOT_AREA_X",
    "DEFAULT_PLOT_AREA_Y",
    "DEFAULT_PLOT_AREA_WIDTH",
    "DEFAULT_PLOT_AREA_HEIGHT",
    "CartesianAnnotationSpec",
    "CartesianAxesSpec",
    "CartesianCalloutAnnotation",
    "CartesianColorRole",
    "CartesianDiagramSpec",
    "CartesianDomain",
    "CartesianGradientTriangleAnnotation",
    "CartesianLineSpec",
    "CartesianLineStyle",
    "CartesianMarkerStyle",
    "CartesianOffset",
    "CartesianPlotArea",
    "CartesianPoint2D",
    "CartesianPointSpec",
    "CartesianPolygonSpec",
    "CartesianTextAnchor",
    "CartesianVectorSpec",
    "CartesianViewBox",
    "Point2D",
    "build_cartesian_spec",
    "check_sa_cartesian_label_notation",
    "clip_infinite_line_to_domain",
    "compute_axes_svg_coords",
    "format_sa_coord",
    "format_sa_linear_equation",
    "format_sa_number",
    "generate_axis_ticks",
    "make_callout",
    "make_cartesian_line",
    "make_cartesian_point",
    "make_cartesian_polygon",
    "make_cartesian_vector",
    "make_gradient_triangle",
    "project_math_to_svg",
    "round_half_up_float",
    "solve_cartesian_layout",
    "unproject_svg_to_math",
    "validate_cartesian_spec",
]


def _as_domain_tuple(domain: CartesianDomain | dict[str, Any]) -> tuple[float, float, float, float]:
    if isinstance(domain, CartesianDomain):
        return (domain.x_min, domain.x_max, domain.y_min, domain.y_max)
    return (
        float(domain["xMin"]),
        float(domain["xMax"]),
        float(domain["yMin"]),
        float(domain["yMax"]),
    )


def _as_plot_area_tuple(
    plot_area: CartesianPlotArea | dict[str, Any] | None,
) -> tuple[float, float, float, float]:
    if plot_area is None:
        return (
            DEFAULT_PLOT_AREA_X,
            DEFAULT_PLOT_AREA_Y,
            DEFAULT_PLOT_AREA_WIDTH,
            DEFAULT_PLOT_AREA_HEIGHT,
        )
    if isinstance(plot_area, CartesianPlotArea):
        return (plot_area.x, plot_area.y, plot_area.width, plot_area.height)
    return (
        float(plot_area["x"]),
        float(plot_area["y"]),
        float(plot_area["width"]),
        float(plot_area["height"]),
    )


# ---------------------------------------------------------------------------
# 1. Exact Analytic Math <-> SVG Projection & Tick Generation
# ---------------------------------------------------------------------------


def project_math_to_svg(
    x: float,
    y: float,
    domain: CartesianDomain | dict[str, Any],
    plot_area: CartesianPlotArea | dict[str, Any] | None = None,
) -> Point2D:
    """Project mathematical ``(x, y)`` analytically into SVG viewport pixel coordinates."""
    x_min, x_max, y_min, y_max = _as_domain_tuple(domain)
    px, py, pw, ph = _as_plot_area_tuple(plot_area)
    svg_x = px + ((float(x) - x_min) / (x_max - x_min)) * pw
    svg_y = py + ((y_max - float(y)) / (y_max - y_min)) * ph
    return (svg_x, svg_y)


def unproject_svg_to_math(
    svg_x: float,
    svg_y: float,
    domain: CartesianDomain | dict[str, Any],
    plot_area: CartesianPlotArea | dict[str, Any] | None = None,
) -> Point2D:
    """Invert ``project_math_to_svg`` from SVG pixel coordinates back to mathematical ``(x, y)``."""
    x_min, x_max, y_min, y_max = _as_domain_tuple(domain)
    px, py, pw, ph = _as_plot_area_tuple(plot_area)
    math_x = x_min + ((float(svg_x) - px) / pw) * (x_max - x_min)
    math_y = y_max - ((float(svg_y) - py) / ph) * (y_max - y_min)
    return (math_x, math_y)


def compute_axes_svg_coords(
    domain: CartesianDomain | dict[str, Any],
    plot_area: CartesianPlotArea | dict[str, Any] | None = None,
) -> tuple[float, float]:
    """Return ``(axis_x_svg, axis_y_svg)`` where the y-axis and x-axis are drawn in SVG space.

    When ``0`` lies inside ``[xMin, xMax]`` (respectively ``[yMin, yMax]``), the axis is drawn at
    mathematical ``0``; otherwise it clamps cleanly to the nearest plotting-box edge.
    """
    x_min, x_max, y_min, y_max = _as_domain_tuple(domain)
    px, py, pw, ph = _as_plot_area_tuple(plot_area)

    if x_min <= 0.0 <= x_max:
        axis_x_svg, _ = project_math_to_svg(0.0, y_min, domain, plot_area)
    elif x_min > 0.0:
        axis_x_svg = px
    else:
        axis_x_svg = px + pw

    if y_min <= 0.0 <= y_max:
        _, axis_y_svg = project_math_to_svg(x_min, 0.0, domain, plot_area)
    elif y_min > 0.0:
        axis_y_svg = py + ph
    else:
        axis_y_svg = py

    return (axis_x_svg, axis_y_svg)


def generate_axis_ticks(
    low: int | float | Decimal,
    high: int | float | Decimal,
    step: int | float | Decimal,
) -> list[Decimal]:
    """Generate exact ``Decimal`` axis tick values aligned to multiples of ``step`` within ``[low, high]``."""
    d_low = low if isinstance(low, Decimal) else Decimal(str(low))
    d_high = high if isinstance(high, Decimal) else Decimal(str(high))
    d_step = step if isinstance(step, Decimal) else Decimal(str(step))
    if d_step <= 0 or d_low >= d_high:
        return []

    # Start at the smallest integer multiple of d_step >= d_low.
    quotient = d_low / d_step
    start_k = int(quotient)
    if Decimal(start_k) * d_step < d_low - Decimal("1e-9"):
        start_k += 1

    ticks: list[Decimal] = []
    k = start_k
    max_iters = 200
    for _ in range(max_iters):
        val = Decimal(k) * d_step
        if val > d_high + Decimal("1e-9"):
            break
        if val >= d_low - Decimal("1e-9"):
            # Normalise -0 cleanly.
            ticks.append(Decimal("0") if val == 0 else val)
        k += 1
    return ticks


# ---------------------------------------------------------------------------
# 2. Analytic Line Clipping & SA Equation Formatting
# ---------------------------------------------------------------------------


def clip_infinite_line_to_domain(
    *,
    domain: CartesianDomain | dict[str, Any],
    slope: float | Decimal | None = None,
    y_intercept: float | Decimal | None = None,
    vertical_x: float | Decimal | None = None,
    p1: Point2D | None = None,
    p2: Point2D | None = None,
) -> tuple[Point2D, Point2D]:
    """Analytically clip an infinite line to the plotting domain ``[xMin, xMax] x [yMin, yMax]``.

    Returns two distinct mathematical endpoints ordered deterministically left-to-right
    (or bottom-to-top for vertical lines). Raises ``ValueError`` if the line misses the
    plotting box or intersects only at a single corner.
    """
    x_min, x_max, y_min, y_max = _as_domain_tuple(domain)
    eps = 1e-9

    if vertical_x is not None:
        xv = float(vertical_x)
        if xv < x_min - eps or xv > x_max + eps:
            raise ValueError(
                f"Vertical line x = {xv} lies outside x domain [{x_min}, {x_max}]."
            )
        clamped_x = max(x_min, min(x_max, xv))
        return (
            (round_half_up_float(clamped_x, 4), round_half_up_float(y_min, 4)),
            (round_half_up_float(clamped_x, 4), round_half_up_float(y_max, 4)),
        )

    if slope is not None and y_intercept is not None:
        m = float(slope)
        c = float(y_intercept)
    elif p1 is not None and p2 is not None:
        dx = float(p2[0]) - float(p1[0])
        dy = float(p2[1]) - float(p1[1])
        if abs(dx) < eps and abs(dy) < eps:
            raise ValueError("Cannot clip a degenerate line with identical points.")
        if abs(dx) < eps:
            return clip_infinite_line_to_domain(domain=domain, vertical_x=float(p1[0]))
        m = dy / dx
        c = float(p1[1]) - m * float(p1[0])
    else:
        raise ValueError(
            "Specify either vertical_x, (slope and y_intercept), or (p1 and p2) to clip a line."
        )

    candidates: list[Point2D] = []

    # Intersections with left and right vertical walls x = x_min, x = x_max.
    for x_wall in (x_min, x_max):
        y_val = m * x_wall + c
        if y_min - eps <= y_val <= y_max + eps:
            candidates.append((x_wall, max(y_min, min(y_max, y_val))))

    # Intersections with bottom and top horizontal walls y = y_min, y = y_max.
    if abs(m) > eps:
        for y_wall in (y_min, y_max):
            x_val = (y_wall - c) / m
            if x_min - eps <= x_val <= x_max + eps:
                candidates.append((max(x_min, min(x_max, x_val)), y_wall))

    # Deduplicate corner intersections cleanly.
    unique_pts: list[Point2D] = []
    for pt in candidates:
        if all((abs(pt[0] - u[0]) > 1e-6 or abs(pt[1] - u[1]) > 1e-6) for u in unique_pts):
            unique_pts.append(pt)

    if len(unique_pts) < 2:
        raise ValueError(
            f"Line y = {m}x + {c} does not cross plotting domain "
            f"[{x_min}, {x_max}] x [{y_min}, {y_max}] with positive length."
        )

    # Sort deterministically left-to-right, then bottom-to-top, and take extreme pair.
    unique_pts.sort(key=lambda pt: (pt[0], pt[1]))
    start_pt = unique_pts[0]
    end_pt = unique_pts[-1]
    return (
        (round_half_up_float(start_pt[0], 4), round_half_up_float(start_pt[1], 4)),
        (round_half_up_float(end_pt[0], 4), round_half_up_float(end_pt[1], 4)),
    )


def format_sa_linear_equation(
    *,
    slope: int | float | Decimal | None = None,
    y_intercept: int | float | Decimal | None = None,
    vertical_x: int | float | Decimal | None = None,
    max_decimals: int = 2,
) -> str:
    """Format a linear equation in clean South African CAPS notation (decimal comma, calm spacing).

    Examples:
        - ``slope=2, y_intercept=-4`` -> ``"y = 2x - 4"``
        - ``slope=-3, y_intercept=0`` -> ``"y = -3x"``
        - ``slope=0, y_intercept=3`` -> ``"y = 3"``
        - ``vertical_x=-2`` -> ``"x = -2"``
        - ``slope=Decimal("1.5"), y_intercept=-3`` -> ``"y = 1,5x - 3"``
    """
    if vertical_x is not None:
        return f"x = {format_sa_number(vertical_x, max_decimals=max_decimals)}"

    if slope is None or y_intercept is None:
        raise ValueError("Provide either vertical_x or both slope and y_intercept.")

    m_dec = slope if isinstance(slope, Decimal) else Decimal(str(slope))
    c_dec = y_intercept if isinstance(y_intercept, Decimal) else Decimal(str(y_intercept))

    if m_dec == 0:
        return f"y = {format_sa_number(c_dec, max_decimals=max_decimals)}"

    if m_dec == 1:
        mx_part = "x"
    elif m_dec == -1:
        mx_part = "-x"
    else:
        mx_part = f"{format_sa_number(m_dec, max_decimals=max_decimals)}x"

    if c_dec == 0:
        return f"y = {mx_part}"
    if c_dec > 0:
        return f"y = {mx_part} + {format_sa_number(c_dec, max_decimals=max_decimals)}"
    return f"y = {mx_part} - {format_sa_number(abs(c_dec), max_decimals=max_decimals)}"


# ---------------------------------------------------------------------------
# 3. High-Level Deterministic Spec Builders
# ---------------------------------------------------------------------------


def make_cartesian_line(
    line_id: str,
    *,
    domain: CartesianDomain | dict[str, Any],
    slope: int | float | Decimal | None = None,
    y_intercept: int | float | Decimal | None = None,
    vertical_x: int | float | Decimal | None = None,
    points: tuple[Point2D, Point2D] | None = None,
    clip_to_domain: bool = True,
    label: str | None = None,
    auto_label: bool = False,
    style: CartesianLineStyle = "solid",
    color_role: CartesianColorRole = "primary",
    arrows: bool = True,
    label_halo: bool = True,
    highlight_id: str | None = None,
) -> dict[str, Any]:
    """Construct a clipped, schema-compliant Cartesian line dictionary."""
    if vertical_x is not None:
        p_start, p_end = clip_infinite_line_to_domain(domain=domain, vertical_x=vertical_x)
        resolved_slope = None
        resolved_intercept = None
        resolved_vx: float | None = round_half_up_float(vertical_x, 4)
    elif slope is not None and y_intercept is not None:
        p_start, p_end = clip_infinite_line_to_domain(
            domain=domain, slope=slope, y_intercept=y_intercept
        )
        resolved_slope = round_half_up_float(slope, 4)
        resolved_intercept = round_half_up_float(y_intercept, 4)
        resolved_vx = None
    elif points is not None:
        if clip_to_domain:
            p_start, p_end = clip_infinite_line_to_domain(
                domain=domain, p1=points[0], p2=points[1]
            )
        else:
            p_start = (round_half_up_float(points[0][0], 4), round_half_up_float(points[0][1], 4))
            p_end = (round_half_up_float(points[1][0], 4), round_half_up_float(points[1][1], 4))
        dx = p_end[0] - p_start[0]
        dy = p_end[1] - p_start[1]
        if abs(dx) < 1e-9:
            resolved_vx = round_half_up_float(p_start[0], 4)
            resolved_slope = None
            resolved_intercept = None
        else:
            resolved_vx = None
            resolved_slope = round_half_up_float(dy / dx, 4)
            resolved_intercept = round_half_up_float(p_start[1] - (dy / dx) * p_start[0], 4)
    else:
        raise ValueError(
            f"Line '{line_id}' requires vertical_x, (slope & y_intercept), or points."
        )

    resolved_label = label
    if resolved_label is None and auto_label:
        resolved_label = format_sa_linear_equation(
            slope=slope if vertical_x is None else None,
            y_intercept=y_intercept if vertical_x is None else None,
            vertical_x=vertical_x,
        )

    entry: dict[str, Any] = {
        "id": str(line_id),
        "points": [
            {"x": p_start[0], "y": p_start[1]},
            {"x": p_end[0], "y": p_end[1]},
        ],
        "style": style,
        "colorRole": color_role,
        "arrows": bool(arrows),
        "labelHalo": bool(label_halo),
    }
    if resolved_slope is not None:
        entry["slope"] = resolved_slope
    if resolved_intercept is not None:
        entry["yIntercept"] = resolved_intercept
    if resolved_vx is not None:
        entry["verticalX"] = resolved_vx
    if resolved_label is not None:
        entry["label"] = resolved_label
    if highlight_id is not None:
        entry["highlightId"] = str(highlight_id)
    return entry


def make_cartesian_point(
    point_id: str,
    x: int | float | Decimal,
    y: int | float | Decimal,
    *,
    label: str | None = None,
    prefix: str = "",
    show_coords: bool = True,
    marker: CartesianMarkerStyle = "filled",
    color_role: CartesianColorRole = "primary",
    label_offset: tuple[int | float | Decimal, int | float | Decimal]
    | dict[str, Any]
    | CartesianOffset
    | None = None,
    text_anchor: CartesianTextAnchor | None = None,
    pin_label: bool = False,
    label_halo: bool = True,
    highlight_id: str | None = None,
    max_decimals: int = 2,
) -> dict[str, Any]:
    """Construct a schema-compliant Cartesian plotted point dictionary with SA ``(x ; y)`` label."""
    if label is not None:
        resolved_label: str | None = label
    elif show_coords:
        resolved_label = format_sa_coord(x, y, prefix=prefix, max_decimals=max_decimals)
    elif prefix.strip():
        resolved_label = prefix.strip()
    else:
        resolved_label = None

    entry: dict[str, Any] = {
        "id": str(point_id),
        "x": round_half_up_float(x, 4),
        "y": round_half_up_float(y, 4),
        "showCoords": bool(show_coords),
        "marker": marker,
        "colorRole": color_role,
        "labelHalo": bool(label_halo),
    }
    if resolved_label is not None:
        entry["label"] = resolved_label
    if label_offset is not None:
        if isinstance(label_offset, CartesianOffset):
            off_dx, off_dy = label_offset.dx, label_offset.dy
        elif isinstance(label_offset, dict):
            off_dx, off_dy = label_offset["dx"], label_offset["dy"]
        else:
            off_dx, off_dy = label_offset[0], label_offset[1]
        entry["labelOffset"] = {
            "dx": round_half_up_float(off_dx, 2),
            "dy": round_half_up_float(off_dy, 2),
        }
    if text_anchor is not None:
        entry["textAnchor"] = text_anchor
    if pin_label:
        entry["pinLabel"] = True
    if highlight_id is not None:
        entry["highlightId"] = str(highlight_id)
    return entry


def make_cartesian_polygon(
    polygon_id: str,
    vertices: Sequence[tuple[int | float | Decimal, int | float | Decimal]],
    *,
    style: CartesianLineStyle = "solid",
    color_role: CartesianColorRole = "primary",
    fill_opacity: float = 0.12,
    stroke_width: float | None = None,
    label: str | None = None,
    label_position: Point2D | None = None,
    label_halo: bool = True,
    highlight_id: str | None = None,
) -> dict[str, Any]:
    """Construct a schema-compliant Cartesian polygon dictionary (pre-image or transformed image)."""
    if len(vertices) < 3:
        raise ValueError(f"Polygon '{polygon_id}' requires at least 3 vertices.")
    entry: dict[str, Any] = {
        "id": str(polygon_id),
        "vertices": [
            {
                "x": round_half_up_float(vx, 4),
                "y": round_half_up_float(vy, 4),
            }
            for vx, vy in vertices
        ],
        "style": style,
        "colorRole": color_role,
        "fillOpacity": round_half_up_float(fill_opacity, 4),
        "labelHalo": bool(label_halo),
    }
    if stroke_width is not None:
        entry["strokeWidth"] = round_half_up_float(stroke_width, 2)
    if label is not None:
        entry["label"] = str(label)
    if label_position is not None:
        entry["labelPosition"] = {
            "x": round_half_up_float(label_position[0], 2),
            "y": round_half_up_float(label_position[1], 2),
        }
    if highlight_id is not None:
        entry["highlightId"] = str(highlight_id)
    return entry


def make_cartesian_vector(
    vector_id: str,
    from_point: tuple[int | float | Decimal, int | float | Decimal],
    to_point: tuple[int | float | Decimal, int | float | Decimal],
    *,
    style: CartesianLineStyle = "dashed",
    color_role: CartesianColorRole = "muted",
    arrow_end: bool = True,
    stroke_width: float | None = None,
    label: str | None = None,
    label_position: Point2D | None = None,
    label_halo: bool = True,
    highlight_id: str | None = None,
) -> dict[str, Any]:
    """Construct a schema-compliant unidirectional Cartesian vector or enlargement ray."""
    entry: dict[str, Any] = {
        "id": str(vector_id),
        "fromPoint": {
            "x": round_half_up_float(from_point[0], 4),
            "y": round_half_up_float(from_point[1], 4),
        },
        "toPoint": {
            "x": round_half_up_float(to_point[0], 4),
            "y": round_half_up_float(to_point[1], 4),
        },
        "style": style,
        "colorRole": color_role,
        "arrowEnd": bool(arrow_end),
        "labelHalo": bool(label_halo),
    }
    if stroke_width is not None:
        entry["strokeWidth"] = round_half_up_float(stroke_width, 2)
    if label is not None:
        entry["label"] = str(label)
    if label_position is not None:
        entry["labelPosition"] = {
            "x": round_half_up_float(label_position[0], 2),
            "y": round_half_up_float(label_position[1], 2),
        }
    if highlight_id is not None:
        entry["highlightId"] = str(highlight_id)
    return entry


def make_gradient_triangle(
    ann_id: str,
    from_point: tuple[int | float | Decimal, int | float | Decimal],
    to_point: tuple[int | float | Decimal, int | float | Decimal],
    *,
    corner: str = "horizontal_first",
    rise_label: str | None = None,
    run_label: str | None = None,
    show_right_angle: bool = True,
    label_halo: bool = True,
    color_role: CartesianColorRole = "accent",
    highlight_id: str | None = None,
    max_decimals: int = 2,
) -> dict[str, Any]:
    """Construct a right-angle gradient triangle annotation with SA CAPS ``Δy`` / ``Δx`` labels."""
    fx = Decimal(str(from_point[0]))
    fy = Decimal(str(from_point[1]))
    tx = Decimal(str(to_point[0]))
    ty = Decimal(str(to_point[1]))

    dx = tx - fx
    dy = ty - fy
    resolved_rise = (
        rise_label
        if rise_label is not None
        else f"Δy = {format_sa_number(dy, max_decimals=max_decimals)}"
    )
    resolved_run = (
        run_label
        if run_label is not None
        else f"Δx = {format_sa_number(dx, max_decimals=max_decimals)}"
    )

    entry: dict[str, Any] = {
        "type": "gradient_triangle",
        "id": str(ann_id),
        "fromPoint": {"x": round_half_up_float(fx, 4), "y": round_half_up_float(fy, 4)},
        "toPoint": {"x": round_half_up_float(tx, 4), "y": round_half_up_float(ty, 4)},
        "corner": corner,
        "riseLabel": resolved_rise,
        "runLabel": resolved_run,
        "showRightAngle": bool(show_right_angle),
        "labelHalo": bool(label_halo),
        "colorRole": color_role,
    }
    if highlight_id is not None:
        entry["highlightId"] = str(highlight_id)
    return entry


def make_callout(
    ann_id: str,
    text: str,
    *,
    position: Point2D,
    anchor_math: Point2D | None = None,
    leader_to: Point2D | None = None,
    label_halo: bool = True,
    color_role: CartesianColorRole = "muted",
    highlight_id: str | None = None,
) -> dict[str, Any]:
    """Construct a calm text callout annotation."""
    entry: dict[str, Any] = {
        "type": "callout",
        "id": str(ann_id),
        "text": str(text),
        "position": {
            "x": round_half_up_float(position[0], 2),
            "y": round_half_up_float(position[1], 2),
        },
        "labelHalo": bool(label_halo),
        "colorRole": color_role,
    }
    if anchor_math is not None:
        entry["anchorMath"] = {
            "x": round_half_up_float(anchor_math[0], 4),
            "y": round_half_up_float(anchor_math[1], 4),
        }
    if leader_to is not None:
        entry["leaderTo"] = {
            "x": round_half_up_float(leader_to[0], 2),
            "y": round_half_up_float(leader_to[1], 2),
        }
    if highlight_id is not None:
        entry["highlightId"] = str(highlight_id)
    return entry


def build_cartesian_spec(
    *,
    domain: dict[str, Any] | CartesianDomain,
    alt_text: str,
    lines: list[dict[str, Any]] | None = None,
    points: list[dict[str, Any]] | None = None,
    polygons: list[dict[str, Any]] | None = None,
    vectors: list[dict[str, Any]] | None = None,
    annotations: list[dict[str, Any]] | None = None,
    axes: dict[str, Any] | CartesianAxesSpec | None = None,
    view_box: dict[str, Any] | CartesianViewBox | None = None,
    plot_area: dict[str, Any] | CartesianPlotArea | None = None,
    caption: str | None = None,
    auto_layout: bool = True,
) -> dict[str, Any]:
    """Assemble, optionally auto-place, and Pydantic-validate a ``kind='cartesian'`` v1.0 spec."""
    raw: dict[str, Any] = {
        "version": CARTESIAN_SPEC_VERSION,
        "kind": CARTESIAN_SPEC_KIND,
        "viewBox": (
            view_box.model_dump(by_alias=True)
            if isinstance(view_box, CartesianViewBox)
            else dict(view_box)
            if view_box is not None
            else {
                "width": DEFAULT_CARTESIAN_VIEWBOX_WIDTH,
                "height": DEFAULT_CARTESIAN_VIEWBOX_HEIGHT,
            }
        ),
        "plotArea": (
            plot_area.model_dump(by_alias=True)
            if isinstance(plot_area, CartesianPlotArea)
            else dict(plot_area)
            if plot_area is not None
            else {
                "x": DEFAULT_PLOT_AREA_X,
                "y": DEFAULT_PLOT_AREA_Y,
                "width": DEFAULT_PLOT_AREA_WIDTH,
                "height": DEFAULT_PLOT_AREA_HEIGHT,
            }
        ),
        "domain": (
            domain.model_dump(by_alias=True)
            if isinstance(domain, CartesianDomain)
            else dict(domain)
        ),
        "axes": (
            axes.model_dump(by_alias=True, exclude_none=True)
            if isinstance(axes, CartesianAxesSpec)
            else dict(axes)
            if axes is not None
            else CartesianAxesSpec().model_dump(by_alias=True, exclude_none=True)
        ),
        "lines": list(lines) if lines is not None else [],
        "points": list(points) if points is not None else [],
        "polygons": list(polygons) if polygons is not None else [],
        "vectors": list(vectors) if vectors is not None else [],
        "annotations": list(annotations) if annotations is not None else [],
        "altText": str(alt_text),
    }
    if caption is not None:
        raw["caption"] = str(caption)

    if auto_layout:
        from generators.grade9._cartesian_layout import solve_cartesian_layout

        raw = solve_cartesian_layout(raw)

    model = CartesianDiagramSpec.model_validate(raw)
    return model.to_spec_dict()


def __getattr__(name: str) -> Any:
    if name in {"solve_cartesian_layout", "validate_cartesian_spec"}:
        from generators.grade9 import _cartesian_layout

        return getattr(_cartesian_layout, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
