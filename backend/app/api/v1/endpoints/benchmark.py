from fastapi import APIRouter, File, UploadFile, Form, Depends
from app.services.inference_service import InferenceService
from app.api.v1.dependencies import get_inference_service

router = APIRouter()

@router.post("/benchmark")
async def run_benchmark(
    file: UploadFile = File(...),
    model_id: str = Form("yolov8n"),
    task: str = Form("detect"),
    num_requests: int = Form(100),
    concurrency: int = Form(10),
    tenant_id: str = Form("default"),
    service: InferenceService = Depends(get_inference_service)
):
    return await service.run_benchmark(file, model_id, task, num_requests, concurrency, tenant_id)