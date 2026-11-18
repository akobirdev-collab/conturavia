// Yangi funksiyalar testi: kirish oynasi, fon slayderi, narxlar yashirilgani, til menyusi, reduced motion
const path = require('path'); const fsx = require('fs');
const OUT = process.env.TEST_OUT || path.join(__dirname, 'output'); fsx.mkdirSync(OUT, { recursive: true });
const { chromium, devices } = require('playwright');
const S = OUT;
const ART = process.env.ONLINE_URL || 'http://127.0.0.1:8820/';      // onlayn (artifact) versiya — faqat mahalliy rasmlar
const PRE = process.env.PRES_URL || 'http://127.0.0.1:8830/';      // taqdimot versiyasi (Unsplash bloklangan — rasm xatolari sinovi)
let pass = 0, fail = 0; const ok = (c, m) => { c ? pass++ : fail++; console.log((c ? '  ✓ ' : '  ✗ ') + m); };
function watch(p, errs) {
  p.on('pageerror', e => errs.push('pageerror: ' + e.message));
  p.on('console', m => { if (m.type() === 'error' && !/fonts\.|ERR_FAILED|ERR_BLOCKED|unsplash|Failed to load resource/.test(m.text())) errs.push(m.text()); });
}
(async () => {
  const b = await chromium.launch();

  // ---------- 1. Desktop: popup + slayder (onlayn versiya)
  console.log('Desktop 1440 (onlayn):');
  let ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
  await ctx.route(/fonts\.(googleapis|gstatic)/, r => r.abort());
  let p = await ctx.newPage(); let errs = []; watch(p, errs);
  await p.goto(ART);
  ok(!(await p.evaluate(() => document.querySelector('.wpop').open)), 'oyna darhol ochilmaydi (kechikish bor)');
  await p.waitForSelector('.wpop[open]', { timeout: 6000 }).catch(() => {});
  ok(await p.evaluate(() => document.querySelector('.wpop').open), 'kirish oynasi ochildi');
  ok(await p.evaluate(() => document.documentElement.classList.contains('wpop-open')), 'sahifa scrolli qulflandi');
  ok(await p.evaluate(() => document.querySelector('[data-slides]').classList.contains('is-paused')), 'oyna ochiq paytda slayder toʻxtadi');
  await p.waitForTimeout(900);
  await p.screenshot({ path: S + '/nf-popup-1440.png' });
  // yoʻnalishlar har 2 soniyada almashadi
  const idx = () => p.evaluate(() => [...document.querySelectorAll('.wslide')].findIndex(s => s.classList.contains('is-on')));
  const nSlides = await p.locator('.wslide').count();
  ok(nSlides === 6 && await p.locator('.wseg').count() === 6, 'oynada 6 ta yoʻnalish va 6 ta vaqt chizigʻi');
  const seq = [await idx()]; const hrefs = [await p.getAttribute('[data-go-link]', 'href')];
  const t0 = Date.now();
  for (let k = 0; k < 3; k++) { await p.waitForFunction(i => [...document.querySelectorAll('.wslide')].findIndex(s => s.classList.contains('is-on')) !== i, seq[seq.length - 1], { timeout: 4000 }).catch(() => {}); seq.push(await idx()); hrefs.push(await p.getAttribute('[data-go-link]', 'href')); }
  const per = (Date.now() - t0) / 3;
  ok(new Set(seq).size === 4, 'yoʻnalishlar almashdi: ' + seq.join(' → '));
  ok(per > 1500 && per < 2900, 'har biri ~2 soniya (' + Math.round(per) + ' ms)');
  ok(new Set(hrefs).size === 4, '"Batafsil" havolasi ham almashadi: ' + hrefs.join(', '));
  ok(await p.evaluate(() => { const on = document.querySelector('.wto.is-on'); return on && document.querySelectorAll('.wto.is-on').length === 1 && document.querySelectorAll('.wtx.is-on').length === 1; }), 'chiptada bitta yoʻnalish koʻrinadi');
  // sichqoncha "Batafsil" ustida — toʻxtaydi
  await p.hover('[data-go-link]'); const h0 = await idx(); await p.waitForTimeout(2600);
  ok(h0 === await idx(), 'sichqoncha tugma ustida — almashmaydi');
  await p.mouse.move(5, 5); await p.waitForTimeout(2600);
  ok(h0 !== await idx(), 'sichqoncha ketgach — davom etadi');
  // vaqt chizigʻini bosib yoʻnalish tanlash
  await p.click('.wseg >> nth=4'); await p.waitForTimeout(150);
  ok(await idx() === 4 && /tailand/.test(await p.getAttribute('[data-go-link]', 'href')), 'chiziq bosilganda Tailand ochildi');
  await p.mouse.move(5, 5); await p.waitForTimeout(2700);
  ok(await idx() === 5, 'bosilgandan keyin almashinuv davom etadi');
  await p.click('.wpop__pause'); const pz = await idx(); await p.waitForTimeout(2600);
  ok(pz === await idx(), 'pauza tugmasi ishlaydi');
  await p.click('.wpop__pause');
  const inside = await p.evaluate(() => document.activeElement && !!document.activeElement.closest('.wpop'));
  ok(inside, 'fokus oyna ichida');
  await p.keyboard.press('Escape'); await p.waitForTimeout(450);
  ok(!(await p.evaluate(() => document.querySelector('.wpop').open)), 'Esc bilan yopildi');
  ok(!(await p.evaluate(() => document.documentElement.classList.contains('wpop-open'))), 'scroll qulfi olindi');
  ok(!(await p.evaluate(() => document.querySelector('[data-slides]').classList.contains('is-paused'))), 'slayder davom etdi');
  // slayder
  const nSl = await p.locator('.hslide').count(), nDots = await p.locator('.hdots__dot').count();
  ok(nSl >= 2 && nSl === nDots, `slaydlar: ${nSl}, nuqtalar: ${nDots}`);
  const a0 = await p.evaluate(() => [...document.querySelectorAll('.hslide')].findIndex(s => s.classList.contains('is-active')));
  await p.waitForFunction(i => [...document.querySelectorAll('.hslide')].findIndex(s => s.classList.contains('is-active')) !== i, a0, { timeout: 9000 }).catch(() => {});
  const a1 = await p.evaluate(() => [...document.querySelectorAll('.hslide')].findIndex(s => s.classList.contains('is-active')));
  ok(a1 !== a0, `fon rasmi oʻzi almashdi (${a0} → ${a1})`);
  ok(await p.evaluate(() => { const i = document.querySelector('.hslide.is-active img'); return i && i.naturalWidth > 0; }), 'yangi rasm toʻliq yuklangan');
  ok(await p.evaluate(() => document.querySelector('.hdots__cap span').textContent.trim().length > 0), 'joy nomi yangilandi: ' + await p.evaluate(() => document.querySelector('.hdots__cap span').textContent));
  await p.waitForTimeout(700); await p.screenshot({ path: S + '/nf-hero-1440.png' });
  // nuqta bilan
  await p.click('.hdots__dot >> nth=0'); await p.waitForTimeout(300);
  ok(await p.evaluate(() => document.querySelectorAll('.hslide')[0].classList.contains('is-active')), 'nuqta bosilganda 1-rasmga qaytdi');
  // pauza
  await p.click('.hdots__pause');
  const before = await p.evaluate(() => [...document.querySelectorAll('.hslide')].findIndex(s => s.classList.contains('is-active')));
  await p.waitForTimeout(7500);
  const after = await p.evaluate(() => [...document.querySelectorAll('.hslide')].findIndex(s => s.classList.contains('is-active')));
  ok(before === after, 'pauza tugmasi almashinuvni toʻxtatdi');
  ok(await p.getAttribute('.hdots__pause', 'aria-pressed') === 'true', 'pauza tugmasi holati (aria-pressed)');
  await p.click('.hdots__pause');
  // qayta yuklanganda oyna chiqmaydi
  await p.reload(); await p.waitForTimeout(3500);
  ok(!(await p.evaluate(() => document.querySelector('.wpop').open)), 'qayta yuklanganda oyna yana chiqmaydi (seans davomida bir marta)');
  // til menyusi
  await p.click('.langdd__btn'); await p.waitForTimeout(250);
  ok(await p.evaluate(() => document.querySelector('.langdd').open), 'til menyusi ochildi');
  await p.screenshot({ path: S + '/nf-lang-1440.png', clip: { x: 900, y: 0, width: 540, height: 300 } });
  await Promise.all([p.waitForURL(/\/en\//), p.click('.langdd__list a[hreflang="en"]')]);
  ok(await p.evaluate(() => document.documentElement.lang) === 'en', 'EN versiyaga oʻtildi');
  ok(!(await p.evaluate(() => document.querySelector('.wpop') && document.querySelector('.wpop').open)), 'ichki oʻtishda oyna chiqmaydi');
  ok(await p.locator('.header__actions .hsocial__btn').count() >= 2, 'header: Instagram va Telegram belgilari');
  // narxlar
  await Promise.all([p.waitForURL(/tours|turlar/), p.click('.nav__link >> nth=1')]);
  const html = await p.content();
  ok(!/data-price=/.test(html), 'tur kartalarida narx maʼlumoti yoʻq');
  ok(!/\$\s?\d|\d\s?(USD|soʻm|сум)/.test(await p.evaluate(() => document.querySelector('main').innerText)), 'sahifada narx raqamlari yoʻq');
  ok(!(await p.evaluate(() => [...document.querySelectorAll('select option')].some(o => /price/.test(o.value)))), 'narx boʻyicha saralash yoʻq');
  ok(await p.locator('.tprice--request').count() === await p.locator('.tcard').count(), 'har bir kartada "Price on request"');
  await p.click('.tcard .tcard__link >> nth=0'); await p.waitForTimeout(500);
  ok(await p.locator('.bprice--request').count() === 1, 'tur sahifasida ham narx yoʻq ("soʻrov boʻyicha")');
  ok(!/"Offer"/.test(await p.content()), 'schema.org Offer (narx) yoʻq');
  ok(errs.length === 0, 'JS xatolari yoʻq' + (errs.length ? ': ' + errs.join(' | ') : ''));
  await ctx.close();

  // ---------- 2. Telefon: popup koʻrinishi, overflow, X tugmasi
  for (const dev of ['iPhone 12', 'Galaxy S9+']) {
    console.log(dev + ':');
    ctx = await b.newContext({ ...devices[dev] });
    await ctx.route(/fonts\.(googleapis|gstatic)/, r => r.abort());
    p = await ctx.newPage(); errs = []; watch(p, errs);
    await p.goto(ART);
    await p.waitForSelector('.wpop[open]', { timeout: 6000 }).catch(() => {});
    await p.waitForTimeout(900);
    ok(await p.evaluate(() => document.querySelector('.wpop').open), 'oyna ochildi');
    const box = await p.evaluate(() => { const r = document.querySelector('.wpop__card').getBoundingClientRect(); return { l: r.left, r: r.right, t: r.top, b: r.bottom, w: innerWidth, h: innerHeight }; });
    ok(box.l >= 0 && box.r <= box.w && box.t >= 0, `karta ekranga sigʻadi (${Math.round(box.r - box.l)}×${Math.round(box.b - box.t)} / ${box.w}×${box.h})`);
    await p.screenshot({ path: S + `/nf-popup-${dev.replace(/\W/g, '')}.png` });
    await p.tap('.wpop__x'); await p.waitForTimeout(450);
    ok(!(await p.evaluate(() => document.querySelector('.wpop').open)), 'X bilan yopildi');
    const ov = await p.evaluate(() => document.documentElement.scrollWidth - innerWidth);
    ok(ov <= 0, 'gorizontal toshish yoʻq (' + ov + 'px)');
    await p.waitForTimeout(600); await p.screenshot({ path: S + `/nf-hero-${dev.replace(/\W/g, '')}.png` });
    ok(await p.evaluate(() => getComputedStyle(document.querySelector('.board')).backdropFilter) === 'none', 'telefonda tablo blur oʻchirilgan (tezlik uchun)');
    ok(errs.length === 0, 'JS xatolari yoʻq' + (errs.length ? ': ' + errs.join(' | ') : ''));
    await ctx.close();
  }

  // ---------- 3. Kamroq harakat (reduced motion)
  console.log('Reduced motion:');
  ctx = await b.newContext({ viewport: { width: 1280, height: 800 }, reducedMotion: 'reduce' });
  await ctx.route(/fonts\.(googleapis|gstatic)/, r => r.abort());
  p = await ctx.newPage(); errs = []; watch(p, errs);
  await p.goto(ART);
  await p.waitForSelector('.wpop[open]', { timeout: 6000 }).catch(() => {});
  ok(await p.evaluate(() => document.querySelector('.wpop').open), 'oyna ochildi (animatsiyasiz)');
  await p.click('.wpop__later'); await p.waitForTimeout(100);
  ok(!(await p.evaluate(() => document.querySelector('.wpop').open)), '"Keyinroq" bilan darhol yopildi');
  const r0 = await p.evaluate(() => [...document.querySelectorAll('.hslide')].findIndex(s => s.classList.contains('is-active')));
  await p.waitForTimeout(7500);
  const r1 = await p.evaluate(() => [...document.querySelectorAll('.hslide')].findIndex(s => s.classList.contains('is-active')));
  ok(r0 === r1, 'avtomatik almashinuv yoʻq');
  ok(await p.locator('.hdots__pause').isHidden(), 'pauza tugmasi kerak emas — yashirin');
  await p.click('.hdots__dot >> nth=1'); await p.waitForTimeout(300);
  ok(await p.evaluate(() => document.querySelectorAll('.hslide')[1].classList.contains('is-active')), 'nuqtalar bilan qoʻlda almashtirish ishlaydi');
  ok(errs.length === 0, 'JS xatolari yoʻq' + (errs.length ? ': ' + errs.join(' | ') : ''));
  await ctx.close();

  // ---------- 4. Taqdimot versiyasi: tashqi rasmlar ochilmasa ham slayder buzilmaydi
  console.log('Rasm yuklanmasa (Unsplash bloklangan):');
  ctx = await b.newContext({ viewport: { width: 1366, height: 860 } });
  await ctx.route(/fonts\.(googleapis|gstatic)|unsplash/, r => r.abort());
  p = await ctx.newPage(); errs = []; watch(p, errs);
  await p.goto(PRE);
  await p.waitForSelector('.wpop[open]', { timeout: 9000 }).catch(() => {});
  ok(await p.evaluate(() => document.querySelector('.wpop').open), 'kirish oynasi internetsiz ham ochildi');
  await p.waitForTimeout(2600);
  const wst = await p.evaluate(() => { const on = document.querySelector('.wslide.is-on'); return { i: [...document.querySelectorAll('.wslide')].indexOf(on), img: !!on.querySelector('img'), map: !!(on.querySelector('.wslide__under') || on.querySelector('.wroute')), segs: document.querySelectorAll('.wseg:not([hidden])').length }; });
  ok(wst.i > 0 && (wst.map || wst.img) && wst.segs === 6, 'internet boʻlmasa ham oyna almashadi (surat yoki illyustratsiya bilan)');
  await p.screenshot({ path: S + '/nf-popup-offline.png' });
  await p.keyboard.press('Escape'); await p.waitForTimeout(400);
  await p.waitForTimeout(8000);
  const st = await p.evaluate(() => { const s = [...document.querySelectorAll('.hslide')]; const a = s.find(x => x.classList.contains('is-active')); const im = a && a.querySelector('img'); return { n: s.length, broken: s.filter(x => x.hasAttribute('data-broken')).length, ok: !!(im && im.naturalWidth > 0), cap: document.querySelector('.hdots__cap span').textContent }; });
  const ext = await p.evaluate(() => [...document.querySelectorAll('.hslide img')].filter(i => /unsplash/.test(i.getAttribute('src') || i.getAttribute('data-src') || '')).length);
  ok(st.ok && st.broken === ext, `tashqi rasm ochilmasa tashlab ketiladi (${st.broken}/${ext} tashqi, jami ${st.n}), koʻrinayotgani: ${st.cap || '—'}`);
  ok(errs.length === 0, 'JS xatolari yoʻq' + (errs.length ? ': ' + errs.join(' | ') : ''));
  await ctx.close();

  await b.close();
  console.log(`\n${pass} ta oʻtdi, ${fail} ta xato`);
  process.exit(fail ? 1 : 0);
})();
