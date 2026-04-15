-- ==========================================
-- 数据库迁移工具 - 本地任务管理数据库建表语句
-- 数据库类型: SQLite
-- 说明: 该表用于存储迁移任务状态和日志，由 SQLAlchemy ORM 自动创建
-- ==========================================

-- 迁移任务表
CREATE TABLE IF NOT EXISTS migration_task (
    id              VARCHAR(36)     PRIMARY KEY,                    -- 任务ID (UUID)
    -- 源数据库配置
    source_type     VARCHAR(20)     NOT NULL,                       -- 源数据库类型: mysql/postgresql/sqlserver
    source_host     VARCHAR(255)    NOT NULL,                       -- 源主机地址
    source_port     INTEGER         NOT NULL,                       -- 源端口号
    source_database VARCHAR(255)    NOT NULL,                       -- 源数据库名
    source_username VARCHAR(255)    NOT NULL,                       -- 源用户名
    source_password VARCHAR(255)    NOT NULL,                       -- 源密码
    -- 目标数据库配置
    target_type     VARCHAR(20)     NOT NULL,                       -- 目标数据库类型
    target_host     VARCHAR(255)    NOT NULL,                       -- 目标主机地址
    target_port     INTEGER         NOT NULL,                       -- 目标端口号
    target_database VARCHAR(255)    NOT NULL,                       -- 目标数据库名
    target_username VARCHAR(255)    NOT NULL,                       -- 目标用户名
    target_password VARCHAR(255)    NOT NULL,                       -- 目标密码
    -- 迁移配置
    target_table    VARCHAR(255)    NOT NULL,                       -- 目标表名
    sql_statement   TEXT            NOT NULL,                       -- SQL查询语句
    -- 状态跟踪
    status          VARCHAR(20)     NOT NULL DEFAULT 'pending',     -- 任务状态: pending/running/completed/failed/paused
    total_rows      INTEGER         DEFAULT 0,                      -- 源数据总行数
    migrated_rows   INTEGER         DEFAULT 0,                      -- 已迁移行数
    batch_size      INTEGER         DEFAULT 1000,                   -- 每批次处理行数
    current_batch   INTEGER         DEFAULT 0,                      -- 当前已完成批次号（用于断点续传）
    error_message   TEXT,                                           -- 错误信息
    -- 时间戳
    created_at      DATETIME        DEFAULT CURRENT_TIMESTAMP,      -- 创建时间
    updated_at      DATETIME        DEFAULT CURRENT_TIMESTAMP       -- 更新时间
);

-- 迁移日志表
CREATE TABLE IF NOT EXISTS migration_log (
    id              INTEGER         PRIMARY KEY AUTOINCREMENT,      -- 日志ID
    task_id         VARCHAR(36)     NOT NULL,                       -- 关联任务ID
    level           VARCHAR(10)     NOT NULL,                       -- 日志级别: DEBUG/INFO/WARN/ERROR
    message         TEXT            NOT NULL,                       -- 日志内容
    created_at      DATETIME        DEFAULT CURRENT_TIMESTAMP,      -- 创建时间
    FOREIGN KEY (task_id) REFERENCES migration_task(id)
);

-- 索引
CREATE INDEX IF NOT EXISTS idx_migration_task_status ON migration_task(status);
CREATE INDEX IF NOT EXISTS idx_migration_task_created_at ON migration_task(created_at);
CREATE INDEX IF NOT EXISTS idx_migration_log_task_id ON migration_log(task_id);
CREATE INDEX IF NOT EXISTS idx_migration_log_level ON migration_log(level);
CREATE INDEX IF NOT EXISTS idx_migration_log_created_at ON migration_log(created_at);
