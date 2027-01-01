"""Analytic mobile-calibrated AABB label-collision solver and validator for Cartesian diagrams.

Pairs with ``generators.grade9._cartesian`` to guarantee collision-free, bounds-safe,
SA CAPS compliant Grade 9 Linear Graphs ``diagram_spec`` v1.0 payloads on 360 px mobile
viewports.
"""

from __future__ import annotations

import copy
import math
from typing import Any

from app.generators.cartesian_spec import (
    CARTESIAN_SPEC_KIND,
    CARTESIAN_SPEC_VERSION,
    DEFAULT_PLOT_AREA_HEIGHT,
    DEFAULT_PLOT_AREA_WIDTH,
    DEFAULT_PLOT_AREA_X,
    DEFAULT_PLOT_AREA_Y,
    CartesianDiagramSpec,
    check_sa_cartesian_label_notation,
    format_sa_number,
    round_half_up_float,
)
from pydantic import ValidationError

from generators.grade9._cartesian import (
    Point2D,
    compute_axes_svg_coords,
    generate_axis_ticks,
    project_math_to_svg,
)

# Locked baseline font metrics calibrated to CartesianDiagram.tsx on 360 px mobile viewports.
CARTESIAN_LABEL_FONT_SIZE = 11.5
CARTESIAN_TICK_FONT_SIZE = 10.0
CARTESIAN_AXIS_NAME_FONT_SIZE = 12.0
CARTESIAN_WIDTH_SAFETY_MULTIPLIER = 1.15
CARTESIAN_LABEL_PADDING = 2.5
CARTESIAN_TICK_PADDING = 1.5
CARTESIAN_VIEWBOX_MARGIN = 6.0
CARTESIAN_POINT_DOT_RADIUS = 4.5
CARTESIAN_LEADER_THRESHOLD_PX = 28.0
CARTESIAN_LEADER_STOP_PX = 6.5

AABB = tuple[float, float, float, float]  # (x_min, y_min, x_max, y_max)

_VERY_NARROW_CHARS: frozenset[str] = frozenset(",.'`:;ilI|!")
_NARROW_CHARS: frozenset[str] = frozenset("1°()[]-– ")
_WIDE_CHARS: frozenset[str] = frozenset("WMm+=×÷%@Δ")

# 8-way primary octants followed by 8 intermediate angles for dense multi-point placements.
_OCTANT_ANGLES_DEG: tuple[float, ...] = (
    -45.0,   # NE
    -135.0,  # NW
    45.0,    # SE
    135.0,   # SW
    -90.0,   # N
    90.0,    # S
    0.0,     # E
    180.0,   # W
    -22.5,
    -67.5,
    -112.5,
    -157.5,
    22.5,
    67.5,
    112.5,
    157.5,
)

_POINT_RADII_PX: tuple[float, ...] = (15.0, 20.0, 25.0, 32.0, 40.0, 50.0, 62.0, 76.0)
_LINE_T_SAMPLES: tuple[float, ...] = (0.78, 0.22, 0.68, 0.32, 0.85, 0.15, 0.56, 0.44, 0.90, 0.10, 0.50)
_LINE_OFFSET_DISTS_PX: tuple[float, ...] = (13.0, 18.0, 24.0, 32.0, 42.0)


def _char_width_factor(ch: str) -> float:
    """Return conservative glyph width factor (multiple of font_size)."""
    if ch == " ":
        return 0.30
    if ch in _VERY_NARROW_CHARS:
        return 0.34
    if ch in _NARROW_CHARS:
        return 0.46
    if ch in _WIDE_CHARS:
        return 0.82
    if ch.isupper():
        return 0.66
    return 0.60


# ---------------------------------------------------------------------------
# 1. Conservative AABB & Segment Intersection Primitives
# ---------------------------------------------------------------------------


def estimate_cartesian_label_aabb(
    text: str,
    cx: float,
    cy: float,
    *,
    font_size: float = CARTESIAN_LABEL_FONT_SIZE,
    padding: float = CARTESIAN_LABEL_PADDING,
    text_anchor: str | None = None,
) -> AABB:
    """Return conservative ``(x_min, y_min, x_max, y_max)`` bounding box for a text label."""
    stripped = str(text)
    if not stripped:
        return (cx - padding, cy - padding, cx + padding, cy + padding)
    width_units = sum(_char_width_factor(ch) for ch in stripped)
    width_units = max(width_units, 0.60)
    text_w = width_units * float(font_size) * CARTESIAN_WIDTH_SAFETY_MULTIPLIER
    text_h = float(font_size) * CARTESIAN_WIDTH_SAFETY_MULTIPLIER
    half_w = text_w / 2.0 + float(padding)
    half_h = text_h / 2.0 + float(padding)
    if text_anchor == "start":
        return (float(cx) - float(padding), float(cy) - half_h, float(cx) + text_w + float(padding), float(cy) + half_h)
    if text_anchor == "end":
        return (float(cx) - text_w - float(padding), float(cy) - half_h, float(cx) + float(padding), float(cy) + half_h)
    return (float(cx) - half_w, float(cy) - half_h, float(cx) + half_w, float(cy) + half_h)


def aabb_intersects(box1: AABB, box2: AABB) -> bool:
    """Return ``True`` iff two axis-aligned bounding boxes overlap or touch."""
    return not (
        box1[2] < box2[0]
        or box2[2] < box1[0]
        or box1[3] < box2[1]
        or box2[3] < box1[1]
    )


def aabb_in_bounds(
    box: AABB,
    width: float,
    height: float,
    margin: float = CARTESIAN_VIEWBOX_MARGIN,
) -> bool:
    """Return ``True`` iff ``box`` lies completely inside ``[margin, width - margin] x [margin, height - margin]``."""
    return (
        box[0] >= margin
        and box[2] <= width - margin
        and box[1] >= margin
        and box[3] <= height - margin
    )


def segment_intersects_aabb(p1: Point2D, p2: Point2D, box: AABB) -> bool:
    """Exact Liang-Barsky slab intersection test between closed segment ``p1-p2`` and ``box``."""
    x1, y1 = float(p1[0]), float(p1[1])
    x2, y2 = float(p2[0]), float(p2[1])
    xmin, ymin, xmax, ymax = box

    dx = x2 - x1
    dy = y2 - y1
    t0 = 0.0
    t1 = 1.0

    for delta, start, low, high in (
        (dx, x1, xmin, xmax),
        (dy, y1, ymin, ymax),
    ):
        if abs(delta) < 1e-12:
            if start < low or start > high:
                return False
        else:
            inv = 1.0 / delta
            ta = (low - start) * inv
            tb = (high - start) * inv
            if ta > tb:
                ta, tb = tb, ta
            if ta > t0:
                t0 = ta
            if tb < t1:
                t1 = tb
            if t0 > t1:
                return False

    return t0 <= t1


def circle_intersects_aabb(cx: float, cy: float, radius: float, box: AABB) -> bool:
    """Return ``True`` iff the closed disc ``(cx, cy, radius)`` intersects ``box``."""
    closest_x = max(box[0], min(float(cx), box[2]))
    closest_y = max(box[1], min(float(cy), box[3]))
    dx = float(cx) - closest_x
    dy = float(cy) - closest_y
    return (dx * dx + dy * dy) <= float(radius) * float(radius)


