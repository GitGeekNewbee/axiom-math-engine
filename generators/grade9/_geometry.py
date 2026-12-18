"""Pure analytic Euclidean geometry kernel, SA CAPS formatting, and rigid transforms.

Implements the math-first geometry construction primitives, analytic triangle and
line solvers, South African CAPS numeric formatting (ROUND_HALF_UP + decimal comma),
parallel chevron direction alignment, and full rigid diagram transforms for Wave 5+
Grade 9 Euclidean Geometry generators.

Layout validation, AABB collision solving, leader-line placement, rejection sampling,
and fingerprinting live in ``generators.grade9._geometry_layout`` and are re-exported
here for backwards compatibility.
"""

from __future__ import annotations

import copy
import math
import random
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING, Any

from app.generators.spec_engine import round_half_up

if TYPE_CHECKING:
    from generators.grade9._geometry_layout import (
        auto_place_segment_label_with_meta as auto_place_segment_label_with_meta,
    )
    from generators.grade9._geometry_layout import (
        build_validated_diagram as build_validated_diagram,
    )
    from generators.grade9._geometry_layout import (
        compute_angle_label_position as compute_angle_label_position,
    )
    from generators.grade9._geometry_layout import (
        compute_segment_midpoint_label_position as compute_segment_midpoint_label_position,
    )
    from generators.grade9._geometry_layout import (
        compute_unobstructed_mark_positions as compute_unobstructed_mark_positions,
    )
    from generators.grade9._geometry_layout import (
        diagram_shape_orientation_fingerprint as diagram_shape_orientation_fingerprint,
    )
    from generators.grade9._geometry_layout import (
        diagram_structural_fingerprint as diagram_structural_fingerprint,
    )
    from generators.grade9._geometry_layout import (
        validate_diagram_spec as validate_diagram_spec,
    )
    from generators.grade9._geometry_layout import (
        validate_internal_diagonal_label_placement as validate_internal_diagonal_label_placement,
    )
    from generators.grade9._geometry_layout import (
        validate_unequal_angle_markings as validate_unequal_angle_markings,
    )

DIAGRAM_SPEC_VERSION = "1.0"
DIAGRAM_SPEC_KIND = "euclidean"
DEFAULT_VIEWBOX_WIDTH = 420
DEFAULT_VIEWBOX_HEIGHT = 260
DEFAULT_BOUNDS_MARGIN = 14.0
MIN_SEGMENT_LENGTH = 24.0
MIN_ARC_ANGLE_DEG = 18.0
MAX_ARC_ANGLE_DEG = 162.0
RIGHT_ANGLE_MIN_DEG = 85.0
RIGHT_ANGLE_MAX_DEG = 95.0
MIN_LABEL_DISTANCE = 20.0

VALID_SEGMENT_STYLES: frozenset[str] = frozenset({"solid", "dashed", "internal"})
VALID_SEGMENT_ARROWS: frozenset[str] = frozenset({"none", "start", "end", "both"})
VALID_PARALLEL_MARKS: frozenset[int] = frozenset({0, 1, 2})
VALID_TICK_MARKS: frozenset[int] = frozenset({0, 1, 2, 3})
VALID_ANGLE_KINDS: frozenset[str] = frozenset({"arc", "right"})
VALID_ARC_COUNTS: frozenset[int] = frozenset({0, 1, 2, 3})
VALID_ANGLE_MARKERS: frozenset[str] = frozenset({"none", "dot", "cross"})
REQUIRED_TOP_LEVEL_KEYS: tuple[str, ...] = (
    "version",
    "kind",
    "viewBox",
    "points",
    "segments",
    "angles",
    "altText",
)

Point2D = tuple[float, float]

_REEXPORTED_LAYOUT_SYMBOLS: frozenset[str] = frozenset(
    {
        "validate_diagram_spec",
        "validate_unequal_angle_markings",
        "validate_internal_diagonal_label_placement",
        "build_validated_diagram",
        "compute_unobstructed_mark_positions",
        "diagram_structural_fingerprint",
        "diagram_shape_orientation_fingerprint",
        "compute_angle_label_position",
        "compute_segment_midpoint_label_position",
    }
)


def _clean_coord(value: float) -> float:
    """Round a diagram coordinate to 2 decimal places using ROUND_HALF_UP without -0.0."""
    rounded = float(round_half_up(value, 2))
    return 0.0 if rounded == 0.0 else rounded


# ---------------------------------------------------------------------------
# 1. Vector & Trigonometry Primitives
# ---------------------------------------------------------------------------


def deg_to_rad(degrees: float) -> float:
    """Convert degrees to radians."""
    return math.radians(float(degrees))


def rad_to_deg(radians: float) -> float:
    """Convert radians to degrees."""
    return math.degrees(float(radians))


def vec_sub(a: Point2D, b: Point2D) -> Point2D:
    """Return vector ``a - b``."""
    return (float(a[0]) - float(b[0]), float(a[1]) - float(b[1]))


def vec_add(a: Point2D, b: Point2D) -> Point2D:
    """Return vector ``a + b``."""
    return (float(a[0]) + float(b[0]), float(a[1]) + float(b[1]))


def vec_scale(v: Point2D, scalar: float) -> Point2D:
    """Return vector ``v`` scaled by ``scalar``."""
    s = float(scalar)
    return (float(v[0]) * s, float(v[1]) * s)


def vec_len(v: Point2D) -> float:
    """Return Euclidean length of 2D vector ``v``."""
    return math.hypot(float(v[0]), float(v[1]))


def vec_unit(v: Point2D) -> Point2D:
    """Return unit vector in the direction of ``v`` (or ``(0.0, 0.0)`` if degenerate)."""
    length = vec_len(v)
    if length < 1e-12:
        return (0.0, 0.0)
    return (float(v[0]) / length, float(v[1]) / length)


def vec_dot(a: Point2D, b: Point2D) -> float:
    """Return 2D dot product ``a · b``."""
    return float(a[0]) * float(b[0]) + float(a[1]) * float(b[1])


def vec_cross(a: Point2D, b: Point2D) -> float:
    """Return 2D signed cross product ``a_x * b_y - a_y * b_x``."""
    return float(a[0]) * float(b[1]) - float(a[1]) * float(b[0])


def rotate_point(
    point: Point2D,
    origin: Point2D,
    angle_deg: float,
) -> Point2D:
    """Rotate ``point`` around ``origin`` by ``angle_deg`` (clockwise in SVG coords)."""
    rad = deg_to_rad(angle_deg)
    cos_a = math.cos(rad)
    sin_a = math.sin(rad)
    dx = float(point[0]) - float(origin[0])
    dy = float(point[1]) - float(origin[1])
    return (
        float(origin[0]) + dx * cos_a - dy * sin_a,
        float(origin[1]) + dx * sin_a + dy * cos_a,
    )


def point_on_ray(
    origin: Point2D,
    angle_deg: float,
    distance: float,
) -> Point2D:
    """Return the point at ``distance`` from ``origin`` along ``angle_deg`` (SVG coords)."""
    rad = deg_to_rad(angle_deg)
    ox, oy = float(origin[0]), float(origin[1])
    d = float(distance)
    return (ox + d * math.cos(rad), oy + d * math.sin(rad))


def point_at_angle(
    origin: Point2D,
    direction_or_ref: float | Point2D,
    distance_or_angle: float,
    distance: float | None = None,
) -> Point2D:
    """Construct a point at a specified angle and distance from ``origin``.

    Supports three forms:
    - ``point_at_angle(origin, angle_deg, distance)``: absolute ray angle (SVG coords).
    - ``point_at_angle(origin, base_angle_deg, delta_deg, distance)``: relative angle offset.
    - ``point_at_angle(origin, ref_point, delta_deg, distance)``: ``delta_deg`` from ``origin->ref_point``.
    """
    if isinstance(direction_or_ref, (tuple, list)):
        ref_vec = vec_sub((float(direction_or_ref[0]), float(direction_or_ref[1])), origin)
        base_deg = rad_to_deg(math.atan2(ref_vec[1], ref_vec[0]))
        dist = float(distance) if distance is not None else vec_len(ref_vec)
        return point_on_ray(origin, base_deg + float(distance_or_angle), dist)
    if distance is None:
        return point_on_ray(origin, float(direction_or_ref), float(distance_or_angle))
    return point_on_ray(
        origin,
        float(direction_or_ref) + float(distance_or_angle),
        float(distance),
    )


