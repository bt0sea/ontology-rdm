from typing import Any
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def service() -> Mock:
    service = Mock()
    service.create.side_effect = lambda entity, _key: entity.model_dump(by_alias=True, mode="json")
    service.get.return_value = {"ontologyClass": "Developer", "ontologyId": "P-1", "name": "Ada"}
    service.list.return_value = {"items": [], "total": 0, "offset": 0, "limit": 50}
    service.patch.return_value = {
        "ontologyClass": "Developer",
        "ontologyId": "P-1",
        "name": "Ada Lovelace",
    }
    service.delete.return_value = None
    return service


@pytest.fixture
def client(service: Mock) -> TestClient:
    return TestClient(create_app(run_lifespan=False, resource_service=service))


@pytest.mark.parametrize(
    ("path", "payload", "ontology_class"),
    [
        ("/v1/personnel", {"ontologyClass": "Developer", "ontologyId": "P-1", "name": "Ada"}, "Developer"),
        ("/v1/projects", {"ontologyClass": "ProductProject", "ontologyId": "PRJ-1", "name": "平台"}, "ProductProject"),
        ("/v1/tasks", {"ontologyClass": "CodingTask", "ontologyId": "T-1", "name": "API"}, "CodingTask"),
    ],
)
def test_create_core_resource(
    client: TestClient,
    path: str,
    payload: dict[str, Any],
    ontology_class: str,
) -> None:
    response = client.post(path, json=payload, headers={"Idempotency-Key": "request-1"})

    assert response.status_code == 201
    assert response.json()["ontologyClass"] == ontology_class


def test_personnel_read_list_patch_and_delete(client: TestClient) -> None:
    assert client.get("/v1/personnel/P-1").status_code == 200
    assert client.get("/v1/personnel").json()["total"] == 0

    patch = client.patch(
        "/v1/personnel/P-1",
        json={"properties": {"name": "Ada Lovelace"}},
        headers={"Idempotency-Key": "patch-1"},
    )
    assert patch.status_code == 200
    assert patch.json()["name"] == "Ada Lovelace"

    deleted = client.delete("/v1/personnel/P-1", headers={"Idempotency-Key": "delete-1"})
    assert deleted.status_code == 204


def test_writes_require_idempotency_key(client: TestClient) -> None:
    response = client.post(
        "/v1/tasks",
        json={"ontologyClass": "CodingTask", "ontologyId": "T-1", "name": "API"},
    )
    assert response.status_code == 422
