from fastapi import APIRouter
from app.api.v1.endpoints import inference, registry, models, benchmark, metrics

api_router = APIRouter()

api_router.include_router(inference.router, tags=["Inference"])
api_router.include_router(registry.router, tags=["Registry"], prefix="/registry")
api_router.include_router(models.router, tags=["Models"])
api_router.include_router(benchmark.router, tags=["Benchmark"])
api_router.include_router(metrics.router, tags=["Metrics"])