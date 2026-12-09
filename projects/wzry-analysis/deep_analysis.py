# -*- coding: utf-8 -*-
"""181局对局深度败因分析：胜败结构对比、队友质量、速败局、连败段、位置分组"""
import json, re, os
from collections import defaultdict

BASE = r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\matches"
data = json.load(open(os.path.join(BASE, "all_matches.json"), encoding="utf-8"))
data.sort(key=lambda x: x["iso_time"] or "")

def econ_diff(r):
    """我方-敌方经济差（K为单位，正=领先）"""
    e = r.get("economy")
    if not e or ":" not in str(e): return None
    m = re.match(r"([\d.]+)K:([\d.]+)K", str(e).replace("，",":"))
    if not m: return None
    return float(m.group(1)) - float(m.group(2))

def score_diff(r):
    s = r.get("score")
    if not s or ":" not in str(s): return None
    m = re.match(r"(\d+):(\d+)", str(s))
    if not m: return None
    return int(m.group(1)) - int(m.group(2))

def team_scores(r, side):
    arr = r.get(side) or []
    return [p.get("score") for p in arr if isinstance(p.get("score"), (int,float))]

def badges_count(r, side):
    arr = r.get(side) or []
    n_gold = sum(1 for p in arr if p.get("badge") and ("金牌" in p["badge"] or "MVP" in p["badge"]))
    return n_gold

out = []
def w(s=""): out.append(s)

# ============ 1. 胜败局结构对比 ============
w("## 1. 胜局 vs 败局结构对比")
w()
det = [r for r in data if r["kills"] is not None]
wins = [r for r in det if r["win"]==1]; losses = [r for r in det if r["win"]==0]
def avg(xs): xs=[x for x in xs if x is not None]; return sum(xs)/len(xs) if xs else None
w("| 指标 | 胜局(%d) | 败局(%d) |" % (len(wins), len(losses)))
w("|---|---|---|")
w(f"| 场均死亡 | {avg([r['deaths'] for r in wins]):.1f} | {avg([r['deaths'] for r in losses]):.1f} |")
w(f"| 场均击杀 | {avg([r['kills'] for r in wins]):.1f} | {avg([r['kills'] for r in losses]):.1f} |")
w(f"| 场均助攻 | {avg([r['assists'] for r in wins]):.1f} | {avg([r['assists'] for r in losses]):.1f} |")
w(f"| 场均评分 | {avg([r['rating'] for r in wins if isinstance(r['rating'],(int,float))]):.2f} | {avg([r['rating'] for r in losses if isinstance(r['rating'],(int,float))]):.2f} |")
w(f"| 场均时长 | {avg([r['duration_min'] for r in wins]):.1f}分 | {avg([r['duration_min'] for r in losses]):.1f}分 |")
ed_w = [econ_diff(r) for r in det if r['win']==1]; ed_l = [econ_diff(r) for r in det if r['win']==0]
w(f"| 场均经济差(我-敌,千) | +{avg(ed_w):.1f}K | {avg(ed_l):.1f}K |")
sd_w = [score_diff(r) for r in det if r['win']==1]; sd_l = [score_diff(r) for r in det if r['win']==0]
w(f"| 场均击杀差 | +{avg(sd_w):.1f} | {avg(sd_l):.1f} |")
w(f"| 我方金牌/MVP人数 | {avg([badges_count(r,'allies') for r in det if r['win']==1]):.2f} | {avg([badges_count(r,'allies') for r in det if r['win']==0]):.2f} |")
w(f"| 敌方金牌/MVP人数 | {avg([badges_count(r,'enemies') for r in det if r['win']==1]):.2f} | {avg([badges_count(r,'enemies') for r in det if r['win']==0]):.2f} |")
mate_w = [avg(team_scores(r,'allies')) for r in det if r['win']==1]
mate_l = [avg(team_scores(r,'allies')) for r in det if r['win']==0]
w(f"| 队友(除自己)均分 | {avg(mate_w):.2f} | {avg(mate_l):.2f} |")
w()

