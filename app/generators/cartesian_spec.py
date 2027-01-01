"""Strict Pydantic v2 schema and SA CAPS notation helpers for Cartesian plane diagrams.

Implements ``diagram_spec`` v1.0 with ``kind: "cartesian"`` alongside the existing
``kind: "euclidean"`` diagram format without altering Euclidean behaviour.

All numeric labels follow South African CAPS conventions:
- Decimal comma (``,``) everywhere — never Anglo decimal points (``.``).
- Semicolon coordinate separator ``(x ; y)`` — never ``(x, y)``.
- Space thousands separator for numbers >= 1 000.
- Exact ``Decimal`` + ``ROUND_HALF_UP`` rounding (zero raw Python ``round()``).
"""

from __future__ import annotations

import math
import re
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

CARTESIAN_SPEC_VERSION: Literal["1.0"] = "1.0"
CARTESIAN_SPEC_KIND: Literal["cartesian"] = "cartesian"

# Mobile-first default SVG canvas calibrated for 360 px viewports (zero horizontal overflow).
DEFAULT_CARTESIAN_VIEWBOX_WIDTH = 360
DEFAULT_CARTESIAN_VIEWBOX_HEIGHT = 320
DEFAULT_PLOT_AREA_X = 40.0
DEFAULT_PLOT_AREA_Y = 30.0
DEFAULT_PLOT_AREA_WIDTH = 282.0
DEFAULT_PLOT_AREA_HEIGHT = 254.0

MIN_TICKS_PER_AXIS = 2
MAX_TICKS_PER_AXIS = 20
MIN_TICK_SPACING_PX = 16.0

CartesianColorRole = Literal["primary", "secondary", "accent", "muted"]
CartesianLineStyle = Literal["solid", "dashed"]
CartesianMarkerStyle = Literal["filled", "hollow", "cross", "ring"]
CartesianTextAnchor = Literal["start", "middle", "end"]

# Notation regex guards for South African CAPS compliance.
_ANGLO_DECIMAL_RE = re.compile(r"(?:\d\.\d|(?<![A-Za-z0-9])\.\d)")
_PAREN_GROUP_RE = re.compile(r"\(([^()]*)\)")
_ANGLO_COORD_PAIR_RE = re.compile(
    r"^\s*[-+]?(?:\d+(?:,\d+)?|[a-zA-Z])\s*,\s*[-+]?(?:\d+(?:,\d+)?|[a-zA-Z])\s*$"
)
_COMMA_SPACE_COORD_RE = re.compile(r",\s+[-+]?(?:\d|[a-zA-Z])")


def _to_decimal(value: int | float | Decimal | str) -> Decimal:
    """Convert numeric input to a finite ``Decimal``."""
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


def round_half_up_float(value: int | float | Decimal | str, ndigits: int = 2) -> float:
    """Round using ``Decimal`` + ``ROUND_HALF_UP`` (never raw Python ``round()``), stripping ``-0.0``."""
    dec = _to_decimal(value)
    if ndigits <= 0:
        quantized = dec.quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    else:
        quantized = dec.quantize(Decimal(10) ** (-ndigits), rounding=ROUND_HALF_UP)
    result = float(quantized)
    return 0.0 if result == 0.0 else result


def format_sa_number(
    val: int | float | Decimal | str,
    *,
    max_decimals: int = 2,
    strip_trailing_zeros: bool = True,
) -> str:
    """Format a number in strict South African CAPS notation.

    - Uses ``Decimal`` + ``ROUND_HALF_UP`` (never raw Python ``round()``).
    - Formats integer values cleanly without trailing ``,0`` when ``strip_trailing_zeros=True``.
    - Uses decimal comma (``,``) for non-integers (e.g. ``-1,5``).
    - Uses space thousands separators for numbers with ``abs(val) >= 1 000`` (e.g. ``1 250,5``).
    - Never emits ``-0``.
    """
    dec = _to_decimal(val)
    if max_decimals <= 0:
        dec = dec.quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    else:
        dec = dec.quantize(Decimal(10) ** (-max_decimals), rounding=ROUND_HALF_UP)

    if dec == 0:
        return "0"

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
        int_part = f"{int(int_part):,}".replace(",", " ")

    if frac_part:
        return f"{sign}{int_part},{frac_part}"
    return f"{sign}{int_part}"


