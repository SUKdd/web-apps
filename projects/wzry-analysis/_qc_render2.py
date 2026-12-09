# -*- coding: utf-8 -*-
import fitz, os

PDF = "C:/Users/SKDD.I5-14600KF-SKDD/Desktop/20026学习\u2018/王者荣耀全鉴（融合典藏版）.pdf"
OUT = "C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/matches/_qc_pages"
doc = fitz.open(PDF)
print("pages:", doc.page_count)

pages = [1, 4, 5, 6, 9, 16, 25, 36, 45, 55, 78, 106,
         114, 117, 139, 143, 156, 178, 194, 202, 208, 212, 217, 226, 229,
         233, 250, 283, 300, 312, 320, 327, 350]
for pno1 in pages:
    p = doc[pno1 - 1]
    pix = p.get_pixmap(dpi=80)
    pix.save(os.path.join(OUT, f"p{pno1:03d}.png"))
print("rendered", len(pages), "pages from CURRENT file")