def compute_angle_degrees(
    vertex: Point2D,
    ray1_point: Point2D,
    ray2_point: Point2D,
) -> float:
    """Return the interior angle in degrees [0, 180] between rays vertex->ray1 and vertex->ray2."""
    v1 = vec_sub(ray1_point, vertex)
    v2 = vec_sub(ray2_point, vertex)
    len1 = vec_len(v1)
    len2 = vec_len(v2)
    if len1 < 1e-9 or len2 < 1e-9:
        return 0.0
    cos_theta = vec_dot(v1, v2) / (len1 * len2)
    cos_theta = max(-1.0, min(1.0, cos_theta))
    return rad_to_deg(math.acos(cos_theta))


def bisector_unit_vector(
    vertex: Point2D,
    ray1_point: Point2D,
    ray2_point: Point2D,
) -> Point2D:
    """Return the unit vector along the interior angle bisector of rays vertex->ray1 and vertex->ray2."""
    v1 = vec_sub(ray1_point, vertex)
    v2 = vec_sub(ray2_point, vertex)
    len1 = vec_len(v1)
    len2 = vec_len(v2)
    if len1 < 1e-9 or len2 < 1e-9:
        return (1.0, 0.0)
    u1 = (v1[0] / len1, v1[1] / len1)
    u2 = (v2[0] / len2, v2[1] / len2)
    b = vec_add(u1, u2)
    blen = vec_len(b)
    if blen < 1e-9:
        # 180-degree collinear rays: return a deterministic unit perpendicular.
        return (-u1[1], u1[0])
    return (b[0] / blen, b[1] / blen)


def outward_label_offset(
    point: Point2D,
    centroid: Point2D,
    distance: float = 18.0,
) -> Point2D:
    """Return a ``(dx, dy)`` label offset pushing a vertex label away from ``centroid``."""
    v = vec_sub(point, centroid)
    length = vec_len(v)
    if length < 1e-9:
        return (0.0, -float(distance))
    return (_clean_coord(v[0] / length * distance), _clean_coord(v[1] / length * distance))


# ---------------------------------------------------------------------------
# 2. Analytic Geometry Constructors (Math-First Coordinates)
# ---------------------------------------------------------------------------


def solve_triangle_sas(
    origin: Point2D,
    base_angle_deg: float,
    side_c: float,
    angle_a_deg: float,
    side_b: float,
) -> tuple[Point2D, Point2D, Point2D]:
    """Analytically construct triangle ``(A, B, C)`` from Side-Angle-Side.

    - ``A = origin``
    - ``B`` sits at distance ``side_c`` along ``base_angle_deg`` (``|AB| = side_c``)
    - ``C`` sits at distance ``side_b`` at interior angle ``angle_a_deg`` above ray ``AB``
      (``|AC| = side_b``, ``angle BAC = angle_a_deg``).
    """
    c_len = float(side_c)
    b_len = float(side_b)
    ang_a = float(angle_a_deg)
    if c_len <= 0.0 or b_len <= 0.0:
        raise ValueError("Triangle SAS side lengths must be positive.")
    if not (0.0 < ang_a < 180.0):
        raise ValueError(f"Triangle SAS angle must be in (0, 180), got {ang_a}.")
    a_pt = (float(origin[0]), float(origin[1]))
    b_pt = point_on_ray(a_pt, base_angle_deg, c_len)
    c_pt = point_on_ray(a_pt, float(base_angle_deg) - ang_a, b_len)
    return (a_pt, b_pt, c_pt)


def solve_triangle_aas(
    origin: Point2D,
    base_angle_deg: float,
    side_c: float,
    angle_a_deg: float,
    angle_b_deg: float,
) -> tuple[Point2D, Point2D, Point2D]:
    """Analytically construct triangle ``(A, B, C)`` from base ``|AB| = side_c`` and base angles ``A, B``.

    Uses the Law of Sines so ``angle BAC == angle_a_deg``, ``angle ABC == angle_b_deg``,
    and ``angle ACB == 180 - angle_a_deg - angle_b_deg``.
    """
    c_len = float(side_c)
    ang_a = float(angle_a_deg)
    ang_b = float(angle_b_deg)
    ang_c = 180.0 - ang_a - ang_b
    if c_len <= 0.0:
        raise ValueError("Triangle AAS side length must be positive.")
    if ang_a <= 0.0 or ang_b <= 0.0 or ang_c <= 0.0:
        raise ValueError(
            f"Triangle AAS angles must be positive and sum to < 180° (got {ang_a}, {ang_b})."
        )
    side_b = c_len * math.sin(deg_to_rad(ang_b)) / math.sin(deg_to_rad(ang_c))
    return solve_triangle_sas(origin, base_angle_deg, c_len, ang_a, side_b)


def solve_triangle_sss(
    origin: Point2D,
    base_angle_deg: float,
    side_c: float,
    side_b: float,
    side_a: float,
) -> tuple[Point2D, Point2D, Point2D]:
    """Analytically construct triangle ``(A, B, C)`` from ``|AB| = side_c``, ``|AC| = side_b``, ``|BC| = side_a``.

    Uses the Law of Cosines to determine exact interior angle ``A``.
    """
    c_len = float(side_c)
    b_len = float(side_b)
    a_len = float(side_a)
    if a_len <= 0.0 or b_len <= 0.0 or c_len <= 0.0:
        raise ValueError("Triangle SSS side lengths must be positive.")
    if (a_len + b_len <= c_len) or (a_len + c_len <= b_len) or (b_len + c_len <= a_len):
        raise ValueError(
            f"Triangle inequality violated for sides ({a_len}, {b_len}, {c_len})."
        )
    cos_a = (b_len * b_len + c_len * c_len - a_len * a_len) / (2.0 * b_len * c_len)
    cos_a = max(-1.0, min(1.0, cos_a))
    ang_a_deg = rad_to_deg(math.acos(cos_a))
    return solve_triangle_sas(origin, base_angle_deg, c_len, ang_a_deg, b_len)


def intersect_lines(
    p1: Point2D,
    p2: Point2D,
    p3: Point2D,
    p4: Point2D,
) -> Point2D | None:
    """Return the intersection point of infinite lines ``p1-p2`` and ``p3-p4``, or ``None`` if parallel."""
    d1 = vec_sub(p2, p1)
    d2 = vec_sub(p4, p3)
    denom = vec_cross(d1, d2)
    if abs(denom) < 1e-9:
        return None
    t = vec_cross(vec_sub(p3, p1), d2) / denom
    return (float(p1[0]) + t * d1[0], float(p1[1]) + t * d1[1])


def foot_of_perpendicular(
    point: Point2D,
    line_a: Point2D,
    line_b: Point2D,
) -> Point2D:
    """Return the orthogonal projection of ``point`` onto infinite line ``line_a-line_b``."""
    ab = vec_sub(line_b, line_a)
    ab_sq = vec_dot(ab, ab)
    if ab_sq < 1e-12:
        return (float(line_a[0]), float(line_a[1]))
    t = vec_dot(vec_sub(point, line_a), ab) / ab_sq
    return (float(line_a[0]) + t * ab[0], float(line_a[1]) + t * ab[1])


def parallel_through(
    point: Point2D,
    line_a: Point2D,
    line_b: Point2D,
    length: float,
) -> Point2D:
    """Return endpoint at ``length`` from ``point`` along the direction ``line_a -> line_b``."""
    u = vec_unit(vec_sub(line_b, line_a))
    if vec_len(u) < 1e-9:
        raise ValueError("Reference line for parallel_through is degenerate.")
    return vec_add(point, vec_scale(u, float(length)))


def reflect_point_across_line(
    point: Point2D,
    line_a: Point2D,
    line_b: Point2D,
) -> Point2D:
    """Reflect ``point`` orthogonally across infinite line ``line_a-line_b``."""
    foot = foot_of_perpendicular(point, line_a, line_b)
    return (2.0 * foot[0] - float(point[0]), 2.0 * foot[1] - float(point[1]))


