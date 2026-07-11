import os
from app.core.backends.torch_backend import TorchBackend
from app.core.backends.onnx_backend import ONNXBackend
from app.core.adapters.factory import AdapterFactory
from app.core.observability import active_models_gauge, degradation_counter

class ModelPool:
    _instances = {}

    @classmethod
    def get_model(cls, model_id: str):
        if model_id in cls._instances:
            return cls._instances[model_id]

        fallback_chain = cls._build_fallback_chain(model_id)
        last_exception = None

        for backend_cls, weight_path in fallback_chain:
            try:
                if not os.path.exists(weight_path):
                    raise FileNotFoundError(f"权重文件不存在: {weight_path}")
                backend = backend_cls(weight_path)
                backend.warmup()
                cls._instances[model_id] = backend
                if active_models_gauge is not None:
                    active_models_gauge.add(1)
                if fallback_chain.index((backend_cls, weight_path)) > 0:
                    if degradation_counter is not None:
                        degradation_counter.add(1, attributes={
                            "model_id": model_id,
                            "from": fallback_chain[0][0].__name__,
                            "to": backend_cls.__name__
                        })
                    print(f"[降级] {model_id} 降级至 {backend_cls.__name__} ({weight_path})")
                return backend
            except Exception as e:
                last_exception = e
                print(f"[降级] 尝试 {backend_cls.__name__} ({weight_path}) 失败: {e}")
                continue

        raise RuntimeError(f"模型 {model_id} 所有后端加载失败: {last_exception}")

    @classmethod
    def _build_fallback_chain(cls, model_id: str) -> list:
        try:
            chain = AdapterFactory.get_fallback_chain(model_id)
            if chain:
                unique_chain = []
                seen = set()
                for bc, wp in chain:
                    key = (bc.__name__, wp)
                    if key not in seen:
                        seen.add(key)
                        unique_chain.append((bc, wp))
                return unique_chain
        except FileNotFoundError:
            pass
        except Exception as e:
            print(f"[警告] 加载模型 {model_id} 的降级配置失败: {e}，使用默认硬编码链")

        if model_id == "yolov8n":
            return [(TorchBackend, "yolov8n.pt"), (ONNXBackend, "yolov8n.onnx")]
        elif model_id == "yolov8n_onnx":
            return [(ONNXBackend, "yolov8n.onnx"), (TorchBackend, "yolov8n.pt")]
        else:
            base_name = model_id.replace("_onnx", "")
            return [(TorchBackend, f"{base_name}.pt"), (ONNXBackend, f"{base_name}.onnx")]