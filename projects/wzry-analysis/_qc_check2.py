# -*- coding: utf-8 -*-
import fitz, os, time

PDF = "C:/Users/SKDD.I5-14600KF-SKDD/Desktop/20026学习\u2018/王者荣耀全鉴（融合典藏版）.pdf"
st = os.stat(PDF)
print("size:", st.st_size, "mtime:", time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(st.st_mtime)))
doc = fitz.open(PDF)
print("pages now:", doc.page_count)

# sanity: how many pages contain subscript-underscore leftovers, recheck
import re
pat4 = re.compile(r"[A-Za-z]_(\{?[A-Za-z0-9]+\}?)")
for i in range(doc.page_count):
    txt = doc[i].get_text()
    ms = pat4.findall(txt)
    if ms and i + 1 > 231:
        print("page beyond 231??", i + 1, ms[:3])
print("done")
