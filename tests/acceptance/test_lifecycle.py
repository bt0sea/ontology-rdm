import json
import os
from pathlib import Path
from uuid import uuid4

import httpx
import pytest

BASE_URL = os.getenv("TEST_API_URL")
pytestmark = [
    pytest.mark.acceptance,
    pytest.mark.skipif(not BASE_URL, reason="TEST_API_URL is required"),
]


def test_research_lifecycle_is_ontology_driven() -> None:
    suffix = uuid4().hex[:8]
    project_id = f"PRJ-{suffix}"
    person_id = f"PERSON-{suffix}"
    task_id = f"TASK-{suffix}"
    second_task_id = f"TASK2-{suffix}"

    with httpx.Client(base_url=BASE_URL, timeout=30) as client:
        assert client.get("/health").json()["status"] == "ok"

        _create(
            client,
            "/v1/projects",
            {"ontologyClass": "ProductProject", "ontologyId": project_id, "name": "Ontology"},
            f"project-{suffix}",
        )
        _create(
            client,
            "/v1/personnel",
            {"ontologyClass": "Developer", "ontologyId": person_id, "name": "Ada"},
            f"person-{suffix}",
        )
        _create(
            client,
            "/v1/tasks",
            {
                "ontologyClass": "CodingTask",
                "ontologyId": task_id,
                "name": "Ontology API",
                "taskStatus": "InProgress",
                "dueAt": "2026-07-10T00:00:00Z",
                "completionPercentage": 50,
                "plannedHours": 40,
            },
            f"task-{suffix}",
        )
        _relationship(client, task_id, "belongsToProject", project_id, f"project-rel-{suffix}")
        _relationship(client, task_id, "primaryAssignedTo", person_id, f"primary-{suffix}")

        _create(
            client,
            "/v1/tasks",
            {
                "ontologyClass": "CodingTask",
                "ontologyId": second_task_id,
                "name": "Second task",
                "taskStatus": "InProgress",
            },
            f"task2-{suffix}",
        )
        conflict = client.post(
            f"/v1/tasks/{second_task_id}/relationships",
            json={
                "subjectId": second_task_id,
                "relationship": "primaryAssignedTo",
                "objectId": person_id,
            },
            headers={"Idempotency-Key": f"primary2-{suffix}"},
        )
        assert conflict.status_code == 409
        assert conflict.json()["axiomOrRuleId"] == "AXIOM-SINGLE-ACTIVE-PRIMARY"

        for index, (work_date, hours) in enumerate([("2026-07-14", 24), ("2026-07-15", 20)]):
            response = client.post(
                "/v1/work-logs",
                json={
                    "workLog": {
                        "ontologyClass": "WorkLog",
                        "ontologyId": f"WL-{suffix}-{index}",
                        "name": "coding",
                        "loggedHours": hours,
                        "workDate": work_date,
                    },
                    "personId": person_id,
                    "taskId": task_id,
                    "projectId": project_id,
                },
                headers={"Idempotency-Key": f"worklog-{suffix}-{index}"},
            )
            assert response.status_code == 201, response.text

        upload = client.post(
            "/v1/artifacts/upload",
            data={
                "metadata": json.dumps(
                    {
                        "ontologyClass": "CodeCommit",
                        "ontologyId": f"COMMIT-{suffix}",
                        "name": "service.py",
                        "codeCoveragePercentage": 60,
                        "codeLines": 120,
                    }
                ),
                "personId": person_id,
                "taskId": task_id,
                "projectId": project_id,
            },
            files={"file": ("service.py", b"print('ontology')\n", "text/x-python")},
            headers={"Idempotency-Key": f"upload-{suffix}"},
        )
        assert upload.status_code == 201, upload.text
        assert len(upload.json()["fileHash"]) == 64

        trace = client.get(f"/v1/analytics/personnel/{person_id}/trace")
        assert trace.status_code == 200, trace.text
        assert trace.json()["tasks"]
        assert trace.json()["workLogs"]

        inference = client.post(
            "/v1/inference/run",
            json={
                "ruleIds": ["RDM-R001", "RDM-R003", "RDM-R006"],
                "scopeIds": [person_id, task_id, f"COMMIT-{suffix}"],
                "asOf": "2026-07-17T00:00:00Z",
                "persist": True,
            },
        )
        assert inference.status_code == 200, inference.text
        assert {item["ruleId"] for item in inference.json()} == {
            "RDM-R001",
            "RDM-R003",
            "RDM-R006",
        }

        workload = client.get(
            f"/v1/analytics/personnel/{person_id}/workload",
            params={"windowStart": "2026-07-14T00:00:00Z", "windowEnd": "2026-07-20T00:00:00Z"},
        )
        assert workload.status_code == 200
        assert workload.json()["loggedHours"] == 44

        jira_payload = json.loads(Path("tests/fixtures/jira_issue.json").read_text())
        git_payload = json.loads(Path("tests/fixtures/git_push.json").read_text())
        jira_payload["event_id"] = f"jira-{suffix}"
        jira_payload["issue"]["key"] = f"RDM-{suffix}"
        git_payload["event_id"] = f"git-{suffix}"
        git_payload["commits"][0]["task_id"] = f"RDM-{suffix}"
        assert client.post("/v1/integrations/jira/events", json=jira_payload).status_code == 200
        assert client.post("/v1/integrations/git/events", json=git_payload).status_code == 200
        duplicate = client.post("/v1/integrations/git/events", json=git_payload)
        assert duplicate.status_code == 200
        assert duplicate.json()["idempotent"] is True


def _create(client: httpx.Client, path: str, payload: dict, key: str) -> None:
    response = client.post(path, json=payload, headers={"Idempotency-Key": key})
    assert response.status_code == 201, response.text


def _relationship(
    client: httpx.Client,
    task_id: str,
    relationship: str,
    object_id: str,
    key: str,
) -> None:
    response = client.post(
        f"/v1/tasks/{task_id}/relationships",
        json={"subjectId": task_id, "relationship": relationship, "objectId": object_id},
        headers={"Idempotency-Key": key},
    )
    assert response.status_code == 201, response.text
