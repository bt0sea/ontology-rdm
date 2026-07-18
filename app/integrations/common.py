from __future__ import annotations

import hashlib
from dataclasses import dataclass

from app.models.commands import RelationshipCommand
from app.models.entities import OntologyEntity


@dataclass(frozen=True, slots=True)
class IntegrationBatch:
    event_id: str
    entities: tuple[OntologyEntity, ...]
    relationships: tuple[RelationshipCommand, ...]


def stable_ontology_id(prefix: str, external_id: str) -> str:
    digest = hashlib.sha256(external_id.encode("utf-8")).hexdigest()[:16].upper()
    return f"{prefix}-{digest}"


def jira_task_ontology_id(issue_key: str) -> str:
    return stable_ontology_id("JIRA-TASK", issue_key)
