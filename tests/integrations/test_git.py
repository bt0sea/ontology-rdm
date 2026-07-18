import json
from pathlib import Path

from app.integrations.git import map_git_event
from app.ontology.registry import OntologyRegistry


def load_fixture(name: str) -> dict:
    return json.loads((Path("tests/fixtures") / name).read_text())


def test_push_maps_to_declared_ontology_entities_and_relationships() -> None:
    registry = OntologyRegistry.load(Path("ontology/domain.ttl"))
    batch = map_git_event(load_fixture("git_push.json"))

    assert {entity.ontology_class for entity in batch.entities} == {
        "Developer",
        "PlatformProject",
        "SourceRepository",
        "CodeCommit",
    }
    assert any(command.relationship.value == "createdBy" for command in batch.relationships)
    for command in batch.relationships:
        registry.object_property(command.relationship.value)


def test_merge_request_maps_review_record_without_new_terms() -> None:
    batch = map_git_event(load_fixture("git_merge_request.json"))
    classes = {entity.ontology_class for entity in batch.entities}
    assert "MergeRequest" in classes
    assert "ReviewRecord" in classes
    assert classes <= {
        "Developer",
        "PlatformProject",
        "SourceRepository",
        "MergeRequest",
        "ReviewRecord",
    }
