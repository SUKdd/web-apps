# -*- coding: utf-8 -*-
"""把 Agent 的论文一/论文四 md 转换成章节，注入 content_campus.py 的占位"""
import os, re, sys, ast

BASE = r'C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\matches'
desk = r'C:\Users\SKDD.I5-14600KF-SKDD\Desktop'
d = os.path.join(desk, [x for x in os.listdir(desk) if '20026' in x][0])
CP = os.path.join(d, '_review_build', 'content_campus.py')

JOBS = [
    ('kw1', '理工学报_论文一_概率统计.md',
     '("kw1", "论文一 · 概率统计（待合并）", [\n ("placeholder_kw1", None, None),\n]),',
     '("kw1", "论文一 · 基于 197 局对局数据的玩家胜率统计推断与死亡阈值优化", ['),
    ('kw4', '理工学报_论文四_信号分析.md',
     '("kw4", "论文四 · 信号分析（待合并）", [\n ("placeholder_kw4", None, None),\n]),',
     '("kw4", "论文四 · 对局胜负序列的时域与频域分析", ['),
]

def parse_md(path):
    lines = open(path, encoding='utf-8').read().split('\n')
    items, cur_list = [], None
    for raw in lines:
        line = raw.rstrip()
        if not line.strip() or line.strip() == '---' or line.startswith('# '):
            continue
        if line.startswith('## '):
            items.append(('h3', line.lstrip('#').strip())); continue
        if line.startswith('### '):
            items.append(('h3', line.lstrip('#').strip())); continue
        if line.startswith('- ') or re.match(r'^\d+\. ', line):
            txt = re.sub(r'^(-|\d+\.)\s+', '', line)
            if cur_list is None: cur_list = []
            cur_list.append(txt); continue
        if cur_list is not None:
            items.append(('list', cur_list)); cur_list = None
        items.append(('p', line.strip()))
    if cur_list is not None:
        items.append(('list', cur_list))
    return items

def items_to_block(items):
    def esc(s):
        return s.replace('\\', '\\\\').replace('"', '\\"')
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

src = open(CP, encoding='utf-8').read()
ok = []
for key, fn, old, newtitle in JOBS:
    path = os.path.join(BASE, fn)
    if not os.path.exists(path):
        ok.append(f'SKIP {fn} 不存在'); continue
    items = parse_md(path)
    # 把 h3 标记转为 ("小节", [后续内容]) 结构过于复杂，简化：h3 → ("h3x", title) + 内容跟随
    block_literal = items_to_block(items)
    # 构造章节元组：("kwX", 标题, [items...])；先替换占位块
    i_old = src.find(old)
    if i_old < 0:
        ok.append(f'MISS {key} 占位未找到'); continue
    # 标题行（newtitle）替换占位首行
    new_block = newtitle + '\n' + block_literal + ',\n'
    # 旧的占位块长度：old 到它的 ']),' 结束
    i_old_end = src.find(']),', i_old) + 4
    src = src[:i_old] + new_block + src[i_old_end:]
    ok.append(f'OK {key} 注入 {len(block_literal)} 字节')

open(CP, 'w', encoding='utf-8').write(src)
try:
    ast.parse(src)
    ok.append('语法 OK')
except SyntaxError as e:
    ok.append(f'语法错误 line {e.lineno}: {e.msg}')
    ls = src.split('\n')
    for j in range(max(0,e.lineno-3), min(len(ls), e.lineno+2)):
        ok.append(f'{j+1}: {ls[j][:110]}')
print('\n'.join(ok))
