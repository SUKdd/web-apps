# -*- coding: utf-8 -*-
"""修复 build_review_book.py 的 CHARTS_DIR 行（缺右括号）"""
import os, ast

desk = r'C:\Users\SKDD.I5-14600KF-SKDD\Desktop'
d = os.path.join(desk, [x for x in os.listdir(desk) if '20026' in x][0])
bp = os.path.join(d, '_review_build', 'build_review_book.py')
lines = open(bp, encoding='utf-8').read().split('\n')
for i, l in enumerate(lines):
    if l.startswith('CHARTS_DIR'):
        lines[i] = r"CHARTS_DIR = Path(r'C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\matches\charts')"
        print(f'修复 line {i+1}: {lines[i]}')
        break
src = '\n'.join(lines)
open(bp, 'w', encoding='utf-8').write(src)
ast.parse(src)
print('语法 OK')
