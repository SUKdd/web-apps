import os, json, time, subprocess, urllib.parse, urllib.request, wave
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(ROOT, 'lines')
os.makedirs(DIR, exist_ok=True)
FF = r"C:\Users\SKDD.I5-14600KF-SKDD\python-sdk\python3.13.2\Lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v7.1.exe"

SCENES = [
    ('intro', [
        '这是我做的口袋实验室。',
        '不用装软件，也不用插硬件，',
        '打开浏览器，就有一台能真正做实验的电子实验室。',
    ]),
    ('scope', [
        '默认是双通道示波器，内置四百四十赫兹正弦波。',
        '频率、周期、峰峰值、有效值实时算出来。',
        '调时基看细节，调电压档看幅度，',
        '触发电平一放，波形就稳住了。',
    ]),
    ('real', [
        '真机示波器按实验课的逻辑来。',
        '先把时基调密，让一屏塞满很多周期；',
        '按 STOP 冻结整段深存储；',
        '再把时基调疏，画面还是那一小段，所以不会重影。',
        '这是抓波形最常用的方法。',
    ]),
    ('spec', [
        '切到频谱看频率成分；',
        '切到 XY 李萨如看两个声道的相位关系。',
        '相位差九十度是一个圆，',
        '加一点差频，图形会慢慢转起来。',
    ]),
    ('out', [
        '电脑也能当信号源。',
        '耳机口输出两路信号，左声道接 CH1，右声道接 CH2，',
        '接到真实示波器，就能看到同样的波形和李萨如图。',
    ]),
    ('proto', [
        '通信协议模式把通信原理搬上屏幕。',
        '串口一根线，起始位、八个数据位、停止位逐位发送；',
        '以太网看 4B5B 和 MLT-3，千兆是四对线同时收发；',
        '还有 HDMI、VGA、DisplayPort 的物理层波形，',
        '能暂停、单步看。',
    ]),
    ('export', [
        '做完实验，右上角一键导出记录。',
        '波形和测量数据都在一张图里，',
        '直接贴进实验报告。',
    ]),
    ('outro', [
        '口袋实验室，把实验室装进口袋里。',
    ]),
]

def synth(text, path):
    q = urllib.parse.quote(text)
    url = f'https://fanyi.baidu.com/gettts?lan=zh&text={q}&spd=6&source=web'
    req = urllib.request.Request(url, headers={
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36',
        'Referer': 'https://fanyi.baidu.com/',
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read()
    if len(data) < 3000:
        raise RuntimeError(f'short audio {len(data)} bytes')
    with open(path, 'wb') as f:
        f.write(data)

def to_wav(src, dst):
    subprocess.run([FF, '-y', '-loglevel', 'error', '-i', src, '-ar', '48000', '-ac', '2', dst], check=True)

def dur_of(path):
    with wave.open(path, 'rb') as w:
        return w.getnframes() / w.getframerate()

out = []
for sid, lines in SCENES:
    sdir = os.path.join(DIR, sid)
    os.makedirs(sdir, exist_ok=True)
    items = []
    for i, text in enumerate(lines):
        mp3 = os.path.join(sdir, f'{i + 1}.mp3')
        wav = os.path.join(sdir, f'{i + 1}.wav')
        for attempt in range(5):
            try:
                synth(text, mp3)
                to_wav(mp3, wav)
                break
            except Exception as e:
                print('retry', sid, i + 1, e)
                time.sleep(1.5)
        else:
            raise SystemExit(f'TTS failed: {sid} #{i + 1}')
        d = dur_of(wav)
        items.append(dict(text=text, wav=wav, dur=round(d, 3)))
        print(f'{sid:7s} {i + 1}: {d:5.2f}s  {text}')
    total = sum(x['dur'] for x in items)
    print(f'  -> {len(items)} lines, speech total {total:.2f}s')
    out.append(dict(scene=sid, lines=items))

with open(os.path.join(ROOT, 'lines.json'), 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print('wrote lines.json')
