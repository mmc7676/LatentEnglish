"""Reproducible sandbox descriptors for SCW execution."""

from __future__ import annotations

from dataclasses import dataclass

from latent_english.observability.trace import stable_hash


@dataclass(frozen=True)
class SandboxContext:
    """A reproducible sandbox descriptor."""

    sandbox_id: str
    scw_id: str
    working_directory: str
    allowed_tools: tuple[str, ...]
    reproducible_state: str

    def to_dict(self) -> dict[str, object]:
        """Serialize the sandbox descriptor."""

        return {
            "sandbox_id": self.sandbox_id,
            "scw_id": self.scw_id,
            "working_directory": self.working_directory,
            "allowed_tools": list(self.allowed_tools),
            "reproducible_state": self.reproducible_state,
        }


class SandboxRuntime:
    """Build reproducible sandbox contexts."""

    def mount(self, task_id: str, scw_id: str, allowed_tools: tuple[str, ...]) -> SandboxContext:
        """Create a stable sandbox context."""

        reproducible_state = stable_hash(
            {"task_id": task_id, "scw_id": scw_id, "allowed_tools": list(allowed_tools)}
        )
        return SandboxContext(
            sandbox_id=f"sandbox-{task_id}",
            scw_id=scw_id,
            working_directory="workspace://latent-english",
            allowed_tools=allowed_tools,
            reproducible_state=reproducible_state,
        )
