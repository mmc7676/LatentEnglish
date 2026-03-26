"""High-level runtime service orchestration."""

from __future__ import annotations

import json
from pathlib import Path

from latent_english.core.binder import CoreBinder
from latent_english.core.compiler import TaskCompiler, TaskRequest
from latent_english.core.router import AdaptiveRouter
from latent_english.scw.replay import ReplayEngine
from latent_english.scw.runtime import SCWExecutionResult, SCWRuntime


class RuntimeService:
    """Compile, bind, adapt, execute, and export LatentEnglish tasks."""

    def __init__(self) -> None:
        """Create the runtime service."""

        self._compiler = TaskCompiler()
        self._binder = CoreBinder()
        self._router = AdaptiveRouter()
        self._runtime = SCWRuntime()
        self._replay = ReplayEngine()

    def execute_request(
        self,
        request: TaskRequest,
        insufficiencies: tuple[str, ...] = (),
        desired_tools: tuple[str, ...] = (),
    ) -> SCWExecutionResult:
        """Execute a request end to end."""

        task_ir = self._compiler.compile(request)
        activation_plan = self._binder.bind(task_ir)
        adaptation_plan = self._router.route(
            task_ir, activation_plan, insufficiencies, desired_tools
        )
        return self._runtime.run(task_ir, activation_plan, adaptation_plan)

    def write_bundle(self, result: SCWExecutionResult, output_dir: Path) -> None:
        """Write a full execution bundle to disk."""

        output_dir.mkdir(parents=True, exist_ok=True)
        artifact_map = {
            "task_ir.json": result.task_ir.to_dict(),
            "activation_plan.json": result.activation_plan.to_dict(),
            "adaptation_plan.json": result.adaptation_plan.to_dict(),
            "scw_manifest.json": result.manifest.to_dict(),
            "sandbox.json": result.sandbox.to_dict(),
            "agent_interaction_graph.json": [
                item.to_dict() for item in result.agent_interaction_graph
            ],
            "execution_trace.json": [item.to_dict() for item in result.execution_trace],
            "tool_invocation_log.json": [item.to_dict() for item in result.tool_invocation_log],
            "memory_writes.json": [item.to_dict() for item in result.memory_writes],
            "replay_report.json": self._replay.replay(result).to_dict(),
        }
        for file_name, payload in artifact_map.items():
            (output_dir / file_name).write_text(
                json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8"
            )
        for artifact in result.artifacts:
            (output_dir / artifact.name).write_text(artifact.content, encoding="utf-8")
