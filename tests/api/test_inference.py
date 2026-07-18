from unittest.mock import Mock

from fastapi.testclient import TestClient

from app.main import create_app


def test_inference_endpoint_delegates_to_rule_service() -> None:
    service = Mock()
    service.run.return_value = [
        {
            "ruleId": "RDM-R003",
            "mappingKey": "overdue_task",
            "subjectId": "T-1",
            "resultClass": "TaskRiskAssessment",
            "severity": "High",
            "evidenceIds": ["T-1"],
            "evaluationWindow": "2026-07-17",
        }
    ]
    client = TestClient(create_app(run_lifespan=False, inference_service=service))

    response = client.post(
        "/v1/inference/run",
        json={"ruleIds": ["RDM-R003"], "asOf": "2026-07-17T00:00:00Z"},
    )

    assert response.status_code == 200
    assert response.json()[0]["ruleId"] == "RDM-R003"
