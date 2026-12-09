# -*- coding: utf-8 -*-
"""把 DeepSeek 两篇文章 + 审稿意见编入兵法百科（外卷六 · AI 协同特辑）"""
import os, re, ast

BASE = os.path.dirname(os.path.abspath(__file__))
desk = r'C:\Users\SKDD.I5-14600KF-SKDD\Desktop'
d = os.path.join(desk, [x for x in os.listdir(desk) if '20026' in x][0])
CP = os.path.join(d, '_review_build', 'content_baike.py')

def md_file_to_items(path):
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
        if line.startswith('> '):
            items.append(('p', '「' + line[2:].strip() + '」')); continue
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

src = open(CP, encoding='utf-8').read()

# 卷六：三节（辩证法全文 / 西哲补遗全文 / 交叉审稿意见）
sections = [
    ('bzDS1', '外卷六 · AI 协同特辑：双模型撰卷与交叉审稿（GLM×DeepSeek）', [
        ("协同架构说明", [
            "本卷是一个实验：**两个不同厂商的大模型协同著史**。GLM-5.3-Flash（主执笔，负责本书其余各卷与全部数据分析）与 DeepSeek-Agents-A1（特邀撰卷人，通过 DeepSeek Harness headless 接口调用，免费档 Agents-A1 模型）各撰一卷，再交叉审稿。",
            "分工：DeepSeek 执笔《峡谷辩证法》与《峡谷西方哲学补遗》（本卷前两节）；GLM 负责数据供给与交叉审稿（本卷第三节）。审稿结论：DeepSeek 的数据引用 **100% 准确**（6 项核查全过），哲学形式的建构（康德二律背反的峡谷仿写）尤见功力；附三处修订意见见第三节。",
        ]),
        ("第一节 · DeepSeek 撰《峡谷辩证法》", '[\n' + items_body(md_file_to_items(os.path.join(BASE, '峡谷辩证法.md'))) + '\n]'),
        ("第二节 · DeepSeek 撰《峡谷西方哲学补遗》", '[\n' + items_body(md_file_to_items(os.path.join(BASE, '峡谷西方哲学补遗.md'))) + '\n]'),
        ("第三节 · GLM 交叉审稿意见书", '[\n' + items_body(md_file_to_items(os.path.join(BASE, '审稿意见_峡谷辩证法.md'))) + '\n]'),
    ]),
]

inject = ''
for key, title, blocks_lit in sections:
    inject += '("' + key + '", "' + esc(title) + '", ' + blocks_lit + '),

'

i_bzA = src.find('("bzA"')
assert i_bzA > 0, "bzA 锚点未找到"
# bzW5（外卷五）之后、bzA 之前插入
i_bzW5 = src.find('("bzW5"')
i_bzW5_end = src.find(']),', src.find('"外卷五"'))
# 找 bzW5 块真正的结尾：从 i_bzW5 起括号深度扫描
depth = 0; i = i_bzW5; end_pos = None
while i < len(src):
    c = src[i]
    if c in '([': depth += 1
    elif c in ')]':
        depth -= 1
        if depth == 0: end_pos = i + 1; break
    i += 1
assert end_pos, "bzW5 结束未定位"
src = src[:end_pos] + ',\n\n' + inject.rstrip().rstrip(',') + src[end_pos:]

open(CP, 'w', encoding='utf-8').write(src)
try:
    ast.parse(src)
    print(f"外卷六已注入（DeepSeek双篇+审稿），语法 OK，大小 {len(src)}")
except SyntaxError as e:
    ls = src.split('\n')
    print(f"语法错误 line {e.lineno}: {e.msg}")
    for j in range(max(0,e.lineno-3), min(len(ls), e.lineno+2)):
        print(f"{j+1}: {ls[j][:110]}")
