# -*- coding: utf-8 -*-
"""把英雄全书（build_wzry_book.py 内嵌 CHAPTERS）转换为统一章节格式 → chapters_hero.py"""
import os, re, ast

BASE = os.path.dirname(os.path.abspath(__file__))
desk = r'C:\Users\SKDD.I5-14600KF-SKDD\Desktop'
d = os.path.join(desk, [x for x in os.listdir(desk) if '20026' in x][0])
WP = os.path.join(d, '_wzry_build', 'build_wzry_book.py')
OUT = os.path.join(BASE, 'chapters_hero.py')

wsrc = open(WP, encoding='utf-8').read()
# 提取 CHAPTERS = [...] 文本段（到 "]\n" 且后续是别的定义）
i = wsrc.find('CHAPTERS = [')
assert i > 0
depth = 0; j = i + len('CHAPTERS = ') - 1
while j < len(wsrc):
    c = wsrc[j]
    if c in '([': depth += 1
    elif c in ')]':
        depth -= 1
        if depth == 0:
            end = j + 1; break
    j += 1
seg = wsrc[i + len('CHAPTERS ='):end]
CH = eval(seg, {'dict': dict, 're': re})   # 内容自著，受限执行

print(f'英雄全书章节: {len(CH)} 章')
def esc(s):
    s = s.replace('\\', '\\\\')
    s = s.replace('"', '\\"')
    return s

lines = ['WZRY_META = dict(',
         "    title='王者荣耀英雄复习全书',",
         "    intro='本编为英雄技能专精：每名英雄含技能速查、弱点剖析、打法对策与出装建议，配官方头像图版。',",
         ')', '', 'WZRY_CHAPTERS = [']
img_count = 0
for ch in CH:
    label = ch['label']; name = ch['name']
    key = 'hz' + re.sub(r'\W+', '', str(label)) + re.sub(r'\W+', '', name)[:6]
    title = f"英雄编 · 第{label}编章 {name}"
    body = []
    if ch.get('intro'):
        body.append(' (' + repr(('h3', '本章导读')) + ',')
        body.append('  ' + repr(ch['intro']) + '),')
    for h in ch.get('heroes', []):
        hk = h['key']
        hname = h['name']; role = h.get('role', ''); lane = h.get('lane', '')
        body.append(f' ("h3x", "{hname}（{role} · {lane}）"),')
        # 头像图
        face = os.path.join(d, '_wzry_build', 'images', 'final', f'{hk}_face.jpg')
        if os.path.exists(face):
            body.append(f' ("img2", "{hname} · 官方头像", "{hk}_face.jpg"),')
            globals()['img_count'] = img_count = img_count + 1
        if h.get('tags'):
            body.append(' ' + repr(f'**标签**：{h["tags"]}') + ',')
        if h.get('skills'):
            body.append(' ("h3x", "技能速查"),')
            body.append(' ("list", [' + ', '.join('"' + esc(f'{sn}：{sd}') + '"' for sn, sd in h['skills']) + ']),')
        if h.get('weak'):
            body.append(' ("h3x", "弱点剖析"),')
            body.append(' ' + repr(h['weak']) + ',')
        if h.get('counter'):
            body.append(' ("h3x", "打法对策"),')
            body.append(' ' + repr(h['counter']) + ',')
        if h.get('gear'):
            body.append(' ("h3x", "出装对策"),')
            body.append(' ' + repr(h['gear']) + ',')
    lines.append(f' ("{key}", "{title}", [')
    lines.extend(' ' + b for b in body)
    lines.append(' ]),')
lines.append(']')
open(OUT, 'w', encoding='utf-8').write('\n'.join(lines))
ast.parse('\n'.join(lines))
print(f'chapters_hero.py 生成 OK：{len(CH)} 章，{img_count} 张头像图')
