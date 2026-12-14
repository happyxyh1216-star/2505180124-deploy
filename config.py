# -*- coding: utf-8 -*-
"""数据库与全局配置（数据库为学校预建，无需自行建库）。"""

# 学号 / 模式 / 班级数据库角色
STUDENT_ID = "2505180124"
STUDENT_NAME = "谢宇涵"
CLASS_NAME = "25网络2班"
SCHEMA = "sch_2505180124"
DB_ROLE = "r_nw2502"  # 教师预建的数据库系统角色（本项目不使用它替代业务角色）

# openGauss 6.0 连接信息
DB_CONFIG = {
    "host": "113.47.14.174",
    "port": 5432,
    "dbname": "school_exam",
    "user": "db_dev",
    "password": "Admin@123!",
    "connect_timeout": 10,
}

# 预置账号统一初始密码（仅用于初始化校验/文档说明）
INIT_PASSWORD = "Admin@123!"
