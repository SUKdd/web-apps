# -*- coding: utf-8 -*-
"""《峡谷本草纲目》（攻击十二味×DeepSeek + 守御辅助十二味×GLM）编入兵法百科（外卷七）"""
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

intro = ("凡例", [
    "本卷延续外卷六的双模型协同实验：**DeepSeek-Agents-A1 执笔《攻击十二味》**（经 DeepSeek Harness headless 接口、Intern 网关 Intern-Phone 路由调用），**GLM-5.3-Flash 执笔《守御辅助十二味》**——仿李时珍《本草纲目》体例，每味装备立【性味】【主治】【配伍】【禁忌】【时珍曰】五目。",
    "体例说明：『性味』仿本草性味归经，标装备之属性与所入『经』（对应分路/定位）；『主治』结合玩家 202 局真实数据给出适配英雄与场景；『配伍』述装备组合之君臣佐使；『禁忌』戒错误用法（皆有数据教训为证）；『时珍曰』为一句仿古按语。",
    "本卷之实用指向：玩家出装已稳定（第四章结论『出装不是问题』），此卷之价值不在改出装，在**理解每件装备为何这样排**——知其然，亦知其所以然。",
])

blocks_lit1 = '[\n' + items_body(md_file_to_items(os.path.join(BASE, '本草纲目_攻击十二味.md'))) + '\n]'
blocks_lit2 = '[\n' + items_body(md_file_to_items(os.path.join(BASE, '本草纲目_守御辅助十二味.md'))) + '\n]'

lines = []
lines.append('("bzDS2", "外卷七 · 峡谷本草纲目：装备志（双模型分工合著）", [')
lines.append(' ' + repr(intro) + ',')
lines.append(' ("上卷 · DeepSeek 撰《攻击十二味》", ' + blocks_lit1 + '),')
lines.append(' ("下卷 · GLM 撰《守御辅助十二味》", ' + blocks_lit2 + '),')
lines.append(']),')
inject = '\n\n' + '\n'.join(lines) + '\n'

i_bzDS = src.find('("bzDS"')
assert i_bzDS > 0, "bzDS 未找到"
depth = 0; i = i_bzDS; end_pos = None
while i < len(src):
    c = src[i]
    if c in '([':
        depth += 1
    elif c in ')]':
        depth -= 1
        if depth == 0:
            end_pos = i + 1
            break
    i += 1
assert end_pos
src = src[:end_pos] + ',' + inject.strip() + src[end_pos:]

open(CP, 'w', encoding='utf-8').write(src)
try:
    ast.parse(src)
    print(f"外卷七已注入，语法 OK，大小 {len(src)}")
except SyntaxError as e:
    ls = src.split('\n')
    print(f"语法错误 line {e.lineno}: {e.msg}")
    for j in range(max(0, e.lineno-3), min(len(ls), e.lineno+2)):
        print(f"{j+1}: {ls[j][:110]}")
