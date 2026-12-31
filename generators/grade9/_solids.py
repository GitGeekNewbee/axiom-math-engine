"""Deterministic 3D Solids, 2D Nets & Scaling Comparison SVG builders and layout validator.

Produces ``diagram_spec`` v1.0 payloads with ``kind: "solid"`` validated by
:class:`app.generators.solid_spec.SolidDiagramSpec` and mobile-calibrated AABB
bounds/collision checks (``>= 8 px`` viewBox margin, zero label overlaps, zero
Anglo decimal points).

All numeric formatting uses exact ``Decimal`` + ``ROUND_HALF_UP`` (never raw
Python ``round()``) with South African CAPS decimal commas and space thousands
separators.
"""

from __future__ import annotations

import hashlib
import json
import math
import random
import re
from collections.abc import Mapping
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from typing import Any, Literal

from app.generators.solid_spec import (
    DEFAULT_COMPARISON_VIEWBOX_HEIGHT,
    DEFAULT_COMPARISON_VIEWBOX_WIDTH,
    DEFAULT_NET_2D_VIEWBOX_HEIGHT,
    DEFAULT_NET_2D_VIEWBOX_WIDTH,
    DEFAULT_SOLID_3D_VIEWBOX_HEIGHT,
    DEFAULT_SOLID_3D_VIEWBOX_WIDTH,
    SOLID_SPEC_KIND,
    SOLID_SPEC_VERSION,
    SolidDiagramSpec,
)
from pydantic import ValidationError

DEFAULT_SOLID_MARGIN = 8.0
DEFAULT_LABEL_FONT_SIZE = 12.5
DEFAULT_TITLE_FONT_SIZE = 13.0
DEFAULT_SUBTEXT_FONT_SIZE = 10.5
LABEL_WIDTH_SAFETY = 1.12
LABEL_PAD_X = 3.5
LABEL_PAD_Y = 2.5

AABB = tuple[float, float, float, float]  # (x_min, y_min, x_max, y_max)

_ANGLO_DECIMAL_RE = re.compile(r"(?:\d\.\d|(?<![A-Za-z0-9])\.\d)")
_VERY_NARROW_CHARS: frozenset[str] = frozenset(",.'`:;ilI|!")
_NARROW_CHARS: frozenset[str] = frozenset("1°()[]-– ")
_WIDE_CHARS: frozenset[str] = frozenset("WMm+=×÷%@π")


# ---------------------------------------------------------------------------
# 1. Exact Decimal Helpers & SA CAPS Dimension Formatting
# ---------------------------------------------------------------------------


def _to_decimal(value: int | float | Decimal | str) -> Decimal:
    if isinstance(value, bool):
        raise ValueError("Boolean is not a valid numeric value.")
    if isinstance(value, Decimal):
        if not value.is_finite():
            raise ValueError(f"Non-finite Decimal value: {value!r}")
        return value
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError(f"Non-finite float value: {value!r}")
    try:
        dec = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError(f"Invalid numeric value: {value!r}") from exc
    if not dec.is_finite():
        raise ValueError(f"Non-finite numeric value: {value!r}")
    return dec


def _clean(value: float | Decimal, ndigits: int = 2) -> float:
    """Round coordinate using ``Decimal`` + ``ROUND_HALF_UP`` without ``-0.0``."""
    dec = _to_decimal(value)
    quantum = Decimal("1") if ndigits <= 0 else Decimal(10) ** (-ndigits)
    rounded = float(dec.quantize(quantum, rounding=ROUND_HALF_UP))
    return 0.0 if rounded == 0.0 else rounded


def format_sa_dim(
    value: int | float | Decimal | str,
    unit: str = "cm",
    *,
    decimals: int | None = 2,
    strip_trailing_zeros: bool = True,
) -> str:
    """Format a solid dimension in SA CAPS notation (decimal comma, space thousands, ROUND_HALF_UP).

    Examples:
        - ``format_sa_dim(Decimal("7.5"), "cm")`` -> ``"7,5 cm"``
        - ``format_sa_dim(1200, "mm")`` -> ``"1 200 mm"``
        - ``format_sa_dim(Decimal("2.345"), "m", decimals=2)`` -> ``"2,35 m"``
    """
    dec = _to_decimal(value)
    if decimals is not None:
        quantum = Decimal("1") if decimals <= 0 else Decimal(10) ** (-decimals)
        dec = dec.quantize(quantum, rounding=ROUND_HALF_UP)

    if dec == 0:
        num_str = "0"
    else:
        sign = "-" if dec < 0 else ""
        plain = format(abs(dec), "f")
        if "." in plain:
            int_part, frac_part = plain.split(".", 1)
            if strip_trailing_zeros:
                frac_part = frac_part.rstrip("0")
        else:
            int_part, frac_part = plain, ""
        if len(int_part) >= 4:
            int_part = f"{int(int_part):,}".replace(",", " ")
        num_str = f"{sign}{int_part},{frac_part}" if frac_part else f"{sign}{int_part}"

    clean_unit = unit.strip() if isinstance(unit, str) else ""
    return f"{num_str} {clean_unit}" if clean_unit else num_str


# ---------------------------------------------------------------------------
# 2. AABB Estimation & Strict Layout / Notation Validator
# ---------------------------------------------------------------------------


def _char_width_factor(ch: str) -> float:
    if ch == " ":
        return 0.32
    if ch in _VERY_NARROW_CHARS:
        return 0.36
    if ch in _NARROW_CHARS:
        return 0.48
    if ch in _WIDE_CHARS:
        return 0.80
    if ch.isupper():
        return 0.66
    return 0.60


def estimate_solid_label_aabb(
    text: str,
    cx: float,
    cy: float,
    *,
    sub_text: str | None = None,
    font_size: float | None = None,
    role: str = "dimension",
) -> AABB:
    """Return conservative ``(x_min, y_min, x_max, y_max)`` bounding box for a solid label."""
    eff_size = (
        float(font_size)
        if font_size is not None
        else (DEFAULT_TITLE_FONT_SIZE if role == "title" else DEFAULT_LABEL_FONT_SIZE)
    )
    main_units = max(0.65, sum(_char_width_factor(ch) for ch in str(text)))
    main_w = main_units * eff_size * LABEL_WIDTH_SAFETY
    total_h = eff_size * LABEL_WIDTH_SAFETY

    if sub_text and str(sub_text).strip():
        sub_units = max(0.65, sum(_char_width_factor(ch) for ch in str(sub_text)))
        sub_w = sub_units * DEFAULT_SUBTEXT_FONT_SIZE * LABEL_WIDTH_SAFETY
        main_w = max(main_w, sub_w)
        total_h += DEFAULT_SUBTEXT_FONT_SIZE * LABEL_WIDTH_SAFETY + 2.0

    half_w = main_w / 2.0 + LABEL_PAD_X
    half_h = total_h / 2.0 + LABEL_PAD_Y
    return (float(cx) - half_w, float(cy) - half_h, float(cx) + half_w, float(cy) + half_h)


def _aabb_intersects(a: AABB, b: AABB) -> bool:
    return not (a[2] < b[0] or b[2] < a[0] or a[3] < b[1] or b[3] < a[1])


def validate_solid_diagram_spec(
    spec: Mapping[str, Any] | SolidDiagramSpec,
    *,
    margin: float = DEFAULT_SOLID_MARGIN,
) -> list[str]:
    """Validate schema, viewBox bounds (``>= 8 px`` margin), label AABB non-overlap, and SA commas."""
    errors: list[str] = []
    try:
        model = (
            spec
            if isinstance(spec, SolidDiagramSpec)
            else SolidDiagramSpec.model_validate(spec)
        )
    except ValidationError as exc:
        for err in exc.errors():
            loc = ".".join(str(part) for part in err.get("loc", ()))
            msg = err.get("msg", "Invalid SolidDiagramSpec")
            errors.append(f"Schema error at {loc}: {msg}" if loc else f"Schema error: {msg}")
        return errors

    vb_w = float(model.view_box.width)
    vb_h = float(model.view_box.height)
    m = float(margin)

    def _check_pt(x: float, y: float, tag: str) -> None:
        if x < m or x > vb_w - m or y < m or y > vb_h - m:
            errors.append(
                f"{tag} ({x:.1f}, {y:.1f}) violates {m:.0f}px viewBox margin "
                f"in {int(vb_w)}x{int(vb_h)}."
            )

    def _check_box(box: AABB, tag: str) -> None:
        if box[0] < m or box[2] > vb_w - m or box[1] < m or box[3] > vb_h - m:
            errors.append(
                f"{tag} AABB ({box[0]:.1f}, {box[1]:.1f}, {box[2]:.1f}, {box[3]:.1f}) "
                f"violates {m:.0f}px viewBox margin in {int(vb_w)}x{int(vb_h)}."
            )

    for idx, face in enumerate(model.faces):
        fid = face.id or f"faces[{idx}]"
        for p_idx, pt in enumerate(face.points):
            _check_pt(pt.x, pt.y, f"{fid}.points[{p_idx}]")

    for idx, ell in enumerate(model.ellipses):
        eid = ell.id or f"ellipses[{idx}]"
        _check_box((ell.cx - ell.rx, ell.cy - ell.ry, ell.cx + ell.rx, ell.cy + ell.ry), eid)

    for idx, edge in enumerate(model.edges):
        eid = edge.id or f"edges[{idx}]"
        _check_pt(edge.x1, edge.y1, f"{eid}.start")
        _check_pt(edge.x2, edge.y2, f"{eid}.end")

    for idx, mk in enumerate(model.markers):
        mid = mk.id or f"markers[{idx}]"
        _check_pt(mk.x, mk.y, mid)

    if model.caption and _ANGLO_DECIMAL_RE.search(model.caption):
        errors.append(
            f"Anglo decimal point detected in caption {model.caption!r}; "
            "use a South African decimal comma (',')."
        )

    label_boxes: list[tuple[str, AABB]] = []
    for idx, lbl in enumerate(model.labels):
        lid = lbl.id or f"labels[{idx}]"
        if _ANGLO_DECIMAL_RE.search(lbl.text):
            errors.append(
                f"Anglo decimal point detected in {lid}.text {lbl.text!r}; "
                "use a South African decimal comma (',')."
            )
        if lbl.sub_text and _ANGLO_DECIMAL_RE.search(lbl.sub_text):
            errors.append(
                f"Anglo decimal point detected in {lid}.subText {lbl.sub_text!r}; "
                "use a South African decimal comma (',')."
            )
        box = estimate_solid_label_aabb(
            lbl.text,
            lbl.x,
            lbl.y,
            sub_text=lbl.sub_text,
            font_size=lbl.font_size,
            role=lbl.role,
        )
        _check_box(box, f"{lid} ({lbl.text!r})")
        if lbl.leader_to is not None:
            _check_pt(lbl.leader_to.x, lbl.leader_to.y, f"{lid}.leaderTo")
        label_boxes.append((f"{lid} ({lbl.text!r})", box))

    for i in range(len(label_boxes)):
        name_a, box_a = label_boxes[i]
        for j in range(i + 1, len(label_boxes)):
            name_b, box_b = label_boxes[j]
            if _aabb_intersects(box_a, box_b):
                errors.append(f"Label AABB overlap between {name_a} and {name_b}.")

    return errors


# ---------------------------------------------------------------------------
# 3. Primitive Assembly Helpers
# ---------------------------------------------------------------------------


def _pt(x: float, y: float) -> dict[str, float]:
    return {"x": _clean(x), "y": _clean(y)}


def _face(
    pts: list[tuple[float, float]],
    *,
    fill_role: str = "front",
    opacity: float | None = None,
    elem_id: str | None = None,
) -> dict[str, Any]:
    out: dict[str, Any] = {
        "points": [_pt(x, y) for x, y in pts],
        "fillRole": fill_role,
    }
    if opacity is not None:
        out["opacity"] = _clean(opacity, 3)
    if elem_id is not None:
        out["id"] = elem_id
    return out


