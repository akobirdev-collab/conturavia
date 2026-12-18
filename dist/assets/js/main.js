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
    if (t) { track('contact_click', { method: t.getAttribute('data-track'), place: t.getAttribute('data-place') || '' }); return; }
    // Til tanlash (header/menyudagi UZ / EN / RU havolalari)
    var l = e.target.closest && e.target.closest('a[hreflang]');
    if (l) track('language_select', { language: l.getAttribute('hreflang'), from: document.documentElement.lang });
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
  /* Taqdimot rejimida header banner ostida turadi — banner scroll boʻlib ketgach, tepaga qotadi */
  var pinAt = 0;
  function measure() {
    if (!header || !overlay || !header.closest('.is-demo')) return;
    var was = header.classList.contains('is-pinned');
    header.classList.remove('is-pinned');
    pinAt = header.getBoundingClientRect().top + (window.scrollY || window.pageYOffset);
    if (was) header.classList.add('is-pinned');
  }
  measure();
  window.addEventListener('resize', function () { measure(); onScroll(); });

  function onScroll() {
    var y = window.scrollY || window.pageYOffset;
    if (header) {
      header.classList.toggle('is-scrolled', y > 8);
      if (overlay) header.classList.toggle('is-solid', y > Math.max(40, pinAt));
      if (pinAt) header.classList.toggle('is-pinned', y >= pinAt);
    }
    if (fab) fab.classList.toggle('is-visible', y > 480);
    ticking = false;
  }
  window.addEventListener('scroll', function () {
    if (!ticking) { ticking = true; window.requestAnimationFrame(onScroll); }
  }, { passive: true });
  onScroll();

  /* Til tanlash menyusi: tashqariga bosilganda yoki Esc bosilganda yopiladi */
  $$('[data-langdd]').forEach(function (dd) {
    var sum = dd.querySelector('summary');
    document.addEventListener('click', function (e) { if (dd.open && !dd.contains(e.target)) dd.open = false; });
    dd.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && dd.open) { dd.open = false; if (sum) sum.focus(); }
    });
    dd.addEventListener('toggle', function () { if (sum) sum.setAttribute('aria-expanded', dd.open ? 'true' : 'false'); });
    if (sum) sum.setAttribute('aria-expanded', 'false');
  });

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

/* --- 08-slides.js --- */
/* Hero fon rasmlari almashinuvi (slayder).
   - Birinchi rasm HTML da darhol yuklanadi, qolganlari navbati yaqinlashganda (data-src → src).
   - Rasm toʻliq yuklanib, dekod qilingandan keyingina koʻrsatiladi — almashishda "qotish" boʻlmaydi.
   - Toʻxtaydi: foydalanuvchi pauza bossa, sahifa yashirilsa, hero ekrandan chiqsa, oyna (popup) ochiq boʻlsa.
   - "Kamroq harakat" sozlamasida avtomatik almashmaydi (nuqtalar bilan qoʻlda almashtirish mumkin). */
