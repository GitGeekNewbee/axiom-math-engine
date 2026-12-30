"""Strict Pydantic v2 schema for deterministic 3D Solids & 2D Nets SVG diagrams.

Implements ``diagram_spec`` v1.0 with ``kind: "solid"`` alongside the existing
``kind: "euclidean"`` and ``kind: "cartesian"`` diagram formats without altering
existing behaviour.

All numeric dimension labels follow South African CAPS conventions:
- Decimal comma (``,``) everywhere — never Anglo decimal points (``.``).
- Space thousands separator for numbers >= 1 000.
- Exact ``Decimal`` + ``ROUND_HALF_UP`` rounding (never raw Python ``round()``).
"""

from __future__ import annotations

import math
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

SOLID_SPEC_VERSION: Literal["1.0"] = "1.0"
SOLID_SPEC_KIND: Literal["solid"] = "solid"

DEFAULT_SOLID_3D_VIEWBOX_WIDTH = 400
DEFAULT_SOLID_3D_VIEWBOX_HEIGHT = 260
DEFAULT_NET_2D_VIEWBOX_WIDTH = 420
DEFAULT_NET_2D_VIEWBOX_HEIGHT = 260
DEFAULT_COMPARISON_VIEWBOX_WIDTH = 440
DEFAULT_COMPARISON_VIEWBOX_HEIGHT = 260

SolidFillRole = Literal[
    "front",
    "top",
    "side",
    "base",
    "accent",
    "open",
    "net",
    "none",
]
SolidStrokeStyle = Literal["solid", "dashed", "front_solid_back_dashed"]
SolidEdgeStyle = Literal["solid", "dashed", "fold", "dimension", "aux"]
SolidStrokeRole = Literal["primary", "muted", "accent"]
SolidEdgeArrows = Literal["none", "both", "end"]
SolidMarkerKind = Literal["dot", "right_angle"]
SolidLabelRole = Literal["dimension", "vertex", "part", "caption", "title"]
SolidScene = Literal["solid_3d", "net_2d", "comparison"]
SolidType = Literal[
    "cylinder",
    "sphere",
    "cube",
    "rectangular_prism",
    "triangular_prism",
    "square_pyramid",
    "triangular_pyramid",
]


def _assert_finite(value: float, field_name: str) -> float:
    if isinstance(value, bool) or not math.isfinite(float(value)):
        raise ValueError(f"{field_name} must be a finite number.")
    return float(value)


class SolidViewBox(BaseModel):
    """Explicit responsive SVG viewBox calibrated for mobile and desktop viewports."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    width: int = Field(default=DEFAULT_SOLID_3D_VIEWBOX_WIDTH, ge=240, le=640)
    height: int = Field(default=DEFAULT_SOLID_3D_VIEWBOX_HEIGHT, ge=180, le=480)


class SolidPoint2D(BaseModel):
    """2D point in SVG viewport coordinates."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    x: float
    y: float

    @field_validator("x", "y")
    @classmethod
    def _validate_finite(cls, v: float, info: object) -> float:
        return _assert_finite(v, getattr(info, "field_name", "coord"))


class SolidFaceSpec(BaseModel):
    """Filled planar face polygon of a 3D solid or 2D net."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    id: str | None = None
    points: list[SolidPoint2D] = Field(..., min_length=3)
    fill_role: SolidFillRole = Field(default="front", alias="fillRole")
    opacity: float | None = None

    @field_validator("opacity")
    @classmethod
    def _validate_opacity(cls, v: float | None) -> float | None:
        if v is None:
            return None
        val = _assert_finite(v, "opacity")
        if not (0.0 <= val <= 1.0):
            raise ValueError(f"opacity must be in [0.0, 1.0], got {val}.")
        return val


class SolidEllipseSpec(BaseModel):
    """Projected circular base, open rim, sphere silhouette, or equatorial ring."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    id: str | None = None
    cx: float
    cy: float
    rx: float = Field(..., gt=0.0)
    ry: float = Field(..., gt=0.0)
    fill_role: SolidFillRole = Field(default="none", alias="fillRole")
    stroke_style: SolidStrokeStyle = Field(default="solid", alias="strokeStyle")
    stroke_role: SolidStrokeRole = Field(default="primary", alias="strokeRole")

    @field_validator("cx", "cy", "rx", "ry")
    @classmethod
    def _validate_finite(cls, v: float, info: object) -> float:
        return _assert_finite(v, getattr(info, "field_name", "ellipse"))


