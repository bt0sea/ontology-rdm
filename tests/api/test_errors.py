from unittest.mock import Mock

from fastapi.testclient import TestClient

from app.main import create_app


def test_request_validation_uses_ontology_error_shape() -> None:
    service = Mock()
    client = TestClient(create_app(run_lifespan=False, resource_service=service))

    response = client.post(
        "/v1/tasks",
        json={"ontologyClass": "CodingTask", "name": "missing id"},
        headers={"Idempotency-Key": "key-1"},
    )

    assert response.status_code == 422
    body = response.json()
    assert body["code"] == "REQUEST_VALIDATION_ERROR"
    assert set(body) == {"code", "message", "ontologyTerm", "axiomOrRuleId", "details"}


def test_uninitialized_service_is_503() -> None:
    client = TestClient(create_app(run_lifespan=False))

    response = client.get("/v1/tasks")

    assert response.status_code == 503
    assert response.json()["code"] == "STORAGE_UNAVAILABLE"
