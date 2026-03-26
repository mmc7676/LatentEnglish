"""SCW runtime execution and artifact emission."""

from __future__ import annotations

import json
from dataclasses import dataclass

from latent_english.core.binder import ActivationPlan
from latent_english.core.router import AdaptationPlan
from latent_english.core.task_ir import TaskIR
from latent_english.mcp.broker import BrokeredMCP
from latent_english.observability.events import (
    AgentInteraction,
    ExecutionArtifact,
    ToolInvocationLog,
    TraceEvent,
)
from latent_english.observability.trace import TraceRecorder, stable_hash
from latent_english.ontology.models import MemoryTier
from latent_english.sandbox.runtime import SandboxContext, SandboxRuntime
from latent_english.scw.manifest import MemoryScope, MemoryWriteRecord, SCWManifest, TracePolicy


def _ordered_unique(values: list[str]) -> tuple[str, ...]:
    """Return values in stable order with duplicates removed."""

    ordered: list[str] = []
    for value in values:
        if value not in ordered:
            ordered.append(value)
    return tuple(ordered)


@dataclass(frozen=True)
class SCWExecutionResult:
    """All deterministic artifacts emitted by an SCW run."""

    task_ir: TaskIR
    activation_plan: ActivationPlan
    adaptation_plan: AdaptationPlan
    manifest: SCWManifest
    sandbox: SandboxContext
    agent_interaction_graph: tuple[AgentInteraction, ...]
    execution_trace: tuple[TraceEvent, ...]
    tool_invocation_log: tuple[ToolInvocationLog, ...]
    memory_writes: tuple[MemoryWriteRecord, ...]
    artifacts: tuple[ExecutionArtifact, ...]
    reproducible_state: str


