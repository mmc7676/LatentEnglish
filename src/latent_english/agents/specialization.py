"""Specialization-pack catalog and models."""

from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from importlib import resources
from typing import Any

from latent_english.ontology.models import MemoryTier


@dataclass(frozen=True)
class MemoryPolicy:
    """A specialization-pack memory policy."""

    read_tiers: tuple[MemoryTier, ...]
    write_tiers: tuple[MemoryTier, ...]
    artifact_policy: str

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> MemoryPolicy:
        """Build a memory policy from JSON."""

        return cls(
            read_tiers=tuple(MemoryTier.parse(str(item)) for item in payload["read_tiers"]),
            write_tiers=tuple(MemoryTier.parse(str(item)) for item in payload["write_tiers"]),
            artifact_policy=str(payload["artifact_policy"]),
        )


@dataclass(frozen=True)
class OutputContract:
    """The output contract attached to a specialization pack."""

    primary_outputs: tuple[str, ...]
    secondary_outputs: tuple[str, ...]

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> OutputContract:
        """Build an output contract from JSON."""

        return cls(
            primary_outputs=tuple(str(item) for item in payload["primary_outputs"]),
            secondary_outputs=tuple(str(item) for item in payload.get("secondary_outputs", [])),
        )


@dataclass(frozen=True)
class SpecializationPack:
    """A reversible overlay that extends an active core role."""

    specialization_id: str
    title: str
    domains: tuple[str, ...]
    extends_core_roles: tuple[str, ...]
    adds_capabilities: tuple[str, ...]
    approved_tools: tuple[str, ...]
    knowledge_sources: tuple[str, ...]
    required_validators: tuple[str, ...]
    memory_policy: MemoryPolicy
    output_contract: OutputContract
    constraints: tuple[str, ...]
    source_agents: tuple[str, ...]
    incompatible_with: tuple[str, ...]
    requires_packs: tuple[str, ...]

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> SpecializationPack:
        """Build a specialization pack from JSON."""

        return cls(
            specialization_id=str(payload["specialization_id"]),
            title=str(payload["title"]),
            domains=tuple(str(item) for item in payload["domains"]),
            extends_core_roles=tuple(str(item) for item in payload["extends_core_roles"]),
            adds_capabilities=tuple(str(item) for item in payload["adds_capabilities"]),
            approved_tools=tuple(str(item) for item in payload["approved_tools"]),
            knowledge_sources=tuple(str(item) for item in payload["knowledge_sources"]),
            required_validators=tuple(str(item) for item in payload["required_validators"]),
            memory_policy=MemoryPolicy.from_dict(payload["memory_policy"]),
            output_contract=OutputContract.from_dict(payload["output_contract"]),
            constraints=tuple(str(item) for item in payload["constraints"]),
            source_agents=tuple(str(item) for item in payload["source_agents"]),
            incompatible_with=tuple(str(item) for item in payload.get("incompatible_with", [])),
            requires_packs=tuple(str(item) for item in payload.get("requires_packs", [])),
        )

    def matches(self, requirement: str) -> bool:
        """Return whether a requirement is served by this pack."""

        haystack = (
            " ".join(
                (
                    self.specialization_id,
                    self.title,
                    " ".join(self.domains),
                    " ".join(self.adds_capabilities),
                    " ".join(self.approved_tools),
                )
            )
            .lower()
            .replace("-", " ")
            .replace("_", " ")
        )
        tokens = requirement.lower().replace("-", " ").replace("_", " ").split()
        return all(token in haystack for token in tokens)


@lru_cache(maxsize=1)
def load_specialization_packs() -> tuple[SpecializationPack, ...]:
    """Load the specialization-pack catalog."""

    payload = json.loads(
        resources.files("latent_english.data")
        .joinpath("specialization-pack-catalog.json")
        .read_text(encoding="utf-8")
    )
    return tuple(SpecializationPack.from_dict(item) for item in payload["specialization_packs"])
