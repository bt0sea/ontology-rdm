from unittest.mock import Mock

from fastapi.testclient import TestClient

from app.main import create_app


def test_artifact_metadata_create_and_file_upload() -> None:
    service = Mock()
    service.create.side_effect = lambda entity, _key: entity.model_dump(by_alias=True, mode="json")
    service.upload.return_value = {
        "ontologyClass": "CodeCommit",
        "ontologyId": "C-2",
        "name": "source.py",
        "fileHash": "abc",
    }
    client = TestClient(create_app(run_lifespan=False, artifact_service=service))

    created = client.post(
        "/v1/artifacts",
        json={"ontologyClass": "CodeCommit", "ontologyId": "C-1", "name": "commit"},
        headers={"Idempotency-Key": "artifact-1"},
    )
    assert created.status_code == 201

    uploaded = client.post(
        "/v1/artifacts/upload",
        data={
            "metadata": '{"ontologyClass":"CodeCommit","ontologyId":"C-2","name":"source.py"}',
            "personId": "P-1",
            "taskId": "T-1",
            "projectId": "PRJ-1",
        },
        files={"file": ("source.py", b"print('ok')", "text/x-python")},
        headers={"Idempotency-Key": "upload-1"},
    )
    assert uploaded.status_code == 201
    assert uploaded.json()["ontologyClass"] == "CodeCommit"


def test_artifact_crud_routes_delegate_to_service() -> None:
    service = Mock()
    service.get.return_value = {"ontologyClass": "CodeCommit", "ontologyId": "C-1", "name": "commit"}
    service.list.return_value = {"items": [], "total": 0, "offset": 0, "limit": 50}
    service.patch.return_value = service.get.return_value
    service.delete.return_value = None
    client = TestClient(create_app(run_lifespan=False, artifact_service=service))

    assert client.get("/v1/artifacts/C-1").status_code == 200
    assert client.get("/v1/artifacts").status_code == 200
    assert (
        client.patch(
            "/v1/artifacts/C-1",
            json={"properties": {"name": "new"}},
            headers={"Idempotency-Key": "patch-1"},
        ).status_code
        == 200
    )
    assert client.delete("/v1/artifacts/C-1", headers={"Idempotency-Key": "delete-1"}).status_code == 204
