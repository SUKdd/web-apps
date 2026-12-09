# -*- coding: utf-8 -*-
"""为《敌将二十列传》统计敌方英雄数据。"""
import json, collections, io, sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
D = json.load(open('all_matches.json', encoding='utf-8'))
N = len(D)
W = sum(m['win'] for m in D)
print(f'总对局 {N}，胜 {W}，负 {N-W}，胜率 {100*W/N:.1f}%')
print(f'详情完整 {sum(1 for m in D if m.get("detail_available"))}')

# 每局去重统计敌将
occ = collections.defaultdict(lambda: {'n': 0, 'w': 0})
pair = collections.defaultdict(lambda: {'n': 0, 'w': 0})
games = collections.defaultdict(list)
for m in D:
    seen = set()
    for e in m['enemies']:
        h = e['hero']
        if h in ('未知', 'null', None) or h in seen:
            continue
        seen.add(h)
        occ[h]['n'] += 1
        occ[h]['w'] += m['win']
        pair[(h, m['hero'])]['n'] += 1
        pair[(h, m['hero'])]['w'] += m['win']
        games[h].append((m['id'], m['datetime'], m['hero'], m['win'], m['kda_val'], m['rating'], m.get('score')))

print('\n=== 出场高频（去重）===')
for h, s in sorted(occ.items(), key=lambda kv: -kv[1]['n'])[:30]:
    n, w = s['n'], s['w']
    print(f'{h}\t{n}\t败率{100*(n-w)/n:.0f}%')

PICK = ['花木兰','虞姬','鲁班七号','孙策','安琪拉','吕布','小乔','后羿','亚瑟','庄周',
        '朵莉亚','孙悟空','王昭君','澜','艾琳','典韦','姜子牙','米莱狄','瑶','阿轲']

print('\n=== 二十敌将明细 ===')
for h in PICK:
    s = occ[h]; n, w = s['n'], s['w']
    print(f'\n## {h}  出场{n}局 我胜{w} 我负{n-w} 败率{100*(n-w)/n:.0f}%')
    ps = [(k[1], v['n'], v['w']) for k, v in pair.items() if k[0] == h and v['n'] >= 2]
    ps.sort(key=lambda x: (-x[1], x[2]/x[1]))
    for me, pn, pw in ps:
        print(f'   对我方{me}: {pn}局 我负{pn-pw} 败率{100*(pn-pw)/pn:.0f}%')
    los = [g for g in games[h] if g[3] == 0]
    wins = [g for g in games[h] if g[3] == 1]
    print(f'   败局样例: ' + '; '.join(f'{g[0]} {g[1]} 我{g[2]} KDA{g[4]} 评{g[5]}' for g in los[:3]))
    print(f'   胜局样例: ' + '; '.join(f'{g[0]} {g[1]} 我{g[2]} KDA{g[4]}' for g in wins[:2]))

# 与我方主力的整体关系
print('\n=== 主力英雄各自最怕的敌将（≥2局）===')
for me in ['影','东皇太一','孙权','朵莉亚','嫦娥','云缨']:
    ps = [(k[0], v['n'], v['w']) for k, v in pair.items() if k[1] == me and v['n'] >= 2]
    ps.sort(key=lambda x: (-(x[1]-x[2])/x[1], -x[1]))
    print(f'\n{me}（{sum(1 for m in D if m["hero"]==me)}局）:')
    for eh, pn, pw in ps[:8]:
        print(f'   vs {eh}: {pn}局 败率{100*(pn-pw)/pn:.0f}%')

# 我方英雄使用次数
print('\n=== 我方英雄 ===')
c = collections.Counter(m['hero'] for m in D)
for h, n in c.most_common(12):
    print(h, n)

# 总体胜率相关
det = [m for m in D if m.get('detail_available')]
print(f'\n详情完整局: {len(det)}')
