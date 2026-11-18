// Taqdimot: index.html ni ikki marta bosib ochish (file://) ssenariysi
const path = require('path'); const fsx = require('fs');
const OUT = process.env.TEST_OUT || path.join(__dirname, 'output'); fsx.mkdirSync(OUT, { recursive: true });
const { chromium } = require('playwright'); const fs = require('fs');
const root = 'file://' + path.resolve(process.argv[2] || 'taqdimot');
// Unsplash soʻrovlari test paytida loyihadagi mahalliy suratlar bilan almashtiriladi (internet shart emas)
const OWN = path.join(__dirname, '..', 'src', 'assets', 'img', 'own');
const PHOTOS = fs.readdirSync(OWN).filter(f => f.endsWith('.jpg')).map(f => fs.readFileSync(path.join(OWN, f)));
let pass = 0, fail = 0; const ok = (c, m) => { c ? pass++ : fail++; console.log((c ? '  ✓ ' : '  ✗ ') + m); };
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 1366, height: 860 } });
  await ctx.route(/fonts\./, r => r.abort());
  await ctx.route(/images\.unsplash\.com/, r => { const n = (parseInt((r.request().url().match(/photo-(\d+)/) || [0, '0'])[1].slice(-3)) % 5); r.fulfill({ status: 200, contentType: 'image/jpeg', body: PHOTOS[n % PHOTOS.length] }); });
  const errs = []; await ctx.addInitScript(() => { try { sessionStorage.setItem('contur-welcome-seen', '1'); } catch (e) {} });
  const p = await ctx.newPage();
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/ERR_FAILED/.test(m.text())) errs.push(m.text()); });
  await p.goto(root + '/index.html');
  ok(await p.evaluate(() => getComputedStyle(document.querySelector('.footer')).backgroundColor) === 'rgb(0, 27, 61)', 'CSS yuklandi');
  ok(await p.locator('html.js').count() === 1, 'JS ishladi');
  await p.click('.nav__link >> text=Tur paketlari'); await p.waitForLoadState();
  ok(p.url().endsWith('/turlar/index.html'), 'menyu → Tur paketlari: ' + p.url().split('/taqdimot/')[1]);
  ok(await p.locator('.tcard').count() === 4, '4 ta namunaviy tur');
  await p.click('.chip[data-country="tailand"]');
  ok(await p.locator('.tcard:visible').count() === 1, 'filtr file:// da ishlaydi');
  await p.click('.tcard:visible .tcard__link'); await p.waitForLoadState();
  ok(p.url().endsWith('pxuket-10-kecha-namuna/index.html'), 'tur sahifasi ochildi');
  await p.click('.mosaic__tile--main'); await p.waitForTimeout(300);
  ok(await p.locator('.lb.is-open').count() === 1, 'lightbox ochildi'); await p.keyboard.press('Escape');
  await p.click('.langdd__btn').then(() => p.click('.langdd__list a[hreflang="ru"]')); await p.waitForLoadState();
  ok(p.url().endsWith('/ru/turlar/pxuket-10-kecha-namuna/index.html'), 'RU ga oʻtish');
  await p.click('.header__logo'); await p.waitForLoadState();
  ok(p.url().endsWith('/ru/index.html'), 'logo → RU bosh sahifa');
  await p.evaluate(() => document.querySelector('.rmap__pin[data-slug="misr"]').scrollIntoView({ block: 'center' })); await p.waitForTimeout(300); await p.click('.rmap__pin[data-slug="misr"]', { force: true }); await p.waitForLoadState();
  ok(p.url().endsWith('/ru/misr/index.html'), 'xarita pini → Misr');
  for (const pg of ['xizmatlar', 'biz-haqimizda', 'galereya', 'aloqa', 'yonalishlar']) {
    await p.goto(root + '/' + pg + '/index.html');
    ok(await p.locator('h1').count() === 1 && await p.locator('.missing').count() === 0, pg + ': ochiladi, ichki belgilar yoʻq');
  }
  ok(!errs.length, 'JS xatolari yoʻq' + (errs.length ? ': ' + errs.join(' | ') : ''));
  await p.goto(root + '/index.html'); await p.waitForTimeout(1800);
  await p.screenshot({ path: OUT + '/t-home.png' });
  await p.goto(root + '/turlar/index.html'); await p.waitForTimeout(800);
  await p.screenshot({ path: OUT + '/t-tours.png' });
  console.log(`Natija: ${pass} ✓, ${fail} ✗`); await b.close();
  process.exit(fail ? 1 : 0);
})();