class SCWRuntime:
    """Execute a task inside a deterministic SCW."""

    def __init__(
        self,
        broker: BrokeredMCP | None = None,
        sandbox_runtime: SandboxRuntime | None = None,
    ) -> None:
        """Create the runtime."""

        self._broker = broker or BrokeredMCP()
        self._sandbox_runtime = sandbox_runtime or SandboxRuntime()

    def prepare_manifest(
        self,
        task_ir: TaskIR,
        activation_plan: ActivationPlan,
        adaptation_plan: AdaptationPlan,
    ) -> SCWManifest:
        """Create the SCW manifest."""

        read_tiers = self._tiers_from_entries(
            task_ir.memory_reads, default=(MemoryTier.SCRATCHPAD,)
        )
        write_tiers = self._tiers_from_entries(
            task_ir.memory_writes, default=(MemoryTier.EPISODIC,)
        )
        packs = tuple(binding.specialization_id for binding in adaptation_plan.overlay_bindings)
        return SCWManifest(
            scw_id=f"scw-{task_ir.task_id}",
            task_id=task_ir.task_id,
            active_core_roles=activation_plan.execution_order,
            specialization_packs=packs,
            mcp_bindings=adaptation_plan.mcp_attachments or ("broker_mcp",),
            memory_scope=MemoryScope(
                read_tiers=read_tiers,
                write_tiers=write_tiers,
                artifact_classes=("task-ir", "trace", "artifact"),
            ),
            validation_scope=task_ir.validation_gates,
            artifact_scope=("json", "markdown"),
            trace_policy=TracePolicy(
                capture_events=(
                    "activation",
                    "adaptation",
                    "tool-call",
                    "memory-write",
                    "artifact",
                ),
                redact_private_reasoning=True,
            ),
            promotion_queue=tuple(
                write.split(":", maxsplit=1)[-1] for write in task_ir.memory_writes
            ),
        )

    def run(
        self,
        task_ir: TaskIR,
        activation_plan: ActivationPlan,
        adaptation_plan: AdaptationPlan,
    ) -> SCWExecutionResult:
        """Execute a task in an SCW and emit deterministic artifacts."""

        manifest = self.prepare_manifest(task_ir, activation_plan, adaptation_plan)
        sandbox = self._sandbox_runtime.mount(
            task_id=task_ir.task_id,
            scw_id=manifest.scw_id,
            allowed_tools=manifest.mcp_bindings,
        )
        trace = TraceRecorder(manifest.scw_id)
        trace.record(
            "activation",
            "maxey0_orchestrator",
            {"execution_order": list(activation_plan.execution_order)},
            artifact_hash=sandbox.reproducible_state,
        )
        for overlay in adaptation_plan.overlay_bindings:
            trace.record(
                "adaptation",
                overlay.role_id,
                {"specialization_id": overlay.specialization_id},
            )
        tool_invocation_log = self._invoke_mcp_bindings(manifest)
        for log in tool_invocation_log:
            trace.record(
                "tool-call",
                log.actor,
                {"mcp_id": log.mcp_id, "action": log.action},
                tool_call=log.tool_call_id,
                artifact_hash=log.response_hash,
            )
        for role_id in activation_plan.execution_order:
            trace.record("role-step", role_id, {"task_id": task_ir.task_id})
        memory_writes = self._emit_memory_writes(task_ir, activation_plan)
        for write in memory_writes:
            trace.record(
                "memory-write",
                write.owner_role,
                {"tier": write.tier.value, "summary": write.summary},
                artifact_hash=stable_hash(write.to_dict()),
            )
        agent_graph = tuple(
            AgentInteraction(
                source_role=edge.source_role,
                target_role=edge.target_role,
                artifact=edge.artifact,
            )
            for edge in activation_plan.handoff_edges
        )
        artifacts = self._build_artifacts(
            task_ir, activation_plan, adaptation_plan, manifest, trace.events
        )
        for artifact in artifacts:
            trace.record(
                "artifact",
                "maxey0_orchestrator",
                {"name": artifact.name},
                artifact_hash=artifact.sha256,
            )
        return SCWExecutionResult(
            task_ir=task_ir,
            activation_plan=activation_plan,
            adaptation_plan=adaptation_plan,
            manifest=manifest,
            sandbox=sandbox,
            agent_interaction_graph=agent_graph,
            execution_trace=trace.events,
            tool_invocation_log=tool_invocation_log,
            memory_writes=memory_writes,
            artifacts=artifacts,
            reproducible_state=sandbox.reproducible_state,
        )

    def _tiers_from_entries(
        self,
        entries: tuple[str, ...],
        *,
        default: tuple[MemoryTier, ...],
    ) -> tuple[MemoryTier, ...]:
        """Extract memory tiers from tier-prefixed entries."""

        tiers = [
            MemoryTier.parse(entry.split(":", maxsplit=1)[0]) for entry in entries if ":" in entry
        ]
        if not tiers:
            return default
        return tuple(sorted(set(tiers), key=lambda tier: tier.value))

    def _invoke_mcp_bindings(self, manifest: SCWManifest) -> tuple[ToolInvocationLog, ...]:
        """Invoke the brokered MCP bindings for a run."""

        action_map = {
            "broker_mcp": "tool-routing",
            "tool_mcp": "tool-routing",
            "memory_mcp": "query-memory",
            "validator_mcp": "run-validator",
            "scw_runtime_mcp": "mount-scw",
        }
        logs: list[ToolInvocationLog] = []
        for mcp_id in manifest.mcp_bindings:
            action = action_map[mcp_id]
            logs.append(
                self._broker.invoke(
                    mcp_id=mcp_id,
                    action=action,
                    actor="maxey0_orchestrator",
                    scw_id=manifest.scw_id,
                    payload={"task_id": manifest.task_id, "action": action},
                )
            )
        return tuple(logs)

    def _emit_memory_writes(
        self,
        task_ir: TaskIR,
        activation_plan: ActivationPlan,
    ) -> tuple[MemoryWriteRecord, ...]:
        """Convert TaskIR writes into deterministic write records."""

        owner_lookup = {
            "EP": "maxey4_episodic_encoder",
            "SM": "maxey5_semantic_synthesizer",
            "PR": "maxey6_procedural_compiler",
            "PM": "maxey7_policy_guardian",
            "SP": "maxey2_working_memory_manager",
        }
        active_role_ids = {role.role_id for role in activation_plan.active_roles}
        records: list[MemoryWriteRecord] = []
        for index, write in enumerate(task_ir.memory_writes, start=1):
            tier_token, summary = write.split(":", maxsplit=1)
            owner = owner_lookup[tier_token]
            if owner not in active_role_ids:
                owner = activation_plan.execution_order[0]
            records.append(
                MemoryWriteRecord(
                    write_id=f"mw-{task_ir.task_id}-{index}",
                    owner_role=owner,
                    tier=MemoryTier.parse(tier_token),
                    object_type="Artifact" if tier_token == "EP" else "Concept",
                    summary=summary,
                    links=(task_ir.task_id, activation_plan.activation_id),
                    evidence=("execution-trace",),
                    confidence=0.95,
                )
            )
        return tuple(records)

    def _build_artifacts(
        self,
        task_ir: TaskIR,
        activation_plan: ActivationPlan,
        adaptation_plan: AdaptationPlan,
        manifest: SCWManifest,
        trace_events: tuple[TraceEvent, ...],
    ) -> tuple[ExecutionArtifact, ...]:
        """Build the primary output artifacts."""

        pack_summary = (
            ", ".join(binding.specialization_id for binding in adaptation_plan.overlay_bindings)
            or "none"
        )
        payloads = {
            "task_ir.json": json.dumps(task_ir.to_dict(), indent=2, sort_keys=True),
            "activation_plan.json": json.dumps(activation_plan.to_dict(), indent=2, sort_keys=True),
            "adaptation_plan.json": json.dumps(adaptation_plan.to_dict(), indent=2, sort_keys=True),
            "scw_manifest.json": json.dumps(manifest.to_dict(), indent=2, sort_keys=True),
            "execution_trace.json": json.dumps(
                [event.to_dict() for event in trace_events], indent=2, sort_keys=True
            ),
            "summary.md": (
                f"# SCW Execution Summary\n\n"
                f"- Task: `{task_ir.task_id}`\n"
                f"- Roles: {', '.join(activation_plan.execution_order)}\n"
                f"- Packs: {pack_summary}\n"
                f"- MCP: {', '.join(manifest.mcp_bindings)}\n"
            ),
        }
        artifacts: list[ExecutionArtifact] = []
        for name, content in payloads.items():
            media_type = "text/markdown" if name.endswith(".md") else "application/json"
            artifacts.append(
                ExecutionArtifact(
                    name=name,
                    media_type=media_type,
                    content=content,
                    sha256=stable_hash(content),
                )
            )
        return tuple(artifacts)
