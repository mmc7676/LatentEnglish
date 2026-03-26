"""SCW manifest and memory-write models."""

from __future__ import annotations

from dataclasses import dataclass

from latent_english.ontology.models import MemoryTier


@dataclass(frozen=True)
class MemoryScope:
    """The memory tiers and artifact classes visible inside an SCW."""

    read_tiers: tuple[MemoryTier, ...]
    write_tiers: tuple[MemoryTier, ...]
    artifact_classes: tuple[str, ...]

    def to_dict(self) -> dict[str, object]:
        """Serialize to schema shape."""

        return {
            "read_tiers": [tier.schema_token for tier in self.read_tiers],
            "write_tiers": [tier.schema_token for tier in self.write_tiers],
            "artifact_classes": list(self.artifact_classes),
        }


@dataclass(frozen=True)
class TracePolicy:
    """Trace-capture configuration for an SCW."""

    capture_events: tuple[str, ...]
    redact_private_reasoning: bool

    def to_dict(self) -> dict[str, object]:
        """Serialize to schema shape."""

        return {
            "capture_events": list(self.capture_events),
            "redact_private_reasoning": self.redact_private_reasoning,
        }


@dataclass(frozen=True)
class SCWManifest:
    """The bounded execution contract for a Structured Context Window."""

    scw_id: str
    task_id: str
    active_core_roles: tuple[str, ...]
    specialization_packs: tuple[str, ...]
    mcp_bindings: tuple[str, ...]
    memory_scope: MemoryScope
    validation_scope: tuple[str, ...]
    artifact_scope: tuple[str, ...]
    trace_policy: TracePolicy
    promotion_queue: tuple[str, ...]

    def to_dict(self) -> dict[str, object]:
        """Serialize to schema shape."""

        return {
            "scw_id": self.scw_id,
            "task_id": self.task_id,
            "active_core_roles": list(self.active_core_roles),
            "specialization_packs": list(self.specialization_packs),
            "mcp_bindings": list(self.mcp_bindings),
            "memory_scope": self.memory_scope.to_dict(),
            "validation_scope": list(self.validation_scope),
            "artifact_scope": list(self.artifact_scope),
            "trace_policy": self.trace_policy.to_dict(),
            "promotion_queue": list(self.promotion_queue),
        }


@dataclass(frozen=True)
class MemoryWriteRecord:
    """A typed memory write emitted during SCW execution."""

    write_id: str
    owner_role: str
    tier: MemoryTier
    object_type: str
    summary: str
    links: tuple[str, ...]
    evidence: tuple[str, ...]
    confidence: float

    def to_dict(self) -> dict[str, object]:
        """Serialize to schema shape."""

        return {
            "write_id": self.write_id,
            "owner_role": self.owner_role,
            "tier": self.tier.schema_token,
            "object_type": self.object_type,
            "summary": self.summary,
            "links": list(self.links),
            "evidence": list(self.evidence),
            "confidence": self.confidence,
        }
