"""
数据迁移 API 路由
"""
import logging

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schema.migration import MigrationRequest, ApiResponse
from app.service.migration_service import MigrationService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/migration", tags=["数据迁移"])


@router.post("/execute", response_model=ApiResponse, summary="创建并执行迁移任务")
async def execute_migration(request: MigrationRequest, db: Session = Depends(get_db)):
    """
    创建一个新的迁移任务并异步执行

    - **source**: 源数据库连接配置
    - **target**: 目标数据库连接配置
    - **sql_statement**: SQL查询语句（必须是 SELECT 语句）
    - **target_table**: 目标表名
    - **batch_size**: 每批次迁移行数（默认1000）
    """
    task_id = MigrationService.create_and_execute(db, request)
    return ApiResponse(
        code=200,
        message="迁移任务已创建",
        data={"task_id": task_id},
    )


@router.get("/progress/{task_id}", response_model=ApiResponse, summary="查询迁移进度")
async def get_progress(task_id: str, db: Session = Depends(get_db)):
    """查询指定迁移任务的实时进度"""
    progress = MigrationService.get_progress(db, task_id)
    return ApiResponse(
        code=200,
        message="success",
        data=progress.model_dump(),
    )


@router.post("/resume/{task_id}", response_model=ApiResponse, summary="恢复迁移任务")
async def resume_migration(task_id: str, db: Session = Depends(get_db)):
    """恢复一个失败或暂停的迁移任务（断点续传）"""
    MigrationService.resume_migration(db, task_id)
    return ApiResponse(
        code=200,
        message="任务已恢复执行",
        data={"task_id": task_id},
    )


@router.post("/verify/{task_id}", response_model=ApiResponse, summary="校验迁移数据")
async def verify_migration(task_id: str, db: Session = Depends(get_db)):
    """校验已完成迁移任务的数据完整性"""
    result = MigrationService.verify_migration(db, task_id)
    return ApiResponse(
        code=200,
        message=result.message,
        data=result.model_dump(),
    )


@router.get("/history", response_model=ApiResponse, summary="查询迁移历史")
async def get_history(
    page: int = Query(default=1, ge=1, description="页码"),
    size: int = Query(default=20, ge=1, le=100, description="每页数量"),
    db: Session = Depends(get_db),
):
    """分页查询迁移任务历史列表"""
    result = MigrationService.get_history(db, page, size)
    return ApiResponse(
        code=200,
        message="success",
        data=result.model_dump(),
    )


@router.get("/detail/{task_id}", response_model=ApiResponse, summary="查询任务详情")
async def get_detail(task_id: str, db: Session = Depends(get_db)):
    """查询指定迁移任务的详细信息"""
    detail = MigrationService.get_detail(db, task_id)
    return ApiResponse(
        code=200,
        message="success",
        data=detail,
    )


@router.delete("/{task_id}", response_model=ApiResponse, summary="删除迁移任务")
async def delete_task(task_id: str, db: Session = Depends(get_db)):
    """删除指定迁移任务及其日志"""
    MigrationService.delete_task(db, task_id)
    return ApiResponse(
        code=200,
        message="任务已删除",
    )
