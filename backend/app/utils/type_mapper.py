"""
数据库类型映射器 - 处理不同数据库间的类型转换
"""
import logging
from typing import List, Tuple, Any

from app.config import settings

logger = logging.getLogger(__name__)

# 通用类型映射：从 Python 类型到各数据库类型
PYTHON_TO_DB_TYPE = {
    settings.DB_TYPE_MYSQL: {
        "int": "BIGINT",
        "float": "DOUBLE",
        "str": "TEXT",
        "bytes": "LONGBLOB",
        "bool": "TINYINT(1)",
        "datetime": "DATETIME",
        "date": "DATE",
        "time": "TIME",
        "decimal": "DECIMAL(20,6)",
        "default": "TEXT",
    },
    settings.DB_TYPE_POSTGRESQL: {
        "int": "BIGINT",
        "float": "DOUBLE PRECISION",
        "str": "TEXT",
        "bytes": "BYTEA",
        "bool": "BOOLEAN",
        "datetime": "TIMESTAMP",
        "date": "DATE",
        "time": "TIME",
        "decimal": "NUMERIC(20,6)",
        "default": "TEXT",
    },
    settings.DB_TYPE_SQLSERVER: {
        "int": "BIGINT",
        "float": "FLOAT",
        "str": "NVARCHAR(MAX)",
        "bytes": "VARBINARY(MAX)",
        "bool": "BIT",
        "datetime": "DATETIME2",
        "date": "DATE",
        "time": "TIME",
        "decimal": "DECIMAL(20,6)",
        "default": "NVARCHAR(MAX)",
    },
}

# MySQL cursor.description type_code 到通用类型的映射
MYSQL_TYPE_MAP = {
    0: "decimal",    # DECIMAL
    1: "int",        # TINY
    2: "int",        # SHORT
    3: "int",        # LONG
    4: "float",      # FLOAT
    5: "float",      # DOUBLE
    7: "datetime",   # TIMESTAMP
    8: "int",        # LONGLONG
    9: "int",        # INT24
    10: "date",      # DATE
    11: "time",      # TIME
    12: "datetime",  # DATETIME
    13: "int",       # YEAR
    15: "str",       # VARCHAR
    16: "bool",      # BIT
    245: "str",      # JSON
    246: "decimal",  # NEWDECIMAL
    249: "bytes",    # TINY_BLOB
    250: "bytes",    # MEDIUM_BLOB
    251: "bytes",    # LONG_BLOB
    252: "bytes",    # BLOB
    253: "str",      # VAR_STRING
    254: "str",      # STRING
}


class TypeMapper:
    """数据库类型映射器"""

    @staticmethod
    def infer_python_type(value: Any) -> str:
        """从 Python 值推断类型名"""
        if value is None:
            return "default"
        import decimal
        import datetime

        type_map = {
            int: "int",
            float: "float",
            str: "str",
            bytes: "bytes",
            bytearray: "bytes",
            bool: "bool",
            datetime.datetime: "datetime",
            datetime.date: "date",
            datetime.time: "time",
            decimal.Decimal: "decimal",
        }
        for py_type, type_name in type_map.items():
            if isinstance(value, py_type):
                return type_name
        return "default"

    @staticmethod
    def get_target_type(python_type: str, target_db_type: str) -> str:
        """将 Python 类型映射到目标数据库类型"""
        db_map = PYTHON_TO_DB_TYPE.get(target_db_type, PYTHON_TO_DB_TYPE[settings.DB_TYPE_MYSQL])
        return db_map.get(python_type, db_map["default"])

    @staticmethod
    def infer_column_types_from_data(
        rows: List[Tuple], column_names: List[str], target_db_type: str
    ) -> List[Tuple[str, str]]:
        """
        从实际数据推断列类型

        :param rows: 数据行
        :param column_names: 列名列表
        :param target_db_type: 目标数据库类型
        :return: [(列名, 目标DB类型), ...]
        """
        if not rows or not column_names:
            return [(name, "TEXT") for name in column_names]

        column_types = ["default"] * len(column_names)

        # 扫描前100行数据推断类型
        sample_rows = rows[:100]
        for row in sample_rows:
            for i, value in enumerate(row):
                if i < len(column_types) and value is not None:
                    inferred = TypeMapper.infer_python_type(value)
                    if column_types[i] == "default":
                        column_types[i] = inferred
                    elif column_types[i] != inferred:
                        # 类型冲突时使用 str
                        column_types[i] = "str"

        result = []
        for i, name in enumerate(column_names):
            py_type = column_types[i] if i < len(column_types) else "default"
            db_type = TypeMapper.get_target_type(py_type, target_db_type)
            result.append((name, db_type))

        return result

    @staticmethod
    def infer_column_types_from_cursor(
        cursor_description: List, source_db_type: str, target_db_type: str
    ) -> List[Tuple[str, str]]:
        """
        从游标描述推断列类型

        :param cursor_description: cursor.description
        :param source_db_type: 源数据库类型
        :param target_db_type: 目标数据库类型
        :return: [(列名, 目标DB类型), ...]
        """
        result = []
        for desc in cursor_description:
            col_name = desc[0]
            type_code = desc[1]

            # 尝试从源类型推断
            python_type = "default"
            if source_db_type == settings.DB_TYPE_MYSQL:
                python_type = MYSQL_TYPE_MAP.get(type_code, "default")
            else:
                # PostgreSQL 和 SQL Server 使用通用方法
                python_type = "default"

            target_type = TypeMapper.get_target_type(python_type, target_db_type)
            result.append((col_name, target_type))

        return result