# ============ 2. 队友质量与"孤掌难鸣" ============
w("## 2. 队友质量与孤军奋战")
w()
carry_lost = [r for r in det if r['win']==0 and isinstance(r['rating'],(int,float)) and r['rating']>=8]
w(f"- **孤掌难鸣局**（自己评分≥8仍败）：{len(carry_lost)} 局，占败局 {len(carry_lost)/len(losses)*100:.0f}%")
big_lost = [r for r in det if r['win']==0 and score_diff(r) is not None and score_diff(r)<=-15]
w(f"- **被碾压败局**（击杀差≥15）：{len(big_lost)} 局，占败局 {len(big_lost)/len(losses)*100:.0f}%")
close_lost = [r for r in det if r['win']==0 and score_diff(r) is not None and -5<=score_diff(r)<0]
w(f"- **惜败局**（击杀差-1~-5）：{len(close_lost)} 局，占败局 {len(close_lost)/len(losses)*100:.0f}% —— 最有挽回价值")
close_win = [r for r in det if r['win']==1 and score_diff(r) is not None and 0<score_diff(r)<=5]
w(f"- **险胜局**（击杀差1~5）：{len(close_win)} 局")
w()
w("孤掌难鸣局明细（自己打得好但输了）：")
for r in carry_lost[:12]:
    ms = team_scores(r,'allies')
    mates = [s for s in ms]
    w(f"- {r['datetime']} {r['mode']} {r['hero'] or '?'} {r['kills']}/{r['deaths']}/{r['assists']} 评分{r['rating']} | 队友评分 {[s for s in ms if s]}")
w()

# ============ 3. 速败局 ============
w("## 3. 速败局分析（≤13分钟）")
w()
fast_l = [r for r in det if r['win']==0 and r.get('duration_min') and r['duration_min']<=13]
w(f"- 速败局 {len(fast_l)} 局（占败局 {len(fast_l)/len(losses)*100:.0f}%）")
w(f"- 速败局场均死亡 {avg([r['deaths'] for r in fast_l]):.1f}、场均击杀差 {avg([score_diff(r) for r in fast_l]):.1f}")
w(f"- 速败局时段分布: " + ", ".join(f"{h}点×{sum(1 for r in fast_l if r['hour']==h)}" for h in sorted(set(r['hour'] for r in fast_l if r['hour'] is not None))))
w()

# ============ 4. 连败段特征 ============
w("## 4. 连败段剖析")
w()
streaks=[]; cur=0; start_i=0
for i,r in enumerate(det):
    if r['win']==0:
        if cur==0: start_i=i
        cur+=1
    else:
        if cur>=3: streaks.append((start_i, i-1, cur))
        cur=0
if cur>=3: streaks.append((start_i, len(det)-1, cur))
w(f"连败≥3段共 {len(streaks)} 段：")
for s,e,n in streaks:
    seg = det[s:e+1]
    hrs = sorted(set(r['hour'] for r in seg if r['hour'] is not None))
    heroes = [r['hero'] or '?' for r in seg]
    w(f"- **{n}连败** {seg[0]['datetime']}~{seg[-1]['datetime']} | 时段{hrs} | 英雄{heroes} | 场均死{avg([r['deaths'] for r in seg]):.1f}")
w()

# ============ 5. 位置分组 ============
w("## 5. 分路/定位胜率")
w()
POS = {
 '打野': ['镜','影','大司命','云缨','芈月','姬小满','阿古朵','典韦','马超','元流之子','猪八戒','哪吒','暃','元歌','云中君','孙权'],
 '射手': ['敖隐','马可波罗','后羿','莱西奥','公孙离','艾琳'],
 '游走': ['朵莉亚','蔡文姬','大乔','少司缘','白起','东皇太一','孙膑','庄周','瑶','鬼谷子','张飞','苏烈'],
 '中路': ['嫦娥','海月','上官婉儿','妲己','貂蝉','杨玉环','王昭君','米莱狄','小乔','安琪拉','不知火舞'],
 '对抗': ['亚瑟','狂铁','吕布','关羽','花木兰','夏洛特','老夫子','曹操','蒙恬','夏侯惇','项羽'],
}
def pos_of(h):
    for p, hs in POS.items():
        if h in hs: return p
    return None
pos_stats = defaultdict(list)
for r in det:
    p = pos_of(r.get('hero') or '')
    if p: pos_stats[p].append(r)
