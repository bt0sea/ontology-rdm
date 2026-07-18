from typing import Annotated, Any

from fastapi import APIRouter, Depends, Header, Query, Response, status
from pydantic import Field

from app.api.dependencies import get_resource_service
from app.models.commands import EntityPatch
from app.models.entities import MaintenanceProject, PlatformProject, ProductProject, Project

router = APIRouter(prefix="/projects", tags=["projects"])
ProjectInput = Annotated[
    Project | ProductProject | PlatformProject | MaintenanceProject,
    Field(discriminator="ontology_class"),
]


@router.post("", status_code=status.HTTP_201_CREATED)
def create_project(
    entity: ProjectInput,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
    service: Any = Depends(get_resource_service),
) -> dict[str, Any]:
    return service.create(entity, idempotency_key)


@router.get("/{ontology_id}")
def get_project(ontology_id: str, service: Any = Depends(get_resource_service)) -> dict[str, Any]:
    return service.get(ontology_id)


@router.get("")
def list_projects(
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
    service: Any = Depends(get_resource_service),
) -> dict[str, Any]:
    return service.list("Project", offset=offset, limit=limit)


@router.patch("/{ontology_id}")
def patch_project(
    ontology_id: str,
    patch: EntityPatch,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
    service: Any = Depends(get_resource_service),
) -> dict[str, Any]:
    return service.patch(ontology_id, patch, idempotency_key)


@router.delete("/{ontology_id}")
def delete_project(
    ontology_id: str,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
    service: Any = Depends(get_resource_service),
) -> Any:
    result = service.delete(ontology_id, idempotency_key)
    return Response(status_code=204) if result is None else result
