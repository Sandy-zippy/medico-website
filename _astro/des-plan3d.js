// Design page hero (Sandy 8 Dec: "pick an actual floor plan of a clinic and make it 3D"; 11 PM: "pretty basic, confusing too").
// Built from Medico's own V4 space plan for a ten-exam-room medical clinic (img/design/des-space-plan-v4, from Dal's Drive).
// Opens on the finished clinic as a cutaway model with every room named, then goes back to the drawing and designs it again:
// Planning -> Space planning -> Architectural design -> Interior design -> Engineering -> Permits -> Virtual walk-through.
// Same API as con-build (set, render, resize, project, still, dispose, setZoom), so con-scroll.js drives it.
import { W as Renderer, l as SRGB, o as ACES, P as PCFSoft, S as Scene, p as PerspCam, H as HemiLight, D as DirLight,
  d as StdMat, G as Group, V as Vec3, M as Mesh, B as BoxGeo, b as PlaneGeo, g as BasicMat, k as CanvasTex, h as SphereGeo, C as CylGeo, a as PMREM } from './three.module.BIpL_u75.js';
import { R as RoomEnv } from './RoomEnvironment.DTAE0OLq.js';

const cl = t => Math.min(Math.max(t, 0), 1);
const rng = (t, a, b) => cl((t - a) / (b - a));
const eo = t => 1 - (1 - t) ** 3;
const ss = t => t * t * (3 - 2 * t);
const lerp = (a, b, t) => a + (b - a) * t;

export const PH = { hero: [0, 0.04], ch: [[0.04, 0.16], [0.16, 0.28], [0.28, 0.4], [0.4, 0.52], [0.52, 0.64], [0.64, 0.76], [0.76, 0.9]], real: [0.91, 0.98] };
const chp = (p, i) => rng(p, PH.ch[i][0], PH.ch[i][1]);

// plan pixels (1440 x 960 sheet) -> metres. 41'-5" = 563 px.
const S = 12.623 / 563, CX = 686, CZ = 503;
const X = px => (px - CX) * S, Z = py => (py - CZ) * S;
const H = 2.1, HE = 2.3; // cutaway heights: partitions, exterior
const EXT = [[405, 203, 915, 203], [968, 203, 968, 803], [405, 203, 405, 803], [405, 803, 572, 803], [612, 803, 968, 803]];
const WALLS = [
  [405, 295, 480, 295], [518, 295, 535, 295], [535, 203, 535, 290], [535, 250, 612, 250], [612, 203, 612, 248], [612, 290, 690, 290], [690, 203, 690, 245], [800, 203, 800, 325],
  [405, 340, 518, 340], [405, 458, 518, 458], [405, 575, 518, 575], [405, 690, 548, 690], [518, 340, 518, 400], [518, 458, 518, 515], [518, 575, 518, 630],
  [850, 320, 968, 320], [862, 320, 862, 360], [862, 398, 968, 398], [862, 398, 862, 420], [862, 450, 968, 450], [862, 450, 862, 510], [862, 570, 968, 570], [862, 570, 862, 625], [862, 685, 968, 685], [862, 735, 862, 803],
  [600, 400, 775, 400], [600, 400, 600, 530], [775, 400, 775, 490], [600, 530, 735, 530], [672, 400, 672, 530], [600, 465, 672, 465],
  [600, 535, 805, 535], [600, 535, 600, 648], [650, 648, 805, 648], [705, 535, 705, 648], [805, 535, 805, 595],
  [622, 732, 660, 732], [700, 732, 725, 732], [765, 732, 790, 732], [622, 732, 622, 803], [690, 732, 690, 803], [755, 732, 755, 803], [820, 732, 820, 803],
  [548, 690, 548, 720], [548, 720, 625, 720],
];
const EXAMS = [[405, 203, 535, 295], [405, 340, 518, 458], [405, 458, 518, 575], [405, 575, 518, 690], [672, 400, 775, 530], [600, 535, 705, 648], [705, 535, 805, 648], [862, 450, 968, 570], [862, 570, 968, 685], [862, 685, 968, 803]];
const ZONES = [...EXAMS.map(r => [...r, 0x1a73bb]),
  [600, 400, 672, 530, 0x2fb5a0], [622, 732, 820, 803, 0x2fb5a0], [800, 203, 968, 320, 0xf2a33a], [535, 203, 800, 290, 0x0c4379], [862, 320, 968, 450, 0x7cc0f0], [405, 690, 548, 803, 0x2fa86a]];
