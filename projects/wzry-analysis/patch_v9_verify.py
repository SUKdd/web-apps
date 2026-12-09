# -*- coding: utf-8 -*-
"""v9：修复 CHARTS_DIR Path bug + 附录E加入教官流实战验证数据（197局口径）"""
import os, ast

desk = r'C:\Users\SKDD.I5-14600KF-SKDD\Desktop'
d = os.path.join(desk, [x for x in os.listdir(desk) if '20026' in x][0])
BP = os.path.join(d, '_review_build', 'build_review_book.py')
CP = os.path.join(d, '_review_build', 'content.py')
log = []

# ---- 1. 修复 build 脚本 CHARTS_DIR（str → Path） ----
src = open(BP, encoding='utf-8').read()
if "CHARTS_DIR = Path(" not in src:
    old_line = [l for l in src.split('\n') if l.startswith('CHARTS_DIR')][0]
    src = src.replace(old_line, "CHARTS_DIR = Path(r'C:\\Users\\SKDD.I5-14600KF-SKDD\\Desktop\\workbuddy workspace\\matches\\charts')", 1)
    log.append("OK BP-CHARTS_DIR修复")
else:
    log.append("SKIP BP已修")
open(BP, 'w', encoding='utf-8').write(src)
ast.parse(src)

# ---- 2. content.py 附录E：东皇流派一节加实战验证 ----
csrc = open(CP, encoding='utf-8').read()
anchor = ' ("流派二 · 峡谷推土机（暴击流猪八戒）", ['
verify = ''' ("【10-05 实战验证】教官流打野位初见成效", [
  "本手册交付后你立即用新出装实战了 12 局东皇（10-04 17:06 ~ 10-05 16:42），数据对比：",
  ("table", ["指标", "旧玩法（游走位法装混搭，11局）", "新玩法（打野位+圣杯半肉教官流，12局）"], [
   ["胜率", "36%（4胜7负）", "**58%（7胜5负）**"],
   ["场均死亡", "7.6", "**6.8**"],
   ["场均击杀", "2.5", "2.4"],
   ["场均助攻", "5.9", "4.7"],
   ["KDA>3 触发", "0 局", "0 局（东皇高死亡玩法天然达不到，仪表盘规则主要适用于影/孙权）"],
  ]),
  "**结论：胜率 +22 个百分点、死亡 -0.8**——出装修正+位置转换（游走→打野）双向生效。10-05 当天 8 局 5 胜 3 负（62%）。注意你的改良版出了时之预言+不祥征兆两件肉装（圣杯+痛苦面具+博学者之怒的教官核心没丢）——这个「半肉教官流」就是适合你的版本，保持并继续积累样本。",
  "附：新窗口总战绩 197 局 104 胜（52.8%），较 181 局口径的 51.9% 微升——东皇的改善对冲了孙尚香等试手局的亏损。",
 ]),
'''
csrc = csrc.replace(anchor, verify + anchor, 1)
log.append("OK CP-实战验证" if '【10-05 实战验证】' in csrc else "MISS CP")
open(CP, 'w', encoding='utf-8').write(csrc)
ast.parse(csrc)

open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'V9_REPORT.txt'), 'w', encoding='utf-8').write('\n'.join(log))
print("V9 DONE")
