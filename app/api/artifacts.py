import json
from typing import Annotated, Any

from fastapi import APIRouter, Depends, File, Form, Header, Query, Response, UploadFile, status
from pydantic import Field, TypeAdapter

from app.api.dependencies import get_artifact_service
from app.models.commands import EntityPatch
from app.models.entities import (
    BuildArtifact,
    CodeCommit,
    DevelopmentArtifact,
    EfficiencyMetric,
    MergeRequest,
    QualityAssessment,
    ReleasePackage,
    ReviewRecord,
    TaskRiskAssessment,
    TechnicalDocument,
    TestReport,
    WorkloadWarning,
)

router = APIRouter(prefix="/artifacts", tags=["artifacts"])
ArtifactInput = Annotated[
    DevelopmentArtifact
    | CodeCommit
    | MergeRequest
    | ReviewRecord
    | TestReport
    | BuildArtifact
    | TechnicalDocument
    | ReleasePackage
    | WorkloadWarning
    | TaskRiskAssessment
    | QualityAssessment
    | EfficiencyMetric,
    Field(discriminator="ontology_class"),
]
artifact_adapter = TypeAdapter(ArtifactInput)


@router.post("", status_code=status.HTTP_201_CREATED)
def create_artifact(
    entity: ArtifactInput,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
    service: Any = Depends(get_artifact_service),
) -> dict[str, Any]:
    return service.create(entity, idempotency_key)


@router.post("/upload", status_code=status.HTTP_201_CREATED)
def upload_artifact(
    metadata: Annotated[str, Form()],
    person_id: Annotated[str, Form(alias="personId")],
    task_id: Annotated[str, Form(alias="taskId")],
    project_id: Annotated[str, Form(alias="projectId")],
    file: Annotated[UploadFile, File()],
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
    service: Any = Depends(get_artifact_service),
) -> dict[str, Any]:
    entity = artifact_adapter.validate_python(json.loads(metadata))
    return service.upload(
        metadata=entity,
        stream=file.file,
        filename=file.filename or "artifact.bin",
        media_type=file.content_type,
        person_id=person_id,
        task_id=task_id,
        project_id=project_id,
        idempotency_key=idempotency_key,
    )


@router.get("/{ontology_id}")
def get_artifact(ontology_id: str, service: Any = Depends(get_artifact_service)) -> dict[str, Any]:
    return service.get(ontology_id)


@router.get("")
def list_artifacts(
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
    service: Any = Depends(get_artifact_service),
) -> dict[str, Any]:
    return service.list("DevelopmentArtifact", offset=offset, limit=limit)


@router.patch("/{ontology_id}")
def patch_artifact(
    ontology_id: str,
    patch: EntityPatch,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
    service: Any = Depends(get_artifact_service),
) -> dict[str, Any]:
    return service.patch(ontology_id, patch, idempotency_key)


@router.delete("/{ontology_id}")
def delete_artifact(
    ontology_id: str,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
    service: Any = Depends(get_artifact_service),
) -> Any:
    result = service.delete(ontology_id, idempotency_key)
    return Response(status_code=204) if result is None else result
