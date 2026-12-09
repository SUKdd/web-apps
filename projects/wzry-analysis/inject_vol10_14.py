# -*- coding: utf-8 -*-
"""外卷十至十四（五行志/大峡谷律/九篇集注/敌将二十列传/帝纪世家四夷考）综合注入"""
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
        if line.startswith('|'):
            if cur_list is None:
                cur_list = []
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
    for st, fn in sections:
        lines.append(f' ("{esc(st)}", {md_block(fn)}),')
    lines.append('])')
    return '\n'.join(lines)

VOLS = [
    ('bzWX', '外卷十 · 峡谷五行志（灾异与祥瑞）',
     '仿《汉书·五行志》。史观：连败为灾异，连胜为祥瑞，逆风不翻盘为天象示警。水（六连败之灾）、火（十二连胜之瑞）、木（教官流变法修德以禳灾）、金（深夜与中午的刑杀之气）、土（死亡六点二的中宫失御与复位）——五章。（DeepSeek 官方路由撰）',
     [('五行志全文', '峡谷五行志.md')]),
    ('bzLV', '外卷十一 · 大峡谷律（律疏议五十条）',
     '仿《唐律疏议》，把全部实战纪律编为法典：时律（时段禁令）、死律（死亡与止损）、选律（英雄池与BP）、战律（局内决策）、心律（心态与熔断）、养律（训练与作息）——每条律文+疏（立法理由引数据）+议（违规后果）。（DeepSeek 官方路由撰，24KB）',
     [('大峡谷律全文', '大峡谷律.md')]),
    ('bzJZ', '外卷十二 · 峡谷九篇集注（AI 通读审读报告）',
     'DeepSeek 通读本书外篇九篇（职官/河渠/食货/艺文/辩证法/西哲/东皇全史/纵横家书/五虎列传），逐篇摘句配笺（以 202 局数据阐释深意），卷末总勘指出九篇互证三组关系与一处可商榷——**双模型互审的深度形态**。',
     [('九篇集注全文', '峡谷九篇集注.md')]),
    ('bzDJ', '外卷十三 · 敌将二十列传',
     '为玩家最常遭遇的二十名敌方英雄立传：技能机制、与我方相克数据、应对之策——知己知彼的「彼」之全书。附太史公序论知己知彼。（DeepSeek 官方路由撰，20KB）',
     [('敌将二十列传全文', '敌将二十列传.md')]),
    ('bzDJ2', '外卷十四 · 帝纪 · 世家 · 四夷考（ZCode 三史官合著）',
     '帝纪：以「帝讳SKdd」为本纪，历七元——元年开基（63%）、二年中衰罪己（44%）、三年中兴（55%）、四年疲竭、五年变法（10-04 弃法装转打野出圣杯）、六年大治（61%）、七年搁笔（67%），末缀赞。（ZCode Agent 撰）\n世家：为固定队友立传——漩衍世家（9局78%最佳拍档）、神秘胖仔世家（常驻老臣，觉醒前夜同框）、心动不是形动与极乐绮烟合传（聚而不胜之谜）、松与未言书小传、路人杂传（601 流动朝堂→双排 89% 铁打联盟）。（ZCode Agent 撰）\n四夷考：以四方之敌作边疆民族志——东夷刺客考（影制阿轲 25%）、西戎刚猛考（吕布 75%/铠 18%）、南蛮法系考（安琪拉 73%/芈月克朵莉亚 100%）、北狄骑射考（花木兰 83%/孙策 83%）、海国新敌考、御边总论（禁选为上、改选中、出装下）。（ZCode Agent 撰，花木兰数据按全量实录修正为 6 局 83%）',
     [('之一 · 峡谷帝纪', '峡谷帝纪.md'),
      ('之二 · 峡谷世家', '峡谷世家.md'),
      ('之三 · 峡谷四夷考', '峡谷四夷考.md')]),
]

inject_parts = []
for key, title, intro, secs in VOLS:
    lines = [f'("{key}", "{esc(title)}", [']
    lines.append(' ' + repr(intro) + ',')
    for st, fn in secs:
        lines.append(f' ("{esc(st)}", {md_block(fn)}),')
    lines.append('])')
    inject_parts.append('\n'.join(lines))
inject_body = ',\n\n'.join(inject_parts)

src = open(CP, encoding='utf-8').read()
i_anchor = src.find('("bzHB"')
assert i_anchor > 0, 'bzHB 未找到'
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
src = src[:end_pos] + ',\n\n' + inject_body + src[end_pos:]

open(CP, 'w', encoding='utf-8').write(src)
try:
    ast.parse(src)
    print(f'外卷十至十四已注入，语法 OK，大小 {len(src)}')
except SyntaxError as e:
    ls = src.split('\n')
    print(f'语法错误 line {e.lineno}: {e.msg}')
    for j in range(max(0, e.lineno-3), min(len(ls), e.lineno+2)):
        print(f'{j+1}: {ls[j][:110]}')
