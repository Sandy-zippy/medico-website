// Coastal Care Compounding Lab page: story, scope drawing, progress, 3D pressure model.
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;

function once(el, fn, margin = '0px 0px -15% 0px') {
  if (!el) return;
  const io = new IntersectionObserver((es) => {
    if (es.some((e) => e.isIntersecting)) { io.disconnect(); fn(); }
  }, { rootMargin: margin });
  io.observe(el);
}

// lazy 3D scenes (labfx.js); each falls back to the drawn SVG when WebGL is missing
let FX = null;
const fx = () => (FX = FX || import('./labfx.js?v=24'));
const fxApi = {};
function lazy3d(sel, name, wrapSel) {
  const el = document.querySelector(sel);
  if (!el) return;
  once(el, async () => {
    try {
      const mod = await fx();
      const api = mod[name](el, { reduced: RM });
      if (api) { fxApi[name] = api; el.closest(wrapSel).classList.add('has-3d'); if (fxApi.repin) fxApi.repin(); else if (RM && api.scrub) api.scrub(1); }
    } catch (e) { console.warn('3D scene unavailable', e); }
  }, '0px 0px 30% 0px');
}

// pinned scenes: each [data-pin] section is tall; its stage sticks while scroll runs p from 0 to 1
const ORDER = ['slab', 'structure', 'power', 'support', 'air', 'roof'];
function pins() {
  const secs = [...document.querySelectorAll('[data-pin]')];
  if (!secs.length) return;
  { const el = document.querySelector('[data-r3d]');   // the one-way route plays on the same furnished pod as the pressure scene
    if (el) once(el, async () => { try { const mod = await import('./lab3d.js?v=23'); const api = await mod.start(el, { reduced: RM, mode: 'route' });
      if (api) { fxApi.route = api; el.closest('.lx-planwrap').classList.add('has-3d'); if (fxApi.repin) fxApi.repin(); else if (RM) api.scrub(1); } } catch (e) { console.warn('3D scene unavailable', e); } }, '0px 0px 30% 0px'); }
  lazy3d('[data-b3d]', 'building', '.lx-cutwrap');
  const cut = document.querySelector('.lx-cut');
  if (cut) once(cut, () => { cut.classList.add('drawn', 'live'); });
  const routeWrap = document.querySelector('[data-route]');
  const dots = routeWrap ? [...routeWrap.querySelectorAll('.dot')].map((d) => ({ d, e: d.dataset.ends.split(';').map((q) => q.split(',')) })) : [];
  const apply = (sec, p) => {
    const lis = [...sec.querySelectorAll('.lx-beats > li')];
    const n = lis.length || 1;
    const beat = Math.min(n - 1, Math.floor(p * n * 0.999));
    sec.style.setProperty('--p', p.toFixed(3));
    if (sec.dataset.beat !== String(beat)) {
      sec.dataset.beat = String(beat);
      lis.forEach((li, i) => { li.classList.toggle('on', i === beat); li.classList.toggle('past', i < beat); });
    }
    const kind = sec.dataset.pin;
    if (kind === 'press' && fxApi.press) fxApi.press.scrub(p);
    if (kind === 'route') {
      if (fxApi.route && fxApi.route.scrub) fxApi.route.scrub(p);
      if (routeWrap) { routeWrap.dataset.st = String(beat); dots.forEach(({ d, e }) => { d.setAttribute('cx', e[beat + 1][0]); d.setAttribute('cy', e[beat + 1][1]); }); }
    }
    if (kind === 'scope') {
      const part = ORDER[beat] || null;
      if (fxApi.building && fxApi.building.scrub) fxApi.building.scrub(Math.min(1, p * 7 / 6.4));
      else if (cut) { cut.classList.toggle('focus', !!part); cut.querySelectorAll('.ours').forEach((g) => g.classList.toggle('on', g.dataset.part === part)); }
    }
  };
  if (RM) { secs.forEach((s) => apply(s, 1)); fxApi.pinsRM = true; return; }
  let q = 0;
  const run = () => {
    q = 0;
    const vh = innerHeight;
    secs.forEach((sec) => {
      const r = sec.getBoundingClientRect();
      if (r.bottom < -vh || r.top > vh * 2) return;
      apply(sec, Math.max(0, Math.min(1, -r.top / Math.max(1, r.height - vh))));
    });
  };
  fxApi.repin = run;
  addEventListener('scroll', () => { if (!q) q = requestAnimationFrame(run); }, { passive: true });
  addEventListener('resize', run);
  run();
}