(function () {
  'use strict';
  var $ = CT.$, $$ = CT.$$;
  var box = $('[data-slides]');
  if (!box) return;
  var slides = $$('.hslide', box);
  var ui = $('[data-slides-ui]');
  if (slides.length < 2 || !ui) return;

  var dots = $$('.hdots__dot', ui);
  var cap = $('.hdots__cap', ui);
  var capText = cap ? $('span', cap) : null;
  var pauseBtn = $('[data-pause]', ui);
  var interval = parseInt(box.getAttribute('data-interval'), 10) || 6000;
  var FADE = 1300;
  var auto = !CT.reduced();
  var cur = 0, timer = 0, started = 0, remaining = interval, prevTimer = 0, busy = false;
  var reasons = {};

  function imgOf(i) { return slides[i] && $('img', slides[i]); }
  /* Rasmni yuklash; tayyor boʻlganda cb(true), xato boʻlsa cb(false) */
  function load(i, cb) {
    var im = imgOf(i);
    if (!im) { if (cb) cb(false); return; }
    var ds = im.getAttribute('data-src');
    if (ds) {
      var ss = im.getAttribute('data-srcset');
      if (ss) im.setAttribute('srcset', ss);
      im.setAttribute('src', ds);
      im.removeAttribute('data-src');
      im.removeAttribute('data-srcset');
    }
    if (!cb) return;
    var done = false;
    function finish(ok) {
      if (done) return;
      done = true;
      im.removeEventListener('load', onLoad);
      im.removeEventListener('error', onErr);
      if (ok && im.decode) {
        im.decode().then(function () { cb(true); }, function () { cb(true); });
      } else cb(ok);
    }
    function onLoad() { finish(true); }
    function onErr() { finish(false); }
    if (im.complete) { finish(im.naturalWidth > 0); return; }
    im.addEventListener('load', onLoad);
    im.addEventListener('error', onErr);
  }

  function playing() {
    if (!auto) return false;
    for (var k in reasons) if (reasons[k]) return false;
    return true;
  }
  function stopTimer() {
    if (timer) {
      clearTimeout(timer);
      timer = 0;
      remaining = Math.max(400, remaining - (Date.now() - started));
    }
  }
  function startTimer() {
    if (timer || !playing()) return;
    started = Date.now();
    timer = setTimeout(function () { timer = 0; remaining = interval; next(); }, remaining);
  }
  function sync() {
    var on = playing();
    ui.classList.toggle('is-playing', auto);
    ui.classList.toggle('is-paused', !on);
    box.classList.toggle('is-paused', !on);
    if (on) startTimer(); else stopTimer();
  }

  function show(i) {
    if (i === cur || busy) return;
    busy = true;
    load(i, function (ok) {
      busy = false;
      if (!ok) {   /* rasm ochilmasa — uni tashlab, keyingisiga oʻtamiz */
        slides[i].setAttribute('data-broken', '');
        if (dots[i]) dots[i].hidden = true;
        var j = after(i);
        if (j !== cur) show(j); else { remaining = interval; sync(); }
        return;
      }
      var old = slides[cur];
      clearTimeout(prevTimer);
      slides.forEach(function (s) { s.classList.remove('is-prev'); });
      old.classList.remove('is-active');
      old.classList.add('is-prev');
      slides[i].classList.add('is-active');
      prevTimer = setTimeout(function () { old.classList.remove('is-prev'); }, FADE + 80);
      dots.forEach(function (d, k) {
        if (k === i) d.setAttribute('aria-current', 'true'); else d.removeAttribute('aria-current');
      });
      if (capText) {
        var c = slides[i].getAttribute('data-caption') || '';
        capText.textContent = c;
        cap.hidden = !c;
        cap.classList.remove('is-in');
        void cap.offsetWidth;   /* animatsiyani qayta boshlash */
        cap.classList.add('is-in');
      }
      cur = i;
      stopTimer();
      remaining = interval;
      sync();
      load((i + 1) % slides.length);   /* keyingi rasmni oldindan tayyorlab qoʻyamiz */
    });
  }
  function after(from) {
    var n = slides.length, i = from;
    for (var k = 0; k < n; k++) {
      i = (i + 1) % n;
      if (i === cur || !slides[i].hasAttribute('data-broken')) return i;
    }
    return cur;
  }
  function next() {
    var i = after(cur);
    if (i !== cur) show(i); else { remaining = interval; sync(); }
  }

  dots.forEach(function (d, k) {
    d.addEventListener('click', function () { show(k); });
  });
  if (pauseBtn) {
    if (!auto) pauseBtn.hidden = true;
    pauseBtn.addEventListener('click', function () {
      reasons.user = !reasons.user;
      pauseBtn.setAttribute('aria-label', pauseBtn.getAttribute(reasons.user ? 'data-l-play' : 'data-l-pause'));
      pauseBtn.setAttribute('aria-pressed', reasons.user ? 'true' : 'false');
      sync();
    });
  }
  document.addEventListener('visibilitychange', function () { reasons.hidden = document.hidden; sync(); });
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (en) {
      reasons.offscreen = !en[0].isIntersecting;
      sync();
    }, { threshold: 0.05 }).observe(box.parentNode || box);
  }
  /* Boshqa skriptlar (masalan, kirish oynasi) slayderni toʻxtatib turishi mumkin */
  CT.slides = {
    hold: function (on) { reasons.modal = !!on; sync(); }
  };

  /* Birinchi rasm ochilmasa (internet sekin/bloklangan) — kutmasdan keyingisiga oʻtamiz */
  var first = imgOf(0);
  function firstFailed() {
    slides[0].setAttribute('data-broken', '');
    if (dots[0]) dots[0].hidden = true;
    if (cur === 0) next();
  }
  if (first) {
    if (first.complete && !first.naturalWidth && first.getAttribute('src')) firstFailed();
    else first.addEventListener('error', firstFailed);
  }

  /* Ikkinchi rasmni sahifa toʻliq yuklangandan keyin tayyorlaymiz (birinchi ekran tezligiga taʼsir qilmaydi) */
  function warm() { load(1); }
  if (document.readyState === 'complete') setTimeout(warm, 600);
  else window.addEventListener('load', function () { setTimeout(warm, 600); });
  sync();
})();