def format_sa_coord(
    x: int | float | Decimal | str,
    y: int | float | Decimal | str,
    *,
    prefix: str = "",
    max_decimals: int = 2,
) -> str:
    """Format a Cartesian coordinate strictly as South African CAPS ``(x ; y)``.

    Examples:
        ``format_sa_coord(-2, 3)`` -> ``"(-2 ; 3)"``
        ``format_sa_coord(Decimal("-1.5"), 0)`` -> ``"(-1,5 ; 0)"``
        ``format_sa_coord(2, 3, prefix="P")`` -> ``"P(2 ; 3)"``
    """
    x_sa = format_sa_number(x, max_decimals=max_decimals)
    y_sa = format_sa_number(y, max_decimals=max_decimals)
    clean_prefix = prefix.strip()
    return f"{clean_prefix}({x_sa} ; {y_sa})"


def check_sa_cartesian_label_notation(
    text: str,
    *,
    is_coordinate_label: bool = False,
) -> list[str]:
    """Return SA CAPS notation violations for a rendered Cartesian diagram label.

    Rejects:
    - Any Anglo decimal point (e.g. ``1.5``, ``-0.5``, ``y = 1.5x - 3``).
    - Any comma-separated coordinate pair (e.g. ``(2, 3)``, ``(-2,3)``, ``(x, y)``).
    """
    errors: list[str] = []
    if not text:
        return errors

    if _ANGLO_DECIMAL_RE.search(text):
        errors.append(
            f"Anglo decimal point detected in label {text!r}; use a South African decimal comma (',')."
        )

    for match in _PAREN_GROUP_RE.finditer(text):
        inner = match.group(1)
        if ";" in inner:
            parts = inner.split(";")
            if len(parts) != 2 or not parts[0].strip() or not parts[1].strip():
                errors.append(
                    f"Malformed semicolon coordinate pair in label {text!r}; expected '(x ; y)'."
                )
            else:
                for part in parts:
                    if _COMMA_SPACE_COORD_RE.search(part):
                        errors.append(
                            f"Comma-separated coordinate values detected inside {text!r}; "
                            "use semicolon '(x ; y)'."
                        )
        elif "," in inner:
            if (
                is_coordinate_label
                or _ANGLO_COORD_PAIR_RE.match(inner)
                or _COMMA_SPACE_COORD_RE.search(inner)
            ):
                errors.append(
                    f"Comma-separated coordinate pair detected in label {text!r}; "
                    "use South African semicolon notation '(x ; y)'."
                )

    return errors


def _assert_finite(value: float, field_name: str) -> float:
    if isinstance(value, bool) or not math.isfinite(float(value)):
        raise ValueError(f"{field_name} must be a finite number.")
    return float(value)


class CartesianPoint2D(BaseModel):
    """2D point used for mathematical coordinates or SVG viewport coordinates."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    x: float
    y: float

    @field_validator("x", "y")
    @classmethod
    def _validate_finite(cls, v: float, info: object) -> float:
        return _assert_finite(v, getattr(info, "field_name", "coord"))


class CartesianOffset(BaseModel):
    """Relative SVG pixel offset ``(dx, dy)`` from a projected anchor point."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    dx: float = 0.0
    dy: float = 0.0

    @field_validator("dx", "dy")
    @classmethod
    def _validate_finite(cls, v: float, info: object) -> float:
        return _assert_finite(v, getattr(info, "field_name", "offset"))


class CartesianViewBox(BaseModel):
    """Explicit responsive SVG viewBox calibrated for 360 px mobile viewports."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    width: int = Field(default=DEFAULT_CARTESIAN_VIEWBOX_WIDTH, ge=200, le=900)
    height: int = Field(default=DEFAULT_CARTESIAN_VIEWBOX_HEIGHT, ge=180, le=900)


class CartesianPlotArea(BaseModel):
    """Plotting rectangle inside ``viewBox`` where mathematical ``domain`` projects analytically."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    x: float = DEFAULT_PLOT_AREA_X
    y: float = DEFAULT_PLOT_AREA_Y
    width: float = DEFAULT_PLOT_AREA_WIDTH
    height: float = DEFAULT_PLOT_AREA_HEIGHT

    @field_validator("x", "y", "width", "height")
    @classmethod
    def _validate_finite(cls, v: float, info: object) -> float:
        return _assert_finite(v, getattr(info, "field_name", "plotArea"))

    @model_validator(mode="after")
    def _validate_positive_dimensions(self) -> CartesianPlotArea:
        if self.x < 0.0 or self.y < 0.0:
            raise ValueError("plotArea x and y must be non-negative.")
        if self.width <= 0.0 or self.height <= 0.0:
            raise ValueError("plotArea width and height must be positive.")
        return self


