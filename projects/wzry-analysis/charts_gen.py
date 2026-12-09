# -*- coding: utf-8 -*-
"""多维度深化分析：8张核心图表 + 对位矩阵 + 队友质量 + 滚动胜率 → 输出到 charts/ 和 ADVANCED.txt"""
import json, os, re
from collections import defaultdict
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False

BASE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.join(BASE, 'charts')
os.makedirs(CH, exist_ok=True)
data = json.load(open(os.path.join(BASE, 'all_matches.json'), encoding='utf-8'))
det = [r for r in data if r['win'] is not None]
det.sort(key=lambda x: x['iso_time'] or '')
N = len(det)
report = []
w = report.append

C_WIN, C_LOSE, C_MAIN = '#2e7d32', '#c62828', '#b03a2e'

# ================= 1. 滚动胜率趋势 =================
wins = [r['win'] for r in det]
window = 10
rolling = [sum(wins[i-window:i])/window*100 for i in range(window, N+1)]
fig, ax = plt.subplots(figsize=(10, 4.5), dpi=110)
ax.plot(range(window, N+1), rolling, color=C_MAIN, lw=2, label='10局滚动胜率')
ax.axhline(50, color='gray', ls='--', lw=1, label='50% 基准线')
ax.axhline(sum(wins)/N*100, color='#1565c0', ls=':', lw=1.2, label=f'总胜率 {sum(wins)/N*100:.1f}%')
# 标注最长连胜/连败
best_i = int(np.argmax(rolling)); worst_i = int(np.argmin(rolling))
ax.annotate(f'峰值 {rolling[best_i]:.0f}%', xy=(window+best_i, rolling[best_i]), xytext=(window+best_i, rolling[best_i]+8),
            arrowprops=dict(arrowstyle='->', color='gray'), fontsize=9)
ax.annotate(f'谷底 {rolling[worst_i]:.0f}%', xy=(window+worst_i, rolling[worst_i]), xytext=(window+worst_i, rolling[worst_i]-8),
            arrowprops=dict(arrowstyle='->', color='gray'), fontsize=9)
ax.set_xlabel('对局序号（时间正序）'); ax.set_ylabel('胜率 %')
ax.set_title('10 局滚动胜率趋势（状态周期一目了然）')
ax.legend(loc='lower right'); ax.grid(alpha=0.3); ax.set_ylim(0, 100)
fig.tight_layout(); fig.savefig(os.path.join(CH, 'c1_trend.png')); plt.close(fig)
w('=== 1. 滚动胜率 ===')
w(f'峰值 {rolling[best_i]:.0f}%（第{window+best_i}局附近）| 谷底 {rolling[worst_i]:.0f}%（第{window+worst_i}局附近）')
w(f'低谷区间（滚动<40%）局数: {sum(1 for r in rolling if r<40)}; 高峰区间(>=60%): {sum(1 for r in rolling if r>=60)}')

# ================= 2. 死亡-胜率梯度 =================
buckets = [(0,3),(4,5),(6,7),(8,99)]
labels, vals, cnts = [], [], []
for lo,hi in buckets:
    rs=[r for r in det if r['deaths'] is not None and lo<=r['deaths']<=hi]
    labels.append(f'{lo}-{hi}次' if hi<99 else '8+次')
    vals.append(sum(r['win'] for r in rs)/len(rs)*100)
    cnts.append(len(rs))
fig, ax = plt.subplots(figsize=(7, 4.2), dpi=110)
bars = ax.bar(labels, vals, color=[C_WIN if v>=55 else ('#f9a825' if v>=45 else C_LOSE) for v in vals], width=0.55)
for b, v, c in zip(bars, vals, cnts):
    ax.text(b.get_x()+b.get_width()/2, v+1.5, f'{v:.0f}%\n({c}局)', ha='center', fontsize=10)
ax.set_ylabel('胜率 %'); ax.set_ylim(0, 95)
ax.set_title('死亡数与胜率的梯度关系（核心胜负手）')
ax.grid(axis='y', alpha=0.3)
fig.tight_layout(); fig.savefig(os.path.join(CH, 'c2_deaths.png')); plt.close(fig)

