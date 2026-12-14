# -*- coding: utf-8 -*-
"""环境自检：bcrypt 加盐哈希 + openGauss 数据库连接。"""
import sys
import bcrypt

print("=== 1. bcrypt 哈希自检 ===")
pw = "Admin@123!".encode("utf-8")
hashes = []
for i in range(3):
    h = bcrypt.hashpw(pw, bcrypt.gensalt()).decode("utf-8")
    hashes.append(h)
    ok = bcrypt.checkpw(pw, h.encode("utf-8"))
    print(f"user{i+1}: {h}  len={len(h)} verify={ok}")
print("三个哈希互不相同:", len(set(hashes)) == 3)

print("\n=== 2. 数据库驱动与连接自检 ===")
try:
    import psycopg2
    print("psycopg2 版本:", psycopg2.__version__)
except Exception as e:
    print("psycopg2 导入失败:", repr(e))
    sys.exit(1)

try:
    conn = psycopg2.connect(
        host="113.47.14.174",
        port=5432,
        dbname="school_exam",
        user="db_dev",
        password="Admin@123!",
        connect_timeout=10,
    )
    cur = conn.cursor()
    cur.execute("SELECT version();")
    print("数据库版本:", cur.fetchone()[0][:130])
    cur.execute("SELECT current_user, current_database();")
    print("当前用户/库:", cur.fetchone())
    cur.close()
    conn.close()
    print("数据库连接: 成功")
except Exception as e:
    print("数据库连接失败:", type(e).__name__)
    print(str(e)[:600])
    sys.exit(2)
