# 数据库数据迁移工具 - 项目设计文档

## 系统架构

```mermaid
flowchart TD
    A[用户浏览器] -->|HTTP/8081| B[Nginx 前端服务]
    B -->|API 代理 /api| C[FastAPI 后端服务]
    C -->|读取数据| D[(源数据库)]
    C -->|写入数据| E[(目标数据库)]
    C -->|任务管理| F[(本地 SQLite)]

    subgraph 前端 Vue 3
        B --> G[数据库连接配置]
        B --> H[SQL 编辑器]
        B --> I[迁移进度面板]
        B --> J[日志查看器]
    end

    subgraph 后端 FastAPI
        C --> K[ConnectionController]
        C --> L[MigrationController]
        C --> M[LogController]
        K --> N[ConnectionService]
        L --> O[MigrationService]
        M --> P[LogService]
        O --> Q[DatabaseConnector]
        O --> R[TypeMapper]
    end

    subgraph 支持的数据库
        D --> S[MySQL]
        D --> T[PostgreSQL]
        D --> U[SQL Server]
        E --> S
        E --> T
        E --> U
    end
```

## ER 图

```mermaid
erDiagram
    MIGRATION_TASK {
        string id PK "UUID 任务ID"
        string source_type "源数据库类型"
        string source_host "源主机地址"
        int source_port "源端口"
        string source_database "源数据库名"
        string source_username "源用户名"
        string source_password "源密码(加密)"
        string target_type "目标数据库类型"
        string target_host "目标主机地址"
        int target_port "目标端口"
        string target_database "目标数据库名"
        string target_username "目标用户名"
        string target_password "目标密码(加密)"
        string target_table "目标表名"
        text sql_statement "SQL语句"
        string status "状态: pending/running/completed/failed/paused"
        int total_rows "总行数"
        int migrated_rows "已迁移行数"
        int batch_size "批次大小"
        int current_batch "当前批次"
        text error_message "错误信息"
        datetime created_at "创建时间"
        datetime updated_at "更新时间"
    }

    MIGRATION_LOG {
        int id PK "自增ID"
        string task_id FK "关联任务ID"
        string level "日志级别: DEBUG/INFO/WARN/ERROR"
        text message "日志内容"
        datetime created_at "创建时间"
    }

    MIGRATION_TASK ||--o{ MIGRATION_LOG : "has"
```

## 接口清单

### ConnectionController - 数据库连接管理

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /api/connection/test | 测试数据库连接 |

### MigrationController - 数据迁移管理

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /api/migration/execute | 创建并执行迁移任务 |
| GET | /api/migration/progress/{task_id} | 查询迁移进度 |
| POST | /api/migration/resume/{task_id} | 恢复中断的迁移 |
| POST | /api/migration/verify/{task_id} | 校验迁移数据 |
| GET | /api/migration/history | 查询迁移历史列表 |
| GET | /api/migration/detail/{task_id} | 查询迁移任务详情 |
| DELETE | /api/migration/{task_id} | 删除迁移任务 |

### LogController - 日志管理

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/logs/{task_id} | 查询指定任务的日志 |
| GET | /api/logs | 查询全部日志 |
| DELETE | /api/logs/{task_id} | 清除指定任务日志 |

### 通用接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/health | 健康检查 |

## UI/UX 规范

### 色彩体系
- **主色调**: #409EFF (Element Plus 默认蓝)
- **成功色**: #67C23A
- **警告色**: #E6A23C
- **危险色**: #F56C6C
- **信息色**: #909399
- **背景色**: #F5F7FA
- **卡片背景**: #FFFFFF
- **文字主色**: #303133
- **文字辅色**: #606266
- **边框色**: #DCDFE6

### 字体规范
- **主字体**: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif
- **代码字体**: "JetBrains Mono", "Fira Code", "Source Code Pro", Consolas, monospace
- **标题字号**: 20px / 18px / 16px
- **正文字号**: 14px
- **辅助字号**: 12px

### 卡片与间距
- **卡片圆角**: 8px
- **卡片阴影**: 0 2px 12px rgba(0, 0, 0, 0.06)
- **内边距**: 20px (卡片), 24px (页面)
- **间距系统**: 8px / 12px / 16px / 20px / 24px / 32px

### 交互规范
- 按钮 Hover 效果: 透明度降低或颜色加深
- 操作按钮 Loading 状态: 使用 Element Plus loading
- 成功反馈: ElMessage.success
- 失败反馈: ElMessage.error
- 确认操作: ElMessageBox.confirm
