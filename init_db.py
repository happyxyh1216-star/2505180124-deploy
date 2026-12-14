# -*- coding: utf-8 -*-
"""
执行 schema.sql 完成模式/表/初始数据创建，并从数据库读回哈希做 bcrypt 校验。
用法: python init_db.py
"""
import pathlib
import sys

import bcrypt
import psycopg2

from config import DB_CONFIG, INIT_PASSWORD, SCHEMA

SQL_PATH = pathlib.Path(__file__).with_name("schema.sql")


def main():
    sql = SQL_PATH.read_text(encoding="utf-8")
    conn = psycopg2.connect(**DB_CONFIG)
    conn.autocommit = False
    cur = conn.cursor()
    try:
        cur.execute("SET client_encoding TO 'UTF8';")
        # 整脚本一次执行（openGauss 下不使用 nextset 遍历多结果集）
        cur.execute(sql)
        conn.commit()
        print("schema.sql 全部语句执行并提交成功\n")

        print("search_path:", end=" ")
        cur.execute("SHOW search_path;")
        print(cur.fetchone()[0])

        print("\n=== bcrypt 读回校验（明文 Admin@123!）===")
        cur.execute(
            f"SELECT username, password, role FROM {SCHEMA}.users ORDER BY username;"
        )
        all_ok = True
        for username, pwd_hash, role in cur.fetchall():
            ok = bcrypt.checkpw(INIT_PASSWORD.encode("utf-8"), pwd_hash.encode("utf-8"))
            all_ok = all_ok and ok
            print(f"{username:<10} {role:<8} 哈希校验={ok}")
        print("全部预置账号密码校验通过:" , all_ok)

        cur.execute(
            f"SELECT role, description FROM {SCHEMA}.role_info ORDER BY role;"
        )
        print("\nrole_info 数据:")
        for role, desc in cur.fetchall():
            print(f"  {role:<8} {desc}")

        if not all_ok:
            sys.exit(3)
    except Exception as exc:
        conn.rollback()
        print("初始化失败，已回滚:", type(exc).__name__)
        print(str(exc)[:800])
        sys.exit(1)
    finally:
        cur.close()
        conn.close()


if __name__ == "__main__":
    main()
