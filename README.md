# LatentEnglish

LatentEnglish packages a formal operational ontology and a runnable Maxey0-style agent runtime into a GitHub-ready Python repository. The project turns a 97-verb controlled vocabulary into executable contracts across 10 processing layers and a 5-tier memory model: `$sp`, `$ep`, `$sm`, `$pr`, and `$pm`.

## What This Repository Contains

- A controlled operational ontology with typed verbs, semantic functions, and memory-promotion routes.
- A five-layer runtime: permanent cognitive core, task compiler, core binder, adaptive router, and execution/memory plane.
- SCW manifests, MCP manifests, specialization packs, and deterministic observability artifacts.
- Tests, CI, docs, and examples for end-to-end task compilation and replay.

## Architecture

The runtime keeps the separation lines strict:

1. `core/`: fixed 11-role cognitive core, `TaskIR`, compilation, binding, and routing.
2. `agents/`: role and specialization-pack catalogs.
3. `scw/`: structured context windows, execution bundles, and replay.
4. `mcp/`: brokered MCP manifests and tool-governance logic.
5. `observability/`: deterministic event records, trace logs, and artifact hashing.
6. `sandbox/`: reproducible execution boundaries.
7. `api/`: a CLI and service facade for driving the full pipeline.

## Quick Start

```bash
python -m venv .venv
. .venv/bin/activate
pip install -e .[dev]
pytest
latent-english run --request-file examples/publish-runtime.request.json --output-dir build/example
```

On Windows PowerShell, activate with `.venv\\Scripts\\Activate.ps1`.

## Repository Layout

- `catalog/`: canonical JSON artifacts for roles, packs, the ontology summary, and semantic graph models.
- `data/raw/`: the original CSV and architecture-bundle seed artifacts.
- `docs/`: architecture, ontology, replay, and memory-model documentation.
- `examples/`: request payloads and generated sample artifacts.
- `schemas/`: JSON Schemas for runtime contracts.
- `src/latent_english/`: the Python package.
- `tests/`: unit and contract tests.

## Determinism and Replay

Each SCW execution yields:

- An SCW manifest.
- A deterministic execution trace.
- An agent interaction graph.
- A tool invocation log.
- A reproducible-state descriptor.
- Output artifacts with stable hashes.

Replay uses the stored trace order, synthetic clock, and artifact hashes to ensure the run can be rehydrated without raw transcript dependence.

## Formal Ontology

The ontology is materialized in [`src/latent_english/data/operational_ontology.json`](src/latent_english/data/operational_ontology.json) and described in [`docs/ontology.md`](docs/ontology.md). Each verb records:

- layer
- definition
- example
- primary memory tier
- secondary memory tiers
- semantic function
- default promotion route

## CI

GitHub Actions runs:

- `ruff check .`
- `mypy src`
- `pytest`
- `python -m build`

## Status

This repository is the first publishable cut of the LatentEnglish runtime. It is intended to be understandable from the checked-in source artifacts alone, without unpublished local dependencies.

