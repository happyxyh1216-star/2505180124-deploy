# 部署说明（选做加分）

本系统为 Flask + openGauss 的无状态 Web 应用，可部署到任意支持 Python/WSGI 的云平台。
**数据库始终使用学校服务器 `113.47.14.174:5432/school_exam`，不在云端另建数据库。**
已从外部多个节点验证该数据库端口可经公网访问。

## 运行方式

- 本地直接运行：`python app.py`，默认监听 `0.0.0.0:5000`（可用环境变量 `PORT` 覆盖）。
- 生产 WSGI（Linux 云）：

```bash
gunicorn --bind 0.0.0.0:$PORT --workers 2 --timeout 60 app:app
```

`requirements.txt` 已包含 `gunicorn`（仅在非 Windows 平台安装），仓库同时提供 `Procfile` 与 `render.yaml`。

## 方案一：Render 免费部署（推荐，无需信用卡）

Render 仅支持从 GitHub/GitLab/Bitbucket 拉取代码，因此需先把本仓库镜像到一个 GitHub 仓库（AtomGit 不被 Render 直接连接）。

1. 将代码推送到 GitHub 公开仓库。
2. 登录 Render → **New +** → **Web Service** → 选择该仓库。
3. 配置：
   - Runtime：Python 3
   - Build Command：`pip install -r requirements.txt`
   - Start Command：`gunicorn --bind 0.0.0.0:$PORT --workers 2 --timeout 60 app:app`
   - Instance Type：**Free**
4. 点击 **Create Web Service**，等待构建与发布。
5. 部署成功后得到 `https://<服务名>.onrender.com`，访问 `/login` 即为登录页。

说明：免费实例约 15 分钟无访问会休眠，再次打开冷启动约 1 分钟，属正常现象。

## 方案二：腾讯云函数 SCF Web 函数（国内访问更快）

1. 开通云函数 SCF，新建 **Web 函数**，选择 Flask 模板或自定义运行时。
2. 服务需监听 `0.0.0.0:9000`（设置 `PORT=9000`，启动命令同上）。
3. 上传代码包（依赖需为 Linux 版本的 `psycopg2-binary`、`bcrypt`），或使用容器镜像部署。
4. 在函数详情中创建**函数 URL**（公网、免鉴权），用该 URL 访问。

## 部署后

1. 用浏览器验证：登录页可打开，`admin01 / student01 / teacher01`（密码 `Admin@123!`）能登录并弹出对应角色描述。
2. 将公网地址填入 Word 答题文档末尾的「公网地址：」。
3. Word 内容变化后原 `.sig` 失效，需重新通过课程 CA 签名，再更新 AtomGit 仓库并按要求发送邮件。
