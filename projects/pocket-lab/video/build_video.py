import os, json, subprocess, wave, math
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
FF = r"C:\Users\SKDD.I5-14600KF-SKDD\python-sdk\python3.13.2\Lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v7.1.exe"
SR = 48000
BUILD = os.path.join(ROOT, 'build')
os.makedirs(BUILD, exist_ok=True)

ORDER = ['intro', 'scope', 'real', 'spec', 'out', 'proto', 'export', 'outro']
META = {
    'intro':  dict(offset=2.030, dur=13.290),
    'scope':  dict(offset=2.028, dur=20.450),
    'real':   dict(offset=2.737, dur=22.008),
    'spec':   dict(offset=2.010, dur=16.007),
    'out':    dict(offset=1.980, dur=16.000),
    'proto':  dict(offset=2.050, dur=26.785),
    'export': dict(offset=2.040, dur=10.510),
    'outro':  dict(offset=2.040, dur=7.508),
}
CUES = {
    'intro':  [0.30, 3.20, 6.20],
    'scope':  [0.30, 5.80, 11.50, 15.20],
    'real':   [0.40, 4.00, 9.70, 12.50, 18.20],
    'spec':   [0.35, 3.00, 7.70, 11.00],
    'out':    [0.40, 3.00, 9.30],
    'proto':  [0.40, 4.70, 10.30, 16.50, 23.00],
    'export': [0.40, 4.20, 7.60],
    'outro':  [0.60],
}

sched = json.load(open(os.path.join(ROOT, 'timings.json'), encoding='utf-8'))
scenemap = {s['id']: s for s in sched['scenes']}
lines = {x['scene']: x['lines'] for x in json.load(open(os.path.join(ROOT, 'lines.json'), encoding='utf-8'))}

def read_wav(path):
    with wave.open(path, 'rb') as w:
        sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
        raw = w.readframes(n)
    assert sr == SR, (path, sr)
    a = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    a = a.reshape(-1, 2) if ch == 2 else np.stack([a, a], 1)
    return a

def trim_silence(a, thresh=0.004, keep=0.025):
    env = np.abs(a).max(1)
    idx = np.where(env > thresh)[0]
    if len(idx) == 0:
        return a
    s = max(0, idx[0] - int(keep * SR))
    e = min(len(a), idx[-1] + int(keep * SR))
    return a[s:e]

total = 0.0
starts = {}
for sid in ORDER:
    starts[sid] = total
    total += META[sid]['dur']
total = round(total, 3)
master = np.zeros((int(math.ceil(total * SR)) + SR // 2, 2), dtype=np.float32)
report = []
for sid in ORDER:
    items = lines[sid]
    cues = CUES[sid]
    assert len(items) == len(cues), (sid, len(items), len(cues))
    for i, (item, cue) in enumerate(zip(items, cues)):
        a = trim_silence(read_wav(item['wav']))
        a = a.copy()
        peak = float(np.max(np.abs(a))) or 1.0
        a *= 0.82 / peak
        fade = int(0.008 * SR)
        a[:fade] *= np.linspace(0, 1, fade)[:, None]
        a[-fade:] *= np.linspace(1, 0, fade)[:, None]
        off = int(round((starts[sid] + cue) * SR))
        end = (off + len(a)) / SR
        scene_end = starts[sid] + META[sid]['dur']
        assert end <= scene_end + 0.02, (sid, i + 1, round(end, 2), round(scene_end, 2))
        master[off:off + len(a)] += a
        report.append(dict(scene=sid, line=i + 1, cue=round(starts[sid] + cue, 3),
                           end=round(end, 3), text=item['text']))
        print(f'{sid:6s} #{i + 1}  {starts[sid] + cue:7.2f} -> {end:7.2f}  ({end - starts[sid] - cue:4.2f}s)  {item["text"]}')

master = master[:int(round(total * SR))]
# gentle ending fade so the last frame does not click
fade = int(0.45 * SR)
master[-fade:] *= np.linspace(1, 0, fade)[:, None]
peak = float(np.max(np.abs(master))) or 1.0
if peak > 0.96:
    master *= 0.96 / peak
wav_out = os.path.join(ROOT, 'narration_scenes.wav')
with wave.open(wav_out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(master, -1, 1) * 32767).astype(np.int16).tobytes())
print('audio', wav_out, 'total', total)

json.dump(dict(total=total, scenes=[dict(id=s, start=round(starts[s], 3), dur=META[s]['dur'],
                                        offset=META[s]['offset']) for s in ORDER],
               lines=report), open(os.path.join(ROOT, 'build_plan.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=2)

# ── encode scenes ─────────────────────────────────────────────
for sid in ORDER:
    src = os.path.join(ROOT, 'scenes', f'{sid}.webm')
    dst = os.path.join(BUILD, f'{sid}.mp4')
    d = META[sid]
    vf = 'scale=1920:1080,setsar=1,fps=25,tpad=stop_mode=clone:stop_duration=2'
    cmd = [FF, '-y', '-loglevel', 'error', '-i', src,
           '-ss', f'{d["offset"]:.3f}', '-t', f'{d["dur"]:.3f}',
           '-vf', vf, '-an', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
           '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-r', '25',
           '-movflags', '+faststart', dst]
    subprocess.run(cmd, check=True)
    print('clip', sid, os.path.getsize(dst) // 1024, 'KB')

with open(os.path.join(BUILD, 'list.txt'), 'w', encoding='utf-8') as f:
    for sid in ORDER:
        f.write("file '{}'\n".format(os.path.join(BUILD, f'{sid}.mp4').replace('\\', '/')))

silent = os.path.join(BUILD, 'video_silent.mp4')
subprocess.run([FF, '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0',
                '-i', os.path.join(BUILD, 'list.txt'), '-c', 'copy', silent], check=True)

faded = os.path.join(BUILD, 'video_faded.mp4')
subprocess.run([FF, '-y', '-loglevel', 'error', '-i', silent,
                '-vf', f'fade=t=out:st={total - 0.9:.3f}:d=0.9', '-an',
                '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-r', '25',
                '-movflags', '+faststart', faded], check=True)

final = os.path.join(ROOT, '口袋实验室-演示.mp4')
subprocess.run([FF, '-y', '-loglevel', 'error', '-i', faded, '-i', wav_out,
                '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2',
                '-shortest', '-movflags', '+faststart', final], check=True)
print('final', final, os.path.getsize(final) // (1024 * 1024), 'MB')