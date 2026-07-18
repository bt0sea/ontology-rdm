from pathlib import Path

import pytest

from app.ontology.registry import OntologyRegistry, UnknownOntologyTerm


@pytest.fixture(scope="module")
def registry() -> OntologyRegistry:
    return OntologyRegistry.load(Path("ontology/domain.ttl"))


def test_registry_resolves_declared_terms(registry: OntologyRegistry) -> None:
    coding_task = registry.class_term("CodingTask")
    assert coding_task.parents == ("DevelopmentTask",)
    assert coding_task.top_class == "DevelopmentTask"

    planned_hours = registry.data_property("plannedHours")
    assert planned_hours.python_type is float
    assert planned_hours.minimum == 0.0

    relation = registry.object_property("primaryAssignedTo")
    assert relation.domain == "DevelopmentTask"
    assert relation.range == "ResearchPersonnel"
    assert relation.inverse == "primaryResponsibleFor"
    assert relation.functional is True


def test_registry_exposes_business_classes_and_rules(registry: OntologyRegistry) -> None:
    assert "OntologyEntity" not in registry.business_class_names
    assert "Developer" in registry.business_class_names
    assert len(registry.rules) == 10
    assert registry.rule("RDM-R001").mapping_key == "weekly_overload"
    assert registry.rule("RDM-R001").threshold == 40.0
    assert registry.rule("RDM-R001").window_days == 7


def test_registry_rejects_unknown_terms(registry: OntologyRegistry) -> None:
    with pytest.raises(UnknownOntologyTerm):
        registry.object_property("OWNS_RANDOM_THING")

    with pytest.raises(UnknownOntologyTerm):
        registry.class_term("SpreadsheetRow")


def test_registry_collections_are_read_only(registry: OntologyRegistry) -> None:
    with pytest.raises(TypeError):
        registry.classes["MadeUp"] = registry.class_term("Project")  # type: ignore[index]
