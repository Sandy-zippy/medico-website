// Labs & Clean Rooms hero (Sandy 8 Dec 9:52 PM IST: Labs must not reuse the Construction 3D unit).
// A section cut through a compounding suite: non-sterile room, gowning, anteroom, sterile clean room, hazardous anteroom
// and hazardous clean room. Air moves: HEPA supply falls through the clean rooms, hoods exhaust through the roof, air leaks
// from the cleanest room outward, and a pressure ladder shows every room's Pa. Ends on a real Medico compounding lab.
// Same API as con-build.js (set, render, resize, project, still, dispose, setZoom). 2D canvas, units in metres, y down.
const cl = t => Math.min(Math.max(t, 0), 1), rng = (t, a, b) => cl((t - a) / (b - a)), eo = t => 1 - (1 - t) ** 3, eio = t => t < 0.5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2;
export const PH = { hero: [0, 0.04], ch: [[0.04, 0.16], [0.16, 0.28], [0.28, 0.4], [0.4, 0.52], [0.52, 0.64], [0.64, 0.76], [0.76, 0.88]], real: [0.9, 0.98] };
const chp = (p, i) => rng(p, PH.ch[i][0], PH.ch[i][1]);

const CEIL = 1.3, FLOOR = 4.0, ROOF = 0.25;
// name, x0, x1, Pa, ISO, kind
const R = [
  ['Non-sterile', 0, 4, -2.5, '', 'ns'], ['Gowning', 4, 7, 5, 'ISO 8', 'st'], ['Anteroom', 7, 10, 12.5, 'ISO 7', 'st'],
  ['Sterile clean room', 10, 15, 20, 'ISO 7', 'st'], ['Hazardous anteroom', 15, 18, -7.5, 'ISO 7', 'hz'], ['Hazardous clean room', 18, 23, -15, 'ISO 7', 'hz'],
];
const DOORS = [[7, 1], [10, 2], [18, 4]]; // wall x, index of the room on the right
const KIND = { ns: '#e9e3f3', st: '#dcebfb', hz: '#fbe7d2' }, EDGE = '#13243b', BLUE = '#2f86d8', AMBER = '#e0861c', GREEN = '#17936a', AIR = '120,190,245';
const FOCUS = [[11.5, 1], [2.2, 1.9], [7, 1.8], [12.5, 1.65], [19.5, 1.65], [11.5, 1], [11.5, 1]]; // x centre, zoom per chapter

