# 数据库数据迁移工具 (DB Migration Tool)

## How to Run

### 环境要求
- Docker >= 20.10
- Docker Compose >= 2.0

### 启动命令
```bash
# 克隆项目
git clone <repository-url>
cd label-02939

# 一键启动（会创建 migration-net 网络）
docker-compose up --build -d

# 查看日志
docker-compose logs -f
```

### 访问地址
- 前端管理界面：http://localhost:8081

---

### 本地开发运行（不使用 Docker）

#### 环境要求
- Python >= 3.11
- Node.js >= 18
- npm >= 9

#### 后端启动

```bash
# 进入后端目录
cd backend

# 创建并激活虚拟环境
python -m venv venv
# Windows
venv\Scripts\activate
# Linux / macOS
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 启动后端服务（默认端口 8080）
python -m app.main
```

后端启动后可访问：
- API 服务：http://localhost:8080
- 健康检查：http://localhost:8080/api/health

#### 前端启动

```bash
# 进入前端目录
cd frontend-admin

# 安装依赖
npm install

# 启动开发服务器（默认端口 5173，已配置 /api 代理到后端 8080）
npm run dev
```

前端启动后访问：http://localhost:5173

#### 环境变量说明

| 变量名 | 默认值 | 说明 |
|--------|--------|------|
| APP_ENV | development | 运行环境 |
| DATABASE_URL | sqlite:///data/migration.db | 本地任务管理数据库路径 |
| LOG_LEVEL | INFO | 日志级别 |
| DEFAULT_BATCH_SIZE | 1000 | 默认批次大小 |
| MAX_BATCH_SIZE | 10000 | 最大批次大小 |
| CONNECTION_TIMEOUT | 10 | 数据库连接超时（秒） |

---

## Services

| 服务名 | 端口 | 说明 |
|--------|------|------|
| frontend-admin | 8081 | 前端管理界面（Vue 3 + Element Plus） |
| backend | 8080 | 后端 API 服务（Python FastAPI） |

## 测试账号

本项目为工具类软件，无需登录认证，打开即用。

## 题目内容

开发一个可视化的数据库数据迁移脚本软件，该软件需具备以下功能：从源数据库执行指定的SQL语句以获取数据，并将查询结果完整、准确地迁移至本地目标数据库。软件应提供直观的用户界面，包含源数据库连接配置区域（支持输入数据库类型、主机地址、端口号、数据库名称、用户名及密码）、SQL语句编辑区域（支持语法高亮和基本编辑功能）、目标数据库连接配置区域（同源数据库配置项）、执行进度显示区域以及结果反馈区域。实现过程中需确保数据传输的安全性，支持常见的数据库类型（如MySQL、PostgreSQL、SQL Server等），并提供详细的错误处理机制和日志记录功能。脚本软件应具备断点续传或数据校验能力，以保证数据迁移的完整性和一致性。完成开发后需进行全面测试，包括不同数据库类型间的迁移测试、大数据量迁移性能测试以及异常场景处理测试。使用python来写

## 项目简介

本项目是一个可视化的数据库数据迁移工具，支持从源数据库执行 SQL 获取数据并迁移至目标数据库。提供完整的 Web 界面，包括：

- **多数据库支持**：MySQL、PostgreSQL、SQL Server
- **SQL 编辑器**：支持语法高亮、行号显示
- **连接管理**：源/目标数据库连接配置与测试
- **批量迁移**：支持自定义批次大小的批量数据迁移
- **断点续传**：迁移失败后可从断点恢复
- **数据校验**：迁移完成后自动校验数据完整性
- **实时进度**：迁移过程中实时显示进度和日志
- **操作日志**：完整的操作日志记录

## 技术架构

- **前端**：Vue 3 + Vite + Element Plus + Pinia + vue-codemirror
- **后端**：Python 3.11 + FastAPI + SQLAlchemy + pymysql/psycopg2/pymssql
- **容器化**：Docker + Docker Compose

