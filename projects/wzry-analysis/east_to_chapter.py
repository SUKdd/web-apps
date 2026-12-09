# -*- coding: utf-8 -*-
"""把《东皇教官流全史》md 转成章节，追加进兵法百科（外卷五）"""
import os, re, ast

BASE = os.path.dirname(os.path.abspath(__file__))
desk = r'C:\Users\SKDD.I5-14600KF-SKDD\Desktop'
d = os.path.join(desk, [x for x in os.listdir(desk) if '20026' in x][0])
CP = os.path.join(d, '_review_build', 'content_baike.py')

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
            if cur_list is None: cur_list = []
            cur_list.append(txt); continue
        if line.startswith('|'):
            if cur_list is None: cur_list = []
            cells = [c.strip() for c in line.strip('|').split('|')]
            if not all(re.match(r'^-+$', c) for c in cells if c):
                cur_list.append('｜'.join(cells))
            continue
        if cur_list is not None:
            items.append(('list', cur_list)); cur_list = None
        items.append(('p', line.strip()))
    if cur_list is not None:
        items.append(('list', cur_list))
    return items

def esc(s):
    s = s.replace('\\', '\\\\').replace('"', '\\"')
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

md_path = os.path.join(BASE, '东皇教官流全史.md')
items = parse_md(md_path)
chapter = ('bzW5', '外卷五 · 东皇教官流全史（一个流派的编年史）', '[\n' + items_body(items) + '\n]')

src = open(CP, encoding='utf-8').read()
if "'bzW5'" in src:
    print('bzW5 已存在，跳过')
else:
    i_bzA = src.find('("bzA"')
    assert i_bzA > 0
    # bzW5 是 (key, title, blocks) 三元组，blocks 已是字符串形式
    src = src[:i_bzA] + '("' + chapter[0] + '", "' + chapter[1] + '", ' + chapter[2] + '),\n\n' + src[i_bzA:]
    open(CP, 'w', encoding='utf-8').write(src)
    ast.parse(src)
    print(f'外卷五已注入（{len(items)} 小节），语法 OK')
