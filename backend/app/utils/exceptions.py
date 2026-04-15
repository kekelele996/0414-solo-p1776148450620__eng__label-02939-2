"""
全局异常处理
"""
import logging
import traceback

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import ValidationError

logger = logging.getLogger(__name__)


class AppException(Exception):
    """应用自定义异常基类"""

    def __init__(self, code: int = 500, message: str = "服务器内部错误"):
        self.code = code
        self.message = message
        super().__init__(message)


class ConnectionException(AppException):
    """数据库连接异常"""

    def __init__(self, message: str = "数据库连接失败"):
        super().__init__(code=400, message=message)


class MigrationException(AppException):
    """迁移异常"""

    def __init__(self, message: str = "迁移执行失败"):
        super().__init__(code=500, message=message)


class NotFoundException(AppException):
    """资源不存在异常"""

    def __init__(self, message: str = "资源不存在"):
        super().__init__(code=404, message=message)


class ValidationException(AppException):
    """参数校验异常"""

    def __init__(self, message: str = "参数校验失败"):
        super().__init__(code=422, message=message)


def register_exception_handlers(app: FastAPI):
    """注册全局异常处理器"""

    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException):
        logger.warning(f"业务异常 [{exc.code}]: {exc.message} - {request.url}")
        return JSONResponse(
            status_code=200,
            content={
                "code": exc.code,
                "message": exc.message,
                "data": None,
            },
        )

    @app.exception_handler(ValidationError)
    async def validation_exception_handler(request: Request, exc: ValidationError):
        errors = exc.errors()
        detail = "; ".join([f"{e['loc'][-1]}: {e['msg']}" for e in errors])
        logger.warning(f"参数校验失败: {detail} - {request.url}")
        return JSONResponse(
            status_code=200,
            content={
                "code": 422,
                "message": f"参数校验失败: {detail}",
                "data": None,
            },
        )

    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        error_detail = traceback.format_exc()
        logger.error(f"未处理异常: {str(exc)} - {request.url}\n{error_detail}")
        return JSONResponse(
            status_code=200,
            content={
                "code": 500,
                "message": f"服务器内部错误: {str(exc)}",
                "data": None,
            },
        )