## 项目结构

```
label-02939/
├── README.md                    # 项目说明
├── docker-compose.yml           # Docker Compose 主配置
├── docker-compose.test.yml      # 测试数据库 Docker Compose 配置
├── .gitignore                   # Git 忽略文件
├── docs/
│   └── project_design.md        # 项目设计文档
├── test-db/
│   └── init-source.sql          # 测试源库初始化 SQL
├── backend/                     # 后端服务（Python FastAPI）
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── schema.sql               # 本地 SQLite 建表语句
│   └── app/
│       ├── main.py              # 应用入口
│       ├── config.py            # 配置
│       ├── database.py          # 数据库初始化
│       ├── entity/              # 数据模型
│       ├── schema/              # 请求/响应 DTO
│       ├── mapper/              # 数据访问层
│       ├── service/             # 业务逻辑层
│       ├── controller/          # API 路由层
│       └── utils/               # 工具类
└── frontend-admin/              # 前端管理界面（Vue 3）
    ├── Dockerfile
    ├── nginx.conf
    ├── package.json
    └── src/
        ├── main.js
        ├── App.vue
        ├── api/                 # API 请求
        ├── store/               # Pinia 状态管理
        ├── router/              # 路由配置
        ├── views/               # 页面视图
        ├── components/          # 可复用组件
        └── styles/              # 全局样式
```

## 测试说明

### 一键启动测试数据库

> 注意：需要先启动主服务（`docker-compose up -d`），因为测试数据库依赖主服务创建的 `migration-net` 网络。

源库自动建表并灌入测试数据，目标库为空库：

```bash
# 1. 先启动主服务（创建 migration-net 网络）
docker-compose up -d

# 2. 再启动测试数据库（加入同一网络）
docker-compose -f docker-compose.test.yml up -d
```

等待约 30 秒初始化完成。源库包含两张表：
- `employees` — 5 条正常业务数据，用于验证迁移成功
- `problematic_data` — 含 NULL、超长文本、特殊字符等边界数据

初始化 SQL 见 `test-db/init-source.sql`。

### 连接信息

#### Docker 环境（推荐）

所有服务在同一 Docker 网络 `migration-net` 中，使用容器名作为主机地址，端口为容器内部端口 `3306`：

| | 源数据库 | 目标数据库 |
|--|----------|------------|
| 类型 | mysql | mysql |
| 主机 | `test-mysql-source` | `test-mysql-target` |
| 端口 | 3306 | 3306 |
| 库名 | source_db | target_db |
| 用户 | root | root |
| 密码 | root123 | root123 |

#### 本地开发环境（不使用 Docker 运行后端）

后端直接在宿主机运行时，通过映射端口访问测试数据库：

| | 源数据库 | 目标数据库 |
|--|----------|------------|
| 类型 | mysql | mysql |
| 主机 | `127.0.0.1` | `127.0.0.1` |
| 端口 | 3307 | 3308 |
| 库名 | source_db | target_db |
| 用户 | root | root |
| 密码 | root123 | root123 |

#### 连接宿主机上的数据库

如果数据库安装在宿主机上（非 Docker），在 Docker 环境中主机地址填 `host.docker.internal`。

### 场景一：迁移成功

SQL 语句填写：`SELECT * FROM employees`，目标表名填 `employees_copy`。

预期：状态 `completed`，迁移 5 行，数据校验通过。

验证：
```bash
docker exec test-mysql-target mysql -uroot -proot123 target_db -e "SELECT * FROM employees_copy;"
```

### 场景二：迁移失败

任选一种方式：

| 方式 | 操作 | 预期错误 |
|------|------|----------|
| 密码错误 | 目标库密码填 `wrong_password` | 连接失败 |
| 表不存在 | SQL 填 `SELECT * FROM not_exist_table` | table doesn't exist |
| 库不存在 | 目标库名填 `no_such_db` | unknown database |

### 清理

```bash
docker-compose -f docker-compose.test.yml down -v
```
