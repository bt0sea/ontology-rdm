from fastapi import APIRouter

from app.api import (
    analytics,
    artifacts,
    inference,
    integrations,
    ontology,
    personnel,
    projects,
    tasks,
    work_logs,
)

api_router = APIRouter(prefix="/v1")
api_router.include_router(personnel.router)
api_router.include_router(projects.router)
api_router.include_router(tasks.router)
api_router.include_router(artifacts.router)
api_router.include_router(work_logs.router)
api_router.include_router(inference.router)
api_router.include_router(analytics.router)
api_router.include_router(integrations.router)
api_router.include_router(ontology.router)
