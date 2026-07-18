from typing import Any

from fastapi import APIRouter, Depends

from app.api.dependencies import get_analytics_service, get_inference_service
from app.models.commands import InferenceRequest

router = APIRouter(prefix="/inference", tags=["inference"])


@router.post("/run")
def run_inference(
    request: InferenceRequest,
    service: Any = Depends(get_inference_service),
) -> Any:
    return service.run(request)


@router.get("/warnings")
def list_warnings(service: Any = Depends(get_analytics_service)) -> Any:
    return service.inference_warnings()
