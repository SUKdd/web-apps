const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch({ headless: true });
  const p = await (await b.newContext({ viewport: { width: 1920, height: 1080 } })).newPage();
  await p.goto('http://127.0.0.1:8765/', { waitUntil: 'networkidle' });
  await p.waitForTimeout(800);
  await p.click('[data-mode="real"]');
  await p.selectOption('#realTime', '0.02');
  await p.waitForTimeout(1200);
  console.log('before stop', await p.evaluate(() => ({f: document.querySelector('#ro1v').textContent, t: document.querySelector('#realTrigLed').textContent, s: document.querySelector('#realState').textContent})));
  await p.click('#realRun');
  await p.waitForTimeout(500);
  for (const tb of ['0.0005','0.001','0.002','0.005']) {
    await p.selectOption('#realTime', tb);
    await p.waitForTimeout(900);
    console.log(tb, await p.evaluate(() => ({f: document.querySelector('#ro1v').textContent, t: document.querySelector('#ro2v').textContent, led: document.querySelector('#realTrigLed').textContent, state: document.querySelector('#realState').textContent, note: document.querySelector('#screenNote').textContent})));
  }
  await p.screenshot({ path: 'probe_real.png' });
  await b.close();
})();
