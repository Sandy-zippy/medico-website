// Scroll driver for the Construction page 3D (same behaviour as the Services scene: sticky canvas, rail, chapter text, pinned labels).
const cl = t => Math.min(Math.max(t, 0), 1), rng = (t, a, b) => cl((t - a) / (b - a)), eo = t => 1 - (1 - t) ** 3;

async function start() {
  const sec = document.querySelector('[data-con]');
  if (!sec || !matchMedia('(prefers-reduced-motion: no-preference)').matches) return () => {};
  const [{ gsap }, { ScrollTrigger }, { createBuild, PH }] = await Promise.all([import('./index.Bvu9zNsI.js'), import('./ScrollTrigger.7Zy99s9Q.js'), import({ des: './des-plan3d.js', lab: './lab-suite.js' }[sec.dataset.mod] || './con-build.js')]);
  gsap.registerPlugin(ScrollTrigger);
  const stick = sec.querySelector('.sv-stick'), cv = sec.querySelector('.sv-cv');
  let u; try { u = createBuild(cv); } catch { sec.classList.add('sv-static'); return () => {}; } requestAnimationFrame(() => requestAnimationFrame(() => cv.classList.add('zs-on')));
  window.__con = u;
  const hero = sec.querySelector('.sv-hero'), rail = sec.querySelector('.sv-rail'), lis = [...rail.querySelectorAll('li')], chs = [...sec.querySelectorAll('.sv-ch')], lead = sec.querySelector('.sv-lead'), real = sec.querySelector('.con-real'), NS = 'http://www.w3.org/2000/svg';
  const labs = chs.flatMap((ch, ci) => [...ch.querySelectorAll('.sv-lab')].map(el => {
    const g = document.createElementNS(NS, 'g'); g.innerHTML = '<line stroke="#7cc0f0" stroke-width="1"/><circle r="4" fill="#0b1218" stroke="#7cc0f0" stroke-width="1.5"/><circle r="9" fill="none" stroke="rgba(124,192,240,0.35)"/>'; lead.appendChild(g);
    return { el, g, ch: ci, a: el.dataset.a.split(',').map(Number), o: el.dataset.o.split(',').map(Number), t: Number(el.dataset.t) };
  }));
  let W = 0, Hh = 0, cur = 0, PHONE = false;
  const size = () => { W = stick.clientWidth; Hh = stick.clientHeight; PHONE = W < 768; u.setZoom(PHONE ? 0.8 : W < 1280 ? 1.18 : 1); PHONE ? u.resize(W, Hh, 0, Hh * 0.17) : u.resize(W, Hh, W * (W >= 860 ? 0.22 : 0.14)); draw(cur); };
  const draw = p => {
    cur = p; u.set(p); u.render();
    const hv = 1 - rng(p, 0.015, 0.05); hero.style.setProperty('--hero', hv.toFixed(3)); hero.style.setProperty('--hero-v', hv > 0 ? 'visible' : 'hidden');
    document.documentElement.classList.toggle('svh-cta-on', hv > 0.05); // the nav CTA comes back once the hero CTA has faded
    rail.style.setProperty('--rail', rng(p, 0.04, 0.07).toFixed(3));
    const left = Math.min(W * 0.38, 520), rv = PH.real ? rng(p, PH.real[0], PH.real[1]) : 0, keep = 1 - rv;
    if (real) { real.style.opacity = eo(rv).toFixed(3); real.style.visibility = rv > 0 ? 'visible' : 'hidden'; }
    PH.ch.forEach(([a, b], i) => {
      lis[i].style.setProperty('--f', rng(p, a, b).toFixed(3)); lis[i].classList.toggle('on', p >= a && (p < b || i === PH.ch.length - 1));
      const last = i === PH.ch.length - 1, o = rng(p, a, a + 0.02) * (last ? keep : 1 - rng(p, b - 0.02, b)), tx = chs[i].querySelector('.sv-txt');
      tx.style.setProperty('--o', o.toFixed(3)); tx.style.setProperty('--v', o > 0 ? 'visible' : 'hidden');
    });
    labs.forEach(e => {
      const [a, b] = PH.ch[e.ch], last = e.ch === PH.ch.length - 1, f = rng(p, a, b), o = eo(rng(f, e.t, e.t + 0.1)) * (last ? keep : 1 - rng(p, b - 0.02, b));
      e.el.style.setProperty('--o', o.toFixed(3)); e.el.style.setProperty('--v', o > 0 ? 'visible' : 'hidden'); e.g.style.opacity = o.toFixed(3);
      if (o <= 0 || PHONE) { if (PHONE) e.g.style.opacity = 0; return; }
      const pt = u.project(e.a[0], e.a[1], e.a[2]), w = e.el.offsetWidth, h = e.el.offsetHeight;
      let x = e.o[0] >= 0 ? pt.x + e.o[0] : pt.x + e.o[0] - w, y = e.o[1] >= 0 ? pt.y + e.o[1] : pt.y + e.o[1] - h;
      x = Math.max(left, Math.min(W - w - 24, x)); y = Math.max(172, Math.min(Hh - h - 24, y));
      e.el.style.transform = `translate3d(${x.toFixed(1)}px, ${(y + (1 - o) * 12).toFixed(1)}px, 0)`;
      const ex = pt.x < x ? x : pt.x > x + w ? x + w : pt.x, ey = pt.y < y ? y : pt.y > y + h ? y + h : pt.y, [ln, c1, c2] = e.g.children;
      ln.setAttribute('x1', pt.x.toFixed(1)); ln.setAttribute('y1', pt.y.toFixed(1)); ln.setAttribute('x2', ex.toFixed(1)); ln.setAttribute('y2', ey.toFixed(1));
      for (const c of [c1, c2]) { c.setAttribute('cx', pt.x.toFixed(1)); c.setAttribute('cy', pt.y.toFixed(1)); }
    });
  };
  size(); addEventListener('resize', size);
  const st = { p: 0 }, tw = gsap.to(st, { p: 1, ease: 'none', onUpdate: () => draw(st.p), scrollTrigger: { trigger: sec, start: 'top top', end: 'bottom bottom', scrub: 0.6, invalidateOnRefresh: true } });
  requestAnimationFrame(() => sec.classList.add('is-ready'));
  return () => { removeEventListener('resize', size); tw.scrollTrigger?.kill(); tw.kill(); lead.replaceChildren(); u.dispose(); delete window.__con; };
}

function minis() {
  // Real footage loops: play only on screen, and not at all for reduced motion.
  const vs = [...document.querySelectorAll('video.con-vid')]; if (!vs.length) return;
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) { vs.forEach(v => { v.removeAttribute('autoplay'); v.pause(); }); return; }
  const io = new IntersectionObserver(es => es.forEach(e => e.isIntersecting ? e.target.play().catch(() => {}) : e.target.pause()), { rootMargin: '200px 0px' });
  vs.forEach(v => io.observe(v));
}

let stop;
const boot = () => { stop?.(); stop = undefined; start().then(s => { stop = s; }); minis(); };
document.addEventListener('astro:page-load', boot);
document.addEventListener('astro:before-swap', () => { stop?.(); stop = undefined; });
