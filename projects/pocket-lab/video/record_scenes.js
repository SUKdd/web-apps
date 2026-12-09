const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const { css, overlayHTML } = require('./overlay');

const ROOT = __dirname;
const SCHED = JSON.parse(fs.readFileSync(path.join(ROOT, 'timings.json'), 'utf8'));
const scenes = Object.fromEntries(SCHED.scenes.map(s => [s.id, s]));
const QR = SCHED.qr_b64;
const OUT = path.join(ROOT, 'scenes');
const RAW = path.join(OUT, 'raw');
fs.mkdirSync(RAW, { recursive: true });

const ORDER = ['intro', 'scope', 'real', 'spec', 'out', 'proto', 'export', 'outro'];
const MIN = { intro: 13.0, scope: 19.0, real: 22.0, spec: 16.0, out: 16.0, proto: 24.5, export: 10.5, outro: 7.5 };
const ONLY = process.env.ONLY ? process.env.ONLY.split(',').map(s => s.trim()).filter(Boolean) : ORDER;
const META = path.join(OUT, 'scenes_meta.json');
const prevMeta = fs.existsSync(META) ? JSON.parse(fs.readFileSync(META, 'utf8')) : [];

function makeHelpers(page, id) {
  const scene = scenes[id];
  let t0 = 0;
  const mark = tag => { if (!process.env.TRACE) return; console.log(`    [${((Date.now() - t0) / 1000).toFixed(1)}s] ${tag}`); };
  const setT0 = t => { t0 = t; };
  const sleep = async ms => { await page.waitForTimeout(Math.max(0, ms)); mark(`sleep ${ms}`); };
  const showCursor = on => page.evaluate(v => {
    const c = document.getElementById('pl-cursor');
    if (c) c.style.opacity = v ? '1' : '0';
  }, on);
  const hud = async (on = true) => page.evaluate(([tag, cap, on]) => {
    const h = document.getElementById('pl-hud'); if (!h) return;
    h.classList.toggle('on', on);
    if (tag) document.getElementById('pl-tag').textContent = tag;
    if (cap) document.getElementById('pl-cap').textContent = cap;
  }, [scene.chapter, scene.caption, on]);
  const hot = sel => page.evaluate(sel => {
    const el = document.querySelector(sel); if (!el) return;
    el.classList.add('pl-hot'); setTimeout(() => el.classList.remove('pl-hot'), 850);
  }, sel);
  const box = async sel => {
    const b = await page.locator(sel).first().boundingBox();
    if (!b) throw new Error('no box ' + sel);
    return b;
  };
  const move = async (sel, dx = 0, dy = 0, steps = 12, settle = 120) => {
    const b = await box(sel);
    await page.mouse.move(b.x + b.width / 2 + dx, b.y + b.height / 2 + dy, { steps });
    await sleep(settle);
    mark(`move ${sel}`);
  };
  const click = async (sel, after = 450, dx = 0, dy = 0) => {
    await move(sel, dx, dy);
    await page.mouse.down(); await sleep(90); await page.mouse.up();
    await hot(sel); mark(`click ${sel}`); await sleep(after);
  };
  const choose = async (sel, value, after = 700) => {
    await move(sel);
    await page.mouse.down(); await sleep(70); await page.mouse.up();
    await page.selectOption(sel, String(value));
    await hot(sel); mark(`choose ${sel}=${value}`); await sleep(after);
  };
  const range = async (sel, target, after = 700) => {
    const b = await box(sel);
    const info = await page.evaluate(sel => {
      const e = document.querySelector(sel);
      return { min: +e.min, max: +e.max, value: +e.value };
    }, sel);
    const y = b.y + b.height / 2;
    const px = v => b.x + 10 + ((v - info.min) / (info.max - info.min)) * (b.width - 20);
    await page.mouse.move(px(info.value), y, { steps: 8 });
    await page.mouse.down();
    await page.mouse.move(px(target), y, { steps: 16 }); await sleep(80);
    await page.mouse.up(); mark(`range ${sel}=${target}`); await sleep(after);
  };
  const steps = n => page.evaluate(n => {
    const s = document.getElementById('pl-steps'); if (!s) return;
    s.classList.toggle('on', n > 0);
    s.querySelectorAll('.step').forEach(el => el.classList.toggle('on', +el.dataset.s === n));
  }, n);
  const hideCursor = () => showCursor(false);
  return { page, sleep, showCursor, hideCursor, hud, hot, box, move, click, choose, range, steps, setT0 };
}

