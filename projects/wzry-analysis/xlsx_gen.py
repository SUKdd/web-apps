# -*- coding: utf-8 -*-
"""生成 Excel 多维工作簿：6 个 sheet 带条件格式/冻结/样式"""
import json, os, re
from collections import defaultdict
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

BASE = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(BASE, 'all_matches.json'), encoding='utf-8'))
det = [r for r in data if r['win'] is not None]
det.sort(key=lambda x: x['iso_time'] or '')

wb = Workbook()
HDR_FILL = PatternFill('solid', fgColor='B03A2E')
HDR_FONT = Font(name='微软雅黑', size=10, bold=True, color='FFFFFF')
WIN_FILL = PatternFill('solid', fgColor='E8F5E9')
LOSE_FILL = PatternFill('solid', fgColor='FFEBEE')
THIN = Border(*[Side(style='thin', color='CCCCCC')]*4)

def style_header(ws, ncols, row=1):
    for c in range(1, ncols+1):
        cell = ws.cell(row=row, column=c)
        cell.fill = HDR_FILL; cell.font = HDR_FONT
        cell.alignment = Alignment(horizontal='center', vertical='center')
    ws.freeze_panes = ws.cell(row=row+1, column=1)

def autow(ws, widths):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w

# ===== Sheet1 对局总表 =====
ws = wb.active; ws.title = '对局总表'
cols = ['编号','日期时间','模式','组队','结果','英雄','K/D/A','KDA值','评分','时长(分)','比分','经济差','备注']
ws.append(cols)
for r in det:
    ws.append([r['id'], r['datetime'], r.get('mode'), r.get('party') or '单排', r['result'],
               r.get('hero') or '未知', f"{r.get('kills')}/{r.get('deaths')}/{r.get('assists')}" if r.get('kills') is not None else '-',
               r.get('kda_val'), r.get('rating'), r.get('duration_min'), r.get('score'), r.get('economy'),
               (r.get('notes') or '')[:50]])
for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
    win = row[4].value == '胜利'
    fill = WIN_FILL if win else LOSE_FILL
    for cell in row:
        cell.border = THIN
        cell.fill = fill
        cell.font = Font(name='微软雅黑', size=9)
    row[4].font = Font(name='微软雅黑', size=9, bold=True, color='2E7D32' if win else 'C62828')
style_header(ws, len(cols))
autow(ws, [8,12,9,7,6,9,9,7,6,8,9,12,40])

# ===== Sheet2 每日汇总 =====
ws2 = wb.create_sheet('每日汇总')
daily = defaultdict(list)
for r in det: daily[r['date']].append(r)
ws2.append(['日期','星期','局数','胜','负','胜率','场均死亡','场均评分'])
wd = ['周一','周二','周三','周四','周五','周六','周日']
from datetime import datetime
for d in sorted(daily, reverse=True):
    rs = daily[d]
    ws2.append([d, wd[datetime.strptime(d,'%Y-%m-%d').weekday()], len(rs),
                sum(r['win'] for r in rs), len(rs)-sum(r['win'] for r in rs),
                f"{sum(r['win'] for r in rs)/len(rs)*100:.0f}%",
                round(sum(r['deaths'] or 0 for r in rs)/len(rs),1),
                round(sum(r['rating'] for r in rs if isinstance(r.get('rating'),(int,float)))/max(1,len([r for r in rs if isinstance(r.get('rating'),(int,float))])),2)])
for row in ws2.iter_rows(min_row=2, max_row=ws2.max_row):
    wr = int(str(row[5].value).rstrip('%'))
    row[5].fill = PatternFill('solid', fgColor='A5D6A7' if wr>=60 else ('FFF59D' if wr>=40 else 'EF9A9A'))
style_header(ws2, 8)
autow(ws2, [11,7,6,5,5,7,9,9])

# ===== Sheet3 英雄汇总 =====
ws3 = wb.create_sheet('英雄汇总')
hs = defaultdict(lambda: {'n':0,'w':0,'k':0,'d':0,'a':0,'r':0.0,'rn':0})
for r in det:
    h = r.get('hero')
    if not h or h in ('未知','null'): continue
    s = hs[h]; s['n']+=1; s['w'] += 1 if r['win']==1 else 0
    if r.get('kills') is not None:
        s['k']+=r['kills']; s['d']+=r['deaths']; s['a']+=r['assists']
    if isinstance(r.get('rating'),(int,float)): s['r']+=r['rating']; s['rn']+=1
