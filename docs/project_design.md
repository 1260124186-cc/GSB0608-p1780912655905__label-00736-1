# 每周工作量统计系统 - 项目设计文档

## 1. 系统架构

```mermaid
flowchart TD
    subgraph Frontend["前端 (Vue3 + Element Plus)"]
        A[登录页] --> B[主布局]
        B --> C[工作量录入]
        B --> D[数据统计]
        B --> E[可视化展示]
        B --> F[数据导出]
        B --> G[用户管理]
    end

    subgraph Backend["后端 (FastAPI + SQLAlchemy)"]
        H[API Router Layer]
        I[Service Layer]
        J[Model Layer / ORM]
        K[Core: Auth / Exception / Logging]
    end

    subgraph DB["数据库 (MySQL 8.0)"]
        L[(users)]
        M[(workload_records)]
        N[(jira_records)]
        O[(acceptance_records)]
        P[(report_records)]
        Q[(operation_logs)]
    end

    Frontend -->|Axios HTTP| H
    H --> I
    I --> J
    J --> DB
    K -.-> H
    K -.-> I
```

## 2. ER 图

```mermaid
erDiagram
    users {
        int id PK
        varchar username UK
        varchar password_hash
        varchar real_name
        varchar role
        varchar team
        datetime created_at
        datetime updated_at
        tinyint is_active
    }

    workload_records {
        int id PK
        int user_id FK
        date week_start_date
        int year
        int week_number
        varchar status
        datetime created_at
        datetime updated_at
    }

    jira_records {
        int id PK
        int workload_id FK
        int closed_count
        int reopened_count
        int new_suggestion_count
        int new_issue_count
        int new_case_count
        int modified_case_count
        int transferred_count
        text transfer_reason
    }

    acceptance_records {
        int id PK
        int workload_id FK
        int case_written_count
        int issue_found_count
        int regression_count
    }

    report_records {
        int id PK
        int workload_id FK
        varchar report_type
        varchar version_name
        text description
    }

    operation_logs {
        int id PK
        int user_id FK
        varchar action
        varchar resource
        int resource_id
        text detail
        varchar ip_address
        datetime created_at
    }

    users ||--o{ workload_records : "fills"
    workload_records ||--o| jira_records : "has"
    workload_records ||--o| acceptance_records : "has"
    workload_records ||--o{ report_records : "has"
    users ||--o{ operation_logs : "generates"
```

## 3. 接口清单

### 3.1 认证模块 (AuthController)
| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/auth/login` | 用户登录，返回JWT |
| POST | `/api/auth/register` | 用户注册 |
| GET | `/api/auth/me` | 获取当前用户信息 |
| PUT | `/api/auth/password` | 修改密码 |

### 3.2 工作量录入模块 (WorkloadController)
| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/workloads` | 创建周工作量记录 |
| PUT | `/api/workloads/{id}` | 更新工作量记录 |
| GET | `/api/workloads` | 查询工作量列表(分页/筛选) |
| GET | `/api/workloads/{id}` | 查询单条工作量详情 |
| DELETE | `/api/workloads/{id}` | 删除工作量记录 |

### 3.3 统计分析模块 (StatisticsController)
| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/statistics/personal` | 个人统计(周/月/季/年) |
| GET | `/api/statistics/team` | 团队统计汇总 |
| GET | `/api/statistics/category` | 按工作类型分类统计 |

### 3.4 数据导出模块 (ExportController)
| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/export/excel` | 导出Excel |
| POST | `/api/export/pdf` | 导出PDF |

### 3.5 用户管理模块 (UserController)
| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/users` | 用户列表(管理员) |
| PUT | `/api/users/{id}` | 更新用户信息 |
| PUT | `/api/users/{id}/status` | 启用/禁用用户 |

## 4. UI/UX 规范

| 属性 | 值 |
|------|-----|
| 主色调 | `#409EFF` (Element Plus 蓝) |
| 辅助色 | `#67C23A` 成功 / `#E6A23C` 警告 / `#F56C6C` 危险 |
| 背景色 | `#F5F7FA` 页面背景 / `#FFFFFF` 卡片背景 |
| 字体 | `"PingFang SC", "Helvetica Neue", Arial, sans-serif` |
| 标题字号 | 20px (页面) / 16px (卡片) / 14px (正文) |
| 圆角 | 8px (卡片) / 4px (按钮/输入框) |
| 阴影 | `0 2px 12px rgba(0,0,0,0.08)` |
| 间距体系 | 8px / 16px / 24px / 32px |
