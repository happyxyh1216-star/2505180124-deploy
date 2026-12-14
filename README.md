# 2505180124 谢宇涵 · 用户注册登录授权系统

数据库应用技术期末大作业：基于 **openGauss 6.0 + Python Flask + psycopg2 + bcrypt** 实现的用户注册、登录校验与基于角色的授权信息展示系统。

- 班级：25网络2班
- 学号：2505180124
- 姓名：谢宇涵
- 数据库模式：`sch_2505180124`
- 班级数据库角色：`r_nw2502`（教师预建，仅用于库内权限，不替代业务角色）

## 技术栈

- Python 3.13、Flask 3.x
- openGauss 6.0（PostgreSQL 兼容）、psycopg2
- bcrypt 加盐哈希存储口令
- 服务端渲染 HTML 模板 + 居中模态弹窗

## 目录结构

```
2505180124/
├── app.py                     # Flask 路由：注册/登录/首页/退出
├── db.py                      # 数据库访问层（参数化 SQL、bcrypt 校验）
├── config.py                  # 学号、模式、数据库连接配置
├── schema.sql                 # 建模式、角色表 role_info、用户表 users、约束与注释
├── init_db.py                 # 初始化角色描述与三个预置账号（bcrypt 加盐）
├── sql_demo.py                # 评分点 SQL 实操演示（增删改查/JOIN/一致性校验）
├── queries.sql                # 常用 SQL 语句汇总
├── sql_execution_output.txt   # SQL 脚本真实执行结果
├── templates/                 # login / register / home / base 页面
├── screenshots/               # 11 张功能与评分截图
├── 25网络2班-2505180124-谢宇涵-数据库应用技术期末大作业.docx
└── 25网络2班-2505180124-谢宇涵-数据库应用技术期末大作业.sig
```

## 运行方法

```bash
pip install -r requirements.txt
python app.py
```

启动后浏览器访问 <http://127.0.0.1:5000>。

数据库连接信息在 `config.py` 中配置（使用学校统一分配的 `school_exam` 库）。
数据库对象已通过 `schema.sql` 与 `init_db.py` 创建并写入初始数据。

## 预置账号

| 用户名    | 业务角色 | 初始密码     | 登录后角色描述                         |
| --------- | -------- | ------------ | -------------------------------------- |
| admin01   | admin    | Admin@123!   | 系统用户，可以进行系统参数设置         |
| student01 | student  | Admin@123!   | 学生用户，可以查看自己的信息           |
| teacher01 | teacher  | Admin@123!   | 教师用户，可以编辑学生的成绩           |

注册时若用户名已存在，页面提示「用户名已存在」；登录用户名或密码错误时提示「用户名或密码错误」。

## 数字签名

Word 答题文档已通过课程 CA 数字签名服务签名，签名文件为同名 `.sig`，可在
`http://113.47.14.174/ca/` 上传文档与签名文件验证完整性与签名者身份。
