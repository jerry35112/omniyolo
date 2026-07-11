import numpy as np
from ultralytics import YOLO
from app.core.backends.base import BaseBackend

class TorchBackend(BaseBackend):
    def __init__(self, model_path: str, **kwargs):
        super().__init__(model_path, **kwargs)
        self.model = None
        self.load()

    def load(self):
        try:
            self.model = YOLO(self.model_path)
            print(f"[L4-TorchBackend] 模型 {self.model_path} 加载完成")
        except Exception as e:
            raise RuntimeError(f"TorchBackend 加载失败: {e}") from e

    def forward(self, input_tensor: np.ndarray):
        try:
            return self.model(input_tensor, verbose=False)
        except Exception as e:
            raise RuntimeError(f"TorchBackend 推理失败: {e}") from e

    def warmup(self, input_shape=None):
        dummy = np.zeros((640, 640, 3), dtype=np.uint8)
        _ = self.forward(dummy)
        print("[L4-TorchBackend] 预热完成")