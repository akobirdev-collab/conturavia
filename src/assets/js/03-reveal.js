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
