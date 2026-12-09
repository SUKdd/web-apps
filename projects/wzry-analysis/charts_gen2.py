# -*- coding: utf-8 -*-
"""4 张新深度图：对位热力矩阵 / 队友评分分布 / 经济差vs结果 / 时长分段胜率"""
import json, os
from collections import defaultdict
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False

BASE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.join(BASE, 'charts')
data = json.load(open(os.path.join(BASE, 'all_matches.json'), encoding='utf-8'))
det = [r for r in data if r['win'] is not None]
det.sort(key=lambda x: x['iso_time'] or '')
C_WIN, C_LOSE, C_MAIN = '#2e7d32', '#c62828', '#b03a2e'

# ===== 9. 对位热力矩阵（我的主英雄 × 敌方英雄 败率） =====
my_mains = ['影', '孙权', '东皇太一', '朵莉亚', '嫦娥']
mats = defaultdict(lambda: [0, 0])   # (my, enemy) -> [n, lose]
for r in det:
    mh = r.get('hero')
    if mh not in my_mains: continue
    for p in (r.get('enemies') or []):
        eh = p.get('hero')
        if eh and eh not in ('未知', 'null'):
            mats[(mh, eh)][0] += 1
            mats[(mh, eh)][1] += 1 if r['win'] == 0 else 0
# 选出总场次>=3 的敌方英雄（列），按总场次排序
enemy_tot = defaultdict(int)
for (m, e), (n, l) in mats.items():
    enemy_tot[e] += n
top_enemies = [e for e, n in sorted(enemy_tot.items(), key=lambda x: -x[1]) if n >= 4][:14]
grid = np.full((len(my_mains), len(top_enemies)), np.nan)
cnt_grid = np.zeros((len(my_mains), len(top_enemies)))
for i, m in enumerate(my_mains):
    for j, e in enumerate(top_enemies):
        n, l = mats.get((m, e), [0, 0])
        if n >= 2:
            grid[i][j] = l / n * 100
            cnt_grid[i][j] = n
fig, ax = plt.subplots(figsize=(12, 4.8), dpi=110)
im = ax.imshow(grid, cmap='RdYlGn_r', vmin=0, vmax=100, aspect='auto')
for i in range(len(my_mains)):
    for j in range(len(top_enemies)):
        if not np.isnan(grid[i][j]):
            ax.text(j, i, f'{grid[i][j]:.0f}%\n({int(cnt_grid[i][j])})', ha='center', va='center', fontsize=8)
        else:
            ax.text(j, i, '·', ha='center', va='center', color='#ccc')
ax.set_xticks(range(len(top_enemies))); ax.set_xticklabels(top_enemies, fontsize=9, rotation=30, ha='right')
ax.set_yticks(range(len(my_mains))); ax.set_yticklabels([f'我的{m}' for m in my_mains], fontsize=10)
ax.set_title('对位热力矩阵：我的主英雄 vs 敌方英雄 败率（括号=次数，绿=克制对面 红=被克制）')
fig.colorbar(im, ax=ax, label='败率 %')
fig.tight_layout(); fig.savefig(os.path.join(CH, 'c9_matchup.png')); plt.close(fig)

# ===== 10. 队友评分分布（胜 vs 败） =====
ms_w, ms_l = [], []
for r in det:
    ms = [p.get('score') for p in (r.get('allies') or []) if p.get('name') != 'SKdd' and isinstance(p.get('score'), (int, float))]
    if ms:
        (ms_w if r['win'] == 1 else ms_l).append(sum(ms) / len(ms))
fig, ax = plt.subplots(figsize=(9, 4.5), dpi=110)
bins = np.arange(4, 11, 0.5)
ax.hist(ms_w, bins=bins, alpha=0.7, color=C_WIN, label=f'胜局（{len(ms_w)}局）')
ax.hist(ms_l, bins=bins, alpha=0.7, color=C_LOSE, label=f'败局（{len(ms_l)}局）')
ax.axvline(6, color='#1565c0', ls=':', lw=1.5, label='6 分线（队友崩盘判定）')
ax.set_xlabel('队友（除自己）平均评分'); ax.set_ylabel('局数'); ax.legend()
ax.set_title('队友评分分布：胜局从不出现 <6 分的队友（0%），败局 17%')
ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(os.path.join(CH, 'c10_mates.png')); plt.close(fig)

# ===== 11. 经济差 vs 结果 =====
def ediff(r):
    e = r.get('economy')
    if not e or ':' not in str(e): return None
    m = re.match(r'([\d.]+)K:([\d.]+)K', str(e)) if (re := __import__('re')) else None
    return float(m.group(1)) - float(m.group(2)) if m else None
import re
pts_w = [(ediff(r), r) for r in det if r['win'] == 1 and ediff(r) is not None]
pts_l = [(ediff(r), r) for r in det if r['win'] == 0 and ediff(r) is not None]
fig, ax = plt.subplots(figsize=(9, 4.5), dpi=110)
ys_w = [1] * len(pts_w); ys_l = [0] * len(pts_l)
ax.scatter([p[0] for p in pts_w], ys_w, alpha=0.5, color=C_WIN, s=28, label=f'胜局 {len(pts_w)}')
ax.scatter([p[0] for p in pts_l], ys_l, alpha=0.5, color=C_LOSE, s=28, label=f'败局 {len(pts_l)}')
ax.axvline(0, color='gray', ls='--', lw=1)
ax.set_yticks([0, 1]); ax.set_yticklabels(['败局', '胜局'])
ax.set_xlabel('终局经济差（我方-敌方，千金币）')
ax.set_title('经济差与胜负：胜局全在正区，负区几乎无胜点（逆风翻盘仅 1 局）')
ax.legend(); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(os.path.join(CH, 'c11_econ.png')); plt.close(fig)

# ===== 12. 时长分段胜率 =====
buckets = [(0, 12), (13, 15), (16, 20), (21, 99)]
lb, vv, cc = [], [], []
for lo, hi in buckets:
    rs = [r for r in det if r.get('duration_min') and lo <= r['duration_min'] <= hi]
    if not rs: continue
    lb.append(f'{lo}-{hi}分' if hi < 99 else '21分+')
    vv.append(sum(r['win'] for r in rs) / len(rs) * 100)
    cc.append(len(rs))
fig, ax = plt.subplots(figsize=(7.5, 4.2), dpi=110)
bars = ax.bar(lb, vv, color=[C_MAIN if v >= 50 else C_LOSE for v in vv], width=0.5)
for b, v, c in zip(bars, vv, cc):
    ax.text(b.get_x() + b.get_width()/2, v + 1.2, f'{v:.0f}%\n({c}局)', ha='center', fontsize=10)
ax.axhline(50, color='gray', ls='--', lw=1)
ax.set_ylabel('胜率 %'); ax.set_ylim(0, 90); ax.set_title('对局时长分段胜率（速胜率高，膀胱局崩盘）')
ax.grid(axis='y', alpha=0.3)
fig.tight_layout(); fig.savefig(os.path.join(CH, 'c12_duration.png')); plt.close(fig)

print('NEW4_DONE')
