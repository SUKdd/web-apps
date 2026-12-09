# -*- coding: utf-8 -*-
"""content.py v5 终版补丁：ch5 英雄池表/位置表/识别说明更新为全量核实后数据"""
import os, ast

desk = r'C:\Users\SKDD.I5-14600KF-SKDD\Desktop'
d = os.path.join(desk, [x for x in os.listdir(desk) if '20026' in x][0])
CP = os.path.join(d, '_review_build', 'content.py')
src = open(CP, encoding='utf-8').read()
orig = len(src)
log = []

def rep(old, new, tag):
    global src
    if old in src:
        src = src.replace(old, new, 1)
        log.append(f"OK   {tag}")
    else:
        log.append(f"MISS {tag}")

# ---- 1. ch5 英雄池表行修正（影79→83、孙权16→21，KDA/评分同步） ----
rep('["**影**", "79", "**57%**", "3.4/5.6/4.9", "6.60", "打野（绝对本命，44% 的局在用）"],',
    '["**影**", "83", "**57%**", "3.5/5.6/4.9", "6.66", "打野（绝对本命，46% 的局在用）"],',
    "pool-影")
rep('["**孙权**", "16", "**62%**", "5.3/6.4/6.1", "7.31", "射手（隐藏上分神器）"],',
    '["**孙权**", "21", "**62%**", "5.0/6.3/5.6", "6.89", "射手（隐藏上分神器）"],',
    "pool-孙权")

# ---- 2. ch5 位置胜率表 ----
rep('["打野（影为主）", "93", "**56%**"],', '["打野（影为主）", "100", "**56%**"],', "pos-打野")
rep('["游走（东皇/朵莉亚）", "27", "44%"],', '["游走（东皇/朵莉亚）", "28", "36%"],', "pos-游走")
rep('["射手（孙权）", "16", "62%"],', '["射手（孙权）", "23", "**61%**"],', "pos-射手")
# 中路行（格式探测：可能是 ["中路（嫦娥）", "17", "47%"] 或类似）
for old, new, tag in [
    ('["中路（嫦娥）", "17", "47%"],', '["中路（嫦娥）", "18", "44%"],', "pos-中路a"),
    ('["中路（嫦娥）", "17", "47%", "7.36"],', '["中路（嫦娥）", "18", "44%", "7.06"],', "pos-中路b"),
    ('["中路", "17", "47%", "3.1/6.9/7.5", "7.36"],', '["中路", "18", "44%", "2.9/6.7/7.0", "7.06"],', "pos-中路c"),
]:
    rep(old, new, tag)
    if f"OK   {tag}" in log:
        break

# ---- 3. ch5 识别说明：61 局 → 86 局 ----
rep("经 61 局逐局与官方头像库比对核实，全部 181 局英雄已修正",
    "经两轮共 86 局逐局与官方头像库比对核实（76 局全量修正 + 10 局补核），全部 181 局英雄已修正",
    "ch5-识别说明")

# ---- 4. ch5 结论② 局数（v4 已写 21，确认） ----
if "21 局 62%" not in src:
    rep("**② 孙权是被低估的上分神器**：16 局 62%",
        "**② 孙权是被低估的上分神器**：21 局 62%", "ch5-结论②局数")

# ---- 5. 清理残留旧英雄名（大司命/敖隐/镜/少司缘/芈月/姬小满） ----
for old_name in ["大司命", "敖隐", "少司缘", "姬小满"]:
    cnt = src.count(old_name)
    if cnt > 0:
        log.append(f"WARN 残留 {old_name} x{cnt}")

# ---- 6. 第一章：单日最多/主力位置（若含旧英雄名） ----
if "大司命" in src[:3000]:
    rep("主力位置", "主力位置", "ch1-无需改")

# ---- 校验 + 写回 ----
try:
    ast.parse(src)
    syntax = "语法OK"
except SyntaxError as e:
    ls = src.split('\n')
    ctx = "\n".join(f"{j+1}: {ls[j][:100]}" for j in range(max(0, e.lineno-3), min(len(ls), e.lineno+2)))
    syntax = f"语法错误 line {e.lineno}: {e.msg}\n{ctx}"

open(CP, 'w', encoding='utf-8').write(src)
log.append(f"--- 大小 {orig} -> {len(src)}")
log.append(f"--- {syntax}")
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "V5_REPORT.txt"), "w", encoding="utf-8").write("\n".join(log))
print("V5 DONE")
