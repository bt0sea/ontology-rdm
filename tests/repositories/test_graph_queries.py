from pathlib import Path
from unittest.mock import Mock

import pytest

from app.models.entities import CodingTask
from app.ontology.registry import OntologyRegistry, UnknownOntologyTerm
from app.repositories.graph import Neo4jGraphRepository


@pytest.fixture(scope="module")
def repository() -> Neo4jGraphRepository:
    return Neo4jGraphRepository(OntologyRegistry.load(Path("ontology/domain.ttl")))


def test_create_query_uses_only_registry_terms(repository: Neo4jGraphRepository) -> None:
    query, params = repository.build_create(CodingTask(ontologyId="T-1", name="Task", plannedHours=8))

    assert "`OntologyEntity`" in query
    assert "`DevelopmentTask`" in query
    assert "`CodingTask`" in query
    assert "$properties" in query
    assert "T-1" not in query
    assert params["properties"]["ontologyId"] == "T-1"
    assert params["properties"]["plannedHours"] == 8
    assert "ontologyClass" not in params["properties"]


def test_link_query_parameterizes_entity_ids(repository: Neo4jGraphRepository) -> None:
    query, params = repository.build_link("T-1", "primaryAssignedTo", "P-1")

    assert "`primaryAssignedTo`" in query
    assert "T-1" not in query
    assert "P-1" not in query
    assert params == {"subject_id": "T-1", "object_id": "P-1"}


def test_unknown_relationship_is_rejected(repository: Neo4jGraphRepository) -> None:
    with pytest.raises(UnknownOntologyTerm):
        repository.build_link("T-1", "MADE_UP", "P-1")


def test_patch_rejects_unknown_data_properties(repository: Neo4jGraphRepository) -> None:
    with pytest.raises(UnknownOntologyTerm):
        repository.build_patch("T-1", {"secretSqlColumn": "x"})


def test_workload_query_converts_datetime_windows_to_dates(
    repository: Neo4jGraphRepository,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    run = Mock(return_value=[])
    monkeypatch.setattr(repository, "_run", run)

    repository.personnel_workload(
        "P-1",
        "2026-07-14T00:00:00+00:00",
        "2026-07-20T00:00:00+00:00",
    )

    query = run.call_args.args[0]
    assert "date(datetime($window_start))" in query
    assert "date(datetime($window_end))" in query
