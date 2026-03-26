"""Tests for the packaged operational ontology."""

from __future__ import annotations

import pytest

from latent_english.ontology.graph import GraphEdgeType, SemanticGraph
from latent_english.ontology.loader import load_ontology
from latent_english.ontology.models import MemoryTier, ProcessingLayer


def test_ontology_has_expected_cardinality() -> None:
    """The ontology preserves the seed catalog size and memory tiers."""

    ontology = load_ontology()
    assert len(ontology.verbs) == 97
    assert len(ontology.layers) == 10
    assert ontology.memory_tiers == (
        MemoryTier.SCRATCHPAD,
        MemoryTier.EPISODIC,
        MemoryTier.SEMANTIC,
        MemoryTier.PROCEDURAL,
        MemoryTier.POLICY,
    )


def test_overloaded_verbs_require_disambiguated_lookup() -> None:
    """Overloaded verbs remain valid but must be disambiguated."""

    ontology = load_ontology()
    with pytest.raises(KeyError):
        ontology.by_verb("VALIDATE")
    normalization_validate = ontology.by_verb("validate@normalization-structuring-layer")
    assert normalization_validate.layer == ProcessingLayer.NORMALIZATION


def test_semantic_graph_preserves_typed_edges() -> None:
    """The graph projection carries typed tier and promotion semantics."""

    ontology = load_ontology()
    graph = SemanticGraph.from_ontology(ontology)
    assert any(edge.edge_type == GraphEdgeType.PROMOTES_TO for edge in graph.edges)
    assert any(
        edge.target_id == "tier:$pr"
        for edge in graph.edges
        if edge.edge_type == GraphEdgeType.PROMOTES_TO
    )
    assert len(graph.graph_native_verbs(ontology)) == 10
