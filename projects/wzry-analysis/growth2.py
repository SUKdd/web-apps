# -*- coding: utf-8 -*-
"""英雄熟练度曲线 v2（202局口径）：主力五人 + 全英雄首局效应，写入 GROWTH2.txt"""
import json, os
from collections import defaultdict

BASE = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(BASE, 'all_matches.json'), encoding='utf-8'))
det = [r for r in data if r['win'] is not None]
det.sort(key=lambda x: x['iso_time'] or '')

out = []
w = out.append
hero_seq = defaultdict(list)
for r in det:
    h = r.get('hero')
    if h and h not in ('未知', 'null'):
        hero_seq[h].append(r)

w('=== 熟练度曲线 v2（202局口径） ===')
for h in ['影', '东皇太一', '孙权', '朵莉亚', '嫦娥']:
    seq = hero_seq.get(h, [])
    if len(seq) < 8: continue
    n = len(seq); third = max(4, n // 3)
    segs = [seq[:third], seq[third:2*third], seq[2*third:]]
    desc = []
    for k, s in enumerate(segs):
        if not s: continue
        wr = sum(r['win'] for r in s)/len(s)*100
        dd = sum(r['deaths'] or 0 for r in s)/len(s)
        desc.append(f"第{k*third+1}-{k*third+len(s)}局 {wr:.0f}%/死{dd:.1f}")
    w(f"{h}({n}局): " + ' | '.join(desc))

# 东皇教官流内部分段（按4局一桶）
dh = hero_seq.get('东皇太一', [])
coach = dh[12:]  # 教官流阶段（旧12局）
w('')
w('=== 东皇教官流死亡趋势（每4局一桶） ===')
w(', '.join(f"{sum(r['deaths'] or 0 for r in coach[i:i+4])/max(1,len(coach[i:i+4])):.1f}"
            for i in range(0, len(coach), 4)))

# 影的最近10局状态
ying_recent = hero_seq.get('影', [])[-10:]
if ying_recent:
    wr = sum(r['win'] for r in ying_recent)/len(ying_recent)*100
    dd = sum(r['deaths'] or 0 for r in ying_recent)/len(ying_recent)
    w('')
    w(f"影最近10局: {wr:.0f}% 场均死{dd:.1f}")

open(os.path.join(BASE, 'GROWTH2.txt'), 'w', encoding='utf-8').write('\n'.join(out))
print('GROWTH2_DONE')
