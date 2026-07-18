from typing import Any

from fastapi import APIRouter, Depends

from app.api.dependencies import get_integration_service

router = APIRouter(prefix="/integrations", tags=["integrations"])


@router.post("/git/events")
def process_git_event(payload: dict[str, Any], service: Any = Depends(get_integration_service)) -> dict[str, Any]:
    return service.process_git(payload)


@router.post("/jira/events")
def process_jira_event(payload: dict[str, Any], service: Any = Depends(get_integration_service)) -> dict[str, Any]:
    return service.process_jira(payload)
