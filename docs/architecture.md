# Five-layer architecture

## Table of contents

- [Layer 1 - Permanent cognitive core](#layer-1---permanent-cognitive-core)
- [Permanent-role responsibilities](#permanent-role-responsibilities)
- [Layer 2 - Task compiler](#layer-2---task-compiler)
- [Layer 3 - Core binder](#layer-3---core-binder)
- [Layer 4 - Adaptive router](#layer-4---adaptive-router)
- [Layer 5 - Execution and memory plane](#layer-5---execution-and-memory-plane)
- [SCW runtime](#scw-runtime)
- [Brokered MCP](#brokered-mcp)
- [Graph-backed memory](#graph-backed-memory)
- [Static-stability invariants](#static-stability-invariants)

## Layer 1 â€” Permanent cognitive core

Keep these 11 permanent roles fixed:

1. `maxey0_orchestrator`
2. `maxey1_intake_classifier`
3. `maxey2_working_memory_manager`
4. `maxey3_retrieval_router`
5. `maxey4_episodic_encoder`
6. `maxey5_semantic_synthesizer`
7. `maxey6_procedural_compiler`
8. `maxey7_policy_guardian`
9. `maxey8_graph_linker`
10. `maxey9_evidence_conflict_auditor`
11. `maxey10_revision_pruning_steward`

These are **architectural roles**. They are not always active at runtime.

### Permanent-role responsibilities

| Role | Function | Owns | Typical failure if absent |
|---|---|---|---|
| `maxey0_orchestrator` | turn-level control, decomposition, completion control | task-level schedule, final synthesis | disconnected specialists, no convergence |
| `maxey1_intake_classifier` | normalize input, classify intent, extract hard constraints | task envelope and query class | poor retrieval, bad scope, avoidable ambiguity |
| `maxey2_working_memory_manager` | maintain active state and open loops | runtime context, transient state budget | context thrash, missing unresolved branches |
| `maxey3_retrieval_router` | choose memory/tool retrieval path | read-path choice and candidate ranking | over-retrieval, under-retrieval, wrong evidence |
| `maxey4_episodic_encoder` | close bounded runs into episodes | episode summaries and promotion candidates | raw transcript accumulation |
| `maxey5_semantic_synthesizer` | turn evidence into reusable concepts | canonical knowledge statements | repeated rediscovery |
| `maxey6_procedural_compiler` | compile repeatable workflows | procedures, playbooks, branching logic | improvised repeated execution |
| `maxey7_policy_guardian` | enforce policy and stable preferences | policy compatibility and escalation | locally clever, globally inconsistent behavior |
| `maxey8_graph_linker` | create typed relations | graph integrity, cross-object links | orphaned objects and poor traversal |
| `maxey9_evidence_conflict_auditor` | trust, contradiction, and confidence control | evidence grading and contradiction flags | vivid but unsupported outputs |
| `maxey10_revision_pruning_steward` | merge, archive, and supersede | canonical forms and pruning | memory bloat and stale knowledge |

## Layer 2 â€” Task compiler

Compile raw work into `TaskIR` with:

- objective
- deliverables
- constraints
- quality bar
- domain tags
- subtasks
- dependency graph
- required capabilities
- memory reads/writes
- tool and MCP needs
- validation gates
- risk and fallback conditions
- completion criteria

Never select agents directly from raw prose.

## Layer 3 â€” Core binder

Use the `TaskIR` capability set to activate the **minimum sufficient active subset** of the 11 roles.

Required binder outputs:

- activation plan
- role bindings
- handoff graph
- execution schedule
- memory ACL plan
- validation ownership map

## Layer 4 â€” Adaptive router

When the baseline subset is insufficient, adapt in this order:

1. no change
2. reorder or reweight existing active roles
3. attach a specialization pack to an active role
4. attach MCP-backed tool or knowledge capabilities
5. synthesize an ephemeral composite role
6. fallback or abort

Prefer specialization packs over permanent role proliferation.

## Layer 5 â€” Execution and memory plane

### SCW runtime

Each SCW is a bounded execution contract containing:

- `scw_id`
- `task_ir`
- `active_core_roles`
- `specialization_packs`
- `mcp_bindings`
- `memory_scope`
- `validation_scope`
- `artifact_scope`
- `trace_policy`
- `promotion_queue`

### Brokered MCP

Do not let core roles talk to arbitrary MCP servers directly. Use a broker to enforce:

- schema compatibility
- permissions
- provenance
- quotas
- compatibility checks

### Graph-backed memory

Persist typed nodes such as:

- `Task`
- `Episode`
- `Concept`
- `Procedure`
- `Decision`
- `Artifact`
- `Policy`
- `SCW`
- `CoreRole`
- `SpecializationPack`
- `MCPServer`

Persist typed edges such as:

- `REQUIRES_CAPABILITY`
- `EXTENDS_ROLE`
- `MOUNTS_PACK`
- `USES_MCP`
- `RESULTED_IN`
- `DERIVED_INTO`
- `VALIDATED_BY`
- `SUPERSEDES`
- `RELATED_TO`

## Static-stability invariants

1. Permanent role count stays fixed unless the architecture itself is redesigned.
2. Specialization belongs in packs, not new permanent roles.
3. `TaskIR` is the only valid input to role binding and adaptive routing.
4. Every memory write has an explicit owner and destination.
5. Every adaptation is versioned, reversible, and auditable.
6. The graph is typed; raw transcript storage is not a substitute for memory structure.

