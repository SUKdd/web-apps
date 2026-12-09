# -*- coding: utf-8 -*-
"""合并 hero_fix2 + 生成手册 v3 所需的最终英雄池/MVP/惜败局数据（写入文件供 Read）"""
import json, os
from collections import defaultdict

BASE = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(BASE, "all_matches.json"), encoding="utf-8"))
fix2 = json.load(open(os.path.join(BASE, "json", "hero_fix2.json"), encoding="utf-8"))

for f in fix2:
    for r in data:
        if r["id"] == f["id"]:
            r["hero"] = f["hero"]

json.dump(data, open(os.path.join(BASE, "all_matches.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---- 最终英雄池 ----
hs = defaultdict(lambda: {"n":0,"w":0,"k":0,"d":0,"a":0,"r":0.0,"rn":0})
for r in data:
    h = r.get("hero")
    if not h or h in ("未知","null"): continue
    s = hs[h]; s["n"]+=1; s["w"] += 1 if r["win"]==1 else 0
    if r.get("kills") is not None:
        s["k"]+=r["kills"]; s["d"]+=r["deaths"]; s["a"]+=r["assists"]
    if isinstance(r.get("rating"),(int,float)):
        s["r"]+=r["rating"]; s["rn"]+=1

lines = ["=== 最终英雄池（v3 全量核实后） ==="]
for h,s in sorted(hs.items(), key=lambda x:-x[1]["n"]):
    kda = f"{s['k']/s['n']:.1f}/{s['d']/s['n']:.1f}/{s['a']/s['n']:.1f}" if s['n'] else "-"
    rt = f"{s['r']/s['rn']:.2f}" if s['rn'] else "-"
    lines.append(f"{h}\t{s['n']}局\t{s['w']/s['n']*100:.0f}%\tKDA {kda}\t评分{rt}")

# ---- MVP 全记录（新英雄名） ----
lines.append("")
lines.append("=== MVP 全记录 ===")
for r in sorted(data, key=lambda x: x.get("iso_time") or ""):
    for p in (r.get("allies") or []):
        if p.get("name")=="SKdd" and p.get("badge") and "MVP" in p["badge"]:
            lines.append(f"{r['datetime']}\t{r.get('hero') or '未知'}\t{r['kills']}/{r['deaths']}/{r['assists']}\t评分{r.get('rating')}")

# ---- 死亡最高频 5 局 ----
lines.append("")
lines.append("=== 死亡频率最高 5 局 ===")
dured = [r for r in data if r.get("duration_min") and r.get("kills") is not None]
for r in sorted(dured, key=lambda r: -(r["deaths"]/r["duration_min"]))[:5]:
    lines.append(f"{r['datetime']}\t{r.get('hero') or '未知'}\t{r['deaths']}死/{r['duration_min']}分={r['deaths']/r['duration_min']:.2f} ({'胜' if r['win'] else '负'})")

# ---- 惜败局清单（新英雄名） ----
def score_diff(r):
    s = r.get("score")
    if not s or ":" not in str(s): return None
    import re
    m = re.match(r"(\d+):(\d+)", str(s))
    return int(m.group(1)) - int(m.group(2)) if m else None
lines.append("")
lines.append("=== 惜败局清单（击杀差-1~-5） ===")
for r in data:
    if r["win"]==0 and score_diff(r) is not None and -5 <= score_diff(r) < 0:
        lines.append(f"{r['datetime']}\t{r.get('hero') or '未知'}\t{r['kills']}/{r['deaths']}/{r['assists']}\t评分{r.get('rating')}")

# ---- 最高/最低分 ----
rated = [r for r in data if isinstance(r.get("rating"),(int,float))]
best = max(rated, key=lambda x: x["rating"]); worst = min(rated, key=lambda x: x["rating"])
lines.append("")
lines.append(f"最高分: {best['rating']}（{best['datetime']} {best.get('hero')} {best['kills']}/{best['deaths']}/{best['assists']}）")
lines.append(f"最低分: {worst['rating']}（{worst['datetime']} {worst.get('hero')} {worst['kills']}/{worst['deaths']}/{worst['assists']}）")

unk = [r["id"] for r in data if not r.get("hero") or r.get("hero") in ("未知","null")]
lines.append("")
lines.append(f"仍未知: {len(unk)} 局 -> {unk}")

open(os.path.join(BASE, "HERO_FINAL.txt"), "w", encoding="utf-8").write("\n".join(lines))
print("OK")