const SETUP = {
  intro: async h => {},
  scope: async h => {
    await h.page.evaluate(() => document.getElementById('hintClose')?.click());
  },
  real: async h => {
    await h.page.evaluate(() => document.getElementById('hintClose')?.click());
    await h.page.evaluate(() => document.querySelector('[data-mode="real"]')?.click());
    await h.sleep(700);
  },
  spec: async h => {
    await h.page.evaluate(() => document.getElementById('hintClose')?.click());
  },
  out: async h => {
    await h.page.evaluate(() => document.getElementById('hintClose')?.click());
  },
  proto: async h => {
    await h.page.evaluate(() => document.getElementById('hintClose')?.click());
  },
  export: async h => {
    await h.page.evaluate(() => document.getElementById('hintClose')?.click());
  },
  outro: async h => {
    await h.page.evaluate(() => document.getElementById('hintClose')?.click());
  },
};

const ACT = {
  intro: async h => {
    await h.page.evaluate(() => {
      const el = document.getElementById('pl-intro');
      el.style.display = 'flex';
    });
    await h.sleep(11800);
    await h.page.evaluate(() => {
      const fade = el => { el.style.transition = 'opacity .75s ease'; el.style.opacity = '0'; };
      document.querySelectorAll('#pl-intro .pl-wrap, #pl-intro .pl-wave, #pl-intro .pl-grid, #pl-intro .pl-glow').forEach(fade);
    });
    await h.sleep(900);
  },

  scope: async h => {
    await h.hud(true);
    await h.sleep(500);
    await h.move('#ro1v', 0, 0, 12, 300);
    await h.sleep(300);
    await h.move('#ro3v', 0, 0, 12, 300);
    await h.sleep(600);
    await h.move('#ro4v', 0, 0, 12, 300);
    await h.sleep(600);
    await h.move('#ro2v', 0, 0, 12, 300);
    await h.sleep(900);
    await h.move('#screenBox', -260, -40, 24, 800);
    await h.sleep(300);
    await h.move('#screenBox', 220, 60, 28, 1200);
    await h.sleep(900);
    await h.choose('#timebase', '0.0005', 600);
    await h.sleep(600);
    await h.choose('#volts', '0.2', 600);
    await h.sleep(600);
    await h.range('#trigLevel', 0.25, 800);
    await h.sleep(600);
    await h.move('#ro1v', 0, 0, 12, 300);
  },

  real: async h => {
    await h.hud(true);
    await h.steps(1);
    await h.sleep(500);
    await h.choose('#realTime', '0.02', 800);
    await h.sleep(6400);
    await h.click('#realRun', 600);
    await h.steps(2);
    await h.sleep(1600);
    await h.choose('#realTime', '0.0005', 900);
    await h.steps(3);
    await h.sleep(3000);
    await h.move('#realTrigLed', 0, 0, 12, 500);
    await h.sleep(2000);
  },

  spec: async h => {
    await h.hud(true);
    await h.sleep(500);
    await h.click('[data-mode="spectrum"]', 1000);
    await h.sleep(500);
    await h.click('button[data-wave="square"]', 900);
    await h.sleep(400);
    await h.click('button[data-wave="sine"]', 600);
    await h.sleep(400);
    await h.click('[data-mode="xy"]', 900);
    await h.sleep(300);
    await h.range('#phase', 90, 800);
    await h.sleep(1100);
    await h.range('#detune', 0.2, 900);
  },

  out: async h => {
    await h.hud(true);
    await h.sleep(500);
    await h.click('[data-mode="out"]', 1000);
    await h.sleep(500);
    await h.move('.out-wire', 0, 0, 20, 1000);
    await h.sleep(400);
    await h.click('#outStart', 800);
    await h.sleep(500);
    await h.range('#outLevel', -24, 800);
    await h.sleep(400);
    await h.move('.out-box .micro', 0, 0, 12, 500);
    await h.sleep(400);
    await h.move('.out-wire', 0, 0, 20, 600);
  },

  proto: async h => {
    await h.hud(true);
    await h.sleep(500);
    await h.click('[data-mode="proto"]', 1000);
    await h.sleep(500);
    await h.click('#protoPlay', 600);
    await h.sleep(300);
    await h.click('#protoNext', 400);
    await h.click('#protoNext', 400);
    await h.sleep(400);
    await h.click('#protoPlay', 600);
    await h.sleep(400);
    await h.click('[data-proto="eth"]', 900);
    await h.sleep(500);
    await h.choose('#ethSpeed', '1000', 800);
    await h.sleep(1800);
    await h.click('[data-proto="hdmi"]', 900);
    await h.sleep(400);
    await h.click('[data-proto="vga"]', 800);
    await h.sleep(400);
    await h.click('[data-proto="dp"]', 900);
    await h.sleep(1200);
    await h.click('#protoPlay', 600);
    await h.sleep(300);
    await h.click('#protoNext', 400);
    await h.click('#protoNext', 400);
  },

  export: async h => {
    await h.hud(true);
    await h.sleep(800);
    await h.move('#exportBtn', 0, 0, 12, 400);
    const [download] = await Promise.all([
      h.page.waitForEvent('download', { timeout: 15000 }),
      (async () => {
        await h.page.mouse.down(); await h.sleep(90); await h.page.mouse.up();
      })(),
    ]);
    await h.hot('#exportBtn');
    const expPath = path.join(ROOT, 'export', 'pocket-lab-record.png');
    fs.mkdirSync(path.dirname(expPath), { recursive: true });
    await download.saveAs(expPath);
    await h.sleep(600);
    const b64 = fs.readFileSync(expPath).toString('base64');
    await h.page.evaluate(b64 => {
      const s = document.getElementById('pl-shot');
      s.style.display = 'flex';
      document.getElementById('pl-shot-img').src = 'data:image/png;base64,' + b64;
      document.getElementById('pl-hud').classList.remove('on');
    }, b64);
    await h.hideCursor();
    await h.sleep(900);
  },

  outro: async h => {
    await h.page.evaluate(() => {
      const el = document.getElementById('pl-outro');
      el.style.display = 'flex';
    });
    await h.sleep(1200);
  },
};

