// Coastal Care Compounding Lab page: story, scope drawing, progress, 3D pressure model.
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;

function once(el, fn, margin = '0px 0px -15% 0px') {
  if (!el) return;
  const io = new IntersectionObserver((es) => {
    if (es.some((e) => e.isIntersecting)) { io.disconnect(); fn(); }
  }, { rootMargin: margin });
  io.observe(el);
}

// animate an svg viewBox to a target box [x, y, w, h]
function zoom(svg, to, ms = 900) {
  const from = svg.getAttribute('viewBox').split(/\s+/).map(Number);
  if (RM) { svg.setAttribute('viewBox', to.join(' ')); return; }
  const t0 = performance.now();
  cancelAnimationFrame(svg._z);
  const step = (now) => {
    const k = Math.min(1, (now - t0) / ms), e = 1 - Math.pow(1 - k, 3);
    svg.setAttribute('viewBox', from.map((v, i) => (v + (to[i] - v) * e).toFixed(1)).join(' '));
    if (k < 1) svg._z = requestAnimationFrame(step);
  };
  svg._z = requestAnimationFrame(step);
}

// lazy 3D scenes (labfx.js); each falls back to the drawn SVG when WebGL is missing
let FX = null;
const fx = () => (FX = FX || import('./labfx.js?v=5'));
const fxApi = {};
function lazy3d(sel, name, wrapSel) {
  const el = document.querySelector(sel);
  if (!el) return;
  once(el, async () => {
    try {
      const mod = await fx();
      const api = mod[name](el, { reduced: RM });
      if (api) { fxApi[name] = api; el.closest(wrapSel).classList.add('has-3d'); if (fxApi[name + 'Ready']) fxApi[name + 'Ready'](); }
    } catch (e) { console.warn('3D scene unavailable', e); }
  }, '0px 0px 30% 0px');
}

function route() {
  const wrap = document.querySelector('[data-route]');
  if (!wrap) return;
  const btns = [...document.querySelectorAll('.lx-rsteps button')];
  const dots = [...wrap.querySelectorAll('.dot')].map((d) => ({ d, e: d.dataset.ends.split(';').map((p) => p.split(',')) }));
  let st = -1, timer = null;
  const set = (i) => {
    st = i; wrap.dataset.st = String(i);
    btns.forEach((b, k) => b.setAttribute('aria-pressed', String(k === i)));
    dots.forEach(({ d, e }) => { d.setAttribute('cx', e[i + 1][0]); d.setAttribute('cy', e[i + 1][1]); });
    if (fxApi.route) fxApi.route.stage(i);
  };
  fxApi.routeReady = () => { if (RM) fxApi.route.all(); else if (st >= 0) fxApi.route.stage(st); };
  lazy3d('[data-r3d]', 'route', '.lx-planwrap');
  btns.forEach((b, k) => b.addEventListener('click', () => { if (timer) { clearInterval(timer); timer = null; } set(k); }));
  if (RM) { wrap.dataset.st = 'all'; return; }
  once(wrap, () => { set(0); timer = setInterval(() => set((st + 1) % 3), 4200); }, '0px 0px -30% 0px');
}

function scope() {
  const svg = document.querySelector('.lx-cut');
  if (!svg) return;
  const btns = [...document.querySelectorAll('.lx-sc')];
  const desc = document.querySelector('[data-scdesc]');
    const intro = desc ? desc.innerHTML : '';
  let pinned = null, timer = null, auto = 0;
  const show = (k) => {
    svg.classList.toggle('focus', !!k);
    svg.querySelectorAll('.ours').forEach((g) => g.classList.toggle('on', g.dataset.part === k));
    btns.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.part === k)));
    const b = btns.find((x) => x.dataset.part === k);
    if (desc) desc.innerHTML = b ? `<b>${b.textContent}.</b> ${b.dataset.what}` : intro;
    if (fxApi.building) { fxApi.building.show(k); return; }
    if (innerWidth < 960) {
      if (!k) { zoom(svg, [0, 0, 1200, 540]); return; }
      const bb = svg.querySelector(`.ours[data-part="${k}"]`).getBBox();
      // phone/tablet: close crop (max 520 wide) so labels read; wide parts pan left to right
      const cap = innerWidth < 600 ? 460 : 640;
      let w = Math.min(Math.max(bb.width + 160, 440), cap), h = w * 0.75;
      if (bb.height + 100 > h) { h = Math.min(bb.height + 100, 540); w = h / 0.75; }
      const y = Math.max(0, Math.min(540 - h, bb.y + bb.height / 2 - h / 2));
      clearTimeout(svg._pan);
      if (bb.width + 120 > w) {
        zoom(svg, [Math.max(0, bb.x - 40), y, w, h]);
        svg._pan = setTimeout(() => zoom(svg, [Math.min(1200 - w, bb.x + bb.width + 40 - w), y, w, h], 1800), 1100);
      } else zoom(svg, [Math.max(0, Math.min(1200 - w, bb.x + bb.width / 2 - w / 2)), y, w, h]);
    }
  };
  const stop = () => { if (timer) { clearInterval(timer); timer = null; } };
  lazy3d('[data-b3d]', 'building', '.lx-cutwrap');
  btns.forEach((b) => {
    b.addEventListener('click', () => { stop(); pinned = pinned === b.dataset.part ? null : b.dataset.part; show(pinned); });
    b.addEventListener('mouseenter', () => { stop(); show(b.dataset.part); });
    b.addEventListener('mouseleave', () => show(pinned));
  });
  once(svg, () => {
    svg.classList.add('drawn');
    setTimeout(() => svg.classList.add('live'), 2200);
    if (innerWidth < 960) show(btns[0].dataset.part);
    if (!RM) setTimeout(() => { if (pinned !== null) return; timer = setInterval(() => { show(btns[auto++ % btns.length].dataset.part); if (auto > btns.length * 2) { stop(); if (innerWidth >= 960) show(null); } }, innerWidth < 960 ? 4200 : 3200); }, 2600);
  }, '0px 0px -20% 0px');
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
      const mod = await import('./lab3d.js?v=5');
      api = await mod.start(stage, { reduced: RM, onPick: select });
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
  route(); scope(); split(); model(); scrub(); oneCta();
}
if (document.querySelector('.lx-hero')) init();
document.addEventListener('astro:page-load', () => { if (document.querySelector('.lx-hero')) init(); else delete document.documentElement.dataset.lxInit; });
