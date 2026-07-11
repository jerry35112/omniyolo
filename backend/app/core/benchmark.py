import asyncio
import time
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from typing import List, Dict, Any
import cv2

from app.core.scheduler.model_pool import ModelPool
from app.core.scheduler.version_detector import detect_version
from app.core.adapters.yolo_adapter import postprocess_yolov8
from app.core.adapters.yolo_seg_adapter import postprocess_yolov8_seg
from app.core.adapters.yolo_pose_adapter import postprocess_yolov8_pose
from app.core.adapters.yolo_obb_adapter import postprocess_yolov8_obb

_executor = ThreadPoolExecutor(max_workers=20)

async def run_benchmark(
    model_id: str,
    task: str,
    image_data: bytes,
    num_requests: int = 100,
    concurrency: int = 10,
    timeout: float = 60.0
) -> Dict[str, Any]:
    np_arr = np.frombuffer(image_data, np.uint8)
    img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("无效的图片数据")

    loop = asyncio.get_event_loop()
    model = await loop.run_in_executor(None, ModelPool.get_model, model_id)

    async def single_inference() -> Dict[str, Any]:
        start = time.time()
        try:
            result = await loop.run_in_executor(
                _executor,
                model.forward,
                img.copy()
            )
            if task == "segment":
                _ = postprocess_yolov8_seg(result, 300)
            elif task == "pose":
                _ = postprocess_yolov8_pose(result, 300)
            elif task == "obb":
                _ = postprocess_yolov8_obb(result, 300)
            else:
                _ = postprocess_yolov8(result, 300)
            elapsed = (time.time() - start) * 1000
            return {"success": True, "latency": elapsed}
        except Exception as e:
            elapsed = (time.time() - start) * 1000
            return {"success": False, "latency": elapsed, "error": str(e)}

    semaphore = asyncio.Semaphore(concurrency)
    async def limited_inference():
        async with semaphore:
            return await single_inference()

    tasks = [limited_inference() for _ in range(num_requests)]

    try:
        results = await asyncio.wait_for(asyncio.gather(*tasks), timeout=timeout)
    except asyncio.TimeoutError:
        completed = [t for t in tasks if t.done()]
        pending = [t for t in tasks if not t.done()]
        for p in pending:
            p.cancel()
        results = []
        for c in completed:
            try:
                res = c.result()
                results.append(res)
            except Exception as e:
                results.append({"success": False, "latency": 0, "error": str(e)})
        for _ in pending:
            results.append({"success": False, "latency": 0, "error": "Timeout"})

    success_latencies = [r["latency"] for r in results if r["success"]]
    failures = [r for r in results if not r["success"]]
    success_count = len(success_latencies)
    failure_count = len(failures)

    if success_latencies:
        sorted_lat = sorted(success_latencies)
        p50 = np.percentile(sorted_lat, 50)
        p95 = np.percentile(sorted_lat, 95)
        p99 = np.percentile(sorted_lat, 99)
        qps = success_count / (sum(sorted_lat) / 1000) if sum(sorted_lat) > 0 else 0
    else:
        p50 = p95 = p99 = 0
        qps = 0

    errors = [f["error"] for f in failures if f.get("error")]

    return {
        "success": True,
        "total_requests": num_requests,
        "success_count": success_count,
        "failure_count": failure_count,
        "latency_ms": success_latencies,
        "qps": qps,
        "p50": p50,
        "p95": p95,
        "p99": p99,
        "errors": errors
    }