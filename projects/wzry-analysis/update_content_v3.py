# -*- coding: utf-8 -*-
"""用修正后的英雄数据重写 content.py 的相关章节，生成手册 v3"""
import json, re, os, ast

BASE = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(BASE, "all_matches.json"), encoding="utf-8"))
desk = r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop"
d = os.path.join(desk, [x for x in os.listdir(desk) if "20026" in x][0])
CP = os.path.join(d, "_review_build", "content.py")
src = open(CP, encoding="utf-8").read()

# ---------- 1. 第一章：最高单局修正 ----------
src = src.replace('["最高单局", "13.6 分（敖隐 16/2/16）"]', '["最高单局", "13.6 分（孙权 16/2/16）"]')
src = src.replace('"最高单局", "13.6 分（敖隐 16/2/16）"', '"最高单局", "13.6 分（孙权 16/2/16）"')

# ---------- 2. 第三章：死亡最高频局（动态生成） ----------
det = [r for r in data if r.get("duration_min") and r.get("kills") is not None]
worst = sorted(det, key=lambda r: -(r["deaths"] / r["duration_min"]))[:4]
worst_txt = "、".join(
    f"{(r.get('hero') or '未知')} {r['deaths']} 死/{r['duration_min']} 分（{r['deaths']/r['duration_min']:.2f} 次/分）"
    for r in worst)
src = re.sub(r"死亡频率最高的局：[^。]+。", f"死亡频率最高的局：{worst_txt}。共同特征：**用非熟练英雄时死亡爆炸**——英雄池铺得太开，肌肉记忆跟不上。", src)

# 东皇太一专项（替换原大司命专项）
dh = [r for r in data if r.get("hero") == "东皇太一" and r.get("kills") is not None]
dh_w = [r for r in dh if r["win"] == 1]; dh_l = [r for r in dh if r["win"] == 0]
def avg(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs)/len(xs) if xs else 0
old_ds = re.search(r"\(# 6\. 本命英雄大司命专项.*?w\(\)\n", src, re.S)
# content.py 里是 ("6. 本命英雄大司命专项（27局44%）", [...]) 块
new_ds = f'''("东皇太一专项（12 局 33%，全英雄池最差主力）", [
  "经逐局头像核实，原记录中的「大司命」实为东皇太一与影的混合。东皇太一真实数据：12 局仅 **33% 胜率**，场均 **2.3/7.7/5.5**、评分 5.92——场均死亡 7.7 是全部英雄里最高的。",
  f"败局 {len(dh_l)} 局场均死 {avg([r['deaths'] for r in dh_l]):.1f}。东皇的问题：法装流成型太慢（时之预言第 5 件），而你用他的局平均 15 分钟就结束了——**装备还没成型比赛已输**。",
  "建议：要么改全坦克装（救赎之翼/不祥征兆/魔女斗篷，大招吸人换命），要么彻底放弃这个英雄——数据不支持继续使用。",
 ]),'''
src = re.sub(r'\("大司命专项（27局44%）".*?\]\),', new_ds, src, flags=re.S)

# ---------- 3. 第四章：敖隐→孙权 ----------
src = src.replace('("敖隐（射手）标准出装"', '("孙权（射手，16 局 62%）标准出装"')
src = src.replace('"13.6 分的 MVP 局（16/2/16）与 8.5 分局出装一致，说明攻速暴击流已熟练。负局 m161（2/3/1）装备只出到穿云弓+匕首——7 分钟被推平，问题在前期生存（1/7/1 的对线），不在出装。",',
                  '"16/2/16（13.6 分全场 MVP）与 12/11/4（8.5 分）出装完全一致，攻速暴击流已熟练。**孙权是你隐藏的上分神器：16 局 62% 胜率、场均 5.3 杀全英雄最高。**负局 m161（2/3/1）装备只出到穿云弓+匕首——7 分钟被推平，问题在前期生存，不在出装。",')
src = src.replace('("大司命（法系流）"', '("东皇太一（法系流，12 局 33%）"')
src = src.replace('"法装大司命成型慢（时之预言第 5 件），而你的大司命败局平均 15 分钟就结束了——**装备还没成型比赛已输**。建议：要么改半肉流提前参团，要么换回更熟练的英雄。",',
                  '"法装东皇成型慢（时之预言第 5 件），而你的东皇局平均 15 分钟就结束了——**装备还没成型比赛已输**。场均死 7.7 全池最高。建议：要么改全坦克装提前参团，要么放弃。",')
src = src.replace('"影 / 敖隐 / 朵莉亚三套主力出装已稳定，保持即可。"', '"影 / 孙权 / 朵莉亚三套主力出装已稳定，保持即可。"')

