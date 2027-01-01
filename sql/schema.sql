-- =========================================
-- RepoTutor Database Schema
-- Version: 0.3.0
-- Database: MySQL 8.0
-- =========================================


-- =========================================
-- 1. 创建数据库
-- =========================================

CREATE DATABASE IF NOT EXISTS repotutor
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_0900_ai_ci;

USE repotutor;


-- =========================================
-- 2. 用户信息表
-- =========================================

CREATE TABLE IF NOT EXISTS users (
    id BIGINT PRIMARY KEY AUTO_INCREMENT
        COMMENT '用户ID',

    username VARCHAR(50) NOT NULL
        COMMENT '用户名',

    password_hash VARCHAR(255) NOT NULL
        COMMENT '密码哈希值',

    email VARCHAR(100) NOT NULL
        COMMENT '邮箱',

    status TINYINT NOT NULL DEFAULT 1
        COMMENT '账号状态：0禁用，1正常，2已注销',

    created_at DATETIME NOT NULL
        DEFAULT CURRENT_TIMESTAMP
        COMMENT '创建时间',

    updated_at DATETIME NOT NULL
        DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP
        COMMENT '更新时间',

    UNIQUE KEY uk_users_username (username),

    UNIQUE KEY uk_users_email (email)

) ENGINE = InnoDB
  DEFAULT CHARSET = utf8mb4
  COLLATE = utf8mb4_0900_ai_ci
  COMMENT = '用户信息表';


-- =========================================
-- 3. 项目信息表
-- =========================================

CREATE TABLE IF NOT EXISTS projects (
    id BIGINT PRIMARY KEY AUTO_INCREMENT
        COMMENT '项目ID',

    user_id BIGINT NOT NULL
        COMMENT '所属用户ID',

    project_name VARCHAR(255) NOT NULL
        COMMENT '项目名称',

    project_path VARCHAR(1024) NOT NULL
        COMMENT '项目本地路径',

    status TINYINT NOT NULL DEFAULT 1
        COMMENT '项目状态：0已删除，1正常',

    created_at DATETIME NOT NULL
        DEFAULT CURRENT_TIMESTAMP
        COMMENT '创建时间',

    updated_at DATETIME NOT NULL
        DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP
        COMMENT '更新时间',

    INDEX idx_projects_user_id (user_id),

    CONSTRAINT fk_projects_user_id
        FOREIGN KEY (user_id)
        REFERENCES users(id)
        ON DELETE RESTRICT
        ON UPDATE RESTRICT

) ENGINE = InnoDB
  DEFAULT CHARSET = utf8mb4
  COLLATE = utf8mb4_0900_ai_ci
  COMMENT = '项目信息表';


-- =========================================
-- 4. 项目分析报告表
-- =========================================

CREATE TABLE IF NOT EXISTS analysis_reports (
    id BIGINT PRIMARY KEY AUTO_INCREMENT
        COMMENT '分析报告ID',

    project_id BIGINT NOT NULL
        COMMENT '所属项目ID',

    file_count INT UNSIGNED NOT NULL DEFAULT 0
        COMMENT '文件总数量',

    folder_count INT UNSIGNED NOT NULL DEFAULT 0
        COMMENT '文件夹总数量',

    total_lines BIGINT UNSIGNED NOT NULL DEFAULT 0
        COMMENT '代码总行数',

    extension_count JSON NOT NULL
        COMMENT '文件扩展名统计',

    language_count JSON NOT NULL
        COMMENT '编程语言文件数量统计',

    line_count JSON NOT NULL
        COMMENT '各编程语言代码行数统计',

    failed_files JSON NOT NULL
        COMMENT '读取失败的文件列表',

    created_at DATETIME NOT NULL
        DEFAULT CURRENT_TIMESTAMP
        COMMENT '报告生成时间',

    INDEX idx_reports_project_created (
        project_id, created_at
    ),

    CONSTRAINT fk_reports_project_id
        FOREIGN KEY (project_id)
        REFERENCES projects(id)
        ON DELETE RESTRICT
        ON UPDATE RESTRICT

) ENGINE = InnoDB
  DEFAULT CHARSET = utf8mb4
  COLLATE = utf8mb4_0900_ai_ci
  COMMENT = '项目分析报告表';


-- =========================================
-- 5. 项目文件信息表
-- =========================================

CREATE TABLE IF NOT EXISTS project_files (
    id BIGINT PRIMARY KEY AUTO_INCREMENT
        COMMENT '文件记录ID',

    report_id BIGINT NOT NULL
        COMMENT '所属分析报告ID',

    file_name VARCHAR(255) NOT NULL
        COMMENT '文件名称',

    relative_path VARCHAR(1024) NOT NULL
        COMMENT '文件相对路径',

    extension VARCHAR(50)
        COMMENT '文件扩展名',

    language VARCHAR(100)
        COMMENT '编程语言',

    line_count INT UNSIGNED
        COMMENT '代码行数',

    ast_data JSON
        COMMENT 'Python抽象语法树分析结果',

    created_at DATETIME NOT NULL
        DEFAULT CURRENT_TIMESTAMP
        COMMENT '记录创建时间',

    INDEX idx_files_report_id (report_id),

    CONSTRAINT fk_files_report_id
        FOREIGN KEY (report_id)
        REFERENCES analysis_reports(id)
        ON DELETE RESTRICT
        ON UPDATE RESTRICT

) ENGINE = InnoDB
  DEFAULT CHARSET = utf8mb4
  COLLATE = utf8mb4_0900_ai_ci
  COMMENT = '项目文件信息表';