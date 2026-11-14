/* ConTur — sayt skriptlari (kutubxonalarsiz) */
(function () {
  'use strict';

  var doc = document.documentElement;
  doc.classList.add('js');
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  var cfg = window.CONTUR || {};

  /* Faylni kompyuterda to'g'ridan-to'g'ri ochganda ("file://") papka havolalari ishlashi uchun */
  if (location.protocol === 'file:') {
    $$('a[href]').forEach(function (a) {
      var parts = a.getAttribute('href').split('#');
      var p = parts[0];
      if (p && !/^[a-z]+:/i.test(p) && /\/$/.test(p)) {
        parts[0] = p + 'index.html';
        a.setAttribute('href', parts.join('#'));
      }
    });
  }

  /* ---------- Analitika: kontakt tugmalarini bosish ---------- */
  function track(name, params) {
    try {
      if (typeof window.gtag === 'function') window.gtag('event', name, params || {});
      if (typeof window.ym === 'function' && cfg.ym) window.ym(cfg.ym, 'reachGoal', name, params || {});
    } catch (e) {}
  }
  document.addEventListener('click', function (e) {
    var el = e.target.closest && e.target.closest('[data-track]');
    if (el) track('contact_click', { method: el.getAttribute('data-track'), place: el.getAttribute('data-place') || '' });
  });

  /* ---------- Header soyasi va Telegram tugmasi ---------- */
  var header = $('.header');
  var fab = $('.fab');
  var ticking = false;
  function onScroll() {
    var y = window.scrollY;
    if (header) header.classList.toggle('is-scrolled', y > 8);
    if (fab) fab.classList.toggle('is-visible', y > 480);
    ticking = false;
  }
  window.addEventListener('scroll', function () {
    if (!ticking) { ticking = true; requestAnimationFrame(onScroll); }
  }, { passive: true });
  onScroll();

  /* ---------- Mobil menyu ---------- */
  var burger = $('.burger');
  var nav = $('#nav');
  function setMenu(open) {
    if (!burger || !nav) return;
    burger.setAttribute('aria-expanded', open ? 'true' : 'false');
    nav.classList.toggle('is-open', open);
    document.body.classList.toggle('menu-open', open);
  }
  if (burger) burger.addEventListener('click', function () {
    setMenu(burger.getAttribute('aria-expanded') !== 'true');
  });
  if (nav) $$('a', nav).forEach(function (a) { a.addEventListener('click', function () { setMenu(false); }); });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && burger && burger.getAttribute('aria-expanded') === 'true') { setMenu(false); burger.focus(); }
  });
  window.addEventListener('resize', function () { if (window.innerWidth > 1100) setMenu(false); });

  /* ---------- Menyuda joriy bo'limni belgilash ---------- */
  var navLinks = nav ? $$('a[href*="#"]', nav) : [];
  if ('IntersectionObserver' in window && navLinks.length) {
    var map = {};
    navLinks.forEach(function (a) {
      var id = a.getAttribute('href').split('#')[1];
      var sec = id && document.getElementById(id);
      if (sec) map[id] = a;
    });
    var secIO = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        navLinks.forEach(function (a) { a.removeAttribute('aria-current'); });
        var link = map[en.target.id];
        if (link) link.setAttribute('aria-current', 'true');
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    Object.keys(map).forEach(function (id) { secIO.observe(document.getElementById(id)); });
  }

  /* ---------- Scroll paytida yumshoq paydo bo'lish ---------- */
  var reveals = $$('.reveal');
  if (reduce || !('IntersectionObserver' in window)) {
    reveals.forEach(function (el) { el.classList.add('is-visible'); });
  } else {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add('is-visible'); io.unobserve(en.target); }
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
    reveals.forEach(function (el) { io.observe(el); });
  }

  /* ---------- Yo'nalishlar filtri ---------- */
  var grid = $('.bento');
  var chips = $$('.chip[data-filter]');
  if (grid && chips.length) {
    var cards = $$('.pcard', grid);
    chips.forEach(function (chip) {
      chip.addEventListener('click', function () {
        var f = chip.getAttribute('data-filter');
        chips.forEach(function (c) { c.setAttribute('aria-pressed', c === chip ? 'true' : 'false'); });
        grid.classList.toggle('is-filtered', f !== 'all');
        cards.forEach(function (card) {
          var tags = (card.getAttribute('data-tags') || '').split(' ');
          var show = f === 'all' || tags.indexOf(f) !== -1;
          card.hidden = !show;
          card.classList.remove('is-entering');
          if (show && !reduce) { void card.offsetWidth; card.classList.add('is-entering'); }
        });
        var live = $('#filter-status');
        if (live) {
          var n = cards.filter(function (c) { return !c.hidden; }).length;
          live.textContent = (live.getAttribute('data-tpl') || '{n}').replace('{n}', n);
        }
      });
    });
  }

  /* ---------- Ariza formasi (faqat yoqilgan bo'lsa) ---------- */
  var form = $('#lead-form');
  if (form) {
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
          track('lead_submit', { form: 'contacts' });
        })
        .catch(function () {
          status.textContent = form.getAttribute('data-err');
          status.classList.add('is-err');
        })
        .then(function () { btn.disabled = false; btn.textContent = label; });
    });
  }
})();