class SolidEdgeSpec(BaseModel):
    """Visible, hidden, fold, auxiliary, or dimension callout line segment."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    id: str | None = None
    x1: float
    y1: float
    x2: float
    y2: float
    style: SolidEdgeStyle = "solid"
    stroke_role: SolidStrokeRole = Field(default="primary", alias="strokeRole")
    arrows: SolidEdgeArrows = "none"
    tick_marks: int = Field(default=0, ge=0, le=3, alias="tickMarks")

    @field_validator("x1", "y1", "x2", "y2")
    @classmethod
    def _validate_finite(cls, v: float, info: object) -> float:
        return _assert_finite(v, getattr(info, "field_name", "edge"))


class SolidMarkerSpec(BaseModel):
    """Centre dot or perpendicular right-angle corner marker."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    id: str | None = None
    kind: SolidMarkerKind
    x: float
    y: float
    dx1: float | None = None
    dy1: float | None = None
    dx2: float | None = None
    dy2: float | None = None
    size: float = Field(default=9.0, gt=0.0)

    @field_validator("x", "y", "dx1", "dy1", "dx2", "dy2", "size")
    @classmethod
    def _validate_finite(cls, v: float | None, info: object) -> float | None:
        if v is None:
            return None
        return _assert_finite(v, getattr(info, "field_name", "marker"))

    @model_validator(mode="after")
    def _validate_right_angle_vectors(self) -> SolidMarkerSpec:
        if self.kind == "right_angle":
            if None in (self.dx1, self.dy1, self.dx2, self.dy2):
                raise ValueError(
                    "right_angle marker requires dx1, dy1, dx2, and dy2 direction components."
                )
            if math.hypot(self.dx1 or 0.0, self.dy1 or 0.0) < 1e-6 or math.hypot(
                self.dx2 or 0.0, self.dy2 or 0.0
            ) < 1e-6:
                raise ValueError("right_angle marker direction vectors must be non-zero.")
        return self


class SolidLabelSpec(BaseModel):
    """Centred text label with optional white halo pill, sub-text, and leader line."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    id: str | None = None
    x: float
    y: float
    text: str = Field(..., min_length=1)
    sub_text: str | None = Field(default=None, alias="subText")
    role: SolidLabelRole = "dimension"
    label_halo: bool = Field(default=True, alias="labelHalo")
    leader_to: SolidPoint2D | None = Field(default=None, alias="leaderTo")
    font_size: float | None = Field(default=None, gt=0.0, alias="fontSize")

    @field_validator("x", "y", "font_size")
    @classmethod
    def _validate_finite(cls, v: float | None, info: object) -> float | None:
        if v is None:
            return None
        return _assert_finite(v, getattr(info, "field_name", "label"))

    @field_validator("text")
    @classmethod
    def _validate_non_empty_text(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Label text must be non-empty.")
        return v


class SolidDiagramSpec(BaseModel):
    """Strict Pydantic schema for deterministic Grade 9+ 3D Solids & 2D Nets diagrams (v1.0)."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    version: Literal["1.0"] = SOLID_SPEC_VERSION
    kind: Literal["solid"] = SOLID_SPEC_KIND
    view_box: SolidViewBox = Field(default_factory=SolidViewBox, alias="viewBox")
    scene: SolidScene
    solid_type: SolidType = Field(..., alias="solidType")
    not_to_scale: bool = Field(default=True, alias="notToScale")
    faces: list[SolidFaceSpec] = Field(default_factory=list)
    ellipses: list[SolidEllipseSpec] = Field(default_factory=list)
    edges: list[SolidEdgeSpec] = Field(default_factory=list)
    markers: list[SolidMarkerSpec] = Field(default_factory=list)
    labels: list[SolidLabelSpec] = Field(default_factory=list)
    alt_text: str = Field(..., min_length=1, alias="altText")
    caption: str | None = None

    @field_validator("alt_text")
    @classmethod
    def _validate_alt_text(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("altText must be a non-empty accessible description.")
        return v

    @model_validator(mode="after")
    def _validate_non_empty_and_unique_ids(self) -> SolidDiagramSpec:
        if not (self.faces or self.ellipses or self.edges or self.markers or self.labels):
            raise ValueError(
                "SolidDiagramSpec must contain at least one geometric primitive or label."
            )

        seen_ids: set[str] = set()
        for group_name, collection in (
            ("faces", self.faces),
            ("ellipses", self.ellipses),
            ("edges", self.edges),
            ("markers", self.markers),
            ("labels", self.labels),
        ):
            for item in collection:
                item_id = getattr(item, "id", None)
                if item_id is not None:
                    clean_id = item_id.strip()
                    if not clean_id:
                        raise ValueError(f"Empty id in {group_name}.")
                    if clean_id in seen_ids:
                        raise ValueError(f"Duplicate element id {clean_id!r} in SolidDiagramSpec.")
                    seen_ids.add(clean_id)
        return self

    def to_spec_dict(self) -> dict[str, object]:
        """Serialise cleanly to a camelCase JSON-ready dictionary matching ``diagram_spec`` v1.0."""
        return self.model_dump(mode="json", by_alias=True, exclude_none=True)
