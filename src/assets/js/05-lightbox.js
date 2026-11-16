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