# ================= 3. 时段热力图（星期×时段） =================
det_dt = [r for r in det if r.get('hour') is not None and r.get('weekday') is not None]
wd_names = ['周一','周二','周三','周四','周五','周六','周日']
slot_map = lambda h: 0 if h<8 else (1 if h<12 else (2 if h<14 else (3 if h<18 else 4)))
slot_names = ['凌晨0-7', '上午8-11', '中午12-13', '下午14-17', '晚间18-23']
grid_n = np.zeros((7,5)); grid_w = np.zeros((7,5))
for r in det_dt:
    s = slot_map(r['hour']); grid_n[r['weekday']][s] += 1; grid_w[r['weekday']][s] += r['win']
grid_wr = np.where(grid_n>0, grid_w/np.maximum(grid_n,1)*100, np.nan)
grid_show = np.where(grid_n>0, grid_wr, np.nan)
fig, ax = plt.subplots(figsize=(8, 5), dpi=110)
im = ax.imshow(grid_show, cmap='RdYlGn', vmin=0, vmax=100, aspect='auto')
for i in range(7):
    for j in range(5):
        if grid_n[i][j] > 0:
            ax.text(j, i, f'{grid_wr[i][j]:.0f}%\n{int(grid_n[i][j])}局', ha='center', va='center', fontsize=8.5)
        else:
            ax.text(j, i, '—', ha='center', va='center', color='#bbb', fontsize=9)
ax.set_xticks(range(5)); ax.set_xticklabels(slot_names, fontsize=9)
ax.set_yticks(range(7)); ax.set_yticklabels(wd_names, fontsize=9)
ax.set_title('星期 × 时段 胜率热力图（括号外胜率，括号内局数）')
fig.colorbar(im, ax=ax, label='胜率 %')
fig.tight_layout(); fig.savefig(os.path.join(CH, 'c3_heatmap.png')); plt.close(fig)
w('\n=== 3. 时段热力发现 ===')
best_cells = []
for i in range(7):
    for j in range(5):
        if grid_n[i][j] >= 4:
            best_cells.append((grid_wr[i][j], f'{wd_names[i]}{slot_names[j]}', int(grid_n[i][j])))
best_cells.sort(reverse=True)
w('高胜率格子(≥4局): ' + '; '.join(f'{nm} {wr:.0f}%({n}局)' for wr, nm, n in best_cells[:6]))

# ================= 4. 英雄池气泡图 =================
hs = defaultdict(lambda: {'n':0,'w':0,'r':0.0,'rn':0})
for r in det:
    h = r.get('hero')
    if not h or h in ('未知','null'): continue
    s = hs[h]; s['n']+=1; s['w'] += 1 if r['win']==1 else 0
    if isinstance(r.get('rating'),(int,float)): s['r']+=r['rating']; s['rn']+=1
fig, ax = plt.subplots(figsize=(9.5, 6), dpi=110)
for h, s in hs.items():
    if s['n'] < 2: continue
    wr = s['w']/s['n']*100; rt = s['r']/s['rn'] if s['rn'] else 5
    ax.scatter(s['n'], wr, s=(rt**2)*14, alpha=0.55, color=C_MAIN if wr>=50 else C_LOSE, edgecolors='k', linewidths=0.5)
    ax.annotate(f'{h}\n{s["n"]}局/{wr:.0f}%', (s['n'], wr), fontsize=8.5, ha='center', va='center')
ax.axhline(50, color='gray', ls='--', lw=1)
ax.axvline(10, color='gray', ls=':', lw=0.8)
ax.set_xlabel('局数'); ax.set_ylabel('胜率 %'); ax.set_ylim(0, 105); ax.set_xlim(-4, 95)
ax.set_title('英雄池气泡图（横=局数 纵=胜率 气泡=场均评分，右下=弃用区）')
ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(os.path.join(CH, 'c4_heropool.png')); plt.close(fig)

# ================= 5. 位置胜率条形图 =================
POS_MAP = {'影':'打野','云缨':'打野','阿古朵':'打野','典韦':'打野','元流之子':'打野','猪八戒':'打野','哪吒':'打野','元歌':'打野','铠':'打野','白起':'打野','嫦娥':'打野',
           '孙权':'射手','马可波罗':'射手','百里守约':'射手',
           '东皇太一':'游走','朵莉亚':'游走','大乔':'游走','蔡文姬':'游走',
           '海月':'中路','杨玉环':'中路','上官婉儿':'中路','妲己':'中路','貂蝉':'中路'}
