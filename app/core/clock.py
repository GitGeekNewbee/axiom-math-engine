"""UTC clock helper with an opt-in, test-only simulated clock gated behind AXIOM_SIM_CLOCK=1."""

from __future__ import annotations

import os
from datetime import UTC, datetime

_SIM_CLOCK_ENV_FLAG = "AXIOM_SIM_CLOCK"
_SIM_NOW_ENV_VAR = "AXIOM_SIM_NOW"
_sim_override: datetime | None = None


def is_sim_clock_enabled() -> bool:
    """Return True only when the explicit test-only AXIOM_SIM_CLOCK=1 flag is set."""
    return os.environ.get(_SIM_CLOCK_ENV_FLAG) == "1"


def set_sim_now(dt: datetime | None) -> None:
    """Set or clear the in-process simulated UTC timestamp (effective only when AXIOM_SIM_CLOCK=1)."""
    global _sim_override
    if dt is None:
        _sim_override = None
        return
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=UTC)
    _sim_override = dt.astimezone(UTC)


def get_utc_now() -> datetime:
    """Return timezone-aware UTC now, honouring the simulated clock iff AXIOM_SIM_CLOCK=1."""
    if is_sim_clock_enabled():
        if _sim_override is not None:
            return _sim_override
        raw_env = os.environ.get(_SIM_NOW_ENV_VAR, "").strip()
        if raw_env:
            parsed = datetime.fromisoformat(raw_env.replace("Z", "+00:00"))
            if parsed.tzinfo is None:
                parsed = parsed.replace(tzinfo=UTC)
            return parsed.astimezone(UTC)
    return datetime.now(UTC)
