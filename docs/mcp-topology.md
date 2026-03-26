# Brokered MCP topology

## Principle

The core roles should not call arbitrary MCP servers directly. Use a broker to mediate access, permissions, schema checks, provenance, quotas, and compatibility.

## Required MCP services

- `broker_mcp`: single ingress for role-to-MCP access
- `maxey_registry_mcp`: core role catalog and contracts
- `specialization_registry_mcp`: specialization-pack manifests and compatibility rules
- `knowledge_mcp`: corpora, retrieval, search adapters
- `tool_mcp`: execution tools and typed tool contracts
- `validator_mcp`: validators, rubric runners, contradiction checkers
- `memory_mcp`: graph memory writes, artifact indexing, episode closure, promotion
- `scw_runtime_mcp`: SCW lifecycle and mount/unmount operations

## SCW mount contract

For each SCW, mount:

- `task_ir`
- `active_core_roles`
- `specialization_packs`
- `mcp_bindings`
- `memory_scope`
- `validation_scope`
- `artifact_scope`
- `trace_policy`
- `promotion_queue`

## Access rules

- packs do not bypass the broker
- memory writes flow through `memory_mcp`
- tool calls flow through `tool_mcp` unless the tool is embedded in the local workspace
- validators flow through `validator_mcp`
- knowledge access flows through `knowledge_mcp`
- SCW lifecycle flows through `scw_runtime_mcp`

## Compatibility checks

Before attaching a pack or MCP binding, verify:

- required core roles are active or activatable
- tool requirements are satisfiable
- validator requirements are satisfiable
- memory ACLs remain valid
- the output contract remains compatible with the task deliverables

## Audit requirements

Every MCP interaction should log:

- request owner role
- server id
- requested capability
- schema or contract version
- permission decision
- result summary
- artifact references
- memory side effects
