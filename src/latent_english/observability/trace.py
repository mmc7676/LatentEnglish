"""Deterministic clocks, hashing, and trace recording."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, is_dataclass
from datetime import UTC, datetime, timedelta

from latent_english.observability.events import TraceEvent


def stable_hash(payload: object) -> str:
    """Hash a payload using canonical JSON serialization."""

    normalized = payload
    if is_dataclass(payload) and not isinstance(payload, type):
        normalized = asdict(payload)
    serialized = json.dumps(normalized, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


class DeterministicClock:
    """A synthetic monotonic clock for reproducible traces."""

    def __init__(self, start: datetime | None = None) -> None:
        """Create the clock."""

        self._current = start or datetime(2026, 1, 1, tzinfo=UTC)

    def tick(self) -> str:
        """Advance the clock and return the new timestamp."""

        self._current += timedelta(seconds=1)
        return self._current.isoformat()


class TraceRecorder:
    """Collect deterministic trace events."""

    def __init__(self, scw_id: str, clock: DeterministicClock | None = None) -> None:
        """Create the recorder."""

        self._scw_id = scw_id
        self._clock = clock or DeterministicClock()
        self._events: list[TraceEvent] = []

    def record(
        self,
        event: str,
        agent_id: str,
        payload: dict[str, object] | None = None,
        *,
        tool_call: str = "",
        artifact_hash: str = "",
    ) -> TraceEvent:
        """Append a trace event."""

        trace_event = TraceEvent(
            event=event,
            timestamp=self._clock.tick(),
            agent_id=agent_id,
            scw_id=self._scw_id,
            tool_call=tool_call,
            artifact_hash=artifact_hash,
            payload=payload or {},
        )
        self._events.append(trace_event)
        return trace_event

    @property
    def events(self) -> tuple[TraceEvent, ...]:
        """Return the recorded events."""

        return tuple(self._events)
