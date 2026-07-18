from datetime import date, datetime
from typing import Literal, Self

from pydantic import Field, model_validator

from app.models.base import (
    DefectStatus,
    InferenceSeverity,
    LifecycleStatus,
    MilestoneStatus,
    NonNegativeFloat,
    NonNegativeInt,
    OntologyModel,
    Percentage,
    PersonnelStatus,
    Priority,
    ProjectStatus,
    ResourceStatus,
    Severity,
    TaskStatus,
    utc_now,
)


class OntologyEntity(OntologyModel):
    ontology_class: str = Field(alias="ontologyClass")
    ontology_id: str = Field(min_length=1, alias="ontologyId")
    name: str = Field(min_length=1, alias="name")
    description: str | None = Field(default=None, alias="description")
    created_at: datetime = Field(default_factory=utc_now, alias="createdAt")
    updated_at: datetime = Field(default_factory=utc_now, alias="updatedAt")
    lifecycle_status: LifecycleStatus = Field(default=LifecycleStatus.ACTIVE, alias="lifecycleStatus")
    external_id: str | None = Field(default=None, alias="externalId")


class ResearchPersonnel(OntologyEntity):
    ontology_class: Literal["ResearchPersonnel"] = Field(default="ResearchPersonnel", alias="ontologyClass")
    email_address: str | None = Field(default=None, alias="emailAddress")
    technology_stack_text: list[str] = Field(default_factory=list, alias="technologyStackText")
    personnel_level: str | None = Field(default=None, alias="personnelLevel")
    personnel_status: PersonnelStatus = Field(default=PersonnelStatus.AVAILABLE, alias="personnelStatus")
    weekly_capacity_hours: NonNegativeFloat = Field(default=40, alias="weeklyCapacityHours")
    weekly_logged_hours: NonNegativeFloat | None = Field(default=None, alias="weeklyLoggedHours")
    active_primary_task_count: NonNegativeInt | None = Field(default=None, alias="activePrimaryTaskCount")
    on_time_delivery_rate: Percentage | None = Field(default=None, alias="onTimeDeliveryRate")
    utilization_percentage: Percentage | None = Field(default=None, alias="utilizationPercentage")
    average_coverage_percentage: Percentage | None = Field(default=None, alias="averageCoveragePercentage")
    critical_defect_count: NonNegativeInt | None = Field(default=None, alias="criticalDefectCount")
    overload_flag: bool | None = Field(default=None, alias="overloadFlag")
    efficiency_flag: bool | None = Field(default=None, alias="efficiencyFlag")


class Developer(ResearchPersonnel):
    ontology_class: Literal["Developer"] = Field(default="Developer", alias="ontologyClass")


class TestEngineer(ResearchPersonnel):
    ontology_class: Literal["TestEngineer"] = Field(default="TestEngineer", alias="ontologyClass")


class Architect(ResearchPersonnel):
    ontology_class: Literal["Architect"] = Field(default="Architect", alias="ontologyClass")


class DevOpsEngineer(ResearchPersonnel):
    ontology_class: Literal["DevOpsEngineer"] = Field(default="DevOpsEngineer", alias="ontologyClass")


class TechnicalManager(ResearchPersonnel):
    ontology_class: Literal["TechnicalManager"] = Field(default="TechnicalManager", alias="ontologyClass")


class Project(OntologyEntity):
    ontology_class: Literal["Project"] = Field(default="Project", alias="ontologyClass")
    project_status: ProjectStatus = Field(default=ProjectStatus.PLANNED, alias="projectStatus")
    planned_start_at: datetime | None = Field(default=None, alias="plannedStartAt")
    planned_end_at: datetime | None = Field(default=None, alias="plannedEndAt")
    actual_start_at: datetime | None = Field(default=None, alias="actualStartAt")
    actual_end_at: datetime | None = Field(default=None, alias="actualEndAt")
    completion_percentage: Percentage = Field(default=0, alias="completionPercentage")

    @model_validator(mode="after")
    def validate_schedule(self) -> Self:
        _validate_time_order(self.planned_start_at, self.planned_end_at, "plannedEndAt")
        _validate_time_order(self.actual_start_at, self.actual_end_at, "actualEndAt")
        return self


