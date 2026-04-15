"""
迁移日志数据访问层
"""
import logging
from typing import List, Optional

from sqlalchemy.orm import Session

from app.entity.log import MigrationLog

logger = logging.getLogger(__name__)


class LogMapper:
    """迁移日志 Mapper"""

    @staticmethod
    def create(db: Session, log: MigrationLog) -> MigrationLog:
        """创建日志记录"""
        db.add(log)
        db.commit()
        return log

    @staticmethod
    def batch_create(db: Session, logs: List[MigrationLog]):
        """批量创建日志"""
        db.add_all(logs)
        db.commit()

    @staticmethod
    def get_by_task_id(
        db: Session,
        task_id: str,
        level: Optional[str] = None,
        page: int = 1,
        size: int = 100,
    ) -> tuple:
        """查询指定任务的日志"""
        query = db.query(MigrationLog).filter(MigrationLog.task_id == task_id)
        if level:
            query = query.filter(MigrationLog.level == level.upper())
        query = query.order_by(MigrationLog.created_at.desc())
        total = query.count()
        items = query.offset((page - 1) * size).limit(size).all()
        return total, items

    @staticmethod
    def get_all(
        db: Session,
        level: Optional[str] = None,
        page: int = 1,
        size: int = 100,
    ) -> tuple:
        """查询全部日志"""
        query = db.query(MigrationLog)
        if level:
            query = query.filter(MigrationLog.level == level.upper())
        query = query.order_by(MigrationLog.created_at.desc())
        total = query.count()
        items = query.offset((page - 1) * size).limit(size).all()
        return total, items

    @staticmethod
    def delete_by_task_id(db: Session, task_id: str) -> int:
        """删除指定任务的日志"""
        count = db.query(MigrationLog).filter(MigrationLog.task_id == task_id).delete()
        db.commit()
        logger.info(f"删除任务 {task_id} 的 {count} 条日志")
        return count
