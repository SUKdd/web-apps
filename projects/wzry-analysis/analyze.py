import json, os
from datetime import datetime
from collections import defaultdict

BASE = r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\matches"
data = json.load(open(os.path.join(BASE, "all_matches.json"), encoding="utf-8"))
# 按时间正序（旧->新）便于连胜连败分析
data.sort(key=lambda x: x["iso_time"] or "")

L = []  # 报告行
def w(s=""): L.append(s)

total = len(data)
wins = [r for r in data if r["win"] == 1]
losses = [r for r in data if r["win"] == 0]
winrate = len(wins) / total * 100

K = sum(r["kills"] or 0 for r in data if r["kills"] is not None)
D = sum(r["deaths"] or 0 for r in data if r["deaths"] is not None)
A = sum(r["assists"] or 0 for r in data if r["assists"] is not None)
det = [r for r in data if r["kills"] is not None]

w("# 王者荣耀对局数据分析报告（SKdd）")
w()
w(f"- 数据范围：2026-09-03 11:52 ~ 2026-10-03 09:41（共 **{total} 局**）")
w(f"- 总战绩：**{len(wins)} 胜 {len(losses)} 负，胜率 {winrate:.1f}%**")
w(f"- 总 KDA：{K}/{D}/{A}（场均 {K/len(det):.1f}/{D/len(det):.1f}/{A/len(det):.1f}，KDA {((K+A)/D):.2f}）")
w(f"- 数据说明：180 局含完整详情页数据（评分/时长/阵容），12 局仅有列表页数据（评分/时长缺失，已注明）")
w()

# ---------- 1. 每日统计 ----------
w("## 一、每日战绩")
w()
w("| 日期 | 星期 | 局数 | 胜 | 负 | 胜率 | 场均KDA |")
w("|---|---|---|---|---|---|---|")
wd_map = ["周一","周二","周三","周四","周五","周六","周日"]
daily = defaultdict(list)
for r in data:
    daily[r["date"]].append(r)
for d in sorted(daily.keys(), reverse=True):
    rs = daily[d]
    dw = sum(r["win"] for r in rs)
    k = sum(r["kills"] or 0 for r in rs); de = sum(r["deaths"] or 0 for r in rs); a = sum(r["assists"] or 0 for r in rs)
    kd = f"{k}/{de}/{a}"
    w(f"| {d[5:]} | {wd_map[datetime.strptime(d,'%Y-%m-%d').weekday()]} | {len(rs)} | {dw} | {len(rs)-dw} | {dw/len(rs)*100:.0f}% | {kd} |")
w()

# 最疯狂的一天
busiest = max(daily.items(), key=lambda x: len(x[1]))
w(f"**单日之最**：{busiest[0]} 打了 **{len(busiest[1])} 局**（{sum(r['win'] for r in busiest[1])} 胜 {len(busiest[1])-sum(r['win'] for r in busiest[1])} 负）")
w()

# ---------- 2. 时段分析 ----------
w("## 二、时段习惯")
w()
slots = [("凌晨(0-7点)", range(0,7)), ("上午(8-11点)", range(8,12)), ("中午(12-13点)", range(12,14)), ("下午(14-17点)", range(14,18)), ("晚间(18-23点)", range(18,24))]
w("| 时段 | 局数 | 胜率 |")
w("|---|---|---|")
for name, hours in slots:
    rs = [r for r in data if r["hour"] is not None and r["hour"] in hours]
    if not rs: continue
    wr = sum(r["win"] for r in rs)/len(rs)*100
    w(f"| {name} | {len(rs)} | {wr:.0f}% |")
w()
best_slot, best_wr = None, 0
worst_slot, worst_wr = None, 101
for name, hours in slots:
    rs = [r for r in data if r["hour"] is not None and r["hour"] in hours]
    if len(rs) < 5: continue
    wr = sum(r["win"] for r in rs)/len(rs)*100
    if wr > best_wr: best_slot, best_wr = name, wr
    if wr < worst_wr: worst_slot, worst_wr = name, wr
if best_slot: w(f"**状态最好时段**：{best_slot}（胜率 {best_wr:.0f}%）；**最差时段**：{worst_slot}（{worst_wr:.0f}%）")
w()

# ---------- 3. 模式与组队 ----------
w("## 三、模式与组队")
w()
w("| 模式 | 局数 | 胜率 |")
w("|---|---|---|")
for mode in sorted(set(r["mode"] for r in data if r["mode"])):
    rs = [r for r in data if r["mode"] == mode]
    w(f"| {mode} | {len(rs)} | {sum(r['win'] for r in rs)/len(rs)*100:.0f}% |")
w()
w("| 组队 | 局数 | 胜率 |")
w("|---|---|---|")
for p in ["单排","双排","三排","五排"]:
    rs = [r for r in data if r["party"] == p]
    if not rs: continue
    w(f"| {p} | {len(rs)} | {sum(r['win'] for r in rs)/len(rs)*100:.0f}% |")
w()

# ---------- 4. 英雄使用 ----------
w("## 四、英雄池")
w()
hero_stats = defaultdict(list)
for r in data:
    h = r.get("hero")
    if h and h != "未知" and h != "null":
        hero_stats[h].append(r)
