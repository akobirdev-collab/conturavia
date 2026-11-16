// Brauzer testlari (Playwright). Ishlatish:
//   python3 src/build.py --demo && (cd preview && python3 -m http.server 8811 &)
//   node tests/browser.test.js http://localhost:8811/ "$(pwd)/preview"
const { chromium } = require('playwright');
const fs = require('fs');
const base = process.argv[2] || 'http://localhost:8811/';
let pass = 0, fail = 0;
function ok(cond, msg) { if (cond) { pass++; console.log('  ✓ ' + msg); } else { fail++; console.log('  ✗ ' + msg); } }
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 1280, height: 900 } });
  await ctx.route(/fonts\./, r => r.abort());
  await ctx.route(/images\.unsplash\.com/, r => r.fulfill({ status: 200, contentType: 'image/gif', body: Buffer.from('R0lGODlhAQABAAAAACw=', 'base64') }));
  const errors = [];
  const page = await ctx.newPage();
  page.on('pageerror', e => errors.push(e.message));
  page.on('console', m => { if (m.type() === 'error' && !/ERR_FAILED/.test(m.text())) errors.push(m.text()); });

  console.log('Katalog filtri va saralash');
  await page.goto(base + 'turlar/');
  ok(await page.locator('[data-count]').innerText() === 'Topildi: 4 ta paket', 'boshlang‘ich son 4');
  await page.click('.chip[data-country="turkiya"]');
  ok((await page.locator('.tcard:visible').count()) === 1, 'Turkiya filtri: 1 ta karta');
  ok(page.url().includes('country=turkiya'), 'URL ga country qo‘shildi');
  await page.click('.chip[data-country="all"]');
  await page.selectOption('[data-sort]', 'price-asc');
  const prices = await page.$$eval('.tcard', els => els.map(e => +e.dataset.price));
  ok(JSON.stringify(prices) === JSON.stringify([...prices].sort((a, c) => a - c)), 'narx o‘sish tartibida: ' + prices.join(','));
  await page.selectOption('[data-sort]', 'nights-desc');
  const nights = await page.$$eval('.tcard', els => els.map(e => +e.dataset.nights));
  ok(nights[0] === 10, 'davomiylik kamayish tartibida: ' + nights.join(','));
  await page.goto(base + 'turlar/?country=baa&sort=price-desc');
  ok((await page.locator('.tcard:visible').count()) === 1 && (await page.locator('.chip[data-country="baa"]').getAttribute('aria-pressed')) === 'true', 'URL parametrlaridan holat tiklanadi');
  await Promise.all([page.waitForURL(/dubay-5-kecha-namuna/), page.click('.tcard:visible .tcard__link')]);
  await page.waitForLoadState('load');
  ok(page.url().includes('turlar/dubay-5-kecha-namuna/'), 'karta bosilganda tur sahifasi ochiladi');

  console.log('Tur sahifasi: til almashtirish va lightbox');
  const ruHref = await page.getAttribute('.header__actions .lang__item[hreflang="ru"]', 'href');
  ok(ruHref === '../../ru/turlar/dubay-5-kecha-namuna/', 'RU havola tur sahifasining RU versiyasiga: ' + ruHref);
  await page.click('.mosaic__tile--main');
  const lbOpen = await page.waitForSelector('.lb.is-open', { timeout: 3000 }).then(() => true, () => false);
  ok(lbOpen, 'lightbox ochildi');
  await page.keyboard.press('Escape');
  await page.waitForTimeout(300);
  ok(await page.locator('.lb').count() === 0, 'Escape bilan yopildi');

  console.log('Galereya');
  await page.goto(base + 'galereya/');
  await page.click('.gal__item:nth-child(1) .gal__link');
  await page.waitForTimeout(300);
  ok((await page.locator('.lb__count').innerText()) === '1 / 14', 'hisoblagich 1 / 14');
  await page.keyboard.press('ArrowRight');
  ok((await page.locator('.lb__count').innerText()) === '2 / 14', 'ArrowRight → 2 / 14');
  await page.keyboard.press('ArrowLeft'); await page.keyboard.press('ArrowLeft');
  ok((await page.locator('.lb__count').innerText()) === '14 / 14', 'ArrowLeft aylanadi → 14 / 14');
  ok((await page.locator('.lb__credit').innerText()).includes('Unsplash'), 'foto muallifi ko‘rsatiladi');
  await page.keyboard.press('Tab'); await page.keyboard.press('Tab'); await page.keyboard.press('Tab'); await page.keyboard.press('Tab');
  ok(await page.evaluate(() => !!document.activeElement.closest('.lb')), 'Tab fokus lightbox ichida qoladi');
  await page.click('.lb__close');
  await page.waitForTimeout(300);
  ok(await page.evaluate(() => document.activeElement.classList.contains('gal__link')), 'yopilgach fokus rasmga qaytadi');
  await page.click('.chip[data-cat="beaches"]');
  ok((await page.locator('.gal__item:visible').count()) === 2, 'Plyajlar turkumi: 2 ta rasm');
  await page.click('.gal__item:visible >> nth=0');
  await page.waitForTimeout(200);
  ok((await page.locator('.lb__count').innerText()) === '1 / 2', 'lightbox faqat ko‘rinadigan rasmlarni aylantiradi');
  await page.keyboard.press('Escape');

  console.log('Yo‘nalishlar filtri va xarita');
  await page.goto(base + 'yonalishlar/');
  await page.click('.chip[data-filter="city"]');
  const vis = await page.locator('.dgrid > li:visible').count();
  ok(vis === 6, 'Shaharlar filtri (6 ta): ' + vis + ' ta');
  ok((await page.locator('.rmap__pin').count()) === 10, 'xaritada 10 ta pin');
  const pinHref = await page.getAttribute('.rmap__pin[data-slug="misr"]', 'href');
  ok(pinHref === '../misr/', 'pin yo‘nalish sahifasiga olib boradi: ' + pinHref);

  console.log('Mobil menyu (375px)');
  await page.setViewportSize({ width: 375, height: 800 });
  await page.goto(base);
  await page.click('.burger');
  ok((await page.getAttribute('.burger', 'aria-expanded')) === 'true', 'burger aria-expanded=true');
  await page.waitForTimeout(400);
  ok(await page.locator('#site-nav.is-open').isVisible(), 'menyu ochildi');
  ok(await page.locator('.qbar').evaluate(el => getComputedStyle(el).display) === 'grid', 'pastki aloqa paneli ko‘rinadi');
  await page.keyboard.press('Escape');
  ok((await page.getAttribute('.burger', 'aria-expanded')) === 'false', 'Escape menyuni yopadi');
  const bodyPad = await page.evaluate(() => parseFloat(getComputedStyle(document.body).paddingBottom));
  ok(bodyPad >= 60, 'body pastida panel uchun joy: ' + bodyPad + 'px');

  console.log('Header scroll holati (bosh sahifa)');
  await page.setViewportSize({ width: 1280, height: 900 });
  await page.goto(base);
  ok(!(await page.locator('.header.is-solid').count()), 'tepada header shaffof');
  await page.mouse.wheel(0, 600); await page.waitForTimeout(300);
  ok(await page.locator('.header.is-solid').count() === 1, 'scroll qilganda header oq');
  ok(await page.locator('.nav__link[aria-current="page"]').innerText() === 'Bosh sahifa', 'aktiv sahifa belgilangan');

  console.log('Kamroq harakat (prefers-reduced-motion)');
  const rm = await b.newContext({ reducedMotion: 'reduce' });
  const p2 = await rm.newPage();
  await p2.goto(base + 'xizmatlar/');
  const op = await p2.evaluate(() => getComputedStyle(document.querySelector('.reveal')).opacity);
  ok(op === '1', 'reveal elementlari darhol ko‘rinadi');
  await rm.close();

  console.log('file:// orqali ochish');
  const p3 = await ctx.newPage();
  await p3.goto('file://' + process.argv[3] + '/index.html');
  const fh = await p3.getAttribute('.nav__link >> nth=1', 'href');
  ok(fh.endsWith('turlar/index.html'), 'file:// da havola index.html ga: ' + fh);

  ok(errors.length === 0, 'JS xatolari yo‘q' + (errors.length ? ': ' + errors.join(' | ') : ''));
  console.log(`\nNatija: ${pass} ta o‘tdi, ${fail} ta xato`);
  await b.close();
  process.exit(fail ? 1 : 0);
})();
