"""FSRS v5 memory scheduler + 24-hour-gated FIRe implicit credit propagation engine."""

import math
from datetime import UTC, datetime, timedelta

from app.config import get_settings
from app.curriculum.graph import ImmutableCAPSGraph
from app.db.models import LearnerNodeState

_INITIAL_STABILITY_BY_RATING: dict[int, float] = {
    1: 0.4,   # Again
    2: 1.2,   # Hard
    3: 3.2,   # Good
    4: 8.0,   # Easy
}


def _ensure_utc(dt: datetime) -> datetime:
    """Normalize naive datetimes (e.g. from SQLite) to UTC-aware datetimes."""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=UTC)
    return dt


def compute_retrievability(stability: float, elapsed_days: float) -> float:
    """Compute FSRS power forgetting curve retrievability R(t) = (1 + 19/81 * dt / S)^(-0.5)."""
    if stability <= 0.0:
        return 0.0
    if elapsed_days <= 0.0:
        return 1.0
    return float((1.0 + (19.0 / 81.0) * (elapsed_days / stability)) ** -0.5)


def compute_fsrs_next_state(
    stability: float,
    difficulty: float,
    rating: int,
    elapsed_days: float,
) -> tuple[float, float]:
    """Compute closed-form FSRS v5 (next_stability, next_difficulty) for rating in {1, 2, 3, 4}."""
    if rating not in _INITIAL_STABILITY_BY_RATING:
        raise ValueError(f"Invalid FSRS rating {rating}; expected 1..4")

    # Update difficulty D in [1.0, 10.0] with mean reversion toward D_0 = 5.0
    raw_d = max(1.0, min(10.0, difficulty - 0.8 * (rating - 3)))
    next_difficulty = max(1.0, min(10.0, 0.9 * raw_d + 0.1 * 5.0))

    if stability <= 0.0:
        return _INITIAL_STABILITY_BY_RATING[rating], next_difficulty

    if rating == 1:
        # Lapse stability S'_f
        next_stability = max(0.4, 0.35 * (stability**0.7) * (next_difficulty**-0.3))
        return float(next_stability), float(next_difficulty)

    retrievability = compute_retrievability(stability, max(0.0, elapsed_days))
    hard_factor = 0.45 if rating == 2 else (1.3 if rating == 4 else 1.0)
    growth = (
        hard_factor
        * math.exp(1.6)
        * (11.0 - next_difficulty)
        * (stability**-0.2)
        * (math.exp(0.8 * (1.0 - retrievability)) - 1.0)
    )
    # Guarantee positive stability growth even when elapsed_days is small
    growth = max(growth, 0.05 * hard_factor)
    next_stability = stability * (1.0 + growth)
    return float(next_stability), float(next_difficulty)


def apply_explicit_fsrs_review(
    state: LearnerNodeState,
    rating: int,
    review_time: datetime,
) -> LearnerNodeState:
    """Apply an explicit FSRS review update to a LearnerNodeState."""
    review_time_utc = _ensure_utc(review_time)
    elapsed_days = 0.0
    if state.last_reviewed_at is not None:
        last_rev_utc = _ensure_utc(state.last_reviewed_at)
        elapsed_days = max(
            0.0, (review_time_utc - last_rev_utc).total_seconds() / 86400.0
        )

    next_s, next_d = compute_fsrs_next_state(
        stability=state.fsrs_stability,
        difficulty=state.fsrs_difficulty,
        rating=rating,
        elapsed_days=elapsed_days,
    )
    state.fsrs_stability = next_s
    state.fsrs_difficulty = next_d
    state.last_reviewed_at = review_time_utc
    state.next_due_at = review_time_utc + timedelta(days=next_s)
    return state


def propagate_fire_implicit_credit(
    graph: ImmutableCAPSGraph,
    target_node_id: str,
    ancestor_states: dict[str, LearnerNodeState],
    review_time: datetime,
) -> list[LearnerNodeState]:
    """Propagate weighted fractional implicit repetition credit (gamma^d * prod(w)) with a 24h gate."""
    review_time_utc = _ensure_utc(review_time)
    settings = get_settings()
    gamma = settings.fire_decay_gamma
    max_hops = settings.fire_max_hops
    alpha = settings.fire_damping_alpha
    min_elapsed = timedelta(hours=settings.fire_min_elapsed_hours)

    ancestor_credits = graph.get_fire_ancestor_credits(
        target_node_id, gamma=gamma, max_hops=max_hops
    )
    updated_ancestors: list[LearnerNodeState] = []

    for anc_id, credit in ancestor_credits.items():
        if credit <= 0.0:
            continue
        anc_state = ancestor_states.get(anc_id)
        if anc_state is None:
            continue

        anc_state.implicit_credit_buffer = (anc_state.implicit_credit_buffer or 0.0) + float(credit)

        if anc_state.last_reviewed_at is not None:
            anc_last_utc = _ensure_utc(anc_state.last_reviewed_at)
            if (
                anc_state.implicit_credit_buffer >= 1.0
                and (review_time_utc - anc_last_utc) >= min_elapsed
                and anc_state.fsrs_stability > 0.0
            ):
                elapsed_days = (review_time_utc - anc_last_utc).total_seconds() / 86400.0
                anc_state.implicit_credit_buffer -= 1.0
                s_good, _ = compute_fsrs_next_state(
                    stability=anc_state.fsrs_stability,
                    difficulty=anc_state.fsrs_difficulty,
                    rating=3,
                    elapsed_days=elapsed_days,
                )
                damped_s = anc_state.fsrs_stability * (
                    1.0 + alpha * ((s_good / anc_state.fsrs_stability) - 1.0)
                )
                anc_state.fsrs_stability = float(damped_s)
                anc_state.last_reviewed_at = review_time_utc
                anc_state.next_due_at = review_time_utc + timedelta(days=damped_s)

        updated_ancestors.append(anc_state)

    return updated_ancestors