from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, Query

from app.api.dependencies import get_analytics_service

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/personnel/{personnel_id}/workload")
def personnel_workload(
    personnel_id: str,
    window_start: datetime | None = Query(default=None, alias="windowStart"),
    window_end: datetime | None = Query(default=None, alias="windowEnd"),
    service: Any = Depends(get_analytics_service),
) -> Any:
    return service.personnel_workload(personnel_id, window_start, window_end)


@router.get("/personnel/{personnel_id}/trace")
def personnel_trace(personnel_id: str, service: Any = Depends(get_analytics_service)) -> Any:
    return service.personnel_trace(personnel_id)


@router.get("/personnel/{personnel_id}/efficiency")
def personnel_efficiency(personnel_id: str, service: Any = Depends(get_analytics_service)) -> Any:
    return service.personnel_efficiency(personnel_id)


@router.get("/projects/{project_id}/progress")
def project_progress(project_id: str, service: Any = Depends(get_analytics_service)) -> Any:
    return service.project_progress(project_id)


@router.get("/tasks/risks")
def task_risks(service: Any = Depends(get_analytics_service)) -> Any:
    return service.task_risks()
