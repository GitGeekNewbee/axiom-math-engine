"""Six deterministic Grade 9 CAPS Linear Graphs Cartesian preview topologies.

Used by ``GET /v1/dev/cartesian-preview`` and the 200-seed Stage 0 validation suite
to verify ``kind: "cartesian"`` v1.0 schema compliance, SA decimal-comma and
``(x ; y)`` semicolon notation, analytic line clipping, and mobile (360 px)
AABB collision-free layout across all Grade 9 Linear Graphs use cases.
"""

from __future__ import annotations

import random
from decimal import Decimal
from typing import Any

from generators.grade9._cartesian import (
    build_cartesian_spec,
    format_sa_coord,
    format_sa_linear_equation,
    format_sa_number,
    make_cartesian_line,
    make_cartesian_point,
    make_gradient_triangle,
)
from generators.grade9._cartesian_layout import validate_cartesian_spec

CARTESIAN_PREVIEW_FAMILIES: tuple[str, ...] = (
    "positive_gradient_intercepts",
    "negative_gradient_origin",
    "horizontal_vertical_lines",
    "intersecting_linear_system",
    "decimal_comma_fractional_intercepts",
    "dense_multi_point_table_plot",
)


def _select_tick_step(span: int) -> int:
    """Choose a mobile-readable tick label step so every axis keeps >= 24 px per tick."""
    if span <= 10:
        return 1
    if span <= 20:
        return 2
    if span <= 30:
        return 3
    return 4


def _make_axes_config(
    x_min: int,
    x_max: int,
    y_min: int,
    y_max: int,
    *,
    show_minor_grid: bool = False,
) -> dict[str, Any]:
    return {
        "xLabel": "x",
        "yLabel": "y",
        "originLabel": "0",
        "arrows": True,
        "showGrid": True,
        "showMinorGrid": show_minor_grid,
        "showTickLabels": True,
        "tickLabelHalo": True,
        "xTickStep": _select_tick_step(x_max - x_min),
        "yTickStep": _select_tick_step(y_max - y_min),
    }


def _build_positive_gradient_intercepts(seed: int) -> dict[str, Any]:
    """Topology 1: Positive gradient with clear x- and y-intercepts and gradient triangle."""
    rng = random.Random(seed * 1013 + 11)
    if seed == 1:
        m = 2
        x_int = 2
        c = -4
    else:
        m = rng.choice([1, 2, 3])
        x_int = rng.choice([1, 2, 3, -1, -2, -3])
        c = -m * x_int
        if abs(c) > 6:
            x_int = 1 if x_int > 0 else -1
            c = -m * x_int

    # Keep domain symmetric or balanced around both intercepts with clean mobile ticks.
    max_x = max(5, abs(x_int) + 3)
    max_y = max(5, abs(c) + 2, abs(m * 1 + c) + 2)
    # Clamp max_y to even value if > 5 so step-2 ticks align cleanly with endpoints.
    if max_y > 5 and max_y % 2 != 0:
        max_y += 1
    if max_x > 5 and max_x % 2 != 0:
        max_x += 1

    domain = {
        "xMin": -max_x,
        "xMax": max_x,
        "yMin": -max_y,
        "yMax": max_y,
        "xStep": 1,
        "yStep": 1 if max_y <= 5 else 2,
    }
    axes = _make_axes_config(-max_x, max_x, -max_y, max_y)
    eq_label = format_sa_linear_equation(slope=m, y_intercept=c)

    # Choose gradient triangle from y-intercept (0, c) to x-intercept (x_int, 0).
    p_left = (0, c) if x_int > 0 else (x_int, 0)
    p_right = (x_int, 0) if x_int > 0 else (0, c)
    tri_dx = p_right[0] - p_left[0]
    tri_dy = p_right[1] - p_left[1]

    lines = [
        make_cartesian_line(
            "line_primary",
            domain=domain,
            slope=m,
            y_intercept=c,
            label=eq_label,
            style="solid",
            color_role="primary",
            arrows=True,
            highlight_id="line_main",
        )
    ]
    points = [
        make_cartesian_point(
            "pt_x_int",
            x_int,
            0,
            show_coords=True,
            marker="filled",
            color_role="primary",
            highlight_id="x_intercept",
        ),
        make_cartesian_point(
            "pt_y_int",
            0,
            c,
            show_coords=True,
            marker="filled",
            color_role="secondary",
            highlight_id="y_intercept",
        ),
    ]
    annotations = [
        make_gradient_triangle(
            "tri_grad",
            p_left,
            p_right,
            corner="horizontal_first",
            rise_label=f"Δy = {format_sa_number(tri_dy)}",
            run_label=f"Δx = {format_sa_number(tri_dx)}",
            color_role="accent",
            highlight_id="gradient_triangle",
        )
    ]
    return build_cartesian_spec(
        domain=domain,
        axes=axes,
        lines=lines,
        points=points,
        annotations=annotations,
        alt_text=(
            f"Cartesian plane showing the straight line {eq_label} with x-intercept "
            f"{format_sa_coord(x_int, 0)}, y-intercept {format_sa_coord(0, c)}, "
            f"and a right-angle gradient triangle with Δy = {format_sa_number(tri_dy)} "
            f"and Δx = {format_sa_number(tri_dx)}."
        ),
    )


