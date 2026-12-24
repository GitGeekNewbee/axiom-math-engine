"""Conservative mobile-calibrated AABB layout solver, leader-line placement, validator, and fingerprinting.

Pairs with ``generators.grade9._geometry`` to guarantee collision-free, bounds-safe,
SA CAPS compliant Euclidean geometry diagrams across arbitrary seeds and full 360°
orientations on 360 px mobile screens.
"""

from __future__ import annotations

import copy
import math
import re
from collections.abc import Callable, Mapping
from typing import Any

from generators.grade9._geometry import (
    DEFAULT_BOUNDS_MARGIN,
    DIAGRAM_SPEC_KIND,
    DIAGRAM_SPEC_VERSION,
    MAX_ARC_ANGLE_DEG,
    MIN_ARC_ANGLE_DEG,
    MIN_SEGMENT_LENGTH,
    REQUIRED_TOP_LEVEL_KEYS,
    RIGHT_ANGLE_MAX_DEG,
    RIGHT_ANGLE_MIN_DEG,
    VALID_ANGLE_KINDS,
    VALID_ANGLE_MARKERS,
    VALID_ARC_COUNTS,
    VALID_PARALLEL_MARKS,
    VALID_SEGMENT_ARROWS,
    VALID_SEGMENT_STYLES,
    VALID_TICK_MARKS,
    Point2D,
    _clean_coord,
    bisector_unit_vector,
    compute_angle_degrees,
    deg_to_rad,
    rad_to_deg,
    vec_cross,
    vec_dot,
    vec_len,
    vec_sub,
    vec_unit,
)

# Locked baseline font metrics calibrated to GeometryDiagram.tsx on 360 px mobile screens.
LABEL_FONT_SIZE = 14.0
SUBLABEL_FONT_SIZE = 11.5
LABEL_WIDTH_SAFETY_MULTIPLIER = 1.15
DEFAULT_LABEL_PADDING = 4.0
SUBLABEL_PADDING = 2.5
SUBLABEL_RAY_CLEARANCE_PX = 3.5
DOT_DEFAULT_RADIUS = 5.5
DOT_BOUNDS_MARGIN = 10.0
CAPTION_BOUNDS_MARGIN = 10.0
NARROW_ANGLE_LEADER_THRESHOLD_DEG = 42.0
NARROW_SUBLABEL_COMBINED_THRESHOLD_DEG = 55.0
MARK_T_VALID_MIN = 0.15
MARK_T_VALID_MAX = 0.85
MAX_INTERIOR_ANGLE_LABEL_EDGE_RATIO = 0.36
MAX_INTERIOR_CALLOUT_EDGE_RATIO = 0.42

AABB = tuple[float, float, float, float]  # (x_min, y_min, x_max, y_max)

_VERY_NARROW_CHARS: frozenset[str] = frozenset(",.'`:;ilI|!")
_NARROW_CHARS: frozenset[str] = frozenset("1°()[]-– ")
_WIDE_CHARS: frozenset[str] = frozenset("WMm+=×÷%@")


def _char_width_factor(ch: str) -> float:
    """Return conservative width factor (multiple of font_size) for a glyph."""
    if ch == " ":
        return 0.32
    if ch in _VERY_NARROW_CHARS:
        return 0.36
    if ch == "°":
        return 0.42
    if ch in _NARROW_CHARS:
        return 0.48
    if ch in _WIDE_CHARS:
        return 0.84
    if ch.isupper():
        return 0.68
    return 0.62


# ---------------------------------------------------------------------------
# 1. Conservative AABB Estimator & Exact Intersection Primitives
# ---------------------------------------------------------------------------


def estimate_label_aabb(
    text: str,
    cx: float,
    cy: float,
    *,
    font_size: float = LABEL_FONT_SIZE,
    padding: float = DEFAULT_LABEL_PADDING,
) -> AABB:
    """Return conservative ``(x_min, y_min, x_max, y_max)`` bounding box for a centred text label."""
    stripped = str(text)
    if not stripped:
        return (cx - padding, cy - padding, cx + padding, cy + padding)
    width_units = sum(_char_width_factor(ch) for ch in stripped)
    width_units = max(width_units, 0.65)
    text_w = width_units * float(font_size) * LABEL_WIDTH_SAFETY_MULTIPLIER
    text_h = float(font_size) * LABEL_WIDTH_SAFETY_MULTIPLIER
    half_w = text_w / 2.0 + float(padding)
    half_h = text_h / 2.0 + float(padding)
    return (float(cx) - half_w, float(cy) - half_h, float(cx) + half_w, float(cy) + half_h)


def aabb_intersects(box1: AABB, box2: AABB) -> bool:
    """Return ``True`` iff two axis-aligned bounding boxes overlap or touch."""
    return not (
        box1[2] < box2[0]
        or box2[2] < box1[0]
        or box1[3] < box2[1]
        or box2[3] < box1[1]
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


def point_to_segment_distance(pt: Point2D, p1: Point2D, p2: Point2D) -> float:
    """Return minimum Euclidean distance from ``pt`` to closed segment ``p1-p2``."""
    seg = vec_sub(p2, p1)
    seg_sq = vec_dot(seg, seg)
    if seg_sq < 1e-12:
        return vec_len(vec_sub(pt, p1))
    t = vec_dot(vec_sub(pt, p1), seg) / seg_sq
    t = max(0.0, min(1.0, t))
    proj = (float(p1[0]) + t * seg[0], float(p1[1]) + t * seg[1])
    return vec_len(vec_sub(pt, proj))


def _segments_properly_intersect(a1: Point2D, a2: Point2D, b1: Point2D, b2: Point2D) -> bool:
    """Return True if open segments ``a1-a2`` and ``b1-b2`` cross strictly in their interiors."""
    def _orient(p: Point2D, q: Point2D, r: Point2D) -> float:
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])

    o1 = _orient(a1, a2, b1)
    o2 = _orient(a1, a2, b2)
    o3 = _orient(b1, b2, a1)
    o4 = _orient(b1, b2, a2)
    return (o1 * o2 < -1e-6) and (o3 * o4 < -1e-6)


def _segments_intersect_or_graze(
    a1: Point2D,
    a2: Point2D,
    b1: Point2D,
    b2: Point2D,
    tol: float = 1.0,
) -> bool:
    """Return True if closed segments ``a1-a2`` and ``b1-b2`` cross or touch within ``tol`` px."""
    if _segments_properly_intersect(a1, a2, b1, b2):
        return True
    return (
        point_to_segment_distance(b1, a1, a2) < tol
        or point_to_segment_distance(b2, a1, a2) < tol
        or point_to_segment_distance(a1, b1, b2) < tol
        or point_to_segment_distance(a2, b1, b2) < tol
    )


def get_drawn_segment_endpoints(
    points: dict[str, dict[str, Any]],
    seg_spec: dict[str, Any],
) -> tuple[Point2D, Point2D]:
    """Return ``(start_xy, end_xy)`` of a segment including ``extendStart`` and ``extendEnd``."""
    p_from = points[seg_spec["from"]]
    p_to = points[seg_spec["to"]]
    x1, y1 = float(p_from["x"]), float(p_from["y"])
    x2, y2 = float(p_to["x"]), float(p_to["y"])
    length = math.hypot(x2 - x1, y2 - y1)
    if length < 1e-9:
        return ((x1, y1), (x2, y2))
    ux, uy = (x2 - x1) / length, (y2 - y1) / length
    ext_start = float(seg_spec.get("extendStart", 0.0) or 0.0)
    ext_end = float(seg_spec.get("extendEnd", 0.0) or 0.0)
    return (
        (x1 - ux * ext_start, y1 - uy * ext_start),
        (x2 + ux * ext_end, y2 + uy * ext_end),
    )


def compute_angle_label_position(
    points: dict[str, dict[str, Any]],
    angle_spec: dict[str, Any],
) -> Point2D:
    """Return the ``(x, y)`` centre of an angle label, respecting ``labelAnchor`` if present."""
    anchor = angle_spec.get("labelAnchor")
    if isinstance(anchor, dict) and _is_finite_number(anchor.get("x")) and _is_finite_number(anchor.get("y")):
        return (float(anchor["x"]), float(anchor["y"]))
    v = points[angle_spec["vertex"]]
    r1 = points[angle_spec["ray1"]]
    r2 = points[angle_spec["ray2"]]
    vx, vy = float(v["x"]), float(v["y"])
    bx, by = bisector_unit_vector(
        (vx, vy),
        (float(r1["x"]), float(r1["y"])),
        (float(r2["x"]), float(r2["y"])),
    )
    raw_label_radius = angle_spec.get("labelRadius")
    if raw_label_radius is not None:
        label_radius = float(raw_label_radius)
    else:
        kind = str(angle_spec.get("kind") or "arc").strip().lower()
        arc_count = int(angle_spec.get("arcCount", 0) or 0)
        marker = str(angle_spec.get("marker") or "none").strip().lower()
        if kind == "arc" and arc_count == 0 and marker == "none":
            label_radius = max(20.0, float(angle_spec.get("radius", 24.0)))
        else:
            label_radius = float(angle_spec.get("radius", 24.0)) + 16.0
    return (vx + bx * label_radius, vy + by * label_radius)


def compute_angle_sublabel_position(
    points: dict[str, dict[str, Any]],
    angle_spec: dict[str, Any],
) -> Point2D:
    """Return the ``(x, y)`` centre of a compact vertex ``subLabel`` tucked inside the sector."""
    v = points[angle_spec["vertex"]]
    r1 = points[angle_spec["ray1"]]
    r2 = points[angle_spec["ray2"]]
    vx, vy = float(v["x"]), float(v["y"])
    v_pt = (vx, vy)
    r1_pt = (float(r1["x"]), float(r1["y"]))
    r2_pt = (float(r2["x"]), float(r2["y"]))
    bx, by = bisector_unit_vector(v_pt, r1_pt, r2_pt)
    arc_r = float(angle_spec.get("radius", 24.0))
    deg = compute_angle_degrees(v_pt, r1_pt, r2_pt)
    sin_half = max(0.18, math.sin(deg_to_rad(deg / 2.0)))

    # Place along bisector at 0.68 * radius, nudging slightly outward if needed for >= 3.5 px ray clearance.
    sub_r = max(14.0, 0.68 * arc_r)
    min_clear_r = (SUBLABEL_RAY_CLEARANCE_PX + 2.2) / sin_half
    if sub_r < min_clear_r:
        sub_r = min(max(arc_r * 0.90, 22.0), min_clear_r)
    return (vx + bx * sub_r, vy + by * sub_r)


def compute_segment_midpoint_label_position(
    points: dict[str, dict[str, Any]],
    seg_spec: dict[str, Any],
) -> Point2D:
    """Return the ``(x, y)`` centre of a segment label offset from its midpoint."""
    p1 = points[seg_spec["from"]]
    p2 = points[seg_spec["to"]]
    mx = (float(p1["x"]) + float(p2["x"])) / 2.0
    my = (float(p1["y"]) + float(p2["y"])) / 2.0
    offset = seg_spec.get("labelOffset")
    if isinstance(offset, dict):
        mx += float(offset.get("dx", 0.0))
        my += float(offset.get("dy", 0.0))
    return (mx, my)


# ---------------------------------------------------------------------------
# 2. Smart Auto-Placement Solvers
# ---------------------------------------------------------------------------


def _box_in_bounds(box: AABB, width: float, height: float, margin: float) -> bool:
    return (
        box[0] >= margin
        and box[2] <= width - margin
        and box[1] >= margin
        and box[3] <= height - margin
    )


def _point_in_angle_sector(
    pt: Point2D,
    vertex: Point2D,
    ray1: Point2D,
    ray2: Point2D,
    angle_deg: float,
) -> bool:
    """Return True if ``pt`` lies strictly within the interior angular wedge of ``ray1-vertex-ray2``."""
    if vec_len(vec_sub(pt, vertex)) < 1e-6:
        return False
    a1 = compute_angle_degrees(vertex, ray1, pt)
    a2 = compute_angle_degrees(vertex, ray2, pt)
    return (a1 + a2 <= angle_deg + 0.6) and (a1 < angle_deg - 0.5) and (a2 < angle_deg - 0.5)


def safe_arc_radius(
    points: dict[str, dict[str, Any]],
    vertex: str,
    ray1: str,
    ray2: str,
    preferred: float = 24.0,
    *,
    has_sub_label: bool = False,
) -> float:
    """Compute a safe arc radius clamped to ``[14.0, preferred]`` and capped at ``0.32 * min(edge)``.

    On narrow split sectors (``< 45°``) carrying a ``subLabel``, allows arc radius up to ``30-34 px``
    when adjacent edge lengths permit so the sub-angle digit clears both rays cleanly.
    """
    v_pt = (float(points[vertex]["x"]), float(points[vertex]["y"]))
    r1_pt = (float(points[ray1]["x"]), float(points[ray1]["y"]))
    r2_pt = (float(points[ray2]["x"]), float(points[ray2]["y"]))
    min_edge = min(vec_len(vec_sub(r1_pt, v_pt)), vec_len(vec_sub(r2_pt, v_pt)))
    deg = compute_angle_degrees(v_pt, r1_pt, r2_pt)

    if has_sub_label and deg < 45.0:
        target = max(float(preferred), 32.0)
        upper = min(34.0, target, 0.36 * min_edge)
        return _clean_coord(max(14.0, upper))

    upper = min(float(preferred), 0.32 * min_edge)
    if deg < NARROW_ANGLE_LEADER_THRESHOLD_DEG:
        narrow_scale = 0.78 + 0.22 * max(0.0, min(1.0, (deg - MIN_ARC_ANGLE_DEG) / 24.0))
        upper = min(upper, max(14.0, float(preferred) * narrow_scale))
    clamped = max(14.0, min(float(preferred), upper))
    return _clean_coord(clamped)


def _subtract_blocked_intervals(
    blocked: list[tuple[float, float]],
    low: float = 0.0,
    high: float = 1.0,
) -> list[tuple[float, float]]:
    """Return sorted open sub-intervals of ``[low, high]`` remaining after subtracting ``blocked``."""
    merged: list[tuple[float, float]] = []
    for a, b in sorted(blocked):
        ca = max(low, min(high, float(a)))
        cb = max(low, min(high, float(b)))
        if cb <= ca:
            continue
        if merged and ca <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], cb))
        else:
            merged.append((ca, cb))

    open_spans: list[tuple[float, float]] = []
    cursor = low
    for a, b in merged:
        if a > cursor:
            open_spans.append((cursor, a))
        cursor = max(cursor, b)
    if cursor < high:
        open_spans.append((cursor, high))
    return open_spans


