-- =============================================================
-- 数据库应用技术期末大作业 · 数据库设计与实现脚本
-- 班级: 25网络2班   学号: 2505180124   姓名: 谢宇涵
-- 数据库: school_exam @ 113.47.14.174:5432 (openGauss 6.0)
-- 模式:   sch_2505180124
-- 说明:   users.role 与 role_info.role 逻辑关联，按题目要求不建物理外键。
-- =============================================================

-- ① 模式创建与设置 ------------------------------------------------
CREATE SCHEMA IF NOT EXISTS sch_2505180124;
SET search_path TO sch_2505180124;

-- 幂等重建（仅删除本人模式下的两张表，便于重复初始化）
DROP TABLE IF EXISTS sch_2505180124.users CASCADE;
DROP TABLE IF EXISTS sch_2505180124.role_info CASCADE;

-- ② 用户表 users --------------------------------------------------
CREATE TABLE sch_2505180124.users (
    username VARCHAR(64)  PRIMARY KEY,                                   -- 主键：用户名
    password VARCHAR(100) NOT NULL,                                      -- bcrypt 加盐哈希密码（固定 60 字符），禁止明文存储
    role     VARCHAR(32)  NOT NULL
               CHECK (role IN ('admin', 'student', 'teacher'))           -- CHECK 约束：业务角色只能是 admin/student/teacher
);

COMMENT ON TABLE  sch_2505180124.users            IS '用户表：存储登录账号、bcrypt 加盐密码哈希与业务角色';
COMMENT ON COLUMN sch_2505180124.users.username  IS '用户名，主键';
COMMENT ON COLUMN sch_2505180124.users.password  IS '密码字段：bcrypt 加盐哈希值（60 字符），非空，不存明文';
COMMENT ON COLUMN sch_2505180124.users.role      IS '业务角色，CHECK 限定为 admin/student/teacher';

-- ③ 业务角色表 role_info ------------------------------------------
CREATE TABLE sch_2505180124.role_info (
    role        VARCHAR(32)  PRIMARY KEY,                                -- 主键：角色名(admin/student/teacher)，与 users.role 逻辑关联
    description VARCHAR(255) NOT NULL                                    -- 角色描述信息
);

COMMENT ON TABLE  sch_2505180124.role_info             IS '业务角色描述表（不使用数据库系统角色替代业务角色）';
COMMENT ON COLUMN sch_2505180124.role_info.role        IS '角色名，主键';
COMMENT ON COLUMN sch_2505180124.role_info.description IS '该角色登录后弹窗展示的描述信息';

-- ④ 基础数据录入：3 个预置用户（明文均为 Admin@123!，因各自加盐不同，哈希互不相同）
INSERT INTO sch_2505180124.users (username, password, role) VALUES
('admin01',   '$2b$12$8EoPsY1hyscbqipSdZR8QulBTrdhZcsL2MUvPTTkwYbo3vSB4buJu', 'admin'),
('student01', '$2b$12$gbdzDyD1CsiUyqb3te.DOOkivMGdmP4npRnVRGGjyP/z4W7bgSIOe', 'student'),
('teacher01', '$2b$12$TZEQQT5bVhEQGVyAlzeNoOJzZBtldyBCyiXE9kZtri3aiofJuLzG6', 'teacher');

-- ⑤ 基础数据录入：3 条角色描述
INSERT INTO sch_2505180124.role_info (role, description) VALUES
('admin',   '系统用户，可以进行系统参数设置'),
('student', '学生用户，可以查看自己的信息'),
('teacher', '教师用户，可以编辑学生的成绩');

-- ⑥ 验证查询
SELECT username, role, length(password) AS pwd_len, left(password, 7) AS hash_prefix
FROM sch_2505180124.users ORDER BY username;

SELECT role, description FROM sch_2505180124.role_info ORDER BY role;
