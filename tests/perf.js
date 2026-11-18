// Unumdorlik: kadrlar orasidagi vaqt (rAF) va uzoq vazifalar (long tasks) — telefon (CPU 4x sekin) va noutbuk
const path = require('path'); const fsx = require('fs');
const OUT = process.env.TEST_OUT || path.join(__dirname, 'output'); fsx.mkdirSync(OUT, { recursive: true });
const { chromium, devices } = require('playwright');
const ART = process.env.ONLINE_URL || 'http://127.0.0.1:8820/';
(async () => {
  const b = await chromium.launch({ args: ['--enable-gpu-rasterization', '--ignore-gpu-blocklist'] });
  const configs = [
    { name: 'Noutbuk 1440 (CPU 1x)', opts: { viewport: { width: 1440, height: 900 } }, cpu: 1 },
    { name: 'Noutbuk 1366 (CPU 2x sekin)', opts: { viewport: { width: 1366, height: 768 } }, cpu: 2 },
    { name: 'Telefon Pixel 5 (CPU 4x sekin)', opts: { ...devices['Pixel 5'] }, cpu: 4 },
  ];
  for (const c of configs) {
    const ctx = await b.newContext({ ...c.opts, reducedMotion: 'no-preference' });
    await ctx.route(/fonts\.(googleapis|gstatic)/, r => r.abort());
    const p = await ctx.newPage();
    const errs = []; p.on('pageerror', e => errs.push(e.message));
    const cdp = await ctx.newCDPSession(p);
    await cdp.send('Emulation.setCPUThrottlingRate', { rate: c.cpu });
    await p.addInitScript(() => {
      window.__lt = [];
      try { new PerformanceObserver(l => l.getEntries().forEach(e => window.__lt.push(e.duration))).observe({ type: 'longtask', buffered: true }); } catch (e) {}
      window.__frames = function (ms) {
        return new Promise(res => {
          const d = []; let last = performance.now(); const end = last + ms;
          (function f(t) { d.push(t - last); last = t; if (t < end) requestAnimationFrame(f); else res(d); })(last);
        });
      };
      window.__scroll = function (ms) {
        return new Promise(res => {
          const d = []; const H = document.documentElement.scrollHeight - innerHeight; const t0 = performance.now(); let last = t0;
          (function f(t) { d.push(t - last); last = t; const k = Math.min(1, (t - t0) / ms); window.scrollTo(0, H * k); if (k < 1) requestAnimationFrame(f); else res(d); })(t0);
        });
      };
    });
    const t0 = Date.now();
    await p.goto(ART, { waitUntil: 'load' });
    const loadMs = Date.now() - t0;
    const stat = d => {
      d = d.slice(1); const s = [...d].sort((a, b) => a - b);
      const avg = d.reduce((a, b) => a + b, 0) / d.length;
      return `${Math.round(1000 / avg)} fps, p95 ${s[Math.floor(s.length * .95)].toFixed(0)}ms, >50ms: ${d.filter(x => x > 50).length}/${d.length}`;
    };
    const intro = await p.evaluate(() => window.__frames(3500));     // harflar animatsiyasi + kirish oynasi ochilishi
    const opened = await p.evaluate(() => document.querySelector('.wpop').open);
    await p.keyboard.press('Escape'); await p.waitForTimeout(500);
    const slide = await p.evaluate(() => window.__frames(7000));     // Ken Burns + rasm almashinuvi
    const scroll = await p.evaluate(() => window.__scroll(9000));    // butun sahifa boʻylab scroll
    const lt = await p.evaluate(() => window.__lt);
    console.log(`\n${c.name}  (yuklanish ${loadMs}ms, popup: ${opened ? 'ochildi' : 'YOʻQ'})`);
    console.log('  kirish animatsiyasi + popup:', stat(intro));
    console.log('  fon slayderi (7s)          :', stat(slide));
    console.log('  sahifa scroll (9s)         :', stat(scroll));
    console.log('  uzoq vazifalar (>50ms)     :', lt.length ? lt.map(x => Math.round(x)).join(', ') + 'ms' : 'yoʻq');
    if (errs.length) console.log('  XATOLAR:', errs);
    await ctx.close();
  }
  await b.close();
})();