def _extract_view_and_plot(spec: dict[str, Any]) -> tuple[float, float, dict[str, float]]:
    vb = spec.get("viewBox") or {}
    width = float(vb.get("width", 360))
    height = float(vb.get("height", 320))
    pa = spec.get("plotArea") or {
        "x": DEFAULT_PLOT_AREA_X,
        "y": DEFAULT_PLOT_AREA_Y,
        "width": DEFAULT_PLOT_AREA_WIDTH,
        "height": DEFAULT_PLOT_AREA_HEIGHT,
    }
    plot_dict = {
        "x": float(pa["x"]),
        "y": float(pa["y"]),
        "width": float(pa["width"]),
        "height": float(pa["height"]),
    }
    return width, height, plot_dict


# ---------------------------------------------------------------------------
# 2. Fixed Axis, Origin, and Tick Label Geometry
# ---------------------------------------------------------------------------


def compute_fixed_axis_label_boxes(
    spec: dict[str, Any],
) -> tuple[list[tuple[str, str, AABB]], list[tuple[str, str, AABB]]]:
    """Compute fixed axis/origin/tick label AABBs in SVG viewport coordinates.

    Returns ``(axis_and_origin_boxes, tick_boxes)`` where each item is ``(tag, text, aabb)``.
    """
    domain = spec["domain"]
    axes = spec.get("axes") or {}
    _, _, plot_area = _extract_view_and_plot(spec)
    px, py, pw = plot_area["x"], plot_area["y"], plot_area["width"]

    axis_x_svg, axis_y_svg = compute_axes_svg_coords(domain, plot_area)
    x_min, x_max = float(domain["xMin"]), float(domain["xMax"])
    y_min, y_max = float(domain["yMin"]), float(domain["yMax"])
    origin_inside = (x_min <= 0.0 <= x_max) and (y_min <= 0.0 <= y_max)

    axis_and_origin: list[tuple[str, str, AABB]] = []
    tick_boxes: list[tuple[str, str, AABB]] = []

    x_label = str(axes.get("xLabel", "x"))
    if x_label.strip():
        xl_box = estimate_cartesian_label_aabb(
            x_label,
            px + pw + 18.0,
            axis_y_svg,
            font_size=CARTESIAN_AXIS_NAME_FONT_SIZE,
            padding=1.5,
        )
        axis_and_origin.append(("axis:x", x_label, xl_box))

    y_label = str(axes.get("yLabel", "y"))
    if y_label.strip():
        yl_box = estimate_cartesian_label_aabb(
            y_label,
            axis_x_svg + 12.0,
            py - 12.0,
            font_size=CARTESIAN_AXIS_NAME_FONT_SIZE,
            padding=1.5,
        )
        axis_and_origin.append(("axis:y", y_label, yl_box))

    origin_label = str(axes.get("originLabel", "0"))
    if origin_inside and origin_label.strip():
        # Tuck origin "0" cleanly in bottom-left of intersection with compact padding.
        orig_box = estimate_cartesian_label_aabb(
            origin_label,
            axis_x_svg - 8.0,
            axis_y_svg + 9.5,
            font_size=9.5,
            padding=1.0,
        )
        axis_and_origin.append(("origin:0", origin_label, orig_box))

    show_ticks = bool(axes.get("showTickLabels", True))
    if show_ticks:
        x_step = axes.get("xTickStep") if axes.get("xTickStep") is not None else domain["xStep"]
        y_step = axes.get("yTickStep") if axes.get("yTickStep") is not None else domain["yStep"]

        for tick_val in generate_axis_ticks(domain["xMin"], domain["xMax"], x_step):
            if origin_inside and tick_val == 0:
                continue
            label_text = format_sa_number(tick_val, max_decimals=2)
            tx, _ = project_math_to_svg(float(tick_val), 0.0, domain, plot_area)
            box = estimate_cartesian_label_aabb(
                label_text,
                tx,
                axis_y_svg + 13.5,
                font_size=CARTESIAN_TICK_FONT_SIZE,
                padding=CARTESIAN_TICK_PADDING,
            )
            tick_boxes.append((f"xtick:{label_text}", label_text, box))

        for tick_val in generate_axis_ticks(domain["yMin"], domain["yMax"], y_step):
            if origin_inside and tick_val == 0:
                continue
            label_text = format_sa_number(tick_val, max_decimals=2)
            _, ty = project_math_to_svg(0.0, float(tick_val), domain, plot_area)
            probe_box = estimate_cartesian_label_aabb(
                label_text,
                0.0,
                ty,
                font_size=CARTESIAN_TICK_FONT_SIZE,
                padding=CARTESIAN_TICK_PADDING,
            )
            half_w = (probe_box[2] - probe_box[0]) / 2.0
            cx = axis_x_svg - 7.5 - half_w
            box = estimate_cartesian_label_aabb(
                label_text,
                cx,
                ty,
                font_size=CARTESIAN_TICK_FONT_SIZE,
                padding=CARTESIAN_TICK_PADDING,
            )
            tick_boxes.append((f"ytick:{label_text}", label_text, box))

    return axis_and_origin, tick_boxes


def _collect_drawn_segments_svg(
    spec: dict[str, Any],
) -> tuple[
    list[tuple[str, Point2D, Point2D]],
    list[tuple[str, Point2D, Point2D]],
    list[tuple[str, Point2D, Point2D, bool]],
]:
    """Return ``(plotted_line_segments, structural_axis_polygon_and_triangle_segments, vector_segments)`` in SVG coordinates."""
    domain = spec["domain"]
    _, _, plot_area = _extract_view_and_plot(spec)
    px, py, pw, ph = plot_area["x"], plot_area["y"], plot_area["width"], plot_area["height"]
    axis_x_svg, axis_y_svg = compute_axes_svg_coords(domain, plot_area)

    line_segs: list[tuple[str, Point2D, Point2D]] = []
    for line in spec.get("lines", []):
        pts = line.get("points") or []
        if len(pts) == 2:
            s1 = project_math_to_svg(float(pts[0]["x"]), float(pts[0]["y"]), domain, plot_area)
            s2 = project_math_to_svg(float(pts[1]["x"]), float(pts[1]["y"]), domain, plot_area)
            line_segs.append((str(line.get("id", "line")), s1, s2))

    structural: list[tuple[str, Point2D, Point2D]] = [
        ("x_axis", (px, axis_y_svg), (px + pw, axis_y_svg)),
        ("y_axis", (axis_x_svg, py), (axis_x_svg, py + ph)),
    ]

    for poly in spec.get("polygons", []):
        verts = poly.get("vertices") or []
        if len(verts) >= 3:
            poly_id = str(poly.get("id", "poly"))
            svg_verts = [
                project_math_to_svg(float(v["x"]), float(v["y"]), domain, plot_area)
                for v in verts
            ]
            for idx in range(len(svg_verts)):
                v1 = svg_verts[idx]
                v2 = svg_verts[(idx + 1) % len(svg_verts)]
                structural.append((f"poly:{poly_id}:edge{idx}", v1, v2))

    for ann in spec.get("annotations", []):
        if ann.get("type") == "gradient_triangle":
            fp = ann["fromPoint"]
            tp = ann["toPoint"]
            corner_mode = ann.get("corner", "horizontal_first")
            if corner_mode == "vertical_first":
                corner_math = (float(fp["x"]), float(tp["y"]))
            else:
                corner_math = (float(tp["x"]), float(fp["y"]))
            p_from = project_math_to_svg(float(fp["x"]), float(fp["y"]), domain, plot_area)
            p_corner = project_math_to_svg(corner_math[0], corner_math[1], domain, plot_area)
            p_to = project_math_to_svg(float(tp["x"]), float(tp["y"]), domain, plot_area)
            structural.append((f"tri:{ann.get('id', '')}:leg1", p_from, p_corner))
            structural.append((f"tri:{ann.get('id', '')}:leg2", p_corner, p_to))

    vector_segs: list[tuple[str, Point2D, Point2D, bool]] = []
    for vec in spec.get("vectors", []):
        fp = vec.get("fromPoint")
        tp = vec.get("toPoint")
        if isinstance(fp, dict) and isinstance(tp, dict):
            v1 = project_math_to_svg(float(fp["x"]), float(fp["y"]), domain, plot_area)
            v2 = project_math_to_svg(float(tp["x"]), float(tp["y"]), domain, plot_area)
            is_dashed = str(vec.get("style", "dashed")) == "dashed"
            vector_segs.append((str(vec.get("id", "vec")), v1, v2, is_dashed))

    return line_segs, structural, vector_segs


