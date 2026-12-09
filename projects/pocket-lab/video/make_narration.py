import os, json, time, subprocess, urllib.parse, urllib.request, wave, base64
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
NAR = os.path.join(ROOT, 'narration')
os.makedirs(NAR, exist_ok=True)
FF = r"C:\Users\SKDD.I5-14600KF-SKDD\python-sdk\python3.13.2\Lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v7.1.exe"

SEGS = [
    dict(id='intro', chapter='口袋实验室', lead=0.95, min_dur=6.5,
         caption='浏览器里的电子实验室',
         text='这是我做的口袋实验室。不用装软件，也不用插硬件，打开浏览器，就有一台能真正做实验的电子实验室。'),
    dict(id='scope', chapter='01 · 示波器', lead=0.25, min_dur=12.0,
         caption='双通道示波器：频率、周期、峰峰值、有效值实时测量',
         text='默认是双通道示波器，内置四百四十赫兹正弦波。频率、周期、峰峰值、有效值实时算出来。调时基看细节，调电压档看幅度，触发电平一放，波形就稳住了。'),
    dict(id='real', chapter='02 · 真机示波器', lead=0.25, min_dur=17.0,
         caption='先调密 → STOP 冻结 → 再调疏，不会重影',
         text='真机示波器按实验课的逻辑来。先把时基调密，让一屏塞满很多周期；按 STOP 冻结整段深存储；再把时基调疏，画面还是那一小段，所以不会重影。这是抓波形最常用的方法。'),
    dict(id='spec', chapter='03 · 频谱与李萨如', lead=0.25, min_dur=11.0,
         caption='频谱看频率成分，XY 看两个声道的相位关系',
         text='切到频谱看频率成分；切到 XY 李萨如看两个声道的相位关系。相位差九十度是一个圆，加一点差频，图形会慢慢转起来。'),
    dict(id='out', chapter='04 · 信号输出', lead=0.25, min_dur=11.0,
         caption='电脑当信号源：耳机口两路输出，接真实示波器',
         text='电脑也能当信号源。耳机口输出两路信号，左声道接 CH1，右声道接 CH2，接到真实示波器，就能看到同样的波形和李萨如图。'),
    dict(id='proto', chapter='05 · 通信协议', lead=0.25, min_dur=17.0,
         caption='UART / 以太网 / HDMI / VGA / DP 物理层波形',
         text='通信协议模式把通信原理搬上屏幕。串口一根线，起始位、八个数据位、停止位逐位发送；以太网看 4B5B 和 MLT-3，千兆是四对线同时收发；还有 HDMI、VGA、DisplayPort 的物理层波形，能暂停、单步看。'),
    dict(id='export', chapter='06 · 导出记录', lead=0.25, min_dur=7.5,
         caption='一键导出实验记录：波形 + 测量数据',
         text='做完实验，右上角一键导出记录。波形和测量数据都在一张图里，直接贴进实验报告。'),
    dict(id='outro', chapter='口袋实验室', lead=0.35, min_dur=6.5,
         caption='把实验室装进口袋里',
         text='口袋实验室，把实验室装进口袋里。'),
]

def synth(text, path):
    q = urllib.parse.quote(text)
    url = f'https://fanyi.baidu.com/gettts?lan=zh&text={q}&spd=7&source=web'
    req = urllib.request.Request(url, headers={
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36',
        'Referer': 'https://fanyi.baidu.com/',
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read()
    if len(data) < 4000:
        raise RuntimeError(f'short audio {len(data)} bytes')
    with open(path, 'wb') as f:
        f.write(data)
    return len(data)

def to_wav(src, dst):
    subprocess.run([FF, '-y', '-loglevel', 'error', '-i', src, '-ar', '48000', '-ac', '2', dst], check=True)

def read_wav(path):
    with wave.open(path, 'rb') as w:
        sr = w.getframerate(); ch = w.getnchannels(); n = w.getnframes()
        raw = w.readframes(n)
    a = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if ch == 2: a = a.reshape(-1, 2)
    else: a = np.stack([a, a], axis=1)
    return a, sr

sr = 48000
scenes = []
cursor = 0.0
for i, s in enumerate(SEGS):
    mp3 = os.path.join(NAR, f'{s["id"]}.mp3')
    wav = os.path.join(NAR, f'{s["id"]}.wav')
    for attempt in range(5):
        try:
            size = synth(s['text'], mp3)
            to_wav(mp3, wav)
            break
        except Exception as e:
            print('retry', s['id'], e)
            time.sleep(1.5)
    else:
        raise SystemExit('TTS failed: ' + s['id'])
    a, _ = read_wav(wav)
    dur = len(a) / sr
    scene_dur = max(s['min_dur'], s['lead'] + dur + 0.75)
    scenes.append(dict(id=s['id'], chapter=s['chapter'], caption=s['caption'], text=s['text'],
                       start=round(cursor, 3), dur=round(scene_dur, 3),
                       lead=s['lead'], audio_dur=round(dur, 3),
                       audio_start=round(cursor + s['lead'], 3), wav=wav))
    cursor += scene_dur
    print(f'{s["id"]:8s} mp3={size//1024:4d}KB audio={dur:6.2f}s scene={scene_dur:6.2f}s start={scenes[-1]["start"]:6.2f}s')

total = cursor + 0.8   # tail hold
master = np.zeros((int(total * sr) + sr, 2), dtype=np.float32)
for sc in scenes:
    a, _ = read_wav(sc['wav'])
    # normalize each line to a comfortable peak
    peak = float(np.max(np.abs(a))) or 1.0
    a = a * (0.85 / peak)
    off = int(sc['audio_start'] * sr)
    master[off:off + len(a)] += a
master = master[:int(total * sr)]
peak = float(np.max(np.abs(master))) or 1.0
if peak > 0.98: master *= 0.98 / peak
pcm = (np.clip(master, -1, 1) * 32767).astype(np.int16)
out_wav = os.path.join(ROOT, 'narration.wav')
with wave.open(out_wav, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes(pcm.tobytes())
print('total', round(total, 2), 's ->', out_wav)

# QR code
import qrcode
url = 'https://pocket-lab.app.workbuddy.host/?sharecode=2OVMGAXAV3'
qr = qrcode.QRCode(version=None, error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=10, border=2)
qr.add_data(url); qr.make(fit=True)
img = qr.make_image(fill_color='#07110e', back_color='#eafff7').convert('RGB')
qr_path = os.path.join(ROOT, 'qr.png')
img.save(qr_path)
with open(qr_path, 'rb') as f:
    qr_b64 = base64.b64encode(f.read()).decode()

meta = dict(fps=30, total=round(total, 3), url=url, qr_b64=qr_b64, scenes=scenes)
with open(os.path.join(ROOT, 'timings.json'), 'w', encoding='utf-8') as f:
    json.dump(meta, f, ensure_ascii=False, indent=2)
print('wrote timings.json; qr', img.size)
