import numpy as np
from scipy import signal
from scipy.io import wavfile
import math

SR = 48000
DUR = 30.0
N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(20261021)

mix = np.zeros((N, 2), dtype=np.float64)

def midi_f(m):
    return 440.0 * (2 ** ((m - 69) / 12.0))

def add(sig, start, gain=1.0, pan=0.0):
    i0 = int(start * SR)
    if i0 >= N:
        return
    if i0 < 0:
        sig = sig[-i0:]
        i0 = 0
    n = min(len(sig), N - i0)
    if n <= 0:
        return
    sig = sig[:n] * gain
    l = math.cos((pan + 1) * math.pi / 4)
    r = math.sin((pan + 1) * math.pi / 4)
    mix[i0:i0+n, 0] += sig * l
    mix[i0:i0+n, 1] += sig * r

def env_adsr(n, a, d, s_level, r, sustain=None):
    a_n = max(1, int(a * SR))
    d_n = max(1, int(d * SR))
    r_n = max(1, int(r * SR))
    if sustain is None:
        sustain = max(0, n - a_n - d_n - r_n)
    e = np.ones(n)
    e[:min(a_n, n)] = np.linspace(0, 1, min(a_n, n)) ** 1.4
    d_end = min(a_n + d_n, n)
    if d_end > a_n:
        e[a_n:d_end] = 1 + (s_level - 1) * np.linspace(0, 1, d_end - a_n)
    e[d_end:] = s_level
    if r_n > 0:
        r_start = max(0, n - r_n)
        e[r_start:] *= np.linspace(1, 0, n - r_start) ** 1.6
    return e

def pad_note(m, dur, gain):
    f = midi_f(m)
    n = int(dur * SR)
    tt = np.arange(n) / SR
    e = env_adsr(n, 0.55, 0.9, 0.72, 1.15)
    vib = 1 + 0.0018 * np.sin(2 * np.pi * 0.21 * tt + rng.random() * 6.28)
    sig = np.zeros(n)
    for det, w in [(0.997, 0.5), (1.0, 0.75), (1.0035, 0.5)]:
        ph = 2 * np.pi * f * det * np.cumsum(vib) / SR
        sig += w * (np.sin(ph) + 0.16 * np.sin(2 * ph) + 0.05 * np.sin(3 * ph))
    sig *= e * gain
    return sig

def pluck_note(m, dur=1.1, gain=0.07):
    f = midi_f(m)
    n = int(dur * SR)
    tt = np.arange(n) / SR
    e = np.exp(-tt / 0.28) * (1 - np.exp(-tt / 0.004))
    sig = (np.sin(2 * np.pi * f * tt) + 0.38 * np.sin(4 * np.pi * f * tt) + 0.12 * np.sin(6 * np.pi * f * tt))
    sig *= e * gain
    return sig

def bass_note(m, dur, gain):
    f = midi_f(m)
    n = int(dur * SR)
    tt = np.arange(n) / SR
    e = np.exp(-tt / 1.0) * (1 - np.exp(-tt / 0.008))
    sig = np.sin(2 * np.pi * f * tt) + 0.22 * np.sin(4 * np.pi * f * tt) + 0.06 * np.sin(6 * np.pi * f * tt)
    sig = np.tanh(sig * 1.2) / 1.2
    return sig * e * gain

def kick(gain=0.5):
    n = int(0.45 * SR)
    tt = np.arange(n) / SR
    f = 48 + 78 * np.exp(-tt / 0.045)
    ph = 2 * np.pi * np.cumsum(f) / SR
    e = np.exp(-tt / 0.16) * (1 - np.exp(-tt / 0.002))
    click = rng.normal(0, 1, n) * np.exp(-tt / 0.004) * 0.25
    return (np.sin(ph) * e + click) * gain

def hat(gain=0.06, dur=0.08):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    nz = rng.normal(0, 1, n)
    sos = signal.butter(2, 7000, btype='highpass', fs=SR, output='sos')
    nz = signal.sosfilt(sos, nz)
    e = np.exp(-tt / 0.018)
    return nz * e * gain

def snare(gain=0.1):
    n = int(0.28 * SR)
    tt = np.arange(n) / SR
    nz = rng.normal(0, 1, n)
    sos = signal.butter(2, [900, 5500], btype='bandpass', fs=SR, output='sos')
    nz = signal.sosfilt(sos, nz)
    tone = np.sin(2 * np.pi * 185 * tt) * 0.35
    e = np.exp(-tt / 0.09)
    return (nz * 0.8 + tone) * e * gain

def whoosh(gain=0.09, dur=1.1, pan_start=-0.7, pan_end=0.7):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    nz = rng.normal(0, 1, n)
    sweep = 400 + 2600 * (np.sin(np.pi * tt / dur) ** 1.6)
    # simple time-varying band emphasis via 3 resonant bands
    sig = np.zeros(n)
    for center, amp in [(500, 0.5), (1200, 0.7), (2600, 0.5)]:
        sos = signal.butter(2, [center * 0.6, center * 1.5], btype='bandpass', fs=SR, output='sos')
        sig += signal.sosfilt(sos, nz) * amp
    e = np.sin(np.pi * tt / dur) ** 2.2
    sig *= e * gain
    # pan sweep
    pan = np.linspace(pan_start, pan_end, n)
    l = np.cos((pan + 1) * np.pi / 4)
    r = np.sin((pan + 1) * np.pi / 4)
    i0 = int((max(0.0, 0) + 0) * 0)
    return sig, l, r

def add_stereo(sig, l, r, start):
    i0 = int(start * SR)
    n = min(len(sig), N - i0)
    mix[i0:i0+n, 0] += sig[:n] * l[:n]
    mix[i0:i0+n, 1] += sig[:n] * r[:n]

