from pathlib import Path

import pytest

from app.models.entities import ENTITY_MODEL_BY_CLASS, Project
from app.ontology.registry import OntologyRegistry
from app.startup import validate_runtime_contract


def test_runtime_contract_accepts_complete_model_and_rule_mapping() -> None:
    registry = OntologyRegistry.load(Path("ontology/domain.ttl"))
    validate_runtime_contract(registry)


def test_runtime_contract_rejects_missing_models() -> None:
    registry = OntologyRegistry.load(Path("ontology/domain.ttl"))

    with pytest.raises(RuntimeError, match="model coverage"):
        validate_runtime_contract(registry, model_map={"Project": Project})


def test_runtime_contract_uses_exact_model_map_by_default() -> None:
    registry = OntologyRegistry.load(Path("ontology/domain.ttl"))
    assert set(ENTITY_MODEL_BY_CLASS) == registry.business_class_names
