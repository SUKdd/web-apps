# -*- coding: utf-8 -*-
"""v11：把 counter_guide.json 的 14 英雄克制攻略合并进手册附录 G"""
import os, ast, json

desk = r'C:\Users\SKDD.I5-14600KF-SKDD\Desktop'
d = os.path.join(desk, [x for x in os.listdir(desk) if '20026' in x][0])
CP = os.path.join(d, '_review_build', 'content.py')
BASE = r'C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\matches'

guide = json.load(open(os.path.join(BASE, 'json', 'counter_guide.json'), encoding='utf-8'))
src = open(CP, encoding='utf-8').read()

# 按 threat 排序：极高 → 高 → 中
order = {'极高': 0, '高': 1, '中': 2, '低': 3}
guide.sort(key=lambda g: (order.get(g.get('threat_level', '中'), 2), g.get('enemy', '')))

blocks = []
for g in guide:
    enemy = g.get('enemy', '?')
    threat = g.get('threat_level', '')
    data_s = g.get('my_lose_data', '')
    tactics = g.get('play_tactics') or []
    b = [f"**对位数据**：{data_s}。",
         f"**克制原理**：{g.get('why_counter','')}",
         f"**禁选建议**：{g.get('ban_priority','')}",
         f"**选人调整**：{g.get('pick_adjust','')}",
         f"**出装调整**：{g.get('build_adjust','')}"]
    if tactics:
        b.append(("list", tactics))
    if g.get('key_timing'):
        b.append(f"**关键时间窗**：{g.get('key_timing')}")
    threat_mark = '🔴' if threat == '极高' else ('🟠' if threat == '高' else '🟡')
    blocks.append((f"{threat_mark} {enemy}（威胁{threat}）", b))

apG_add = ''' ("克制英雄应对攻略（14 英雄，数据+机制双驱动）", [
  "以下 14 个英雄是 197 局数据中被验证克制你的对位（败率≥75% 或高频负对位）。攻略由数据败因 + 技能机制共同生成，按威胁等级排序。",
''' + ''.join('  ' + repr(b) + ',\n' for b in blocks) + ' ]),'

# 插入到 apG 块的末尾（apG 的 ]), 之前）
i_apG = src.find('("apG", "附录 G · 赛前检查卡（可打印贴墙）", [')
i_next = src.find('\n]),', i_apG)   # apG 的闭合
assert i_apG > 0 and i_next > i_apG, "apG 定位失败"
src = src[:i_next] + '\n' + apG_add + src[i_next:]
# 更新 apG 标题
src = src.replace('("apG", "附录 G · 赛前检查卡（可打印贴墙）", [',
                  '("apG", "附录 G · 赛前检查卡 + 克制英雄应对攻略", [', 1)

open(CP, 'w', encoding='utf-8').write(src)
try:
    ast.parse(src)
    print(f"合并成功：{len(guide)} 英雄攻略进附录 G，语法 OK，大小 {len(src)}")
except SyntaxError as e:
    ls = src.split('\n')
    print(f"语法错误 line {e.lineno}: {e.msg}")
    for j in range(max(0,e.lineno-3), min(len(ls), e.lineno+2)):
        print(f"{j+1}: {ls[j][:110]}")
