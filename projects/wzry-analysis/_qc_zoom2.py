# -*- coding: utf-8 -*-
import fitz, os

PDF = "C:/Users/SKDD.I5-14600KF-SKDD/Desktop/20026学习\u2018/王者荣耀全鉴（融合典藏版）.pdf"
OUT = "C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/matches/_qc_pages"
doc = fitz.open(PDF)

p = doc[142]  # 1-based p143
print("page 143 image bboxes:")
for inf in p.get_image_info(xrefs=True):
    print("  xref", inf.get("xref"), fitz.Rect(inf["bbox"]))

# render bottom strip of first image (its xlabel region) at high dpi
pix = p.get_pixmap(dpi=200, clip=fitz.Rect(51, 280, 544, 340))
pix.save(os.path.join(OUT, "zoom2_p143_fig11_xlabel.png"))
print("saved zoom2_p143_fig11_xlabel.png")

# full page at 150 dpi for recheck
pix = p.get_pixmap(dpi=150)
pix.save(os.path.join(OUT, "zoom2_p143_full.png"))
print("saved zoom2_p143_full.png")
