# -*- coding: utf-8 -*-
"""追加 5 局最新东皇战绩（m199-m203）+ 教官流追踪更新 → NEW_ADD2.txt"""
import json, os
from collections import defaultdict

BASE = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(BASE, 'all_matches.json'), encoding='utf-8'))

NEW = [
 ("m199", "10-05 22:18", "排位赛", "", "胜利", "东皇太一", "2/8/3"),
 ("m200", "10-05 22:34", "排位赛", "", "失败", "东皇太一", "2/8/7"),
 ("m201", "10-06 09:16", "排位赛", "", "胜利", "东皇太一", "4/5/5"),
 ("m202", "10-06 09:34", "排位赛", "", "胜利", "东皇太一", "1/8/5"),
 ("m203", "10-06 10:19", "排位赛", "", "失败", "东皇太一", "1/6/3"),
]
TAG = {"m201": "上午局", "m202": "上午局", "m203": "上午局", "m199": "深夜局", "m200": "深夜局"}

exist = {r['id'] for r in data}
added = 0
for rid, dt, mode, party, result, hero, kda in NEW:
    if rid in exist: continue
    k, d_, a = map(int, kda.split('/'))
    data.append({
        "id": rid, "datetime": dt, "iso_time": f"2026-{dt[:2]}-{dt[3:5]} {dt[6:]}",
        "date": f"2026-{dt[:2]}-{dt[3:5]}", "weekday": None, "hour": int(dt[6:8]),
        "mode": mode, "party": party or "单排", "result": result,
        "win": 1 if result == "胜利" else 0, "score": None, "duration_min": None,
        "economy": None, "hero": hero, "kills": k, "deaths": d_, "assists": a,
        "kda_val": round((k+a)/max(1, d_), 2), "rating": None, "bans": [],
        "allies": [], "enemies": [],
        "notes": "ADB列表页读取（教官流追踪，" + TAG.get(rid, '') + "）",
        "detail_available": False,
    })
    added += 1

json.dump(data, open(os.path.join(BASE, 'all_matches.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ===== 教官流追踪报告 =====
out = []
w = out.append
all_dh = sorted([r for r in data if r.get('hero') == '东皇太一' and r.get('kills') is not None],
                key=lambda x: x['iso_time'])
old = [r for r in all_dh if r['id'] < 'm183']
coach = [r for r in all_dh if r['id'] >= 'm183']

def st(rs):
    n = len(rs); wins = sum(r['win'] for r in rs)
    return f"{n}局 {wins}胜{n-wins}负（{wins/n*100:.0f}%）场均 K{sum(r['kills'] for r in rs)/n:.1f}/D{sum(r['deaths'] for r in rs)/n:.1f}/A{sum(r['assists'] for r in rs)/n:.1f}"

w("=== 东皇教官流追踪（10-06 更新） ===")
w(f"旧法装游走位: {st(old)}")
w(f"教官流打野累计: {st(coach)}")
# 按日细分
byday = defaultdict(list)
for r in coach: byday[r['date']].append(r)
for d in sorted(byday):
    w(f"  {d}: {st(byday[d])}")
# 时段细分
night = [r for r in coach if r['hour'] >= 22 or r['hour'] < 8]
day = [r for r in coach if r not in night]
w(f"  深夜档(22点后): {st(night)}")
w(f"  白天档: {st(day)}")
# 死亡趋势（按累计顺序每4局一桶）
w("  死亡趋势（每4局一桶）: " + ', '.join(
    f"{sum(r['deaths'] for r in coach[i:i+4])/len(coach[i:i+4]):.1f}" for i in range(0, len(coach), 4)))

tot = len(data); w_all = sum(1 for r in data if r['win'] == 1)
w(f"\n=== 全库 ===\n{tot} 局，{w_all} 胜（{w_all/tot*100:.1f}%）")

open(os.path.join(BASE, 'NEW_ADD2.txt'), 'w', encoding='utf-8').write('\n'.join(out))
print(f'ADDED {added} | TOTAL {len(data)}')
