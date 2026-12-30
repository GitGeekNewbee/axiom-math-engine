"""Read-only developer preview routes (e.g. Euclidean geometry diagram preview & contact sheet)."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, status
from generators.grade9._cartesian_preview import build_cartesian_preview_topologies
from generators.grade9._geometry_preview import (
    PREVIEW_CONCEPT_IDS,
    UnknownConceptError,
    get_geometry_contact_sheet,
    get_geometry_preview_bundle,
)
from generators.grade9._solids import (
    SOLID_PREVIEW_PRESETS,
    get_solid_contact_sheet,
    get_solid_preview_bundle,
)
from pydantic import BaseModel

from app.config import get_settings


def require_dev_routes_enabled() -> None:
    """Return 404 Not Found whenever developer preview routes are disabled."""
    if not get_settings().effective_enable_dev_routes:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Not Found",
        )


router = APIRouter(
    prefix="/v1/dev",
    tags=["dev"],
    dependencies=[Depends(require_dev_routes_enabled)],
)


class GeometryPreviewItem(BaseModel):
    """Single seeded canonical Grade 9 Geometry diagram preview item."""

    id: str
    title: str
    concept_tag: str
    seed: int
    topology: str = ""
    diagram_spec: dict[str, Any]
    validation_errors: list[str]


class GeometryPreviewResponse(BaseModel):
    """Response payload for GET /v1/dev/geometry-preview."""

    seed: int
    diagrams: list[GeometryPreviewItem]


class GeometryContactSheetTelemetry(BaseModel):
    """Diversity and validation telemetry across a batched contact sheet."""

    valid_count: int
    total_count: int
    unique_topologies: list[str]
    unique_topology_count: int
    unique_full_fingerprints: int
    label_agnostic_unique_shapes: int
    orientation_buckets: int


class GeometryContactSheetResponse(BaseModel):
    """Response payload for GET /v1/dev/geometry-preview/sheet."""

    concept_id: str
    title: str
    start_seed: int
    count: int
    telemetry: GeometryContactSheetTelemetry
    diagrams: list[GeometryPreviewItem]


@router.get("/geometry-preview", response_model=GeometryPreviewResponse)
async def get_geometry_preview(
    seed: int = Query(1, ge=0, le=1_000_000),
) -> GeometryPreviewResponse:
    """Return 6 deterministic, seeded Grade 9 Geometry diagram_spec v1 previews (read-only)."""
    items = [GeometryPreviewItem(**item) for item in get_geometry_preview_bundle(seed)]
    return GeometryPreviewResponse(seed=seed, diagrams=items)


@router.get("/geometry-preview/sheet", response_model=GeometryContactSheetResponse)
async def get_geometry_preview_sheet(
    concept_id: str = Query(..., description="Geometry preview concept identifier."),
    start_seed: int = Query(1, ge=1, le=1_000_000),
    count: int = Query(12, ge=1, le=24),
) -> GeometryContactSheetResponse:
    """Return a batched contact sheet of consecutive seeded diagrams with diversity telemetry."""
    if concept_id not in PREVIEW_CONCEPT_IDS:
        valid_ids = ", ".join(PREVIEW_CONCEPT_IDS)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Unknown geometry concept_id {concept_id!r}. Expected one of: {valid_ids}.",
        )
    try:
        sheet = get_geometry_contact_sheet(
            concept_id=concept_id,
            start_seed=start_seed,
            count=count,
        )
    except UnknownConceptError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except (ValueError, RuntimeError) as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        ) from exc

    return GeometryContactSheetResponse(
        concept_id=sheet["concept_id"],
        title=sheet["title"],
        start_seed=sheet["start_seed"],
        count=sheet["count"],
        telemetry=GeometryContactSheetTelemetry(**sheet["telemetry"]),
        diagrams=[GeometryPreviewItem(**item) for item in sheet["diagrams"]],
    )


class CartesianPreviewResponse(BaseModel):
    """Response payload for GET /v1/dev/cartesian-preview."""

    seed: int
    diagrams: list[GeometryPreviewItem]


@router.get("/cartesian-preview", response_model=CartesianPreviewResponse)
async def get_cartesian_preview(
    seed: int = Query(1, ge=0, le=1_000_000),
) -> CartesianPreviewResponse:
    """Return 6 deterministic, seeded Grade 9 Linear Graphs Cartesian diagram_spec v1.0 previews."""
    items = [GeometryPreviewItem(**item) for item in build_cartesian_preview_topologies(seed)]
    return CartesianPreviewResponse(seed=seed, diagrams=items)


class SolidPreviewItem(BaseModel):
    """Single seeded Grade 9 3D Solid / 2D Net / Scaling Comparison diagram preview item."""

    id: str
    title: str
    concept_tag: str
    seed: int
    topology: str = ""
    diagram_spec: dict[str, Any]
    alt_text: str
    validation_errors: list[str]


class SolidPreviewResponse(BaseModel):
    """Response payload for GET /v1/dev/solid-preview."""

    seed: int
    diagrams: list[SolidPreviewItem]


class SolidContactSheetTelemetry(BaseModel):
    """Validation and diversity telemetry for a batched solid contact sheet."""

    total_count: int
    valid_count: int
    unique_fingerprints: int


class SolidContactSheetResponse(BaseModel):
    """Response payload for GET /v1/dev/solid-preview/sheet."""

    preset: str
    start_seed: int
    count: int
    telemetry: SolidContactSheetTelemetry
    diagrams: list[SolidPreviewItem]


@router.get("/solid-preview", response_model=SolidPreviewResponse)
async def get_solid_preview(
    seed: int = Query(1, ge=0, le=1_000_000),
) -> SolidPreviewResponse:
    """Return all deterministic Wave 8 Phase 0 3D solid, 2D net, and scaling comparison previews."""
    items = [SolidPreviewItem(**item) for item in get_solid_preview_bundle(seed)]
    return SolidPreviewResponse(seed=seed, diagrams=items)


@router.get("/solid-preview/sheet", response_model=SolidContactSheetResponse)
async def get_solid_preview_sheet(
    preset: str = Query("all", description="Solid preview preset identifier or 'all'."),
    start_seed: int = Query(1, ge=1, le=1_000_000),
    count: int = Query(12, ge=1, le=24),
) -> SolidContactSheetResponse:
    """Return a batched contact sheet of varied seeded 3D solid/net specimens with telemetry."""
    if preset != "all" and preset not in SOLID_PREVIEW_PRESETS:
        valid_ids = ", ".join(("all", *SOLID_PREVIEW_PRESETS))
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Unknown solid preset {preset!r}. Expected one of: {valid_ids}.",
        )
    try:
        sheet = get_solid_contact_sheet(
            preset=preset,
            start_seed=start_seed,
            count=count,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    return SolidContactSheetResponse(
        preset=sheet["preset"],
        start_seed=sheet["start_seed"],
        count=sheet["count"],
        telemetry=SolidContactSheetTelemetry(**sheet["telemetry"]),
        diagrams=[SolidPreviewItem(**item) for item in sheet["diagrams"]],
    )
