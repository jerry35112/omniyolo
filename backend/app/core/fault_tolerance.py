import asyncio
import time
from contextlib import asynccontextmanager
from typing import Dict, Any
from dataclasses import dataclass

@dataclass
class CircuitBreakerState:
    failures: int = 0
    last_failure_time: float = 0.0
    is_open: bool = False
    open_until: float = 0.0

class CircuitBreaker:
    def __init__(self, name: str, failure_threshold: int = 3, recovery_timeout: int = 30):
        self.name = name
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self._state = CircuitBreakerState()

    def record_success(self):
        self._state.failures = 0
        self._state.is_open = False

    def record_failure(self):
        self._state.failures += 1
        self._state.last_failure_time = time.time()
        if self._state.failures >= self.failure_threshold:
            self._state.is_open = True
            self._state.open_until = time.time() + self.recovery_timeout
            print(f"[熔断器] {self.name} 已打开，冷却 {self.recovery_timeout}s")

    @property
    def is_closed(self) -> bool:
        if not self._state.is_open:
            return True
        if time.time() > self._state.open_until:
            self._state.is_open = False
            self._state.failures = 0
            print(f"[熔断器] {self.name} 已恢复")
            return True
        return False

class TimeoutError(Exception):
    pass

@asynccontextmanager
async def inference_timeout(seconds: int = 30):
    try:
        async with asyncio.timeout(seconds):
            yield
    except asyncio.TimeoutError:
        raise TimeoutError(f"推理超时 ({seconds}s)")

_breakers: Dict[str, CircuitBreaker] = {}

def get_circuit_breaker(model_id: str) -> CircuitBreaker:
    if model_id not in _breakers:
        _breakers[model_id] = CircuitBreaker(name=f"breaker_{model_id}")
    return _breakers[model_id]

class ModelPoolIsolation:
    _pools: Dict[str, Any] = {}

    @classmethod
    def get_pool(cls, tenant_id: str = "default") -> Any:
        from app.core.scheduler.model_pool import ModelPool
        if tenant_id not in cls._pools:
            pool_cls = type(
                f"ModelPool_{tenant_id}",
                (ModelPool,),
                {"_instances": {}}
            )
            cls._pools[tenant_id] = pool_cls
        return cls._pools[tenant_id]