class ProductProject(Project):
    ontology_class: Literal["ProductProject"] = Field(default="ProductProject", alias="ontologyClass")


class PlatformProject(Project):
    ontology_class: Literal["PlatformProject"] = Field(default="PlatformProject", alias="ontologyClass")


class MaintenanceProject(Project):
    ontology_class: Literal["MaintenanceProject"] = Field(default="MaintenanceProject", alias="ontologyClass")


class DevelopmentTask(OntologyEntity):
    ontology_class: Literal["DevelopmentTask"] = Field(default="DevelopmentTask", alias="ontologyClass")
    task_status: TaskStatus = Field(default=TaskStatus.PROPOSED, alias="taskStatus")
    priority: Priority = Field(default=Priority.MEDIUM, alias="priority")
    planned_hours: NonNegativeFloat = Field(default=0, alias="plannedHours")
    actual_hours: NonNegativeFloat = Field(default=0, alias="actualHours")
    completion_percentage: Percentage = Field(default=0, alias="completionPercentage")
    planned_start_at: datetime | None = Field(default=None, alias="plannedStartAt")
    planned_end_at: datetime | None = Field(default=None, alias="plannedEndAt")
    actual_start_at: datetime | None = Field(default=None, alias="actualStartAt")
    actual_end_at: datetime | None = Field(default=None, alias="actualEndAt")
    due_at: datetime | None = Field(default=None, alias="dueAt")
    days_until_due: float | None = Field(default=None, alias="daysUntilDue")
    open_blocker_count: NonNegativeInt | None = Field(default=None, alias="openBlockerCount")
    missing_required_resource_count: NonNegativeInt | None = Field(default=None, alias="missingRequiredResourceCount")
    risk_flag: bool | None = Field(default=None, alias="riskFlag")

    @model_validator(mode="after")
    def validate_schedule(self) -> Self:
        _validate_time_order(self.planned_start_at, self.planned_end_at, "plannedEndAt")
        _validate_time_order(self.actual_start_at, self.actual_end_at, "actualEndAt")
        return self


class RequirementTask(DevelopmentTask):
    ontology_class: Literal["RequirementTask"] = Field(default="RequirementTask", alias="ontologyClass")


class DesignTask(DevelopmentTask):
    ontology_class: Literal["DesignTask"] = Field(default="DesignTask", alias="ontologyClass")


class CodingTask(DevelopmentTask):
    ontology_class: Literal["CodingTask"] = Field(default="CodingTask", alias="ontologyClass")


class TestingTask(DevelopmentTask):
    ontology_class: Literal["TestingTask"] = Field(default="TestingTask", alias="ontologyClass")


class ReviewTask(DevelopmentTask):
    ontology_class: Literal["ReviewTask"] = Field(default="ReviewTask", alias="ontologyClass")


class DefectFixTask(DevelopmentTask):
    ontology_class: Literal["DefectFixTask"] = Field(default="DefectFixTask", alias="ontologyClass")


class Defect(OntologyEntity):
    ontology_class: Literal["Defect"] = Field(default="Defect", alias="ontologyClass")
    defect_severity: Severity = Field(default=Severity.MEDIUM, alias="defectSeverity")
    defect_status: DefectStatus = Field(default=DefectStatus.OPEN, alias="defectStatus")
    discovered_at: datetime | None = Field(default=None, alias="discoveredAt")
    fixed_at: datetime | None = Field(default=None, alias="fixedAt")


class FunctionalDefect(Defect):
    ontology_class: Literal["FunctionalDefect"] = Field(default="FunctionalDefect", alias="ontologyClass")


class PerformanceDefect(Defect):
    ontology_class: Literal["PerformanceDefect"] = Field(default="PerformanceDefect", alias="ontologyClass")


