from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import api_router
from app.core.observability import init_observability
from app.core.fault_tolerance import ModelPoolIsolation
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="OmniYOLO Platform", version="3.0 (模块化)", docs_url="/docs", redoc_url="/redoc")

init_observability(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")

@app.get("/")
async def root():
    return {"status": "ok", "service": "OmniYOLO Platform", "version": "3.0"}

@app.on_event("startup")
async def startup_event():
    logger.info("正在预热默认模型...")
    try:
        pool = ModelPoolIsolation.get_pool("default")
        pool.get_model("yolov8n")
        logger.info("默认模型预热完成")
    except Exception as e:
        logger.warning(f"模型预热失败（请确保 yolov8n.pt 存在）: {e}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)