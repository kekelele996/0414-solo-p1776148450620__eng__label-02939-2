"""
迁移任务实体
"""
from datetime import datetime

from sqlalchemy import Column, String, Integer, Text, DateTime

from app.database import Base


class MigrationTask(Base):
    """迁移任务数据模型"""

    __tablename__ = "migration_task"

    id = Column(String(36), primary_key=True, comment="任务ID (UUID)")
    # 源数据库配置
    source_type = Column(String(20), nullable=False, comment="源数据库类型")
    source_host = Column(String(255), nullable=False, comment="源主机地址")
    source_port = Column(Integer, nullable=False, comment="源端口号")
    source_database = Column(String(255), nullable=False, comment="源数据库名")
    source_username = Column(String(255), nullable=False, comment="源用户名")
    source_password = Column(String(255), nullable=False, comment="源密码")
    # 目标数据库配置
    target_type = Column(String(20), nullable=False, comment="目标数据库类型")
    target_host = Column(String(255), nullable=False, comment="目标主机地址")
    target_port = Column(Integer, nullable=False, comment="目标端口号")
    target_database = Column(String(255), nullable=False, comment="目标数据库名")
    target_username = Column(String(255), nullable=False, comment="目标用户名")
    target_password = Column(String(255), nullable=False, comment="目标密码")
    # 迁移配置
    target_table = Column(String(255), nullable=False, comment="目标表名")
    sql_statement = Column(Text, nullable=False, comment="SQL查询语句")
    # 状态跟踪
    status = Column(String(20), nullable=False, default="pending", comment="任务状态")
    total_rows = Column(Integer, default=0, comment="总行数")
    migrated_rows = Column(Integer, default=0, comment="已迁移行数")
    batch_size = Column(Integer, default=1000, comment="批次大小")
    current_batch = Column(Integer, default=0, comment="当前批次号")
    error_message = Column(Text, nullable=True, comment="错误信息")
    # 时间戳
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")

    def to_dict(self):
        """转换为字典（隐藏密码）"""
        return {
            "id": self.id,
            "source_type": self.source_type,
            "source_host": self.source_host,
            "source_port": self.source_port,
            "source_database": self.source_database,
            "source_username": self.source_username,
            "target_type": self.target_type,
            "target_host": self.target_host,
            "target_port": self.target_port,
            "target_database": self.target_database,
            "target_username": self.target_username,
            "target_table": self.target_table,
            "sql_statement": self.sql_statement,
            "status": self.status,
            "total_rows": self.total_rows,
            "migrated_rows": self.migrated_rows,
            "batch_size": self.batch_size,
            "current_batch": self.current_batch,
            "error_message": self.error_message,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
