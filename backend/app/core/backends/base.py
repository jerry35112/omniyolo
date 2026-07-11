from abc import ABC, abstractmethod
import numpy as np

class BaseBackend(ABC):
    def __init__(self, model_path: str, **kwargs):
        self.model_path = model_path
        self.options = kwargs

    @abstractmethod
    def load(self):
        """加载模型权重到设备"""
        pass

    @abstractmethod
    def forward(self, input_tensor: np.ndarray) -> np.ndarray:
        """执行推理，返回原始张量"""
        pass

    def warmup(self, input_shape=None):
        """预热，默认空实现"""
        pass