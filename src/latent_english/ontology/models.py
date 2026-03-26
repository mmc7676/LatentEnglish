"""Typed models for the LatentEnglish operational ontology."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from enum import StrEnum
from typing import Any


class MemoryTier(StrEnum):
    """The five-tier memory architecture."""

    SCRATCHPAD = "$sp"
    EPISODIC = "$ep"
    SEMANTIC = "$sm"
    PROCEDURAL = "$pr"
    POLICY = "$pm"

    @classmethod
    def parse(cls, value: str) -> MemoryTier:
        """Parse either a short tier token or its upper-case schema alias."""

        normalized = value.lower()
        alias_map = {
            "sp": cls.SCRATCHPAD,
            "ep": cls.EPISODIC,
            "sm": cls.SEMANTIC,
            "pr": cls.PROCEDURAL,
            "pm": cls.POLICY,
        }
        token = normalized.lstrip("$")
        if token in alias_map:
            return alias_map[token]
        return cls(normalized)

    @property
    def schema_token(self) -> str:
        """Return the schema-facing alias used in JSON Schemas."""

        return self.value.replace("$", "").upper()


class ProcessingLayer(StrEnum):
    """The ten processing layers in the ontology."""

    INGESTION = "Ingestion / Acquisition Layer"
    NORMALIZATION = "Normalization / Structuring Layer"
    TRANSFORMATION = "Transformation / Derivation Layer"
    SYNTHESIS = "Synthesis / Cognitive Layer"
    ENRICHMENT = "Enrichment Layer"
    STATE_MEMORY = "State & Memory Layer"
    EVALUATION = "Evaluation / Verification Layer"
    ROUTING = "Routing / Control Flow Layer"
    OUTPUT = "Output / Delivery Layer"
    GRAPH = "Advanced Graph-native / Agentic-specific Layer"

    @property
    def slug(self) -> str:
        """Return a stable slug for file and tag generation."""

        return (
            self.value.lower()
            .replace(" / ", "-")
            .replace(" & ", "-")
            .replace(" ", "-")
            .replace("--", "-")
        )


@dataclass(frozen=True)
class PromotionRoute:
    """A parsed promotion route with stage alternatives preserved."""

    raw: str
    stages: tuple[tuple[MemoryTier, ...], ...]

    @classmethod
    def parse(cls, route: str) -> PromotionRoute:
        """Parse route syntax such as ``$sp->$ep->$sm`` or ``$pr/$sm->$sp``."""

        stage_values: list[tuple[MemoryTier, ...]] = []
        for stage in route.split("->"):
            options = tuple(
                MemoryTier.parse(item.strip()) for item in stage.split("/") if item.strip()
            )
            stage_values.append(options)
        return cls(raw=route, stages=tuple(stage_values))

    @property
    def destinations(self) -> tuple[MemoryTier, ...]:
        """Return the terminal-stage destinations."""

        return self.stages[-1]


@dataclass(frozen=True)
class OperationalVerb:
    """A single typed operational verb in the ontology."""

    verb: str
    slug: str
    layer: ProcessingLayer
    layer_order: int
    definition: str
    example: str
    processing_band: str
    primary_memory_tier: MemoryTier
    secondary_memory_tiers: tuple[MemoryTier, ...]
    semantic_function: str
    default_promotion_route: PromotionRoute

    @property
    def capability_key(self) -> str:
        """Return the disambiguated lookup key for overloaded verbs."""

        return f"{self.slug}@{self.layer.slug}"

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> OperationalVerb:
        """Build an ontology verb from JSON payload."""

        return cls(
            verb=str(payload["verb"]),
            slug=str(payload["slug"]),
            layer=ProcessingLayer(str(payload["layer"])),
            layer_order=int(payload["layer_order"]),
            definition=str(payload["definition"]),
            example=str(payload["example"]),
            processing_band=str(payload["processing_band"]),
            primary_memory_tier=MemoryTier.parse(str(payload["primary_memory_tier"])),
            secondary_memory_tiers=tuple(
                MemoryTier.parse(str(item)) for item in payload.get("secondary_memory_tiers", [])
            ),
            semantic_function=str(payload["semantic_function"]),
            default_promotion_route=PromotionRoute.parse(str(payload["default_promotion_route"])),
        )


@dataclass(frozen=True)
class OntologyLayer:
    """A processing layer summary."""

    name: ProcessingLayer
    order: int

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> OntologyLayer:
        """Build an ontology layer from JSON payload."""

        return cls(name=ProcessingLayer(str(payload["name"])), order=int(payload["order"]))


@dataclass(frozen=True)
class OperationalOntology:
    """The full operational ontology catalog."""

    ontology: str
    version: str
    memory_tiers: tuple[MemoryTier, ...]
    layers: tuple[OntologyLayer, ...]
    verbs: tuple[OperationalVerb, ...]

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> OperationalOntology:
        """Build the ontology from the packaged JSON artifact."""

        return cls(
            ontology=str(payload["ontology"]),
            version=str(payload["version"]),
            memory_tiers=tuple(MemoryTier.parse(str(item)) for item in payload["memory_tiers"]),
            layers=tuple(OntologyLayer.from_dict(item) for item in payload["layers"]),
            verbs=tuple(OperationalVerb.from_dict(item) for item in payload["verbs"]),
        )

    def by_verb(self, verb: str) -> OperationalVerb:
        """Return a verb definition by name or by disambiguated capability key."""

        matches = [
            item for item in self.verbs if item.verb == verb or item.capability_key == verb.lower()
        ]
        if len(matches) == 1:
            return matches[0]
        if not matches:
            raise KeyError(f"Unknown ontology verb: {verb}")
        raise KeyError(
            f"Ambiguous ontology verb '{verb}'. Use one of: "
            + ", ".join(match.capability_key for match in matches)
        )

    def verbs_for_layer(self, layer: ProcessingLayer) -> tuple[OperationalVerb, ...]:
        """Return all verbs assigned to a processing layer."""

        return tuple(item for item in self.verbs if item.layer == layer)

    def semantic_functions(self) -> tuple[str, ...]:
        """Return the distinct semantic functions in stable order."""

        ordered: list[str] = []
        for item in self.verbs:
            if item.semantic_function not in ordered:
                ordered.append(item.semantic_function)
        return tuple(ordered)

    def required_layers_for_verbs(self, verbs: Iterable[str]) -> tuple[ProcessingLayer, ...]:
        """Resolve a stable list of layers touched by a verb set."""

        layers: list[ProcessingLayer] = []
        for verb in verbs:
            layer = self.by_verb(verb).layer
            if layer not in layers:
                layers.append(layer)
        return tuple(
            sorted(
                layers,
                key=lambda item: next(layer.order for layer in self.layers if layer.name == item),
            )
        )