class CartesianDomain(BaseModel):
    """Mathematical bounds and grid/tick steps for the Cartesian plane."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    x_min: float = Field(alias="xMin")
    x_max: float = Field(alias="xMax")
    y_min: float = Field(alias="yMin")
    y_max: float = Field(alias="yMax")
    x_step: float = Field(default=1.0, alias="xStep")
    y_step: float = Field(default=1.0, alias="yStep")

    @field_validator("x_min", "x_max", "y_min", "y_max", "x_step", "y_step")
    @classmethod
    def _validate_finite(cls, v: float, info: object) -> float:
        return _assert_finite(v, getattr(info, "field_name", "domain"))

    @model_validator(mode="after")
    def _validate_domain_invariants(self) -> CartesianDomain:
        if self.x_min >= self.x_max:
            raise ValueError(
                f"domain.xMin ({self.x_min}) must be strictly less than xMax ({self.x_max})."
            )
        if self.y_min >= self.y_max:
            raise ValueError(
                f"domain.yMin ({self.y_min}) must be strictly less than yMax ({self.y_max})."
            )
        if self.x_step <= 0.0:
            raise ValueError(f"domain.xStep ({self.x_step}) must be strictly positive.")
        if self.y_step <= 0.0:
            raise ValueError(f"domain.yStep ({self.y_step}) must be strictly positive.")

        x_ticks = (self.x_max - self.x_min) / self.x_step
        y_ticks = (self.y_max - self.y_min) / self.y_step
        if x_ticks < MIN_TICKS_PER_AXIS or x_ticks > MAX_TICKS_PER_AXIS:
            raise ValueError(
                f"domain x tick count ({x_ticks:.2f}) outside mobile-readable range "
                f"[{MIN_TICKS_PER_AXIS}, {MAX_TICKS_PER_AXIS}]."
            )
        if y_ticks < MIN_TICKS_PER_AXIS or y_ticks > MAX_TICKS_PER_AXIS:
            raise ValueError(
                f"domain y tick count ({y_ticks:.2f}) outside mobile-readable range "
                f"[{MIN_TICKS_PER_AXIS}, {MAX_TICKS_PER_AXIS}]."
            )
        return self


class CartesianAxesSpec(BaseModel):
    """Cartesian axes, origin label, gridlines, and tick configuration."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    x_label: str = Field(default="x", alias="xLabel")
    y_label: str = Field(default="y", alias="yLabel")
    origin_label: str = Field(default="0", alias="originLabel")
    arrows: bool = True
    show_grid: bool = Field(default=True, alias="showGrid")
    show_minor_grid: bool = Field(default=False, alias="showMinorGrid")
    show_tick_labels: bool = Field(default=True, alias="showTickLabels")
    tick_label_halo: bool = Field(default=True, alias="tickLabelHalo")
    x_tick_step: float | None = Field(default=None, alias="xTickStep")
    y_tick_step: float | None = Field(default=None, alias="yTickStep")

    @field_validator("x_tick_step", "y_tick_step")
    @classmethod
    def _validate_optional_tick_step(cls, v: float | None, info: object) -> float | None:
        if v is None:
            return None
        val = _assert_finite(v, getattr(info, "field_name", "tickStep"))
        if val <= 0.0:
            raise ValueError(f"{getattr(info, 'field_name', 'tickStep')} must be strictly positive.")
        return val

    @field_validator("x_label", "y_label", "origin_label")
    @classmethod
    def _validate_axis_labels_sa(cls, v: str) -> str:
        violations = check_sa_cartesian_label_notation(v)
        if violations:
            raise ValueError("; ".join(violations))
        return v