class SecurityDefect(Defect):
    ontology_class: Literal["SecurityDefect"] = Field(default="SecurityDefect", alias="ontologyClass")


class CompatibilityDefect(Defect):
    ontology_class: Literal["CompatibilityDefect"] = Field(default="CompatibilityDefect", alias="ontologyClass")


class DevelopmentArtifact(OntologyEntity):
    ontology_class: Literal["DevelopmentArtifact"] = Field(default="DevelopmentArtifact", alias="ontologyClass")
    artifact_type: str | None = Field(default=None, alias="artifactType")
    file_hash: str | None = Field(default=None, alias="fileHash")
    media_type: str | None = Field(default=None, alias="mediaType")
    file_size_bytes: NonNegativeInt | None = Field(default=None, alias="fileSizeBytes")
    storage_path: str | None = Field(default=None, alias="storagePath")
    code_lines: NonNegativeInt | None = Field(default=None, alias="codeLines")
    code_coverage_percentage: Percentage | None = Field(default=None, alias="codeCoveragePercentage")
    occurred_at: datetime | None = Field(default=None, alias="occurredAt")
    defect_density: NonNegativeFloat | None = Field(default=None, alias="defectDensity")
    review_count: NonNegativeInt | None = Field(default=None, alias="reviewCount")
    derived_rule_id: str | None = Field(default=None, alias="derivedRuleId")
    inference_severity: InferenceSeverity | None = Field(default=None, alias="inferenceSeverity")
    evaluation_window: str | None = Field(default=None, alias="evaluationWindow")
    evidence_ids: list[str] = Field(default_factory=list, alias="evidenceIds")
    quality_risk_flag: bool | None = Field(default=None, alias="qualityRiskFlag")


class CodeCommit(DevelopmentArtifact):
    ontology_class: Literal["CodeCommit"] = Field(default="CodeCommit", alias="ontologyClass")


class MergeRequest(DevelopmentArtifact):
    ontology_class: Literal["MergeRequest"] = Field(default="MergeRequest", alias="ontologyClass")


class ReviewRecord(DevelopmentArtifact):
    ontology_class: Literal["ReviewRecord"] = Field(default="ReviewRecord", alias="ontologyClass")


class TestReport(DevelopmentArtifact):
    ontology_class: Literal["TestReport"] = Field(default="TestReport", alias="ontologyClass")


class BuildArtifact(DevelopmentArtifact):
    ontology_class: Literal["BuildArtifact"] = Field(default="BuildArtifact", alias="ontologyClass")


class TechnicalDocument(DevelopmentArtifact):
    ontology_class: Literal["TechnicalDocument"] = Field(default="TechnicalDocument", alias="ontologyClass")


class ReleasePackage(DevelopmentArtifact):
    ontology_class: Literal["ReleasePackage"] = Field(default="ReleasePackage", alias="ontologyClass")


class WorkLog(DevelopmentArtifact):
    ontology_class: Literal["WorkLog"] = Field(default="WorkLog", alias="ontologyClass")
    logged_hours: float = Field(ge=0, le=24, alias="loggedHours")
    work_date: date = Field(alias="workDate")
    note: str | None = Field(default=None, alias="note")


class WorkloadWarning(DevelopmentArtifact):
    ontology_class: Literal["WorkloadWarning"] = Field(default="WorkloadWarning", alias="ontologyClass")


class TaskRiskAssessment(DevelopmentArtifact):
    ontology_class: Literal["TaskRiskAssessment"] = Field(default="TaskRiskAssessment", alias="ontologyClass")


class QualityAssessment(DevelopmentArtifact):
    ontology_class: Literal["QualityAssessment"] = Field(default="QualityAssessment", alias="ontologyClass")


class EfficiencyMetric(DevelopmentArtifact):
    ontology_class: Literal["EfficiencyMetric"] = Field(default="EfficiencyMetric", alias="ontologyClass")
    metric_name: str = Field(alias="metricName")
    metric_value: float = Field(alias="metricValue")


