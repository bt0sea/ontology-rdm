from datetime import UTC, datetime
from unittest.mock import Mock

from app.services.analytics import AnalyticsService


def test_workload_and_trace_are_assembled_from_graph() -> None:
    graph = Mock()
    graph.personnel_workload.return_value = {
        "personnelId": "P-1",
        "windowStart": "2026-07-14T00:00:00Z",
        "windowEnd": "2026-07-20T23:59:59Z",
        "loggedHours": 36.0,
        "activeTaskCount": 3,
        "activePrimaryTaskCount": 1,
        "overloaded": False,
    }
    graph.personnel_trace.return_value = {
        "personnelId": "P-1",
        "projects": [{"ontologyId": "PRJ-1"}],
        "tasks": [{"ontologyId": "T-1"}],
        "artifacts": [{"ontologyId": "C-1"}],
        "defects": [{"ontologyId": "D-1"}],
        "reviews": [{"ontologyId": "R-1"}],
        "workLogs": [{"ontologyId": "WL-1"}],
    }
    service = AnalyticsService(graph)

    workload = service.personnel_workload("P-1", datetime(2026, 7, 14, tzinfo=UTC), datetime(2026, 7, 20, tzinfo=UTC))
    trace = service.personnel_trace("P-1")

    assert workload.logged_hours == 36
    assert trace.projects[0]["ontologyId"] == "PRJ-1"
    assert trace.work_logs[0]["ontologyId"] == "WL-1"


def test_efficiency_and_project_progress_are_graph_aggregates() -> None:
    graph = Mock()
    graph.personnel_efficiency.return_value = {
        "personnelId": "P-1",
        "codeLines": 1200,
        "fixedDefects": 4,
        "deliveredTasks": 6,
        "averageCoverage": 86.5,
        "onTimeRate": 83.3,
    }
    graph.project_progress.return_value = {
        "projectId": "PRJ-1",
        "taskCount": 10,
        "completedTaskCount": 7,
        "completionPercentage": 70,
    }
    service = AnalyticsService(graph)

    assert service.personnel_efficiency("P-1").fixed_defects == 4
    assert service.project_progress("PRJ-1").completion_percentage == 70


def test_risk_lists_delegate_only_to_graph() -> None:
    graph = Mock()
    graph.task_risks.return_value = [{"ontologyId": "INF-1", "derivedRuleId": "RDM-R003"}]
    graph.inference_warnings.return_value = [{"ontologyId": "INF-2", "derivedRuleId": "RDM-R001"}]
    service = AnalyticsService(graph)

    assert service.task_risks()[0]["derivedRuleId"] == "RDM-R003"
    assert service.inference_warnings()[0]["derivedRuleId"] == "RDM-R001"
