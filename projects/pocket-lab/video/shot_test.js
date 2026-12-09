const { chromium } = require('playwright');
(async () => {
  const browser = await chromium.launch({ headless: true, args: ['--force-color-profile=srgb'] });
  const ctx = await browser.newContext({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1, locale: 'zh-CN', colorScheme: 'dark' });
  const page = await ctx.newPage();
  const errs = [];
  page.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await page.goto('http://127.0.0.1:8765/', { waitUntil: 'networkidle' });
  await page.waitForTimeout(1500);
  await page.screenshot({ path: 'shot_1920.png' });
  console.log('title=', await page.title());
  console.log('canvas=', await page.evaluate(() => { const c = document.querySelector('#screen'); return [c.width, c.height, c.clientWidth, c.clientHeight]; }));
  console.log('errors=', errs);
  await browser.close();
})();