def _build_negative_gradient_origin(seed: int) -> dict[str, Any]:
    """Topology 2: Negative gradient passing through (0 ; 0) with QII and QIV points."""
    rng = random.Random(seed * 1019 + 23)
    if seed == 1:
        m = -3
        x_q2, x_q4 = -1, 1
    else:
        m = rng.choice([-1, -2, -3, -4])
        if abs(m) <= 2:
            x_q2 = rng.choice([-2, -1])
            x_q4 = rng.choice([1, 2])
        else:
            x_q2 = -1
            x_q4 = 1

    y_q2 = m * x_q2
    y_q4 = m * x_q4
    max_x = max(4, abs(x_q2) + 2, abs(x_q4) + 2)
    max_y = max(5, abs(y_q2) + 2, abs(y_q4) + 2)
    if max_y > 5 and max_y % 2 != 0:
        max_y += 1
    if max_x > 5 and max_x % 2 != 0:
        max_x += 1

    domain = {
        "xMin": -max_x,
        "xMax": max_x,
        "yMin": -max_y,
        "yMax": max_y,
        "xStep": 1,
        "yStep": 1 if max_y <= 5 else 2,
    }
    axes = _make_axes_config(-max_x, max_x, -max_y, max_y)
    eq_label = format_sa_linear_equation(slope=m, y_intercept=0)

    lines = [
        make_cartesian_line(
            "line_neg_origin",
            domain=domain,
            slope=m,
            y_intercept=0,
            label=eq_label,
            style="solid",
            color_role="primary",
            arrows=True,
            highlight_id="line_origin",
        )
    ]
    points = [
        make_cartesian_point(
            "pt_q2",
            x_q2,
            y_q2,
            prefix="A",
            show_coords=True,
            marker="filled",
            color_role="primary",
            highlight_id="pt_q2",
        ),
        make_cartesian_point(
            "pt_origin",
            0,
            0,
            label="O(0 ; 0)",
            show_coords=True,
            marker="hollow",
            color_role="accent",
            highlight_id="origin",
        ),
        make_cartesian_point(
            "pt_q4",
            x_q4,
            y_q4,
            prefix="B",
            show_coords=True,
            marker="filled",
            color_role="primary",
            highlight_id="pt_q4",
        ),
    ]
    return build_cartesian_spec(
        domain=domain,
        axes=axes,
        lines=lines,
        points=points,
        alt_text=(
            f"Cartesian plane showing {eq_label} passing through the origin O(0 ; 0) "
            f"with plotted points A{format_sa_coord(x_q2, y_q2)} in Quadrant II and "
            f"B{format_sa_coord(x_q4, y_q4)} in Quadrant IV."
        ),
    )


