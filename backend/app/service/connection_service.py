"""
数据库连接服务
"""
import logging

from app.schema.connection import ConnectionConfig, ConnectionTestResponse
from app.utils.db_connector import DatabaseConnector

logger = logging.getLogger(__name__)


class ConnectionService:
    """数据库连接业务逻辑"""

    @staticmethod
    def test_connection(config: ConnectionConfig) -> ConnectionTestResponse:
        """
        测试数据库连接

        :param config: 连接配置
        :return: 测试结果
        """
        logger.info(f"测试数据库连接: {config.db_type}://{config.host}:{config.port}/{config.database}")

        success, message, version = DatabaseConnector.test_connection(
            db_type=config.db_type,
            host=config.host,
            port=config.port,
            database=config.database,
            username=config.username,
            password=config.password,
        )

        return ConnectionTestResponse(
            success=success,
            message=message,
            server_version=version,
        )
