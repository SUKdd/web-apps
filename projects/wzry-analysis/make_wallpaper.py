# -*- coding: utf-8 -*-
"""生成手机壁纸版速查卡（1260x2800，SKdd 专用）并 ADB 推送到手机相册"""
from PIL import Image, ImageDraw, ImageFont
import os

W, H = 1260, 2800
BG = (18, 18, 34)
GOLD = (212, 175, 55)
RED = (192, 57, 43)
GREEN = (46, 125, 50)
WHITE = (240, 240, 240)
GRAY = (150, 150, 160)
CARD = (28, 28, 52)

def font(size, bold=False):
    names = ['msyhbd.ttc'] if bold else ['msyh.ttc']
    for n in names:
        try:
            return ImageFont.truetype(f'C:/Windows/Fonts/{n}', size)
        except Exception:
            continue
    return ImageFont.truetype('C:/Windows/Fonts/simhei.ttf', size)

img = Image.new('RGB', (W, H), BG)
dr = ImageDraw.Draw(img)

def card(y, h, title, lines, accent=GOLD, title_size=44, text_size=34):
    dr.rounded_rectangle([40, y, W-40, y+h], radius=28, fill=CARD)
    dr.rounded_rectangle([40, y, 56, y+h], radius=8, fill=accent)
    dr.text((80, y+24), title, font=font(title_size, True), fill=accent)
    ty = y + 24 + title_size + 22
    for line in lines:
        color = WHITE
        prefix = ''
        if line.startswith('!'):
            color = (255, 138, 128); prefix = '⛔ '; line = line[1:]
        elif line.startswith('^'):
            color = (129, 199, 132); prefix = '✓ '; line = line[1:]
        dr.text((88, ty), prefix + line, font=font(text_size), fill=color)
        ty += text_size + 16
    return y + h

# 顶部标题
dr.text((W//2, 90), 'SKdd 上分速查卡', font=font(72, True), fill=GOLD, anchor='mm')
dr.text((W//2, 170), '197 局数据驱动 · 每局必看', font=font(36), fill=GRAY, anchor='mm')
dr.line([60, 220, W-60, 220], fill=GOLD, width=3)

y = 250
y = card(y, 380, '⚖ 四条铁律', [
    '死亡 ≤ 5（≤3 次胜率 79%，≥8 次 23%）',
    '3 连败 → 立即下线',
    '连胜被终结 → 休息 20 分钟（下局 25%）',
    '每天 ≤ 8 局，中午 12-13 点不上分',
], accent=RED)

y += 24
y = card(y, 480, '📊 局内仪表盘（每 2 分钟瞄一眼）', [
    'KDA > 3 → 全胜信号（30/30），接管指挥',
    'KDA < 1 → 苟住带线，等队友开团',
    '死 3 次 → 必有助攻再进团',
    '8 分钟落后 1.5K → 减伤模式不开团',
    '21 分+膀胱局 → 胜率最低，别恋战',
], accent=GOLD)

y += 24
y = card(y, 340, '🕐 黄金时段', [
    '上午 8-11 点 66% / 周日下午 90%',
    '周四晚 77% / 周六晚 80%',
    '!中午 21% / 18 点 27% 别碰',
    '!深夜 22 点后速败率高',
], accent=(129, 199, 132))

y += 24
y = card(y, 300, '🦸 三件套（只带这三个）', [
    '影 打野 85局57%（胜局死4.4）',
    '孙权 射手 21局62%（死亡脱钩）',
    '朵莉亚 游走 11局55%（评分7.96）',
    '!练英雄局 44% 胜率 → 放匹配',
], accent=(100, 181, 246))

y += 24
y = card(y, 300, '⚡ 教官流东皇（打野）', [
    '圣杯第 2 件（蓝不空球不停）',
    '不是开团手：2 进场 1 开转大锁 C',
    '大招吸经济最高的 C 位',
    '实战 17 局 59%（旧 36%）',
], accent=(240, 98, 146))

y += 24
y = card(y, 260, '🤝 双排与禁选', [
    '漩衍 78% / 神秘胖仔 58% 优先约',
    '!禁：花木兰（100%败）→ 影',
    '!东皇怕后羿 / 朵莉亚怕芈月',
    '!练英雄前 2 局 44% → 放匹配',
], accent=(255, 167, 38))

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'SKdd速查卡.png')
img.save(out, 'PNG')
print('WALLPAPER_DONE', os.path.getsize(out)//1024, 'KB')