def compute_unobstructed_mark_positions(spec: dict[str, Any]) -> dict[str, Any]:
    """Place ``parallelMarkT`` and ``tickMarkT`` on the longest clear span of each marked segment.

    Projects every colinear point (including endpoints and intersections) onto ``t in [0, 1]``,
    subtracts exclusion margins around vertices hosting angle arcs (``radius + 8 px``) and interior
    crossings, and picks the midpoint of the longest remaining open sub-interval clamped to
    ``[0.20, 0.80]``. When a segment carries both parallel chevrons and tick marks, offsets them
    symmetrically inside that open span so they never collide.
    """
    out = copy.deepcopy(spec)
    points: dict[str, dict[str, Any]] = out.get("points", {})
    segments: list[dict[str, Any]] = out.get("segments", [])
    angles: list[dict[str, Any]] = out.get("angles", [])

    vertex_arc_radius: dict[str, float] = {}
    for ang in angles:
        v_id = ang.get("vertex")
        if not isinstance(v_id, str):
            continue
        kind = str(ang.get("kind") or "arc").strip().lower()
        arc_count = int(ang.get("arcCount", 0) or 0)
        marker = str(ang.get("marker") or "none").strip().lower()
        if kind == "right":
            r = max(float(ang.get("radius", 16.0)), 16.0)
        elif arc_count >= 1 or marker != "none":
            r = float(ang.get("radius", 24.0))
        else:
            r = 12.0
        vertex_arc_radius[v_id] = max(vertex_arc_radius.get(v_id, 0.0), r)

    drawn_segs: list[tuple[int, str, str, Point2D, Point2D]] = []
    for idx, seg in enumerate(segments):
        p_from, p_to = seg.get("from"), seg.get("to")
        if p_from in points and p_to in points:
            s1, s2 = get_drawn_segment_endpoints(points, seg)
            drawn_segs.append((idx, str(p_from), str(p_to), s1, s2))

    for idx, seg in enumerate(segments):
        has_parallel = int(seg.get("parallelMarks", 0) or 0) > 0
        has_tick = int(seg.get("tickMarks", 0) or 0) > 0
        if not (has_parallel or has_tick):
            seg.pop("parallelMarkT", None)
            seg.pop("tickMarkT", None)
            continue

        p_from, p_to = seg.get("from"), seg.get("to")
        if p_from not in points or p_to not in points:
            continue
        a_pt = (float(points[p_from]["x"]), float(points[p_from]["y"]))
        b_pt = (float(points[p_to]["x"]), float(points[p_to]["y"]))
        seg_vec = vec_sub(b_pt, a_pt)
        seg_len = vec_len(seg_vec)
        if seg_len < 1e-6:
            continue
        seg_sq = seg_len * seg_len
        arrows = seg.get("arrows", "none")

        blocked: list[tuple[float, float]] = []
        for pid, pt in points.items():
            pt_xy = (float(pt["x"]), float(pt["y"]))
            t_raw = vec_dot(vec_sub(pt_xy, a_pt), seg_vec) / seg_sq
            perp = point_to_segment_distance(pt_xy, a_pt, b_pt)
            is_endpoint = pid in (p_from, p_to)
            if is_endpoint or (-0.01 <= t_raw <= 1.01 and perp <= 3.0):
                t_proj = max(0.0, min(1.0, t_raw))
                if pid in vertex_arc_radius:
                    excl_px = vertex_arc_radius[pid] + 8.0
                elif pid == p_from and arrows in {"start", "both"}:
                    excl_px = 18.0
                elif pid == p_to and arrows in {"end", "both"}:
                    excl_px = 18.0
                elif is_endpoint:
                    excl_px = 14.0
                else:
                    excl_px = 12.0
                dt = excl_px / seg_len
                blocked.append((t_proj - dt, t_proj + dt))

        # Exclude interior crossings with other non-incident segments.
        for o_idx, o_from, o_to, o1, o2 in drawn_segs:
            if o_idx == idx or o_from in (p_from, p_to) or o_to in (p_from, p_to):
                continue
            if _segments_properly_intersect(a_pt, b_pt, o1, o2):
                d1 = seg_vec
                d2 = vec_sub(o2, o1)
                denom = vec_cross(d1, d2)
                if abs(denom) > 1e-9:
                    t_cross = vec_cross(vec_sub(o1, a_pt), d2) / denom
                    if 0.0 < t_cross < 1.0:
                        dt = 10.0 / seg_len
                        blocked.append((t_cross - dt, t_cross + dt))

        open_spans = _subtract_blocked_intervals(blocked, 0.0, 1.0)
        # Prefer open spans inside [0.18, 0.82]; fall back to full open spans if tightly clipped.
        clamped_spans = [
            (max(0.18, a), min(0.82, b))
            for a, b in open_spans
            if min(0.82, b) > max(0.18, a)
        ]
        if clamped_spans:
            best_a, best_b = max(clamped_spans, key=lambda span: span[1] - span[0])
        elif open_spans:
            best_a, best_b = max(open_spans, key=lambda span: span[1] - span[0])
        else:
            best_a, best_b = (0.20, 0.80)

        t_mid = max(0.20, min(0.80, (best_a + best_b) / 2.0))

        if has_parallel and has_tick:
            lo = max(0.20, best_a + 0.02)
            hi = min(0.80, best_b - 0.02)
            if hi - lo < 0.06:
                lo, hi = 0.20, 0.80
            p_t = max(lo, min(hi, t_mid - 0.11))
            t_t = max(lo, min(hi, t_mid + 0.11))
            if t_t - p_t < 0.08 and (hi - lo) >= 0.08:
                p_t = lo
                t_t = hi
            seg["parallelMarkT"] = _clean_coord(p_t)
            seg["tickMarkT"] = _clean_coord(t_t)
        elif has_parallel:
            seg["parallelMarkT"] = _clean_coord(t_mid)
            seg.pop("tickMarkT", None)
        else:
            seg["tickMarkT"] = _clean_coord(t_mid)
            seg.pop("parallelMarkT", None)

    return out


def _collect_mark_points(
    points: dict[str, dict[str, Any]],
    segments: list[dict[str, Any]],
) -> list[Point2D]:
    """Return ``(x, y)`` canvas positions of all parallel chevrons and tick marks."""
    marks: list[Point2D] = []
    for seg in segments:
        p_from, p_to = seg.get("from"), seg.get("to")
        if p_from not in points or p_to not in points:
            continue
        x1, y1 = float(points[p_from]["x"]), float(points[p_from]["y"])
        x2, y2 = float(points[p_to]["x"]), float(points[p_to]["y"])
        if int(seg.get("parallelMarks", 0) or 0) > 0:
            raw_t = seg.get("parallelMarkT")
            t = float(raw_t) if _is_finite_number(raw_t) else 0.5
            marks.append((x1 + (x2 - x1) * t, y1 + (y2 - y1) * t))
        if int(seg.get("tickMarks", 0) or 0) > 0:
            raw_t = seg.get("tickMarkT")
            t = float(raw_t) if _is_finite_number(raw_t) else 0.5
            marks.append((x1 + (x2 - x1) * t, y1 + (y2 - y1) * t))
    return marks


