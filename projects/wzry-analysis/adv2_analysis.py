# -*- coding: utf-8 -*-
"""ADVANCED2：敌方阵容组合 / 我方阵容 / MVP特征 / 教官流敌情 / 组队×时段交叉"""
import json, os, re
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

def pos_of(h):
    return HERO_POS.get(h)

# ===== 1. 敌方阵容位置组合 vs 我方胜率 =====
w('=== 1. 敌方阵容位置组合（出现≥3次） ===')
comp = defaultdict(list)
for r in det:
    positions = sorted(set(filter(None, (pos_of(p.get('hero')) for p in r['enemies'] if p.get('hero')))))
    if len(positions) >= 3:
        comp['+'.join(positions)].append(r)
rows = sorted(comp.items(), key=lambda x: -len(x[1]))
for c, rs in rows[:10]:
    if len(rs) < 3: continue
    w(f"  {c}: {len(rs)}局 胜率{sum(r['win'] for r in rs)/len(rs)*100:.0f}%")

# ===== 2. 我方有无法师/有无射手的胜率 =====
w('\n=== 2. 我方阵容特征 ===')
for feat_name, check in [
    ('我方含嫦娥（自己玩）', lambda r: (r.get('hero')=='嫦娥')),
    ('我方含孙权（自己玩）', lambda r: (r.get('hero')=='孙权')),
    ('神秘胖仔·同队', lambda r: any(p.get('name')=='神秘胖仔·' for p in (r.get('allies') or []))),
    ('漩衍同队', lambda r: any(p.get('name')=='漩衍' for p in (r.get('allies') or []))),
]:
    rs = [r for r in det if check(r)]
    if rs:
        w(f"  {feat_name}: {len(rs)}局 胜率{sum(r['win'] for r in rs)/len(rs)*100:.0f}%")

# ===== 3. MVP 局特征对比 =====
w('\n=== 3. MVP 局（12次）特征 vs 全库均值 ===')
mvp = [r for r in det if any(p.get('name')=='SKdd' and 'MVP' in (p.get('badge') or '') for p in (r.get('allies') or []))]
def aavg(xs, k):
    xs = [x[k] for x in xs if isinstance(x.get(k), (int,float))]
    return sum(xs)/len(xs) if xs else 0
w(f"  MVP局: 时长{aavg(mvp,'duration_min'):.0f}分 死{aavg(mvp,'deaths'):.1f} 评分{aavg(mvp,'rating'):.2f}")
w(f"  全库: 时长{aavg(det,'duration_min'):.0f}分 死{aavg(det,'deaths'):.1f} 评分{aavg(det,'rating'):.2f}")
mvp_heroes = defaultdict(int)
for r in mvp: mvp_heroes[r.get('hero') or '未知'] += 1
w(f"  MVP英雄分布: {dict(mvp_heroes)}")
mvp_modes = defaultdict(int)
for r in mvp: mvp_modes[r.get('mode')] += 1
w(f"  MVP模式: {dict(mvp_modes)}")

# ===== 4. 教官流 12 局敌情 =====
w('\n=== 4. 新东皇（教官流打野 12 局）敌情 ===')
dh_new = [r for r in det if r.get('hero')=='东皇太一' and r['id'] >= 'm183']
dh_w = [r for r in dh_new if r['win']==1]; dh_l = [r for r in dh_new if r['win']==0]
w(f"  胜局({len(dh_w)})敌方阵容: " + ' | '.join(
    ','.join(filter(None, (pos_of(p.get('hero')) for p in r['enemies'] if p.get('hero')))) or '?' for r in dh_w[:6]))
w(f"  败局({len(dh_l)})敌方阵容: " + ' | '.join(
    ','.join(filter(None, (pos_of(p.get('hero')) for p in r['enemies'] if p.get('hero')))) or '?' for r in dh_l[:6]))
dh_econ = [(r.get('economy'), r['win']) for r in dh_new if r.get('economy')]
w(f"  经济信息: {dh_econ[:6]}")
dh_dur = [(r['datetime'][-5:], r.get('duration_min'), r['win']) for r in dh_new]
w(f"  时长: {dh_dur}")

# ===== 5. 组队模式 × 时段交叉 =====
w('\n=== 5. 组队模式 × 时段 ===')
cross = defaultdict(lambda: [0,0])
for r in det:
    slot = '上午' if 8<=r['hour']<12 else ('中午' if 12<=r['hour']<14 else ('下午' if 14<=r['hour']<18 else '晚间'))
    cross[(r.get('party') or '单排', slot)][0]+=1
    cross[(r.get('party') or '单排', slot)][1]+=r['win']
for (p,s), (n,wc) in sorted(cross.items(), key=lambda x:-x[1][0]):
    if n >= 3:
        w(f"  {p}·{s}: {n}局 {wc/n*100:.0f}%")

# ===== 6. 首次出场英雄效应（练英雄局） =====
w('\n=== 6. 英雄首次/前2次出场表现（练英雄代价量化） ===')
hero_count = defaultdict(int)
first2, rest = [], []
for r in det:
    h = r.get('hero')
    if not h or h in ('未知','null'): continue
    hero_count[h] += 1
    (first2 if hero_count[h] <= 2 else rest).append(r)
w(f"  英雄前2次出场: {len(first2)}局 胜率{sum(r['win'] for r in first2)/len(first2)*100:.0f}% 场均死{aavg(first2,'deaths'):.1f}")
w(f"  同英雄第3次起: {len(rest)}局 胜率{sum(r['win'] for r in rest)/len(rest)*100:.0f}% 场均死{aavg(rest,'deaths'):.1f}")

open(os.path.join(BASE, 'ADVANCED2.txt'), 'w', encoding='utf-8').write('\n'.join(out))
print('ADV2_DONE')
