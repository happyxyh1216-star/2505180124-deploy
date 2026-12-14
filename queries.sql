-- =============================================================
-- 数据库操作 SQL（注册 / 登录验证 / 更新 / 关联查询 / 一致性验证）
-- 班级:25网络2班  学号:2505180124  姓名:谢宇涵
-- 执行环境: openGauss 6.0，数据库 school_exam，模式 sch_2505180124
-- =============================================================

SET search_path TO sch_2505180124;

-- 一、用户注册 INSERT（密码列必须是 bcrypt 加盐哈希，不能写明文）
-- 为使本脚本可重复执行，先清理同名演示账号 new_student（仅测试数据）：
DELETE FROM users WHERE username = 'new_student';

INSERT INTO users (username, password, role)
VALUES ('new_student',
        '$2b$12$FmFBPZlOmOrr4NemWp5vk.SzRdDWtcrJn2ng9BPC9W4TqhgYT68PG',
        'student');

-- 用户名重复时再次执行 INSERT，会触发主键唯一约束冲突：
--   ERROR: duplicate key value violates unique constraint "users_pkey"
-- 后端捕获该异常后向页面返回“用户名已存在”。

-- 二、登录验证 SELECT：按用户名取出 bcrypt 哈希与角色，密码交由应用 bcrypt 校验
SELECT username, password, role
FROM users
WHERE username = 'student01';

-- 三、修改密码 UPDATE（新密码同样以 bcrypt 加盐哈希存储）
UPDATE users
SET password = '$2b$12$FmFBPZlOmOrr4NemWp5vk.SzRdDWtcrJn2ng9BPC9W4TqhgYT68PG'
WHERE username = 'new_student';

-- 修改角色 UPDATE（CHECK 约束保证新角色合法）
UPDATE users
SET role = 'teacher'
WHERE username = 'new_student';
-- 演示后改回 student：
UPDATE users
SET role = 'student'
WHERE username = 'new_student';

-- 四、角色描述信息修改 UPDATE
UPDATE role_info
SET description = '教师用户，可以编辑学生的成绩'
WHERE role = 'teacher';

-- 五、按用户名查询角色（登录成功后确定用户业务角色）
SELECT username, role
FROM users
WHERE username = 'student01';

-- 六、用户—角色描述 JOIN 查询（users.role 与 role_info.role 逻辑关联）
SELECT u.username,
       u.role,
       r.description
FROM users u
JOIN role_info r ON u.role = r.role
ORDER BY u.username;

-- 七、数据一致性验证：找出“角色在 role_info 中没有对应描述”的用户（期望 0 行）
SELECT u.username, u.role
FROM users u
LEFT JOIN role_info r ON u.role = r.role
WHERE r.role IS NULL;
