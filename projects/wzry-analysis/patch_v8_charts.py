# -*- coding: utf-8 -*-
"""v8：手册加附录F图表集（base64嵌入）+ 第三章KDA仪表盘发现"""
import os, ast, base64

desk = r'C:\Users\SKDD.I5-14600KF-SKDD\Desktop'
d = os.path.join(desk, [x for x in os.listdir(desk) if '20026' in x][0])
b = os.path.join(d, '_review_build')
CP = os.path.join(b, 'content.py')
BP = os.path.join(b, 'build_review_book.py')
CH = r'C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\matches\charts'
log = []

# ---- 1. build_review_book.py: render_block 加 img 分支 ----
src = open(BP, encoding='utf-8').read()
if 'CHARTS_DIR' not in src:
    anchor = "EDGE = os.path.expandvars"
    src = src.replace(anchor, f"CHARTS_DIR = r'{CH}'\n\n" + anchor, 1)
    log.append("OK BP-CHARTS_DIR")
if 'if kind == "img":' not in src:
    anchor = '    if kind == "quality":'
    img_branch = '''    if kind == "img":
        _, caption, fname = block
        p64 = base64.b64encode((CHARTS_DIR / fname).read_bytes()).decode()
        return f"<h3>{md(caption)}</h3><img src='data:image/png;base64,{p64}' style='width:100%;'/>"
'''
    src = src.replace(anchor, img_branch + anchor, 1)
    src = src.replace('import os, re, sys, json, subprocess, tempfile, html as H',
                      'import os, re, sys, json, subprocess, tempfile, html as H, base64', 1)
    log.append("OK BP-img分支")
open(BP, 'w', encoding='utf-8').write(src)
ast.parse(src)

# ---- 2. content.py: 第三章 KDA 仪表盘 + 附录 F ----
csrc = open(CP, encoding='utf-8').read()
anchor3 = ' ("降低死亡的执行清单", ['
kda_sec = ''' ("局内仪表盘：盯住 KDA=3 这条线（全书最强单一信号）", [
  "按 KDA 分组 169 局有效数据后发现：**KDA>3 的局 30 局全胜（100%）**。胜局平均 KDA 3.17，败局平均只有 1.02——两条分布几乎不重叠。这是死亡经济学的局内实时版本：KDA>3 意味着「每死一次至少打出 4 次有效参与」。",
  ("list", [
   "开局 5 分钟已 0/2：立即切「苟住模式」，只支援不先手，把死数锁在 3 以内。",
   "死亡来到 3 次（KDA 红线）：之后每次进团先确认「这波必有助攻/人头」再上，否则带线等机会。",
   "KDA 冲上 3+（如 5/1/10）：状态在线，开始接管指挥——大龙决策、开团时机都可以主动要。",
  ]),
 ]),
'''
csrc = csrc.replace(anchor3, kda_sec + anchor3, 1)
log.append("OK ch3-KDA仪表盘" if kda_sec[:20] in csrc else "MISS ch3")

i_apE = csrc.find('("apE"')
i_end = csrc.find('\n]', i_apE)   # CHAPTERS 顶格 ]
apF = '''("apF", "附录 F · 图表集（数据可视化）", [
 ("img", "图 1 · 10 局滚动胜率趋势（峰值 100% / 谷底 10%）", "c1_trend.png"),
 ("img", "图 2 · 死亡数与胜率梯度（核心胜负手）", "c2_deaths.png"),
 ("img", "图 3 · 星期×时段胜率热力图（黄金格子一目了然）", "c3_heatmap.png"),
 ("img", "图 4 · 英雄池气泡图（横=局数 纵=胜率 气泡=评分）", "c4_heropool.png"),
 ("img", "图 5 · 分路胜率（打野本命阵地 / 射手新高地）", "c5_position.png"),
 ("img", "图 6 · 胜局 vs 败局五维均值对比", "c6_dims.png"),
 ("img", "图 7 · 连胜/连败时间线（90 段全记录）", "c7_streaks.png"),
 ("img", "图 8 · KDA 分布（胜局右移，KDA>3 全胜）", "c8_kda.png"),
]),
'''
csrc = csrc[:i_apE] + apF + csrc[i_end:]
open(CP, 'w', encoding='utf-8').write(csrc)
ast.parse(csrc)
log.append("OK apF图表集")

open(os.path.join(BASE, 'V8_REPORT.txt'), 'w', encoding='utf-8').write('\n'.join(log))
print("V8 DONE")
