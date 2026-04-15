"""
日志查询 API 路由
"""
import logging

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schema.migration import ApiResponse
from app.service.log_service import LogService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/logs", tags=["操作日志"])


@router.get("/{task_id}", response_model=ApiResponse, summary="查询任务日志")
async def get_task_logs(
    task_id: str,
    level: str = Query(default=None, description="日志级别过滤: DEBUG/INFO/WARN/ERROR"),
    page: int = Query(default=1, ge=1, description="页码"),
    size: int = Query(default=100, ge=1, le=500, description="每页数量"),
    db: Session = Depends(get_db),
):
    """查询指定任务的日志列表"""
    result = LogService.get_task_logs(db, task_id, level, page, size)
    return ApiResponse(code=200, message="success", data=result)


@router.get("", response_model=ApiResponse, summary="查询全部日志")
async def get_all_logs(
    level: str = Query(default=None, description="日志级别过滤"),
    page: int = Query(default=1, ge=1, description="页码"),
    size: int = Query(default=100, ge=1, le=500, description="每页数量"),
    db: Session = Depends(get_db),
):
    """查询全部迁移日志"""
    result = LogService.get_all_logs(db, level, page, size)
    return ApiResponse(code=200, message="success", data=result)


@router.delete("/{task_id}", response_model=ApiResponse, summary="清除任务日志")
async def clear_task_logs(task_id: str, db: Session = Depends(get_db)):
    """清除指定任务的所有日志"""
    count = LogService.clear_task_logs(db, task_id)
    return ApiResponse(code=200, message=f"已清除 {count} 条日志")
