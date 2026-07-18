from __future__ import annotations

from typing import Any

from app.core.errors import OntologyDomainError
from app.integrations.common import IntegrationBatch, jira_task_ontology_id, stable_ontology_id
from app.models.commands import RelationshipCommand
from app.models.entities import (
    CodingTask,
    Developer,
    FunctionalDefect,
    OntologyEntity,
    ProductProject,
    RequirementTask,
    TestingTask,
)


class UnsupportedJiraIssueType(OntologyDomainError):
    status_code = 422
    code = "UNSUPPORTED_JIRA_ISSUE_TYPE"

    def __init__(self, issue_type: str) -> None:
        super().__init__(
            f"Jira issue type {issue_type} has no ontology mapping",
            ontology_term=issue_type,
        )


TASK_CLASS_BY_JIRA_TYPE = {
    "Story": RequirementTask,
    "Epic": RequirementTask,
    "Task": CodingTask,
    "Sub-task": CodingTask,
    "Test": TestingTask,
}

TASK_STATUS = {
    "To Do": "Planned",
    "Open": "Proposed",
    "In Progress": "InProgress",
    "Blocked": "Blocked",
    "In Review": "InReview",
    "Done": "Completed",
    "Closed": "Completed",
    "Cancelled": "Cancelled",
}


def map_jira_event(payload: dict[str, Any]) -> IntegrationBatch:
    event_id = str(payload["event_id"])
    project_payload = payload["project"]
    issue = payload["issue"]
    project_id = stable_ontology_id("JIRA-PROJECT", str(project_payload["id"]))
    project = ProductProject(
        ontology_id=project_id,
        external_id=str(project_payload["id"]),
        name=str(project_payload["name"]),
        project_status="Active",
    )

    issue_type = str(issue["type"])
    relationships: list[RelationshipCommand] = []
    entities: list[OntologyEntity] = [project]
    if issue_type == "Bug":
        issue_id = stable_ontology_id("JIRA-DEFECT", str(issue["key"]))
        defect = FunctionalDefect(
            ontology_id=issue_id,
            external_id=str(issue["key"]),
            name=str(issue["summary"]),
            description=issue.get("description"),
            defect_status=_defect_status(str(issue.get("status", "Open"))),
            defect_severity=str(issue.get("priority", "Medium")),
            discovered_at=issue.get("created"),
        )
        entities.append(defect)
        relationships.append(_relation(issue_id, "belongsToProject", project_id))
    else:
        try:
            task_class = TASK_CLASS_BY_JIRA_TYPE[issue_type]
        except KeyError as error:
            raise UnsupportedJiraIssueType(issue_type) from error
        issue_id = jira_task_ontology_id(str(issue["key"]))
        task = task_class(
            ontology_id=issue_id,
            external_id=str(issue["key"]),
            name=str(issue["summary"]),
            description=issue.get("description"),
            task_status=TASK_STATUS.get(str(issue.get("status")), "Proposed"),
            priority=str(issue.get("priority", "Medium")),
            created_at=issue.get("created"),
            updated_at=issue.get("updated"),
            due_at=issue.get("due"),
        )
        entities.append(task)
        relationships.append(_relation(issue_id, "belongsToProject", project_id))

    assignee = issue.get("assignee")
    if assignee:
        person_id = stable_ontology_id("JIRA-PERSON", str(assignee["id"]))
        person = Developer(
            ontology_id=person_id,
            external_id=str(assignee["id"]),
            name=str(assignee["name"]),
            email_address=assignee.get("email"),
        )
        entities.append(person)
        relationships.append(_relation(person_id, "memberOfProject", project_id))
        if issue_type == "Bug":
            relationships.append(_relation(issue_id, "reportedBy", person_id))
        else:
            relationships.append(_relation(issue_id, "assignedTo", person_id))

    return IntegrationBatch(event_id, tuple(entities), tuple(relationships))


def _defect_status(status: str) -> str:
    return {
        "To Do": "Open",
        "Open": "Open",
        "In Progress": "InProgress",
        "Done": "Resolved",
        "Closed": "Closed",
        "Rejected": "Rejected",
    }.get(status, "Open")


def _relation(subject_id: str, relationship: str, object_id: str) -> RelationshipCommand:
    return RelationshipCommand(
        subject_id=subject_id,
        relationship=relationship,
        object_id=object_id,
    )
