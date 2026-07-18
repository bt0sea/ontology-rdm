from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Any, BinaryIO

from app.core.errors import AxiomViolation
from app.models.commands import EntityPatch, WorkLogSubmission
from app.models.entities import DevelopmentArtifact
from app.ontology.validator import OntologyValidator
from app.repositories.graph import Neo4jGraphRepository
from app.services.resources import OntologyResourceService
from app.services.write_coordinator import WriteCoordinator


class ArtifactService:
    """Manages file-backed artifacts and WorkLog ontology artifacts."""

    def __init__(
        self,
        *,
        graph: Neo4jGraphRepository,
        validator: OntologyValidator,
        coordinator: WriteCoordinator,
        upload_dir: Path,
        max_upload_bytes: int,
        resources: OntologyResourceService | None = None,
    ) -> None:
        self.graph = graph
        self.validator = validator
        self.coordinator = coordinator
        self.upload_dir = upload_dir
        self.max_upload_bytes = max_upload_bytes
        self.resources = resources

    def create(self, entity: DevelopmentArtifact, idempotency_key: str) -> dict[str, Any]:
        return self._resources().create(entity, idempotency_key)

    def get(self, ontology_id: str) -> dict[str, Any]:
        return self._resources().get(ontology_id)

    def list(self, ontology_class: str, *, offset: int, limit: int) -> dict[str, Any]:
        return self._resources().list(ontology_class, offset=offset, limit=limit)

    def patch(self, ontology_id: str, patch: EntityPatch, idempotency_key: str) -> dict[str, Any]:
        return self._resources().patch(ontology_id, patch, idempotency_key)

    def delete(self, ontology_id: str, idempotency_key: str) -> dict[str, Any] | None:
        return self._resources().delete(ontology_id, idempotency_key)

    def upload(
        self,
        *,
        metadata: DevelopmentArtifact,
        stream: BinaryIO,
        filename: str,
        media_type: str | None,
        person_id: str,
        task_id: str,
        project_id: str,
        idempotency_key: str,
    ) -> dict[str, Any]:
        safe_id = re.sub(r"[^A-Za-z0-9_.-]", "_", metadata.ontology_id)
        safe_name = re.sub(r"[^A-Za-z0-9_.-]", "_", Path(filename).name)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        target = self.upload_dir / f"{safe_id}-{safe_name}"
        digest = hashlib.sha256()
        size = 0

        try:
            with target.open("wb") as destination:
                while chunk := stream.read(64 * 1024):
                    size += len(chunk)
                    if size > self.max_upload_bytes:
                        raise AxiomViolation(
                            "Uploaded artifact exceeds configured size limit",
                            ontology_term="fileSizeBytes",
                            axiom_or_rule_id="AXIOM-UPLOAD-SIZE",
                            details={"maxUploadBytes": self.max_upload_bytes},
                        )
                    digest.update(chunk)
                    destination.write(chunk)
        except Exception:
            target.unlink(missing_ok=True)
            raise

        payload = metadata.model_dump(by_alias=True, mode="json")
        payload.update(
            {
                "fileHash": digest.hexdigest(),
                "fileSizeBytes": size,
                "mediaType": media_type or "application/octet-stream",
                "storagePath": str(target),
            }
        )
        enriched = type(metadata).model_validate(payload)
        relationships = (
            ("createdBy", person_id),
            ("artifactForTask", task_id),
            ("belongsToProject", project_id),
        )
        for relationship, object_id in relationships:
            self.validator.validate_new_subject_relationship(
                metadata.ontology_class, metadata.ontology_id, relationship, object_id
            )

        def graph_write() -> dict[str, Any]:
            self.graph.create(enriched)
            for relationship, object_id in relationships:
                self.graph.link(metadata.ontology_id, relationship, object_id)
            return enriched.model_dump(by_alias=True, mode="json", exclude_none=True)

        try:
            return dict(
                self.coordinator.execute(
                    idempotency_key=idempotency_key,
                    operation=f"upload_{metadata.ontology_class}",
                    payload={
                        **enriched.model_dump(by_alias=True, mode="json"),
                        "personId": person_id,
                        "taskId": task_id,
                        "projectId": project_id,
                    },
                    graph_write=graph_write,
                )
            )
        except Exception:
            target.unlink(missing_ok=True)
            raise

    def submit_work_log(self, submission: WorkLogSubmission, idempotency_key: str) -> dict[str, Any]:
        work_log = submission.work_log
        self.validator.validate_work_log(submission.person_id, work_log.work_date, work_log.logged_hours)
        relationships = (
            ("createdBy", submission.person_id),
            ("recordsWorkFor", submission.task_id),
            ("belongsToProject", submission.project_id),
        )
        for relationship, object_id in relationships:
            self.validator.validate_new_subject_relationship(
                work_log.ontology_class, work_log.ontology_id, relationship, object_id
            )

        def graph_write() -> dict[str, Any]:
            self.graph.create(work_log)
            for relationship, object_id in relationships:
                self.graph.link(work_log.ontology_id, relationship, object_id)
            return work_log.model_dump(by_alias=True, mode="json", exclude_none=True)

        return dict(
            self.coordinator.execute(
                idempotency_key=idempotency_key,
                operation="create_WorkLog",
                payload=submission,
                graph_write=graph_write,
            )
        )

    def _resources(self) -> OntologyResourceService:
        if self.resources is None:
            raise RuntimeError("Resource service is required for generic artifact CRUD")
        return self.resources
