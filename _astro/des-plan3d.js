// Design page hero (Sandy 8 Dec 10:27 PM IST: "pick an actual floor plan of a clinic and make it 3D").
// Built from Medico's own V4 space plan for a ten-exam-room medical clinic (img/design/des-space-plan-v4, from Dal's Drive).
// The real plan lies on the floor as the drawing sheet; the shell, rooms, walls, finishes and systems are traced from it in 3D.
// Planning -> Space planning -> Architectural design -> Interior design -> Engineering -> Permits -> Virtual walk-through.
// Same API as con-build (set, render, resize, project, still, dispose, setZoom), so con-scroll.js drives it.
import { W as Renderer, l as SRGB, o as ACES, P as PCFSoft, S as Scene, p as PerspCam, H as HemiLight, D as DirLight,
  d as StdMat, G as Group, V as Vec3, M as Mesh, B as BoxGeo, b as PlaneGeo, g as BasicMat, k as CanvasTex } from './three.module.BIpL_u75.js';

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
const H = 2.7;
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
  [600, 400, 672, 530, 0x2fb5a0], [622, 732, 820, 803, 0x2fb5a0], [800, 203, 968, 320, 0xf2a33a], [535, 203, 800, 290, 0xb48ee0], [862, 320, 968, 450, 0x9aa7ff], [405, 690, 548, 803, 0x2fa86a]];
const SINKS = [[470, 318], [470, 440], [470, 557], [470, 672], [725, 515], [658, 632], [752, 632], [918, 466], [918, 584], [938, 700]];
const PATH = [[938, 190], [905, 252], [835, 330], [826, 470], [826, 612], [760, 608]];
const WALK = [[0, 905, 250, 200], [0.35, 835, 335, 170], [0.7, 826, 520, 180], [1, 790, 600, 230]]; // [t, px, py, azimuth deg]

const sheetTex = () => {
  const c = document.createElement('canvas'); c.width = 1560; c.height = 1820; const x = c.getContext('2d');
  x.fillStyle = '#fbfaf6'; x.fillRect(0, 0, c.width, c.height);
  const tex = new CanvasTex(c); tex.colorSpace = SRGB; tex.anisotropy = 8;
  const img = new Image(); img.decoding = 'async';
  img.onload = () => { x.drawImage(img, 330, 20, 780, 910, 0, 0, 1560, 1820); stamp(x); tex.needsUpdate = true; };
  img.src = new URL('../img/design/des-space-plan-v4-1440.jpg', import.meta.url).href;
  return tex;
};
function stamp() {}
const stampTex = (lines, col, w = 640, h = 220) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d');
  x.strokeStyle = col; x.fillStyle = col; x.lineWidth = 14; x.strokeRect(10, 10, w - 20, h - 20); x.lineWidth = 4; x.strokeRect(28, 28, w - 56, h - 56);
  x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = '800 64px Inter, Arial, sans-serif'; x.fillText(lines[0], w / 2, h / 2 - 16); x.font = '600 30px Inter, Arial, sans-serif'; x.fillText(lines[1], w / 2, h / 2 + 46);
  const t = new CanvasTex(c); t.colorSpace = SRGB; return t;
};

