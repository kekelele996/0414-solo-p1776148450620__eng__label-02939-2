"""
数据库连接相关 DTO
"""
from pydantic import BaseModel, Field, field_validator

from app.config import settings


class ConnectionConfig(BaseModel):
    """数据库连接配置"""

    db_type: str = Field(..., description="数据库类型: mysql/postgresql/sqlserver")
    host: str = Field(..., min_length=1, max_length=255, description="主机地址")
    port: int = Field(..., ge=1, le=65535, description="端口号")
    database: str = Field(..., min_length=1, max_length=255, description="数据库名称")
    username: str = Field(..., min_length=1, max_length=255, description="用户名")
    password: str = Field(..., min_length=0, max_length=255, description="密码")

    @field_validator("db_type")
    @classmethod
    def validate_db_type(cls, v: str) -> str:
        v = v.lower().strip()
        if v not in settings.SUPPORTED_DB_TYPES:
            raise ValueError(f"不支持的数据库类型: {v}，支持: {settings.SUPPORTED_DB_TYPES}")
        return v


class ConnectionTestRequest(BaseModel):
    """连接测试请求"""

    connection: ConnectionConfig


class ConnectionTestResponse(BaseModel):
    """连接测试响应"""

    success: bool
    message: str
    server_version: str = ""
