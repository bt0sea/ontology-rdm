from __future__ import annotations

from typing import Any

from app.integrations.common import IntegrationBatch, jira_task_ontology_id, stable_ontology_id
from app.models.commands import RelationshipCommand
from app.models.entities import (
    CodeCommit,
    Developer,
    MergeRequest,
    OntologyEntity,
    PlatformProject,
    ReviewRecord,
    SourceRepository,
)


def map_git_event(payload: dict[str, Any]) -> IntegrationBatch:
    event_id = str(payload["event_id"])
    project_payload = payload["project"]
    actor_payload = payload["actor"]
    project_id = stable_ontology_id("GIT-PROJECT", str(project_payload["id"]))
    repository_id = stable_ontology_id("GIT-REPO", str(project_payload["id"]))
    actor_id = stable_ontology_id("GIT-PERSON", str(actor_payload["id"]))

    entities: dict[str, OntologyEntity] = {
        project_id: PlatformProject(
            ontology_id=project_id,
            external_id=str(project_payload["id"]),
            name=str(project_payload["name"]),
            project_status="Active",
        ),
        repository_id: SourceRepository(
            ontology_id=repository_id,
            external_id=str(project_payload["id"]),
            name=str(project_payload["name"]),
            resource_status="Available",
        ),
        actor_id: _developer(actor_payload),
    }
    relationships = [
        _relation(actor_id, "memberOfProject", project_id),
        _relation(repository_id, "belongsToProject", project_id),
    ]

    if payload["event_type"] == "push":
        for commit in payload.get("commits", []):
            commit_id = stable_ontology_id("GIT-COMMIT", str(commit["id"]))
            entities[commit_id] = CodeCommit(
                ontology_id=commit_id,
                external_id=str(commit["id"]),
                name=str(commit.get("message") or commit["id"]),
                occurred_at=commit.get("timestamp"),
                code_lines=int(commit.get("additions", 0)) + int(commit.get("deletions", 0)),
                artifact_type="git-commit",
            )
            relationships.extend(
                [
                    _relation(commit_id, "createdBy", actor_id),
                    _relation(commit_id, "belongsToProject", project_id),
                ]
            )
            if commit.get("task_id"):
                relationships.append(
                    _relation(
                        jira_task_ontology_id(str(commit["task_id"])),
                        "hasArtifact",
                        commit_id,
                    )
                )
    elif payload["event_type"] == "merge_request":
        merge = payload["merge_request"]
        merge_id = stable_ontology_id("GIT-MR", str(merge["id"]))
        entities[merge_id] = MergeRequest(
            ontology_id=merge_id,
            external_id=str(merge["id"]),
            name=str(merge["title"]),
            occurred_at=merge.get("timestamp"),
            artifact_type="merge-request",
        )
        relationships.extend(
            [
                _relation(merge_id, "createdBy", actor_id),
                _relation(merge_id, "belongsToProject", project_id),
            ]
        )
        if merge.get("task_id"):
            relationships.append(_relation(jira_task_ontology_id(str(merge["task_id"])), "hasArtifact", merge_id))
        for reviewer in merge.get("reviewers", []):
            reviewer_id = stable_ontology_id("GIT-PERSON", str(reviewer["id"]))
            review_id = stable_ontology_id("GIT-REVIEW", f"{merge['id']}:{reviewer['id']}")
            entities[reviewer_id] = _developer(reviewer)
            entities[review_id] = ReviewRecord(
                ontology_id=review_id,
                external_id=f"{merge['id']}:{reviewer['id']}",
                name=f"Review {merge['id']} by {reviewer['name']}",
                occurred_at=merge.get("timestamp"),
                artifact_type="code-review",
            )
            relationships.extend(
                [
                    _relation(reviewer_id, "memberOfProject", project_id),
                    _relation(reviewer_id, "reviews", merge_id),
                    _relation(review_id, "createdBy", reviewer_id),
                    _relation(review_id, "evidencedByArtifact", merge_id),
                    _relation(review_id, "belongsToProject", project_id),
                ]
            )
    else:
        raise ValueError(f"Unsupported Git event type: {payload['event_type']}")

    return IntegrationBatch(event_id, tuple(entities.values()), tuple(relationships))


def _developer(payload: dict[str, Any]) -> Developer:
    external_id = str(payload["id"])
    return Developer(
        ontology_id=stable_ontology_id("GIT-PERSON", external_id),
        external_id=external_id,
        name=str(payload["name"]),
        email_address=payload.get("email"),
    )


def _relation(subject_id: str, relationship: str, object_id: str) -> RelationshipCommand:
    return RelationshipCommand(
        subject_id=subject_id,
        relationship=relationship,
        object_id=object_id,
    )
