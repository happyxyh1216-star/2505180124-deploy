# -*- coding: utf-8 -*-
"""枚举作业模板的段落与表格结构，用于精确定位填写位置。"""
from pathlib import Path
from docx import Document

SRC = Path(r"C:\Users\28625\Downloads\班级-学号-姓名-数据库应用技术期末大作业.docx")
OUT = Path(r"D:\opengauss_project\2505180124\_work\doc_structure.txt")

doc = Document(str(SRC))
lines = []
lines.append("=== BODY PARAGRAPHS (non-empty) ===")
for i, para in enumerate(doc.paragraphs):
    t = para.text.strip()
    if t:
        lines.append(f"[P{i}] style={para.style.name!r} :: {t[:110]}")

for ti, tb in enumerate(doc.tables):
    lines.append("")
    lines.append(f"=== TABLE {ti}: {len(tb.rows)} rows x {len(tb.columns)} cols ===")
    for ri, row in enumerate(tb.rows):
        parts = []
        for ci, cell in enumerate(row.cells):
            txt = " / ".join(p.text for p in cell.paragraphs).strip()
            parts.append(f"C{ci}={txt[:46]!r}")
        lines.append(f" R{ri}: " + " | ".join(parts))

OUT.write_text("\n".join(lines), encoding="utf-8")
print("paragraphs:", len(doc.paragraphs), "tables:", len(doc.tables))
print("written:", OUT)
