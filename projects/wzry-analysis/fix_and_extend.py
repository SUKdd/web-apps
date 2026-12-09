# -*- coding: utf-8 -*-
"""LaTeX 公式清洗 + content_master 扩展（第六编补二卷、新增第八编经籍志）"""
import os, re, ast

BASE = os.path.dirname(os.path.abspath(__file__))
desk = r'C:\Users\SKDD.I5-14600KF-SKDD\Desktop'
d = os.path.join(desk, [x for x in os.listdir(desk) if '20026' in x][0])
CC = os.path.join(d, '_review_build', 'content_campus.py')
CM = os.path.join(d, '_review_build', 'content_master.py')

# ---- 1. LaTeX → 可读文本 ----
REPL = [
    (r'\\binom\{([^}]+)\}\{([^}]+)\}', r'C(\1, \2)'),
    (r'\\frac\{([^{}]+)\}\{([^{}]+)\}', r'(\1)/(\2)'),
    (r'\\frac\{([^{}]+)\{([^{}]+)\}([^{}]*)\}\{([^{}]+)\}', r'(\1\2\3)/(\4)'),
    (r'\\sqrt\{([^{}]+)\}', r'√(\1)'),
    (r'\\sum_\{i\\ge k\}', 'Σ(i≥k)'),
    (r'\\sum_\{([^}]+)\}', r'Σ(\1)'),
    (r'\\hat p', 'p̂'),
    (r'\\hat\{p\}', 'p̂'),
    (r'\\chi\^2', 'χ²'),
    (r'\\chi\^\{2\}', 'χ²'),
    (r'\\ge', '≥'), (r'\\le', '≤'), (r'\\pm', '±'), (r'\\times', '×'),
    (r'\\omega\\mega', 'ω'), (r'\\omega', 'ω'),
    (r'\\ln', 'ln'), (r'\\log', 'log'),
    (r'\\hat y', 'ŷ'), (r'\\hat', ''),
    (r'\\beta_\{?(\d+)\}?', 'β\\1'),
    (r'\\pi', 'π'),
    (r'\\\\', ' '), (r'\\,', ' '), (r'\\;', ' '), (r'\\ ', ' '),
    (r'\{|\}', ''),
    (r'\$\$', ''),
    (r'\$', ''),
]
csrc = open(CC, encoding='utf-8').read()
n_before = len(re.findall(r'\$', csrc))
for pat, rep in REPL:
    csrc = re.sub(pat, rep, csrc)
n_after = len(re.findall(r'\$', csrc))
open(CC, 'w', encoding='utf-8').write(csrc)
ast.parse(csrc)
print(f'公式清洗: $ 符号 {n_before} → {n_after}，语法 OK')

# ---- 2. content_master 扩展 ----
msrc = open(CM, encoding='utf-8').read()
if '白话直讲_数据实证' not in msrc:
    add6 = '''BIAN6 += [
 ("b6_zhijiang2", "第6编 · 白话直讲（数据实证十二章版）", md_block("白话直讲_数据实证.md")),
 ("b6_zhijiang3", "第6编 · 白话直讲（理工学报版）", md_block("白话直讲_理工.md")),
]
'''
    msrc = msrc.replace("BIAN_TITLES = {", add6 + "\nBIAN_TITLES = {", 1)

if 'b8_jingjizhi' not in msrc:
    add8 = '''
BIAN8 = [
 ("b8_jingjizhi", "第8编 · 峡谷经籍志（四库提要体全书总目）", md_block("峡谷经籍志.md")),
]
BIAN_TITLES[8] = "第八编 · 峡谷经籍志"
BIAN_INTRO[8] = "目之卷：仿《四库全书总目》，为本丛书四十八种文献各立提要——体例、内容、三亮点、一句评。读罢此编，全书尽在掌中。"
'''
    msrc = msrc.replace("CHAPTERS = [PREFACE]", add8 + "\nCHAPTERS = [PREFACE]", 1)
    msrc = msrc.replace("for bian, chs in [(1, BIAN1), (2, BIAN2), (3, BIAN3), (4, BIAN4), (5, BIAN5), (6, BIAN6), (7, BIAN7)]:",
                        "for bian, chs in [(1, BIAN1), (2, BIAN2), (3, BIAN3), (4, BIAN4), (5, BIAN5), (6, BIAN6), (7, BIAN7), (8, BIAN8)]:", 1)
open(CM, 'w', encoding='utf-8').write(msrc)
ast.parse(msrc)
print('content_master 扩展 OK（第六编+2卷、第八编经籍志）')

# ---- 3. 复制到 _review_build 并校验 ----
import shutil, sys
for f in ['content_master.py', 'content_campus.py']:
    shutil.copy(f, os.path.join(d, '_review_build', f))
for f in ['白话直讲_数据实证.md', '白话直讲_理工.md', '峡谷经籍志.md']:
    shutil.copy(f, os.path.join(d, '_review_build', f))
print('文件同步 OK')
