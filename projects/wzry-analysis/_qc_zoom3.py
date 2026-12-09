# -*- coding: utf-8 -*-
import fitz, os

PDF = "C:/Users/SKDD.I5-14600KF-SKDD/Desktop/20026学习\u2018/王者荣耀全鉴（融合典藏版）.pdf"
OUT = "C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/matches/_qc_pages"
doc = fitz.open(PDF)

# p202 (index 201): table area
p = doc[201]
txt = p.get_text()
# find the leak line
for line in txt.splitlines():
    if "leak" in line or "CV" in line or "12" in line:
        print(repr(line))
pix = p.get_pixmap(dpi=200, clip=fitz.Rect(51, 100, 544, 300))
pix.save(os.path.join(OUT, "zoom3_p202_table.png"))
print("saved")
