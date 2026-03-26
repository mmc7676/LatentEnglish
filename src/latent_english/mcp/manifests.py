"""MCP server manifests used by the runtime."""

from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from importlib import resources
from typing import Any


@dataclass(frozen=True)
class MCPPermissionSet:
    """Permissions declared by an MCP server."""

    read: tuple[str, ...]
    write: tuple[str, ...]
    execute: tuple[str, ...]


@dataclass(frozen=True)
class MCPEndpoint:
    """An MCP endpoint declaration."""

    name: str
    kind: str
    path: str


@dataclass(frozen=True)
class MCPServerManifest:
    """The manifest for a brokered MCP server."""

    mcp_id: str
    purpose: str
    provides: tuple[str, ...]
    contract_version: str
    requires_auth: bool
    permissions: MCPPermissionSet
    compatibility: tuple[str, ...]
    endpoints: tuple[MCPEndpoint, ...]

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> MCPServerManifest:
        """Build a manifest from JSON."""

        permissions = payload["permissions"]
        return cls(
            mcp_id=str(payload["mcp_id"]),
            purpose=str(payload["purpose"]),
            provides=tuple(str(item) for item in payload["provides"]),
            contract_version=str(payload["contract_version"]),
            requires_auth=bool(payload["requires_auth"]),
            permissions=MCPPermissionSet(
                read=tuple(str(item) for item in permissions["read"]),
                write=tuple(str(item) for item in permissions["write"]),
                execute=tuple(str(item) for item in permissions["execute"]),
            ),
            compatibility=tuple(str(item) for item in payload.get("compatibility", [])),
            endpoints=tuple(
                MCPEndpoint(
                    name=str(item["name"]),
                    kind=str(item["kind"]),
                    path=str(item.get("path", "")),
                )
                for item in payload.get("endpoints", [])
            ),
        )

    def to_dict(self) -> dict[str, object]:
        """Serialize to schema shape."""

        return {
            "mcp_id": self.mcp_id,
            "purpose": self.purpose,
            "provides": list(self.provides),
            "contract_version": self.contract_version,
            "requires_auth": self.requires_auth,
            "permissions": {
                "read": list(self.permissions.read),
                "write": list(self.permissions.write),
                "execute": list(self.permissions.execute),
            },
            "compatibility": list(self.compatibility),
            "endpoints": [
                {"name": endpoint.name, "kind": endpoint.kind, "path": endpoint.path}
                for endpoint in self.endpoints
            ],
        }


@lru_cache(maxsize=1)
def load_default_mcp_manifests() -> tuple[MCPServerManifest, ...]:
    """Load the broker manifest and synthesize the default supporting MCP servers."""

    broker_payload = json.loads(
        resources.files("latent_english.data")
        .joinpath("broker-mcp-manifest.json")
        .read_text(encoding="utf-8")
    )
    payloads = (
        broker_payload,
        {
            "mcp_id": "tool_mcp",
            "purpose": "Broker controlled execution tools.",
            "provides": ["tool-routing", "filesystem", "artifact-write"],
            "contract_version": "1.0.0",
            "requires_auth": True,
            "permissions": {
                "read": ["workspace"],
                "write": ["artifacts"],
                "execute": ["tool-routing"],
            },
            "compatibility": ["broker_mcp"],
            "endpoints": [{"name": "tool-routing", "kind": "rpc", "path": "/tool-routing"}],
        },
        {
            "mcp_id": "memory_mcp",
            "purpose": "Typed graph and tiered memory access.",
            "provides": ["query-memory", "write-memory", "graph-links"],
            "contract_version": "1.0.0",
            "requires_auth": True,
            "permissions": {
                "read": ["memory", "graph"],
                "write": ["memory", "graph"],
                "execute": ["query-memory", "write-memory"],
            },
            "compatibility": ["broker_mcp"],
            "endpoints": [{"name": "query-memory", "kind": "rpc", "path": "/query-memory"}],
        },
        {
            "mcp_id": "validator_mcp",
            "purpose": "Schema and evidence validation.",
            "provides": ["run-validator", "schema-check", "evidence-audit"],
            "contract_version": "1.0.0",
            "requires_auth": True,
            "permissions": {
                "read": ["schemas"],
                "write": ["reports"],
                "execute": ["run-validator", "schema-check"],
            },
            "compatibility": ["broker_mcp"],
            "endpoints": [{"name": "run-validator", "kind": "rpc", "path": "/run-validator"}],
        },
        {
            "mcp_id": "scw_runtime_mcp",
            "purpose": "SCW lifecycle control and sandbox mounting.",
            "provides": ["mount-scw", "close-scw", "replay-scw"],
            "contract_version": "1.0.0",
            "requires_auth": True,
            "permissions": {
                "read": ["scw-manifest", "trace-log"],
                "write": ["scw-state"],
                "execute": ["mount-scw", "close-scw", "replay-scw"],
            },
            "compatibility": ["broker_mcp"],
            "endpoints": [{"name": "mount-scw", "kind": "rpc", "path": "/mount-scw"}],
        },
    )
    return tuple(MCPServerManifest.from_dict(payload) for payload in payloads)
