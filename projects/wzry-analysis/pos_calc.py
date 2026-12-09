位置数据存疑，改用最简方式直接从 all_matches.json 重算：

import json
from collections import defaultdict
data = json.load(open("all_matches.json", encoding="utf-8"))

POS_HERO = {
    "打野": ["影", "云缨", "阿古朵", "典韦", "铠", "元流之子", "猪八戒", "哪吒", "海月", "嫦娥"],
    "射手": ["孙权", "马可波罗", "百里守约"],
    "游走": ["东皇太一", "朵莉亚", "大乔", "蔡文姬", "杨玉环", "上官婉儿"],
    "中路": ["妲己", "貂蝉", "元歌", "海月"],
}
# 一个英雄只归一个位置（按主要定位），重复时取先定义的
pos_map = {}
for pos, hs in POS_HERO.items():
    for h in hs:
        pos_map.setdefault(h, pos)

pos = defaultdict(list)
unknown = []
for r in data:
    h = r.get("hero")
    if not h or h in ("未知", "null"):
        unknown.append(r)
        continue
    p = pos_map.get(h)
    if p is None:
        unknown.append(r)
        continue
    pos[p].append(r)

out = ["位置\t局数\t胜率\t场均K/D/A\t场均评分"]
for p in ["打野", "射手", "游走", "中路"]:
    rs = pos.get(p, [])
    if not rs:
        out.append(f"{p}\t0局\t-\t-\t-")
        continue
    n = len(rs)
    wr = sum(1 for r in rs if r["win"] == 1) / n * 100
    det = [r for r in rs if r.get("kills") is not None]
    if det:
        k = sum(r["kills"] for r in det) / len(det)
        d = sum(r["deaths"] for r in det) / len(det)
        a = sum(r["assists"] for r in det) / len(det)
        kda = f"{k:.1f}/{d:.1f}/{a:.1f}"
    else:
        kda = "-"
    rates = [r["rating"] for r in det if isinstance(r.get("rating"), (int, float))]
    rt = f"{sum(rates)/len(rates):.2f}" if rates else "-"
    out.append(f"{p}\t{n}局\t{wr:.0f}%\t{kda}\t{rt}")

out.append(f"未知\t{len(unknown)}局")

open("POS_FINAL.txt", "w", encoding="utf-8").write("\n".join(out))
print("WROTE POS_FINAL.txt")
