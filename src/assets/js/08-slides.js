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