ranked = sorted(hero_stats.items(), key=lambda x: -len(x[1]))
w("| 英雄 | 局数 | 胜 | 负 | 胜率 | 场均KDA | 场均评分 |")
w("|---|---|---|---|---|---|---|")
for h, rs in ranked:
    k = sum(r["kills"] or 0 for r in rs)/len(rs)
    d = sum(r["deaths"] or 0 for r in rs)/len(rs)
    a = sum(r["assists"] or 0 for r in rs)/len(rs)
    rates = [r["rating"] for r in rs if isinstance(r["rating"], (int, float))]
    avg_r = sum(rates)/len(rates) if rates else None
    w(f"| {h} | {len(rs)} | {sum(r['win'] for r in rs)} | {len(rs)-sum(r['win'] for r in rs)} | {sum(r['win'] for r in rs)/len(rs)*100:.0f}% | {k:.1f}/{d:.1f}/{a:.1f} | {avg_r:.1f} |" if avg_r else f"| {h} | {len(rs)} | {sum(r['win'] for r in rs)} | {len(rs)-sum(r['win'] for r in rs)} | {sum(r['win'] for r in rs)/len(rs)*100:.0f}% | {k:.1f}/{d:.1f}/{a:.1f} | - |")
unk = sum(1 for r in data if not r.get("hero") or r.get("hero") in ("未知","null"))
if unk: w()
w(f"> 注：{unk} 局英雄未能从头像识别（记为未知），少量英雄名可能有小误差。")
w()

# ---------- 5. 评分与 MVP ----------
w("## 五、评分与高光/低谷")
w()
rated = [r for r in data if isinstance(r["rating"], (int, float))]
if rated:
    avg_rating = sum(r["rating"] for r in rated)/len(rated)
    w(f"- 有效评分 {len(rated)} 局，场均评分 **{avg_rating:.2f}**")
    mvp = [r for r in data if r.get("allies") and any("MVP" in (p.get("badge") or "") and p.get("name")=="SKdd" for p in r["allies"])]
    w(f"- **MVP {len(mvp)} 次**：" + ", ".join(f"{r['datetime']}{('（'+r['hero']+'）') if r.get('hero') and r['hero']!='未知' else ''}" for r in mvp))
    best = max(rated, key=lambda x: x["rating"])
    worst = min(rated, key=lambda x: x["rating"])
    w(f"- 最高分：{best['rating']} 分（{best['datetime']} {best['mode']} {best["kills"]}/{best["deaths"]}/{best["assists"]}）；最低分：{worst['rating']} 分（{worst['datetime']} {worst['mode']} {worst["kills"]}/{worst["deaths"]}/{worst["assists"]}）")
    hi = [r for r in rated if r["rating"] >= 9]
    lo = [r for r in rated if r["rating"] < 5]
    w(f"- 评分≥9 的高光局 {len(hi)} 局（占比 {len(hi)/len(rated)*100:.0f}%）；评分<5 的低迷局 {len(lo)} 局（{len(lo)/len(rated)*100:.0f}%）")
w()

# ---------- 6. 连胜连败 ----------
w("## 六、连胜连败")
w()
streaks = []
cur_res, cur_n = None, 0
for r in data:
    if r["win"] is None: continue
    if r["win"] == cur_res: cur_n += 1
    else:
        if cur_res is not None: streaks.append((cur_res, cur_n, r["datetime"]))
        cur_res, cur_n = r["win"], 1
streaks.append((cur_res, cur_n, data[-1]["datetime"]))
winstreaks = sorted([s for s in streaks if s[0]==1], key=lambda x:-x[1])
losestreaks = sorted([s for s in streaks if s[0]==0], key=lambda x:-x[1])
if winstreaks: w(f"- 最长连胜：**{winstreaks[0][1]} 连胜**（截至 {winstreaks[0][2]}）；共 {len(winstreaks)} 段连胜")
if losestreaks: w(f"- 最长连败：**{losestreaks[0][1]} 连败**（截至 {losestreaks[0][2]}）；共 {len(losestreaks)} 段连败")
w(f"- 连败≥3 的次数：{sum(1 for s in losestreaks if s[1]>=3)}；连胜≥3 的次数：{sum(1 for s in winstreaks if s[1]>=3)}")
w()

# ---------- 7. 对局时长 ----------
w("## 七、对局时长")
w()
dured = [r for r in data if r.get("duration_min")]
if dured:
    avg_dur = sum(r["duration_min"] for r in dured)/len(dured)
    w(f"- 有效时长 {len(dured)} 局，场均 **{avg_dur:.0f} 分钟**")
    short = [r for r in dured if r["duration_min"] <= 12]
    long_ = [r for r in dured if r["duration_min"] >= 25]
    if short: w(f"- ≤12分钟的速推/被速推局 {len(short)} 局，其中胜 {sum(r['win'] for r in short)} 局")
    if long_: w(f"- ≥25分钟的膀胱局 {len(long_)} 局，其中胜 {sum(r['win'] for r in long_)} 局")
w()

# ---------- 8. 数据质量备注 ----------
w("## 八、数据质量备注")
w()
w("- m102（09-21 19:45 胜 5/6/4）按要求剔除")
w("- 12 局仅有列表页数据（无评分/时长/阵容）：09-28 15:02、09-23 18:02、09-06 19:54、09-06 19:28、09-03 22:16、09-03 21:55、09-03 21:33、09-03 19:17、09-03 18:59、09-03 14:50、09-03 11:52、09-01 08:55 对应记录")
w("- m037 详情页被来电弹窗遮挡，敌方阵容仅 1 人可读")
w("- 英雄名由 AI 从头像/立绘识别，个别小头像可能识别有误")

report = "\n".join(L)
with open(os.path.join(os.path.dirname(BASE), "战绩分析报告.md"), "w", encoding="utf-8") as f:
    f.write(report)
print(report)
