/* ConTur — sayt skriptlari (kutubxonasiz). Manba: src/assets/js/ */
/* --- 01-core.js --- */
/* Umumiy: yordamchilar, konfiguratsiya, analitika, file:// havolalari */
var CT = (function () {
  'use strict';
  var doc = document.documentElement;
  doc.classList.remove('no-js');
  doc.classList.add('js');

  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  var mq = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };

  var cfg = {};
  try {
    var el = document.getElementById('contur-config');
    if (el) cfg = JSON.parse(el.textContent || '{}');
  } catch (e) { cfg = {}; }

  /* Faylni kompyuterda to'g'ridan-to'g'ri ochganda ("file://") papka havolalari ishlashi uchun */
  if (location.protocol === 'file:') {
    $$('a[href]').forEach(function (a) {
      var parts = a.getAttribute('href').split('#');
      var p = parts[0];
      if (p && !/^[a-z]+:/i.test(p) && /\/$/.test(p)) {
        parts[0] = p + 'index.html';
        a.setAttribute('href', parts.join('#'));
      } else if (p === './' || p === '') {
        if (p === './') { parts[0] = 'index.html'; a.setAttribute('href', parts.join('#')); }
      }
    });
  }

  /* Analitika (faqat site.json da ID kiritilgan bo'lsa yuklanadi) */
  function loadScript(src) {
    var s = document.createElement('script');
    s.async = true;
    s.src = src;
    document.head.appendChild(s);
  }
  if (cfg.ga) {
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag('js', new Date());
    window.gtag('config', cfg.ga);
    loadScript('https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(cfg.ga));
  }
  if (cfg.ym) {
    window.ym = window.ym || function () { (window.ym.a = window.ym.a || []).push(arguments); };
    window.ym.l = Date.now();
    loadScript('https://mc.yandex.ru/metrika/tag.js');
    window.ym(cfg.ym, 'init', { clickmap: true, trackLinks: true, accurateTrackBounce: true });
  }
  function track(name, params) {
    try {
      if (typeof window.gtag === 'function') window.gtag('event', name, params || {});
      if (typeof window.ym === 'function' && cfg.ym) window.ym(cfg.ym, 'reachGoal', name, params || {});
    } catch (e) { /* analitika xatosi saytni to'xtatmasin */ }
  }
  document.addEventListener('click', function (e) {
    var t = e.target.closest && e.target.closest('[data-track]');
    if (t) track('contact_click', { method: t.getAttribute('data-track'), place: t.getAttribute('data-place') || '' });
  });

  return {
    $: $,
    $$: $$,
    reduced: function () { return mq.matches; },
    track: track
  };
})();

