# -*- coding: utf-8 -*-
"""步骤2：把论文一/四 md 注入 content_campus.py（修正版：items_body 不带外层括号）"""
import os, re, ast

BASE = os.path.dirname(os.path.abspath(__file__))
desk = r'C:\Users\SKDD.I5-14600KF-SKDD\Desktop'
d = os.path.join(desk, [x for x in os.listdir(desk) if '20026' in x][0])
CP = os.path.join(d, '_review_build', 'content_campus.py')

def parse_md(path):
    lines = open(path, encoding='utf-8').read().split('\n')
    items, cur_list = [], None
    for raw in lines:
        line = raw.rstrip()
        if not line.strip() or line.strip() == '---' or line.startswith('# '):
            continue
        if line.startswith('### ') or line.startswith('## '):
            items.append(('h3', line.lstrip('#').strip())); continue
        if line.startswith('- ') or re.match(r'^\d+\. ', line):
            txt = re.sub(r'^(-|\d+\.)\s+', '', line)
            if cur_list is None:
                cur_list = []
            cur_list.append(txt); continue
        if cur_list is not None:
            items.append(('list', cur_list)); cur_list = None
        items.append(('p', line.strip()))
    if cur_list is not None:
        items.append(('list', cur_list))
    return items

def esc(s):
    s = s.replace('\\', '\\\\')
    s = s.replace('"', '\\"')
    return s

def items_body(items):
    body = []
    for it in items:
        if it[0] == 'h3':
            body.append(f' ("h3x", "{esc(it[1])}"),')
        elif it[0] == 'list':
            lst = ', '.join('"' + esc(x) + '"' for x in it[1])
            body.append(f' ("list", [{lst}]),')
        else:
            body.append(' "' + esc(it[1]) + '",')
    return '\n'.join(body)

src = open(CP, encoding='utf-8').read()
JOBS = [
    ('kw1', '理工学报_论文一_概率统计.md',
     '("kw1", "论文一 · 概率统计（占位）", [\n ("placeholder_kw1", None, None),\n]),',
     '("kw1", "论文一 · 基于 197 局对局数据的玩家胜率统计推断与死亡阈值优化", ['),
    ('kw4', '理工学报_论文四_信号分析.md',
     '("kw4", "论文四 · 信号分析（占位）", [\n ("placeholder_kw4", None, None),\n]),',
     '("kw4", "论文四 · 对局胜负序列的时域与频域分析", ['),
]
for key, fn, old, newtitle in JOBS:
    items = parse_md(os.path.join(BASE, fn))
    block = newtitle + '\n' + items_body(items) + '\n]),\n'
    assert old in src, key + ' 占位丢失'
    src = src.replace(old, block, 1)
    print('OK', key)
open(CP, 'w', encoding='utf-8').write(src)
ast.parse(src)
print('注入完成，语法 OK，大小', len(src))
