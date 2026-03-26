"""Load packaged ontology artifacts."""

from __future__ import annotations

import json
from functools import lru_cache
from importlib import resources

from latent_english.ontology.models import OperationalOntology


@lru_cache(maxsize=1)
def load_ontology() -> OperationalOntology:
    """Load the packaged operational ontology JSON."""

    payload = json.loads(
        resources.files("latent_english.data")
        .joinpath("operational_ontology.json")
        .read_text(encoding="utf-8")
    )
    return OperationalOntology.from_dict(payload)
