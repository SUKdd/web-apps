# -*- coding: utf-8 -*-
"""修复 build_baike_book.py 所有 str/Path 类型问题"""
import os, ast
from pathlib import Path

desk = r'C:\Users\SKDD.I5-14600KF-SKDD\Desktop'
d = os.path.join(desk, [x for x in os.listdir(desk) if '20026' in x][0])
bp = os.path.join(d, '_review_build', 'build_baike_book.py')
src = open(bp, encoding='utf-8').read()

src = src.replace("base.HTML_PATH = os.path.join(HERE, 'book_baike.html')",
                  "base.HTML_PATH = Path(os.path.join(HERE, 'book_baike.html'))", 1)
src = src.replace("base.PDF_RAW = os.path.join(os.environ.get('TEMP', '/tmp'), 'book_baike_raw.pdf')",
                  "base.PDF_RAW = Path(os.path.join(os.environ.get('TEMP', '/tmp'), 'book_baike_raw.pdf'))", 1)
src = src.replace("base.FINAL_PDF = os.path.join(str(base.ROOT), '王者荣耀兵法百科全书.pdf')",
                  "base.FINAL_PDF = Path(str(base.ROOT)) / '王者荣耀兵法百科全书.pdf'", 1)
src = src.replace("base.PAGES_JSON = _P(os.path.join(HERE, 'pages_baike.json'))",
                  "base.PAGES_JSON = Path(os.path.join(HERE, 'pages_baike.json'))", 1)

open(bp, 'w', encoding='utf-8').write(src)
ast.parse(src)
print('类型修复 OK')
print([l for l in src.split('\n') if 'base.HTML_PATH' in l or 'base.PDF_RAW' in l or 'base.FINAL_PDF' in l or 'base.PAGES_JSON' in l])
