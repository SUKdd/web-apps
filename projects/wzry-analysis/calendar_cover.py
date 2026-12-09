# -*- coding: utf-8 -*-
"""生成 30 天训练日历 .ics + 全鉴封面页 + 推送手机"""
import os
from datetime import datetime, timedelta
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))

# ================= 1. 训练日历 .ics =================
def fmt_dt(dt):
    return dt.strftime('%Y%m%dT%H%M%S')

WHITE = (240, 240, 240)
GRAY = (150, 150, 160)
GOLD = (212, 175, 55)
start_day = datetime(2026, 10, 7)
events = []
def add_ev(title, day_offset, sh, sm, eh, em, desc=''):
    st = start_day + timedelta(days=day_offset, hours=sh, minutes=sm)
    en = start_day + timedelta(days=day_offset, hours=eh, minutes=em)
    events.append((title, st, en, desc))

# 30 天循环排班（按 weekday 规则生成具体事件）
for d in range(30):
    dt = start_day + timedelta(days=d)
    wd = dt.weekday()  # 0=周一
    if wd == 6:  # 周日
        add_ev('🏆 黄金冲分段（胜率90%）', d, 14, 0, 17, 0, '周日下午·只打排位·影/孙权')
        add_ev('🚫 中午禁排位（21%）', d, 12, 0, 14, 0, '全天禁排位提示：中午21%')
    elif wd == 3:  # 周四
        add_ev('📈 晚间双排段（77%）', d, 19, 0, 22, 0, '约漩衍/神秘胖仔 双排')
        add_ev('🚫 中午禁排位（21%）', d, 12, 0, 14, 0, '')
    elif wd == 5:  # 周六
        add_ev('📈 晚间冲分段（80%）', d, 19, 0, 22, 0, '周六晚 80%')
        add_ev('🚫 中午禁排位（21%）', d, 12, 0, 14, 0, '')
    elif wd == 0:  # 周一
        add_ev('🛑 休息日（热力图红区）', d, 12, 0, 23, 0, '周一场均偏低，休整')
    else:
        # 常规日：晚间 19-21 可打（黄金），中午禁，22:30 熔断
        add_ev('📈 晚间排位窗口', d, 19, 0, 21, 30, '≤8局/天；死亡≤5')
        add_ev('🚫 22:30 熔断线', d, 22, 30, 23, 30, '深夜速败高发，强制下线')
        if wd in (1, 2):  # 周二周三中午
            add_ev('🚫 中午禁排位（21-22%）', d, 12, 0, 14, 0, '')

ics = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//SKdd//Training//CN', 'CALSCALE:GREGORIAN']
for i, (title, st, en, desc) in enumerate(events):
    ics += ['BEGIN:VEVENT',
            f'UID:skdd-{i}@training',
            f'DTSTART:{fmt_dt(st)}',
            f'DTEND:{fmt_dt(en)}',
            f'SUMMARY:{title}',
            f'DDESCRIPTION:{desc}',
            'BEGIN:VALARM', 'TRIGGER:-PT10M', 'ACTION:DISPLAY',
            f'DESCRIPTION:{title}', 'END:VALARM',
            'END:VEVENT']
ics.append('END:VCALENDAR')
ics_path = os.path.join(BASE, 'S45训练日历.ics')
open(ics_path, 'w', encoding='utf-8').write('\r\n'.join(ics))
print(f'ICS_DONE {len(events)} 个事件')

# ================= 2. 全鉴封面页 =================
W, H = 1240, 1754
img = Image.new('RGB', (W, H), (14, 14, 30))
dr = ImageDraw.Draw(img)
def font(size, bold=True):
    names = ['msyhbd.ttc'] if bold else ['msyh.ttc']
    for nm in names:
        try: return ImageFont.truetype(f'C:/Windows/Fonts/{nm}', size)
        except Exception: continue
    return ImageFont.truetype('C:/Windows/Fonts/simhei.ttf', size)

# 背景装饰线
for i in range(5):
    y = 200 + i * 30
    dr.line([100, y, W-100, y], fill=(30, 30, 58), width=2)
dr.rectangle([80, 620, W-80, 1134], outline=(212, 175, 55), width=4)
dr.text((W//2, 300), '王者荣耀', font=font(64), fill=(212, 175, 55), anchor='mm')
dr.text((W//2, 420), '全 鉴', font=font(140, True), fill=(240, 240, 240), anchor='mm')
dr.text((W//2, 540), '─── 合 订 本 ───', font=font(36), fill=(150,150,160), anchor='mm')
parts = [
    ('上篇 · 兵法百科全书', '孙子 / 克劳塞维茨 / 风林火山 / 斯多葛 / 《九歌》'),
    ('中篇 · 对局复盘与技术提升手册', '197 局数据诊断 · 十二章 · 六附录'),
    ('下篇 · 英雄复习全书', '五虎英雄技能专精'),
    ('附刊 · 王者峡谷理工学报', '概率统计 · NE555 · 信号分析 · EMC'),
]
ty = 700
for t1, t2 in parts:
    dr.text((W//2, ty), t1, font=font(38, True), fill=WHITE, anchor='mm')
    dr.text((W//2, ty+52), t2, font=font(24), fill=GRAY, anchor='mm')
    ty += 130
dr.text((W//2, 1220), '数据：202 局真实排位 · 2026-09-03 ~ 10-06', font=font(26), fill=GRAY, anchor='mm')
dr.text((W//2, 1290), '一步对，步步对', font=font(44, True), fill=GOLD, anchor='mm')
dr.text((W//2, H-140), 'SKdd 专属 · GLM×DeepSeek 协同著史', font=font(28), fill=GRAY, anchor='mm')
cover_png = os.path.join(BASE, '全鉴封面.png')
img.save(cover_png, 'PNG')
# 转 PDF 单页
cover_pdf = os.path.join(BASE, '全鉴封面.pdf')
img.convert('RGB').save(cover_pdf, 'PDF', resolution=150)
print('COVER_DONE', os.path.getsize(cover_pdf)//1024, 'KB')

# ================= 3. 推送到手机 =================
import subprocess
files = [(ics_path, '/sdcard/Documents/S45训练日历.ics'),
         (os.path.join(BASE, '全鉴封面.pdf'), '/sdcard/Documents/全鉴封面.pdf')]
for local, remote in files:
    r = subprocess.run(['adb', '-s', '10CF2Q0N9Y001M7', 'push', local, remote],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    print(remote, '->', 'PUSHED' if 'pushed' in r.stdout or 'file pushed' in r.stdout else r.stdout[-80:])