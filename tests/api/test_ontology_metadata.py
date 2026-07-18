from pathlib import Path

from fastapi.testclient import TestClient

from app.main import create_app
from app.ontology.registry import OntologyRegistry


def test_metadata_reports_ontology_contract() -> None:
    registry = OntologyRegistry.load(Path("ontology/domain.ttl"))
    client = TestClient(create_app(run_lifespan=False, registry=registry))

    response = client.get("/v1/ontology/metadata")

    assert response.status_code == 200
    body = response.json()
    assert body["topLevelClassCount"] == 7
    assert body["enabledRuleCount"] == 10
    assert body["objectPropertyCount"] >= 34


def test_metadata_exposes_frontend_catalog() -> None:
    registry = OntologyRegistry.load(Path("ontology/domain.ttl"))
    client = TestClient(create_app(run_lifespan=False, registry=registry))

    body = client.get("/v1/ontology/metadata").json()

    coding_task = next(item for item in body["classes"] if item["name"] == "CodingTask")
    primary = next(item for item in body["objectProperties"] if item["name"] == "primaryAssignedTo")
    planned_hours = next(item for item in body["dataProperties"] if item["name"] == "plannedHours")
    overload = next(item for item in body["rules"] if item["ruleId"] == "RDM-R001")
    project_item = next(item for item in body["classes"] if item["name"] == "ProjectItem")
    assert coding_task["topClass"] == "DevelopmentTask"
    assert project_item["unionMembers"] == [
        "Defect",
        "DevelopmentArtifact",
        "DevelopmentResource",
        "DevelopmentTask",
        "Milestone",
    ]
    assert primary["domain"] == "DevelopmentTask"
    assert planned_hours["minimum"] == 0
    assert overload["mappingKey"] == "weekly_overload"


def test_validate_resolves_model_fields_against_ontology() -> None:
    registry = OntologyRegistry.load(Path("ontology/domain.ttl"))
    client = TestClient(create_app(run_lifespan=False, registry=registry))

    valid = client.post(
        "/v1/ontology/validate",
        json={
            "ontologyClass": "CodingTask",
            "properties": {"ontologyId": "T-1", "name": "Task", "plannedHours": 8},
            "relationships": ["dependsOn", "assignedTo"],
        },
    )
    invalid = client.post(
        "/v1/ontology/validate",
        json={
            "ontologyClass": "CodingTask",
            "properties": {"ontologyId": "T-1", "name": "Task", "randomField": 1},
        },
    )

    assert valid.json()["valid"] is True
    assert invalid.json()["valid"] is False
    assert invalid.json()["violations"]
