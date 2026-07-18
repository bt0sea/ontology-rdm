from __future__ import annotations

from collections.abc import AsyncIterator, Mapping
from contextlib import asynccontextmanager

from fastapi import FastAPI
from neo4j import GraphDatabase
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings
from app.models.entities import ENTITY_MODEL_BY_CLASS, OntologyEntity
from app.ontology.registry import OntologyRegistry
from app.ontology.rules import RuleCatalog
from app.ontology.validator import OntologyValidator
from app.repositories.graph import Neo4jGraphRepository
from app.repositories.ledger import LedgerRepository
from app.services.analytics import AnalyticsService
from app.services.artifacts import ArtifactService
from app.services.inference import InferenceService
from app.services.integrations import IntegrationService
from app.services.resources import OntologyResourceService
from app.services.write_coordinator import WriteCoordinator


def validate_runtime_contract(
    registry: OntologyRegistry,
    *,
    model_map: Mapping[str, type[OntologyEntity]] = ENTITY_MODEL_BY_CLASS,
) -> None:
    model_names = set(model_map)
    if model_names != registry.business_class_names:
        missing = sorted(registry.business_class_names - model_names)
        extra = sorted(model_names - registry.business_class_names)
        raise RuntimeError(f"Ontology model coverage mismatch; missing={missing}, extra={extra}")

    for class_name, model in model_map.items():
        if model.model_fields["ontology_class"].default != class_name:
            raise RuntimeError(f"Model discriminator mismatch for {class_name}")
        for field_name, field in model.model_fields.items():
            alias = field.alias or field_name
            if alias != "ontologyClass" and not registry.has_data_property(alias):
                raise RuntimeError(f"Model field is not an ontology property: {class_name}.{alias}")

    RuleCatalog(registry).assert_complete()


@asynccontextmanager
async def application_lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = Settings()
    registry = OntologyRegistry.load(settings.ontology_path)
    validate_runtime_contract(registry)

    driver = GraphDatabase.driver(
        settings.neo4j_uri,
        auth=(settings.neo4j_user, settings.neo4j_password),
    )
    driver.verify_connectivity()
    engine = create_engine(settings.mysql_dsn, pool_pre_ping=True)
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))

    graph = Neo4jGraphRepository(registry, driver)
    session_factory = sessionmaker(engine, class_=Session, expire_on_commit=False)
    ledger = LedgerRepository(session_factory)
    validator = OntologyValidator(registry, graph)
    coordinator = WriteCoordinator(ledger)
    resources = OntologyResourceService(graph, validator, coordinator)

    app.state.settings = settings
    app.state.registry = registry
    app.state.graph = graph
    app.state.ledger = ledger
    app.state.resource_service = resources
    app.state.artifact_service = ArtifactService(
        graph=graph,
        validator=validator,
        coordinator=coordinator,
        upload_dir=settings.upload_dir,
        max_upload_bytes=settings.max_upload_bytes,
        resources=resources,
    )
    app.state.inference_service = InferenceService(
        graph=graph,
        catalog=RuleCatalog(registry),
    )
    app.state.analytics_service = AnalyticsService(graph)
    app.state.integration_service = IntegrationService(
        graph=graph,
        validator=validator,
        ledger=ledger,
        coordinator=coordinator,
    )

    try:
        yield
    finally:
        driver.close()
        engine.dispose()
