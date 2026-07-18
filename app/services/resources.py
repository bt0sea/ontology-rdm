from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from app.core.errors import AxiomViolation, EntityNotFound
from app.models.commands import EntityPatch, RelationshipCommand
from app.models.entities import ENTITY_MODEL_BY_CLASS, OntologyEntity
from app.ontology.validator import OntologyValidator
from app.repositories.graph import Neo4jGraphRepository
from app.services.write_coordinator import WriteCoordinator


class OntologyResourceService:
    """CRUD orchestration that keeps API operations bound to ontology terms."""

    def __init__(
        self,
        graph: Neo4jGraphRepository,
        validator: OntologyValidator,
        coordinator: WriteCoordinator,
    ) -> None:
        self.graph = graph
        self.validator = validator
        self.coordinator = coordinator

    def create(self, entity: OntologyEntity, idempotency_key: str) -> dict[str, Any]:
        existing = self.graph.get(entity.ontology_id)
        if existing is not None:
            raise AxiomViolation(
                f"Entity {entity.ontology_id} already exists",
                ontology_term="ontologyId",
                axiom_or_rule_id="AXIOM-ONTOLOGY-ID-UNIQUE",
            )
        result = self.coordinator.execute(
            idempotency_key=idempotency_key,
            operation=f"create_{entity.ontology_class}",
            payload=entity,
            graph_write=lambda: self.graph.create(entity),
        )
        return dict(result)

    def get(self, ontology_id: str) -> dict[str, Any]:
        result = self.graph.get(ontology_id)
        if result is None:
            raise EntityNotFound(f"Entity {ontology_id} does not exist", ontology_term=ontology_id)
        return result

    def list(self, ontology_class: str, *, offset: int, limit: int) -> dict[str, Any]:
        items, total = self.graph.list_entities(ontology_class, offset=offset, limit=limit)
        return {"items": items, "total": total, "offset": offset, "limit": limit}

    def patch(self, ontology_id: str, patch: EntityPatch, idempotency_key: str) -> dict[str, Any]:
        current = self.get(ontology_id)
        model = ENTITY_MODEL_BY_CLASS[current["ontologyClass"]]
        merged = {**current, **patch.properties, "updatedAt": datetime.now(UTC)}
        validated = model.model_validate(merged)
        properties = {
            **patch.properties,
            "updatedAt": validated.updated_at.isoformat(),
        }
        result = self.coordinator.execute(
            idempotency_key=idempotency_key,
            operation=f"patch_{validated.ontology_class}",
            payload={"ontologyId": ontology_id, **properties},
            graph_write=lambda: self.graph.patch(ontology_id, properties),
        )
        if result is None:
            raise EntityNotFound(f"Entity {ontology_id} does not exist", ontology_term=ontology_id)
        return dict(result)

    def delete(self, ontology_id: str, idempotency_key: str) -> dict[str, Any] | None:
        self.get(ontology_id)

        def graph_write() -> dict[str, Any]:
            if self.graph.hard_delete_if_unlinked(ontology_id):
                return {"ontologyId": ontology_id, "deleted": True}
            archived = self.graph.archive(ontology_id)
            if archived is None:
                raise EntityNotFound(f"Entity {ontology_id} does not exist", ontology_term=ontology_id)
            return archived

        result = self.coordinator.execute(
            idempotency_key=idempotency_key,
            operation="delete_entity",
            payload={"ontologyId": ontology_id},
            graph_write=graph_write,
        )
        result_dict = dict(result)
        return None if result_dict.get("deleted") else result_dict

    def link(self, command: RelationshipCommand, idempotency_key: str) -> dict[str, Any]:
        relationship = command.relationship.value
        if relationship == "primaryAssignedTo":
            self.validator.validate_primary_assignment(command.object_id, command.subject_id)
        self.validator.validate_relationship(command.subject_id, relationship, command.object_id)

        def graph_write() -> dict[str, Any]:
            self.graph.link(command.subject_id, relationship, command.object_id)
            return {
                "ontologyId": command.subject_id,
                "relationship": relationship,
                "objectId": command.object_id,
            }

        return dict(
            self.coordinator.execute(
                idempotency_key=idempotency_key,
                operation=f"link_{relationship}",
                payload=command,
                graph_write=graph_write,
            )
        )

    def unlink(self, command: RelationshipCommand, idempotency_key: str) -> dict[str, Any]:
        relationship = command.relationship.value
        self.validator.validate_relationship(command.subject_id, relationship, command.object_id)

        def graph_write() -> dict[str, Any]:
            self.graph.unlink(command.subject_id, relationship, command.object_id)
            return {
                "ontologyId": command.subject_id,
                "relationship": relationship,
                "objectId": command.object_id,
                "deleted": True,
            }

        return dict(
            self.coordinator.execute(
                idempotency_key=idempotency_key,
                operation=f"unlink_{relationship}",
                payload=command,
                graph_write=graph_write,
            )
        )
