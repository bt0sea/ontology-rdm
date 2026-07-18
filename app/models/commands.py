from enum import StrEnum
from typing import Any

from pydantic import Field

from app.models.base import OntologyModel
from app.models.entities import WorkLog


class ObjectRelation(StrEnum):
    BELONGS_TO_PROJECT = "belongsToProject"
    HAS_PROJECT_ITEM = "hasProjectItem"
    MEMBER_OF_PROJECT = "memberOfProject"
    HAS_PROJECT_MEMBER = "hasProjectMember"
    ASSIGNED_TO = "assignedTo"
    WORKS_ON_TASK = "worksOnTask"
    PRIMARY_ASSIGNED_TO = "primaryAssignedTo"
    PRIMARY_RESPONSIBLE_FOR = "primaryResponsibleFor"
    REVIEWS = "reviews"
    REVIEWED_BY = "reviewedBy"
    PRODUCES = "produces"
    CREATED_BY = "createdBy"
    DEPENDS_ON = "dependsOn"
    IS_DEPENDENCY_OF = "isDependencyOf"
    BLOCKS = "blocks"
    BLOCKED_BY = "blockedBy"
    REQUIRES_RESOURCE = "requiresResource"
    REQUIRED_BY_TASK = "requiredByTask"
    TARGETS_MILESTONE = "targetsMilestone"
    HAS_MILESTONE_TASK = "hasMilestoneTask"
    REPORTS_DEFECT = "reportsDefect"
    REPORTED_BY = "reportedBy"
    AFFECTS_TASK = "affectsTask"
    HAS_DEFECT = "hasDefect"
    FIXED_BY_TASK = "fixedByTask"
    FIXES_DEFECT = "fixesDefect"
    EVIDENCED_BY_ARTIFACT = "evidencedByArtifact"
    IS_EVIDENCE_FOR = "isEvidenceFor"
    RECORDS_WORK_FOR = "recordsWorkFor"
    HAS_WORK_LOG = "hasWorkLog"
    HAS_ARTIFACT = "hasArtifact"
    ARTIFACT_FOR_TASK = "artifactForTask"
    ASSESSES_ENTITY = "assessesEntity"
    HAS_ASSESSMENT = "hasAssessment"


class RelationshipCommand(OntologyModel):
    subject_id: str = Field(alias="subjectId")
    relationship: ObjectRelation
    object_id: str = Field(alias="objectId")


class EntityPatch(OntologyModel):
    properties: dict[str, Any]


class Pagination(OntologyModel):
    offset: int = Field(default=0, ge=0)
    limit: int = Field(default=50, ge=1, le=200)


class WorkLogSubmission(OntologyModel):
    work_log: WorkLog = Field(alias="workLog")
    person_id: str = Field(alias="personId")
    task_id: str = Field(alias="taskId")
    project_id: str = Field(alias="projectId")


class InferenceRequest(OntologyModel):
    rule_ids: list[str] = Field(default_factory=list, alias="ruleIds")
    scope_class: str | None = Field(default=None, alias="scopeClass")
    scope_ids: list[str] = Field(default_factory=list, alias="scopeIds")
    as_of: str | None = Field(default=None, alias="asOf")
    persist: bool = False
