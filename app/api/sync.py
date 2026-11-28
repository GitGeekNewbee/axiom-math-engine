"""Offline IndexedDB submission queue synchronization endpoint (/v1/sync/events)."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.practice import (
    PracticeSubmitRequest,
    PracticeSubmitResponse,
    submit_practice_attempt,
)
from app.curriculum.graph import ImmutableCAPSGraph
from app.db.models import Profile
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


@router.post("/events", response_model=SyncEventsBatchResponse)
async def sync_offline_events(
    payload: SyncEventsBatchRequest,
    request: Request,
    db: AsyncSession = Depends(get_db_session),
) -> SyncEventsBatchResponse:
    """Replay queued IndexedDB submission attempts in chronological client_timestamp order."""
    graph: ImmutableCAPSGraph = request.app.state.caps_graph
    profile = await db.get(Profile, payload.learner_id)
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Learner profile {payload.learner_id} not found",
        )

    sorted_events = sorted(payload.events, key=lambda e: e.client_timestamp)
    acked_ids: list[uuid.UUID] = []
    duplicate_ids: list[uuid.UUID] = []
    results: list[PracticeSubmitResponse] = []

    for ev in sorted_events:
        if ev.learner_id != payload.learner_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="All events in sync batch must belong to the specified learner_id",
            )
        resp, was_dup = await submit_practice_attempt(ev, graph, db)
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
    )