def _build_horizontal_vertical_lines(seed: int) -> dict[str, Any]:
    """Topology 3: Horizontal line y = c and vertical line x = k intersecting at (k ; c)."""
    rng = random.Random(seed * 1021 + 37)
    if seed == 1:
        vx = -2
        hy = 3
    else:
        vx = rng.choice([-4, -3, -2, -1, 1, 2, 3, 4])
        hy = rng.choice([-4, -3, -2, -1, 1, 2, 3, 4])

    max_x = max(5, abs(vx) + 2)
    max_y = max(5, abs(hy) + 2)
    if max_x > 5 and max_x % 2 != 0:
        max_x += 1
    if max_y > 5 and max_y % 2 != 0:
        max_y += 1

    domain = {
        "xMin": -max_x,
        "xMax": max_x,
        "yMin": -max_y,
        "yMax": max_y,
        "xStep": 1 if max_x <= 5 else 2,
        "yStep": 1 if max_y <= 5 else 2,
    }
    axes = _make_axes_config(-max_x, max_x, -max_y, max_y)
    h_label = format_sa_linear_equation(slope=0, y_intercept=hy)
    v_label = format_sa_linear_equation(vertical_x=vx)

    lines = [
        make_cartesian_line(
            "line_horizontal",
            domain=domain,
            slope=0,
            y_intercept=hy,
            label=h_label,
            style="solid",
            color_role="primary",
            arrows=True,
            highlight_id="horizontal_line",
        ),
        make_cartesian_line(
            "line_vertical",
            domain=domain,
            vertical_x=vx,
            label=v_label,
            style="dashed",
            color_role="secondary",
            arrows=True,
            highlight_id="vertical_line",
        ),
    ]
    points = [
        make_cartesian_point(
            "pt_intersection",
            vx,
            hy,
            prefix="P",
            show_coords=True,
            marker="filled",
            color_role="accent",
            highlight_id="intersection",
        )
    ]
    return build_cartesian_spec(
        domain=domain,
        axes=axes,
        lines=lines,
        points=points,
        alt_text=(
            f"Cartesian plane showing the horizontal line {h_label} and vertical dashed line "
            f"{v_label} intersecting at P{format_sa_coord(vx, hy)}."
        ),
    )


def _build_intersecting_linear_system(seed: int) -> dict[str, Any]:
    """Topology 4: Two intersecting straight lines meeting at an exact highlighted point."""
    rng = random.Random(seed * 1031 + 53)
    if seed == 1:
        m1, c1 = 1, 1
        m2, c2 = -2, 7
        ix, iy = 2, 3
    else:
        ix = rng.choice([-2, -1, 1, 2, 3])
        iy = rng.choice([-3, -2, -1, 1, 2, 3, 4])
        m1 = rng.choice([1, 2])
        m2 = rng.choice([-1, -2, -3])
        c1 = iy - m1 * ix
        c2 = iy - m2 * ix

    max_x = max(6, abs(ix) + 4)
    max_y = max(8, abs(iy) + 4, abs(c1) + 1, abs(c2) + 1)
    if max_x % 2 != 0:
        max_x += 1
    if max_y % 2 != 0:
        max_y += 1

    domain = {
        "xMin": -max_x,
        "xMax": max_x,
        "yMin": -max_y,
        "yMax": max_y,
        "xStep": 2,
        "yStep": 2,
    }
    axes = _make_axes_config(-max_x, max_x, -max_y, max_y)
    eq1 = format_sa_linear_equation(slope=m1, y_intercept=c1)
    eq2 = format_sa_linear_equation(slope=m2, y_intercept=c2)

    lines = [
        make_cartesian_line(
            "line_sys_1",
            domain=domain,
            slope=m1,
            y_intercept=c1,
            label=eq1,
            style="solid",
            color_role="primary",
            arrows=True,
            highlight_id="line_1",
        ),
        make_cartesian_line(
            "line_sys_2",
            domain=domain,
            slope=m2,
            y_intercept=c2,
            label=eq2,
            style="solid",
            color_role="secondary",
            arrows=True,
            highlight_id="line_2",
        ),
    ]
    points = [
        make_cartesian_point(
            "pt_sys_intersect",
            ix,
            iy,
            prefix="P",
            show_coords=True,
            marker="filled",
            color_role="accent",
            highlight_id="intersection",
        )
    ]
    return build_cartesian_spec(
        domain=domain,
        axes=axes,
        lines=lines,
        points=points,
        alt_text=(
            f"Cartesian plane showing two intersecting straight lines {eq1} and {eq2} "
            f"meeting at P{format_sa_coord(ix, iy)}."
        ),
    )