pos = defaultdict(list)
for r in det:
    p = POS_MAP.get(r.get('hero') or '')
    if p: pos[p].append(r)
pl, pv = [], []
for p in ['打野','射手','游走','中路']:
    rs = pos.get(p, [])
    if rs: pl.append(f'{p}\n({len(rs)}局)'); pv.append(sum(r['win'] for r in rs)/len(rs)*100)
fig, ax = plt.subplots(figsize=(7, 4.2), dpi=110)
bars = ax.bar(pl, pv, color=[C_MAIN if v>=50 else C_LOSE for v in pv], width=0.5)
for b, v in zip(bars, pv):
    ax.text(b.get_x()+b.get_width()/2, v+1.2, f'{v:.0f}%', ha='center', fontsize=11)
ax.axhline(50, color='gray', ls='--', lw=1)
ax.set_ylabel('胜率 %'); ax.set_ylim(0, 80); ax.set_title('分路胜率（打野是本命阵地，射手是新高地）')
ax.grid(axis='y', alpha=0.3)
fig.tight_layout(); fig.savefig(os.path.join(CH, 'c5_position.png')); plt.close(fig)

# ================= 6. 胜败局九维对比（分组条形） =================
wins_l = [r for r in det if r['win']==1]; loss_l = [r for r in det if r['win']==0]
def aavg(xs, k):
    xs = [x[k] for x in xs if isinstance(x.get(k), (int,float))]
    return sum(xs)/len(xs) if xs else 0
dims = ['死亡','击杀','助攻','时长(分)','评分']
wv = [aavg(wins_l,'deaths'), aavg(wins_l,'kills'), aavg(wins_l,'assists'), aavg(wins_l,'duration_min'), aavg(wins_l,'rating')]
lv = [aavg(loss_l,'deaths'), aavg(loss_l,'kills'), aavg(loss_l,'assists'), aavg(loss_l,'duration_min'), aavg(loss_l,'rating')]
x = np.arange(len(dims)); wd = 0.35
fig, ax = plt.subplots(figsize=(9, 4.5), dpi=110)
b1 = ax.bar(x-wd/2, wv, wd, color=C_WIN, label='胜局')
b2 = ax.bar(x+wd/2, lv, wd, color=C_LOSE, label='败局')
for bs in (b1, b2):
    for b in bs:
        ax.text(b.get_x()+b.get_width()/2, b.get_height()+0.12, f'{b.get_height():.1f}', ha='center', fontsize=9)
ax.set_xticks(x); ax.set_xticklabels(dims); ax.legend()
ax.set_title('胜局 vs 败局五维均值对比（死亡差距最大）')
ax.grid(axis='y', alpha=0.3)
fig.tight_layout(); fig.savefig(os.path.join(CH, 'c6_dims.png')); plt.close(fig)

# ================= 7. 连胜连败时间线（瀑布条） =================
fig, ax = plt.subplots(figsize=(11, 3.6), dpi=110)
cur = 0; start = 0
segs = []
for i, r in enumerate(det):
    if r['win'] == (cur>0):
        cur += 1 if r['win'] else -1
    else:
        segs.append((start, cur)); start = i; cur = 1 if r['win'] else -1
segs.append((start, cur))
for s, v in segs:
    color = C_WIN if v>0 else C_LOSE
    ax.barh(0, abs(v), left=s, height=0.8, color=color, alpha=0.8)
    if abs(v) >= 3:
        ax.text(s+abs(v)/2, 0, f'{abs(v)}', ha='center', va='center', color='white', fontsize=9, fontweight='bold')
ax.set_xlabel('对局序号（时间正序）'); ax.set_yticks([])
ax.set_title('连胜/连败时间线（绿=连胜 红=连败，标注≥3 的段）')
ax.grid(axis='x', alpha=0.3)
fig.tight_layout(); fig.savefig(os.path.join(CH, 'c7_streaks.png')); plt.close(fig)
max_w = max(v for _,v in segs); max_l = min(v for _,v in segs)
w(f'\n=== 7. 连胜连败 ===\n最长连胜 {max_w}，最长连败 {abs(max_l)}，总段数 {len(segs)}')

