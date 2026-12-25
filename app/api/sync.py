"""Offline IndexedDB submission queue synchronization endpoint (/v1/sync/events)."""

import uuid
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.practice import (
    PracticeSubmitRequest,
    PracticeSubmitResponse,
    submit_practice_attempt,
)
from app.core.auth import (
    AuthenticatedUser,
    enforce_learner_access,
    get_optional_current_user,
)
from app.curriculum.graph import ImmutableCAPSGraph
from app.db.models import Profile, utc_now
from app.db.session import get_db_session

router = APIRouter(prefix="/v1/sync", tags=["sync"])


class SyncEventsBatchRequest(BaseModel):
    learner_id: uuid.UUID
    events: list[PracticeSubmitRequest]


class SyncEventsBatchResponse(BaseModel):
    acked_event_ids: list[uuid.UUID]
    skipped_duplicate_ids: list[uuid.UUID]
    results: list[PracticeSubmitResponse]
    total_xp: int
    server_received_at: datetime


def _event_sort_key(event: PracticeSubmitRequest) -> datetime:
    ts = event.client_timestamp
    if ts.tzinfo is None:
        return ts.replace(tzinfo=UTC)
    return ts.astimezone(UTC)


@router.post("/events", response_model=SyncEventsBatchResponse)
async def sync_offline_events(
    payload: SyncEventsBatchRequest,
    request: Request,
    current_user: AuthenticatedUser | None = Depends(get_optional_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> SyncEventsBatchResponse:
    """Replay queued IndexedDB submission attempts using server-authoritative timestamps."""
    enforce_learner_access(payload.learner_id, current_user)
    for ev in payload.events:
        enforce_learner_access(ev.learner_id, current_user)

    graph: ImmutableCAPSGraph = request.app.state.caps_graph
    profile = await db.get(Profile, payload.learner_id)
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Learner profile {payload.learner_id} not found",
        )

    server_received_at = utc_now()
    sorted_events = sorted(payload.events, key=_event_sort_key)
    acked_ids: list[uuid.UUID] = []
    duplicate_ids: list[uuid.UUID] = []
    results: list[PracticeSubmitResponse] = []

    for ev in sorted_events:
        enforce_learner_access(ev.learner_id, current_user)
        if ev.learner_id != payload.learner_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="All events in sync batch must belong to the specified learner_id",
            )
        resp, was_dup = await submit_practice_attempt(
            ev,
            graph,
            db,
            server_received_at=utc_now(),
            current_user=current_user,
        )
        results.append(resp)
        if was_dup:
            duplicate_ids.append(ev.event_id)
        else:
            acked_ids.append(ev.event_id)

    await db.refresh(profile)
    return SyncEventsBatchResponse(
        acked_event_ids=acked_ids,
        skipped_duplicate_ids=duplicate_ids,
        results=results,
        total_xp=profile.total_xp,
        server_received_at=server_received_at,
    )