def boom(gain=0.28):
    n = int(1.2 * SR)
    tt = np.arange(n) / SR
    f = 40 + 36 * np.exp(-tt / 0.1)
    ph = 2 * np.pi * np.cumsum(f) / SR
    e = np.exp(-tt / 0.42) * (1 - np.exp(-tt / 0.003))
    return np.sin(ph) * e * gain

def bell(m, dur=2.4, gain=0.05):
    f = midi_f(m)
    n = int(dur * SR)
    tt = np.arange(n) / SR
    e = np.exp(-tt / 0.75)
    sig = (np.sin(2 * np.pi * f * tt) + 0.28 * np.sin(2 * np.pi * f * 2.01 * tt) + 0.1 * np.sin(2 * np.pi * f * 3.02 * tt))
    return sig * e * gain

# --- harmony ---
bars = [
    ('Bm', [47, 50, 54, 57]),
    ('G',  [43, 47, 50, 55]),
    ('D',  [50, 54, 57, 62]),
    ('A',  [45, 49, 52, 57]),
    ('Bm', [47, 50, 54, 57]),
    ('G',  [43, 47, 50, 55]),
    ('D',  [50, 54, 57, 62]),
    ('A',  [45, 49, 52, 57]),
    ('G',  [43, 47, 50, 55]),
    ('D',  [50, 54, 57, 62]),
    ('A',  [45, 49, 52, 57]),
    ('Bm', [47, 50, 54, 59]),
]
BAR = 2.5

for i, (name, notes) in enumerate(bars):
    t0 = i * BAR
    root = notes[0]
    # pad
    for j, m in enumerate(notes):
        add(pad_note(m + 12, BAR + 1.8, 0.055), t0, pan=(-0.35 + 0.23 * j))
    # bass: beat 1 and beat 3
    add(bass_note(root - 12, 1.35, 0.10), t0, pan=-0.05)
    add(bass_note(root - 12, 1.1, 0.075), t0 + 1.25, pan=-0.05)
    # arpeggio 8ths
    pattern = [notes[0], notes[2], notes[1], notes[3], notes[2], notes[1], notes[3], notes[2]]
    for k in range(8):
        if i < 1 and k < 3:
            continue
        if 22.4 <= t0 + k * 0.3125 < 25.0 and k % 2 == 1:
            continue
        m = pattern[k] + 24
        add(pluck_note(m, 1.2, 0.052 if k % 2 == 0 else 0.038), t0 + k * 0.3125,
            pan=(-0.45 if k % 2 == 0 else 0.45))

# --- drums ---
kick_times = []
tt = 5.0
while tt < 22.45:
    kick_times.append(tt)
    tt += 0.625
for i, kt in enumerate(kick_times):
    g = 0.36 if kt < 13.2 else 0.42
    add(kick(g), kt, pan=0.0)

hat_t = 8.2 + 0.3125
while hat_t < 22.4:
    add(hat(0.045 if int(hat_t * 100) % 2 else 0.03), hat_t, pan=0.28)
    hat_t += 0.625

snare_t = 13.2 + 0.625
beat = 0
while snare_t < 22.4:
    if beat % 2 == 1:
        add(snare(0.06), snare_t, pan=-0.12)
    snare_t += 0.625
    beat += 1

# --- transitions ---
bounds = [3.0, 8.2, 13.2, 18.0, 22.4, 27.0]
for i, b in enumerate(bounds):
    sig, l, r = whoosh(0.06, 1.0, -0.6 if i % 2 == 0 else 0.6, 0.6 if i % 2 == 0 else -0.6)
    add_stereo(sig, l, r, max(0.0, b - 0.55))
    add(boom(0.22 if b not in (27.0,) else 0.3), b, pan=0.0)

# final shimmer
add(bell(90, 3.0, 0.035), 27.55, pan=0.25)
add(bell(78, 3.2, 0.03), 27.9, pan=-0.2)
# soft textural tick at intro
add(hat(0.025, 0.16), 0.9, pan=-0.3)
add(hat(0.022, 0.16), 2.2, pan=0.3)

# --- reverb ---
ir_n = int(1.7 * SR)
ir_t = np.arange(ir_n) / SR
ir = rng.normal(0, 1, (ir_n, 2)) * np.exp(-ir_t / 0.48)[:, None]
sos = signal.butter(2, 6500, btype='lowpass', fs=SR, output='sos')
ir[:, 0] = signal.sosfilt(sos, ir[:, 0])
ir[:, 1] = signal.sosfilt(sos, ir[:, 1])
ir[:, 0] *= np.exp(-ir_t / 0.6)
ir[:, 1] *= np.exp(-ir_t / 0.6)
ir /= np.max(np.abs(ir)) + 1e-9
wet = np.stack([
    signal.fftconvolve(mix[:, 0], ir[:, 0])[:N],
    signal.fftconvolve(mix[:, 1], ir[:, 1])[:N],
], axis=1)
out = mix * 0.86 + wet * 0.22

# gentle high-pass, low shelf-ish, fade
sos_hp = signal.butter(2, 32, btype='highpass', fs=SR, output='sos')
out = signal.sosfilt(sos_hp, out, axis=0)
fade_in = np.linspace(0, 1, int(0.35 * SR))[:, None] ** 1.5
out[:len(fade_in)] *= fade_in
fade_out = np.linspace(1, 0, int(1.5 * SR))[:, None] ** 1.4
out[-len(fade_out):] *= fade_out
peak = np.max(np.abs(out))
out = out / peak * 0.88
out = np.tanh(out * 1.05) / np.tanh(1.05)
out16 = (out * 32767).astype(np.int16)
wavfile.write('promo/video/score.wav', SR, out16)
print('wrote score.wav', out16.shape, 'peak', np.max(np.abs(out16)) / 32767)