def _build_decimal_comma_fractional_intercepts(seed: int) -> dict[str, Any]:
    """Topology 5: Half-integer gradients / fractional intercepts stressing SA decimal commas."""
    rng = random.Random(seed * 1033 + 67)
    if seed == 1:
        m = Decimal("1.5")
        c = Decimal("-3")
        # Intercepts (2 ; 0) and (0 ; -3) plus decimal-comma plotted point (1 ; -1,5).
        x_int = Decimal("2")
        extra_pt = (Decimal("1"), Decimal("-1.5"))
    else:
        variant = seed % 3
        if variant == 0:
            # Half-integer slope with integer x-intercept and fractional midpoint.
            m = rng.choice([Decimal("1.5"), Decimal("-1.5"), Decimal("0.5"), Decimal("-0.5")])
            c = Decimal(rng.choice([-3, -2, -1, 1, 2, 3]))
            x_int = -c / m
            # Keep x_int cleanly representable with at most 2 decimals inside [-5, 5].
            if abs(x_int) > Decimal("4.5") or (x_int * 4) % 1 != 0:
                m = Decimal("1.5") if m > 0 else Decimal("-1.5")
                c = Decimal("-3") if m > 0 else Decimal("3")
                x_int = -c / m
            extra_x = Decimal("1") if x_int != Decimal("1") else Decimal("-1")
            extra_pt = (extra_x, m * extra_x + c)
        elif variant == 1:
            # Integer slope with half-integer x-intercept like (-1,5 ; 0) or (2,5 ; 0).
            m = Decimal(rng.choice([2, -2]))
            c = Decimal(rng.choice([3, -3, 5, -5]))
            x_int = -c / m
            extra_x = Decimal("1") if abs(m + c) <= 5 else Decimal("-1")
            extra_pt = (extra_x, m * extra_x + c)
        else:
            # Half-integer y-intercept and half-integer slope.
            m = rng.choice([Decimal("0.5"), Decimal("-0.5"), Decimal("1.5"), Decimal("-1.5")])
            c = rng.choice([Decimal("1.5"), Decimal("-1.5"), Decimal("2.5"), Decimal("-2.5")])
            x_int = -c / m
            if abs(x_int) > Decimal("5") or (x_int * 4) % 1 != 0:
                m = Decimal("1.5")
                c = Decimal("2.25")
                x_int = Decimal("-1.5")
            extra_pt = (Decimal("2"), m * Decimal("2") + c)

    max_x = max(5, int(abs(x_int)) + 2, int(abs(extra_pt[0])) + 2)
    max_y = max(5, int(abs(c)) + 2, int(abs(extra_pt[1])) + 2)
    if max_x > 5 and max_x % 2 != 0:
        max_x += 1
    if max_y > 5 and max_y % 2 != 0:
        max_y += 1

    domain = {
        "xMin": -max_x,
        "xMax": max_x,
        "yMin": -max_y,
        "yMax": max_y,
        "xStep": 1 if max_x <= 5 else 2,
        "yStep": 1 if max_y <= 5 else 2,
    }
    axes = _make_axes_config(-max_x, max_x, -max_y, max_y, show_minor_grid=True)
    eq_label = format_sa_linear_equation(slope=m, y_intercept=c)

    lines = [
        make_cartesian_line(
            "line_decimal",
            domain=domain,
            slope=m,
            y_intercept=c,
            label=eq_label,
            style="solid",
            color_role="primary",
            arrows=True,
            highlight_id="line_decimal",
        )
    ]
    points = [
        make_cartesian_point(
            "pt_dec_xint",
            x_int,
            0,
            show_coords=True,
            marker="filled",
            color_role="primary",
            highlight_id="x_intercept",
        ),
        make_cartesian_point(
            "pt_dec_yint",
            0,
            c,
            show_coords=True,
            marker="filled",
            color_role="secondary",
            highlight_id="y_intercept",
        ),
    ]
    # Include the fractional plotted point if distinct from both intercepts.
    if (extra_pt[0] != 0 or extra_pt[1] != c) and (extra_pt[0] != x_int or extra_pt[1] != 0):
        points.append(
            make_cartesian_point(
                "pt_dec_mid",
                extra_pt[0],
                extra_pt[1],
                show_coords=True,
                marker="hollow",
                color_role="accent",
                highlight_id="fractional_point",
            )
        )

    return build_cartesian_spec(
        domain=domain,
        axes=axes,
        lines=lines,
        points=points,
        alt_text=(
            f"Cartesian plane showing {eq_label} with South African decimal-comma coordinates, "
            f"x-intercept {format_sa_coord(x_int, 0)}, and y-intercept {format_sa_coord(0, c)}."
        ),
    )


