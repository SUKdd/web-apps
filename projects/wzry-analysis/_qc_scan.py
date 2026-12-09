# -*- coding: utf-8 -*-
"""Automated pre-scan of all pages: empty pages, overflow, garbled chars, images."""
import fitz, re, unicodedata

PDF = "C:/Users/SKDD.I5-14600KF-SKDD/Desktop/20026学习\u2018/王者荣耀全鉴（融合典藏版）.pdf"
doc = fitz.open(PDF)
W, H = doc[0].rect.width, doc[0].rect.height

issues = []
stats = []

for i in range(doc.page_count):
    p = doc[i]
    txt = p.get_text()
    nchars = len(txt.strip())
    imgs = p.get_images(full=True)
    drawings = p.get_drawings()
    blocks = p.get_text("blocks")

    flags = []
    # 1. empty / near-empty page (allow cover p1 and maybe section dividers)
    if nchars < 20 and len(imgs) == 0:
        flags.append(f"EMPTY? chars={nchars} imgs=0")
    # 2. text overflow beyond page rect
    for b in blocks:
        x0, y0, x1, y1 = b[:4]
        if x1 > W + 2 or y1 > H + 2 or x0 < -2 or y0 < -2:
            snippet = (b[4] or "").strip().replace("\n", " ")[:30]
            flags.append(f"OVERFLOW bbox=({x0:.0f},{y0:.0f},{x1:.0f},{y1:.0f}) '{snippet}'")
    # 3. garbled characters: replacement char, private use area, control chars
    bad = re.findall(r"[\uFFFD\uE000-\uF8FF\u0000-\u0008\u000E-\u001F]", txt)
    if bad:
        flags.append(f"BADS chars: {sorted(set(bad))[:5]} x{len(bad)}")
    # tofu check: many non-CJK unassigned
    unassigned = [c for c in txt if unicodedata.category(c) == "Cn"]
    if len(unassigned) > 3:
        flags.append(f"UNASSIGNED x{len(unassigned)}: {[hex(ord(c)) for c in unassigned[:5]]}")
    # 4. images with zero size or suspicious
    for im in imgs:
        xref = im[0]
        w, h = im[2], im[3]
        if w < 5 or h < 5:
            flags.append(f"IMG tiny xref={xref} {w}x{h}")

    stats.append((i + 1, nchars, len(imgs), len(drawings), flags))
    if flags:
        issues.append((i + 1, flags))

print("=== Pages with automated flags ===")
for pno, fl in issues:
    print(f"p{pno}: {'; '.join(fl)}")

print("\n=== Char-count distribution (low text pages) ===")
for pno, nch, ni, nd, fl in stats:
    if nch < 150:
        print(f"p{pno}: chars={nch} imgs={ni} draw={nd}")

# sample of high image pages (第三编 avatars)
print("\n=== Image counts per page (pages with >=2 imgs, first 40) ===")
cnt = 0
for pno, nch, ni, nd, fl in stats:
    if ni >= 2 and cnt < 40:
        print(f"p{pno}: chars={nch} imgs={ni} draw={nd}")
        cnt += 1