# ================= 8. KDA 分布直方图 =================
kd = [(r['kills']+r['assists'])/max(1,r['deaths']) for r in det if r['kills'] is not None]
kw = [(r['kills']+r['assists'])/max(1,r['deaths']) for r in det if r['kills'] is not None and r['win']==1]
kl = [(r['kills']+r['assists'])/max(1,r['deaths']) for r in det if r['kills'] is not None and r['win']==0]
fig, ax = plt.subplots(figsize=(9, 4.5), dpi=110)
bins = np.arange(0, 12, 0.75)
ax.hist(kw, bins=bins, alpha=0.65, color=C_WIN, label='胜局', stacked=False)
ax.hist(kl, bins=bins, alpha=0.65, color=C_LOSE, label='败局', stacked=False)
ax.axvline(1.56, color='#1565c0', ls=':', lw=1.5, label=f'总体 KDA {sum(kd)/len(kd):.2f}')
ax.set_xlabel('KDA（(K+A)/D）'); ax.set_ylabel('局数'); ax.legend()
ax.set_title('KDA 分布：胜局明显右移（高 KDA 局更多）')
ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(os.path.join(CH, 'c8_kda.png')); plt.close(fig)
w(f'\n=== 8. KDA ===\n胜局均 KDA {sum(kw)/len(kw):.2f} | 败局均 {sum(kl)/len(kl):.2f} | KDA>3 的局胜率: '
  f'{sum(1 for i,r in enumerate(det) if r["kills"] is not None and (r["kills"]+r["assists"])/max(1,r["deaths"])>3 and r["win"]==1)}/'
  f'{sum(1 for r in det if r["kills"] is not None and (r["kills"]+r["assists"])/max(1,r["deaths"])>3)}')

# ================= 9. 英雄对位矩阵 =================
w('\n=== 9. 英雄对位矩阵（我的主英雄 vs 敌方英雄，出现≥3次） ===')
my_mains = ['影','孙权','东皇太一','朵莉亚','嫦娥','云缨']
matchup = defaultdict(lambda: [0,0])
for r in det:
    mh = r.get('hero')
    if mh not in my_mains: continue
    for p in (r.get('enemies') or []):
        eh = p.get('hero')
        if eh and eh not in ('未知','null'):
            matchup[(mh, eh)][0] += 1
            matchup[(mh, eh)][1] += 1 if r['win']==0 else 0
rows = [(m,e,n,l) for (m,e),(n,l) in matchup.items() if n>=3]
rows.sort(key=lambda x: -(x[3]/x[2]))
w('克制我最狠的对位（败率≥75%）：')
for m,e,n,l in rows:
    if l/n >= 0.75: w(f'  我的{m} vs 敌方{e}: {n}次 败率{l/n*100:.0f}%')
w('我最克制的对位（败率≤30%）：')
for m,e,n,l in rows:
    if l/n <= 0.30: w(f'  我的{m} vs 敌方{e}: {n}次 败率{l/n*100:.0f}%')

# ================= 10. 队友质量分布 =================
w('\n=== 10. 队友质量与胜负 ===')
mate_scores = {'win': [], 'loss': []}
for r in det:
    ms = [p.get('score') for p in (r.get('allies') or []) if p.get('name')!='SKdd' and isinstance(p.get('score'),(int,float))]
    if ms:
        mate_scores['win' if r['win']==1 else 'loss'].append(sum(ms)/len(ms))
w(f'胜局队友均分分布: <6分占比 {sum(1 for x in mate_scores["win"] if x<6)/len(mate_scores["win"])*100:.0f}% | '
  f'败局队友<6分占比 {sum(1 for x in mate_scores["loss"] if x<6)/len(mate_scores["loss"])*100:.0f}%')
w(f'败局中队友均分<6 的局: {sum(1 for x in mate_scores["loss"] if x<6)} 局（共{len(mate_scores["loss"])}败）'
  f' —— 这些是"队友崩盘局"；你自己评分<5 的败局 {sum(1 for r in det if r["win"]==0 and isinstance(r.get("rating"),(int,float)) and r["rating"]<5)} 局')

open(os.path.join(BASE, 'ADVANCED.txt'), 'w', encoding='utf-8').write('\n'.join(report))
print('CHARTS_DONE', len(os.listdir(CH)))