def _point_in_polygon(pt: Point2D, poly_pts: list[Point2D]) -> bool:
    """Return True iff ``pt`` lies strictly inside the simple polygon ``poly_pts`` (ray casting)."""
    n = len(poly_pts)
    if n < 3:
        return False
    px, py = float(pt[0]), float(pt[1])
    # Exclude boundary within 1.5 px so points on edges aren't falsely flagged.
    for i in range(n):
        if point_to_segment_distance(pt, poly_pts[i], poly_pts[(i + 1) % n]) < 1.5:
            return False
    inside = False
    j = n - 1
    for i in range(n):
        xi, yi = poly_pts[i]
        xj, yj = poly_pts[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / ((yj - yi) + 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def _collect_internal_diagonal_indices(
    segments: list[dict[str, Any]],
    polygons: list[dict[str, Any]],
) -> set[int]:
    """Identify segment indices that are internal diagonals or polygon-splitting spines."""
    internal_indices: set[int] = set()
    edge_poly_counts: dict[frozenset[str], int] = {}
    poly_vertex_sets: list[tuple[list[str], set[frozenset[str]]]] = []

    for poly in polygons:
        verts = poly.get("vertices")
        if not isinstance(verts, list) or len(verts) < 3:
            continue
        str_verts = [str(v) for v in verts]
        adj_edges: set[frozenset[str]] = set()
        m = len(str_verts)
        for i in range(m):
            e = frozenset((str_verts[i], str_verts[(i + 1) % m]))
            adj_edges.add(e)
            edge_poly_counts[e] = edge_poly_counts.get(e, 0) + 1
        poly_vertex_sets.append((str_verts, adj_edges))

    for idx, seg in enumerate(segments):
        if seg.get("style") == "internal":
            internal_indices.add(idx)
            continue
        p_from, p_to = seg.get("from"), seg.get("to")
        if not isinstance(p_from, str) or not isinstance(p_to, str):
            continue
        edge = frozenset((p_from, p_to))
        # Shared spine between two adjacent sub-triangles/polygons.
        if edge_poly_counts.get(edge, 0) >= 2:
            internal_indices.add(idx)
            continue
        # Chord/diagonal connecting two non-adjacent vertices of the same polygon.
        for verts, adj_edges in poly_vertex_sets:
            if p_from in verts and p_to in verts and edge not in adj_edges:
                internal_indices.add(idx)
                break

    return internal_indices


def _get_outer_edges_and_internal_indices(
    valid_points: Mapping[str, Mapping[str, Any]],
    segments: list[dict[str, Any]],
    polygons: list[dict[str, Any]] | None,
) -> tuple[list[tuple[str, Point2D, Point2D, frozenset[str]]], set[int]]:
    """Return ``(outer_edges, internal_indices)`` for polygon perimeter vs internal diagonals/half-diagonals."""
    polys = polygons if isinstance(polygons, list) else []
    edge_poly_counts: dict[frozenset[str], int] = {}
    edge_ordered_names: dict[frozenset[str], tuple[str, str]] = {}
    poly_loops: list[list[Point2D]] = []

    for poly in polys:
        if not isinstance(poly, Mapping):
            continue
        verts = poly.get("vertices")
        if not isinstance(verts, list) or len(verts) < 3:
            continue
        str_verts = [str(v) for v in verts]
        if not all(v in valid_points for v in str_verts):
            continue
        poly_loops.append(
            [(float(valid_points[v]["x"]), float(valid_points[v]["y"])) for v in str_verts]
        )
        m = len(str_verts)
        for i in range(m):
            u_id, v_id = str_verts[i], str_verts[(i + 1) % m]
            key = frozenset((u_id, v_id))
            edge_poly_counts[key] = edge_poly_counts.get(key, 0) + 1
            edge_ordered_names.setdefault(key, (u_id, v_id))

    outer_edges: list[tuple[str, Point2D, Point2D, frozenset[str]]] = []
    for key, count in edge_poly_counts.items():
        if count == 1:
            u_id, v_id = edge_ordered_names[key]
            u_pt = (float(valid_points[u_id]["x"]), float(valid_points[u_id]["y"]))
            v_pt = (float(valid_points[v_id]["x"]), float(valid_points[v_id]["y"]))
            outer_edges.append((f"{u_id}-{v_id}", u_pt, v_pt, key))

    if not outer_edges:
        for seg in segments:
            if not isinstance(seg, Mapping) or seg.get("style") == "internal":
                continue
            p_from, p_to = seg.get("from"), seg.get("to")
            if p_from in valid_points and p_to in valid_points and p_from != p_to:
                key = frozenset((str(p_from), str(p_to)))
                u_pt = (float(valid_points[p_from]["x"]), float(valid_points[p_from]["y"]))
                v_pt = (float(valid_points[p_to]["x"]), float(valid_points[p_to]["y"]))
                outer_edges.append((f"{p_from}-{p_to}", u_pt, v_pt, key))

    outer_edge_keys = {entry[3] for entry in outer_edges}
    internal_indices = _collect_internal_diagonal_indices(
        [s for s in segments if isinstance(s, dict)],
        [p for p in polys if isinstance(p, dict)],
    )

    for idx, seg in enumerate(segments):
        if idx in internal_indices or not isinstance(seg, Mapping):
            continue
        p_from, p_to = seg.get("from"), seg.get("to")
        if p_from not in valid_points or p_to not in valid_points:
            continue
        key = frozenset((str(p_from), str(p_to)))
        if key in outer_edge_keys:
            continue
        a_pt = (float(valid_points[p_from]["x"]), float(valid_points[p_from]["y"]))
        b_pt = (float(valid_points[p_to]["x"]), float(valid_points[p_to]["y"]))
        if any(_point_in_polygon(a_pt, loop) or _point_in_polygon(b_pt, loop) for loop in poly_loops):
            internal_indices.add(idx)

    return outer_edges, internal_indices


def _classify_segments_for_angle(
    points: dict[str, dict[str, Any]],
    segments: list[dict[str, Any]],
    polygons: list[dict[str, Any]],
    angle_spec: dict[str, Any],
) -> tuple[list[tuple[str, Point2D, Point2D]], list[tuple[str, Point2D, Point2D]]]:
    """Partition drawn segments into ``(forbidden_segs, incident_ray_segs)`` for leader-line checks.

    - ``forbidden_segs``: non-incident segments (not touching ``vertex`` along ``ray1``/``ray2``)
      and all internal diagonals / polygon-splitting spines (ZERO crossings permitted).
    - ``incident_ray_segs``: the angle's own two incident rays (at most ONE crossing permitted).
    """
    v_id = angle_spec.get("vertex")
    r1_id = angle_spec.get("ray1")
    r2_id = angle_spec.get("ray2")
    v_pt = (float(points[v_id]["x"]), float(points[v_id]["y"]))
    r1_pt = (float(points[r1_id]["x"]), float(points[r1_id]["y"]))
    r2_pt = (float(points[r2_id]["x"]), float(points[r2_id]["y"]))
    u1 = vec_unit(vec_sub(r1_pt, v_pt))
    u2 = vec_unit(vec_sub(r2_pt, v_pt))

    internal_indices = _collect_internal_diagonal_indices(segments, polygons)
    forbidden: list[tuple[str, Point2D, Point2D]] = []
    incident: list[tuple[str, Point2D, Point2D]] = []

    for idx, seg in enumerate(segments):
        p_from, p_to = seg.get("from"), seg.get("to")
        if p_from not in points or p_to not in points:
            continue
        s1, s2 = get_drawn_segment_endpoints(points, seg)
        name = f"{p_from}-{p_to}"

        if idx in internal_indices:
            forbidden.append((name, s1, s2))
            continue

        seg_u = vec_unit(vec_sub(s2, s1))
        touches_vertex = (p_from == v_id or p_to == v_id) or (
            point_to_segment_distance(v_pt, s1, s2) < 1.8
        )
        collinear_with_ray = (abs(vec_cross(seg_u, u1)) < 0.08) or (abs(vec_cross(seg_u, u2)) < 0.08)

        if touches_vertex and collinear_with_ray:
            incident.append((name, s1, s2))
        else:
            forbidden.append((name, s1, s2))

    return forbidden, incident


def _collect_incident_ray_angles(
    points: dict[str, dict[str, Any]],
    segments: list[dict[str, Any]],
    vertex_id: str,
) -> list[float]:
    """Return sorted unique ray directions in ``[0, 360)`` radiating from ``vertex_id``."""
    v = points[vertex_id]
    v_pt = (float(v["x"]), float(v["y"]))
    raw_angles: list[float] = []

    for seg in segments:
        p_from, p_to = seg.get("from"), seg.get("to")
        if p_from not in points or p_to not in points:
            continue
        start_pt, end_pt = get_drawn_segment_endpoints(points, seg)
        if p_from == vertex_id:
            d = vec_sub(end_pt, v_pt)
            if vec_len(d) > 1e-6:
                raw_angles.append(rad_to_deg(math.atan2(d[1], d[0])) % 360.0)
            if float(seg.get("extendStart", 0.0) or 0.0) > 1.0:
                d_opp = vec_sub(start_pt, v_pt)
                if vec_len(d_opp) > 1e-6:
                    raw_angles.append(rad_to_deg(math.atan2(d_opp[1], d_opp[0])) % 360.0)
        elif p_to == vertex_id:
            d = vec_sub(start_pt, v_pt)
            if vec_len(d) > 1e-6:
                raw_angles.append(rad_to_deg(math.atan2(d[1], d[0])) % 360.0)
            if float(seg.get("extendEnd", 0.0) or 0.0) > 1.0:
                d_opp = vec_sub(end_pt, v_pt)
                if vec_len(d_opp) > 1e-6:
                    raw_angles.append(rad_to_deg(math.atan2(d_opp[1], d_opp[0])) % 360.0)
        else:
            # Segment passes directly through vertex_id (e.g. transversal through P or Q).
            if point_to_segment_distance(v_pt, start_pt, end_pt) < 1.8:
                d1 = vec_sub(start_pt, v_pt)
                d2 = vec_sub(end_pt, v_pt)
                if vec_len(d1) > 2.0:
                    raw_angles.append(rad_to_deg(math.atan2(d1[1], d1[0])) % 360.0)
                if vec_len(d2) > 2.0:
                    raw_angles.append(rad_to_deg(math.atan2(d2[1], d2[0])) % 360.0)

    raw_angles.sort()
    unique: list[float] = []
    for ang in raw_angles:
        if not unique or abs(ang - unique[-1]) > 2.5:
            unique.append(ang)
    if len(unique) >= 2 and (360.0 - unique[-1] + unique[0]) <= 2.5:
        unique.pop()
    return unique


def auto_place_vertex_label_offset(
    points: dict[str, dict[str, Any]],
    segments: list[dict[str, Any]],
    angles: list[dict[str, Any]],
    vertex_id: str,
    distance: float = 18.0,
    *,
    occupied_boxes: list[AABB] | None = None,
    viewbox: dict[str, Any] | None = None,
    margin: float = DEFAULT_BOUNDS_MARGIN,
) -> dict[str, float]:
    """Select an outward vertex ``labelOffset`` along the widest open angular gap around ``vertex_id``."""
    v = points[vertex_id]
    vx, vy = float(v["x"]), float(v["y"])
    v_pt = (vx, vy)
    label = str(v.get("label", "") or vertex_id)

    drawn_segs = [
        get_drawn_segment_endpoints(points, seg)
        for seg in segments
        if seg.get("from") in points and seg.get("to") in points
    ]
    occ = list(occupied_boxes) if occupied_boxes else []
    vb_w = float(viewbox["width"]) if isinstance(viewbox, dict) else 0.0
    vb_h = float(viewbox["height"]) if isinstance(viewbox, dict) else 0.0
    check_bounds = vb_w > 2.0 * margin and vb_h > 2.0 * margin

    # Figure centroid for preferring outward-facing labels on perimeter vertices.
    cx = sum(float(p["x"]) for p in points.values()) / max(1, len(points))
    cy = sum(float(p["y"]) for p in points.values()) / max(1, len(points))
    out_vec = vec_sub(v_pt, (cx, cy))
    out_len = vec_len(out_vec)
    out_unit = (out_vec[0] / out_len, out_vec[1] / out_len) if out_len > 1e-6 else (0.0, -1.0)

    # Annotated angle sectors centred at vertex_id, distinguishing right-angle squares.
    vertex_sectors: list[tuple[Point2D, Point2D, float, bool, bool]] = []
    for ang in angles:
        if ang.get("vertex") == vertex_id:
            r1_id, r2_id = ang.get("ray1"), ang.get("ray2")
            if r1_id in points and r2_id in points:
                r1_pt = (float(points[r1_id]["x"]), float(points[r1_id]["y"]))
                r2_pt = (float(points[r2_id]["x"]), float(points[r2_id]["y"]))
                deg = compute_angle_degrees(v_pt, r1_pt, r2_pt)
                is_right = ang.get("kind") == "right"
                is_heavy = bool(
                    (ang.get("label") and str(ang["label"]).strip())
                    or (ang.get("subLabel") and str(ang["subLabel"]).strip())
                    or is_right
                )
                vertex_sectors.append((r1_pt, r2_pt, deg, is_heavy, is_right))

    mark_points = _collect_mark_points(points, segments)
    ray_angles = _collect_incident_ray_angles(points, segments, vertex_id)

    # Build candidate directions sorted by angular gap width descending.
    candidates: list[tuple[float, float]] = []  # (dir_deg, gap_width)
    if not ray_angles:
        for k in range(16):
            candidates.append((k * 22.5, 360.0))
    elif len(ray_angles) == 1:
        opp = (ray_angles[0] + 180.0) % 360.0
        for delta in (0.0, 25.0, -25.0, 50.0, -50.0, 90.0, -90.0):
            candidates.append(((opp + delta) % 360.0, 360.0))
    else:
        gaps: list[tuple[float, float]] = []
        m = len(ray_angles)
        for i in range(m):
            a1 = ray_angles[i]
            a2 = ray_angles[(i + 1) % m]
            span = (a2 - a1) % 360.0
            if span <= 0.0:
                span = 360.0
            mid = (a1 + span / 2.0) % 360.0
            gaps.append((span, mid))
        gaps.sort(key=lambda item: item[0], reverse=True)
        for span, mid in gaps:
            candidates.append((mid, span))
            if span >= 50.0:
                shift = min(22.0, span * 0.22)
                candidates.append(((mid + shift) % 360.0, span * 0.85))
                candidates.append(((mid - shift) % 360.0, span * 0.85))
            if span >= 110.0:
                shift2 = min(44.0, span * 0.35)
                candidates.append(((mid + shift2) % 360.0, span * 0.7))
                candidates.append(((mid - shift2) % 360.0, span * 0.7))

    # Add 16 compass fallbacks.
    for k in range(16):
        candidates.append((k * 22.5, 40.0))

    best_score = -1e18
    best_offset: Point2D | None = None
    best_fallback_score = -1e18
    best_fallback: Point2D = (0.0, -float(distance))

    distances = (
        float(distance),
        float(distance) + 4.0,
        float(distance) + 8.0,
        max(14.0, float(distance) - 2.0),
        float(distance) + 13.0,
        float(distance) + 18.0,
    )

    for dir_deg, gap_span in candidates:
        rad = deg_to_rad(dir_deg)
        ux, uy = math.cos(rad), math.sin(rad)
        outward_dot = ux * out_unit[0] + uy * out_unit[1]

        for dist in distances:
            dx, dy = ux * dist, uy * dist
            lx, ly = vx + dx, vy + dy
            box = estimate_label_aabb(label, lx, ly, font_size=LABEL_FONT_SIZE)

            in_bounds = (not check_bounds) or _box_in_bounds(box, vb_w, vb_h, margin)
            seg_hits = sum(1 for s1, s2 in drawn_segs if segment_intersects_aabb(s1, s2, box))
            box_hits = sum(1 for ob in occ if aabb_intersects(box, ob))
            in_right_sector = any(
                is_right and _point_in_angle_sector((lx, ly), v_pt, r1, r2, deg)
                for r1, r2, deg, _, is_right in vertex_sectors
            )
            in_heavy_sector = any(
                is_heavy and _point_in_angle_sector((lx, ly), v_pt, r1, r2, deg)
                for r1, r2, deg, is_heavy, _ in vertex_sectors
            )
            in_any_sector = any(
                _point_in_angle_sector((lx, ly), v_pt, r1, r2, deg)
                for r1, r2, deg, _, _ in vertex_sectors
            )
            near_mark = any(vec_len(vec_sub((lx, ly), mp)) < 18.0 for mp in mark_points)

            min_seg_dist = min(
                (point_to_segment_distance((lx, ly), s1, s2) for s1, s2 in drawn_segs),
                default=30.0,
            )

            # Soft score favouring wide gaps, outward direction, open quadrants away from right squares/marks.
            sector_penalty = (
                180.0
                if in_right_sector
                else (90.0 if in_heavy_sector else (32.0 if in_any_sector else 0.0))
            )
            score = (
                gap_span * 1.4
                + outward_dot * 28.0
                + min(min_seg_dist, 28.0) * 1.6
                - abs(dist - float(distance)) * 1.8
                - sector_penalty
                - (120.0 if near_mark else 0.0)
            )

            if in_bounds and seg_hits == 0 and box_hits == 0:
                if score > best_score:
                    best_score = score
                    best_offset = (dx, dy)
            else:
                penalised = score - (0.0 if in_bounds else 400.0) - seg_hits * 220.0 - box_hits * 220.0
                if penalised > best_fallback_score:
                    best_fallback_score = penalised
                    best_fallback = (dx, dy)

    chosen = best_offset if best_offset is not None else best_fallback
    return {"dx": _clean_coord(chosen[0]), "dy": _clean_coord(chosen[1])}


def _clears_angle_arcs(
    pt: Point2D,
    points: dict[str, dict[str, Any]],
    angles: list[dict[str, Any]],
    min_clearance: float = 14.0,
) -> bool:
    """Return True if ``pt`` stays at least ``min_clearance`` px clear of every drawn vertex angle arc."""
    for ang in angles:
        kind = str(ang.get("kind") or "arc").strip().lower()
        arc_count = int(ang.get("arcCount", 0) or 0)
        marker = str(ang.get("marker") or "none").strip().lower()
        if kind != "right" and arc_count == 0 and marker == "none":
            continue
        v_id, r1_id, r2_id = ang.get("vertex"), ang.get("ray1"), ang.get("ray2")
        if v_id not in points or r1_id not in points or r2_id not in points:
            continue
        v_pt = (float(points[v_id]["x"]), float(points[v_id]["y"]))
        r1_pt = (float(points[r1_id]["x"]), float(points[r1_id]["y"]))
        r2_pt = (float(points[r2_id]["x"]), float(points[r2_id]["y"]))
        arc_r = float(ang.get("radius", 24.0))
        deg = compute_angle_degrees(v_pt, r1_pt, r2_pt)
        dist_v = vec_len(vec_sub(pt, v_pt))
        if _point_in_angle_sector(pt, v_pt, r1_pt, r2_pt, deg):
            if dist_v < arc_r + min_clearance:
                return False
        bx, by = bisector_unit_vector(v_pt, r1_pt, r2_pt)
        arc_mid = (v_pt[0] + bx * arc_r, v_pt[1] + by * arc_r)
        if vec_len(vec_sub(pt, arc_mid)) < min_clearance:
            return False
    return True


def auto_place_segment_label_with_meta(
    points: dict[str, dict[str, Any]],
    segments: list[dict[str, Any]],
    seg_index: int,
    *,
    polygons: list[dict[str, Any]] | None = None,
    angles: list[dict[str, Any]] | None = None,
    occupied_boxes: list[AABB] | None = None,
    viewbox: dict[str, Any] | None = None,
    margin: float = DEFAULT_BOUNDS_MARGIN,
) -> tuple[dict[str, float], bool]:
    """Place a segment midpoint label cleanly and return ``(labelOffset, use_label_halo)``.

    For internal diagonals and diagonal half-segments (e.g. ``AO``, ``OC``, ``BO``, ``OD``),
    enforces a strict geometric distance guard so the label is NEVER pushed closer to an outer
    polygon edge than to its own diagonal, anchoring tightly on or adjacent to the diagonal
    midpoint with ``use_label_halo=True`` (tight white pill/halo background) when needed.
    """
    seg = segments[seg_index]
    label = str(seg.get("label") or "")
    p1 = (float(points[seg["from"]]["x"]), float(points[seg["from"]]["y"]))
    p2 = (float(points[seg["to"]]["x"]), float(points[seg["to"]]["y"]))
    mx, my = (p1[0] + p2[0]) / 2.0, (p1[1] + p2[1]) / 2.0

    drawn_segs_indexed: list[tuple[int, Point2D, Point2D]] = [
        (i, *get_drawn_segment_endpoints(points, s))
        for i, s in enumerate(segments)
        if s.get("from") in points and s.get("to") in points
    ]
    drawn_segs = [(s1, s2) for _, s1, s2 in drawn_segs_indexed]
    ang_list = list(angles) if angles else []
    mark_points = _collect_mark_points(points, segments)
    occ = list(occupied_boxes) if occupied_boxes else []
    vb_w = float(viewbox["width"]) if isinstance(viewbox, dict) else 0.0
    vb_h = float(viewbox["height"]) if isinstance(viewbox, dict) else 0.0
    check_bounds = vb_w > 2.0 * margin and vb_h > 2.0 * margin

    seg_vec = vec_sub(p2, p1)
    seg_len = max(vec_len(seg_vec), 1e-6)
    tx, ty = seg_vec[0] / seg_len, seg_vec[1] / seg_len
    n1 = (-ty, tx)
    n2 = (ty, -tx)

    outer_edges, internal_indices = _get_outer_edges_and_internal_indices(
        points, segments, polygons
    )
    is_internal_diag = (seg_index in internal_indices) and bool(outer_edges)

    existing = seg.get("labelOffset")
    pref_vec: Point2D | None = None
    if isinstance(existing, dict) and _is_finite_number(existing.get("dx")) and _is_finite_number(existing.get("dy")):
        pref_vec = (float(existing["dx"]), float(existing["dy"]))

    cx = sum(float(p["x"]) for p in points.values()) / max(1, len(points))
    cy = sum(float(p["y"]) for p in points.values()) / max(1, len(points))
    ref_dir = pref_vec if (pref_vec is not None and vec_len(pref_vec) > 1e-3) else (mx - cx, my - cy)
    normals = [n1, n2] if vec_dot(n1, ref_dir) >= vec_dot(n2, ref_dir) else [n2, n1]

    sample_box = estimate_label_aabb(label, 0.0, 0.0, font_size=LABEL_FONT_SIZE)
    half_w = (sample_box[2] - sample_box[0]) / 2.0
    half_h = (sample_box[3] - sample_box[1]) / 2.0
    min_perp = max(14.0, abs(normals[0][0]) * half_w + abs(normals[0][1]) * half_h + 3.0)

    if is_internal_diag:
        # Internal diagonal / half-diagonal solver:
        # 1. Never push the label closer to an outer polygon edge than to its own diagonal.
        # 2. Prefer tight placement directly on the diagonal midpoint (p_dist=0, with white halo)
        #    or slightly offset perpendicular toward the open interior wedge, clearing all OTHER
        #    segments, vertices, and occupied labels.
        max_slide = min(36.0, max(0.0, seg_len * 0.32))
        raw_slides = (
            0.0, -4.0, 4.0, -8.0, 8.0, -12.0, 12.0,
            -16.0, 16.0, -20.0, 20.0, -26.0, 26.0, -32.0, 32.0,
        )
        diag_slides = tuple(dict.fromkeys(s for s in raw_slides if abs(s) <= max_slide + 0.1))
        if not diag_slides:
            diag_slides = (0.0,)
        diag_perps = tuple(
            dict.fromkeys((0.0, 3.0, 6.0, 9.0, 12.0, 15.0, 18.0, 22.0, 26.0, min_perp, min_perp + 4.0))
        )

        best_diag_score = -1e18
        best_diag_choice: tuple[Point2D, bool] | None = None
        best_diag_fallback_score = -1e18
        best_diag_fallback: tuple[Point2D, bool] = ((0.0, 0.0), True)

        for p_dist in diag_perps:
            side_normals = [(0.0, 0.0)] if p_dist == 0.0 else normals
            for side_idx, (nx, ny) in enumerate(side_normals):
                for t_slide in diag_slides:
                    dx = nx * p_dist + tx * t_slide
                    dy = ny * p_dist + ty * t_slide
                    lx, ly = mx + dx, my + dy
                    box = estimate_label_aabb(label, lx, ly, font_size=LABEL_FONT_SIZE)

                    in_bounds = (not check_bounds) or _box_in_bounds(box, vb_w, vb_h, margin)
                    own_hit = segment_intersects_aabb(p1, p2, box)
                    other_seg_hits = sum(
                        1
                        for i, s1, s2 in drawn_segs_indexed
                        if i != seg_index and segment_intersects_aabb(s1, s2, box)
                    )
                    box_hits = sum(1 for ob in occ if aabb_intersects(box, ob))
                    arc_clear = _clears_angle_arcs((lx, ly), points, ang_list, min_clearance=12.0)
                    near_mark = any(vec_len(vec_sub((lx, ly), mp)) < 14.0 for mp in mark_points)
                    endpoint_clear = (
                        vec_len(vec_sub((lx, ly), p1)) >= 10.0
                        and vec_len(vec_sub((lx, ly), p2)) >= 10.0
                    )

                    dist_own = point_to_segment_distance((lx, ly), p1, p2)
                    min_outer_dist = min(
                        point_to_segment_distance((lx, ly), e1, e2)
                        for _, e1, e2, _ in outer_edges
                    )
                    closer_to_own = dist_own < min_outer_dist - 1.5
                    # Use a tight white halo whenever on/near the diagonal line.
                    use_halo = bool(own_hit or p_dist <= 14.0)

                    # Favour clean interior clearance from outer edges, snug proximity to diagonal,
                    # and zero own-segment overlap when it stays well inside the open wedge.
                    outer_margin_bonus = min(min_outer_dist - dist_own, 36.0) * 1.4
                    score = (
                        outer_margin_bonus
                        + (14.0 if not own_hit else 8.0)
                        + (6.0 if side_idx == 0 else 0.0)
                        - p_dist * 1.1
                        - abs(t_slide) * 0.55
                        - (0.0 if arc_clear else 90.0)
                        - (40.0 if near_mark else 0.0)
                        - (0.0 if endpoint_clear else 60.0)
                    )

                    if in_bounds and closer_to_own and other_seg_hits == 0 and box_hits == 0:
                        if score > best_diag_score:
                            best_diag_score = score
                            best_diag_choice = ((dx, dy), use_halo)
                    else:
                        penalised = (
                            score
                            - (0.0 if closer_to_own else 900.0)
                            - (0.0 if in_bounds else 400.0)
                            - other_seg_hits * 260.0
                            - box_hits * 220.0
                        )
                        if penalised > best_diag_fallback_score:
                            best_diag_fallback_score = penalised
                            best_diag_fallback = ((dx, dy), use_halo)

        chosen_off, chosen_halo = (
            best_diag_choice if best_diag_choice is not None else best_diag_fallback
        )
        return {"dx": _clean_coord(chosen_off[0]), "dy": _clean_coord(chosen_off[1])}, chosen_halo

    best_score = -1e18
    best_off: Point2D | None = None
    best_fallback_score = -1e18
    best_fallback: Point2D = pref_vec if pref_vec is not None else (normals[0][0] * 16.0, normals[0][1] * 16.0)

    perp_dists = (
        min_perp,
        max(16.0, min_perp + 3.0),
        max(20.0, min_perp + 7.0),
        min_perp + 13.0,
        min_perp + 20.0,
    )
    tang_slides = (0.0, -8.0, 8.0, -15.0, 15.0)

    for side_idx, (nx, ny) in enumerate(normals):
        for p_dist in perp_dists:
            for t_slide in tang_slides:
                dx = nx * p_dist + tx * t_slide
                dy = ny * p_dist + ty * t_slide
                lx, ly = mx + dx, my + dy
                box = estimate_label_aabb(label, lx, ly, font_size=LABEL_FONT_SIZE)
                in_bounds = (not check_bounds) or _box_in_bounds(box, vb_w, vb_h, margin)
                seg_hits = sum(1 for s1, s2 in drawn_segs if segment_intersects_aabb(s1, s2, box))
                box_hits = sum(1 for ob in occ if aabb_intersects(box, ob))
                arc_clear = _clears_angle_arcs((lx, ly), points, ang_list, min_clearance=14.0)
                near_mark = any(vec_len(vec_sub((lx, ly), mp)) < 16.0 for mp in mark_points)

                score = (
                    (24.0 if side_idx == 0 else 0.0)
                    - p_dist * 1.5
                    - abs(t_slide) * 0.8
                    - (0.0 if arc_clear else 140.0)
                    - (60.0 if near_mark else 0.0)
                )
                if in_bounds and seg_hits == 0 and box_hits == 0 and arc_clear:
                    if score > best_score:
                        best_score = score
                        best_off = (dx, dy)
                else:
                    penalised = (
                        score
                        - (0.0 if in_bounds else 400.0)
                        - seg_hits * 220.0
                        - box_hits * 220.0
                    )
                    if penalised > best_fallback_score:
                        best_fallback_score = penalised
                        best_fallback = (dx, dy)

    chosen = best_off if best_off is not None else best_fallback
    return {"dx": _clean_coord(chosen[0]), "dy": _clean_coord(chosen[1])}, False


def auto_place_segment_label_offset(
    points: dict[str, dict[str, Any]],
    segments: list[dict[str, Any]],
    seg_index: int,
    *,
    polygons: list[dict[str, Any]] | None = None,
    angles: list[dict[str, Any]] | None = None,
    occupied_boxes: list[AABB] | None = None,
    viewbox: dict[str, Any] | None = None,
    margin: float = DEFAULT_BOUNDS_MARGIN,
) -> dict[str, float]:
    """Place a segment midpoint label tightly near the clear midpoint, away from arcs and marks."""
    offset, _ = auto_place_segment_label_with_meta(
        points,
        segments,
        seg_index,
        polygons=polygons,
        angles=angles,
        occupied_boxes=occupied_boxes,
        viewbox=viewbox,
        margin=margin,
    )
    return offset


def _collect_angle_owning_polygons(
    points: Mapping[str, Mapping[str, Any]],
    polygons: list[dict[str, Any]],
    v_id: str,
    r1_id: str,
    r2_id: str,
    v_pt: Point2D,
    r1_pt: Point2D,
    r2_pt: Point2D,
    bx: float,
    by: float,
    *,
    segments: list[dict[str, Any]] | None = None,
) -> list[tuple[list[str], list[Point2D], Point2D]]:
    """Return ``(verts, poly_pts, centroid)`` for each closed polygon owning interior angle ``r1-v-r2``."""
    min_inc = min(vec_len(vec_sub(r1_pt, v_pt)), vec_len(vec_sub(r2_pt, v_pt)))
    probe_r = min(8.0, max(2.0, 0.2 * min_inc))
    probe_pt: Point2D = (v_pt[0] + bx * probe_r, v_pt[1] + by * probe_r)

    owning: list[tuple[list[str], list[Point2D], Point2D]] = []
    for poly in polygons:
        if not isinstance(poly, Mapping):
            continue
        verts_raw = poly.get("vertices")
        if not isinstance(verts_raw, list) or len(verts_raw) < 3:
            continue
        verts = [str(vid) for vid in verts_raw]
        if v_id not in verts or not all(vid in points for vid in verts):
            continue
        poly_pts = [(float(points[vid]["x"]), float(points[vid]["y"])) for vid in verts]
        is_owner = (r1_id in verts and r2_id in verts) or _point_in_polygon(probe_pt, poly_pts)
        if not is_owner:
            continue
        n = len(poly_pts)
        cent = (sum(p[0] for p in poly_pts) / n, sum(p[1] for p in poly_pts) / n)
        owning.append((verts, poly_pts, cent))

    # Also recognise an implicit triangle when segments close r1-r2 directly without a polygons entry.
    if not owning and segments:
        target_edge = frozenset((r1_id, r2_id))
        for seg in segments:
            if not isinstance(seg, Mapping):
                continue
            if frozenset((str(seg.get("from")), str(seg.get("to")))) == target_edge:
                verts = [v_id, r1_id, r2_id]
                poly_pts = [v_pt, r1_pt, r2_pt]
                cent = (
                    (v_pt[0] + r1_pt[0] + r2_pt[0]) / 3.0,
                    (v_pt[1] + r1_pt[1] + r2_pt[1]) / 3.0,
                )
                owning.append((verts, poly_pts, cent))
                break

    return owning


def _angle_label_anchored_in_corner(
    label_pt: Point2D,
    v_id: str,
    v_pt: Point2D,
    r1_pt: Point2D,
    r2_pt: Point2D,
    owning_polys: list[tuple[list[str], list[Point2D], Point2D]],
    *,
    max_edge_ratio: float = MAX_INTERIOR_ANGLE_LABEL_EDGE_RATIO,
    vertex_margin: float = 4.0,
    check_centroid: bool = True,
) -> bool:
    """Return True iff ``label_pt`` stays tightly anchored in its own polygon corner.

    Open ray wedges (``owning_polys == []``, such as intersecting straight lines or parallel
    transversals with no enclosing polygon) are unbounded and exempt from polygon-corner caps.
    """
    if not owning_polys:
        return True
    dist_own = vec_len(vec_sub(label_pt, v_pt))
    min_inc = min(vec_len(vec_sub(r1_pt, v_pt)), vec_len(vec_sub(r2_pt, v_pt)))
    if dist_own > max_edge_ratio * min_inc:
        return False
    if dist_own >= vec_len(vec_sub(label_pt, r1_pt)) - vertex_margin:
        return False
    if dist_own >= vec_len(vec_sub(label_pt, r2_pt)) - vertex_margin:
        return False
    for verts, poly_pts, poly_cent in owning_polys:
        for oid, opt in zip(verts, poly_pts, strict=True):
            if oid == v_id:
                continue
            if dist_own >= vec_len(vec_sub(label_pt, opt)) - vertex_margin:
                return False
        if check_centroid:
            d_v_cent = vec_len(vec_sub(v_pt, poly_cent))
            d_lbl_cent = vec_len(vec_sub(label_pt, poly_cent))
            if d_v_cent > 20.0 and d_lbl_cent < dist_own and dist_own > 0.28 * min_inc:
                return False
    return True


def resolve_angle_label_placement(spec: dict[str, Any]) -> dict[str, Any]:
    """Resolve angle labels with a 3-priority Jordan-curve-safe hierarchy.

    - Priority 1 (Wide/obtuse angles ``>= 42°``): Tight interior bisector placement anchored
      strictly inside its own vertex corner (``<= 0.36 * min_incident_len``, closer to its own
      vertex than to any other polygon vertex, and never drifting into the centroid).
    - Priority 2 (Large acute sectors): Deeper interior bisector callout with ``leaderTo``
      only when still tightly anchored near its own corner (``<= 0.42 * min_incident_len``).
    - Priority 3 (Exterior callout fallback): Exterior whitespace with a clear ``leaderTo``
      pointing directly into the angle's interior corner, ZERO non-incident or internal-diagonal
      crossings, at most ONE incident-ray crossing, and never inside an adjacent sub-triangle.
    """
    out = copy.deepcopy(spec)
    points: dict[str, dict[str, Any]] = out.get("points", {})
    segments: list[dict[str, Any]] = out.get("segments", [])
    polygons: list[dict[str, Any]] = out.get("polygons", [])
    angles: list[dict[str, Any]] = out.get("angles", [])
    view_box = out.get("viewBox") or {"width": 420, "height": 260}
    vb_w = float(view_box.get("width", 420))
    vb_h = float(view_box.get("height", 260))
    margin = DEFAULT_BOUNDS_MARGIN

    drawn_segs = [
        get_drawn_segment_endpoints(points, seg)
        for seg in segments
        if seg.get("from") in points and seg.get("to") in points
    ]
    poly_coords: list[list[Point2D]] = []
    for poly in polygons:
        verts = poly.get("vertices")
        if isinstance(verts, list) and len(verts) >= 3 and all(v in points for v in verts):
            poly_coords.append([(float(points[v]["x"]), float(points[v]["y"])) for v in verts])

    # Collect occupied AABBs tagged by owner angle index (None for vertex & segment labels).
    occupied_entries: list[tuple[int | None, AABB]] = []
    for pt in points.values():
        lbl = pt.get("label", "")
        if isinstance(lbl, str) and lbl.strip():
            off = pt.get("labelOffset") or {"dx": 0.0, "dy": 0.0}
            lx = float(pt["x"]) + float(off.get("dx", 0.0))
            ly = float(pt["y"]) + float(off.get("dy", 0.0))
            occupied_entries.append((None, estimate_label_aabb(lbl, lx, ly, font_size=LABEL_FONT_SIZE)))

    for seg in segments:
        seg_lbl = seg.get("label")
        if isinstance(seg_lbl, str) and seg_lbl.strip():
            if seg.get("from") in points and seg.get("to") in points:
                lx, ly = compute_segment_midpoint_label_position(points, seg)
                occupied_entries.append(
                    (None, estimate_label_aabb(seg_lbl, lx, ly, font_size=LABEL_FONT_SIZE))
                )

    for ang_idx, ang in enumerate(angles):
        sub_lbl = ang.get("subLabel")
        if isinstance(sub_lbl, str) and sub_lbl.strip():
            if ang.get("vertex") in points and ang.get("ray1") in points and ang.get("ray2") in points:
                sx, sy = compute_angle_sublabel_position(points, ang)
                occupied_entries.append(
                    (
                        ang_idx,
                        estimate_label_aabb(
                            sub_lbl, sx, sy, font_size=SUBLABEL_FONT_SIZE, padding=SUBLABEL_PADDING
                        ),
                    )
                )

    cx = sum(float(p["x"]) for p in points.values()) / max(1, len(points))
    cy = sum(float(p["y"]) for p in points.values()) / max(1, len(points))

    def _in_other_subtriangle(anchor_pt: Point2D, target_pt: Point2D) -> bool:
        for pcoords in poly_coords:
            if _point_in_polygon(anchor_pt, pcoords) and not _point_in_polygon(target_pt, pcoords):
                return True
        return False

    for ang_idx, ang in enumerate(angles):
        ang_lbl = ang.get("label")
        if not isinstance(ang_lbl, str) or not ang_lbl.strip():
            continue
        v_id, r1_id, r2_id = ang.get("vertex"), ang.get("ray1"), ang.get("ray2")
        if v_id not in points or r1_id not in points or r2_id not in points:
            continue

        v_pt = (float(points[v_id]["x"]), float(points[v_id]["y"]))
        r1_pt = (float(points[r1_id]["x"]), float(points[r1_id]["y"]))
        r2_pt = (float(points[r2_id]["x"]), float(points[r2_id]["y"]))
        min_inc_len = min(vec_len(vec_sub(r1_pt, v_pt)), vec_len(vec_sub(r2_pt, v_pt)))
        deg = compute_angle_degrees(v_pt, r1_pt, r2_pt)
        bx, by = bisector_unit_vector(v_pt, r1_pt, r2_pt)
        radius = float(ang.get("radius", 24.0))
        owning_polys = _collect_angle_owning_polygons(
            points,
            polygons,
            str(v_id),
            str(r1_id),
            str(r2_id),
            v_pt,
            r1_pt,
            r2_pt,
            bx,
            by,
            segments=segments,
        )

        # ------------------------------------------------------------------
        # Priority 1: Tight Corner Interior Placement (wide/obtuse angles >= 42°)
        # ------------------------------------------------------------------
        interior_placed = False
        kind = str(ang.get("kind") or "arc").strip().lower()
        arc_count = int(ang.get("arcCount", 0) or 0)
        marker = str(ang.get("marker") or "none").strip().lower()
        is_plain_no_arc = (kind == "arc") and (arc_count == 0) and (marker == "none")

        if deg >= NARROW_ANGLE_LEADER_THRESHOLD_DEG:
            raw_lr = ang.get("labelRadius")
            if is_plain_no_arc:
                # Option B plain angle label (arcCount=0): no arc stroke to clear, so tuck tightly
                # inside the vertex corner without ever drifting toward the triangle centroid.
                plain_lrs: list[float] = []
                if raw_lr is not None:
                    plain_lrs.append(float(raw_lr))
                for cand_lr in (
                    max(16.0, radius * 0.78),
                    max(18.0, radius * 0.90),
                    max(20.0, radius),
                    radius + 4.0,
                    radius + 8.0,
                    radius + 12.0,
                    radius + 16.0,
                    radius + 20.0,
                    radius + 24.0,
                ):
                    if cand_lr not in plain_lrs:
                        plain_lrs.append(cand_lr)

                for lr in plain_lrs:
                    lx, ly = v_pt[0] + bx * lr, v_pt[1] + by * lr
                    if not _angle_label_anchored_in_corner(
                        (lx, ly),
                        str(v_id),
                        v_pt,
                        r1_pt,
                        r2_pt,
                        owning_polys,
                        max_edge_ratio=MAX_INTERIOR_ANGLE_LABEL_EDGE_RATIO,
                        vertex_margin=4.0,
                        check_centroid=True,
                    ):
                        continue
                    box = estimate_label_aabb(ang_lbl, lx, ly, font_size=LABEL_FONT_SIZE)
                    vertex_clear = (lr >= 15.0) and (
                        not (
                            box[0] - 3.0 <= v_pt[0] <= box[2] + 3.0
                            and box[1] - 3.0 <= v_pt[1] <= box[3] + 3.0
                        )
                    )
                    if (
                        vertex_clear
                        and _box_in_bounds(box, vb_w, vb_h, margin)
                        and not any(segment_intersects_aabb(s1, s2, box) for s1, s2 in drawn_segs)
                        and not any(aabb_intersects(box, ob) for _, ob in occupied_entries)
                    ):
                        ang["labelRadius"] = _clean_coord(lr)
                        ang.pop("labelAnchor", None)
                        ang.pop("leaderTo", None)
                        occupied_entries.append((ang_idx, box))
                        interior_placed = True
                        break
            else:
                radius_candidates: list[float] = [radius]
                if kind == "arc" and radius > 14.0:
                    for step_r in (radius - 3.0, radius - 6.0, 14.0):
                        r_clamped = max(14.0, step_r)
                        if r_clamped not in radius_candidates:
                            radius_candidates.append(r_clamped)

                for r_try in radius_candidates:
                    lr_list: list[float] = [r_try + 10.0, r_try + 13.0, r_try + 16.0]
                    if r_try == radius and raw_lr is not None:
                        lr_list.insert(0, float(raw_lr))
                    lr_list.extend((r_try + 20.0, r_try + 24.0))

                    for lr in lr_list:
                        lx, ly = v_pt[0] + bx * lr, v_pt[1] + by * lr
                        if not _angle_label_anchored_in_corner(
                            (lx, ly),
                            str(v_id),
                            v_pt,
                            r1_pt,
                            r2_pt,
                            owning_polys,
                            max_edge_ratio=MAX_INTERIOR_ANGLE_LABEL_EDGE_RATIO,
                            vertex_margin=4.0,
                            check_centroid=True,
                        ):
                            continue
                        box = estimate_label_aabb(ang_lbl, lx, ly, font_size=LABEL_FONT_SIZE)
                        arc_region_clear = (lr >= r_try + 9.5) and (
                            not (box[0] <= v_pt[0] <= box[2] and box[1] <= v_pt[1] <= box[3])
                        )
                        if (
                            arc_region_clear
                            and _box_in_bounds(box, vb_w, vb_h, margin)
                            and not any(segment_intersects_aabb(s1, s2, box) for s1, s2 in drawn_segs)
                            and not any(aabb_intersects(box, ob) for _, ob in occupied_entries)
                        ):
                            ang["radius"] = _clean_coord(r_try)
                            ang["labelRadius"] = _clean_coord(lr)
                            ang.pop("labelAnchor", None)
                            ang.pop("leaderTo", None)
                            occupied_entries.append((ang_idx, box))
                            interior_placed = True
                            break
                    if interior_placed:
                        break

        if interior_placed:
            continue

        # Prepare leader target directly inside the angle's interior corner and Jordan-curve partition.
        leader_target_r = max(10.0, min(0.68 * radius, 0.24 * min_inc_len))
        leader_target = (
            v_pt[0] + bx * leader_target_r,
            v_pt[1] + by * leader_target_r,
        )
        bisector_deg = rad_to_deg(math.atan2(by, bx))
        forbidden_segs, incident_segs = _classify_segments_for_angle(points, segments, polygons, ang)

        # ------------------------------------------------------------------
        # Priority 2: Deeper Interior Bisector Callout (large corners only)
        # ------------------------------------------------------------------
        best_p2_score = -1e18
        best_p2_anchor: Point2D | None = None
        best_p2_box: AABB | None = None

        p2_deltas = (0.0, 5.0, -5.0, 9.0, -9.0, 12.0, -12.0)
        p2_radii = (
            radius + 22.0,
            radius + 27.0,
            radius + 32.0,
            radius + 38.0,
            radius + 44.0,
            radius + 50.0,
            radius + 54.0,
        )
        for delta_deg in p2_deltas:
            cand_rad = deg_to_rad(bisector_deg + delta_deg)
            ux, uy = math.cos(cand_rad), math.sin(cand_rad)
            for cand_r in p2_radii:
                ax = v_pt[0] + ux * cand_r
                ay = v_pt[1] + uy * cand_r
                anchor_pt = (ax, ay)
                if not _point_in_angle_sector(anchor_pt, v_pt, r1_pt, r2_pt, deg):
                    continue
                if not _angle_label_anchored_in_corner(
                    anchor_pt,
                    str(v_id),
                    v_pt,
                    r1_pt,
                    r2_pt,
                    owning_polys,
                    max_edge_ratio=MAX_INTERIOR_CALLOUT_EDGE_RATIO,
                    vertex_margin=4.0,
                    check_centroid=True,
                ):
                    continue
                cbox = estimate_label_aabb(ang_lbl, ax, ay, font_size=LABEL_FONT_SIZE)
                if not _box_in_bounds(cbox, vb_w, vb_h, margin):
                    continue
                if any(segment_intersects_aabb(s1, s2, cbox) for s1, s2 in drawn_segs):
                    continue
                if any(aabb_intersects(cbox, ob) for _, ob in occupied_entries):
                    continue
                if _in_other_subtriangle(anchor_pt, leader_target):
                    continue
                if point_to_segment_distance(v_pt, leader_target, anchor_pt) < 4.0:
                    continue
                # Priority 2 requires ZERO crossings with ANY segment and ZERO label crossings.
                if any(
                    _segments_intersect_or_graze(leader_target, anchor_pt, s1, s2, tol=1.0)
                    for s1, s2 in drawn_segs
                ):
                    continue
                if any(
                    segment_intersects_aabb(leader_target, anchor_pt, ob)
                    for owner, ob in occupied_entries
                    if owner != ang_idx
                ):
                    continue

                leader_dist = vec_len(vec_sub(anchor_pt, leader_target))
                if leader_dist < 10.0:
                    continue
                min_clearance = min(
                    (point_to_segment_distance(anchor_pt, s1, s2) for s1, s2 in drawn_segs),
                    default=30.0,
                )
                score = -leader_dist * 1.3 - abs(delta_deg) * 1.4 + min(min_clearance, 24.0) * 1.2
                if score > best_p2_score:
                    best_p2_score = score
                    best_p2_anchor = anchor_pt
                    best_p2_box = cbox

        if best_p2_anchor is not None and best_p2_box is not None:
            ang["labelAnchor"] = {
                "x": _clean_coord(best_p2_anchor[0]),
                "y": _clean_coord(best_p2_anchor[1]),
            }
            ang["leaderTo"] = {
                "x": _clean_coord(leader_target[0]),
                "y": _clean_coord(leader_target[1]),
            }
            occupied_entries.append((ang_idx, best_p2_box))
            continue

        # ------------------------------------------------------------------
        # Priority 3: Exterior Callout Fallback (strict crossing rules)
        # ------------------------------------------------------------------
        if owning_polys:
            local_cx = sum(cent[0] for _, _, cent in owning_polys) / len(owning_polys)
            local_cy = sum(cent[1] for _, _, cent in owning_polys) / len(owning_polys)
        else:
            local_cx, local_cy = cx, cy
        out_vec = vec_sub(v_pt, (local_cx, local_cy))
        out_len = vec_len(out_vec)
        out_unit = (out_vec[0] / out_len, out_vec[1] / out_len) if out_len > 1e-6 else (-bx, -by)

        angle_offsets = (
            0.0,
            10.0, -10.0,
            20.0, -20.0,
            30.0, -30.0,
            40.0, -40.0,
            50.0, -50.0,
            60.0, -60.0,
            70.0, -70.0,
            80.0, -80.0,
            90.0, -90.0,
            100.0, -100.0,
            110.0, -110.0,
            120.0, -120.0,
            130.0, -130.0,
            140.0, -140.0,
            150.0, -150.0,
            160.0, -160.0,
            170.0, -170.0,
            180.0,
        )
        radii = (
            radius + 14.0,
            radius + 18.0,
            radius + 24.0,
            radius + 31.0,
            radius + 38.0,
            radius + 46.0,
            radius + 54.0,
            radius + 64.0,
            radius + 76.0,
            radius + 88.0,
        )

        best_score = -1e18
        best_anchor: Point2D | None = None
        best_box: AABB | None = None

        for delta_deg in angle_offsets:
            cand_rad = deg_to_rad(bisector_deg + delta_deg)
            ux, uy = math.cos(cand_rad), math.sin(cand_rad)
            outward_bonus = (ux * out_unit[0] + uy * out_unit[1]) * 18.0

            for cand_r in radii:
                ax = v_pt[0] + ux * cand_r
                ay = v_pt[1] + uy * cand_r
                anchor_pt = (ax, ay)
                cbox = estimate_label_aabb(ang_lbl, ax, ay, font_size=LABEL_FONT_SIZE)
                if not _box_in_bounds(cbox, vb_w, vb_h, margin):
                    continue
                if any(segment_intersects_aabb(s1, s2, cbox) for s1, s2 in drawn_segs):
                    continue
                if any(aabb_intersects(cbox, ob) for _, ob in occupied_entries):
                    continue
                if _in_other_subtriangle(anchor_pt, leader_target):
                    continue
                # Never dump a Priority 3 fallback label deep inside its own polygon's centroid.
                if owning_polys and any(
                    _point_in_polygon(anchor_pt, ppts) for _, ppts, _ in owning_polys
                ):
                    if not _angle_label_anchored_in_corner(
                        anchor_pt,
                        str(v_id),
                        v_pt,
                        r1_pt,
                        r2_pt,
                        owning_polys,
                        max_edge_ratio=MAX_INTERIOR_CALLOUT_EDGE_RATIO,
                        vertex_margin=4.0,
                        check_centroid=True,
                    ):
                        continue
                if point_to_segment_distance(v_pt, leader_target, anchor_pt) < 4.0:
                    continue

                leader_dist = vec_len(vec_sub(anchor_pt, leader_target))
                if leader_dist < 12.0 or leader_dist > 130.0:
                    continue

                # Hard ban: ZERO intersections or grazes with non-incident segments or internal diagonals.
                if any(
                    _segments_intersect_or_graze(leader_target, anchor_pt, s1, s2, tol=1.0)
                    for _, s1, s2 in forbidden_segs
                ):
                    continue

                # Hard ban: ZERO intersections with any vertex, segment, or other angle label AABB.
                if any(
                    segment_intersects_aabb(leader_target, anchor_pt, ob)
                    for owner, ob in occupied_entries
                    if owner != ang_idx
                ):
                    continue

                incident_crossings = sum(
                    1
                    for _, s1, s2 in incident_segs
                    if _segments_properly_intersect(leader_target, anchor_pt, s1, s2)
                )
                # Hard cap: at most ONE intersection with the angle's own incident rays.
                if incident_crossings > 1:
                    continue

                min_clearance = min(
                    (point_to_segment_distance(anchor_pt, s1, s2) for s1, s2 in drawn_segs),
                    default=30.0,
                )

                # Strongly prefer 0 incident-ray crossings over 1 (500 pt gap).
                score = (
                    -leader_dist * 1.4
                    - incident_crossings * 500.0
                    + outward_bonus
                    + min(min_clearance, 24.0) * 1.1
                )
                if score > best_score:
                    best_score = score
                    best_anchor = anchor_pt
                    best_box = cbox

        if best_anchor is not None and best_box is not None:
            ang["labelAnchor"] = {
                "x": _clean_coord(best_anchor[0]),
                "y": _clean_coord(best_anchor[1]),
            }
            ang["leaderTo"] = {
                "x": _clean_coord(leader_target[0]),
                "y": _clean_coord(leader_target[1]),
            }
            occupied_entries.append((ang_idx, best_box))
        else:
            # No collision-free candidate found in current layout; leave for validator/rejection sampler.
            lx, ly = compute_angle_label_position(points, ang)
            occupied_entries.append(
                (ang_idx, estimate_label_aabb(ang_lbl, lx, ly, font_size=LABEL_FONT_SIZE))
            )

    return out


# ---------------------------------------------------------------------------
# 3. Deterministic Validator (Bounds, Degeneracy, AABB Collisions, Chevrons, Dots)
# ---------------------------------------------------------------------------


def _is_finite_number(value: Any) -> bool:
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(float(value))
    )


def _check_point_in_bounds(
    x: float,
    y: float,
    width: float,
    height: float,
    margin: float,
    item_desc: str,
    errors: list[str],
) -> None:
    if x < margin or x > width - margin or y < margin or y > height - margin:
        errors.append(
            f"Bounds violation for {item_desc}: ({x:.1f}, {y:.1f}) outside "
            f"[{margin:.0f}, {width - margin:.0f}] x [{margin:.0f}, {height - margin:.0f}]."
        )


def _check_aabb_in_bounds(
    box: AABB,
    width: float,
    height: float,
    margin: float,
    item_desc: str,
    errors: list[str],
) -> None:
    if not _box_in_bounds(box, width, height, margin):
        errors.append(
            f"Bounds violation for {item_desc}: AABB "
            f"[{box[0]:.1f}, {box[1]:.1f}, {box[2]:.1f}, {box[3]:.1f}] outside "
            f"[{margin:.0f}, {width - margin:.0f}] x [{margin:.0f}, {height - margin:.0f}]."
        )


_ANGLE_NUMERIC_DEG_RE = re.compile(
    r"^\s*(\d+(?:[.,]\d+)?)\s*(?:°|\^\s*\{\s*\\circ\s*\}|\^\s*\\circ)\s*$"
)


def _parse_angle_numeric_degrees(label: str | None) -> float | None:
    """Return numeric degree value from an angle label like '52°' or '128,6°', or None."""
    if not isinstance(label, str) or not label.strip():
        return None
    match = _ANGLE_NUMERIC_DEG_RE.match(label)
    if not match:
        return None
    try:
        return float(match.group(1).replace(",", "."))
    except ValueError:
        return None


def _normalise_symbolic_angle_label(label: str | None) -> str:
    """Normalise a non-empty symbolic angle label for syntactic equality checks."""
    if not isinstance(label, str) or not label.strip():
        return ""
    cleaned = label.strip().replace("$", "")
    cleaned = re.sub(r"\^\s*\{\s*\\circ\s*\}|\^\s*\\circ", "°", cleaned)
    return re.sub(r"\s+", "", cleaned)


def validate_unequal_angle_markings(spec: Mapping[str, Any]) -> list[str]:
    """Guard 2 (Option B): Flag unequal/ungrouped angles that draw arcs or share markers.

    Plain angle labels with ``arcCount == 0`` (and ``marker`` absent or ``'none'``) are valid
    on standalone and unequal angles. Identical arc counts (``1``, ``2``, ``3``), dots, or
    crosses are strictly reserved for genuinely equal angle groups (paired via an explicit
    ``equalGroup`` or provably identical numeric/drawn equal measure across >= 2 angles).
    """
    if not isinstance(spec, Mapping):
        return []
    points = spec.get("points")
    angles = spec.get("angles")
    if not isinstance(points, Mapping) or not isinstance(angles, list) or not angles:
        return []

    marked: list[dict[str, Any]] = []
    by_equal_group: dict[str, list[dict[str, Any]]] = {}

    for idx, ang in enumerate(angles):
        if not isinstance(ang, Mapping):
            continue
        kind = str(ang.get("kind") or "arc").strip().lower()
        if kind == "right":
            continue
        raw_arc = ang.get("arcCount", 0)
        if isinstance(raw_arc, bool) or not isinstance(raw_arc, (int, float)):
            continue
        arc_count = int(raw_arc)
        marker = str(ang.get("marker") or "none").strip().lower()
        equal_group = str(ang.get("equalGroup") or "").strip()
        has_mark = (arc_count >= 1) or (marker in {"dot", "cross"})
        if not has_mark and not equal_group:
            continue

        v_id, r1_id, r2_id = ang.get("vertex"), ang.get("ray1"), ang.get("ray2")
        deg: float | None = None
        if (
            isinstance(v_id, str)
            and isinstance(r1_id, str)
            and isinstance(r2_id, str)
            and v_id in points
            and r1_id in points
            and r2_id in points
        ):
            vp, r1p, r2p = points[v_id], points[r1_id], points[r2_id]
            if (
                isinstance(vp, Mapping)
                and isinstance(r1p, Mapping)
                and isinstance(r2p, Mapping)
                and _is_finite_number(vp.get("x"))
                and _is_finite_number(vp.get("y"))
                and _is_finite_number(r1p.get("x"))
                and _is_finite_number(r1p.get("y"))
                and _is_finite_number(r2p.get("x"))
                and _is_finite_number(r2p.get("y"))
            ):
                deg = compute_angle_degrees(
                    (float(vp["x"]), float(vp["y"])),
                    (float(r1p["x"]), float(r1p["y"])),
                    (float(r2p["x"]), float(r2p["y"])),
                )

        raw_label = ang.get("label") if isinstance(ang.get("label"), str) else ""
        raw_label = raw_label.strip()
        num_val = _parse_angle_numeric_degrees(raw_label)
        norm_sym = _normalise_symbolic_angle_label(raw_label)
        ang_id = str(ang.get("id") or f"angle[{idx}]@{v_id}")
        desc = raw_label if raw_label else (f"{deg:.1f}°" if deg is not None else "<unlabelled>")
        entry = {
            "idx": idx,
            "tag": ang_id,
            "sig": (arc_count, marker),
            "arc_count": arc_count,
            "marker": marker,
            "raw_label": raw_label,
            "num_val": num_val,
            "norm_sym": norm_sym,
            "equal_group": equal_group,
            "deg": deg,
            "desc": desc,
        }
        if equal_group:
            by_equal_group.setdefault(equal_group, []).append(entry)
        if has_mark:
            marked.append(entry)

    errors: list[str] = []
    flagged_pairs: set[tuple[int, int]] = set()
    flagged_singles: set[int] = set()

    # Check 0: Explicit equalGroup consistency (at least 2 members, matching arcCount/marker, matching measures).
    for group_name, members in by_equal_group.items():
        if len(members) < 2:
            m = members[0]
            flagged_singles.add(m["idx"])
            errors.append(
                f"Unequal angle markings violation (Option B): {m['tag']} ({m['desc']}) declares "
                f"equalGroup={group_name!r} alone without an equal partner. Use arcCount=0 for "
                "standalone angles or pair equal angles in the same equalGroup."
            )
            continue
        sigs = {m["sig"] for m in members}
        if len(sigs) > 1:
            errors.append(
                f"Unequal angle markings violation: equalGroup={group_name!r} mixes inconsistent "
                f"angle markings {sorted(sigs)} across {[m['tag'] for m in members]}."
            )
        for i in range(len(members)):
            for j in range(i + 1, len(members)):
                a, b = members[i], members[j]
                num_clash = (
                    a["num_val"] is not None
                    and b["num_val"] is not None
                    and abs(a["num_val"] - b["num_val"]) > 0.5
                )
                deg_clash = (
                    a["deg"] is not None
                    and b["deg"] is not None
                    and abs(a["deg"] - b["deg"]) > 2.5
                )
                if num_clash or deg_clash:
                    pair_key = (min(a["idx"], b["idx"]), max(a["idx"], b["idx"]))
                    if pair_key not in flagged_pairs:
                        flagged_pairs.add(pair_key)
                        errors.append(
                            f"Unequal angle markings violation: {a['tag']} ({a['desc']}) and "
                            f"{b['tag']} ({b['desc']}) share equalGroup={group_name!r} but have "
                            "unequal measures."
                        )

    if not marked:
        return errors

    def _angles_equal(a: dict[str, Any], b: dict[str, Any]) -> bool:
        if a["equal_group"] or b["equal_group"]:
            if a["equal_group"] != b["equal_group"]:
                return False
            if (
                a["num_val"] is not None
                and b["num_val"] is not None
                and abs(a["num_val"] - b["num_val"]) > 0.5
            ):
                return False
            if a["deg"] is not None and b["deg"] is not None and abs(a["deg"] - b["deg"]) > 2.5:
                return False
            return True
        if a["num_val"] is not None and b["num_val"] is not None:
            return abs(a["num_val"] - b["num_val"]) <= 0.5
        if a["norm_sym"] and b["norm_sym"] and a["norm_sym"] == b["norm_sym"]:
            if a["deg"] is not None and b["deg"] is not None and abs(a["deg"] - b["deg"]) > 2.5:
                return False
            return True
        if not a["raw_label"] and not b["raw_label"]:
            if a["deg"] is not None and b["deg"] is not None:
                return abs(a["deg"] - b["deg"]) <= 2.0
            return False
        return False

    by_sig: dict[tuple[int, str], list[dict[str, Any]]] = {}
    for item in marked:
        by_sig.setdefault(item["sig"], []).append(item)

    valid_equal_sigs: set[tuple[int, str]] = set()

    # Check A: Same non-zero arcCount or marker must form a genuine equal group of >= 2 angles.
    for sig, members in by_sig.items():
        if len(members) == 1:
            m = members[0]
            if m["idx"] not in flagged_singles:
                flagged_singles.add(m["idx"])
                errors.append(
                    f"Unequal angle markings violation (Option B): standalone angle {m['tag']} "
                    f"({m['desc']}) draws mark (arcCount={sig[0]}, marker={sig[1]!r}) without an "
                    "equal-angle partner or equalGroup. Use arcCount=0 for standalone/unequal angles."
                )
            continue
        all_equal = True
        for i in range(len(members)):
            for j in range(i + 1, len(members)):
                a, b = members[i], members[j]
                if not _angles_equal(a, b):
                    all_equal = False
                    pair_key = (min(a["idx"], b["idx"]), max(a["idx"], b["idx"]))
                    if pair_key not in flagged_pairs:
                        flagged_pairs.add(pair_key)
                        errors.append(
                            f"Unequal angle markings violation: {a['tag']} ({a['desc']}) and "
                            f"{b['tag']} ({b['desc']}) have unequal/ungrouped measures but share "
                            f"identical mark (arcCount={sig[0]}, marker={sig[1]!r}). "
                            "Use arcCount=0 for plain angle labels on unequal angles."
                        )
        if all_equal:
            valid_equal_sigs.add(sig)

    # Check B (Option B): Multiple unequal angles drawing arcs outside valid equal-angle groups.
    arc_marked = [m for m in marked if m["arc_count"] >= 1]
    if len(arc_marked) >= 2:
        for i in range(len(arc_marked)):
            a = arc_marked[i]
            if a["sig"] in valid_equal_sigs:
                continue
            for j in range(len(arc_marked)):
                if i == j:
                    continue
                b = arc_marked[j]
                if a["sig"] == b["sig"] or _angles_equal(a, b):
                    continue
                pair_key = (min(a["idx"], b["idx"]), max(a["idx"], b["idx"]))
                if pair_key not in flagged_pairs:
                    flagged_pairs.add(pair_key)
                    errors.append(
                        f"Unequal angle markings violation (Option B): {a['tag']} ({a['desc']}, "
                        f"arcCount={a['arc_count']}) and {b['tag']} ({b['desc']}, "
                        f"arcCount={b['arc_count']}) have unequal/ungrouped measures yet both draw "
                        "arcs. Use arcCount=0 for plain labels on unequal angles; reserve arcs "
                        "strictly for equal angle groups."
                    )

    return errors


def validate_internal_diagonal_label_placement(spec: Mapping[str, Any]) -> list[str]:
    """Guard 3: Flag any internal diagonal/half-diagonal label closer to an outer edge than its diagonal."""
    if not isinstance(spec, Mapping):
        return []
    points_raw = spec.get("points")
    segments = spec.get("segments")
    polygons = spec.get("polygons") or []
    if not isinstance(points_raw, Mapping) or not isinstance(segments, list) or not segments:
        return []

    valid_points: dict[str, dict[str, Any]] = {}
    for pid, pt in points_raw.items():
        if isinstance(pt, Mapping) and _is_finite_number(pt.get("x")) and _is_finite_number(pt.get("y")):
            valid_points[str(pid)] = dict(pt)
    if not valid_points:
        return []

    outer_edges, internal_indices = _get_outer_edges_and_internal_indices(
        valid_points,
        [s for s in segments if isinstance(s, dict)],
        [p for p in polygons if isinstance(p, dict)] if isinstance(polygons, list) else [],
    )
    if not outer_edges:
        return []

    errors: list[str] = []
    for idx in sorted(internal_indices):
        seg = segments[idx]
        if not isinstance(seg, Mapping):
            continue
        seg_label = seg.get("label")
        if not isinstance(seg_label, str) or not seg_label.strip():
            continue
        p_from, p_to = seg.get("from"), seg.get("to")
        if p_from not in valid_points or p_to not in valid_points:
            continue
        a_pt = (float(valid_points[p_from]["x"]), float(valid_points[p_from]["y"]))
        b_pt = (float(valid_points[p_to]["x"]), float(valid_points[p_to]["y"]))
        label_pt = compute_segment_midpoint_label_position(valid_points, dict(seg))
        dist_own = point_to_segment_distance(label_pt, a_pt, b_pt)

        nearest_edge_name = ""
        min_outer_dist = float("inf")
        for edge_name, e1, e2, _ in outer_edges:
            d_outer = point_to_segment_distance(label_pt, e1, e2)
            if d_outer < min_outer_dist:
                min_outer_dist = d_outer
                nearest_edge_name = edge_name

        if min_outer_dist < dist_own - 1e-6:
            errors.append(
                f"Internal diagonal label placement violation: label {seg_label!r} on diagonal "
                f"'{p_from}-{p_to}' at ({label_pt[0]:.1f}, {label_pt[1]:.1f}) is closer to outer "
                f"edge '{nearest_edge_name}' ({min_outer_dist:.1f} px) than to its own diagonal "
                f"({dist_own:.1f} px)."
            )

    return errors


def validate_diagram_spec(
    spec: dict[str, Any],
    *,
    margin: float = DEFAULT_BOUNDS_MARGIN,
    min_segment_length: float = MIN_SEGMENT_LENGTH,
    check_angle_markings: bool = False,
    check_diagonal_labels: bool = False,
    strict_audit: bool = False,
) -> list[str]:
    """Validate a ``diagram_spec`` dict and return human-readable error strings (``[]`` = PASS)."""
    errors: list[str] = []
    if not isinstance(spec, dict):
        return ["diagram_spec must be a dict."]

    for key in REQUIRED_TOP_LEVEL_KEYS:
        if key not in spec:
            errors.append(f"Missing required top-level key '{key}'.")

    if spec.get("version") != DIAGRAM_SPEC_VERSION:
        errors.append(
            f"Unsupported diagram_spec version {spec.get('version')!r}; expected '{DIAGRAM_SPEC_VERSION}'."
        )
    if spec.get("kind") != DIAGRAM_SPEC_KIND:
        errors.append(
            f"Unsupported diagram_spec kind {spec.get('kind')!r}; expected '{DIAGRAM_SPEC_KIND}'."
        )
    alt_text = spec.get("altText")
    if not isinstance(alt_text, str) or not alt_text.strip():
        errors.append("altText must be a non-empty string.")

    view_box = spec.get("viewBox")
    width = 0.0
    height = 0.0
    has_valid_viewbox = False
    if isinstance(view_box, dict):
        raw_w = view_box.get("width")
        raw_h = view_box.get("height")
        if _is_finite_number(raw_w) and _is_finite_number(raw_h):
            width = float(raw_w)
            height = float(raw_h)
            if width <= 2.0 * margin or height <= 2.0 * margin:
                errors.append(f"viewBox ({width}x{height}) is too small for margin {margin}.")
            else:
                has_valid_viewbox = True
        else:
            errors.append("viewBox must contain finite numeric 'width' and 'height'.")
    else:
        errors.append("viewBox must be a dict with 'width' and 'height'.")

    raw_dots = spec.get("dots")
    has_non_empty_dots = False
    if raw_dots is not None:
        if not isinstance(raw_dots, list):
            errors.append("dots must be a list.")
        else:
            has_non_empty_dots = len(raw_dots) > 0
            for idx, dot in enumerate(raw_dots):
                if not isinstance(dot, dict):
                    errors.append(f"Dot[{idx}] must be a dict.")
                    continue
                dx_val, dy_val = dot.get("x"), dot.get("y")
                if not (_is_finite_number(dx_val) and _is_finite_number(dy_val)):
                    errors.append(f"Dot[{idx}] has non-numeric coordinates.")
                    continue
                raw_r = dot.get("r", DOT_DEFAULT_RADIUS)
                if raw_r is None:
                    raw_r = DOT_DEFAULT_RADIUS
                if not _is_finite_number(raw_r) or float(raw_r) <= 0.0:
                    errors.append(f"Dot[{idx}] optional 'r' must be a finite number > 0.")
                    continue
                for style_key in ("fill", "stroke"):
                    style_val = dot.get(style_key)
                    if style_val is not None and (
                        not isinstance(style_val, str) or not style_val.strip()
                    ):
                        errors.append(
                            f"Dot[{idx}] optional '{style_key}' must be a non-empty string."
                        )
                if has_valid_viewbox:
                    fx_d, fy_d, rad_d = float(dx_val), float(dy_val), float(raw_r)
                    dot_box: AABB = (fx_d - rad_d, fy_d - rad_d, fx_d + rad_d, fy_d + rad_d)
                    _check_aabb_in_bounds(
                        dot_box,
                        width,
                        height,
                        DOT_BOUNDS_MARGIN,
                        f"dot[{idx}]",
                        errors,
                    )

    points = spec.get("points")
    valid_points: dict[str, dict[str, Any]] = {}
    all_label_boxes: list[tuple[int | None, str, AABB]] = []
    # (tag, box, exempt_segment_index_or_None) for vertex, segment, angle, and caption labels
    segment_clear_boxes: list[tuple[str, AABB, int | None]] = []

    if not isinstance(points, dict) or (not points and not has_non_empty_dots):
        errors.append("points must be a non-empty dict.")
    else:
        for pid, pt in points.items():
            if not isinstance(pt, dict):
                errors.append(f"Point '{pid}' must be a dict.")
                continue
            px, py = pt.get("x"), pt.get("y")
            if not (_is_finite_number(px) and _is_finite_number(py)):
                errors.append(f"Point '{pid}' has non-numeric coordinates.")
                continue
            valid_points[pid] = pt
            fx, fy = float(px), float(py)
            if has_valid_viewbox:
                _check_point_in_bounds(fx, fy, width, height, margin, f"vertex '{pid}'", errors)

            raw_hide_label = pt.get("hideLabel")
            if raw_hide_label is not None and not isinstance(raw_hide_label, bool):
                errors.append(f"Point '{pid}' optional 'hideLabel' must be a boolean.")
            hide_label = raw_hide_label is True

            label = pt.get("label", "")
            if not isinstance(label, str):
                errors.append(f"Point '{pid}' label must be a string.")
                continue
            offset = pt.get("labelOffset")
            if offset is None and hide_label:
                offset = {"dx": 0.0, "dy": 0.0}
            if not isinstance(offset, dict) or not (
                _is_finite_number(offset.get("dx")) and _is_finite_number(offset.get("dy"))
            ):
                errors.append(f"Point '{pid}' must have numeric labelOffset {{dx, dy}}.")
                continue

            if not hide_label and label.strip():
                lx = fx + float(offset["dx"])
                ly = fy + float(offset["dy"])
                box = estimate_label_aabb(label, lx, ly, font_size=LABEL_FONT_SIZE)
                tag = f"vertex:{pid}:{label!r}"
                if has_valid_viewbox:
                    _check_aabb_in_bounds(
                        box, width, height, margin, f"vertex label '{pid}' ({label!r})", errors
                    )
                all_label_boxes.append((None, tag, box))
                segment_clear_boxes.append((tag, box, None))

    raw_captions = spec.get("captions")
    if raw_captions is not None:
        if not isinstance(raw_captions, list):
            errors.append("captions must be a list.")
        else:
            for idx, cap in enumerate(raw_captions):
                if not isinstance(cap, dict):
                    errors.append(f"Caption[{idx}] must be a dict.")
                    continue
                cx_val, cy_val = cap.get("x"), cap.get("y")
                if not (_is_finite_number(cx_val) and _is_finite_number(cy_val)):
                    errors.append(f"Caption[{idx}] has non-numeric coordinates.")
                    continue
                cap_text = cap.get("text")
                if not isinstance(cap_text, str) or not cap_text.strip():
                    errors.append(f"Caption[{idx}] text must be a non-empty string.")
                    continue
                raw_fs = cap.get("fontSize", LABEL_FONT_SIZE)
                if raw_fs is None:
                    raw_fs = LABEL_FONT_SIZE
                if not _is_finite_number(raw_fs) or float(raw_fs) <= 0.0:
                    errors.append(f"Caption[{idx}] optional 'fontSize' must be a finite number > 0.")
                    continue
                cap_box = estimate_label_aabb(
                    cap_text.strip(),
                    float(cx_val),
                    float(cy_val),
                    font_size=float(raw_fs),
                )
                cap_tag = f"caption:{idx}:{cap_text!r}"
                if has_valid_viewbox:
                    _check_aabb_in_bounds(
                        cap_box,
                        width,
                        height,
                        CAPTION_BOUNDS_MARGIN,
                        f"caption[{idx}] ({cap_text!r})",
                        errors,
                    )
                all_label_boxes.append((None, cap_tag, cap_box))
                segment_clear_boxes.append((cap_tag, cap_box, None))

    segments = spec.get("segments")
    if not isinstance(segments, list):
        errors.append("segments must be a list.")
        segments = []

    raw_polygons_for_diag = spec.get("polygons", [])
    _, diag_internal_indices = _get_outer_edges_and_internal_indices(
        valid_points,
        [s for s in segments if isinstance(s, dict)],
        [p for p in raw_polygons_for_diag if isinstance(p, dict)]
        if isinstance(raw_polygons_for_diag, list)
        else [],
    )

    drawn_segments: list[tuple[int, str, Point2D, Point2D]] = []
    parallel_groups: dict[int, list[tuple[str, Point2D]]] = {1: [], 2: []}

    for idx, seg in enumerate(segments):
        if not isinstance(seg, dict):
            errors.append(f"Segment[{idx}] must be a dict.")
            continue
        seg_id = seg.get("id")
        if seg_id is not None and (not isinstance(seg_id, str) or not seg_id.strip()):
            errors.append(f"Segment[{idx}] optional 'id' must be a non-empty string.")
        p_from = seg.get("from")
        p_to = seg.get("to")
        if p_from not in valid_points:
            errors.append(f"Segment[{idx}] references unknown 'from' point {p_from!r}.")
            continue
        if p_to not in valid_points:
            errors.append(f"Segment[{idx}] references unknown 'to' point {p_to!r}.")
            continue
        if p_from == p_to:
            errors.append(f"Segment[{idx}] connects point '{p_from}' to itself.")
            continue

        style = seg.get("style", "solid")
        if style not in VALID_SEGMENT_STYLES:
            errors.append(f"Segment[{idx}] has invalid style {style!r}.")
        arrows = seg.get("arrows", "none")
        if arrows not in VALID_SEGMENT_ARROWS:
            errors.append(f"Segment[{idx}] has invalid arrows {arrows!r}.")
        parallel_marks = seg.get("parallelMarks", 0)
        if parallel_marks not in VALID_PARALLEL_MARKS:
            errors.append(f"Segment[{idx}] has invalid parallelMarks {parallel_marks!r}.")
        if seg.get("tickMarks", 0) not in VALID_TICK_MARKS:
            errors.append(f"Segment[{idx}] has invalid tickMarks {seg.get('tickMarks')!r}.")

        # Arrowhead Dot Hygiene Guard.
        if arrows in {"start", "both"} and valid_points[p_from].get("showDot", True) is not False:
            errors.append(
                f"Arrowhead dot violation: point '{p_from}' on segment '{p_from}-{p_to}' "
                f"has arrows={arrows!r} but showDot is not False."
            )
        if arrows in {"end", "both"} and valid_points[p_to].get("showDot", True) is not False:
            errors.append(
                f"Arrowhead dot violation: point '{p_to}' on segment '{p_from}-{p_to}' "
                f"has arrows={arrows!r} but showDot is not False."
            )

        x1, y1 = float(valid_points[p_from]["x"]), float(valid_points[p_from]["y"])
        x2, y2 = float(valid_points[p_to]["x"]), float(valid_points[p_to]["y"])
        length = math.hypot(x2 - x1, y2 - y1)
        if length < min_segment_length:
            errors.append(
                f"Degenerate segment '{p_from}-{p_to}': length {length:.1f} px < {min_segment_length:.0f} px."
            )
            continue

        ext_start = seg.get("extendStart", 0.0)
        ext_end = seg.get("extendEnd", 0.0)
        if not (_is_finite_number(ext_start) and _is_finite_number(ext_end)):
            errors.append(f"Segment[{idx}] has non-numeric extendStart/extendEnd.")
        else:
            start_pt, end_pt = get_drawn_segment_endpoints(valid_points, seg)
            drawn_segments.append((idx, f"{p_from}-{p_to}", start_pt, end_pt))
            if has_valid_viewbox:
                if float(ext_start) != 0.0:
                    _check_point_in_bounds(
                        start_pt[0],
                        start_pt[1],
                        width,
                        height,
                        margin,
                        f"extended start of segment '{p_from}-{p_to}'",
                        errors,
                    )
                if float(ext_end) != 0.0:
                    _check_point_in_bounds(
                        end_pt[0],
                        end_pt[1],
                        width,
                        height,
                        margin,
                        f"extended end of segment '{p_from}-{p_to}'",
                        errors,
                    )

        if parallel_marks in (1, 2):
            u_seg = vec_unit((x2 - x1, y2 - y1))
            parallel_groups[parallel_marks].append((f"{p_from}-{p_to}", u_seg))

        for mark_t_key in ("parallelMarkT", "tickMarkT"):
            if mark_t_key in seg and seg[mark_t_key] is not None:
                raw_t = seg[mark_t_key]
                if not _is_finite_number(raw_t):
                    errors.append(f"Segment[{idx}] optional '{mark_t_key}' must be a finite number.")
                else:
                    t_val = float(raw_t)
                    if t_val < MARK_T_VALID_MIN or t_val > MARK_T_VALID_MAX:
                        errors.append(
                            f"Segment[{idx}] optional '{mark_t_key}'={t_val:.2f} outside "
                            f"[{MARK_T_VALID_MIN:.2f}, {MARK_T_VALID_MAX:.2f}]."
                        )

        label_halo = seg.get("labelHalo")
        if label_halo is not None and not isinstance(label_halo, bool):
            errors.append(f"Segment[{idx}] optional 'labelHalo' must be a boolean.")

        seg_label = seg.get("label")
        if seg_label is not None:
            if not isinstance(seg_label, str):
                errors.append(f"Segment[{idx}] label must be a string or None.")
            elif seg_label.strip():
                lx, ly = compute_segment_midpoint_label_position(valid_points, seg)
                box = estimate_label_aabb(seg_label, lx, ly, font_size=LABEL_FONT_SIZE)
                tag = f"segment:{p_from}-{p_to}:{seg_label!r}"
                if has_valid_viewbox:
                    _check_aabb_in_bounds(
                        box,
                        width,
                        height,
                        margin,
                        f"segment label '{p_from}-{p_to}' ({seg_label!r})",
                        errors,
                    )
                all_label_boxes.append((None, tag, box))
                exempt_idx = idx if (idx in diag_internal_indices and label_halo is True) else None
                segment_clear_boxes.append((tag, box, exempt_idx))

    # Parallel Chevron Alignment Guard.
    for mark, group in parallel_groups.items():
        for i in range(len(group)):
            name_a, vec_a = group[i]
            for j in range(i + 1, len(group)):
                name_b, vec_b = group[j]
                dot_val = vec_dot(vec_a, vec_b)
                if dot_val <= 0.0:
                    errors.append(
                        f"Parallel chevron misalignment (parallelMarks={mark}): "
                        f"segments '{name_a}' and '{name_b}' have opposing directions."
                    )
                elif dot_val < 0.98:
                    errors.append(
                        f"Parallel chevron direction mismatch (parallelMarks={mark}): "
                        f"segments '{name_a}' and '{name_b}' are not parallel (dot={dot_val:.3f})."
                    )

    polygons = spec.get("polygons", [])
    if not isinstance(polygons, list):
        errors.append("polygons must be a list.")
        polygons = []

    for idx, poly in enumerate(polygons):
        if not isinstance(poly, dict):
            errors.append(f"Polygon[{idx}] must be a dict.")
            continue
        verts = poly.get("vertices")
        if not isinstance(verts, list) or len(verts) < 3:
            errors.append(f"Polygon[{idx}] must have at least 3 vertices.")
            continue
        for vid in verts:
            if vid not in valid_points:
                errors.append(f"Polygon[{idx}] references unknown vertex {vid!r}.")

    angles = spec.get("angles")
    if not isinstance(angles, list):
        errors.append("angles must be a list.")
        angles = []

    sublabels_to_check: list[tuple[str, Point2D, Point2D, Point2D, Point2D, float]] = []
    leader_lines_to_check: list[tuple[int, str, Point2D, Point2D]] = []

    for idx, ang in enumerate(angles):
        if not isinstance(ang, dict):
            errors.append(f"Angle[{idx}] must be a dict.")
            continue
        ang_id = ang.get("id")
        if ang_id is not None and (not isinstance(ang_id, str) or not ang_id.strip()):
            errors.append(f"Angle[{idx}] optional 'id' must be a non-empty string.")
        marker = ang.get("marker")
        if marker is not None and marker not in VALID_ANGLE_MARKERS:
            errors.append(f"Angle[{idx}] has invalid marker {marker!r}.")
        eq_group = ang.get("equalGroup")
        if eq_group is not None and (not isinstance(eq_group, str) or not eq_group.strip()):
            errors.append(f"Angle[{idx}] optional 'equalGroup' must be a non-empty string.")

        v_id = ang.get("vertex")
        r1_id = ang.get("ray1")
        r2_id = ang.get("ray2")
        missing = [
            name
            for name, ref in (("vertex", v_id), ("ray1", r1_id), ("ray2", r2_id))
            if ref not in valid_points
        ]
        if missing:
            errors.append(f"Angle[{idx}] references unknown point(s): {', '.join(missing)}.")
            continue
        if len({v_id, r1_id, r2_id}) < 3:
            errors.append(
                f"Angle[{idx}] must reference 3 distinct points (got {v_id!r}, {r1_id!r}, {r2_id!r})."
            )
            continue

        kind = ang.get("kind", "arc")
        if kind not in VALID_ANGLE_KINDS:
            errors.append(f"Angle[{idx}] has invalid kind {kind!r}.")
        if ang.get("arcCount", 0) not in VALID_ARC_COUNTS:
            errors.append(f"Angle[{idx}] has invalid arcCount {ang.get('arcCount')!r}.")

        v_pt = (float(valid_points[v_id]["x"]), float(valid_points[v_id]["y"]))
        r1_pt = (float(valid_points[r1_id]["x"]), float(valid_points[r1_id]["y"]))
        r2_pt = (float(valid_points[r2_id]["x"]), float(valid_points[r2_id]["y"]))
        len1 = vec_len(vec_sub(r1_pt, v_pt))
        len2 = vec_len(vec_sub(r2_pt, v_pt))
        if len1 < 1e-6 or len2 < 1e-6:
            errors.append(f"Angle[{idx}] at '{v_id}' has a zero-length ray.")
            continue

        deg = compute_angle_degrees(v_pt, r1_pt, r2_pt)
        if kind == "arc":
            if deg < MIN_ARC_ANGLE_DEG or deg > MAX_ARC_ANGLE_DEG:
                errors.append(
                    f"Degenerate arc angle at '{v_id}' ({r1_id}-{v_id}-{r2_id}): "
                    f"{deg:.1f}° outside [{MIN_ARC_ANGLE_DEG:.0f}°, {MAX_ARC_ANGLE_DEG:.0f}°]."
                )
        elif kind == "right":
            if deg < RIGHT_ANGLE_MIN_DEG or deg > RIGHT_ANGLE_MAX_DEG:
                errors.append(
                    f"Invalid right-angle marker at '{v_id}' ({r1_id}-{v_id}-{r2_id}): "
                    f"actual angle {deg:.1f}° outside [{RIGHT_ANGLE_MIN_DEG:.0f}°, {RIGHT_ANGLE_MAX_DEG:.0f}°]."
                )

        # Validate optional labelAnchor / leaderTo fields and Jordan-curve leader crossings.
        has_valid_anchor = False
        has_valid_leader_to = False
        for field_name in ("labelAnchor", "leaderTo"):
            coord_obj = ang.get(field_name)
            if coord_obj is not None:
                if not isinstance(coord_obj, dict) or not (
                    _is_finite_number(coord_obj.get("x")) and _is_finite_number(coord_obj.get("y"))
                ):
                    errors.append(
                        f"Angle[{idx}] optional '{field_name}' must be a dict with finite numeric x, y."
                    )
                else:
                    if field_name == "labelAnchor":
                        has_valid_anchor = True
                    else:
                        has_valid_leader_to = True
                        if has_valid_viewbox:
                            _check_point_in_bounds(
                                float(coord_obj["x"]),
                                float(coord_obj["y"]),
                                width,
                                height,
                                margin,
                                f"leaderTo at angle '{v_id}'",
                                errors,
                            )

        if has_valid_anchor and has_valid_leader_to:
            anchor_pt = (float(ang["labelAnchor"]["x"]), float(ang["labelAnchor"]["y"]))
            target_pt = (float(ang["leaderTo"]["x"]), float(ang["leaderTo"]["y"]))
            leader_lines_to_check.append((idx, str(v_id), target_pt, anchor_pt))
            forbidden_segs, incident_segs = _classify_segments_for_angle(
                valid_points, segments, polygons, ang
            )
            for seg_name, s1, s2 in forbidden_segs:
                if _segments_intersect_or_graze(target_pt, anchor_pt, s1, s2, tol=1.0):
                    errors.append(
                        f"Leader-line crossing violation at '{v_id}': leader crosses non-incident "
                        f"segment or internal diagonal '{seg_name}'."
                    )
            incident_hits = [
                seg_name
                for seg_name, s1, s2 in incident_segs
                if _segments_properly_intersect(target_pt, anchor_pt, s1, s2)
            ]
            if len(incident_hits) > 1:
                errors.append(
                    f"Leader-line crossing violation at '{v_id}': leader crosses "
                    f"{len(incident_hits)} incident rays ({', '.join(incident_hits)})."
                )

        ang_label = ang.get("label")
        has_non_empty_label = isinstance(ang_label, str) and bool(ang_label.strip())
        if ang_label is not None:
            if not isinstance(ang_label, str):
                errors.append(f"Angle[{idx}] label must be a string or None.")
            elif has_non_empty_label:
                lx, ly = compute_angle_label_position(valid_points, ang)
                box = estimate_label_aabb(ang_label, lx, ly, font_size=LABEL_FONT_SIZE)
                tag = f"angle:{v_id}({r1_id},{r2_id}):{ang_label!r}"
                if has_valid_viewbox:
                    _check_aabb_in_bounds(
                        box,
                        width,
                        height,
                        margin,
                        f"angle label at '{v_id}' ({ang_label!r})",
                        errors,
                    )
                if not has_valid_leader_to:
                    bx_chk, by_chk = bisector_unit_vector(v_pt, r1_pt, r2_pt)
                    owning_polys_chk = _collect_angle_owning_polygons(
                        valid_points,
                        [p for p in polygons if isinstance(p, dict)],
                        str(v_id),
                        str(r1_id),
                        str(r2_id),
                        v_pt,
                        r1_pt,
                        r2_pt,
                        bx_chk,
                        by_chk,
                        segments=[s for s in segments if isinstance(s, dict)],
                    )
                    dist_own = vec_len(vec_sub((lx, ly), v_pt))
                    flagged_floating = False
                    for verts_chk, poly_pts_chk, _ in owning_polys_chk:
                        for oid, opt in zip(verts_chk, poly_pts_chk, strict=True):
                            if oid == v_id:
                                continue
                            dist_other = vec_len(vec_sub((lx, ly), opt))
                            if dist_other < dist_own - 1e-6:
                                errors.append(
                                    f"Floating angle label violation at '{v_id}' ({ang_label!r}): "
                                    f"label centre ({lx:.1f}, {ly:.1f}) without leaderTo is closer to "
                                    f"polygon vertex '{oid}' ({dist_other:.1f} px) than to its own "
                                    f"vertex '{v_id}' ({dist_own:.1f} px)."
                                )
                                flagged_floating = True
                                break
                        if flagged_floating:
                            break
                all_label_boxes.append((idx, tag, box))
                segment_clear_boxes.append((tag, box, None))

        sub_label = ang.get("subLabel")
        has_non_empty_sub = isinstance(sub_label, str) and bool(sub_label.strip())
        if sub_label is not None:
            if not isinstance(sub_label, str):
                errors.append(f"Angle[{idx}] subLabel must be a string or None.")
            elif has_non_empty_sub:
                if has_non_empty_label and deg < NARROW_SUBLABEL_COMBINED_THRESHOLD_DEG:
                    errors.append(
                        f"Narrow subLabel crowding at '{v_id}' ({deg:.1f}° < "
                        f"{NARROW_SUBLABEL_COMBINED_THRESHOLD_DEG:.0f}°): do not combine subLabel "
                        f"{sub_label!r} and label {ang_label!r} in the same narrow sector."
                    )
                sx, sy = compute_angle_sublabel_position(valid_points, ang)
                sbox = estimate_label_aabb(
                    sub_label, sx, sy, font_size=SUBLABEL_FONT_SIZE, padding=SUBLABEL_PADDING
                )
                tag = f"subLabel:{v_id}({r1_id},{r2_id}):{sub_label!r}"
                if has_valid_viewbox:
                    _check_aabb_in_bounds(
                        sbox,
                        width,
                        height,
                        margin,
                        f"angle subLabel at '{v_id}' ({sub_label!r})",
                        errors,
                    )
                all_label_boxes.append((idx, tag, sbox))
                sublabels_to_check.append((tag, (sx, sy), v_pt, r1_pt, r2_pt, deg))

    # AABB Label-vs-Label Collision Guard.
    for i in range(len(all_label_boxes)):
        _, tag_a, box_a = all_label_boxes[i]
        for j in range(i + 1, len(all_label_boxes)):
            _, tag_b, box_b = all_label_boxes[j]
            if aabb_intersects(box_a, box_b):
                errors.append(
                    f"Label collision between {tag_a} and {tag_b}: overlapping AABBs."
                )

    # Leader-Line vs Label AABB Clearance Guard (vertex, segment, and other angle labels).
    for ang_idx, v_id, target_pt, anchor_pt in leader_lines_to_check:
        for owner_idx, lbl_tag, box in all_label_boxes:
            if owner_idx == ang_idx:
                continue
            if segment_intersects_aabb(target_pt, anchor_pt, box):
                errors.append(
                    f"Leader-line label crossing violation at '{v_id}': "
                    f"leader intersects {lbl_tag}."
                )

    # AABB Label-vs-Segment Clearance Guard.
    for tag, box, exempt_seg_idx in segment_clear_boxes:
        for seg_idx, seg_name, s1, s2 in drawn_segments:
            if exempt_seg_idx is not None and seg_idx == exempt_seg_idx:
                continue
            if segment_intersects_aabb(s1, s2, box):
                errors.append(
                    f"Label-segment collision: {tag} intersects segment '{seg_name}'."
                )

    # Compact subLabel sector containment & >= 3.5 px ray clearance guard.
    for tag, sub_pt, v_pt, r1_pt, r2_pt, deg in sublabels_to_check:
        if not _point_in_angle_sector(sub_pt, v_pt, r1_pt, r2_pt, deg):
            errors.append(f"SubLabel sector violation: {tag} lies outside its angle sector.")
        for _seg_idx, seg_name, s1, s2 in drawn_segments:
            dist = point_to_segment_distance(sub_pt, s1, s2)
            if dist < SUBLABEL_RAY_CLEARANCE_PX:
                errors.append(
                    f"SubLabel ray clearance violation: {tag} is {dist:.1f} px < "
                    f"{SUBLABEL_RAY_CLEARANCE_PX:.1f} px from segment '{seg_name}'."
                )

    if strict_audit or check_angle_markings:
        errors.extend(validate_unequal_angle_markings(spec))
    if strict_audit or check_diagonal_labels:
        errors.extend(validate_internal_diagonal_label_placement(spec))

    return errors


# ---------------------------------------------------------------------------
# 4. Deterministic Rejection Sampler & Structural/Shape Fingerprinting
# ---------------------------------------------------------------------------


def build_validated_diagram(
    seed: int,
    candidate_fn: Callable[[int, int], dict[str, Any]],
    *,
    max_attempts: int = 28,
    strict_audit: bool = False,
) -> dict[str, Any]:
    """Deterministically try ``(seed, attempt)`` and return the first spec with zero validation errors."""
    last_errors: list[str] = []
    for attempt in range(max_attempts):
        spec = candidate_fn(seed, attempt)
        errors = validate_diagram_spec(spec, strict_audit=strict_audit)
        if not errors:
            return spec
        last_errors = errors
    raise RuntimeError(
        f"Failed to build valid diagram_spec for seed={seed} after {max_attempts} attempts. "
        f"Last validation errors: {last_errors}"
    )


def _primary_orientation_bucket(spec: dict[str, Any]) -> int:
    """Return primary segment orientation binned to 15° (0..23), strictly label-agnostic."""
    points = spec.get("points", {})
    segments = spec.get("segments", [])
    best_len = -1.0
    best_vec: Point2D = (1.0, 0.0)
    # Prefer longest solid segment; fall back to any segment.
    for prefer_solid in (True, False):
        for seg in segments:
            if prefer_solid and seg.get("style", "solid") != "solid":
                continue
            p_from, p_to = seg.get("from"), seg.get("to")
            if p_from in points and p_to in points:
                v = (
                    float(points[p_to]["x"]) - float(points[p_from]["x"]),
                    float(points[p_to]["y"]) - float(points[p_from]["y"]),
                )
                length = vec_len(v)
                if length > best_len:
                    best_len = length
                    best_vec = v
        if best_len > 0.0:
            break
    deg = rad_to_deg(math.atan2(best_vec[1], best_vec[0])) % 360.0
    return int(math.floor(deg / 15.0))


def diagram_shape_orientation_fingerprint(
    spec: dict[str, Any],
    topology: str = "",
) -> tuple[Any, ...]:
    """Return a strictly label-agnostic shape & orientation fingerprint tuple.

    Captures topology, point/segment/polygon counts, primary segment orientation binned
    to 15°, bounding-box aspect ratio binned to 0.15, and sorted drawn interior angle
    measures binned to 10°. Never inspects labels, subLabels, altText, or vertex names.
    """
    points = spec.get("points", {})
    segments = spec.get("segments", [])
    polygons = spec.get("polygons", [])
    angles = spec.get("angles", [])

    xs = [float(pt["x"]) for pt in points.values()] if points else [0.0]
    ys = [float(pt["y"]) for pt in points.values()] if points else [0.0]
    bw = max(xs) - min(xs)
    bh = max(1.0, max(ys) - min(ys))
    aspect_bucket = int(math.floor((bw / bh) / 0.15))

    angle_bins: list[int] = []
    for ang in angles:
        v_id, r1_id, r2_id = ang.get("vertex"), ang.get("ray1"), ang.get("ray2")
        if v_id in points and r1_id in points and r2_id in points:
            deg = compute_angle_degrees(
                (float(points[v_id]["x"]), float(points[v_id]["y"])),
                (float(points[r1_id]["x"]), float(points[r1_id]["y"])),
                (float(points[r2_id]["x"]), float(points[r2_id]["y"])),
            )
            angle_bins.append(int(math.floor(deg / 10.0)))
    angle_bins.sort()

    return (
        topology,
        len(points),
        len(segments),
        len(polygons),
        _primary_orientation_bucket(spec),
        aspect_bucket,
        tuple(angle_bins),
    )


def diagram_structural_fingerprint(
    spec: dict[str, Any],
    topology: str = "",
) -> tuple[Any, ...]:
    """Return a full structural + geometric + label fingerprint tuple for uniqueness telemetry."""
    shape_fp = diagram_shape_orientation_fingerprint(spec, topology=topology)
    points = spec.get("points", {})
    segments = spec.get("segments", [])
    angles = spec.get("angles", [])

    vertex_labels = tuple(
        sorted(str(pt.get("label", "")) for pt in points.values() if str(pt.get("label", "")).strip())
    )
    seg_labels = tuple(
        sorted(str(seg.get("label", "")) for seg in segments if isinstance(seg.get("label"), str) and seg["label"].strip())
    )
    ang_labels = tuple(
        sorted(
            (
                str(ang.get("label") or ""),
                str(ang.get("subLabel") or ""),
                str(ang.get("marker") or ""),
                str(ang.get("kind") or "arc"),
            )
            for ang in angles
        )
    )
    return (shape_fp, vertex_labels, seg_labels, ang_labels)
