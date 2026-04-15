"""
迁移任务相关 DTO
"""
from typing import Optional, List, Any
from pydantic import BaseModel, Field, field_validator

from app.schema.connection import ConnectionConfig


class MigrationRequest(BaseModel):
    """迁移执行请求"""

    source: ConnectionConfig = Field(..., description="源数据库配置")
    target: ConnectionConfig = Field(..., description="目标数据库配置")
    sql_statement: str = Field(..., min_length=1, description="SQL查询语句")
    target_table: str = Field(..., min_length=1, max_length=255, description="目标表名")
    batch_size: int = Field(default=1000, ge=100, le=10000, description="批次大小")

    @field_validator("sql_statement")
    @classmethod
    def validate_sql(cls, v: str) -> str:
        v = v.strip()
        if not v.upper().startswith("SELECT"):
            raise ValueError("SQL语句必须以 SELECT 开头")
        # 安全校验：禁止危险操作
        dangerous_keywords = ["DROP ", "DELETE ", "TRUNCATE ", "ALTER ", "UPDATE ", "INSERT "]
        upper_sql = v.upper()
        for keyword in dangerous_keywords:
            if keyword in upper_sql and "FROM" not in upper_sql[:upper_sql.index(keyword)]:
                raise ValueError(f"SQL语句中包含危险关键字: {keyword.strip()}")
        return v


class MigrationProgressResponse(BaseModel):
    """迁移进度响应"""

    task_id: str
    status: str
    total_rows: int = 0
    migrated_rows: int = 0
    progress_percent: float = 0.0
    current_batch: int = 0
    error_message: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


class MigrationVerifyResponse(BaseModel):
    """数据校验响应"""

    task_id: str
    source_count: int
    target_count: int
    is_match: bool
    message: str


class MigrationHistoryItem(BaseModel):
    """迁移历史条目"""

    id: str
    source_type: str
    source_host: str
    source_database: str
    target_type: str
    target_host: str
    target_database: str
    target_table: str
    status: str
    total_rows: int
    migrated_rows: int
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    error_message: Optional[str] = None


class MigrationHistoryResponse(BaseModel):
    """迁移历史列表响应"""

    total: int
    items: List[MigrationHistoryItem]


class ApiResponse(BaseModel):
    """通用 API 响应"""

    code: int = 200
    message: str = "success"
    data: Optional[Any] = None