class DevelopmentResource(OntologyEntity):
    ontology_class: Literal["DevelopmentResource"] = Field(default="DevelopmentResource", alias="ontologyClass")
    resource_status: ResourceStatus = Field(default=ResourceStatus.AVAILABLE, alias="resourceStatus")
    resource_capacity: NonNegativeFloat | None = Field(default=None, alias="resourceCapacity")
    resource_uri: str | None = Field(default=None, alias="resourceUri")


class SourceRepository(DevelopmentResource):
    ontology_class: Literal["SourceRepository"] = Field(default="SourceRepository", alias="ontologyClass")


class DevelopmentEnvironment(DevelopmentResource):
    ontology_class: Literal["DevelopmentEnvironment"] = Field(default="DevelopmentEnvironment", alias="ontologyClass")


class TestEnvironment(DevelopmentResource):
    ontology_class: Literal["TestEnvironment"] = Field(default="TestEnvironment", alias="ontologyClass")


class TechnologyStack(DevelopmentResource):
    ontology_class: Literal["TechnologyStack"] = Field(default="TechnologyStack", alias="ontologyClass")


class ComputeResource(DevelopmentResource):
    ontology_class: Literal["ComputeResource"] = Field(default="ComputeResource", alias="ontologyClass")


class DevelopmentTool(DevelopmentResource):
    ontology_class: Literal["DevelopmentTool"] = Field(default="DevelopmentTool", alias="ontologyClass")


class Milestone(OntologyEntity):
    ontology_class: Literal["Milestone"] = Field(default="Milestone", alias="ontologyClass")
    milestone_status: MilestoneStatus = Field(default=MilestoneStatus.PLANNED, alias="milestoneStatus")
    target_date: datetime | None = Field(default=None, alias="targetDate")
    completion_percentage: Percentage = Field(default=0, alias="completionPercentage")
    days_until_target: float | None = Field(default=None, alias="daysUntilTarget")
    incomplete_task_percentage: Percentage | None = Field(default=None, alias="incompleteTaskPercentage")
    risk_flag: bool | None = Field(default=None, alias="riskFlag")


class SprintMilestone(Milestone):
    ontology_class: Literal["SprintMilestone"] = Field(default="SprintMilestone", alias="ontologyClass")


class ReleaseMilestone(Milestone):
    ontology_class: Literal["ReleaseMilestone"] = Field(default="ReleaseMilestone", alias="ontologyClass")


class DeliveryMilestone(Milestone):
    ontology_class: Literal["DeliveryMilestone"] = Field(default="DeliveryMilestone", alias="ontologyClass")


def _validate_time_order(start: datetime | None, end: datetime | None, field_name: str) -> None:
    if start is not None and end is not None and end < start:
        raise ValueError(f"{field_name} must not be earlier than its start time")


ENTITY_MODEL_BY_CLASS: dict[str, type[OntologyEntity]] = {
    model.model_fields["ontology_class"].default: model
    for model in (
        ResearchPersonnel,
        Developer,
        TestEngineer,
        Architect,
        DevOpsEngineer,
        TechnicalManager,
        Project,
        ProductProject,
        PlatformProject,
        MaintenanceProject,
        DevelopmentTask,
        RequirementTask,
        DesignTask,
        CodingTask,
        TestingTask,
        ReviewTask,
        DefectFixTask,
        Defect,
        FunctionalDefect,
        PerformanceDefect,
        SecurityDefect,
        CompatibilityDefect,
        DevelopmentArtifact,
        CodeCommit,
        MergeRequest,
        ReviewRecord,
        TestReport,
        BuildArtifact,
        TechnicalDocument,
        ReleasePackage,
        WorkLog,
        WorkloadWarning,
        TaskRiskAssessment,
        QualityAssessment,
        EfficiencyMetric,
        DevelopmentResource,
        SourceRepository,
        DevelopmentEnvironment,
        TestEnvironment,
        TechnologyStack,
        ComputeResource,
        DevelopmentTool,
        Milestone,
        SprintMilestone,
        ReleaseMilestone,
        DeliveryMilestone,
    )
}
