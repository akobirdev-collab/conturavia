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
