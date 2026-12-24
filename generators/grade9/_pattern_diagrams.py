"""Deterministic visual pattern diagram builders for Grade 9 Numeric and Geometric Patterns.

All builders emit ``diagram_spec`` v1.0 dictionaries (``kind: "euclidean"``) with
optional ``dots`` and ``captions`` primitives calibrated for 360 px mobile screens,
passing ``validate_diagram_spec()`` with zero errors.
"""

from __future__ import annotations

import math
from typing import Any

from generators.grade9._geometry import (
    _clean_coord,
    build_diagram_spec,
    make_polygon,
    make_segment,
)

_PRIMARY_DOT_FILL = "#2563EB"
_PRIMARY_DOT_STROKE = "#1D4ED8"
_ACCENT_DOT_FILL = "#D97706"
_ACCENT_DOT_STROKE = "#B45309"

_PRIMARY_TILE_FILL = "rgba(37, 99, 235, 0.16)"
_ACCENT_TILE_FILL = "rgba(217, 119, 6, 0.24)"

_MIN_FIGURE_SLOT_WIDTH = 56.0
_TOP_PADDING = 24.0
_CAPTION_OFFSET_Y = 30.0
_BOTTOM_PADDING = 26.0
_SIDE_MARGIN = 28.0


def _validate_num_figures(num_figures: int) -> int:
    if isinstance(num_figures, bool) or not isinstance(num_figures, int) or num_figures not in (2, 3, 4):
        raise ValueError(f"num_figures must be 2, 3, or 4 (got {num_figures!r}).")
    return num_figures


def _hidden_point(x: float, y: float, *, show_dot: bool = False) -> dict[str, Any]:
    """Construct an unlabelled structural vertex point with ``hideLabel: True``."""
    return {
        "x": _clean_coord(x),
        "y": _clean_coord(y),
        "label": "",
        "labelOffset": {"dx": 0.0, "dy": 0.0},
        "showDot": bool(show_dot),
        "hideLabel": True,
    }


def _make_caption(x: float, y: float, text: str) -> dict[str, Any]:
    """Construct a figure caption entry for ``diagram_spec['captions']``."""
    return {
        "x": _clean_coord(x),
        "y": _clean_coord(y),
        "text": text,
    }


def _make_dot(
    x: float,
    y: float,
    *,
    r: float = 5.5,
    fill: str = _PRIMARY_DOT_FILL,
    stroke: str = _PRIMARY_DOT_STROKE,
) -> dict[str, Any]:
    """Construct a dot entry for ``diagram_spec['dots']``."""
    return {
        "x": _clean_coord(x),
        "y": _clean_coord(y),
        "r": _clean_coord(r),
        "fill": fill,
        "stroke": stroke,
    }


def _format_figure_alt_text(
    term_counts: list[int],
    unit_singular: str,
    unit_plural: str,
) -> str:
    """Build a South African English descriptive ``altText`` summarising each figure's count."""
    phrases = [
        f"Figure {idx} with {count} {unit_singular if count == 1 else unit_plural}"
        for idx, count in enumerate(term_counts, start=1)
    ]
    if len(phrases) == 1:
        joined = phrases[0]
    elif len(phrases) == 2:
        joined = f"{phrases[0]} and {phrases[1]}"
    else:
        joined = ", ".join(phrases[:-1]) + f", and {phrases[-1]}"
    return f"Visual pattern showing {joined}."


def _layout_figure_slots(
    shape_widths: list[float],
    *,
    gap: float = 42.0,
    min_viewbox_width: int = 540,
) -> tuple[int, list[float], list[float]]:
    """Lay out figures horizontally, returning ``(viewbox_width, shape_left_xs, figure_centres)``."""
    slot_widths = [max(w, _MIN_FIGURE_SLOT_WIDTH) for w in shape_widths]
    total_content = sum(slot_widths) + gap * max(0, len(slot_widths) - 1)
    vb_width = max(int(min_viewbox_width), int(math.ceil(total_content + 2.0 * _SIDE_MARGIN)))
    cursor = (vb_width - total_content) / 2.0

    shape_left_xs: list[float] = []
    centres: list[float] = []
    for raw_w, slot_w in zip(shape_widths, slot_widths, strict=True):
        centre = cursor + slot_w / 2.0
        shape_left_xs.append(centre - raw_w / 2.0)
        centres.append(centre)
        cursor += slot_w + gap
    return vb_width, shape_left_xs, centres


