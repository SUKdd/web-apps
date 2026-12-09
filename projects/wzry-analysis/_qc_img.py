# -*- coding: utf-8 -*-
"""Check image placement: which xrefs are placed on which pages, and their rects."""
import fitz

PDF = "C:/Users/SKDD.I5-14600KF-SKDD/Desktop/20026学习\u2018/王者荣耀全鉴（融合典藏版）.pdf"
doc = fitz.open(PDF)

print("=== doc-level images (first 10) ===")
for im in doc.get_page_images(0, full=True) or []:
    print(im)

print("\n=== image placement per page (non-empty) ===")
total = 0
for i in range(doc.page_count):
    p = doc[i]
    infos = p.get_image_info(xrefs=True)
    if infos:
        desc = []
        for inf in infos:
            r = fitz.Rect(inf["bbox"])
            desc.append(f"xref{inf.get('xref','?')} {inf['width']}x{inf['height']}@({r.x0:.0f},{r.y0:.0f},{r.x1:.0f},{r.y1:.0f})")
        total += len(infos)
        if i < 200 or True:
            print(f"p{i+1}: {len(infos)} imgs | {'; '.join(desc[:4])}{'...' if len(desc)>4 else ''}")
print("total placed images:", total)

# full doc image list via xref table
print("\n=== xref image objects ===")
seen = set()
for xref in range(1, doc.xref_length()):
    try:
        if doc.xref_is_image(xref):
            info = doc.extract_image(xref)
            print(f"xref={xref} {info['width']}x{info['height']} ext={info['ext']} size={len(info['image'])}")
            seen.add(xref)
    except Exception:
        pass
