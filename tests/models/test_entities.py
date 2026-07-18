from datetime import UTC, date, datetime, timedelta

import pytest
from pydantic import ValidationError

from app.models.entities import CodingTask, Developer, WorkLog


def test_task_serializes_with_ontology_property_names() -> None:
    task = CodingTask(
        ontologyId="TASK-1",
        name="实现本体注册表",
        taskStatus="InProgress",
        priority="High",
        completionPercentage=35,
        plannedHours=16,
    )

    dumped = task.model_dump(by_alias=True, mode="json")
    assert dumped["ontologyClass"] == "CodingTask"
    assert dumped["ontologyId"] == "TASK-1"
    assert dumped["completionPercentage"] == 35
    assert "ontology_id" not in dumped


def test_task_rejects_out_of_range_completion() -> None:
    with pytest.raises(ValidationError):
        CodingTask(ontologyId="TASK-1", name="x", completionPercentage=101)


def test_task_rejects_reversed_schedule() -> None:
    start = datetime.now(UTC)
    with pytest.raises(ValidationError, match="plannedEndAt"):
        CodingTask(
            ontologyId="TASK-1",
            name="x",
            plannedStartAt=start,
            plannedEndAt=start - timedelta(hours=1),
        )


def test_work_log_rejects_more_than_24_hours() -> None:
    with pytest.raises(ValidationError):
        WorkLog(
            ontologyId="WL-1",
            name="工时",
            loggedHours=24.1,
            workDate=date(2026, 7, 17),
        )


def test_models_forbid_non_ontology_fields() -> None:
    with pytest.raises(ValidationError, match="randomField"):
        Developer(ontologyId="P-1", name="Ada", randomField="not in ontology")
