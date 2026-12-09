# -*- coding: utf-8 -*-
"""《王者荣耀全鉴（融合典藏版）》内容主模块：八编统一（终版）"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import content_baike as _baike
import content as _shouce
import content_campus as _campus
from chapters_hero import WZRY_CHAPTERS as _hero_chs

META = dict(
    title="王者荣耀全鉴（融合典藏版）",
    subtitle="兵法 · 数据 · 英雄 · 理工 · 编年 · 直讲 · 演义 —— 八编一体 · 三家 AI 合著",
    date="2026 年 10 月 7 日",
    range_text="数据：202 局真实排位（2026-09-03 ~ 10-06） · GLM × DeepSeek 双模型协同著史",
)

PREFACE = ("pref0", "卷首总序", [
 ("为什么要有这部全鉴", [
  "这本书始于一个简单的问题：**「我为什么赢，为什么输？」**为了回答它，我把 202 局排位赛的每一局截图、每一行数据、每一次死亡都搬进了实验室。答案远比想象中丰富——它牵出了《孙子兵法》与克劳塞维茨、牵出了屈原的《九歌》与北欧的奥丁、牵出了概率论的卡方检验与 NE555 定时器、甚至牵出了两个不同厂商的人工智能为一本电竞书互相审稿。",
 ]),
 ("八编的地图", [
  "**第一编 · 兵法与人文**：九卷正篇立骨，十五卷外篇展翼（西方战史、东亚武道、心法哲学、世界神话、东皇全史、AI 协同特辑、峡谷本草纲目、志书四种、纵横家书与五虎列传、五行志、大峡谷律、九篇集注、敌将二十列传、帝纪世家四夷考、典制四志）——这是全鉴的「道」。",
  "**第二编 · 数据实证**：十二章硬核诊断——死亡经济学、出装复盘、连败管理、时段精力、队友因素、逆风翻盘、惜败清单、行动方案、动量机制，配十三张统计图表——这是全鉴的「术」。",
  "**第三编 · 英雄技能专精**：五虎主力与常见对手的技能速查、弱点剖析、打法对策与出装建议，配官方头像图版——这是全鉴的「器」。",
  "**第四编 · 峡谷理工学报**：五篇论文用专业课的公式解剖峡谷——概率统计、数字电子、智能仪器、信号分析、电磁兼容——这是全鉴的「理」。",
  "**第五编 · 峡谷编年史**：202 局逐局编年，仿《资治通鉴》体例，每卷附太史公曰，另收三份行动文书——这是全鉴的「史」。",
  "**第六编 · 白话直讲与百局棋评**：把全书文言与统计表格全部翻成开黑五分钟能听完的队友话（人文版+数据实证版+理工版三波），一百局逐局棋评——这是把书读薄的「友」。",
  "**第七编 · 峡谷演义与辞源**：章回体十二回重演全部大战，三百词条辞源收尽峡谷术语——这是把书读厚的「文」。",
  "**第八编 · 峡谷经籍志**：仿《四库全书总目》，为本丛书四十八种文献各立提要——这是全鉴的「目」。",
 ]),
 ("如何读这本书", [
  "**赶时间**：直接翻第六编白话直讲与第二编末的行动清单。",
  "**想上分**：第二编 + 第三编，按 30 天行动方案执行。",
  "**想通透**：第一编 + 第四编，理解为什么这些规则有效。",
  "**想有趣**：第七编演义 + 第五编编年史，把 202 局当小说读。",
  "全鉴的一切结论都来自你自己打的 202 局。**数据不会说谎，落子无悔——一步对，步步对。**",
 ]),
])

def _retag(chs, bian_hao):
    retagged = []
    for ch in chs:
        if not (isinstance(ch, tuple) and len(ch) == 3):
            continue
        key, title, blocks = ch
        retagged.append((f"b{bian_hao}_{key}", f"第{bian_hao}编 · {title}", blocks))
    return retagged

BIAN1 = _retag(_baike.CHAPTERS, 1)
BIAN2 = _retag(_shouce.CHAPTERS, 2)
BIAN3 = [(f"b3_{k}", f"第3编 · {t}", b) for k, t, b in _hero_chs]
BIAN4 = _retag(_campus.CHAPTERS, 4)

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
    s = s.replace(chr(92), chr(92) + chr(92))
    s = s.replace('"', chr(92) + '"')
    return s

def md_block(*fns):
    body = []
    for fn in fns:
        for it in md_file_to_items(os.path.join(HERE, fn)):
            if it[0] == 'h3':
                body.append(f' ("h3x", "{esc(it[1])}"),')
            elif it[0] == 'list':
                body.append(' ("list", [' + ', '.join('"' + esc(x) + '"' for x in it[1]) + ']),')
            else:
                body.append(' "' + esc(it[1]) + '",')
    return eval('[' + '\n'.join(body) + ']')

BIAN5 = [
 ("b5_chron", "第5编 · 峡谷编年史（202 局编年体全录）", md_block("峡谷编年史.md")),
 ("b5_plan", "第5编 · S45 赛季冲段计划书", md_block("S45冲段计划书.md")),
 ("b5_combo", "第5编 · 五主力英雄连招手册", md_block("五主力连招手册.md")),
]

BIAN6 = [
 ("b6_zj1", "第6编 · 白话直讲（人文篇）", md_block("白话直讲_正篇上.md", "白话直讲_正篇下.md", "白话直讲_外篇上.md", "白话直讲_外篇下.md")),
 ("b6_zj2", "第6编 · 白话直讲（数据实证十二章版）", md_block("白话直讲_数据实证.md")),
 ("b6_zj3", "第6编 · 白话直讲（理工学报版）", md_block("白话直讲_理工.md")),
 ("b6_qp", "第6编 · 百局棋评（一百局逐局解说）", md_block("棋评_上.md", "棋评_中.md", "棋评_下.md")),
]
BIAN7 = [
 ("b7_yy", "第7编 · 峡谷演义（章回体十二回）", md_block("峡谷演义_上.md", "峡谷演义_下.md")),
 ("b7_cy", "第7编 · 峡谷辞源（三百词条）", md_block("峡谷辞源_上.md", "峡谷辞源_中.md", "峡谷辞源_下.md")),
]
BIAN8 = [
 ("b8_jjz", "第8编 · 峡谷经籍志（四库提要体全书总目）", md_block("峡谷经籍志.md")),
]

BIAN_TITLES = {
    1: "第一编 · 兵法与人文",
    2: "第二编 · 数据实证",
    3: "第三编 · 英雄技能专精",
    4: "第四编 · 峡谷理工学报",
    5: "第五编 · 编年史与行动文书",
    6: "第六编 · 白话直讲与百局棋评",
    7: "第七编 · 峡谷演义与辞源",
    8: "第八编 · 峡谷经籍志",
}
BIAN_INTRO = {
    1: "道之卷：从孙子到克劳塞维茨，从《九歌》到奥丁，从黑格尔到斯多葛——十五卷外篇与九卷正篇，把峡谷放进三千年的人类思想史。",
    2: "术之卷：每一章直接决定你下一局的打法。这一编是全部结论的数据老家。",
    3: "器之卷：五虎主力与十四名常见对手的全档案，配官方头像图版。",
    4: "理之卷：把峡谷交给概率统计、NE555、FFT 与电磁兼容。上分靠道术，及格靠理工。",
    5: "史之卷：编年体全录与三份行动文书。史家记事，为的是后来者不再重蹈覆辙。",
    6: "友之卷：白话直讲把全书翻成开黑五分钟能听完的队友话；百局棋评逐局解说——把书读薄。",
    7: "文之卷：章回演义十二回重演全部大战，辞源三百条收尽峡谷术语——把书读厚，也把书读有趣。",
    8: "目之卷：仿《四库全书总目》，为本丛书四十八种文献各立提要。读罢此编，全书尽在掌中。",
}

CHAPTERS = [PREFACE]
for bian, chs in [(1, BIAN1), (2, BIAN2), (3, BIAN3), (4, BIAN4), (5, BIAN5), (6, BIAN6), (7, BIAN7), (8, BIAN8)]:
    CHAPTERS.append((f"fb{bian}", BIAN_TITLES[bian], [("fbintro", [BIAN_INTRO[bian]])]))
    CHAPTERS.extend(chs)
