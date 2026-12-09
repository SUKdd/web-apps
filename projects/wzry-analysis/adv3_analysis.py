# -*- coding: utf-8 -*-
"""ADVANCED3：敌方阵容位置完整分析（全量重算）+ 分旬归因 + 教官流收录检查"""
import json, os
from collections import defaultdict

BASE = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(BASE, 'all_matches.json'), encoding='utf-8'))
det = [r for r in data if r['win'] is not None and r.get('enemies')]
det.sort(key=lambda x: x['iso_time'] or '')
out = []
w = out.append

HERO_POS = {}
for h in ['影','云缨','阿古朵','典韦','元流之子','猪八戒','哪吒','元歌','铠','白起','嫦娥']: HERO_POS[h]='打野'
for h in ['孙权','马可波罗','百里守约']: HERO_POS[h]='射手'
for h in ['东皇太一','朵莉亚','大乔','蔡文姬']: HERO_POS[h]='游走'
for h in ['海月','杨玉环','上官婉儿','妲己','貂蝉']: HERO_POS[h]='中路'

# ===== 1. 敌方有无可辨认阵容 + 组合胜率（放宽到≥2） =====
w('=== 1. 敌方阵容位置组合（≥2局，按可识别英雄数分层） ===')
comp = defaultdict(list)
for r in det:
    positions = sorted(set(filter(None, (HERO_POS.get(p.get('hero')) for p in r['enemies'] if p.get('hero')))))
    known = sum(1 for p in r['enemies'] if p.get('hero') and p['hero'] not in ('未知','null'))
    comp[(len(positions), '+'.join(positions) if positions else '全未知', known)].append(r)
rows = sorted(comp.items(), key=lambda x: -len(x[1]))
for (np_, c, kn), rs in rows[:14]:
    if len(rs) < 2: continue
    w(f"  [{kn}人可识别] {c}: {len(rs)}局 胜率{sum(r['win'] for r in rs)/len(rs)*100:.0f}%")

# ===== 2. 分旬状态归因 =====
w('\n=== 2. 分旬状态归因（202局口径） ===')
periods = [
    ('9月3-6日', '09-03', '09-06'), ('9月16-22日', '09-16', '09-22'),
    ('9月23-30日', '09-23', '09-30'), ('10月1-6日', '10-01', '10-06'),
]
for name, a, b in periods:
    rs = [r for r in det if a <= r['date'] <= b]
    if not rs: continue
    n = len(rs); wins = sum(r['win'] for r in rs)
    dd = [r['deaths'] for r in rs if r['deaths'] is not None]
    hs = defaultdict(lambda: [0,0])
    for r in rs:
        h = r.get('hero')
        if h and h not in ('未知','null'): hs[h][0]+=1; hs[h][1]+=r['win']
    top = sorted(hs.items(), key=lambda x:-x[1][0])[:3]
    top_s = '、'.join(f"{h}{s[0]}局{s[1]/s[0]*100:.0f}%" for h,s in top)
    w(f"  {name}: {n}局 {wins}胜（{wins/n*100:.0f}%）场均死{sum(dd)/len(dd):.1f} | 主玩：{top_s}")

# ===== 3. 教官流收录状态 =====
w('\n=== 3. 数据完整性检查 ===')
total = len(data); full = sum(1 for r in data if r.get('detail_available'))
dh = [r for r in data if r.get('hero')=='东皇太一']
w(f"  总对局 {total}（详情完整 {full}）")
w(f"  东皇太一 {len(dh)} 局：旧12局33% + 教官流{len(dh)-12}局{sum(r['win'] for r in dh if r['id']>='m183')}/{len(dh)-12}")
for r in dh[-5:]:
    w(f"    {r['datetime']} {r['result']} {r['kills']}/{r['deaths']}/{r['assists']} KDA{r.get('kda_val')}")

open(os.path.join(BASE, 'ADVANCED3.txt'), 'w', encoding='utf-8').write('\n'.join(out))
print('ADV3_DONE')
