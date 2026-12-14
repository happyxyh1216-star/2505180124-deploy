# -*- coding: utf-8 -*-
"""数据访问层：用户查询、注册（bcrypt 加盐）、角色描述查询。"""
import bcrypt
import psycopg2
from psycopg2 import errors

from config import DB_CONFIG, SCHEMA


def _connect():
    conn = psycopg2.connect(**DB_CONFIG)
    conn.autocommit = True
    with conn.cursor() as cur:
        cur.execute(f"SET search_path TO {SCHEMA};")
    return conn


def hash_password(plain_password: str) -> str:
    """bcrypt 加盐哈希（gensalt 每次生成不同盐，结果固定 60 字符）。"""
    return bcrypt.hashpw(plain_password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain_password: str, password_hash: str) -> bool:
    """校验明文密码与库中 bcrypt 哈希是否匹配。"""
    try:
        return bcrypt.checkpw(plain_password.encode("utf-8"), password_hash.encode("utf-8"))
    except (ValueError, TypeError):
        return False


def get_user(username: str):
    """按用户名查询用户，返回 dict 或 None。对应登录验证 SELECT。"""
    conn = _connect()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT username, password, role FROM users WHERE username = %s;",
                (username,),
            )
            row = cur.fetchone()
        if not row:
            return None
        return {"username": row[0], "password": row[1], "role": row[2]}
    finally:
        conn.close()


def create_user(username: str, plain_password: str, role: str):
    """
    注册新用户：密码 bcrypt 加盐后写入。
    返回: 'ok' 成功；'exists' 用户名重复；'role_invalid' 角色非法。
    """
    if role not in ("admin", "student", "teacher"):
        return "role_invalid"
    password_hash = hash_password(plain_password)
    conn = _connect()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO users (username, password, role) VALUES (%s, %s, %s);",
                (username, password_hash, role),
            )
        return "ok"
    except errors.UniqueViolation:
        # 主键冲突：用户名已存在
        return "exists"
    finally:
        conn.close()


def get_role_description(role: str):
    """按角色名查询 role_info 描述信息。"""
    conn = _connect()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT description FROM role_info WHERE role = %s;", (role,)
            )
            row = cur.fetchone()
        return row[0] if row else None
    finally:
        conn.close()
