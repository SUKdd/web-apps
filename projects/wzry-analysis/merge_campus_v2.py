# -*- coding: utf-8 -*-
"""正确版：合并论文一/四 md 进 content_campus.py"""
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
    s = s.replace('\\', '\\\\').replace('"', '\\"')
    return s

def items_to_block(items):
    body = []
    for it in items:
        if it[0] == 'h3':
            body.append(f' ("h3x", "{esc(it[1])}"),')
        elif it[0] == 'list':
            lst = ', '.join(f'"{esc(x)}"' for x in it[1])
            body.append(f' ("list", [{lst}]),')
        else:
            body.append(f' "{esc(it[1])}",')
    return '[\n' + '\n'.join(body) + '\n]'

JOBS = [
    ('kw1', '理工学报_论文一_概率统计.md',
     '("kw1", "论文一 · 基于 197 局对局数据的玩家胜率统计推断与死亡阈值优化（待合并）", [\n ("placeholder_kw1", None, None),\n]),',
     '("kw1", "论文一 · 基于 197 局对局数据的玩家胜率统计推断与死亡阈值优化", ['),
    ('kw4', '理工学报_论文四_信号分析.md',
     '("kw4", "论文四 · 对局胜负序列的时域与频域分析（待合并）", [\n ("placeholder_kw4", None, None),\n]),',
     '("kw4", "论文四 · 对局胜负序列的时域与频域分析", ['),
]

src = open(CP, encoding='utf-8').read()
for key, fn, old, newtitle in JOBS:
    items = parse_md(os.path.join(BASE, fn))
    block = newtitle + '\n' + items_to_block(items) + ',\n'
    if old in src:
        src = src.replace(old, block, 1)
        print(f'OK {key} 注入')
    else:
        print(f'MISS {key}')

open(CP, 'w', encoding='utf-8').write(src)
try:
    ast.parse(src)
    print('语法 OK, 大小', len(src))
except SyntaxError as e:
    ls = src.split('\n')
    print(f'语法错误 line {e.lineno}: {e.msg}')
    for j in range(max(0, e.lineno-3), min(len(ls), e.lineno+2)):
        print(f'{j+1}: {ls[j][:110]}')
