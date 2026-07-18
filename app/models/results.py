from datetime import datetime
from typing import Any

from pydantic import Field

from app.models.base import InferenceSeverity, OntologyModel


class OntologyErrorResponse(OntologyModel):
    code: str
    message: str
    ontology_term: str | None = Field(default=None, alias="ontologyTerm")
    axiom_or_rule_id: str | None = Field(default=None, alias="axiomOrRuleId")
    details: dict[str, Any] = Field(default_factory=dict)


class InferenceResult(OntologyModel):
    rule_id: str = Field(alias="ruleId")
    mapping_key: str = Field(alias="mappingKey")
    subject_id: str = Field(alias="subjectId")
    result_class: str = Field(alias="resultClass")
    severity: InferenceSeverity
    evidence_ids: list[str] = Field(default_factory=list, alias="evidenceIds")
    evaluation_window: str = Field(alias="evaluationWindow")
    value: float | None = None
    persisted_id: str | None = Field(default=None, alias="persistedId")


class WorkloadResult(OntologyModel):
    personnel_id: str = Field(alias="personnelId")
    window_start: datetime = Field(alias="windowStart")
    window_end: datetime = Field(alias="windowEnd")
    logged_hours: float = Field(alias="loggedHours")
    active_task_count: int = Field(alias="activeTaskCount")
    active_primary_task_count: int = Field(alias="activePrimaryTaskCount")
    overloaded: bool


class TraceResult(OntologyModel):
    personnel_id: str = Field(alias="personnelId")
    projects: list[dict[str, Any]] = Field(default_factory=list)
    tasks: list[dict[str, Any]] = Field(default_factory=list)
    artifacts: list[dict[str, Any]] = Field(default_factory=list)
    defects: list[dict[str, Any]] = Field(default_factory=list)
    reviews: list[dict[str, Any]] = Field(default_factory=list)
    work_logs: list[dict[str, Any]] = Field(default_factory=list, alias="workLogs")


class EfficiencyResult(OntologyModel):
    personnel_id: str = Field(alias="personnelId")
    code_lines: int = Field(alias="codeLines")
    fixed_defects: int = Field(alias="fixedDefects")
    delivered_tasks: int = Field(alias="deliveredTasks")
    average_coverage: float = Field(alias="averageCoverage")
    on_time_rate: float = Field(alias="onTimeRate")


class ProjectProgressResult(OntologyModel):
    project_id: str = Field(alias="projectId")
    task_count: int = Field(alias="taskCount")
    completed_task_count: int = Field(alias="completedTaskCount")
    completion_percentage: float = Field(alias="completionPercentage")


class PageResult(OntologyModel):
    items: list[dict[str, Any]]
    total: int
    offset: int
    limit: int
