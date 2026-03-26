# Contract set

## Table of contents

- [1. `find_subagents`](#1-find_subagents)
- [2. `task_to_agentic_ir`](#2-task_to_agentic_ir)
- [3. `bind_to_default_agents`](#3-bind_to_default_agents)
- [4. `adaptive_router`](#4-adaptive_router)
- [5. Packaged pipeline: `process_task_agentically`](#5-packaged-pipeline-process_task_agentically)
- [Canonical memory tiers](#canonical-memory-tiers)
- [Required schema-bearing artifacts](#required-schema-bearing-artifacts)

## 1. `find_subagents`

### Purpose
Define the default fixed cognitive core.

### Inputs
- safely knowable model identity
- defensibly inferred memory structure
- architectural goals: completeness, coherence, low coordination cost, auditability, maintainability

### Outputs
- `CoreRoleCatalog`
- `CoreRoleContracts`
- `CoreCoordinationTopology`
- `CoreMemoryOwnershipMap`
- `CoreActivationPolicy`

### Hard constraints
- fixed final count
- fixed final role types
- no reliance on user custom instructions or externalized memory overlays
- distinguish known vs inferred model properties

### Success criteria
- every critical memory/control function has an owner
- no permanent specialist bloat
- stable under repeated evaluation

## 2. `task_to_agentic_ir`

### Purpose
Compile raw user work into an explicit execution structure.

### Required outputs
- `TaskIR`
- `TaskGraph`
- `RequiredCapabilities`
- `MemoryPlan`
- `ToolPlan`
- `ValidationPlan`
- `RiskPlan`
- `OutputContract`

### Hard constraints
- do not select roles directly from raw prose
- do not treat hidden chain-of-thought as the IR
- every subtask has a completion criterion
- every memory write has a destination class
- every tool use has a task justification

## 3. `bind_to_default_agents`

### Purpose
Activate the minimum sufficient subset of permanent core roles for a compiled task.

### Required outputs
- `ActivationPlan`
- `AgentBindings`
- `HandoffGraph`
- `ExecutionSchedule`
- `MemoryACLPlan`
- `ValidationOwnershipMap`

### Hard constraints
- start from zero active roles
- cover every required capability and validation gate
- assign explicit ownership for every memory write and deliverable

## 4. `adaptive_router`

### Purpose
Modify execution when the baseline core subset is insufficient.

### Required outputs
- `AdaptationPlan`
- `OverlayBindings`
- `EphemeralRoleSpecs`
- `MCPAttachmentPlan`
- `ReroutePlan`
- `FallbackPlan`

### Adaptation order
1. no change
2. reorder or reweight active core roles
3. attach specialization pack
4. attach MCP-backed tool/knowledge capability
5. synthesize ephemeral composite role
6. fallback or abort

### Hard constraints
- prefer the default subset when sufficient
- prefer overlays before new temporary roles
- every adaptation preserves contracts and memory ACLs
- every MCP attachment is permissioned and typed

## 5. Packaged pipeline: `process_task_agentically`

### Stages
1. `find_subagents`
2. `task_to_agentic_ir`
3. `bind_to_default_agents`
4. `adaptive_router`
5. execute with trace, validation, and write-back

### Global input contract
- `raw_task`
- `current_context`
- `policy_context`
- `available_tools`
- `available_mcp_servers`
- `available_specialization_packs`
- `memory_permissions`

### Global output contract
- `final_result`
- `execution_trace`
- `active_roles`
- `overlay_roles`
- `tools_used`
- `memory_writes`
- `artifacts`
- `validation_results`

## Canonical memory tiers

- `SP`: scratch/runtime state
- `EP`: bounded episodes/runs
- `PR`: persistent reusable memory
- `PM`: policy and long-lived identity rules

## Required schema-bearing artifacts

Validate and keep in sync:

- `assets/schemas/task_ir.schema.json`
- `assets/schemas/specialization_pack.schema.json`
- `assets/schemas/scw_manifest.schema.json`
- `assets/schemas/mcp_server_manifest.schema.json`
- `assets/schemas/activation_plan.schema.json`
- `assets/schemas/adaptation_plan.schema.json`
- `assets/schemas/memory_write.schema.json`

