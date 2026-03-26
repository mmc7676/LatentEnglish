# Operational Ontology

LatentEnglish formalizes the workflow vocabulary as a controlled operational ontology. The seed catalog contains 97 verbs across 10 processing layers and binds every verb to the five-tier memory architecture.

## Typed Fields

Every verb carries:

- `verb`
- `layer`
- `definition`
- `example`
- `processing_band`
- `primary_memory_tier`
- `secondary_memory_tiers`
- `semantic_function`
- `default_promotion_route`

The canonical machine-readable source is [`src/latent_english/data/operational_ontology.json`](../src/latent_english/data/operational_ontology.json). The raw seed stays in [`data/raw/agentic_workflow_verbs_external_5tier.csv`](../data/raw/agentic_workflow_verbs_external_5tier.csv).

## Processing Layers

1. Ingestion / Acquisition Layer
2. Normalization / Structuring Layer
3. Transformation / Derivation Layer
4. Synthesis / Cognitive Layer
5. Enrichment Layer
6. State & Memory Layer
7. Evaluation / Verification Layer
8. Routing / Control Flow Layer
9. Output / Delivery Layer
10. Advanced Graph-native / Agentic-specific Layer

## Memory Tiers

- `$sp`: scratchpad and active working state.
- `$ep`: episodic traces and immutable snapshots.
- `$sm`: semantic concepts, facts, and graph-linked meaning.
- `$pr`: reusable procedures, playbooks, and execution templates.
- `$pm`: policy, governance, and stable behavioral constraints.

## Promotion Routes

Promotion routes define lineage rather than vague persistence. A route like `$sp->$ep->$sm` means:

1. Work begins inside scratchpad.
2. A bounded run is closed into episodic memory.
3. The episode can then be promoted into semantic memory.

Alternating stages such as `$pr/$sm->$sp` explicitly declare multiple valid source tiers. The parser in [`src/latent_english/ontology/models.py`](../src/latent_english/ontology/models.py) preserves those alternatives instead of collapsing them into a string blob.

## Semantic Edge Network

The graph-native layer is treated as a typed semantic edge network. The key verbs are:

- `LINK_NODES`
- `PROPAGATE`
- `REWEIGHT`
- `TRAVERSE`
- `COLLAPSE_GRAPH`
- `EXPAND_GRAPH`
- `SIMULATE`
- `RECONSTRUCT`
- `MATERIALIZE`
- `DERIVE_PATH`

Their graph semantics are documented in [`catalog/semantic-edge-network.json`](../catalog/semantic-edge-network.json) and surfaced in code via [`src/latent_english/ontology/graph.py`](../src/latent_english/ontology/graph.py).

## Execution Calculus

Routing and evaluation verbs are the executable calculus of the runtime:

- Control flow: `ROUTE`, `BRANCH`, `FORK`, `MERGE_PATHS`, `ITERATE`, `RETRY`, `HALT`, `DEFER`, `PRIORITIZE`, `QUEUE`
- Evaluation: `VERIFY`, `ASSERT`, `TEST`, `SCORE`, `RANK`, `COMPARE`, `AUDIT`, `TRACE`

That split is codified in [`catalog/agent-execution-calculus.json`](../catalog/agent-execution-calculus.json).

