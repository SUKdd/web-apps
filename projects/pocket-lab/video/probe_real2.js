const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch({ headless: true });
  const p = await (await b.newContext({ viewport: { width: 1920, height: 1080 } })).newPage();
  p.on('console', m => { if (m.text().startsWith('EFDBG')) console.log(m.text()); });
  await p.goto('http://127.0.0.1:8765/', { waitUntil: 'networkidle' });
  await p.waitForTimeout(800);
  await p.click('[data-mode="real"]');
  await p.selectOption('#realTime', '0.02');
  await p.waitForTimeout(1000);
  await p.click('#realRun');
  await p.waitForTimeout(400);
  await p.selectOption('#realTime', '0.0005');
  await p.waitForTimeout(1500);
  console.log('readout', await p.evaluate(() => document.querySelector('#ro1v').textContent));
  await b.close();
})();
