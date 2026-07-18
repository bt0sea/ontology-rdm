from unittest.mock import Mock

from fastapi.testclient import TestClient

from app.integrations.jira import UnsupportedJiraIssueType
from app.main import create_app


def test_git_and_jira_event_routes_delegate_to_service() -> None:
    service = Mock()
    service.process_git.return_value = {"status": "succeeded", "resultId": "git-event-1"}
    service.process_jira.return_value = {"status": "succeeded", "resultId": "jira-event-1"}
    client = TestClient(create_app(run_lifespan=False, integration_service=service))

    git_response = client.post("/v1/integrations/git/events", json={"event_id": "git-event-1"})
    jira_response = client.post("/v1/integrations/jira/events", json={"event_id": "jira-event-1"})

    assert git_response.status_code == 200
    assert jira_response.status_code == 200


def test_unknown_external_type_is_422() -> None:
    service = Mock()
    service.process_jira.side_effect = UnsupportedJiraIssueType("Spreadsheet")
    client = TestClient(create_app(run_lifespan=False, integration_service=service))

    response = client.post("/v1/integrations/jira/events", json={"event_id": "jira-event-1"})

    assert response.status_code == 422
