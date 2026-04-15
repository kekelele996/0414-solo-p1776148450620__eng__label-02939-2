"""
数据库迁移工具 - FastAPI 应用入口
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import init_db
from app.controller.connection_controller import router as connection_router
from app.controller.migration_controller import router as migration_router
from app.controller.log_controller import router as log_router
from app.utils.exceptions import register_exception_handlers

# 全局日志配置
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL, logging.INFO),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    logger.info("正在初始化数据库...")
    init_db()
    logger.info("数据库初始化完成")
    yield
    logger.info("应用正在关闭...")


def create_app() -> FastAPI:
    """创建 FastAPI 应用"""
    app = FastAPI(
        title="数据库迁移工具",
        description="可视化数据库数据迁移服务",
        version="1.0.0",
        lifespan=lifespan,
    )

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # 注册全局异常处理
    register_exception_handlers(app)

    # 注册路由
    app.include_router(connection_router, prefix="/api")
    app.include_router(migration_router, prefix="/api")
    app.include_router(log_router, prefix="/api")

    @app.get("/api/health")
    async def health_check():
        return {"status": "ok", "message": "服务运行正常"}

    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8080, reload=True)
