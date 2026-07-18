from typing import Annotated, Any

from fastapi import APIRouter, Depends, Header, Query, Response, status
from pydantic import Field

from app.api.dependencies import get_resource_service
from app.core.errors import AxiomViolation
from app.models.commands import EntityPatch, RelationshipCommand
from app.models.entities import (
    CodingTask,
    DefectFixTask,
    DesignTask,
    DevelopmentTask,
    RequirementTask,
    ReviewTask,
    TestingTask,
)

router = APIRouter(prefix="/tasks", tags=["tasks"])
TaskInput = Annotated[
    DevelopmentTask | RequirementTask | DesignTask | CodingTask | TestingTask | ReviewTask | DefectFixTask,
    Field(discriminator="ontology_class"),
]


@router.post("", status_code=status.HTTP_201_CREATED)
def create_task(
    entity: TaskInput,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
    service: Any = Depends(get_resource_service),
) -> dict[str, Any]:
    return service.create(entity, idempotency_key)


@router.get("/{ontology_id}")
def get_task(ontology_id: str, service: Any = Depends(get_resource_service)) -> dict[str, Any]:
    return service.get(ontology_id)


@router.get("")
def list_tasks(
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
    service: Any = Depends(get_resource_service),
) -> dict[str, Any]:
    return service.list("DevelopmentTask", offset=offset, limit=limit)


@router.patch("/{ontology_id}")
def patch_task(
    ontology_id: str,
    patch: EntityPatch,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
    service: Any = Depends(get_resource_service),
) -> dict[str, Any]:
    return service.patch(ontology_id, patch, idempotency_key)


@router.delete("/{ontology_id}")
def delete_task(
    ontology_id: str,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
    service: Any = Depends(get_resource_service),
) -> Any:
    result = service.delete(ontology_id, idempotency_key)
    return Response(status_code=204) if result is None else result


@router.post("/{task_id}/relationships", status_code=status.HTTP_201_CREATED)
def create_task_relationship(
    task_id: str,
    command: RelationshipCommand,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
    service: Any = Depends(get_resource_service),
) -> dict[str, Any]:
    if command.subject_id != task_id:
        raise AxiomViolation(
            "Path task ID must equal relationship subject",
            ontology_term=command.relationship.value,
            axiom_or_rule_id="AXIOM-RELATION-SUBJECT-MATCH",
        )
    return service.link(command, idempotency_key)


@router.delete("/{task_id}/relationships")
def delete_task_relationship(
    task_id: str,
    command: RelationshipCommand,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
    service: Any = Depends(get_resource_service),
) -> dict[str, Any]:
    if command.subject_id != task_id:
        raise AxiomViolation(
            "Path task ID must equal relationship subject",
            ontology_term=command.relationship.value,
            axiom_or_rule_id="AXIOM-RELATION-SUBJECT-MATCH",
        )
    return service.unlink(command, idempotency_key)
