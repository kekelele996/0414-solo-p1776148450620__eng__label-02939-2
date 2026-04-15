"""
数据迁移核心服务
"""
import uuid
import logging
import threading
from datetime import datetime
from typing import Optional

from sqlalchemy.orm import Session

from app.config import settings
from app.database import SessionLocal
from app.entity.task import MigrationTask
from app.mapper.task_mapper import TaskMapper
from app.mapper.log_mapper import LogMapper
from app.schema.connection import ConnectionConfig
from app.schema.migration import (
    MigrationRequest,
    MigrationProgressResponse,
    MigrationVerifyResponse,
    MigrationHistoryItem,
    MigrationHistoryResponse,
)
from app.service.log_service import LogService
from app.utils.db_connector import DatabaseConnector
from app.utils.type_mapper import TypeMapper
from app.utils.exceptions import NotFoundException, MigrationException

logger = logging.getLogger(__name__)


class MigrationService:
    """数据迁移业务逻辑"""

    @staticmethod
    def create_and_execute(db: Session, request: MigrationRequest) -> str:
        """
        创建迁移任务并异步执行

        :param db: 数据库会话
        :param request: 迁移请求
        :return: 任务ID
        """
        task_id = str(uuid.uuid4())

        # 创建任务记录
        task = MigrationTask(
            id=task_id,
            source_type=request.source.db_type,
            source_host=request.source.host,
            source_port=request.source.port,
            source_database=request.source.database,
            source_username=request.source.username,
            source_password=request.source.password,
            target_type=request.target.db_type,
            target_host=request.target.host,
            target_port=request.target.port,
            target_database=request.target.database,
            target_username=request.target.username,
            target_password=request.target.password,
            target_table=request.target_table,
            sql_statement=request.sql_statement,
            status="pending",
            batch_size=request.batch_size,
            created_at=datetime.now(),
            updated_at=datetime.now(),
        )
        TaskMapper.create(db, task)
        LogService.info(task_id, "迁移任务已创建")

        # 启动后台线程执行迁移
        thread = threading.Thread(
            target=MigrationService._execute_migration,
            args=(task_id,),
            daemon=True,
        )
        thread.start()

        return task_id

    @staticmethod
    def resume_migration(db: Session, task_id: str) -> str:
        """
        恢复中断的迁移任务

        :param db: 数据库会话
        :param task_id: 任务ID
        :return: 任务ID
        """
        task = TaskMapper.get_by_id(db, task_id)
        if not task:
            raise NotFoundException(f"任务不存在: {task_id}")

        if task.status not in ("failed", "paused"):
            raise MigrationException(f"只能恢复失败或暂停的任务，当前状态: {task.status}")

        TaskMapper.update_status(db, task_id, "pending")
        LogService.info(task_id, f"任务恢复执行，从批次 {task.current_batch} 继续")

        thread = threading.Thread(
            target=MigrationService._execute_migration,
            args=(task_id,),
            daemon=True,
        )
        thread.start()

        return task_id

    @staticmethod
    def get_progress(db: Session, task_id: str) -> MigrationProgressResponse:
        """查询迁移进度"""
        task = TaskMapper.get_by_id(db, task_id)
        if not task:
            raise NotFoundException(f"任务不存在: {task_id}")

        progress_percent = 0.0
        if task.total_rows > 0:
            progress_percent = round((task.migrated_rows / task.total_rows) * 100, 2)

        return MigrationProgressResponse(
            task_id=task.id,
            status=task.status,
            total_rows=task.total_rows,
            migrated_rows=task.migrated_rows,
            progress_percent=progress_percent,
            current_batch=task.current_batch,
            error_message=task.error_message,
            created_at=task.created_at.isoformat() if task.created_at else None,
            updated_at=task.updated_at.isoformat() if task.updated_at else None,
        )

    @staticmethod
    def verify_migration(db: Session, task_id: str) -> MigrationVerifyResponse:
        """
        校验迁移数据完整性

        :param db: 数据库会话
        :param task_id: 任务ID
        :return: 校验结果
        """
        task = TaskMapper.get_by_id(db, task_id)
        if not task:
            raise NotFoundException(f"任务不存在: {task_id}")

        if task.status != "completed":
            raise MigrationException(f"只能校验已完成的任务，当前状态: {task.status}")

        LogService.info(task_id, "开始数据完整性校验")

        source_conn = None
        target_conn = None
        try:
            # 查询源数据行数
            source_conn = DatabaseConnector.get_connection(
                task.source_type, task.source_host, task.source_port,
                task.source_database, task.source_username, task.source_password,
            )
            source_cursor = source_conn.cursor()
            count_sql = f"SELECT COUNT(*) FROM ({task.sql_statement}) AS _cnt_sub"
            source_cursor.execute(count_sql)
            source_count = source_cursor.fetchone()[0]
            source_cursor.close()

            # 查询目标表行数
            target_conn = DatabaseConnector.get_connection(
                task.target_type, task.target_host, task.target_port,
                task.target_database, task.target_username, task.target_password,
            )
            target_cursor = target_conn.cursor()
            quote = DatabaseConnector.quote_identifier(task.target_type, task.target_table)
            target_cursor.execute(f"SELECT COUNT(*) FROM {quote}")
            target_count = target_cursor.fetchone()[0]
            target_cursor.close()

            is_match = source_count == target_count
            if is_match:
                msg = f"数据校验通过：源 {source_count} 行 = 目标 {target_count} 行"
            else:
                msg = f"数据校验不一致：源 {source_count} 行 ≠ 目标 {target_count} 行"

            LogService.info(task_id, msg)

            return MigrationVerifyResponse(
                task_id=task_id,
                source_count=source_count,
                target_count=target_count,
                is_match=is_match,
                message=msg,
            )

        except Exception as e:
            error_msg = f"数据校验异常: {str(e)}"
            LogService.error(task_id, error_msg)
            raise MigrationException(error_msg)
        finally:
            for conn in [source_conn, target_conn]:
                if conn:
                    try:
                        conn.close()
                    except Exception:
                        pass

    @staticmethod
    def get_history(db: Session, page: int = 1, size: int = 20) -> MigrationHistoryResponse:
        """查询迁移历史"""
        total, items = TaskMapper.get_list(db, page, size)
        history_items = [
            MigrationHistoryItem(
                id=t.id,
                source_type=t.source_type,
                source_host=t.source_host,
                source_database=t.source_database,
                target_type=t.target_type,
                target_host=t.target_host,
                target_database=t.target_database,
                target_table=t.target_table,
                status=t.status,
                total_rows=t.total_rows,
                migrated_rows=t.migrated_rows,
                created_at=t.created_at.isoformat() if t.created_at else None,
                updated_at=t.updated_at.isoformat() if t.updated_at else None,
                error_message=t.error_message,
            )
            for t in items
        ]
        return MigrationHistoryResponse(total=total, items=history_items)

    @staticmethod
    def get_detail(db: Session, task_id: str) -> dict:
        """查询任务详情"""
        task = TaskMapper.get_by_id(db, task_id)
        if not task:
            raise NotFoundException(f"任务不存在: {task_id}")
        return task.to_dict()

    @staticmethod
    def delete_task(db: Session, task_id: str):
        """删除任务"""
        task = TaskMapper.get_by_id(db, task_id)
        if not task:
            raise NotFoundException(f"任务不存在: {task_id}")
        if task.status == "running":
            raise MigrationException("无法删除运行中的任务")
        LogMapper.delete_by_task_id(db, task_id)
        TaskMapper.delete(db, task_id)
        logger.info(f"任务及日志已删除: {task_id}")

    # ---- 后台执行逻辑 ----

    @staticmethod
    def _execute_migration(task_id: str):
        """
        在后台线程中执行数据迁移（核心逻辑）

        :param task_id: 任务ID
        """
        db = SessionLocal()
        source_conn = None
        target_conn = None

        try:
            task = TaskMapper.get_by_id(db, task_id)
            if not task:
                logger.error(f"任务不存在: {task_id}")
                return

            # 更新状态为运行中
            TaskMapper.update_status(db, task_id, "running")
            LogService.info(task_id, "迁移任务开始执行")

            # 1. 连接源数据库
            LogService.info(task_id, f"正在连接源数据库: {task.source_type}://{task.source_host}:{task.source_port}/{task.source_database}")
            source_conn = DatabaseConnector.get_connection(
                task.source_type, task.source_host, task.source_port,
                task.source_database, task.source_username, task.source_password,
            )
            LogService.info(task_id, "源数据库连接成功")

            # 2. 连接目标数据库
            LogService.info(task_id, f"正在连接目标数据库: {task.target_type}://{task.target_host}:{task.target_port}/{task.target_database}")
            target_conn = DatabaseConnector.get_connection(
                task.target_type, task.target_host, task.target_port,
                task.target_database, task.target_username, task.target_password,
            )
            LogService.info(task_id, "目标数据库连接成功")

            # 3. 获取源数据总行数
            LogService.info(task_id, "正在统计源数据行数...")
            try:
                count_cursor = source_conn.cursor()
                count_sql = f"SELECT COUNT(*) FROM ({task.sql_statement}) AS _cnt_sub"
                count_cursor.execute(count_sql)
                total_rows = count_cursor.fetchone()[0]
                count_cursor.close()
            except Exception:
                LogService.warn(task_id, "无法通过子查询统计行数，将在迁移过程中计数")
                total_rows = 0

            TaskMapper.update_total_rows(db, task_id, total_rows)
            LogService.info(task_id, f"源数据总行数: {total_rows}")

            # 4. 执行源 SQL，获取列元数据
            source_cursor = source_conn.cursor()
            source_cursor.execute(task.sql_statement)
            columns_desc = source_cursor.description
            column_names = [desc[0] for desc in columns_desc]
            LogService.info(task_id, f"查询列: {', '.join(column_names)}")

            # 5. 获取第一批数据用于推断类型
            first_batch = source_cursor.fetchmany(task.batch_size)

            # 6. 推断列类型并创建目标表
            if first_batch:
                column_types = TypeMapper.infer_column_types_from_data(
                    first_batch, column_names, task.target_type
                )
            else:
                column_types = TypeMapper.infer_column_types_from_cursor(
                    columns_desc, task.source_type, task.target_type
                )

            MigrationService._create_target_table(
                target_conn, task.target_table, column_types, task.target_type
            )
            LogService.info(task_id, f"目标表 '{task.target_table}' 已就绪")

            # 7. 断点续传：跳过已迁移的批次
            start_batch = task.current_batch
            migrated_count = task.migrated_rows

            if start_batch > 0:
                LogService.info(task_id, f"断点续传：从批次 {start_batch} 继续，已迁移 {migrated_count} 行")
                # 需要跳过已处理的数据
                # 重新执行查询（上面已经获取了first_batch）
                source_cursor.close()
                source_cursor = source_conn.cursor()
                source_cursor.execute(task.sql_statement)
                skip_rows = start_batch * task.batch_size
                skipped = 0
                while skipped < skip_rows:
                    chunk_size = min(task.batch_size, skip_rows - skipped)
                    skipped_data = source_cursor.fetchmany(chunk_size)
                    if not skipped_data:
                        break
                    skipped += len(skipped_data)
                LogService.info(task_id, f"已跳过 {skipped} 行已迁移数据")
                first_batch = None  # 不再需要第一批
                batch_num = start_batch
            else:
                batch_num = 0

            # 8. 批量迁移数据
            LogService.info(task_id, f"开始批量迁移，批次大小: {task.batch_size}")

            # 处理第一批（如果不是续传）
            if first_batch and start_batch == 0:
                inserted = MigrationService._insert_batch(
                    target_conn, task.target_table, column_names, first_batch, task.target_type
                )
                batch_num += 1
                migrated_count += inserted
                TaskMapper.update_progress(db, task_id, migrated_count, batch_num)
                LogService.debug(task_id, f"批次 {batch_num}: 插入 {inserted} 行，累计 {migrated_count} 行")

            # 继续处理后续批次
            while True:
                rows = source_cursor.fetchmany(task.batch_size)
                if not rows:
                    break

                inserted = MigrationService._insert_batch(
                    target_conn, task.target_table, column_names, rows, task.target_type
                )
                batch_num += 1
                migrated_count += inserted
                TaskMapper.update_progress(db, task_id, migrated_count, batch_num)

                if batch_num % 10 == 0:
                    LogService.info(task_id, f"进度: 批次 {batch_num}, 已迁移 {migrated_count}/{total_rows} 行")

            # 如果之前未能统计总行数，现在更新
            if total_rows == 0:
                TaskMapper.update_total_rows(db, task_id, migrated_count)

            # 9. 迁移完成
            source_cursor.close()
            TaskMapper.update_status(db, task_id, "completed")
            LogService.info(task_id, f"迁移完成：共迁移 {migrated_count} 行，{batch_num} 个批次")

        except Exception as e:
            error_msg = str(e)
            logger.error(f"迁移任务 {task_id} 执行失败: {error_msg}", exc_info=True)
            TaskMapper.update_status(db, task_id, "failed", error_msg)
            LogService.error(task_id, f"迁移失败: {error_msg}")

        finally:
            for conn in [source_conn, target_conn]:
                if conn:
                    try:
                        conn.close()
                    except Exception:
                        pass
            db.close()

    @staticmethod
    def _create_target_table(conn, table_name: str, column_types: list, db_type: str):
        """在目标数据库创建表（如果不存在）"""
        quote = DatabaseConnector.quote_identifier
        columns_sql = ", ".join([
            f"{quote(db_type, name)} {col_type}"
            for name, col_type in column_types
        ])

        if db_type == settings.DB_TYPE_SQLSERVER:
            # SQL Server 没有 IF NOT EXISTS 语法
            check_sql = f"""
            IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = '{table_name}')
            CREATE TABLE {quote(db_type, table_name)} ({columns_sql})
            """
        else:
            check_sql = f"CREATE TABLE IF NOT EXISTS {quote(db_type, table_name)} ({columns_sql})"

        cursor = conn.cursor()
        cursor.execute(check_sql)
        conn.commit()
        cursor.close()

    @staticmethod
    def _insert_batch(conn, table_name: str, column_names: list, rows: list, db_type: str) -> int:
        """批量插入数据到目标表"""
        if not rows:
            return 0

        quote = DatabaseConnector.quote_identifier
        placeholders = ", ".join(["%s"] * len(column_names))
        columns = ", ".join([quote(db_type, name) for name in column_names])
        table = quote(db_type, table_name)

        insert_sql = f"INSERT INTO {table} ({columns}) VALUES ({placeholders})"

        cursor = conn.cursor()
        try:
            # 将 Row 对象转换为元组
            data = [tuple(row) for row in rows]
            cursor.executemany(insert_sql, data)
            conn.commit()
            return len(data)
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cursor.close()
