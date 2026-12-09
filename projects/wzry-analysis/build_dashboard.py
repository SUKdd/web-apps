# -*- coding: utf-8 -*-
"""
王者荣耀对局数据仪表盘生成脚本
读取 all_matches.json + charts/*.png，生成单文件本地 HTML（无外部依赖）。
"""
import base64
import json
import os
from datetime import datetime

BASE = os.path.dirname(os.path.abspath(__file__))          # .../matches
WORKSPACE = os.path.dirname(BASE)                          # .../workbuddy workspace
JSON_PATH = os.path.join(BASE, "all_matches.json")
CHART_DIR = os.path.join(BASE, "charts")
OUT_PATH = os.path.join(WORKSPACE, "王者荣耀数据仪表盘.html")

CHARTS = [
    ("c1_trend.png",     "综合趋势",     "逐局评分与胜负走势总览"),
    ("c2_deaths.png",    "死亡分布",     "场均死亡与单局死亡次数分布"),
    ("c3_heatmap.png",   "时段热力图",   "时段 × 胜负交叉热力分析"),
    ("c4_heropool.png",  "英雄池表现",   "各英雄使用局数与胜率一览"),
    ("c5_position.png",  "分路位置",     "打野/分路位置分布与表现"),
    ("c6_dims.png",      "综合能力六维", "输出/生存/发育等多维雷达"),
    ("c7_streaks.png",   "连胜连败曲线", "逐局连胜连败节奏变化"),
    ("c8_kda.png",       "KDA 分布",     "KDA 数值分布与均值参考线"),
    ("c9_matchup.png",   "对手对位",     "常见对手英雄与对位表现"),
    ("c10_mates.png",    "队友表现",     "同局队友英雄与数据汇总"),
    ("c11_econ.png",     "经济对比",     "敌我经济差与经济曲线"),
    ("c12_duration.png", "对局时长",     "对局时长分布与时长胜负关系"),
]

# ---------- 读取并压缩对局数据 ----------
with open(JSON_PATH, encoding="utf-8") as f:
    raw = json.load(f)

matches = []
for m in raw:
    mvp = any(
        (a or {}).get("name") == "SKdd" and "MVP" in ((a or {}).get("badge") or "")
        for a in (m.get("allies") or [])
    )
    matches.append({
        "id": m.get("id"),
        "date": m.get("date"),
        "datetime": m.get("datetime"),
        "iso_time": m.get("iso_time"),
        "mode": m.get("mode") or "未知",
        "hero": m.get("hero"),          # None → 前端显示“未知”
        "result": m.get("result") or ("胜利" if m.get("win") else "失败"),
        "win": m.get("win"),
        "kills": m.get("kills"),
        "deaths": m.get("deaths"),
        "assists": m.get("assists"),
        "kda_val": m.get("kda_val"),
        "rating": m.get("rating"),
        "duration_min": m.get("duration_min"),
        "hour": m.get("hour"),
        "mvp": 1 if mvp else 0,
    })