def _is_strictly_convex_readable(
    verts: list[Point2D],
    min_edge: float,
    min_interior_deg: float = 52.0,
    max_interior_deg: float = 156.0,
) -> bool:
    """Verify strict convexity, readable interior angles, and minimum edge length."""
    n = len(verts)
    if n < 3:
        return False
    sign = 0.0
    for i in range(n):
        prev_pt = verts[(i - 1) % n]
        curr_pt = verts[i]
        next_pt = verts[(i + 1) % n]
        e1 = vec_sub(curr_pt, prev_pt)
        e2 = vec_sub(next_pt, curr_pt)
        if vec_len(e1) < min_edge or vec_len(e2) < min_edge:
            return False
        cross = vec_cross(e1, e2)
        if abs(cross) < 1e-3:
            return False
        if sign == 0.0:
            sign = 1.0 if cross > 0.0 else -1.0
        elif cross * sign <= 0.0:
            return False
        interior = compute_angle_degrees(curr_pt, prev_pt, next_pt)
        if interior < min_interior_deg or interior > max_interior_deg:
            return False
    return True


def convex_polygon_vertices(
    n: int,
    centre: Point2D,
    base_radius: float,
    rng: random.Random,
    *,
    irregular: bool = False,
) -> list[Point2D]:
    """Generate ``n`` vertices of a regular or strictly convex irregular polygon around ``centre``.

    When ``irregular=True``, guarantees strict convexity, readable interior angles
    (well below 162°), and non-degenerate edge lengths.
    """
    if n < 3:
        raise ValueError(f"Polygon requires at least 3 vertices, got {n}.")
    cx, cy = float(centre[0]), float(centre[1])
    radius = float(base_radius)
    start_deg = -90.0

    if not irregular:
        step = 360.0 / n
        return [point_on_ray((cx, cy), start_deg + i * step, radius) for i in range(n)]

    min_edge = max(MIN_SEGMENT_LENGTH + 6.0, radius * (0.42 if n <= 6 else 0.34))
    max_int = 154.0 if n <= 6 else 158.0

    for attempt in range(48):
        damp = max(0.35, 1.0 - attempt * 0.015)
        aspect_x = rng.uniform(1.0 - 0.16 * damp, 1.0 + 0.20 * damp)
        aspect_y = rng.uniform(1.0 - 0.18 * damp, 1.0 + 0.14 * damp)
        step = 360.0 / n
        raw_angles = sorted(
            (start_deg + i * step + rng.uniform(-0.20 * step * damp, 0.20 * step * damp))
            for i in range(n)
        )
        verts: list[Point2D] = []
        for ang in raw_angles:
            rad = deg_to_rad(ang)
            r_scale = rng.uniform(1.0 - 0.15 * damp, 1.0 + 0.15 * damp)
            vx = cx + radius * r_scale * aspect_x * math.cos(rad)
            vy = cy + radius * r_scale * aspect_y * math.sin(rad)
            verts.append((vx, vy))
        if _is_strictly_convex_readable(verts, min_edge=min_edge, max_interior_deg=max_int):
            return verts

    # Guaranteed strictly convex affine fallback (ellipse-deformed regular n-gon).
    step = 360.0 / n
    sx = rng.uniform(1.08, 1.22)
    sy = rng.uniform(0.84, 0.94)
    return [
        (
            cx + radius * sx * math.cos(deg_to_rad(start_deg + i * step)),
            cy + radius * sy * math.sin(deg_to_rad(start_deg + i * step)),
        )
        for i in range(n)
    ]


# ---------------------------------------------------------------------------
# 3. SA CAPS Formatting & Parallel Direction Alignment
# ---------------------------------------------------------------------------


def format_sa_diagram_number(
    value: int | float | Decimal | str,
    max_decimals: int | None = 1,
    *,
    decimal_places: int | None = None,
    strip_trailing_zeros: bool = True,
) -> str:
    """Format a numeric diagram label with SA CAPS decimal comma and space thousands separator.

    Uses exact ``Decimal`` + ``ROUND_HALF_UP`` (never Python float ``round()``).
    Strips trailing ``,0`` cleanly when ``strip_trailing_zeros=True``.
    """
    dec = value if isinstance(value, Decimal) else Decimal(str(value))
    places = decimal_places if decimal_places is not None else max_decimals
    if places is not None:
        if places <= 0:
            dec = dec.quantize(Decimal("1"), rounding=ROUND_HALF_UP)
        else:
            quantum = Decimal(10) ** (-places)
            dec = dec.quantize(quantum, rounding=ROUND_HALF_UP)

    sign = "-" if dec < 0 else ""
    abs_dec = abs(dec)
    plain = format(abs_dec, "f")
    if "." in plain:
        int_part, frac_part = plain.split(".", 1)
        if strip_trailing_zeros:
            frac_part = frac_part.rstrip("0")
    else:
        int_part, frac_part = plain, ""

    if len(int_part) >= 4:
        int_formatted = f"{int(int_part):,}".replace(",", " ")
    else:
        int_formatted = int_part

    if frac_part:
        return f"{sign}{int_formatted},{frac_part}"
    return f"{sign}{int_formatted}"


def format_sa_angle_label(
    value: int | float | Decimal | str,
    decimal_places: int | None = 1,
) -> str:
    """Format a numeric degree label in SA CAPS style (e.g. ``65°`` or ``128,6°``)."""
    return f"{format_sa_diagram_number(value, max_decimals=decimal_places)}°"


def format_sa_length_label(
    value: int | float | Decimal | str,
    unit: str = "cm",
    decimal_places: int | None = None,
) -> str:
    """Format a segment length label in SA CAPS style (e.g. ``7,5 cm`` or ``6,25 cm``)."""
    eff_decimals = decimal_places if decimal_places is not None else (
        None if isinstance(value, (Decimal, int)) else 2
    )
    num = format_sa_diagram_number(value, max_decimals=eff_decimals)
    return f"{num} {unit}" if unit else num


def _canonical_unit_direction(u: Point2D) -> Point2D:
    """Return canonical half-plane unit vector (positive x, or positive y when vertical)."""
    if u[0] < -1e-6 or (abs(u[0]) <= 1e-6 and u[1] < 0.0):
        return (-u[0], -u[1])
    return u