// room names, as written on the plan [text, px, py, size]
const NAMES = [['EXAM 7', 465, 252, 1], ['EXAM 8', 462, 398, 1], ['EXAM 9', 462, 516, 1], ['EXAM 10', 462, 632, 1], ['EXAM 6', 724, 446, 1], ['EXAM 2', 652, 580, 1], ['EXAM 1', 755, 580, 1],
  ['EXAM 5', 915, 520, 1], ['EXAM 4', 915, 634, 1], ['EXAM 3', 915, 760, 1], ['WAITING', 884, 286, 1.25], ['RECEPTION', 700, 340, 1.1], ['OFFICE', 650, 268, 0.8], ['ADMIN', 740, 248, 0.8],
  ['STAFF', 476, 765, 1], ['WC', 915, 372, 0.8], ['WC', 915, 430, 0.8], ['TREATMENT', 721, 768, 0.75], ['CORRIDOR', 826, 520, 0.7, Math.PI / 2]];
const SINKS = [[470, 318], [470, 440], [470, 557], [470, 672], [725, 515], [658, 632], [752, 632], [918, 466], [918, 584], [938, 700]];
const PATH = [[938, 190], [905, 252], [835, 330], [826, 470], [826, 612], [760, 608]];
const WALK = [[0, 905, 260, 20], [0.35, 835, 345, -10], [0.7, 826, 520, 0], [1, 790, 600, 30]]; // [t, px, py, azimuth deg]

const canvasTex = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new CanvasTex(c); t.colorSpace = SRGB; t.anisotropy = 8; return t; };
const sheetTex = () => {
  const tex = canvasTex(1560, 1820, x => { x.fillStyle = '#fbfaf6'; x.fillRect(0, 0, 1560, 1820); });
  const img = new Image(); img.decoding = 'async';
  img.onload = () => { tex.image.getContext('2d').drawImage(img, 330, 20, 780, 910, 0, 0, 1560, 1820); tex.needsUpdate = true; };
  img.src = new URL('../img/design/des-space-plan-v4-1440.jpg', import.meta.url).href;
  return tex;
};
const woodTex = () => { const t = canvasTex(512, 512, (x, w, h) => {
  for (let i = 0; i < 16; i++) { const y = i * 32, sh = 0.92 + ((i * 37) % 11) / 100; x.fillStyle = `rgb(${Math.round(205 * sh)},${Math.round(172 * sh)},${Math.round(128 * sh)})`; x.fillRect(0, y, w, 32);
    x.fillStyle = 'rgba(80,55,30,.25)'; x.fillRect(0, y, w, 1.5); const off = (i * 173) % w; x.fillRect(off, y, 1.5, 32); x.fillRect((off + 260) % w, y, 1.5, 32);
    for (let k = 0; k < 6; k++) { x.fillStyle = 'rgba(120,85,45,.08)'; x.fillRect(0, y + 4 + k * 4.5, w, 1); } } });
  t.wrapS = t.wrapT = 1000; t.repeat.set(3, 3); return t; };
const textTex = (txt, w, h, col = '#0b1a33', px = 74) => canvasTex(w, h, x => { x.fillStyle = col; x.font = `700 ${px}px Inter, Arial, sans-serif`; x.textAlign = 'center'; x.textBaseline = 'middle'; x.letterSpacing = '4px'; x.fillText(txt, w / 2, h / 2 + 4); });
const pillTex = txt => { const m = document.createElement('canvas').getContext('2d'); m.font = '700 58px Inter, Arial, sans-serif'; const cw = Math.ceil(m.measureText(txt).width) + 140;
  return canvasTex(cw, 128, x => { x.fillStyle = '#0b1f3a'; x.beginPath(); x.roundRect(4, 10, cw - 8, 108, 54); x.fill(); x.strokeStyle = 'rgba(124,192,240,0.55)'; x.lineWidth = 3; x.stroke(); x.fillStyle = '#3f9ee8'; x.beginPath(); x.arc(60, 64, 15, 0, 7); x.fill();
  x.fillStyle = '#ffffff'; x.font = '700 58px Inter, Arial, sans-serif'; x.textBaseline = 'middle'; x.fillText(txt, 96, 68); }); };
const glowTex = (c0, c1) => canvasTex(128, 128, x => { const g = x.createRadialGradient(64, 64, 2, 64, 64, 64); g.addColorStop(0, c0); g.addColorStop(1, c1); x.fillStyle = g; x.fillRect(0, 0, 128, 128); });
const PILLS = [['Waiting', 884, 262], ['Reception', 645, 312], ['Exam 1', 755, 592], ['Exam 4', 915, 628], ['Exam 8', 462, 398], ['Staff room', 476, 765], ['Treatment', 721, 768], ['Office', 650, 245]];
const stampTex = (lines, col, w = 640, h = 220) => canvasTex(w, h, x => {
  x.strokeStyle = col; x.fillStyle = col; x.lineWidth = 14; x.strokeRect(10, 10, w - 20, h - 20); x.lineWidth = 4; x.strokeRect(28, 28, w - 56, h - 56);
  x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = '800 64px Inter, Arial, sans-serif'; x.fillText(lines[0], w / 2, h / 2 - 16); x.font = '600 30px Inter, Arial, sans-serif'; x.fillText(lines[1], w / 2, h / 2 + 46); });