class CartesianLineSpec(BaseModel):
    """Explicit linear graph, ray, or segment clipped cleanly to the plotting box."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    id: str = Field(..., min_length=1)
    slope: float | None = None
    y_intercept: float | None = Field(default=None, alias="yIntercept")
    vertical_x: float | None = Field(default=None, alias="verticalX")
    points: tuple[CartesianPoint2D, CartesianPoint2D]
    label: str | None = None
    label_position: CartesianPoint2D | None = Field(default=None, alias="labelPosition")
    label_halo: bool = Field(default=True, alias="labelHalo")
    leader_to: CartesianPoint2D | None = Field(default=None, alias="leaderTo")
    style: CartesianLineStyle = "solid"
    color_role: CartesianColorRole = Field(default="primary", alias="colorRole")
    arrows: bool = True
    highlight_id: str | None = Field(default=None, alias="highlightId")

    @field_validator("slope", "y_intercept", "vertical_x")
    @classmethod
    def _validate_optional_finite(cls, v: float | None, info: object) -> float | None:
        if v is None:
            return None
        return _assert_finite(v, getattr(info, "field_name", "line_param"))

    @field_validator("label")
    @classmethod
    def _validate_line_label_sa(cls, v: str | None) -> str | None:
        if v is None:
            return None
        violations = check_sa_cartesian_label_notation(v)
        if violations:
            raise ValueError("; ".join(violations))
        return v

    @model_validator(mode="after")
    def _validate_line_definition(self) -> CartesianLineSpec:
        if self.vertical_x is not None and (
            self.slope is not None or self.y_intercept is not None
        ):
            raise ValueError(
                f"Line '{self.id}' cannot specify both verticalX and slope/yIntercept."
            )
        p1, p2 = self.points
        if math.hypot(p2.x - p1.x, p2.y - p1.y) < 1e-6:
            raise ValueError(f"Line '{self.id}' must have two distinct clipped endpoints.")
        return self


class CartesianPointSpec(BaseModel):
    """Plotted coordinate marker with SA CAPS ``(x ; y)`` label and resolved SVG placement."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    id: str = Field(..., min_length=1)
    x: float
    y: float
    label: str | None = None
    show_coords: bool = Field(default=True, alias="showCoords")
    marker: CartesianMarkerStyle = "filled"
    color_role: CartesianColorRole = Field(default="primary", alias="colorRole")
    label_offset: CartesianOffset | None = Field(default=None, alias="labelOffset")
    label_x: float | None = Field(default=None, alias="labelX")
    label_y: float | None = Field(default=None, alias="labelY")
    text_anchor: CartesianTextAnchor | None = Field(default=None, alias="textAnchor")
    pin_label: bool = Field(default=False, alias="pinLabel")
    leader_to: CartesianPoint2D | None = Field(default=None, alias="leaderTo")
    label_halo: bool = Field(default=True, alias="labelHalo")
    highlight_id: str | None = Field(default=None, alias="highlightId")

    @field_validator("x", "y", "label_x", "label_y")
    @classmethod
    def _validate_finite_coords(cls, v: float | None, info: object) -> float | None:
        if v is None:
            return None
        return _assert_finite(v, getattr(info, "field_name", "point_coord"))

    @model_validator(mode="after")
    def _validate_point_label_sa(self) -> CartesianPointSpec:
        if self.label:
            violations = check_sa_cartesian_label_notation(
                self.label,
                is_coordinate_label=self.show_coords or "(" in self.label,
            )
            if violations:
                raise ValueError("; ".join(violations))
        return self


