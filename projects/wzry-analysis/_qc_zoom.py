# -*- coding: utf-8 -*-
"""Zoom crops for suspicious spots."""
import fitz, os

PDF = "C:/Users/SKDD.I5-14600KF-SKDD/Desktop/20026学习\u2018/王者荣耀全鉴（融合典藏版）.pdf"
OUT = "C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/matches/_qc_pages"

doc = fitz.open(PDF)

def crop(pno0, rect, name, dpi=220):
    p = doc[pno0]
    pix = p.get_pixmap(dpi=dpi, clip=fitz.Rect(*rect))
    path = os.path.join(OUT, name)
    pix.save(path)
    print("saved", path)

# p143 (index 142): chart 11 xlabel around y~370-395 in 80dpi image => pdf y ~ 370/72*72... 80dpi image 936px tall = 841.92pt. scale 841.92/936=0.8995 pt/px. xlabel y ~ 383px -> 344pt. clip wide band
crop(142, (150, 320, 460, 365), "zoom_p143_xlabel.png")

# p139 (index 138): bubble overlap left cluster, image spans y~ (51,439,544,763)? actually chart 4 image bbox (51,451,544,763)... wait p139 imgs: xref3856@(51,88,544,397), xref3858@(51,451,544,763). Bubble chart labels left cluster x~90-260px at 80dpi -> pt ~ 80-235
crop(138, (60, 480, 300, 700), "zoom_p139_bubbles.png")
