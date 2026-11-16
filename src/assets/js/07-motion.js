/* 3D va scroll animatsiyalari (kutubxonasiz).
   [data-scroll]  — element uchun scroll jarayoni --p (0..1) CSS oʻzgaruvchisiga yoziladi:
       exit    : element ekranning tepasidan chiqib ketishi (hero)
       enter   : element pastdan kirib kelishi (xarita egilishi)
       through : pastdan kirib, tepadan chiqib ketguncha (marquee)
       pin     : "yopishqoq" boʻlim ichidagi jarayon (3D hikoya)
   [data-pointer] — sichqoncha holati --mx/--my (-1..1)
   [data-tilt]    — karta sichqonchaga qarab 3D egiladi (--rx/--ry, yaltirash --gx/--gy)
   CSS faqat transform va opacity ishlatadi. "Kamroq harakat" sozlamasida hammasi oʻchadi. */
(function () {
  'use strict';
  var $$ = CT.$$;
  var root = document.documentElement;
  if (CT.reduced()) { root.classList.add('motion-off'); return; }
  root.classList.add('motion-on');

  /* ---------- scroll jarayoni ---------- */
  var vh = window.innerHeight;
  var items = $$('[data-scroll]').map(function (el) {
    return { el: el, mode: el.getAttribute('data-scroll'), on: false, last: -1, pinned: false };
  });
  function clamp(v) { return v < 0 ? 0 : (v > 1 ? 1 : v); }
  function measure() {
    vh = window.innerHeight;
    items.forEach(function (it) {
      if (it.mode === 'pin') {
        var c = it.el.firstElementChild;
        it.pinned = !!c && getComputedStyle(c).position === 'sticky';
      }
    });
  }
  function progress(it) {
    var r = it.el.getBoundingClientRect();
    if (it.mode === 'exit') return clamp(-r.top / (r.height || 1));
    if (it.mode === 'enter') return clamp((vh - r.top) / (vh * 0.8));
    if (it.mode === 'pin' && it.pinned) return clamp(-r.top / Math.max(1, r.height - vh));
    return clamp((vh - r.top) / (vh + r.height));
  }
  var queued = false;
  function update() {
    queued = false;
    for (var i = 0; i < items.length; i++) {
      var it = items[i];
      if (!it.on && it.last !== -1) continue;
      var p = progress(it);
      if (Math.abs(p - it.last) > 0.0004) {
        it.el.style.setProperty('--p', p.toFixed(4));
        it.last = p;
      }
    }
  }
  function schedule() {
    if (!queued) { queued = true; window.requestAnimationFrame(update); }
  }
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        for (var i = 0; i < items.length; i++) if (items[i].el === en.target) items[i].on = en.isIntersecting;
      });
      schedule();
    }, { rootMargin: '30% 0px 30% 0px' });
    items.forEach(function (it) { io.observe(it.el); });
  } else {
    items.forEach(function (it) { it.on = true; });
  }
  measure();
  update();
  window.addEventListener('scroll', schedule, { passive: true });
  window.addEventListener('resize', function () { measure(); schedule(); });

  /* ---------- sichqoncha (faqat sichqonchali qurilmalarda) ---------- */
  var fine = window.matchMedia && window.matchMedia('(hover: hover) and (pointer: fine)').matches;
  if (!fine) return;

  /* Sichqoncha parallaksi: qiymat har kadrda maqsadga yumshoq yaqinlashadi (CSS transition ishlatilmaydi —
     u scroll bilan bogʻliq harakatni ham kechiktirib, "sudralish" hissini beradi). */
  $$('[data-pointer]').forEach(function (el) {
    var raf = 0, tx = 0, ty = 0, cx = 0, cy = 0;
    function step() {
      cx += (tx - cx) * 0.14;
      cy += (ty - cy) * 0.14;
      if (Math.abs(tx - cx) < 0.002 && Math.abs(ty - cy) < 0.002) { cx = tx; cy = ty; raf = 0; }
      else raf = window.requestAnimationFrame(step);
      el.style.setProperty('--mx', cx.toFixed(3));
      el.style.setProperty('--my', cy.toFixed(3));
    }
    function kick() { if (!raf) raf = window.requestAnimationFrame(step); }
    el.addEventListener('pointermove', function (e) {
      if (e.pointerType && e.pointerType !== 'mouse') return;
      var r = el.getBoundingClientRect();
      tx = ((e.clientX - r.left) / r.width) * 2 - 1;
      ty = ((e.clientY - r.top) / r.height) * 2 - 1;
      kick();
    });
    el.addEventListener('pointerleave', function () { tx = 0; ty = 0; kick(); });
  });

  $$('[data-tilt]').forEach(function (el) {
    var raf = 0, rx = 0, ry = 0, gx = 50, gy = 50;
    var max = parseFloat(el.getAttribute('data-tilt')) || 9;
    el.addEventListener('pointerenter', function () { el.classList.add('is-tilting'); });
    el.addEventListener('pointermove', function (e) {
      var r = el.getBoundingClientRect();
      var x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
      ry = (x - 0.5) * max * 1.2;
      rx = (0.5 - y) * max;
      gx = x * 100;
      gy = y * 100;
      if (!raf) raf = window.requestAnimationFrame(function () {
        raf = 0;
        el.style.setProperty('--rx', rx.toFixed(2) + 'deg');
        el.style.setProperty('--ry', ry.toFixed(2) + 'deg');
        el.style.setProperty('--gx', gx.toFixed(1) + '%');
        el.style.setProperty('--gy', gy.toFixed(1) + '%');
      });
    });
    el.addEventListener('pointerleave', function () {
      el.classList.remove('is-tilting');
      el.style.setProperty('--rx', '0deg');
      el.style.setProperty('--ry', '0deg');
    });
  });
})();
