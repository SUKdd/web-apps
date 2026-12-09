# -*- coding: utf-8 -*-
import fitz, re

PDF = "C:/Users/SKDD.I5-14600KF-SKDD/Desktop/20026学习\u2018/王者荣耀全鉴（融合典藏版）.pdf"
doc = fitz.open(PDF)

toc = doc.get_toc()
print("=== TOC entries:", len(toc))
for t in toc:
    lvl, title, page = t
    print(f"L{lvl} p{page} {title}")

print("\n=== 编-level landmarks (scan text of pages 1-30) ===")
for i in range(0, 60):
    txt = doc[i].get_text()
    for line in txt.splitlines():
        s = line.strip()
        if re.match(r"^(第[一二三四五六]编|附录|目录|前言|序)", s):
            print(f"p{i+1}: {s[:60]}")
