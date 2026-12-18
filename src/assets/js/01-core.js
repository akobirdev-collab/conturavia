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
