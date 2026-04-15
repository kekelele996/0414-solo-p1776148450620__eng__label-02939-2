"""
应用配置
"""
import os
from typing import List


class Settings:
    """全局配置"""

    APP_ENV: str = os.getenv("APP_ENV", "development")
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///data/migration.db")
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    # 迁移默认配置
    DEFAULT_BATCH_SIZE: int = int(os.getenv("DEFAULT_BATCH_SIZE", "1000"))
    MAX_BATCH_SIZE: int = int(os.getenv("MAX_BATCH_SIZE", "10000"))

    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:8081",
        "http://localhost:5173",
        "http://127.0.0.1:8081",
        "http://127.0.0.1:5173",
        "*",
    ]

    # 连接超时
    CONNECTION_TIMEOUT: int = int(os.getenv("CONNECTION_TIMEOUT", "10"))

    # 数据库类型常量
    DB_TYPE_MYSQL = "mysql"
    DB_TYPE_POSTGRESQL = "postgresql"
    DB_TYPE_SQLSERVER = "sqlserver"

    SUPPORTED_DB_TYPES = [DB_TYPE_MYSQL, DB_TYPE_POSTGRESQL, DB_TYPE_SQLSERVER]

    # 默认端口映射
    DEFAULT_PORTS = {
        DB_TYPE_MYSQL: 3306,
        DB_TYPE_POSTGRESQL: 5432,
        DB_TYPE_SQLSERVER: 1433,
    }


settings = Settings()
