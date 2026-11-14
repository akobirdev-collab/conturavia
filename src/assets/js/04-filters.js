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