def _assemble_pattern_spec(
    *,
    alt_text: str,
    width: int,
    height: int,
    points: dict[str, dict[str, Any]],
    segments: list[dict[str, Any]],
    polygons: list[dict[str, Any]] | None = None,
    dots: list[dict[str, Any]] | None = None,
    captions: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Assemble a ``diagram_spec`` v1.0 dict with optional ``dots`` and ``captions``."""
    spec = build_diagram_spec(
        alt_text=alt_text,
        points=points,
        segments=segments,
        angles=[],
        polygons=polygons if polygons is not None else [],
        width=width,
        height=height,
        not_to_scale=False,
    )
    if dots:
        spec["dots"] = dots
    if captions:
        spec["captions"] = captions
    return spec


# ---------------------------------------------------------------------------
# 1. Matchstick Chain Builders (Linear T_n = dn + c)
# ---------------------------------------------------------------------------


def build_matchstick_triangles_spec(num_figures: int = 3) -> dict[str, Any]:
    """Joined equilateral triangles in a row: 3; 5; 7; ... (T_n = 2n + 1)."""
    count = _validate_num_figures(num_figures)
    side = 42.0
    tri_h = side * math.sqrt(3.0) / 2.0
    widths = [(n + 1) * (side / 2.0) for n in range(1, count + 1)]
    vb_w, left_xs, centres = _layout_figure_slots(widths, gap=46.0, min_viewbox_width=520)

    y_bot = _TOP_PADDING + tri_h
    caption_y = y_bot + _CAPTION_OFFSET_Y
    vb_h = int(math.ceil(caption_y + _BOTTOM_PADDING))

    points: dict[str, dict[str, Any]] = {}
    segments: list[dict[str, Any]] = []
    captions: list[dict[str, Any]] = []
    term_counts: list[int] = []

    for fig_idx in range(1, count + 1):
        x0 = left_xs[fig_idx - 1]
        for k in range(fig_idx + 2):
            px = x0 + k * (side / 2.0)
            py = y_bot if k % 2 == 0 else y_bot - tri_h
            points[f"f{fig_idx}_p{k}"] = _hidden_point(px, py, show_dot=True)

        seg_idx = 0
        for k in range(fig_idx + 1):
            segments.append(
                make_segment(
                    f"f{fig_idx}_p{k}",
                    f"f{fig_idx}_p{k + 1}",
                    seg_id=f"f{fig_idx}_s{seg_idx}",
                )
            )
            seg_idx += 1
        for k in range(fig_idx):
            segments.append(
                make_segment(
                    f"f{fig_idx}_p{k}",
                    f"f{fig_idx}_p{k + 2}",
                    seg_id=f"f{fig_idx}_s{seg_idx}",
                )
            )
            seg_idx += 1

        captions.append(_make_caption(centres[fig_idx - 1], caption_y, f"Fig. {fig_idx}"))
        term_counts.append(2 * fig_idx + 1)

    return _assemble_pattern_spec(
        alt_text=_format_figure_alt_text(term_counts, "matchstick", "matchsticks"),
        width=vb_w,
        height=vb_h,
        points=points,
        segments=segments,
        captions=captions,
    )


def build_matchstick_squares_spec(num_figures: int = 3) -> dict[str, Any]:
    """Joined squares in a row: 4; 7; 10; ... (T_n = 3n + 1)."""
    count = _validate_num_figures(num_figures)
    side = 36.0 if count <= 3 else 32.0
    widths = [n * side for n in range(1, count + 1)]
    vb_w, left_xs, centres = _layout_figure_slots(widths, gap=46.0, min_viewbox_width=540)

    y_bot = _TOP_PADDING + side
    y_top = _TOP_PADDING
    caption_y = y_bot + _CAPTION_OFFSET_Y
    vb_h = int(math.ceil(caption_y + _BOTTOM_PADDING))

    points: dict[str, dict[str, Any]] = {}
    segments: list[dict[str, Any]] = []
    captions: list[dict[str, Any]] = []
    term_counts: list[int] = []

    for fig_idx in range(1, count + 1):
        x0 = left_xs[fig_idx - 1]
        for k in range(fig_idx + 1):
            px = x0 + k * side
            points[f"f{fig_idx}_b{k}"] = _hidden_point(px, y_bot, show_dot=True)
            points[f"f{fig_idx}_t{k}"] = _hidden_point(px, y_top, show_dot=True)

        seg_idx = 0
        for k in range(fig_idx + 1):
            segments.append(
                make_segment(
                    f"f{fig_idx}_b{k}",
                    f"f{fig_idx}_t{k}",
                    seg_id=f"f{fig_idx}_s{seg_idx}",
                )
            )
            seg_idx += 1
        for k in range(fig_idx):
            segments.append(
                make_segment(
                    f"f{fig_idx}_b{k}",
                    f"f{fig_idx}_b{k + 1}",
                    seg_id=f"f{fig_idx}_s{seg_idx}",
                )
            )
            seg_idx += 1
            segments.append(
                make_segment(
                    f"f{fig_idx}_t{k}",
                    f"f{fig_idx}_t{k + 1}",
                    seg_id=f"f{fig_idx}_s{seg_idx}",
                )
            )
            seg_idx += 1

        captions.append(_make_caption(centres[fig_idx - 1], caption_y, f"Fig. {fig_idx}"))
        term_counts.append(3 * fig_idx + 1)

    return _assemble_pattern_spec(
        alt_text=_format_figure_alt_text(term_counts, "matchstick", "matchsticks"),
        width=vb_w,
        height=vb_h,
        points=points,
        segments=segments,
        captions=captions,
    )


def build_matchstick_houses_spec(num_figures: int = 3) -> dict[str, Any]:
    """Joined square-plus-roof houses in a row: 5; 9; 13; ... (T_n = 4n + 1)."""
    count = _validate_num_figures(num_figures)
    side = 34.0 if count <= 3 else 30.0
    roof_h = side * math.sqrt(3.0) / 2.0
    total_h = side + roof_h
    widths = [n * side for n in range(1, count + 1)]
    vb_w, left_xs, centres = _layout_figure_slots(widths, gap=46.0, min_viewbox_width=540)

    y_apex = _TOP_PADDING
    y_eave = y_apex + roof_h
    y_bot = _TOP_PADDING + total_h
    caption_y = y_bot + _CAPTION_OFFSET_Y
    vb_h = int(math.ceil(caption_y + _BOTTOM_PADDING))

    points: dict[str, dict[str, Any]] = {}
    segments: list[dict[str, Any]] = []
    captions: list[dict[str, Any]] = []
    term_counts: list[int] = []

    for fig_idx in range(1, count + 1):
        x0 = left_xs[fig_idx - 1]
        for k in range(fig_idx + 1):
            px = x0 + k * side
            points[f"f{fig_idx}_b{k}"] = _hidden_point(px, y_bot, show_dot=True)
            points[f"f{fig_idx}_m{k}"] = _hidden_point(px, y_eave, show_dot=True)
        for k in range(fig_idx):
            rx = x0 + (k + 0.5) * side
            points[f"f{fig_idx}_r{k}"] = _hidden_point(rx, y_apex, show_dot=True)

        seg_idx = 0
        # Shared vertical walls (n + 1)
        for k in range(fig_idx + 1):
            segments.append(
                make_segment(
                    f"f{fig_idx}_b{k}",
                    f"f{fig_idx}_m{k}",
                    seg_id=f"f{fig_idx}_s{seg_idx}",
                )
            )
            seg_idx += 1
        # Floors (n) and pitched roof slopes (2n)
        for k in range(fig_idx):
            segments.append(
                make_segment(
                    f"f{fig_idx}_b{k}",
                    f"f{fig_idx}_b{k + 1}",
                    seg_id=f"f{fig_idx}_s{seg_idx}",
                )
            )
            seg_idx += 1
            segments.append(
                make_segment(
                    f"f{fig_idx}_m{k}",
                    f"f{fig_idx}_r{k}",
                    seg_id=f"f{fig_idx}_s{seg_idx}",
                )
            )
            seg_idx += 1
            segments.append(
                make_segment(
                    f"f{fig_idx}_r{k}",
                    f"f{fig_idx}_m{k + 1}",
                    seg_id=f"f{fig_idx}_s{seg_idx}",
                )
            )
            seg_idx += 1

        captions.append(_make_caption(centres[fig_idx - 1], caption_y, f"Fig. {fig_idx}"))
        term_counts.append(4 * fig_idx + 1)

    return _assemble_pattern_spec(
        alt_text=_format_figure_alt_text(term_counts, "matchstick", "matchsticks"),
        width=vb_w,
        height=vb_h,
        points=points,
        segments=segments,
        captions=captions,
    )


def build_matchstick_hexagons_spec(num_figures: int = 3) -> dict[str, Any]:
    """Joined regular hexagons in a row sharing vertical sides: 6; 11; 16; ... (T_n = 5n + 1)."""
    count = _validate_num_figures(num_figures)
    side = 26.0
    hex_w = side * math.sqrt(3.0)
    hex_h = 2.0 * side
    widths = [n * hex_w for n in range(1, count + 1)]
    vb_w, left_xs, centres = _layout_figure_slots(
        widths,
        gap=44.0 if count <= 3 else 34.0,
        min_viewbox_width=560,
    )

    y_top_peak = _TOP_PADDING
    y_top_shoulder = _TOP_PADDING + side / 2.0
    y_bot_shoulder = _TOP_PADDING + 1.5 * side
    y_bot_peak = _TOP_PADDING + hex_h
    caption_y = y_bot_peak + _CAPTION_OFFSET_Y
    vb_h = int(math.ceil(caption_y + _BOTTOM_PADDING))

    points: dict[str, dict[str, Any]] = {}
    segments: list[dict[str, Any]] = []
    captions: list[dict[str, Any]] = []
    term_counts: list[int] = []

    for fig_idx in range(1, count + 1):
        x0 = left_xs[fig_idx - 1]
        for k in range(fig_idx + 1):
            px = x0 + k * hex_w
            points[f"f{fig_idx}_vt{k}"] = _hidden_point(px, y_top_shoulder, show_dot=True)
            points[f"f{fig_idx}_vb{k}"] = _hidden_point(px, y_bot_shoulder, show_dot=True)
        for k in range(fig_idx):
            mx = x0 + (k + 0.5) * hex_w
            points[f"f{fig_idx}_pt{k}"] = _hidden_point(mx, y_top_peak, show_dot=True)
            points[f"f{fig_idx}_pb{k}"] = _hidden_point(mx, y_bot_peak, show_dot=True)

        seg_idx = 0
        # Shared vertical walls (n + 1)
        for k in range(fig_idx + 1):
            segments.append(
                make_segment(
                    f"f{fig_idx}_vt{k}",
                    f"f{fig_idx}_vb{k}",
                    seg_id=f"f{fig_idx}_s{seg_idx}",
                )
            )
            seg_idx += 1
        # Upper and lower roof pairs (4n)
        for k in range(fig_idx):
            for u, v in (
                (f"f{fig_idx}_vt{k}", f"f{fig_idx}_pt{k}"),
                (f"f{fig_idx}_pt{k}", f"f{fig_idx}_vt{k + 1}"),
                (f"f{fig_idx}_vb{k}", f"f{fig_idx}_pb{k}"),
                (f"f{fig_idx}_pb{k}", f"f{fig_idx}_vb{k + 1}"),
            ):
                segments.append(make_segment(u, v, seg_id=f"f{fig_idx}_s{seg_idx}"))
                seg_idx += 1

        captions.append(_make_caption(centres[fig_idx - 1], caption_y, f"Fig. {fig_idx}"))
        term_counts.append(5 * fig_idx + 1)

    return _assemble_pattern_spec(
        alt_text=_format_figure_alt_text(term_counts, "matchstick", "matchsticks"),
        width=vb_w,
        height=vb_h,
        points=points,
        segments=segments,
        captions=captions,
    )


# ---------------------------------------------------------------------------
# 2. Square Tile Grid Builder (Non-Linear T_n = n^2 and T_n = n^2 + c)
# ---------------------------------------------------------------------------


def build_square_tile_grid_spec(
    extra_tiles: int = 0,
    num_figures: int = 3,
) -> dict[str, Any]:
    """Square grids of n x n unit tiles plus ``extra_tiles`` in {0, 1, 2, 3}: T_n = n^2 + c."""
    count = _validate_num_figures(num_figures)
    if isinstance(extra_tiles, bool) or not isinstance(extra_tiles, int) or extra_tiles not in (0, 1, 2, 3):
        raise ValueError(f"extra_tiles must be 0, 1, 2, or 3 (got {extra_tiles!r}).")

    tile = 26.0
    widths = [(n + extra_tiles) * tile for n in range(1, count + 1)]
    vb_w, left_xs, centres = _layout_figure_slots(
        widths,
        gap=42.0 if count <= 3 else 36.0,
        min_viewbox_width=540,
    )

    max_h = count * tile
    y_bot = _TOP_PADDING + max_h
    caption_y = y_bot + _CAPTION_OFFSET_Y
    vb_h = int(math.ceil(caption_y + _BOTTOM_PADDING))

    points: dict[str, dict[str, Any]] = {}
    segments: list[dict[str, Any]] = []
    polygons: list[dict[str, Any]] = []
    captions: list[dict[str, Any]] = []
    term_counts: list[int] = []

    for fig_idx in range(1, count + 1):
        x0 = left_xs[fig_idx - 1]
        tile_coords: list[tuple[int, int, str]] = [
            (col, row, _PRIMARY_TILE_FILL)
            for row in range(fig_idx)
            for col in range(fig_idx)
        ]
        for extra_idx in range(extra_tiles):
            tile_coords.append((fig_idx + extra_idx, 0, _ACCENT_TILE_FILL))

        def _grid_pt_id(gx: int, gy: int, *, _fig: int = fig_idx, _x0: float = x0) -> str:
            pid = f"f{_fig}_g{gx}_{gy}"
            if pid not in points:
                points[pid] = _hidden_point(_x0 + gx * tile, y_bot - gy * tile, show_dot=False)
            return pid

        seen_edges: set[tuple[str, str]] = set()
        seg_idx = 0
        for col, row, fill in tile_coords:
            bl = _grid_pt_id(col, row)
            br = _grid_pt_id(col + 1, row)
            tr = _grid_pt_id(col + 1, row + 1)
            tl = _grid_pt_id(col, row + 1)
            polygons.append(make_polygon([bl, br, tr, tl], fill=fill))
            for u, v in ((bl, br), (br, tr), (tr, tl), (tl, bl)):
                edge_key = (u, v) if u < v else (v, u)
                if edge_key not in seen_edges:
                    seen_edges.add(edge_key)
                    segments.append(make_segment(u, v, seg_id=f"f{fig_idx}_s{seg_idx}"))
                    seg_idx += 1

        captions.append(_make_caption(centres[fig_idx - 1], caption_y, f"Fig. {fig_idx}"))
        term_counts.append(fig_idx * fig_idx + extra_tiles)

    return _assemble_pattern_spec(
        alt_text=_format_figure_alt_text(term_counts, "square tile", "square tiles"),
        width=vb_w,
        height=vb_h,
        points=points,
        segments=segments,
        polygons=polygons,
        captions=captions,
    )


# ---------------------------------------------------------------------------
# 3. Dot Pattern Builders (Pure `dots` + `captions`, Empty `points`/`segments`)
# ---------------------------------------------------------------------------


def build_triangular_dots_spec(num_figures: int = 3) -> dict[str, Any]:
    """Triangular dot pattern: 1; 3; 6; (10); ... (T_n = n(n + 1)/2)."""
    count = _validate_num_figures(num_figures)
    r = 5.5
    dx = 22.0
    dy = 20.0
    widths = [(n - 1) * dx + 2.0 * r for n in range(1, count + 1)]
    vb_w, _, centres = _layout_figure_slots(widths, gap=48.0, min_viewbox_width=520)

    max_h = (count - 1) * dy + 2.0 * r
    y_bot = _TOP_PADDING + max_h
    caption_y = y_bot + _CAPTION_OFFSET_Y
    vb_h = int(math.ceil(caption_y + _BOTTOM_PADDING))

    dots: list[dict[str, Any]] = []
    captions: list[dict[str, Any]] = []
    term_counts: list[int] = []

    for fig_idx in range(1, count + 1):
        cx = centres[fig_idx - 1]
        for row_num in range(1, fig_idx + 1):
            y_row = (y_bot - r) - (fig_idx - row_num) * dy
            row_start_x = cx - ((row_num - 1) * dx) / 2.0
            for col in range(row_num):
                dots.append(_make_dot(row_start_x + col * dx, y_row, r=r))

        captions.append(_make_caption(cx, caption_y, f"Fig. {fig_idx}"))
        term_counts.append(fig_idx * (fig_idx + 1) // 2)

    return _assemble_pattern_spec(
        alt_text=_format_figure_alt_text(term_counts, "dot", "dots"),
        width=vb_w,
        height=vb_h,
        points={},
        segments=[],
        dots=dots,
        captions=captions,
    )


def build_linear_dots_spec(
    d: int,
    c: int,
    num_figures: int = 3,
) -> dict[str, Any]:
    """Structured dot arrays for linear rules T_n = dn + c (d in {2, 3, 4}, c in {0, 1, 2, 3}).

    Renders ``c`` fixed accent-coloured starting dots on the left followed by ``n``
    columns of ``d`` primary dots so learners can visually separate the constant
    difference ``d`` from the fixed starting offset ``c``.
    """
    count = _validate_num_figures(num_figures)
    if isinstance(d, bool) or not isinstance(d, int) or d not in (2, 3, 4):
        raise ValueError(f"d must be 2, 3, or 4 (got {d!r}).")
    if isinstance(c, bool) or not isinstance(c, int) or c not in (0, 1, 2, 3):
        raise ValueError(f"c must be 0, 1, 2, or 3 (got {c!r}).")

    r = 5.5
    dx = 20.0
    dy = 20.0
    has_const_col = 1 if c > 0 else 0
    widths = [(has_const_col + n - 1) * dx + 2.0 * r for n in range(1, count + 1)]
    vb_w, left_xs, centres = _layout_figure_slots(widths, gap=46.0, min_viewbox_width=540)

    max_rows = max(d, c)
    max_h = (max_rows - 1) * dy + 2.0 * r
    y_bot = _TOP_PADDING + max_h
    caption_y = y_bot + _CAPTION_OFFSET_Y
    vb_h = int(math.ceil(caption_y + _BOTTOM_PADDING))

    dots: list[dict[str, Any]] = []
    captions: list[dict[str, Any]] = []
    term_counts: list[int] = []

    for fig_idx in range(1, count + 1):
        x0 = left_xs[fig_idx - 1] + r
        if c > 0:
            for row in range(c):
                dots.append(
                    _make_dot(
                        x0,
                        (y_bot - r) - row * dy,
                        r=r,
                        fill=_ACCENT_DOT_FILL,
                        stroke=_ACCENT_DOT_STROKE,
                    )
                )
        for col in range(fig_idx):
            px = x0 + (has_const_col + col) * dx
            for row in range(d):
                dots.append(_make_dot(px, (y_bot - r) - row * dy, r=r))

        captions.append(_make_caption(centres[fig_idx - 1], caption_y, f"Fig. {fig_idx}"))
        term_counts.append(d * fig_idx + c)

    return _assemble_pattern_spec(
        alt_text=_format_figure_alt_text(term_counts, "dot", "dots"),
        width=vb_w,
        height=vb_h,
        points={},
        segments=[],
        dots=dots,
        captions=captions,
    )


def build_square_dots_spec(
    extra_dots: int = 0,
    num_figures: int = 3,
) -> dict[str, Any]:
    """Square dot arrays of n x n dots plus ``extra_dots`` in {0, 1, 2, 3}: T_n = n^2 + c."""
    count = _validate_num_figures(num_figures)
    if isinstance(extra_dots, bool) or not isinstance(extra_dots, int) or extra_dots not in (0, 1, 2, 3):
        raise ValueError(f"extra_dots must be 0, 1, 2, or 3 (got {extra_dots!r}).")

    r = 5.5
    dx = 20.0
    dy = 20.0
    has_extra_col = 1 if extra_dots > 0 else 0
    widths = [(n + has_extra_col - 1) * dx + 2.0 * r for n in range(1, count + 1)]
    vb_w, left_xs, centres = _layout_figure_slots(widths, gap=46.0, min_viewbox_width=540)

    max_rows = max(count, extra_dots)
    max_h = (max_rows - 1) * dy + 2.0 * r
    y_bot = _TOP_PADDING + max_h
    caption_y = y_bot + _CAPTION_OFFSET_Y
    vb_h = int(math.ceil(caption_y + _BOTTOM_PADDING))

    dots: list[dict[str, Any]] = []
    captions: list[dict[str, Any]] = []
    term_counts: list[int] = []

    for fig_idx in range(1, count + 1):
        x0 = left_xs[fig_idx - 1] + r
        for col in range(fig_idx):
            px = x0 + col * dx
            for row in range(fig_idx):
                dots.append(_make_dot(px, (y_bot - r) - row * dy, r=r))
        if extra_dots > 0:
            px_extra = x0 + fig_idx * dx
            for row in range(extra_dots):
                dots.append(
                    _make_dot(
                        px_extra,
                        (y_bot - r) - row * dy,
                        r=r,
                        fill=_ACCENT_DOT_FILL,
                        stroke=_ACCENT_DOT_STROKE,
                    )
                )

        captions.append(_make_caption(centres[fig_idx - 1], caption_y, f"Fig. {fig_idx}"))
        term_counts.append(fig_idx * fig_idx + extra_dots)

    return _assemble_pattern_spec(
        alt_text=_format_figure_alt_text(term_counts, "dot", "dots"),
        width=vb_w,
        height=vb_h,
        points={},
        segments=[],
        dots=dots,
        captions=captions,
    )


def build_geometric_dots_spec(
    a: int = 1,
    r: int = 2,
    num_figures: int = 3,
) -> dict[str, Any]:
    """Structured geometric dot arrays: T_n = a * r^(n - 1) for compact (a, r) pairs.

    Supported pairs: ``(a, r)`` in ``{(1, 2), (2, 2), (3, 2), (1, 3)}`` for ``num_figures=3``
    (e.g. ``1; 2; 4``, ``2; 4; 8``, ``3; 6; 12``, and ``1; 3; 9``).
    """
    count = _validate_num_figures(num_figures)
    if (a, r) not in {(1, 2), (2, 2), (3, 2), (1, 3)} or count > 3:
        raise ValueError(
            f"Unsupported geometric dot parameters (a={a!r}, r={r!r}, num_figures={count!r})."
        )

    dot_r = 5.5
    dx = 20.0
    dy = 20.0
    # Represent Fig n cleanly as cols x rows rectangle so total = a * r^(n - 1).
    dims: list[tuple[int, int]] = []
    for n in range(1, count + 1):
        if r == 2:
            cols = r ** (n - 1)
            rows = a
        else:
            # a == 1, r == 3: Fig 1 -> 1x1 (1), Fig 2 -> 3x1 (3), Fig 3 -> 3x3 (9)
            cols = 1 if n == 1 else 3
            rows = 1 if n <= 2 else 3
        dims.append((cols, rows))

    widths = [(cols - 1) * dx + 2.0 * dot_r for cols, _ in dims]
    vb_w, left_xs, centres = _layout_figure_slots(widths, gap=48.0, min_viewbox_width=520)

    max_rows = max(rows for _, rows in dims)
    max_h = (max_rows - 1) * dy + 2.0 * dot_r
    y_bot = _TOP_PADDING + max_h
    caption_y = y_bot + _CAPTION_OFFSET_Y
    vb_h = int(math.ceil(caption_y + _BOTTOM_PADDING))

    dots: list[dict[str, Any]] = []
    captions: list[dict[str, Any]] = []
    term_counts: list[int] = []

    for fig_idx, (cols, rows) in enumerate(dims, start=1):
        x0 = left_xs[fig_idx - 1] + dot_r
        for col in range(cols):
            for row in range(rows):
                dots.append(_make_dot(x0 + col * dx, (y_bot - dot_r) - row * dy, r=dot_r))
        captions.append(_make_caption(centres[fig_idx - 1], caption_y, f"Fig. {fig_idx}"))
        term_counts.append(cols * rows)

    return _assemble_pattern_spec(
        alt_text=_format_figure_alt_text(term_counts, "dot", "dots"),
        width=vb_w,
        height=vb_h,
        points={},
        segments=[],
        dots=dots,
        captions=captions,
    )
