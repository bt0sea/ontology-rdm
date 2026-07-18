from typing import Any

from fastapi import Request

from app.core.errors import StorageUnavailable
from app.ontology.registry import OntologyRegistry


def get_resource_service(request: Request) -> Any:
    service = getattr(request.app.state, "resource_service", None)
    if service is None:
        raise StorageUnavailable("Ontology resource service is not initialized")
    return service


def get_artifact_service(request: Request) -> Any:
    service = getattr(request.app.state, "artifact_service", None)
    if service is None:
        raise StorageUnavailable("Ontology artifact service is not initialized")
    return service


def get_inference_service(request: Request) -> Any:
    service = getattr(request.app.state, "inference_service", None)
    if service is None:
        raise StorageUnavailable("Ontology inference service is not initialized")
    return service


def get_analytics_service(request: Request) -> Any:
    service = getattr(request.app.state, "analytics_service", None)
    if service is None:
        raise StorageUnavailable("Ontology analytics service is not initialized")
    return service


def get_integration_service(request: Request) -> Any:
    service = getattr(request.app.state, "integration_service", None)
    if service is None:
        raise StorageUnavailable("Ontology integration service is not initialized")
    return service


def get_registry(request: Request) -> OntologyRegistry:
    registry = getattr(request.app.state, "registry", None)
    if registry is None:
        raise StorageUnavailable("Ontology registry is not initialized")
    return registry
