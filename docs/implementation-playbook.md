# Implementation playbook

## Build order

1. create the 11-role catalog and role contracts
2. create the schemas for `TaskIR`, specialization packs, SCW manifests, MCP manifests, activation plans, adaptation plans, and memory writes
3. create starter templates that conform to the schemas
4. create the specialization-pack catalog
5. wire the brokered MCP topology
6. wire SCW runtime and memory ACLs
7. validate every template against the schemas
8. fill in project-specific tools, knowledge sources, and validators

## Migration plan for a legacy named-agent system

1. freeze the existing named-agent registry
2. identify permanent cognitive roles versus domain specialists
3. keep the permanent cognitive roles fixed
4. convert domain specialists into specialization packs
5. create missing production packs
6. build a pack registry and compatibility map
7. route task execution through `TaskIR` -> binder -> adaptive router -> SCW runtime
8. retire direct raw-prompt to specialist selection

## Acceptance checklist

The implementation is acceptable only if:

- the 11 core roles exist and are fixed
- no permanent specialist role duplicates a specialization pack
- every schema file validates
- every example/template file validates
- a task can compile into `TaskIR`
- a `TaskIR` can bind to a minimal active subset
- insufficiency can trigger a reversible adaptive route
- an SCW can mount packs and MCP bindings
- memory writes are type-safe and owner-safe
- all artifacts are auditable

## Common failure patterns

- adding permanent specialists instead of packs
- skipping `TaskIR` and selecting roles from prose
- allowing direct uncontrolled MCP access
- storing graph memory as transcript dumps
- failing to assign validation ownership
- adapting without versioned plans or rollback