ws3.append(['英雄','局数','胜','负','胜率','场均K/D/A','场均评分'])
for h, s in sorted(hs.items(), key=lambda x:-x[1]['n']):
    ws3.append([h, s['n'], s['w'], s['n']-s['w'], f"{s['w']/s['n']*100:.0f}%",
                f"{s['k']/s['n']:.1f}/{s['d']/s['n']:.1f}/{s['a']/s['n']:.1f}" if s['n'] else '-',
                round(s['r']/s['rn'],2) if s['rn'] else '-'])
for row in ws3.iter_rows(min_row=2, max_row=ws3.max_row):
    wr = int(str(row[4].value).rstrip('%'))
    row[4].fill = PatternFill('solid', fgColor='A5D6A7' if wr>=60 else ('FFF59D' if wr>=45 else 'EF9A9A'))
style_header(ws3, 7)
autow(ws3, [12,6,5,5,7,14,9])

# ===== Sheet4 星期×时段热力 =====
ws4 = wb.create_sheet('星期时段热力')
slot_names = ['凌晨0-7','上午8-11','中午12-13','下午14-17','晚间18-23']
slot_map = lambda h: 0 if h<8 else (1 if h<12 else (2 if h<14 else (3 if h<18 else 4)))
grid = defaultdict(lambda: [0,0])
for r in det:
    if r.get('hour') is None or r.get('weekday') is None: continue
    g = grid[(r['weekday'], slot_map(r['hour']))]
    g[0]+=1; g[1]+=r['win']
ws4.append(['星期'] + slot_names + ['合计'])
wdn = ['周一','周二','周三','周四','周五','周六','周日']
for i, name in enumerate(wdn):
    row = [name]; tot=[0,0]
    for j in range(5):
        n, wcnt = grid.get((i,j),[0,0])
        row.append(f"{wcnt/n*100:.0f}%({n})" if n else '—')
        tot[0]+=n; tot[1]+=wcnt
    row.append(f"{tot[1]/tot[0]*100:.0f}%({tot[0]})" if tot[0] else '—')
    ws4.append(row)
style_header(ws4, 7)
autow(ws4, [7]+[13]*5+[10])

# ===== Sheet5 队友网络 =====
ws5 = wb.create_sheet('队友网络')
mates = defaultdict(lambda: [0,0])
for r in det:
    for p in (r.get('allies') or []):
        nm = p.get('name')
        if nm and nm!='SKdd':
            mates[nm][0]+=1; mates[nm][1]+= 1 if r['win']==1 else 0
ws5.append(['队友','同队局数','同队胜率','备注'])
multi = [(n,s) for n,s in mates.items() if s[0]>=2]
for n,s in sorted(multi, key=lambda x:-x[1][0]):
    note = '★ 最佳拍档' if (n=='漩衍') else ('常驻队友' if n=='神秘胖仔·' else '')
    ws5.append([n, s[0], f"{s[1]/s[0]*100:.0f}%", note])
ws5.append(['（其余单排路人）', f"{len(mates)-len(multi)}人", '—', '各同队1次'])
style_header(ws5, 4)
autow(ws5, [18,10,10,30])

# ===== Sheet6 对位矩阵 =====
ws6 = wb.create_sheet('对位矩阵')
my_mains = ['影','孙权','东皇太一','朵莉亚','嫦娥','云缨']
matchup = defaultdict(lambda: [0,0])
for r in det:
    mh = r.get('hero')
    if mh not in my_mains: continue
    for p in (r.get('enemies') or []):
        eh = p.get('hero')
        if eh and eh not in ('未知','null'):
            matchup[(mh,eh)][0]+=1; matchup[(mh,eh)][1]+= 1 if r['win']==0 else 0
ws6.append(['我的英雄','敌方英雄','对到位数','败率','胜率','解读'])
rows6 = [(m,e,n,l) for (m,e),(n,l) in matchup.items() if n>=3]
rows6.sort(key=lambda x: -x[3]/x[2])
for m,e,n,l in rows6:
    br = l/n*100
    note = '❌ 克制我' if br>=75 else ('⚠️ 略克制' if br>=60 else ('✅ 我克制' if br<=30 else ''))
    ws6.append([m, e, n, f"{br:.0f}%", f"{100-br:.0f}%", note])
style_header(ws6, 6)
autow(ws6, [10,10,9,7,7,12])

out = os.path.join(BASE, '王者荣耀181局多维分析.xlsx')
wb.save(out)
print('XLSX_DONE', round(os.path.getsize(out)/1024), 'KB')
