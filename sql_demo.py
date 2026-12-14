# -*- coding: utf-8 -*-
"""
按评分点真实执行 DML/DQL，并把过程与结果保存到 sql_execution_output.txt。
- 注册、重名主键冲突、登录 bcrypt 校验、改密/改角色/改描述 UPDATE、
  按用户名查角色、JOIN、一致性检查。
"""
import bcrypt
import psycopg2
from psycopg2 import errors

from config import DB_CONFIG, SCHEMA, INIT_PASSWORD

OUT_FILE = "sql_execution_output.txt"
_lines = []


def out(text=""):
    print(text)
    _lines.append(str(text))


def show(title, sql, params=None):
    out("\n" + "=" * 72)
    out(title)
    out("-" * 72)
    out("SQL> " + " ".join(sql.split()))
    cur.execute(sql, params)
    if cur.description is not None:
        cols = [d[0] for d in cur.description]
        rows = cur.fetchall()
        out(" | ".join(cols))
        for row in rows:
            out(" | ".join("" if v is None else str(v) for v in row))
        out(f"({len(rows)} 行)")
    else:
        out(f"执行成功，影响行数: {cur.rowcount}")


conn = psycopg2.connect(**DB_CONFIG)
conn.autocommit = True
cur = conn.cursor()
cur.execute("SET client_encoding TO 'UTF8';")
cur.execute(f"SET search_path TO {SCHEMA};")

# 1) 注册 INSERT ---------------------------------------------------
cur.execute("DELETE FROM users WHERE username = 'new_student';")
h = bcrypt.hashpw(INIT_PASSWORD.encode(), bcrypt.gensalt()).decode()
show(
    "① 用户注册 INSERT（new_student，密码 bcrypt 加盐）",
    "INSERT INTO users (username, password, role) VALUES (%s, %s, %s);",
    ("new_student", h, "student"),
)
out("生成的哈希: " + h)

# 2) 重复用户名 ----------------------------------------------------
out("\n" + "=" * 72)
out("② 重复注册（再次插入 new_student，触发主键唯一约束）")
try:
    cur.execute(
        "INSERT INTO users (username, password, role) VALUES (%s, %s, %s);",
        ("new_student", h, "student"),
    )
    out("未发生冲突（异常）")
except errors.UniqueViolation as exc:
    out("捕获 UniqueViolation -> 提示：用户名已存在")
    out("数据库原始信息: " + str(exc).splitlines()[0])

# 3) 登录验证 SELECT + bcrypt --------------------------------------
out("\n" + "=" * 72)
out("③ 登录验证 SELECT + bcrypt 密码校验（以 student01 为例）")
cur.execute(
    "SELECT username, password, role FROM users WHERE username = %s;",
    ("student01",),
)
username, pwd_hash, role = cur.fetchone()
out(f"查询到: username={username}, role={role}")
out("哈希: " + pwd_hash)
ok_right = bcrypt.checkpw(INIT_PASSWORD.encode(), pwd_hash.encode())
ok_wrong = bcrypt.checkpw("wrong-password".encode(), pwd_hash.encode())
out(f"使用正确密码 {INIT_PASSWORD!r} 校验: {ok_right}")
out(f"使用错误密码 'wrong-password' 校验: {ok_wrong}  -> 页面提示“用户名或密码错误”")

# 4) 修改密码 / 角色 UPDATE ----------------------------------------
new_pwd_hash = bcrypt.hashpw("NewPass@456".encode(), bcrypt.gensalt()).decode()
show(
    "④-a 修改密码 UPDATE（new_student，新密码 NewPass@456 的哈希）",
    "UPDATE users SET password = %s WHERE username = %s;",
    (new_pwd_hash, "new_student"),
)
out("新哈希: " + new_pwd_hash)

show(
    "④-b 修改角色 UPDATE（new_student: student -> teacher）",
    "UPDATE users SET role = %s WHERE username = %s;",
    ("teacher", "new_student"),
)
show(
    "④-c 改回角色 student",
    "UPDATE users SET role = %s WHERE username = %s;",
    ("student", "new_student"),
)

# 5) 角色描述 UPDATE -----------------------------------------------
show(
    "④-d 角色描述信息修改 UPDATE（teacher 描述，更新为题目规定文案）",
    "UPDATE role_info SET description = %s WHERE role = %s;",
    ("教师用户，可以编辑学生的成绩", "teacher"),
)

# 6) 按用户名查角色 ------------------------------------------------
show(
    "⑤ 按用户名查询角色（student01）",
    "SELECT username, role FROM users WHERE username = %s;",
    ("student01",),
)

# 7) JOIN ----------------------------------------------------------
show(
    "⑥ 用户—角色描述 JOIN 查询",
    """
    SELECT u.username, u.role, r.description
    FROM users u
    JOIN role_info r ON u.role = r.role
    ORDER BY u.username;
    """,
)

# 8) 一致性 --------------------------------------------------------
show(
    "⑦ 一致性验证：role 在 role_info 无描述的用户（期望 0 行）",
    """
    SELECT u.username, u.role
    FROM users u
    LEFT JOIN role_info r ON u.role = r.role
    WHERE r.role IS NULL;
    """,
)

cur.close()
conn.close()

with open(OUT_FILE, "w", encoding="utf-8") as f:
    f.write("\n".join(_lines))
out("\n结果已保存: " + OUT_FILE)
