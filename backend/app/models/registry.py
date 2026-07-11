import json
import os
from datetime import datetime
from typing import Dict, Optional, List

MODEL_REGISTRY_FILE = "model_registry.json"

class ModelRegistry:
    @classmethod
    def _load(cls) -> Dict:
        if os.path.exists(MODEL_REGISTRY_FILE):
            with open(MODEL_REGISTRY_FILE, 'r') as f:
                return json.load(f)
        return {"models": []}

    @classmethod
    def _save(cls, data: Dict):
        with open(MODEL_REGISTRY_FILE, 'w') as f:
            json.dump(data, f, indent=2)

    @classmethod
    def register_model(cls, name: str, version: str, task: str, 
                       weights_path: str, backend: str = "auto",
                       description: str = "") -> Dict:
        registry = cls._load()
        model_id = f"{name}_{version}".replace(".", "_")
        for m in registry["models"]:
            if m["id"] == model_id:
                raise ValueError(f"模型 {model_id} 已存在")
        entry = {
            "id": model_id, "name": name, "version": version,
            "task": task, "weights_path": weights_path, "backend": backend,
            "description": description, "status": "active",
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "stats": {"total_calls": 0, "avg_latency": 0, "error_rate": 0}
        }
        registry["models"].append(entry)
        cls._save(registry)
        return entry

    @classmethod
    def list_models(cls, status: Optional[str] = None) -> List[Dict]:
        registry = cls._load()
        models = registry["models"]
        if status:
            models = [m for m in models if m["status"] == status]
        return models

    @classmethod
    def get_model(cls, model_id: str) -> Optional[Dict]:
        registry = cls._load()
        for m in registry["models"]:
            if m["id"] == model_id:
                return m
        return None

    @classmethod
    def update_status(cls, model_id: str, status: str) -> bool:
        registry = cls._load()
        for m in registry["models"]:
            if m["id"] == model_id:
                m["status"] = status
                m["updated_at"] = datetime.now().isoformat()
                cls._save(registry)
                return True
        return False

    @classmethod
    def delete_model(cls, model_id: str) -> bool:
        registry = cls._load()
        for i, m in enumerate(registry["models"]):
            if m["id"] == model_id:
                del registry["models"][i]
                cls._save(registry)
                return True
        return False