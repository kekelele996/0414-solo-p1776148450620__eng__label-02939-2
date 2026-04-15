"""
数据库连接 API 路由
"""
import logging

from fastapi import APIRouter

from app.schema.connection import ConnectionTestRequest
from app.schema.migration import ApiResponse
from app.service.connection_service import ConnectionService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/connection", tags=["数据库连接"])


@router.post("/test", response_model=ApiResponse, summary="测试数据库连接")
async def test_connection(request: ConnectionTestRequest):
    """
    测试数据库连接是否可用

    - **connection**: 数据库连接配置（类型、主机、端口、库名、用户名、密码）
    """
    result = ConnectionService.test_connection(request.connection)

    if result.success:
        return ApiResponse(
            code=200,
            message="连接成功",
            data={
                "success": True,
                "message": result.message,
                "server_version": result.server_version,
            },
        )
    else:
        return ApiResponse(
            code=400,
            message=result.message,
            data={
                "success": False,
                "message": result.message,
                "server_version": "",
            },
        )
