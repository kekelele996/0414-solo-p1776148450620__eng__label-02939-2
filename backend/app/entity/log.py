"""
迁移日志实体
"""
from datetime import datetime

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey

from app.database import Base


class MigrationLog(Base):
    """迁移日志数据模型"""

    __tablename__ = "migration_log"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="日志ID")
    task_id = Column(String(36), ForeignKey("migration_task.id"), nullable=False, comment="关联任务ID")
    level = Column(String(10), nullable=False, comment="日志级别")
    message = Column(Text, nullable=False, comment="日志内容")
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")

    def to_dict(self):
        return {
            "id": self.id,
            "task_id": self.task_id,
            "level": self.level,
            "message": self.message,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
