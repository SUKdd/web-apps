# -*- coding: utf-8 -*-
"""Scan all pages for raw unrendered LaTeX."""
import fitz, re

PDF = "C:/Users/SKDD.I5-14600KF-SKDD/Desktop/20026学习\u2018/王者荣耀全鉴（融合典藏版）.pdf"
doc = fitz.open(PDF)

pat = re.compile(r"\$[^$]*\\(frac|sum|int|chi|lambda|omega|text|mid|sqrt|tilde|qquad|cdot|mathrm|sup|left|begin)\b")
pat2 = re.compile(r"\\(frac|sum|omega|qquad|mathrm)\b")
pat3 = re.compile(r"\$\$")

hits = {}
for i in range(doc.page_count):
    txt = doc[i].get_text()
    n1 = len(pat.findall(txt))
    n2 = len(pat2.findall(txt))
    n3 = len(pat3.findall(txt))
    total = n2 + n3
    if total > 0:
        hits[i + 1] = (n1, n2, n3)

print("pages with raw LaTeX (page: cmd-like, $$count):")
for pno, (n1, n2, n3) in sorted(hits.items()):
    print(f"p{pno}: latex_cmds={n2} dollarsigns_double={n3}")

print("\ntotal pages affected:", len(hits))

# also literal underscore subscript leftovers like I_leak / x_{...} outside latex
pat4 = re.compile(r"[A-Za-z]_(\{?[A-Za-z0-9]+\}?)")
cnt = {}
for i in range(doc.page_count):
    txt = doc[i].get_text()
    ms = pat4.findall(txt)
    # filter out things inside already-counted latex: rough
    if ms:
        cnt[i + 1] = len(ms)
print("\npages with subscript-underscore leftovers:")
for pno, n in sorted(cnt.items()):
    print(f"p{pno}: {n}")