def _ellipse(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    *,
    fill_role: str = "none",
    stroke_style: str = "solid",
    stroke_role: str = "primary",
    elem_id: str | None = None,
) -> dict[str, Any]:
    out: dict[str, Any] = {
        "cx": _clean(cx),
        "cy": _clean(cy),
        "rx": _clean(rx),
        "ry": _clean(ry),
        "fillRole": fill_role,
        "strokeStyle": stroke_style,
        "strokeRole": stroke_role,
    }
    if elem_id is not None:
        out["id"] = elem_id
    return out


def _edge(
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    *,
    style: str = "solid",
    stroke_role: str = "primary",
    arrows: str = "none",
    tick_marks: int = 0,
    elem_id: str | None = None,
) -> dict[str, Any]:
    out: dict[str, Any] = {
        "x1": _clean(x1),
        "y1": _clean(y1),
        "x2": _clean(x2),
        "y2": _clean(y2),
        "style": style,
        "strokeRole": stroke_role,
        "arrows": arrows,
        "tickMarks": int(tick_marks),
    }
    if elem_id is not None:
        out["id"] = elem_id
    return out


def _dot(x: float, y: float, *, size: float = 3.2, elem_id: str | None = None) -> dict[str, Any]:
    out: dict[str, Any] = {"kind": "dot", "x": _clean(x), "y": _clean(y), "size": _clean(size)}
    if elem_id is not None:
        out["id"] = elem_id
    return out


def _right_angle(
    x: float,
    y: float,
    dx1: float,
    dy1: float,
    dx2: float,
    dy2: float,
    *,
    size: float = 9.0,
    elem_id: str | None = None,
) -> dict[str, Any]:
    out: dict[str, Any] = {
        "kind": "right_angle",
        "x": _clean(x),
        "y": _clean(y),
        "dx1": _clean(dx1),
        "dy1": _clean(dy1),
        "dx2": _clean(dx2),
        "dy2": _clean(dy2),
        "size": _clean(size),
    }
    if elem_id is not None:
        out["id"] = elem_id
    return out


def _label(
    x: float,
    y: float,
    text: str,
    *,
    sub_text: str | None = None,
    role: str = "dimension",
    label_halo: bool = True,
    leader_to: tuple[float, float] | None = None,
    font_size: float | None = None,
    elem_id: str | None = None,
) -> dict[str, Any]:
    out: dict[str, Any] = {
        "x": _clean(x),
        "y": _clean(y),
        "text": str(text),
        "role": role,
        "labelHalo": bool(label_halo),
    }
    if sub_text is not None:
        out["subText"] = str(sub_text)
    if leader_to is not None:
        out["leaderTo"] = _pt(leader_to[0], leader_to[1])
    if font_size is not None:
        out["fontSize"] = _clean(font_size)
    if elem_id is not None:
        out["id"] = elem_id
    return out


def _finalise_solid_spec(raw: dict[str, Any]) -> dict[str, Any]:
    model = SolidDiagramSpec.model_validate(raw)
    return model.to_spec_dict()


# ---------------------------------------------------------------------------
# 4. 3D Solid Builders (scene="solid_3d", default viewBox 400x260)
# ---------------------------------------------------------------------------


def build_cylinder_diagram(
    radius_label: str,
    height_label: str,
    *,
    variant: Literal["closed", "open_top", "hollow_tube"] = "closed",
    use_diameter: bool = False,
    show_axis: bool = False,
    alt_text: str | None = None,
    caption: str | None = None,
) -> dict[str, Any]:
    """Build a deterministic 3D right circular cylinder diagram."""
    cx, top_y, bot_y = 176.0, 68.0, 206.0
    rx, ry = 66.0, 21.0

    top_fill = "top" if variant == "closed" else "open"
    bot_fill = "open" if variant == "hollow_tube" else "base"

    faces = [
        _face(
            [(cx - rx, top_y), (cx + rx, top_y), (cx + rx, bot_y), (cx - rx, bot_y)],
            fill_role="front",
            opacity=0.28,
            elem_id="face_body",
        )
    ]

    ellipses = [
        _ellipse(
            cx,
            bot_y,
            rx,
            ry,
            fill_role=bot_fill,
            stroke_style="front_solid_back_dashed",
            stroke_role="primary",
            elem_id="ellipse_bottom",
        ),
        _ellipse(
            cx,
            top_y,
            rx,
            ry,
            fill_role=top_fill,
            stroke_style="solid",
            stroke_role="primary",
            elem_id="ellipse_top",
        ),
    ]
    if variant in ("open_top", "hollow_tube"):
        ellipses.append(
            _ellipse(
                cx,
                top_y,
                rx - 8.0,
                ry - 3.5,
                fill_role="none",
                stroke_style="dashed",
                stroke_role="muted",
                elem_id="ellipse_top_inner",
            )
        )

    edges: list[dict[str, Any]] = [
        _edge(cx - rx, top_y, cx - rx, bot_y, style="solid", elem_id="edge_left"),
        _edge(cx + rx, top_y, cx + rx, bot_y, style="solid", elem_id="edge_right"),
        # External height callout on the right
        _edge(cx + rx + 6.0, top_y, cx + rx + 24.0, top_y, style="aux", stroke_role="muted", elem_id="ext_h_top"),
        _edge(cx + rx + 6.0, bot_y, cx + rx + 24.0, bot_y, style="aux", stroke_role="muted", elem_id="ext_h_bot"),
        _edge(
            cx + rx + 18.0,
            top_y,
            cx + rx + 18.0,
            bot_y,
            style="dimension",
            stroke_role="accent",
            arrows="both",
            elem_id="dim_height",
        ),
    ]
    markers: list[dict[str, Any]] = [_dot(cx, top_y, elem_id="marker_top_centre")]

    if show_axis:
        edges.append(
            _edge(cx, top_y, cx, bot_y, style="aux", stroke_role="muted", elem_id="edge_axis")
        )
        markers.append(_dot(cx, bot_y, elem_id="marker_bot_centre"))
        markers.append(_right_angle(cx, bot_y, 0.0, -1.0, 1.0, 0.0, size=9.0, elem_id="marker_axis_ra"))

    labels: list[dict[str, Any]] = []
    if use_diameter:
        edges.append(
            _edge(
                cx - rx,
                top_y,
                cx + rx,
                top_y,
                style="dimension",
                stroke_role="accent",
                arrows="both",
                elem_id="dim_diameter",
            )
        )
        labels.append(
            _label(
                cx,
                25.0,
                radius_label,
                role="dimension",
                label_halo=True,
                leader_to=(cx, top_y),
                elem_id="lbl_diameter",
            )
        )
    else:
        edges.append(
            _edge(
                cx,
                top_y,
                cx + rx,
                top_y,
                style="solid",
                stroke_role="accent",
                elem_id="dim_radius",
            )
        )
        labels.append(
            _label(
                cx + rx * 0.52,
                25.0,
                radius_label,
                role="dimension",
                label_halo=True,
                leader_to=(cx + rx * 0.5, top_y),
                elem_id="lbl_radius",
            )
        )

    labels.append(
        _label(
            320.0,
            (top_y + bot_y) / 2.0,
            height_label,
            role="dimension",
            label_halo=True,
            elem_id="lbl_height",
        )
    )

    variant_desc = {
        "closed": "closed right circular cylinder",
        "open_top": "open-top right circular cylinder",
        "hollow_tube": "hollow cylindrical tube open at both ends",
    }[variant]
    dim_word = "diameter" if use_diameter else "radius"
    default_alt = (
        f"3D diagram of a {variant_desc} with {dim_word} {radius_label} "
        f"and perpendicular height {height_label}."
    )

    raw: dict[str, Any] = {
        "version": SOLID_SPEC_VERSION,
        "kind": SOLID_SPEC_KIND,
        "viewBox": {
            "width": DEFAULT_SOLID_3D_VIEWBOX_WIDTH,
            "height": DEFAULT_SOLID_3D_VIEWBOX_HEIGHT,
        },
        "scene": "solid_3d",
        "solidType": "cylinder",
        "notToScale": True,
        "faces": faces,
        "ellipses": ellipses,
        "edges": edges,
        "markers": markers,
        "labels": labels,
        "altText": alt_text or default_alt,
    }
    if caption is not None:
        raw["caption"] = caption
    return _finalise_solid_spec(raw)


def build_sphere_diagram(
    radius_label: str,
    *,
    use_diameter: bool = False,
    alt_text: str | None = None,
    caption: str | None = None,
) -> dict[str, Any]:
    """Build a deterministic 3D sphere diagram with equatorial ellipse and radius/diameter."""
    cx, cy, r = 200.0, 130.0, 88.0
    ellipses = [
        _ellipse(
            cx,
            cy,
            r,
            r,
            fill_role="front",
            stroke_style="solid",
            stroke_role="primary",
            elem_id="sphere_outline",
        ),
        _ellipse(
            cx,
            cy,
            r,
            25.0,
            fill_role="none",
            stroke_style="front_solid_back_dashed",
            stroke_role="muted",
            elem_id="sphere_equator",
        ),
    ]
    markers = [_dot(cx, cy, elem_id="sphere_centre")]
    if use_diameter:
        edges = [
            _edge(
                cx - r,
                cy,
                cx + r,
                cy,
                style="dimension",
                stroke_role="accent",
                arrows="both",
                elem_id="dim_diameter",
            )
        ]
        labels = [
            _label(
                cx,
                cy - 34.0,
                radius_label,
                role="dimension",
                label_halo=True,
                leader_to=(cx, cy),
                elem_id="lbl_diameter",
            )
        ]
        dim_word = "diameter"
    else:
        edges = [
            _edge(cx, cy, cx + r, cy, style="solid", stroke_role="accent", elem_id="dim_radius")
        ]
        labels = [
            _label(
                cx + r * 0.52,
                cy - 32.0,
                radius_label,
                role="dimension",
                label_halo=True,
                leader_to=(cx + r * 0.52, cy),
                elem_id="lbl_radius",
            )
        ]
        dim_word = "radius"

    raw: dict[str, Any] = {
        "version": SOLID_SPEC_VERSION,
        "kind": SOLID_SPEC_KIND,
        "viewBox": {
            "width": DEFAULT_SOLID_3D_VIEWBOX_WIDTH,
            "height": DEFAULT_SOLID_3D_VIEWBOX_HEIGHT,
        },
        "scene": "solid_3d",
        "solidType": "sphere",
        "notToScale": True,
        "faces": [],
        "ellipses": ellipses,
        "edges": edges,
        "markers": markers,
        "labels": labels,
        "altText": alt_text or f"3D diagram of a sphere with {dim_word} {radius_label}.",
    }
    if caption is not None:
        raw["caption"] = caption
    return _finalise_solid_spec(raw)


