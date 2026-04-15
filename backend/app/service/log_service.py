"""
日志服务
"""
import logging
from typing import Optional
from datetime import datetime

from sqlalchemy.orm import Session

from app.entity.log import MigrationLog
from app.mapper.log_mapper import LogMapper
from app.database import SessionLocal

logger = logging.getLogger(__name__)


class LogService:
    """迁移日志业务逻辑"""

    @staticmethod
    def add_log(task_id: str, level: str, message: str, db: Session = None):
        """
        添加一条日志记录

        :param task_id: 任务ID
        :param level: 日志级别
        :param message: 日志内容
        :param db: 数据库会话（可选，不提供则自动创建）
        """
        should_close = False
        if db is None:
            db = SessionLocal()
            should_close = True

        try:
            log_entry = MigrationLog(
                task_id=task_id,
                level=level.upper(),
                message=message,
                created_at=datetime.now(),
            )
            LogMapper.create(db, log_entry)

            # 同时输出到 Python logging
            log_func = getattr(logger, level.lower(), logger.info)
            log_func(f"[Task {task_id[:8]}] {message}")
        except Exception as e:
            logger.error(f"写入迁移日志失败: {e}")
        finally:
            if should_close:
                db.close()

    @staticmethod
    def info(task_id: str, message: str, db: Session = None):
        LogService.add_log(task_id, "INFO", message, db)

    @staticmethod
    def warn(task_id: str, message: str, db: Session = None):
        LogService.add_log(task_id, "WARN", message, db)

    @staticmethod
    def error(task_id: str, message: str, db: Session = None):
        LogService.add_log(task_id, "ERROR", message, db)

    @staticmethod
    def debug(task_id: str, message: str, db: Session = None):
        LogService.add_log(task_id, "DEBUG", message, db)

    @staticmethod
    def get_task_logs(db: Session, task_id: str, level: Optional[str] = None,
                      page: int = 1, size: int = 100) -> dict:
        """查询指定任务的日志"""
        total, items = LogMapper.get_by_task_id(db, task_id, level, page, size)
        return {
            "total": total,
            "items": [item.to_dict() for item in items],
        }

    @staticmethod
    def get_all_logs(db: Session, level: Optional[str] = None,
                     page: int = 1, size: int = 100) -> dict:
        """查询全部日志"""
        total, items = LogMapper.get_all(db, level, page, size)
        return {
            "total": total,
            "items": [item.to_dict() for item in items],
        }

    @staticmethod
    def clear_task_logs(db: Session, task_id: str) -> int:
        """清除指定任务日志"""
        return LogMapper.delete_by_task_id(db, task_id)