def align_parallel_segment_directions(
    points: dict[str, dict[str, Any]],
    segments: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Ensure all segments sharing a non-zero ``parallelMarks`` value have identical positive unit dot products.

    Computes unit direction vectors strictly from ``points[to] - points[from]``, establishes a
    canonical reference direction per parallel group, and flips any opposing segment by swapping
    ``from``/``to``, ``extendStart``/``extendEnd``, ``"start"``/``"end"`` arrows, and inverting
    ``parallelMarkT`` and ``tickMarkT`` (``1.0 - t``) when present.
    """
    aligned: list[dict[str, Any]] = [copy.deepcopy(seg) for seg in segments]
    ref_units: dict[int, Point2D] = {}

    for seg in aligned:
        mark = seg.get("parallelMarks", 0)
        if mark not in (1, 2):
            continue
        p_from = seg.get("from")
        p_to = seg.get("to")
        if p_from not in points or p_to not in points:
            continue
        pt_from = (float(points[p_from]["x"]), float(points[p_from]["y"]))
        pt_to = (float(points[p_to]["x"]), float(points[p_to]["y"]))
        raw_vec = vec_sub(pt_to, pt_from)
        if vec_len(raw_vec) < 1e-9:
            continue
        u_seg = vec_unit(raw_vec)

        if mark not in ref_units:
            ref_units[mark] = _canonical_unit_direction(u_seg)

        if vec_dot(ref_units[mark], u_seg) <= 0.0:
            seg["from"], seg["to"] = seg["to"], seg["from"]
            seg["extendStart"], seg["extendEnd"] = (
                seg.get("extendEnd", 0.0),
                seg.get("extendStart", 0.0),
            )
            arrows = seg.get("arrows", "none")
            if arrows == "start":
                seg["arrows"] = "end"
            elif arrows == "end":
                seg["arrows"] = "start"
            for mark_t_key in ("parallelMarkT", "tickMarkT"):
                raw_t = seg.get(mark_t_key)
                if isinstance(raw_t, (int, float)) and not isinstance(raw_t, bool):
                    seg[mark_t_key] = _clean_coord(1.0 - float(raw_t))

    return aligned


# ---------------------------------------------------------------------------
# 4. Schema Builders (v1.0 + Additive Optional v1.1 Fields)
# ---------------------------------------------------------------------------


def make_point(
    x: float,
    y: float,
    label: str = "",
    *,
    dx: float = 0.0,
    dy: float = -16.0,
    show_dot: bool = True,
) -> dict[str, Any]:
    """Construct a schema-compliant point entry for ``diagram_spec['points']``."""
    return {
        "x": _clean_coord(x),
        "y": _clean_coord(y),
        "label": label,
        "labelOffset": {"dx": _clean_coord(dx), "dy": _clean_coord(dy)},
        "showDot": bool(show_dot),
    }


def make_segment(
    from_pt: str,
    to_pt: str,
    *,
    style: str = "solid",
    arrows: str = "none",
    parallel_marks: int = 0,
    tick_marks: int = 0,
    extend_start: float = 0.0,
    extend_end: float = 0.0,
    label: str | None = None,
    label_offset: tuple[float, float] | None = None,
    label_halo: bool | None = None,
    seg_id: str | None = None,
    parallel_mark_t: float | None = None,
    tick_mark_t: float | None = None,
) -> dict[str, Any]:
    """Construct a schema-compliant segment entry for ``diagram_spec['segments']``."""
    offset_dict = (
        {"dx": _clean_coord(label_offset[0]), "dy": _clean_coord(label_offset[1])}
        if label_offset is not None
        else None
    )
    entry: dict[str, Any] = {
        "from": from_pt,
        "to": to_pt,
        "style": style,
        "arrows": arrows,
        "parallelMarks": int(parallel_marks),
        "tickMarks": int(tick_marks),
        "extendStart": _clean_coord(extend_start),
        "extendEnd": _clean_coord(extend_end),
        "label": label,
        "labelOffset": offset_dict,
    }
    if label_halo is not None:
        entry["labelHalo"] = bool(label_halo)
    if seg_id is not None:
        entry["id"] = str(seg_id)
    if parallel_mark_t is not None:
        entry["parallelMarkT"] = _clean_coord(float(parallel_mark_t))
    if tick_mark_t is not None:
        entry["tickMarkT"] = _clean_coord(float(tick_mark_t))
    return entry


def make_polygon(
    vertices: list[str],
    *,
    fill: str | None = None,
) -> dict[str, Any]:
    """Construct a schema-compliant polygon entry for ``diagram_spec['polygons']``."""
    return {
        "vertices": list(vertices),
        "fill": fill,
    }


def make_angle(
    vertex: str,
    ray1: str,
    ray2: str,
    *,
    kind: str = "arc",
    arc_count: int = 0,
    radius: float = 24.0,
    label: str | None = None,
    label_radius: float | None = None,
    highlight: bool = False,
    angle_id: str | None = None,
    marker: str | None = None,
    equal_group: str | None = None,
    sub_label: str | None = None,
    label_anchor: Point2D | None = None,
    leader_to: Point2D | None = None,
) -> dict[str, Any]:
    """Construct a schema-compliant angle entry for ``diagram_spec['angles']``.

    Option B default: ``arc_count=0`` draws a plain interior angle label with no arc.
    Reserve ``arc_count in {1, 2, 3}`` (paired with an explicit ``equal_group``) for
    genuinely given-equal angle groups.
    """
    entry: dict[str, Any] = {
        "vertex": vertex,
        "ray1": ray1,
        "ray2": ray2,
        "kind": kind,
        "arcCount": int(arc_count),
        "radius": _clean_coord(radius),
        "label": label,
        "labelRadius": _clean_coord(label_radius) if label_radius is not None else None,
        "highlight": bool(highlight),
    }
    if angle_id is not None:
        entry["id"] = str(angle_id)
    if marker is not None:
        entry["marker"] = str(marker)
    if equal_group is not None and str(equal_group).strip():
        entry["equalGroup"] = str(equal_group).strip()
    if sub_label is not None:
        entry["subLabel"] = str(sub_label)
    if label_anchor is not None:
        entry["labelAnchor"] = {
            "x": _clean_coord(label_anchor[0]),
            "y": _clean_coord(label_anchor[1]),
        }
    if leader_to is not None:
        entry["leaderTo"] = {
            "x": _clean_coord(leader_to[0]),
            "y": _clean_coord(leader_to[1]),
        }
    return entry


def build_quadrilateral_family_tree_spec(
    *,
    width: int = 520,
    height: int = 396,
) -> dict[str, Any]:
    """Build a deterministic DiagramSpec v1.0 Quadrilateral Family Tree / Ladder diagram.

    Uses only canonical DiagramSpec v1.0 primitives (compact mini-quads, parallel chevrons,
    equal-side tick marks, right-angle squares, downward hierarchy arrows, and Title Case
    node labels) so ``LessonMarkdownRenderer.tsx`` can render it directly inside a fenced
    ``geometry-diagram`` block in ``gr9_ssg_002/lesson.md``.
    """
    points: dict[str, dict[str, Any]] = {
        # Row 1: Quadrilateral (top centre)
        "Q1": make_point(232.0, 74.0, "", dx=0.0, dy=0.0, show_dot=False),
        "Q2": make_point(288.0, 74.0, "", dx=0.0, dy=0.0, show_dot=False),
        "Q3": make_point(278.0, 46.0, "", dx=0.0, dy=0.0, show_dot=False),
        "Q4": make_point(240.0, 48.0, "", dx=0.0, dy=0.0, show_dot=False),
        "Q_LBL": make_point(260.0, 28.0, "Quadrilateral", dx=0.0, dy=0.0, show_dot=False),
        # Arrows Row 1 -> Row 2
        "AR1_S": make_point(234.0, 80.0, "", dx=0.0, dy=0.0, show_dot=False),
        "AR1_E": make_point(112.0, 118.0, "", dx=0.0, dy=0.0, show_dot=False),
        "AR2_S": make_point(260.0, 80.0, "", dx=0.0, dy=0.0, show_dot=False),
        "AR2_E": make_point(260.0, 118.0, "", dx=0.0, dy=0.0, show_dot=False),
        "AR3_S": make_point(286.0, 80.0, "", dx=0.0, dy=0.0, show_dot=False),
        "AR3_E": make_point(406.0, 118.0, "", dx=0.0, dy=0.0, show_dot=False),
        # Row 2 Left: Trapezium (1 pair parallel sides)
        "T1": make_point(64.0, 152.0, "", dx=0.0, dy=0.0, show_dot=False),
        "T2": make_point(120.0, 152.0, "", dx=0.0, dy=0.0, show_dot=False),
        "T3": make_point(108.0, 124.0, "", dx=0.0, dy=0.0, show_dot=False),
        "T4": make_point(76.0, 124.0, "", dx=0.0, dy=0.0, show_dot=False),
        "T_LBL": make_point(92.0, 170.0, "Trapezium", dx=0.0, dy=0.0, show_dot=False),
        # Row 2 Centre: Parallelogram (2 pairs parallel sides)
        "P1": make_point(230.0, 152.0, "", dx=0.0, dy=0.0, show_dot=False),
        "P2": make_point(284.0, 152.0, "", dx=0.0, dy=0.0, show_dot=False),
        "P3": make_point(296.0, 124.0, "", dx=0.0, dy=0.0, show_dot=False),
        "P4": make_point(242.0, 124.0, "", dx=0.0, dy=0.0, show_dot=False),
        "P_LBL": make_point(260.0, 170.0, "Parallelogram", dx=0.0, dy=0.0, show_dot=False),
        # Row 2 Right: Kite (2 pairs adjacent equal sides)
        "K1": make_point(428.0, 118.0, "", dx=0.0, dy=0.0, show_dot=False),
        "K2": make_point(454.0, 136.0, "", dx=0.0, dy=0.0, show_dot=False),
        "K3": make_point(428.0, 162.0, "", dx=0.0, dy=0.0, show_dot=False),
        "K4": make_point(402.0, 136.0, "", dx=0.0, dy=0.0, show_dot=False),
        "K_LBL": make_point(428.0, 180.0, "Kite", dx=0.0, dy=0.0, show_dot=False),
        # Arrows Row 2 (Parallelogram) -> Row 3 (Rectangle & Rhombus)
        "AR4_S": make_point(242.0, 188.0, "", dx=0.0, dy=0.0, show_dot=False),
        "AR4_E": make_point(186.0, 222.0, "", dx=0.0, dy=0.0, show_dot=False),
        "AR5_S": make_point(278.0, 188.0, "", dx=0.0, dy=0.0, show_dot=False),
        "AR5_E": make_point(334.0, 222.0, "", dx=0.0, dy=0.0, show_dot=False),
        # Row 3 Left-Centre: Rectangle (90° corner)
        "R1": make_point(145.0, 258.0, "", dx=0.0, dy=0.0, show_dot=False),
        "R2": make_point(205.0, 258.0, "", dx=0.0, dy=0.0, show_dot=False),
        "R3": make_point(205.0, 228.0, "", dx=0.0, dy=0.0, show_dot=False),
        "R4": make_point(145.0, 228.0, "", dx=0.0, dy=0.0, show_dot=False),
        "R_LBL": make_point(175.0, 276.0, "Rectangle", dx=0.0, dy=0.0, show_dot=False),
        # Row 3 Right-Centre: Rhombus (4 equal sides)
        "H1": make_point(345.0, 226.0, "", dx=0.0, dy=0.0, show_dot=False),
        "H2": make_point(375.0, 243.0, "", dx=0.0, dy=0.0, show_dot=False),
        "H3": make_point(345.0, 260.0, "", dx=0.0, dy=0.0, show_dot=False),
        "H4": make_point(315.0, 243.0, "", dx=0.0, dy=0.0, show_dot=False),
        "H_LBL": make_point(345.0, 276.0, "Rhombus", dx=0.0, dy=0.0, show_dot=False),
        # Arrows Row 3 -> Row 4 (Square)
        "AR6_S": make_point(186.0, 294.0, "", dx=0.0, dy=0.0, show_dot=False),
        "AR6_E": make_point(238.0, 322.0, "", dx=0.0, dy=0.0, show_dot=False),
        "AR7_S": make_point(334.0, 294.0, "", dx=0.0, dy=0.0, show_dot=False),
        "AR7_E": make_point(282.0, 322.0, "", dx=0.0, dy=0.0, show_dot=False),
        # Row 4 Bottom-Centre: Square (90° corner + 4 equal sides)
        "S1": make_point(245.0, 348.0, "", dx=0.0, dy=0.0, show_dot=False),
        "S2": make_point(275.0, 348.0, "", dx=0.0, dy=0.0, show_dot=False),
        "S3": make_point(275.0, 318.0, "", dx=0.0, dy=0.0, show_dot=False),
        "S4": make_point(245.0, 318.0, "", dx=0.0, dy=0.0, show_dot=False),
        "S_LBL": make_point(260.0, 366.0, "Square", dx=0.0, dy=0.0, show_dot=False),
    }

    segments = align_parallel_segment_directions(
        points,
        [
            # Quadrilateral
            make_segment("Q1", "Q2", seg_id="quad_b"),
            make_segment("Q2", "Q3", seg_id="quad_r"),
            make_segment("Q3", "Q4", seg_id="quad_t"),
            make_segment("Q4", "Q1", seg_id="quad_l"),
            # Row 1 -> Row 2 arrows
            make_segment("AR1_S", "AR1_E", style="dashed", arrows="end", seg_id="arrow_q_trap"),
            make_segment("AR2_S", "AR2_E", style="dashed", arrows="end", seg_id="arrow_q_para"),
            make_segment("AR3_S", "AR3_E", style="dashed", arrows="end", seg_id="arrow_q_kite"),
            # Trapezium
            make_segment("T1", "T2", parallel_marks=1, seg_id="trap_b"),
            make_segment("T2", "T3", seg_id="trap_r"),
            make_segment("T4", "T3", parallel_marks=1, seg_id="trap_t"),
            make_segment("T4", "T1", seg_id="trap_l"),
            # Parallelogram
            make_segment("P1", "P2", parallel_marks=1, seg_id="para_b"),
            make_segment("P2", "P3", parallel_marks=2, seg_id="para_r"),
            make_segment("P4", "P3", parallel_marks=1, seg_id="para_t"),
            make_segment("P1", "P4", parallel_marks=2, seg_id="para_l"),
            # Kite
            make_segment("K1", "K2", tick_marks=1, seg_id="kite_tr"),
            make_segment("K1", "K4", tick_marks=1, seg_id="kite_tl"),
            make_segment("K2", "K3", tick_marks=2, seg_id="kite_br"),
            make_segment("K4", "K3", tick_marks=2, seg_id="kite_bl"),
            # Row 2 -> Row 3 arrows
            make_segment("AR4_S", "AR4_E", style="dashed", arrows="end", seg_id="arrow_p_rect"),
            make_segment("AR5_S", "AR5_E", style="dashed", arrows="end", seg_id="arrow_p_rhom"),
            # Rectangle
            make_segment("R1", "R2", seg_id="rect_b"),
            make_segment("R2", "R3", seg_id="rect_r"),
            make_segment("R3", "R4", seg_id="rect_t"),
            make_segment("R4", "R1", seg_id="rect_l"),
            # Rhombus
            make_segment("H1", "H2", tick_marks=1, seg_id="rhom_tr"),
            make_segment("H2", "H3", tick_marks=1, seg_id="rhom_br"),
            make_segment("H3", "H4", tick_marks=1, seg_id="rhom_bl"),
            make_segment("H4", "H1", tick_marks=1, seg_id="rhom_tl"),
            # Row 3 -> Row 4 arrows
            make_segment("AR6_S", "AR6_E", style="dashed", arrows="end", seg_id="arrow_r_sq"),
            make_segment("AR7_S", "AR7_E", style="dashed", arrows="end", seg_id="arrow_h_sq"),
            # Square
            make_segment("S1", "S2", tick_marks=1, seg_id="sq_b"),
            make_segment("S2", "S3", tick_marks=1, seg_id="sq_r"),
            make_segment("S3", "S4", tick_marks=1, seg_id="sq_t"),
            make_segment("S4", "S1", tick_marks=1, seg_id="sq_l"),
        ],
    )

    polygons = [
        make_polygon(["Q1", "Q2", "Q3", "Q4"]),
        make_polygon(["T1", "T2", "T3", "T4"]),
        make_polygon(["P1", "P2", "P3", "P4"]),
        make_polygon(["K1", "K2", "K3", "K4"]),
        make_polygon(["R1", "R2", "R3", "R4"]),
        make_polygon(["H1", "H2", "H3", "H4"]),
        make_polygon(["S1", "S2", "S3", "S4"]),
    ]

    angles = [
        make_angle("R1", "R2", "R4", kind="right", radius=9.0, angle_id="ang_rect_90"),
        make_angle("S1", "S2", "S4", kind="right", radius=8.0, angle_id="ang_sq_90"),
    ]

    return build_diagram_spec(
        alt_text=(
            "Quadrilateral Family Tree showing Quadrilateral branching into Trapezium, "
            "Parallelogram, and Kite; Parallelogram branching into Rectangle and Rhombus; "
            "and Rectangle and Rhombus combining into Square."
        ),
        points=points,
        segments=segments,
        polygons=polygons,
        angles=angles,
        width=width,
        height=height,
        not_to_scale=False,
    )


def build_diagram_spec(
    *,
    alt_text: str,
    points: dict[str, dict[str, Any]],
    segments: list[dict[str, Any]],
    angles: list[dict[str, Any]] | None = None,
    polygons: list[dict[str, Any]] | None = None,
    width: int = DEFAULT_VIEWBOX_WIDTH,
    height: int = DEFAULT_VIEWBOX_HEIGHT,
    not_to_scale: bool = True,
) -> dict[str, Any]:
    """Assemble a complete ``diagram_spec`` v1 dictionary."""
    return {
        "version": DIAGRAM_SPEC_VERSION,
        "kind": DIAGRAM_SPEC_KIND,
        "viewBox": {"width": int(width), "height": int(height)},
        "notToScale": bool(not_to_scale),
        "altText": alt_text,
        "points": points,
        "segments": segments,
        "polygons": list(polygons) if polygons is not None else [],
        "angles": list(angles) if angles is not None else [],
    }


# ---------------------------------------------------------------------------
# 5. Rigid Transforms, Fit-and-Centre, and Post-Transform Label Resolution
# ---------------------------------------------------------------------------


def _apply_linear_map(
    dx: float,
    dy: float,
    *,
    flip_x: bool,
    flip_y: bool,
    cos_a: float,
    sin_a: float,
) -> Point2D:
    x = -dx if flip_x else dx
    y = -dy if flip_y else dy
    return (x * cos_a - y * sin_a, x * sin_a + y * cos_a)


def _compute_spec_extents(spec: dict[str, Any]) -> tuple[float, float, float, float]:
    """Compute the tight bounding box enclosing vertices, extended segments, and all label AABBs."""
    from generators.grade9._geometry_layout import (
        LABEL_FONT_SIZE,
        SUBLABEL_FONT_SIZE,
        SUBLABEL_PADDING,
        compute_angle_label_position,
        compute_angle_sublabel_position,
        compute_segment_midpoint_label_position,
        estimate_label_aabb,
        get_drawn_segment_endpoints,
    )

    points = spec.get("points", {})
    segments = spec.get("segments", [])
    angles = spec.get("angles", [])

    xs: list[float] = []
    ys: list[float] = []

    def _include_point(x: float, y: float) -> None:
        xs.append(x)
        ys.append(y)

    def _include_box(box: tuple[float, float, float, float]) -> None:
        xs.extend((box[0], box[2]))
        ys.extend((box[1], box[3]))

    for pt in points.values():
        px, py = float(pt["x"]), float(pt["y"])
        _include_point(px, py)
        lbl = pt.get("label", "")
        if isinstance(lbl, str) and lbl.strip():
            off = pt.get("labelOffset") or {"dx": 0.0, "dy": 0.0}
            lx = px + float(off.get("dx", 0.0))
            ly = py + float(off.get("dy", 0.0))
            _include_box(estimate_label_aabb(lbl, lx, ly, font_size=LABEL_FONT_SIZE))

    for seg in segments:
        if seg.get("from") in points and seg.get("to") in points:
            p1, p2 = get_drawn_segment_endpoints(points, seg)
            _include_point(p1[0], p1[1])
            _include_point(p2[0], p2[1])
            seg_lbl = seg.get("label")
            if isinstance(seg_lbl, str) and seg_lbl.strip():
                lx, ly = compute_segment_midpoint_label_position(points, seg)
                _include_box(estimate_label_aabb(seg_lbl, lx, ly, font_size=LABEL_FONT_SIZE))

    for ang in angles:
        v_id, r1_id, r2_id = ang.get("vertex"), ang.get("ray1"), ang.get("ray2")
        if v_id in points and r1_id in points and r2_id in points:
            ang_lbl = ang.get("label")
            if isinstance(ang_lbl, str) and ang_lbl.strip():
                lx, ly = compute_angle_label_position(points, ang)
                _include_box(estimate_label_aabb(ang_lbl, lx, ly, font_size=LABEL_FONT_SIZE))
            sub_lbl = ang.get("subLabel")
            if isinstance(sub_lbl, str) and sub_lbl.strip():
                sx, sy = compute_angle_sublabel_position(points, ang)
                _include_box(
                    estimate_label_aabb(
                        sub_lbl, sx, sy, font_size=SUBLABEL_FONT_SIZE, padding=SUBLABEL_PADDING
                    )
                )
            leader_to = ang.get("leaderTo")
            if isinstance(leader_to, dict):
                _include_point(float(leader_to["x"]), float(leader_to["y"]))

    if not xs:
        return (0.0, 0.0, 0.0, 0.0)
    return (min(xs), min(ys), max(xs), max(ys))


def _spec_has_bounds_overflow(
    spec: dict[str, Any],
    width: float,
    height: float,
    margin: float = DEFAULT_BOUNDS_MARGIN,
) -> bool:
    """Return True if any vertex, extended endpoint, leader target, or label AABB corner clips the margin."""
    from generators.grade9._geometry_layout import (
        LABEL_FONT_SIZE,
        SUBLABEL_FONT_SIZE,
        SUBLABEL_PADDING,
        compute_angle_label_position,
        compute_angle_sublabel_position,
        compute_segment_midpoint_label_position,
        estimate_label_aabb,
        get_drawn_segment_endpoints,
    )

    points = spec.get("points", {})
    segments = spec.get("segments", [])
    angles = spec.get("angles", [])

    def _pt_out(x: float, y: float) -> bool:
        return x < margin or x > width - margin or y < margin or y > height - margin

    def _box_out(box: tuple[float, float, float, float]) -> bool:
        corners = (
            (box[0], box[1]),
            (box[2], box[1]),
            (box[0], box[3]),
            (box[2], box[3]),
        )
        return any(_pt_out(cx, cy) for cx, cy in corners)

    for pt in points.values():
        px, py = float(pt["x"]), float(pt["y"])
        if _pt_out(px, py):
            return True
        lbl = pt.get("label", "")
        if isinstance(lbl, str) and lbl.strip():
            off = pt.get("labelOffset") or {"dx": 0.0, "dy": 0.0}
            lx = px + float(off.get("dx", 0.0))
            ly = py + float(off.get("dy", 0.0))
            if _box_out(estimate_label_aabb(lbl, lx, ly, font_size=LABEL_FONT_SIZE)):
                return True

    for seg in segments:
        if seg.get("from") in points and seg.get("to") in points:
            p1, p2 = get_drawn_segment_endpoints(points, seg)
            if _pt_out(p1[0], p1[1]) or _pt_out(p2[0], p2[1]):
                return True
            seg_lbl = seg.get("label")
            if isinstance(seg_lbl, str) and seg_lbl.strip():
                lx, ly = compute_segment_midpoint_label_position(points, seg)
                if _box_out(estimate_label_aabb(seg_lbl, lx, ly, font_size=LABEL_FONT_SIZE)):
                    return True

    for ang in angles:
        v_id, r1_id, r2_id = ang.get("vertex"), ang.get("ray1"), ang.get("ray2")
        if v_id in points and r1_id in points and r2_id in points:
            ang_lbl = ang.get("label")
            if isinstance(ang_lbl, str) and ang_lbl.strip():
                lx, ly = compute_angle_label_position(points, ang)
                if _box_out(estimate_label_aabb(ang_lbl, lx, ly, font_size=LABEL_FONT_SIZE)):
                    return True
            sub_lbl = ang.get("subLabel")
            if isinstance(sub_lbl, str) and sub_lbl.strip():
                sx, sy = compute_angle_sublabel_position(points, ang)
                if _box_out(
                    estimate_label_aabb(
                        sub_lbl, sx, sy, font_size=SUBLABEL_FONT_SIZE, padding=SUBLABEL_PADDING
                    )
                ):
                    return True
            leader_to = ang.get("leaderTo")
            if isinstance(leader_to, dict):
                if _pt_out(float(leader_to["x"]), float(leader_to["y"])):
                    return True

    return False


def _compute_geometry_extents(
    points: dict[str, dict[str, Any]],
    segments: list[dict[str, Any]],
) -> tuple[float, float, float, float]:
    """Compute the tight bounding box of vertices and ray extension endpoints only (no labels)."""
    from generators.grade9._geometry_layout import get_drawn_segment_endpoints

    xs: list[float] = []
    ys: list[float] = []
    for pt in points.values():
        xs.append(float(pt["x"]))
        ys.append(float(pt["y"]))
    for seg in segments:
        if seg.get("from") in points and seg.get("to") in points:
            p1, p2 = get_drawn_segment_endpoints(points, seg)
            xs.extend((p1[0], p2[0]))
            ys.extend((p1[1], p2[1]))
    if not xs:
        return (0.0, 0.0, 0.0, 0.0)
    return (min(xs), min(ys), max(xs), max(ys))


def _translate_spec_geometry(
    spec: dict[str, Any],
    dx: float,
    dy: float,
) -> None:
    """Translate all points, labelAnchor, and leaderTo coordinates by ``(dx, dy)`` in place."""
    for pt in spec.get("points", {}).values():
        pt["x"] = _clean_coord(float(pt["x"]) + dx)
        pt["y"] = _clean_coord(float(pt["y"]) + dy)
    for ang in spec.get("angles", []):
        if isinstance(ang.get("labelAnchor"), dict):
            ang["labelAnchor"] = {
                "x": _clean_coord(float(ang["labelAnchor"]["x"]) + dx),
                "y": _clean_coord(float(ang["labelAnchor"]["y"]) + dy),
            }
        if isinstance(ang.get("leaderTo"), dict):
            ang["leaderTo"] = {
                "x": _clean_coord(float(ang["leaderTo"]["x"]) + dx),
                "y": _clean_coord(float(ang["leaderTo"]["y"]) + dy),
            }


def _scale_spec_around_point(
    spec: dict[str, Any],
    origin_x: float,
    origin_y: float,
    scale: float,
) -> None:
    """Uniformly scale points, segment extensions, and existing anchors around ``(origin_x, origin_y)``."""
    for pt in spec.get("points", {}).values():
        pt["x"] = _clean_coord(origin_x + (float(pt["x"]) - origin_x) * scale)
        pt["y"] = _clean_coord(origin_y + (float(pt["y"]) - origin_y) * scale)
    for seg in spec.get("segments", []):
        if float(seg.get("extendStart", 0.0) or 0.0) > 0.0:
            seg["extendStart"] = _clean_coord(float(seg["extendStart"]) * scale)
        if float(seg.get("extendEnd", 0.0) or 0.0) > 0.0:
            seg["extendEnd"] = _clean_coord(float(seg["extendEnd"]) * scale)
    for ang in spec.get("angles", []):
        if isinstance(ang.get("labelAnchor"), dict):
            ax = float(ang["labelAnchor"]["x"])
            ay = float(ang["labelAnchor"]["y"])
            ang["labelAnchor"] = {
                "x": _clean_coord(origin_x + (ax - origin_x) * scale),
                "y": _clean_coord(origin_y + (ay - origin_y) * scale),
            }
        if isinstance(ang.get("leaderTo"), dict):
            tx = float(ang["leaderTo"]["x"])
            ty = float(ang["leaderTo"]["y"])
            ang["leaderTo"] = {
                "x": _clean_coord(origin_x + (tx - origin_x) * scale),
                "y": _clean_coord(origin_y + (ty - origin_y) * scale),
            }


def _fit_and_centre_geometry_bidirectional(
    spec: dict[str, Any],
    *,
    inner_margin: float = 36.0,
    fill_ratio: float = 0.84,
) -> None:
    """Bidirectionally scale geometry (points + ray extensions) and centre inside ``viewBox``."""
    view_box = spec["viewBox"]
    width = float(view_box["width"])
    height = float(view_box["height"])
    points = spec["points"]
    segments = spec["segments"]
    if not points:
        return

    min_x, min_y, max_x, max_y = _compute_geometry_extents(points, segments)
    bw = max_x - min_x
    bh = max_y - min_y
    if bw < 1e-6 and bh < 1e-6:
        return

    avail_w = max(10.0, width - 2.0 * inner_margin)
    avail_h = max(10.0, height - 2.0 * inner_margin)
    target_w = avail_w * fill_ratio
    target_h = avail_h * fill_ratio

    ratios: list[float] = []
    if bw > 1e-6:
        ratios.append(target_w / bw)
    if bh > 1e-6:
        ratios.append(target_h / bh)
    raw_scale = min(ratios) if ratios else 1.0
    scale = max(0.55, min(1.95, raw_scale))

    mid_x = (min_x + max_x) / 2.0
    mid_y = (min_y + max_y) / 2.0
    if abs(scale - 1.0) > 1e-4:
        _scale_spec_around_point(spec, mid_x, mid_y, scale)

    min_x, min_y, max_x, max_y = _compute_geometry_extents(points, segments)
    shift_x = width / 2.0 - (min_x + max_x) / 2.0
    shift_y = height / 2.0 - (min_y + max_y) / 2.0
    _translate_spec_geometry(spec, shift_x, shift_y)


def transform_diagram_spec(
    spec: dict[str, Any],
    *,
    rotation_deg: float = 0.0,
    flip_x: bool = False,
    flip_y: bool = False,
    margin: float = 24.0,
    recompute_vertex_labels: bool = True,
    resolve_angle_labels: bool = True,
) -> dict[str, Any]:
    """Apply flips, rotation, bidirectional auto-fit, mark/label placement, and recentering."""
    from generators.grade9._geometry_layout import (
        LABEL_FONT_SIZE,
        SUBLABEL_FONT_SIZE,
        SUBLABEL_PADDING,
        auto_place_segment_label_with_meta,
        auto_place_vertex_label_offset,
        compute_angle_sublabel_position,
        compute_segment_midpoint_label_position,
        compute_unobstructed_mark_positions,
        estimate_label_aabb,
        resolve_angle_label_placement,
        safe_arc_radius,
    )

    out = copy.deepcopy(spec)
    points: dict[str, dict[str, Any]] = out.get("points", {})
    segments: list[dict[str, Any]] = out.get("segments", [])
    angles: list[dict[str, Any]] = out.get("angles", [])

    if not points:
        return out

    # Preserve original preferred arc radii so Step D always recomputes from un-shrunk targets.
    original_arc_radii = [float(ang.get("radius", 24.0)) for ang in angles]

    # Step A: Rigid flip + rotation around point centroid.
    cx = sum(float(pt["x"]) for pt in points.values()) / len(points)
    cy = sum(float(pt["y"]) for pt in points.values()) / len(points)
    rot_norm = float(rotation_deg) % 360.0
    rad = deg_to_rad(rot_norm)
    cos_a = math.cos(rad)
    sin_a = math.sin(rad)

    for pt in points.values():
        dx = float(pt["x"]) - cx
        dy = float(pt["y"]) - cy
        rx, ry = _apply_linear_map(dx, dy, flip_x=flip_x, flip_y=flip_y, cos_a=cos_a, sin_a=sin_a)
        pt["x"] = _clean_coord(cx + rx)
        pt["y"] = _clean_coord(cy + ry)

        off = pt.get("labelOffset")
        if isinstance(off, dict):
            odx, ody = _apply_linear_map(
                float(off.get("dx", 0.0)),
                float(off.get("dy", 0.0)),
                flip_x=flip_x,
                flip_y=flip_y,
                cos_a=cos_a,
                sin_a=sin_a,
            )
            pt["labelOffset"] = {"dx": _clean_coord(odx), "dy": _clean_coord(ody)}

    for seg in segments:
        off = seg.get("labelOffset")
        if isinstance(off, dict):
            odx, ody = _apply_linear_map(
                float(off.get("dx", 0.0)),
                float(off.get("dy", 0.0)),
                flip_x=flip_x,
                flip_y=flip_y,
                cos_a=cos_a,
                sin_a=sin_a,
            )
            seg["labelOffset"] = {"dx": _clean_coord(odx), "dy": _clean_coord(ody)}

    for ang in angles:
        if isinstance(ang.get("labelAnchor"), dict):
            adx = float(ang["labelAnchor"]["x"]) - cx
            ady = float(ang["labelAnchor"]["y"]) - cy
            rax, ray = _apply_linear_map(
                adx, ady, flip_x=flip_x, flip_y=flip_y, cos_a=cos_a, sin_a=sin_a
            )
            ang["labelAnchor"] = {"x": _clean_coord(cx + rax), "y": _clean_coord(cy + ray)}
        if isinstance(ang.get("leaderTo"), dict):
            ldx = float(ang["leaderTo"]["x"]) - cx
            ldy = float(ang["leaderTo"]["y"]) - cy
            rlx, rly = _apply_linear_map(
                ldx, ldy, flip_x=flip_x, flip_y=flip_y, cos_a=cos_a, sin_a=sin_a
            )
            ang["leaderTo"] = {"x": _clean_coord(cx + rlx), "y": _clean_coord(cy + rly)}

    # Step B: Bidirectional uniform scale on geometry only (points + ray extensions) & centre.
    _fit_and_centre_geometry_bidirectional(out, inner_margin=36.0, fill_ratio=0.84)

    view_box = out["viewBox"]
    vb_w = float(view_box["width"])
    vb_h = float(view_box["height"])
    bounds_margin = min(float(margin), DEFAULT_BOUNDS_MARGIN)

    def _run_steps_c_to_i(current: dict[str, Any]) -> tuple[dict[str, Any], bool]:
        cur_points: dict[str, dict[str, Any]] = current["points"]
        cur_angles: list[dict[str, Any]] = current["angles"]

        # Step C: Align parallel segment directions on final scaled points.
        current["segments"] = align_parallel_segment_directions(cur_points, current["segments"])
        cur_segments: list[dict[str, Any]] = current["segments"]

        # Step D: Recompute safe_arc_radius on final scaled coordinates.
        for idx, ang in enumerate(cur_angles):
            if ang.get("kind", "arc") == "arc":
                v_id, r1_id, r2_id = ang["vertex"], ang["ray1"], ang["ray2"]
                if v_id in cur_points and r1_id in cur_points and r2_id in cur_points:
                    pref = original_arc_radii[idx] if idx < len(original_arc_radii) else 24.0
                    has_sub = bool(isinstance(ang.get("subLabel"), str) and ang["subLabel"].strip())
                    ang["radius"] = safe_arc_radius(
                        cur_points, v_id, r1_id, r2_id, preferred=pref, has_sub_label=has_sub
                    )

        # Step E: Place parallel chevrons and tick marks on longest clear spans.
        current = compute_unobstructed_mark_positions(current)
        cur_points = current["points"]
        cur_segments = current["segments"]
        cur_angles = current["angles"]

        # Collect fixed subLabel boxes first so vertex/segment/angle labels avoid them.
        occupied: list[tuple[float, float, float, float]] = []
        for ang in cur_angles:
            sub_lbl = ang.get("subLabel")
            if isinstance(sub_lbl, str) and sub_lbl.strip():
                sx, sy = compute_angle_sublabel_position(cur_points, ang)
                occupied.append(
                    estimate_label_aabb(
                        sub_lbl, sx, sy, font_size=SUBLABEL_FONT_SIZE, padding=SUBLABEL_PADDING
                    )
                )

        # Step F: Refresh vertex label offsets (avoiding rays, right squares, arcs, and marks).
        if recompute_vertex_labels:
            for vid, pt in cur_points.items():
                lbl = pt.get("label", "")
                if isinstance(lbl, str) and lbl.strip():
                    pt["labelOffset"] = auto_place_vertex_label_offset(
                        cur_points,
                        cur_segments,
                        cur_angles,
                        vid,
                        distance=18.0,
                        occupied_boxes=occupied,
                        viewbox=view_box,
                        margin=bounds_margin,
                    )
                    lx = float(pt["x"]) + float(pt["labelOffset"]["dx"])
                    ly = float(pt["y"]) + float(pt["labelOffset"]["dy"])
                    occupied.append(estimate_label_aabb(lbl, lx, ly, font_size=LABEL_FONT_SIZE))
        else:
            for pt in cur_points.values():
                lbl = pt.get("label", "")
                if isinstance(lbl, str) and lbl.strip():
                    off = pt.get("labelOffset") or {"dx": 0.0, "dy": 0.0}
                    lx = float(pt["x"]) + float(off.get("dx", 0.0))
                    ly = float(pt["y"]) + float(off.get("dy", 0.0))
                    occupied.append(estimate_label_aabb(lbl, lx, ly, font_size=LABEL_FONT_SIZE))

        # Step G: Refresh segment labels near clear midpoints, away from arcs and marks.
        # Internal diagonal labels use the diagonal-distance guard + halo placement so they
        # are never pushed closer to an outer polygon edge than to their own diagonal.
        cur_polygons: list[dict[str, Any]] = current.get("polygons", [])
        for seg_idx, seg in enumerate(cur_segments):
            seg_lbl = seg.get("label")
            if isinstance(seg_lbl, str) and seg_lbl.strip():
                new_off, use_halo = auto_place_segment_label_with_meta(
                    cur_points,
                    cur_segments,
                    seg_idx,
                    polygons=cur_polygons,
                    angles=cur_angles,
                    occupied_boxes=occupied,
                    viewbox=view_box,
                    margin=bounds_margin,
                )
                seg["labelOffset"] = new_off
                if use_halo:
                    seg["labelHalo"] = True
                lx, ly = compute_segment_midpoint_label_position(cur_points, seg)
                occupied.append(estimate_label_aabb(seg_lbl, lx, ly, font_size=LABEL_FONT_SIZE))

        # Step H: Resolve angle labels (interior-first, deeper interior bisector, safe exterior).
        if resolve_angle_labels:
            current = resolve_angle_label_placement(current)

        # Step I: Final translation-only recentering nudge including all label AABBs.
        min_x, min_y, max_x, max_y = _compute_spec_extents(current)
        shift_x = vb_w / 2.0 - (min_x + max_x) / 2.0
        shift_y = vb_h / 2.0 - (min_y + max_y) / 2.0
        if abs(shift_x) > 0.05 or abs(shift_y) > 0.05:
            _translate_spec_geometry(current, shift_x, shift_y)

        overflows = _spec_has_bounds_overflow(current, vb_w, vb_h, DEFAULT_BOUNDS_MARGIN)
        return current, overflows

    out, overflows = _run_steps_c_to_i(out)
    for _ in range(3):
        if not overflows:
            break
        cur_pts = out["points"]
        cent_x = sum(float(pt["x"]) for pt in cur_pts.values()) / len(cur_pts)
        cent_y = sum(float(pt["y"]) for pt in cur_pts.values()) / len(cur_pts)
        _scale_spec_around_point(out, cent_x, cent_y, 0.90)
        for ang in out.get("angles", []):
            ang.pop("labelAnchor", None)
            ang.pop("leaderTo", None)
        out, overflows = _run_steps_c_to_i(out)

    return out


def verify_vertex_correspondence(
    tri1: str,
    tri2: str,
    vertex_map: dict[str, str],
) -> bool:
    """Verify strict 1-to-1 corresponding vertex order between ``tri1`` and ``tri2`` under ``vertex_map``.

    Accepts vertex triples with or without a leading ``△`` / ``\\triangle`` marker (e.g.
    ``'ABC'``, ``'△ABC'``) and supports both forward (``tri1 -> tri2``) and swapped
    (``tri2 -> tri1``) triangle ordering while rejecting broken vertex correspondence.
    """
    if not isinstance(tri1, str) or not isinstance(tri2, str) or not isinstance(vertex_map, dict):
        return False

    def _clean_tri(raw: str) -> str | None:
        s = raw.strip()
        for prefix in (r"\triangle", r"\Delta", "△"):
            if s.startswith(prefix):
                s = s[len(prefix) :].strip()
        s = "".join(s.split())
        if len(s) != 3 or not all("A" <= ch <= "Z" for ch in s) or len(set(s)) != 3:
            return None
        return s

    v1 = _clean_tri(tri1)
    v2 = _clean_tri(tri2)
    if v1 is None or v2 is None:
        return False

    clean_map: dict[str, str] = {}
    for k, v in vertex_map.items():
        if not isinstance(k, str) or not isinstance(v, str):
            return False
        ks, vs = k.strip(), v.strip()
        if len(ks) != 1 or len(vs) != 1 or not ("A" <= ks <= "Z") or not ("A" <= vs <= "Z"):
            return False
        clean_map[ks] = vs

    if len(clean_map) != 3 or len(set(clean_map.values())) != 3:
        return False

    fwd_ok = all(clean_map.get(a) == b for a, b in zip(v1, v2, strict=True))
    if fwd_ok:
        return True
    rev_ok = all(clean_map.get(b) == a for a, b in zip(v1, v2, strict=True))
    return rev_ok


def __getattr__(name: str) -> Any:
    """Lazily re-export layout, validation, and fingerprinting symbols without circular imports."""
    if name in _REEXPORTED_LAYOUT_SYMBOLS:
        from generators.grade9 import _geometry_layout as layout_mod

        for sym in _REEXPORTED_LAYOUT_SYMBOLS:
            globals()[sym] = getattr(layout_mod, sym)
        return globals()[name]
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
