# -*- coding: utf-8 -*-
"""
报告定稿：WPS COM 打开 docx，更新目录域（页码）后保存。
（用户要求不导出 PDF，仅 Word 版。）
用法：python tools/finalize_report.py
"""
import os
import time

import win32com.client

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCX = os.path.join(BASE, "大学成绩管理系统课程设计报告.docx")

app = None
try:
    app = win32com.client.Dispatch("Kwps.Application")
except Exception:
    app = win32com.client.Dispatch("Word.Application")
app.Visible = False
doc = app.Documents.Open(DOCX)
for i in range(1, doc.TablesOfContents.Count + 1):
    doc.TablesOfContents(i).Update()
doc.Save()
doc.Close(False)
app.Quit()
time.sleep(1)
print("目录已更新并保存:", DOCX)