def _build_dense_multi_point_table_plot(seed: int) -> dict[str, Any]:
    """Topology 6: Dense 4–5 plotted table points spanning negative and positive quadrants."""
    rng = random.Random(seed * 1039 + 89)
    if seed == 1:
        m = Decimal("1")
        c = Decimal("1")
        xs = [-2, -1, 0, 1, 2]
    else:
        m = rng.choice([Decimal("1"), Decimal("-1"), Decimal("2"), Decimal("-2"), Decimal("0.5"), Decimal("-0.5")])
        c = Decimal(rng.choice([-2, -1, 0, 1, 2]))
        if abs(m) == Decimal("2"):
            xs = [-2, -1, 0, 1, 2] if (seed % 2 == 1) else [-2, -1, 1, 2]
        elif abs(m) == Decimal("0.5"):
            xs = [-4, -2, 0, 2, 4]
        else:
            xs = [-2, -1, 0, 1, 2] if (seed % 2 == 1) else [-3, -1, 0, 1, 3]

    pts_math = [(Decimal(x), m * Decimal(x) + c) for x in xs]
    max_abs_x = max(int(abs(px)) for px, _ in pts_math)
    max_abs_y = max(int(abs(py)) for _, py in pts_math)

    max_x = max(5, max_abs_x + 2)
    max_y = max(5, max_abs_y + 2)
    if max_x > 5 and max_x % 2 != 0:
        max_x += 1
    if max_y > 5 and max_y % 2 != 0:
        max_y += 1

    domain = {
        "xMin": -max_x,
        "xMax": max_x,
        "yMin": -max_y,
        "yMax": max_y,
        "xStep": 1 if max_x <= 5 else 2,
        "yStep": 1 if max_y <= 5 else 2,
    }
    axes = _make_axes_config(-max_x, max_x, -max_y, max_y)
    eq_label = format_sa_linear_equation(slope=m, y_intercept=c)

    lines = [
        make_cartesian_line(
            "line_table",
            domain=domain,
            slope=m,
            y_intercept=c,
            label=eq_label,
            style="solid",
            color_role="primary",
            arrows=True,
            highlight_id="line_table",
        )
    ]
    points = [
        make_cartesian_point(
            f"pt_tbl_{idx + 1}",
            px,
            py,
            show_coords=True,
            marker="filled",
            color_role="primary" if idx % 2 == 0 else "secondary",
            highlight_id=f"table_point_{idx + 1}",
        )
        for idx, (px, py) in enumerate(pts_math)
    ]
    coord_list = ", ".join(format_sa_coord(px, py) for px, py in pts_math)
    return build_cartesian_spec(
        domain=domain,
        axes=axes,
        lines=lines,
        points=points,
        alt_text=(
            f"Cartesian plane showing the table plot for {eq_label} with {len(points)} "
            f"plotted points: {coord_list}."
        ),
    )


_FAMILY_BUILDERS = {
    "positive_gradient_intercepts": (
        "Positive Gradient With Intercepts",
        "gr9_pfa_015",
        _build_positive_gradient_intercepts,
    ),
    "negative_gradient_origin": (
        "Negative Gradient Through the Origin",
        "gr9_pfa_016",
        _build_negative_gradient_origin,
    ),
    "horizontal_vertical_lines": (
        "Horizontal and Vertical Lines",
        "gr9_pfa_017",
        _build_horizontal_vertical_lines,
    ),
    "intersecting_linear_system": (
        "Intersecting Linear System",
        "gr9_pfa_018",
        _build_intersecting_linear_system,
    ),
    "decimal_comma_fractional_intercepts": (
        "Decimal-Comma and Fractional Intercepts",
        "gr9_pfa_015",
        _build_decimal_comma_fractional_intercepts,
    ),
    "dense_multi_point_table_plot": (
        "Dense Multi-Point Table Plot",
        "gr9_pfa_017",
        _build_dense_multi_point_table_plot,
    ),
}


def build_seeded_cartesian_topology(family: str, seed: int = 1) -> dict[str, Any]:
    """Build a single deterministically seeded Cartesian diagram spec for ``family``."""
    if family not in _FAMILY_BUILDERS:
        valid = ", ".join(CARTESIAN_PREVIEW_FAMILIES)
        raise ValueError(f"Unknown Cartesian topology family {family!r}. Expected one of: {valid}.")
    _, _, builder = _FAMILY_BUILDERS[family]
    return builder(int(seed))


def build_cartesian_preview_topologies(seed: int = 1) -> list[dict[str, Any]]:
    """Return 6 deterministic, validated ``kind='cartesian'`` v1.0 preview topology items."""
    items: list[dict[str, Any]] = []
    for family in CARTESIAN_PREVIEW_FAMILIES:
        title, concept_tag, builder = _FAMILY_BUILDERS[family]
        spec = builder(int(seed))
        errors = validate_cartesian_spec(spec)
        items.append(
            {
                "id": family,
                "title": title,
                "concept_tag": concept_tag,
                "seed": int(seed),
                "topology": family,
                "diagram_spec": spec,
                "validation_errors": errors,
            }
        )
    return items