export function createBuild(canvas, opts = {}) {
  const r = new Renderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
  r.setPixelRatio(Math.min(devicePixelRatio, 1.75));
  r.outputColorSpace = SRGB; r.toneMapping = ACES; r.toneMappingExposure = 1.05;
  r.shadowMap.enabled = true; r.shadowMap.type = PCFSoft;
  const scene = new Scene();
  const cam = new PerspCam(30, 1, 0.1, 200);
  scene.add(new HemiLight(0xe4ecf6, 0x1b2733, 1.5));
  const sun = new DirLight(0xfff4e4, 2.5); sun.position.set(-10, 17, 9); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -12, right: 12, top: 12, bottom: -12, near: 1, far: 50 });
  sun.shadow.bias = -5e-4; sun.shadow.normalBias = 0.03; scene.add(sun);
  const fill = new DirLight(0x9cc8ea, 0.6); fill.position.set(10, 6, -6); scene.add(fill);

  const mat = (c, o = {}) => new StdMat({ color: c, roughness: 0.82, metalness: 0, ...o });
  const M = {
    shell: mat(0xe9edf2, { transparent: true }), slab: mat(0xd5dbe2),
    wire: new StdMat({ color: 0xdff0fc, roughness: 0.5, transparent: true, opacity: 0.22, depthWrite: false }),
    board: mat(0xf7f8fa, { roughness: 0.6, transparent: true }),
    vinyl: mat(0xdfe3e6, { roughness: 0.6 }), wood: mat(0xcfae84, { roughness: 0.6 }), top: mat(0xfbfbfb, { roughness: 0.35 }), mill: mat(0xb98f62, { roughness: 0.55 }),
    dark: mat(0x2b3138, { roughness: 0.5 }), green: mat(0x2fa86a, { roughness: 0.5 }), white: mat(0xffffff, { roughness: 0.5 }), seat: mat(0x1a73bb, { roughness: 0.6 }), bed: mat(0xe8eef4, { roughness: 0.5 }),
    water: mat(0x1a73bb, { roughness: 0.45 }), elec: mat(0xf2a33a, { roughness: 0.5 }), duct: mat(0xc6ced6, { metalness: 0.5, roughness: 0.35 }),
    lamp: new StdMat({ color: 0xfff6dc, emissive: 0xffe9b0, emissiveIntensity: 0 }),
  };
  const box = (w, h, d, m, x = 0, y = 0, z = 0, shadow = true, fromStart = false) => {
    const g = new BoxGeo(w, h, d); g.translate(fromStart ? w / 2 : 0, h / 2, 0);
    const o = new Mesh(g, m); o.position.set(x, y, z); o.castShadow = shadow; o.receiveShadow = true; return o;
  };
  const run = (x1, z1, x2, z2, y, t, h, m) => {
    const len = Math.hypot(x2 - x1, z2 - z1) + t, o = box(len, h, t, m, x1, y, z1, true, false);
    o.geometry.translate(len / 2 - t / 2, 0, 0); o.rotation.y = -Math.atan2(z2 - z1, x2 - x1); return o;
  };
  const runPx = ([a, b, c, d], y, t, h, m) => run(X(a), Z(b), X(c), Z(d), y, t, h, m);
  const rectPx = ([a, b, c, d], y, h, m, inset = 0) => box(X(c) - X(a) - 2 * inset, h, Z(d) - Z(b) - 2 * inset, m, (X(a) + X(c)) / 2, y, (Z(b) + Z(d)) / 2, false);
  const decal = (tex, w, h, x, z, rot = 0) => { const o = new Mesh(new PlaneGeo(w, h), new BasicMat({ map: tex, transparent: true, opacity: 0, depthWrite: false })); o.rotation.set(-Math.PI / 2, 0, rot); o.position.set(x, 0.03, z); scene.add(o); return o; };

  // the real drawing sheet, on the floor
  const sheetW = 780 * S, sheetD = 910 * S;
  const sheet = new Mesh(new PlaneGeo(sheetW, sheetD), new BasicMat({ map: sheetTex(), transparent: true, opacity: 0 }));
  sheet.rotation.x = -Math.PI / 2; sheet.position.set(X(330 + 390), 0.005, Z(20 + 455)); sheet.receiveShadow = false; scene.add(sheet);
  const slab = box(sheetW + 0.6, 0.3, sheetD + 0.6, M.slab, sheet.position.x, -0.31, sheet.position.z, false); scene.add(slab);

  // 0 Planning: the existing shell rises off the plan
  const ext = EXT.map(w => { const o = runPx(w, 0, 0.3, H + 0.3, M.shell); scene.add(o); return o; });
  // 1 Space planning: rooms zoned from the plan, the patient's route traced
  const zones = ZONES.map(([a, b, c, d, col], i) => { const o = rectPx([a, b, c, d], 0.02, 0.02, new StdMat({ color: col, transparent: true, opacity: 0, depthWrite: false, roughness: 0.9 }), 0.05); o.userData.t = (i / ZONES.length) * 0.4; scene.add(o); return o; });
  const dashes = []; { let acc = 0; for (let i = 0; i < PATH.length - 1; i++) { const x1 = X(PATH[i][0]), z1 = Z(PATH[i][1]), x2 = X(PATH[i + 1][0]), z2 = Z(PATH[i + 1][1]), L = Math.hypot(x2 - x1, z2 - z1); for (let s = 0; s < L; s += 0.42) { const t0 = s / L, t1 = Math.min((s + 0.22) / L, 1), d = run(lerp(x1, x2, t0), lerp(z1, z2, t0), lerp(x1, x2, t1), lerp(z1, z2, t1), 0.06, 0.1, 0.03, M.seat); d.castShadow = false; d.userData.at = acc + s; scene.add(d); dashes.push(d); } acc += L; } dashes.forEach(d => { d.userData.at /= acc; }); }
  // 2 Architectural design: every partition rises from its line on the plan, then turns solid
  const wires = WALLS.map(w => { const o = runPx(w, 0, 0.12, H, M.wire); o.castShadow = false; scene.add(o); return o; });
  const boards = WALLS.map(w => { const o = runPx(w, 0, 0.13, H, M.board); scene.add(o); return o; });
  // 3 Interior design: floors, exam room counters and beds, reception desk, waiting chairs, lights
  const floors = [...EXAMS.map(r => rectPx(r, 0.01, 0.02, M.vinyl, 0.03)), rectPx([800, 203, 968, 320], 0.01, 0.02, M.wood, 0.03), rectPx([518, 295, 862, 400], 0.008, 0.02, M.wood), rectPx([775, 400, 862, 732], 0.008, 0.02, M.wood), rectPx([548, 648, 862, 732], 0.008, 0.02, M.wood)];
  floors.forEach((o, i) => { o.userData.t = (i / floors.length) * 0.3; scene.add(o); });
  const furn = [];
  SINKS.forEach(([px, py], i) => { const g = new Group(); g.position.set(X(px), 0, Z(py)); g.add(box(0.95, 0.88, 0.6, M.mill), box(1, 0.04, 0.64, M.top, 0, 0.88, 0)); furn.push({ o: g, t: 0.05 + i * 0.03 }); });
  EXAMS.forEach((r, i) => { const [a, b, c, d] = r, g = new Group(); g.position.set(X((a + c) / 2), 0, Z((b + d) / 2)); const tall = d - b > c - a; const bd = box(tall ? 0.7 : 1.8, 0.72, tall ? 1.8 : 0.7, M.bed); g.add(bd); furn.push({ o: g, t: 0.15 + i * 0.03 }); });
  { const g = new Group(); g.position.set(X(645), 0, Z(306)); g.add(box(90 * S, 1.05, 32 * S, M.mill), box(90 * S + 0.1, 0.05, 32 * S + 0.1, M.top, 0, 1.05, 0)); furn.push({ o: g, t: 0.3 }); }
  for (let i = 0; i < 4; i++) { const g = new Group(); g.position.set(X(815 + i * 26), 0, Z(220)); g.add(box(0.5, 0.45, 0.5, M.seat), box(0.5, 0.45, 0.08, M.seat, 0, 0.45, -0.21)); furn.push({ o: g, t: 0.4 + i * 0.03 }); }
  for (let i = 0; i < 4; i++) { const g = new Group(); g.position.set(X(865 + i * 26), 0, Z(303)); g.add(box(0.5, 0.45, 0.5, M.seat), box(0.5, 0.45, 0.08, M.seat, 0, 0.45, 0.21)); furn.push({ o: g, t: 0.45 + i * 0.03 }); }
  furn.forEach(f => scene.add(f.o));
  const lamps = [...EXAMS.map(([a, b, c, d]) => [(a + c) / 2, (b + d) / 2]), [884, 262], [700, 340], [820, 450], [820, 620], [700, 690], [470, 740]].map(([px, py]) => { const o = box(0.6, 0.04, 0.6, M.lamp, X(px), 2.86, Z(py), false); scene.add(o); return o; });
  // 4 Engineering: ducts, plumbing to every sink, electrical
  const sys = [];
  const addSys = (o, ax) => { scene.add(o); sys.push({ o, ax }); };
  addSys(run(X(826), Z(330), X(826), Z(720), 2.7, 0.55, 0.3, M.duct), 'x');
  addSys(run(X(540), Z(370), X(860), Z(370), 2.7, 0.5, 0.28, M.duct), 'x');
  for (const [px, py] of [[470, 400], [470, 520], [470, 630], [725, 470], [918, 520], [918, 630], [918, 750]]) addSys(run(X(px < 600 ? 540 : px < 860 ? 826 : 826), Z(py), X(px), Z(py), 2.74, 0.3, 0.2, M.duct), 'x');
  addSys(run(X(430), Z(318), X(430), Z(690), 0.05, 0.09, 0.09, M.water), 'x');
  for (const [px, py] of SINKS) { const near = px < 600 ? 430 : px < 860 ? 790 : 950; addSys(run(X(near), Z(py), X(px), Z(py), 0.05, 0.09, 0.09, M.water), 'x'); }
  addSys(run(X(790), Z(500), X(790), Z(640), 0.05, 0.09, 0.09, M.water), 'x'); addSys(run(X(950), Z(460), X(950), Z(700), 0.05, 0.09, 0.09, M.water), 'x');
  addSys(run(X(573), Z(215), X(573), Z(720), 2.45, 0.06, 0.06, M.elec), 'x'); addSys(run(X(573), Z(380), X(940), Z(380), 2.45, 0.06, 0.06, M.elec), 'x');
  sys.forEach((s, i) => { s.t = (i / sys.length) * 0.55; });
  // 5 Permits: the sheet comes back up, stamped, and each room is checked
  const permit = decal(stampTex(['ISSUED FOR PERMIT', 'City review set'], '#c8372d'), 4.2, 1.45, X(560), Z(880), 0.12);
  const approved = decal(stampTex(['APPROVED', 'CSA Z8000 · BC Building Code'], '#17936a', 640, 220), 3.6, 1.24, X(880), Z(880), -0.1);
  const checks = [...EXAMS.map(([a, b, c, d]) => [(a + c) / 2, (b + d) / 2]), [884, 262], [672, 246], [476, 746]].map(([px, py], i) => {
    const g = new Group(); g.position.set(X(px), 3.2, Z(py));
    g.add(box(0.8, 0.08, 0.8, M.green, 0, 0, 0, false));
    const a = box(0.11, 0.04, 0.3, M.white, -0.11, 0.08, 0.05, false); a.rotation.y = Math.PI / 4;
    const b = box(0.11, 0.04, 0.54, M.white, 0.11, 0.08, -0.04, false); b.rotation.y = -Math.PI / 4;
    g.add(a, b); scene.add(g); return { o: g, t: 0.2 + i * 0.045 };
  });

  // camera: [p, azimuth deg, polar deg (from straight down), distance]
  const CAM = [[0, 20, 24, 58], [0.16, 14, 14, 52], [0.28, 10, 12, 50], [0.4, 32, 46, 46], [0.52, 24, 44, 44], [0.64, 30, 38, 45], [0.76, 14, 22, 52], [1, 14, 22, 52]];
  const target = new Vec3(0, 0.6, 0.3);
  let VW = 1, VH = 1, zoom = 1;
  const tmp = new Vec3(), look = new Vec3();
  const grow = (o, t, axis = 'y') => { const u = Math.max(t, 1e-4); o.scale[axis] = u; o.visible = t > 0; };

  function set(p) {
    let i = 0; while (i < CAM.length - 2 && p > CAM[i + 1][0]) i++;
    const [p0, a0, b0, d0] = CAM[i], [p1, a1, b1, d1] = CAM[i + 1], t = ss(rng(p, p0, p1));
    const asp = Math.max(1, 1.35 / (VW / VH));
    const az = lerp(a0, a1, t) * Math.PI / 180, po = lerp(b0, b1, t) * Math.PI / 180, dist = lerp(d0, d1, t) * asp * zoom;
    const c0 = chp(p, 0), c1 = chp(p, 1), c2 = chp(p, 2), c3 = chp(p, 3), c4 = chp(p, 4), c5 = chp(p, 5), c6 = chp(p, 6);
    // walk-through: drop to a low glide from the entry, through waiting, down the corridor to exam 1
    const wk = ss(rng(c6, 0, 0.3)), q = rng(c6, 0.1, 1); let j = 0; while (j < WALK.length - 2 && q > WALK[j + 1][0]) j++;
    const A = WALK[j], Bw = WALK[j + 1], u = ss(rng(q, A[0], Bw[0]));
    look.set(lerp(target.x, X(lerp(A[1], Bw[1], u)), wk), lerp(0.6, 1.1, wk), lerp(target.z, Z(lerp(A[2], Bw[2], u)), wk));
    const AZ = lerp(az, lerp(A[3], Bw[3], u) * Math.PI / 180, wk), PO = lerp(po, 40 * Math.PI / 180, wk), DI = lerp(dist, 24 * asp * zoom, wk);
    cam.position.set(look.x + Math.sin(PO) * Math.sin(AZ) * DI, look.y + Math.cos(PO) * DI, look.z + Math.sin(PO) * Math.cos(AZ) * DI);
    cam.lookAt(look);
    // the real sheet: full in planning, under the model while it is built, back up for the permit
    sheet.material.opacity = eo(rng(p, 0, 0.05)) * (1 - 0.55 * rng(c3, 0, 0.4) + 0.55 * rng(c5, 0, 0.3));
    slab.visible = p > 0.02;
    // planning: the shell
    ext.forEach((o, k) => grow(o, eo(rng(c0, 0.2 + k * 0.08, 0.6 + k * 0.08))));
    M.shell.opacity = 1 - 0.45 * rng(c4, 0, 0.2) * (1 - rng(c4, 0.85, 1));
    // space planning
    zones.forEach(o => { o.material.opacity = 0.34 * eo(rng(c1, 0.05 + o.userData.t, 0.3 + o.userData.t)) * (1 - rng(c2, 0.4, 0.8)); o.visible = o.material.opacity > 0.001; });
    dashes.forEach(d => { const v = rng(c1, 0.5 + d.userData.at * 0.4, 0.52 + d.userData.at * 0.4) * (1 - rng(c2, 0.5, 0.8)); d.visible = v > 0; d.scale.setScalar(Math.max(v, 1e-4)); });
    // architectural: walls rise as a drawing, then turn solid
    wires.forEach((o, k) => grow(o, eo(rng(c2, 0.05 + (k / wires.length) * 0.45, 0.35 + (k / wires.length) * 0.45))));
    const solid = eo(rng(c3, 0, 0.3)) * (1 - 0.8 * rng(c4, 0, 0.2)) + 0.8 * rng(c4, 0.85, 1) * eo(rng(c3, 0, 0.3));
    M.board.opacity = solid; boards.forEach(o => { o.visible = solid > 0.01; o.castShadow = solid > 0.9; }); M.board.depthWrite = solid > 0.9;
    wires.forEach(o => { if (c3 > 0.3) o.visible = false; });
    // interior
    floors.forEach(o => grow(o, eo(rng(c3, 0.15 + o.userData.t, 0.4 + o.userData.t)), 'x'));
    furn.forEach(f => { const v = eo(rng(c3, 0.3 + f.t * 0.7, 0.5 + f.t * 0.7)); f.o.visible = v > 0; f.o.position.y = (1 - v) * 1.6; });
    M.lamp.emissiveIntensity = 1.4 * rng(c3, 0.8, 0.95); lamps.forEach(o => { o.visible = c3 > 0.75 && c6 < 0.2; });
    // engineering
    const xr = 1 - rng(c4, 0.85, 1);
    sys.forEach(s => grow(s.o, eo(rng(c4, 0.12 + s.t, 0.35 + s.t)) * xr, s.ax));
    // permits
    permit.material.opacity = eo(rng(c5, 0.1, 0.3)) * 0.92; permit.scale.setScalar(lerp(1.5, 1, eo(rng(c5, 0.1, 0.3))));
    approved.material.opacity = eo(rng(c5, 0.5, 0.7)) * 0.92; approved.scale.setScalar(lerp(1.5, 1, eo(rng(c5, 0.5, 0.7))));
    checks.forEach(c => { const v = eo(rng(c5, c.t, c.t + 0.15)) * (1 - rng(c5, 0.9, 1)); c.o.visible = v > 0; c.o.scale.setScalar(Math.max(v, 1e-4)); });
  }
  function render() { r.render(scene, cam); }
  function resize(w, h, off = 0, offY = 0) { VW = w; VH = h; r.setSize(w, h, false); cam.aspect = w / h; off || offY ? cam.setViewOffset(w, h, -off, offY, w, h) : cam.clearViewOffset(); cam.updateProjectionMatrix(); }
  function project(x, y, z) { tmp.set(x, y, z).project(cam); return { x: (tmp.x + 1) / 2 * VW, y: (1 - tmp.y) / 2 * VH, front: tmp.z < 1 }; }
  function still(p, w, h, z = 0.85) { const keep = [VW, VH]; r.setPixelRatio(1); resize(w, h); zoom = z; set(p); render(); zoom = 1; const u = canvas.toDataURL('image/png'); r.setPixelRatio(Math.min(devicePixelRatio, 1.75)); resize(...keep); return u; }
  function dispose() { scene.traverse(o => { o.geometry?.dispose(); const m = o.material; (Array.isArray(m) ? m : m ? [m] : []).forEach(x => { x.map?.dispose(); x.dispose(); }); }); r.dispose(); }
  return { set, render, resize, project, still, dispose, setZoom: z => { zoom = z; } };
}
