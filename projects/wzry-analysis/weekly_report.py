# -*- coding: utf-8 -*-
"""周报生成器：python weekly_report.py [起始日期] → 生成当周战报 md
用法：python weekly_report.py            # 最近 7 天
      python weekly_report.py 09-29      # 从指定日期开始的 7 天
"""
import json, os, sys, re
from collections import defaultdict
from datetime import datetime, timedelta

BASE = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(BASE, 'all_matches.json'), encoding='utf-8'))
det = [r for r in data if r['win'] is not None and r.get('iso_time')]
det.sort(key=lambda x: x['iso_time'])

if len(sys.argv) > 1:
    m = re.match(r'(\d{2})-(\d{2})', sys.argv[1])
    start = f"2026-{m.group(1)}-{m.group(2)}"
else:
    start = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
end_dt = datetime.strptime(start, '%Y-%m-%d') + timedelta(days=7)
end = end_dt.strftime('%Y-%m-%d')

week = [r for r in det if start <= r['date'] < end]
out = []
w = out.append
w(f"# 周报：{start[5:]} ~ {end[5:]}")
w("")
if not week:
    w("本周无对局。")
else:
    n = len(week); wins = sum(r['win'] for r in week)
    w(f"- 局数 **{n}**，战绩 **{wins}胜{n-wins}负**（{wins/n*100:.1f}%）")
    deaths = [r['deaths'] for r in week if r['deaths'] is not None]
    if deaths:
        w(f"- 场均死亡 **{sum(deaths)/len(deaths):.1f}**（红线 ≤5）")
    rates = [r['rating'] for r in week if isinstance(r.get('rating'), (int, float))]
    if rates:
        w(f"- 场均评分 {sum(rates)/len(rates):.2f}，最高 {max(rates)}")
    mvp = sum(1 for r in week for p in (r.get('allies') or []) if p.get('name')=='SKdd' and 'MVP' in (p.get('badge') or ''))
    w(f"- MVP {mvp} 次")
    # 英雄
    hh = defaultdict(lambda: [0, 0])
    for r in week:
        h = r.get('hero') or '未知'
        hh[h][0] += 1; hh[h][1] += r['win']
    w("- 本周英雄：" + "、".join(f"{h} {s[0]}局{s[1]/s[0]*100:.0f}%" for h, s in sorted(hh.items(), key=lambda x: -x[1][0])[:6]))
    # 时段
    slots = defaultdict(lambda: [0, 0])
    for r in week:
        if r['hour'] is None: continue
        s = '上午' if 8 <= r['hour'] < 12 else ('中午' if r['hour'] < 14 else ('下午' if r['hour'] < 18 else '晚间'))
        slots[s][0] += 1; slots[s][1] += r['win']
    w("- 时段：" + "、".join(f"{s} {c/n*100:.0f}%({n}局)" for s, (n, c) in slots.items()))
    # 连败
    streak, mx = 0, 0
    for r in week:
        if r['win'] == 0: streak += 1; mx = max(mx, streak)
        else: streak = 0
    w(f"- 本周最长连败 {mx}")
    # 诊断
    w("")
    w("**自动诊断**：")
    dd = sum(deaths)/len(deaths) if deaths else 0
    if dd > 5.5: w(f"- ⚠️ 场均死亡 {dd:.1f} 超红线（≤5.5），本周重点是少死")
    else: w(f"- ✅ 场均死亡 {dd:.1f} 达标，保持")
    noon = [r for r in week if r['hour'] is not None and 12 <= r['hour'] < 14]
    if noon: w(f"- ⚠️ 中午打了 {len(noon)} 局排位（历史胜率 21%）")
    heroes_used = len({r.get('hero') for r in week if r.get('hero')})
    if heroes_used > 5: w(f"- ⚠️ 本周用了 {heroes_used} 个英雄，收敛到 ≤5")
    else: w(f"- ✅ 英雄池收敛良好（{heroes_used} 个）")
    streak3 = 0; cur = 0
    for r in week:
        if r['win'] == 0: cur += 1
        else:
            if cur >= 3: streak3 += 1
            cur = 0
    w(f"- {'⚠️' if streak3 else '✅'} 3 连败段数：{streak3}")

fn = os.path.join(BASE, f"周报_{start[5:].replace('-','')}.md")
open(fn, 'w', encoding='utf-8').write('\n'.join(out))
print('REPORT_DONE ->', fn)
