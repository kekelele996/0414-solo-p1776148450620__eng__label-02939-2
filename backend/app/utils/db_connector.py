"""
数据库连接器工厂 - 支持 MySQL / PostgreSQL / SQL Server
"""
import logging
from typing import Any, Tuple

from app.config import settings

logger = logging.getLogger(__name__)


class DatabaseConnector:
    """数据库连接器"""

    @staticmethod
    def get_connection(db_type: str, host: str, port: int, database: str,
                       username: str, password: str) -> Any:
        """
        根据数据库类型获取连接

        :param db_type: 数据库类型
        :param host: 主机地址
        :param port: 端口号
        :param database: 数据库名
        :param username: 用户名
        :param password: 密码
        :return: 数据库连接对象
        """
        db_type = db_type.lower().strip()
        timeout = settings.CONNECTION_TIMEOUT

        if db_type == settings.DB_TYPE_MYSQL:
            import pymysql
            conn = pymysql.connect(
                host=host,
                port=port,
                database=database,
                user=username,
                password=password,
                charset="utf8mb4",
                connect_timeout=timeout,
                read_timeout=300,
                write_timeout=300,
            )
            return conn

        elif db_type == settings.DB_TYPE_POSTGRESQL:
            import psycopg2
            conn = psycopg2.connect(
                host=host,
                port=port,
                dbname=database,
                user=username,
                password=password,
                connect_timeout=timeout,
            )
            conn.autocommit = False
            return conn

        elif db_type == settings.DB_TYPE_SQLSERVER:
            import pymssql
            conn = pymssql.connect(
                server=host,
                port=port,
                database=database,
                user=username,
                password=password,
                login_timeout=timeout,
                timeout=300,
            )
            return conn

        else:
            raise ValueError(f"不支持的数据库类型: {db_type}")

    @staticmethod
    def get_connection_from_config(config) -> Any:
        """从配置对象获取连接"""
        return DatabaseConnector.get_connection(
            db_type=config.db_type,
            host=config.host,
            port=config.port,
            database=config.database,
            username=config.username,
            password=config.password,
        )

    @staticmethod
    def test_connection(db_type: str, host: str, port: int, database: str,
                        username: str, password: str) -> Tuple[bool, str, str]:
        """
        测试数据库连接

        :return: (是否成功, 消息, 服务器版本)
        """
        conn = None
        try:
            conn = DatabaseConnector.get_connection(
                db_type, host, port, database, username, password
            )
            cursor = conn.cursor()

            # 获取服务器版本
            version_sql = {
                settings.DB_TYPE_MYSQL: "SELECT VERSION()",
                settings.DB_TYPE_POSTGRESQL: "SELECT VERSION()",
                settings.DB_TYPE_SQLSERVER: "SELECT @@VERSION",
            }
            cursor.execute(version_sql.get(db_type.lower(), "SELECT 1"))
            version = cursor.fetchone()[0]
            cursor.close()

            logger.info(f"数据库连接测试成功: {db_type}://{host}:{port}/{database}")
            return True, "连接成功", str(version)[:200]

        except Exception as e:
            error_msg = str(e)
            logger.warning(f"数据库连接测试失败: {db_type}://{host}:{port}/{database} - {error_msg}")
            return False, f"连接失败: {error_msg}", ""

        finally:
            if conn:
                try:
                    conn.close()
                except Exception:
                    pass

    @staticmethod
    def get_placeholder(db_type: str) -> str:
        """获取参数占位符"""
        if db_type == settings.DB_TYPE_POSTGRESQL:
            return "%s"
        elif db_type == settings.DB_TYPE_SQLSERVER:
            return "%s"
        else:
            return "%s"

    @staticmethod
    def quote_identifier(db_type: str, name: str) -> str:
        """转义标识符（表名/列名）"""
        if db_type == settings.DB_TYPE_MYSQL:
            return f"`{name}`"
        elif db_type == settings.DB_TYPE_POSTGRESQL:
            return f'"{name}"'
        elif db_type == settings.DB_TYPE_SQLSERVER:
            return f"[{name}]"
        return name
