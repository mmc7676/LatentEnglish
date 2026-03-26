"""Combined runtime catalog loaders."""

from __future__ import annotations

from dataclasses import dataclass

from latent_english.agents.specialization import SpecializationPack, load_specialization_packs
from latent_english.core.roles import CoreRole, load_core_roles


@dataclass(frozen=True)
class RuntimeCatalog:
    """The fixed-role and specialization-pack catalogs."""

    core_roles: tuple[CoreRole, ...]
    specialization_packs: tuple[SpecializationPack, ...]


def load_runtime_catalog() -> RuntimeCatalog:
    """Load both fixed and adaptive catalogs."""

    return RuntimeCatalog(
        core_roles=load_core_roles(), specialization_packs=load_specialization_packs()
    )
