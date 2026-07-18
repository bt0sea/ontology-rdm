from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

from app.models.results import (
    EfficiencyResult,
    ProjectProgressResult,
    TraceResult,
    WorkloadResult,
)
from app.repositories.graph import Neo4jGraphRepository


class AnalyticsService:
    """Shapes ontology graph aggregates; it has no SQL ledger dependency."""

    def __init__(self, graph: Neo4jGraphRepository) -> None:
        self.graph = graph

    def personnel_workload(
        self,
        personnel_id: str,
        window_start: datetime | None = None,
        window_end: datetime | None = None,
    ) -> WorkloadResult:
        end = window_end or datetime.now(UTC)
        start = window_start or end - timedelta(days=7)
        data = self.graph.personnel_workload(personnel_id, start.isoformat(), end.isoformat())
        return WorkloadResult.model_validate(data)

    def personnel_trace(self, personnel_id: str) -> TraceResult:
        return TraceResult.model_validate(self.graph.personnel_trace(personnel_id))

    def personnel_efficiency(self, personnel_id: str) -> EfficiencyResult:
        return EfficiencyResult.model_validate(self.graph.personnel_efficiency(personnel_id))

    def project_progress(self, project_id: str) -> ProjectProgressResult:
        return ProjectProgressResult.model_validate(self.graph.project_progress(project_id))

    def task_risks(self) -> list[dict[str, Any]]:
        return self.graph.task_risks()

    def inference_warnings(self) -> list[dict[str, Any]]:
        return self.graph.inference_warnings()
