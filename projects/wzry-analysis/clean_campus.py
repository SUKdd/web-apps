# -*- coding: utf-8 -*-
"""步骤1：清理 content_campus.py 中损坏的 kw1/kw4 块"""
import os, ast

desk = r'C:\Users\SKDD.I5-14600KF-SKDD\Desktop'
d = os.path.join(desk, [x for x in os.listdir(desk) if '20026' in x][0])
CP = os.path.join(d, '_review_build', 'content_campus.py')
src = open(CP, encoding='utf-8').read()

i_kw1 = src.find('("kw1"')
i_kw6 = src.find('("kw6"')
assert 0 < i_kw1 < i_kw6, "定位失败"
clean = (
 '("kw1", "论文一 · 概率统计（占位）", [\n ("placeholder_kw1", None, None),\n]),\n\n'
 '("kw4", "论文四 · 信号分析（占位）", [\n ("placeholder_kw4", None, None),\n]),\n\n'
)
src = src[:i_kw1] + clean + src[i_kw6:]
open(CP, 'w', encoding='utf-8').write(src)
ast.parse(src)
print('清理完成，语法 OK')
