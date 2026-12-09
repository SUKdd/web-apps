# -*- coding: utf-8 -*-
"""《志书六种》+《纵横家书》《五虎列传》编入兵法百科（外卷八、九）"""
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
            if cur_list is None:
                cur_list = []
            cur_list.append(txt); continue
        if line.startswith('> '):
            items.append(('p', '「' + line[2:].strip() + '」')); continue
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

def md_block(fn):
    body = []
    for it in md_file_to_items(os.path.join(BASE, fn)):
        if it[0] == 'h3':
            body.append(f' ("h3x", "{esc(it[1])}"),')
        elif it[0] == 'list':
            body.append(' ("list", [' + ', '.join('"' + esc(x) + '"' for x in it[1]) + ']),')
        else:
            body.append(' "' + esc(it[1]) + '",')
    return '[\n' + '\n'.join(body) + '\n]'

def chapter(key, title, sections, intro=None):
    lines = [f'("{key}", "{esc(title)}", [']
    if intro:
        lines.append(' ' + repr(intro) + ',')
    for st, sb in sections:
        lines.append(f' ("{esc(st)}", {sb}),')
    lines.append(']),')
    return '\n'.join(lines)

vols = [
    ('bzZS', '外卷八 · 志书四种（职官 · 河渠 · 食货 · 艺文）',
     '本卷仿正史「志」体：职官志考分路制度源流，河渠志考视野与资源水利，食货志考经济与赈济，艺文志考皮肤与传统文脉——四志合观，峡谷自有典章制度、山川河防、货殖流变与丹青文脉。职官、河渠二志由 ZCode Agent 撰，食货志由 DeepSeek 官方路由撰，艺文志由 ZCode Agent 撰——三源合著，GLM 终审。',
     [('之一 · 职官志（分路制度考）', '峡谷职官志.md'),
      ('之二 · 河渠志（视野与资源考）', '峡谷河渠志.md'),
      ('之三 · 食货志（经济篇）', '峡谷食货志.md'),
      ('之四 · 艺文志（皮肤与传统文脉考）', '峡谷艺文志.md')]),
    ('bzHB', '外卷九 · 纵横家书与五虎列传',
     '《纵横家书》仿马王堆帛书书信体，论合纵连横与队友之道（DeepSeek 官方路由撰）；《五虎列传》仿《史记》列传体，为影、孙权、东皇太一、朵莉亚、嫦娥立传，各附太史公曰（DeepSeek 官方路由撰）——文白相济，以史为镜。',
     [('之一 · 纵横家书（合纵连横与队友之道）', '峡谷纵横家书.md'),
      ('之二 · 五虎列传（史记体五传）', '五虎列传.md')]),
]

inject_parts = []
for key, title, intro, secs in vols:
    lines = [f'("{key}", "{esc(title)}", [']
    lines.append(' ' + repr(intro) + ',')
    for st, fn in secs:
        lines.append(f' ("{esc(st)}", {md_block(fn)}),')
    lines.append('])')
    inject_parts.append('\n'.join(lines))
inject_body = ',\n\n'.join(inject_parts)

src = open(CP, encoding='utf-8').read()
i_anchor = src.find('("bzDS2"')
assert i_anchor > 0, 'bzDS2 未找到'
depth = 0; i = i_anchor; end_pos = None
while i < len(src):
    c = src[i]
    if c in '([': depth += 1
    elif c in ')]':
        depth -= 1
        if depth == 0:
            end_pos = i + 1; break
    i += 1
assert end_pos
# 原文 end_pos 后是 ','，注入体末尾不带逗号
src = src[:end_pos] + ',\n\n' + inject_body + src[end_pos:]

open(CP, 'w', encoding='utf-8').write(src)
try:
    ast.parse(src)
    print(f"外卷八九已注入，语法 OK，大小 {len(src)}")
except SyntaxError as e:
    ls = src.split('\n')
    print(f"语法错误 line {e.lineno}: {e.msg}")
    for j in range(max(0, e.lineno-3), min(len(ls), e.lineno+2)):
        print(f"{j+1}: {ls[j][:110]}")
