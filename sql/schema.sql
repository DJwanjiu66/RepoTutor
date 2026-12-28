-- =========================================
-- RepoTutor Database Schema
-- Version: 0.2.0
-- Database: MySQL 8.0
-- =========================================


-- 创建数据库
CREATE DATABASE IF NOT EXISTS repotutor
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_0900_ai_ci;


-- 选择数据库
USE repotutor;


-- =========================================
-- 用户信息表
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