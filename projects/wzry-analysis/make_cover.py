# -*- coding: utf-8 -*-
"""《王者荣耀全鉴》典藏封面：五主力立绘联屏 + 深色渐变 + 金色 typography"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os

W, H = 1240, 1754
desk = r'C:\Users\SKDD.I5-14600KF-SKDD\Desktop'
d = os.path.join(desk, [x for x in os.listdir(desk) if '20026' in x][0])
IMG = os.path.join(d, '_wzry_build', 'images', 'final')

BASE = os.path.dirname(os.path.abspath(__file__))
BANNERS = ['ying_banner.jpg', 'sunquan_banner.jpg', 'donghuang_banner.jpg',
           'duoliya_banner.jpg', 'change_banner.jpg']

def font(size, bold=True):
    names = ['msyhbd.ttc'] if bold else ['msyh.ttc']
    for nm in names:
        try: return ImageFont.truetype(f'C:/Windows/Fonts/{nm}', size)
        except Exception: continue
    return ImageFont.truetype('C:/Windows/Fonts/simhei.ttf', size)

# ---- 1. 五联立绘底图（每张 248×1754 中心裁剪） ----
seg_w = W // len(BANNERS)
base = Image.new('RGB', (W, H))
for i, bn in enumerate(BANNERS):
    img = Image.open(os.path.join(IMG, bn)).convert('RGB')
    bw, bh = img.size
    # cover 裁剪到 seg_w:H
    target_ratio = seg_w / H
    src_ratio = bw / bh
    if src_ratio > target_ratio:
        nw = int(bh * target_ratio); x0 = (bw - nw) // 2
        img = img.crop((x0, 0, x0 + nw, bh))
    else:
        nh = int(bw / target_ratio); y0 = max(0, (bh - nh) // 3)
        img = img.crop((0, y0, bw, y0 + nh))
    img = img.resize((seg_w, H), Image.LANCZOS)
    base.paste(img, (i * seg_w, 0))

# ---- 2. 深色渐变遮罩（顶部 93% → 55% 透明 → 底部 78%）----
overlay = Image.new('RGBA', (W, H))
odr = ImageDraw.Draw(overlay)
for y in range(H):
    t = y / H
    if t < 0.42:
        a = int(245 - t * 120)      # 顶部近全黑（标题区）
    elif t < 0.62:
        a = int(200 - (t - 0.42) * 200)  # 中段渐透（立绘显形）
    else:
        a = int(140 + (t - 0.62) * 260)  # 底部再压暗（文字区）
    odr.line([(0, y), (W, y)], fill=(10, 10, 22, min(255, max(90, a))))
base = Image.alpha_composite(base.convert('RGBA'), overlay).convert('RGB')

# ---- 3. 暗角 ----
vignette = Image.new('L', (W, H), 0)
vd = ImageDraw.Draw(vignette)
vd.ellipse([-W*0.25, -H*0.15, W*1.25, H*1.15], fill=255)
vignette = vignette.filter(ImageFilter.GaussianBlur(120))
black = Image.new('RGB', (W, H), (5, 5, 14))
base = Image.composite(base, black, vignette.point(lambda v: 120 + v * 135 // 255))
dr = ImageDraw.Draw(base)

GOLD = (212, 175, 55)
GOLD_L = (240, 210, 120)
WHITE = (245, 245, 245)
GRAY = (170, 170, 180)

# ---- 4. 金色装饰框 ----
dr.rectangle([26, 26, W-26, H-26], outline=GOLD, width=3)
dr.rectangle([38, 38, W-38, H-38], outline=(120, 100, 40), width=1)
# 四角饰件
for cx, cy in [(26,26),(W-26,26),(26,H-26),(W-26,H-26)]:
    dr.ellipse([cx-7, cy-7, cx+7, cy+7], fill=GOLD)

def center(text, y, f, color):
    dr.text((W//2, y), text, font=f, fill=color, anchor='mm')

# ---- 5. 标题区 ----
center('﹏﹏﹏﹏﹏﹏﹏﹏', 150, font(30), GOLD)
center('王者荣耀', 235, font(60), GOLD_L)
center('全　　鉴', 385, font(150, True), WHITE)
center('合　订　本', 505, font(44), GOLD)
center('兵法 · 历史 · 神话 · 数据 · 理工 —— 学贯中西，通博古今', 585, font(26), GRAY)
dr.line([200, 640, W-200, 640], fill=GOLD, width=2)
center('一步对，步步对', 690, font(34, True), GOLD_L)

# ---- 6. 五部目录（左对齐半透明卡片） ----
parts = [
    ('上篇 · 兵法百科全书', '孙子 / 克劳塞维茨 / 风林火山 / 《九歌》考据 / AI协同特辑'),
    ('中篇 · 对局复盘与技术提升手册', '死亡经济学 · 出装复盘 · 连败管理 · 十四章'),
    ('下篇 · 英雄复习全书', '五虎英雄技能专精'),
    ('附刊 · 王者峡谷理工学报', '概率统计 · NE555熔断器 · 信号分析 · EMC'),
]
ty = 1080
card = Image.new('RGBA', (W-160, 620), (10, 10, 24, 165))
base.paste(Image.new('RGB', (W-160, 620), (12, 12, 26)), (80, ty), card)
dr = ImageDraw.Draw(base)
for t1, t2 in parts:
    dr.text((110, ty+16), t1, font=font(34, True), fill=GOLD_L)
    dr.text((110, ty+62), t2, font=font(22), fill=GRAY)
    ty += 118

# ---- 7. 数据徽章行 ----
by = 1608
badges = [('202 局', 90), ('104 胜', 240), ('胜率 53.0%', 390), ('MVP 14', 560), ('影 85局', 700), ('孙权 21局', 850)]
for txt, bx in badges:
    dr.rounded_rectangle([bx-8, by-14, bx+118, by+40], radius=18, fill=(28, 28, 52), outline=GOLD, width=1)
    dr.text((bx+55, by+13), txt, font=font(24, True), fill=GOLD_L, anchor='mm')

center('GLM × DeepSeek 协同著史 · SKdd 专属 · 2026-10-06', H-62, font(26), GRAY)

out = os.path.join(BASE, '全鉴典藏封面.png')
base.save(out, 'PNG')
print('COVER_DONE', os.path.getsize(out)//1024, 'KB')
# 同步存 PDF 单页
base.convert('RGB').save(os.path.join(BASE, '全鉴典藏封面.pdf'), 'PDF', resolution=150)
print('PDF单页 OK')
