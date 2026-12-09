# -*- coding: utf-8 -*-
"""追加 16 局新战绩（10-04 17:06 ~ 10-05 16:42）+ 东皇前后对比，写入 NEW_ADD.txt"""
import json, os
from collections import defaultdict

BASE = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(BASE, 'all_matches.json'), encoding='utf-8'))
exist_ids = {r['id'] for r in data}

NEW = [
 ("m183","10-04 17:06","排位赛","五排","胜利","影","1/2/2"),
 ("m184","10-04 18:49","排位赛","","胜利","东皇太一","1/5/9"),
 ("m185","10-04 19:15","排位赛","","失败","东皇太一","2/9/4"),
 ("m186","10-04 22:19","排位赛","","失败","东皇太一","1/6/1"),
 ("m187","10-04 22:30","排位赛","","胜利","东皇太一","2/5/4"),
 ("m188","10-05 09:53","排位赛","","失败","东皇太一","2/3/2"),
 ("m189","10-05 10:07","排位赛","","失败","孙尚香","3/4/4"),
 ("m190","10-05 10:28","排位赛","","胜利","东皇太一","3/6/5"),
 ("m191","10-05 10:46","排位赛","","胜利","东皇太一","5/9/9"),
 ("m192","10-05 12:24","排位赛","","胜利","东皇太一","2/6/9"),
 ("m193","10-05 12:39","排位赛","","失败","东皇太一","3/6/1"),
 ("m194","10-05 12:57","排位赛","","胜利","影","8/2/3"),
 ("m195","10-05 14:15","排位赛","","胜利","东皇太一","4/3/2"),
 ("m196","10-05 15:36","排位赛","","胜利","东皇太一","2/14/9"),
 ("m197","10-05 16:27","排位赛","","胜利","铠","1/4/9"),
 ("m198","10-05 16:42","排位赛","","失败","东皇太一","2/10/1"),
]
TAG = {"m184":"躺赢局","m188":"尽力局 MVP","m191":"实力局","m192":"躺赢局","m194":"实力局 铜牌对抗路 MVP","m195":"实力局","m196":"伯仲局（7.0分 果实掠夺者打野位）"}

added = 0
for rid, dt, mode, party, result, hero, kda in NEW:
    if rid in exist_ids: continue
    k, d_, a = map(int, kda.split('/'))
    data.append({
        "id": rid, "datetime": dt, "iso_time": f"2026-{dt[:2]}-{dt[3:5]} {dt[6:]}",
        "date": f"2026-{dt[:2]}-{dt[3:5]}", "weekday": None,
        "hour": int(dt[6:8]), "mode": mode, "party": party or "单排",
        "result": result, "win": 1 if result=="胜利" else 0,
        "score": None, "duration_min": None, "economy": None,
        "hero": hero, "kills": k, "deaths": d_, "assists": a,
        "kda_val": round((k+a)/max(1,d_),2), "rating": None, "bans": [],
        "allies": [], "enemies": [],
        "notes": "ADB列表页读取（10-05新增，TAG:" + TAG.get(rid,'') + "）；东皇为教官流打野位实战",
        "detail_available": False,
    })
    added += 1

json.dump(data, open(os.path.join(BASE,'all_matches.json'),'w',encoding='utf-8'), ensure_ascii=False, indent=1)

# ===== 东皇前后对比 =====
out = []
w = out.append
old = [r for r in data if r.get('hero')=='东皇太一' and r['id'].startswith('m0') and int(r['id'][1:4])<=198 and r['id'] <= 'm182']
new_dh = [r for r in data if r.get('hero')=='东皇太一' and r['id'] >= 'm183']
def stat(rs):
    n=len(rs); wins=sum(r['win'] for r in rs)
    return f"{n}局 {wins}胜{n-wins}负（{wins/n*100:.0f}%），场均 K{sum(r['kills'] for r in rs)/n:.1f}/D{sum(r['deaths'] for r in rs)/n:.1f}/A{sum(r['assists'] for r in rs)/n:.1f}"
w("=== 东皇太一 新旧对比（教官流打野位 vs 旧法装游走位） ===")
w(f"旧玩法（10-03 前，游走位法装混搭）: {stat(old)}")
w(f"新玩法（10-04 17:06 起，打野位+圣杯）: {stat(new_dh)}")
d5 = [r for r in new_dh if r['datetime'].startswith('10-05')]
w(f"  其中 10-05 当天: {stat(d5)}")
# KDA>3 检验
kda3 = [r for r in new_dh if r['kda_val'] and r['kda_val']>3]
w(f"  新东皇 KDA>3 的局: {len(kda3)}局 全胜{sum(r['win'] for r in kda3)}（第三章仪表盘规则验证）")
kda3_old = [r for r in old if r['kda_val'] and r['kda_val']>3]
w(f"  旧东皇 KDA>3 的局: {len(kda3_old)}局 胜{sum(r['win'] for r in kda3_old)}")
# 全量更新
total = len(data); wins_all = sum(r['win'] for r in data if r['win'] is not None)
w(f"\n=== 总量更新 ===\n总对局 {total}，{wins_all}胜{total-wins_all-wins_all//0 if False else ''}，胜率 {wins_all/total*100:.1f}%")

open(os.path.join(BASE,'NEW_ADD.txt'),'w',encoding='utf-8').write('\n'.join(out))
print('ADDED', added, '| TOTAL', len(data))
