# -*- coding: utf-8 -*-
"""打包提交材料：源码 zip（<2M）+ 设计报告 + AI 文档 + 运行截图"""
import os
import shutil
import zipfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DESKTOP = os.path.expanduser("~/Desktop")
SUBMIT = os.path.join(DESKTOP, "大学成绩管理系统")
ZIP_PATH = os.path.join(SUBMIT, "01_源代码_GradeManagement.zip")

EXCLUDE_DIRS = {"backend/target", "backend/data", "frontend/node_modules", "frontend/dist",
                "tools/node_modules", ".git"}
EXCLUDE_FILES = {".gitignore": False}  # 保留
EXCLUDE_EXT = {".docx", ".pdf", ".log", ".jpg", ".mv.db", ".trace.db"}
EXCLUDE_NAMES = {"大学成绩管理系统课程设计报告.docx", "大学成绩管理系统课程设计报告.pdf"}

if os.path.exists(SUBMIT):
    shutil.rmtree(SUBMIT)
os.makedirs(os.path.join(SUBMIT, "04_运行截图"), exist_ok=True)

# 1. 源码 zip
count = 0
with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for root, dirs, files in os.walk(BASE):
        dirs[:] = [d for d in dirs if d not in {"node_modules", "target", "data", "dist", ".git"}]
        for f in files:
            full = os.path.join(root, f)
            rel = os.path.relpath(full, BASE).replace("\\", "/")
            if rel.startswith("screenshots/") or rel.startswith("report_assets/") \
                    or rel in EXCLUDE_NAMES or rel.endswith(".log"):
                continue
            if f.endswith((".docx", ".pdf")):
                continue
            z.write(full, rel)
            count += 1
print("zip 文件数:", count, "大小: %.2f MB" % (os.path.getsize(ZIP_PATH) / 1024 / 1024))

# 2. 报告（仅 Word 版）
shutil.copy(os.path.join(BASE, "大学成绩管理系统课程设计报告.docx"),
            os.path.join(SUBMIT, "02_设计报告_大学成绩管理系统.docx"))

# 3. AI 文档
shutil.copy(os.path.join(BASE, "docs", "AI使用说明与对话记录.md"),
            os.path.join(SUBMIT, "03_AI使用说明与对话记录.md"))

# 4. 运行截图
shots = os.path.join(BASE, "screenshots")
for f in sorted(os.listdir(shots)):
    if f.endswith(".png"):
        shutil.copy(os.path.join(shots, f), os.path.join(SUBMIT, "04_运行截图", f))

print("提交材料目录:", SUBMIT)
for root, dirs, files in os.walk(SUBMIT):
    for f in files:
        print(" -", os.path.relpath(os.path.join(root, f), SUBMIT))
