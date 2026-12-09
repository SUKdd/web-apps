# -*- coding: utf-8 -*-
"""《峡谷编年史》自动生成：197 局编年体正文（七卷）+ 太史公曰"""
import json, os
from collections import defaultdict
from datetime import datetime

BASE = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(BASE, 'all_matches.json'), encoding='utf-8'))
det = [r for r in data if r['win'] is not None]
det.sort(key=lambda x: x['iso_time'] or '')

SHICHEN = ['子','丑','寅','卯','辰','巳','午','未','申','酉','戌','亥']
def shichen(h):
    if h is None: return '时辰不详'
    idx = ((h + 1) % 24) // 2
    return SHICHEN[idx] + '时'

def kill_diff(r):
    s = r.get('score')
    if s and ':' in str(s):
        import re
        m = re.match(r'(\d+):(\d+)', str(s))
        if m: return int(m.group(1)) - int(m.group(2))
    return None

def grade(r):
    kd = kill_diff(r)
    if r['win'] == 1:
        if kd is not None and kd >= 10: return '大捷'
        if kd is not None and kd < 0: return '险胜'
        return '克之'
    else:
        if kd is not None and -5 <= kd < 0: return '惜败'
        if kd is not None and kd <= -10: return '大溃'
        return '败绩'

def line(r):
    dt = r['datetime']  # MM-DD HH:MM
    h = r.get('hour')
    sc = shichen(h)
    hero = r.get('hero') or '无名之将'
    k, d_, a = r['kills'], r['deaths'], r['assists']
    g = grade(r)
    rt = r.get('rating')
    rt_s = f"，评{rt}" if isinstance(rt, (int, float)) else ''
    res = '大捷' if g == '大捷' else ('克之' if r['win'] else g)
    party = ('，偕五排同袍共战' if r.get('party') and '五排' in r.get('party') else '')
    extra = ''
    for p in (r.get('allies') or []):
        if p.get('name') == 'SKdd' and p.get('badge'):
            extra = '，膺' + p['badge'].replace('金牌', '金印').replace('银牌', '银印').replace('铜牌', '铜印')
    if extra and rt_s.endswith('。'): rt_s = rt_s[:-1]
    return f"{dt[:2]}月{dt[3:5]}日，{sc}，SKdd 将{hero}，{res}{party}。斩{k}擒{d_}纵{a}{rt_s}。{extra}"

PERIODS = [
    ('卷一 · 九月上旬：初入峡谷（09-03 ~ 09-06）', '2026-09-03', '2026-09-06'),
    ('卷二 · 九月中旬：低谷长夜（09-16 ~ 09-22）', '2026-09-16', '2026-09-22'),
    ('卷三 · 九月下旬：休整回升（09-23 ~ 09-30）', '2026-09-23', '2026-09-30'),
    ('卷四 · 十月朔风：回落与转机（10-01 ~ 10-03）', '2026-10-01', '2026-10-03'),
    ('卷五 · 十月四日：教官流觉醒之夜（10-04）', '2026-10-04', '2026-10-04'),
    ('卷六 · 十月五日：爬坡与鏖战（10-05）', '2026-10-05', '2026-10-05'),
    ('卷七 · 十月六日：晨战与当下（10-06）', '2026-10-06', '2026-10-06'),
]

