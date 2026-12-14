# -*- coding: utf-8 -*-
"""
调用学校文档签名服务：
1) POST /ca/quick-sign 生成个人证书并签名，保存 .sig
2) POST /ca/quick-verify 用原文档 + .sig 验证
"""
import re
import sys
from pathlib import Path

import requests

BASE = Path(r"D:\opengauss_project\2505180124")
DOCX = BASE / "25网络2班-2505180124-谢宇涵-数据库应用技术期末大作业.docx"
SIG = BASE / (DOCX.name + ".sig")
BASE_URL = "http://113.47.14.174"

NAME = "谢宇涵"
EMAIL = "2862586104@qq.com"
DEPT = "25网络2班"

session = requests.Session()
session.timeout = 120

print("=== 1. 请求签名 ===")
with DOCX.open("rb") as fp:
    files = {
        "document": (
            DOCX.name,
            fp,
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )
    }
    data = {"name": NAME, "email": EMAIL, "dept": DEPT}
    resp = session.post(BASE_URL + "/ca/quick-sign", data=data, files=files, timeout=180)

print("HTTP", resp.status_code)
print("Content-Type:", resp.headers.get("Content-Type"))
cd = resp.headers.get("Content-Disposition")
print("Content-Disposition:", cd)
print("响应字节数:", len(resp.content))

ctype = (resp.headers.get("Content-Type") or "").lower()
is_file = ("attachment" in (cd or "").lower()) or (
    "html" not in ctype and len(resp.content) > 0 and not resp.content.lstrip().startswith(b"<")
)

if not is_file:
    html = resp.content.decode("utf-8", errors="replace")
    (BASE / "_work" / "sign_response.html").write_text(html, encoding="utf-8")
    text = re.sub(r"(?s)<script.*?</script>", "", html)
    text = re.sub(r"(?s)<style.*?</style>", "", text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    print("服务端返回的是页面而非签名文件，页面文本：")
    print(text[:1200])
    sys.exit(2)

SIG.write_bytes(resp.content)
print("签名文件已保存:", SIG.name, SIG.stat().st_size, "字节")
print("文件头:", resp.content[:16])

print("\n=== 2. 验证签名 ===")
with DOCX.open("rb") as df, SIG.open("rb") as sf:
    vfiles = {
        "document": (DOCX.name, df, "application/octet-stream"),
        "sigfile": (SIG.name, sf, "application/octet-stream"),
    }
    vdata = {"verifier_name": NAME, "verifier_email": EMAIL, "verifier_dept": DEPT}
    vr = session.post(BASE_URL + "/ca/quick-verify", data=vdata, files=vfiles, timeout=120)

vhtml = vr.content.decode("utf-8", errors="replace")
(BASE / "_work" / "verify_response.html").write_text(vhtml, encoding="utf-8")
vtext = re.sub(r"(?s)<script.*?</script>", "", vhtml)
vtext = re.sub(r"(?s)<style.*?</style>", "", vtext)
vtext = re.sub(r"<[^>]+>", " ", vtext)
vtext = re.sub(r"\s+", " ", vtext).strip()
# 只打印包含关键词的片段
for kw in ["验证", "有效", "无效", "成功", "失败", "签名者", "证书", "错误"]:
    for m in re.finditer(kw, vtext):
        s = max(0, m.start() - 40)
        e = min(len(vtext), m.end() + 80)
        print("…", vtext[s:e], "…")
        break
print("\n验证页文本前800字：")
print(vtext[:800])
