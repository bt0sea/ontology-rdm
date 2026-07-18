from unittest.mock import Mock

from fastapi.testclient import TestClient

from app.core.errors import AxiomViolation
from app.main import create_app


def test_task_relationship_command_reaches_service() -> None:
    service = Mock()
    service.link.return_value = {"ontologyId": "T-1", "relationship": "dependsOn"}
    client = TestClient(create_app(run_lifespan=False, resource_service=service))

    response = client.post(
        "/v1/tasks/T-1/relationships",
        json={
            "subjectId": "T-1",
            "relationship": "dependsOn",
            "objectId": "T-0",
        },
        headers={"Idempotency-Key": "rel-1"},
    )

    assert response.status_code == 201
    service.link.assert_called_once()


def test_axiom_conflict_is_returned_as_409() -> None:
    service = Mock()
    service.link.side_effect = AxiomViolation(
        "multiple active primary tasks",
        ontology_term="primaryAssignedTo",
        axiom_or_rule_id="AXIOM-SINGLE-ACTIVE-PRIMARY",
    )
    client = TestClient(create_app(run_lifespan=False, resource_service=service))

    response = client.post(
        "/v1/tasks/T-1/relationships",
        json={
            "subjectId": "T-1",
            "relationship": "primaryAssignedTo",
            "objectId": "P-1",
        },
        headers={"Idempotency-Key": "rel-1"},
    )

    assert response.status_code == 409
    assert response.json()["axiomOrRuleId"] == "AXIOM-SINGLE-ACTIVE-PRIMARY"
