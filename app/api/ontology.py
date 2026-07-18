from typing import Any

from fastapi import APIRouter, Depends
from pydantic import Field, ValidationError

from app.api.dependencies import get_registry
from app.models.base import OntologyModel
from app.models.entities import ENTITY_MODEL_BY_CLASS
from app.ontology.registry import OntologyRegistry, UnknownOntologyTerm
from app.ontology.terms import TOP_CLASSES

router = APIRouter(prefix="/ontology", tags=["ontology"])


class OntologyValidationRequest(OntologyModel):
    ontology_class: str = Field(alias="ontologyClass")
    properties: dict[str, Any]
    relationships: list[str] = Field(default_factory=list)


def _class_catalog(registry: OntologyRegistry) -> list[dict[str, Any]]:
    return [
        {
            "name": term.name,
            "iri": str(term.iri),
            "parents": list(term.parents),
            "topClass": term.top_class,
            "label": term.label,
            "unionMembers": sorted(term.union_members),
        }
        for term in sorted(registry.classes.values(), key=lambda item: item.name)
    ]


def _object_property_catalog(registry: OntologyRegistry) -> list[dict[str, Any]]:
    return [
        {
            "name": term.name,
            "iri": str(term.iri),
            "domain": term.domain,
            "range": term.range,
            "inverse": term.inverse,
            "functional": term.functional,
            "irreflexive": term.irreflexive,
        }
        for term in sorted(registry.object_properties.values(), key=lambda item: item.name)
    ]


def _data_property_catalog(registry: OntologyRegistry) -> list[dict[str, Any]]:
    return [
        {
            "name": term.name,
            "iri": str(term.iri),
            "domain": term.domain,
            "range": term.range,
            "pythonType": term.python_type.__name__,
            "functional": term.functional,
            "minimum": term.minimum,
            "maximum": term.maximum,
        }
        for term in sorted(registry.data_properties.values(), key=lambda item: item.name)
    ]


def _rule_catalog(registry: OntologyRegistry) -> list[dict[str, Any]]:
    return [
        {
            "ruleId": term.rule_id,
            "iri": str(term.iri),
            "mappingKey": term.mapping_key,
            "enabled": term.enabled,
            "severity": term.severity,
            "threshold": term.threshold,
            "secondaryThreshold": term.secondary_threshold,
            "tertiaryThreshold": term.tertiary_threshold,
            "windowDays": term.window_days,
        }
        for term in sorted(registry.rules.values(), key=lambda item: item.rule_id)
    ]


@router.get("/metadata")
def ontology_metadata(registry: OntologyRegistry = Depends(get_registry)) -> dict[str, Any]:
    return {
        "namespace": "https://w3id.org/rdm/ontology#",
        "topLevelClasses": sorted(TOP_CLASSES),
        "topLevelClassCount": len(TOP_CLASSES),
        "businessClassCount": len(registry.business_class_names),
        "dataPropertyCount": len(registry.data_properties),
        "objectPropertyCount": len(registry.object_properties),
        "ruleCount": len(registry.rules),
        "enabledRuleCount": sum(rule.enabled for rule in registry.rules.values()),
        "classes": _class_catalog(registry),
        "objectProperties": _object_property_catalog(registry),
        "dataProperties": _data_property_catalog(registry),
        "rules": _rule_catalog(registry),
    }


@router.post("/validate")
def validate_ontology_payload(
    request: OntologyValidationRequest,
    registry: OntologyRegistry = Depends(get_registry),
) -> dict[str, Any]:
    violations: list[dict[str, Any]] = []
    try:
        registry.class_term(request.ontology_class)
        model = ENTITY_MODEL_BY_CLASS[request.ontology_class]
        model.model_validate({"ontologyClass": request.ontology_class, **request.properties})
        for relationship in request.relationships:
            registry.object_property(relationship)
    except (UnknownOntologyTerm, KeyError) as error:
        violations.append({"type": "unknownOntologyTerm", "message": str(error)})
    except ValidationError as error:
        violations.extend(
            {
                "type": item["type"],
                "location": [str(value) for value in item["loc"]],
                "message": item["msg"],
            }
            for item in error.errors()
        )
    return {
        "valid": not violations,
        "resolvedClass": request.ontology_class,
        "resolvedRelationships": request.relationships if not violations else [],
        "violations": violations,
    }