def _point_svg_positions(spec: dict[str, Any]) -> list[tuple[str, Point2D]]:
    domain = spec["domain"]
    _, _, plot_area = _extract_view_and_plot(spec)
    out: list[tuple[str, Point2D]] = []
    for pt in spec.get("points", []):
        svg_xy = project_math_to_svg(float(pt["x"]), float(pt["y"]), domain, plot_area)
        out.append((str(pt.get("id", "")), svg_xy))
    return out


# ---------------------------------------------------------------------------
# 3. Analytic Mobile-Calibrated Auto-Placement Solver
# ---------------------------------------------------------------------------


def _score_label_candidate(
    box: AABB,
    anchor: Point2D,
    *,
    width: float,
    height: float,
    plot_area: dict[str, float],
    occupied_boxes: list[AABB],
    point_dots: list[Point2D],
    line_segments: list[tuple[str, Point2D, Point2D]],
    structural_segments: list[tuple[str, Point2D, Point2D]],
    vector_segments: list[tuple[str, Point2D, Point2D, bool]] = (),
    allow_halo: bool,
) -> float | None:
    """Return a deterministic penalty score (lower is better), or ``None`` if invalid."""
    if not aabb_in_bounds(box, width, height, CARTESIAN_VIEWBOX_MARGIN):
        return None
    for occ in occupied_boxes:
        if aabb_intersects(box, occ):
            return None
    for dot_x, dot_y in point_dots:
        if circle_intersects_aabb(dot_x, dot_y, CARTESIAN_POINT_DOT_RADIUS + 1.5, box):
            return None

    line_hits = sum(1 for _, s1, s2 in line_segments if segment_intersects_aabb(s1, s2, box))
    if not allow_halo and line_hits > 0:
        return None

    struct_hits = sum(
        1 for _, s1, s2 in structural_segments if segment_intersects_aabb(s1, s2, box)
    )
    if not allow_halo and struct_hits > 0:
        return None

    # Soft avoidance for vector segments: light touch on dashed construction rays so dense
    # enlargement rays from the origin do not push vertex labels far from their anchors.
    vec_penalty = 0.0
    for _, v1, v2, is_dashed in vector_segments:
        if segment_intersects_aabb(v1, v2, box):
            vec_penalty += 12.0 if is_dashed else 45.0

    cx = (box[0] + box[2]) / 2.0
    cy = (box[1] + box[3]) / 2.0
    dist = math.hypot(cx - anchor[0], cy - anchor[1])

    # Small preference for staying inside plotArea (still allowed to use outer viewBox margin).
    px, py, pw, ph = plot_area["x"], plot_area["y"], plot_area["width"], plot_area["height"]
    outside_plot_penalty = 0.0
    if box[0] < px or box[2] > px + pw or box[1] < py or box[3] > py + ph:
        outside_plot_penalty = 18.0

    # Strongly prefer completely clear whitespace (zero crossings over lines, polygon edges, or axes).
    return dist + outside_plot_penalty + line_hits * 180.0 + struct_hits * 95.0 + vec_penalty


def _compute_clipped_leader_target(
    label_centre: Point2D,
    anchor: Point2D,
    *,
    stop_px: float = CARTESIAN_LEADER_STOP_PX,
) -> dict[str, float]:
    """Return a clipped SVG leader endpoint stopping ``stop_px`` short of ``anchor``."""
    dx = label_centre[0] - anchor[0]
    dy = label_centre[1] - anchor[1]
    dist = math.hypot(dx, dy)
    if dist <= stop_px + 1e-6:
        return {"x": round_half_up_float(anchor[0], 2), "y": round_half_up_float(anchor[1], 2)}
    ux = dx / dist
    uy = dy / dist
    return {
        "x": round_half_up_float(anchor[0] + ux * stop_px, 2),
        "y": round_half_up_float(anchor[1] + uy * stop_px, 2),
    }


def _place_around_anchor(
    text: str,
    anchor: Point2D,
    *,
    width: float,
    height: float,
    plot_area: dict[str, float],
    occupied_boxes: list[AABB],
    point_dots: list[Point2D],
    line_segments: list[tuple[str, Point2D, Point2D]],
    structural_segments: list[tuple[str, Point2D, Point2D]],
    vector_segments: list[tuple[str, Point2D, Point2D, bool]] = (),
    allow_halo: bool,
    radii: tuple[float, ...] = _POINT_RADII_PX,
    preferred_angles: tuple[float, ...] = _OCTANT_ANGLES_DEG,
) -> tuple[Point2D, AABB, bool] | None:
    """Search octants & escalating radii around ``anchor``; return ``(centre, box, needs_leader)``."""
    probe = estimate_cartesian_label_aabb(text, 0.0, 0.0)
    half_w = (probe[2] - probe[0]) / 2.0
    half_h = (probe[3] - probe[1]) / 2.0

    best: tuple[float, Point2D, AABB, float] | None = None
    for radius in radii:
        for angle_deg in preferred_angles:
            rad = math.radians(angle_deg)
            ux, uy = math.cos(rad), math.sin(rad)
            # Push label centre outward accounting for rectangular aspect ratio of wide "(x ; y)" labels.
            cx = anchor[0] + ux * (radius + half_w * 0.65)
            cy = anchor[1] + uy * (radius + half_h * 0.65)
            box = estimate_cartesian_label_aabb(text, cx, cy)
            score = _score_label_candidate(
                box,
                anchor,
                width=width,
                height=height,
                plot_area=plot_area,
                occupied_boxes=occupied_boxes,
                point_dots=point_dots,
                line_segments=line_segments,
                structural_segments=structural_segments,
                vector_segments=vector_segments,
                allow_halo=allow_halo,
            )
            if score is not None and (best is None or score < best[0]):
                best = (score, (cx, cy), box, radius)
        # Early exit once we find a clean, crossing-free placement at the nearest radius.
        if best is not None and best[0] < 90.0:
            break

    if best is None:
        # Grid fallback across open quadrants inside viewBox so dense plots still resolve deterministically.
        step_x = 18.0
        step_y = 16.0
        y_cur = CARTESIAN_VIEWBOX_MARGIN + half_h + 2.0
        while y_cur <= height - CARTESIAN_VIEWBOX_MARGIN - half_h - 2.0:
            x_cur = CARTESIAN_VIEWBOX_MARGIN + half_w + 2.0
            while x_cur <= width - CARTESIAN_VIEWBOX_MARGIN - half_w - 2.0:
                box = estimate_cartesian_label_aabb(text, x_cur, y_cur)
                score = _score_label_candidate(
                    box,
                    anchor,
                    width=width,
                    height=height,
                    plot_area=plot_area,
                    occupied_boxes=occupied_boxes,
                    point_dots=point_dots,
                    line_segments=line_segments,
                    structural_segments=structural_segments,
                    vector_segments=vector_segments,
                    allow_halo=allow_halo,
                )
                if score is not None and (best is None or score < best[0]):
                    dist = math.hypot(x_cur - anchor[0], y_cur - anchor[1])
                    best = (score, (x_cur, y_cur), box, dist)
                x_cur += step_x
            y_cur += step_y

    if best is None:
        return None
    _, centre, box, dist_metric = best
    actual_dist = math.hypot(centre[0] - anchor[0], centre[1] - anchor[1])
    needs_leader = (dist_metric > CARTESIAN_LEADER_THRESHOLD_PX) or (actual_dist > 44.0)
    return (centre, box, needs_leader)


