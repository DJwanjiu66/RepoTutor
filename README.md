# RepoTutor

> Turn any codebase into your personal AI tutor.

将你的代码仓库变成专属的 AI 编程导师。

## 项目介绍

RepoTutor 是一个正在开发中的智能编程学习与模拟面试平台，
旨在通过项目源码分析、知识点提取、个性化学习路线生成
以及 AI 模拟面试，帮助开发者深入理解项目代码和技术原理。

当前版本已实现本地项目分析与基于 MySQL 的用户管理功能，
后续将逐步接入 Web 服务和大语言模型。

## 当前版本

v0.3.0 — Project Management and Analysis Persistence

## 已实现功能
### 项目管理

- 支持用户项目管理与数据隔离
- 支持项目新增、查询与逻辑删除
- 支持项目分析报告持久化
- 支持文件明细及 AST 数据保存
- 支持历史分析报告查询
- 支持模糊搜索与分页查询
- 支持项目扫描次数统计
- 支持统一命令行交互入口
### 项目源码分析

- 项目目录递归扫描
- 无关目录与环境配置文件过滤
- 文件数量统计
- 文件扩展名统计
- 编程语言识别
- 代码行数统计
- Python AST 源码分析
- JSON 分析报告生成

### 用户管理

- 用户注册与登录
- 用户登录状态管理
- 用户信息查询
- 用户邮箱修改
- 用户密码修改
- 账号注销与逻辑删除
- 用户名及邮箱重复检测

### 数据库与安全

- MySQL 数据持久化
- PyMySQL 数据库连接
- 参数化 SQL 查询
- 事务提交与回滚
- Argon2id 密码哈希与验证
- 环境变量配置管理
- Repository 与 Service 分层设计

### 自动化测试

- pytest 单元测试
- Mock 模拟数据库操作
- 参数化测试
- 异常处理测试

## 技术栈

| 类别 | 技术 |
| --- | --- |
| 编程语言 | Python 3.13 |
| 数据库 | MySQL 8.0 |
| 数据库驱动 | PyMySQL |
| 密码哈希 | Argon2id |
| 配置管理 | python-dotenv |
| 源码分析 | AST |
| 自动化测试 | pytest |
| 版本控制 | Git / GitHub |

## 项目结构

```text
RepoTutor/
├── repotutor/
│   ├── __init__.py
│   ├── parser.py
│   ├── code_analyzer.py
│   ├── report.py
│   ├── config.py
│   ├── database.py
│   ├── security.py
│   ├── user_repository.py
│   └── user_service.py
├── tests/
│   ├── test_parser.py
│   └── test_user_service.py
├── sql/
│   └── schema.sql
├── reports/
├── .env.example
├── .gitignore
├── main.py
├── demo_users.py
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

## 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/DJwanjiu66/RepoTutor.git
cd RepoTutor
```

### 2. 创建虚拟环境

```bash
python -m venv .venv
```

Windows PowerShell：

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux / macOS：

```bash
source .venv/bin/activate
```

### 3. 安装项目依赖

```bash
python -m pip install -r requirements.txt
```

开发环境安装：

```bash
python -m pip install -r requirements-dev.txt
```

### 4. 初始化数据库

安装并启动 MySQL 8.0。

使用具备建库和建表权限的账号执行：

```sql
SOURCE sql/schema.sql;
```

也可以使用 Navicat 打开并执行 schema.sql 文件。

为应用程序创建独立的数据库账号，
授予 repotutor 数据库所需的数据操作权限。

### 5. 配置环境变量

复制 .env.example 并重命名为 .env。

Windows PowerShell：

```powershell
Copy-Item .env.example .env
```

填写本地数据库连接信息：

```dotenv
DB_HOST=localhost
DB_PORT=3306
DB_USER=repotutor_user
DB_PASSWORD=
DB_NAME=repotutor
DB_CHARSET=utf8mb4
```

请勿将包含真实数据库密码的 .env 文件提交到 Git 仓库。

### 6. 启动项目分析器

```bash
python main.py
```

### 7. 启动用户管理模块

python -m repotutor.cli
## 运行测试

```bash
python -m pytest -v
```

当前版本包含10项自动化测试，覆盖项目扫描、
用户注册、异常账号登录和注销密码验证等功能。

## 开发路线

- [x] v0.1.0 项目源码解析与分析报告
- [x] v0.2.0 MySQL 集成与用户管理
- [x] v0.3.0 项目管理与分析结果持久化
- [ ] v0.4.0 FastAPI 后端接口
- [ ] v0.5.0 Vue 3 前端页面
- [ ] v0.6.0 AI 源码分析与知识点提取
- [ ] v0.7.0 个性化学习计划
- [ ] v0.8.0 AI 模拟技术面试
- [ ] v0.9.0 系统测试与性能优化
- [ ] v1.0.0 服务器部署与正式发布

## 更新日志

### v0.2.0

- 集成 MySQL 数据库
- 实现用户注册与登录
- 实现用户信息修改和账号注销
- 引入 Argon2id 密码哈希
- 引入环境变量配置管理
- 实现 Repository 和 Service 分层
- 新增数据库初始化脚本
- 增加用户模块自动化测试
- 修复项目目录过滤问题

### v0.1.0

- 实现本地项目扫描
- 实现编程语言识别与代码统计
- 实现 Python AST 代码分析
- 实现 JSON 报告生成
- 建立基础自动化测试

## Project Status

Under active development.