TAISHIGONG = {
 '卷一': "太史公曰：九月初四至初六，SKdd 三日四十一局，胜二十六，含十二连胜之盛——此其锋锐初露也。然连胜既终，两败继之，盛极而衰之理，已伏于此。观其英雄，朝秦暮楚，虽捷而不固，史家记之，以为后鉴。",
 '卷二': "太史公曰：中旬七日五十七局，胜率四成四，六连败之辱、换将六人之乱，皆在于斯。夫临阵易将，兵家大忌；连败易将，其咎同也。然ssen亦有大乔三连败而悟游走之难、嫦娥力战之勇。败绩累累，非战之罪，实不知己之过也——故有下旬之省。",
 '卷三': "太史公曰：下旬八日六十局，胜率五成五，渐复元气。十二日之间，胜败相衔，如潮汐往复。史家观其东皇十二局而三成三，叹曰：非将之罪，用法之罪也。法装游走，弃长用短，虽廉颇不能守——变法之机，正在酝酿。",
 '卷四': "太史公曰：十月朔，十五局而五胜，疲劳之征也。凡战者，以近待远，以佚待劳——连日鏖战，气竭而不知止，虽孙吴复生，不能为谋。三日廿三局，几近极限。然十月三日一局嫦娥十四死而战，虽败犹荣，其勇可嘉，其智可叹。",
 '卷五': "太史公曰：十月四日，凡十六局，此天命之日也。先是东皇法装十二局三成三，举世皆曰弃之；是日五排既胜，夜半改弦更张，圣杯出而战术新，教官流自此始。一夜两局一胜一负，如种子破土，未足为喜，然三日之后，天下皆知东皇矣。",
 '卷六': "太史公曰：十月五日，十五局十胜，此教官流大成之日也。晨起三局两胜，午后连胜，夜鏖至亥时。孙权十六擒二之MVP、东皇十四纵之豪战，皆在此日。然深夜两局一负，复证亥时用兵之忌。一日之内，胜率六成，教官流之名，自此传矣。",
 '卷七': "太史公曰：十月六日晨，三局二胜，胜率六成七——教官流四日之曲线，自三成三而五成，而六成，而六成七，如日之升。死亡渐减，胜势渐固。史家至此搁笔：后之来者，将观其所能至也。",
}

out = []
w = out.append
w('# 峡谷编年史')
w('## —— SKdd 二〇二六秋 · 一百九十七局全录（编年体）')
w('')
w('> 史例：胜曰「克之/险胜/大捷」，负曰「败绩/惜败/大溃」；斩=击杀，擒=死亡，纵=助攻；评=系统评分；金/银/铜印=牌位。数据皆出自 all_matches.json，无一虚构。')
w('')

for title, a, b in PERIODS:
    rs = [r for r in det if a <= r['date'] <= b]
    if not rs: continue
    n = len(rs); wins = sum(r['win'] for r in rs)
    mvp = sum(1 for r in rs for p in (r.get('allies') or []) if p.get('name') == 'SKdd' and 'MVP' in (p.get('badge') or ''))
    w(f'## {title}')
    w(f'**本卷 {n} 局，{wins} 胜 {n-wins} 负（{wins/n*100:.0f}%），MVP {mvp} 次。**')
    w('')
    for r in rs:
        w('- ' + line(r))
    w('')
    key = title.split(' ')[0].split('：')[0]
    for k in TAISHIGONG:
        if k in title:
            w('**' + TAISHIGONG[k] + '**')
            w('')
            break

w('## 总论 · 太史公自序')
w('')
w('**凡二百零二局（史录一百九十七，续录五），百有七胜。**始于九月三日辰时嫦娥十四纵之败，讫于十月六日巳时东皇一纵六擒之胜。其间：连胜十二而连败六，MVP 十四，翻盘一。东皇由三成三而至五成九，一变法耳；影八十五局而五成七，一专注耳。')
w('')
w('**太史公曰：上分之道，无他——知己之死（六二而欲五），知时之利（晨昏而避午），知将之长（三件套而已），知止（三败而停）。** 韩信将兵多多益善，SKdd 之局：宁精毋多。后之览者，当知数据不欺、落子无悔。是为记。')
w('')
w('—— 峡谷二十六年十月六日 · GLM-5.3-Flash 谨识（编年正文由脚本自 all_matches.json 生成）')

fn = os.path.join(BASE, '峡谷编年史.md')
open(fn, 'w', encoding='utf-8').write('\n'.join(out))
print('CHRONICLE_DONE', len(out), '行', os.path.getsize(fn)//1024, 'KB')