def _place_leg_label(
    text: str,
    leg_start: Point2D,
    leg_end: Point2D,
    opposite_pt: Point2D,
    *,
    width: float,
    height: float,
    plot_area: dict[str, float],
    occupied_boxes: list[AABB],
    point_dots: list[Point2D],
    line_segments: list[tuple[str, Point2D, Point2D]],
    structural_segments: list[tuple[str, Point2D, Point2D]],
    allow_halo: bool,
) -> tuple[Point2D, AABB] | None:
    """Place a gradient-triangle ``riseLabel`` or ``runLabel`` outside the triangle leg."""
    dx = leg_end[0] - leg_start[0]
    dy = leg_end[1] - leg_start[1]
    length = math.hypot(dx, dy)
    if length < 1e-6:
        return None
    ux, uy = dx / length, dy / length
    mid = ((leg_start[0] + leg_end[0]) / 2.0, (leg_start[1] + leg_end[1]) / 2.0)

    # Normal pointing away from opposite vertex (outside the right triangle).
    n1 = (-uy, ux)
    n2 = (uy, -ux)
    to_opp = (opposite_pt[0] - mid[0], opposite_pt[1] - mid[1])
    out_n = n1 if (n1[0] * to_opp[0] + n1[1] * to_opp[1]) <= 0.0 else n2
    in_n = (-out_n[0], -out_n[1])

    probe = estimate_cartesian_label_aabb(text, 0.0, 0.0)
    half_w = (probe[2] - probe[0]) / 2.0
    half_h = (probe[3] - probe[1]) / 2.0

    best: tuple[float, Point2D, AABB] | None = None
    for side_idx, normal in enumerate((out_n, in_n)):
        side_penalty = 0.0 if side_idx == 0 else 45.0
        for t in (0.5, 0.4, 0.6, 0.3, 0.7, 0.2, 0.8):
            anchor = (leg_start[0] + dx * t, leg_start[1] + dy * t)
            for dist in (9.0, 14.0, 20.0, 28.0, 36.0):
                cx = anchor[0] + normal[0] * (dist + abs(normal[0]) * half_w)
                cy = anchor[1] + normal[1] * (dist + abs(normal[1]) * half_h)
                box = estimate_cartesian_label_aabb(text, cx, cy)
                score = _score_label_candidate(
                    box,
                    mid,
                    width=width,
                    height=height,
                    plot_area=plot_area,
                    occupied_boxes=occupied_boxes,
                    point_dots=point_dots,
                    line_segments=line_segments,
                    structural_segments=structural_segments,
                    allow_halo=allow_halo,
                )
                if score is not None:
                    total = score + side_penalty + abs(t - 0.5) * 20.0
                    if best is None or total < best[0]:
                        best = (total, (cx, cy), box)
        if best is not None and best[0] < 95.0:
            break

    if best is not None:
        return (best[1], best[2])

    fallback = _place_around_anchor(
        text,
        mid,
        width=width,
        height=height,
        plot_area=plot_area,
        occupied_boxes=occupied_boxes,
        point_dots=point_dots,
        line_segments=line_segments,
        structural_segments=structural_segments,
        allow_halo=allow_halo,
    )
    if fallback is None:
        return None
    return (fallback[0], fallback[1])


