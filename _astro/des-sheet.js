// Design page hero (Sandy 8 Dec 9:52 PM IST: Design must not reuse the Construction 3D unit).
// A drawing sheet that draws itself as you scroll: site survey -> space plan -> floor plan -> finishes -> engineering
// -> issued for permit -> walk-through, then the page fades to a real finished clinic.
// Same API as con-build.js (set, render, resize, project, still, dispose, setZoom) so con-scroll.js drives it unchanged.
// 2D canvas, plan units in metres: the unit is 20 m x 12 m, storefront along the bottom edge.
const cl = t => Math.min(Math.max(t, 0), 1), rng = (t, a, b) => cl((t - a) / (b - a)), eo = t => 1 - (1 - t) ** 3, eio = t => t < 0.5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2;
export const PH = { hero: [0, 0.04], ch: [[0.04, 0.16], [0.16, 0.28], [0.28, 0.4], [0.4, 0.52], [0.52, 0.64], [0.64, 0.76], [0.76, 0.9]], real: [0.91, 0.98] };
const chp = (p, i) => rng(p, PH.ch[i][0], PH.ch[i][1]);

const INK = '#13243b', PAPER = '#f8f7f2', GRID = 'rgba(31,111,209,0.07)', BLUE = '#1f6fd1', RED = '#c8372d', GREEN = '#17936a', ORANGE = '#de8318', MECH = '#2f86d8', WOOD = '#d9b98c';
const SHEETS = ['A-001  Site survey', 'A-101  Space plan', 'A-201  Floor plan', 'ID-101  Finish and lighting plan', 'M/E/P-101  Engineering coordination', 'A-201  Issued for permit', 'A-901  Walk-through'];
const ROOMS = [ // name, x, y, w, h, tint
  ['Exam 1', 0, 0, 4, 4.5, '#dbe8f7'], ['Exam 2', 4, 0, 4, 4.5, '#dbe8f7'], ['Exam 3', 8, 0, 4, 4.5, '#dbe8f7'], ['Exam 4', 12, 0, 4, 4.5, '#dbe8f7'],
  ['Staff', 16, 0, 4, 4.5, '#e6efdc'], ['Corridor', 0, 4.5, 20, 2, '#eef0f3'], ['WC', 0, 6.5, 3, 3.5, '#e9e3f3'],
  ['Procedure', 3, 6.5, 5, 5.5, '#f6e3dc'], ['Reception', 8, 6.5, 4, 5.5, '#f7ecd6'], ['Waiting', 12, 6.5, 8, 5.5, '#f7ecd6'],
];
// partition walls: [x1,y1,x2,y2]; gaps are left for doors
const WALLS = [
  [0, 4.5, 2.7, 4.5], [3.6, 4.5, 6.7, 4.5], [7.6, 4.5, 10.7, 4.5], [11.6, 4.5, 14.7, 4.5], [15.6, 4.5, 16.7, 4.5], [17.6, 4.5, 20, 4.5],
  [4, 0, 4, 4.5], [8, 0, 8, 4.5], [12, 0, 12, 4.5], [16, 0, 16, 4.5],
  [0, 6.5, 0.4, 6.5], [1.3, 6.5, 3.6, 6.5], [4.5, 6.5, 8, 6.5], [3, 6.5, 3, 10], [0, 10, 3, 10], [8, 6.5, 8, 12],
];
const DOORS = [[2.7, 4.5, 0.9, -1], [6.7, 4.5, 0.9, -1], [10.7, 4.5, 0.9, -1], [14.7, 4.5, 0.9, -1], [16.7, 4.5, 0.9, -1], [0.4, 6.5, 0.9, 1], [3.6, 6.5, 0.9, 1]]; // x, y, width, swing (+down/-up)
const FLOW = [[15.8, 12.4], [15.4, 10], [11.2, 8.6], [10.2, 5.5], [6.2, 5.5], [6.2, 2.6]];

