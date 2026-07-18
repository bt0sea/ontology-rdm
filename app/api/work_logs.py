from typing import Annotated, Any

from fastapi import APIRouter, Depends, Header, Query, Response, status

from app.api.dependencies import get_artifact_service
from app.models.commands import EntityPatch, WorkLogSubmission

router = APIRouter(prefix="/work-logs", tags=["work-logs"])


@router.post("", status_code=status.HTTP_201_CREATED)
def submit_work_log(
    submission: WorkLogSubmission,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
    service: Any = Depends(get_artifact_service),
) -> dict[str, Any]:
    return service.submit_work_log(submission, idempotency_key)


@router.get("/{ontology_id}")
def get_work_log(ontology_id: str, service: Any = Depends(get_artifact_service)) -> dict[str, Any]:
    return service.get(ontology_id)


@router.get("")
def list_work_logs(
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
    service: Any = Depends(get_artifact_service),
) -> dict[str, Any]:
    return service.list("WorkLog", offset=offset, limit=limit)


@router.patch("/{ontology_id}")
def patch_work_log(
    ontology_id: str,
    patch: EntityPatch,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
    service: Any = Depends(get_artifact_service),
) -> dict[str, Any]:
    return service.patch(ontology_id, patch, idempotency_key)


@router.delete("/{ontology_id}")
def delete_work_log(
    ontology_id: str,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
    service: Any = Depends(get_artifact_service),
) -> Any:
    result = service.delete(ontology_id, idempotency_key)
    return Response(status_code=204) if result is None else result