async function recordScene(browser, id) {
  const scene = scenes[id];
  const context = await browser.newContext({
    viewport: { width: 1920, height: 1080 },
    deviceScaleFactor: 1,
    locale: 'zh-CN',
    colorScheme: 'dark',
    acceptDownloads: true,
    recordVideo: process.env.NOVIDEO ? undefined : { dir: RAW, size: { width: 1920, height: 1080 } },
  });
  const recordStart = Date.now();
  const page = await context.newPage();
  const errors = [];
  page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('pageerror', e => errors.push(String(e)));

  await page.goto('http://127.0.0.1:8765/', { waitUntil: 'networkidle' });
  await page.waitForTimeout(1100);
  await page.addStyleTag({ content: css });
  await page.evaluate(html => { document.body.insertAdjacentHTML('beforeend', html); }, overlayHTML(QR));
  await page.evaluate(() => {
    const c = document.getElementById('pl-cursor');
    document.addEventListener('mousemove', e => { c.style.left = e.clientX + 'px'; c.style.top = e.clientY + 'px'; }, true);
    document.addEventListener('mousedown', e => {
      c.classList.add('down');
      const r = document.createElement('span'); r.className = 'pl-ripple';
      r.style.left = e.clientX + 'px'; r.style.top = e.clientY + 'px';
      document.body.appendChild(r); setTimeout(() => r.remove(), 700);
    }, true);
    document.addEventListener('mouseup', () => c.classList.remove('down'), true);
    c.style.opacity = '0';
  });

  const h = makeHelpers(page, id);
  await SETUP[id](h);
  await page.mouse.move(960, 600);
  await page.waitForTimeout(250);

  const t0 = Date.now();
  const offset = (t0 - recordStart) / 1000;
  const cursorOn = id !== 'intro' && id !== 'outro';
  h.setT0(t0);
  await h.showCursor(cursorOn);
  console.log(`[${id}] t0 offset=${offset.toFixed(2)}s`);
  await ACT[id](h);
  await h.showCursor(false);

  const minDur = MIN[id] || scene.dur;
  let elapsed = (Date.now() - t0) / 1000;
  const target = Math.max(minDur, elapsed + 0.55);
  if (target > elapsed) await page.waitForTimeout((target - elapsed) * 1000);
  const dur = (Date.now() - t0) / 1000;

  const video = page.video();
  await page.close();
  await context.close();
  let webm = null;
  if (video) {
    const src = await video.path();
    webm = path.join(OUT, `${id}.webm`);
    fs.copyFileSync(src, webm);
  }

  const entry = {
    id, chapter: scene.chapter, caption: scene.caption,
    lead: scene.lead, audio_dur: scene.audio_dur,
    offset: +offset.toFixed(3), dur: +dur.toFixed(3),
    webm, errors: errors.slice(0, 5),
  };
  console.log(`[${id}] dur=${dur.toFixed(2)}s errors=${errors.length}`, errors.slice(0, 2));
  if (process.env.NOVIDEO) return entry;

  const base = fs.existsSync(META) ? JSON.parse(fs.readFileSync(META, 'utf8')) : [];
  const all = base.filter(x => x.id !== id).concat(entry)
    .sort((a, b) => ORDER.indexOf(a.id) - ORDER.indexOf(b.id));
  fs.writeFileSync(META, JSON.stringify(all, null, 2));
  return entry;
}

(async () => {
  const browser = await chromium.launch({
    headless: true,
    args: ['--force-color-profile=srgb', '--autoplay-policy=no-user-gesture-required', '--mute-audio'],
  });
  try {
    for (const id of ONLY) {
      await recordScene(browser, id);
    }
  } finally {
    await browser.close();
  }
  console.log('done', ONLY.join(','));
})().catch(e => { console.error(e); process.exit(1); });
