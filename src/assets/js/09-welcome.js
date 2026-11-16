/* Kirish oynasi (popup): bosh sahifaga kirganda bir marta (brauzer seansi davomida) chiqadi.
   Native <dialog>: fokus oyna ichida qoladi, Esc bilan yopiladi; fon bosilsa ham yopiladi.
   Ochiq paytda fon slayderi toʻxtatiladi — xiralashtirilgan fon qayta hisoblanmaydi va telefon qotmaydi. */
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

  var closing = false, lastFocus = null;
  function open() {
    if (seen() || dlg.open) return;
    if (root.classList.contains('menu-open')) { setTimeout(open, 1500); return; }
    remember();
    lastFocus = document.activeElement;
    if (CT.slides) CT.slides.hold(true);
    /* Fon: hozir koʻrinib turgan hero rasmining xiralashtirilgan nusxasi (yangi yuklanmaydi — keshdan) */
    var bg = $('.wpop__bg', dlg), im = $('.hslide.is-active img');
    if (bg && im && im.naturalWidth > 0 && im.currentSrc) {
      bg.style.backgroundImage = 'url("' + im.currentSrc.replace(/"/g, '%22') + '")';
      try { bg.style.backgroundPosition = getComputedStyle(im).objectPosition; } catch (e) { /* */ }
      dlg.classList.add('has-bg');
    }
    root.classList.add('wpop-open');
    try { dlg.showModal(); } catch (e) { root.classList.remove('wpop-open'); return; }
    dlg.classList.add('is-in');
    CT.track && CT.track('welcome_popup', { action: 'open' });
  }
  function close() {
    if (!dlg.open || closing) return;
    closing = true;
    dlg.classList.remove('is-in');
    dlg.classList.add('is-out');
    var fin = function () {
      if (!closing) return;
      closing = false;
      dlg.classList.remove('is-out');
      try { dlg.close(); } catch (e) { /* allaqachon yopilgan */ }
    };
    setTimeout(fin, CT.reduced() ? 0 : 260);
  }
  dlg.addEventListener('close', function () {
    closing = false;
    dlg.classList.remove('is-in', 'is-out');
    root.classList.remove('wpop-open');
    if (CT.slides) CT.slides.hold(false);
    if (lastFocus && lastFocus.focus && document.contains(lastFocus)) {
      try { lastFocus.focus({ preventScroll: true }); } catch (e) { /* */ }
    }
  });
  /* Esc — animatsiya bilan yopamiz */
  dlg.addEventListener('cancel', function (e) { e.preventDefault(); close(); });
  /* Fon (oynadan tashqari) bosilganda */
  dlg.addEventListener('click', function (e) { if (e.target === dlg) close(); });
  $$('[data-close]', dlg).forEach(function (b) { b.addEventListener('click', close); });
  $$('a', dlg).forEach(function (a) {
    a.addEventListener('click', function () { if (a.target === '_blank') close(); });
  });

  var delay = parseInt(dlg.getAttribute('data-delay'), 10);
  if (isNaN(delay)) delay = 1500;
  function arm() { setTimeout(function () { if (!document.hidden) open(); else document.addEventListener('visibilitychange', function v() { if (!document.hidden) { document.removeEventListener('visibilitychange', v); setTimeout(open, 600); } }); }, delay); }
  if (document.readyState === 'complete') arm();
  else window.addEventListener('load', arm);
})();
