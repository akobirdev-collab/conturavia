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