export function createBuild(canvas) {
  let FULL = false;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('no 2d');
  let VW = 0, VH = 0, OFF = 0, OFFY = 0, zoom = 1, P = 0, dpr = Math.min(devicePixelRatio || 1, 2), raf = 0, T0 = performance.now(), T = 0, vis = true, phone = false;
  let v = { s: 1, cx: 0, cy: 0, ox: 11.5, oy: 3 }, FR = [0, 0, 0, 0];
  const io = new IntersectionObserver(es => { vis = es[0].isIntersecting; loop(); }); io.observe(canvas);
  const X = x => v.cx + (x - v.ox) * v.s, Y = y => v.cy + (y - v.oy) * v.s;

  function layout() {
    phone = VW < 768;
    let left, right, top, bot;
    if (phone) { left = 10; right = VW - 10; top = 140; bot = VH * 0.6; } else { left = Math.min(VW * 0.38, 520) + 30; right = VW - 30; top = 170; bot = VH - 30; }
    if (FULL) { left = 28; right = VW - 28; top = 28; bot = VH - 28; }
    const sw = 24.4, sh = 8.6, base = Math.min((right - left) / sw, (bot - top) / sh) * (phone ? 1 : Math.min(zoom, 1));
    FR = [left, top, right - left, bot - top];
    // camera: blend between chapter focus points
    let fx = FOCUS[0][0], fz = 1;
    for (let i = 0; i < 7; i++) { const [a, b] = PH.ch[i], k = eio(rng(P, a - 0.03, a + 0.03)); fx += (FOCUS[i][0] - fx) * k; fz += (FOCUS[i][1] - fz) * k; }
    const maxz = phone ? 1 + (fz - 1) * 1.6 : fz;
    v = { s: base * maxz, cx: (left + right) / 2, cy: (top + bot) / 2, ox: fx, oy: 2.9 };
  }

  const ln = (x1, y1, x2, y2) => { ctx.beginPath(); ctx.moveTo(X(x1), Y(y1)); ctx.lineTo(X(x2), Y(y2)); ctx.stroke(); };
  const rect = (x, y, w, h, fill, stroke, lw = 1) => { if (fill) { ctx.fillStyle = fill; ctx.fillRect(X(x), Y(y), w * v.s, h * v.s); } if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = lw; ctx.strokeRect(X(x), Y(y), w * v.s, h * v.s); } };
  const font = (px, w = 600) => { ctx.font = `${w} ${Math.max(7, px)}px Inter, "Helvetica Neue", Arial, sans-serif`; };
  const txt = (s, x, y, px, col, al = 'center', w = 600, a = 1) => { if (a <= 0) return; ctx.globalAlpha = a; font(px, w); ctx.fillStyle = col; ctx.textAlign = al; ctx.textBaseline = 'middle'; ctx.fillText(s, X(x), Y(y)); ctx.globalAlpha = 1; };
  const hepa = (x, w, a = 1) => { if (a <= 0) return; ctx.globalAlpha = a; rect(x, CEIL - 0.22, w, 0.22, '#f4f7fb', EDGE, 1); ctx.strokeStyle = 'rgba(19,36,59,0.5)'; ctx.lineWidth = 0.7; for (let k = x + 0.1; k < x + w; k += 0.12) ln(k, CEIL - 0.2, k, CEIL - 0.02); ctx.globalAlpha = 1; };
  const fract = x => x - Math.floor(x);
  const rnd = i => fract(Math.sin(i * 127.1 + 311.7) * 43758.5453);

  function render() {
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, canvas.width, canvas.height); ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    layout();
    const s = v.s, c = [0, 1, 2, 3, 4, 5, 6].map(i => chp(P, i)), on = phone ? 1 : eo(rng(P, 0.012, 0.045)); canvas.style.opacity = on.toFixed(3);
    const draw0 = eo(rng(c[0], 0, 0.5)), lw = k => Math.max(0.8, s * k);
    ctx.save(); ctx.beginPath(); ctx.rect(FR[0], FR[1] - 60, FR[2] + 30, FR[3] + 100); ctx.clip();

    // rooms: tinted by kind; in the pressure chapter, tint by pressure
    const pr = c[5];
    R.forEach(([n, x0, x1, pa, iso, k], i) => {
      const a = eo(rng(c[0], 0.1 + i * 0.07, 0.35 + i * 0.07)); if (a <= 0) return;
      ctx.globalAlpha = a; rect(x0, CEIL, x1 - x0, FLOOR - CEIL, KIND[k]);
      if (pr > 0) { const q = Math.min(1, Math.abs(pa) / 20) * rng(pr, 0.1 + i * 0.05, 0.4 + i * 0.05); ctx.globalAlpha = a * q * 0.55; rect(x0, CEIL, x1 - x0, FLOOR - CEIL, pa > 0 ? '#5aa7ef' : '#f0a34a'); }
      ctx.globalAlpha = 1;
    });
    // structure: slab, roof, plenum
    ctx.globalAlpha = draw0;
    rect(-0.6, FLOOR, 24.2 * draw0, 0.3, '#2a3a50'); rect(-0.6, -0.05, 24.2 * draw0, ROOF + 0.05, '#2a3a50');
    ctx.strokeStyle = 'rgba(255,255,255,0.18)'; ctx.lineWidth = 0.8; for (let x = -0.4; x < 23.6 * draw0; x += 0.35) { ln(x, FLOOR + 0.3, x + 0.3, FLOOR); }
    ctx.strokeStyle = 'rgba(160,190,220,0.35)'; ctx.setLineDash([4, 4]); ln(-0.6, CEIL, -0.6 + 24.2 * draw0, CEIL); ctx.setLineDash([]);
    ctx.globalAlpha = 1;
    // walls
    ctx.strokeStyle = EDGE === '#13243b' ? '#e9eef5' : EDGE; ctx.lineWidth = lw(0.14);
    [0, 4, 7, 10, 15, 18, 23].forEach((x, i) => { const a = eo(rng(c[0], 0.05 + i * 0.05, 0.3 + i * 0.05)); if (a <= 0) return; ctx.globalAlpha = a; ln(x, ROOF, x, ROOF + (FLOOR - ROOF) * a); ctx.globalAlpha = 1; });
    // doors (gaps shown as a door leaf)
    DOORS.forEach(([x]) => { const a = rng(c[2], 0.1, 0.4); if (a <= 0) return; ctx.globalAlpha = a; rect(x - 0.09, FLOOR - 2.1, 0.18, 2.1, '#8fb3d6'); ctx.globalAlpha = 1; });
    // room names + type chips
    R.forEach(([n, x0, x1, pa, iso, k], i) => {
      const a = rng(c[0], 0.3 + i * 0.07, 0.5 + i * 0.07); const cx = (x0 + x1) / 2;
      txt(n, x0 + 0.18, CEIL - 0.62, s * (x1 - x0 < 3.5 ? 0.19 : 0.21), '#e9eef5', 'left', 700, a);
      if (iso) txt(iso, x0 + 0.18, CEIL + 0.3, s * 0.17, '#43607f', 'left', 700, a * rng(c[3], 0.1, 0.3)); if (false) txt(iso, cx, CEIL + 0.62, s * 0.17, '#43607f', 'center', 600, a * rng(c[3], 0.1, 0.3));
    });
    const tz = rng(c[0], 0.55, 0.9);
    [['Non-sterile', 0, 4, '#8e78c2'], ['Sterile', 4, 15, BLUE], ['Hazardous', 15, 23, AMBER]].forEach(([n, a0, a1, col]) => {
      if (tz <= 0) return; ctx.globalAlpha = tz; ctx.fillStyle = col; ctx.fillRect(X(a0 + 0.1), Y(FLOOR + 0.5), (a1 - a0 - 0.2) * s * eo(tz), Math.max(3, 0.08 * s)); ctx.globalAlpha = 1;
      txt(n.toUpperCase(), a0 + 0.1, FLOOR + 0.85, s * 0.18, col, 'left', 800, tz);
    });
    txt('Pharmacy', -0.3, FLOOR - 0.4, s * 0.18, 'rgba(233,238,245,0.75)', 'right', 600, tz);

    const t = T;
    // 1. non-sterile: containment hood + bench, exhaust up through the roof
    const ns = c[1];
    if (ns > 0) {
      const a = rng(ns, 0, 0.3); ctx.globalAlpha = a;
      rect(0.4, FLOOR - 0.95, 3.2, 0.08, '#c9d3df', EDGE, 1); rect(0.6, FLOOR - 0.87, 3, 0.87, '#eef1f5', EDGE, 1);
      rect(1.6, FLOOR - 1.8, 1.6, 0.85, 'rgba(210,230,250,0.6)', EDGE, 1.2); // hood
      rect(2.2, ROOF, 0.4, FLOOR - 1.8 - ROOF, '#cfd9e5', EDGE, 1); rect(2.05, -0.85, 0.7, 0.85, '#cfd9e5', EDGE, 1); ctx.globalAlpha = 1;
      const fa = rng(ns, 0.3, 0.5);
      for (let i = 0; i < 14; i++) { const f = fract(t * 0.35 + rnd(i)), y = FLOOR - 1.6 - f * (FLOOR - 1.6 + 0.8); ctx.globalAlpha = fa * (1 - f * 0.6); ctx.fillStyle = `rgb(${AIR})`; ctx.beginPath(); ctx.arc(X(2.4 + (rnd(i + 9) - 0.5) * 0.25), Y(y), Math.max(1.2, s * 0.045), 0, 7); ctx.fill(); }
      ctx.globalAlpha = 1;
    }
    // 2. gowning + anteroom fittings: sink, bench, clean line
    const an = c[2];
    if (an > 0) {
      const a = rng(an, 0, 0.3); ctx.globalAlpha = a;
      rect(4.4, FLOOR - 1.0, 1.0, 0.1, '#c9d3df', EDGE, 1); rect(4.5, FLOOR - 0.9, 0.8, 0.9, '#eef1f5', EDGE, 1); // sink
      rect(5.8, FLOOR - 0.5, 0.9, 0.08, '#c9d3df', EDGE, 1); rect(5.9, FLOOR - 0.42, 0.08, 0.42, EDGE); rect(6.52, FLOOR - 0.42, 0.08, 0.42, EDGE); // bench
      rect(7.5, FLOOR - 1.0, 1.6, 0.1, '#c9d3df', EDGE, 1); rect(7.6, FLOOR - 0.9, 1.4, 0.9, '#eef1f5', EDGE, 1); // anteroom sink + counter
      ctx.globalAlpha = 1;
      const cla = rng(an, 0.3, 0.5); if (cla > 0) { ctx.globalAlpha = cla; ctx.strokeStyle = '#d6453b'; ctx.lineWidth = lw(0.06); ctx.setLineDash([6, 4]); ln(5.55, FLOOR - 2.2, 5.55, FLOOR); ctx.setLineDash([]); ctx.globalAlpha = 1; txt('Clean line', 5.55, FLOOR - 2.4, s * 0.17, '#d6453b', 'center', 700, cla); }
      // steps: dots walk from the pharmacy side to the clean room door
      const sa = rng(an, 0.45, 0.7);
      if (sa > 0) for (let i = 0; i < 9; i++) { const x = 4.4 + i * 0.66, f = fract(t * 0.25 - i / 9); ctx.globalAlpha = sa * (0.25 + 0.75 * (1 - f)); ctx.fillStyle = '#13243b'; ctx.beginPath(); ctx.ellipse(X(x), Y(FLOOR - 0.06 - (i % 2) * 0.08), s * 0.09, s * 0.04, 0, 0, 7); ctx.fill(); }
      ctx.globalAlpha = 1;
    }
    // 3. sterile clean room: HEPA supply, ISO 5 hood, laminar air
    const cr = c[3], hz = c[4];
    const HEPAS = [[4.9, 0.9, cr * 0 + an], [8.0, 1.2, an], [10.5, 1.0, cr], [13.6, 1.0, cr], [18.6, 1.0, hz], [15.9, 1.0, hz]];
    HEPAS.forEach(([x, w, g]) => hepa(x, w, rng(g, 0.05, 0.3)));
    if (cr > 0) {
      const a = rng(cr, 0.15, 0.45); ctx.globalAlpha = a;
      rect(11.6, FLOOR - 2.45, 1.9, 0.3, '#f4f7fb', EDGE, 1); // hood HEPA
      rect(11.6, FLOOR - 2.15, 1.9, 1.2, 'rgba(225,240,255,0.55)', EDGE, 1.2); rect(11.5, FLOOR - 0.95, 2.1, 0.1, '#c9d3df', EDGE, 1); rect(11.7, FLOOR - 0.85, 1.7, 0.85, '#eef1f5', EDGE, 1);
      ctx.globalAlpha = 1;
      txt('ISO 5', 12.55, FLOOR - 1.6, s * 0.2, '#1f6fd1', 'center', 800, rng(cr, 0.45, 0.6));
      // return grilles low on the walls
      ctx.globalAlpha = rng(cr, 0.3, 0.5); [[10.05, 0], [14.8, 0], [18.05, 0], [22.8, 0]].forEach(([x]) => { rect(x, FLOOR - 0.55, 0.15, 0.4, '#9fb3c8'); }); ctx.globalAlpha = 1;
    }
    // falling air in every room with HEPA supply
    const fall = (x, w, x0, x1, n, a, seed) => {
      if (a <= 0) return; ctx.fillStyle = `rgb(${AIR})`;
      for (let i = 0; i < n; i++) {
        const f = fract(t * 0.32 + rnd(i + seed)), px0 = x + rnd(i * 3 + seed) * w, y = CEIL + f * (FLOOR - CEIL - 0.1);
        const near = px0 - x0 < x1 - px0 ? x0 + 0.08 : x1 - 0.08, k = Math.max(0, (f - 0.62) / 0.38), px = px0 + (near - px0) * k * k;
        ctx.globalAlpha = a * (0.25 + 0.6 * Math.sin(Math.PI * f)); ctx.beginPath(); ctx.arc(X(px), Y(y), Math.max(1.1, s * 0.04), 0, 7); ctx.fill();
      }
      ctx.globalAlpha = 1;
    };
    fall(4.9, 0.9, 4, 7, 10, rng(an, 0.35, 0.6) * 0.7, 11); fall(8.0, 1.2, 7, 10, 12, rng(an, 0.35, 0.6) * 0.8, 23);
    fall(10.5, 1.0, 10, 15, 16, rng(cr, 0.3, 0.6), 37); fall(13.6, 1.0, 10, 15, 16, rng(cr, 0.3, 0.6), 51);
    // laminar curtain inside the ISO 5 hood
    if (cr > 0.4) { const a = rng(cr, 0.5, 0.75); ctx.strokeStyle = `rgba(${AIR},0.8)`; ctx.lineWidth = Math.max(1, s * 0.025); for (let i = 0; i < 6; i++) { const x = 11.8 + i * 0.3, f = fract(t * 0.6 + i * 0.17); ctx.globalAlpha = a * 0.8; ln(x, FLOOR - 2.1 + f * 0.9, x, FLOOR - 2.1 + f * 0.9 + 0.25); } ctx.globalAlpha = 1; }
    // 4. hazardous: containment cabinet exhausted through the roof
    if (hz > 0) {
      const a = rng(hz, 0.1, 0.4); ctx.globalAlpha = a;
      rect(20.6, FLOOR - 2.45, 1.9, 0.3, '#f4f7fb', EDGE, 1); rect(20.6, FLOOR - 2.15, 1.9, 1.2, 'rgba(255,236,214,0.6)', EDGE, 1.2); rect(20.5, FLOOR - 0.95, 2.1, 0.1, '#c9d3df', EDGE, 1); rect(20.7, FLOOR - 0.85, 1.7, 0.85, '#eef1f5', EDGE, 1);
      rect(21.35, ROOF, 0.4, FLOOR - 2.45 - ROOF, '#e3d6c6', EDGE, 1); rect(21.2, -1.0, 0.7, 1.0, '#e3d6c6', EDGE, 1);
      ctx.globalAlpha = 1;
      txt('Exhaust outside', 21.55, -1.3, s * 0.18, AMBER, 'center', 800, rng(hz, 0.4, 0.6));
      fall(18.6, 1.0, 18, 23, 12, rng(hz, 0.3, 0.55) * 0.9, 71); fall(15.9, 1.0, 15, 18, 10, rng(hz, 0.3, 0.55) * 0.7, 83);
      const ea = rng(hz, 0.35, 0.6); ctx.fillStyle = `rgb(240,163,74)`;
      for (let i = 0; i < 14; i++) { const f = fract(t * 0.45 + rnd(i + 99)), y = FLOOR - 2.45 - f * (FLOOR - 2.45 + 1.0); ctx.globalAlpha = ea * (1 - f * 0.5); ctx.beginPath(); ctx.arc(X(21.55 + (rnd(i + 5) - 0.5) * 0.22), Y(y), Math.max(1.2, s * 0.045), 0, 7); ctx.fill(); }
      ctx.globalAlpha = 1;
    }
    // door leaks: air always moves from the higher-pressure room to the lower one
    const leak = Math.max(rng(c[2], 0.5, 0.8) * (1 - rng(c[3], 0.8, 1) * 0.3), rng(pr, 0, 0.3));
    if (leak > 0) DOORS.forEach(([x, ri]) => {
      const dir = R[ri][3] > R[ri - 1][3] ? -1 : 1; ctx.strokeStyle = R[ri][5] === 'hz' ? AMBER : BLUE; ctx.lineWidth = Math.max(1.4, s * 0.05);
      for (let i = 0; i < 3; i++) { const f = fract(t * 0.7 + i / 3), xx = x + dir * (f * 1.1 - 0.4), yy = FLOOR - 0.25 - i * 0.55; ctx.globalAlpha = leak * Math.sin(Math.PI * f); ctx.beginPath(); ctx.moveTo(X(xx - dir * 0.12), Y(yy - 0.1)); ctx.lineTo(X(xx), Y(yy)); ctx.lineTo(X(xx - dir * 0.12), Y(yy + 0.1)); ctx.stroke(); }
      ctx.globalAlpha = 1;
    });
    // 5. pressure: gauges above each room + ladder
    if (pr > 0) {
      R.forEach(([n, x0, x1, pa, iso, k], i) => {
        const a = rng(pr, 0.05 + i * 0.06, 0.25 + i * 0.06); if (a <= 0) return; const cx = x0 + 0.62, cy = CEIL + 0.95, r = 0.34;
        ctx.globalAlpha = a; ctx.fillStyle = '#ffffff'; ctx.strokeStyle = EDGE; ctx.lineWidth = 1.2; ctx.beginPath(); ctx.arc(X(cx), Y(cy), r * s, 0, 7); ctx.fill(); ctx.stroke();
        const val = pa * eo(rng(pr, 0.1 + i * 0.06, 0.45 + i * 0.06)), ang = -Math.PI / 2 + (val / 25) * (Math.PI * 0.75);
        ctx.strokeStyle = pa > 0 ? BLUE : AMBER; ctx.lineWidth = Math.max(1.6, s * 0.05); ctx.beginPath(); ctx.moveTo(X(cx), Y(cy)); ctx.lineTo(X(cx) + Math.cos(ang) * r * s * 0.8, Y(cy) + Math.sin(ang) * r * s * 0.8); ctx.stroke();
        ctx.globalAlpha = 1; txt(`${val > 0 ? '+' : ''}${(Math.round(val * 2) / 2).toFixed(1).replace('.0', '')} Pa`, cx, cy + r + 0.22, s * 0.2, pa > 0 ? '#1f6fd1' : '#b96a10', 'center', 800, a);
      });
      // ladder under the floor: bars up for positive, down for negative
      const base = FLOOR + 2.4, la = rng(pr, 0.2, 0.4);
      ctx.globalAlpha = la * 0.6; ctx.strokeStyle = 'rgba(233,238,245,0.5)'; ctx.lineWidth = 1; ln(-0.2, base, 23.2, base); ctx.globalAlpha = 1;
      txt('0 Pa', -0.35, base, s * 0.17, 'rgba(233,238,245,0.7)', 'right', 600, la);
      R.forEach(([n, x0, x1, pa], i) => { const g = eo(rng(pr, 0.3 + i * 0.05, 0.6 + i * 0.05)); if (g <= 0) return; const h = -pa / 20 * 1.0 * g; ctx.fillStyle = pa > 0 ? BLUE : AMBER; ctx.globalAlpha = 0.9; ctx.fillRect(X(x0 + 0.5), Y(Math.min(base, base + h)), (x1 - x0 - 1) * s, Math.abs(h) * s); ctx.globalAlpha = 1; });
    }
    // 6. certification: a tick on every room and hood
    const ce = c[6];
    if (ce > 0) {
      const tick = (x, y, a, label) => { if (a <= 0) return; const k = 1 + 0.5 * (1 - eo(a)); ctx.save(); ctx.translate(X(x), Y(y)); ctx.scale(k, k); ctx.globalAlpha = a; ctx.fillStyle = GREEN; ctx.beginPath(); ctx.arc(0, 0, s * 0.26, 0, 7); ctx.fill(); ctx.strokeStyle = '#fff'; ctx.lineWidth = Math.max(1.6, s * 0.06); ctx.beginPath(); ctx.moveTo(-s * 0.11, 0); ctx.lineTo(-s * 0.03, s * 0.09); ctx.lineTo(s * 0.13, -s * 0.09); ctx.stroke(); ctx.restore(); if (label) txt(label, x, y + 0.48, s * 0.16, '#0f7a57', 'center', 800, a); };
      R.forEach(([n, x0, x1, pa, iso], i) => tick((x0 + x1) / 2, FLOOR - 2.55 + (i === 3 || i === 5 ? -0.3 : 0), rng(ce, 0.08 + i * 0.08, 0.2 + i * 0.08), iso ? `${iso} tested` : 'Air tested'));
      tick(12.55, FLOOR - 1.15, rng(ce, 0.6, 0.72), 'Hood certified'); tick(21.55, FLOOR - 1.15, rng(ce, 0.66, 0.78), 'Cabinet certified');
    }
    ctx.restore();
  }

  function loop() {
    cancelAnimationFrame(raf);
    if (!(vis && P > 0.15 && P < 0.9)) return;
    raf = requestAnimationFrame(now => { T = (now - T0) / 1000; render(); loop(); });
  }
  function set(p) { P = p; loop(); }
  function resize(w, h, off = 0, offY = 0) { VW = w; VH = h; OFF = off; OFFY = offY; canvas.width = Math.round(w * dpr); canvas.height = Math.round(h * dpr); }
  function project(x, y) { layout(); return { x: X(x), y: Y(y), front: true }; }
  function still(p, w, h, z = 0.85) { FULL = true; const keep = [VW, VH, OFF, OFFY, dpr, zoom, T]; dpr = 1; zoom = z; T = 1.3; resize(w, h); P = p; render(); const u = canvas.toDataURL('image/png'); FULL = false; [VW, VH, OFF, OFFY, dpr, zoom, T] = keep; resize(VW, VH, OFF, OFFY); return u; }
  function dispose() { cancelAnimationFrame(raf); io.disconnect(); }
  return { set, render, resize, project, still, dispose, setZoom: z => { zoom = z; } };
}
