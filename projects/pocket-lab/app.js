(() => {
  'use strict';

  /* ── helpers ─────────────────────────────────────────── */
  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));
  const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
  const TAU = Math.PI * 2;
  const RING = 16384;
  const F_MIN = 20;
  const F_MAX = 20000;
  const HINT_KEY = 'pocket-lab-hint-v1';

  const el = {
    statusPod: $('#statusPod'), statusText: $('#statusText'),
    sourceTag: $('#sourceTag'), sourceSeg: $('#sourceSeg'), inputBox: $('#inputBox'), genBox: $('#genBox'),
    deviceSelect: $('#deviceSelect'), connectBtn: $('#connectBtn'),
    chanBadge: $('#chanBadge'), chanHint: $('#chanHint'), levels: $('#levels'),
    levelL: $('#levelL'), levelR: $('#levelR'),
    outBox: $('#outBox'), outDevice: $('#outDevice'), outStart: $('#outStart'),
    outBadge: $('#outBadge'), outHint: $('#outHint'), outLevel: $('#outLevel'),
    outLevelOut: $('#outLevelOut'), outLive: $('#outLive'),
    freq: $('#freq'), freqOut: $('#freqOut'),
    amp: $('#amp'), ampOut: $('#ampOut'),
    offset: $('#offset'), offsetOut: $('#offsetOut'),
    xyOnly: $('#xyOnly'), ratio: $('#ratio'),
    phase: $('#phase'), phaseOut: $('#phaseOut'),
    detune: $('#detune'), detuneOut: $('#detuneOut'),
    monitor: $('#monitor'), monitorSwitch: $('#monitorSwitch'),
    srcLed: $('#srcLed'), srcName: $('#srcName'),
    modeLabel: $('#modeLabel'), rateLabel: $('#rateLabel'),
    screenBox: $('#screenBox'), canvas: $('#screen'),
    screenNote: $('#screenNote'), xyMeta: $('#xyMeta'),
    frozenBadge: $('#frozenBadge'), cursorReadout: $('#cursorReadout'), toast: $('#toast'),
    timebase: $('#timebase'), volts: $('#volts'), trigger: $('#trigger'),
    trigLevel: $('#trigLevel'), freezeBtn: $('#freezeBtn'),
    hudTime: $('#hudTime'), hudTrig: $('#hudTrig'),
    offsetField: $('#offsetField'), screenBottom: $('#screenBottom'),
    readouts: [$('#ro1l'), $('#ro2l'), $('#ro3l'), $('#ro4l'), $('#ro5l'), $('#ro6l')],
    readoutValues: [$('#ro1v'), $('#ro2v'), $('#ro3v'), $('#ro4v'), $('#ro5v'), $('#ro6v')],
    insightTitle: $('#insightTitle'), insightText: $('#insightText'), insightList: $('#insightList'),
    hintBar: $('#hintBar'), hintClose: $('#hintClose'), hintText: $('#hintText'),
    helpDialog: $('#helpDialog'), helpBtn: $('#helpBtn'), helpClose: $('#helpClose'), helpOk: $('#helpOk'),
    exportBtn: $('#exportBtn'),
    scopeDeck: $('#scopeDeck'), realRun: $('#realRun'), realRunText: $('#realRunText'),
    realSingle: $('#realSingle'), realAuto: $('#realAuto'), realPersist: $('#realPersist'),
    realTrigLed: $('#realTrigLed'), realState: $('#realState'),
    realCoup1: $('#realCoup1'), realVolts1: $('#realVolts1'), realPos1: $('#realPos1'),
    realCoup2: $('#realCoup2'), realVolts2: $('#realVolts2'), realPos2: $('#realPos2'),
    realTime: $('#realTime'), realHpos: $('#realHpos'),
    realTrigSrc: $('#realTrigSrc'), realEdge: $('#realEdge'),
    realTrigMode: $('#realTrigMode'), realTrigLevel: $('#realTrigLevel'),
    protoPanel: $('#protoPanel'), protoTag: $('#protoTag'), protoMicro: $('#protoMicro'),
    protoPlay: $('#protoPlay'), protoNext: $('#protoNext'),
    uartBaud: $('#uartBaud'), ethSpeed: $('#ethSpeed'), hdmiFormat: $('#hdmiFormat'),
    vgaFormat: $('#vgaFormat'), dpRate: $('#dpRate'),
    sourcePanel: $('#sourcePanel'), presetPanel: $('#presetPanel'), wiringPanel: $('#wiringPanel')
  };

  const state = {
    mode: 'scope',
    source: 'gen',
    wave: 'sine',
    freq: 440,
    amp: 1,
    offset: 0,
    ratio: 1,
    phase: 0,
    detune: 0,
    timebase: 0.001,
    volts: 0.5,
    trigger: 'auto',
    trigLevel: 0,
    sr: 48000,
    stereo: false,
    channelMode: 'mono',
    inputReady: false,
    deviceId: '',
    outLevel: -18,
    outDeviceId: ''
  };

  const bufL = new Float32Array(RING);
  const bufR = new Float32Array(RING);
  const synthL = new Float32Array(2048);
  const synthR = new Float32Array(2048);
  const genPhase = { x: 0, y: 0 };

  let running = true;
  let lastTs = 0;
  let lastMeasure = 0;
  let lastChannelCheck = 0;
  let xyGain = 1;
  let meas = { freq: null, fx: null, fy: null, vpp: 0, rms: 0, max: 0, min: 0, duty: 0, phase: null };
  let lastSpec = { peakFreq: null, peakDb: null };
  let cursor = null;
  let view = { win: 0, start: 0 };
  let toastTimer = 0;
  let hintDismissed = false;
  let lastInsight = 0;
  let insightSig = '';

  const input = {
    ctx: null, stream: null, src: null, splitter: null,
    anL: null, anR: null, tmpL: null, tmpR: null, ready: false
  };
  const monitor = { ctx: null, osc: null, gain: null };
  const output = {
    ctx: null, oscL: null, oscR: null, delayR: null, merger: null,
    gain: null, comp: null, started: false
  };
  const persist = { canvas: null, ctx: null, w: 0, h: 0 };

  const REAL_POS = 0.3;
  const real = {
    running: true,
    armed: false,
    persist: true,
    timebase: 0.001,
    hpos: 0,
    ch: [
      { volts: 0.5, pos: 0, coupling: 'DC' },
      { volts: 0.5, pos: 0, coupling: 'DC' }
    ],
    trig: { src: 0, edge: 'rising', mode: 'auto', level: 0 },
    trigd: false,
    view: { start: 0, span: 0, sr: 48000, arrL: null, arrR: null, dcL: 0, dcR: 0, live: true },
    snap: null,
    phos: { canvas: null, ctx: null, w: 0, h: 0 }
  };

  const proto = {
    which: 'uart',
    playing: true,
    phase: 0,
    byteIdx: 0,
    byte: 0x41,
    message: 'Pocket Lab',
    baud: 115200,
    eth: 100,
    hdmi: '1080p60',
    vga: '640',
    dp: 'hbr3'
  };
  const twiddle = new Map();

  /* ── canvas ──────────────────────────────────────────── */
  const canvas = el.canvas;
  const ctx = canvas.getContext('2d');
  let W = 0, H = 0, DPR = 1;

  function resizeCanvas() {
    const rect = canvas.getBoundingClientRect();
    W = Math.max(1, Math.round(rect.width));
    H = Math.max(1, Math.round(rect.height));
    DPR = Math.min(2, window.devicePixelRatio || 1);
    canvas.width = Math.round(W * DPR);
    canvas.height = Math.round(H * DPR);
    ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
    if (persist.canvas) {
      persist.canvas.width = Math.round(W * DPR);
      persist.canvas.height = Math.round(H * DPR);
      persist.ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
      persist.w = W; persist.h = H;
      clearPersist();
    }
  }
  if ('ResizeObserver' in window) new ResizeObserver(resizeCanvas).observe(canvas);
  else window.addEventListener('resize', resizeCanvas);

  /* ── FFT ─────────────────────────────────────────────── */
  function getTwiddles(n) {
    let t = twiddle.get(n);
    if (t) return t;
    const cos = new Float32Array(n / 2);
    const sin = new Float32Array(n / 2);
    for (let i = 0; i < n / 2; i++) {
      const a = -TAU * i / n;
      cos[i] = Math.cos(a);
      sin[i] = Math.sin(a);
    }
    t = { cos, sin };
    twiddle.set(n, t);
    return t;
  }

  function fft(re, im) {
    const n = re.length;
    for (let i = 1, j = 0; i < n; i++) {
      let bit = n >> 1;
      for (; j & bit; bit >>= 1) j ^= bit;
      j ^= bit;
      if (i < j) {
        let t = re[i]; re[i] = re[j]; re[j] = t;
        t = im[i]; im[i] = im[j]; im[j] = t;
      }
    }
    const tw = getTwiddles(n);
    for (let len = 2; len <= n; len <<= 1) {
      const step = n / len;
      const half = len >> 1;
      for (let i = 0; i < n; i += len) {
        for (let k = 0; k < half; k++) {
          const ti = k * step;
          const wr = tw.cos[ti], wi = tw.sin[ti];
          const a = i + k, b = a + half;
          const xr = re[b], xi = im[b];
          const vr = xr * wr - xi * wi;
          const vi = xr * wi + xi * wr;
          const ur = re[a], ui = im[a];
          re[a] = ur + vr; im[a] = ui + vi;
          re[b] = ur - vr; im[b] = ui - vi;
        }
      }
    }
  }

  const hannCache = new Map();
  function hannFor(n) {
    let h = hannCache.get(n);
    if (h) return h;
    h = new Float32Array(n);
    for (let i = 0; i < n; i++) h[i] = 0.5 - 0.5 * Math.cos(TAU * i / (n - 1));
    hannCache.set(n, h);
    return h;
  }

  let freqN = 0, freqRe = null, freqIm = null;

  function estimateFreq(buffer, start, length, sr) {
    const n = Math.min(RING, length);
    if (n < 64) return null;
    let mean = 0;
    for (let i = 0; i < n; i++) mean += buffer[start + i];
    mean /= n;
    let peak = 0;
    for (let i = 0; i < n; i++) {
      const a = Math.abs(buffer[start + i] - mean);
      if (a > peak) peak = a;
    }
    if (peak < 0.01) return null;

    // 低频用迟滞过零：窗口短、谱线挤在一起时比 FFT 更稳
    const h = peak * 0.2;
    let state = 0;
    const cross = [];
    for (let i = 0; i < n; i++) {
      const v = buffer[start + i] - mean;
      const s = v > h ? 1 : (v < -h ? -1 : state);
      if (i > 0 && state < 1 && s === 1) {
        const pv = buffer[start + i - 1] - mean;
        let frac = v === pv ? 0 : (h - pv) / (v - pv);
        frac = clamp(frac, 0, 1);
        cross.push(i - 1 + frac);
      }
      state = s;
    }
    if (cross.length === 2) {
      const g = cross[1] - cross[0];
      if (g > 1.5 && g < n * 0.95) {
        const f = sr / g;
        if (f >= F_MIN && f <= 2000) return f;
      }
    }
    if (cross.length >= 3) {
      const gaps = [];
      for (let i = 1; i < cross.length; i++) gaps.push(cross[i] - cross[i - 1]);
      gaps.sort((a, b) => a - b);
      const med = gaps[gaps.length >> 1];
      if (med > 1.5) {
        let good = 0;
        for (const g of gaps) if (Math.abs(g - med) <= med * 0.15) good++;
        if (good >= Math.max(2, Math.ceil(gaps.length * 0.55))) {
          const f = sr / med;
          if (f >= F_MIN && f <= 2000) return f;
        }
      }
    }

    let N = 64;
    while (N < n) N <<= 1;
    if (N > 16384) N = 16384;
    if (N !== freqN) {
      freqN = N;
      freqRe = new Float32Array(N);
      freqIm = new Float32Array(N);
    }
    const win = hannFor(n);
    freqRe.fill(0); freqIm.fill(0);
    for (let i = 0; i < n; i++) freqRe[i] = (buffer[start + i] - mean) * win[i];
    fft(freqRe, freqIm);
    const kMin = Math.max(1, Math.ceil(F_MIN * N / sr));
    const kMax = Math.min(N / 2 - 2, Math.floor(Math.min(F_MAX, sr / 2) * N / sr));
    let peakBin = 0, peakMag = 0, total = 0;
    for (let k = kMin; k <= kMax; k++) {
      const m = freqRe[k] * freqRe[k] + freqIm[k] * freqIm[k];
      total += m;
      if (m > peakMag) { peakMag = m; peakBin = k; }
    }
    if (!peakBin || peakMag < total * 0.05) return null;
    const a = Math.hypot(freqRe[peakBin - 1], freqIm[peakBin - 1]);
    const b = Math.hypot(freqRe[peakBin], freqIm[peakBin]);
    const c = Math.hypot(freqRe[peakBin + 1], freqIm[peakBin + 1]);
    const den = a - 2 * b + c;
    let shift = 0;
    if (Math.abs(den) > 1e-9) shift = clamp(0.5 * (a - c) / den, -0.5, 0.5);
    const f = (peakBin + shift) * sr / N;
    if (f < F_MIN || f > F_MAX) return null;
    if (n * f / sr < 4) return null;
    return f;
  }

  const FFT_N = 4096;
  const specRe = new Float32Array(FFT_N);
  const specIm = new Float32Array(FFT_N);
  const phaseRe2 = new Float32Array(FFT_N);
  const phaseIm2 = new Float32Array(FFT_N);
  const hann = new Float32Array(FFT_N);
  for (let i = 0; i < FFT_N; i++) hann[i] = 0.5 - 0.5 * Math.cos(TAU * i / (FFT_N - 1));
  let hannSum = 0;
  for (let i = 0; i < FFT_N; i++) hannSum += hann[i];

  function spectrumFrom(buffer, start) {
    let mean = 0;
    for (let i = 0; i < FFT_N; i++) mean += buffer[start + i];
    mean /= FFT_N;
    for (let i = 0; i < FFT_N; i++) {
      specRe[i] = (buffer[start + i] - mean) * hann[i];
      specIm[i] = 0;
    }
    fft(specRe, specIm);
    let peakBin = 0, peakMag = 0;
    const kMin = Math.max(1, Math.ceil(F_MIN * FFT_N / state.sr));
    const kMax = Math.min(FFT_N / 2 - 2, Math.floor(Math.min(20000, state.sr / 2) * FFT_N / state.sr));
    for (let k = kMin; k <= kMax; k++) {
      const m = specRe[k] * specRe[k] + specIm[k] * specIm[k];
      if (m > peakMag) { peakMag = m; peakBin = k; }
    }
    let freq = null, db = null;
    if (peakBin > 0) {
      let k = peakBin;
      const a = Math.hypot(specRe[k - 1], specIm[k - 1]);
      const b = Math.hypot(specRe[k], specIm[k]);
      const c = Math.hypot(specRe[k + 1], specIm[k + 1]);
      const denom = a - 2 * b + c;
      let shift = 0;
      if (Math.abs(denom) > 1e-9) shift = clamp(0.5 * (a - c) / denom, -0.5, 0.5);
      freq = (k + shift) * state.sr / FFT_N;
      const mag = 2 * b / hannSum;
      db = 20 * Math.log10(Math.max(mag, 1e-9));
    }
    return { freq, db };
  }

  function measurePhase() {
    const start = RING - FFT_N;
    let meanL = 0, meanR = 0;
    for (let i = 0; i < FFT_N; i++) { meanL += bufL[start + i]; meanR += bufR[start + i]; }
    meanL /= FFT_N; meanR /= FFT_N;
    for (let i = 0; i < FFT_N; i++) {
      specRe[i] = (bufL[start + i] - meanL) * hann[i];
      specIm[i] = 0;
      phaseRe2[i] = (bufR[start + i] - meanR) * hann[i];
      phaseIm2[i] = 0;
    }
    fft(specRe, specIm);
    fft(phaseRe2, phaseIm2);
    let peakBin = 0, peakMag = 0;
    const kMin = Math.max(1, Math.ceil(30 * FFT_N / state.sr));
    const kMax = Math.min(FFT_N / 2 - 2, Math.floor(20000 * FFT_N / state.sr));
    for (let k = kMin; k <= kMax; k++) {
      const m = specRe[k] * specRe[k] + specIm[k] * specIm[k];
      if (m > peakMag) { peakMag = m; peakBin = k; }
    }
    if (!peakBin) return null;
    const pL = Math.atan2(specIm[peakBin], specRe[peakBin]);
    const pR = Math.atan2(phaseIm2[peakBin], phaseRe2[peakBin]);
    let deg = (pR - pL) * 180 / Math.PI;
    if (deg < 0) deg += 360;
    return deg;
  }

  /* ── signal generation ───────────────────────────────── */
  function waveAt(type, phase) {
    const p = phase - Math.floor(phase);
    switch (type) {
      case 'square': return p < 0.5 ? 1 : -1;
      case 'triangle': return 1 - 4 * Math.abs(p - 0.5);
      case 'sawtooth': return 2 * p - 1;
      default: return Math.sin(TAU * p);
    }
  }

  function append(n) {
    bufL.copyWithin(0, n);
    bufR.copyWithin(0, n);
    bufL.set(synthL.subarray(0, n), RING - n);
    bufR.set(synthR.subarray(0, n), RING - n);
  }

  function synthChunk(dt) {
    const n = Math.min(2048, Math.max(1, Math.round(state.sr * dt)));
    const fy = state.freq * state.ratio + state.detune;
    const phaseOff = state.phase / 360;
    for (let i = 0; i < n; i++) {
      synthL[i] = state.offset + state.amp * waveAt(state.wave, genPhase.x);
      genPhase.x += state.freq / state.sr;
      if (genPhase.x >= 1) genPhase.x -= Math.floor(genPhase.x);
      synthR[i] = state.offset + state.amp * waveAt(state.wave, genPhase.y + phaseOff);
      genPhase.y += fy / state.sr;
      if (genPhase.y >= 1) genPhase.y -= Math.floor(genPhase.y);
    }
    append(n);
  }

  function prefill() {
    if (state.source !== 'gen') return;
    for (let done = 0; done < RING; done += 2048) synthChunk(2048 / state.sr);
  }

  function pullInput() {
    if (!input.ready || !input.anL) {
      bufL.fill(0);
      bufR.fill(0);
      return;
    }
    input.anL.getFloatTimeDomainData(input.tmpL);
    input.anR.getFloatTimeDomainData(input.tmpR);
    bufL.set(input.tmpL);
    bufR.set(input.tmpR);
  }

  function detectChannels() {
    const n = 4096, start = RING - n;
    let mL = 0, mR = 0;
    for (let i = 0; i < n; i++) { mL += bufL[start + i]; mR += bufR[start + i]; }
    mL /= n; mR /= n;
    let eL = 0, eR = 0, dot = 0;
    for (let i = 0; i < n; i++) {
      const a = bufL[start + i] - mL;
      const b = bufR[start + i] - mR;
      eL += a * a; eR += b * b; dot += a * b;
    }
    const rmsL = Math.sqrt(eL / n), rmsR = Math.sqrt(eR / n);
    const corr = (eL > 1e-9 && eR > 1e-9) ? dot / Math.sqrt(eL * eR) : 0;
    state.channelMode = rmsR < 0.003 ? 'mono' : (corr > 0.995 ? 'dual' : 'stereo');
    state.stereo = state.channelMode === 'stereo';

    const lvL = clamp(rmsL * 320, 0, 100);
    const lvR = clamp(rmsR * 320, 0, 100);
    el.levelL.style.width = lvL.toFixed(1) + '%';
    el.levelR.style.width = lvR.toFixed(1) + '%';

    el.chanBadge.className = 'chan-badge ' + (state.channelMode === 'mono' ? 'mono' : 'ok');
    el.chanBadge.textContent = state.channelMode === 'mono' ? '单声道' : (state.channelMode === 'dual' ? '双声道同相' : 'L / R 立体声');
    el.chanHint.textContent = state.channelMode === 'stereo' ? '左右声道已分开采样' : (state.channelMode === 'dual' ? '两声道内容相同' : '右声道无信号');
    updateScreenNote();
  }

  /* ── measurements ────────────────────────────────────── */
  function windowLen() {
    return Math.min(RING, Math.max(24, Math.round(state.timebase * 10 * state.sr)));
  }

  function triggerLevel() {
    if (state.source === 'gen') return state.trigLevel * state.volts * 4;
    return state.trigLevel * 0.9;
  }

  function triggerStart(win) {
    if (state.trigger === 'off') return RING - win;
    const level = triggerLevel();
    const rising = state.trigger !== 'falling';
    const lo = RING - win;
    for (let i = lo + 1; i < RING; i++) {
      const prev = bufL[i - 1], cur = bufL[i];
      if (rising ? (prev < level && cur >= level) : (prev > level && cur <= level)) {
        return Math.min(i, RING - win);
      }
    }
    return RING - win;
  }

  function basicStats() {
    const win = windowLen(), start = RING - win;
    let mn = Infinity, mx = -Infinity, sum = 0;
    for (let i = 0; i < win; i++) {
      const v = bufL[start + i];
      if (v < mn) mn = v;
      if (v > mx) mx = v;
      sum += v;
    }
    const mean = sum / win;
    let sq = 0, above = 0;
    const mid = (mn + mx) / 2;
    for (let i = 0; i < win; i++) {
      const v = bufL[start + i] - mean;
      sq += v * v;
      if (bufL[start + i] > mid) above++;
    }
    return {
      min: mn, max: mx,
      vpp: mx - mn,
      rms: Math.sqrt(sq / win),
      duty: above / win * 100
    };
  }

  function updateMeasurements() {
    const win = state.mode === 'xy' || state.mode === 'out' ? 4096 : windowLen();
    const start = RING - win;
    const stats = basicStats();
    meas = {
      ...stats,
      freq: estimateFreq(bufL, start, win, state.sr),
      fx: null, fy: null, ratio: null, phase: null
    };
    if (state.mode === 'out') {
      meas.fx = state.freq;
      meas.fy = outFreq2();
      meas.ratio = meas.fy / Math.max(state.freq, 1e-6);
      meas.phase = state.phase % 360;
    } else if (state.mode === 'xy') {
      meas.fx = state.source === 'gen' ? state.freq : estimateFreq(bufL, start, win, state.sr);
      meas.fy = state.source === 'gen'
        ? state.freq * state.ratio + state.detune
        : estimateFreq(bufR, start, win, state.sr);
      if (meas.fx && meas.fy) meas.ratio = meas.fy / meas.fx;
      if (state.source === 'gen') meas.phase = state.phase % 360;
      else if (meas.fx && meas.fy && Math.abs(meas.fy - meas.fx) / Math.max(meas.fx, meas.fy) < 0.03) {
        meas.phase = measurePhase();
      }
    }
  }

  /* ── drawing ─────────────────────────────────────────── */
  function drawGrid(cols, rows, labels) {
    ctx.save();
    ctx.fillStyle = '#05070a';
    ctx.fillRect(0, 0, W, H);
    const g = ctx.createRadialGradient(W / 2, H / 2, 10, W / 2, H / 2, Math.max(W, H) * 0.72);
    g.addColorStop(0, 'rgba(16, 30, 26, 0.28)');
    g.addColorStop(1, 'rgba(0, 0, 0, 0)');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, W, H);

    ctx.lineWidth = 1;
    ctx.strokeStyle = 'rgba(110, 160, 150, 0.10)';
    ctx.beginPath();
    for (let i = 0; i <= cols; i++) {
      const x = Math.round(i / cols * W) + 0.5;
      ctx.moveTo(x, 0);
      ctx.lineTo(x, H);
    }
    for (let j = 0; j <= rows; j++) {
      const y = Math.round(j / rows * H) + 0.5;
      ctx.moveTo(0, y);
      ctx.lineTo(W, y);
    }
    ctx.stroke();

    ctx.strokeStyle = 'rgba(120, 190, 170, 0.2)';
    ctx.beginPath();
    ctx.moveTo(Math.round(W / 2) + 0.5, 0);
    ctx.lineTo(Math.round(W / 2) + 0.5, H);
    ctx.moveTo(0, Math.round(H / 2) + 0.5);
    ctx.lineTo(W, Math.round(H / 2) + 0.5);
    ctx.stroke();

    if (labels) {
      ctx.fillStyle = 'rgba(150, 180, 190, 0.55)';
      ctx.font = '9px ui-monospace, Consolas, monospace';
      ctx.textBaseline = 'top';
    }
    ctx.restore();
  }

  function drawScope() {
    const win = windowLen();
    const start = triggerStart(win);
    view = { win, start };
    drawGrid(10, 8);

    const yFor = v => H / 2 - (v / state.volts) * (H / 8);
    const xFor = i => (i - start) / win * W;

    const level = triggerLevel();
    if (state.trigger !== 'off') {
      const y = yFor(level);
      if (y > 2 && y < H - 2) {
        ctx.save();
        ctx.setLineDash([4, 6]);
        ctx.strokeStyle = 'rgba(255, 180, 84, 0.28)';
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.moveTo(0, y);
        ctx.lineTo(W, y);
        ctx.stroke();
        ctx.setLineDash([]);
        ctx.fillStyle = 'rgba(255, 180, 84, 0.55)';
        ctx.beginPath();
        ctx.moveTo(0, y);
        ctx.lineTo(7, y - 4);
        ctx.lineTo(7, y + 4);
        ctx.closePath();
        ctx.fill();
        ctx.restore();
      }
    }

    const color = state.source === 'input' ? '#43c8ff' : '#3df0b0';
    ctx.save();
    ctx.beginPath();
    ctx.rect(0, 0, W, H);
    ctx.clip();

    const trace = () => {
      ctx.beginPath();
      if (win > W * 1.6) {
        const per = win / W;
        let started = false;
        for (let x = 0; x < W; x++) {
          const i0 = start + Math.floor(x * per);
          const i1 = Math.min(start + win - 1, start + Math.floor((x + 1) * per));
          let mn = Infinity, mx = -Infinity;
          for (let i = i0; i <= i1; i++) {
            const v = bufL[i];
            if (v < mn) mn = v;
            if (v > mx) mx = v;
          }
          const y1 = yFor(mx), y2 = yFor(mn);
          if (!started) { ctx.moveTo(x + 0.5, y1); started = true; }
          else ctx.lineTo(x + 0.5, y1);
          ctx.lineTo(x + 0.5, y2);
        }
      } else {
        for (let i = 0; i < win; i++) {
          const x = xFor(start + i);
          const y = yFor(bufL[start + i]);
          if (i === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        }
      }
    };

    ctx.lineJoin = 'round';
    ctx.lineCap = 'round';
    trace();
    ctx.strokeStyle = 'rgba(61, 240, 176, 0.16)';
    ctx.lineWidth = 5;
    ctx.shadowColor = color;
    ctx.shadowBlur = 18;
    ctx.stroke();

    trace();
    ctx.shadowBlur = 9;
    ctx.strokeStyle = color;
    ctx.lineWidth = 1.6;
    ctx.stroke();
    ctx.shadowBlur = 0;
    ctx.restore();

    ctx.fillStyle = 'rgba(160, 195, 205, 0.6)';
    ctx.font = '9.5px ui-monospace, Consolas, monospace';
    ctx.textBaseline = 'bottom';
    ctx.fillText(`${fmtTimebase(state.timebase)}/div`, W - 8, H - 7);
    ctx.textAlign = 'left';
    ctx.fillText(`${fmtVolts(state.volts)} V/div`, 8, H - 7);
    ctx.textAlign = 'right';
    ctx.textBaseline = 'top';
    ctx.fillText(`触发 ${({ auto: '自动', rising: '↑', falling: '↓', off: '关闭' })[state.trigger]}`, W - 8, 7);
    ctx.textAlign = 'left';

    if (state.source === 'input' && state.inputReady) {
      const y = H / 2 - 14;
      ctx.fillStyle = 'rgba(67, 200, 255, 0.5)';
      ctx.fillText('CH1 · L', 8, 7);
      void y;
    } else {
      ctx.fillStyle = 'rgba(61, 240, 176, 0.45)';
      ctx.fillText(`CH1 · ${({ sine: 'SIN', square: 'SQR', triangle: 'TRI', sawtooth: 'SAW' })[state.wave]}`, 8, 7);
    }

    if (running && state.source === 'gen') {
      const blinkX = W - 8, blinkY = 22;
      ctx.fillStyle = `rgba(61, 240, 176, ${0.35 + 0.35 * Math.sin(performance.now() / 320)})`;
      ctx.beginPath();
      ctx.arc(blinkX - 52, blinkY, 2, 0, TAU);
      ctx.fill();
    }
  }

  function drawSpectrum() {
    const spec = spectrumFrom(bufL, RING - FFT_N);
    lastSpec = { peakFreq: spec.freq, peakDb: spec.db };
    drawGrid(10, 8);
    const sr = state.sr;
    const fMax = Math.min(20000, sr / 2);
    const xFor = f => {
      const t = Math.log(Math.max(f, F_MIN) / F_MIN) / Math.log(fMax / F_MIN);
      return clamp(t, 0, 1) * W;
    };
    const dbTop = 0, dbBottom = -100;
    const yFor = db => H * (dbTop - clamp(db, dbBottom, dbTop)) / (dbTop - dbBottom);

    ctx.save();
    ctx.font = '9px ui-monospace, Consolas, monospace';
    ctx.textBaseline = 'bottom';
    ctx.fillStyle = 'rgba(150, 180, 190, 0.5)';
    const ticks = [20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000];
    for (const f of ticks) {
      if (f > fMax) continue;
      const x = xFor(f);
      ctx.strokeStyle = 'rgba(120, 190, 170, 0.12)';
      ctx.beginPath();
      ctx.moveTo(x, 0);
      ctx.lineTo(x, H);
      ctx.stroke();
      ctx.fillText(f >= 1000 ? (f / 1000) + 'k' : String(f), x + 3, H - 6);
    }
    ctx.textAlign = 'left';
    for (const db of [-20, -40, -60, -80]) {
      const y = yFor(db);
      ctx.strokeStyle = 'rgba(120, 190, 170, 0.09)';
      ctx.beginPath();
      ctx.moveTo(0, y);
      ctx.lineTo(W, y);
      ctx.stroke();
      ctx.fillStyle = 'rgba(150, 180, 190, 0.4)';
      ctx.textBaseline = 'middle';
      ctx.fillText(String(db), 5, y);
    }
    ctx.restore();

    const bins = FFT_N / 2;
    const bw = FFT_N ? state.sr / FFT_N : 0;
    const cols = Math.max(2, Math.floor(W));
    const colDb = new Float32Array(cols).fill(-100);
    for (let k = 1; k < bins; k++) {
      const f = k * bw;
      if (f < F_MIN || f > fMax) continue;
      const mag = Math.hypot(specRe[k], specIm[k]) * 2 / hannSum;
      const db = clamp(20 * Math.log10(Math.max(mag, 1e-9)), -100, 0);
      const idx = Math.round(xFor(f)) - 1;
      if (idx >= 0 && idx < cols && db > colDb[idx]) colDb[idx] = db;
    }
    for (let x = 1; x < cols; x++) if (colDb[x] < colDb[x - 1]) colDb[x] = Math.max(colDb[x], colDb[x - 1] - 1.2);

    const grad = ctx.createLinearGradient(0, 0, 0, H);
    grad.addColorStop(0, 'rgba(61, 240, 176, 0.30)');
    grad.addColorStop(0.55, 'rgba(61, 240, 176, 0.10)');
    grad.addColorStop(1, 'rgba(61, 240, 176, 0.01)');
    ctx.save();
    ctx.beginPath();
    ctx.moveTo(0, H);
    for (let x = 0; x < cols; x++) ctx.lineTo(x, yFor(colDb[x]));
    ctx.lineTo(cols, H);
    ctx.closePath();
    ctx.fillStyle = grad;
    ctx.fill();

    ctx.beginPath();
    for (let x = 0; x < cols; x++) {
      const y = yFor(colDb[x]);
      if (x === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
    ctx.strokeStyle = '#3df0b0';
    ctx.lineWidth = 1.2;
    ctx.shadowColor = '#3df0b0';
    ctx.shadowBlur = 10;
    ctx.stroke();
    ctx.restore();

    const peak = lastSpec;
    if (peak.peakFreq && peak.peakDb !== null) {
      const x = xFor(peak.peakFreq), y = yFor(peak.peakDb);
      ctx.save();
      ctx.strokeStyle = 'rgba(255, 180, 84, 0.75)';
      ctx.setLineDash([3, 4]);
      ctx.beginPath();
      ctx.moveTo(x, y);
      ctx.lineTo(x, H);
      ctx.stroke();
      ctx.setLineDash([]);
      ctx.fillStyle = '#ffb454';
      ctx.beginPath();
      ctx.arc(x, y, 3.2, 0, TAU);
      ctx.fill();
      ctx.font = '10px ui-monospace, Consolas, monospace';
      ctx.textBaseline = 'bottom';
      const label = `${fmtFreq(peak.peakFreq)}  ${peak.peakDb.toFixed(1)} dB`;
      const tw = ctx.measureText(label).width;
      const lx = clamp(x + 8, 6, W - tw - 6);
      const ly = clamp(y - 8, 16, H - 6);
      ctx.fillStyle = 'rgba(5, 9, 13, 0.7)';
      ctx.fillRect(lx - 3, ly - 12, tw + 6, 14);
      ctx.fillStyle = '#ffcf94';
      ctx.fillText(label, lx, ly);
      ctx.restore();
    }

    ctx.fillStyle = 'rgba(160, 195, 205, 0.6)';
    ctx.font = '9.5px ui-monospace, Consolas, monospace';
    ctx.textAlign = 'right';
    ctx.textBaseline = 'bottom';
    ctx.fillText('FFT · HANN · 4096', W - 8, H - 7);
    ctx.textAlign = 'left';
  }

  function ensurePersist() {
    if (persist.canvas && persist.w === W && persist.h === H) return;
    persist.canvas = document.createElement('canvas');
    persist.canvas.width = Math.round(W * DPR);
    persist.canvas.height = Math.round(H * DPR);
    persist.ctx = persist.canvas.getContext('2d');
    persist.ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
    persist.w = W; persist.h = H;
  }

  function clearPersist() {
    if (!persist.ctx) return;
    persist.ctx.save();
    persist.ctx.setTransform(1, 0, 0, 1, 0, 0);
    persist.ctx.clearRect(0, 0, persist.canvas.width, persist.canvas.height);
    persist.ctx.restore();
  }

  function drawXY() {
    ensurePersist();
    drawGrid(8, 8);
    const n = 4096;
    const start = RING - n;

    let peak = 0;
    for (let i = start; i < RING; i++) {
      const a = Math.abs(bufL[i]), b = Math.abs(bufR[i]);
      if (a > peak) peak = a;
      if (b > peak) peak = b;
    }
    const target = 0.84 / Math.max(peak, 0.002);
    const clamped = clamp(target, 0.2, 80);
    xyGain += (clamped - xyGain) * (running ? 0.07 : 0);
    view = { win: n, start, xyGain };

    const radius = Math.min(W, H) * 0.47;
    const xFor = v => W / 2 + clamp(v * xyGain, -1.4, 1.4) * radius;
    const yFor = v => H / 2 - clamp(v * xyGain, -1.4, 1.4) * radius;
    const color = state.source === 'input' ? '#43c8ff' : '#3df0b0';

    const p = persist.ctx;
    if (running) {
      p.save();
      p.globalCompositeOperation = 'source-over';
      p.fillStyle = 'rgba(0, 0, 0, 0.22)';
      p.fillRect(0, 0, W, H);
      p.restore();
    }
    if (running) {
      p.save();
      p.globalCompositeOperation = 'lighter';
      p.globalAlpha = 0.16;
      p.beginPath();
      for (let i = start; i < RING; i += 2) {
        const x = xFor(bufL[i]);
        const y = yFor(bufR[i]);
        if (i === start) p.moveTo(x, y);
        else p.lineTo(x, y);
      }
      p.strokeStyle = color;
      p.lineWidth = 1.1;
      p.lineJoin = 'round';
      p.stroke();
      p.restore();
    }

    ctx.save();
    ctx.globalCompositeOperation = 'lighter';
    ctx.drawImage(persist.canvas, 0, 0, W, H);
    ctx.restore();

    const lastL = bufL[RING - 1], lastR = bufR[RING - 1];
    const bx = xFor(lastL), by = yFor(lastR);
    ctx.save();
    ctx.shadowColor = state.source === 'input' ? '#43c8ff' : '#3df0b0';
    ctx.shadowBlur = 16;
    ctx.fillStyle = '#eafff7';
    ctx.beginPath();
    ctx.arc(bx, by, 2.6, 0, TAU);
    ctx.fill();
    ctx.restore();

    ctx.fillStyle = 'rgba(160, 205, 190, 0.55)';
    ctx.font = '9.5px ui-monospace, Consolas, monospace';
    ctx.textBaseline = 'top';
    ctx.fillText('Y', 8, 8);
    ctx.textAlign = 'right';
    ctx.fillText('X', W - 8, H - 16);
    ctx.textAlign = 'left';
    ctx.fillText(`XY · ${state.source === 'input' ? 'L / R' : 'CH1 / CH2'}`, 8, H - 16);
  }

  function drawOut() {
    const win = clamp(Math.round(state.sr * 3.2 / Math.max(state.freq, 20)), 480, RING);
    const start = triggerStart(win);
    view = { win, start };
    drawGrid(10, 8);

    const lanes = [
      { buf: bufL, color: '#3df0b0', cy: H * 0.26, label: 'CH1 · L → X', f: state.freq },
      { buf: bufR, color: '#43c8ff', cy: H * 0.74, label: 'CH2 · R → Y', f: outFreq2() }
    ];
    const ampH = H * 0.165;

    ctx.save();
    ctx.strokeStyle = 'rgba(120, 160, 180, 0.14)';
    ctx.setLineDash([2, 6]);
    ctx.beginPath();
    ctx.moveTo(0, Math.round(H / 2) + 0.5);
    ctx.lineTo(W, Math.round(H / 2) + 0.5);
    ctx.stroke();
    for (const lane of lanes) {
      ctx.strokeStyle = 'rgba(120, 160, 180, 0.09)';
      ctx.beginPath();
      ctx.moveTo(0, Math.round(lane.cy) + 0.5);
      ctx.lineTo(W, Math.round(lane.cy) + 0.5);
      ctx.stroke();
    }
    ctx.restore();

    for (const lane of lanes) {
      const yFor = v => lane.cy - v * ampH;
      const valAt = i => (lane.buf[i] - state.offset) / 2;

      ctx.save();
      ctx.beginPath();
      ctx.rect(0, lane.cy - H * 0.235, W, H * 0.47);
      ctx.clip();

      const trace = () => {
        ctx.beginPath();
        if (win > W * 1.6) {
          const per = win / W;
          let started = false;
          for (let x = 0; x < W; x++) {
            const i0 = start + Math.floor(x * per);
            const i1 = Math.min(RING - 1, start + Math.floor((x + 1) * per));
            let mn = Infinity, mx = -Infinity;
            for (let i = i0; i <= i1; i++) {
              const v = valAt(i);
              if (v < mn) mn = v;
              if (v > mx) mx = v;
            }
            const y1 = yFor(mx), y2 = yFor(mn);
            if (!started) { ctx.moveTo(x + 0.5, y1); started = true; }
            else ctx.lineTo(x + 0.5, y1);
            ctx.lineTo(x + 0.5, y2);
          }
        } else {
          for (let i = 0; i < win; i++) {
            const x = (i / win) * W;
            const y = yFor(valAt(start + i));
            if (i === 0) ctx.moveTo(x, y);
            else ctx.lineTo(x, y);
          }
        }
      };

      ctx.lineJoin = 'round';
      ctx.lineCap = 'round';
      trace();
      ctx.strokeStyle = lane.color + '2b';
      ctx.lineWidth = 5;
      ctx.shadowColor = lane.color;
      ctx.shadowBlur = 16;
      ctx.stroke();
      trace();
      ctx.shadowBlur = 8;
      ctx.strokeStyle = lane.color;
      ctx.lineWidth = 1.5;
      ctx.stroke();
      ctx.shadowBlur = 0;
      ctx.restore();

      ctx.save();
      ctx.font = '10px ui-monospace, Consolas, monospace';
      ctx.textBaseline = 'top';
      ctx.fillStyle = lane.color;
      ctx.fillText(lane.label, 8, lane.cy - H * 0.235);
      ctx.textAlign = 'right';
      ctx.fillStyle = 'rgba(160, 200, 210, 0.65)';
      ctx.fillText(`${fmtFreq(lane.f)}  ·  ${outPeak().toFixed(2)} FS`, W - 8, lane.cy - H * 0.235);
      ctx.textAlign = 'left';
      ctx.restore();
    }

    ctx.fillStyle = 'rgba(160, 195, 205, 0.6)';
    ctx.font = '9.5px ui-monospace, Consolas, monospace';
    ctx.textAlign = 'right';
    ctx.textBaseline = 'bottom';
    ctx.fillText(`${fmtTimebase(win / state.sr / 10)}/div`, W - 8, H - 7);
    ctx.textAlign = 'left';
    ctx.fillStyle = output.started ? 'rgba(61, 240, 176, 0.65)' : 'rgba(255, 180, 84, 0.6)';
    ctx.fillText(output.started ? `OUT · ${state.outLevel.toFixed(1)} dBFS` : 'PREVIEW · 未输出', 8, H - 7);
  }

  /* ── real scope ──────────────────────────────────────── */
  function realSpan() {
    return clamp(Math.round(real.timebase * 10 * state.sr), 24, RING - 24);
  }

  function realMean(arr, start, len) {
    const a = Math.max(0, start), b = Math.min(arr.length, start + len);
    let s = 0;
    for (let i = a; i < b; i++) s += arr[i];
    return b > a ? s / (b - a) : 0;
  }

  function realFind(arr, level, edge, from, to) {
    const lo = Math.max(1, from);
    for (let i = Math.max(lo + 1, to); i > lo; i--) {
      const a = arr[i - 1] - level, b = arr[i] - level;
      if (edge === 'rising' ? (a < 0 && b >= 0) : (a > 0 && b <= 0)) return i;
    }
    return -1;
  }

  function realView() {
    const span = realSpan();
    if (!real.running && real.snap) return realStoppedView(span);
    return realLiveView(span);
  }

  function realLiveView(span) {
    const sr = state.sr;
    const t = real.trig;
    const arrT = t.src === 0 ? bufL : bufR;
    const ch = real.ch[t.src];
    const roughDc = ch.coupling === 'AC' ? realMean(arrT, RING - span, span) : 0;
    const endAt = RING - Math.max(2, Math.round((1 - REAL_POS) * span));
    const cross = realFind(arrT, t.level + roughDc, t.edge, endAt - span, endAt);

    if (cross < 0 && t.mode === 'normal') {
      if (!real.hold || real.hold.span !== span || real.hold.sr !== sr) {
        const s = clamp(endAt - span, 0, RING - span);
        real.hold = {
          arrL: bufL.slice(s, s + span), arrR: bufR.slice(s, s + span), span, sr
        };
      }
      return {
        arrL: real.hold.arrL, arrR: real.hold.arrR, start: 0, span: real.hold.span,
        sr: real.hold.sr, live: false, held: true, trigd: false, trigX: -1,
        dcL: real.ch[0].coupling === 'AC' ? realMean(real.hold.arrL, 0, span) : 0,
        dcR: real.ch[1].coupling === 'AC' ? realMean(real.hold.arrR, 0, span) : 0
      };
    }
    real.hold = null;
    let start = cross >= 0
      ? cross - Math.round(REAL_POS * span)
      : endAt - span;
    start += Math.round(real.hpos * span * 0.5);
    start = clamp(start, 0, RING - span);
    return {
      arrL: bufL, arrR: bufR, start, span, sr, live: true, held: false,
      trigd: cross >= 0, trigX: cross,
      dcL: real.ch[0].coupling === 'AC' ? realMean(bufL, start, span) : 0,
      dcR: real.ch[1].coupling === 'AC' ? realMean(bufR, start, span) : 0
    };
  }

  function realStoppedView(span) {
    const snap = real.snap;
    const sr = snap.sr;
    const anchor = snap.trig >= 0 ? snap.trig : snap.center;
    let start = snap.trig >= 0
      ? anchor - Math.round(REAL_POS * span)
      : anchor - Math.round(span / 2);
    start += Math.round(real.hpos * span * 0.5);
    start = clamp(start, 0, snap.len - span);
    return {
      arrL: snap.arrL, arrR: snap.arrR, start, span, sr, live: false, held: false,
      trigd: snap.trig >= 0, trigX: snap.trig,
      dcL: real.ch[0].coupling === 'AC' ? realMean(snap.arrL, start, span) : 0,
      dcR: real.ch[1].coupling === 'AC' ? realMean(snap.arrR, start, span) : 0
    };
  }

  function realStats() {
    const v = real.view;
    if (!v.arrL || !v.span) return { freq: null, vpp: 0, rms: 0, min: 0, max: 0 };
    const arr = v.arrL, start = v.start, len = v.span;
    let mn = Infinity, mx = -Infinity, sum = 0;
    for (let i = 0; i < len; i++) {
      const q = arr[start + i];
      if (q < mn) mn = q;
      if (q > mx) mx = q;
      sum += q;
    }
    const mean = sum / len;
    let sq = 0;
    for (let i = 0; i < len; i++) {
      const d = arr[start + i] - mean;
      sq += d * d;
    }
    return { freq: estimateFreq(arr, start, len, v.sr), vpp: mx - mn, rms: Math.sqrt(sq / len), min: mn, max: mx };
  }

  function ensurePhos() {
    const ph = real.phos;
    if (!ph.canvas) {
      ph.canvas = document.createElement('canvas');
      ph.ctx = ph.canvas.getContext('2d');
    }
    const pw = Math.max(1, Math.round(W * DPR)), phh = Math.max(1, Math.round(H * DPR));
    if (ph.canvas.width !== pw || ph.canvas.height !== phh) {
      ph.canvas.width = pw;
      ph.canvas.height = phh;
      ph.w = W; ph.h = H;
      ph.ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
    }
  }

  function clearPhos() {
    if (!real.phos.ctx) return;
    real.phos.ctx.save();
    real.phos.ctx.setTransform(1, 0, 0, 1, 0, 0);
    real.phos.ctx.clearRect(0, 0, real.phos.canvas.width, real.phos.canvas.height);
    real.phos.ctx.restore();
  }

  function realTrace(g, arr, v, ci, glow = true) {
    const ch = real.ch[ci];
    const dc = ci === 0 ? v.dcL : v.dcR;
    const yFor = val => H / 2 + ch.pos * (H / 8) - ((val - dc) / ch.volts) * (H / 8);
    const color = ci === 0 ? '#ffcf5c' : '#43c8ff';
    g.save();
    g.beginPath();
    g.rect(0, 0, W, H);
    g.clip();
    g.strokeStyle = color;
    g.lineWidth = 1.35;
    g.lineJoin = 'round';
    g.shadowColor = color;
    g.shadowBlur = glow ? 6 : 0;
    g.beginPath();
    if (v.span > W * 1.8) {
      const per = v.span / W;
      for (let x = 0; x < W; x++) {
        const i0 = v.start + Math.floor(x * per);
        const i1 = Math.min(v.start + v.span - 1, v.start + Math.floor((x + 1) * per));
        let mn = Infinity, mx = -Infinity;
        for (let i = i0; i <= i1; i++) {
          const q = arr[i];
          if (q < mn) mn = q;
          if (q > mx) mx = q;
        }
        const yTop = yFor(mx), yBot = yFor(mn);
        if (x === 0) g.moveTo(x, yTop);
        else g.lineTo(x, yTop);
        g.lineTo(x, yBot);
      }
    } else {
      for (let i = 0; i < v.span; i++) {
        const x = v.span > 1 ? (i / (v.span - 1)) * W : 0;
        const y = yFor(arr[v.start + i]);
        if (i === 0) g.moveTo(x, y);
        else g.lineTo(x, y);
      }
    }
    g.stroke();
    g.restore();
  }

  function drawRealGrid() {
    ctx.save();
    ctx.fillStyle = '#05070a';
    ctx.fillRect(0, 0, W, H);
    const g = ctx.createRadialGradient(W / 2, H / 2, 10, W / 2, H / 2, Math.max(W, H) * 0.75);
    g.addColorStop(0, 'rgba(16, 30, 26, 0.32)');
    g.addColorStop(1, 'rgba(0, 0, 0, 0)');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, W, H);

    ctx.lineWidth = 1;
    ctx.strokeStyle = 'rgba(110, 160, 150, 0.085)';
    ctx.beginPath();
    for (let i = 0; i <= 50; i++) {
      const x = Math.round(i / 50 * W) + 0.5;
      ctx.moveTo(x, 0); ctx.lineTo(x, H);
    }
    for (let j = 0; j <= 40; j++) {
      const y = Math.round(j / 40 * H) + 0.5;
      ctx.moveTo(0, y); ctx.lineTo(W, y);
    }
    ctx.stroke();

    ctx.strokeStyle = 'rgba(110, 160, 150, 0.19)';
    ctx.beginPath();
    for (let i = 0; i <= 10; i++) {
      const x = Math.round(i / 10 * W) + 0.5;
      ctx.moveTo(x, 0); ctx.lineTo(x, H);
    }
    for (let j = 0; j <= 8; j++) {
      const y = Math.round(j / 8 * H) + 0.5;
      ctx.moveTo(0, y); ctx.lineTo(W, y);
    }
    ctx.stroke();

    ctx.strokeStyle = 'rgba(120, 190, 170, 0.26)';
    ctx.beginPath();
    ctx.moveTo(Math.round(W / 2) + 0.5, 0);
    ctx.lineTo(Math.round(W / 2) + 0.5, H);
    ctx.moveTo(0, Math.round(H / 2) + 0.5);
    ctx.lineTo(W, Math.round(H / 2) + 0.5);
    ctx.stroke();
    ctx.restore();
  }

  function drawReal() {
    const v = realView();
    real.view = v;
    real.trigd = v.trigd;
    drawRealGrid();

    const trigCh = real.trig.src;
    const trigDc = trigCh === 0 ? v.dcL : v.dcR;
    const trigY = H / 2 + real.ch[trigCh].pos * (H / 8)
      - ((real.trig.level + trigDc) / real.ch[trigCh].volts) * (H / 8);
    const traceX = v.trigX >= 0 ? ((v.trigX - v.start) / v.span) * W : -1;

    if (real.running && real.persist) {
      ensurePhos();
      const p = real.phos.ctx;
      p.save();
      p.globalCompositeOperation = 'destination-out';
      p.fillStyle = 'rgba(0,0,0,0.11)';
      p.fillRect(0, 0, W, H);
      p.restore();
      realTrace(p, v.arrR, v, 1, false);
      realTrace(p, v.arrL, v, 0, false);
      ctx.save();
      ctx.globalAlpha = 0.9;
      ctx.drawImage(real.phos.canvas, 0, 0, W, H);
      ctx.restore();
    }

    realTrace(ctx, v.arrR, v, 1);
    realTrace(ctx, v.arrL, v, 0);

    if (trigY > 3 && trigY < H - 3) {
      ctx.save();
      ctx.setLineDash([3, 6]);
      ctx.strokeStyle = 'rgba(255, 180, 84, 0.2)';
      ctx.beginPath();
      ctx.moveTo(0, trigY);
      ctx.lineTo(W, trigY);
      ctx.stroke();
      ctx.setLineDash([]);
      ctx.fillStyle = '#ffb454';
      ctx.beginPath();
      ctx.moveTo(W, trigY);
      ctx.lineTo(W - 7, trigY - 4);
      ctx.lineTo(W - 7, trigY + 4);
      ctx.closePath();
      ctx.fill();
      ctx.restore();
    }

    if (traceX >= 0 && traceX <= W) {
      ctx.save();
      ctx.fillStyle = 'rgba(255, 180, 84, 0.9)';
      ctx.beginPath();
      ctx.moveTo(traceX, 0);
      ctx.lineTo(traceX - 5, 8);
      ctx.lineTo(traceX + 5, 8);
      ctx.closePath();
      ctx.fill();
      ctx.restore();
    }

    [1, 0].forEach(i => {
      const y0 = H / 2 + real.ch[i].pos * (H / 8);
      const color = i === 0 ? '#ffcf5c' : '#43c8ff';
      ctx.save();
      ctx.strokeStyle = color;
      ctx.globalAlpha = 0.6;
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.moveTo(0, y0);
      ctx.lineTo(9, y0);
      ctx.moveTo(4, y0 - 4);
      ctx.lineTo(9, y0);
      ctx.lineTo(4, y0 + 4);
      ctx.stroke();
      ctx.restore();
    });

    ctx.save();
    ctx.font = '9.5px ui-monospace, Consolas, monospace';
    ctx.textBaseline = 'bottom';
    ctx.textAlign = 'left';
    ctx.fillStyle = 'rgba(255, 207, 92, 0.9)';
    ctx.fillText(`CH1 ${fmtVolts(real.ch[0].volts)}V/div ${real.ch[0].coupling}`, 12, H - 21);
    ctx.fillStyle = 'rgba(67, 200, 255, 0.9)';
    ctx.fillText(`CH2 ${fmtVolts(real.ch[1].volts)}V/div ${real.ch[1].coupling}`, 12, H - 7);
    ctx.textAlign = 'right';
    ctx.fillStyle = 'rgba(160, 195, 205, 0.68)';
    ctx.fillText(`${fmtTimebase(real.timebase)}/div`, W - 12, H - 7);
    ctx.fillStyle = real.running ? (v.trigd ? 'rgba(61, 240, 176, 0.85)' : 'rgba(255, 180, 84, 0.85)') : 'rgba(160, 195, 205, 0.6)';
    ctx.fillText(
      !real.running ? 'STOP · 画面冻结'
        : real.armed ? 'SINGLE · 等待触发'
          : v.held ? 'HOLD · 无触发'
            : v.trigd ? "TRIG'D · 已同步" : 'AUTO · 自由运行',
      W - 12, H - 21
    );
    ctx.restore();

    if (real.armed && real.running && v.trigd) {
      realCapture();
      syncUI();
      toast('SINGLE：已抓到一次触发，自动 STOP。');
    }
  }

  function realCapture() {
    const prev = real.view;
    real.snap = {
      arrL: bufL.slice(), arrR: bufR.slice(), len: RING, sr: state.sr,
      center: prev && prev.span ? prev.start + prev.span / 2 : RING / 2,
      trig: prev && prev.trigX >= 0 ? prev.trigX : -1,
      at: performance.now()
    };
    real.running = false;
    real.armed = false;
    real.hold = null;
    real.trigd = false;
    clearPhos();
    syncRealUI();
  }

  function startRealRun() {
    real.running = true;
    real.snap = null;
    real.hold = null;
    clearPhos();
    syncRealUI();
  }

  function toggleRealRun() {
    if (real.running) {
      realCapture();
      toast('STOP：这一段深存储已冻结。现在改时基 / 电压档不会重影。');
    } else {
      startRealRun();
      toast('RUN：重新开始采集。');
    }
    syncUI();
  }

  function armSingle() {
    if (!real.running) startRealRun();
    real.armed = true;
    syncRealUI();
    toast('SINGLE 已武装：下一次触发后自动 STOP。');
  }

  function realAutoSet() {
    const f = (state.source === 'gen' ? state.freq : meas.freq) || 440;
    const target = (2 / Math.max(f, 20)) / 10;
    const timeOpts = [0.0001, 0.0002, 0.0005, 0.001, 0.002, 0.005, 0.01, 0.02];
    let bestT = timeOpts[0], err = Infinity;
    timeOpts.forEach(o => {
      const e = Math.abs(Math.log(o / target));
      if (e < err) { err = e; bestT = o; }
    });
    const voltOpts = [0.1, 0.2, 0.5, 1, 2];
    const vpp = state.source === 'gen' ? state.amp * 2 : Math.max(meas.vpp, 0.05);
    let bestV = voltOpts[0];
    for (const o of voltOpts) {
      if (vpp / 8 <= o * 0.8) { bestV = o; break; }
      bestV = o;
    }
    real.timebase = bestT;
    real.ch[0].volts = bestV;
    real.ch[1].volts = bestV;
    real.ch[0].pos = 0;
    real.ch[1].pos = 0;
    real.hpos = 0;
    real.trig.level = 0;
    real.trig.mode = 'auto';
    real.trig.edge = 'rising';
    if (!real.running) startRealRun();
    clearPhos();
    syncRealUI();
    syncUI();
    toast(`AUTO SET：${fmtTimebase(bestT)}/div · ${fmtVolts(bestV)} V/div`);
  }

  function syncRealBadge() {
    el.realTrigLed.classList.toggle('is-on', real.trigd && real.running);
    el.realTrigLed.classList.toggle('is-wait', !real.trigd && real.running);
    el.realTrigLed.textContent = !real.running ? 'STOP' : real.trigd ? "TRIG'D" : 'WAIT';
    el.realState.textContent = real.running
      ? (real.armed ? 'SINGLE · 待触发' : `RUN · ${real.trig.mode === 'auto' ? 'AUTO' : 'NORMAL'}`)
      : 'STOP · 已冻结';
  }

  function syncRealUI() {
    el.realRunText.textContent = real.running ? 'STOP' : 'RUN';
    el.realRun.classList.toggle('is-run', real.running);
    el.realRun.setAttribute('aria-label', real.running ? '停止采集' : '开始采集');
    el.realSingle.setAttribute('aria-pressed', String(real.armed));
    el.realPersist.setAttribute('aria-pressed', String(real.persist));
    syncRealBadge();
    el.realCoup1.textContent = real.ch[0].coupling;
    el.realCoup2.textContent = real.ch[1].coupling;
    el.realVolts1.value = String(real.ch[0].volts);
    el.realVolts2.value = String(real.ch[1].volts);
    el.realPos1.value = String(real.ch[0].pos);
    el.realPos2.value = String(real.ch[1].pos);
    el.realTime.value = String(real.timebase);
    el.realHpos.value = String(real.hpos);
    el.realTrigSrc.value = String(real.trig.src);
    el.realEdge.textContent = real.trig.edge === 'rising' ? '↑ 上升' : '↓ 下降';
    el.realTrigMode.value = real.trig.mode;
    el.realTrigLevel.value = String(real.trig.level);
  }

  /* ── protocol mode ───────────────────────────────────── */
  const PROTO_NAMES = { uart: 'UART', eth: '以太网', hdmi: 'HDMI', vga: 'VGA', dp: 'DisplayPort' };
  const HDMI_FMT = {
    '720p60': { label: '1280 × 720 @ 60', pix: 74.25e6, lane: 742.5e6 },
    '1080p60': { label: '1920 × 1080 @ 60', pix: 148.5e6, lane: 1.485e9 },
    '4k30': { label: '3840 × 2160 @ 30', pix: 297e6, lane: 2.97e9 }
  };
  const VGA_FMT = {
    '640': { label: '640 × 480 @ 60', clock: 25.175e6, h: [640, 16, 96, 48], v: [480, 10, 2, 33], hf: '31.47 kHz', vf: '59.94 Hz' },
    '800': { label: '800 × 600 @ 72', clock: 50e6, h: [800, 64, 120, 56], v: [600, 23, 6, 37], hf: '48.08 kHz', vf: '72.19 Hz' },
    '1024': { label: '1024 × 768 @ 60', clock: 65e6, h: [1024, 24, 136, 160], v: [768, 3, 6, 29], hf: '48.36 kHz', vf: '60.02 Hz' }
  };
  const DP_FMT = {
    hbr2: { label: 'DP 1.2 · HBR2', per: 5.4e9, enc: '8b/10b', eff: 0.8 },
    hbr3: { label: 'DP 1.4 · HBR3', per: 8.1e9, enc: '8b/10b', eff: 0.8 },
    uhbr10: { label: 'DP 2.0 · UHBR10', per: 10e9, enc: '128b/132b', eff: 128 / 132 }
  };
  const HEX_5B = {
    0: '11110', 1: '01001', 2: '10100', 3: '10101', 4: '01010', 5: '01011', 6: '01110', 7: '01111',
    8: '10010', 9: '10011', A: '10110', B: '10111', C: '11010', D: '11011', E: '11100', F: '11101'
  };

  function protoLabel() {
    if (proto.which === 'eth') return proto.eth === 100 ? '100BASE-TX' : '1000BASE-T';
    if (proto.which === 'hdmi') return `HDMI · ${proto.hdmi}`;
    if (proto.which === 'vga') return `VGA · ${VGA_FMT[proto.vga].label}`;
    if (proto.which === 'dp') return DP_FMT[proto.dp].label;
    return 'UART';
  }

  function protoRateText() {
    if (proto.which === 'uart') {
      return proto.baud >= 100000 ? (proto.baud / 1000).toFixed(1) + ' kBd' : (proto.baud / 1000).toFixed(2) + ' kBd';
    }
    if (proto.which === 'eth') return proto.eth === 100 ? '100 Mbit/s' : '1 Gbit/s';
    if (proto.which === 'hdmi') {
      const f = HDMI_FMT[proto.hdmi].lane;
      return f >= 1e9 ? (f / 1e9).toFixed(2) + ' Gbit/s' : (f / 1e6).toFixed(0) + ' Mbit/s';
    }
    if (proto.which === 'vga') return (VGA_FMT[proto.vga].clock / 1e6).toFixed(2) + ' MHz';
    return (DP_FMT[proto.dp].per / 1e9).toFixed(1) + ' Gbit/s/lane';
  }

  function protoChar() {
    const code = proto.message.charCodeAt(proto.byteIdx % proto.message.length);
    return { code, ch: code >= 32 && code < 127 ? proto.message[proto.byteIdx % proto.message.length] : '?' };
  }

  function protoAdvance() {
    proto.byteIdx = (proto.byteIdx + 1) % proto.message.length;
    proto.byte = protoChar().code;
  }

  function txt(s, x, y, color, size = 10, align = 'left', mono = false, weight = '') {
    ctx.save();
    ctx.font = `${weight}${size}px ${mono ? 'ui-monospace, Consolas, monospace' : '"PingFang SC", "Microsoft YaHei", system-ui, sans-serif'}`;
    ctx.fillStyle = color;
    ctx.textAlign = align;
    ctx.textBaseline = 'middle';
    ctx.fillText(s, x, y);
    ctx.restore();
  }

  function protoBackdrop() {
    ctx.fillStyle = '#05070a';
    ctx.fillRect(0, 0, W, H);
    const g = ctx.createRadialGradient(W * 0.22, H * 0.1, 20, W * 0.22, H * 0.1, W * 0.95);
    g.addColorStop(0, 'rgba(16, 32, 30, 0.35)');
    g.addColorStop(1, 'rgba(0, 0, 0, 0)');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, W, H);
    ctx.strokeStyle = 'rgba(110, 160, 150, 0.045)';
    ctx.lineWidth = 1;
    ctx.beginPath();
    for (let x = 0; x < W; x += 38) { ctx.moveTo(x + 0.5, 0); ctx.lineTo(x + 0.5, H); }
    for (let y = 0; y < H; y += 38) { ctx.moveTo(0, y + 0.5); ctx.lineTo(W, y + 0.5); }
    ctx.stroke();
  }

  function protoHead(title, sub) {
    txt(title, 18, 22, '#e8f0f6', 13, 'left', false, '600 ');
    txt(sub, 18, 40, '#61727e', 9.5, 'left', true);
    txt(protoRateText(), W - 18, 22, '#3df0b0', 11, 'right', true);
    txt(protoLabel(), W - 18, 40, '#61727e', 9.5, 'right', true);
  }

  function protoFoot(s) {
    txt(s, W - 16, H - 10, 'rgba(150, 180, 190, 0.5)', 9.5, 'right', false);
  }

  function protoSlot(progress, cols) {
    return Math.min(cols - 1, Math.max(0, Math.floor(progress * cols)));
  }

  function drawUart() {
    protoBackdrop();
    const { code, ch } = protoChar();
    const bits = [1, 0];
    for (let i = 0; i < 8; i++) bits.push((code >> i) & 1);
    bits.push(1);
    const names = ['空闲', '起始', 'D0', 'D1', 'D2', 'D3', 'D4', 'D5', 'D6', 'D7', '停止'];
    const cols = bits.length;
    const x0 = 42, x1 = W - 42;
    const yH = H * 0.34, yL = H * 0.55;
    const colW = (x1 - x0) / cols;
    const cycle = 2.2;
    const prog = (proto.phase % cycle) / cycle;
    const cur = protoSlot(prog, cols);
    const highV = 3.3;

    protoHead('UART · 异步串行', '1 根 TX 线 · 无时钟线 · 收发双方按约定波特率采样');

    ctx.fillStyle = 'rgba(61, 240, 176, 0.07)';
    ctx.fillRect(x0 + cur * colW, yH - 34, colW, yL - yH + 58);

    ctx.strokeStyle = 'rgba(110, 160, 150, 0.16)';
    ctx.setLineDash([2, 5]);
    ctx.beginPath();
    for (let i = 0; i <= cols; i++) {
      const x = Math.round(x0 + i * colW) + 0.5;
      ctx.moveTo(x, yH - 34);
      ctx.lineTo(x, yL + 24);
    }
    ctx.stroke();
    ctx.setLineDash([]);

    txt(`${highV.toFixed(1)} V`, x0 - 8, yH, 'rgba(160,190,200,0.55)', 8.5, 'right', true);
    txt('0 V', x0 - 8, yL, 'rgba(160,190,200,0.55)', 8.5, 'right', true);

    ctx.save();
    ctx.strokeStyle = '#3df0b0';
    ctx.lineWidth = 2;
    ctx.lineJoin = 'miter';
    ctx.shadowColor = 'rgba(61,240,176,0.8)';
    ctx.shadowBlur = 8;
    ctx.beginPath();
    ctx.moveTo(x0, yH);
    for (let i = 0; i < cols; i++) {
      const xa = x0 + i * colW;
      const y = bits[i] ? yH : yL;
      ctx.lineTo(xa, y);
      ctx.lineTo(xa + colW, y);
    }
    ctx.stroke();
    ctx.restore();

    for (let i = 0; i < cols; i++) {
      const cx = x0 + (i + 0.5) * colW;
      const isData = i >= 2 && i <= 9;
      const color = i === 1 ? '#ffb454' : i === 10 ? '#43c8ff' : isData ? 'rgba(180,205,215,0.75)' : 'rgba(130,155,165,0.6)';
      txt(names[i], cx, yH - 48, i === cur ? '#3df0b0' : color, 9, 'center', true, i === cur ? '600 ' : '');
      txt(String(bits[i]), cx, yL + 15, i === cur ? '#3df0b0' : 'rgba(160,190,200,0.7)', 10, 'center', true);
    }

    const cx = x0 + prog * (x1 - x0);
    const yNow = bits[Math.min(cur, cols - 1)] ? yH : yL;
    ctx.save();
    ctx.strokeStyle = 'rgba(61, 240, 176, 0.55)';
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(cx, yH - 60);
    ctx.lineTo(cx, yL + 26);
    ctx.stroke();
    ctx.fillStyle = '#3df0b0';
    ctx.beginPath();
    ctx.arc(cx, yNow, 3.5, 0, TAU);
    ctx.fill();
    ctx.restore();

    const dataBits = bits.slice(2, 10);
    txt(`0x${code.toString(16).toUpperCase().padStart(2, '0')}  '${ch}'`, 18, H * 0.72, '#e8f0f6', 24, 'left', true, '600 ');
    txt('LSB 先发', 18, H * 0.72 + 24, 'rgba(160,190,200,0.7)', 9.5, 'left');
    txt(`线上顺序  ${bits.slice(1).join(' ')}`, 140, H * 0.72 - 10, 'rgba(180,205,215,0.85)', 11, 'left', true);
    txt(`数据位（D0→D7）  ${dataBits.join(' ')}`, 140, H * 0.72 + 12, 'rgba(160,190,200,0.66)', 10, 'left', true);
    txt(`第 ${(proto.byteIdx % proto.message.length) + 1}/${proto.message.length} 个字符 · 信息 "${proto.message}"`, 140, H * 0.72 + 32, 'rgba(120,145,158,0.75)', 9.5, 'left');

    const bitUs = 1e6 / proto.baud;
    const frameUs = bitUs * 10;
    const slow = cycle / (frameUs * 1e-6);
    txt(`每位 ${bitUs.toFixed(2)} µs · 一帧 10 位 = ${frameUs.toFixed(1)} µs · 理论 ${(proto.baud / 10).toFixed(0)} B/s`, 18, H * 0.94, 'rgba(150,180,190,0.7)', 10, 'left', true);
    protoFoot(`演示已放慢约 ${slow >= 10000 ? (slow / 10000).toFixed(1) + ' 万' : slow.toFixed(0)} 倍 · 实际线上每秒 ${(proto.baud / 10).toFixed(0)} 字节`);
  }

  function drawEth() {
    protoBackdrop();
    const isGig = proto.eth === 1000;
    protoHead(isGig ? '以太网 · 1000BASE-T' : '以太网 · 100BASE-TX', isGig ? '4 对双绞线 · 每对同时双向收发 · PAM-5 五电平' : '2 对双绞线 · 一对发一对收 · 4B/5B 编码');

    const pinX = 24, pinY = 58, pinW = 132, pinH = 32;
    ctx.save();
    ctx.strokeStyle = 'rgba(140,180,200,0.3)';
    ctx.fillStyle = 'rgba(255,255,255,0.025)';
    ctx.lineWidth = 1;
    ctx.beginPath();
    if (ctx.roundRect) ctx.roundRect(pinX, pinY, pinW, pinH, 6);
    else ctx.rect(pinX, pinY, pinW, pinH);
    ctx.fill();
    ctx.stroke();
    for (let i = 0; i < 8; i++) {
      const x = pinX + 9 + i * 14.4;
      const used = isGig ? true : [1, 2, 3, 6].includes(i + 1);
      ctx.fillStyle = used ? (isGig ? 'rgba(61,240,176,0.75)' : (i < 2 ? 'rgba(255,207,92,0.8)' : 'rgba(67,200,255,0.8)')) : 'rgba(110,130,140,0.28)';
      ctx.fillRect(x, pinY + 6, 7, 16);
      txt(String(i + 1), x + 3.5, pinY + 31, used ? 'rgba(210,230,235,0.85)' : 'rgba(110,130,140,0.5)', 8, 'center', true);
    }
    ctx.restore();
    const legX = pinX + pinW + 14;
    txt(isGig ? 'RJ45 · 4 对全部使用' : 'RJ45 · 1/2 发送 · 3/6 接收', legX, 70, 'rgba(180,205,215,0.8)', 9.5, 'left');
    txt(isGig ? '每对 250 Mbit/s · 双向同时收发（回声消除）' : '4/5/7/8 空闲 · 千兆 4 对全用', legX, 86, 'rgba(120,145,158,0.7)', 9, 'left');

    const x0 = 30, x1 = W - 30;
    const top = isGig ? H * 0.3 : H * 0.4;
    const bottom = H * 0.8;
    const prog = (proto.phase % 5) / 5;

    ctx.strokeStyle = 'rgba(110,160,150,0.1)';
    ctx.beginPath();
    for (let i = 0; i <= 10; i++) {
      const x = Math.round(x0 + i / 10 * (x1 - x0)) + 0.5;
      ctx.moveTo(x, top - 8); ctx.lineTo(x, bottom);
    }
    ctx.stroke();

    if (!isGig) {
      const groups = 22, sub = 5;
      const hexes = 'A5C3E19B6D2F74E0C8';
      const slots = groups * sub;
      const sw = (x1 - x0) / slots;
      const yMid = (top + bottom) / 2;
      const amp = (bottom - top) * 0.34;
      let lvl = 0;
      const dirs = [1, -1];
      let di = 0;
      const levels = [];
      for (let g = 0; g < groups; g++) {
        const hex = hexes[g % hexes.length];
        const codeBits = HEX_5B[hex].split('').map(Number);
        for (let k = 0; k < sub; k++) {
          if (codeBits[k]) {
            const nxt = lvl + dirs[di];
            if (nxt > 1 || nxt < -1) { di = 1 - di; lvl = lvl + dirs[di]; }
            else lvl = nxt;
          }
          levels.push(lvl);
        }
      }
      const yFor = l => yMid - l * amp;
      ctx.save();
      ctx.strokeStyle = 'rgba(255, 180, 84, 0.28)';
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      for (let i = 0; i < slots; i++) {
        const x = x0 + i * sw;
        const y = yFor(-levels[i] * 0.9);
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        ctx.lineTo(x + sw, y);
      }
      ctx.stroke();
      ctx.restore();

      ctx.save();
      ctx.strokeStyle = '#43c8ff';
      ctx.lineWidth = 1.8;
      ctx.shadowColor = 'rgba(67,200,255,0.7)';
      ctx.shadowBlur = 7;
      ctx.beginPath();
      for (let i = 0; i < slots; i++) {
        const x = x0 + i * sw;
        const y = yFor(levels[i]);
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        ctx.lineTo(x + sw, y);
      }
      ctx.stroke();
      ctx.restore();

      for (let g = 0; g < groups; g++) {
        const xa = x0 + g * sub * sw;
        const xb = xa + sub * sw;
        const hex = hexes[g % hexes.length];
        const active = Math.floor(prog * groups) === g;
        ctx.strokeStyle = active ? 'rgba(61,240,176,0.7)' : 'rgba(110,160,150,0.25)';
        ctx.beginPath();
        ctx.moveTo(xa, top - 14); ctx.lineTo(xa, top - 20); ctx.lineTo(xb, top - 20); ctx.lineTo(xb, top - 14);
        ctx.stroke();
        txt(`${hex}`, (xa + xb) / 2, top - 30, active ? '#3df0b0' : 'rgba(160,190,200,0.55)', 9, 'center', true);
        txt(HEX_5B[hex], (xa + xb) / 2, top - 42, active ? 'rgba(61,240,176,0.8)' : 'rgba(120,145,158,0.5)', 8, 'center', true);
      }

      const cx = x0 + prog * (x1 - x0);
      ctx.save();
      ctx.strokeStyle = 'rgba(61,240,176,0.5)';
      ctx.beginPath();
      ctx.moveTo(cx, top - 14);
      ctx.lineTo(cx, bottom);
      ctx.stroke();
      ctx.restore();

      txt('TX+ 差分信号（MLT-3）', x0, top + 8, 'rgba(67,200,255,0.75)', 9.5, 'left');
      txt('+1', x0 - 4, yFor(1), 'rgba(160,190,200,0.4)', 8, 'right', true);

      txt('每个 5 位码组只携带 4 bit 数据：125 MBd × 4/5 = 100 Mbit/s。多出来的位用来保证足够的电平跳变，方便接收端恢复时钟。',
        18, H * 0.9, 'rgba(180,205,215,0.8)', 10.5, 'left');
      protoFoot('4B/5B · MLT-3 三电平 · CAT5 双绞线');
    } else {
      const lanes = ['A', 'B', 'C', 'D'];
      const colors = ['#3df0b0', '#43c8ff', '#ffcf5c', '#b98cff'];
      const laneH = (bottom - top) / 4;
      lanes.forEach((ln, li) => {
        const yMid = top + laneH * (li + 0.5);
        const amp = laneH * 0.26;
        const slots = 70;
        const sw = (x1 - x0) / slots;
        let seed = 1234 + li * 97;
        const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
        const lv = [];
        for (let i = 0; i < slots; i++) {
          lv.push(Math.round(rnd() * 4) - 2);
        }
        ctx.save();
        ctx.strokeStyle = colors[li];
        ctx.lineWidth = 1.6;
        ctx.shadowColor = colors[li];
        ctx.shadowBlur = 6;
        ctx.beginPath();
        for (let i = 0; i < slots; i++) {
          const x = x0 + i * sw;
          const y = yMid - lv[i] * amp * 0.5;
          if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
          ctx.lineTo(x + sw, y);
        }
        ctx.stroke();
        ctx.restore();
        txt(`对 ${ln}`, x0 - 6, yMid, colors[li], 9.5, 'right', true);
        txt('+1', x0 - 6, yMid - amp, 'rgba(140,165,175,0.35)', 7.5, 'right', true);
        txt('−1', x0 - 6, yMid + amp, 'rgba(140,165,175,0.35)', 7.5, 'right', true);
      });
      const cx = x0 + prog * (x1 - x0);
      ctx.save();
      ctx.strokeStyle = 'rgba(61,240,176,0.4)';
      ctx.setLineDash([3, 5]);
      ctx.beginPath();
      ctx.moveTo(cx, top);
      ctx.lineTo(cx, bottom);
      ctx.stroke();
      ctx.restore();

      txt('五个电平（PAM-5）每个符号携带 2 bit：125 MBd × 2 bit × 4 对 = 1 Gbit/s。四对线同时收发，靠回声消除把“自己发的”从“对方发的”里减掉。',
        18, H * 0.9, 'rgba(180,205,215,0.8)', 10.5, 'left');
      protoFoot('4D-PAM5 · 125 MBd · CAT5e / CAT6');
    }
  }

  function drawHdmi() {
    protoBackdrop();
    protoHead('HDMI · TMDS 差分传输', '3 对数据线 + 1 对时钟线 · 每个像素拆成比特流 · 8b/10b 编码');

    const fmt = HDMI_FMT[proto.hdmi];
    const lanes = [
      { name: 'TMDS Data 2', color: '#ff6b81', tag: 'R' },
      { name: 'TMDS Data 1', color: '#3df0b0', tag: 'G' },
      { name: 'TMDS Data 0', color: '#43c8ff', tag: 'B' }
    ];
    const x0 = 120, x1 = W - 28;
    const top = H * 0.24;
    const laneH = H * 0.115;
    const cells = 40;
    const cw = (x1 - x0) / cells;
    const prog = proto.phase % 8;
    const symbol = (proto.byteIdx * 13 + 7) % 1024;

    const shift = Math.floor((proto.phase % 8) * 5);
    lanes.forEach((lane, li) => {
      const y = top + li * laneH;
      txt(lane.name, x0 - 10, y, lane.color, 9, 'right', true);
      txt(`→ ${lane.tag}`, x0 - 10, y + 13, 'rgba(140,165,175,0.55)', 8, 'right', true);
      let bits = '';
      for (let i = 0; i < cells; i++) {
        const v = ((symbol >> ((i + li * 3 + shift) % 10)) ^ (i * 7 + li)) & 1;
        bits += v;
      }
      for (let i = 0; i < cells; i++) {
        const bit = bits[i] === '1';
        const x = x0 + i * cw;
        ctx.fillStyle = bit ? lane.color : 'rgba(255,255,255,0.04)';
        ctx.globalAlpha = bit ? 0.85 : 1;
        ctx.fillRect(x + 1, y - 6, cw - 2, 12);
        ctx.globalAlpha = 1;
        if (i % 10 === 0) {
          ctx.strokeStyle = 'rgba(61,240,176,0.35)';
          ctx.beginPath();
          ctx.moveTo(x, y - 12);
          ctx.lineTo(x, y + 12);
          ctx.stroke();
        }
      }
    });

    const clockY = top + 3 * laneH;
    txt('TMDS Clock', x0 - 10, clockY, '#ffb454', 9, 'right', true);
    for (let i = 0; i < cells; i++) {
      const x = x0 + i * cw;
      const bit = i % 2 === 0;
      ctx.fillStyle = bit ? 'rgba(255,180,84,0.8)' : 'rgba(255,255,255,0.04)';
      ctx.fillRect(x + 1, clockY - 6, cw - 2, 12);
    }

    const cx = x0 + (prog / 8 * cells) * cw;
    ctx.save();
    ctx.strokeStyle = 'rgba(61,240,176,0.35)';
    ctx.setLineDash([3, 5]);
    ctx.beginPath();
    ctx.moveTo(cx, top - 20);
    ctx.lineTo(cx, clockY + 18);
    ctx.stroke();
    ctx.restore();

    const by = H * 0.7;
    ctx.strokeStyle = 'rgba(140,180,200,0.18)';
    ctx.beginPath();
    ctx.moveTo(18, by - 20);
    ctx.lineTo(W - 18, by - 20);
    ctx.stroke();
    txt('8b/10b：每 8 个数据位编码成 10 个线上位', 18, by, '#e8f0f6', 11, 'left', false, '600 ');
    txt('多出来的 2 位让 0 和 1 的数量保持平衡、保证足够的跳变，接收端才能靠跳变沿恢复时钟。', 18, by + 20, 'rgba(160,190,200,0.7)', 10, 'left');
    txt(`分辨率 ${fmt.label}　像素时钟 ${(fmt.pix / 1e6).toFixed(2)} MHz　每 lane ${(fmt.lane / 1e9).toFixed(fmt.lane >= 1e9 ? 2 : 3)} Gbit/s　三路合计 ${(fmt.lane * 3 / 1e9).toFixed(2)} Gbit/s`,
      18, H * 0.88, 'rgba(180,205,215,0.8)', 10, 'left', true);
    protoFoot('HDMI 2.0 起还可能使用 FRL 与 DSC 压缩');
  }

  function drawVga() {
    protoBackdrop();
    protoHead('VGA · 模拟 RGB + 行场同步', '红 / 绿 / 蓝三路模拟电压 · 靠同步脉冲告诉显示器何时换行、换屏');
    const fmt = VGA_FMT[proto.vga];
    const [aH, fH, sH, bH] = fmt.h;
    const totalH = aH + fH + sH + bH;
    const [aV, fV, sV, bV] = fmt.v;
    const totalV = aV + fV + sV + bV;
    const prog = (proto.phase % 4) / 4;

    const monX = 26, monY = 64, monW = Math.min(W * 0.34, 300), monH = H * 0.52;
    ctx.save();
    ctx.strokeStyle = 'rgba(140,180,200,0.28)';
    ctx.fillStyle = 'rgba(255,255,255,0.018)';
    ctx.beginPath();
    if (ctx.roundRect) ctx.roundRect(monX, monY, monW, monH, 8);
    else ctx.rect(monX, monY, monW, monH);
    ctx.fill();
    ctx.stroke();
    ctx.restore();
    const inX = monX + 12, inY = monY + 12, inW = monW - 24, inH = monH - 24;
    const colors = ['#ff6b81', '#ffe066', '#3df0b0', '#43c8ff', '#b98cff', '#ff9f43', '#e8f0f6', '#7a8f9c'];
    const barW = inW / colors.length;
    colors.forEach((c, i) => {
      ctx.fillStyle = c;
      ctx.globalAlpha = 0.85;
      ctx.fillRect(inX + i * barW, inY, barW + 0.5, inH);
      ctx.globalAlpha = 1;
    });
    const scanY = inY + prog * inH;
    ctx.save();
    ctx.strokeStyle = 'rgba(255,255,255,0.75)';
    ctx.shadowColor = 'rgba(255,255,255,0.8)';
    ctx.shadowBlur = 8;
    ctx.beginPath();
    ctx.moveTo(inX, scanY);
    ctx.lineTo(inX + inW, scanY);
    ctx.stroke();
    ctx.restore();
    txt(`${fmt.label} 彩条`, monX + monW / 2, monY + monH + 14, 'rgba(160,190,200,0.65)', 9, 'center');

    const rx = monX + monW + 28, rw = W - rx - 26;
    const rowY = [H * 0.26, H * 0.42, H * 0.6, H * 0.76];
    const seg = (x, y, w, h, frac, color) => {
      ctx.fillStyle = color;
      ctx.fillRect(x, y, Math.max(1, w * frac), h);
    };

    txt('一行内的像素分配', rx, rowY[0] - 22, 'rgba(160,190,200,0.65)', 9, 'left');
    const totalW = rw;
    const wA = totalW * aH / totalH, wF = totalW * fH / totalH, wS = totalW * sH / totalH, wB = totalW * bH / totalH;
    seg(rx, rowY[0], totalW, 18, 1, 'rgba(61,240,176,0.16)');
    seg(rx, rowY[0], totalW, 18, aH / totalH, 'rgba(61,240,176,0.5)');
    seg(rx + wA, rowY[0], totalW, 18, fH / totalH, 'rgba(255,255,255,0.14)');
    seg(rx + wA + wF, rowY[0], totalW, 18, sH / totalH, 'rgba(255,180,84,0.6)');
    seg(rx + wA + wF + wS, rowY[0], totalW, 18, bH / totalH, 'rgba(67,200,255,0.22)');
    txt(`有效像素 ${aH}`, rx + wA / 2, rowY[0] + 9, '#e8f0f6', 8.5, 'center', true);
    txt(`前肩 ${fH}`, rx + wA + wF / 2, rowY[0] + 9, 'rgba(200,220,225,0.6)', 7.5, 'center', true);
    txt(`同步 ${sH}`, rx + wA + wF + wS / 2, rowY[0] + 9, '#1b1206', 7.5, 'center', true);
    txt(`后肩 ${bH}`, rx + wA + wF + wS + wB / 2, rowY[0] + 9, 'rgba(160,200,220,0.7)', 7.5, 'center', true);

    const lineX = rx + prog * totalW;
    txt(`行频 ${fmt.hf} · 一行 ${totalH} 个像素时钟`, rx, rowY[0] + 34, 'rgba(160,190,200,0.65)', 9, 'left');

    txt('HSYNC（负极性）', rx, rowY[1] - 14, 'rgba(255,180,84,0.8)', 9, 'left');
    const yH = rowY[1], hh = 16;
    ctx.fillStyle = 'rgba(255,180,84,0.75)';
    ctx.fillRect(rx, yH, wA + wF, hh);
    ctx.fillRect(rx + wA + wF + wS, yH, wB, hh);
    ctx.fillStyle = 'rgba(10,12,16,0.9)';
    ctx.fillRect(rx + wA + wF, yH, wS, hh);
    ctx.strokeStyle = 'rgba(255,180,84,0.3)';
    ctx.strokeRect(rx + 0.5, yH + 0.5, totalW - 1, hh - 1);
    txt('高', rx - 4, yH + 4, 'rgba(140,165,175,0.5)', 7.5, 'right', true);
    txt('低', rx - 4, yH + hh - 4, 'rgba(140,165,175,0.5)', 7.5, 'right', true);

    txt('一场内的行数', rx, rowY[2] - 14, 'rgba(160,190,200,0.65)', 9, 'left');
    const wVA = rw * aV / totalV, wVF = rw * fV / totalV, wVS = rw * sV / totalV, wVB = rw * bV / totalV;
    ctx.fillStyle = 'rgba(61,240,176,0.42)';
    ctx.fillRect(rx, rowY[2], wVA, 16);
    ctx.fillStyle = 'rgba(255,255,255,0.14)';
    ctx.fillRect(rx + wVA, rowY[2], wVF, 16);
    ctx.fillStyle = 'rgba(255,180,84,0.65)';
    ctx.fillRect(rx + wVA + wVF, rowY[2], wVS, 16);
    ctx.fillStyle = 'rgba(67,200,255,0.22)';
    ctx.fillRect(rx + wVA + wVF + wVS, rowY[2], wVB, 16);
    txt(`有效行 ${aV}`, rx + wVA / 2, rowY[2] + 8, '#e8f0f6', 8.5, 'center', true);
    txt(`场同步 ${sV}`, rx + wVA + wVF + wVS / 2, rowY[2] + 8, '#1b1206', 8, 'center', true);

    txt('VSYNC（负极性）', rx, rowY[3] - 14, 'rgba(255,180,84,0.8)', 9, 'left');
    const yV = rowY[3];
    ctx.fillStyle = 'rgba(255,180,84,0.75)';
    ctx.fillRect(rx, yV, wVA + wVF, 16);
    ctx.fillRect(rx + wVA + wVF + wVS, yV, wVB, 16);
    ctx.fillStyle = 'rgba(10,12,16,0.9)';
    ctx.fillRect(rx + wVA + wVF, yV, wVS, 16);
    ctx.strokeStyle = 'rgba(255,180,84,0.3)';
    ctx.strokeRect(rx + 0.5, yV + 0.5, rw - 1, 15);

    ctx.save();
    ctx.strokeStyle = 'rgba(61,240,176,0.6)';
    ctx.setLineDash([2, 4]);
    ctx.beginPath();
    ctx.moveTo(lineX, rowY[0]);
    ctx.lineTo(lineX, yH + hh);
    ctx.stroke();
    ctx.restore();

    txt(`R / G / B 三根线各自送出 0–0.7 V 的模拟电压，电压高低直接决定这一点的亮度和颜色。没有像素时钟线：显示器靠 HSYNC / VSYNC 自己“对齐”像素。`,
      18, H * 0.87, 'rgba(180,205,215,0.8)', 10.5, 'left');
    txt(`像素时钟 ${(fmt.clock / 1e6).toFixed(2)} MHz · 场频 ${fmt.vf} · 一场 ${totalV} 行`, 18, H * 0.945, 'rgba(150,180,190,0.65)', 9.5, 'left', true);
    protoFoot('VGA 接口：1 R · 2 G · 3 B · 13 HSync · 14 VSync');
  }

  function drawDp() {
    protoBackdrop();
    const f = DP_FMT[proto.dp];
    protoHead('DisplayPort · 主链路 + AUX', '4 条高速 lane 传输打包的像素 · AUX 负责协商与读取显示器信息');
    const x0 = 118, x1 = W - 28;
    const top = H * 0.22;
    const laneH = H * 0.095;
    const colors = ['#b98cff', '#43c8ff', '#3df0b0', '#ffcf5c'];
    const prog = (proto.phase % 6) / 6;
    const cells = 44;
    const cw = (x1 - x0) / cells;

    for (let li = 0; li < 4; li++) {
      const y = top + li * laneH;
      const color = colors[li];
      txt(`Lane ${li}`, x0 - 10, y, color, 9, 'right', true);
      let seed = 4321 + li * 131;
      const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
      for (let i = 0; i < cells; i++) {
        const bit = rnd() > 0.48;
        const x = x0 + i * cw;
        ctx.fillStyle = bit ? color : 'rgba(255,255,255,0.035)';
        ctx.globalAlpha = bit ? 0.8 : 1;
        ctx.fillRect(x + 1, y - 5, cw - 2, 10);
        ctx.globalAlpha = 1;
      }
      if (f.enc === '8b/10b' && li === 0) {
        for (let i = 0; i < cells; i += 10) {
          ctx.strokeStyle = 'rgba(61,240,176,0.3)';
          ctx.beginPath();
          ctx.moveTo(x0 + i * cw, y - 11);
          ctx.lineTo(x0 + i * cw, y + 11);
          ctx.stroke();
        }
      }
    }

    const auxY = top + 4 * laneH + H * 0.06;
    txt('AUX CH', x0 - 10, auxY, '#ffb454', 9, 'right', true);
    txt('1 Mbit/s 半双工', x0 - 10, auxY + 13, 'rgba(140,165,175,0.55)', 7.5, 'right');
    const auxSegs = 4;
    for (let i = 0; i < auxSegs; i++) {
      const x = x0 + i * (x1 - x0) / auxSegs;
      const w = (x1 - x0) / auxSegs;
      ctx.fillStyle = i === 0 ? 'rgba(255,180,84,0.55)' : i === auxSegs - 1 ? 'rgba(255,180,84,0.35)' : 'rgba(255,180,84,0.18)';
      ctx.fillRect(x + 3, auxY - 6, w - 6, 12);
      txt(i === 0 ? '请求' : i === auxSegs - 1 ? '应答' : '数据', x + w / 2, auxY, '#1b1206', 8, 'center');
    }

    const hpdY = auxY + H * 0.07;
    txt('HPD', x0 - 10, hpdY, '#3df0b0', 9, 'right', true);
    ctx.fillStyle = 'rgba(61,240,176,0.65)';
    ctx.fillRect(x0, hpdY - 4, (x1 - x0) * 0.75, 8);
    txt('显示器在线', x0 + 8, hpdY, '#06110d', 8, 'left');
    txt('热插拔检测', x0 + (x1 - x0) * 0.76 + 8, hpdY, 'rgba(140,165,175,0.55)', 8, 'left');

    const cx = x0 + prog * (x1 - x0);
    ctx.save();
    ctx.strokeStyle = 'rgba(61,240,176,0.35)';
    ctx.setLineDash([3, 5]);
    ctx.beginPath();
    ctx.moveTo(cx, top - 14);
    ctx.lineTo(cx, hpdY + 10);
    ctx.stroke();
    ctx.restore();

    const raw = f.per * 4;
    const eff = raw * f.eff;
    txt('像素被打成微包（Micro Packet）：包头说明“这包是什么”，后面跟像素数据。多条 lane 可以分摊同一条视频流，也可以各传各的。',
      18, H * 0.88, 'rgba(180,205,215,0.8)', 10.5, 'left');
    txt(`${f.label} · 4 × ${(f.per / 1e9).toFixed(1)} Gbit/s = ${(raw / 1e9).toFixed(1)} Gbit/s 原始 · ${f.enc} 后有效 ≈ ${(eff / 1e9).toFixed(1)} Gbit/s · AUX 1 Mbit/s`,
      18, H * 0.945, 'rgba(150,180,190,0.65)', 9.5, 'left', true);
    protoFoot('USB-C 的 DP Alt Mode 也用这套主链路');
  }

  function drawProto() {
    if (proto.which === 'uart') drawUart();
    else if (proto.which === 'eth') drawEth();
    else if (proto.which === 'hdmi') drawHdmi();
    else if (proto.which === 'vga') drawVga();
    else drawDp();
  }

  function drawCursor() {
    if (!cursor || !running) return;
    const { x, y } = cursor;
    ctx.save();
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.22)';
    ctx.setLineDash([3, 4]);
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(x + 0.5, 0);
    ctx.lineTo(x + 0.5, H);
    ctx.moveTo(0, y + 0.5);
    ctx.lineTo(W, y + 0.5);
    ctx.stroke();
    ctx.restore();
    void y;
  }

  function draw() {
    ctx.clearRect(0, 0, W, H);
    if (state.mode === 'scope') drawScope();
    else if (state.mode === 'real') drawReal();
    else if (state.mode === 'spectrum') drawSpectrum();
    else if (state.mode === 'xy') drawXY();
    else if (state.mode === 'proto') drawProto();
    else drawOut();
    drawCursor();
    if (state.mode === 'xy') updateXYMeta();
  }

  function updateXYMeta() {
    const f1 = meas.fx || (state.source === 'gen' ? state.freq : null);
    const f2 = meas.fy || (state.source === 'gen' ? state.freq * state.ratio + state.detune : null);
    let ph = meas.phase;
    if (state.source === 'gen') ph = state.phase;
    const parts = [];
    parts.push(`X ${f1 ? fmtFreq(f1) : '—'}`);
    parts.push(`Y ${f2 ? fmtFreq(f2) : '—'}`);
    if (meas.ratio) parts.push(`Y/X ${meas.ratio.toFixed(2)}`);
    if (ph !== null && ph !== undefined) parts.push(`Δφ ${Math.round(ph)}°`);
    el.xyMeta.textContent = parts.join('  ·  ');
  }

  /* ── readouts ────────────────────────────────────────── */
  function unit() {
    return state.source === 'gen' ? 'V' : 'FS';
  }

  function fmtFreq(f) {
    if (!f || !isFinite(f)) return '—';
    if (f >= 1000) return (f / 1000).toFixed(f >= 10000 ? 1 : 3) + ' kHz';
    return f.toFixed(1) + ' Hz';
  }

  function fmtNum(v, d = 2) {
    if (!isFinite(v)) return '—';
    return v.toFixed(d);
  }

  function setReadout(i, label, value, note, cls, hint) {
    const card = el.readoutValues[i].parentElement;
    el.readouts[i].textContent = label;
    el.readoutValues[i].innerHTML = value + (note ? ` <em>${note}</em>` : '');
    card.classList.toggle('is-live', cls === 'live');
    card.classList.toggle('is-warn', cls === 'warn');
    card.title = hint || '';
  }

  function readoutRows() {
    const u = unit();
    if (state.mode === 'scope') {
      const f = meas.freq;
      return [
        { label: '频率', value: f ? fmtFreq(f) : '—', note: '', cls: f ? 'live' : '', hint: '波形每秒重复多少次，单位 Hz。一个完整波形叫一个周期。' },
        { label: '周期', value: f ? (1000 / f).toFixed(3) : '—', note: f ? 'ms' : '', hint: '完成一个完整波形要多久，周期 = 1 ÷ 频率。' },
        { label: '峰峰值', value: fmtNum(meas.vpp), note: u, hint: '最高点和最低点之间的电压差，最直观的幅度指标。' },
        { label: '有效值', value: fmtNum(meas.rms), note: u, hint: '和这个波形发热效果相同的直流电压。正弦波的有效值约为峰峰值的 1/3.54。' },
        { label: '最大值', value: fmtNum(meas.max, 3), note: u, hint: '当前窗口里出现过的最高电压。' },
        { label: '占空比', value: fmtNum(meas.duty, 1), note: '%', hint: '一个周期里高电平占的比例。方波 50% 就是一半高、一半低。' }
      ];
    }
    if (state.mode === 'spectrum') {
      const p = lastSpec;
      return [
        { label: '主频', value: p.peakFreq ? fmtFreq(p.peakFreq) : '—', note: '', cls: p.peakFreq ? 'live' : '', hint: '能量最强的频率成分。正弦波只有一根，方波/锯齿波会有一排谐波。' },
        { label: '峰值电平', value: p.peakDb !== null ? p.peakDb.toFixed(1) : '—', note: 'dB', hint: '主频的幅度，用分贝表示。0 dB 是满幅，-20 dB 约为满幅的十分之一。' },
        { label: '频率分辨率', value: fmtNum(state.sr / FFT_N, 2), note: 'Hz', hint: 'FFT 能分开的最小频率间隔，由采样率和分析点数决定。' },
        { label: '采样率', value: (state.sr / 1000).toFixed(1), note: 'kSa/s', hint: '每秒采多少个点。采样率至少要是信号最高频率的两倍，否则会混叠。' },
        { label: '分析窗口', value: '4096', note: 'Hann', hint: '参与 FFT 的采样点数，点越多频率越准，但刷新越慢。Hann 窗用来减少频谱泄漏。' },
        { label: '信号源', value: state.source === 'gen' ? '内置' : (state.inputReady ? '外部' : '未接入'), note: '', hint: '内置信号由浏览器合成；外部信号来自麦克风或声卡线路输入。' }
      ];
    }
    if (state.mode === 'out') {
      const on = output.started;
      return [
        { label: 'CH1 频率 (X)', value: fmtFreq(state.freq), note: '', cls: 'live', hint: '左声道送出的频率，接真实示波器的 CH1 / X 通道。' },
        { label: 'CH2 频率 (Y)', value: fmtFreq(outFreq2()), note: '', cls: 'live', hint: '右声道送出的频率，接 CH2 / Y 通道。两路频率比和相位差决定李萨如图。' },
        { label: '频率比 Y:X', value: (outFreq2() / Math.max(state.freq, 1e-6)).toFixed(2), note: '', hint: 'Y 频率 ÷ X 频率。1:1 是圆或斜线，2:1 是竖着的 8 字。' },
        { label: '相位差', value: Math.round(state.phase) + '°', note: '', hint: '1:1 时 0° 是斜线，90° 是圆，180° 是反斜线。' },
        { label: '输出电平', value: state.outLevel.toFixed(1), note: 'dBFS', cls: state.outLevel > -6 ? 'warn' : '', hint: '数字满幅的分贝值，0 dBFS 最大。太响就往下调，别一上来就拉满。' },
        { label: '输出状态', value: on ? '输出中' : '未启动', note: '', cls: on ? 'live' : 'warn', hint: '「输出中」表示信号已经真的送到耳机口 / 声卡，示波器上应该能看到波形。' }
      ];
    }
    if (state.mode === 'real') {
      const s = realStats();
      return [
        { label: 'CH1 频率', value: s.freq ? fmtFreq(s.freq) : '—', note: '', cls: s.freq ? 'live' : '', hint: '从示波器当前这一屏 CH1 波形测得。STOP 之后读数也不会变，因为量的是冻结的那段记录。' },
        { label: '周期', value: s.freq ? (1000 / s.freq).toFixed(3) : '—', note: s.freq ? 'ms' : '', hint: '一个完整波形的时间，等于 1 ÷ 频率。' },
        { label: '峰峰值', value: fmtNum(s.vpp), note: 'V', hint: 'CH1 最高点和最低点的电压差。真实示波器上就是“几格 × 电压档”。' },
        { label: '有效值', value: fmtNum(s.rms), note: 'V', hint: '和这个波形发热效果相同的直流电压。正弦波约等于峰峰值 ÷ 2.83。' },
        { label: '触发电平', value: real.trig.level.toFixed(1), note: 'V', hint: '电压穿过这个值时开始采集。放在波形中间最容易稳定；超出波形范围就不会触发。' },
        { label: '采集状态', value: !real.running ? 'STOP' : real.armed ? 'SINGLE' : 'RUN', note: '', cls: real.running ? 'live' : 'warn', hint: 'RUN 实时采集；STOP 冻结深存储；SINGLE 等一次触发后自动停。' }
      ];
    }
    if (state.mode === 'proto') return protoRows();

    const fx = meas.fx, fy = meas.fy;
    const ph = meas.phase;
    const ch = state.source === 'gen' ? '内置双通道' : (!state.inputReady ? '未接入' : (state.channelMode === 'stereo' ? 'L / R 立体声' : (state.channelMode === 'dual' ? '双声道同相' : '单声道')));
    return [
      { label: 'X 频率', value: fx ? fmtFreq(fx) : '—', note: '', cls: fx ? 'live' : '', hint: 'X 轴（左声道 / CH1）的频率。' },
      { label: 'Y 频率', value: fy ? fmtFreq(fy) : '—', note: '', cls: fy ? 'live' : '', hint: 'Y 轴（右声道 / CH2）的频率。' },
      { label: '频率比 Y:X', value: meas.ratio ? meas.ratio.toFixed(2) : '—', note: '', hint: '两个频率的比值。比值决定了图形有几个环。' },
      { label: '相位差', value: ph !== null && ph !== undefined ? Math.round(ph) + '°' : '—', note: '', hint: '同一频率下两路信号的时间错位。0° 和 180° 是斜线，90° 是圆。' },
      { label: 'X 峰峰值', value: fmtNum(meas.vpp), note: u, hint: 'X 通道信号最高点和最低点的电压差。' },
      { label: '输入通道', value: ch, note: '', cls: state.source === 'input' && state.channelMode === 'mono' ? 'warn' : '', hint: '李萨如需要左右两个独立声道；单声道只能画出斜线。' }
    ];
  }

  function protoRows() {
    if (proto.which === 'uart') {
      const bitUs = 1e6 / proto.baud;
      const { code, ch } = protoChar();
      return [
        { label: '波特率', value: proto.baud >= 100000 ? (proto.baud / 1000).toFixed(1) : String(proto.baud), note: proto.baud >= 100000 ? 'kBd' : 'Bd', cls: 'live', hint: '每秒发送多少个“位”。注意：波特率是位速率，不是字节速率。' },
        { label: '每比特时间', value: bitUs.toFixed(2), note: 'µs', hint: '一个位在线上持续的时间，等于 1 ÷ 波特率。接收端就在每一位的中间时刻采样。' },
        { label: '一帧位数', value: '10', note: '位', hint: '1 个起始位 + 8 个数据位 + 1 个停止位；空闲时线路保持高电平。' },
        { label: '一帧时间', value: (bitUs * 10).toFixed(1), note: 'µs', hint: '发完一个字节实际占用的时间。帧与帧之间可以有任意长的空闲。' },
        { label: '理论吞吐', value: String(Math.round(proto.baud / 10)), note: 'B/s', hint: '不做流控、不算空闲时的上限：波特率 ÷ 10 bit/字节。' },
        { label: '当前字节', value: `0x${code.toString(16).toUpperCase().padStart(2, '0')} '${ch}'`, note: '', cls: 'live', hint: '按 LSB 先发的顺序出现在线上：先发最低位 D0，最后发最高位 D7。' }
      ];
    }
    if (proto.which === 'eth') {
      if (proto.eth === 100) {
        return [
          { label: '链路速率', value: '100', note: 'Mbit/s', cls: 'live', hint: '100BASE-TX 的有效数据速率。' },
          { label: '线路编码', value: '4B/5B', note: '', hint: '每 4 个数据位编成 5 个线上位，多出的位保证足够的跳变，方便接收端恢复时钟。' },
          { label: '符号率', value: '125', note: 'MBd', hint: '每秒 1.25 亿个码元；5 位码元 × 4/5 有效 = 100 Mbit/s。' },
          { label: '信号电平', value: 'MLT-3', note: '三电平', hint: '用 +1 / 0 / −1 三个电平，按 1→0→−1→0 循环跳变，降低高频成分。' },
          { label: '使用线对', value: '2', note: '对', hint: '一对发送（引脚 1/2），一对接收（引脚 3/6）；另外两对空闲。' },
          { label: '双工方式', value: '全双工', note: '', hint: '发送和接收各用一对线，可以同时进行。' }
        ];
      }
      return [
        { label: '链路速率', value: '1000', note: 'Mbit/s', cls: 'live', hint: '1000BASE-T 的有效数据速率。' },
        { label: '线路编码', value: '4D-PAM5', note: '', hint: '4 对线同时传，每对 5 个电平（−2…+2），每符号 2 bit。' },
        { label: '符号率', value: '125', note: 'MBd', hint: '每对线每秒 1.25 亿个符号：125 MBd × 2 bit × 4 对 = 1 Gbit/s。' },
        { label: '信号电平', value: 'PAM-5', note: '五电平', hint: '五个电压等级，比两电平能多传一倍信息，但对信噪比要求更高。' },
        { label: '使用线对', value: '4', note: '对', hint: '8 根线全部使用，每对同时双向传输，靠回声消除分开两个方向。' },
        { label: '线缆类别', value: 'CAT5e', note: '', hint: '千兆要求 Cat5e 或更高；线对绞距和接头质量会直接影响误码率。' }
      ];
    }
    if (proto.which === 'hdmi') {
      const f = HDMI_FMT[proto.hdmi];
      return [
        { label: '视频格式', value: f.label, note: '', cls: 'live', hint: '分辨率越高、刷新越快，像素时钟和每 lane 速率就越高。' },
        { label: '像素时钟', value: (f.pix / 1e6).toFixed(2), note: 'MHz', hint: '每秒传多少个像素。1080p60 是 148.5 MHz。' },
        { label: '每 lane 速率', value: (f.lane / 1e9).toFixed(3), note: 'Gbit/s', cls: 'live', hint: 'TMDS 每条数据 lane 的串行比特率，约等于像素时钟 × 10。' },
        { label: '三路合计', value: (f.lane * 3 / 1e9).toFixed(2), note: 'Gbit/s', hint: '三条数据 lane 的总原始带宽；还要扣除 8b/10b 编码开销。' },
        { label: '线路编码', value: '8b/10b', note: '', hint: '每 8 位数据编成 10 位，保证直流平衡和足够的跳变，接收端才能恢复时钟。' },
        { label: '差分通道', value: '3 + 1', note: '数据 + 时钟', hint: '三对 TMDS 数据 lane 分别传 R/G/B，另一对传参考时钟；DDC / CEC / HPD 是低速控制线。' }
      ];
    }
    if (proto.which === 'vga') {
      const f = VGA_FMT[proto.vga];
      return [
        { label: '分辨率', value: `${f.h[0]}×${f.v[0]}`, note: `@ ${f.label.split('@ ')[1]}`, cls: 'live', hint: '有效像素区域。消隐期还要额外占用时间，所以一行不是只有这么多像素。' },
        { label: '像素时钟', value: (f.clock / 1e6).toFixed(2), note: 'MHz', hint: '每秒输出多少个像素。VGA 没有单独的时钟线，显示器从同步信号和像素节奏里恢复。' },
        { label: '行频', value: f.hf, note: '', hint: '每秒扫多少行，等于像素时钟 ÷ 一行总像素数。' },
        { label: '场频', value: f.vf, note: '', hint: '每秒刷新多少幅画面，也就是通常说的刷新率。' },
        { label: '一行总像素', value: String(f.h.reduce((a, b) => a + b, 0)), note: '含消隐', hint: '有效像素 + 前肩 + 同步 + 后肩。同步脉冲就藏在这段“看不见”的时间里。' },
        { label: '同步极性', value: '负极性', note: 'H / V', hint: 'HSYNC 与 VSYNC 在同步期间拉低。极性反了，画面会不同步或偏移。' }
      ];
    }
    const f = DP_FMT[proto.dp];
    const raw = f.per * 4;
    return [
      { label: '链路速率', value: (f.per / 1e9).toFixed(1), note: 'Gbit/s/lane', cls: 'live', hint: '每条 lane 的原始串行速率，由链路训练协商决定。' },
      { label: '通道数', value: '4', note: 'lane', hint: 'DisplayPort 可以用 1 / 2 / 4 条 lane；显卡和显示器会自动协商。' },
      { label: '原始总带宽', value: (raw / 1e9).toFixed(1), note: 'Gbit/s', hint: '4 条 lane 加起来，还没扣编码开销。' },
      { label: '线路编码', value: f.enc, note: '', hint: f.enc === '8b/10b' ? '每 10 位里有 8 位是有效数据。' : '128b/132b：每 132 位里 128 位有效，开销从 20% 降到约 3%。' },
      { label: '有效带宽', value: (raw * f.eff / 1e9).toFixed(1), note: 'Gbit/s', hint: '扣掉编码开销后，真正能用来装像素数据的带宽。' },
      { label: 'AUX 通道', value: '1', note: 'Mbit/s', hint: '独立低速双向通道：读 EDID、协商链路速率、处理热插拔。' }
    ];
  }

  function updateReadouts() {
    readoutRows().forEach((r, i) => setReadout(i, r.label, r.value, r.note, r.cls, r.hint));
  }

  function updateScreenNote() {
    if (state.mode === 'proto' || state.mode === 'real') {
      el.screenNote.hidden = true;
      return;
    }
    let msg = '';
    if (state.mode === 'out') {
      if (!output.started) msg = '这是“电脑当信号源”的预览。点左侧「开始输出」，才会真的从耳机口把 CH1 / CH2 送给示波器。';
    } else if (state.source === 'input') {
      if (!state.inputReady) msg = '外部输入尚未接入。点左侧「接入音频输入」，并允许浏览器使用音频设备。';
      else if (state.mode === 'xy' && state.channelMode === 'mono') msg = '右声道没有信号，李萨如需要左右两个声道。请选择声卡 / 音频接口的立体声输入，或切回内置信号。';
    }
    el.screenNote.hidden = !msg;
    if (msg) el.screenNote.textContent = msg;
  }

  /* ── 讲解面板 ────────────────────────────────────────── */
  function waveName(w = state.wave) {
    return { sine: '正弦波', square: '方波', triangle: '三角波', sawtooth: '锯齿波' }[w] || '正弦波';
  }

  function xyPattern(fx, fy, ph, detune) {
    const ratio = fy / Math.max(fx, 1e-9);
    const p = ph === null || ph === undefined ? null : ((ph % 360) + 360) % 360;
    if (Math.abs(ratio - 1) < 0.02) {
      if (p === null) {
        return { name: '会缓慢变形的斜线 / 椭圆', meaning: '两路频率很接近但相位不固定时，图形会在斜线和圆之间来回变形。' };
      }
      if (p < 12 || p > 348) {
        return { name: '一条向右上方的斜线', meaning: '两路频率相同、相位几乎一样（0°），两个信号同时到达最大值，光点只能沿对角线来回跑。' };
      }
      if (Math.abs(p - 180) < 12) {
        return { name: '一条向右下方的斜线', meaning: '两路频率相同、相位差 180°（反相）：一个到正最大时，另一个正好到负最大。' };
      }
      if (Math.abs(p - 90) < 12 || Math.abs(p - 270) < 12) {
        return { name: '一个正圆或接近圆的椭圆', meaning: '频率相同、相位差 90°：X 到最大值时 Y 正好在零点，两个方向的运动错开四分之一圈，合成圆周运动。' };
      }
      return { name: '一个倾斜的椭圆', meaning: `频率相同，相位差 ${Math.round(p)}°。相位差越靠近 0° 或 180°，椭圆越扁；越靠近 90°，越接近正圆。` };
    }
    const options = [[1, 1], [2, 1], [3, 1], [1, 2], [3, 2], [2, 3]];
    let best = null;
    for (const [a, b] of options) {
      const err = Math.abs(ratio - a / b);
      if (!best || err < best.err) best = { a, b, err };
    }
    if (best && best.err < 0.04) {
      const { a, b } = best;
      const names = {
        '2:1': '上下两个环的“8”字',
        '1:2': '左右两个环的“8”字',
        '3:1': '竖着三个环的图形',
        '3:2': '3:2 的三环图形，像一朵花',
        '2:3': '2:3 的三环图形，横着展开'
      };
      return {
        name: names[`${a}:${b}`] || `${a}:${b} 的闭合图形`,
        meaning: `频率比 Y:X = ${a}:${b}：Y 跑 ${a} 圈时，X 只跑 ${b} 圈。数一数上下和左右的环数，就能反过来读出频率比。`
      };
    }
    if (detune > 0.01) {
      return { name: '一个正在缓慢转动的图形', meaning: `两路频率差 ${detune.toFixed(2)} Hz，相位差以这个速度循环变化，所以图形会不停地转 / 变形。` };
    }
    return { name: '一个不闭合的图形', meaning: '两路频率比不是简单整数比时，图形不会闭合，会一直“画新线”。' };
  }

  function insightScope() {
    const inputMode = state.source === 'input';
    const f = inputMode ? meas.freq : state.freq;
    const vpp = meas.vpp;
    const rms = meas.rms;
    const u = unit();
    const period = f ? 1000 / f : null;
    const clipped = vpp > 0 && (inputMode
      ? meas.max > 0.97 || meas.min < -0.97
      : meas.max > state.volts * 4 - 1e-3 || meas.min < -state.volts * 4 + 1e-3);
    const shape = {
      sine: '正弦波只有一个频率成分，是最“干净”的波；市电、音叉和很多传感器输出的都是它。',
      square: '方波只在高低两个电平之间跳变，边缘很陡。它由基频加奇次谐波（3f、5f…）叠成，所以听起来更“亮”。',
      triangle: '三角波线性上升、线性下降，转折有棱角。它的谐波按 1/n² 衰减，比方波柔和。',
      sawtooth: '锯齿波缓慢上升、瞬间回落，包含所有整数次谐波，常用来做扫描和合成音色。'
    }[state.wave];
    const text = inputMode
      ? `现在显示的是外部输入${state.channelMode === 'mono' ? '（左声道）' : '左声道 L'}的实时波形。横轴是时间，每格 ${fmtTimebase(state.timebase)}；纵轴是电压，每格 ${fmtVolts(state.volts)} FS（满幅）。真实信号的幅度会一直变，读数轻微跳动是正常的。`
      : `横轴是时间（每格 ${fmtTimebase(state.timebase)}，一屏 10 格），纵轴是电压（每格 ${fmtVolts(state.volts)} V，一屏 8 格）。波形每 ${period ? period.toFixed(2) : '—'} ms 重复一次，也就是 ${fmtFreq(f)}。`;
    const list = [];
    if (inputMode) {
      list.push('麦克风或线路输入的电平通常很小：0.01–0.5 V 很常见。波形几乎是一条直线时，先检查线有没有插好、系统输入音量是不是 0。');
    } else {
      list.push(shape);
    }
    list.push(`峰峰值 <b>${vpp.toFixed(2)} ${u}</b> 是最高点到最低点的差；有效值 <b>${rms.toFixed(2)} ${u}</b> 相当于“同样发热”的直流电压。`);
    if (!inputMode && state.wave === 'sine') list.push('正弦波的有效值 ≈ 峰峰值 ÷ 2.83。比如峰峰值 2 V，有效值约 0.71 V。');
    if (!inputMode && state.wave === 'square') list.push(`占空比 <b>${meas.duty.toFixed(1)}%</b>：高电平占一个周期的比例。50% 就是标准方波。`);
    list.push('波形能稳稳停住，是因为触发在“电压穿过触发电平”的瞬间开始画。把触发电平拖到波形中间最容易稳定；没有触发就会左右乱跑。');
    if (clipped) list.push('<b>波形已经顶到屏幕上下边缘：</b>说明幅度超过了电压档范围，测到的峰峰值是假的。把电压档调大一档再看。');
    else if (vpp > 0 && vpp < state.volts * 0.4 && !inputMode) list.push('波形只占了很小的高度：把电压档调小一档（比如 0.5 → 0.2 V/div），细节会更清楚。');
    return {
      title: inputMode ? '真实信号：先看形状，再看数字' : `${waveName()}：这条曲线在说什么`,
      text,
      list
    };
  }

  function insightSpectrum() {
    const p = lastSpec;
    const f = p.peakFreq;
    const db = p.peakDb;
    const gen = state.source === 'gen';
    const texts = [];
    texts.push(`横轴是频率（对数刻度，20 Hz – 20 kHz），纵轴是电平（dB：0 是满幅，越往下越小）。当前最高的一根谱线在 <b>${f ? fmtFreq(f) : '—'}</b>，电平 <b>${db !== null ? db.toFixed(1) + ' dB' : '—'}</b>。`);
    const list = [];
    if (gen) {
      if (state.wave === 'sine') list.push(`正弦波只有一根谱线（${fmtFreq(state.freq)}），所以它听起来最“纯”。如果旁边还有小峰，多半是噪声或失真。`);
      else if (state.wave === 'square') list.push(`方波会在 3f、5f、7f… 出现谐波（${fmtFreq(state.freq * 3)}、${fmtFreq(state.freq * 5)}…），一次比一次低；正是这些高频成分让方波有“棱角”。`);
      else if (state.wave === 'triangle') list.push(`三角波只有奇次谐波，而且按 1/n² 衰减（${fmtFreq(state.freq * 3)} 处约为基频的 1/9），所以听起来更柔和。`);
      else list.push(`锯齿波包含所有整数次谐波（2f、3f、4f… 即 ${fmtFreq(state.freq * 2)}、${fmtFreq(state.freq * 3)}…），常用来做扫频和合成音色。`);
    } else {
      list.push('人声、音乐是一大片峰；如果 50 Hz 或 100 Hz 附近有一根很稳的线，多半是电源工频干扰。');
    }
    list.push('dB 是对数刻度：下降 6 dB 约等于幅度减半，下降 20 dB 是幅度变成 1/10。所以频谱上差一点点高度，实际幅度可能差很多。');
    list.push(`频率分辨率 <b>${(state.sr / FFT_N).toFixed(2)} Hz</b>：比这个间隔更近的两根谱线会并在一起。想分得更细，就要更长的分析窗口。`);
    if (db !== null && db > -3) list.push('<b>峰值快到 0 dB 了：</b>再大就会削顶失真，频谱上会冒出额外的谐波。把幅度或输入音量调小一点。');
    return {
      title: gen ? `${waveName()}的频谱：一根线就是一个频率` : '真实信号的频谱',
      text: texts.join(''),
      list
    };
  }

  function insightXY() {
    const gen = state.source === 'gen';
    const fx = (gen ? state.freq : meas.fx) || null;
    const fy = (gen ? outFreq2() : meas.fy) || null;
    const ph = gen ? state.phase : meas.phase;
    const pat = fx && fy
      ? xyPattern(fx, fy, ph, state.detune)
      : { name: '还没读到两路信号', meaning: '等左右声道都有信号，图形才会出现。' };
    const list = [];
    list.push(`当前图形：<b>${pat.name}</b>。${pat.meaning}`);
    if (fx && fy) list.push(`数环数就能读频率比：上下有几个环，Y 就跑了几个周期；左右有几个环，X 就跑了几个周期。现在 Y:X ≈ <b>${(fy / fx).toFixed(2)}</b>。`);
    if (gen) {
      list.push(`差频 <b>${state.detune.toFixed(2)} Hz</b>：两路频率只差一点点时，相位差会以这个速度循环，图形看上去在慢慢转。调到 0 就静止。`);
      list.push('1 : 1 + 0° 是斜线，1 : 1 + 90° 是圆，1 : 2 是横着的 8 字。把相位从 0° 拖到 360°，能看到图形连续变形。');
    } else {
      if (state.channelMode === 'mono') list.push('<b>右声道没有信号：</b>李萨如需要两个独立声道（左→X，右→Y）。单声道只能画出一条斜线。');
      else list.push('外部输入时图形轻微抖动是正常的：两路信号的相位不完全固定。两个独立信号源之间总会有一点点频率差，图形就会慢慢转。');
    }
    return {
      title: `李萨如：${pat.name}`,
      text: 'X 轴是左声道（CH1），Y 轴是右声道（CH2）。示波器不再“随时间滚动”，而是把同一时刻的两个电压画成一个点；点连起来，就成了李萨如图。',
      list
    };
  }

  function insightOut() {
    const on = output.started;
    const f = state.freq;
    const fy = outFreq2();
    const pat = xyPattern(f, fy, state.phase, state.detune);
    const dev = state.outDeviceId ? '所选输出设备' : '系统默认输出';
    const text = on
      ? `电脑正在把 CH1 = ${fmtFreq(f)}（左声道）和 CH2 = ${fmtFreq(fy)}（右声道）送到${dev}。真实示波器上：CH1 接左声道、CH2 接右声道、GND 接插头最外圈。`
      : '这个模式让电脑当信号源：耳机口 / Line Out 送出两路信号，接到真实示波器上观察。浏览器必须先收到一次点击才允许发声，所以要点一下「开始输出」。';
    const list = [];
    list.push('示波器设置：CH1、CH2 都打开，电压档 0.5 V/div 起步，时基 1 ms/div；想看李萨如就按 X-Y 模式，CH1 当 X、CH2 当 Y。');
    list.push(`现在这组参数在真实示波器上应该看到：<b>${pat.name}</b>。${pat.meaning}`);
    list.push(`输出电平 <b>${state.outLevel.toFixed(1)} dBFS</b> ≈ ${(outPeak() * dbToGain(state.outLevel) * 1000).toFixed(0)} mVrms（按声卡满幅 1 Vrms 估算，系统音量也会影响实际大小）。先把音量调小，再慢慢加。`);
    list.push('<b>安全：</b>只接低压音频信号。不要接市电、功放输出或任何高压，否则会烧声卡，甚至触电。');
    if (on) list.push('停止输出后耳机口会立刻安静。如果示波器上还有波形，检查是不是还接着别的信号源。');
    return {
      title: on ? '正在输出：左声道 CH1，右声道 CH2' : '先接线，再点「开始输出」',
      text,
      list
    };
  }

  function insightReal() {
    const s = realStats();
    const running = real.running;
    const list = [];
    let text;
    if (running) {
      text = `这是在模拟一台真实的数字示波器：横向 10 格、纵向 8 格，CH1 每格 ${fmtVolts(real.ch[0].volts)} V，CH2 每格 ${fmtVolts(real.ch[1].volts)} V，时基 ${fmtTimebase(real.timebase)}/div。屏幕上的每个点都来自真实采样，并按触发对齐。`;
      list.push(real.trigd
        ? "右上角 <b>TRIG'D</b> 亮着，说明触发已经同步：每次采集都从波形穿过触发电平的同一相位开始，所以波形能稳稳停住。"
        : '现在没有稳定触发，屏幕在自由运行。如果「余辉」还开着，多次采集会错位叠在一起，就是实验课上看到的“重影”。');
      list.push('想消掉重影：把触发电平拖到波形上下沿之间，让它每个周期都触发一次；或者直接按 <b>STOP</b>。');
      list.push('<b>实验课的标准操作：</b>先把时基调得很密，让一屏塞满很多个周期，确认信号抓到了；按 STOP 冻结这一段深存储；再把时基调疏、慢慢看。STOP 后不再采集新数据，只是从同一段记录里重新取景，所以怎么调都不会重影。');
      list.push('SINGLE 是“等一次触发就停”，适合抓单次脉冲；AUTO SET 会按当前信号自动选时基和电压档，相当于真机上的 Auto 键。');
    } else {
      const snapSr = real.snap ? real.snap.sr : state.sr;
      text = `STOP：画面来自按下 STOP 那一刻的深存储快照（约 ${(RING / snapSr * 1000).toFixed(0)} ms 的记录）。现在改时基、电压档或水平位置，都只是从这段记录里重新取景，不会引入新的采样，所以不会重影。`;
      list.push('这就是为什么老师让你“先调密、按 STOP、再调疏”：先确保抓到了一整段，再慢慢放大看细节。如果一边采集一边调时基，每次扫到的相位不同，就会叠出重影。');
      list.push(`当前视野是 CH1 ${fmtVolts(real.ch[0].volts)} V/div、${fmtTimebase(real.timebase)}/div，共 ${realSpan()} 个采样点。`);
      if (real.persist) list.push('余辉在 STOP 时已经清空。按 RUN 才会重新开始采集，余辉也会重新累积。');
      list.push('按 RUN 继续实时采集；按 SINGLE 可以再抓一次触发后自动停下。');
    }
    if (s.freq) list.push(`CH1 当前频率 <b>${fmtFreq(s.freq)}</b>，峰峰值 <b>${s.vpp.toFixed(2)} V</b>。电压档太大时波形只占很小的高度，可以调小一档。`);
    if (s.vpp > 0 && s.vpp > real.ch[0].volts * 6) list.push('<b>波形快要超出屏幕了：</b>把 CH1 电压档调大一档，否则顶到边缘的峰峰值是假的。');
    if (state.source === 'input' && !state.inputReady) list.push('外部输入还没接入：先在左侧点「接入音频输入」。');
    return {
      title: running ? '真机示波器：RUN，正在采集' : '真机示波器：STOP，画面已冻结',
      text,
      list
    };
  }

  function insightProto() {
    if (proto.which === 'uart') {
      const bitUs = 1e6 / proto.baud;
      return {
        title: 'UART：一根线，靠“约定的时间”对齐',
        text: '串口没有时钟线。发送端按约定好的波特率一位一位往外送，接收端用同一个波特率在每一位的中间采样。起始位的下降沿告诉它“一个字节开始了”，停止位把线路拉回高电平。',
        list: [
          `一帧 = 起始位 0 + 8 个数据位（LSB 先发）+ 停止位 1，共 10 位。现在 ${proto.baud} Bd，一位 ${bitUs.toFixed(2)} µs，一帧 ${(bitUs * 10).toFixed(1)} µs。`,
          '“空闲高电平”很重要：没有数据时线路保持高电平，起始位的下降沿才能被识别出来。',
          '常见格式写作 <b>8N1</b>：8 个数据位、无校验、1 个停止位，也是本演示用的格式。',
          '收发双方必须约定同一个波特率；差太多会在错误的时刻采样，出现乱码。',
          '通信原理里这叫“异步串行”：不传时钟，靠起始位重新对齐。每帧只有 10 位，所以两端的时钟只要在一帧内足够准就行。',
          '实验：把单片机 TX 接到示波器 CH1，波特率 9600、触发设下降沿、电平 1.5 V 左右，就能看到同样的帧。'
        ]
      };
    }
    if (proto.which === 'eth') {
      const gig = proto.eth === 1000;
      return {
        title: gig ? '以太网：四对线同时跑五个电平' : '以太网：双绞线里跑的是编码后的模拟波形',
        text: gig
          ? '1000BASE-T 把 4 对双绞线全部用上，每对线同时双向传输。线上是 5 个电平（PAM-5），每个符号带 2 bit，125 MBd × 2 bit × 4 对 = 1 Gbit/s。'
          : '100BASE-TX 用两对双绞线：一对发、一对收。线上不是简单的 0/1 方波，而是 4B/5B 编码后的 MLT-3 三电平信号，符号率 125 MBd。',
        list: [
          gig
            ? 'PAM-5 用 −2 / −1 / 0 / +1 / +2 五个电平，一个符号带 log₂5 ≈ 2.32 bit，实际按 2 bit 使用并留出纠错余量。'
            : '4B/5B：每 4 个数据位换成 5 个线上位。多出来的位保证码流里有足够跳变，接收端才能靠跳变沿恢复时钟。',
          gig
            ? '四对线同时收发，靠“回声消除”把自己发出去的信号从接收信号里减掉，才能在同一对线上实现全双工。'
            : 'MLT-3：用 +1 / 0 / −1 三个电平循环跳变（0→+1→0→−1→0），把主要能量压到较低频率，减少对相邻线对的干扰。',
          '差分传输：TX+ 和 TX− 上跑相反的信号，接收端取两者之差。外界干扰同时加在两根线上，相减就被抵消了。',
          gig
            ? '8 根线全部使用，每对 250 Mbit/s；线缆至少要 Cat5e，接头和线序会直接影响误码率。'
            : '百兆全双工需要两对线：1/2 发送，3/6 接收；4/5/7/8 空闲。千兆则四对全用。',
          '通信原理对照：这就是“线路编码 + 码间干扰 + 时钟恢复 + 均衡”的实际工程版本。'
        ]
      };
    }
    if (proto.which === 'hdmi') {
      const f = HDMI_FMT[proto.hdmi];
      return {
        title: 'HDMI：三对数据线 + 一对时钟线',
        text: `HDMI 是数字接口。每个像素的 R/G/B 被拆成比特流，经过 8b/10b 编码，再用 TMDS 差分信号送到显示器；另外一对线专门传参考时钟。当前 ${f.label}，像素时钟 ${(f.pix / 1e6).toFixed(2)} MHz，每 lane ${(f.lane / 1e9).toFixed(2)} Gbit/s。`,
        list: [
          `三条数据 lane 合计 ${(f.lane * 3 / 1e9).toFixed(2)} Gbit/s 原始带宽，其中 8b/10b 编码要占掉 20%，真正用于像素的带宽更低。`,
          '8b/10b：8 位数据编成 10 位，保证 0/1 数量平衡（直流平衡）和足够的跳变，让接收端持续恢复时钟。',
          'TMDS 是差分信号：每对 D+ / D− 跑相反的信号，抗干扰能力强，适合高速长线。',
          '三条数据 lane 分别对应 R/G/B，但像素是被打包成码流后按 TMDS 协议分配的，不是“一根线固定一个颜色”。',
          '除主链路外，还有 DDC（读 EDID）、CEC（设备控制）、HPD（热插拔检测）等低速线。',
          '实验：抓 TMDS 需要 ≥ 1 GHz 带宽的差分探头和高速示波器；普通示波器通常只能看 DDC / CEC 这些低速控制线。'
        ]
      };
    }
    if (proto.which === 'vga') {
      const f = VGA_FMT[proto.vga];
      return {
        title: 'VGA：三路模拟电压 + 两根同步线',
        text: `VGA 不传“像素数字”，而是直接把每个像素的 R/G/B 亮度变成 0–0.7 V 的模拟电压。显示器按 HSYNC / VSYNC 的节奏逐行、逐帧扫描。当前 ${f.label}，像素时钟 ${(f.clock / 1e6).toFixed(2)} MHz。`,
        list: [
          `一行 = 有效像素 + 前肩 + 同步 + 后肩。${f.h[0]}×${f.v[0]} 模式一行共 ${f.h.reduce((a, b) => a + b, 0)} 个像素时钟，其中只有 ${f.h[0]} 个可见。`,
          'HSYNC 告诉显示器“这一行结束了，回到左边”；VSYNC 告诉它“这一屏结束了，回到顶部”。同步期间电子束被关掉，所以看不到。',
          '前肩 / 后肩是留给显示器反应的时间；没有它们，画面会偏移或边缘发黑。',
          'VGA 没有像素时钟线，显示器靠同步信号和像素节奏自行恢复时序；分辨率越高，像素时钟越快，线材要求也越高。',
          '这就是“模拟视频”：电压连续变化，干扰会直接变成颜色和亮度的偏差；HDMI / DP 用数字传输，抗干扰更强。',
          `实验：用示波器看 VGA 第 13 脚 HSYNC，能看到约 ${f.hf} 的负极性行同步脉冲；看 R/G/B 则是随画面变化的模拟波形。`
        ]
      };
    }
    const f = DP_FMT[proto.dp];
    const raw = f.per * 4;
    return {
      title: 'DisplayPort：把像素打成包，用多条 lane 送',
      text: `DisplayPort 把视频像素、音频和控制信息打成微包（Micro Packet），通过 1–4 条高速差分 lane 发送；另一条 AUX 通道负责协商和读取显示器信息。当前 ${f.label}，每 lane ${(f.per / 1e9).toFixed(1)} Gbit/s，4 lane 原始 ${(raw / 1e9).toFixed(1)} Gbit/s。`,
      list: [
        `HBR2 每 lane 5.4 Gbit/s，HBR3 8.1 Gbit/s，UHBR10 10 Gbit/s；4 lane 原始总带宽分别是 21.6 / 32.4 / 40 Gbit/s。`,
        `${f.enc} ${f.enc === '8b/10b' ? '有 20% 编码开销' : '只有约 3% 编码开销'}，所以 UHBR10 的有效带宽明显更高。`,
        '主链路传的是“包”而不是固定时序：包头说明数据类型、像素格式和所属流，因此一条 link 可以同时传多路视频（MST）。',
        'AUX 通道只有 1 Mbit/s，但很关键：读 EDID、协商 lane 数和速率、处理 HPD 热插拔。',
        'DP 和 HDMI 都是数字差分接口，但 DP 更强调“多流、打包、可扩展”；USB-C 的 DP Alt Mode 也复用这套协议。',
        '通信原理对照：这是“分组传输 + 链路训练 + 多路复用”在显示接口上的应用。'
      ]
    };
  }

  function updateInsight(force) {
    const data = state.mode === 'out' ? insightOut()
      : state.mode === 'real' ? insightReal()
        : state.mode === 'proto' ? insightProto()
          : state.mode === 'scope' ? insightScope()
            : state.mode === 'spectrum' ? insightSpectrum()
              : insightXY();
    const sig = data.title + '\u0001' + data.text + '\u0001' + data.list.join('\u0001');
    if (!force && sig === insightSig) return;
    insightSig = sig;
    el.insightTitle.textContent = data.title;
    el.insightText.innerHTML = data.text;
    el.insightList.innerHTML = '';
    data.list.filter(Boolean).forEach(item => {
      const li = document.createElement('li');
      li.innerHTML = item;
      el.insightList.appendChild(li);
    });
  }


  /* ── loop ────────────────────────────────────────────── */
  function loop(ts) {
    if (!lastTs) lastTs = ts;
    const dt = clamp((ts - lastTs) / 1000, 0.001, 0.05);
    lastTs = ts;

    if (running) {
      if (state.source === 'gen') synthChunk(dt);
      else pullInput();
    }

    if (state.mode === 'proto' && proto.playing) {
      proto.phase += dt;
      if (proto.which === 'uart') {
        while (proto.phase >= 2.2) {
          proto.phase -= 2.2;
          protoAdvance();
        }
      } else if (proto.phase > 60) {
        proto.phase %= 60;
      }
    }

    if (ts - lastMeasure > 170) {
      updateMeasurements();
      if (state.source === 'input' && state.inputReady && ts - lastChannelCheck > 600) {
        detectChannels();
        lastChannelCheck = ts;
      }
      updateReadouts();
      if (state.mode === 'real') syncRealBadge();
      lastMeasure = ts;
    }
    if (ts - lastInsight > 550) {
      updateInsight();
      lastInsight = ts;
    }

    draw();
    requestAnimationFrame(loop);
  }

  /* ── toast ───────────────────────────────────────────── */
  function toast(message) {
    el.toast.textContent = message;
    el.toast.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { el.toast.hidden = true; }, 2800);
  }

  /* ── input ───────────────────────────────────────────── */
  function deviceLabel() {
    const opt = el.deviceSelect.selectedOptions[0];
    return opt && opt.value ? opt.textContent : '默认音频输入';
  }

  async function refreshDevices() {
    if (!navigator.mediaDevices?.enumerateDevices) return;
    try {
      const devices = await navigator.mediaDevices.enumerateDevices();
      const inputs = devices.filter(d => d.kind === 'audioinput');
      if (!inputs.length) return;
      const current = state.deviceId || (inputs[0] && inputs[0].deviceId) || '';
      el.deviceSelect.innerHTML = '';
      inputs.forEach((d, i) => {
        const o = document.createElement('option');
        o.value = d.deviceId;
        o.textContent = d.label || `输入设备 ${i + 1}`;
        el.deviceSelect.appendChild(o);
      });
      state.deviceId = inputs.some(d => d.deviceId === current) ? current : inputs[0].deviceId;
      el.deviceSelect.value = state.deviceId;
    } catch (e) { /* labels may be unavailable before permission */ }
  }

  function disconnectInput() {
    if (input.stream) {
      input.stream.getTracks().forEach(t => t.stop());
      input.stream = null;
    }
    try { if (input.src) input.src.disconnect(); } catch (e) {}
    try { if (input.splitter) input.splitter.disconnect(); } catch (e) {}
    try { if (input.anL) input.anL.disconnect(); } catch (e) {}
    try { if (input.anR) input.anR.disconnect(); } catch (e) {}
    input.src = null; input.splitter = null; input.anL = null; input.anR = null;
    input.ready = false;
    state.inputReady = false;
  }

  async function connectInput() {
    if (!navigator.mediaDevices?.getUserMedia) {
      toast('当前浏览器不支持音频输入。');
      return;
    }
    el.connectBtn.disabled = true;
    el.connectBtn.textContent = '连接中…';
    try {
      disconnectInput();
      const audio = {
        echoCancellation: false,
        noiseSuppression: false,
        autoGainControl: false,
        channelCount: { ideal: 2 }
      };
      if (state.deviceId) audio.deviceId = { exact: state.deviceId };
      const stream = await navigator.mediaDevices.getUserMedia({ audio });
      input.stream = stream;
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!input.ctx) input.ctx = new AC();
      if (input.ctx.state === 'suspended') await input.ctx.resume();
      const src = input.ctx.createMediaStreamSource(stream);
      const splitter = input.ctx.createChannelSplitter(2);
      src.connect(splitter);
      const anL = input.ctx.createAnalyser();
      const anR = input.ctx.createAnalyser();
      anL.fftSize = RING;
      anR.fftSize = RING;
      anL.smoothingTimeConstant = 0;
      anR.smoothingTimeConstant = 0;
      splitter.connect(anL, 0);
      splitter.connect(anR, 1);
      input.src = src; input.splitter = splitter; input.anL = anL; input.anR = anR;
      input.tmpL = new Float32Array(RING);
      input.tmpR = new Float32Array(RING);
      state.sr = input.ctx.sampleRate;
      input.ready = true;
      state.inputReady = true;
      el.levels.hidden = false;
      el.chanBadge.className = 'chan-badge ok';
      el.chanBadge.textContent = '已接入';
      el.chanHint.textContent = '正在读取左右声道';
      await refreshDevices();
      el.rateLabel.textContent = (state.sr / 1000).toFixed(1) + ' kSa/s';
      detectChannels();
      updateScreenNote();
      toast(`已接入：${deviceLabel()}`);
    } catch (err) {
      const name = err && err.name;
      let msg = '音频输入接入失败。';
      if (name === 'NotAllowedError' || name === 'SecurityError') msg = '音频权限被拒绝。可在地址栏的权限设置里重新允许后重试。';
      else if (name === 'NotFoundError' || name === 'OverconstrainedError') msg = '没有找到可用的音频输入设备。';
      else if (name === 'NotReadableError') msg = '音频设备被其他程序占用，先关掉占用它的应用。';
      toast(msg);
      el.chanBadge.className = 'chan-badge mono';
      el.chanBadge.textContent = '未接入';
      el.chanHint.textContent = '可以重新点击接入，或切回内置信号';
      updateScreenNote();
    } finally {
      el.connectBtn.disabled = false;
      el.connectBtn.textContent = '接入音频输入';
    }
  }

  /* ── monitor ─────────────────────────────────────────── */
  function startMonitor() {
    if (state.source !== 'gen') {
      el.monitor.checked = false;
      toast('监听输出只作用于内置信号。');
      return;
    }
    if (output.started) {
      stopOutput();
      toast('监听会占用输出设备，已停止信号输出');
    }
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!monitor.ctx) monitor.ctx = new AC();
    if (monitor.ctx.state === 'suspended') monitor.ctx.resume();
    stopMonitor();
    const osc = monitor.ctx.createOscillator();
    const gain = monitor.ctx.createGain();
    gain.gain.value = 0.045;
    osc.type = state.wave;
    osc.frequency.value = state.freq;
    osc.connect(gain);
    gain.connect(monitor.ctx.destination);
    osc.start();
    monitor.osc = osc;
    monitor.gain = gain;
  }

  function stopMonitor() {
    if (monitor.osc) {
      try { monitor.osc.stop(); } catch (e) {}
      try { monitor.osc.disconnect(); } catch (e) {}
      monitor.osc = null;
    }
    if (monitor.gain) {
      try { monitor.gain.disconnect(); } catch (e) {}
      monitor.gain = null;
    }
  }

  function syncMonitor() {
    if (!monitor.osc) return;
    monitor.osc.type = state.wave;
    monitor.osc.frequency.setTargetAtTime(state.freq, monitor.ctx.currentTime, 0.02);
  }

  /* ── output: 电脑 → 真实示波器 ────────────────────────── */
  function outFreq2() {
    return clamp(state.freq * state.ratio + state.detune, 0.1, 20000);
  }

  function outPeak() {
    return clamp(state.amp / 2, 0.001, 1);
  }

  function dbToGain(db) {
    return Math.pow(10, db / 20);
  }

  function outGainValue() {
    return Math.max(0.0002, outPeak() * dbToGain(state.outLevel));
  }

  function phaseDelaySec(f) {
    const period = 1 / Math.max(f, 0.5);
    return clamp((state.phase % 360) / 360 * period, 0, 1.2);
  }

  function buildOutputGraph() {
    const c = output.ctx;
    const oscL = c.createOscillator();
    const oscR = c.createOscillator();
    const delayR = c.createDelay(1.4);
    const merger = c.createChannelMerger(2);
    const gain = c.createGain();
    const comp = c.createDynamicsCompressor();

    oscL.type = state.wave;
    oscR.type = state.wave;
    oscL.frequency.value = clamp(state.freq, 0.1, 20000);
    oscR.frequency.value = outFreq2();
    delayR.delayTime.value = phaseDelaySec(state.freq);

    comp.threshold.value = -6;
    comp.knee.value = 6;
    comp.ratio.value = 12;
    comp.attack.value = 0.003;
    comp.release.value = 0.12;

    oscL.connect(merger, 0, 0);
    oscR.connect(delayR);
    delayR.connect(merger, 0, 1);
    merger.connect(gain);
    gain.connect(comp);
    comp.connect(c.destination);

    gain.gain.value = 0.0001;
    gain.gain.exponentialRampToValueAtTime(outGainValue(), c.currentTime + 0.09);
    oscL.start();
    oscR.start();

    output.oscL = oscL; output.oscR = oscR; output.delayR = delayR;
    output.merger = merger; output.gain = gain; output.comp = comp;
  }

  function syncOutputParams() {
    if (!output.started || !output.ctx) return;
    const t = output.ctx.currentTime;
    if (output.oscL.type !== state.wave) {
      output.oscL.type = state.wave;
      output.oscR.type = state.wave;
    }
    const f = clamp(state.freq, 0.1, 20000);
    output.oscL.frequency.setTargetAtTime(f, t, 0.02);
    output.oscR.frequency.setTargetAtTime(outFreq2(), t, 0.02);
    output.delayR.delayTime.setTargetAtTime(phaseDelaySec(f), t, 0.035);
    output.gain.gain.setTargetAtTime(outGainValue(), t, 0.03);
  }

  function updateOutUI() {
    const on = output.started;
    el.outBadge.className = 'chan-badge ' + (on ? 'ok' : 'mono');
    el.outBadge.textContent = on ? '输出中' : '未启动';
    el.outHint.textContent = on
      ? '信号已送到输出设备，慢慢加电平，先确认示波器电压档'
      : '浏览器要先收到一次点击才允许发声';
    el.outStart.textContent = on ? '停止输出' : '开始输出';
    el.outStart.classList.toggle('is-on', on);
    el.outLive.hidden = !on;
    updateScreenNote();
  }

  async function startOutput() {
    if (output.started) { stopOutput(); return; }
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) { toast('这个浏览器不支持音频输出，换 Chrome / Edge 试试。'); return; }
    if (state.mode !== 'out') setMode('out');
    if (state.source !== 'gen') setSource('gen');
    stopMonitor();
    el.monitor.checked = false;

    el.outStart.disabled = true;
    try {
      if (!output.ctx) output.ctx = new AC({ latencyHint: 'interactive' });
      if (output.ctx.state === 'suspended') await output.ctx.resume();
      if (state.outDeviceId) {
        if (typeof output.ctx.setSinkId === 'function') {
          try { await output.ctx.setSinkId(state.outDeviceId); }
          catch (err) {
            state.outDeviceId = '';
            el.outDevice.value = '';
            toast('这个输出设备用不了，已改用系统默认输出。');
          }
        } else {
          state.outDeviceId = '';
          el.outDevice.value = '';
          toast('浏览器不支持选择输出设备，使用系统默认输出。');
        }
      }
      buildOutputGraph();
      output.started = true;
      if (Math.abs(state.sr - output.ctx.sampleRate) > 1) {
        state.sr = output.ctx.sampleRate;
        prefill();
      }
      insightSig = '';
      updateOutUI();
      syncUI();
      toast(`开始输出：左声道 ${fmtFreq(state.freq)}，右声道 ${fmtFreq(outFreq2())}`);
    } catch (err) {
      output.started = false;
      updateOutUI();
      toast('音频输出启动失败，检查输出设备是否被其他程序占用。');
    } finally {
      el.outStart.disabled = false;
    }
  }

  function stopOutput(immediate) {
    if (!output.started && !output.oscL && !output.gain) return;
    output.started = false;
    const c = output.ctx;
    const g = output.gain;
    if (c && g) {
      try {
        const t = c.currentTime;
        g.gain.cancelScheduledValues(t);
        g.gain.setValueAtTime(Math.max(g.gain.value, 0.0001), t);
        if (immediate) g.gain.setValueAtTime(0, t);
        else g.gain.exponentialRampToValueAtTime(0.0001, t + 0.06);
      } catch (e) {}
    }
    const oscL = output.oscL, oscR = output.oscR, delayR = output.delayR;
    const merger = output.merger, comp = output.comp;
    output.oscL = null; output.oscR = null; output.delayR = null;
    output.merger = null; output.gain = null; output.comp = null;

    const kill = () => {
      [oscL, oscR].forEach(o => {
        if (!o) return;
        try { o.stop(); } catch (e) {}
        try { o.disconnect(); } catch (e) {}
      });
      [delayR, merger, g, comp].forEach(n => {
        if (n) { try { n.disconnect(); } catch (e) {} }
      });
    };
    if (immediate) kill();
    else setTimeout(kill, 90);

    insightSig = '';
    updateOutUI();
    syncUI();
  }

  async function applyOutSink() {
    if (!output.ctx) return;
    if (typeof output.ctx.setSinkId !== 'function') {
      if (state.outDeviceId) {
        state.outDeviceId = '';
        el.outDevice.value = '';
        toast('当前浏览器不支持选择输出设备，用系统默认输出。');
      }
      return;
    }
    try {
      await output.ctx.setSinkId(state.outDeviceId || '');
      updateOutUI();
    } catch (err) {
      toast('切换输出设备失败，继续用原来的设备。');
    }
  }

  async function refreshOutDevices() {
    if (!navigator.mediaDevices?.enumerateDevices) return;
    try {
      const devices = await navigator.mediaDevices.enumerateDevices();
      const outs = devices.filter(d => d.kind === 'audiooutput');
      const current = state.outDeviceId;
      el.outDevice.innerHTML = '';
      const def = document.createElement('option');
      def.value = '';
      def.textContent = '系统默认输出';
      el.outDevice.appendChild(def);
      outs.forEach((d, i) => {
        const o = document.createElement('option');
        o.value = d.deviceId;
        o.textContent = d.label || `输出设备 ${i + 1}`;
        el.outDevice.appendChild(o);
      });
      state.outDeviceId = outs.some(d => d.deviceId === current) ? current : '';
      el.outDevice.value = state.outDeviceId;
    } catch (e) { /* 没有权限时只看得到默认设备 */ }
  }

  /* ── UI sync ─────────────────────────────────────────── */
  function hintForMode() {
    if (state.mode === 'real') return '真机模式：先调密 → 按 STOP 冻结深存储 → 再调疏，想看哪里看哪里，不会重影。空格键也能 RUN / STOP。';
    if (state.mode === 'proto') return '点左侧切换协议，看它们的物理层长什么样。UART 会自动逐字节发送，也可以点「下一个字节」手动推进。';
    if (state.mode === 'spectrum') return '频谱把波形拆成一根根竖线：每根线是一个频率成分，位置越高能量越大。鼠标移到屏上可以读具体频率。';
    if (state.mode === 'xy') return 'X 接左声道 / CH1，Y 接右声道 / CH2。图形是圆还是斜线，取决于两路信号的频率比和相位差。';
    if (state.mode === 'out') return '先从耳机口接一根 3.5 mm 转 BNC（或鳄鱼夹）的线：左声道→CH1，右声道→CH2，地→GND，再点「开始输出」。';
    return '现在看到的是内置信号。想测真实信号，点左侧「外部输入」；想把信号送给真实示波器，切到顶部「信号输出」。';
  }

  const PROTO_MICRO = {
    uart: '串口是最简单的一对一异步通信：一根 TX 线，靠“约定好的时间”逐位发送。',
    eth: '网线里跑的不是“0 和 1 的方波”，而是经过编码的多电平信号；一根网线里通常有好几对双绞线同时工作。',
    hdmi: 'HDMI 用 4 对差分线：3 对传像素数据，1 对传时钟。每个像素被拆成比特流，再用 8b/10b 编码送到线上。',
    vga: 'VGA 是模拟接口：红、绿、蓝三路电压连续变化，行同步和场同步告诉显示器“该换行了 / 该换屏了”。',
    dp: 'DisplayPort 像“打包快递”：主链路把像素打成微包，AUX 通道负责协商速率、读显示器信息。'
  };

  function protoModeLabel() {
    return {
      uart: 'UART · 异步串行',
      eth: proto.eth === 100 ? 'ETH · 100BASE-TX' : 'ETH · 1000BASE-T',
      hdmi: 'HDMI · TMDS',
      vga: 'VGA · 模拟 RGB',
      dp: 'DP · 主链路'
    }[proto.which];
  }

  function syncProtoUI() {
    $$('.proto-list [data-proto]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.proto === proto.which)));
    $$('[data-proto-opt]').forEach(node => node.classList.toggle('is-on', node.dataset.protoOpt === proto.which));
    el.protoTag.textContent = PROTO_NAMES[proto.which];
    el.protoMicro.textContent = PROTO_MICRO[proto.which];
    el.protoPlay.textContent = proto.playing ? '暂停' : '继续';
  }

  function syncUI() {
    const outMode = state.mode === 'out';
    const realMode = state.mode === 'real';
    const protoMode = state.mode === 'proto';
    $$('.modes button').forEach(b => b.setAttribute('aria-selected', String(b.dataset.mode === state.mode)));
    $$('[data-source]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.source === state.source)));
    $$('.waves button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.wave === state.wave)));
    el.freq.value = String(freqToSlider(state.freq));
    el.freqOut.textContent = fmtFreq(state.freq);
    el.amp.value = String(state.amp);
    el.ampOut.textContent = state.amp.toFixed(2) + ' V';
    el.offset.value = String(state.offset);
    el.offsetOut.textContent = (state.offset >= 0 ? '+' : '') + state.offset.toFixed(2) + ' V';
    el.ratio.value = String(state.ratio);
    el.phase.value = String(state.phase);
    el.phaseOut.textContent = Math.round(state.phase) + '°';
    el.detune.value = String(state.detune);
    el.detuneOut.textContent = state.detune.toFixed(2) + ' Hz';
    el.monitor.checked = !!monitor.osc;
    el.timebase.value = String(state.timebase);
    el.volts.value = String(state.volts);
    el.trigger.value = state.trigger;
    el.trigLevel.value = String(state.trigLevel);
    el.xyOnly.hidden = !(state.mode === 'xy' || outMode);
    el.genBox.hidden = protoMode || state.source !== 'gen';
    el.inputBox.hidden = protoMode || state.source !== 'input';
    el.outBox.hidden = !outMode;
    el.sourceSeg.hidden = outMode || protoMode;
    el.monitorSwitch.hidden = outMode || protoMode;
    el.offsetField.hidden = outMode || protoMode;
    el.screenBottom.hidden = outMode || realMode || protoMode;
    el.scopeDeck.hidden = !realMode;
    el.protoPanel.hidden = !protoMode;
    el.sourcePanel.hidden = protoMode;
    el.presetPanel.hidden = protoMode;
    el.wiringPanel.hidden = protoMode;
    el.sourceTag.textContent = output.started ? '输出中'
      : outMode ? '待输出'
        : protoMode ? PROTO_NAMES[proto.which]
          : (state.source === 'gen' ? '内置' : (state.inputReady ? '外部' : '待接入'));
    el.sourceTag.classList.toggle('is-input', state.source === 'input' && !outMode && !protoMode);
    el.srcLed.classList.toggle('input', (state.source === 'input' && !outMode && !protoMode) || protoMode);
    el.srcName.textContent = output.started || outMode ? 'OUT'
      : protoMode ? { uart: 'UART', eth: 'ETH', hdmi: 'HDMI', vga: 'VGA', dp: 'DP' }[proto.which]
        : (state.source === 'gen' ? 'GEN' : 'INPUT');
    el.modeLabel.textContent = outMode
      ? 'OUT · 双通道预览'
      : realMode ? `REAL · ${real.running ? 'RUN' : 'STOP'}`
        : protoMode ? protoModeLabel()
          : (state.mode === 'scope' ? 'CH1 · 时域' : state.mode === 'spectrum' ? 'FFT · 0–20 kHz' : 'X–Y · 李萨如');
    el.xyMeta.hidden = state.mode !== 'xy';
    el.freezeBtn.textContent = running ? '冻结' : '继续';
    el.freezeBtn.classList.toggle('is-frozen', !running);
    const active = realMode ? real.running : protoMode ? proto.playing : running;
    el.statusText.textContent = realMode
      ? (real.running ? '采集运行' : '采集停止')
      : protoMode ? (proto.playing ? '演示中' : '已暂停')
        : (running ? '运行中' : '已冻结');
    el.statusPod.classList.toggle('is-frozen', !active);
    el.frozenBadge.hidden = realMode || protoMode ? true : running;
    el.rateLabel.textContent = protoMode ? protoRateText() : (state.sr / 1000).toFixed(1) + ' kSa/s';
    el.hintText.textContent = hintForMode();
    syncProtoUI();
    syncRealUI();
    updateOutUI();
    updateScreenNote();
    updateReadouts();
    updateInsight(true);
  }

  function freqToSlider(f) {
    return 1000 * Math.log(f / F_MIN) / Math.log(F_MAX / F_MIN);
  }
  function sliderToFreq(v) {
    return F_MIN * Math.pow(F_MAX / F_MIN, v / 1000);
  }

  function fmtTimebase(t) {
    return t >= 0.001 ? (t * 1000) + ' ms' : (t * 1e6).toFixed(0) + ' µs';
  }

  function fmtVolts(v) {
    return v >= 1 ? String(v) : v.toFixed(2).replace(/0$/, '');
  }

  /* ── export ──────────────────────────────────────────── */
  function protoSetupLines() {
    if (proto.which === 'uart') {
      const bitUs = 1e6 / proto.baud;
      return [
        `协议　UART · 8N1 · ${proto.baud} Bd · 数据位 LSB 先发`,
        `每比特 ${bitUs.toFixed(2)} µs　一帧 10 位 ${(bitUs * 10).toFixed(1)} µs　理论 ${(proto.baud / 10).toFixed(0)} B/s`,
        `空闲高电平 · 起始位 0 · 8 数据位 · 停止位 1 · 无时钟线`
      ];
    }
    if (proto.which === 'eth') {
      return proto.eth === 100
        ? ['协议　100BASE-TX · 2 对双绞线 · 一对发一对收', '编码 4B/5B · MLT-3 三电平 · 符号率 125 MBd', '差分传输 · 全双工 · CAT5']
        : ['协议　1000BASE-T · 4 对双绞线 · 每对同时双向', '编码 4D-PAM5 · 五电平 · 符号率 125 MBd · 每对 250 Mbit/s', '差分传输 · 回声消除 · CAT5e / CAT6'];
    }
    if (proto.which === 'hdmi') {
      const f = HDMI_FMT[proto.hdmi];
      return [
        `协议　HDMI TMDS · ${f.label}`,
        `像素时钟 ${(f.pix / 1e6).toFixed(2)} MHz　每 lane ${(f.lane / 1e9).toFixed(3)} Gbit/s　三路合计 ${(f.lane * 3 / 1e9).toFixed(2)} Gbit/s`,
        '8b/10b 编码 · 3 条数据 lane + 1 条时钟 lane · TMDS 差分传输'
      ];
    }
    if (proto.which === 'vga') {
      const f = VGA_FMT[proto.vga];
      return [
        `协议　VGA · ${f.label}`,
        `像素时钟 ${(f.clock / 1e6).toFixed(2)} MHz　行频 ${f.hf}　场频 ${f.vf}`,
        `一行 ${f.h.reduce((a, b) => a + b, 0)} 像素（有效 ${f.h[0]}）· HSYNC / VSYNC 负极性 · R/G/B 模拟 0–0.7 V`
      ];
    }
    const f = DP_FMT[proto.dp];
    return [
      `协议　${f.label} · 4 lane`,
      `每 lane ${(f.per / 1e9).toFixed(1)} Gbit/s　原始 ${(f.per * 4 / 1e9).toFixed(1)} Gbit/s　${f.enc}`,
      `编码后有效 ≈ ${(f.per * 4 * f.eff / 1e9).toFixed(1)} Gbit/s · AUX 1 Mbit/s · HPD 热插拔检测`
    ];
  }

  function exportRecord() {
    const c = document.createElement('canvas');
    c.width = 1600; c.height = 1000;
    const g = c.getContext('2d');
    const now = new Date();
    const pad = n => String(n).padStart(2, '0');
    const stamp = `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}  ${pad(now.getHours())}:${pad(now.getMinutes())}:${pad(now.getSeconds())}`;
    const modeText = {
      scope: '示波器 · 时域', real: '真机示波器 · RUN / STOP', spectrum: '频谱 · FFT',
      xy: 'XY · 李萨如', out: '信号输出 · 双声道', proto: '通信协议 · ' + PROTO_NAMES[proto.which]
    }[state.mode];

    g.fillStyle = '#07090c';
    g.fillRect(0, 0, 1600, 1000);
    const glow = g.createRadialGradient(1240, -80, 40, 1240, -80, 900);
    glow.addColorStop(0, 'rgba(61, 240, 176, 0.11)');
    glow.addColorStop(1, 'rgba(7, 9, 12, 0)');
    g.fillStyle = glow;
    g.fillRect(0, 0, 1600, 1000);

    g.fillStyle = '#3df0b0';
    g.fillRect(60, 54, 34, 3);

    g.fillStyle = '#e8f0f6';
    g.font = '700 34px "PingFang SC", "Microsoft YaHei", system-ui, sans-serif';
    g.fillText('口袋实验室 · 实验记录', 60, 108);
    g.fillStyle = '#61727e';
    g.font = '500 12px ui-monospace, Consolas, monospace';
    g.fillText('POCKET LAB / SIGNAL RECORD', 60, 132);

    g.textAlign = 'right';
    g.fillStyle = '#8ba0ad';
    g.font = '13px ui-monospace, Consolas, monospace';
    g.fillText(stamp, 1540, 88);
    g.fillStyle = '#3df0b0';
    g.fillText(modeText, 1540, 110);
    g.fillStyle = '#61727e';
    const statusLine = state.mode === 'real'
      ? `${(state.sr / 1000).toFixed(1)} kSa/s · ${real.running ? 'RUN' : 'STOP'}`
      : state.mode === 'proto'
        ? `${protoRateText()} · ${proto.playing ? '演示中' : '已暂停'}`
        : (state.sr / 1000).toFixed(1) + ' kSa/s' + (running ? '' : ' · 已冻结');
    g.fillText(statusLine, 1540, 130);
    g.textAlign = 'left';

    const area = { x: 60, y: 164, w: 980, h: 460 };
    g.fillStyle = '#04060a';
    g.fillRect(area.x, area.y, area.w, area.h);
    const cw = canvas.width, ch = canvas.height;
    const scale = Math.min(area.w / cw, area.h / ch);
    const dw = cw * scale, dh = ch * scale;
    g.drawImage(canvas, area.x + (area.w - dw) / 2, area.y + (area.h - dh) / 2, dw, dh);
    g.strokeStyle = 'rgba(140, 180, 200, 0.18)';
    g.lineWidth = 1;
    g.strokeRect(area.x + 0.5, area.y + 0.5, area.w - 1, area.h - 1);

    const panel = { x: 1056, y: 164, w: 484, h: 460 };
    g.fillStyle = 'rgba(255, 255, 255, 0.026)';
    g.fillRect(panel.x, panel.y, panel.w, panel.h);
    g.strokeStyle = 'rgba(140, 180, 200, 0.16)';
    g.strokeRect(panel.x + 0.5, panel.y + 0.5, panel.w - 1, panel.h - 1);

    g.fillStyle = '#61727e';
    g.font = '11px ui-monospace, Consolas, monospace';
    g.fillText('MEASUREMENTS / 测量', panel.x + 22, panel.y + 32);
    g.strokeStyle = 'rgba(140, 180, 200, 0.13)';
    g.beginPath();
    g.moveTo(panel.x + 22, panel.y + 46);
    g.lineTo(panel.x + panel.w - 22, panel.y + 46);
    g.stroke();

    const rows = readoutRows();
    const rowH = 58;
    rows.forEach((r, i) => {
      const cy = panel.y + 78 + i * rowH;
      if (i) {
        g.strokeStyle = 'rgba(140, 180, 200, 0.07)';
        g.beginPath();
        g.moveTo(panel.x + 22, cy - rowH / 2);
        g.lineTo(panel.x + panel.w - 22, cy - rowH / 2);
        g.stroke();
      }
      g.textBaseline = 'middle';
      g.textAlign = 'left';
      g.fillStyle = '#5f7482';
      g.font = '12px "PingFang SC", "Microsoft YaHei", system-ui, sans-serif';
      g.fillText(r.label, panel.x + 22, cy);
      g.textAlign = 'right';
      g.fillStyle = r.cls === 'warn' ? '#ffb454' : '#3df0b0';
      g.font = '600 21px ui-monospace, Consolas, monospace';
      g.fillText(r.value + (r.note ? ' ' + r.note : ''), panel.x + panel.w - 22, cy);
    });
    g.textAlign = 'left';
    g.textBaseline = 'alphabetic';
    g.fillStyle = '#42525e';
    g.font = '11px ui-monospace, Consolas, monospace';
    g.fillText('实时测量值 · 未做校准', panel.x + 22, panel.y + panel.h - 16);

    const srcText = state.mode === 'out'
      ? `输出 · ${waveName()} ${fmtFreq(state.freq)}（L）/ ${fmtFreq(outFreq2())}（R） · ${state.outLevel.toFixed(1)} dBFS`
      : state.source === 'gen'
        ? `内置信号 · ${{ sine: '正弦', square: '方波', triangle: '三角', sawtooth: '锯齿' }[state.wave]} ${state.freq.toFixed(1)} Hz · ${state.amp.toFixed(2)} Vpp`
        : `外部输入 · ${state.inputReady ? (state.channelMode === 'stereo' ? 'L / R 立体声' : (state.channelMode === 'dual' ? '双声道同相' : '单声道')) : '未接入'}`;
    const tb = fmtTimebase(state.timebase) + '/div';
    const setupLines = state.mode === 'scope'
      ? [
        `信号源　${srcText}`,
        `时基 ${tb}　电压档 ${fmtVolts(state.volts)}/div　触发电平 ${(state.trigLevel * state.volts * 4).toFixed(2)} V`,
        `触发 ${({ auto: '自动', rising: '上升沿', falling: '下降沿', off: '关闭' })[state.trigger]}`
      ]
      : state.mode === 'real'
        ? [
          `模式　真机示波器 · ${real.running ? 'RUN 实时采集' : 'STOP 深存储冻结'} · ${real.trigd ? "TRIG'D 已同步" : '未触发'}`,
          `CH1 ${fmtVolts(real.ch[0].volts)} V/div ${real.ch[0].coupling}　CH2 ${fmtVolts(real.ch[1].volts)} V/div ${real.ch[1].coupling}`,
          `时基 ${fmtTimebase(real.timebase)}/div　水平位置 ${real.hpos.toFixed(2)}　触发 CH${real.trig.src + 1} ${real.trig.edge === 'rising' ? '上升沿' : '下降沿'} ${real.trig.level.toFixed(1)} V`
        ]
        : state.mode === 'spectrum'
          ? [
            `信号源　${srcText}`,
            'FFT 4096 点 · Hann 窗 · 20 Hz – 20 kHz 对数轴',
            `频率分辨率 ${(state.sr / FFT_N).toFixed(2)} Hz · 采样率 ${(state.sr / 1000).toFixed(1)} kSa/s`
          ]
          : state.mode === 'out'
            ? [
              `CH1 / X ← 左声道 ${fmtFreq(state.freq)}　　CH2 / Y ← 右声道 ${fmtFreq(outFreq2())}`,
              `频率比 Y:X = ${(outFreq2() / Math.max(state.freq, 1e-6)).toFixed(2)}　相位差 ${Math.round(state.phase)}°　差频 ${state.detune.toFixed(2)} Hz`,
              `输出电平 ${state.outLevel.toFixed(1)} dBFS · ${output.started ? '正在输出' : '未启动（仅预览）'} · 线路电平，严禁接市电 / 功放输出`
            ]
            : state.mode === 'proto'
              ? protoSetupLines()
              : [
                `X 通道　${state.source === 'gen' ? '内置 CH1' : '左声道 L'}　　Y 通道　${state.source === 'gen' ? '内置 CH2' : '右声道 R'}`,
                `频率比 Y:X = ${state.ratio}　　相位差 ${Math.round(state.phase)}°　　差频 ${state.detune.toFixed(2)} Hz`,
                'X–Y 合成 · 余辉叠加显示'
              ];

    g.fillStyle = '#61727e';
    g.font = '11px ui-monospace, Consolas, monospace';
    g.fillText('SETUP / 参数', 60, 668);
    g.fillStyle = '#8ba0ad';
    g.font = '14px "PingFang SC", "Microsoft YaHei", system-ui, sans-serif';
    setupLines.forEach((line, i) => g.fillText(line, 60, 696 + i * 28));

    g.strokeStyle = 'rgba(140, 180, 200, 0.15)';
    g.beginPath();
    g.moveTo(60, 892);
    g.lineTo(1540, 892);
    g.stroke();

    g.fillStyle = '#42525e';
    g.font = '12px ui-monospace, Consolas, monospace';
    g.fillText('所有信号均在本地浏览器计算与绘制 · 音频不会上传', 60, 926);
    g.textAlign = 'right';
    g.fillText('POCKET LAB · 1024', 1540, 926);
    g.textAlign = 'left';

    c.toBlob(blob => {
      if (!blob) return;
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = `pocket-lab-${now.getFullYear()}${pad(now.getMonth() + 1)}${pad(now.getDate())}-${pad(now.getHours())}${pad(now.getMinutes())}.png`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(() => URL.revokeObjectURL(a.href), 4000);
      toast('实验记录已导出');
    }, 'image/png');
  }

  /* ── events ──────────────────────────────────────────── */
  function setProto(which) {
    proto.which = which;
    proto.phase = 0;
    if (which === 'uart') proto.byte = protoChar().code;
    insightSig = '';
    clearPersist();
    syncUI();
  }

  function toggleProtoPlay() {
    proto.playing = !proto.playing;
    syncUI();
  }

  function setMode(mode) {
    if (state.mode === mode) return;
    state.mode = mode;
    if (mode === 'out') {
      if (state.source !== 'gen') {
        state.source = 'gen';
        disconnectInput();
        state.sr = output.ctx ? output.ctx.sampleRate : 48000;
        el.levels.hidden = true;
        state.channelMode = 'mono';
        genPhase.x = 0;
        genPhase.y = 0;
        prefill();
      }
      stopMonitor();
      el.monitor.checked = false;
      refreshOutDevices();
    }
    if (mode === 'real') {
      if (!running) {
        running = true;
        lastTs = 0;
      }
      real.running = true;
      real.armed = false;
      real.hold = null;
      real.snap = null;
      clearPhos();
      syncRealUI();
    }
    if (mode === 'proto') {
      proto.phase = 0;
    }
    if (mode !== 'real') {
      real.armed = false;
      clearPhos();
    }
    insightSig = '';
    clearPersist();
    syncUI();
  }

  function setSource(source) {
    if (state.source === source) return;
    if (source === 'input' && output.started) {
      stopOutput();
      toast('已停止信号输出，切到外部输入');
    }
    state.source = source;
    stopMonitor();
    el.monitor.checked = false;
    if (source === 'gen') {
      disconnectInput();
      state.sr = 48000;
      el.levels.hidden = true;
      genPhase.x = 0; genPhase.y = 0;
      state.channelMode = 'mono';
      prefill();
      clearPersist();
      syncUI();
      toast('已切回内置信号');
    } else {
      if (state.mode === 'out') state.mode = 'scope';
      state.sr = input.ctx ? input.ctx.sampleRate : 48000;
      clearPersist();
      syncUI();
      connectInput();
    }
  }

  function toggleFreeze() {
    running = !running;
    lastTs = 0;
    el.freezeBtn.textContent = running ? '冻结' : '继续';
    el.freezeBtn.classList.toggle('is-frozen', !running);
    el.statusText.textContent = running ? '运行中' : '已冻结';
    el.statusPod.classList.toggle('is-frozen', !running);
    el.frozenBadge.hidden = running;
    if (running) lastMeasure = 0;
  }

  function bind() {
    $$('.modes button').forEach(b => b.addEventListener('click', () => setMode(b.dataset.mode)));
    $$('[data-source]').forEach(b => b.addEventListener('click', () => setSource(b.dataset.source)));
    $$('.waves button').forEach(b => b.addEventListener('click', () => {
      state.wave = b.dataset.wave;
      prefill();
      clearPersist();
      syncUI();
      syncMonitor();
      syncOutputParams();
    }));

    el.freq.addEventListener('input', () => {
      state.freq = sliderToFreq(Number(el.freq.value));
      el.freqOut.textContent = fmtFreq(state.freq);
      syncMonitor();
      syncOutputParams();
    });
    el.amp.addEventListener('input', () => {
      state.amp = Number(el.amp.value);
      el.ampOut.textContent = state.amp.toFixed(2) + ' V';
      syncOutputParams();
    });
    el.offset.addEventListener('input', () => {
      state.offset = Number(el.offset.value);
      el.offsetOut.textContent = (state.offset >= 0 ? '+' : '') + state.offset.toFixed(2) + ' V';
    });
    el.ratio.addEventListener('change', () => {
      state.ratio = Number(el.ratio.value);
      clearPersist();
      updateReadouts();
      syncOutputParams();
    });
    el.phase.addEventListener('input', () => {
      state.phase = Number(el.phase.value);
      el.phaseOut.textContent = Math.round(state.phase) + '°';
      clearPersist();
      syncOutputParams();
    });
    el.detune.addEventListener('input', () => {
      state.detune = Number(el.detune.value);
      el.detuneOut.textContent = state.detune.toFixed(2) + ' Hz';
      syncOutputParams();
    });
    el.monitor.addEventListener('change', () => {
      if (el.monitor.checked) startMonitor();
      else stopMonitor();
    });

    el.outStart.addEventListener('click', startOutput);
    el.outLive.addEventListener('click', () => {
      stopOutput();
      toast('已停止输出');
    });
    el.outDevice.addEventListener('change', async () => {
      state.outDeviceId = el.outDevice.value;
      if (output.started) await applyOutSink();
    });
    el.outLevel.addEventListener('input', () => {
      state.outLevel = Number(el.outLevel.value);
      el.outLevelOut.textContent = state.outLevel.toFixed(1) + ' dBFS';
      syncOutputParams();
    });

    el.realRun.addEventListener('click', toggleRealRun);
    el.realSingle.addEventListener('click', armSingle);
    el.realAuto.addEventListener('click', realAutoSet);
    el.realPersist.addEventListener('click', () => {
      real.persist = !real.persist;
      if (!real.persist) clearPhos();
      syncRealUI();
      toast(real.persist ? '余辉已打开：未触发时会看到“重影”' : '余辉已关闭：只显示当前这一帧');
    });
    el.realCoup1.addEventListener('click', () => {
      real.ch[0].coupling = real.ch[0].coupling === 'DC' ? 'AC' : 'DC';
      real.hold = null;
      clearPhos();
      syncRealUI();
      toast(`CH1 耦合：${real.ch[0].coupling === 'DC' ? 'DC 直流耦合，保留直流分量' : 'AC 交流耦合，去掉直流分量'}`);
    });
    el.realCoup2.addEventListener('click', () => {
      real.ch[1].coupling = real.ch[1].coupling === 'DC' ? 'AC' : 'DC';
      real.hold = null;
      clearPhos();
      syncRealUI();
      toast(`CH2 耦合：${real.ch[1].coupling === 'DC' ? 'DC 直流耦合，保留直流分量' : 'AC 交流耦合，去掉直流分量'}`);
    });
    el.realVolts1.addEventListener('change', () => {
      real.ch[0].volts = Number(el.realVolts1.value);
      clearPhos();
      syncUI();
    });
    el.realVolts2.addEventListener('change', () => {
      real.ch[1].volts = Number(el.realVolts2.value);
      clearPhos();
      syncUI();
    });
    el.realPos1.addEventListener('input', () => {
      real.ch[0].pos = Number(el.realPos1.value);
      clearPhos();
    });
    el.realPos2.addEventListener('input', () => {
      real.ch[1].pos = Number(el.realPos2.value);
      clearPhos();
    });
    el.realTime.addEventListener('change', () => {
      real.timebase = Number(el.realTime.value);
      real.hold = null;
      clearPhos();
      syncUI();
    });
    el.realHpos.addEventListener('input', () => {
      real.hpos = Number(el.realHpos.value);
    });
    el.realTrigSrc.addEventListener('change', () => {
      real.trig.src = Number(el.realTrigSrc.value);
      real.hold = null;
      clearPhos();
      syncRealUI();
      updateReadouts();
    });
    el.realEdge.addEventListener('click', () => {
      real.trig.edge = real.trig.edge === 'rising' ? 'falling' : 'rising';
      real.hold = null;
      clearPhos();
      syncRealUI();
      updateReadouts();
    });
    el.realTrigMode.addEventListener('change', () => {
      real.trig.mode = el.realTrigMode.value;
      real.hold = null;
      clearPhos();
      syncRealUI();
      syncUI();
    });
    el.realTrigLevel.addEventListener('input', () => {
      real.trig.level = Number(el.realTrigLevel.value);
      clearPhos();
      updateReadouts();
    });
    el.realTrigLevel.addEventListener('dblclick', () => {
      real.trig.level = 0;
      el.realTrigLevel.value = '0';
      clearPhos();
      updateReadouts();
    });

    $$('.proto-list [data-proto]').forEach(b => b.addEventListener('click', () => setProto(b.dataset.proto)));
    el.protoPlay.addEventListener('click', toggleProtoPlay);
    el.protoNext.addEventListener('click', () => {
      protoAdvance();
      proto.phase = 0;
      syncUI();
      const { code, ch } = protoChar();
      toast(`下一个字节：0x${code.toString(16).toUpperCase().padStart(2, '0')} '${ch}'`);
    });
    el.uartBaud.addEventListener('change', () => {
      proto.baud = Number(el.uartBaud.value);
      proto.phase = 0;
      syncUI();
    });
    el.ethSpeed.addEventListener('change', () => {
      proto.eth = Number(el.ethSpeed.value);
      proto.phase = 0;
      syncUI();
    });
    el.hdmiFormat.addEventListener('change', () => {
      proto.hdmi = el.hdmiFormat.value;
      proto.phase = 0;
      syncUI();
    });
    el.vgaFormat.addEventListener('change', () => {
      proto.vga = el.vgaFormat.value;
      proto.phase = 0;
      syncUI();
    });
    el.dpRate.addEventListener('change', () => {
      proto.dp = el.dpRate.value;
      proto.phase = 0;
      syncUI();
    });

    el.timebase.addEventListener('change', () => {
      state.timebase = Number(el.timebase.value);
    });
    el.volts.addEventListener('change', () => {
      state.volts = Number(el.volts.value);
      clearPersist();
    });
    el.trigger.addEventListener('change', () => {
      state.trigger = el.trigger.value;
      clearPersist();
      updateReadouts();
    });
    el.trigLevel.addEventListener('input', () => {
      state.trigLevel = Number(el.trigLevel.value);
    });

    el.freezeBtn.addEventListener('click', toggleFreeze);
    el.exportBtn.addEventListener('click', exportRecord);
    el.connectBtn.addEventListener('click', connectInput);
    el.deviceSelect.addEventListener('change', async () => {
      state.deviceId = el.deviceSelect.value;
      if (state.source === 'input') await connectInput();
    });

    $$('.chips [data-preset]').forEach(b => b.addEventListener('click', () => {
      const p = b.dataset.preset;
      if (p === 'a4') {
        state.source = 'gen'; disconnectInput(); state.sr = 48000;
        state.mode = 'scope'; state.wave = 'sine'; state.freq = 440; state.amp = 1; state.offset = 0;
        state.timebase = 0.001; state.volts = 0.5; state.trigger = 'auto'; state.trigLevel = 0;
      } else if (p === 'mains') {
        state.source = 'gen'; disconnectInput(); state.sr = 48000;
        state.mode = 'scope'; state.wave = 'sine'; state.freq = 50; state.amp = 1;
        state.timebase = 0.005; state.volts = 0.5;
      } else if (p === 'square') {
        state.source = 'gen'; disconnectInput(); state.sr = 48000;
        state.mode = 'scope'; state.wave = 'square'; state.freq = 1000; state.amp = 1;
        state.timebase = 0.0002; state.volts = 0.5;
      } else {
        state.source = 'gen'; disconnectInput(); state.sr = 48000;
        state.mode = 'xy'; state.wave = 'sine'; state.freq = 440; state.amp = 1;
        state.ratio = 0.5; state.phase = 90; state.detune = 0.06;
      }
      stopMonitor(); el.monitor.checked = false;
      genPhase.x = 0; genPhase.y = 0;
      prefill();
      clearPersist();
      syncUI();
      syncOutputParams();
    }));

    el.hintClose.addEventListener('click', () => {
      el.hintBar.hidden = true;
      try { localStorage.setItem(HINT_KEY, '1'); } catch (e) {}
    });
    el.helpBtn.addEventListener('click', () => el.helpDialog.showModal());
    el.helpClose.addEventListener('click', () => el.helpDialog.close());
    el.helpOk.addEventListener('click', () => el.helpDialog.close());
    el.helpDialog.addEventListener('click', (e) => {
      const r = el.helpDialog.getBoundingClientRect();
      if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) el.helpDialog.close();
    });

    el.trigLevel.addEventListener('dblclick', () => {
      state.trigLevel = 0;
      el.trigLevel.value = '0';
    });

    canvas.addEventListener('pointermove', (e) => {
      const r = canvas.getBoundingClientRect();
      cursor = { x: e.clientX - r.left, y: e.clientY - r.top };
      updateCursorReadout();
    });
    canvas.addEventListener('pointerleave', () => {
      cursor = null;
      el.cursorReadout.hidden = true;
    });

    document.addEventListener('keydown', (e) => {
      const tag = (e.target && e.target.tagName) || '';
      if (e.key === 'Escape' && el.helpDialog.open) { el.helpDialog.close(); return; }
      if (/^(INPUT|SELECT|TEXTAREA|BUTTON)$/.test(tag)) return;
      if (e.code === 'Space') {
        e.preventDefault();
        if (state.mode === 'real') toggleRealRun();
        else if (state.mode === 'proto') toggleProtoPlay();
        else toggleFreeze();
      } else if (e.key === '1') setMode('scope');
      else if (e.key === '2') setMode('real');
      else if (e.key === '3') setMode('spectrum');
      else if (e.key === '4') setMode('xy');
      else if (e.key === '5') setMode('out');
      else if (e.key === '6') setMode('proto');
    });

    window.addEventListener('beforeunload', () => {
      stopOutput(true);
      disconnectInput();
      stopMonitor();
      if (output.ctx) output.ctx.close();
      if (input.ctx) input.ctx.close();
    });
  }

  function updateCursorReadout() {
    if (!cursor) return;
    let text = '';
    if (state.mode === 'scope') {
      const { win, start } = view;
      const idx = start + clamp(cursor.x / W, 0, 1) * (win - 1);
      const t = ((idx - start) / state.sr) * 1000;
      const v = ((H / 2 - cursor.y) / (H / 8)) * state.volts;
      text = `t ${t.toFixed(3)} ms   V ${v.toFixed(3)} ${unit()}`;
    } else if (state.mode === 'spectrum') {
      const fMax = Math.min(20000, state.sr / 2);
      const t = clamp(cursor.x / W, 0, 1);
      const f = F_MIN * Math.pow(fMax / F_MIN, t);
      const db = (1 - clamp(cursor.y / H, 0, 1)) * 100 - 100;
      text = `${fmtFreq(f)}   ${db.toFixed(0)} dB`;
    } else if (state.mode === 'out') {
      const t = (cursor.x / W) * (view.win / state.sr) * 1000;
      const isLow = cursor.y < H / 2;
      const laneY = isLow ? H * 0.27 : H * 0.73;
      const v = (laneY - cursor.y) / (H * 0.175);
      text = `${isLow ? 'CH1' : 'CH2'}  t ${t.toFixed(2)} ms   ${v.toFixed(2)} FS`;
    } else if (state.mode === 'real') {
      const rv = real.view;
      if (!rv.arrL) return;
      const idx = clamp(Math.round(rv.start + (cursor.x / W) * (rv.span - 1)), 0, rv.arrL.length - 1);
      const ref = rv.trigX >= 0 ? rv.trigX : rv.start;
      const dt = (idx - ref) / rv.sr * 1000;
      const v1 = rv.arrL[idx] - rv.dcL;
      const v2 = rv.arrR[idx] - rv.dcR;
      text = `Δt ${dt >= 0 ? '+' : ''}${dt.toFixed(3)} ms   CH1 ${v1.toFixed(2)} V   CH2 ${v2.toFixed(2)} V`;
    } else if (state.mode === 'proto') {
      el.cursorReadout.hidden = true;
      return;
    } else {
      const radius = Math.min(W, H) * 0.47;
      const vx = (cursor.x - W / 2) / radius / (view.xyGain || 1);
      const vy = (H / 2 - cursor.y) / radius / (view.xyGain || 1);
      text = `X ${vx.toFixed(2)}   Y ${vy.toFixed(2)} ${unit()}`;
    }
    el.cursorReadout.textContent = text;
    el.cursorReadout.hidden = false;
  }

  /* ── boot ────────────────────────────────────────────── */
  function boot() {
    try { hintDismissed = localStorage.getItem(HINT_KEY) === '1'; } catch (e) {}
    if (hintDismissed) el.hintBar.hidden = true;
    resizeCanvas();
    bind();
    proto.byte = protoChar().code;
    syncUI();
    refreshDevices();
    refreshOutDevices();
    requestAnimationFrame(loop);
    if (navigator.mediaDevices?.addEventListener) {
      navigator.mediaDevices.addEventListener('devicechange', () => {
        refreshDevices();
        refreshOutDevices();
      });
    }
    prefill();
    updateMeasurements();
    updateReadouts();
  }

  boot();
})();
