"""Replay validation for deterministic SCW execution."""

from __future__ import annotations

from dataclasses import dataclass

from latent_english.observability.trace import stable_hash
from latent_english.scw.runtime import SCWExecutionResult


@dataclass(frozen=True)
class ReplayReport:
    """Replay-validation result."""

    deterministic: bool
    issues: tuple[str, ...]

    def to_dict(self) -> dict[str, object]:
        """Serialize the replay report."""

        return {"deterministic": self.deterministic, "issues": list(self.issues)}


class ReplayEngine:
    """Replay and validate a recorded SCW execution."""

    def replay(self, result: SCWExecutionResult) -> ReplayReport:
        """Check trace monotonicity and artifact hashes."""

        issues: list[str] = []
        timestamps = [event.timestamp for event in result.execution_trace]
        if timestamps != sorted(timestamps):
            issues.append("non-monotonic-trace")
        for artifact in result.artifacts:
            if stable_hash(artifact.content) != artifact.sha256:
                issues.append(f"artifact-hash-mismatch:{artifact.name}")
        return ReplayReport(deterministic=not issues, issues=tuple(issues))