/* --- 09-welcome.js --- */
/* Kirish oynasi ("bort chiptasi"): bosh sahifaga kirganda bir marta (brauzer seansi davomida) chiqadi.
   Ichida yoʻnalishlar har 2 soniyada almashadi (rasm, aeroport kodi, sarlavha, shaharlar, mavsum, havola).
   - Native <dialog>: fokus oyna ichida qoladi, Esc / ✕ / fon / "Keyinroq" bilan yopiladi.
   - Almashinuv toʻxtaydi: sichqoncha karta ustida boʻlsa, rasmni barmoq bilan bosib tursa, tugma fokusda boʻlsa,
     pauza bosilsa, sahifa yashirilsa. "Kamroq harakat" sozlamasida avtomatik almashmaydi.
   - Rasmlar sahifa yuklangandan keyin oldindan yuklanadi; tayyor boʻlmagan rasmga oʻtilmaydi (qotish boʻlmaydi).
   - Ochiq paytda fon slayderi toʻxtatiladi — xira fon qayta hisoblanmaydi. */
(function () {
  'use strict';
  var $ = CT.$, $$ = CT.$$;
  var dlg = $('[data-welcome]');
  if (!dlg || typeof dlg.showModal !== 'function') return;
  var KEY = 'contur-welcome-seen';
  var root = document.documentElement;

  function seen() {
    try { return window.sessionStorage.getItem(KEY) === '1'; } catch (e) { return false; }
  }
  function remember() {
    try { window.sessionStorage.setItem(KEY, '1'); } catch (e) { /* saqlab boʻlmasa — faqat shu sahifada */ }
  }
  if (seen()) return;
  /* Saytga ichki havola orqali qaytilganda (masalan, boshqa sahifadan "Bosh sahifa") chiqmaydi */
  try {
    if (document.referrer && new URL(document.referrer).host === location.host && location.protocol !== 'file:') { remember(); return; }
  } catch (e) { /* eski brauzer */ }

  var card = $('.wpop__card', dlg);
  var slides = $$('.wslide', dlg);
  var tos = $$('.wto', dlg);
  var txs = $$('.wtx', dlg);
  var segs = $$('.wseg', dlg);
  var path = $('.wpath', dlg);
  var go = $('[data-go-link]', dlg);
  var goName = $('[data-go-name]', dlg);
  var pauseBtn = $('[data-wpause]', dlg);
  var interval = parseInt(dlg.getAttribute('data-interval'), 10) || 2000;
  var n = slides.length;
  var auto = !CT.reduced() && n > 1;
  var cur = 0, timer = 0, started = 0, remaining = interval, prevT = 0;
  var reasons = {}, ready = [];

  /* ---------- Rasmlarni oldindan yuklash ---------- */
  function prep(i, cb) {
    var im = $('img', slides[i]);
    if (!im) { ready[i] = true; if (cb) cb(true); return; }   /* rasm oʻrniga xarita (SVG) */
    var done = function (ok) {
      if (!ok) {   /* rasm ochilmadi — uning ostidagi xarita koʻrinadi */
        var cap = $('.wslide__cap', slides[i]);
        if (im.parentNode) im.parentNode.removeChild(im);
        if (cap) cap.hidden = true;
      }
      ready[i] = true;
      if (cb) cb(true);
    };
    var ds = im.getAttribute('data-src');
    if (ds) {
      var ss = im.getAttribute('data-srcset');
      if (ss) im.setAttribute('srcset', ss);
      im.setAttribute('src', ds);
      im.removeAttribute('data-src');
      im.removeAttribute('data-srcset');
    }
    if (im.complete && im.getAttribute('src')) { finish(im.naturalWidth > 0); return; }
    im.addEventListener('load', function () { finish(true); }, { once: true });
    im.addEventListener('error', function () { finish(false); }, { once: true });
    function finish(ok) {
      if (ok && im.decode) im.decode().then(function () { done(true); }, function () { done(true); });
      else done(ok);
    }
  }

  /* ---------- Almashinuv ---------- */
  function playing() {
    if (!auto || !dlg.open) return false;
    for (var k in reasons) if (reasons[k]) return false;
    return true;
  }
  function stopTimer() {
    if (!timer) return;
    clearTimeout(timer);
    timer = 0;
    remaining = Math.max(250, remaining - (Date.now() - started));
  }
  function startTimer() {
    if (timer || !playing()) return;
    started = Date.now();
    timer = setTimeout(function () { timer = 0; remaining = interval; next(); }, remaining);
  }
  function sync() {
    var on = playing();
    dlg.classList.toggle('is-play', auto);
    dlg.classList.toggle('is-held', !on);
    if (on) startTimer(); else stopTimer();
  }
  function restart(el, cls) {
    if (!el) return;
    el.classList.remove(cls);
    void el.offsetWidth;   /* CSS animatsiyani boshidan boshlash */
    el.classList.add(cls);
  }
  function show(i) {
    if (i === cur) return;
    var old = slides[cur];
    clearTimeout(prevT);
    slides.forEach(function (s) { s.classList.remove('is-prev'); });
    old.classList.remove('is-on');
    old.classList.add('is-prev');
    prevT = setTimeout(function () { old.classList.remove('is-prev'); }, 650);
    slides[i].classList.add('is-on');
    [tos, txs].forEach(function (list) {
      list.forEach(function (el, k) { el.classList.toggle('is-on', k === i); });
    });
    segs.forEach(function (s, k) {
      if (k === i) s.setAttribute('aria-current', 'true'); else s.removeAttribute('aria-current');
      s.classList.toggle('is-done', k < i);
    });
    if (go) go.setAttribute('href', slides[i].getAttribute('data-href'));
    if (goName) goName.textContent = slides[i].getAttribute('data-name');
    cur = i;
    restart(path, 'is-run');
    stopTimer();
    remaining = interval;
    sync();
    prep((i + 1) % n);
  }
  function next() {
    for (var k = 1; k <= n; k++) {
      var i = (cur + k) % n;
      if (i === cur) break;
      if (ready[i]) { show(i); return; }
    }
    remaining = 500;   /* keyingi rasm hali tayyor emas — biroz kutamiz */
    sync();
  }

  segs.forEach(function (s, k) {
    s.addEventListener('click', function () {
      if (ready[k]) show(k);
      else prep(k, function (ok) { if (ok) show(k); });
    });
  });
  if (pauseBtn) {
    if (!auto) pauseBtn.hidden = true;
    pauseBtn.addEventListener('click', function () {
      reasons.user = !reasons.user;
      dlg.classList.toggle('is-user-paused', reasons.user);
      pauseBtn.setAttribute('aria-pressed', reasons.user ? 'true' : 'false');
      pauseBtn.setAttribute('aria-label', pauseBtn.getAttribute(reasons.user ? 'data-l-play' : 'data-l-pause'));
      sync();
    });
  }
  /* Sichqoncha "Batafsil"/Telegram tugmalari ustida — havola bosilayotganda almashib ketmasin */
  var btns = $('.wpop__btns', dlg);
  if (btns) {
    btns.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') { reasons.hover = true; sync(); } });
    btns.addEventListener('pointerleave', function (e) { if (e.pointerType === 'mouse') { reasons.hover = false; sync(); } });
  }
  if (card) {
    /* Klaviatura bilan tugma yoki havolaga oʻtilganda toʻxtaydi */
    /* (faqat klaviatura fokusi — sichqoncha bilan bosilganda emas) */
    var kbd = function (el) { try { return el.matches(':focus-visible'); } catch (x) { return false; } };
    card.addEventListener('focusin', function (e) {
      reasons.focus = !!(e.target.closest && e.target.closest('a, .wseg') && kbd(e.target));
      sync();
    });
    card.addEventListener('focusout', function (e) {
      if (!e.relatedTarget || !card.contains(e.relatedTarget)) { reasons.focus = false; sync(); }
    });
  }
  /* Telefonda: rasmni bosib tursa toʻxtaydi (Instagram "stories"dagidek) */
  var media = $('[data-hold]', dlg);
  if (media) {
    var release = function () { if (reasons.hold) { reasons.hold = false; sync(); } };
    media.addEventListener('pointerdown', function (e) {
      if (e.pointerType === 'mouse' || (e.target.closest && e.target.closest('button'))) return;
      reasons.hold = true; sync();
    });
    ['pointerup', 'pointercancel', 'pointerleave'].forEach(function (ev) { media.addEventListener(ev, release); });
    media.addEventListener('contextmenu', function (e) { if (reasons.hold) e.preventDefault(); });
  }
  document.addEventListener('visibilitychange', function () { reasons.hidden = document.hidden; sync(); });

  /* ---------- Ochish / yopish ---------- */
  var closing = false, lastFocus = null;
  function open() {
    if (seen() || dlg.open) return;
    if (root.classList.contains('menu-open')) { setTimeout(open, 1500); return; }
    remember();
    lastFocus = document.activeElement;
    if (CT.slides) CT.slides.hold(true);
    /* Fon: hozir koʻrinib turgan hero rasmining xiralashtirilgan nusxasi (keshdan — qayta yuklanmaydi) */
    var bg = $('.wpop__bg', dlg), im = $('.hslide.is-active img');
    if (bg && im && im.naturalWidth > 0 && im.currentSrc) {
      bg.style.backgroundImage = 'url("' + im.currentSrc.replace(/"/g, '%22') + '")';
      try { bg.style.backgroundPosition = getComputedStyle(im).objectPosition; } catch (e) { /* */ }
      dlg.classList.add('has-bg');
    }
    root.classList.add('wpop-open');
    try { dlg.showModal(); } catch (e) { root.classList.remove('wpop-open'); return; }
    dlg.classList.add('is-in');
    restart(path, 'is-run');
    remaining = interval + 600;   /* birinchi yoʻnalish oyna ochilish animatsiyasi bilan biroz uzoqroq turadi */
    sync();
    CT.track && CT.track('welcome_popup', { action: 'open' });
  }
  function close() {
    if (!dlg.open || closing) return;
    closing = true;
    dlg.classList.remove('is-in');
    dlg.classList.add('is-out');
    setTimeout(function () {
      if (!closing) return;
      closing = false;
      dlg.classList.remove('is-out');
      try { dlg.close(); } catch (e) { /* allaqachon yopilgan */ }
    }, CT.reduced() ? 0 : 260);
  }
  dlg.addEventListener('close', function () {
    closing = false;
    stopTimer();
    dlg.classList.remove('is-in', 'is-out');
    root.classList.remove('wpop-open');
    if (CT.slides) CT.slides.hold(false);
    if (lastFocus && lastFocus.focus && document.contains(lastFocus)) {
      try { lastFocus.focus({ preventScroll: true }); } catch (e) { /* */ }
    }
  });
  dlg.addEventListener('cancel', function (e) { e.preventDefault(); close(); });   /* Esc — animatsiya bilan */
  dlg.addEventListener('click', function (e) { if (e.target === dlg) close(); });
  $$('[data-close]', dlg).forEach(function (b) { b.addEventListener('click', close); });
  $$('a[target="_blank"]', dlg).forEach(function (a) { a.addEventListener('click', close); });

  /* Sahifa yuklangach: avval birinchi, keyin qolgan rasmlar; birinchisi tayyor boʻlgach oyna ochiladi */
  var delay = parseInt(dlg.getAttribute('data-delay'), 10);
  if (isNaN(delay)) delay = 1500;
  function whenVisible(fn) {
    if (!document.hidden) { fn(); return; }
    document.addEventListener('visibilitychange', function v() {
      if (!document.hidden) { document.removeEventListener('visibilitychange', v); setTimeout(fn, 600); }
    });
  }
  function arm() {
    var t0 = Date.now(), opened = false;
    function tryOpen() { if (!opened) { opened = true; whenVisible(open); } }
    prep(0, function () {
      setTimeout(tryOpen, Math.max(0, delay - (Date.now() - t0)));
      for (var j = 1; j < n; j++) prep(j);   /* qolgan rasmlar */
    });
    setTimeout(tryOpen, delay + 3500);   /* internet sekin boʻlsa ham oyna ochiladi */
  }
  if (document.readyState === 'complete') arm();
  else window.addEventListener('load', arm);
})();
