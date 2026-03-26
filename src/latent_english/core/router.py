"""Adaptive routing for specialization packs and MCP overlays."""

from __future__ import annotations

from dataclasses import dataclass

from latent_english.agents.specialization import SpecializationPack, load_specialization_packs
from latent_english.core.binder import ActivationPlan
from latent_english.core.task_ir import TaskIR


def _ordered_unique(values: list[str]) -> tuple[str, ...]:
    """Return values in stable order with duplicates removed."""

    ordered: list[str] = []
    for value in values:
        if value not in ordered:
            ordered.append(value)
    return tuple(ordered)


def _slugify(value: str) -> str:
    """Create a stable identifier fragment."""

    return value.lower().replace(" ", "-").replace("_", "-").replace("/", "-")


@dataclass(frozen=True)
class OverlayBinding:
    """A specialization pack mounted onto an active role."""

    role_id: str
    specialization_id: str

    def to_dict(self) -> dict[str, str]:
        """Serialize to schema shape."""

        return {"role_id": self.role_id, "specialization_id": self.specialization_id}


@dataclass(frozen=True)
class EphemeralRole:
    """A reversible synthetic role created only as a last resort."""

    role_id: str
    purpose: str
    capabilities: tuple[str, ...]

    def to_dict(self) -> dict[str, object]:
        """Serialize to schema shape."""

        return {
            "role_id": self.role_id,
            "purpose": self.purpose,
            "capabilities": list(self.capabilities),
        }


@dataclass(frozen=True)
class FallbackPolicy:
    """Fallback policy for unresolved insufficiencies."""

    mode: str
    conditions: tuple[str, ...]

    def to_dict(self) -> dict[str, object]:
        """Serialize to schema shape."""

        return {"mode": self.mode, "conditions": list(self.conditions)}


@dataclass(frozen=True)
class AdaptationPlan:
    """The adaptive-router output."""

    adaptation_id: str
    task_id: str
    insufficiencies: tuple[str, ...]
    overlay_bindings: tuple[OverlayBinding, ...]
    ephemeral_roles: tuple[EphemeralRole, ...]
    mcp_attachments: tuple[str, ...]
    reroute_edges: tuple[str, ...]
    fallback_policy: FallbackPolicy

    def to_dict(self) -> dict[str, object]:
        """Serialize to schema shape."""

        return {
            "adaptation_id": self.adaptation_id,
            "task_id": self.task_id,
            "insufficiencies": list(self.insufficiencies),
            "overlay_bindings": [item.to_dict() for item in self.overlay_bindings],
            "ephemeral_roles": [item.to_dict() for item in self.ephemeral_roles],
            "mcp_attachments": list(self.mcp_attachments),
            "reroute_edges": list(self.reroute_edges),
            "fallback_policy": self.fallback_policy.to_dict(),
        }


class AdaptiveRouter:
    """Mount specialization packs before synthesizing ephemeral roles."""

    def __init__(self, packs: tuple[SpecializationPack, ...] | None = None) -> None:
        """Create the router."""

        self._packs = packs or load_specialization_packs()

    def route(
        self,
        task_ir: TaskIR,
        activation_plan: ActivationPlan,
        insufficiencies: tuple[str, ...] = (),
        desired_tools: tuple[str, ...] = (),
    ) -> AdaptationPlan:
        """Produce an adaptation plan from task insufficiencies."""

        active_roles = {role.role_id for role in activation_plan.active_roles}
        overlays: list[OverlayBinding] = []
        unresolved: list[str] = []
        for insufficiency in insufficiencies:
            pack = self._select_pack(insufficiency, active_roles)
            if pack is None:
                unresolved.append(insufficiency)
                continue
            owning_role = next(
                role_id for role_id in pack.extends_core_roles if role_id in active_roles
            )
            overlays.append(
                OverlayBinding(role_id=owning_role, specialization_id=pack.specialization_id)
            )
        ephemeral_roles = tuple(
            EphemeralRole(
                role_id=f"ephemeral-{_slugify(item)}",
                purpose=f"Resolve {item} after pack routing proved insufficient.",
                capabilities=(item,),
            )
            for item in unresolved
        )
        mcp_attachments = self._derive_mcp_attachments(task_ir.tool_needs, desired_tools)
        reroute_edges = tuple(
            [f"{overlay.role_id}->{overlay.specialization_id}" for overlay in overlays]
            + [f"router->{item.role_id}" for item in ephemeral_roles]
        )
        fallback_policy = FallbackPolicy(
            mode="overlay-first" if not unresolved else "overlay-then-ephemeral",
            conditions=tuple(unresolved) if unresolved else ("none",),
        )
        return AdaptationPlan(
            adaptation_id=f"adapt-{task_ir.task_id}-v1",
            task_id=task_ir.task_id,
            insufficiencies=insufficiencies,
            overlay_bindings=tuple(overlays),
            ephemeral_roles=ephemeral_roles,
            mcp_attachments=mcp_attachments,
            reroute_edges=reroute_edges,
            fallback_policy=fallback_policy,
        )

    def _select_pack(self, insufficiency: str, active_roles: set[str]) -> SpecializationPack | None:
        """Pick the first compatible pack that serves an insufficiency."""

        for pack in self._packs:
            if not any(role_id in active_roles for role_id in pack.extends_core_roles):
                continue
            if pack.matches(insufficiency):
                return pack
        return None

    def _derive_mcp_attachments(
        self,
        tool_needs: tuple[str, ...],
        desired_tools: tuple[str, ...],
    ) -> tuple[str, ...]:
        """Route tool needs through brokered MCP attachments."""

        attachments = ["broker_mcp"]
        for tool in tool_needs + desired_tools:
            lowered = tool.lower()
            if "graph" in lowered or "memory" in lowered:
                attachments.append("memory_mcp")
            elif "validator" in lowered or "schema" in lowered:
                attachments.append("validator_mcp")
            elif "scw" in lowered or "sandbox" in lowered:
                attachments.append("scw_runtime_mcp")
            else:
                attachments.append("tool_mcp")
        return _ordered_unique(attachments)
