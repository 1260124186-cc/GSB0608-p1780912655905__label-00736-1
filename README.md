# 每周工作量统计系统

## How to Run

```bash
# 克隆项目后，在根目录执行
docker-compose up --build -d

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f
```

启动完成后访问：
- 管理后台前端：http://localhost:8081
- 后端 API 文档：http://localhost:8000/docs

> 首次启动需要等待 MySQL 初始化完成（约 30 秒），后端会自动重试连接并创建默认管理员账号。

停止服务：
```bash
docker-compose down

# 如需清除数据库数据
docker-compose down -v
```

## Services

| 服务 | 容器名 | 端口映射 | 说明 |
|------|--------|----------|------|
| MySQL 8.0 | workload-mysql | 3307:3306 | 数据库，自动执行建表脚本 |
| Backend (FastAPI) | workload-backend | 8000:8000 | 后端 API 服务 |
| Frontend-Admin (Vue3) | workload-frontend-admin | 8081:80 | 管理后台前端（Nginx） |

## 测试账号

| 角色 | 用户名 | 密码 |
|------|--------|------|
| 管理员 | admin | admin123 |

> 默认管理员由后端首次启动时自动创建。普通用户可通过登录页注册。

## 题目内容

PYTHON应用开发：使用FastAPI、SQLAlchemy和Vue3技术栈开发一个功能完善的每周工作量统计系统。该系统需实现以下核心功能：

1. 工作量数据录入模块：
- 开发人工填写界面，支持录入每周完成的工作情况
- 具体信息字段包括：
a) JIRA处理情况：关闭数、重开数、新增修改建议数、新增问题数、新增用例数、修改用例数、转现场数（需包含转现场原因文本输入）
b) 参与验收情况：编写用例数、发现问题数、回归问题数
c) 报告编写情况：编写XXX版本测试报告、参与修订XXX版本报告（支持多报告条目录入）

2. 数据统计与分析模块：
- 实现多维度时间统计：周统计、月统计、季度统计、年统计
- 支持按不同工作类型（JIRA处理、验收参与、报告编写）进行分类统计
- 提供数据聚合功能，可查看个人、团队不同维度的工作量汇总

3. 数据可视化展示模块：
- 开发多维度数据展示界面，支持表格、柱状图、折线图等多种可视化方式
- 实现数据筛选功能，可按时间范围、工作类型等条件筛选展示内容
- 确保界面响应式设计，适配不同设备屏幕尺寸

4. 数据导出功能：
- 实现按指定格式（如Excel、PDF）导出统计结果的功能
- 支持自定义导出字段和时间范围
- 确保导出文件格式规范、数据准确完整

技术实现要求：
- 后端使用FastAPI构建RESTful API，SQLAlchemy作为ORM工具进行数据库操作
- 前端使用Vue3框架，结合Element Plus或Ant Design Vue组件库开发用户界面
- 数据库设计需合理规划表结构，支持高效的统计查询操作
- 实现用户认证与权限管理，确保数据安全性
- 添加数据校验机制，保证录入数据的完整性和准确性
- 系统需具备良好的可扩展性，便于后续功能迭代和维护

---

## 项目介绍

基于 FastAPI + Vue 3 + Element Plus + ECharts 的每周工作量统计系统，支持工作量录入、多维度统计分析、可视化展示和数据导出。

### 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | Vue 3 + Vite + Element Plus + ECharts + Pinia + Axios |
| 后端 | Python 3.11 / FastAPI + SQLAlchemy 2.0 + PyMySQL |
| 数据库 | MySQL 8.0 |
| 导出 | openpyxl (Excel) + reportlab (PDF) |
| 部署 | Docker + Docker Compose + Nginx |

### 项目结构

