"""TaskIR models and serialization helpers."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TaskSubtask:
    """A compiled subtask in TaskIR."""

    subtask_id: str
    title: str
    completion_criteria: tuple[str, ...]
    required_capabilities: tuple[str, ...]
    description: str | None = None
    depends_on: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, object]:
        """Serialize the subtask to a schema-compatible dictionary."""

        payload: dict[str, object] = {
            "subtask_id": self.subtask_id,
            "title": self.title,
            "completion_criteria": list(self.completion_criteria),
            "required_capabilities": list(self.required_capabilities),
        }
        if self.description:
            payload["description"] = self.description
        if self.depends_on:
            payload["depends_on"] = list(self.depends_on)
        return payload


@dataclass(frozen=True)
class DependencyEdge:
    """A dependency edge between subtasks."""

    from_subtask: str
    to_subtask: str

    def to_dict(self) -> dict[str, str]:
        """Serialize the dependency edge to a schema-compatible dictionary."""

        return {"from": self.from_subtask, "to": self.to_subtask}


@dataclass(frozen=True)
class TaskIR:
    """The compiled intermediate representation for a task."""

    task_id: str
    objective: str
    deliverables: tuple[str, ...]
    constraints: tuple[str, ...]
    quality_bar: str
    domain_tags: tuple[str, ...]
    subtasks: tuple[TaskSubtask, ...]
    dependency_graph: tuple[DependencyEdge, ...]
    required_capabilities: tuple[str, ...]
    memory_reads: tuple[str, ...]
    memory_writes: tuple[str, ...]
    tool_needs: tuple[str, ...]
    validation_gates: tuple[str, ...]
    risk_conditions: tuple[str, ...]
    fallback_conditions: tuple[str, ...]
    completion_criteria: tuple[str, ...]

    def to_dict(self) -> dict[str, object]:
        """Serialize TaskIR into the bundled JSON Schema shape."""

        return {
            "task_id": self.task_id,
            "objective": self.objective,
            "deliverables": list(self.deliverables),
            "constraints": list(self.constraints),
            "quality_bar": self.quality_bar,
            "domain_tags": list(self.domain_tags),
            "subtasks": [item.to_dict() for item in self.subtasks],
            "dependency_graph": [item.to_dict() for item in self.dependency_graph],
            "required_capabilities": list(self.required_capabilities),
            "memory_reads": list(self.memory_reads),
            "memory_writes": list(self.memory_writes),
            "tool_needs": list(self.tool_needs),
            "validation_gates": list(self.validation_gates),
            "risk_conditions": list(self.risk_conditions),
            "fallback_conditions": list(self.fallback_conditions),
            "completion_criteria": list(self.completion_criteria),
        }
