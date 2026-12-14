# -*- coding: utf-8 -*-
"""
在原始模板副本上增量填写期末答题文档：
- 封面班级/学号/姓名
- 表1：5 个数据库评分行的 SQL(C4) 与执行结果(C5)
- 表2：6 个页面评分行的截图(C4)
保留原表格结构与样式，仅向空白单元格写入。
"""
import re
import shutil
import sys
from pathlib import Path

import bcrypt
import psycopg2
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt
from docx.oxml.ns import qn

BASE = Path(r"D:\opengauss_project\2505180124")
WORK = BASE / "_work"
SHOTS = BASE / "screenshots"
sys.path.insert(0, str(BASE))
from config import DB_CONFIG, SCHEMA, INIT_PASSWORD  # noqa: E402

SRC = Path(r"C:\Users\28625\Downloads\班级-学号-姓名-数据库应用技术期末大作业.docx")
TARGET = BASE / "25网络2班-2505180124-谢宇涵-数据库应用技术期末大作业.docx"

# ---------- 1. 复制模板 ----------
shutil.copyfile(SRC, TARGET)
doc = Document(str(TARGET))

# ---------- 2. 读取 SQL 分块 ----------
raw = (WORK / "db_sql.txt").read_text(encoding="utf-8")
sql_blocks = {}
for m in re.finditer(r"@@(\d)\r?\n(.*?)(?=\r?\n@@\d|\Z)", raw, re.S):
    sql_blocks[int(m.group(1))] = m.group(2).strip("\r\n")

# ---------- 3. 实时查询生成执行结果 ----------
conn = psycopg2.connect(**DB_CONFIG)
cur = conn.cursor()
cur.execute("SET client_encoding TO 'UTF8';")
cur.execute(f"SET search_path TO {SCHEMA};")

cur.execute("SELECT current_user, current_database();")
u, dbn = cur.fetchone()
cur.execute("SHOW search_path;")
sp = cur.fetchone()[0]
out1 = (
    f"当前连接用户：{u}    当前数据库：{dbn}\n"
    f"SHOW search_path;\n search_path\n-------------\n {sp}\n(1 row)"
)

cur.execute(
    """
    SELECT table_name, column_name, data_type,
           COALESCE(character_maximum_length::text,'-'), is_nullable
    FROM information_schema.columns
    WHERE table_schema=%s
    ORDER BY table_name, ordinal_position;
    """,
    (SCHEMA,),
)
lines = ["table | column | type | length | nullable"]
for r in cur.fetchall():
    lines.append(" | ".join(r))
lines.append("")
cur.execute(
    """
    SELECT c.relname, k.conname, pg_get_constraintdef(k.oid)
    FROM pg_constraint k JOIN pg_class c ON c.oid=k.conrelid
    WHERE k.connamespace=(SELECT oid FROM pg_namespace WHERE nspname=%s)
    ORDER BY c.relname, k.contype;
    """,
    (SCHEMA,),
)
lines.append("约束：")
for tbl, name, defn in cur.fetchall():
    lines.append(f"  {tbl}.{name}: {defn}")
out2 = "\n".join(lines)

cur.execute(
    f"SELECT username, role, length(password) FROM {SCHEMA}.users "
    f"WHERE username IN ('admin01','student01','teacher01') ORDER BY username;"
)
lines = ["username | role | pwd_len"]
for r in cur.fetchall():
    lines.append(" | ".join(str(x) for x in r))
lines.append("")
cur.execute(f"SELECT role, description FROM {SCHEMA}.role_info ORDER BY role;")
lines.append("role | description")
for r in cur.fetchall():
    lines.append(f"{r[0]} | {r[1]}")
lines.append("")
lines.append("bcrypt 读回校验（明文 Admin@123!）：")
cur.execute(
    f"SELECT username,password FROM {SCHEMA}.users "
    f"WHERE username IN ('admin01','student01','teacher01') ORDER BY username;"
)
for name, h in cur.fetchall():
    ok = bcrypt.checkpw(INIT_PASSWORD.encode(), h.encode())
    lines.append(f"  {name}: {ok}")
out3 = "\n".join(lines)
cur.close()
conn.close()

demo = (BASE / "sql_execution_output.txt").read_text(encoding="utf-8")
i5 = demo.index("⑤")
out4 = demo[:i5].strip()
out5 = demo[i5:].split("结果已保存")[0].strip()

out_blocks = {1: out1, 2: out2, 3: out3, 4: out4, 5: out5}

# ---------- 4. 写单元格工具 ----------
def set_cell_text(cell, text, size=8):
    # 删除除第一段外的段落
    for p in list(cell.paragraphs[1:]):
        p._element.getparent().remove(p._element)
    p0 = cell.paragraphs[0]
    for r in list(p0.runs):
        r._element.getparent().remove(r._element)
    first = True
    for line in text.split("\n"):
        p = p0 if first else cell.add_paragraph()
        first = False
        pf = p.paragraph_format
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.line_spacing = 1.0
        run = p.add_run(line)
        run.font.size = Pt(size)
        run.font.name = "Consolas"
        rpr = run._element.get_or_add_rPr()
        rfonts = rpr.find(qn("w:rFonts"))
        if rfonts is None:
            from docx.oxml import OxmlElement
            rfonts = OxmlElement("w:rFonts")
            rpr.append(rfonts)
        rfonts.set(qn("w:eastAsia"), "宋体")

def set_cell_images(cell, image_names, width_cm=4.2):
    for p in list(cell.paragraphs[1:]):
        p._element.getparent().remove(p._element)
    p0 = cell.paragraphs[0]
    for r in list(p0.runs):
        r._element.getparent().remove(r._element)
    first = True
    for name in image_names:
        p = p0 if first else cell.add_paragraph()
        first = False
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf = p.paragraph_format
        pf.space_before = Pt(2)
        pf.space_after = Pt(2)
        run = p.add_run()
        run.add_picture(str(SHOTS / name), width=Cm(width_cm))

# ---------- 5. 封面 P4 ----------
cover = doc.paragraphs[4]
if cover.runs:
    cover.runs[0].text = "班级：25网络2班      学号：2505180124      姓名：谢宇涵"
    for r in cover.runs[1:]:
        r._element.getparent().remove(r._element)
else:
    cover.add_run("班级：25网络2班      学号：2505180124      姓名：谢宇涵")

# ---------- 6. 数据库评分表 tables[1] ----------
db_table = doc.tables[1]
for i in range(1, 6):
    row = db_table.rows[i]
    set_cell_text(row.cells[4], sql_blocks[i])
    set_cell_text(row.cells[5], out_blocks[i])

# ---------- 7. 页面评分表 tables[2] ----------
page_images = {
    1: ["01_register.png", "07_register_success.png", "08_register_duplicate.png"],
    2: ["02_login.png"],
    3: ["03_login_error.png"],
    4: ["04_admin.png", "09_admin_home.png"],
    5: ["05_student.png", "10_student_home.png"],
    6: ["06_teacher.png", "11_teacher_home.png"],
}
page_table = doc.tables[2]
for i in range(1, 7):
    set_cell_images(page_table.rows[i].cells[4], page_images[i])

doc.save(str(TARGET))
print("已生成:", TARGET.name)
print("SQL块:", {k: len(v) for k, v in sql_blocks.items()})
print("结果块长度:", {k: len(v) for k, v in out_blocks.items()})
print("图片:", {k: len(v) for k, v in page_images.items()})