/* --- 02-header.js --- */
/* Header: scroll holati, mobil menyu, suzuvchi tugma */
(function () {
  'use strict';
  var $ = CT.$, $$ = CT.$$;
  var header = $('[data-header]');
  var fab = $('.fab');
  var overlay = header && header.classList.contains('header--overlay');
  var ticking = false;

  function onScroll() {
    var y = window.scrollY || window.pageYOffset;
    if (header) {
      header.classList.toggle('is-scrolled', y > 8);
      if (overlay) header.classList.toggle('is-solid', y > 40);
    }
    if (fab) fab.classList.toggle('is-visible', y > 480);
    ticking = false;
  }
  window.addEventListener('scroll', function () {
    if (!ticking) { ticking = true; window.requestAnimationFrame(onScroll); }
  }, { passive: true });
  onScroll();

  /* Mobil menyu */
  var burger = $('.burger');
  var nav = $('#site-nav');
  if (!burger || !nav) return;
  var lastFocus = null;

  function focusables() {
    return [burger].concat($$('a[href], button:not([disabled])', nav)).filter(function (el) {
      return el.offsetParent !== null;
    });
  }
  function setMenu(open) {
    burger.setAttribute('aria-expanded', open ? 'true' : 'false');
    burger.setAttribute('aria-label', burger.getAttribute(open ? 'data-close' : 'data-open'));
    nav.classList.toggle('is-open', open);
    document.body.classList.toggle('menu-open', open);
    if (open) {
      lastFocus = document.activeElement;
      var first = $('a', nav);
      if (first) setTimeout(function () { first.focus(); }, 50);
    } else if (lastFocus && lastFocus !== document.body) {
      lastFocus = null;
    }
  }
  burger.addEventListener('click', function () {
    setMenu(burger.getAttribute('aria-expanded') !== 'true');
  });
  $$('a', nav).forEach(function (a) { a.addEventListener('click', function () { setMenu(false); }); });
  document.addEventListener('keydown', function (e) {
    if (burger.getAttribute('aria-expanded') !== 'true') return;
    if (e.key === 'Escape') { setMenu(false); burger.focus(); return; }
    if (e.key === 'Tab') {
      /* Fokus menyu ichida aylanadi */
      var f = focusables();
      if (!f.length) return;
      var first = f[0], last = f[f.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    }
  });
  var mql = window.matchMedia('(min-width: 1101px)');
  var onChange = function () { if (mql.matches) setMenu(false); };
  if (mql.addEventListener) mql.addEventListener('change', onChange); else if (mql.addListener) mql.addListener(onChange);
})();

/* --- 03-reveal.js --- */
/* Scroll reveal (IntersectionObserver) va xarita interaktivligi */
(function () {
  'use strict';
  var $$ = CT.$$;
  var items = $$('.reveal');
  if (CT.reduced() || !('IntersectionObserver' in window)) {
    items.forEach(function (el) { el.classList.add('is-visible'); });
  } else {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add('is-visible'); io.unobserve(en.target); }
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
    items.forEach(function (el) { io.observe(el); });
    /* Ekran tashqarisida qolib ketgan elementlar (masalan, chop etishda) ko'rinsin */
    window.addEventListener('beforeprint', function () { items.forEach(function (el) { el.classList.add('is-visible'); }); });
  }

  /* Xarita: pin ustiga kelganda shu yo'nalish chizig'i ajralib turadi */
  $$('.rmap__svg').forEach(function (svg) {
    var arcs = $$('.rmap__arc', svg);
    function set(slug) {
      svg.classList.toggle('has-hover', !!slug);
      arcs.forEach(function (a) { a.classList.toggle('is-active', a.getAttribute('data-slug') === slug); });
    }
    $$('.rmap__pin', svg).forEach(function (pin) {
      var slug = pin.getAttribute('data-slug');
      pin.addEventListener('mouseenter', function () { set(slug); });
      pin.addEventListener('mouseleave', function () { set(null); });
      pin.addEventListener('focus', function () { set(slug); });
      pin.addEventListener('blur', function () { set(null); });
    });
  });
})();