class CartesianGradientTriangleAnnotation(BaseModel):
    """Right-angle gradient triangle (dashed rise/run legs with Δy / Δx labels)."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    type: Literal["gradient_triangle"] = "gradient_triangle"
    id: str = Field(..., min_length=1)
    from_point: CartesianPoint2D = Field(alias="fromPoint")
    to_point: CartesianPoint2D = Field(alias="toPoint")
    corner: Literal["horizontal_first", "vertical_first"] = "horizontal_first"
    rise_label: str | None = Field(default=None, alias="riseLabel")
    run_label: str | None = Field(default=None, alias="runLabel")
    rise_label_position: CartesianPoint2D | None = Field(default=None, alias="riseLabelPosition")
    run_label_position: CartesianPoint2D | None = Field(default=None, alias="runLabelPosition")
    label_halo: bool = Field(default=True, alias="labelHalo")
    show_right_angle: bool = Field(default=True, alias="showRightAngle")
    color_role: CartesianColorRole = Field(default="accent", alias="colorRole")
    highlight_id: str | None = Field(default=None, alias="highlightId")

    @field_validator("rise_label", "run_label")
    @classmethod
    def _validate_labels_sa(cls, v: str | None) -> str | None:
        if v is None:
            return None
        violations = check_sa_cartesian_label_notation(v)
        if violations:
            raise ValueError("; ".join(violations))
        return v

    @model_validator(mode="after")
    def _validate_non_degenerate_triangle(self) -> CartesianGradientTriangleAnnotation:
        if abs(self.to_point.x - self.from_point.x) < 1e-6:
            raise ValueError(
                f"Gradient triangle '{self.id}' requires non-zero horizontal run (Δx != 0)."
            )
        if abs(self.to_point.y - self.from_point.y) < 1e-6:
            raise ValueError(
                f"Gradient triangle '{self.id}' requires non-zero vertical rise (Δy != 0)."
            )
        return self


class CartesianCalloutAnnotation(BaseModel):
    """Calm text callout anchored cleanly inside the Cartesian viewport."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    type: Literal["callout"] = "callout"
    id: str = Field(..., min_length=1)
    text: str = Field(..., min_length=1)
    position: CartesianPoint2D
    anchor_math: CartesianPoint2D | None = Field(default=None, alias="anchorMath")
    leader_to: CartesianPoint2D | None = Field(default=None, alias="leaderTo")
    label_halo: bool = Field(default=True, alias="labelHalo")
    color_role: CartesianColorRole = Field(default="muted", alias="colorRole")
    highlight_id: str | None = Field(default=None, alias="highlightId")

    @field_validator("text")
    @classmethod
    def _validate_text_sa(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Callout text must be non-empty.")
        violations = check_sa_cartesian_label_notation(v)
        if violations:
            raise ValueError("; ".join(violations))
        return v


CartesianAnnotationSpec = Annotated[
    CartesianGradientTriangleAnnotation | CartesianCalloutAnnotation,
    Field(discriminator="type"),
]


class CartesianPolygonSpec(BaseModel):
    """Closed 2D polygon on the Cartesian plane (e.g. pre-image or transformed image)."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    id: str = Field(..., min_length=1)
    vertices: list[CartesianPoint2D]
    style: CartesianLineStyle = "solid"
    color_role: CartesianColorRole = Field(default="primary", alias="colorRole")
    fill_opacity: float = Field(default=0.12, ge=0.0, le=0.5, alias="fillOpacity")
    stroke_width: float | None = Field(default=None, gt=0.0, le=6.0, alias="strokeWidth")
    label: str | None = None
    label_position: CartesianPoint2D | None = Field(default=None, alias="labelPosition")
    label_halo: bool = Field(default=True, alias="labelHalo")
    highlight_id: str | None = Field(default=None, alias="highlightId")

    @field_validator("vertices")
    @classmethod
    def _validate_min_vertices(cls, v: list[CartesianPoint2D]) -> list[CartesianPoint2D]:
        if len(v) < 3:
            raise ValueError("Polygon must have at least 3 vertices.")
        return v

    @field_validator("fill_opacity")
    @classmethod
    def _validate_fill_opacity_finite(cls, v: float) -> float:
        return _assert_finite(v, "fillOpacity")

    @field_validator("stroke_width")
    @classmethod
    def _validate_stroke_width_finite(cls, v: float | None) -> float | None:
        if v is None:
            return None
        return _assert_finite(v, "strokeWidth")

    @field_validator("label")
    @classmethod
    def _validate_polygon_label_sa(cls, v: str | None) -> str | None:
        if v is None:
            return None
        violations = check_sa_cartesian_label_notation(v)
        if violations:
            raise ValueError("; ".join(violations))
        return v


class CartesianVectorSpec(BaseModel):
    """Unidirectional vector or construction ray (e.g. translation arrow or enlargement ray)."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    id: str = Field(..., min_length=1)
    from_point: CartesianPoint2D = Field(alias="fromPoint")
    to_point: CartesianPoint2D = Field(alias="toPoint")
    style: CartesianLineStyle = "dashed"
    color_role: CartesianColorRole = Field(default="muted", alias="colorRole")
    arrow_end: bool = Field(default=True, alias="arrowEnd")
    stroke_width: float | None = Field(default=None, gt=0.0, le=6.0, alias="strokeWidth")
    label: str | None = None
    label_position: CartesianPoint2D | None = Field(default=None, alias="labelPosition")
    label_halo: bool = Field(default=True, alias="labelHalo")
    highlight_id: str | None = Field(default=None, alias="highlightId")

    @field_validator("stroke_width")
    @classmethod
    def _validate_stroke_width_finite(cls, v: float | None) -> float | None:
        if v is None:
            return None
        return _assert_finite(v, "strokeWidth")

    @field_validator("label")
    @classmethod
    def _validate_vector_label_sa(cls, v: str | None) -> str | None:
        if v is None:
            return None
        violations = check_sa_cartesian_label_notation(v)
        if violations:
            raise ValueError("; ".join(violations))
        return v

    @model_validator(mode="after")
    def _validate_distinct_endpoints(self) -> CartesianVectorSpec:
        if math.hypot(self.to_point.x - self.from_point.x, self.to_point.y - self.from_point.y) < 1e-6:
            raise ValueError(f"Vector '{self.id}' must have two distinct endpoints.")
        return self


class CartesianDiagramSpec(BaseModel):
    """Strict Pydantic schema for deterministic Grade 9+ Cartesian plane diagrams (v1.0)."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    version: Literal["1.0"] = CARTESIAN_SPEC_VERSION
    kind: Literal["cartesian"] = CARTESIAN_SPEC_KIND
    view_box: CartesianViewBox = Field(default_factory=CartesianViewBox, alias="viewBox")
    plot_area: CartesianPlotArea = Field(default_factory=CartesianPlotArea, alias="plotArea")
    domain: CartesianDomain
    axes: CartesianAxesSpec = Field(default_factory=CartesianAxesSpec)
    lines: list[CartesianLineSpec] = Field(default_factory=list)
    points: list[CartesianPointSpec] = Field(default_factory=list)
    polygons: list[CartesianPolygonSpec] = Field(default_factory=list)
    vectors: list[CartesianVectorSpec] = Field(default_factory=list)
    annotations: list[CartesianAnnotationSpec] = Field(default_factory=list)
    alt_text: str = Field(..., min_length=1, alias="altText")
    caption: str | None = None

    @field_validator("alt_text")
    @classmethod
    def _validate_alt_text(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("altText must be a non-empty accessible description.")
        return v

    @model_validator(mode="after")
    def _validate_cross_field_bounds(self) -> CartesianDiagramSpec:
        vb_w = float(self.view_box.width)
        vb_h = float(self.view_box.height)
        pa = self.plot_area
        if pa.x + pa.width > vb_w or pa.y + pa.height > vb_h:
            raise ValueError(
                f"plotArea ({pa.x}+{pa.width}, {pa.y}+{pa.height}) extends outside "
                f"viewBox ({vb_w}x{vb_h})."
            )

        # Ensure tick density stays mobile-readable in pixel space.
        x_tick_step = (
            self.axes.x_tick_step if self.axes.x_tick_step is not None else self.domain.x_step
        )
        y_tick_step = (
            self.axes.y_tick_step if self.axes.y_tick_step is not None else self.domain.y_step
        )
        px_per_x_tick = (x_tick_step / (self.domain.x_max - self.domain.x_min)) * pa.width
        px_per_y_tick = (y_tick_step / (self.domain.y_max - self.domain.y_min)) * pa.height
        if px_per_x_tick < MIN_TICK_SPACING_PX:
            raise ValueError(
                f"X tick spacing ({px_per_x_tick:.1f} px) is denser than mobile minimum "
                f"({MIN_TICK_SPACING_PX:.0f} px)."
            )
        if px_per_y_tick < MIN_TICK_SPACING_PX:
            raise ValueError(
                f"Y tick spacing ({px_per_y_tick:.1f} px) is denser than mobile minimum "
                f"({MIN_TICK_SPACING_PX:.0f} px)."
            )

        # Ensure unique IDs within lines, points, and annotations.
        seen_line_ids: set[str] = set()
        for line in self.lines:
            if line.id in seen_line_ids:
                raise ValueError(f"Duplicate line id {line.id!r}.")
            seen_line_ids.add(line.id)

        seen_point_ids: set[str] = set()
        for pt in self.points:
            if pt.id in seen_point_ids:
                raise ValueError(f"Duplicate point id {pt.id!r}.")
            seen_point_ids.add(pt.id)

        seen_polygon_ids: set[str] = set()
        for poly in self.polygons:
            if poly.id in seen_polygon_ids:
                raise ValueError(f"Duplicate polygon id {poly.id!r}.")
            seen_polygon_ids.add(poly.id)

        seen_vector_ids: set[str] = set()
        for vec in self.vectors:
            if vec.id in seen_vector_ids:
                raise ValueError(f"Duplicate vector id {vec.id!r}.")
            seen_vector_ids.add(vec.id)

        seen_ann_ids: set[str] = set()
        for ann in self.annotations:
            if ann.id in seen_ann_ids:
                raise ValueError(f"Duplicate annotation id {ann.id!r}.")
            seen_ann_ids.add(ann.id)

        return self

    def to_spec_dict(self) -> dict[str, object]:
        """Serialise cleanly to a camelCase JSON-ready dictionary matching ``diagram_spec`` v1.0."""
        return self.model_dump(mode="json", by_alias=True, exclude_none=True)
