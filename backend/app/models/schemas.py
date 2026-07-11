from pydantic import BaseModel, Field, validator
from typing import Optional, List, Literal

class InferenceRequest(BaseModel):
    image: str = Field(..., description="图片路径/URL/Base64数据URI")
    task: Literal["detect", "segment", "pose", "obb"] = "detect"
    conf_threshold: float = Field(0.25, ge=0.0, le=1.0)
    iou_threshold: float = Field(0.45, ge=0.0, le=1.0)
    max_detections: int = Field(300, ge=1, le=1000)
    backend_hint: Optional[Literal["auto", "tensorrt", "onnx", "openvino"]] = "auto"

    @validator('image')
    def validate_image(cls, v):
        if not v.startswith(('http', '/', 'data:image')):
            raise ValueError('仅支持路径、URL或Base64图片数据')
        return v

class DetectionResult(BaseModel):
    boxes: List[List[float]]
    scores: List[float]
    class_ids: List[int]
    class_names: List[str]
    masks: Optional[List] = None  # 用于分割/姿态/OBB

class InferenceMetadata(BaseModel):
    model_version: str
    backend_used: str
    total_latency_ms: float
    preprocess_ms: Optional[float] = 0.0
    postprocess_ms: Optional[float] = 0.0

class InferenceResponse(BaseModel):
    code: int = 0
    message: str = "success"
    data: Optional[DetectionResult] = None
    metadata: InferenceMetadata