/* --- 04-filters.js --- */
/* Filtrlar: yo'nalishlar (dam olish turi), tur paketlari (davlat + saralash), galereya (turkum) */
(function () {
  'use strict';
  var $ = CT.$, $$ = CT.$$;

  function press(chips, active) {
    chips.forEach(function (c) { c.setAttribute('aria-pressed', c === active ? 'true' : 'false'); });
  }
  function enter(el) {
    el.classList.remove('is-entering');
    if (!CT.reduced()) { void el.offsetWidth; el.classList.add('is-entering'); }
  }

  /* ---------- Yo'nalishlar ---------- */
  var dwrap = $('[data-dest-filter]');
  if (dwrap) {
    var dchips = $$('.chip[data-filter]', dwrap);
    var ditems = $$('.dgrid > li', dwrap);
    var status = $('[data-filter-status]', dwrap);
    dchips.forEach(function (chip) {
      chip.addEventListener('click', function () {
        var f = chip.getAttribute('data-filter');
        press(dchips, chip);
        var n = 0;
        ditems.forEach(function (li) {
          var card = $('.dcard', li);
          var tags = ((card && card.getAttribute('data-tags')) || '').split(' ');
          var show = f === 'all' || tags.indexOf(f) !== -1;
          li.hidden = !show;
          if (show) { n++; enter(li); }
        });
        if (status) status.textContent = (status.getAttribute('data-tpl') || '{n}').replace('{n}', n);
      });
    });
  }

  /* ---------- Tur paketlari katalogi ---------- */
  var cat = $('[data-catalog]');
  if (cat) {
    var grid = $('.tgrid', cat);
    var cards = $$('.tcard', grid);
    var cchips = $$('.chip[data-country]', cat);
    var sortSel = $('[data-sort]', cat);
    var count = $('[data-count]', cat);
    var empty = $('[data-empty]', cat);
    var reset = $('[data-reset]', cat);
    var state = { country: 'all', sort: 'default' };

    /* URL dan boshlang'ich holat: ?country=turkiya&sort=price-asc */
    try {
      var qs = new URLSearchParams(location.search);
      if (qs.get('country') && cchips.some(function (c) { return c.getAttribute('data-country') === qs.get('country'); })) state.country = qs.get('country');
      if (qs.get('sort') && sortSel && $('option[value="' + qs.get('sort').replace(/[^a-z-]/g, '') + '"]', sortSel)) state.sort = qs.get('sort');
    } catch (e) { /* eski brauzer */ }

    var num = function (card, attr) {
      var v = parseFloat(card.getAttribute(attr));
      return isNaN(v) ? null : v;
    };
    var CUR = { USD: 0, EUR: 1, UZS: 2 };
    function compare(a, b) {
      var s = state.sort;
      if (s === 'price-asc' || s === 'price-desc') {
        var pa = num(a, 'data-price'), pb = num(b, 'data-price');
        if (pa === null && pb === null) return 0;
        if (pa === null) return 1;          /* narxi yo'q — oxirida */
        if (pb === null) return -1;
        var ca = CUR[a.getAttribute('data-currency')] || 9, cb = CUR[b.getAttribute('data-currency')] || 9;
        if (ca !== cb) return ca - cb;
        return s === 'price-asc' ? pa - pb : pb - pa;
      }
      if (s === 'nights-asc') return num(a, 'data-nights') - num(b, 'data-nights');
      if (s === 'nights-desc') return num(b, 'data-nights') - num(a, 'data-nights');
      return num(a, 'data-order') - num(b, 'data-order');
    }
    function apply(animate) {
      var sorted = cards.slice().sort(function (a, b) { return compare(a, b) || (num(a, 'data-order') - num(b, 'data-order')); });
      sorted.forEach(function (c) { grid.appendChild(c); });
      var n = 0;
      cards.forEach(function (c) {
        var show = state.country === 'all' || c.getAttribute('data-country') === state.country;
        c.hidden = !show;
        if (show) { n++; if (animate) enter(c); }
      });
      press(cchips, cchips.filter(function (c) { return c.getAttribute('data-country') === state.country; })[0]);
      if (sortSel) sortSel.value = state.sort;
      if (count) count.textContent = (count.getAttribute('data-tpl') || '{n}').replace('{n}', n);
      if (empty) empty.hidden = n > 0;
      try {
        var p = new URLSearchParams(location.search);
        if (state.country === 'all') p.delete('country'); else p.set('country', state.country);
        if (state.sort === 'default') p.delete('sort'); else p.set('sort', state.sort);
        var q = p.toString();
        history.replaceState(null, '', location.pathname + (q ? '?' + q : '') + location.hash);
      } catch (e) { /* file:// yoki eski brauzer */ }
    }
    cchips.forEach(function (chip) {
      chip.addEventListener('click', function () { state.country = chip.getAttribute('data-country'); apply(true); });
    });
    if (sortSel) sortSel.addEventListener('change', function () { state.sort = sortSel.value; apply(true); });
    if (reset) reset.addEventListener('click', function () { state.country = 'all'; apply(true); if (cchips[0]) cchips[0].focus(); });
    apply(false);
  }

  /* ---------- Galereya turkumlari ---------- */
  var gwrap = $('[data-gallery-filter]');
  if (gwrap) {
    var gchips = $$('.chip[data-cat]', gwrap);
    var gitems = $$('.gal__item', gwrap);
    gchips.forEach(function (chip) {
      chip.addEventListener('click', function () {
        var f = chip.getAttribute('data-cat');
        press(gchips, chip);
        gitems.forEach(function (li) {
          var show = f === 'all' || li.getAttribute('data-cat') === f;
          li.hidden = !show;
          if (show) enter(li);
        });
      });
    });
  }
})();