def solve_cartesian_layout(spec: dict[str, Any]) -> dict[str, Any]:
    """Deterministically place all point, line, and annotation labels to eliminate AABB overlaps.

    Preserves any explicit ``labelX``/``labelY`` or ``labelPosition`` only when they are already
    present and collision-free; otherwise resolves optimal placements automatically.
    """
    out = copy.deepcopy(spec)
    domain = out["domain"]
    width, height, plot_area = _extract_view_and_plot(out)

    axis_boxes, tick_boxes = compute_fixed_axis_label_boxes(out)
    occupied_boxes: list[AABB] = [box for _, _, box in axis_boxes] + [
        box for _, _, box in tick_boxes
    ]
    line_segments, structural_segments, vector_segments = _collect_drawn_segments_svg(out)
    point_dots: list[Point2D] = [xy for _, xy in _point_svg_positions(out)]

    # Pre-register pinned point labels so auto-placed labels never overwrite or collide with them.
    points_list: list[dict[str, Any]] = out.get("points", [])
    svg_by_idx = [
        project_math_to_svg(float(pt["x"]), float(pt["y"]), domain, plot_area)
        for pt in points_list
    ]
    for idx, pt in enumerate(points_list):
        if not bool(pt.get("pinLabel", False)):
            continue
        lbl = pt.get("label")
        if not isinstance(lbl, str) or not lbl.strip():
            continue
        sx, sy = svg_by_idx[idx]
        if pt.get("labelX") is not None and pt.get("labelY") is not None:
            lx, ly = float(pt["labelX"]), float(pt["labelY"])
        elif isinstance(pt.get("labelOffset"), dict):
            lx = sx + float(pt["labelOffset"]["dx"])
            ly = sy + float(pt["labelOffset"]["dy"])
        else:
            continue
        occupied_boxes.append(
            estimate_cartesian_label_aabb(lbl, lx, ly, text_anchor=pt.get("textAnchor"))
        )

    # Step A: Place gradient triangle rise/run labels first (tightly coupled to legs).
    for ann in out.get("annotations", []):
        if ann.get("type") != "gradient_triangle":
            continue
        fp = ann["fromPoint"]
        tp = ann["toPoint"]
        corner_mode = ann.get("corner", "horizontal_first")
        if corner_mode == "vertical_first":
            corner_math = (float(fp["x"]), float(tp["y"]))
            run_leg = (corner_math, (float(tp["x"]), float(tp["y"])))
            rise_leg = ((float(fp["x"]), float(fp["y"])), corner_math)
            run_opp = (float(fp["x"]), float(fp["y"]))
            rise_opp = (float(tp["x"]), float(tp["y"]))
        else:
            corner_math = (float(tp["x"]), float(fp["y"]))
            run_leg = ((float(fp["x"]), float(fp["y"])), corner_math)
            rise_leg = (corner_math, (float(tp["x"]), float(tp["y"])))
            run_opp = (float(tp["x"]), float(tp["y"]))
            rise_opp = (float(fp["x"]), float(fp["y"]))

        allow_halo = bool(ann.get("labelHalo", True))
        for key, pos_key, leg_math, opp_math in (
            ("riseLabel", "riseLabelPosition", rise_leg, rise_opp),
            ("runLabel", "runLabelPosition", run_leg, run_opp),
        ):
            lbl = ann.get(key)
            if not isinstance(lbl, str) or not lbl.strip():
                continue
            s1 = project_math_to_svg(leg_math[0][0], leg_math[0][1], domain, plot_area)
            s2 = project_math_to_svg(leg_math[1][0], leg_math[1][1], domain, plot_area)
            opp_svg = project_math_to_svg(opp_math[0], opp_math[1], domain, plot_area)
            placed = _place_leg_label(
                lbl,
                s1,
                s2,
                opp_svg,
                width=width,
                height=height,
                plot_area=plot_area,
                occupied_boxes=occupied_boxes,
                point_dots=point_dots,
                line_segments=line_segments,
                structural_segments=structural_segments,
                allow_halo=allow_halo,
            )
            if placed is not None:
                (cx, cy), box = placed
                ann[pos_key] = {
                    "x": round_half_up_float(cx, 2),
                    "y": round_half_up_float(cy, 2),
                }
                occupied_boxes.append(box)

    # Step B: Place unpinned plotted point labels (most crowded points first, deterministic tie-break by id).
    axis_x_svg, axis_y_svg = compute_axes_svg_coords(domain, plot_area)

    def _crowding_priority(idx: int) -> tuple[int, float, str]:
        sx, sy = svg_by_idx[idx]
        near_count = sum(
            1
            for j, (ox, oy) in enumerate(svg_by_idx)
            if j != idx and math.hypot(sx - ox, sy - oy) < 55.0
        )
        axis_dist = min(abs(sx - axis_x_svg), abs(sy - axis_y_svg))
        return (-near_count, axis_dist, str(points_list[idx].get("id", "")))

    ordered_point_indices = sorted(range(len(points_list)), key=_crowding_priority)
    for idx in ordered_point_indices:
        pt = points_list[idx]
        if bool(pt.get("pinLabel", False)) and (
            (pt.get("labelX") is not None and pt.get("labelY") is not None)
            or isinstance(pt.get("labelOffset"), dict)
        ):
            continue
        lbl = pt.get("label")
        if not isinstance(lbl, str) or not lbl.strip():
            continue
        sx, sy = svg_by_idx[idx]
        allow_halo = bool(pt.get("labelHalo", True))

        # Order octants outward from the origin/axes for visual clarity.
        placed = _place_around_anchor(
            lbl,
            (sx, sy),
            width=width,
            height=height,
            plot_area=plot_area,
            occupied_boxes=occupied_boxes,
            point_dots=point_dots,
            line_segments=line_segments,
            structural_segments=structural_segments,
            vector_segments=vector_segments,
            allow_halo=allow_halo,
        )
        if placed is not None:
            (cx, cy), box, needs_leader = placed
            rcx = round_half_up_float(cx, 2)
            rcy = round_half_up_float(cy, 2)
            pt["labelX"] = rcx
            pt["labelY"] = rcy
            pt["labelOffset"] = {
                "dx": round_half_up_float(rcx - sx, 2),
                "dy": round_half_up_float(rcy - sy, 2),
            }
            if needs_leader:
                pt["leaderTo"] = _compute_clipped_leader_target((rcx, rcy), (sx, sy))
            else:
                pt.pop("leaderTo", None)
            occupied_boxes.append(box)

    # Step C: Place line equation labels along unobstructed spans of each clipped line.
    for line in out.get("lines", []):
        lbl = line.get("label")
        if not isinstance(lbl, str) or not lbl.strip():
            continue
        pts = line.get("points") or []
        if len(pts) != 2:
            continue
        s1 = project_math_to_svg(float(pts[0]["x"]), float(pts[0]["y"]), domain, plot_area)
        s2 = project_math_to_svg(float(pts[1]["x"]), float(pts[1]["y"]), domain, plot_area)
        dx, dy = s2[0] - s1[0], s2[1] - s1[1]
        seg_len = math.hypot(dx, dy)
        if seg_len < 1e-6:
            continue
        ux, uy = dx / seg_len, dy / seg_len
        normals = ((-uy, ux), (uy, -ux))
        allow_halo = bool(line.get("labelHalo", True))
        probe = estimate_cartesian_label_aabb(lbl, 0.0, 0.0)
        half_w = (probe[2] - probe[0]) / 2.0
        half_h = (probe[3] - probe[1]) / 2.0

        best_line: tuple[float, Point2D, AABB, Point2D, float] | None = None
        for t in _LINE_T_SAMPLES:
            anchor = (s1[0] + dx * t, s1[1] + dy * t)
            for nx, ny in normals:
                for dist in _LINE_OFFSET_DISTS_PX:
                    cx = anchor[0] + nx * (dist + abs(nx) * half_w * 0.72)
                    cy = anchor[1] + ny * (dist + abs(ny) * half_h * 0.72)
                    box = estimate_cartesian_label_aabb(lbl, cx, cy)
                    score = _score_label_candidate(
                        box,
                        anchor,
                        width=width,
                        height=height,
                        plot_area=plot_area,
                        occupied_boxes=occupied_boxes,
                        point_dots=point_dots,
                        line_segments=line_segments,
                        structural_segments=structural_segments,
                        vector_segments=vector_segments,
                        allow_halo=allow_halo,
                    )
                    if score is not None:
                        # Prefer positions near ends (t ~ 0.78 or 0.22) away from busy central intersections.
                        t_bias = abs(abs(t - 0.5) - 0.28) * 18.0
                        total = score + t_bias
                        if best_line is None or total < best_line[0]:
                            best_line = (total, (cx, cy), box, anchor, dist)
            if best_line is not None and best_line[0] < 65.0:
                break

        if best_line is not None:
            _, (cx, cy), box, anchor, dist = best_line
            rcx = round_half_up_float(cx, 2)
            rcy = round_half_up_float(cy, 2)
            line["labelPosition"] = {"x": rcx, "y": rcy}
            if dist > CARTESIAN_LEADER_THRESHOLD_PX:
                line["leaderTo"] = _compute_clipped_leader_target(
                    (rcx, rcy), anchor, stop_px=3.0
                )
            else:
                line.pop("leaderTo", None)
            occupied_boxes.append(box)
        else:
            mid = ((s1[0] + s2[0]) / 2.0, (s1[1] + s2[1]) / 2.0)
            fallback = _place_around_anchor(
                lbl,
                mid,
                width=width,
                height=height,
                plot_area=plot_area,
                occupied_boxes=occupied_boxes,
                point_dots=point_dots,
                line_segments=line_segments,
                structural_segments=structural_segments,
                allow_halo=allow_halo,
            )
            if fallback is not None:
                (cx, cy), box, _ = fallback
                rcx = round_half_up_float(cx, 2)
                rcy = round_half_up_float(cy, 2)
                line["labelPosition"] = {"x": rcx, "y": rcy}
                line["leaderTo"] = _compute_clipped_leader_target(
                    (rcx, rcy), mid, stop_px=3.0
                )
                occupied_boxes.append(box)

    # Step C2: Place polygon & vector labels cleanly when present.
    for poly in out.get("polygons", []):
        lbl = poly.get("label")
        if not isinstance(lbl, str) or not lbl.strip():
            continue
        lpos = poly.get("labelPosition")
        if isinstance(lpos, dict):
            occupied_boxes.append(
                estimate_cartesian_label_aabb(lbl, float(lpos["x"]), float(lpos["y"]))
            )
            continue
        verts = poly.get("vertices") or []
        if len(verts) < 3:
            continue
        svg_vs = [
            project_math_to_svg(float(v["x"]), float(v["y"]), domain, plot_area)
            for v in verts
        ]
        cent = (
            sum(v[0] for v in svg_vs) / len(svg_vs),
            sum(v[1] for v in svg_vs) / len(svg_vs),
        )
        allow_halo = bool(poly.get("labelHalo", True))
        cent_box = estimate_cartesian_label_aabb(lbl, cent[0], cent[1])
        cent_score = _score_label_candidate(
            cent_box,
            cent,
            width=width,
            height=height,
            plot_area=plot_area,
            occupied_boxes=occupied_boxes,
            point_dots=point_dots,
            line_segments=line_segments,
            structural_segments=structural_segments,
            vector_segments=vector_segments,
            allow_halo=allow_halo,
        )
        if cent_score is not None and cent_score < 60.0:
            poly["labelPosition"] = {
                "x": round_half_up_float(cent[0], 2),
                "y": round_half_up_float(cent[1], 2),
            }
            occupied_boxes.append(cent_box)
        else:
            placed = _place_around_anchor(
                lbl,
                cent,
                width=width,
                height=height,
                plot_area=plot_area,
                occupied_boxes=occupied_boxes,
                point_dots=point_dots,
                line_segments=line_segments,
                structural_segments=structural_segments,
                vector_segments=vector_segments,
                allow_halo=allow_halo,
            )
            if placed is not None:
                (cx, cy), box, _ = placed
                poly["labelPosition"] = {
                    "x": round_half_up_float(cx, 2),
                    "y": round_half_up_float(cy, 2),
                }
                occupied_boxes.append(box)

    for vec in out.get("vectors", []):
        lbl = vec.get("label")
        if not isinstance(lbl, str) or not lbl.strip():
            continue
        lpos = vec.get("labelPosition")
        if isinstance(lpos, dict):
            occupied_boxes.append(
                estimate_cartesian_label_aabb(lbl, float(lpos["x"]), float(lpos["y"]))
            )
            continue
        fp = vec.get("fromPoint")
        tp = vec.get("toPoint")
        if not (isinstance(fp, dict) and isinstance(tp, dict)):
            continue
        v1 = project_math_to_svg(float(fp["x"]), float(fp["y"]), domain, plot_area)
        v2 = project_math_to_svg(float(tp["x"]), float(tp["y"]), domain, plot_area)
        mid = ((v1[0] + v2[0]) / 2.0, (v1[1] + v2[1]) / 2.0)
        allow_halo = bool(vec.get("labelHalo", True))
        placed = _place_around_anchor(
            lbl,
            mid,
            width=width,
            height=height,
            plot_area=plot_area,
            occupied_boxes=occupied_boxes,
            point_dots=point_dots,
            line_segments=line_segments,
            structural_segments=structural_segments,
            vector_segments=vector_segments,
            allow_halo=allow_halo,
        )
        if placed is not None:
            (cx, cy), box, _ = placed
            vec["labelPosition"] = {
                "x": round_half_up_float(cx, 2),
                "y": round_half_up_float(cy, 2),
            }
            occupied_boxes.append(box)

    # Step D: Register or re-place callout annotations if they collide.
    for ann in out.get("annotations", []):
        if ann.get("type") != "callout":
            continue
        text = ann.get("text", "")
        pos = ann.get("position") or {}
        if not text.strip():
            continue
        allow_halo = bool(ann.get("labelHalo", True))
        cur_x = float(pos.get("x", width / 2.0))
        cur_y = float(pos.get("y", height / 2.0))
        cur_box = estimate_cartesian_label_aabb(text, cur_x, cur_y)
        cur_score = _score_label_candidate(
            cur_box,
            (cur_x, cur_y),
            width=width,
            height=height,
            plot_area=plot_area,
            occupied_boxes=occupied_boxes,
            point_dots=point_dots,
            line_segments=line_segments,
            structural_segments=structural_segments,
            allow_halo=allow_halo,
        )
        if cur_score is not None:
            occupied_boxes.append(cur_box)
        else:
            anchor_math = ann.get("anchorMath")
            anchor_svg = (
                project_math_to_svg(float(anchor_math["x"]), float(anchor_math["y"]), domain, plot_area)
                if isinstance(anchor_math, dict)
                else (cur_x, cur_y)
            )
            placed = _place_around_anchor(
                text,
                anchor_svg,
                width=width,
                height=height,
                plot_area=plot_area,
                occupied_boxes=occupied_boxes,
                point_dots=point_dots,
                line_segments=line_segments,
                structural_segments=structural_segments,
                allow_halo=allow_halo,
            )
            if placed is not None:
                (cx, cy), box, needs_leader = placed
                ann["position"] = {
                    "x": round_half_up_float(cx, 2),
                    "y": round_half_up_float(cy, 2),
                }
                if needs_leader and isinstance(anchor_math, dict):
                    ann["leaderTo"] = _compute_clipped_leader_target((cx, cy), anchor_svg)
                occupied_boxes.append(box)

    return out


