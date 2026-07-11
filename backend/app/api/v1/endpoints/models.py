from fastapi import APIRouter, Depends
from app.services.registry_service import RegistryService
from app.api.v1.dependencies import get_registry_service
from app.core.adapters.factory import AdapterFactory
import os
import glob

router = APIRouter()

@router.get("/models")
async def get_available_models(service: RegistryService = Depends(get_registry_service)):
    models = []
    models.extend([
        {"id": "yolov8n", "name": "YOLOv8 Nano (PyTorch)", "backend": "pytorch", "task": "detect"},
        {"id": "yolov8n_onnx", "name": "YOLOv8 Nano (ONNX)", "backend": "onnx", "task": "detect"},
    ])
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    profile_dir = os.path.join(base_dir, "config", "model_profiles")
    if os.path.exists(profile_dir):
        for yaml_file in glob.glob(os.path.join(profile_dir, "*.yaml")):
            profile_name = os.path.splitext(os.path.basename(yaml_file))[0]
            try:
                config = AdapterFactory.load_profile(profile_name)
                model_cfg = config.get('model', {})
                version = model_cfg.get('version', 'unknown')
                task = model_cfg.get('task', 'detect')
                default_weights = model_cfg.get('default_weights', '')
                name = f"YOLO {version} ({task}) [声明式]"
                if default_weights:
                    name += f" - {default_weights}"
                models.append({
                    "id": profile_name,
                    "name": name,
                    "backend": "auto",
                    "task": task
                })
            except Exception as e:
                print(f"加载 YAML {profile_name} 失败: {e}")
    registered = service.list_models(status="active", tenant_id="default")
    for m in registered:
        models.append({
            "id": m["id"],
            "name": f"{m['name']} v{m['version']} [注册]",
            "backend": m.get("backend", "auto"),
            "task": m.get("task", "detect")
        })
    return {"models": models}