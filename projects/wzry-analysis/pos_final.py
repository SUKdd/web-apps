# -*- coding: utf-8 -*-
"""v3 最终版：修正英雄名后的位置胜率 + 手册所需全部数据，写入 POS_FINAL.txt"""
import json, os, re
from collections import defaultdict

BASE = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(BASE, "all_matches.json"), encoding="utf-8"))

POS_MAP = {
    "打野": {"影", "云缨", "阿古朵", "典韦", "元流之子", "猪八戒", "哪吒", "元歌", "铠", "白起"},
    "射手": {"孙权", "马可波罗", "百里守约"},
    "游走": {"东皇太一", "朵莉亚", "大乔", "蔡文姬"},
    "中路": {"嫦娥", "海月", "上官婉儿", "杨玉环", "妲己", "貂蝉"},
}
hero2pos = {}
for pos, hs in POS_MAP.items():
    for h in hs:
        hero2pos[h] = pos

pos_stats = defaultdict(list)
unassigned = []
for r in data:
    h = r.get("hero")
    if not h or h in ("未知", "null"):
        unassigned.append(r); continue
    p = hero2pos.get(h)
    if p:
        pos_stats[p].append(r)
    else:
        unassigned.append(r)

def avg(xs, k):
    xs = [x[k] for x in xs if isinstance(x.get(k), (int, float))]
    return sum(xs)/len(xs) if xs else None

def rt(xs):
    xs = [x["rating"] for x in xs if isinstance(x.get("rating"), (int, float))]
    return sum(xs)/len(xs) if xs else None

out = []
w = out.append
w("=== v3 位置胜率（英雄名全量核实后） ===")
for p in ["打野", "射手", "游走", "中路"]:
    rs = pos_stats.get(p, [])
    if not rs: continue
    n = len(rs); wins = sum(1 for r in rs if r["win"]==1)
    w(f"{p}\t{n}局\t{wins/n*100:.0f}%\tKDA {avg(rs,'kills'):.1f}/{avg(rs,'deaths'):.1f}/{avg(rs,'assists'):.1f}\t评分{rt(rs):.2f}")
w(f"未知位置\t{len(unassigned)}局")

# 影的分路细分（影可能打过野/对抗）
ying = [r for r in data if r.get("hero")=="影"]
w("")
w(f"影 {len(ying)} 局（全部按打野位计）")

# 东皇+朵莉亚 游走合计
yw = pos_stats.get("游走", [])
w(f"游走合计 {len(yw)} 局 胜率 {sum(1 for r in yw if r['win']==1)/len(yw)*100:.0f}%")

# ---- 英雄池表（手册第五章用，局数>=2） ----
from collections import defaultdict as _dd
hstats = _dd(lambda: {"n":0,"w":0,"k":0,"d":0,"a":0,"r":0.0,"rn":0})
for r in data:
    h = r.get("hero")
    if not h or h in ("未知","null"): continue
    s = hstats[h]; s["n"]+=1; s["w"] += 1 if r["win"]==1 else 0
    if r.get("kills") is not None:
        s["k"]+=r["kills"]; s["d"]+=r["deaths"]; s["a"]+=r["assists"]
    if isinstance(r.get("rating"),(int,float)):
        s["r"]+=r["rating"]; s["rn"]+=1
w("")
w("=== 英雄池表（局数>=2） ===")
for h, s in sorted(hstats.items(), key=lambda x: -x[1]["n"]):
    if s["n"] < 2: continue
    kda = f"{s['k']/s['n']:.1f}/{s['d']/s['n']:.1f}/{s['a']/s['n']:.1f}" if s['n'] else "-"
    rtc = f"{s['r']/s['rn']:.2f}" if s["rn"] else "-"
    w(f"{h}\t{s['n']}局\t{s['w']/s['n']*100:.0f}%\t{kda}\t{rtc}")

# ---- 单局英雄（局数=1） ----
singles = [(h, s) for h, s in hstats.items() if s["n"] == 1]
w("")
w("=== 单局英雄 ===")
w(", ".join(f"{h}({'胜' if s['w'] else '负'})" for h, s in singles))

# ---- MVP 全记录（v3） ----
w("")
w("=== MVP 全记录（v3） ===")
for r in sorted([r for r in data if any(p.get("name")=="SKdd" and "MVP" in (p.get("badge") or "") for p in (r.get("allies") or []))], key=lambda x: x.get("iso_time") or ""):
    for p in (r.get("allies") or []):
        if p.get("name")=="SKdd" and "MVP" in (p.get("badge") or ""):
            w(f"{r['datetime']}\t{r.get('hero') or '未知'}\t{r['kills']}/{r['deaths']}/{r['assists']}\t{r.get('rating')}")

# ---- 死亡最高频 5 局（v3） ----
w("")
w("=== 死亡频率最高 5 局（v3） ===")
dured = [r for r in data if r.get("duration_min") and r.get("kills") is not None]
for r in sorted(dured, key=lambda r: -(r["deaths"]/r["duration_min"]))[:5]:
    w(f"{r['datetime']}\t{r.get('hero') or '未知'}\t{r['deaths']}死/{r['duration_min']}分={r['deaths']/r['duration_min']:.2f} ({'胜' if r['win'] else '负'})")

# ---- 惜败局 13 局（v3） ----
w("")
w("=== 惜败局清单（v3） ===")
for r in data:
    sd = score_diff = None
    s = r.get("score")
    if s and ":" in str(s):
        m = re.match(r"(\d+):(\d+)", str(s))
        if m: sd = int(m.group(1)) - int(m.group(2))
    if r["win"]==0 and sd is not None and -5 <= sd < 0:
        w(f"{r['datetime']}\t{r.get('hero') or '未知'}\t{r['kills']}/{r['deaths']}/{r['assists']}\t{r.get('rating')}")

# ---- 最高/最低分 ----
rated = [r for r in data if isinstance(r.get("rating"), (int, float))]
b = max(rated, key=lambda x: x["rating"]); lo = min(rated, key=lambda x: x["rating"])
w("")
w(f"最高分: {b['rating']}（{b['datetime']} {b.get('hero')} {b['kills']}/{b['deaths']}/{b['assists']}）")
w(f"最低分: {lo['rating']}（{lo['datetime']} {lo.get('hero')} {lo['kills']}/{lo['deaths']}/{lo['assists']}）")

open(os.path.join(BASE, "POS_FINAL.txt"), "w", encoding="utf-8").write("\n".join(out))
print("OK")
