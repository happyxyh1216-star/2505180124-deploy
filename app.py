# -*- coding: utf-8 -*-
"""
用户注册登录授权系统（Flask + openGauss）
功能：注册（bcrypt 加盐、重名处理）、登录校验、按角色弹窗显示 role_info 描述。
运行：python app.py  然后浏览器访问 http://127.0.0.1:5000
"""
from flask import Flask, render_template, request, redirect, url_for, session

import db

app = Flask(__name__)
app.secret_key = "liming-2505180124-secret-key"

ROLE_NAMES = {"admin": "管理员", "student": "学生", "teacher": "教师"}


@app.route("/")
def index():
    return redirect(url_for("login"))


# ---------------- 注册 ----------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return render_template("register.html")

    username = (request.form.get("username") or "").strip()
    password = request.form.get("password") or ""
    confirm = request.form.get("confirm") or ""
    role = request.form.get("role") or ""

    if not username or not password:
        return render_template(
            "register.html",
            username=username,
            role=role,
            modal={"type": "error", "title": "注册失败", "message": "用户名和密码不能为空"},
        )
    if password != confirm:
        return render_template(
            "register.html",
            username=username,
            role=role,
            modal={"type": "error", "title": "注册失败", "message": "两次输入的密码不一致"},
        )

    result = db.create_user(username, password, role)
    if result == "exists":
        return render_template(
            "register.html",
            username=username,
            role=role,
            modal={"type": "error", "title": "注册失败", "message": "用户名已存在"},
        )
    if result == "role_invalid":
        return render_template(
            "register.html",
            username=username,
            role=role,
            modal={"type": "error", "title": "注册失败", "message": "请选择合法的角色"},
        )

    # 注册成功：弹窗提示并引导去登录
    return render_template(
        "register.html",
        modal={
            "type": "success",
            "title": "注册成功",
            "message": f"账号 {username} 注册成功，请前往登录。",
        },
    )


# ---------------- 登录 ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")

    username = (request.form.get("username") or "").strip()
    password = request.form.get("password") or ""

    user = db.get_user(username)
    # 用户不存在或密码错误，统一提示“用户名或密码错误”
    if user is None or not db.verify_password(password, user["password"]):
        return render_template(
            "login.html",
            username=username,
            modal={
                "type": "error",
                "title": "登录失败",
                "message": "用户名或密码错误",
            },
        )

    role = user["role"]
    description = db.get_role_description(role) or ""
    session["username"] = username
    session["role"] = role

    # 登录成功：进入系统首页并自动弹窗显示该角色描述（来自 role_info）
    return render_template(
        "home.html",
        username=username,
        role=role,
        role_name=ROLE_NAMES.get(role, role),
        description=description,
        modal={"type": "success", "title": f"{ROLE_NAMES.get(role, role)}登录成功", "message": description},
    )


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    import os

    # 本地默认 5000；云平台（Render/云函数等）通过 PORT 指定端口，并需监听 0.0.0.0
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=False)