/* --- 05-lightbox.js --- */
/* Lightbox: rasmni katta ko'rish, oldingi/keyingi, klaviatura, swipe, fokus boshqaruvi */
(function () {
  'use strict';
  var $ = CT.$, $$ = CT.$$;
  var links = $$('a[data-lightbox]');
  if (!links.length) return;

  var ICON = {
    close: '<path d="M18 6 6 18M6 6l12 12"/>',
    prev: '<path d="m15 18-6-6 6-6"/>',
    next: '<path d="m9 18 6-6-6-6"/>'
  };
  function svg(p) {
    return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + p + '</svg>';
  }
  function txt(link, key, def) {
    var host = link.closest('[data-lb-' + key + ']');
    return (host && host.getAttribute('data-lb-' + key)) || def;
  }

  var box, img, cap, credit, count, btnPrev, btnNext, btnClose;
  var group = [], index = 0, opener = null;

  function build(link) {
    box = document.createElement('div');
    box.className = 'lb';
    box.setAttribute('role', 'dialog');
    box.setAttribute('aria-modal', 'true');
    box.setAttribute('aria-label', txt(link, 'label', 'Photo'));
    box.innerHTML =
      '<div class="lb__top"><span class="lb__count" aria-live="polite"></span>' +
      '<button type="button" class="lb__btn lb__close">' + svg(ICON.close) + '</button></div>' +
      '<div class="lb__stage"><img class="lb__img" alt="">' +
      '<button type="button" class="lb__btn lb__prev">' + svg(ICON.prev) + '</button>' +
      '<button type="button" class="lb__btn lb__next">' + svg(ICON.next) + '</button></div>' +
      '<p class="lb__cap"><span class="lb__text"></span><span class="lb__credit"></span></p>';
    img = $('.lb__img', box);
    cap = $('.lb__text', box);
    credit = $('.lb__credit', box);
    count = $('.lb__count', box);
    btnPrev = $('.lb__prev', box);
    btnNext = $('.lb__next', box);
    btnClose = $('.lb__close', box);
    btnClose.addEventListener('click', close);
    btnPrev.addEventListener('click', function () { go(-1); });
    btnNext.addEventListener('click', function () { go(1); });
    box.addEventListener('click', function (e) { if (e.target === box || e.target.classList.contains('lb__stage')) close(); });
    img.addEventListener('load', function () { img.classList.add('is-ready'); });

    /* Swipe (sensorli ekran) */
    var x0 = null, y0 = null;
    var stage = $('.lb__stage', box);
    stage.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; }, { passive: true });
    stage.addEventListener('touchend', function (e) {
      if (x0 === null) return;
      var dx = e.changedTouches[0].clientX - x0, dy = e.changedTouches[0].clientY - y0;
      if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy)) go(dx < 0 ? 1 : -1);
      x0 = y0 = null;
    }, { passive: true });
  }

  function labels(link) {
    btnClose.setAttribute('aria-label', txt(link, 'close', 'Close'));
    btnPrev.setAttribute('aria-label', txt(link, 'prev', 'Previous'));
    btnNext.setAttribute('aria-label', txt(link, 'next', 'Next'));
  }

  function show(i) {
    index = (i + group.length) % group.length;
    var link = group[index];
    img.classList.remove('is-ready');
    img.src = link.getAttribute('href');
    img.alt = link.getAttribute('data-caption') || '';
    if (img.complete && img.naturalWidth) img.classList.add('is-ready');
    cap.textContent = link.getAttribute('data-caption') || '';
    credit.textContent = link.getAttribute('data-credit') || '';
    count.textContent = group.length > 1 ? (index + 1) + ' / ' + group.length : '';
    btnPrev.hidden = btnNext.hidden = group.length < 2;
    /* Qo'shni rasmlarni oldindan yuklash */
    [index + 1, index - 1].forEach(function (j) {
      var l = group[(j + group.length) % group.length];
      if (l) { var p = new Image(); p.src = l.getAttribute('href'); }
    });
  }
  function go(step) { if (group.length > 1) show(index + step); }

  function open(link) {
    var name = link.getAttribute('data-lightbox');
    group = links.filter(function (l) {
      if (l.getAttribute('data-lightbox') !== name) return false;
      var li = l.closest('li');
      return !(li && li.hidden);   /* filtrlangan (yashirin) rasmlar o'tkazib yuboriladi */
    });
    if (!box) build(link);
    labels(link);
    opener = link;
    document.body.appendChild(box);
    document.body.classList.add('lb-open', 'menu-open');
    show(Math.max(0, group.indexOf(link)));
    document.addEventListener('keydown', onKey);
    /* rAF + zaxira taymer: fon oynasida rAF kechiksa ham lightbox albatta ochiladi */
    var shown = false;
    var reveal = function () { if (shown) return; shown = true; box.classList.add('is-open'); btnClose.focus(); };
    requestAnimationFrame(reveal);
    setTimeout(reveal, 80);
  }
  function close() {
    if (!box || !box.parentNode) return;
    box.classList.remove('is-open');
    document.removeEventListener('keydown', onKey);
    document.body.classList.remove('lb-open', 'menu-open');
    var b = box;
    setTimeout(function () { if (b.parentNode) b.parentNode.removeChild(b); }, CT.reduced() ? 0 : 220);
    if (opener) opener.focus();
  }
  function onKey(e) {
    if (e.key === 'Escape') { e.preventDefault(); close(); }
    else if (e.key === 'ArrowRight') { e.preventDefault(); go(1); }
    else if (e.key === 'ArrowLeft') { e.preventDefault(); go(-1); }
    else if (e.key === 'Tab') {
      var f = [btnClose, btnPrev, btnNext].filter(function (b) { return !b.hidden; });
      var i = f.indexOf(document.activeElement);
      e.preventDefault();
      f[(i + (e.shiftKey ? -1 : 1) + f.length) % f.length].focus();
    }
  }

  document.addEventListener('click', function (e) {
    var link = e.target.closest && e.target.closest('a[data-lightbox]');
    if (!link || e.ctrlKey || e.metaKey || e.shiftKey || e.button > 0) return;
    e.preventDefault();
    open(link);
  });
})();