def build_rectangular_prism_diagram(
    length_label: str,
    breadth_label: str,
    height_label: str,
    *,
    is_cube: bool = False,
    alt_text: str | None = None,
    caption: str | None = None,
) -> dict[str, Any]:
    """Build an oblique/cabinet 3D rectangular prism or cube with 3 hidden dashed back edges."""
    if is_cube:
        x0, y0, w, h = 114.0, 96.0, 108.0, 108.0
        dx, dy = 48.0, -38.0
    else:
        x0, y0, w, h = 76.0, 114.0, 152.0, 92.0
        dx, dy = 52.0, -44.0

    # Front vertices: FBL, FBR, FTR, FTL
    fbl = (x0, y0 + h)
    fbr = (x0 + w, y0 + h)
    ftr = (x0 + w, y0)
    ftl = (x0, y0)
    # Back vertices: BBL, BBR, BTR, BTL
    bbl = (fbl[0] + dx, fbl[1] + dy)
    bbr = (fbr[0] + dx, fbr[1] + dy)
    btr = (ftr[0] + dx, ftr[1] + dy)
    btl = (ftl[0] + dx, ftl[1] + dy)

    faces = [
        _face([fbl, fbr, ftr, ftl], fill_role="front", elem_id="face_front"),
        _face([ftl, ftr, btr, btl], fill_role="top", elem_id="face_top"),
        _face([fbr, bbr, btr, ftr], fill_role="side", elem_id="face_side"),
    ]

    tick = 1 if is_cube else 0
    edges = [
        # 3 hidden back edges
        _edge(*bbl, *fbl, style="dashed", stroke_role="muted", elem_id="edge_hidden_depth"),
        _edge(*bbl, *bbr, style="dashed", stroke_role="muted", elem_id="edge_hidden_bottom"),
        _edge(*bbl, *btl, style="dashed", stroke_role="muted", elem_id="edge_hidden_vertical"),
        # 9 visible edges
        _edge(*fbl, *fbr, style="solid", tick_marks=tick, elem_id="edge_front_bottom"),
        _edge(*fbr, *ftr, style="solid", elem_id="edge_front_right"),
        _edge(*ftr, *ftl, style="solid", elem_id="edge_front_top"),
        _edge(*ftl, *fbl, style="solid", tick_marks=tick, elem_id="edge_front_left"),
        _edge(*ftl, *btl, style="solid", elem_id="edge_top_left"),
        _edge(*ftr, *btr, style="solid", elem_id="edge_top_right"),
        _edge(*btl, *btr, style="solid", elem_id="edge_back_top"),
        _edge(*fbr, *bbr, style="solid", tick_marks=tick, elem_id="edge_bottom_right"),
        _edge(*bbr, *btr, style="solid", elem_id="edge_back_right"),
    ]

    labels = [
        _label(
            (fbl[0] + fbr[0]) / 2.0,
            fbl[1] + 22.0,
            length_label,
            role="dimension",
            label_halo=True,
            elem_id="lbl_length",
        ),
        _label(
            (fbr[0] + bbr[0]) / 2.0 + 44.0,
            (fbr[1] + bbr[1]) / 2.0 + 16.0,
            breadth_label,
            role="dimension",
            label_halo=True,
            elem_id="lbl_breadth",
        ),
        _label(
            bbr[0] + 46.0,
            (bbr[1] + btr[1]) / 2.0,
            height_label,
            role="dimension",
            label_halo=True,
            elem_id="lbl_height",
        ),
    ]

    solid_type = "cube" if is_cube else "rectangular_prism"
    default_alt = (
        f"3D diagram of a cube with edge length {length_label}."
        if is_cube
        else f"3D diagram of a rectangular prism with length {length_label}, "
        f"breadth {breadth_label}, and height {height_label}."
    )

    raw: dict[str, Any] = {
        "version": SOLID_SPEC_VERSION,
        "kind": SOLID_SPEC_KIND,
        "viewBox": {
            "width": DEFAULT_SOLID_3D_VIEWBOX_WIDTH,
            "height": DEFAULT_SOLID_3D_VIEWBOX_HEIGHT,
        },
        "scene": "solid_3d",
        "solidType": solid_type,
        "notToScale": True,
        "faces": faces,
        "ellipses": [],
        "edges": edges,
        "markers": [],
        "labels": labels,
        "altText": alt_text or default_alt,
    }
    if caption is not None:
        raw["caption"] = caption
    return _finalise_solid_spec(raw)


def build_triangular_prism_diagram(
    base_label: str,
    tri_height_label: str,
    length_label: str,
    *,
    right_angled: bool = False,
    alt_text: str | None = None,
    caption: str | None = None,
) -> dict[str, Any]:
    """Build a 3D right triangular prism with hidden dashed back edges and perpendicular height."""
    if right_angled:
        b0 = (106.0, 206.0)
        b1 = (224.0, 206.0)
        a0 = (106.0, 108.0)
        dx, dy = 68.0, -44.0
    else:
        b0 = (78.0, 206.0)
        b1 = (212.0, 206.0)
        a0 = (145.0, 104.0)
        dx, dy = 74.0, -46.0

    b0_b = (b0[0] + dx, b0[1] + dy)
    b1_b = (b1[0] + dx, b1[1] + dy)
    a0_b = (a0[0] + dx, a0[1] + dy)

    faces = [
        _face([b0, b1, a0], fill_role="front", elem_id="face_front_tri"),
        _face([b1, b1_b, a0_b, a0], fill_role="side", elem_id="face_roof_right"),
    ]
    edges = [
        # Hidden back edges
        _edge(*b0, *b0_b, style="dashed", stroke_role="muted", elem_id="edge_hidden_depth"),
        _edge(*b0_b, *b1_b, style="dashed", stroke_role="muted", elem_id="edge_hidden_back_base"),
        _edge(*b0_b, *a0_b, style="dashed", stroke_role="muted", elem_id="edge_hidden_back_left"),
        # Visible edges
        _edge(*b0, *b1, style="solid", elem_id="edge_front_base"),
        _edge(*b1, *a0, style="solid", elem_id="edge_front_right"),
        _edge(*a0, *b0, style="solid", elem_id="edge_front_left"),
        _edge(*a0, *a0_b, style="solid", elem_id="edge_top_ridge"),
        _edge(*b1, *b1_b, style="solid", elem_id="edge_bottom_right_depth"),
        _edge(*b1_b, *a0_b, style="solid", elem_id="edge_back_right"),
    ]

    markers: list[dict[str, Any]] = []
    if right_angled:
        markers.append(
            _right_angle(b0[0], b0[1], 1.0, 0.0, 0.0, -1.0, size=10.0, elem_id="marker_tri_ra")
        )
        tri_h_label_pos = (58.0, (a0[1] + b0[1]) / 2.0)
    else:
        foot = (a0[0], b0[1])
        edges.append(
            _edge(*a0, *foot, style="dashed", stroke_role="accent", elem_id="edge_tri_altitude")
        )
        markers.append(
            _right_angle(foot[0], foot[1], 1.0, 0.0, 0.0, -1.0, size=9.0, elem_id="marker_tri_ra")
        )
        tri_h_label_pos = (a0[0], (a0[1] + foot[1]) / 2.0 + 4.0)

    labels = [
        _label(
            (b0[0] + b1[0]) / 2.0,
            b0[1] + 22.0,
            base_label,
            role="dimension",
            label_halo=True,
            elem_id="lbl_base",
        ),
        _label(
            tri_h_label_pos[0],
            tri_h_label_pos[1],
            tri_height_label,
            role="dimension",
            label_halo=True,
            elem_id="lbl_tri_height",
        ),
        _label(
            (b1[0] + b1_b[0]) / 2.0 + 48.0,
            (b1[1] + b1_b[1]) / 2.0 + 16.0,
            length_label,
            role="dimension",
            label_halo=True,
            elem_id="lbl_length",
        ),
    ]

    tri_kind = "right-angled triangular prism" if right_angled else "triangular prism"
    default_alt = (
        f"3D diagram of a {tri_kind} with triangle base {base_label}, "
        f"triangle perpendicular height {tri_height_label}, and prism length {length_label}."
    )

    raw: dict[str, Any] = {
        "version": SOLID_SPEC_VERSION,
        "kind": SOLID_SPEC_KIND,
        "viewBox": {
            "width": DEFAULT_SOLID_3D_VIEWBOX_WIDTH,
            "height": DEFAULT_SOLID_3D_VIEWBOX_HEIGHT,
        },
        "scene": "solid_3d",
        "solidType": "triangular_prism",
        "notToScale": True,
        "faces": faces,
        "ellipses": [],
        "edges": edges,
        "markers": markers,
        "labels": labels,
        "altText": alt_text or default_alt,
    }
    if caption is not None:
        raw["caption"] = caption
    return _finalise_solid_spec(raw)


def build_square_pyramid_diagram(
    base_label: str,
    *,
    height_label: str | None = None,
    slant_label: str | None = None,
    alt_text: str | None = None,
    caption: str | None = None,
) -> dict[str, Any]:
    """Build a 3D square-based pyramid with dashed hidden base edges and optional height/slant."""
    p0 = (96.0, 206.0)
    p1 = (232.0, 206.0)
    p2 = (288.0, 162.0)
    p3 = (152.0, 162.0)
    centre = ((p0[0] + p2[0]) / 2.0, (p0[1] + p2[1]) / 2.0)
    apex = (centre[0], 46.0)
    mid_right = ((p1[0] + p2[0]) / 2.0, (p1[1] + p2[1]) / 2.0)

    faces = [
        _face([p0, p1, apex], fill_role="front", elem_id="face_front"),
        _face([p1, p2, apex], fill_role="side", elem_id="face_right"),
    ]
    edges = [
        # Hidden back edges
        _edge(*p0, *p3, style="dashed", stroke_role="muted", elem_id="edge_hidden_left"),
        _edge(*p3, *p2, style="dashed", stroke_role="muted", elem_id="edge_hidden_back"),
        _edge(*p3, *apex, style="dashed", stroke_role="muted", elem_id="edge_hidden_back_slant"),
        # Visible edges
        _edge(*p0, *p1, style="solid", tick_marks=1, elem_id="edge_front_base"),
        _edge(*p1, *p2, style="solid", tick_marks=1, elem_id="edge_right_base"),
        _edge(*p0, *apex, style="solid", elem_id="edge_front_left_slant"),
        _edge(*p1, *apex, style="solid", elem_id="edge_front_right_slant"),
        _edge(*p2, *apex, style="solid", elem_id="edge_back_right_slant"),
    ]
    markers: list[dict[str, Any]] = []
    labels: list[dict[str, Any]] = [
        _label(
            (p0[0] + p1[0]) / 2.0,
            p0[1] + 22.0,
            base_label,
            role="dimension",
            label_halo=True,
            elem_id="lbl_base",
        )
    ]

    if height_label:
        edges.append(
            _edge(*apex, *centre, style="dashed", stroke_role="accent", elem_id="edge_height")
        )
        edges.append(
            _edge(*centre, *mid_right, style="aux", stroke_role="muted", elem_id="edge_base_apothem")
        )
        markers.append(_dot(*centre, elem_id="marker_base_centre"))
        markers.append(
            _right_angle(centre[0], centre[1], 0.0, -1.0, 1.0, 0.0, size=9.0, elem_id="marker_height_ra")
        )
        labels.append(
            _label(
                centre[0] - 2.0,
                (apex[1] + centre[1]) / 2.0 + 4.0,
                height_label,
                role="dimension",
                label_halo=True,
                elem_id="lbl_height",
            )
        )

    if slant_label:
        edges.append(
            _edge(*apex, *mid_right, style="dashed", stroke_role="accent", elem_id="edge_slant_height")
        )
        labels.append(
            _label(
                326.0,
                104.0,
                slant_label,
                role="dimension",
                label_halo=True,
                leader_to=((apex[0] + mid_right[0]) / 2.0, (apex[1] + mid_right[1]) / 2.0),
                elem_id="lbl_slant",
            )
        )

    parts = [f"square base edge {base_label}"]
    if height_label:
        parts.append(f"vertical height {height_label}")
    if slant_label:
        parts.append(f"slant height {slant_label}")
    default_alt = f"3D diagram of a square-based pyramid with {', '.join(parts)}."

    raw: dict[str, Any] = {
        "version": SOLID_SPEC_VERSION,
        "kind": SOLID_SPEC_KIND,
        "viewBox": {
            "width": DEFAULT_SOLID_3D_VIEWBOX_WIDTH,
            "height": DEFAULT_SOLID_3D_VIEWBOX_HEIGHT,
        },
        "scene": "solid_3d",
        "solidType": "square_pyramid",
        "notToScale": True,
        "faces": faces,
        "ellipses": [],
        "edges": edges,
        "markers": markers,
        "labels": labels,
        "altText": alt_text or default_alt,
    }
    if caption is not None:
        raw["caption"] = caption
    return _finalise_solid_spec(raw)


