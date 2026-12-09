# -*- coding: utf-8 -*-
"""合并三部书为《王者荣耀全鉴·合订本》：兵法百科 + 复盘手册 + 英雄全书"""
import os
from pypdf import PdfReader, PdfWriter

desk = r'C:\Users\SKDD.I5-14600KF-SKDD\Desktop'
d = os.path.join(desk, [x for x in os.listdir(desk) if '20026' in x][0])

PARTS = [
    (os.path.join(d, '王者荣耀兵法百科全书.pdf'), '上篇 · 兵法百科全书（道法谋战）'),
    (os.path.join(d, '王者荣耀对局复盘与技术提升手册.pdf'), '中篇 · 对局复盘与技术提升手册（数据实证）'),
    (os.path.join(d, '王者荣耀英雄复习全书.pdf'), '下篇 · 英雄复习全书（技能专精）'),
    (os.path.join(d, '王者峡谷理工学报（创刊号）.pdf'), '附刊 · 王者峡谷理工学报（创刊号）'),
]

writer = PdfWriter()
toc = []          # (title, start_page)
page_no = 0
for path, part_title in PARTS:
    reader = PdfReader(path)
    toc.append((part_title, page_no))
    for page in reader.pages:
        writer.add_page(page)
    page_no += len(reader.pages)
    print(f'合并 {os.path.basename(path)}: {len(reader.pages)} 页')

# 顶层书签
for title, start in toc:
    try:
        writer.add_outline_item(title, start)
    except Exception as e:
        print('书签失败', title, e)

out = os.path.join(d, '王者荣耀全鉴·合订本.pdf')
with open(out, 'wb') as f:
    writer.write(f)
print(f'合订本完成: {out}')
print(f'总页数 {page_no}，大小 {round(os.path.getsize(out)/1024/1024, 1)} MB')
