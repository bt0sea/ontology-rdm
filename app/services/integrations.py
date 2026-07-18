from __future__ import annotations

from collections.abc import Callable
from typing import Any

from app.integrations.common import IntegrationBatch
from app.integrations.git import map_git_event
from app.integrations.jira import map_jira_event
from app.ontology.validator import OntologyValidator
from app.repositories.graph import Neo4jGraphRepository
from app.repositories.ledger import LedgerRepository
from app.services.write_coordinator import WriteCoordinator


class IntegrationService:
    def __init__(
        self,
        *,
        graph: Neo4jGraphRepository,
        validator: OntologyValidator,
        ledger: LedgerRepository,
        coordinator: WriteCoordinator,
    ) -> None:
        self.graph = graph
        self.validator = validator
        self.ledger = ledger
        self.coordinator = coordinator

    def process_git(self, payload: dict[str, Any]) -> dict[str, Any]:
        return self._process("git", payload, map_git_event)

    def process_jira(self, payload: dict[str, Any]) -> dict[str, Any]:
        return self._process("jira", payload, map_jira_event)

    def _process(
        self,
        source: str,
        payload: dict[str, Any],
        mapper: Callable[[dict[str, Any]], IntegrationBatch],
    ) -> dict[str, Any]:
        event_id = str(payload["event_id"])
        payload_hash = WriteCoordinator.payload_hash(payload)
        event = self.ledger.begin_integration_event(source, event_id, payload_hash)
        if event.status == "succeeded":
            return {"status": "succeeded", "resultId": event.result_id, "idempotent": True}
        batch = mapper(payload)

        def graph_write() -> dict[str, Any]:
            for entity in batch.entities:
                existing = self.graph.get(entity.ontology_id)
                if existing is None:
                    self.graph.create(entity)
                else:
                    properties = entity.model_dump(
                        by_alias=True,
                        mode="json",
                        exclude={"ontology_class"},
                        exclude_none=True,
                    )
                    self.graph.patch(entity.ontology_id, properties)
            for command in batch.relationships:
                self.validator.validate_relationship(
                    command.subject_id,
                    command.relationship.value,
                    command.object_id,
                )
                self.graph.link(
                    command.subject_id,
                    command.relationship.value,
                    command.object_id,
                )
            return {"ontologyId": event_id, "status": "succeeded"}

        try:
            result = self.coordinator.execute(
                idempotency_key=f"integration:{source}:{event_id}",
                operation=f"sync_{source}_event",
                payload=payload,
                graph_write=graph_write,
            )
            self.ledger.complete_integration_event(source, event_id, event_id)
            return {"status": "succeeded", "resultId": result["ontologyId"]}
        except Exception as error:
            self.ledger.fail_integration_event(
                source,
                event_id,
                {"code": type(error).__name__, "message": str(error)},
            )
            raise
