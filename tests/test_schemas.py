"""Schema-validation tests for checked-in artifacts."""

from __future__ import annotations

import json
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]


def _load_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def _validator(schema_name: str) -> Draft202012Validator:
    schema = _load_json(ROOT / "schemas" / schema_name)
    return Draft202012Validator(schema)


def test_schema_examples_validate() -> None:
    """All bundled example artifacts validate against their schemas."""

    _validator("task_ir.schema.json").validate(
        _load_json(ROOT / "catalog" / "task-ir.example.json")
    )
    _validator("activation_plan.schema.json").validate(
        _load_json(ROOT / "catalog" / "activation-plan.example.json")
    )
    _validator("adaptation_plan.schema.json").validate(
        _load_json(ROOT / "catalog" / "adaptation-plan.example.json")
    )
    _validator("scw_manifest.schema.json").validate(
        _load_json(ROOT / "catalog" / "scw-manifest.example.json")
    )
    _validator("memory_write.schema.json").validate(
        _load_json(ROOT / "catalog" / "memory-write.example.json")
    )
    _validator("mcp_server_manifest.schema.json").validate(
        _load_json(ROOT / "catalog" / "broker-mcp-manifest.json")
    )
    specialization_schema = _validator("specialization_pack.schema.json")
    for item in _load_json(ROOT / "catalog" / "specialization-pack-catalog.json")[
        "specialization_packs"
    ]:
        specialization_schema.validate(item)


def test_operational_ontology_validates() -> None:
    """The packaged ontology matches the dedicated ontology schema."""

    _validator("operational_ontology.schema.json").validate(
        _load_json(ROOT / "src" / "latent_english" / "data" / "operational_ontology.json")
    )
