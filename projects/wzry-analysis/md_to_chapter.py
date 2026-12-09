# -*- coding: utf-8 -*-
"""md → 兵法百科章节 转换器：解析外篇四卷 md，生成 content_waijuan.py 追加进兵法百科"""
import os, re, ast, json

BASE = os.path.dirname(os.path.abspath(__file__))
desk = r'C:\Users\SKDD.I5-14600KF-SKDD\Desktop'
d = os.path.join(desk, [x for x in os.listdir(desk) if '20026' in x][0])
CP = os.path.join(d, '_review_build', 'content_baike.py')

WAIJUAN = [
    ('bzW1', '外卷一 · 西方战史篇（克劳塞维茨与坎尼）', '兵法外篇_西方战史.md'),
    ('bzW2', '外卷二 · 东亚武道篇（风林火山与五轮书）', '兵法外篇_东亚武道.md'),
    ('bzW3', '外卷三 · 心法哲学篇（斯多葛与知行合一）', '兵法外篇_心法哲学.md'),
    ('bzW4', '外卷四 · 世界神话篇（奥丁的代价与特洛伊之马）', '兵法外篇_世界神话.md'),
]

def parse_md(path, chapter_key, chapter_title):
    """宽容解析 md → content 元组"""
    if not os.path.exists(path):
        return None
    lines = open(path, encoding='utf-8').read().split('\n')
    blocks = []       # (小节标题, [内容])
    intro = []        # 卷首导语（第一个 ### 之前的内容）
    cur_title, cur_items, cur_list = None, [], None
    seen_h = False
    for raw in lines:
        line = raw.rstrip()
        if not line.strip() or line.strip() == '---':
            continue
        if line.startswith('# ') or line.startswith('## ——'):
            continue    # 卷大标题跳过
        if line.startswith('### ') or (line.startswith('## ') and not line.startswith('## ——')):
            if cur_title is not None:
                blocks.append((cur_title, cur_items))
            cur_title = line.lstrip('#').strip()
            cur_items, cur_list = [], None
            seen_h = True
            continue
        if line.startswith('> '):
            cur_items.append('**卷首语**：' + line[2:].strip())
            continue
        if line.startswith('- ') or line.startswith('* '):
            if cur_list is None:
                cur_list = []
            cur_list.append(line[2:].strip())
            continue
        # 普通文本行
        if cur_list is not None:
            cur_items.append(('list', cur_list)); cur_list = None
        txt = line.strip()
        if not txt:
            continue
        # **标题**：内容 → 小节标题处理
        m = re.match(r'\*\*(.+?)\*\*[：:](.*)', txt)
        if m and len(m.group(2)) > 15:
            if cur_title is None:
                cur_title = m.group(1)
                cur_items = [f"**{m.group(1)}**：{m.group(2)}"]
                cur_title = None if seen_h else cur_title
                # 无小节标题行时直接当段落
                blocks_seg_title = None
                cur_items = [txt]
                continue
        cur_items.append(txt)
    if cur_list is not None:
        cur_items.append(('list', cur_list))
    if cur_title is not None:
        blocks.append((cur_title, cur_items))
    if not blocks:
        return None
    # 清理：把 blocks 中的 str 统一、tuple list 展开由 render 兜底
    chapter = (chapter_key, chapter_title, blocks)
    return chapter

chapters = []
for key, title, fn in WAIJUAN:
    ch = parse_md(os.path.join(BASE, fn), key, title)
    if ch:
        chapters.append(ch)
        print(f'OK  {fn} -> {len(ch[2])} 小节')
    else:
        print(f'MISS {fn}')

if len(chapters) < 4:
    print(f'警告：仅 {len(chapters)}/4 卷解析成功，仍继续（缺失卷跳过）')
if not chapters:
    print('全部缺失，退出'); sys_exit(0)

# 注入 content_baike.py：外篇四卷插在 bzA（附录索引）之前
src = open(CP, encoding='utf-8').read()
i_bzA = src.find('("bzA"')
assert i_bzA > 0, "bzA 锚点未找到"
inject = ''
for ch in chapters:
    inject += repr(ch) + ',\n\n'
src = src[:i_bzA] + inject + src[i_bzA:]
open(CP, 'w', encoding='utf-8').write(src)
ast.parse(src)
print(f'外篇 {len(chapters)} 卷已注入 content_baike.py，语法 OK')