def build_triangular_pyramid_diagram(
    edge_label: str | None = None,
    *,
    alt_text: str | None = None,
    caption: str | None = None,
) -> dict[str, Any]:
    """Build a 3D triangular pyramid (tetrahedron) with 1 dashed hidden back edge."""
    a = (108.0, 198.0)
    b = (224.0, 218.0)
    c = (294.0, 166.0)
    apex = (202.0, 44.0)

    faces = [
        _face([a, b, apex], fill_role="front", elem_id="face_front_left"),
        _face([b, c, apex], fill_role="side", elem_id="face_front_right"),
    ]
    edges = [
        _edge(*a, *c, style="dashed", stroke_role="muted", elem_id="edge_hidden_back"),
        _edge(*a, *b, style="solid", elem_id="edge_front_left_base"),
        _edge(*b, *c, style="solid", elem_id="edge_front_right_base"),
        _edge(*a, *apex, style="solid", elem_id="edge_left_slant"),
        _edge(*b, *apex, style="solid", elem_id="edge_front_slant"),
        _edge(*c, *apex, style="solid", elem_id="edge_right_slant"),
    ]
    labels: list[dict[str, Any]] = []
    if edge_label:
        labels.append(
            _label(
                148.0,
                232.0,
                edge_label,
                role="dimension",
                label_halo=True,
                elem_id="lbl_edge",
            )
        )

    default_alt = (
        f"3D diagram of a triangular pyramid (tetrahedron) with edge {edge_label}."
        if edge_label
        else "3D diagram of a triangular pyramid (tetrahedron) with four triangular faces and one hidden back edge."
    )

    raw: dict[str, Any] = {
        "version": SOLID_SPEC_VERSION,
        "kind": SOLID_SPEC_KIND,
        "viewBox": {
            "width": DEFAULT_SOLID_3D_VIEWBOX_WIDTH,
            "height": DEFAULT_SOLID_3D_VIEWBOX_HEIGHT,
        },
        "scene": "solid_3d",
        "solidType": "triangular_pyramid",
        "notToScale": True,
        "faces": faces,
        "ellipses": [],
        "edges": edges,
        "markers": [],
        "labels": labels,
        "altText": alt_text or default_alt,
    }
    if caption is not None:
        raw["caption"] = caption
    return _finalise_solid_spec(raw)


# ---------------------------------------------------------------------------
# 5. 2D Net Builders (scene="net_2d", default viewBox 420x260)
# ---------------------------------------------------------------------------


def build_cylinder_net_diagram(
    radius_label: str,
    height_label: str,
    circumference_label: str | None = None,
    *,
    variant: Literal["canonical", "same_side_invalid", "open_top"] = "canonical",
    alt_text: str | None = None,
    caption: str | None = None,
) -> dict[str, Any]:
    """Build a 2D cylinder net (canonical closed, open-top, or same-side invalid distractor)."""
    rx_left, rx_right = 104.0, 296.0
    circ_r = 34.0

    if variant == "canonical":
        ry_top, ry_bot = 96.0, 164.0
        c1 = ((rx_left + rx_right) / 2.0, ry_top - circ_r)
        c2 = ((rx_left + rx_right) / 2.0, ry_bot + circ_r)
        rad_circle = c1
        rad_lbl_pos = (302.0, c1[1] - 6.0)
        rad_leader = (c1[0] + circ_r * 0.55, c1[1])
        ellipses = [
            _ellipse(c1[0], c1[1], circ_r, circ_r, fill_role="base", stroke_style="solid", elem_id="circle_base_1"),
            _ellipse(c2[0], c2[1], circ_r, circ_r, fill_role="base", stroke_style="solid", elem_id="circle_base_2"),
        ]
    elif variant == "open_top":
        ry_top, ry_bot = 114.0, 184.0
        c1 = ((rx_left + rx_right) / 2.0, ry_top - circ_r)
        rad_circle = c1
        rad_lbl_pos = (302.0, c1[1] - 6.0)
        rad_leader = (c1[0] + circ_r * 0.55, c1[1])
        ellipses = [
            _ellipse(c1[0], c1[1], circ_r, circ_r, fill_role="base", stroke_style="solid", elem_id="circle_base_1"),
        ]
    else:
        ry_top, ry_bot = 136.0, 206.0
        c1 = (rx_left + 52.0, ry_top - circ_r)
        c2 = (rx_right - 52.0, ry_top - circ_r)
        rad_circle = c2
        rad_lbl_pos = (348.0, c2[1] - 6.0)
        rad_leader = (c2[0] + circ_r * 0.55, c2[1])
        ellipses = [
            _ellipse(c1[0], c1[1], circ_r, circ_r, fill_role="base", stroke_style="solid", elem_id="circle_base_1"),
            _ellipse(c2[0], c2[1], circ_r, circ_r, fill_role="base", stroke_style="solid", elem_id="circle_base_2"),
        ]

    faces = [
        _face(
            [(rx_left, ry_top), (rx_right, ry_top), (rx_right, ry_bot), (rx_left, ry_bot)],
            fill_role="net",
            elem_id="face_curved_rect",
        )
    ]
    edges = [
        _edge(rx_left, ry_top, rx_right, ry_top, style="solid", elem_id="rect_top"),
        _edge(rx_right, ry_top, rx_right, ry_bot, style="solid", elem_id="rect_right"),
        _edge(rx_right, ry_bot, rx_left, ry_bot, style="solid", elem_id="rect_bot"),
        _edge(rx_left, ry_bot, rx_left, ry_top, style="solid", elem_id="rect_left"),
        # Radius line inside one circular base
        _edge(
            rad_circle[0],
            rad_circle[1],
            rad_circle[0] + circ_r,
            rad_circle[1],
            style="solid",
            stroke_role="accent",
            elem_id="edge_radius",
        ),
        # Height callout on right of rectangle
        _edge(rx_right + 8.0, ry_top, rx_right + 22.0, ry_top, style="aux", stroke_role="muted", elem_id="ext_h_top"),
        _edge(rx_right + 8.0, ry_bot, rx_right + 22.0, ry_bot, style="aux", stroke_role="muted", elem_id="ext_h_bot"),
        _edge(
            rx_right + 16.0,
            ry_top,
            rx_right + 16.0,
            ry_bot,
            style="dimension",
            stroke_role="accent",
            arrows="both",
            elem_id="dim_height",
        ),
    ]
    markers = [_dot(rad_circle[0], rad_circle[1], elem_id="marker_rad_centre")]
    labels: list[dict[str, Any]] = [
        _label(
            rad_lbl_pos[0],
            rad_lbl_pos[1],
            radius_label,
            role="dimension",
            label_halo=True,
            leader_to=rad_leader,
            elem_id="lbl_radius",
        ),
        _label(
            362.0,
            (ry_top + ry_bot) / 2.0,
            height_label,
            role="dimension",
            label_halo=True,
            elem_id="lbl_height",
        ),
    ]
    if circumference_label:
        clean_circ = circumference_label.strip()
        circ_text = clean_circ if "=" in clean_circ else f"length = {clean_circ}"
        mid_y = (ry_top + ry_bot) / 2.0
        edges.append(
            _edge(
                rx_left + 2.0,
                mid_y,
                rx_right - 2.0,
                mid_y,
                style="dimension",
                stroke_role="accent",
                arrows="both",
                elem_id="dim_circumference",
            )
        )
        labels.append(
            _label(
                (rx_left + rx_right) / 2.0,
                mid_y,
                circ_text,
                role="dimension",
                label_halo=True,
                font_size=12.0,
                elem_id="lbl_circumference",
            )
        )

    if variant == "canonical":
        default_alt = (
            f"2D net of a closed cylinder with central rectangle (height {height_label}) and two circular bases "
            f"(radius {radius_label}) on opposite sides."
        )
    elif variant == "open_top":
        default_alt = (
            f"2D net of an open-top cylinder with central rectangle (height {height_label}) and one circular base "
            f"(radius {radius_label})."
        )
    else:
        default_alt = (
            f"Invalid 2D cylinder net showing both circular bases (radius {radius_label}) attached to the same side of the rectangle."
        )

    raw: dict[str, Any] = {
        "version": SOLID_SPEC_VERSION,
        "kind": SOLID_SPEC_KIND,
        "viewBox": {
            "width": DEFAULT_NET_2D_VIEWBOX_WIDTH,
            "height": DEFAULT_NET_2D_VIEWBOX_HEIGHT,
        },
        "scene": "net_2d",
        "solidType": "cylinder",
        "notToScale": True,
        "faces": faces,
        "ellipses": ellipses,
        "edges": edges,
        "markers": markers,
        "labels": labels,
        "altText": alt_text or default_alt,
    }
    if caption is not None:
        raw["caption"] = caption
    return _finalise_solid_spec(raw)


