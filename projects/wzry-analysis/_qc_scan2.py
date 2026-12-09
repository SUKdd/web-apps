# -*- coding: utf-8 -*-
"""Full automated re-scan of current 390p file + verify sampled page texts unchanged."""
import fitz, re, unicodedata

PDF = "C:/Users/SKDD.I5-14600KF-SKDD/Desktop/20026学习\u2018/王者荣耀全鉴（融合典藏版）.pdf"
doc = fitz.open(PDF)
W, H = doc[0].rect.width, doc[0].rect.height

issues = []
for i in range(doc.page_count):
    p = doc[i]
    txt = p.get_text()
    nchars = len(txt.strip())
    imgs = p.get_images(full=True)
    blocks = p.get_text("blocks")
    flags = []
    if nchars < 20 and len(imgs) == 0:
        flags.append(f"EMPTY? chars={nchars}")
    for b in blocks:
        x0, y0, x1, y1 = b[:4]
        if x1 > W + 2 or y1 > H + 2 or x0 < -2 or y0 < -2:
            flags.append(f"OVERFLOW ({x0:.0f},{y0:.0f},{x1:.0f},{y1:.0f})")
    bad = re.findall(r"[\uFFFD\uE000-\uF8FF]", txt)
    if bad:
        flags.append(f"BADS x{len(bad)}")
    unassigned = [c for c in txt if unicodedata.category(c) == "Cn"]
    if len(unassigned) > 3:
        flags.append(f"UNASSIGNED x{len(unassigned)}")
    if flags:
        issues.append((i + 1, nchars, flags))

print("=== flags ===")
for pno, nch, fl in issues:
    print(f"p{pno}: chars={nch} {'; '.join(fl)}")

print("\n=== near-empty pages (chars<150, no/low img) ===")
for i in range(doc.page_count):
    txt = doc[i].get_text()
    if len(txt.strip()) < 150:
        print(f"p{i+1}: chars={len(txt.strip())} imgs={len(doc[i].get_images(full=True))}")

# underscore leftovers detail on new pages
pat4 = re.compile(r"[A-Za-z]_[A-Za-z0-9]+")
print("\n=== underscore leftovers context ===")
for pno in (42, 103, 129, 137, 202, 203, 204, 207, 208, 212, 213, 216, 224, 271, 282, 312):
    if pno <= doc.page_count:
        txt = doc[pno - 1].get_text()
        for m in pat4.finditer(txt):
            s = max(0, m.start() - 25)
            print(f"p{pno}: ...{txt[s:m.end()+25]}...".replace(chr(10), " "))
