"""Event, artifact, and interaction records for SCW execution."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class TraceEvent:
    """A deterministic SCW trace event."""

    event: str
    timestamp: str
    agent_id: str
    scw_id: str
    tool_call: str
    artifact_hash: str
    payload: dict[str, object] = field(default_factory=dict)

    def to_dict(self) -> dict[str, object]:
        """Serialize the trace event."""

        return {
            "event": self.event,
            "timestamp": self.timestamp,
            "agent_id": self.agent_id,
            "scw_id": self.scw_id,
            "tool_call": self.tool_call,
            "artifact_hash": self.artifact_hash,
            "payload": self.payload,
        }


@dataclass(frozen=True)
class ToolInvocationLog:
    """A brokered MCP tool invocation log."""

    tool_call_id: str
    mcp_id: str
    action: str
    actor: str
    scw_id: str
    status: str
    request_hash: str
    response_hash: str

    def to_dict(self) -> dict[str, str]:
        """Serialize the tool log."""

        return {
            "tool_call_id": self.tool_call_id,
            "mcp_id": self.mcp_id,
            "action": self.action,
            "actor": self.actor,
            "scw_id": self.scw_id,
            "status": self.status,
            "request_hash": self.request_hash,
            "response_hash": self.response_hash,
        }


@dataclass(frozen=True)
class AgentInteraction:
    """A directed interaction in the agent graph."""

    source_role: str
    target_role: str
    artifact: str

    def to_dict(self) -> dict[str, str]:
        """Serialize the interaction edge."""

        return {
            "source_role": self.source_role,
            "target_role": self.target_role,
            "artifact": self.artifact,
        }


@dataclass(frozen=True)
class ExecutionArtifact:
    """A typed artifact emitted by SCW execution."""

    name: str
    media_type: str
    content: str
    sha256: str

    def to_dict(self) -> dict[str, str]:
        """Serialize the artifact metadata."""

        return {
            "name": self.name,
            "media_type": self.media_type,
            "content": self.content,
            "sha256": self.sha256,
        }
