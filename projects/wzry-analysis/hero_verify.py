# -*- coding: utf-8 -*-
"""英雄分布核验：写入文件供 Read 读取，绕过终端输出"""
import json
from collections import Counter
import os

BASE = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(BASE, "all_matches.json"), encoding="utf-8"))
c = Counter((r.get("hero") or "未知") for r in data)

lines = []
lines.append(f"总局数: {len(data)}")
wins = sum(1 for r in data if r.get("win") == 1)
losses = sum(1 for r in data if r.get("win") == 0)
lines.append(f"胜: {wins}  负: {losses}  胜率: {wins/len(data)*100:.1f}%")
lines.append("")
lines.append("英雄分布（局数>=2）:")
for h, n in c.most_common():
    if n < 2:
        continue
    rs = [r for r in data if (r.get("hero") or "未知") == h]
    wr = sum(1 for r in rs if r.get("win") == 1) / len(rs) * 100
    k = sum(r.get("kills") or 0 for r in rs) / n
    d = sum(r.get("deaths") or 0 for r in rs) / n
    a = sum(r.get("assists") or 0 for r in rs) / n
    rates = [r["rating"] for r in rs if isinstance(r.get("rating"), (int, float))]
    rt = f"{sum(rates)/len(rates):.2f}" if rates else "-"
    lines.append(f"  {h}: {n}局  胜率{wr:.0f}%  KDA {k:.1f}/{d:.1f}/{a:.1f}  评分{rt}")

unk = [(r["id"], r["datetime"]) for r in data if not r.get("hero") or r.get("hero") in ("未知", "null")]
lines.append("")
lines.append(f"仍为未知的局数: {len(unk)}")
lines.append("未知局 id: " + ", ".join(u[0] for u in unk))

open(os.path.join(BASE, "HERO_VERIFY.txt"), "w", encoding="utf-8").write("\n".join(lines))
print("OK ->", os.path.join(BASE, "HERO_VERIFY.txt"))
