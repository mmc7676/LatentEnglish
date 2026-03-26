"""Tests for adaptive routing and SCW execution."""

from __future__ import annotations

import json
from pathlib import Path

from latent_english.api.service import RuntimeService
from latent_english.core.binder import CoreBinder
from latent_english.core.compiler import TaskCompiler, TaskRequest
from latent_english.core.router import AdaptiveRouter
from latent_english.ontology.models import MemoryTier
from latent_english.scw.replay import ReplayEngine

ROOT = Path(__file__).resolve().parents[1]


def _load_request() -> TaskRequest:
    payload = json.loads(
        (ROOT / "examples" / "publish-runtime.request.json").read_text(encoding="utf-8")
    )
    return TaskRequest.from_dict(payload)


def test_router_prefers_specialization_packs_over_ephemeral_roles() -> None:
    """Known insufficiencies should mount packs before creating ephemeral roles."""

    request = _load_request()
    task_ir = TaskCompiler().compile(request)
    activation_plan = CoreBinder().bind(task_ir)
    adaptation_plan = AdaptiveRouter().route(
        task_ir,
        activation_plan,
        insufficiencies=("graph-memory", "json-schema"),
        desired_tools=("sandbox",),
    )
    overlay_ids = {binding.specialization_id for binding in adaptation_plan.overlay_bindings}
    assert "memory-graph-ops-pack" in overlay_ids
    assert "schema-contracts-pack" in overlay_ids
    assert not adaptation_plan.ephemeral_roles
    assert "scw_runtime_mcp" in adaptation_plan.mcp_attachments


def test_runtime_emits_replayable_scw_bundle() -> None:
    """A full execution yields deterministic traces, writes, and artifacts."""

    request = _load_request()
    result = RuntimeService().execute_request(
        request,
        insufficiencies=("graph-memory", "json-schema"),
        desired_tools=("sandbox",),
    )
    assert result.manifest.scw_id == "scw-publish-latent-english-runtime"
    assert result.execution_trace[0].event == "activation"
    assert result.tool_invocation_log
    assert any(write.tier == MemoryTier.SEMANTIC for write in result.memory_writes)
    assert ReplayEngine().replay(result).deterministic
