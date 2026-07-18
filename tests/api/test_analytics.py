from unittest.mock import Mock

from fastapi.testclient import TestClient

from app.main import create_app


def test_analytics_routes_return_graph_aggregates() -> None:
    service = Mock()
    service.personnel_workload.return_value = {
        "personnelId": "P-1",
        "windowStart": "2026-07-14T00:00:00Z",
        "windowEnd": "2026-07-20T00:00:00Z",
        "loggedHours": 40,
        "activeTaskCount": 2,
        "activePrimaryTaskCount": 1,
        "overloaded": False,
    }
    service.personnel_trace.return_value = {"personnelId": "P-1"}
    service.personnel_efficiency.return_value = {"personnelId": "P-1", "codeLines": 100}
    service.project_progress.return_value = {"projectId": "PRJ-1", "completionPercentage": 50}
    service.task_risks.return_value = []
    service.inference_warnings.return_value = []
    client = TestClient(create_app(run_lifespan=False, analytics_service=service))

    assert client.get("/v1/analytics/personnel/P-1/workload").status_code == 200
    assert client.get("/v1/analytics/personnel/P-1/trace").status_code == 200
    assert client.get("/v1/analytics/personnel/P-1/efficiency").status_code == 200
    assert client.get("/v1/analytics/projects/PRJ-1/progress").status_code == 200
    assert client.get("/v1/analytics/tasks/risks").status_code == 200
    assert client.get("/v1/inference/warnings").status_code == 200
