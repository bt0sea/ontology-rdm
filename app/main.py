from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.api.router import api_router
from app.core.config import Settings
from app.core.errors import OntologyDomainError
from app.ontology.registry import OntologyRegistry, UnknownOntologyTerm
from app.repositories.graph import GraphStorageUnavailable
from app.repositories.ledger import IdempotencyConflict
from app.startup import application_lifespan


def create_app(
    *,
    run_lifespan: bool = True,
    resource_service: Any = None,
    artifact_service: Any = None,
    inference_service: Any = None,
    analytics_service: Any = None,
    integration_service: Any = None,
    registry: OntologyRegistry | None = None,
    frontend_dir: Path | None = None,
) -> FastAPI:
    """Create the FastAPI application.

    The flag lets isolated route tests opt out of database startup work once
    the production lifespan is added.
    """

    application = FastAPI(
        title="Ontology R&D Management",
        version="0.1.0",
        lifespan=application_lifespan if run_lifespan else None,
    )
    application.state.run_lifespan = run_lifespan
    application.state.resource_service = resource_service
    application.state.artifact_service = artifact_service
    application.state.inference_service = inference_service
    application.state.analytics_service = analytics_service
    application.state.integration_service = integration_service
    application.state.registry = registry
    application.include_router(api_router)

    @application.exception_handler(OntologyDomainError)
    async def ontology_error_handler(_request: Request, error: OntologyDomainError) -> JSONResponse:
        return JSONResponse(status_code=error.status_code, content=error.as_dict())

    @application.exception_handler(RequestValidationError)
    async def request_validation_error_handler(_request: Request, error: RequestValidationError) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content={
                "code": "REQUEST_VALIDATION_ERROR",
                "message": "Request does not satisfy the ontology API contract",
                "ontologyTerm": None,
                "axiomOrRuleId": None,
                "details": {"errors": jsonable_encoder(error.errors())},
            },
        )

    @application.exception_handler(UnknownOntologyTerm)
    async def unknown_term_handler(_request: Request, error: UnknownOntologyTerm) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content={
                "code": "UNKNOWN_ONTOLOGY_TERM",
                "message": str(error),
                "ontologyTerm": error.name,
                "axiomOrRuleId": None,
                "details": {"kind": error.kind},
            },
        )

    @application.exception_handler(IdempotencyConflict)
    async def idempotency_handler(_request: Request, error: IdempotencyConflict) -> JSONResponse:
        return JSONResponse(
            status_code=409,
            content={
                "code": "IDEMPOTENCY_CONFLICT",
                "message": str(error),
                "ontologyTerm": None,
                "axiomOrRuleId": None,
                "details": {},
            },
        )

    @application.exception_handler(GraphStorageUnavailable)
    async def graph_storage_handler(_request: Request, error: GraphStorageUnavailable) -> JSONResponse:
        return JSONResponse(
            status_code=503,
            content={
                "code": "STORAGE_UNAVAILABLE",
                "message": str(error),
                "ontologyTerm": None,
                "axiomOrRuleId": None,
                "details": {},
            },
        )

    @application.get("/health", tags=["operations"])
    def health() -> dict[str, str]:
        return {"status": "ok", "service": "ontology-rdm"}

    if frontend_dir is not None and (frontend_dir / "index.html").is_file():
        index_file = frontend_dir / "index.html"
        assets_dir = frontend_dir / "assets"
        if assets_dir.is_dir():
            application.mount(
                "/assets",
                StaticFiles(directory=assets_dir),
                name="frontend-assets",
            )

        @application.get("/", include_in_schema=False)
        def frontend_index() -> FileResponse:
            return FileResponse(index_file)

        @application.get("/{frontend_path:path}", include_in_schema=False)
        def frontend_fallback(frontend_path: str) -> FileResponse:
            reserved_prefixes = {
                "assets",
                "docs",
                "health",
                "openapi.json",
                "redoc",
                "v1",
            }
            if frontend_path.split("/", maxsplit=1)[0] in reserved_prefixes:
                raise HTTPException(status_code=404)
            return FileResponse(index_file)

    return application


app = create_app(frontend_dir=Settings().frontend_dir)
