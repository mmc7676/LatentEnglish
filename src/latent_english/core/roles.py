"""Fixed core-role catalog for the Maxey0 runtime."""

from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from importlib import resources
from typing import Any

from latent_english.ontology.models import MemoryTier


@dataclass(frozen=True)
class CoreRole:
    """A fixed cognitive-core role."""

    role_id: str
    purpose: str
    capabilities: tuple[str, ...]
    memory_tiers: tuple[MemoryTier, ...]
    inputs: tuple[str, ...]
    outputs: tuple[str, ...]

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> CoreRole:
        """Build a role from the packaged JSON catalog."""

        return cls(
            role_id=str(payload["role_id"]),
            purpose=str(payload["purpose"]),
            capabilities=tuple(str(item) for item in payload["capabilities"]),
            memory_tiers=tuple(MemoryTier.parse(str(item)) for item in payload["memory_tiers"]),
            inputs=tuple(str(item) for item in payload["inputs"]),
            outputs=tuple(str(item) for item in payload["outputs"]),
        )


@lru_cache(maxsize=1)
def load_core_roles() -> tuple[CoreRole, ...]:
    """Load the fixed 11-role catalog."""

    payload = json.loads(
        resources.files("latent_english.data")
        .joinpath("core-role-catalog.json")
        .read_text(encoding="utf-8")
    )
    return tuple(CoreRole.from_dict(item) for item in payload["core_roles"])


def core_role_by_id(role_id: str) -> CoreRole:
    """Return a fixed role by identifier."""

    for role in load_core_roles():
        if role.role_id == role_id:
            return role
    raise KeyError(f"Unknown core role: {role_id}")