export function createBuild(canvas) {
  let FULL = false;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('no 2d');
  let VW = 0, VH = 0, OFF = 0, OFFY = 0, zoom = 1, P = 0, dpr = Math.min(devicePixelRatio || 1, 2), view = { s: 1, cx: 0, cy: 0, ox: 10, oy: 6 }, raf = 0, T = 0, vis = true, phone = false;
  const io = new IntersectionObserver(es => { vis = es[0].isIntersecting; loop(); }); io.observe(canvas);

  const X = x => view.cx + (x - view.ox) * view.s, Y = y => view.cy + (y - view.oy) * view.s;
  let FR = [0, 0, 0, 0]; // the sheet's frame on screen (fixed while the walk-through zooms inside it)
  function layout() {
    phone = VW < 768;
    const L = phone ? [-0.9, -1.2, 21.8, 16.4] : [-1.2, -1.6, 27.8, 15.4];
    const sw = L[2] - L[0], sh = L[3] - L[1], ox = (L[0] + L[2]) / 2, oy = (L[1] + L[3]) / 2;
    let left, right, top, bot;
    if (phone) { left = 12; right = VW - 12; top = 150; bot = VH * 0.62; }
    else { left = Math.min(VW * 0.38, 520) + 36; right = VW - 36; top = 168; bot = VH - 28; }
    if (FULL) { left = 28; right = VW - 28; top = 28; bot = VH - 28; }
    const s = Math.min((right - left) / sw, (bot - top) / sh) * (phone ? 1 : Math.min(zoom, 1));
    const cx = (left + right) / 2, cy = phone ? top + sh * s / 2 : (top + bot) / 2;
    FR = [cx - sw * s / 2, cy - sh * s / 2, sw * s, sh * s];
    const w = eio(chp(P, 6));
    view = { s: s * (1 + 1.25 * w), cx, cy, ox: ox + (13.4 - ox) * w, oy: oy + (8.6 - oy) * w };
  }

  // drawing helpers -------------------------------------------------------
  const ln = (x1, y1, x2, y2, t = 1) => { if (t <= 0) return; ctx.beginPath(); ctx.moveTo(X(x1), Y(y1)); ctx.lineTo(X(x1 + (x2 - x1) * t), Y(y1 + (y2 - y1) * t)); ctx.stroke(); };
  const poly = (pts, t = 1, close = false) => {
    if (t <= 0) return; const P2 = close ? [...pts, pts[0]] : pts; let L = 0; const seg = [];
    for (let i = 1; i < P2.length; i++) { const d = Math.hypot(P2[i][0] - P2[i - 1][0], P2[i][1] - P2[i - 1][1]); seg.push(d); L += d; }
    let left = L * cl(t); ctx.beginPath(); ctx.moveTo(X(P2[0][0]), Y(P2[0][1]));
    for (let i = 1; i < P2.length && left > 0; i++) { const f = Math.min(1, left / seg[i - 1]); ctx.lineTo(X(P2[i - 1][0] + (P2[i][0] - P2[i - 1][0]) * f), Y(P2[i - 1][1] + (P2[i][1] - P2[i - 1][1]) * f)); left -= seg[i - 1]; }
    ctx.stroke();
  };
  const font = (px, w = 600) => { ctx.font = `${w} ${Math.max(7, px)}px Inter, "Helvetica Neue", Arial, sans-serif`; };
  const txt = (s, x, y, px, col = INK, al = 'center', w = 600, a = 1) => { if (a <= 0) return; ctx.globalAlpha = a; font(px, w); ctx.fillStyle = col; ctx.textAlign = al; ctx.textBaseline = 'middle'; ctx.fillText(s, X(x), Y(y)); ctx.globalAlpha = 1; };
  const stg = (t, i, n, span = 0.5) => cl((t - (i / Math.max(n, 1)) * (1 - span)) / span); // staggered sub-progress

  function render() {
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, canvas.width, canvas.height); ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    layout();
    const s = view.s, lw = k => Math.max(0.6, s * k);
    const c = [0, 1, 2, 3, 4, 5, 6].map(i => chp(P, i)), on = phone ? 1 : eo(rng(P, 0.012, 0.045)); canvas.style.opacity = on.toFixed(3);
    const L = phone ? [-0.9, -1.2, 21.8, 16.4] : [-1.2, -1.6, 27.8, 15.4]; // sheet x0,y0,x1,y1
    // paper + shadow
    ctx.save(); ctx.shadowColor = 'rgba(0,0,0,0.45)'; ctx.shadowBlur = 40; ctx.shadowOffsetY = 18;
    ctx.fillStyle = PAPER; ctx.fillRect(...FR); ctx.restore();
    ctx.save(); ctx.beginPath(); ctx.rect(...FR); ctx.clip();
    // paper grid
    ctx.strokeStyle = GRID; ctx.lineWidth = 1;
    for (let x = Math.ceil(L[0]); x <= L[2]; x++) ln(x, L[1], x, L[3]);
    for (let y = Math.ceil(L[1]); y <= L[3]; y++) ln(L[0], y, L[2], y);
    // border + title block
    ctx.strokeStyle = INK; ctx.lineWidth = lw(0.05); ctx.strokeRect(X(L[0] + 0.35), Y(L[1] + 0.35), (L[2] - L[0] - 0.7) * s, (L[3] - L[1] - 0.7) * s);
    const tb = phone ? [L[0] + 0.35, 14.4, L[2] - 0.35, L[3] - 0.35] : [22.2, L[1] + 0.35, L[2] - 0.35, L[3] - 0.35];
    ln(phone ? tb[0] : tb[0], phone ? tb[1] : tb[1], phone ? tb[2] : tb[0], phone ? tb[1] : tb[3]);
    const chIdx = Math.max(0, c.findLastIndex((v, i) => P >= PH.ch[i][0]));
    if (phone) {
      txt('MEDICO', tb[0] + 0.5, (tb[1] + tb[3]) / 2, s * 0.62, BLUE, 'left', 800);
      txt(SHEETS[chIdx], tb[2] - 0.5, (tb[1] + tb[3]) / 2, s * 0.5, INK, 'right', 600);
    } else {
      const mx = (tb[0] + tb[2]) / 2;
      txt('MEDICO', mx, tb[1] + 1.1, s * 0.75, BLUE, 'center', 800); txt('Design-Build', mx, tb[1] + 1.9, s * 0.36, INK, 'center', 500);
      ctx.lineWidth = lw(0.025); ln(tb[0], tb[1] + 2.7, tb[2], tb[1] + 2.7);
      txt('PROJECT', tb[0] + 0.35, tb[1] + 3.3, s * 0.26, '#6b7787', 'left', 600); txt('Medical clinic', tb[0] + 0.35, tb[1] + 3.95, s * 0.4, INK, 'left', 700);
      txt('Tenant improvement, 240 m²', tb[0] + 0.35, tb[1] + 4.6, s * 0.3, INK, 'left', 500);
      ln(tb[0], tb[1] + 5.3, tb[2], tb[1] + 5.3);
      // finish schedule swatches (interior design)
      txt('FINISHES', tb[0] + 0.35, tb[1] + 5.9, s * 0.26, '#6b7787', 'left', 600);
      [['#e4e1d8', 'Sheet vinyl'], ['#c69c6d', 'Wood-look plank'], ['#f2f1ee', 'Quartz counter'], ['#2c5d8f', 'Feature wall']].forEach(([col, n], i) => {
        const a = stg(c[3], i, 4, 0.4); if (a <= 0) return; ctx.globalAlpha = a; ctx.fillStyle = col; ctx.fillRect(X(tb[0] + 0.35), Y(tb[1] + 6.4 + i * 0.9), 0.65 * s, 0.65 * s);
        ctx.strokeStyle = INK; ctx.lineWidth = 0.6; ctx.strokeRect(X(tb[0] + 0.35), Y(tb[1] + 6.4 + i * 0.9), 0.65 * s, 0.65 * s); ctx.globalAlpha = 1;
        txt(n, tb[0] + 1.25, tb[1] + 6.73 + i * 0.9, s * 0.3, INK, 'left', 500, a);
      });
      ctx.strokeStyle = INK; ctx.lineWidth = lw(0.025); ln(tb[0], tb[1] + 10.2, tb[2], tb[1] + 10.2);
      txt('CODE', tb[0] + 0.35, tb[1] + 10.8, s * 0.26, '#6b7787', 'left', 600);
      txt('BC Building Code', tb[0] + 0.35, tb[1] + 11.4, s * 0.32, INK, 'left', 500, rng(P, 0.06, 0.1));
      txt('CSA Z8000', tb[0] + 0.35, tb[1] + 12.0, s * 0.32, INK, 'left', 700, rng(c[5], 0.55, 0.7));
      ln(tb[0], tb[3] - 2.6, tb[2], tb[3] - 2.6);
      txt('SHEET', tb[0] + 0.35, tb[3] - 2.0, s * 0.26, '#6b7787', 'left', 600);
      const [no, ...nm] = SHEETS[chIdx].split('  ');
      txt(no, tb[0] + 0.35, tb[3] - 1.25, s * 0.62, INK, 'left', 800); txt(nm.join(' '), tb[0] + 0.35, tb[3] - 0.6, s * 0.3, INK, 'left', 500);
    }

    // 1. site survey: existing shell, storefront, dimensions, existing services
    const sh = c[0];
    ctx.strokeStyle = INK; ctx.lineWidth = lw(0.16); ctx.lineCap = 'square';
    poly([[0, 12], [0, 0], [20, 0], [20, 12]], eo(rng(sh, 0, 0.45)));
    ctx.lineWidth = lw(0.05); const g = eo(rng(sh, 0.3, 0.6));
    ln(0, 11.85, 20 * g, 11.85); ln(0, 12.15, 20 * g, 12.15);
    for (let x = 0; x <= 20 * g + 0.01; x += 2.5) ln(x, 11.85, x, 12.15);
    // dimensions
    const dm = rng(sh, 0.45, 0.75); ctx.lineWidth = lw(0.02); ctx.strokeStyle = BLUE;
    if (dm > 0) {
      ctx.globalAlpha = dm; ln(0, -0.8, 20, -0.8); ln(-0.8, 0, -0.8, 12); [[0, -0.8], [20, -0.8]].forEach(([x, y]) => ln(x - 0.2, y + 0.2, x + 0.2, y - 0.2)); [[-0.8, 0], [-0.8, 12]].forEach(([x, y]) => ln(x - 0.2, y + 0.2, x + 0.2, y - 0.2)); ctx.globalAlpha = 1;
      txt('20 000', 10, -1.15, s * 0.34, BLUE, 'center', 700, dm);
      ctx.save(); ctx.translate(X(-1.15), Y(6)); ctx.rotate(-Math.PI / 2); font(s * 0.34, 700); ctx.fillStyle = BLUE; ctx.globalAlpha = dm; ctx.textAlign = 'center'; ctx.fillText('12 000', 0, 0); ctx.restore(); ctx.globalAlpha = 1;
    }
    const ex = rng(sh, 0.6, 0.9);
    if (ex > 0 && c[2] < 0.5) {
      const a = ex * (1 - rng(c[2], 0.2, 0.5)); ctx.globalAlpha = a; ctx.strokeStyle = RED; ctx.lineWidth = lw(0.04); ctx.setLineDash([s * 0.15, s * 0.1]);
      ctx.beginPath(); ctx.arc(X(1.2), Y(1.2), s * 0.35, 0, 7); ctx.stroke(); ctx.strokeRect(X(18.6), Y(0.4), s * 1, s * 0.5); ctx.setLineDash([]); ctx.globalAlpha = 1;
      txt('Existing drain', 1.8, 1.25, s * 0.3, RED, 'left', 600, a); txt('Electrical panel', 18.4, 1.35, s * 0.3, RED, 'right', 600, a);
      txt('EXISTING SHELL', 10, 6, s * 0.55, 'rgba(19,36,59,0.28)', 'center', 800, a * (1 - c[1]));
    }
    txt('Storefront', 10, 12.65, s * 0.32, INK, 'center', 600, rng(sh, 0.5, 0.8));
    // north arrow
    const na = rng(sh, 0.7, 1); if (na > 0) { ctx.globalAlpha = na; ctx.fillStyle = INK; ctx.beginPath(); ctx.moveTo(X(phone ? 20.9 : 21.2), Y(-0.9)); ctx.lineTo(X(phone ? 20.6 : 20.9), Y(0.2)); ctx.lineTo(X(phone ? 21.2 : 21.5), Y(0.2)); ctx.fill(); ctx.globalAlpha = 1; txt('N', phone ? 20.9 : 21.2, 0.75, s * 0.34, INK, 'center', 800, na); }

    // 2. space plan: room bubbles + patient flow
    const sp = c[1], wl = c[2];
    ROOMS.forEach(([n, x, y, w, h, tint], i) => {
      const a = eo(stg(sp, i, ROOMS.length, 0.35)); if (a <= 0) return;
      const ins = 0.25 * (1 - wl) + 0.05, r = s * 0.5 * (1 - wl);
      ctx.globalAlpha = a * (n === 'Corridor' ? 0.8 : 1); ctx.fillStyle = tint;
      ctx.beginPath(); ctx.roundRect(X(x + ins), Y(y + ins), (w - 2 * ins) * s, (h - 2 * ins) * s, Math.max(0, r)); ctx.fill(); ctx.globalAlpha = 1;
      const ty = n === 'Waiting' ? y + h / 2 + 0.6 : n === 'Reception' ? y + h - 1.2 : y + h / 2 + (n.startsWith('Exam') ? 0.6 : 0);
      txt(n, x + w / 2, ty, s * 0.36, INK, 'center', 700, a);
      if (wl > 0.5 && n !== 'Corridor') txt(String(101 + i), x + w / 2, ty + 0.5, s * 0.26, '#6b7787', 'center', 600, rng(wl, 0.5, 0.8));
    });
    if (sp > 0.45) {
      const fa = rng(sp, 0.45, 0.8) * (1 - rng(c[3], 0, 0.3));
      if (fa > 0) {
        ctx.globalAlpha = fa; ctx.strokeStyle = BLUE; ctx.lineWidth = lw(0.09); ctx.setLineDash([s * 0.28, s * 0.2]); ctx.lineDashOffset = -T * s * 0.03;
        poly(FLOW, rng(sp, 0.45, 0.8)); ctx.setLineDash([]); ctx.globalAlpha = 1;
        const e = FLOW[FLOW.length - 1]; if (rng(sp, 0.75, 0.8) > 0) { ctx.fillStyle = BLUE; ctx.beginPath(); ctx.arc(X(e[0]), Y(e[1]), s * 0.18, 0, 7); ctx.fill(); }
        txt('Patient flow', 13.4, 9.9, s * 0.3, BLUE, 'left', 700, fa * rng(sp, 0.55, 0.7));
      }
    }

    // 3. floor plan: partition walls, doors, entry
    ctx.strokeStyle = INK; ctx.lineCap = 'butt';
    WALLS.forEach(([x1, y1, x2, y2], i) => { ctx.lineWidth = lw(0.12); ln(x1, y1, x2, y2, eo(stg(wl, i, WALLS.length, 0.3))); });
    DOORS.forEach(([x, y, w, d], i) => {
      const a = rng(wl, 0.55 + i * 0.04, 0.7 + i * 0.04); if (a <= 0) return;
      ctx.globalAlpha = a; ctx.lineWidth = lw(0.03); ln(x, y, x, y + d * w);
      ctx.beginPath(); d < 0 ? ctx.arc(X(x), Y(y), w * s, -Math.PI / 2, 0) : ctx.arc(X(x), Y(y), w * s, 0, Math.PI / 2); ctx.stroke(); ctx.globalAlpha = 1;
    });
    const en = rng(wl, 0.7, 0.9); if (en > 0) { ctx.globalAlpha = en; ctx.fillStyle = PAPER; ctx.fillRect(X(15.1), Y(11.8), 1.4 * s, 0.4 * s); ctx.strokeStyle = INK; ctx.lineWidth = lw(0.03); ctx.beginPath(); ctx.arc(X(15.1), Y(12), 1.4 * s, -Math.PI / 2, 0); ctx.stroke(); ctx.globalAlpha = 1; txt('Entry', 15.8, 12.65, s * 0.32, INK, 'center', 700, en); }

    // 4. interior: floor finishes, millwork, lighting
    const id = c[3];
    if (id > 0) {
      ctx.save(); ctx.lineWidth = 0.6;
      ROOMS.forEach(([n, x, y, w, h], i) => {
        const a = stg(id, i, ROOMS.length, 0.4) * 0.9; if (a <= 0 || n === 'Corridor') return;
        ctx.save(); ctx.beginPath(); ctx.rect(X(x + 0.1), Y(y + 0.1), (w - 0.2) * s, (h - 0.2) * s); ctx.clip(); ctx.globalAlpha = a * 0.55;
        if (n === 'Waiting' || n === 'Reception' || n === 'Staff') { ctx.strokeStyle = '#b48a57'; for (let yy = y; yy < y + h; yy += 0.45) ln(x, yy, x + w, yy); for (let yy = y, k = 0; yy < y + h; yy += 0.45, k++) for (let xx = x + (k % 2) * 0.9; xx < x + w; xx += 1.8) ln(xx, yy, xx, yy + 0.45); }
        else { ctx.strokeStyle = '#8aa1bd'; for (let d = -h; d < w; d += 0.5) ln(x + d, y + h, x + d + h, y); }
        ctx.restore();
      });
      // millwork
      ctx.fillStyle = WOOD; ctx.strokeStyle = INK; ctx.lineWidth = lw(0.03);
      const mw = [[0.2, 0.2, 2.6, 0.6], [4.2, 0.2, 2.6, 0.6], [8.2, 0.2, 2.6, 0.6], [12.2, 0.2, 2.6, 0.6], [16.2, 0.2, 3.6, 0.65], [3.2, 6.7, 3, 0.6]];
      mw.forEach(([x, y, w, h], i) => { const a = rng(id, 0.25 + i * 0.05, 0.4 + i * 0.05); if (a <= 0) return; ctx.globalAlpha = a; ctx.fillRect(X(x), Y(y), w * s * eo(a), h * s); ctx.strokeRect(X(x), Y(y), w * s * eo(a), h * s); ctx.globalAlpha = 1; });
      const rd = rng(id, 0.45, 0.7); if (rd > 0) { ctx.globalAlpha = rd; ctx.beginPath(); ctx.moveTo(X(8.6), Y(7.4)); ctx.lineTo(X(11.4), Y(7.4)); ctx.lineTo(X(11.4), Y(9.6)); ctx.lineTo(X(10.8), Y(9.6)); ctx.lineTo(X(10.8), Y(8)); ctx.lineTo(X(8.6), Y(8)); ctx.closePath(); ctx.fill(); ctx.stroke(); ctx.globalAlpha = 1; }
      // lights
      const LT = []; ROOMS.forEach(([n, x, y, w, h]) => { if (n === 'Corridor') { for (let k = 0; k < 5; k++) LT.push([2 + k * 4, 5.5]); return; } const nx = w > 5 ? 2 : 1, ny = h > 5 ? 2 : 1; for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) LT.push([x + w * (i + 1) / (nx + 1), y + h * (j + 1) / (ny + 1) - (n.startsWith('Exam') ? 0.4 : 0)]); });
      LT.forEach(([x, y], i) => { const a = rng(id, 0.55 + (i / LT.length) * 0.3, 0.62 + (i / LT.length) * 0.3); if (a <= 0) return; ctx.globalAlpha = a; ctx.fillStyle = 'rgba(255,214,102,0.55)'; ctx.beginPath(); ctx.arc(X(x), Y(y), s * 0.55 * eo(a), 0, 7); ctx.fill(); ctx.fillStyle = PAPER; ctx.strokeStyle = INK; ctx.lineWidth = 0.8; ctx.fillRect(X(x - 0.3), Y(y - 0.15), 0.6 * s, 0.3 * s); ctx.strokeRect(X(x - 0.3), Y(y - 0.15), 0.6 * s, 0.3 * s); ctx.globalAlpha = 1; });
      ctx.restore();
    }

    // 5. engineering: plumbing, electrical, mechanical
    const en5 = c[4];
    if (en5 > 0) {
      const fade = 1 - rng(c[6], 0, 0.4);
      ctx.save(); ctx.globalAlpha = fade; ctx.lineCap = 'round';
      ctx.strokeStyle = MECH; ctx.lineWidth = lw(0.32); ctx.globalAlpha = 0.35 * fade; poly([[0.6, 5.5], [19.4, 5.5]], eo(rng(en5, 0.0, 0.35)));
      ctx.lineWidth = lw(0.16); [2, 6, 10, 14, 18].forEach((x, i) => { poly([[x, 5.5], [x, 2.2]], eo(rng(en5, 0.2 + i * 0.04, 0.4 + i * 0.04))); poly([[x, 5.5], [x, 8.5]], eo(rng(en5, 0.3 + i * 0.04, 0.5 + i * 0.04))); });
      ctx.globalAlpha = fade; ctx.strokeStyle = MECH; ctx.lineWidth = 1;
      [2, 6, 10, 14, 18].forEach((x, i) => [[x, 2.2], [x, 8.5]].forEach(([dx, dy], k) => { const a = rng(en5, 0.4 + i * 0.04 + k * 0.03, 0.5 + i * 0.04 + k * 0.03); if (a <= 0) return; ctx.globalAlpha = a * fade; const q = 0.3 * s; ctx.strokeRect(X(dx) - q, Y(dy) - q, 2 * q, 2 * q); ln(dx - 0.3, dy - 0.3, dx + 0.3, dy + 0.3); ln(dx - 0.3, dy + 0.3, dx + 0.3, dy - 0.3); }));
      ctx.globalAlpha = fade; ctx.strokeStyle = GREEN; ctx.lineWidth = lw(0.07);
      poly([[1.2, 1.2], [1.2, 0.9], [15.4, 0.9]], eo(rng(en5, 0.15, 0.55))); [1.5, 5.5, 9.5, 13.5].forEach((x, i) => { const a = rng(en5, 0.35 + i * 0.06, 0.45 + i * 0.06); if (a > 0) { ctx.globalAlpha = a * fade; ctx.fillStyle = GREEN; ctx.beginPath(); ctx.arc(X(x), Y(0.5), s * 0.16, 0, 7); ctx.fill(); } });
      ctx.globalAlpha = fade; poly([[1.2, 1.2], [1.2, 8.2]], eo(rng(en5, 0.3, 0.6)));
      ctx.strokeStyle = ORANGE; ctx.lineWidth = lw(0.05); ctx.setLineDash([s * 0.25, s * 0.15]);
      poly([[19.1, 0.65], [19.1, 3.6], [0.5, 3.6]], eo(rng(en5, 0.35, 0.8))); poly([[19.1, 3.6], [19.1, 11.2], [8.6, 11.2]], eo(rng(en5, 0.45, 0.85))); ctx.setLineDash([]);
      [[3, 3.6], [7, 3.6], [11, 3.6], [15, 3.6], [19.1, 7], [13, 11.2], [9.5, 11.2]].forEach(([x, y], i) => { const a = rng(en5, 0.55 + i * 0.04, 0.62 + i * 0.04); if (a <= 0) return; ctx.globalAlpha = a * fade; ctx.fillStyle = ORANGE; ctx.beginPath(); ctx.arc(X(x), Y(y), s * 0.13, 0, 7); ctx.fill(); });
      ctx.restore();
      const kx = phone ? 0.3 : 0.3, ky = phone ? 13.35 : 13.2, ka = rng(en5, 0.3, 0.6) * fade;
      [['Mechanical', MECH], ['Plumbing', GREEN], ['Electrical', ORANGE]].forEach(([n, col], i) => { if (ka <= 0) return; ctx.globalAlpha = ka; ctx.fillStyle = col; ctx.fillRect(X(kx + i * 4.2), Y(ky - 0.12), 0.7 * s, 0.24 * s); ctx.globalAlpha = 1; txt(n, kx + 0.95 + i * 4.2, ky, s * 0.3, INK, 'left', 700, ka); });
    }

    // 6. permit: stamp, approval
    const pm = c[5];
    if (pm > 0) {
      const a1 = rng(pm, 0.1, 0.3), k = 1 + 0.6 * (1 - eo(a1));
      ctx.save(); ctx.translate(X(phone ? 10 : 13.6), Y(phone ? 3.2 : 3.4)); ctx.rotate(-0.12); ctx.scale(k, k); ctx.globalAlpha = a1 * 0.9;
      ctx.strokeStyle = RED; ctx.lineWidth = Math.max(1.5, s * 0.09); const w = 7.4 * s, h = 1.7 * s; ctx.strokeRect(-w / 2, -h / 2, w, h); ctx.lineWidth = Math.max(0.8, s * 0.03); ctx.strokeRect(-w / 2 + 0.15 * s, -h / 2 + 0.15 * s, w - 0.3 * s, h - 0.3 * s);
      font(s * 0.62, 800); ctx.fillStyle = RED; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('ISSUED FOR PERMIT', 0, -s * 0.12); font(s * 0.3, 600); ctx.fillText('City review set', 0, s * 0.48); ctx.restore();
      const a2 = rng(pm, 0.45, 0.65), k2 = 1 + 0.5 * (1 - eo(a2));
      if (a2 > 0) {
        ctx.save(); ctx.translate(X(phone ? 15.5 : 17.6), Y(phone ? 9.2 : 9.6)); ctx.rotate(0.1); ctx.scale(k2, k2); ctx.globalAlpha = a2 * 0.92; ctx.strokeStyle = GREEN; ctx.lineWidth = Math.max(1.5, s * 0.08);
        ctx.beginPath(); ctx.arc(0, 0, 1.45 * s, 0, 7); ctx.stroke(); ctx.lineWidth = Math.max(2, s * 0.14); ctx.beginPath(); ctx.moveTo(-0.6 * s, 0.05 * s); ctx.lineTo(-0.15 * s, 0.5 * s); ctx.lineTo(0.7 * s, -0.45 * s); ctx.stroke();
        font(s * 0.3, 800); ctx.fillStyle = GREEN; ctx.textAlign = 'center'; ctx.fillText('APPROVED', 0, 1.0 * s); ctx.restore();
      }
      // revision cloud around the reception desk
      const rc = rng(pm, 0.7, 0.95); if (rc > 0) { ctx.save(); ctx.strokeStyle = RED; ctx.lineWidth = lw(0.04); ctx.globalAlpha = rc * (1 - rng(c[6], 0, 0.3)); const cx = 10, cy = 8.5, rx = 2.2, ry = 1.7, n = 16; ctx.beginPath(); for (let i = 0; i < n * rc; i++) { const t0 = i / n * Math.PI * 2, t1 = (i + 1) / n * Math.PI * 2, mx = cx + Math.cos((t0 + t1) / 2) * rx * 1.12, my = cy + Math.sin((t0 + t1) / 2) * ry * 1.12; ctx.moveTo(X(cx + Math.cos(t0) * rx), Y(cy + Math.sin(t0) * ry)); ctx.quadraticCurveTo(X(mx), Y(my), X(cx + Math.cos(t1) * rx), Y(cy + Math.sin(t1) * ry)); } ctx.stroke(); ctx.restore(); }
    }

    // 7. walk-through: an eye-height camera walks from the entry to the reception desk
    const wk = c[6];
    if (wk > 0.15) {
      const t = eio(rng(wk, 0.15, 0.85)), path = [[15.8, 11.6], [15, 9.6], [13.2, 8.8]], seg = t < 0.5 ? 0 : 1, f = t < 0.5 ? t * 2 : (t - 0.5) * 2;
      const px = path[seg][0] + (path[seg + 1][0] - path[seg][0]) * f, py = path[seg][1] + (path[seg + 1][1] - path[seg][1]) * f;
      const ang = Math.atan2(8.5 - py, 10 - px), spread = 0.5, R = 4.2;
      ctx.save(); const gr = ctx.createRadialGradient(X(px), Y(py), 0, X(px), Y(py), R * s); gr.addColorStop(0, 'rgba(31,111,209,0.35)'); gr.addColorStop(1, 'rgba(31,111,209,0)');
      ctx.fillStyle = gr; ctx.globalAlpha = rng(wk, 0.15, 0.3); ctx.beginPath(); ctx.moveTo(X(px), Y(py)); ctx.arc(X(px), Y(py), R * s, ang - spread, ang + spread); ctx.closePath(); ctx.fill();
      ctx.fillStyle = BLUE; ctx.globalAlpha = 1; ctx.beginPath(); ctx.arc(X(px), Y(py), s * 0.22, 0, 7); ctx.fill(); ctx.strokeStyle = PAPER; ctx.lineWidth = 2; ctx.stroke(); ctx.restore();
    }
    ctx.restore();
  }

  function loop() {
    cancelAnimationFrame(raf);
    const live = vis && P > 0.18 && P < 0.32; // only the patient-flow dashes move on their own
    if (!live) return;
    raf = requestAnimationFrame(() => { T++; render(); loop(); });
  }
  function set(p) { P = p; loop(); }
  function resize(w, h, off = 0, offY = 0) { VW = w; VH = h; OFF = off; OFFY = offY; canvas.width = Math.round(w * dpr); canvas.height = Math.round(h * dpr); }
  function project(x, y) { layout(); return { x: X(x), y: Y(y), front: true }; }
  function still(p, w, h, z = 0.85) { FULL = true; const keep = [VW, VH, OFF, OFFY, dpr, zoom]; dpr = 1; zoom = z; resize(w, h); P = p; render(); const u = canvas.toDataURL('image/png'); FULL = false; [VW, VH, OFF, OFFY, dpr, zoom] = keep; resize(VW, VH, OFF, OFFY); return u; }
  function dispose() { cancelAnimationFrame(raf); io.disconnect(); }
  return { set, render, resize, project, still, dispose, setZoom: z => { zoom = z; } };
}
