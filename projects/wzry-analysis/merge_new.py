# -*- coding: utf-8 -*-
"""合并 new_batch.json 到 all_matches.json（m196 用人工验证数据补），刷新分析"""
import json, os
from collections import defaultdict

BASE = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(BASE, 'all_matches.json'), encoding='utf-8'))
nb = json.load(open(os.path.join(BASE, 'json', 'new_batch.json'), encoding='utf-8'))

by_id = {r['id']: r for r in data}

# m196 人工验证数据（此前点进详情页确认）
MANUAL_196 = {
    'rating': 7.0, 'duration_min': 19, 'score': '30:26', 'economy': '63.4K:60K',
    'notes': '10-05 15:36 东皇教官流打野位实战（7.0分 果实掠夺者）；出装：抵抗之靴/时之预言/圣杯/痛苦面具/不祥征兆/博学者之怒；我方前3：SKdd 2/14/9 7.0、风流二少，10/10/6 8.1、`^lian)/ 7/1/4 7.2',
}

applied = 0
for item in nb:
    rid = item.get('id')
    if rid not in by_id: continue
    r = by_id[rid]
    if rid == 'm196':
        r.update(MANUAL_196); r['detail_available'] = True
        applied += 1; continue
    kda = item.get('kda') or ''
    import re
    m = re.match(r'(\d+)\s*/\s*(\d+)\s*/\s*(\d+)', str(kda))
    if m:
        r['kills'], r['deaths'], r['assists'] = int(m.group(1)), int(m.group(2)), int(m.group(3))
        r['kda_val'] = round((r['kills']+r['assists'])/max(1, r['deaths']), 2)
    r['rating'] = item.get('rating')
    dur = item.get('duration')
    if isinstance(dur, str):
        dm = re.search(r'(\d+)', dur)
        r['duration_min'] = int(dm.group(1)) if dm else None
    elif isinstance(dur, (int, float)):
        r['duration_min'] = int(dur)
    r['score'] = item.get('score')
    r['economy'] = item.get('economy')
    r['allies'] = item.get('allies') or []
    r['enemies'] = item.get('enemies') or []
    if item.get('hero') and item.get('hero') not in ('未知','null'):
        r['hero'] = item['hero']
    r['detail_available'] = r.get('rating') is not None
    extra = item.get('notes') or ''
    if extra:
        r['notes'] = (r.get('notes') or '') + ' | ' + extra[:80]
    applied += 1

json.dump(data, open(os.path.join(BASE,'all_matches.json'),'w',encoding='utf-8'), ensure_ascii=False, indent=1)
full = sum(1 for r in data if r.get('detail_available'))
print(f'MERGED {applied}/16 | 全库 {len(data)} 局，有详情 {full} 局')

# 东皇最终对比（197局口径）
dh_old = [r for r in data if r.get('hero')=='东皇太一' and r['id'] < 'm183']
dh_new = [r for r in data if r.get('hero')=='东皇太一' and r['id'] >= 'm183']
def st(rs):
    n=len(rs); wins=sum(r['win'] for r in rs)
    return f"{n}局 {wins}胜{n-wins}负 ({wins/n*100:.0f}%) 场均死{sum(r['deaths'] for r in rs)/n:.1f}"
print('旧东皇:', st(dh_old))
print('新东皇:', st(dh_new))
d5 = [r for r in dh_new if r['datetime'].startswith('10-05')]
print('10-05当天:', st(d5))
tot = len(data); w_all = sum(1 for r in data if r['win']==1)
print(f'全库: {tot}局 {w_all}胜 胜率{w_all/tot*100:.1f}%')
