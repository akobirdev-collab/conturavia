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
