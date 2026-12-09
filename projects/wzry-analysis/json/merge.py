import json, csv, re, os
from datetime import datetime

BASE = r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\matches\json"

def load(name):
    with open(os.path.join(BASE, name), encoding="utf-8") as f:
        return json.load(f)

records = {}
dup_dropped, invalid_dropped = [], []

for i in range(1, 17):
    for r in load(f"batch_{i:02d}.json"):
        rid = r.get("id")
        if not rid:
            continue
        notes = r.get("notes") or ""
        # 无效记录：截到非详情页 / 与前局重复
        is_dup = "同一局" in notes or "重复" in notes and "重复记录" in notes or "重复截图" in notes or "相同" in notes and "疑似重复" in notes
        is_invalid = ("非对局详情" in notes or "非单局详情" in notes or "战绩列表页" in notes
                      or "浏览器" in notes or "抖音" in notes or "快手" in notes
                      or "福利页" in notes or "签到" in notes)
        if rid in records and (is_dup or is_invalid):
            invalid_dropped.append(rid)
            continue
        if is_invalid:
            invalid_dropped.append(rid)
            continue
        if is_dup:
            # 内容与前一局完全相同的重复截图，视为无效
            invalid_dropped.append(rid)
            continue
        records[rid] = r

# 合并手工修复记录（覆盖对应的坏记录）
for f in load("fixups.json"):
    base_id = f["id"].replace("fix", "")
    if base_id in records:
        del records[base_id]
    records[f["id"]] = f

# m102 用户明确放弃
records.pop("m102", None)

# 规范化 + 排序
def norm(r):
    kda = r.get("kda") or ""
    m = re.match(r"(\d+)\s*/\s*(\d+)\s*/\s*(\d+)", str(kda))
    k, d, a = (int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else (None, None, None)
    dt = r.get("datetime") or ""
    mm = re.match(r"(\d{2})-(\d{2})\s+(\d{2}):(\d{2})", dt)
    iso = f"2026-{mm.group(1)}-{mm.group(2)} {mm.group(3)}:{mm.group(4)}" if mm else None
    dur = r.get("duration")
    if isinstance(dur, str):
        dm = re.search(r"(\d+)", dur)
        dur_min = int(dm.group(1)) if dm else None
    else:
        dur_min = None
    return {
        "id": r.get("id"), "datetime": dt or None, "iso_time": iso,
        "date": iso[:10] if iso else None, "weekday": datetime.strptime(iso[:10], "%Y-%m-%d").weekday() if iso else None,
        "hour": int(mm.group(3)) if mm else None,
        "mode": r.get("mode"), "party": r.get("party") or "单排",
        "result": r.get("result"), "win": 1 if r.get("result") == "胜利" else 0 if r.get("result") == "失败" else None,
        "score": r.get("score"), "duration_min": dur_min, "economy": r.get("economy"),
        "hero": r.get("hero"), "kills": k, "deaths": d, "assists": a,
        "kda_val": round((k + a) / d, 2) if k is not None and d else None,
        "rating": r.get("rating"), "bans": r.get("bans"),
        "allies": r.get("allies"), "enemies": r.get("enemies"),
        "notes": r.get("notes"), "detail_available": r.get("rating") is not None,
    }

out = [norm(r) for r in records.values()]
out.sort(key=lambda x: x["iso_time"] or "", reverse=True)

with open(os.path.join(os.path.dirname(BASE), "all_matches.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

# CSV 总表（用户视角核心字段）
cols = ["id","datetime","date","weekday","hour","mode","party","result","win","hero","kills","deaths","assists","kda_val","rating","duration_min","score","economy","detail_available","notes"]
with open(os.path.join(os.path.dirname(BASE), "all_matches.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
    w.writeheader()
    for r in out:
        w.writerow(r)

print(f"总记录: {len(out)}")
print(f"剔除无效/重复: {len(invalid_dropped)} -> {sorted(set(invalid_dropped))}")
wins = sum(r["win"] for r in out if r["win"] == 1)
losses = sum(1 for r in out if r["win"] == 0)
nodata = [r["id"] for r in out if not r["detail_available"]]
print(f"胜利 {wins} / 失败 {losses} / 胜率 {wins/(wins+losses)*100:.1f}%")
print(f"缺详情页数据的记录: {nodata}")
