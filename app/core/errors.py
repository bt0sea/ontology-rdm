from __future__ import annotations

from typing import Any


class OntologyDomainError(RuntimeError):
    status_code = 400
    code = "ONTOLOGY_DOMAIN_ERROR"

    def __init__(
        self,
        message: str,
        *,
        ontology_term: str | None = None,
        axiom_or_rule_id: str | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.ontology_term = ontology_term
        self.axiom_or_rule_id = axiom_or_rule_id
        self.details = details or {}

    def as_dict(self) -> dict[str, Any]:
        return {
            "code": self.code,
            "message": self.message,
            "ontologyTerm": self.ontology_term,
            "axiomOrRuleId": self.axiom_or_rule_id,
            "details": self.details,
        }


class AxiomViolation(OntologyDomainError):
    status_code = 409
    code = "AXIOM_VIOLATION"


class EntityNotFound(OntologyDomainError):
    status_code = 404
    code = "ENTITY_NOT_FOUND"


class StorageUnavailable(OntologyDomainError):
    status_code = 503
    code = "STORAGE_UNAVAILABLE"
