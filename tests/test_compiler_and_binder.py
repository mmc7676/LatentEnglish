"""Tests for TaskIR compilation and core-role binding."""

from __future__ import annotations

import json
from pathlib import Path

from latent_english.core.binder import CoreBinder
from latent_english.core.compiler import TaskCompiler, TaskRequest

ROOT = Path(__file__).resolve().parents[1]


def test_compiler_builds_layered_task_ir() -> None:
    """The compiler groups requested verbs into ordered layer subtasks."""

    payload = json.loads(
        (ROOT / "examples" / "publish-runtime.request.json").read_text(encoding="utf-8")
    )
    request = TaskRequest.from_dict(payload)
    task_ir = TaskCompiler().compile(request)
    assert task_ir.task_id == "publish-latent-english-runtime"
    assert task_ir.subtasks[0].title == "Ingestion / Acquisition Layer"
    assert task_ir.subtasks[-1].title == "Advanced Graph-native / Agentic-specific Layer"
    assert "SM:semantic-edge-network" in task_ir.memory_writes


def test_binder_selects_minimum_sufficient_roles_from_zero() -> None:
    """The binder starts from zero active roles and only activates needed roles."""

    request = TaskRequest(
        request_id="fetch-only-demo",
        objective="Fetch a single artifact and emit an episodic trace.",
        requested_verbs=("FETCH",),
        deliverables=("artifact",),
        memory_writes=("EP:trace",),
    )
    task_ir = TaskCompiler().compile(request)
    activation_plan = CoreBinder().bind(task_ir)
    role_ids = activation_plan.execution_order
    assert role_ids == (
        "maxey0_orchestrator",
        "maxey1_intake_classifier",
        "maxey4_episodic_encoder",
        "maxey9_evidence_conflict_auditor",
    )
    assert "maxey3_retrieval_router" not in role_ids
    assert "maxey8_graph_linker" not in role_ids
