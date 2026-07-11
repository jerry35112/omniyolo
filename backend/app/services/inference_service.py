import time
import cv2
import numpy as np
from fastapi import UploadFile, HTTPException
from app.models.schemas import InferenceResponse
from app.core.scheduler.model_pool import ModelPool
from app.core.scheduler.version_detector import detect_version
from app.core.adapters.yolo_adapter import postprocess_yolov8
from app.core.adapters.yolo_seg_adapter import postprocess_yolov8_seg
from app.core.adapters.yolo_pose_adapter import postprocess_yolov8_pose
from app.core.adapters.yolo_obb_adapter import postprocess_yolov8_obb
from app.core.fault_tolerance import get_circuit_breaker, ModelPoolIsolation, inference_timeout, TimeoutError
from app.core.observability import inference_counter, inference_duration_histogram
from app.core.benchmark import run_benchmark as benchmark_runner
from opentelemetry import trace

class InferenceService:
    def __init__(self):
        self.tracer = trace.get_tracer(__name__)

    async def predict(self, file: UploadFile, model_id: str, task: str, tenant_id: str):
        pool = ModelPoolIsolation.get_pool(tenant_id)
        breaker = get_circuit_breaker(model_id)
        
        if not breaker.is_closed:
            raise HTTPException(status_code=503, detail="服务暂时不可用（熔断器打开）")
        
        contents = await file.read()
        np_arr = np.frombuffer(contents, np.uint8)
        img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        if img is None:
            raise HTTPException(status_code=400, detail="无效的图片格式")
        
        try:
            async with inference_timeout(seconds=30):
                result = self._run_inference(img, pool, model_id, task)
            breaker.record_success()
            return result
        except TimeoutError as e:
            breaker.record_failure()
            raise HTTPException(status_code=504, detail=str(e))
        except Exception as e:
            breaker.record_failure()
            raise

    def _run_inference(self, image_np, pool, model_id, task, conf=0.25, iou=0.45, max_det=300):
        with self.tracer.start_as_current_span("inference") as span:
            span.set_attribute("model_id", model_id)
            span.set_attribute("task", task)
            start_time = time.time()
            
            backend = pool.get_model(model_id)
            raw_results = backend.forward(image_np)
            
            if task == "segment":
                data = postprocess_yolov8_seg(raw_results, max_det)
            elif task == "pose":
                data = postprocess_yolov8_pose(raw_results, max_det)
            elif task == "obb":
                data = postprocess_yolov8_obb(raw_results, max_det)
            else:
                data = postprocess_yolov8(raw_results, max_det)
            
            version = detect_version(backend.model_path)
            latency = (time.time() - start_time) * 1000
            
            span.set_attribute("model_version", version)
            span.set_attribute("latency_ms", latency)
            
            if inference_counter:
                inference_counter.add(1, attributes={"model_id": model_id, "task": task, "model_version": version})
            if inference_duration_histogram:
                inference_duration_histogram.record(latency, attributes={"model_id": model_id, "task": task})
            
            metadata = {
                "model_version": version,
                "backend_used": "PyTorch" if "pt" in backend.model_path else "ONNX",
                "total_latency_ms": round(latency, 2)
            }
            return InferenceResponse(code=0, message="success", data=data, metadata=metadata)

    async def predict_json(self, request: dict, tenant_id: str):
        # 简化实现，可复用 predict
        # 实际应解析 request 中的 image (base64) 等
        pass

    async def run_benchmark(self, file, model_id, task, num_requests, concurrency):
        contents = await file.read()
        result = await benchmark_runner(
            model_id=model_id,
            task=task,
            image_data=contents,
            num_requests=num_requests,
            concurrency=concurrency,
            timeout=60.0
        )
        return result