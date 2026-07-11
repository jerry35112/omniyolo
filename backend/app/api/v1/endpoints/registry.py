from fastapi import APIRouter, HTTPException, Form, Depends
from app.services.registry_service import RegistryService
from app.api.v1.dependencies import get_registry_service

router = APIRouter()

@router.post("/models")
async def register_model(
    name: str = Form(...),
    version: str = Form(...),
    task: str = Form("detect"),
    weights_path: str = Form(...),
    backend: str = Form("auto"),
    description: str = Form(""),
    tenant_id: str = Form("default"),
    service: RegistryService = Depends(get_registry_service)
):
    try:
        return service.register_model(name, version, task, weights_path, backend, description, tenant_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/models")
async def list_registered_models(
    status: str = None,
    tenant_id: str = "default",
    service: RegistryService = Depends(get_registry_service)
):
    return service.list_models(status, tenant_id)

@router.get("/models/{model_id}")
async def get_model(
    model_id: str,
    tenant_id: str = "default",
    service: RegistryService = Depends(get_registry_service)
):
    model = service.get_model(model_id, tenant_id)
    if not model:
        raise HTTPException(status_code=404, detail="模型不存在")
    return model

@router.patch("/models/{model_id}/status")
async def update_status(
    model_id: str,
    status: str = Form(...),
    tenant_id: str = Form("default"),
    service: RegistryService = Depends(get_registry_service)
):
    if status not in ["active", "inactive", "deprecated"]:
        raise HTTPException(status_code=400, detail="无效的状态")
    if service.update_status(model_id, status, tenant_id):
        return {"code": 0, "message": "状态已更新"}
    raise HTTPException(status_code=404, detail="模型不存在")

@router.delete("/models/{model_id}")
async def delete_model(
    model_id: str,
    tenant_id: str = "default",
    service: RegistryService = Depends(get_registry_service)
):
    if service.delete_model(model_id, tenant_id):
        return {"code": 0, "message": "已删除"}
    raise HTTPException(status_code=404, detail="模型不存在")