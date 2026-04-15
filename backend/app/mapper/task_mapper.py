"""
迁移任务数据访问层
"""
import logging
from typing import Optional, List
from datetime import datetime

from sqlalchemy.orm import Session

from app.entity.task import MigrationTask

logger = logging.getLogger(__name__)


class TaskMapper:
    """迁移任务 Mapper"""

    @staticmethod
    def create(db: Session, task: MigrationTask) -> MigrationTask:
        """创建迁移任务"""
        db.add(task)
        db.commit()
        db.refresh(task)
        logger.info(f"创建迁移任务: {task.id}")
        return task

    @staticmethod
    def get_by_id(db: Session, task_id: str) -> Optional[MigrationTask]:
        """根据ID查询任务"""
        return db.query(MigrationTask).filter(MigrationTask.id == task_id).first()

    @staticmethod
    def get_list(db: Session, page: int = 1, size: int = 20) -> tuple:
        """分页查询任务列表"""
        query = db.query(MigrationTask).order_by(MigrationTask.created_at.desc())
        total = query.count()
        items = query.offset((page - 1) * size).limit(size).all()
        return total, items

    @staticmethod
    def update_status(db: Session, task_id: str, status: str, error_message: str = None):
        """更新任务状态"""
        task = db.query(MigrationTask).filter(MigrationTask.id == task_id).first()
        if task:
            task.status = status
            task.error_message = error_message
            task.updated_at = datetime.now()
            db.commit()
            logger.info(f"任务 {task_id} 状态更新为: {status}")

    @staticmethod
    def update_progress(db: Session, task_id: str, migrated_rows: int, current_batch: int):
        """更新迁移进度"""
        task = db.query(MigrationTask).filter(MigrationTask.id == task_id).first()
        if task:
            task.migrated_rows = migrated_rows
            task.current_batch = current_batch
            task.updated_at = datetime.now()
            db.commit()

    @staticmethod
    def update_total_rows(db: Session, task_id: str, total_rows: int):
        """更新总行数"""
        task = db.query(MigrationTask).filter(MigrationTask.id == task_id).first()
        if task:
            task.total_rows = total_rows
            task.updated_at = datetime.now()
            db.commit()

    @staticmethod
    def delete(db: Session, task_id: str) -> bool:
        """删除任务"""
        task = db.query(MigrationTask).filter(MigrationTask.id == task_id).first()
        if task:
            db.delete(task)
            db.commit()
            logger.info(f"删除迁移任务: {task_id}")
            return True
        return False
