const { chromium } = require('playwright');
const path = require('path');

const ROOT = __dirname;
const PROFILE = path.join(ROOT, 'bili_profile');
const STATE = path.join(ROOT, 'bili_state.json');

(async () => {
  const ctx = await chromium.launchPersistentContext(PROFILE, {
    channel: 'msedge',
    headless: false,
    viewport: null,
    args: ['--start-maximized'],
  });
  const page = ctx.pages()[0] || await ctx.newPage();
  await page.goto('https://member.bilibili.com/platform/upload/video/frame', { waitUntil: 'domcontentloaded' });
  await page.bringToFront();
  await page.waitForTimeout(4000);
  console.log('URL', page.url());
  await page.screenshot({ path: path.join(ROOT, 'bili_login2.png') });

  let lastReload = Date.now();
  for (let i = 0; i < 720; i++) {
    await page.waitForTimeout(5000);
    const u = page.url();
    if (!u.includes('passport.bilibili.com')) {
      await page.waitForTimeout(3000);
      await page.screenshot({ path: path.join(ROOT, 'bili_logged.png') });
      await ctx.storageState({ path: STATE });
      console.log('LOGGED_IN', u);
      console.log('STATE_SAVED');
      await ctx.close();
      return;
    }
    if (Date.now() - lastReload > 115000) {
      console.log('REFRESH_QR');
      await page.reload({ waitUntil: 'domcontentloaded' });
      lastReload = Date.now();
    }
    if (i % 12 === 0) console.log('WAITING', i * 5, 's');
  }
  console.log('LOGIN_TIMEOUT');
  await ctx.close();
  process.exit(2);
})();
