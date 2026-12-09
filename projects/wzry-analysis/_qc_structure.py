# -*- coding: utf-8 -*-
import fitz, os, time, re

PDF = "C:/Users/SKDD.I5-14600KF-SKDD/Desktop/20026学习\u2018/王者荣耀全鉴（融合典藏版）.pdf"

s1 = os.stat(PDF)
time.sleep(3)
s2 = os.stat(PDF)
print("stable:", s1.st_mtime == s2.st_mtime, s1.st_size, s2.st_size)

doc = fitz.open(PDF)
print("pages:", doc.page_count)
toc = doc.get_toc()
print("toc entries:", len(toc))
for t in toc:
    print(f"L{t[0]} p{t[2]} {t[1]}")
