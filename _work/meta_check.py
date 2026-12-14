# -*- coding: utf-8 -*-
"""只读查询：输出 sch_2505180124 下两张表的字段与约束，作为建表执行证据。"""
import psycopg2
from config import DB_CONFIG, SCHEMA

conn = psycopg2.connect(**DB_CONFIG)
cur = conn.cursor()
cur.execute("SET client_encoding TO 'UTF8';")

print("=== 字段列表 information_schema.columns ===")
cur.execute(
    """
    SELECT table_name, ordinal_position, column_name, data_type,
           character_maximum_length, is_nullable
    FROM information_schema.columns
    WHERE table_schema = %s
    ORDER BY table_name, ordinal_position;
    """,
    (SCHEMA,),
)
print("table | # | column | type | len | nullable")
for r in cur.fetchall():
    print(" | ".join("" if x is None else str(x) for x in r))

print("\n=== 约束 pg_constraint ===")
cur.execute(
    """
    SELECT c.relname AS tbl, k.conname, k.contype, pg_get_constraintdef(k.oid)
    FROM pg_constraint k JOIN pg_class c ON c.oid = k.conrelid
    WHERE k.connamespace = (SELECT oid FROM pg_namespace WHERE nspname = %s)
    ORDER BY c.relname, k.contype;
    """,
    (SCHEMA,),
)
for tbl, name, ctype, defn in cur.fetchall():
    print(f"{tbl} | {name} | {ctype} | {defn}")

cur.close()
conn.close()
