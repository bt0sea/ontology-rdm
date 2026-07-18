from unittest.mock import Mock

from fastapi.testclient import TestClient

from app.main import create_app


def test_work_log_submission_uses_artifact_service() -> None:
    service = Mock()
    service.submit_work_log.return_value = {
        "ontologyClass": "WorkLog",
        "ontologyId": "WL-1",
        "name": "coding",
        "loggedHours": 6,
        "workDate": "2026-07-17",
    }
    client = TestClient(create_app(run_lifespan=False, artifact_service=service))

    response = client.post(
        "/v1/work-logs",
        json={
            "workLog": {
                "ontologyClass": "WorkLog",
                "ontologyId": "WL-1",
                "name": "coding",
                "loggedHours": 6,
                "workDate": "2026-07-17",
            },
            "personId": "P-1",
            "taskId": "T-1",
            "projectId": "PRJ-1",
        },
        headers={"Idempotency-Key": "worklog-1"},
    )

    assert response.status_code == 201
    assert response.json()["ontologyClass"] == "WorkLog"