# ---------------------------------------------------------------------------
# 4. Strict Analytic Cartesian Validator
# ---------------------------------------------------------------------------


def validate_cartesian_spec(
    spec: dict[str, Any] | CartesianDiagramSpec,
    *,
    margin: float = CARTESIAN_VIEWBOX_MARGIN,
) -> list[str]:
    """Validate a ``kind='cartesian'`` v1.0 diagram spec and return a list of errors.

    An empty list ``[]`` confirms the diagram satisfies every schema, SA CAPS notation,
    clipping, bounds, and AABB collision invariant on 360 px mobile screens.
    """
    errors: list[str] = []

    if isinstance(spec, CartesianDiagramSpec):
        raw = spec.to_spec_dict()
    elif isinstance(spec, dict):
        raw = spec
    else:
        return ["Cartesian diagram_spec must be a dict or CartesianDiagramSpec instance."]

    if raw.get("version") != CARTESIAN_SPEC_VERSION:
        errors.append(
            f"Unsupported version {raw.get('version')!r}; expected {CARTESIAN_SPEC_VERSION!r}."
        )
    if raw.get("kind") != CARTESIAN_SPEC_KIND:
        errors.append(
            f"Unsupported kind {raw.get('kind')!r}; expected {CARTESIAN_SPEC_KIND!r}."
        )

    # 1. Strict Pydantic structural, domain, and SA notation validation.
    try:
        validated = CartesianDiagramSpec.model_validate(raw)
    except ValidationError as exc:
        for err in exc.errors():
            loc = ".".join(str(part) for part in err.get("loc", ()))
            msg = err.get("msg", "validation error")
            errors.append(f"{loc}: {msg}" if loc else msg)
        return errors

    data = validated.to_spec_dict()
    domain = data["domain"]
    axes = data["axes"]
    width, height, plot_area = _extract_view_and_plot(data)
    x_min, x_max = float(domain["xMin"]), float(domain["xMax"])
    y_min, y_max = float(domain["yMin"]), float(domain["yMax"])
    eps = 1e-5

    # Collect all label AABBs for global bounds and pairwise overlap checks.
    all_label_boxes: list[tuple[str, AABB]] = []
    axis_boxes, tick_boxes = compute_fixed_axis_label_boxes(data)
    for tag, text, box in axis_boxes + tick_boxes:
        for viol in check_sa_cartesian_label_notation(text):
            errors.append(f"{tag}: {viol}")
        if not aabb_in_bounds(box, width, height, margin):
            errors.append(
                f"Label out of viewBox bounds: {tag} ({text!r}) box={tuple(round_half_up_float(v, 1) for v in box)} "
                f"outside [0..{width}, 0..{height}] with margin {margin}."
            )
        all_label_boxes.append((tag, box))

    # 2. Validate lines: clipping to plotting box, analytic consistency, and line labels.
    line_segments_svg: list[tuple[str, Point2D, Point2D]] = []
    for line in data.get("lines", []):
        lid = str(line["id"])
        pts = line["points"]
        p1x, p1y = float(pts[0]["x"]), float(pts[0]["y"])
        p2x, p2y = float(pts[1]["x"]), float(pts[1]["y"])

        for ep_idx, (ex, ey) in enumerate(((p1x, p1y), (p2x, p2y))):
            if ex < x_min - eps or ex > x_max + eps or ey < y_min - eps or ey > y_max + eps:
                errors.append(
                    f"Unclipped line endpoint on line '{lid}' endpoint[{ep_idx}] "
                    f"({ex}, {ey}) lies outside plotting domain "
                    f"[{x_min}, {x_max}] x [{y_min}, {y_max}]."
                )

        if line.get("verticalX") is not None:
            vx = float(line["verticalX"])
            if abs(p1x - vx) > 1e-3 or abs(p2x - vx) > 1e-3:
                errors.append(
                    f"Line '{lid}' clipped endpoints do not lie on verticalX={vx}."
                )
        elif line.get("slope") is not None and line.get("yIntercept") is not None:
            m = float(line["slope"])
            c = float(line["yIntercept"])
            for ex, ey in ((p1x, p1y), (p2x, p2y)):
                if abs(ey - (m * ex + c)) > 2e-2:
                    errors.append(
                        f"Line '{lid}' clipped endpoint ({ex}, {ey}) does not satisfy y = {m}x + {c}."
                    )

        s1 = project_math_to_svg(p1x, p1y, domain, plot_area)
        s2 = project_math_to_svg(p2x, p2y, domain, plot_area)
        line_segments_svg.append((lid, s1, s2))

        lbl = line.get("label")
        if isinstance(lbl, str) and lbl.strip():
            for viol in check_sa_cartesian_label_notation(lbl):
                errors.append(f"line:{lid}: {viol}")
            lpos = line.get("labelPosition")
            if not isinstance(lpos, dict):
                errors.append(
                    f"Line '{lid}' has label {lbl!r} but is missing resolved 'labelPosition'."
                )
            else:
                lx, ly = float(lpos["x"]), float(lpos["y"])
                lbox = estimate_cartesian_label_aabb(lbl, lx, ly)
                tag = f"line:{lid}:{lbl!r}"
                if not aabb_in_bounds(lbox, width, height, margin):
                    errors.append(
                        f"Label out of viewBox bounds: {tag} at ({lx}, {ly}) exceeds viewBox "
                        f"({width}x{height}) margin {margin}."
                    )
                all_label_boxes.append((tag, lbox))
                if not bool(line.get("labelHalo", True)):
                    for seg_id, seg_a, seg_b in line_segments_svg:
                        if segment_intersects_aabb(seg_a, seg_b, lbox):
                            errors.append(
                                f"Line label {tag} without labelHalo intersects line '{seg_id}'."
                            )

            leader = line.get("leaderTo")
            if isinstance(leader, dict):
                ldx, ldy = float(leader["x"]), float(leader["y"])
                if not (margin <= ldx <= width - margin and margin <= ldy <= height - margin):
                    errors.append(f"Line '{lid}' leaderTo ({ldx}, {ldy}) is out of viewBox bounds.")

    # 3. Validate plotted points: domain membership, SA coordinate notation, label AABB & dots.
    point_dots_svg: list[tuple[str, Point2D]] = []
    point_label_records: list[tuple[str, AABB, bool]] = []
    for pt in data.get("points", []):
        pid = str(pt["id"])
        mx, my = float(pt["x"]), float(pt["y"])
        if mx < x_min - eps or mx > x_max + eps or my < y_min - eps or my > y_max + eps:
            errors.append(
                f"Plotted point '{pid}' ({mx}, {my}) lies outside plotting domain "
                f"[{x_min}, {x_max}] x [{y_min}, {y_max}]."
            )
        sx, sy = project_math_to_svg(mx, my, domain, plot_area)
        point_dots_svg.append((pid, (sx, sy)))

        lbl = pt.get("label")
        if isinstance(lbl, str) and lbl.strip():
            show_coords = bool(pt.get("showCoords", True))
            for viol in check_sa_cartesian_label_notation(
                lbl, is_coordinate_label=show_coords or "(" in lbl
            ):
                errors.append(f"point:{pid}: {viol}")
            if show_coords and "(" in lbl and ";" not in lbl:
                errors.append(
                    f"Point '{pid}' label {lbl!r} has showCoords=True but is missing SA semicolon '(x ; y)'."
                )

            if pt.get("labelX") is not None and pt.get("labelY") is not None:
                lx, ly = float(pt["labelX"]), float(pt["labelY"])
            elif isinstance(pt.get("labelOffset"), dict):
                lx = sx + float(pt["labelOffset"]["dx"])
                ly = sy + float(pt["labelOffset"]["dy"])
            else:
                errors.append(
                    f"Point '{pid}' has label {lbl!r} but is missing labelX/labelY or labelOffset."
                )
                continue

            pbox = estimate_cartesian_label_aabb(
                lbl, lx, ly, text_anchor=pt.get("textAnchor")
            )
            tag = f"point:{pid}:{lbl!r}"
            if not aabb_in_bounds(pbox, width, height, margin):
                errors.append(
                    f"Label out of viewBox bounds: {tag} at ({lx}, {ly}) exceeds viewBox "
                    f"({width}x{height}) margin {margin}."
                )
            all_label_boxes.append((tag, pbox))
            point_label_records.append((tag, pbox, bool(pt.get("labelHalo", True))))

            leader = pt.get("leaderTo")
            if isinstance(leader, dict):
                ldx, ldy = float(leader["x"]), float(leader["y"])
                if not (margin <= ldx <= width - margin and margin <= ldy <= height - margin):
                    errors.append(f"Point '{pid}' leaderTo ({ldx}, {ldy}) is out of viewBox bounds.")

    # 3b. Validate polygons: vertex domain membership, SA label notation, and label bounds.
    for poly in data.get("polygons", []):
        poly_id = str(poly["id"])
        for v_idx, v in enumerate(poly.get("vertices", [])):
            vx, vy = float(v["x"]), float(v["y"])
            if vx < x_min - eps or vx > x_max + eps or vy < y_min - eps or vy > y_max + eps:
                errors.append(
                    f"Polygon '{poly_id}' vertex[{v_idx}] ({vx}, {vy}) lies outside plotting domain "
                    f"[{x_min}, {x_max}] x [{y_min}, {y_max}]."
                )
        lbl = poly.get("label")
        if isinstance(lbl, str) and lbl.strip():
            for viol in check_sa_cartesian_label_notation(lbl):
                errors.append(f"polygon:{poly_id}: {viol}")
            lpos = poly.get("labelPosition")
            if isinstance(lpos, dict):
                lx, ly = float(lpos["x"]), float(lpos["y"])
                lbox = estimate_cartesian_label_aabb(lbl, lx, ly)
                tag = f"polygon:{poly_id}:{lbl!r}"
                if not aabb_in_bounds(lbox, width, height, margin):
                    errors.append(
                        f"Label out of viewBox bounds: {tag} at ({lx}, {ly}) exceeds viewBox "
                        f"({width}x{height}) margin {margin}."
                    )
                all_label_boxes.append((tag, lbox))

    # 3c. Validate vectors: endpoint domain membership, SA label notation, and label bounds.
    for vec in data.get("vectors", []):
        vid = str(vec["id"])
        for end_name in ("fromPoint", "toPoint"):
            ep = vec[end_name]
            ex, ey = float(ep["x"]), float(ep["y"])
            if ex < x_min - eps or ex > x_max + eps or ey < y_min - eps or ey > y_max + eps:
                errors.append(
                    f"Vector '{vid}' {end_name} ({ex}, {ey}) lies outside plotting domain "
                    f"[{x_min}, {x_max}] x [{y_min}, {y_max}]."
                )
        lbl = vec.get("label")
        if isinstance(lbl, str) and lbl.strip():
            for viol in check_sa_cartesian_label_notation(lbl):
                errors.append(f"vector:{vid}: {viol}")
            lpos = vec.get("labelPosition")
            if isinstance(lpos, dict):
                lx, ly = float(lpos["x"]), float(lpos["y"])
                lbox = estimate_cartesian_label_aabb(lbl, lx, ly)
                tag = f"vector:{vid}:{lbl!r}"
                if not aabb_in_bounds(lbox, width, height, margin):
                    errors.append(
                        f"Label out of viewBox bounds: {tag} at ({lx}, {ly}) exceeds viewBox "
                        f"({width}x{height}) margin {margin}."
                    )
                all_label_boxes.append((tag, lbox))

    # 4. Validate annotations (gradient triangles and callouts).
    for ann in data.get("annotations", []):
        aid = str(ann["id"])
        if ann["type"] == "gradient_triangle":
            for end_name in ("fromPoint", "toPoint"):
                ep = ann[end_name]
                ex, ey = float(ep["x"]), float(ep["y"])
                if ex < x_min - eps or ex > x_max + eps or ey < y_min - eps or ey > y_max + eps:
                    errors.append(
                        f"Gradient triangle '{aid}' {end_name} ({ex}, {ey}) lies outside plotting domain."
                    )
            for lbl_key, pos_key in (
                ("riseLabel", "riseLabelPosition"),
                ("runLabel", "runLabelPosition"),
            ):
                lbl = ann.get(lbl_key)
                if isinstance(lbl, str) and lbl.strip():
                    for viol in check_sa_cartesian_label_notation(lbl):
                        errors.append(f"annotation:{aid}:{lbl_key}: {viol}")
                    pos = ann.get(pos_key)
                    if not isinstance(pos, dict):
                        errors.append(
                            f"Gradient triangle '{aid}' has {lbl_key} {lbl!r} without {pos_key}."
                        )
                    else:
                        ax, ay = float(pos["x"]), float(pos["y"])
                        abox = estimate_cartesian_label_aabb(lbl, ax, ay)
                        tag = f"annotation:{aid}:{lbl_key}:{lbl!r}"
                        if not aabb_in_bounds(abox, width, height, margin):
                            errors.append(
                                f"Label out of viewBox bounds: {tag} at ({ax}, {ay}) exceeds viewBox."
                            )
                        all_label_boxes.append((tag, abox))
        elif ann["type"] == "callout":
            text = str(ann["text"])
            for viol in check_sa_cartesian_label_notation(text):
                errors.append(f"callout:{aid}: {viol}")
            pos = ann["position"]
            cx, cy = float(pos["x"]), float(pos["y"])
            cbox = estimate_cartesian_label_aabb(text, cx, cy)
            tag = f"callout:{aid}:{text!r}"
            if not aabb_in_bounds(cbox, width, height, margin):
                errors.append(
                    f"Label out of viewBox bounds: {tag} at ({cx}, {cy}) exceeds viewBox."
                )
            all_label_boxes.append((tag, cbox))

    # 5. Global pairwise AABB overlap check across ALL rendered labels (points, lines, ticks, origin, annotations).
    for i in range(len(all_label_boxes)):
        tag_a, box_a = all_label_boxes[i]
        for j in range(i + 1, len(all_label_boxes)):
            tag_b, box_b = all_label_boxes[j]
            if aabb_intersects(box_a, box_b):
                errors.append(f"AABB label overlap between {tag_a} and {tag_b}.")

    # 6. Check plotted point dots vs non-tick labels (labels must never cover plotted markers).
    for tag, box in all_label_boxes:
        if tag.startswith(("xtick:", "ytick:", "origin:", "axis:")):
            continue
        for pid, (dx, dy) in point_dots_svg:
            if circle_intersects_aabb(dx, dy, CARTESIAN_POINT_DOT_RADIUS, box):
                errors.append(f"Label {tag} overlaps plotted point marker '{pid}'.")

    # 7. Check point labels without halo against plotted lines.
    for tag, box, has_halo in point_label_records:
        if has_halo:
            continue
        for lid, s1, s2 in line_segments_svg:
            if segment_intersects_aabb(s1, s2, box):
                errors.append(f"Point label {tag} without labelHalo intersects line '{lid}'.")

    # 8. Check tick labels colliding with plotted lines or plotted points when tickLabelHalo is False.
    if not bool(axes.get("tickLabelHalo", True)):
        for tag, _, tbox in tick_boxes:
            for lid, s1, s2 in line_segments_svg:
                if segment_intersects_aabb(s1, s2, tbox):
                    errors.append(
                        f"Tick label {tag} collides with plotted line '{lid}' without tickLabelHalo."
                    )
            for pid, (dx, dy) in point_dots_svg:
                if circle_intersects_aabb(dx, dy, CARTESIAN_POINT_DOT_RADIUS, tbox):
                    errors.append(
                        f"Tick label {tag} collides with plotted point '{pid}' without tickLabelHalo."
                    )

    return errors
