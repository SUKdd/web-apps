# -*- coding: utf-8 -*-
"""Count markdown backtick leftovers across all pages."""
import fitz, re

PDF = "C:/Users/SKDD.I5-14600KF-SKDD/Desktop/20026学习\u2018/王者荣耀全鉴（融合典藏版）.pdf"
doc = fitz.open(PDF)
total_pages = 0
for i in range(doc.page_count):
    txt = doc[i].get_text()
    n = txt.count("`")
    if n:
        total_pages += 1
        first = txt.split("`")[0][-20:].replace("\n", " ")
        last = txt.split("`")[-1][:20].replace("\n", " ")
        print(f"p{i+1}: backticks x{n}  e.g. ...{first}`...`{last}...")
print("pages with backticks:", total_pages)

# also asterisk bold leftovers ** **
for i in range(doc.page_count):
    txt = doc[i].get_text()
    n = txt.count("**")
    if n > 2:
        print(f"p{i+1}: ** x{n}")
