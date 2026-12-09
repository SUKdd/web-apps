const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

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
  await page.waitForTimeout(5000);
  console.log('URL', page.url());
  console.log('TITLE', await page.title());
  await page.screenshot({ path: path.join(ROOT, 'bili_login.png') });

  let ok = false;
  for (let i = 0; i < 120; i++) {
    await page.waitForTimeout(5000);
    const u = page.url();
    if (!u.includes('passport.bilibili.com')) {
      ok = true;
      console.log('LOGGED_IN', u);
      break;
    }
    if (i % 6 === 0) console.log('WAITING', i * 5, 's');
  }
  if (!ok) {
    console.log('LOGIN_TIMEOUT');
    await ctx.close();
    process.exit(2);
  }
  await page.waitForTimeout(3000);
  await page.screenshot({ path: path.join(ROOT, 'bili_logged.png'), fullPage: false });
  await ctx.storageState({ path: STATE });
  console.log('STATE_SAVED', STATE);
  await ctx.close();
})();
