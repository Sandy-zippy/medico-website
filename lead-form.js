/* Medico website form -> leads sheet + Monday. Used by every form on the site (contact page and the 3-step form).
   window.medicoLead(form, note) sends the enquiry, then opens /form-submitted/. */
(() => {
  if (window.medicoLead) return;
  const ENDPOINT = 'https://script.google.com/macros/s/AKfycbx1g_WrKHgaOzbo_6C-hdKMbKo81CJuiCEla1V_m6XKL_YZjwhYQIjCXXA0zledpht5Jw/exec';
  const TRACK = ['gclid', 'wbraid', 'gbraid', 'fbclid', 'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', 'utm_id'];
  const opened = Date.now();
  let first = {};
  try {
    first = JSON.parse(sessionStorage.getItem('medico_first') || 'null');
    if (!first) {
      first = { ref: document.referrer, page: location.pathname, q: location.search };
      sessionStorage.setItem('medico_first', JSON.stringify(first));
    }
  } catch (e) { first = { ref: document.referrer, page: location.pathname, q: location.search }; }

  window.medicoLead = async (form, note) => {
    if (form.dataset.sending) return;
    const val = n => { const f = form.elements[n]; return f ? String(f.value || '').trim() : ''; };
    const phone = val('phone').replace(/\D/g, '').replace(/^1(?=\d{10}$)/, '');
    const phoneField = form.elements.phone;
    if (!/^[2-9]\d{2}[2-9]\d{6}$/.test(phone)) {
      const back = form.querySelector('[data-cf-back]'); if (back) back.click();  // 3-step form: phone is one step back
      phoneField.setAttribute('aria-invalid', 'true'); phoneField.focus();
      note.textContent = 'Add a 10-digit phone number.'; return;
    }
    phoneField.setAttribute('aria-invalid', 'false');
    const q = new URLSearchParams(first.q || ''), now = new URLSearchParams(location.search), name = val('name');
    let from = 'Direct (typed the address or bookmark)';
    try { if (first.ref && new URL(first.ref).host !== location.host) from = 'Link from ' + new URL(first.ref).host; } catch (e) {}
    const d = { form: 'website', full_name: name, phone: val('phone'), email: val('email'), sector: val('sector'), notes: val('comments'),
      website: val('website'), path: location.pathname, landing_url: location.href, found: from + ' | first page ' + first.page,
      seconds_on_form: Math.round((Date.now() - opened) / 1000), event_id: 'web_' + new Date().toISOString(), user_agent: navigator.userAgent };
    TRACK.forEach(k => { const v = now.get(k) || q.get(k); if (v) d[k] = v; });
    const button = form.querySelector('[type="submit"]'), label = button && button.innerHTML;
    form.dataset.sending = '1'; if (button) button.disabled = true;
    note.textContent = 'Sending Your Details…';
    try {
      const r = await fetch(ENDPOINT, { method: 'POST', headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body: JSON.stringify(d) });
      if (!r.ok || !(await r.json()).success) throw new Error('not saved');
      try { sessionStorage.setItem('medico_thanks', JSON.stringify({ first: name.split(/\s+/)[0], type: d.sector })); } catch (e) {}
      location.href = '/form-submitted/';
    } catch (e) {
      delete form.dataset.sending; if (button) { button.disabled = false; button.innerHTML = label; }
      note.textContent = 'That did not send. Please try again.';
    }
  };
})();
/* Phones that cannot read the AVIF format (iOS 15 and older) get the JPG of the same photo instead of a broken picture. */
addEventListener('error', e => {
  const i = e.target;
  if (!i || i.tagName !== 'IMG' || !/-\d+\.avif(\?|$)/.test(i.src) || i.dataset.jpg === i.src) return;
  i.dataset.jpg = i.src;
  const base = i.src.replace(/-\d+\.avif.*$/, '');
  const same = [...document.images].find(x => x !== i && (x.getAttribute('src') || '').endsWith('.jpg') && x.src.replace(/-\d+\.jpg$/, '') === base);
  i.src = same ? same.src : base + '-1440.jpg';
}, true);
/* Forms: check the phone number on its own step, and take people to the first thing that is missing. */
(() => {
  const okPhone = v => /^[2-9]\d{2}[2-9]\d{6}$/.test(v.replace(/\D/g, '').replace(/^1(?=\d{10}$)/, ''));
  const seen = x => x && x.offsetParent;
  addEventListener('click', e => {
    const b = e.target.closest && e.target.closest('[data-cf-next],form [type="submit"]'); if (!b) return;
    const f = b.closest('form'); if (!f || !f.elements.phone) return;
    const p = f.elements.phone, note = f.querySelector('[role="status"],[aria-live]');
    if (b.matches('[data-cf-next]') && seen(p) && p.value.trim() && !okPhone(p.value) && f.elements.name.value.trim() && f.elements.email.value.trim()) {
      e.preventDefault(); e.stopImmediatePropagation();
      p.setAttribute('aria-invalid', 'true'); p.focus(); if (note) note.textContent = 'Add a 10-digit phone number.';
      return;
    }
    if (b.type === 'submit') setTimeout(() => {
      if (f.dataset.sending) return;
      const pick = f.elements.sector && f.elements.sector.tagName === 'SELECT' ? document : f;
      const radios = [...pick.querySelectorAll('input[type="radio"][name$="sector"]')];
      const miss = radios.length && !radios.some(r => r.checked) ? (radios[0].labels[0] || radios[0])
        : ['name', 'phone', 'email'].map(n => f.elements[n]).find(x => seen(x) && (!x.value.trim() || !x.checkValidity() || (x === p && !okPhone(x.value))));
      if (!seen(miss)) return;
      miss.scrollIntoView({ block: 'center', behavior: 'smooth' });
      if (miss.matches('input')) miss.focus({ preventScroll: true });
    }, 60);
  }, true);
})();