data_json = json.dumps(matches, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

# ---------- 图片 base64 ----------
figures_html = []
loaded_charts = 0
for fname, title, sub in CHARTS:
    path = os.path.join(CHART_DIR, fname)
    if not os.path.exists(path):
        figures_html.append(
            f'<figure class="chart-card missing"><figcaption><b>{title}</b>'
            f'<span>{sub}（缺少文件 {fname}）</span></figcaption></figure>'
        )
        continue
    with open(path, "rb") as fimg:
        b64 = base64.b64encode(fimg.read()).decode("ascii")
    figures_html.append(
        f'<figure class="chart-card"><img loading="lazy" src="data:image/png;base64,{b64}" alt="{title}">'
        f'<figcaption><b>{title}</b><span>{sub}</span></figcaption></figure>'
    )
    loaded_charts += 1
charts_html = "\n".join(figures_html)

dates = sorted(m["date"] for m in matches if m.get("date"))
date_range = f"{dates[0]} ~ {dates[-1]}" if dates else "—"

# ---------- HTML 模板 ----------
TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>王者荣耀 · 对局数据仪表盘</title>
<style>
:root{
  --bg:#1a1a2e; --bg2:#16213e; --panel:#20233f; --line:#2e3150;
  --gold:#d4af37; --gold-soft:rgba(212,175,55,.14);
  --red:#c0392b; --green:#2ecc71; --txt:#e8e6e3; --dim:#9aa0b5;
}
*{box-sizing:border-box;margin:0;padding:0}
html{-webkit-text-size-adjust:100%}
body{
  background:
    radial-gradient(1200px 500px at 80% -10%, rgba(212,175,55,.08), transparent 60%),
    radial-gradient(900px 420px at -10% 10%, rgba(192,57,43,.10), transparent 55%),
    var(--bg);
  color:var(--txt);
  font-family:"Microsoft YaHei","PingFang SC","Noto Sans SC",system-ui,sans-serif;
  line-height:1.55; padding-bottom:48px;
}
.wrap{max-width:1180px;margin:0 auto;padding:0 16px}
header.hero{padding:34px 0 18px;text-align:center}
header.hero .tag{
  display:inline-block;letter-spacing:.35em;color:var(--dim);
  font-size:12px;text-transform:uppercase;margin-bottom:8px;
}
header.hero h1{
  font-size:clamp(24px,4.5vw,38px);font-weight:800;letter-spacing:.08em;
  background:linear-gradient(180deg,#f5e08a,var(--gold) 55%,#8a6d1d);
  -webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;
  text-shadow:0 6px 24px rgba(212,175,55,.18);
}
header.hero .sub{color:var(--dim);font-size:13px;margin-top:6px}
.rule{height:2px;margin:14px auto 0;max-width:420px;
  background:linear-gradient(90deg,transparent,var(--gold),transparent)}

/* 统计卡片 */
.stats{display:grid;grid-template-columns:repeat(6,1fr);gap:12px;margin:22px 0}
.card{
  background:linear-gradient(160deg,var(--panel),var(--bg2));
  border:1px solid var(--line);border-radius:12px;padding:14px 12px 12px;
  position:relative;overflow:hidden;box-shadow:0 6px 18px rgba(0,0,0,.35);
}
.card::before{content:"";position:absolute;left:0;top:0;bottom:0;width:3px;
  background:linear-gradient(180deg,var(--gold),transparent)}
.card .label{font-size:12px;color:var(--dim);letter-spacing:.12em}
.card .num{
  font-size:clamp(22px,3vw,30px);font-weight:800;color:var(--gold);
  font-variant-numeric:tabular-nums;margin-top:2px;
}
.card .foot{font-size:11px;color:var(--dim);margin-top:2px}
.card.accent-red::before{background:linear-gradient(180deg,var(--red),transparent)}
.card.accent-green::before{background:linear-gradient(180deg,var(--green),transparent)}

/* 筛选工具栏 */
.filters{
  display:flex;flex-wrap:wrap;gap:10px;align-items:center;
  background:var(--bg2);border:1px solid var(--line);border-radius:12px;
  padding:12px 14px;margin:6px 0 22px;position:sticky;top:8px;z-index:20;
  backdrop-filter:blur(6px);box-shadow:0 8px 22px rgba(0,0,0,.4);
}
.filters .ftitle{font-size:13px;color:var(--gold);font-weight:700;letter-spacing:.15em;margin-right:4px}
.filters label{display:flex;align-items:center;gap:6px;font-size:12px;color:var(--dim)}
.filters select{
  background:#12142a;color:var(--txt);border:1px solid var(--line);border-radius:8px;
  padding:7px 10px;font-size:13px;outline:none;max-width:150px;cursor:pointer;
}
.filters select:focus{border-color:var(--gold)}
.filters .count{margin-left:auto;font-size:12px;color:var(--gold);white-space:nowrap}

/* 区块标题 */
h2.sec{
  display:flex;align-items:center;gap:12px;margin:30px 0 14px;
  font-size:19px;color:var(--gold);letter-spacing:.12em;font-weight:700;
}
h2.sec::after{content:"";flex:1;height:1px;background:linear-gradient(90deg,var(--gold),transparent)}
h2.sec .en{font-size:11px;color:var(--dim);letter-spacing:.28em;font-weight:400}

/* 图表区 */
.charts{display:grid;grid-template-columns:repeat(2,1fr);gap:16px}
.chart-card{
  background:var(--bg2);border:1px solid var(--line);border-radius:12px;
  padding:12px;box-shadow:0 6px 18px rgba(0,0,0,.35);
}
.chart-card img{width:100%;height:auto;display:block;border-radius:8px;background:#fff}
.chart-card figcaption{margin-top:10px;display:flex;flex-direction:column}
.chart-card figcaption b{color:var(--gold);font-size:14px;letter-spacing:.08em}
.chart-card figcaption span{color:var(--dim);font-size:12px}
.chart-card.missing{display:flex;align-items:center;justify-content:center;color:var(--dim);min-height:120px}

/* 表格 */
.table-wrap{
  overflow-x:auto;-webkit-overflow-scrolling:touch;border:1px solid var(--line);
  border-radius:12px;background:var(--bg2);box-shadow:0 6px 18px rgba(0,0,0,.35);
}
table{width:100%;min-width:760px;border-collapse:collapse;font-size:13px}
thead th{
  position:sticky;top:0;background:#12142a;color:var(--gold);
  padding:10px 10px;text-align:left;white-space:nowrap;cursor:pointer;user-select:none;
  border-bottom:1px solid var(--line);letter-spacing:.06em;z-index:5;
}
thead th:hover{color:#f5e08a}
thead th .arr{font-size:10px;margin-left:4px;opacity:.85}
tbody td{padding:8px 10px;border-bottom:1px solid rgba(46,49,80,.45);white-space:nowrap;
  font-variant-numeric:tabular-nums}
tbody tr:hover{background:rgba(212,175,55,.06)}
tbody tr.win{background:rgba(46,204,113,.075)}
tbody tr.loss{background:rgba(192,57,43,.085)}
tbody tr.win:hover{background:rgba(46,204,113,.14)}
tbody tr.loss:hover{background:rgba(192,57,43,.16)}
td .pill{display:inline-block;padding:1px 9px;border-radius:99px;font-size:12px;font-weight:700}
td .pill.w{background:rgba(46,204,113,.16);color:var(--green);border:1px solid rgba(46,204,113,.45)}
td .pill.l{background:rgba(192,57,43,.18);color:#e07063;border:1px solid rgba(192,57,43,.5)}
td .kda b{color:var(--txt)} td .kda span{color:var(--gold);font-weight:700}
.hero-name{color:var(--gold)}
.muted{color:var(--dim)}
.table-note{font-size:12px;color:var(--dim);margin-top:8px}

footer{margin-top:36px;text-align:center;color:var(--dim);font-size:12px}
footer b{color:var(--gold)}

@media (max-width:900px){
  .stats{grid-template-columns:repeat(3,1fr)}
}
@media (max-width:640px){
  .stats{grid-template-columns:repeat(2,1fr)}
  .charts{grid-template-columns:1fr}
  .filters{position:static}
  .filters .count{margin-left:0;width:100%}
  header.hero{padding:24px 0 12px}
}
</style>
</head>
<body>
<div class="wrap">

<header class="hero">
  <div class="tag">KING OF GLORY · MATCH DASHBOARD</div>
  <h1>王者荣耀 · 对局数据仪表盘</h1>
  <div class="sub">数据范围 __DATE_RANGE__ · 共 <b style="color:var(--gold)">197</b> 局 · 生成于 __GEN_TIME__</div>
  <div class="rule"></div>
</header>

<section class="stats" id="stats">
  <div class="card"><div class="label">总 局 数</div><div class="num" id="st-total">0</div><div class="foot" id="st-total-foot">—</div></div>
  <div class="card accent-green"><div class="label">总 胜 率</div><div class="num" id="st-winrate">0%</div><div class="foot" id="st-winrate-foot">—</div></div>
  <div class="card accent-red"><div class="label">场 均 死亡</div><div class="num" id="st-deaths">0</div><div class="foot">越低越好</div></div>
  <div class="card"><div class="label">场 均 KDA</div><div class="num" id="st-kda">0</div><div class="foot">(K+A)/D 加权均值</div></div>
  <div class="card"><div class="label">MVP 次 数</div><div class="num" id="st-mvp">0</div><div class="foot">含金牌/银牌等带 MVP 徽章</div></div>
  <div class="card accent-green"><div class="label">最 长 连 胜</div><div class="num" id="st-streak">0</div><div class="foot">按时间连续获胜</div></div>
</section>

<section class="filters" id="filters">
  <span class="ftitle">筛选</span>
  <label>英雄
    <select id="f-hero"><option value="全部">全部英雄</option></select>
  </label>
  <label>模式
    <select id="f-mode"><option value="全部">全部模式</option></select>
  </label>
  <label>结果
    <select id="f-result">
      <option value="全部">全部</option>
      <option value="胜利">胜利</option>
      <option value="失败">失败</option>
    </select>
  </label>
  <label>时段
    <select id="f-period">
      <option value="全部">全部时段</option>
      <option value="凌晨">凌晨 (0-6)</option>
      <option value="上午">上午 (6-12)</option>
      <option value="中午">中午 (12-14)</option>
      <option value="下午">下午 (14-18)</option>
      <option value="晚间">晚间 (18-24)</option>
    </select>
  </label>
  <span class="count" id="f-count"></span>
</section>

<h2 class="sec">图表分析<span class="en">CHARTS</span></h2>
<section class="charts">
__CHARTS__
</section>

<h2 class="sec">对局明细<span class="en">MATCH LOG</span></h2>
<div class="table-wrap">
  <table id="match-table">
    <thead>
      <tr>
        <th data-key="iso_time">时间<span class="arr" data-arr="iso_time"></span></th>
        <th data-key="mode">模式<span class="arr" data-arr="mode"></span></th>
        <th data-key="hero">英雄<span class="arr" data-arr="hero"></span></th>
        <th data-key="result">结果<span class="arr" data-arr="result"></span></th>
        <th data-key="kda">KDA<span class="arr" data-arr="kda"></span></th>
        <th data-key="rating">评分<span class="arr" data-arr="rating"></span></th>
        <th data-key="duration">时长<span class="arr" data-arr="duration"></span></th>
      </tr>
    </thead>
    <tbody id="match-body"></tbody>
  </table>
</div>
<div class="table-note">提示：点击列头排序（再次点击切换升/降序）；绿色行 = 胜利，红色行 = 失败；表格过窄时可左右滑动。</div>

<h2 class="sec">英雄池汇总<span class="en">HERO POOL</span></h2>
<div class="table-wrap">
  <table>
    <thead>
      <tr><th>英雄</th><th>局数</th><th>胜率</th><th>场均 KDA</th><th>场均评分</th></tr>
    </thead>
    <tbody id="hero-body"></tbody>
  </table>
</div>

<footer>
  王者荣耀 · 对局数据仪表盘 — 单文件本地生成 · <b>__GEN_TIME__</b><br>
  无任何外部依赖，双击即可离线浏览
</footer>

</div>

<script>
"use strict";
var MATCHES = __DATA__;
var PERIODS = {"凌晨":[0,6],"上午":[6,12],"中午":[12,14],"下午":[14,18],"晚间":[18,24]};
var state = {hero:"全部", mode:"全部", result:"全部", period:"全部", sortKey:"iso_time", sortDir:-1};

function heroLabel(m){ return m.hero || "未知"; }
function periodOf(m){
  var h = m.hour;
  if(h === null || h === undefined) return null;
  for(var k in PERIODS){
    var r = PERIODS[k];
    if(h >= r[0] && h < r[1]) return k;
  }
  return null;
}
function num(v){ return (v === null || v === undefined || isNaN(v)) ? 0 : Number(v); }
function fmt(v, d){ return (v === null || v === undefined) ? "—" : v; }

function filtered(){
  return MATCHES.filter(function(m){
    if(state.hero !== "全部" && heroLabel(m) !== state.hero) return false;
    if(state.mode !== "全部" && m.mode !== state.mode) return false;
    if(state.result !== "全部" && m.result !== state.result) return false;
    if(state.period !== "全部" && periodOf(m) !== state.period) return false;
    return true;
  });
}

/* ---------- 统计卡片 ---------- */
function renderStats(list){
  var n = list.length;
  var wins = 0, deaths = 0, kdaSum = 0, mvp = 0;
  list.forEach(function(m){
    wins += (m.win === 1) ? 1 : 0;
    deaths += num(m.deaths);
    kdaSum += num(m.kda_val);
    mvp += (m.mvp || 0);
  });
  var wr = n ? wins / n * 100 : 0;
  var avgDeaths = n ? deaths / n : 0;
  var avgKda = n ? kdaSum / n : 0;

  var sorted = list.slice().sort(function(a,b){
    return String(a.iso_time || "").localeCompare(String(b.iso_time || ""));
  });
  var cur = 0, best = 0;
  sorted.forEach(function(m){
    if(m.win === 1){ cur++; if(cur > best) best = cur; } else { cur = 0; }
  });

  document.getElementById("st-total").textContent = n;
  document.getElementById("st-total-foot").textContent = "胜 " + wins + " / 负 " + (n - wins);
  document.getElementById("st-winrate").textContent = wr.toFixed(1) + "%";
  document.getElementById("st-winrate-foot").textContent = n ? (wins + "胜 / " + n + "局") : "无数据";
  document.getElementById("st-deaths").textContent = avgDeaths.toFixed(2);
  document.getElementById("st-kda").textContent = avgKda.toFixed(2);
  document.getElementById("st-mvp").textContent = mvp;
  document.getElementById("st-streak").textContent = best;
}

/* ---------- 对局表 ---------- */
var SORTERS = {
  iso_time: function(m){ return String(m.iso_time || ""); },
  mode: function(m){ return String(m.mode || ""); },
  hero: function(m){ return heroLabel(m); },
  result: function(m){ return (m.win === 1) ? 1 : 0; },
  kda: function(m){ return num(m.kda_val); },
  rating: function(m){ return num(m.rating); },
  duration: function(m){ return num(m.duration_min); }
};
function kdaText(m){
  return '<span class="kda"><b>' + fmt(m.kills) + '/' + fmt(m.deaths) + '/' + fmt(m.assists) +
         '</b> <span>(' + num(m.kda_val).toFixed(2) + ')</span></span>';
}
function renderTable(list){
  var key = state.sortKey, dir = state.sortDir;
  var getter = SORTERS[key] || SORTERS.iso_time;
  var rows = list.slice().sort(function(a,b){
    var va = getter(a), vb = getter(b);
    if(typeof va === "string" || typeof vb === "string"){
      var c = String(va).localeCompare(String(vb), "zh-Hans-CN");
      return c * dir;
    }
    return (va - vb) * dir;
  });
  var html = rows.map(function(m){
    var cls = (m.win === 1) ? "win" : "loss";
    var pill = (m.win === 1)
      ? '<span class="pill w">胜利</span>'
      : '<span class="pill l">失败</span>';
    return '<tr class="' + cls + '">' +
      '<td class="muted">' + fmt(m.datetime) + '</td>' +
      '<td class="muted">' + fmt(m.mode) + '</td>' +
      '<td class="hero-name">' + fmt(heroLabel(m)) + '</td>' +
      '<td>' + pill + '</td>' +
      '<td>' + kdaText(m) + '</td>' +
      '<td>' + fmt(m.rating) + '</td>' +
      '<td class="muted">' + fmt(m.duration_min) + ' 分</td>' +
      '</tr>';
  }).join("");
  if(!rows.length){
    html = '<tr><td colspan="7" class="muted" style="text-align:center;padding:24px">当前筛选条件下没有对局</td></tr>';
  }
  document.getElementById("match-body").innerHTML = html;
  document.querySelectorAll("thead .arr").forEach(function(el){
    el.textContent = (el.getAttribute("data-arr") === key) ? (dir === 1 ? "▲" : "▼") : "";
  });
}

/* ---------- 英雄池 ---------- */
function renderHeroPool(list){
  var map = {};
  list.forEach(function(m){
    var h = heroLabel(m);
    if(!map[h]) map[h] = {games:0, wins:0, kda:0, rating:0};
    var o = map[h];
    o.games++;
    if(m.win === 1) o.wins++;
    o.kda += num(m.kda_val);
    o.rating += num(m.rating);
  });
  var arr = Object.keys(map).map(function(h){
    var o = map[h];
    return {hero:h, games:o.games, wins:o.wins,
            wr:o.games ? o.wins/o.games*100 : 0,
            kda:o.games ? o.kda/o.games : 0,
            rating:o.games ? o.rating/o.games : 0};
  }).sort(function(a,b){
    return b.games - a.games || b.wr - a.wr || a.hero.localeCompare(b.hero, "zh-Hans-CN");
  });
  var html = arr.map(function(o){
    return '<tr><td class="hero-name">' + o.hero + '</td>' +
      '<td>' + o.games + '</td>' +
      '<td style="color:' + (o.wr >= 50 ? 'var(--green)' : '#e07063') + '">' + o.wr.toFixed(1) + '%</td>' +
      '<td>' + o.kda.toFixed(2) + '</td>' +
      '<td>' + o.rating.toFixed(1) + '</td></tr>';
  }).join("");
  if(!arr.length){
    html = '<tr><td colspan="5" class="muted" style="text-align:center;padding:24px">当前筛选条件下没有对局</td></tr>';
  }
  document.getElementById("hero-body").innerHTML = html;
}

/* ---------- 筛选控件 ---------- */
function uniqSorted(keyFn){
  var seen = {};
  MATCHES.forEach(function(m){ seen[keyFn(m)] = (seen[keyFn(m)] || 0) + 1; });
  return Object.keys(seen).sort(function(a,b){
    return seen[b] - seen[a] || a.localeCompare(b, "zh-Hans-CN");
  });
}
function initFilters(){
  var heroSel = document.getElementById("f-hero");
  uniqSorted(heroLabel).forEach(function(h){
    var op = document.createElement("option");
    op.value = h; op.textContent = h;
    heroSel.appendChild(op);
  });
  var modeSel = document.getElementById("f-mode");
  uniqSorted(function(m){ return m.mode || "未知"; }).forEach(function(v){
    var op = document.createElement("option");
    op.value = v; op.textContent = v;
    modeSel.appendChild(op);
  });

  function bind(id, prop){
    document.getElementById(id).addEventListener("change", function(e){
      state[prop] = e.target.value;
      refresh();
    });
  }
  bind("f-hero","hero"); bind("f-mode","mode"); bind("f-result","result"); bind("f-period","period");

  document.querySelectorAll("#match-table thead th").forEach(function(th){
    th.addEventListener("click", function(){
      var k = th.getAttribute("data-key");
      if(state.sortKey === k){ state.sortDir = -state.sortDir; }
      else { state.sortKey = k; state.sortDir = (k === "iso_time" || k === "mode" || k === "hero") ? -1 : -1; }
      refresh();
    });
  });
}

function refresh(){
  var list = filtered();
  document.getElementById("f-count").textContent =
    "当前显示 " + list.length + " / " + MATCHES.length + " 局";
  renderStats(list);
  renderTable(list);
  renderHeroPool(list);
}

initFilters();
refresh();
</script>
</body>
</html>
"""

html = (TEMPLATE
        .replace("__DATA__", data_json)
        .replace("__CHARTS__", charts_html)
        .replace("__DATE_RANGE__", date_range)
        .replace("__GEN_TIME__", datetime.now().strftime("%Y-%m-%d %H:%M:%S")))

with open(OUT_PATH, "w", encoding="utf-8") as f:
    f.write(html)

size_kb = os.path.getsize(OUT_PATH) / 1024
print(f"OK -> {OUT_PATH}")
print(f"size = {size_kb:.1f} KB, charts = {loaded_charts}/12, matches = {len(matches)}")