export function createBuild(canvas, opts = {}) {
  const r = new Renderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
  r.setPixelRatio(Math.min(devicePixelRatio, 1.75));
  r.outputColorSpace = SRGB; r.toneMapping = ACES; r.toneMappingExposure = 1.0;
  r.shadowMap.enabled = true; r.shadowMap.type = PCFSoft;
  const scene = new Scene();
  const pm = new PMREM(r); scene.environment = pm.fromScene(new RoomEnv(), 0.04).texture; scene.environmentIntensity = 0.42; pm.dispose();
  const cam = new PerspCam(30, 1, 0.1, 200);
  scene.add(new HemiLight(0xeef3fa, 0x22364d, 0.55));
  const sun = new DirLight(0xfff1dc, 3.1); sun.position.set(-9, 16, 7); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -12, right: 12, top: 12, bottom: -12, near: 1, far: 50 });
  sun.shadow.bias = -4e-4; sun.shadow.normalBias = 0.03; sun.shadow.radius = 5; scene.add(sun);

  const mat = (c, o = {}) => new StdMat({ color: c, roughness: 0.8, metalness: 0, ...o });
  const M = {
    shell: mat(0xeef1f4, { transparent: true }), slab: mat(0x13233a, { roughness: 0.55 }), rim: new StdMat({ color: 0x1a73bb, emissive: 0x1a73bb, emissiveIntensity: 1.6 }), cove: mat(0x9fb2c4, { roughness: 0.5, transparent: true }), lamp: new StdMat({ color: 0xffffff, emissive: 0xfff3dc, emissiveIntensity: 1.3 }), cap: mat(0x1d3048, { roughness: 0.6 }),
    wire: new StdMat({ color: 0x8fc6f2, roughness: 0.5, transparent: true, opacity: 0.35, depthWrite: false }),
    board: mat(0xf6f7f9, { roughness: 0.7, transparent: true }),
    vinyl: mat(0xdde4ea, { roughness: 0.55 }), wood: mat(0xffffff, { roughness: 0.55, map: woodTex() }), tile: mat(0xcfd9e2, { roughness: 0.4 }),
    top: mat(0xfafafa, { roughness: 0.25 }), mill: mat(0xa77b4f, { roughness: 0.5 }), millW: mat(0xf2f2ef, { roughness: 0.4 }),
    dark: mat(0x232a33, { roughness: 0.4 }), screen: mat(0x0f1722, { roughness: 0.2, emissive: 0x16324f, emissiveIntensity: 0.5 }),
    green: mat(0x17936a, { roughness: 0.5 }), leaf: mat(0x3f8f4a, { roughness: 0.8 }), pot: mat(0xe9e4dc, { roughness: 0.6 }), white: mat(0xffffff, { roughness: 0.5 }),
    seat: mat(0x1a73bb, { roughness: 0.6 }), sofa: mat(0x5b6f86, { roughness: 0.9 }), bedBase: mat(0xe3e8ec, { roughness: 0.4 }), cushion: mat(0x2c7fa3, { roughness: 0.7 }),
    steel: mat(0xc9d0d6, { metalness: 0.7, roughness: 0.3 }),
    water: mat(0x1a73bb, { roughness: 0.45 }), elec: mat(0xf2a33a, { roughness: 0.5 }), duct: mat(0xc6ced6, { metalness: 0.6, roughness: 0.3 }),
  };
  const box = (w, h, d, m, x = 0, y = 0, z = 0, shadow = true) => {
    const g = new BoxGeo(w, h, d); g.translate(0, h / 2, 0);
    const o = new Mesh(g, m); o.position.set(x, y, z); o.castShadow = shadow; o.receiveShadow = true; return o;
  };
  const cyl = (rt, rb, h, m, x, y, z, seg = 16) => { const g = new CylGeo(rt, rb, h, seg); g.translate(0, h / 2, 0); const o = new Mesh(g, m); o.position.set(x, y, z); o.castShadow = true; o.receiveShadow = true; return o; };
  const run = (x1, z1, x2, z2, y, t, h, m) => {
    const len = Math.hypot(x2 - x1, z2 - z1) + t, o = box(len, h, t, m, x1, y, z1);
    o.geometry.translate(len / 2 - t / 2, 0, 0); o.rotation.y = -Math.atan2(z2 - z1, x2 - x1); return o;
  };
  const runPx = ([a, b, c, d], y, t, h, m) => run(X(a), Z(b), X(c), Z(d), y, t, h, m);
  const rectPx = ([a, b, c, d], y, h, m, inset = 0) => box(X(c) - X(a) - 2 * inset, h, Z(d) - Z(b) - 2 * inset, m, (X(a) + X(c)) / 2, y, (Z(b) + Z(d)) / 2, false);
  const decal = (tex, w, h, x, z, rot = 0, y = 0.03) => { const o = new Mesh(new PlaneGeo(w, h), new BasicMat({ map: tex, transparent: true, opacity: 0, depthWrite: false })); o.rotation.set(-Math.PI / 2, 0, rot); o.position.set(x, y, z); o.renderOrder = 3; scene.add(o); return o; };
  const add = o => { scene.add(o); return o; };

  // the real drawing sheet, on a dark plinth
  const sheetW = 780 * S, sheetD = 910 * S;
  const sheet = new Mesh(new PlaneGeo(sheetW, sheetD), new BasicMat({ map: sheetTex(), transparent: true, opacity: 0 }));
  sheet.rotation.x = -Math.PI / 2; sheet.position.set(X(330 + 390), 0.005, Z(20 + 455)); add(sheet);
  const slab = add(box(sheetW + 0.6, 0.3, sheetD + 0.6, M.slab, sheet.position.x, -0.31, sheet.position.z, false));

  add(box(sheetW + 0.72, 0.035, sheetD + 0.72, M.rim, sheet.position.x, -0.32, sheet.position.z, false));
  { const sh = add(new Mesh(new PlaneGeo(sheetW * 2, sheetD * 1.8), new BasicMat({ map: glowTex('rgba(0,0,0,0.6)', 'rgba(0,0,0,0)'), transparent: true, depthWrite: false }))); sh.rotation.x = -Math.PI / 2; sh.position.set(sheet.position.x + 0.6, -0.34, sheet.position.z + 0.6); }
  // 0 Planning: the existing shell rises off the plan
  const ext = EXT.map(w => add(runPx(w, 0, 0.3, HE, M.shell)));
  const extCaps = EXT.map(w => add(runPx(w, HE, 0.32, 0.05, M.cap)));
  // 1 Space planning: rooms zoned from the plan, the patient's route traced
  const zones = ZONES.map(([a, b, c, d, col], i) => { const o = add(rectPx([a, b, c, d], 0.02, 0.02, new StdMat({ color: col, transparent: true, opacity: 0, depthWrite: false, roughness: 0.9 }), 0.05)); o.userData.t = (i / ZONES.length) * 0.4; return o; });
  const dashes = []; { let acc = 0; for (let i = 0; i < PATH.length - 1; i++) { const x1 = X(PATH[i][0]), z1 = Z(PATH[i][1]), x2 = X(PATH[i + 1][0]), z2 = Z(PATH[i + 1][1]), L = Math.hypot(x2 - x1, z2 - z1); for (let s = 0; s < L; s += 0.42) { const t0 = s / L, t1 = Math.min((s + 0.22) / L, 1), d = run(lerp(x1, x2, t0), lerp(z1, z2, t0), lerp(x1, x2, t1), lerp(z1, z2, t1), 0.06, 0.1, 0.03, M.seat); d.castShadow = false; d.userData.at = acc + s; add(d); dashes.push(d); } acc += L; } dashes.forEach(d => { d.userData.at /= acc; }); }
  // room names on the floor
  const names = NAMES.map(([t, px, py, k, rot = 0]) => { const w = 2.3 * k * (t.length > 7 ? 1.3 : 1); return decal(textTex(t, 512, 112), w, w * 112 / 512, X(px), Z(py), rot, 0.05); });
  const pills = PILLS.map(([t, px, py]) => { const tx = pillTex(t), h = 0.55, o = add(new Mesh(new PlaneGeo(h * tx.image.width / 128, h), new BasicMat({ map: tx, transparent: true, opacity: 0, depthWrite: false, depthTest: false }))); o.renderOrder = 9; o.position.set(X(px), H + 0.75, Z(py)); return o; });
  // 2 Architectural design: every partition rises from its line on the plan, then turns solid
  const wires = WALLS.map(w => { const o = add(runPx(w, 0, 0.12, H, M.wire)); o.castShadow = false; return o; });
  const boards = WALLS.map(w => add(runPx(w, 0, 0.12, H, M.board)));
  const caps = WALLS.map(w => add(runPx(w, H, 0.14, 0.04, M.cap)));
  const coves = WALLS.map(w => { const o = add(runPx(w, 0, 0.17, 0.1, M.cove)); o.castShadow = false; return o; });
  const pools = [...EXAMS.map(([a, b, c, d]) => [(a + c) / 2, (b + d) / 2, 2.6]), [884, 262, 4], [690, 345, 4.4], [826, 520, 3], [826, 650, 3], [476, 746, 3], [721, 768, 3.4]].map(([px, py, sz]) => { const o = new Mesh(new PlaneGeo(sz, sz), new BasicMat({ map: glowTex('rgba(255,246,228,0.6)', 'rgba(255,246,228,0)'), transparent: true, opacity: 0, depthWrite: false })); o.rotation.x = -Math.PI / 2; o.position.set(X(px), 0.045, Z(py)); o.renderOrder = 2; add(o); return o; });
  // 3 Interior design: floors, exam rooms, reception, waiting, staff room
  const floors = [...EXAMS.map(r => rectPx(r, 0.01, 0.02, M.vinyl, 0.03)), rectPx([800, 203, 968, 320], 0.01, 0.02, M.wood, 0.03), rectPx([518, 295, 862, 400], 0.008, 0.02, M.wood), rectPx([775, 400, 862, 732], 0.008, 0.02, M.wood), rectPx([548, 648, 862, 732], 0.008, 0.02, M.wood),
    rectPx([862, 320, 968, 450], 0.01, 0.02, M.tile, 0.03), rectPx([405, 690, 548, 803], 0.01, 0.02, M.wood, 0.03), rectPx([535, 203, 800, 290], 0.01, 0.02, M.vinyl, 0.03)];
  floors.forEach((o, i) => { o.userData.t = (i / floors.length) * 0.3; add(o); });
  const furn = [];
  const piece = (x, z, t, ...parts) => { const g = new Group(); g.position.set(x, 0, z); g.add(...parts); add(g); furn.push({ o: g, t }); return g; };
  SINKS.forEach(([px, py], i) => piece(X(px), Z(py), 0.05 + i * 0.03, box(0.95, 0.86, 0.6, M.millW), box(1, 0.04, 0.64, M.top, 0, 0.86, 0), box(0.36, 0.02, 0.3, M.steel, 0, 0.9, 0), box(0.95, 0.55, 0.32, M.millW, 0, 1.45, -0.14)));
  EXAMS.forEach(([a, b, c, d], i) => { const tall = d - b > c - a, w = tall ? 0.7 : 1.85, dd = tall ? 1.85 : 0.7;
    piece(X((a + c) / 2), Z((b + d) / 2), 0.15 + i * 0.03, box(w * 0.8, 0.5, dd * 0.8, M.bedBase), box(w, 0.16, dd, M.cushion, 0, 0.5, 0), box(tall ? 0.6 : 0.36, 0.1, tall ? 0.36 : 0.6, M.white, tall ? 0 : -0.62, 0.66, tall ? -0.62 : 0),
      box(0.45, 0.45, 0.45, M.seat, tall ? 0.75 : 0, 0, tall ? 0.4 : 0.75)); });
  // reception: wood front, white top, two screens; plants either side
  piece(X(645), Z(306), 0.3, box(90 * S, 1.05, 30 * S, M.mill), box(90 * S + 0.1, 0.05, 32 * S + 0.1, M.top, 0, 1.05, 0), box(0.5, 0.32, 0.03, M.screen, -0.5, 1.12, -0.12), box(0.5, 0.32, 0.03, M.screen, 0.5, 1.12, -0.12));
  for (const [px, py] of [[592, 300], [790, 300], [950, 230], [810, 312]]) piece(X(px), Z(py), 0.5, cyl(0.17, 0.13, 0.38, M.pot, 0, 0, 0), new Mesh(new SphereGeo(0.36, 14, 10), M.leaf)).children[1].position.set(0, 0.68, 0);
  // waiting: two rows of chairs, a low table
  for (let i = 0; i < 4; i++) piece(X(815 + i * 26), Z(220), 0.4 + i * 0.03, box(0.5, 0.45, 0.5, M.seat), box(0.5, 0.42, 0.08, M.seat, 0, 0.45, -0.21), box(0.06, 0.2, 0.5, M.dark, -0.26, 0.45, 0), box(0.06, 0.2, 0.5, M.dark, 0.26, 0.45, 0));
  for (let i = 0; i < 4; i++) piece(X(865 + i * 26), Z(303), 0.45 + i * 0.03, box(0.5, 0.45, 0.5, M.seat), box(0.5, 0.42, 0.08, M.seat, 0, 0.45, 0.21), box(0.06, 0.2, 0.5, M.dark, -0.26, 0.45, 0), box(0.06, 0.2, 0.5, M.dark, 0.26, 0.45, 0));
  piece(X(905), Z(262), 0.5, cyl(0.38, 0.38, 0.04, M.mill, 0, 0.42, 0, 24), cyl(0.05, 0.05, 0.42, M.dark, 0, 0, 0));
  // office + admin desks, staff table, treatment chairs
  piece(X(650), Z(232), 0.55, box(1.3, 0.74, 0.6, M.millW), box(0.5, 0.32, 0.03, M.screen, 0, 0.78, 0.1), box(0.45, 0.45, 0.45, M.dark, 0, 0, -0.55));
  piece(X(745), Z(226), 0.58, box(1.6, 0.74, 0.6, M.millW), box(0.5, 0.32, 0.03, M.screen, -0.4, 0.78, 0.1), box(0.5, 0.32, 0.03, M.screen, 0.4, 0.78, 0.1));
  piece(X(480), Z(765), 0.6, cyl(0.5, 0.5, 0.04, M.white, 0, 0.72, 0, 24), cyl(0.06, 0.06, 0.72, M.dark, 0, 0, 0), box(0.4, 0.45, 0.4, M.sofa, -0.7, 0, 0), box(0.4, 0.45, 0.4, M.sofa, 0.7, 0, 0));
  piece(X(435), Z(722), 0.62, box(1.4, 0.88, 0.6, M.mill), box(1.45, 0.04, 0.64, M.top, 0, 0.88, 0));
  for (const px of [656, 722, 788]) piece(X(px), Z(770), 0.65, box(0.55, 0.5, 1.1, M.cushion), box(0.55, 0.45, 0.2, M.cushion, 0, 0.5, -0.45));
  // 4 Engineering: ducts, plumbing to every sink, electrical
  const sys = [];
  const addSys = (o, ax) => { add(o); sys.push({ o, ax }); };
  addSys(run(X(826), Z(330), X(826), Z(720), 2.35, 0.55, 0.3, M.duct), 'x');
  addSys(run(X(540), Z(370), X(860), Z(370), 2.35, 0.5, 0.28, M.duct), 'x');
  for (const [px, py] of [[470, 400], [470, 520], [470, 630], [725, 470], [918, 520], [918, 630], [918, 750]]) addSys(run(X(px < 600 ? 540 : 826), Z(py), X(px), Z(py), 2.39, 0.3, 0.2, M.duct), 'x');
  addSys(run(X(430), Z(318), X(430), Z(690), 0.05, 0.09, 0.09, M.water), 'x');
  for (const [px, py] of SINKS) { const near = px < 600 ? 430 : px < 860 ? 790 : 950; addSys(run(X(near), Z(py), X(px), Z(py), 0.05, 0.09, 0.09, M.water), 'x'); }
  addSys(run(X(790), Z(500), X(790), Z(640), 0.05, 0.09, 0.09, M.water), 'x'); addSys(run(X(950), Z(460), X(950), Z(700), 0.05, 0.09, 0.09, M.water), 'x');
  addSys(run(X(573), Z(215), X(573), Z(720), 2.22, 0.06, 0.06, M.elec), 'x'); addSys(run(X(573), Z(380), X(940), Z(380), 2.22, 0.06, 0.06, M.elec), 'x');
  sys.forEach((s, i) => { s.t = (i / sys.length) * 0.55; });
  // 5 Permits: the sheet comes back up, stamped, and each room is checked
  const permit = decal(stampTex(['ISSUED FOR PERMIT', 'City review set'], '#c8372d'), 4.2, 1.45, X(560), Z(880), 0.12);
  const approved = decal(stampTex(['APPROVED', 'CSA Z8000 · BC Building Code'], '#17936a', 640, 220), 3.6, 1.24, X(880), Z(880), -0.1);
  const checks = [...EXAMS.map(([a, b, c, d]) => [(a + c) / 2, (b + d) / 2]), [884, 262], [672, 246], [476, 746]].map(([px, py], i) => {
    const g = new Group(); g.position.set(X(px), 2.8, Z(py));
    g.add(box(0.8, 0.08, 0.8, M.green, 0, 0, 0, false));
    const a = box(0.11, 0.04, 0.3, M.white, -0.11, 0.08, 0.05, false); a.rotation.y = Math.PI / 4;
    const b = box(0.11, 0.04, 0.54, M.white, 0.11, 0.08, -0.04, false); b.rotation.y = -Math.PI / 4;
    g.add(a, b); add(g); return { o: g, t: 0.2 + i * 0.045 };
  });

  // camera: [p, azimuth deg, polar deg (from straight down), distance]. Opens on the finished clinic, then top-down to the drawing.
  const CAM = [[0, 34, 44, 58], [0.03, 34, 44, 58], [0.1, 16, 16, 52], [0.16, 14, 12, 50], [0.28, 10, 12, 48], [0.4, 30, 42, 42], [0.52, 24, 42, 41], [0.64, 30, 34, 44], [0.76, 14, 22, 50], [1, 14, 22, 50]];
  const target = new Vec3(0, 0.6, 0.3);
  let VW = 1, VH = 1, zoom = 1;
  const tmp = new Vec3(), look = new Vec3();
  const grow = (o, t, axis = 'y') => { const u = Math.max(t, 1e-4); o.scale[axis] = u; o.visible = t > 0; };

  function set(p) {
    let i = 0; while (i < CAM.length - 2 && p > CAM[i + 1][0]) i++;
    const [p0, a0, b0, d0] = CAM[i], [p1, a1, b1, d1] = CAM[i + 1], t = ss(rng(p, p0, p1));
    const asp = Math.max(1, 1.35 / (VW / VH));
    const az = lerp(a0, a1, t) * Math.PI / 180, po = lerp(b0, b1, t) * Math.PI / 180, dist = lerp(d0, d1, t) * asp * zoom;
    // hero: the finished clinic; it settles back into the drawing as chapter 0 starts
    const fin = 1 - ss(rng(p, 0.02, 0.07));
    const c0 = Math.max(chp(p, 0), fin), c1 = chp(p, 1), c2 = Math.max(chp(p, 2), fin), c3 = Math.max(chp(p, 3), fin), c4 = chp(p, 4), c5 = chp(p, 5), c6 = chp(p, 6);
    // walk-through: a low glide from the entry, through waiting, down the corridor to exam 1
    const wk = ss(rng(c6, 0, 0.3)), q = rng(c6, 0.1, 1); let j = 0; while (j < WALK.length - 2 && q > WALK[j + 1][0]) j++;
    const A = WALK[j], Bw = WALK[j + 1], u = ss(rng(q, A[0], Bw[0]));
    look.set(lerp(target.x, X(lerp(A[1], Bw[1], u)), wk), lerp(0.6, 0.9, wk), lerp(target.z, Z(lerp(A[2], Bw[2], u)), wk));
    const AZ = lerp(az, lerp(A[3], Bw[3], u) * Math.PI / 180, wk), PO = lerp(po, 56 * Math.PI / 180, wk), DI = lerp(dist, 27 * asp * zoom, wk);
    cam.position.set(look.x + Math.sin(PO) * Math.sin(AZ) * DI, look.y + Math.cos(PO) * DI, look.z + Math.sin(PO) * Math.cos(AZ) * DI);
    cam.lookAt(look); if (OV) { const [ox, oy, oz, oa, op, od] = OV, a2 = oa * Math.PI / 180, p2 = op * Math.PI / 180; look.set(ox, oy, oz); cam.position.set(ox + Math.sin(p2) * Math.sin(a2) * od, oy + Math.cos(p2) * od, oz + Math.sin(p2) * Math.cos(a2) * od); cam.lookAt(look); }
    // the real sheet: shows under the finished model, full in planning, back up for the permit
    sheet.material.opacity = Math.max(0.35 * fin, eo(rng(p, 0.02, 0.07)) * (1 - 0.55 * rng(c3, 0, 0.4) + 0.55 * rng(c5, 0, 0.3)));
    // planning: the shell
    ext.forEach((o, k) => grow(o, eo(rng(c0, 0.2 + k * 0.08, 0.6 + k * 0.08))));
    extCaps.forEach((o, k) => { o.visible = ext[k].scale.y > 0.98; });
    M.shell.opacity = 1 - 0.45 * rng(c4, 0, 0.2) * (1 - rng(c4, 0.85, 1));
    // space planning
    zones.forEach(o => { o.material.opacity = 0.34 * eo(rng(c1, 0.05 + o.userData.t, 0.3 + o.userData.t)) * (1 - rng(c2, 0.4, 0.8)); o.visible = o.material.opacity > 0.001; });
    dashes.forEach(d => { const v = rng(c1, 0.5 + d.userData.at * 0.4, 0.52 + d.userData.at * 0.4) * (1 - rng(c2, 0.5, 0.8)); d.visible = v > 0; d.scale.setScalar(Math.max(v, 1e-4)); });
    const nm = Math.max(rng(c1, 0.1, 0.4) * (1 - rng(c2, 0, 0.2)), rng(c5, 0.05, 0.3) * (1 - rng(c6, 0, 0.2)));
    const pl = Math.max(fin, rng(c3, 0.6, 0.9) * (1 - rng(c4, 0, 0.15)), rng(c4, 0.85, 1) * (1 - rng(c5, 0, 0.1)), rng(c6, 0.1, 0.4));
    const ps = DI / zoom / asp / 26; pills.forEach(o => { o.material.opacity = pl; o.visible = pl > 0.01; o.quaternion.copy(cam.quaternion); o.scale.setScalar(ps); });
    names.forEach(o => { o.material.opacity = nm * 0.92; o.visible = nm > 0.01; o.position.y = c3 > 0.5 ? 0.05 : 0.04; });
    // architectural: walls rise as a drawing, then turn solid
    wires.forEach((o, k) => grow(o, eo(rng(c2, 0.05 + (k / wires.length) * 0.45, 0.35 + (k / wires.length) * 0.45))));
    const solid = eo(rng(c3, 0, 0.3)) * (1 - 0.8 * rng(c4, 0, 0.2)) + 0.8 * rng(c4, 0.85, 1) * eo(rng(c3, 0, 0.3));
    M.board.opacity = solid; boards.forEach(o => { o.visible = solid > 0.01; o.castShadow = solid > 0.9; }); M.board.depthWrite = solid > 0.9;
    caps.forEach((o, k) => { o.visible = solid > 0.6 && wires[k].scale.y > 0.98; });
    wires.forEach(o => { if (c3 > 0.3) o.visible = false; });
    // interior
    M.cove.opacity = solid; coves.forEach(o => { o.visible = solid > 0.5; }); { const lp = eo(rng(c3, 0.5, 0.9)) * (1 - rng(c4, 0, 0.2) * (1 - rng(c4, 0.85, 1))) * (1 - rng(c5, 0, 0.2) * (1 - rng(c6, 0, 0.2))); pools.forEach(o => { o.material.opacity = lp; o.visible = lp > 0.01; }); }
    floors.forEach(o => grow(o, eo(rng(c3, 0.15 + o.userData.t, 0.4 + o.userData.t)), 'x'));
    furn.forEach(f => { const v = eo(rng(c3, 0.3 + f.t * 0.7, 0.5 + f.t * 0.7)); f.o.visible = v > 0; f.o.position.y = (1 - v) * 1.6; });
    // engineering
    const xr = 1 - rng(c4, 0.85, 1);
    sys.forEach(s => grow(s.o, eo(rng(c4, 0.12 + s.t, 0.35 + s.t)) * xr, s.ax));
    // permits
    permit.material.opacity = eo(rng(c5, 0.1, 0.3)) * 0.92; permit.scale.setScalar(lerp(1.5, 1, eo(rng(c5, 0.1, 0.3))));
    approved.material.opacity = eo(rng(c5, 0.5, 0.7)) * 0.92; approved.scale.setScalar(lerp(1.5, 1, eo(rng(c5, 0.5, 0.7))));
    [permit, approved].forEach(o => { o.visible = o.material.opacity > 0.01; });
    checks.forEach(c => { const v = eo(rng(c5, c.t, c.t + 0.15)) * (1 - rng(c5, 0.9, 1)); c.o.visible = v > 0; c.o.scale.setScalar(Math.max(v, 1e-4)); });
  }
  function render() { r.render(scene, cam); }
  function resize(w, h, off = 0, offY = 0) { VW = w; VH = h; r.setSize(w, h, false); cam.aspect = w / h; off || offY ? cam.setViewOffset(w, h, -off, offY, w, h) : cam.clearViewOffset(); cam.updateProjectionMatrix(); }
  function project(x, y, z) { tmp.set(x, y, z).project(cam); return { x: (tmp.x + 1) / 2 * VW, y: (1 - tmp.y) / 2 * VH, front: tmp.z < 1 }; }
  function still(p, w, h, z = 0.85) { const keep = [VW, VH]; r.setPixelRatio(1); resize(w, h); zoom = z; set(p); render(); zoom = 1; const u = canvas.toDataURL('image/png'); r.setPixelRatio(Math.min(devicePixelRatio, 1.75)); resize(...keep); return u; }
  function dispose() { scene.traverse(o => { o.geometry?.dispose(); const m = o.material; (Array.isArray(m) ? m : m ? [m] : []).forEach(x => { x.map?.dispose(); x.dispose(); }); }); scene.environment?.dispose(); r.dispose(); }
  let OV = null;
  // section clips: render one frame of state p from a given camera [x, y, z, azimuth, polar, distance] at time t
  function frame(p, w, h, cv, t = 0) { const keep = [VW, VH], kt = typeof T === 'number' ? T : 0; r.setPixelRatio(1); r.setClearColor(0x040d1c, 1); resize(w, h); OV = cv; if (typeof T === 'number') T = t; set(p); render(); OV = null; if (typeof T === 'number') T = kt; const u = canvas.toDataURL('image/jpeg', 0.92); r.setClearColor(0x000000, 0); r.setPixelRatio(Math.min(devicePixelRatio, 1.75)); resize(...keep); return u; }
  return { frame, set, render, resize, project, still, dispose, setZoom: z => { zoom = z; } };
}
