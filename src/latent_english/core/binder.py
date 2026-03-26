"""Bind TaskIR to the minimum sufficient active core-role set."""

from __future__ import annotations

from dataclasses import dataclass

from latent_english.core.roles import core_role_by_id, load_core_roles
from latent_english.core.task_ir import TaskIR
from latent_english.ontology.loader import load_ontology
from latent_english.ontology.models import MemoryTier, ProcessingLayer

ROLE_ORDER = {role.role_id: index for index, role in enumerate(load_core_roles())}
PRIMARY_ROLE_BY_LAYER = {
    ProcessingLayer.INGESTION: "maxey1_intake_classifier",
    ProcessingLayer.NORMALIZATION: "maxey1_intake_classifier",
    ProcessingLayer.TRANSFORMATION: "maxey6_procedural_compiler",
    ProcessingLayer.SYNTHESIS: "maxey5_semantic_synthesizer",
    ProcessingLayer.ENRICHMENT: "maxey5_semantic_synthesizer",
    ProcessingLayer.STATE_MEMORY: "maxey2_working_memory_manager",
    ProcessingLayer.EVALUATION: "maxey9_evidence_conflict_auditor",
    ProcessingLayer.ROUTING: "maxey0_orchestrator",
    ProcessingLayer.OUTPUT: "maxey0_orchestrator",
    ProcessingLayer.GRAPH: "maxey8_graph_linker",
}
MEMORY_WRITE_OWNERS = {
    MemoryTier.EPISODIC: "maxey4_episodic_encoder",
    MemoryTier.SEMANTIC: "maxey5_semantic_synthesizer",
    MemoryTier.PROCEDURAL: "maxey6_procedural_compiler",
    MemoryTier.POLICY: "maxey7_policy_guardian",
}


def _ordered_unique(values: list[str]) -> tuple[str, ...]:
    """Return values in stable order with duplicates removed."""

    ordered: list[str] = []
    for value in values:
        if value not in ordered:
            ordered.append(value)
    return tuple(ordered)


@dataclass(frozen=True)
class ActiveRoleBinding:
    """A core role activated for a specific task."""

    role_id: str
    reasons: tuple[str, ...]
    owned_capabilities: tuple[str, ...]

    def to_dict(self) -> dict[str, object]:
        """Serialize to schema shape."""

        return {
            "role_id": self.role_id,
            "reasons": list(self.reasons),
            "owned_capabilities": list(self.owned_capabilities),
        }


@dataclass(frozen=True)
class HandoffEdge:
    """A handoff between two active roles."""

    source_role: str
    target_role: str
    artifact: str

    def to_dict(self) -> dict[str, str]:
        """Serialize to schema shape."""

        return {"from": self.source_role, "to": self.target_role, "artifact": self.artifact}


@dataclass(frozen=True)
class ActivationPlan:
    """The minimal sufficient role-activation plan."""

    activation_id: str
    task_id: str
    active_roles: tuple[ActiveRoleBinding, ...]
    handoff_edges: tuple[HandoffEdge, ...]
    validation_owners: tuple[str, ...]
    memory_acl_plan: tuple[str, ...]
    execution_order: tuple[str, ...]

    def to_dict(self) -> dict[str, object]:
        """Serialize to schema shape."""

        return {
            "activation_id": self.activation_id,
            "task_id": self.task_id,
            "active_roles": [item.to_dict() for item in self.active_roles],
            "handoff_edges": [item.to_dict() for item in self.handoff_edges],
            "validation_owners": list(self.validation_owners),
            "memory_acl_plan": list(self.memory_acl_plan),
            "execution_order": list(self.execution_order),
        }


class CoreBinder:
    """Activate the smallest sufficient subset of fixed core roles."""

    def bind(self, task_ir: TaskIR) -> ActivationPlan:
        """Bind TaskIR to active core roles."""

        ontology = load_ontology()
        reasons_by_role: dict[str, list[str]] = {
            "maxey0_orchestrator": ["Owns task-level orchestration."]
        }
        capabilities_by_role: dict[str, list[str]] = {"maxey0_orchestrator": ["synthesize-output"]}
        for capability in task_ir.required_capabilities:
            verb = ontology.by_verb(capability)
            role_id = PRIMARY_ROLE_BY_LAYER[verb.layer]
            reasons_by_role.setdefault(role_id, []).append(
                f"Owns {capability} in {verb.layer.value}."
            )
            capabilities_by_role.setdefault(role_id, []).append(capability)
        if task_ir.memory_reads:
            reasons_by_role.setdefault("maxey3_retrieval_router", []).append(
                "Owns memory and tool retrieval."
            )
            capabilities_by_role.setdefault("maxey3_retrieval_router", []).extend(
                task_ir.memory_reads
            )
        for write in task_ir.memory_writes:
            tier_name = write.split(":", maxsplit=1)[0]
            tier = MemoryTier.parse(tier_name)
            owner = MEMORY_WRITE_OWNERS.get(tier)
            if owner:
                reasons_by_role.setdefault(owner, []).append(f"Owns writes into {tier.value}.")
                capabilities_by_role.setdefault(owner, []).append(write)
        for gate in task_ir.validation_gates:
            reasons_by_role.setdefault("maxey9_evidence_conflict_auditor", []).append(
                f"Owns validation gate {gate}."
            )
            capabilities_by_role.setdefault("maxey9_evidence_conflict_auditor", []).append(gate)
            if "policy" in gate or "assert" in gate or "audit" in gate:
                reasons_by_role.setdefault("maxey7_policy_guardian", []).append(
                    f"Owns governance gate {gate}."
                )
                capabilities_by_role.setdefault("maxey7_policy_guardian", []).append(gate)
        if any("graph" in capability.lower() for capability in task_ir.required_capabilities):
            reasons_by_role.setdefault("maxey8_graph_linker", []).append(
                "Owns graph-native execution."
            )
            capabilities_by_role.setdefault("maxey8_graph_linker", []).extend(
                capability
                for capability in task_ir.required_capabilities
                if "graph" in capability.lower()
            )
        ordered_roles = tuple(sorted(reasons_by_role, key=lambda role_id: ROLE_ORDER[role_id]))
        active_roles = tuple(
            ActiveRoleBinding(
                role_id=role_id,
                reasons=_ordered_unique(reasons_by_role[role_id]),
                owned_capabilities=_ordered_unique(capabilities_by_role.get(role_id, []))
                or ("control",),
            )
            for role_id in ordered_roles
        )
        handoff_edges = tuple(
            HandoffEdge(
                source_role=ordered_roles[index],
                target_role=ordered_roles[index + 1],
                artifact=f"handoff-{index + 1}",
            )
            for index in range(len(ordered_roles) - 1)
        )
        validation_owners = tuple(
            role_id
            for role_id in ordered_roles
            if role_id in {"maxey7_policy_guardian", "maxey9_evidence_conflict_auditor"}
        )
        memory_acl_plan = tuple(
            f"{role_id}:read-write="
            f"{','.join(tier.value for tier in core_role_by_id(role_id).memory_tiers)}"
            for role_id in ordered_roles
        )
        return ActivationPlan(
            activation_id=f"activate-{task_ir.task_id}-v1",
            task_id=task_ir.task_id,
            active_roles=active_roles,
            handoff_edges=handoff_edges,
            validation_owners=validation_owners,
            memory_acl_plan=memory_acl_plan,
            execution_order=ordered_roles,
        )
