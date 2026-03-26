"""Typed graph primitives for ontology and semantic-edge modeling."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from latent_english.ontology.models import (
    MemoryTier,
    OperationalOntology,
    OperationalVerb,
    ProcessingLayer,
)


class GraphNodeType(StrEnum):
    """The node types persisted in graph-backed memory."""

    TASK = "Task"
    EPISODE = "Episode"
    CONCEPT = "Concept"
    PROCEDURE = "Procedure"
    DECISION = "Decision"
    ARTIFACT = "Artifact"
    POLICY = "Policy"
    SCW = "SCW"
    CORE_ROLE = "CoreRole"
    SPECIALIZATION_PACK = "SpecializationPack"
    MCP_SERVER = "MCPServer"
    VERB = "Verb"
    LAYER = "Layer"
    MEMORY_TIER = "MemoryTier"


class GraphEdgeType(StrEnum):
    """Typed relations used in semantic edge graphs."""

    REQUIRES_CAPABILITY = "REQUIRES_CAPABILITY"
    EXTENDS_ROLE = "EXTENDS_ROLE"
    MOUNTS_PACK = "MOUNTS_PACK"
    USES_MCP = "USES_MCP"
    RESULTED_IN = "RESULTED_IN"
    DERIVED_INTO = "DERIVED_INTO"
    VALIDATED_BY = "VALIDATED_BY"
    SUPERSEDES = "SUPERSEDES"
    RELATED_TO = "RELATED_TO"
    IN_LAYER = "IN_LAYER"
    PRIMARY_TIER = "PRIMARY_TIER"
    SECONDARY_TIER = "SECONDARY_TIER"
    PROMOTES_TO = "PROMOTES_TO"
    SHARES_FUNCTION = "SHARES_FUNCTION"


@dataclass(frozen=True)
class GraphNode:
    """A typed node in the semantic graph."""

    node_id: str
    node_type: GraphNodeType
    label: str


@dataclass(frozen=True)
class GraphEdge:
    """A typed edge in the semantic graph."""

    edge_type: GraphEdgeType
    source_id: str
    target_id: str
    semantic_function: str


@dataclass(frozen=True)
class SemanticGraph:
    """A graph projection over ontology elements and memory tiers."""

    nodes: tuple[GraphNode, ...]
    edges: tuple[GraphEdge, ...]

    @classmethod
    def from_ontology(cls, ontology: OperationalOntology) -> SemanticGraph:
        """Create a graph projection that exposes typed traversal semantics."""

        nodes: list[GraphNode] = []
        edges: list[GraphEdge] = []
        nodes.extend(
            GraphNode(
                node_id=f"layer:{layer.name.slug}",
                node_type=GraphNodeType.LAYER,
                label=layer.name.value,
            )
            for layer in ontology.layers
        )
        nodes.extend(
            GraphNode(
                node_id=f"tier:{tier.value}", node_type=GraphNodeType.MEMORY_TIER, label=tier.value
            )
            for tier in ontology.memory_tiers
        )
        for verb in ontology.verbs:
            nodes.append(
                GraphNode(
                    node_id=f"verb:{verb.verb}", node_type=GraphNodeType.VERB, label=verb.verb
                )
            )
            edges.append(
                GraphEdge(
                    edge_type=GraphEdgeType.IN_LAYER,
                    source_id=f"verb:{verb.verb}",
                    target_id=f"layer:{verb.layer.slug}",
                    semantic_function=verb.semantic_function,
                )
            )
            edges.append(
                GraphEdge(
                    edge_type=GraphEdgeType.PRIMARY_TIER,
                    source_id=f"verb:{verb.verb}",
                    target_id=f"tier:{verb.primary_memory_tier.value}",
                    semantic_function=verb.semantic_function,
                )
            )
            for tier in verb.secondary_memory_tiers:
                edges.append(
                    GraphEdge(
                        edge_type=GraphEdgeType.SECONDARY_TIER,
                        source_id=f"verb:{verb.verb}",
                        target_id=f"tier:{tier.value}",
                        semantic_function=verb.semantic_function,
                    )
                )
            for destination in verb.default_promotion_route.destinations:
                edges.append(
                    GraphEdge(
                        edge_type=GraphEdgeType.PROMOTES_TO,
                        source_id=f"verb:{verb.verb}",
                        target_id=f"tier:{destination.value}",
                        semantic_function=verb.semantic_function,
                    )
                )
        for index, source in enumerate(ontology.verbs):
            for target in ontology.verbs[index + 1 :]:
                if source.semantic_function == target.semantic_function:
                    edges.append(
                        GraphEdge(
                            edge_type=GraphEdgeType.SHARES_FUNCTION,
                            source_id=f"verb:{source.verb}",
                            target_id=f"verb:{target.verb}",
                            semantic_function=source.semantic_function,
                        )
                    )
        return cls(nodes=tuple(nodes), edges=tuple(edges))

    def graph_native_verbs(self, ontology: OperationalOntology) -> tuple[OperationalVerb, ...]:
        """Return the graph-native verbs from the ontology."""

        return ontology.verbs_for_layer(ProcessingLayer.GRAPH)

    def verbs_touching_tier(
        self,
        ontology: OperationalOntology,
        tier: MemoryTier,
    ) -> tuple[OperationalVerb, ...]:
        """Return all verbs that read, write, or promote into a tier."""

        return tuple(
            verb
            for verb in ontology.verbs
            if verb.primary_memory_tier == tier
            or tier in verb.secondary_memory_tiers
            or tier in verb.default_promotion_route.destinations
        )
