# -*- coding: utf-8 -*-
"""外卷十五（典制四志）注入 + 余额查询"""
import os, re, ast, json, urllib.request

KEY = '<REDACTED>'
BASE = os.path.dirname(os.path.abspath(__file__))
desk = r'C:\Users\SKDD.I5-14600KF-SKDD\Desktop'
d = os.path.join(desk, [x for x in os.listdir(desk) if '20026' in x][0])
CP = os.path.join(d, '_review_build', 'content_baike.py')

# 1. 余额
try:
    req = urllib.request.Request('https://api.deepseek.com/user/balance', headers={'Authorization': 'Bearer ' + KEY})
    with urllib.request.urlopen(req, timeout=20) as resp:
        b = json.loads(resp.read())['balance_infos'][0]
    print(f"余额: 总{b['total_balance']} = 赠金{b['granted_balance']} + 充值{b['topped_up_balance']}（协同著史累计消耗约 {5.4-float(b['granted_balance']):.2f} 元）")
except Exception as e:
    print('余额查询失败:', str(e)[:80])

# 2. 注入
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
        if cur_list is not None:
            items.append(('list', cur_list)); cur_list = None
        items.append(('p', line.strip()))
    if cur_list is not None:
        items.append(('list', cur_list))
    return items

def esc(s):
    s = s.replace(chr(92), chr(92) + chr(92))
    s = s.replace('"', chr(92) + '"')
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

intro = ('本卷补全典制：选举志（BP 制度与战力铨选，花木兰 83% 必禁论）、刑法志（信誉分连坐与举报弹劾，败方 MVP 9 次之辨）、'
         '历律志（赛季改元与日辰吉凶，周日下午 90% 吉、中午 21% 凶）、乐律志（音效情报与心流，闻鼓而进）——'
         '与外卷八之职官/河渠/食货/艺文合成《峡谷典制》八志之全。（DeepSeek 官方路由撰）')

lines = ['("bzDD", "外卷十五 · 峡谷典制四志（选举 · 刑法 · 历律 · 乐律）", [',
         ' ' + repr(intro) + ',']
for st, fn in [('之一 · 选举志（BP 与铨选）', '峡谷选举志.md'),
               ('之二 · 刑法志（惩戒体系）', '峡谷刑法志.md'),
               ('之三 · 历律志（赛季历法）', '峡谷历律志.md'),
               ('之四 · 乐律志（音效与心流）', '峡谷乐律志.md')]:
    lines.append(f' ("{esc(st)}", {md_block(fn)}),')
lines.append('])')
inject = '\n\n' + '\n'.join(lines)

src = open(CP, encoding='utf-8').read()
i_anchor = src.find('("bzZS"')
assert i_anchor > 0, 'bzZS 未找到'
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
src = src[:end_pos] + ',\n\n' + inject.strip().rstrip(',') + src[end_pos:]
open(CP, 'w', encoding='utf-8').write(src)
ast.parse(src)
print('外卷十五已注入，语法 OK，大小', len(src))
