"""Brokered MCP access with deterministic tool-call logging."""

from __future__ import annotations

from latent_english.mcp.manifests import MCPServerManifest, load_default_mcp_manifests
from latent_english.observability.events import ToolInvocationLog
from latent_english.observability.trace import stable_hash


class BrokeredMCP:
    """A typed broker for MCP access."""

    def __init__(self, manifests: tuple[MCPServerManifest, ...] | None = None) -> None:
        """Create the broker."""

        loaded = manifests or load_default_mcp_manifests()
        self._manifests = {manifest.mcp_id: manifest for manifest in loaded}

    @property
    def manifests(self) -> tuple[MCPServerManifest, ...]:
        """Return the registered manifests."""

        return tuple(self._manifests.values())

    def invoke(
        self,
        mcp_id: str,
        action: str,
        actor: str,
        scw_id: str,
        payload: dict[str, object],
    ) -> ToolInvocationLog:
        """Invoke an MCP endpoint through the broker."""

        manifest = self._manifests[mcp_id]
        if not self._is_allowed(manifest, action):
            raise PermissionError(f"{action} is not permitted on {mcp_id}")
        request_hash = stable_hash(payload)
        response_hash = stable_hash({"mcp_id": mcp_id, "action": action, "scw_id": scw_id})
        return ToolInvocationLog(
            tool_call_id=f"{scw_id}:{mcp_id}:{action}",
            mcp_id=mcp_id,
            action=action,
            actor=actor,
            scw_id=scw_id,
            status="ok",
            request_hash=request_hash,
            response_hash=response_hash,
        )

    def _is_allowed(self, manifest: MCPServerManifest, action: str) -> bool:
        """Check whether an action is allowed by a manifest."""

        allowed = (
            set(manifest.permissions.read)
            | set(manifest.permissions.write)
            | set(manifest.permissions.execute)
        )
        return action in allowed
