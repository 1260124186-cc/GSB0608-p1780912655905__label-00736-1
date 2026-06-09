-- ============================================
-- 每周工作量统计系统 - 数据库建表脚本
-- MySQL 8.0+
-- ============================================

CREATE DATABASE IF NOT EXISTS workload_stats DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE workload_stats;

-- 用户表
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE COMMENT '登录用户名',
    password_hash VARCHAR(255) NOT NULL COMMENT '密码哈希',
    real_name VARCHAR(50) NOT NULL COMMENT '真实姓名',
    role VARCHAR(20) NOT NULL DEFAULT 'user' COMMENT '角色: admin/user',
    team VARCHAR(100) DEFAULT NULL COMMENT '所属团队',
    is_active TINYINT(1) NOT NULL DEFAULT 1 COMMENT '是否启用',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_team (team),
    INDEX idx_role (role)
) ENGINE=InnoDB COMMENT='用户表';

-- 工作量主记录表
CREATE TABLE workload_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL COMMENT '用户ID',
    week_start_date DATE NOT NULL COMMENT '周起始日期(周一)',
    year INT NOT NULL COMMENT '年份',
    week_number INT NOT NULL COMMENT '第几周',
    status VARCHAR(20) NOT NULL DEFAULT 'draft' COMMENT '状态: draft/submitted/approved',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uk_user_week (user_id, year, week_number),
    INDEX idx_year_week (year, week_number),
    INDEX idx_week_start (week_start_date),
    CONSTRAINT fk_workload_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB COMMENT='工作量主记录表';

-- JIRA处理记录表
CREATE TABLE jira_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    workload_id INT NOT NULL UNIQUE COMMENT '工作量记录ID',
    closed_count INT NOT NULL DEFAULT 0 COMMENT '关闭数',
    reopened_count INT NOT NULL DEFAULT 0 COMMENT '重开数',
    new_suggestion_count INT NOT NULL DEFAULT 0 COMMENT '新增修改建议数',
    new_issue_count INT NOT NULL DEFAULT 0 COMMENT '新增问题数',
    new_case_count INT NOT NULL DEFAULT 0 COMMENT '新增用例数',
    modified_case_count INT NOT NULL DEFAULT 0 COMMENT '修改用例数',
    transferred_count INT NOT NULL DEFAULT 0 COMMENT '转现场数',
    transfer_reason TEXT DEFAULT NULL COMMENT '转现场原因',
    CONSTRAINT fk_jira_workload FOREIGN KEY (workload_id) REFERENCES workload_records(id) ON DELETE CASCADE
) ENGINE=InnoDB COMMENT='JIRA处理记录表';

-- 参与验收记录表
CREATE TABLE acceptance_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    workload_id INT NOT NULL UNIQUE COMMENT '工作量记录ID',
    case_written_count INT NOT NULL DEFAULT 0 COMMENT '编写用例数',
    issue_found_count INT NOT NULL DEFAULT 0 COMMENT '发现问题数',
    regression_count INT NOT NULL DEFAULT 0 COMMENT '回归问题数',
    CONSTRAINT fk_acceptance_workload FOREIGN KEY (workload_id) REFERENCES workload_records(id) ON DELETE CASCADE
) ENGINE=InnoDB COMMENT='参与验收记录表';

-- 报告编写记录表
CREATE TABLE report_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    workload_id INT NOT NULL COMMENT '工作量记录ID',
    report_type VARCHAR(20) NOT NULL COMMENT '类型: write/revise',
    version_name VARCHAR(100) NOT NULL COMMENT '版本名称',
    description TEXT DEFAULT NULL COMMENT '备注说明',
    INDEX idx_workload (workload_id),
    CONSTRAINT fk_report_workload FOREIGN KEY (workload_id) REFERENCES workload_records(id) ON DELETE CASCADE
) ENGINE=InnoDB COMMENT='报告编写记录表';

-- 操作日志表
CREATE TABLE operation_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT DEFAULT NULL COMMENT '操作用户ID',
    action VARCHAR(50) NOT NULL COMMENT '操作类型: CREATE/UPDATE/DELETE/LOGIN',
    resource VARCHAR(50) NOT NULL COMMENT '资源类型',
    resource_id INT DEFAULT NULL COMMENT '资源ID',
    detail TEXT DEFAULT NULL COMMENT '操作详情JSON',
    ip_address VARCHAR(45) DEFAULT NULL COMMENT 'IP地址',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_user (user_id),
    INDEX idx_action (action),
    INDEX idx_created (created_at),
    CONSTRAINT fk_log_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB COMMENT='操作日志表';

-- 仪表盘卡片配置表
CREATE TABLE dashboard_card_configs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL COMMENT '用户ID',
    card_key VARCHAR(50) NOT NULL COMMENT '卡片标识',
    visible TINYINT(1) NOT NULL DEFAULT 1 COMMENT '是否可见',
    sort_order INT NOT NULL DEFAULT 0 COMMENT '排序序号',
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uk_user_card (user_id, card_key),
    CONSTRAINT fk_card_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB COMMENT='仪表盘卡片配置表';

-- 默认管理员由后端首次启动时自动创建 (admin / admin123)
