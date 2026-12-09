# -*- coding: utf-8 -*-
import fitz, os, sys

PDF = "C:/Users/SKDD.I5-14600KF-SKDD/Desktop/20026学习\u2018/王者荣耀全鉴（融合典藏版）.pdf"
OUT = "C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/matches/_qc_pages"
os.makedirs(OUT, exist_ok=True)

doc = fitz.open(PDF)
print("pages:", doc.page_count)
print("page size:", doc[0].rect)

# render selected pages at dpi=80
if len(sys.argv) > 1:
    pages = [int(x) for x in sys.argv[1].split(",")]
else:
    pages = []

for pno in pages:
    p = doc[pno]
    pix = p.get_pixmap(dpi=80)
    path = os.path.join(OUT, f"p{pno+1:03d}.png")
    pix.save(path)
    print("saved", path, pix.width, "x", pix.height)
