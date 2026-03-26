"""Command-line entry point for LatentEnglish."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from latent_english.api.service import RuntimeService
from latent_english.core.compiler import TaskRequest


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI parser."""

    parser = argparse.ArgumentParser(prog="latent-english")
    run_parser = parser.add_subparsers(dest="command", required=True).add_parser("run")
    run_parser.add_argument("--request-file", type=Path, required=True)
    run_parser.add_argument("--output-dir", type=Path, required=True)
    run_parser.add_argument("--insufficiency", action="append", default=[])
    run_parser.add_argument("--desired-tool", action="append", default=[])
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the LatentEnglish CLI."""

    args = build_parser().parse_args(argv)
    request_payload = json.loads(args.request_file.read_text(encoding="utf-8"))
    request = TaskRequest.from_dict(request_payload)
    service = RuntimeService()
    result = service.execute_request(
        request,
        insufficiencies=tuple(args.insufficiency),
        desired_tools=tuple(args.desired_tool),
    )
    service.write_bundle(result, args.output_dir)
    print(
        json.dumps(
            {
                "scw_id": result.manifest.scw_id,
                "output_dir": str(args.output_dir),
                "roles": list(result.manifest.active_core_roles),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0