/* --- 06-form.js --- */
/* Ariza formasi (faqat site.json da lead_form.enabled = true bo'lsa sahifada bo'ladi) */
(function () {
  'use strict';
  var $ = CT.$;
  var form = $('#lead-form');
  if (!form) return;
  var status = $('.form__status', form);
  var btn = $('button[type="submit"]', form);
  var tsField = $('input[name="ts"]', form);
  if (tsField) tsField.value = String(Date.now());
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var name = form.elements.name.value.trim();
    var phone = form.elements.phone.value.replace(/[^\d+]/g, '');
    status.className = 'form__status';
    if (name.length < 2 || phone.replace(/\D/g, '').length < 9) {
      status.textContent = form.getAttribute('data-invalid');
      status.classList.add('is-err');
      return;
    }
    var label = btn.textContent;
    btn.disabled = true;
    btn.textContent = form.getAttribute('data-sending');
    fetch(form.action, { method: 'POST', body: new FormData(form), headers: { 'Accept': 'application/json' } })
      .then(function (r) { return r.json().catch(function () { return { ok: false }; }); })
      .then(function (res) {
        if (!res || !res.ok) throw new Error('fail');
        status.textContent = form.getAttribute('data-ok');
        status.classList.add('is-ok');
        form.reset();
        if (tsField) tsField.value = String(Date.now());
        CT.track('lead_submit', { form: 'contacts' });
      })
      .catch(function () {
        status.textContent = form.getAttribute('data-err');
        status.classList.add('is-err');
      })
      .then(function () { btn.disabled = false; btn.textContent = label; });
  });
})();

/* --- 07-motion.js --- */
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

  $$('[data-pointer]').forEach(function (el) {
    var raf = 0, mx = 0, my = 0;
    el.addEventListener('pointermove', function (e) {
      var r = el.getBoundingClientRect();
      mx = ((e.clientX - r.left) / r.width) * 2 - 1;
      my = ((e.clientY - r.top) / r.height) * 2 - 1;
      if (!raf) raf = window.requestAnimationFrame(function () {
        raf = 0;
        el.style.setProperty('--mx', mx.toFixed(3));
        el.style.setProperty('--my', my.toFixed(3));
      });
    });
    el.addEventListener('pointerleave', function () {
      el.style.setProperty('--mx', '0');
      el.style.setProperty('--my', '0');
    });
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
