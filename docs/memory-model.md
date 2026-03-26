# Memory Model

LatentEnglish uses a five-tier memory architecture designed for deterministic promotion and replay.

## Tier Semantics

- `$sp`: volatile task-local state. This is where verbs like `FETCH`, `LOAD`, `TOKENIZE`, and `TRANSFORM` begin.
- `$ep`: bounded episodes, traces, and snapshots. This tier is the canonical home for `STREAM`, `CAPTURE`, and emitted run summaries.
- `$sm`: graph-linked semantic meaning. Verbs such as `PARSE`, `NORMALIZE`, `SYNTHESIZE`, `ANNOTATE`, `LINK_NODES`, and `RESOLVE` promote here.
- `$pr`: reusable procedures and control logic. `ROUTE`, `COMMIT`, `INDEX`, `VERSION`, and execution playbooks belong here.
- `$pm`: governance and stable policy. `AUDIT`, policy assertions, and publish constraints land here.

## Promotion Principles

- Promotions are explicit and typed.
- A memory write always names an owner role and destination tier.
- Semantic and procedural memory are distinct. `$sm` stores meaning; `$pr` stores reusable behavior.
- Replay never depends on an unstructured transcript blob.

## Runtime Effects

The compiler derives memory-write intents from requested verbs. The binder assigns the owner role for each destination tier. The SCW runtime emits `MemoryWriteRecord` objects that conform to [`schemas/memory_write.schema.json`](../schemas/memory_write.schema.json).

The machine-readable tier model lives in [`catalog/memory-tier-model.json`](../catalog/memory-tier-model.json).

