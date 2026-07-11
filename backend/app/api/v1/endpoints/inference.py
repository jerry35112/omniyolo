from fastapi import APIRouter, File, UploadFile, HTTPException, Form, Depends
from app.services.inference_service import InferenceService
from app.api.v1.dependencies import get_inference_service
from app.models.schemas import InferenceRequest, InferenceResponse

router = APIRouter()

@router.post("/predict", response_model=InferenceResponse)
async def predict_file(
    file: UploadFile = File(...),
    model_id: str = Form("yolov8n"),
    task: str = Form("detect"),
    tenant_id: str = Form("default"),
    service: InferenceService = Depends(get_inference_service)
):
    return await service.predict(file, model_id, task, tenant_id)

@router.post("/predict-json", response_model=InferenceResponse)
async def predict_json(
    request: InferenceRequest,
    tenant_id: str = "default",
    service: InferenceService = Depends(get_inference_service)
):
    return await service.predict_json(request, tenant_id)