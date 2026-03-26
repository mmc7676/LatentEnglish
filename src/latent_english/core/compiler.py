"""Compile raw task requests into TaskIR."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from latent_english.core.task_ir import DependencyEdge, TaskIR, TaskSubtask
from latent_english.ontology.loader import load_ontology
from latent_english.ontology.models import MemoryTier, OperationalVerb


def _ordered_unique(values: list[str]) -> tuple[str, ...]:
    """Return values in stable order with duplicates removed."""

    ordered: list[str] = []
    for value in values:
        if value not in ordered:
            ordered.append(value)
    return tuple(ordered)


@dataclass(frozen=True)
class TaskRequest:
    """A deterministic input envelope for compilation."""

    request_id: str
    objective: str
    requested_verbs: tuple[str, ...]
    deliverables: tuple[str, ...]
    constraints: tuple[str, ...] = ()
    quality_bar: str = "deterministic, typed, and auditable"
    domain_tags: tuple[str, ...] = ()
    memory_reads: tuple[str, ...] = ()
    memory_writes: tuple[str, ...] = ()
    tool_needs: tuple[str, ...] = ()
    validation_gates: tuple[str, ...] = ()
    risk_conditions: tuple[str, ...] = ()
    fallback_conditions: tuple[str, ...] = ()
    completion_criteria: tuple[str, ...] = ()

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> TaskRequest:
        """Build a request from a JSON-compatible dictionary."""

        return cls(
            request_id=str(payload["request_id"]),
            objective=str(payload["objective"]),
            requested_verbs=tuple(str(item) for item in payload["requested_verbs"]),
            deliverables=tuple(str(item) for item in payload["deliverables"]),
            constraints=tuple(str(item) for item in payload.get("constraints", [])),
            quality_bar=str(payload.get("quality_bar", "deterministic, typed, and auditable")),
            domain_tags=tuple(str(item) for item in payload.get("domain_tags", [])),
            memory_reads=tuple(str(item) for item in payload.get("memory_reads", [])),
            memory_writes=tuple(str(item) for item in payload.get("memory_writes", [])),
            tool_needs=tuple(str(item) for item in payload.get("tool_needs", [])),
            validation_gates=tuple(str(item) for item in payload.get("validation_gates", [])),
            risk_conditions=tuple(str(item) for item in payload.get("risk_conditions", [])),
            fallback_conditions=tuple(str(item) for item in payload.get("fallback_conditions", [])),
            completion_criteria=tuple(str(item) for item in payload.get("completion_criteria", [])),
        )


class TaskCompiler:
    """Compile LatentEnglish task requests into TaskIR."""

    def compile(self, request: TaskRequest) -> TaskIR:
        """Compile a request into TaskIR."""

        ontology = load_ontology()
        verbs = tuple(
            ontology.by_verb(name) for name in _ordered_unique(list(request.requested_verbs))
        )
        subtasks = self._compile_subtasks(verbs)
        dependency_graph = tuple(
            DependencyEdge(
                from_subtask=subtasks[index].subtask_id, to_subtask=subtasks[index + 1].subtask_id
            )
            for index in range(len(subtasks) - 1)
        )
        domain_tags = _ordered_unique(
            list(request.domain_tags)
            + [verb.layer.slug for verb in verbs]
            + [verb.semantic_function for verb in verbs]
        )
        validation_gates = request.validation_gates or self._default_validation_gates(verbs)
        memory_writes = request.memory_writes or self._default_memory_writes(verbs)
        tool_needs = request.tool_needs or self._default_tool_needs(verbs)
        risk_conditions = request.risk_conditions or self._default_risks(verbs)
        fallback_conditions = request.fallback_conditions or (
            "attach-specialization-pack",
            "promote-to-ephemeral-role",
        )
        completion_criteria = request.completion_criteria or tuple(
            f"{verb.verb} completed with typed artifact output" for verb in verbs
        )
        return TaskIR(
            task_id=request.request_id,
            objective=request.objective,
            deliverables=request.deliverables,
            constraints=request.constraints,
            quality_bar=request.quality_bar,
            domain_tags=domain_tags,
            subtasks=subtasks,
            dependency_graph=dependency_graph,
            required_capabilities=tuple(verb.verb for verb in verbs),
            memory_reads=request.memory_reads,
            memory_writes=memory_writes,
            tool_needs=tool_needs,
            validation_gates=validation_gates,
            risk_conditions=risk_conditions,
            fallback_conditions=fallback_conditions,
            completion_criteria=completion_criteria,
        )

    def _compile_subtasks(self, verbs: tuple[OperationalVerb, ...]) -> tuple[TaskSubtask, ...]:
        """Group requested verbs into ordered layer subtasks."""

        grouped: dict[int, list[OperationalVerb]] = {}
        for verb in verbs:
            grouped.setdefault(verb.layer_order, []).append(verb)
        subtasks: list[TaskSubtask] = []
        previous_subtask: str | None = None
        for index, layer_order in enumerate(sorted(grouped), start=1):
            layer_verbs = tuple(grouped[layer_order])
            layer_name = layer_verbs[0].layer.value
            subtask_id = f"s{index}"
            subtasks.append(
                TaskSubtask(
                    subtask_id=subtask_id,
                    title=layer_name,
                    description=(
                        f"Execute {', '.join(verb.verb for verb in layer_verbs)} in {layer_name}."
                    ),
                    completion_criteria=tuple(
                        f"{verb.verb} emitted its {verb.semantic_function} artifact"
                        for verb in layer_verbs
                    ),
                    required_capabilities=tuple(verb.verb for verb in layer_verbs),
                    depends_on=(previous_subtask,) if previous_subtask else (),
                )
            )
            previous_subtask = subtask_id
        return tuple(subtasks)

    def _default_memory_writes(self, verbs: tuple[OperationalVerb, ...]) -> tuple[str, ...]:
        """Derive default memory writes from the requested verbs."""

        writes = ["EP:execution-trace"]
        destinations = {
            destination
            for verb in verbs
            for destination in verb.default_promotion_route.destinations
        }
        for tier in sorted(destinations, key=lambda item: item.value):
            if tier == MemoryTier.SEMANTIC:
                writes.append("SM:semantic-catalog")
            elif tier == MemoryTier.PROCEDURAL:
                writes.append("PR:procedure-playbook")
            elif tier == MemoryTier.POLICY:
                writes.append("PM:policy-decision")
        return _ordered_unique(writes)

    def _default_tool_needs(self, verbs: tuple[OperationalVerb, ...]) -> tuple[str, ...]:
        """Derive tool requirements from the touched layers."""

        tool_needs = ["schema-check"]
        for verb in verbs:
            if verb.layer.slug == "advanced-graph-native-agentic-specific-layer":
                tool_needs.append("graph-memory")
            if verb.layer.slug == "evaluation-verification-layer":
                tool_needs.append("validator")
            if verb.layer.slug == "output-delivery-layer":
                tool_needs.append("artifact-writer")
        return _ordered_unique(tool_needs)

    def _default_validation_gates(self, verbs: tuple[OperationalVerb, ...]) -> tuple[str, ...]:
        """Derive validation gates from the touched layers."""

        gates = ["schema-validation", "ontology-consistency"]
        if any(verb.layer.slug == "evaluation-verification-layer" for verb in verbs):
            gates.append("evidence-audit")
        if any(verb.layer.slug == "advanced-graph-native-agentic-specific-layer" for verb in verbs):
            gates.append("graph-integrity")
        return _ordered_unique(gates)

    def _default_risks(self, verbs: tuple[OperationalVerb, ...]) -> tuple[str, ...]:
        """Derive default risk conditions from the touched layers."""

        risks = ["taskir-bypass", "unowned-memory-write"]
        if any(verb.primary_memory_tier == MemoryTier.SEMANTIC for verb in verbs):
            risks.append("semantic-procedural-drift")
        if any(verb.layer.slug == "advanced-graph-native-agentic-specific-layer" for verb in verbs):
            risks.append("untyped-semantic-edge")
        return _ordered_unique(risks)