```
├── backend/                        # 后端项目
│   ├── app/
│   │   ├── api/                    # 路由层 (Controller)
│   │   │   ├── auth.py             # 认证接口 (登录/注册)
│   │   │   ├── export.py           # 数据导出接口
│   │   │   ├── statistics.py       # 统计分析接口
│   │   │   ├── users.py            # 用户管理接口
│   │   │   └── workloads.py        # 工作量 CRUD 接口
│   │   ├── core/                   # 核心配置
│   │   │   ├── config.py           # 应用配置
│   │   │   ├── database.py         # 数据库连接
│   │   │   ├── exceptions.py       # 全局异常处理
│   │   │   ├── logging_config.py   # 日志配置
│   │   │   └── security.py         # JWT / 密码加密
│   │   ├── models/                 # ORM 模型层
│   │   │   ├── acceptance.py       # 验收记录模型
│   │   │   ├── jira.py             # JIRA 记录模型
│   │   │   ├── operation_log.py    # 操作日志模型
│   │   │   ├── report.py           # 报告记录模型
│   │   │   ├── user.py             # 用户模型
│   │   │   └── workload.py         # 工作量主表模型
│   │   ├── schemas/                # Pydantic 数据校验层
│   │   │   ├── user.py             # 用户相关 Schema
│   │   │   └── workload.py         # 工作量相关 Schema
│   │   ├── services/               # 业务逻辑层
│   │   │   ├── export_service.py   # 导出服务 (Excel/PDF)
│   │   │   ├── log_service.py      # 操作日志服务
│   │   │   ├── statistics_service.py # 统计分析服务
│   │   │   ├── user_service.py     # 用户/认证服务
│   │   │   └── workload_service.py # 工作量服务
│   │   ├── utils/                  # 工具函数
│   │   └── main.py                 # 应用入口
│   ├── .dockerignore
│   ├── .env                        # 环境变量配置
│   ├── Dockerfile
│   ├── pyproject.toml
│   └── requirements.txt            # Python 依赖
├── frontend-admin/                 # 管理后台前端
│   ├── src/
│   │   ├── api/
│   │   │   ├── http.js             # Axios 实例 / 拦截器
│   │   │   └── index.js            # API 接口定义
│   │   ├── assets/styles/
│   │   │   ├── element-theme.scss  # Element Plus 主题覆盖
│   │   │   └── global.scss         # 全局样式
│   │   ├── router/
│   │   │   └── index.js            # 路由配置
│   │   ├── stores/
│   │   │   └── user.js             # 用户状态管理 (Pinia)
│   │   ├── views/
│   │   │   ├── ExportData.vue      # 数据导出页
│   │   │   ├── Layout.vue          # 主布局框架
│   │   │   ├── Login.vue           # 登录/注册页
│   │   │   ├── Statistics.vue      # 数据统计页
│   │   │   ├── UserManage.vue      # 用户管理页
│   │   │   ├── Visualization.vue   # 可视化展示页
│   │   │   └── WorkloadEntry.vue   # 工作量录入页
│   │   ├── App.vue                 # 根组件
│   │   └── main.js                 # 前端入口
│   ├── .dockerignore
│   ├── Dockerfile
│   ├── index.html                  # HTML 入口
│   ├── nginx.conf                  # Nginx 配置
│   ├── package.json                # 前端依赖
│   └── vite.config.js              # Vite 构建配置
├── database/
│   └── schema.sql                  # 建表脚本
├── docs/
│   └── project_design.md           # 设计文档
├── docker-compose.yml              # Docker 编排配置
├── .gitignore
└── README.md
```

### 功能模块

- **工作量录入**：按周录入 JIRA 处理、验收参与、报告编写三类工作数据，支持草稿/提交状态，多报告条目动态添加
- **数据统计**：周/月/季度/年多维度统计，个人/团队/分类三种视角
- **可视化展示**：汇总卡片、柱状图趋势、折线图变化，按工作类型筛选
- **数据导出**：Excel / PDF 两种格式，自定义字段和时间范围，导出前预览
- **用户管理**：用户注册、角色编辑、启用/禁用（管理员）

### 工程特性

- JWT 认证 + 角色权限控制
- 全局异常处理 (HTTP / Validation / 未知异常)
- Loguru 结构化日志 (控制台 + 文件轮转)
- 操作日志记录 (增删改 + 登录)
- Pydantic 入参校验
- Docker 多阶段构建，支持 ARM / x86 跨平台