def _build_grid_net_primitives(
    cells: list[tuple[int, int]],
    *,
    cell_size: float,
    vb_w: float,
    vb_h: float,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Convert unit-grid cells into filled net faces + deduplicated solid outer / dashed fold edges."""
    min_c = min(c for c, _ in cells)
    max_c = max(c for c, _ in cells)
    min_r = min(r for _, r in cells)
    max_r = max(r for _, r in cells)
    total_w = (max_c - min_c + 1) * cell_size
    total_h = (max_r - min_r + 1) * cell_size
    ox = (vb_w - total_w) / 2.0 - min_c * cell_size
    oy = (vb_h - total_h) / 2.0 - min_r * cell_size

    faces: list[dict[str, Any]] = []
    edge_counts: dict[tuple[tuple[int, int], tuple[int, int]], int] = {}

    for idx, (c, r) in enumerate(cells):
        x0 = ox + c * cell_size
        y0 = oy + r * cell_size
        x1 = x0 + cell_size
        y1 = y0 + cell_size
        faces.append(
            _face([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill_role="net", elem_id=f"face_sq_{idx}")
        )
        grid_edges = [
            ((c, r), (c + 1, r)),
            ((c + 1, r), (c + 1, r + 1)),
            ((c, r + 1), (c + 1, r + 1)),
            ((c, r), (c, r + 1)),
        ]
        for u, v in grid_edges:
            key = (u, v) if u <= v else (v, u)
            edge_counts[key] = edge_counts.get(key, 0) + 1

    edges: list[dict[str, Any]] = []
    for e_idx, ((u, v), count) in enumerate(sorted(edge_counts.items())):
        x1 = ox + u[0] * cell_size
        y1 = oy + u[1] * cell_size
        x2 = ox + v[0] * cell_size
        y2 = oy + v[1] * cell_size
        is_fold = count >= 2
        edges.append(
            _edge(
                x1,
                y1,
                x2,
                y2,
                style="fold" if is_fold else "solid",
                stroke_role="muted" if is_fold else "primary",
                elem_id=f"edge_{'fold' if is_fold else 'outer'}_{e_idx}",
            )
        )
    return faces, edges


def build_cube_net_diagram(
    *,
    variant: Literal["cross", "t_shape", "stairs", "invalid_2x3", "invalid_cluster"] = "cross",
    alt_text: str | None = None,
    caption: str | None = None,
) -> dict[str, Any]:
    """Build a 2D cube net of 6 congruent squares with dashed fold edges and solid perimeter."""
    layouts: dict[str, tuple[list[tuple[int, int]], float, str]] = {
        "cross": (
            [(1, 0), (0, 1), (1, 1), (2, 1), (3, 1), (1, 2)],
            58.0,
            "2D cross-shaped net of a cube consisting of 6 congruent squares with interior fold lines.",
        ),
        "t_shape": (
            [(0, 0), (0, 1), (0, 2), (1, 1), (2, 1), (3, 1)],
            58.0,
            "2D T-shaped net of a cube consisting of 6 congruent squares with interior fold lines.",
        ),
        "stairs": (
            [(0, 0), (1, 0), (1, 1), (2, 1), (2, 2), (3, 2)],
            58.0,
            "2D staircase net of a cube consisting of 6 congruent squares with interior fold lines.",
        ),
        "invalid_2x3": (
            [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1)],
            64.0,
            "Invalid 2-by-3 rectangular arrangement of 6 squares that cannot fold into a closed cube.",
        ),
        "invalid_cluster": (
            [(0, 0), (1, 0), (0, 1), (1, 1), (2, 1), (3, 1)],
            58.0,
            "Invalid arrangement of 6 squares containing a 2-by-2 square block that overlaps when folded.",
        ),
    }
    cells, cell_size, default_alt = layouts[variant]
    faces, edges = _build_grid_net_primitives(
        cells,
        cell_size=cell_size,
        vb_w=DEFAULT_NET_2D_VIEWBOX_WIDTH,
        vb_h=DEFAULT_NET_2D_VIEWBOX_HEIGHT,
    )

    raw: dict[str, Any] = {
        "version": SOLID_SPEC_VERSION,
        "kind": SOLID_SPEC_KIND,
        "viewBox": {
            "width": DEFAULT_NET_2D_VIEWBOX_WIDTH,
            "height": DEFAULT_NET_2D_VIEWBOX_HEIGHT,
        },
        "scene": "net_2d",
        "solidType": "cube",
        "notToScale": True,
        "faces": faces,
        "ellipses": [],
        "edges": edges,
        "markers": [],
        "labels": [],
        "altText": alt_text or default_alt,
    }
    if caption is not None:
        raw["caption"] = caption
    return _finalise_solid_spec(raw)


def build_rectangular_prism_net_diagram(
    length_label: str,
    breadth_label: str,
    height_label: str,
    *,
    alt_text: str | None = None,
    caption: str | None = None,
) -> dict[str, Any]:
    """Build an unfolded 2D cuboid net with interior fold lines and non-overlapping l, b, h labels."""
    l_px, b_px, h_px = 88.0, 50.0, 62.0
    x0 = 48.0
    x1 = x0 + b_px
    x2 = x1 + l_px
    x3 = x2 + b_px
    x4 = x3 + l_px
    y_mid_top = 98.0
    y_mid_bot = y_mid_top + h_px
    y_top = y_mid_top - b_px
    y_bot = y_mid_bot + b_px

    rects = [
        ("face_left_side", x0, y_mid_top, x1, y_mid_bot, "net"),
        ("face_base", x1, y_mid_top, x2, y_mid_bot, "base"),
        ("face_right_side", x2, y_mid_top, x3, y_mid_bot, "net"),
        ("face_top_cover", x3, y_mid_top, x4, y_mid_bot, "net"),
        ("face_back_flap", x1, y_top, x2, y_mid_top, "net"),
        ("face_front_flap", x1, y_mid_bot, x2, y_bot, "net"),
    ]
    faces = [
        _face([(rx0, ry0), (rx1, ry0), (rx1, ry1), (rx0, ry1)], fill_role=role, elem_id=fid)
        for fid, rx0, ry0, rx1, ry1, role in rects
    ]

    edges = [
        # Outer solid perimeter
        _edge(x0, y_mid_top, x1, y_mid_top, style="solid", elem_id="outer_1"),
        _edge(x1, y_mid_top, x1, y_top, style="solid", elem_id="outer_2"),
        _edge(x1, y_top, x2, y_top, style="solid", elem_id="outer_3"),
        _edge(x2, y_top, x2, y_mid_top, style="solid", elem_id="outer_4"),
        _edge(x2, y_mid_top, x4, y_mid_top, style="solid", elem_id="outer_5"),
        _edge(x4, y_mid_top, x4, y_mid_bot, style="solid", elem_id="outer_6"),
        _edge(x4, y_mid_bot, x2, y_mid_bot, style="solid", elem_id="outer_7"),
        _edge(x2, y_mid_bot, x2, y_bot, style="solid", elem_id="outer_8"),
        _edge(x2, y_bot, x1, y_bot, style="solid", elem_id="outer_9"),
        _edge(x1, y_bot, x1, y_mid_bot, style="solid", elem_id="outer_10"),
        _edge(x1, y_mid_bot, x0, y_mid_bot, style="solid", elem_id="outer_11"),
        _edge(x0, y_mid_bot, x0, y_mid_top, style="solid", elem_id="outer_12"),
        # 5 interior fold edges
        _edge(x1, y_mid_top, x1, y_mid_bot, style="fold", stroke_role="muted", elem_id="fold_1"),
        _edge(x2, y_mid_top, x2, y_mid_bot, style="fold", stroke_role="muted", elem_id="fold_2"),
        _edge(x3, y_mid_top, x3, y_mid_bot, style="fold", stroke_role="muted", elem_id="fold_3"),
        _edge(x1, y_mid_top, x2, y_mid_top, style="fold", stroke_role="muted", elem_id="fold_4"),
        _edge(x1, y_mid_bot, x2, y_mid_bot, style="fold", stroke_role="muted", elem_id="fold_5"),
    ]

    labels = [
        _label(
            (x1 + x2) / 2.0,
            y_bot + 20.0,
            length_label,
            role="dimension",
            label_halo=True,
            elem_id="lbl_length",
        ),
        _label(
            (x0 + x1) / 2.0,
            y_mid_top - 22.0,
            breadth_label,
            role="dimension",
            label_halo=True,
            leader_to=((x0 + x1) / 2.0, y_mid_top),
            elem_id="lbl_breadth",
        ),
        _label(
            x4 + 44.0,
            (y_mid_top + y_mid_bot) / 2.0,
            height_label,
            role="dimension",
            label_halo=True,
            elem_id="lbl_height",
        ),
    ]

    raw: dict[str, Any] = {
        "version": SOLID_SPEC_VERSION,
        "kind": SOLID_SPEC_KIND,
        "viewBox": {
            "width": DEFAULT_NET_2D_VIEWBOX_WIDTH,
            "height": DEFAULT_NET_2D_VIEWBOX_HEIGHT,
        },
        "scene": "net_2d",
        "solidType": "rectangular_prism",
        "notToScale": True,
        "faces": faces,
        "ellipses": [],
        "edges": edges,
        "markers": [],
        "labels": labels,
        "altText": alt_text
        or (
            f"2D net of a rectangular prism showing six rectangular faces with length {length_label}, "
            f"breadth {breadth_label}, and height {height_label}."
        ),
    }
    if caption is not None:
        raw["caption"] = caption
    return _finalise_solid_spec(raw)


def build_triangular_prism_net_diagram(
    base_label: str | None = None,
    length_label: str | None = None,
    *,
    alt_text: str | None = None,
    caption: str | None = None,
) -> dict[str, Any]:
    """Build a 2D triangular prism net (3 side rectangles + 2 congruent triangular end flaps)."""
    w = 68.0
    l_px = 96.0
    x0 = 104.0
    x1 = x0 + w
    x2 = x1 + w
    x3 = x2 + w
    y_top = 82.0
    y_bot = y_top + l_px
    tri_h = w * math.sqrt(3.0) / 2.0
    top_apex = ((x1 + x2) / 2.0, y_top - tri_h)
    bot_apex = ((x1 + x2) / 2.0, y_bot + tri_h)

    faces = [
        _face([(x0, y_top), (x1, y_top), (x1, y_bot), (x0, y_bot)], fill_role="net", elem_id="face_rect_1"),
        _face([(x1, y_top), (x2, y_top), (x2, y_bot), (x1, y_bot)], fill_role="base", elem_id="face_rect_2"),
        _face([(x2, y_top), (x3, y_top), (x3, y_bot), (x2, y_bot)], fill_role="net", elem_id="face_rect_3"),
        _face([(x1, y_top), (x2, y_top), top_apex], fill_role="net", elem_id="face_tri_top"),
        _face([(x1, y_bot), (x2, y_bot), bot_apex], fill_role="net", elem_id="face_tri_bot"),
    ]
    edges = [
        # Outer solid edges
        _edge(x0, y_top, x1, y_top, style="solid", elem_id="outer_tl"),
        _edge(x1, y_top, top_apex[0], top_apex[1], style="solid", tick_marks=1, elem_id="outer_tri_tl"),
        _edge(x2, y_top, top_apex[0], top_apex[1], style="solid", tick_marks=1, elem_id="outer_tri_tr"),
        _edge(x2, y_top, x3, y_top, style="solid", elem_id="outer_tr"),
        _edge(x3, y_top, x3, y_bot, style="solid", elem_id="outer_right"),
        _edge(x3, y_bot, x2, y_bot, style="solid", elem_id="outer_br"),
        _edge(x2, y_bot, bot_apex[0], bot_apex[1], style="solid", tick_marks=1, elem_id="outer_tri_br"),
        _edge(x1, y_bot, bot_apex[0], bot_apex[1], style="solid", tick_marks=1, elem_id="outer_tri_bl"),
        _edge(x1, y_bot, x0, y_bot, style="solid", elem_id="outer_bl"),
        _edge(x0, y_bot, x0, y_top, style="solid", elem_id="outer_left"),
        # 4 interior fold edges
        _edge(x1, y_top, x1, y_bot, style="fold", stroke_role="muted", elem_id="fold_v1"),
        _edge(x2, y_top, x2, y_bot, style="fold", stroke_role="muted", elem_id="fold_v2"),
        _edge(x1, y_top, x2, y_top, style="fold", stroke_role="muted", elem_id="fold_top_tri"),
        _edge(x1, y_bot, x2, y_bot, style="fold", stroke_role="muted", elem_id="fold_bot_tri"),
    ]
    labels: list[dict[str, Any]] = []
    if base_label:
        labels.append(
            _label(
                (x0 + x1) / 2.0,
                y_top - 22.0,
                base_label,
                role="dimension",
                label_halo=True,
                leader_to=((x0 + x1) / 2.0, y_top),
                elem_id="lbl_base",
            )
        )
    if length_label:
        labels.append(
            _label(
                x3 + 46.0,
                (y_top + y_bot) / 2.0,
                length_label,
                role="dimension",
                label_halo=True,
                elem_id="lbl_length",
            )
        )

    raw: dict[str, Any] = {
        "version": SOLID_SPEC_VERSION,
        "kind": SOLID_SPEC_KIND,
        "viewBox": {
            "width": DEFAULT_NET_2D_VIEWBOX_WIDTH,
            "height": DEFAULT_NET_2D_VIEWBOX_HEIGHT,
        },
        "scene": "net_2d",
        "solidType": "triangular_prism",
        "notToScale": True,
        "faces": faces,
        "ellipses": [],
        "edges": edges,
        "markers": [],
        "labels": labels,
        "altText": alt_text
        or "2D net of a triangular prism showing three rectangular side faces and two congruent triangular end flaps.",
    }
    if caption is not None:
        raw["caption"] = caption
    return _finalise_solid_spec(raw)


def build_square_pyramid_net_diagram(
    base_label: str | None = None,
    slant_label: str | None = None,
    *,
    alt_text: str | None = None,
    caption: str | None = None,
) -> dict[str, Any]:
    """Build a 2D square pyramid net (central square + 4 radiating congruent isosceles triangles)."""
    cx, cy = 204.0, 130.0
    half = 34.0
    tri_h = 66.0
    x0, x1 = cx - half, cx + half
    y0, y1 = cy - half, cy + half

    top_a = (cx, y0 - tri_h)
    bot_a = (cx, y1 + tri_h)
    left_a = (x0 - tri_h, cy)
    right_a = (x1 + tri_h, cy)

    faces = [
        _face([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill_role="base", elem_id="face_square_base"),
        _face([(x0, y0), (x1, y0), top_a], fill_role="net", elem_id="face_tri_top"),
        _face([(x1, y0), (x1, y1), right_a], fill_role="net", elem_id="face_tri_right"),
        _face([(x1, y1), (x0, y1), bot_a], fill_role="net", elem_id="face_tri_bot"),
        _face([(x0, y1), (x0, y0), left_a], fill_role="net", elem_id="face_tri_left"),
    ]
    edges = [
        # Central square fold lines
        _edge(x0, y0, x1, y0, style="fold", stroke_role="muted", elem_id="fold_top"),
        _edge(x1, y0, x1, y1, style="fold", stroke_role="muted", elem_id="fold_right"),
        _edge(x1, y1, x0, y1, style="fold", stroke_role="muted", elem_id="fold_bot"),
        _edge(x0, y1, x0, y0, style="fold", stroke_role="muted", elem_id="fold_left"),
        # 8 outer equal slant edges with tick marks
        _edge(x0, y0, *top_a, style="solid", tick_marks=1, elem_id="outer_tl"),
        _edge(x1, y0, *top_a, style="solid", tick_marks=1, elem_id="outer_tr"),
        _edge(x1, y0, *right_a, style="solid", tick_marks=1, elem_id="outer_rt"),
        _edge(x1, y1, *right_a, style="solid", tick_marks=1, elem_id="outer_rb"),
        _edge(x1, y1, *bot_a, style="solid", tick_marks=1, elem_id="outer_br"),
        _edge(x0, y1, *bot_a, style="solid", tick_marks=1, elem_id="outer_bl"),
        _edge(x0, y1, *left_a, style="solid", tick_marks=1, elem_id="outer_lb"),
        _edge(x0, y0, *left_a, style="solid", tick_marks=1, elem_id="outer_lt"),
    ]
    markers: list[dict[str, Any]] = []
    labels: list[dict[str, Any]] = []
    if base_label:
        clean_base = base_label.strip()
        base_text = clean_base if "=" in clean_base else f"base = {clean_base}"
        labels.append(
            _label(
                106.0,
                214.0,
                base_text,
                role="dimension",
                label_halo=True,
                leader_to=(cx, y1),
                font_size=11.5,
                elem_id="lbl_base",
            )
        )
    if slant_label:
        edges.append(
            _edge(x1, cy, right_a[0], cy, style="dashed", stroke_role="accent", elem_id="edge_slant_alt")
        )
        markers.append(
            _right_angle(x1, cy, 1.0, 0.0, 0.0, -1.0, size=8.0, elem_id="marker_slant_ra")
        )
        labels.append(
            _label(
                354.0,
                92.0,
                slant_label,
                role="dimension",
                label_halo=True,
                leader_to=((x1 + right_a[0]) / 2.0, cy),
                elem_id="lbl_slant",
            )
        )

    raw: dict[str, Any] = {
        "version": SOLID_SPEC_VERSION,
        "kind": SOLID_SPEC_KIND,
        "viewBox": {
            "width": DEFAULT_NET_2D_VIEWBOX_WIDTH,
            "height": DEFAULT_NET_2D_VIEWBOX_HEIGHT,
        },
        "scene": "net_2d",
        "solidType": "square_pyramid",
        "notToScale": True,
        "faces": faces,
        "ellipses": [],
        "edges": edges,
        "markers": markers,
        "labels": labels,
        "altText": alt_text
        or "2D net of a square-based pyramid showing a central square base and four congruent isosceles triangular faces.",
    }
    if caption is not None:
        raw["caption"] = caption
    return _finalise_solid_spec(raw)


def build_triangular_pyramid_net_diagram(
    *,
    alt_text: str | None = None,
    caption: str | None = None,
) -> dict[str, Any]:
    """Build a 2D tetrahedron net (central equilateral triangle + 3 outer equilateral triangles)."""
    outer_side = 216.0
    outer_h = outer_side * math.sqrt(3.0) / 2.0
    top = (210.0, 34.0)
    bl = (210.0 - outer_side / 2.0, 34.0 + outer_h)
    br = (210.0 + outer_side / 2.0, 34.0 + outer_h)
    ml = ((top[0] + bl[0]) / 2.0, (top[1] + bl[1]) / 2.0)
    mr = ((top[0] + br[0]) / 2.0, (top[1] + br[1]) / 2.0)
    mb = ((bl[0] + br[0]) / 2.0, (bl[1] + br[1]) / 2.0)

    faces = [
        _face([ml, mr, mb], fill_role="base", elem_id="face_center_tri"),
        _face([top, mr, ml], fill_role="net", elem_id="face_top_tri"),
        _face([bl, mb, ml], fill_role="net", elem_id="face_left_tri"),
        _face([br, mr, mb], fill_role="net", elem_id="face_right_tri"),
    ]
    edges = [
        # 3 interior fold lines
        _edge(*ml, *mr, style="fold", stroke_role="muted", elem_id="fold_top"),
        _edge(*mr, *mb, style="fold", stroke_role="muted", elem_id="fold_right"),
        _edge(*mb, *ml, style="fold", stroke_role="muted", elem_id="fold_left"),
        # 6 outer equal edges
        _edge(*top, *ml, style="solid", tick_marks=1, elem_id="outer_1"),
        _edge(*ml, *bl, style="solid", tick_marks=1, elem_id="outer_2"),
        _edge(*bl, *mb, style="solid", tick_marks=1, elem_id="outer_3"),
        _edge(*mb, *br, style="solid", tick_marks=1, elem_id="outer_4"),
        _edge(*br, *mr, style="solid", tick_marks=1, elem_id="outer_5"),
        _edge(*mr, *top, style="solid", tick_marks=1, elem_id="outer_6"),
    ]

    raw: dict[str, Any] = {
        "version": SOLID_SPEC_VERSION,
        "kind": SOLID_SPEC_KIND,
        "viewBox": {
            "width": DEFAULT_NET_2D_VIEWBOX_WIDTH,
            "height": DEFAULT_NET_2D_VIEWBOX_HEIGHT,
        },
        "scene": "net_2d",
        "solidType": "triangular_pyramid",
        "notToScale": True,
        "faces": faces,
        "ellipses": [],
        "edges": edges,
        "markers": [],
        "labels": [],
        "altText": alt_text
        or "2D net of a triangular pyramid (tetrahedron) made of four congruent equilateral triangles with interior fold lines.",
    }
    if caption is not None:
        raw["caption"] = caption
    return _finalise_solid_spec(raw)


# ---------------------------------------------------------------------------
# 6. Side-by-Side Scaling Comparison Builder (scene="comparison", 440x260)
# ---------------------------------------------------------------------------


def _pick_dim(dims: Mapping[str, str], keys: tuple[str, ...], default: str = "") -> str:
    for key in keys:
        val = dims.get(key)
        if isinstance(val, str) and val.strip():
            return val.strip()
    return default


def _infer_scale_mode(
    solid_type: Literal["cylinder", "rectangular_prism"],
    orig_dims: Mapping[str, str],
    scaled_dims: Mapping[str, str],
) -> Literal["all", "radius_only", "height_only", "one_dim"]:
    if solid_type == "cylinder":
        orig_r = _pick_dim(orig_dims, ("r", "radius", "d", "diameter"))
        scaled_r = _pick_dim(scaled_dims, ("r", "radius", "d", "diameter"))
        orig_h = _pick_dim(orig_dims, ("h", "height"))
        scaled_h = _pick_dim(scaled_dims, ("h", "height"))
        r_changed = bool(orig_r and scaled_r and orig_r != scaled_r)
        h_changed = bool(orig_h and scaled_h and orig_h != scaled_h)
        if r_changed and not h_changed:
            return "radius_only"
        if h_changed and not r_changed:
            return "height_only"
        return "all"

    orig_l = _pick_dim(orig_dims, ("l", "length"))
    scaled_l = _pick_dim(scaled_dims, ("l", "length"))
    orig_b = _pick_dim(orig_dims, ("b", "breadth", "w", "width"))
    scaled_b = _pick_dim(scaled_dims, ("b", "breadth", "w", "width"))
    orig_h = _pick_dim(orig_dims, ("h", "height"))
    scaled_h = _pick_dim(scaled_dims, ("h", "height"))
    l_changed = bool(orig_l and scaled_l and orig_l != scaled_l)
    b_changed = bool(orig_b and scaled_b and orig_b != scaled_b)
    h_changed = bool(orig_h and scaled_h and orig_h != scaled_h)
    if int(l_changed) + int(b_changed) + int(h_changed) == 1:
        return "height_only" if h_changed else "one_dim"
    return "all"


def build_scaling_comparison_diagram(
    solid_type: Literal["cylinder", "rectangular_prism"],
    orig_dims: dict[str, str],
    scaled_dims: dict[str, str],
    *,
    orig_title: str = "Original",
    scaled_title: str = "Scaled",
    scale_mode: Literal[
        "all",
        "radius_only",
        "height_only",
        "one_dim",
        "two_dims",
        "shrink_all",
        "radius_up_height_down",
        "length_up_height_down",
    ]
    | None = None,
    alt_text: str | None = None,
    caption: str | None = None,
) -> dict[str, Any]:
    """Build a side-by-side Original -> Scaled comparison diagram for Volume/SA scaling."""
    effective_mode = (
        scale_mode
        if scale_mode is not None
        else _infer_scale_mode(solid_type, orig_dims, scaled_dims)
    )
    faces: list[dict[str, Any]] = []
    ellipses: list[dict[str, Any]] = []
    edges: list[dict[str, Any]] = []
    markers: list[dict[str, Any]] = []
    labels: list[dict[str, Any]] = []

    if solid_type == "cylinder":
        orig_r = _pick_dim(orig_dims, ("r", "radius", "d", "diameter"))
        orig_h = _pick_dim(orig_dims, ("h", "height"))
        scaled_r = _pick_dim(scaled_dims, ("r", "radius", "d", "diameter"))
        scaled_h = _pick_dim(scaled_dims, ("h", "height"))

        cyl_mode = effective_mode
        if cyl_mode == "one_dim":
            cyl_mode = (
                "height_only"
                if (orig_h and scaled_h and orig_h != scaled_h and orig_r == scaled_r)
                else "radius_only"
            )

        if cyl_mode == "radius_only":
            lcx, l_top, l_bot, l_rx, l_ry = 138.0, 98.0, 212.0, 30.0, 11.0
            rcx, r_top, r_bot, r_rx, r_ry = 284.0, 98.0, 212.0, 50.0, 17.0
            l_rad_lbl_y, r_rad_lbl_y = 56.0, 56.0
        elif cyl_mode == "height_only":
            lcx, l_top, l_bot, l_rx, l_ry = 140.0, 132.0, 212.0, 36.0, 12.5
            rcx, r_top, r_bot, r_rx, r_ry = 292.0, 82.0, 212.0, 36.0, 12.5
            l_rad_lbl_y, r_rad_lbl_y = 90.0, 50.0
        elif cyl_mode == "radius_up_height_down":
            lcx, l_top, l_bot, l_rx, l_ry = 138.0, 86.0, 212.0, 30.0, 11.0
            rcx, r_top, r_bot, r_rx, r_ry = 284.0, 144.0, 212.0, 50.0, 17.0
            l_rad_lbl_y, r_rad_lbl_y = 50.0, 96.0
        elif cyl_mode == "shrink_all":
            lcx, l_top, l_bot, l_rx, l_ry = 140.0, 84.0, 212.0, 48.0, 16.0
            rcx, r_top, r_bot, r_rx, r_ry = 290.0, 126.0, 212.0, 32.0, 11.5
            l_rad_lbl_y, r_rad_lbl_y = 50.0, 86.0
        else:
            lcx, l_top, l_bot, l_rx, l_ry = 138.0, 110.0, 212.0, 34.0, 12.0
            rcx, r_top, r_bot, r_rx, r_ry = 288.0, 84.0, 212.0, 48.0, 16.0
            l_rad_lbl_y, r_rad_lbl_y = 68.0, 52.0

        labels.extend(
            [
                _label(lcx, 24.0, orig_title, role="title", label_halo=False, elem_id="title_orig"),
                _label(rcx, 24.0, scaled_title, role="title", label_halo=False, elem_id="title_scaled"),
            ]
        )

        # Central scaling arrow centered cleanly in the whitespace between the two cylinders
        arrow_mid = ((lcx + l_rx) + (rcx - r_rx)) / 2.0
        arrow_y = ((l_top + l_bot) / 2.0 + (r_top + r_bot) / 2.0) / 2.0
        edges.append(
            _edge(
                arrow_mid - 16.0,
                arrow_y,
                arrow_mid + 16.0,
                arrow_y,
                style="dimension",
                stroke_role="accent",
                arrows="end",
                elem_id="arrow_scale",
            )
        )

        # Left: original cylinder with height callout mirrored on its LEFT side
        faces.append(
            _face(
                [(lcx - l_rx, l_top), (lcx + l_rx, l_top), (lcx + l_rx, l_bot), (lcx - l_rx, l_bot)],
                fill_role="front",
                opacity=0.25,
                elem_id="orig_body",
            )
        )
        ellipses.extend(
            [
                _ellipse(lcx, l_bot, l_rx, l_ry, fill_role="base", stroke_style="front_solid_back_dashed", elem_id="orig_bot"),
                _ellipse(lcx, l_top, l_rx, l_ry, fill_role="top", stroke_style="solid", elem_id="orig_top"),
            ]
        )
        orig_dim_x = lcx - l_rx - 9.0
        edges.extend(
            [
                _edge(lcx - l_rx, l_top, lcx - l_rx, l_bot, style="solid", elem_id="orig_left"),
                _edge(lcx + l_rx, l_top, lcx + l_rx, l_bot, style="solid", elem_id="orig_right"),
                _edge(lcx, l_top, lcx + l_rx, l_top, style="solid", stroke_role="accent", elem_id="orig_rad"),
                _edge(lcx - l_rx - 4.0, l_top, lcx - l_rx - 13.0, l_top, style="aux", stroke_role="muted", elem_id="orig_h_ext_top"),
                _edge(lcx - l_rx - 4.0, l_bot, lcx - l_rx - 13.0, l_bot, style="aux", stroke_role="muted", elem_id="orig_h_ext_bot"),
                _edge(orig_dim_x, l_top, orig_dim_x, l_bot, style="dimension", stroke_role="accent", arrows="both", elem_id="orig_h_dim"),
            ]
        )
        markers.append(_dot(lcx, l_top, elem_id="orig_centre"))

        if orig_r:
            labels.append(
                _label(lcx + 12.0, l_rad_lbl_y, orig_r, role="dimension", label_halo=True, leader_to=(lcx + l_rx * 0.5, l_top), font_size=11.0, elem_id="lbl_orig_r")
            )
        if orig_h:
            labels.append(
                _label(50.0, (l_top + l_bot) / 2.0, orig_h, role="dimension", label_halo=True, font_size=11.0, elem_id="lbl_orig_h")
            )

        # Right: scaled cylinder with height callout on its RIGHT side
        faces.append(
            _face(
                [(rcx - r_rx, r_top), (rcx + r_rx, r_top), (rcx + r_rx, r_bot), (rcx - r_rx, r_bot)],
                fill_role="accent",
                opacity=0.22,
                elem_id="scaled_body",
            )
        )
        ellipses.extend(
            [
                _ellipse(rcx, r_bot, r_rx, r_ry, fill_role="base", stroke_style="front_solid_back_dashed", elem_id="scaled_bot"),
                _ellipse(rcx, r_top, r_rx, r_ry, fill_role="top", stroke_style="solid", elem_id="scaled_top"),
            ]
        )
        scaled_dim_x = rcx + r_rx + 9.0
        edges.extend(
            [
                _edge(rcx - r_rx, r_top, rcx - r_rx, r_bot, style="solid", elem_id="scaled_left"),
                _edge(rcx + r_rx, r_top, rcx + r_rx, r_bot, style="solid", elem_id="scaled_right"),
                _edge(rcx, r_top, rcx + r_rx, r_top, style="solid", stroke_role="accent", elem_id="scaled_rad"),
                _edge(rcx + r_rx + 4.0, r_top, rcx + r_rx + 13.0, r_top, style="aux", stroke_role="muted", elem_id="scaled_h_ext_top"),
                _edge(rcx + r_rx + 4.0, r_bot, rcx + r_rx + 13.0, r_bot, style="aux", stroke_role="muted", elem_id="scaled_h_ext_bot"),
                _edge(scaled_dim_x, r_top, scaled_dim_x, r_bot, style="dimension", stroke_role="accent", arrows="both", elem_id="scaled_h_dim"),
            ]
        )
        markers.append(_dot(rcx, r_top, elem_id="scaled_centre"))

        if scaled_r:
            labels.append(
                _label(rcx + 14.0, r_rad_lbl_y, scaled_r, role="dimension", label_halo=True, leader_to=(rcx + r_rx * 0.5, r_top), font_size=11.0, elem_id="lbl_scaled_r")
            )
        if scaled_h:
            labels.append(
                _label(390.0, (r_top + r_bot) / 2.0, scaled_h, role="dimension", label_halo=True, font_size=11.0, elem_id="lbl_scaled_h")
            )
    else:
        labels.extend(
            [
                _label(132.0, 24.0, orig_title, role="title", label_halo=False, elem_id="title_orig"),
                _label(292.0, 24.0, scaled_title, role="title", label_halo=False, elem_id="title_scaled"),
            ]
        )

        if effective_mode == "height_only":
            orig_geom = (96.0, 146.0, 66.0, 52.0, 22.0, -20.0)
            scaled_geom = (244.0, 114.0, 66.0, 84.0, 22.0, -20.0)
        elif effective_mode == "one_dim":
            orig_geom = (96.0, 134.0, 54.0, 64.0, 22.0, -20.0)
            scaled_geom = (238.0, 134.0, 84.0, 64.0, 22.0, -20.0)
        elif effective_mode == "two_dims":
            orig_geom = (96.0, 134.0, 52.0, 64.0, 18.0, -16.0)
            scaled_geom = (236.0, 134.0, 80.0, 64.0, 28.0, -24.0)
        elif effective_mode == "length_up_height_down":
            orig_geom = (96.0, 116.0, 52.0, 82.0, 20.0, -18.0)
            scaled_geom = (238.0, 148.0, 84.0, 50.0, 20.0, -18.0)
        elif effective_mode == "shrink_all":
            orig_geom = (94.0, 122.0, 76.0, 76.0, 24.0, -22.0)
            scaled_geom = (246.0, 144.0, 56.0, 54.0, 18.0, -16.0)
        else:
            orig_geom = (96.0, 140.0, 62.0, 58.0, 20.0, -18.0)
            scaled_geom = (240.0, 122.0, 78.0, 76.0, 26.0, -24.0)

        orig_right_x = orig_geom[0] + orig_geom[2] + orig_geom[4]
        scaled_left_x = scaled_geom[0]
        arrow_mid = (orig_right_x + scaled_left_x) / 2.0
        edges.append(
            _edge(
                arrow_mid - 16.0,
                152.0,
                arrow_mid + 16.0,
                152.0,
                style="dimension",
                stroke_role="accent",
                arrows="end",
                elem_id="arrow_scale",
            )
        )

        def _add_mini_prism(
            prefix: str,
            x0: float,
            y0: float,
            w: float,
            h: float,
            dx: float,
            dy: float,
            dims: Mapping[str, str],
            front_role: str,
            *,
            height_on_left: bool,
        ) -> None:
            fbl = (x0, y0 + h)
            fbr = (x0 + w, y0 + h)
            ftr = (x0 + w, y0)
            ftl = (x0, y0)
            bbl = (fbl[0] + dx, fbl[1] + dy)
            bbr = (fbr[0] + dx, fbr[1] + dy)
            btr = (ftr[0] + dx, ftr[1] + dy)
            btl = (ftl[0] + dx, ftl[1] + dy)
            faces.extend(
                [
                    _face([fbl, fbr, ftr, ftl], fill_role=front_role, elem_id=f"{prefix}_front"),
                    _face([ftl, ftr, btr, btl], fill_role="top", elem_id=f"{prefix}_top"),
                    _face([fbr, bbr, btr, ftr], fill_role="side", elem_id=f"{prefix}_side"),
                ]
            )
            edges.extend(
                [
                    _edge(*bbl, *fbl, style="dashed", stroke_role="muted", elem_id=f"{prefix}_hd"),
                    _edge(*bbl, *bbr, style="dashed", stroke_role="muted", elem_id=f"{prefix}_hb"),
                    _edge(*bbl, *btl, style="dashed", stroke_role="muted", elem_id=f"{prefix}_hv"),
                    _edge(*fbl, *fbr, style="solid", elem_id=f"{prefix}_fb"),
                    _edge(*fbr, *ftr, style="solid", elem_id=f"{prefix}_fr"),
                    _edge(*ftr, *ftl, style="solid", elem_id=f"{prefix}_ft"),
                    _edge(*ftl, *fbl, style="solid", elem_id=f"{prefix}_fl"),
                    _edge(*ftl, *btl, style="solid", elem_id=f"{prefix}_tl"),
                    _edge(*ftr, *btr, style="solid", elem_id=f"{prefix}_tr"),
                    _edge(*btl, *btr, style="solid", elem_id=f"{prefix}_bt"),
                    _edge(*fbr, *bbr, style="solid", elem_id=f"{prefix}_br"),
                    _edge(*bbr, *btr, style="solid", elem_id=f"{prefix}_bvr"),
                ]
            )
            l_val = _pick_dim(dims, ("l", "length"))
            b_val = _pick_dim(dims, ("b", "breadth", "w", "width"))
            h_val = _pick_dim(dims, ("h", "height"))
            if l_val:
                labels.append(
                    _label((fbl[0] + fbr[0]) / 2.0, fbl[1] + 26.0, l_val, role="dimension", label_halo=True, font_size=11.0, elem_id=f"lbl_{prefix}_l")
                )
            if b_val:
                b_lbl_x = bbr[0] + (10.0 if height_on_left else 16.0)
                labels.append(
                    _label(
                        b_lbl_x,
                        fbl[1] + 2.0,
                        b_val,
                        role="dimension",
                        label_halo=True,
                        leader_to=((fbr[0] + bbr[0]) / 2.0, (fbr[1] + bbr[1]) / 2.0),
                        font_size=11.0,
                        elem_id=f"lbl_{prefix}_b",
                    )
                )
            if h_val:
                if height_on_left:
                    dim_x = x0 - 8.0
                    edges.extend(
                        [
                            _edge(x0 - 4.0, y0, x0 - 12.0, y0, style="aux", stroke_role="muted", elem_id=f"{prefix}_h_ext_top"),
                            _edge(x0 - 4.0, y0 + h, x0 - 12.0, y0 + h, style="aux", stroke_role="muted", elem_id=f"{prefix}_h_ext_bot"),
                            _edge(dim_x, y0, dim_x, y0 + h, style="dimension", stroke_role="accent", arrows="both", elem_id=f"{prefix}_h_dim"),
                        ]
                    )
                    labels.append(
                        _label(50.0, y0 + h / 2.0, h_val, role="dimension", label_halo=True, font_size=11.0, elem_id=f"lbl_{prefix}_h")
                    )
                else:
                    dim_x = bbr[0] + 8.0
                    edges.extend(
                        [
                            _edge(bbr[0] + 4.0, btr[1], bbr[0] + 12.0, btr[1], style="aux", stroke_role="muted", elem_id=f"{prefix}_h_ext_top"),
                            _edge(bbr[0] + 4.0, bbr[1], bbr[0] + 12.0, bbr[1], style="aux", stroke_role="muted", elem_id=f"{prefix}_h_ext_bot"),
                            _edge(dim_x, btr[1], dim_x, bbr[1], style="dimension", stroke_role="accent", arrows="both", elem_id=f"{prefix}_h_dim"),
                        ]
                    )
                    labels.append(
                        _label(390.0, (bbr[1] + btr[1]) / 2.0, h_val, role="dimension", label_halo=True, font_size=11.0, elem_id=f"lbl_{prefix}_h")
                    )

        _add_mini_prism("orig", *orig_geom, orig_dims, "front", height_on_left=True)
        _add_mini_prism("scaled", *scaled_geom, scaled_dims, "accent", height_on_left=False)

    solid_name = "cylinders" if solid_type == "cylinder" else "rectangular prisms"
    default_alt = (
        f"Side-by-side comparison of {orig_title} and {scaled_title} {solid_name} "
        "showing how scaling dimensions changes the solid."
    )

    raw: dict[str, Any] = {
        "version": SOLID_SPEC_VERSION,
        "kind": SOLID_SPEC_KIND,
        "viewBox": {
            "width": DEFAULT_COMPARISON_VIEWBOX_WIDTH,
            "height": DEFAULT_COMPARISON_VIEWBOX_HEIGHT,
        },
        "scene": "comparison",
        "solidType": solid_type,
        "notToScale": True,
        "faces": faces,
        "ellipses": ellipses,
        "edges": edges,
        "markers": markers,
        "labels": labels,
        "altText": alt_text or default_alt,
    }
    if caption is not None:
        raw["caption"] = caption
    return _finalise_solid_spec(raw)


# ---------------------------------------------------------------------------
# 7. Deterministic Preview Showcase & Contact Sheet Helpers (/v1/dev/solid-preview)
# ---------------------------------------------------------------------------


_PYRAMID_PYTHAGOREAN_TRIPLES: tuple[tuple[Decimal, Decimal, Decimal], ...] = (
    (Decimal("3"), Decimal("4"), Decimal("5")),
    (Decimal("6"), Decimal("8"), Decimal("10")),
    (Decimal("5"), Decimal("12"), Decimal("13")),
    (Decimal("8"), Decimal("15"), Decimal("17")),
    (Decimal("9"), Decimal("12"), Decimal("15")),
    (Decimal("4.5"), Decimal("6"), Decimal("7.5")),
    (Decimal("2.5"), Decimal("6"), Decimal("6.5")),
)


def _build_seeded_preset(preset_id: str, seed: int) -> tuple[str, str, dict[str, Any]]:
    """Build a deterministic seeded specimen for a named preview preset."""
    rng = random.Random(f"solid_preview:{preset_id}:{int(seed)}")
    r_vals = [Decimal("3"), Decimal("3.5"), Decimal("4"), Decimal("5"), Decimal("6.5"), Decimal("7"), Decimal("8")]
    h_vals = [Decimal("8"), Decimal("10"), Decimal("12"), Decimal("12.5"), Decimal("14"), Decimal("15"), Decimal("18")]
    l_vals = [Decimal("6"), Decimal("8"), Decimal("9.5"), Decimal("10"), Decimal("12"), Decimal("14")]
    b_vals = [Decimal("4"), Decimal("5"), Decimal("5.5"), Decimal("6"), Decimal("7"), Decimal("8")]
    units = ["cm", "m", "mm"]

    r = rng.choice(r_vals)
    h = rng.choice(h_vals)
    l_v = rng.choice(l_vals)
    b_v = rng.choice(b_vals)
    unit = rng.choice(units)

    if preset_id == "cylinder_closed":
        use_d = bool(seed % 2 == 0)
        dim_lbl = f"d = {format_sa_dim(r * 2, unit)}" if use_d else f"r = {format_sa_dim(r, unit)}"
        spec = build_cylinder_diagram(
            dim_lbl,
            f"h = {format_sa_dim(h, unit)}",
            variant="closed",
            use_diameter=use_d,
            show_axis=bool(seed % 3 == 0),
        )
        return ("Closed Right Cylinder", "solid_3d · cylinder (closed)", spec)

    if preset_id == "cylinder_open_top":
        spec = build_cylinder_diagram(
            f"r = {format_sa_dim(r, unit)}",
            f"h = {format_sa_dim(h, unit)}",
            variant="open_top",
        )
        return ("Open-Top Cylinder", "solid_3d · cylinder (open_top)", spec)

    if preset_id == "cylinder_hollow_tube":
        spec = build_cylinder_diagram(
            f"r = {format_sa_dim(r, unit)}",
            f"h = {format_sa_dim(h, unit)}",
            variant="hollow_tube",
        )
        return ("Hollow Cylindrical Tube", "solid_3d · cylinder (hollow_tube)", spec)

    if preset_id == "sphere":
        use_d = bool(seed % 2 == 0)
        dim_lbl = f"d = {format_sa_dim(r * 2, unit)}" if use_d else f"r = {format_sa_dim(r, unit)}"
        spec = build_sphere_diagram(dim_lbl, use_diameter=use_d)
        return ("Sphere", "solid_3d · sphere", spec)

    if preset_id == "cube":
        s_lbl = format_sa_dim(b_v, unit)
        spec = build_rectangular_prism_diagram(s_lbl, s_lbl, s_lbl, is_cube=True)
        return ("Cube", "solid_3d · cube", spec)

    if preset_id == "rectangular_prism":
        spec = build_rectangular_prism_diagram(
            format_sa_dim(l_v, unit),
            format_sa_dim(b_v, unit),
            format_sa_dim(h, unit),
        )
        return ("Rectangular Prism", "solid_3d · rectangular_prism", spec)

    if preset_id == "triangular_prism":
        spec = build_triangular_prism_diagram(
            format_sa_dim(b_v, unit),
            format_sa_dim(r, unit),
            format_sa_dim(l_v, unit),
            right_angled=bool(seed % 2 == 0),
        )
        return ("Triangular Prism", "solid_3d · triangular_prism", spec)

    if preset_id == "square_pyramid":
        show_slant = bool(seed % 2 == 0)
        half_base, pyr_h, pyr_s = rng.choice(_PYRAMID_PYTHAGOREAN_TRIPLES)
        spec = build_square_pyramid_diagram(
            format_sa_dim(half_base * 2, unit),
            height_label=f"h = {format_sa_dim(pyr_h, unit)}",
            slant_label=f"s = {format_sa_dim(pyr_s, unit)}" if show_slant else None,
        )
        return ("Square-Based Pyramid", "solid_3d · square_pyramid", spec)

    if preset_id == "triangular_pyramid":
        spec = build_triangular_pyramid_diagram(edge_label=format_sa_dim(b_v, unit))
        return ("Triangular Pyramid (Tetrahedron)", "solid_3d · triangular_pyramid", spec)

    if preset_id == "net_cylinder":
        net_var: Literal["canonical", "same_side_invalid"] = (
            "same_side_invalid" if seed % 4 == 0 else "canonical"
        )
        spec = build_cylinder_net_diagram(
            f"r = {format_sa_dim(r, unit)}",
            f"h = {format_sa_dim(h, unit)}",
            circumference_label="length = 2πr",
            variant=net_var,
        )
        return ("Cylinder Net (2D)", f"net_2d · cylinder ({net_var})", spec)

    if preset_id == "net_cube":
        cube_variants: tuple[Literal["cross", "t_shape", "stairs", "invalid_2x3"], ...] = (
            "cross",
            "t_shape",
            "stairs",
            "invalid_2x3",
        )
        chosen_var = cube_variants[(seed - 1) % len(cube_variants)]
        spec = build_cube_net_diagram(variant=chosen_var)
        return ("Cube Net (2D)", f"net_2d · cube ({chosen_var})", spec)

    if preset_id == "net_rectangular_prism":
        spec = build_rectangular_prism_net_diagram(
            format_sa_dim(l_v, unit),
            format_sa_dim(b_v, unit),
            format_sa_dim(h, unit),
        )
        return ("Rectangular Prism Net (2D)", "net_2d · rectangular_prism", spec)

    if preset_id == "net_triangular_prism":
        spec = build_triangular_prism_net_diagram(
            base_label=format_sa_dim(b_v, unit),
            length_label=format_sa_dim(l_v, unit),
        )
        return ("Triangular Prism Net (2D)", "net_2d · triangular_prism", spec)

    if preset_id == "net_square_pyramid":
        spec = build_square_pyramid_net_diagram(
            base_label=format_sa_dim(b_v, unit),
            slant_label=f"s = {format_sa_dim(h, unit)}",
        )
        return ("Square Pyramid Net (2D)", "net_2d · square_pyramid", spec)

    if preset_id == "net_triangular_pyramid":
        spec = build_triangular_pyramid_net_diagram()
        return ("Triangular Pyramid Net (2D)", "net_2d · triangular_pyramid", spec)

    if preset_id == "comparison_cylinder":
        k_val = Decimal("2") if seed % 2 == 1 else Decimal("3")
        spec = build_scaling_comparison_diagram(
            "cylinder",
            {"r": f"r = {format_sa_dim(r, unit)}", "h": f"h = {format_sa_dim(h, unit)}"},
            {"r": f"r = {format_sa_dim(r * k_val, unit)}", "h": f"h = {format_sa_dim(h, unit)}"},
            orig_title="Original",
            scaled_title=f"Radius × {format_sa_dim(k_val, '')}",
            scale_mode="radius_only",
        )
        return ("Cylinder Scaling Comparison", "comparison · cylinder", spec)

    if preset_id == "comparison_prism":
        spec = build_scaling_comparison_diagram(
            "rectangular_prism",
            {
                "l": format_sa_dim(l_v, unit),
                "b": format_sa_dim(b_v, unit),
                "h": format_sa_dim(r, unit),
            },
            {
                "l": format_sa_dim(l_v * 2, unit),
                "b": format_sa_dim(b_v * 2, unit),
                "h": format_sa_dim(r * 2, unit),
            },
            orig_title="Original",
            scaled_title="All Dimensions × 2",
            scale_mode="all",
        )
        return ("Prism Scaling Comparison", "comparison · rectangular_prism", spec)

    raise ValueError(f"Unknown solid preview preset {preset_id!r}.")


SOLID_PREVIEW_PRESETS: tuple[str, ...] = (
    "cylinder_closed",
    "cylinder_open_top",
    "cylinder_hollow_tube",
    "sphere",
    "cube",
    "rectangular_prism",
    "triangular_prism",
    "square_pyramid",
    "triangular_pyramid",
    "net_cylinder",
    "net_cube",
    "net_rectangular_prism",
    "net_triangular_prism",
    "net_square_pyramid",
    "net_triangular_pyramid",
    "comparison_cylinder",
    "comparison_prism",
)


def _solid_spec_fingerprint(spec: dict[str, Any]) -> str:
    canonical = json.dumps(spec, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16]


def get_solid_preview_bundle(seed: int = 1) -> list[dict[str, Any]]:
    """Return all deterministic Wave 8 Phase 0 solid/net/comparison showcase previews."""
    items: list[dict[str, Any]] = []
    for preset_id in SOLID_PREVIEW_PRESETS:
        title, concept_tag, spec = _build_seeded_preset(preset_id, seed)
        errors = validate_solid_diagram_spec(spec)
        items.append(
            {
                "id": preset_id,
                "title": title,
                "concept_tag": concept_tag,
                "seed": int(seed),
                "topology": f"{spec['scene']}:{spec['solidType']}",
                "diagram_spec": spec,
                "alt_text": str(spec["altText"]),
                "validation_errors": errors,
            }
        )
    return items


def get_solid_contact_sheet(
    preset: str = "all",
    start_seed: int = 1,
    count: int = 12,
) -> dict[str, Any]:
    """Return a contact sheet of ``count`` varied seeded solid specimens with telemetry."""
    if preset != "all" and preset not in SOLID_PREVIEW_PRESETS:
        valid = ", ".join(("all", *SOLID_PREVIEW_PRESETS))
        raise ValueError(f"Unknown solid preset {preset!r}. Expected one of: {valid}.")
    if start_seed < 1:
        raise ValueError(f"start_seed must be >= 1, got {start_seed}.")
    if count < 1 or count > 24:
        raise ValueError(f"count must be in 1..24, got {count}.")

    diagrams: list[dict[str, Any]] = []
    fingerprints: set[str] = set()
    valid_count = 0

    for offset in range(count):
        cur_seed = start_seed + offset
        active_preset = (
            SOLID_PREVIEW_PRESETS[(cur_seed - 1) % len(SOLID_PREVIEW_PRESETS)]
            if preset == "all"
            else preset
        )
        title, concept_tag, spec = _build_seeded_preset(active_preset, cur_seed)
        errors = validate_solid_diagram_spec(spec)
        if not errors:
            valid_count += 1
        fingerprints.add(_solid_spec_fingerprint(spec))
        diagrams.append(
            {
                "id": f"{active_preset}_{cur_seed}",
                "title": title,
                "concept_tag": concept_tag,
                "seed": cur_seed,
                "topology": f"{spec['scene']}:{spec['solidType']}",
                "diagram_spec": spec,
                "alt_text": str(spec["altText"]),
                "validation_errors": errors,
            }
        )

    return {
        "preset": preset,
        "start_seed": start_seed,
        "count": count,
        "telemetry": {
            "total_count": len(diagrams),
            "valid_count": valid_count,
            "unique_fingerprints": len(fingerprints),
        },
        "diagrams": diagrams,
    }
