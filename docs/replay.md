# Replay

Replay is a first-class contract, not a side effect.

## Required Replay Artifacts

Every SCW execution emits:

- `scw_manifest.json`
- `execution_trace.json`
- `agent_interaction_graph.json`
- `tool_invocation_log.json`
- `memory_writes.json`
- stable output artifacts with hashes

## Determinism Strategy

- Timestamps come from a synthetic monotonic clock.
- Tool calls are brokered and hashed.
- Artifacts are hashed from canonical content.
- The replay engine checks trace ordering and artifact hash integrity.

The reference implementation is in [`src/latent_english/scw/replay.py`](../src/latent_english/scw/replay.py).