function split() {
  const el = document.querySelector('[data-split]');
  if (el) once(el, () => el.classList.add('in'), '0px 0px -25% 0px');
  document.querySelectorAll('[data-fxin]').forEach((f) => once(f, () => {
    f.classList.add('in');
    const n = f.querySelector('[data-to]');
    if (!n) return;
    const to = +n.dataset.to, t0 = performance.now();
    const step = (now) => { const k = RM ? 1 : Math.min(1, (now - t0 - 300) / 1400); n.textContent = (Math.max(0, k) * to).toFixed(1); if (k < 1) requestAnimationFrame(step); };
    requestAnimationFrame(step);
  }, '0px 0px -25% 0px'));
}

function model() {
  const stage = document.querySelector('[data-lab3d]');
  if (!stage) return;
  const rooms = [...document.querySelectorAll('.lx-room')];
  const note = document.querySelector('[data-note]');
  let api = null;
  const select = (id) => {
    rooms.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.room === id)));
    const b = rooms.find((x) => x.dataset.room === id);
    if (note && b) note.innerHTML = `<b>${b.dataset.name}, ${b.querySelector('.lx-pa').textContent.trim()}.</b> ${b.dataset.what}`;
    api && api.select(id);
  };
  rooms.forEach((b) => b.addEventListener('click', () => select(b.dataset.room)));
  once(stage, async () => {
    try {
      const mod = await import('./lab3d.js?v=23');
      api = await mod.start(stage, { reduced: RM, onPick: select });
      fxApi.press = api; if (fxApi.repin) fxApi.repin(); else if (RM) api.scrub(1);
    } catch (e) { console.warn('3D model unavailable', e); }
  }, '0px 0px 25% 0px');
}

// scroll-scrubbed sections: --p runs 0 to 1 as the element moves from the bottom of the screen to its middle
function scrub() {
  const els = [...document.querySelectorAll('[data-scrub]')];
  if (!els.length) return;
  const rail = (el, p) => {
    if (!el.classList.contains('lx-rail')) return;
    const lit = [...el.querySelectorAll('li.done, li.now')];
    lit.forEach((li, i) => { const k = Math.max(0, Math.min(1, p * lit.length * 1.6 - i)); li.style.setProperty('--k', k.toFixed(3)); li.classList.toggle('lit', k > 0.02); });
  };
  if (RM) { els.forEach((el) => { el.style.setProperty('--p', '1'); rail(el, 1); }); return; }
  let q = 0;
  const run = () => {
    q = 0;
    const vh = innerHeight;
    els.forEach((el) => {
      const r = el.getBoundingClientRect();
      const p = Math.max(0, Math.min(1, (vh - r.top) / (vh * 0.45)));
      el.style.setProperty('--p', p.toFixed(3));
      rail(el, p);
    });
  };
  addEventListener('scroll', () => { if (!q) q = requestAnimationFrame(run); }, { passive: true });
  addEventListener('resize', run);
  run();
}

// keep one call to action on screen: hide the header button while an in-page one shows
function oneCta() {
  const nav = document.querySelector('.nav-btn');
  const re = /check (my|your) unit|book|send my project|get started|talk to/i;
  const ctas = [...document.querySelectorAll('main a, main button')].filter((e) => !e.closest('.nav') && re.test(e.textContent || ''));
  const foot = document.querySelector('.ft-top .btn');
  if (!nav || !ctas.length) return;
  const on = new Set();
  const root = document.documentElement;
  const io = new IntersectionObserver((es) => {
    es.forEach((e) => (e.isIntersecting ? on.add(e.target) : on.delete(e.target)));
    const footOn = foot && on.has(foot), mainOn = [...on].some((x) => x !== foot);
    root.classList.toggle('lx-cta-on', mainOn); // page button showing: header and footer buttons step aside
    root.classList.toggle('lx-foot-on', footOn && !mainOn); // footer button showing: header button steps aside
  }, { rootMargin: '80px 0px 80px 0px' });
  ctas.forEach((c) => io.observe(c));
  if (foot) io.observe(foot);
}

function init() {
  if (document.documentElement.dataset.lxInit === location.pathname) return;
  document.documentElement.dataset.lxInit = location.pathname;
  pins(); split(); model(); scrub(); oneCta();
}
if (document.querySelector('.lx-hero')) init();
document.addEventListener('astro:page-load', () => { if (document.querySelector('.lx-hero')) init(); else delete document.documentElement.dataset.lxInit; });
