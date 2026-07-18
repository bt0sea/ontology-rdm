from __future__ import annotations

from datetime import date
from typing import Protocol

from app.core.errors import AxiomViolation, EntityNotFound
from app.ontology.registry import OntologyRegistry


class ValidationGraph(Protocol):
    def active_primary_tasks(self, personnel_id: str, excluding_task_id: str | None = None) -> list[str]: ...

    def logged_hours_for_day(self, personnel_id: str, work_date: date) -> float: ...

    def entity_labels(self, ontology_id: str) -> set[str]: ...


class OntologyValidator:
    """Executes OWL-derived constraints that require closed-world graph checks."""

    def __init__(self, registry: OntologyRegistry, graph: ValidationGraph) -> None:
        self.registry = registry
        self.graph = graph

    def validate_primary_assignment(self, personnel_id: str, task_id: str) -> None:
        active_tasks = self.graph.active_primary_tasks(personnel_id, excluding_task_id=task_id)
        if active_tasks:
            raise AxiomViolation(
                "A person cannot own more than one active primary task",
                ontology_term="primaryAssignedTo",
                axiom_or_rule_id="AXIOM-SINGLE-ACTIVE-PRIMARY",
                details={"personnelId": personnel_id, "activeTaskIds": active_tasks},
            )

    def validate_work_log(self, personnel_id: str, work_date: date, hours: float) -> None:
        existing_hours = self.graph.logged_hours_for_day(personnel_id, work_date)
        if hours < 0 or hours > 24 or existing_hours + hours > 24:
            raise AxiomViolation(
                "Daily logged hours cannot exceed 24",
                ontology_term="loggedHours",
                axiom_or_rule_id="AXIOM-DAILY-HOURS-LIMIT",
                details={
                    "personnelId": personnel_id,
                    "workDate": work_date.isoformat(),
                    "existingHours": existing_hours,
                    "submittedHours": hours,
                },
            )

    def validate_relationship(self, subject_id: str, relationship: str, object_id: str) -> None:
        relation = self.registry.object_property(relationship)
        self._validate_irreflexive(relation.irreflexive, subject_id, relationship, object_id)

        subject_labels = self.graph.entity_labels(subject_id)
        object_labels = self.graph.entity_labels(object_id)
        if not subject_labels:
            raise EntityNotFound(f"Entity {subject_id} does not exist", ontology_term=subject_id)
        if not object_labels:
            raise EntityNotFound(f"Entity {object_id} does not exist", ontology_term=object_id)

        self._validate_relation_labels(relationship, relation.domain, relation.range, subject_labels, object_labels)

    def validate_new_subject_relationship(
        self,
        subject_class: str,
        subject_id: str,
        relationship: str,
        object_id: str,
    ) -> None:
        relation = self.registry.object_property(relationship)
        self._validate_irreflexive(relation.irreflexive, subject_id, relationship, object_id)
        subject_labels = self.registry.labels_for_business_class(subject_class)
        object_labels = self.graph.entity_labels(object_id)
        if not object_labels:
            raise EntityNotFound(f"Entity {object_id} does not exist", ontology_term=object_id)
        self._validate_relation_labels(relationship, relation.domain, relation.range, subject_labels, object_labels)

    def _validate_relation_labels(
        self,
        relationship: str,
        domain: str,
        range_class: str,
        subject_labels: set[str],
        object_labels: set[str],
    ) -> None:
        valid_domain = self.registry.labels_match_class(subject_labels, domain)
        valid_range = self.registry.labels_match_class(object_labels, range_class)
        if not valid_domain or not valid_range:
            raise AxiomViolation(
                f"{relationship} requires {domain} -> {range_class}",
                ontology_term=relationship,
                axiom_or_rule_id="AXIOM-RELATION-DOMAIN-RANGE",
                details={
                    "subjectLabels": sorted(subject_labels),
                    "objectLabels": sorted(object_labels),
                },
            )

    @staticmethod
    def _validate_irreflexive(irreflexive: bool, subject_id: str, relationship: str, object_id: str) -> None:
        if irreflexive and subject_id == object_id:
            raise AxiomViolation(
                f"{relationship} cannot reference the same entity",
                ontology_term=relationship,
                axiom_or_rule_id="AXIOM-IRREFLEXIVE-RELATION",
            )
