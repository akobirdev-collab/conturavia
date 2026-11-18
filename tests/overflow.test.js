// Ishlatish: node tests/overflow.test.js http://127.0.0.1:8820/ index.html turlar/index.html ...
// Tez tekshiruv: har bir kenglikda gorizontal scroll bormi, JS xatolari bormi (scroll qilib chiqib)
const path = require('path'); const fsx = require('fs');
const OUT = process.env.TEST_OUT || path.join(__dirname, 'output'); fsx.mkdirSync(OUT, { recursive: true });
const { chromium } = require('playwright');
const base = process.argv[2]; const pages = process.argv.slice(3);
const widths = [320, 375, 390, 430, 768, 1024, 1440, 1920];
(async () => {
  const b = await chromium.launch(); let bad = 0;
  for (const w of widths) {
    const ctx = await b.newContext({ viewport: { width: w, height: 800 } });
    await ctx.route(/fonts\.|unsplash/, r => r.abort());
    for (const p of pages) {
      const page = await ctx.newPage(); const errs = [];
      page.on('pageerror', e => errs.push(e.message));
      await page.goto(base + p, { waitUntil: 'domcontentloaded' });
      let worst = 0;
      for (let y = 0; y < 30000; y += 900) {
        const r = await page.evaluate(v => { window.scrollTo(0, v); return [document.documentElement.scrollWidth, document.documentElement.clientWidth, document.documentElement.scrollHeight]; }, y);
        await page.waitForTimeout(40);
        worst = Math.max(worst, r[0] - r[1]);
        if (y > r[2]) break;
      }
      if (worst > 0 || errs.length) { bad++; console.log(`${w}px ${p || '/'}: overflow=${worst}px ${errs.join('|')}`); }
      await page.close();
    }
    await ctx.close();
  }
  console.log(bad ? `Muammo: ${bad}` : 'Hammasi joyida: gorizontal scroll va JS xatosi yoʻq');
  await b.close();
  process.exit(bad ? 1 : 0);
})();
