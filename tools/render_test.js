const { chromium } = require(process.env.PLAYWRIGHT_CORE || 'playwright-core');
(async () => {
  const b = await chromium.launch({ executablePath: process.env.CHROME_PATH });
  const errs = [];
  const p = await b.newPage({ viewport: { width: 1200, height: 1600 } }); p.on('pageerror', e => errs.push(e.message));
  await p.goto('http://localhost:8765/preview.html'); await p.waitForTimeout(4500);
  await p.mouse.move(100, 800); for (let i = 0; i < 40; i++) { await p.mouse.move(100 + 1000 * i / 40, 900 + 150 * Math.sin(i / 5)); await p.waitForTimeout(16); }
  await p.waitForTimeout(120); await p.screenshot({ path: process.argv[2] + '/r_pc.png' });
  const q = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true }); q.on('pageerror', e => errs.push(e.message));
  await q.goto('http://localhost:8765/preview.html'); await q.waitForTimeout(4500);
  await q.screenshot({ path: process.argv[2] + '/r_m1.png' });
  await q.evaluate(() => window.scrollTo(0, 99999)); await q.waitForTimeout(800);
  await q.screenshot({ path: process.argv[2] + '/r_m2.png' });
  console.log('errors', JSON.stringify(errs)); await b.close();
})();