w("| 定位 | 局数 | 胜率 | 场均KDA | 场均评分 |")
w("|---|---|---|---|---|")
for p, rs in sorted(pos_stats.items(), key=lambda x:-len(x[1])):
    k=avg([r['kills'] for r in rs]); d=avg([r['deaths'] for r in rs]); a=avg([r['assists'] for r in rs])
    rt = avg([r['rating'] for r in rs if isinstance(r['rating'],(int,float))])
    w(f"| {p} | {len(rs)} | {sum(r['win'] for r in rs)/len(rs)*100:.0f}% | {k:.1f}/{d:.1f}/{a:.1f} | {rt:.2f} |")
w()

# ============ 6. 大司命败因专项 ============
w("## 6. 本命英雄大司命专项（27局44%）")
w()
dm = [r for r in det if r.get('hero')=='大司命']
dm_w=[r for r in dm if r['win']==1]; dm_l=[r for r in dm if r['win']==0]
w(f"- 胜局({len(dm_w)})场均: 死{avg([r['deaths'] for r in dm_w]):.1f} 评{avg([r['rating'] for r in dm_w if isinstance(r['rating'],(int,float))]):.2f} 时长{avg([r['duration_min'] for r in dm_w]):.0f}分")
w(f"- 败局({len(dm_l)})场均: 死{avg([r['deaths'] for r in dm_l]):.1f} 评{avg([r['rating'] for r in dm_l if isinstance(r['rating'],(int,float))]):.2f} 时长{avg([r['duration_min'] for r in dm_l]):.0f}分")
w(f"- 败局时段: " + ", ".join(f"{h}点×{sum(1 for r in dm_l if r['hour']==h)}" for h in sorted(set(r['hour'] for r in dm_l if r['hour'] is not None))))
w(f"- 大司命败局中，死亡≥7的 {sum(1 for r in dm_l if r['deaths']>=7)} 局（共{len(dm_l)}败）")
w()

# ============ 7. 翻盘与被翻盘 ============
w("## 7. 翻盘局与被翻盘局")
w()
# 用比分差和经济差判断
comeback_w = [r for r in det if r['win']==1 and econ_diff(r) is not None and econ_diff(r)<-3]
thrown_l = [r for r in det if r['win']==0 and econ_diff(r) is not None and econ_diff(r)>3]
w(f"- **逆风翻盘**（经济落后3K+仍胜）：{len(comeback_w)} 局")
for r in comeback_w[:6]:
    w(f"  - {r['datetime']} {r['hero'] or '?'} {r['kills']}/{r['deaths']}/{r['assists']} 经济差{econ_diff(r):.1f}K 时长{r.get('duration_min')}分")
w(f"- **优势被翻**（经济领先3K+仍败）：{len(thrown_l)} 局")
for r in thrown_l[:6]:
    w(f"  - {r['datetime']} {r['hero'] or '?'} {r['kills']}/{r['deaths']}/{r['assists']} 经济差+{econ_diff(r):.1f}K 时长{r.get('duration_min')}分")
w()

# ============ 8. 死亡时间结构代理：死亡/分钟 ============
w("## 8. 死亡频率（次/分钟）")
w()
dpm_w = [r['deaths']/r['duration_min'] for r in wins if r.get('duration_min')]
dpm_l = [r['deaths']/r['duration_min'] for r in losses if r.get('duration_min')]
w(f"- 胜局 {avg(dpm_w):.2f} 次/分钟 vs 败局 {avg(dpm_l):.2f} 次/分钟")
w(f"- 死亡频率最高的5局: ")
worst_dpm = sorted([r for r in det if r.get('duration_min')], key=lambda r: -(r['deaths']/r['duration_min']))[:5]
for r in worst_dpm:
    w(f"  - {r['datetime']} {r['hero'] or '?'} {r['deaths']}死/{r['duration_min']}分={r['deaths']/r['duration_min']:.2f} ({'胜' if r['win'] else '负'})")
w()

report = "\n".join(out)
open(os.path.join(os.path.dirname(BASE), "败因深度分析.md"), "w", encoding="utf-8").write(report)
print(report)
