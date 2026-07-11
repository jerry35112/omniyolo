from enum import Enum

class ErrorCode(Enum):
    SUCCESS = (0, "成功")
    UNKNOWN_ERROR = (1000, "未知错误")
    MODEL_NOT_FOUND = (1001, "模型不存在")
    INVALID_IMAGE = (1002, "无效的图片格式")
    IMAGE_DECODE_FAILED = (1003, "图片解码失败")
    INFERENCE_TIMEOUT = (1004, "推理超时")
    BACKEND_LOAD_FAILED = (1005, "后端加载失败")
    ALL_BACKENDS_FAILED = (1006, "所有后端均不可用")
    CIRCUIT_OPEN = (1007, "服务暂时不可用（熔断器打开）")

    def __init__(self, code: int, message: str):
        self.code = code
        self.message = message