# ---------- 4. 第五章：英雄池表重写 ----------
old_pool = re.search(r'w\("\| 英雄 \| 局数.*?w\(\)', src, re.S)  # analyze 版本不在 content.py
# content.py 里的英雄池表（第五章）
new_pool = '''("修正后的英雄池（79+16+12 局覆盖 59%）", [
  ("table", ["英雄", "局数", "胜率", "场均KDA", "场均评分", "定位"], [
   ["**影**", "79", "**57%**", "3.4/5.6/4.9", "6.60", "打野（绝对本命）"],
   ["**孙权**", "16", "**62%**", "5.3/6.4/6.1", "7.31", "射手（隐藏上分神器）"],
   ["东皇太一", "12", "**33%**", "2.3/7.7/5.5", "5.92", "游走（最差主力，建议弃用）"],
   ["朵莉亚", "11", "55%", "1.4/4.6/14.4", "7.96", "游走（稳定辅助）"],
   ["嫦娥", "10", "60%", "2.4/6.3/6.2", "7.13", "中路"],
   ["云缨", "6", "50%", "1.8/6.5/5.0", "4.82", "打野/对抗"],
   ["大乔", "3", "0%", "6.7/10.0/6.3", "7.47", "游走（3局全败）"],
  ]),
  "**重大修正说明**：经三轮逐局头像核实（对照官方 133 英雄头像库），此前的「大司命/镜/敖隐/少司缘/芈月/姬小满」标签全部为误判——真实构成是影（79 局）、孙权（16 局）、东皇太一（12 局）。你的英雄池远比初版数据集中：影一个英雄就占了 44% 的对局。",
 ]),'''
src = re.sub(r'\("位置胜率", \[.*?\]\),', '("位置胜率", [\n  保留原位\n ]),', src, count=1, flags=re.S)  # 占位防误替换
# 直接替换英雄池小节
src = re.sub(r'\("核实结论", \[.*?\]\),', new_pool, src, flags=re.S)

# ---------- 5. MVP_LIST 重写（动态生成） ----------
mvp_rows = []
for r in data:
    for p in (r.get("allies") or []):
        if p.get("name") == "SKdd" and p.get("badge") and "MVP" in p["badge"]:
            mvp_rows.append([r["datetime"], r.get("hero") or "未知",
                             f"{r['kills']}/{r['deaths']}/{r['assists']}",
                             str(r.get("rating")), (p.get("badge") or "")])
mvp_py = "MVP_LIST = [\n" + "".join(f' ("{a}", "{b}", "{c}", "{d}", "{e}"),\n' for a,b,c,d,e in mvp_rows) + "]"
src = re.sub(r'MVP_LIST = \[.*?\]', mvp_py, src, flags=re.S)

# ---------- 6. 惜败局清单重写（动态生成） ----------
def score_diff(r):
    s = r.get("score")
    if not s or ":" not in str(s): return None
    m = re.match(r"(\d+):(\d+)", str(s))
    return int(m.group(1)) - int(m.group(2)) if m else None
close = [r for r in data if r["win"] == 0 and score_diff(r) is not None and -5 <= score_diff(r) < 0]
rows10 = []
for r in close:
    kda = f"{r['kills']}/{r['deaths']}/{r['assists']}" if r.get("kills") is not None else "-"
    rt = str(r.get("rating")) if isinstance(r.get("rating"), (int, float)) else "-"
    rows10.append([r["datetime"], r.get("hero") or "未知", kda, rt])
list10 = "清单", None, None
new10 = '''("清单", [
  ("table", ["时间", "英雄", "KDA", "评分"], ''' + json.dumps(rows10, ensure_ascii=False) + '''),
  "共同点：大多数局死亡≤6——这些局不是你崩了，是团队中后期决策（开团时机/大龙取舍/兵线处理）输给了对面。建议每局看完回放后，只记一句话总结写进备忘录。",
 ]),'''
src = re.sub(r'\("清单", \[\n  \("table", \["时间", "英雄", "KDA", "评分", " likely 转折点"\],.*?\]\),', new10, src, flags=re.S)

# ---------- 7. 前言与附录C的英雄说明更新 ----------
src = src.replace("影与镜存在混淆（25 局出装抽样已逐局核实并修正主要结论）",
                  "英雄识别经三轮逐局核实全面修正（影/镜/大司命/敖隐/少司缘/芈月/姬小满七组混淆，对照官方 133 英雄头像库）")

open(CP, "w", encoding="utf-8").write(src)
ast.parse(src)
print("content.py v3 更新完成，语法通过")
