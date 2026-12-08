// CSA Z8000 page hero, rebuilt on a real plan (Sandy 9 Dec 12:56 AM IST: "pick a real floor plan, and then build on that").
// The model is Vida Medical Clinic in Vancouver, drawn and built by Medico: the plan (csa-z8000-standard/vida-plan.webp) is the
// floor, and every wall, sink, exam table, chair and counter sits where that plan puts it. Opens on the finished clinic with the
// rooms named, then puts one CSA Z8000 point in focus per chapter: the plan, waiting in view of reception, the accessible
// washroom, a hand-hygiene sink in every exam room, sound-insulated exam walls, supply air to every room, commissioning.
// It ends on the real Vida exam room (con-real figure in the page). Same API as con-build / lab-suite, driven by con-scroll.js.
import { W as Renderer, l as SRGB, o as ACES, P as PCFSoft, S as Scene, p as PerspCam, H as HemiLight, D as DirLight,
  d as StdMat, G as Group, V as Vec3, M as Mesh, B as BoxGeo, b as PlaneGeo, g as BasicMat, k as CanvasTex, h as SphereGeo,
  u as InstMesh, v as Obj3D, a as PMREM } from './three.module.BIpL_u75.js';
import { R as RoomEnv } from './RoomEnvironment.DTAE0OLq.js';

const cl = t => Math.min(Math.max(t, 0), 1), rng = (t, a, b) => cl((t - a) / (b - a)), eo = t => 1 - (1 - t) ** 3, ss = t => t * t * (3 - 2 * t);
const lerp = (a, b, t) => a + (b - a) * t, fr = x => x - Math.floor(x), rnd = i => fr(Math.sin(i * 127.1 + 311.7) * 43758.5453);
export const PH = { hero: [0, 0.04], ch: [[0.04, 0.16], [0.16, 0.28], [0.28, 0.4], [0.4, 0.52], [0.52, 0.64], [0.64, 0.76], [0.76, 0.88]], real: [0.9, 0.98] };
const chp = (p, i) => rng(p, PH.ch[i][0], PH.ch[i][1]);
const H = 1.9, K = 0.0118; // plan scale: metres per plan pixel (Exam 1 is 8'-7" = 222 px)
const PLAN = new URL('../csa-z8000-standard/vida-plan-sheet.webp', import.meta.url).href, U0 = 36, V0 = 156, CW = 812, CH = 1350; // crop of the plan that holds the clinic; the sheet is drawn by _tools/z8000-2026-12-09/sheet.py (ezdxf) at 2x this crop
// plan pixel (u right, v down) -> world [x, z]; the plan is turned a quarter so its long side runs across the screen
const X = v => (v - 800) * K, Z = u => (463 - u) * K;
// walls traced from the plan [u1, v1, u2, v2]; door openings are the gaps
const WALLS = [[60, 172, 155, 172], [300, 172, 620, 172], [60, 172, 60, 1490], [60, 1490, 830, 1490], [620, 172, 620, 525], [620, 525, 830, 525], [830, 525, 830, 1490],
  [60, 470, 285, 470], [280, 470, 280, 555], [60, 637, 280, 637], [225, 637, 225, 805], [60, 897, 225, 897], [225, 897, 225, 1085], [60, 1155, 225, 1155], [225, 1155, 225, 1240], [45, 1240, 225, 1240],
  [398, 530, 620, 530], [398, 530, 398, 775], [398, 775, 535, 775], [605, 775, 620, 775], [700, 775, 830, 775],
  [320, 900, 490, 900], [560, 900, 600, 900], [665, 900, 830, 900], [320, 900, 320, 1350], [320, 1070, 830, 1070], [580, 900, 580, 1070],
  [320, 1350, 340, 1350], [410, 1350, 625, 1350], [540, 1070, 540, 1350], [625, 1350, 830, 1350], [625, 1350, 625, 1490], [330, 1420, 625, 1420]];
const PRIV = 26; // the wall between Exam 4 and Exam 5
// rooms [name, u0, v0, u1, v1, colour, chapter it is in focus, show name]
const ROOMS = [['Waiting', 62, 175, 300, 468, 0x9b83d6, 1, 1], ['Reception', 300, 175, 618, 470, 0x9b83d6, 1, 1], ['Accessible washroom', 62, 472, 278, 635, 0x1f6fd1, 2, 1],
  ['Exam 1', 400, 532, 618, 773, 0x5aa7ef, 4, 1], ['Exam 2', 622, 542, 828, 773, 0x5aa7ef, 4, 1], ['Exam 3', 62, 639, 223, 895, 0x5aa7ef, 4, 1], ['Exam 4', 322, 902, 578, 1068, 0x5aa7ef, 4, 1],
  ['Exam 5', 582, 902, 828, 1068, 0x5aa7ef, 4, 1], ['Exam 6', 62, 899, 223, 1153, 0x5aa7ef, 4, 1], ['Exam 7', 322, 1072, 538, 1348, 0x5aa7ef, 4, 1],
  ['Staff area', 542, 1072, 828, 1348, 0x7d8a96, 0, 1], ["Doctors' office", 627, 1352, 828, 1488, 0x7d8a96, 0, 1], ['Check-in', 700, 778, 828, 888, 0x2fb38a, 0, 0]];
const SINKS = [[428, 562], [640, 560], [190, 655], [190, 915], [345, 925], [805, 935], [497, 1090]]; // one per exam room, where the plan draws it
// exam tables [u, v, along v?] and counters [u1, v1, u2, v2] (centre line) from the plan
const BEDS = [[585, 620, 1], [800, 615, 1], [100, 815, 1], [100, 1075, 1], [515, 1035, 0], [645, 1035, 0], [505, 1270, 1]];
const COUNTERS = [[423, 545, 423, 715], [645, 555, 645, 715], [75, 662, 215, 662], [75, 922, 215, 922], [345, 915, 345, 1055], [805, 915, 805, 1055], [335, 1095, 530, 1095],
  [358, 195, 358, 355], [395, 405, 530, 405], [520, 197, 612, 197], [640, 1465, 820, 1465], [557, 1095, 760, 1095]];
// camera: hero, then per chapter [target x, target z, azimuth, polar, distance]
const CAMS = [[1.0, 0.2, 24, 44, 44], [0.6, 0.2, 8, 16, 44], [-5.0, 1.6, 22, 36, 31], [-3.0, 2.4, 20, 36, 27], [0.8, 0.4, 18, 34, 38], [2.2, -0.4, 20, 40, 34], [0.8, 0.2, 24, 44, 38], [1.0, 0.2, 28, 38, 42]];

const canvasTex = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new CanvasTex(c); t.colorSpace = SRGB; t.anisotropy = 8; return t; };
const pillTex = (txt, dot = '#1a73bb', bg = '#ffffff', fg = '#0b1a33') => { const m = document.createElement('canvas').getContext('2d'); m.font = '700 58px Inter, Arial, sans-serif'; const cw = Math.ceil(m.measureText(txt).width) + 140;
  return canvasTex(cw, 128, x => { x.fillStyle = bg; x.beginPath(); x.roundRect(4, 10, cw - 8, 108, 54); x.fill(); x.fillStyle = dot; x.beginPath(); x.arc(60, 64, 15, 0, 7); x.fill();
    x.fillStyle = fg; x.font = '700 58px Inter, Arial, sans-serif'; x.textBaseline = 'middle'; x.fillText(txt, 96, 68); }); };
const ringTex = col => canvasTex(256, 256, x => { x.strokeStyle = col; x.lineWidth = 14; x.beginPath(); x.arc(128, 128, 110, 0, 7); x.stroke(); });
const dashTex = col => canvasTex(512, 64, x => { x.fillStyle = col; for (let i = 0; i < 8; i++) x.fillRect(i * 64 + 8, 22, 40, 20); });

export function createBuild(canvas, opts = {}) {
  const r = new Renderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
  r.setPixelRatio(Math.min(devicePixelRatio, 1.75)); r.outputColorSpace = SRGB; r.toneMapping = ACES; r.shadowMap.enabled = true; r.shadowMap.type = PCFSoft;
  const scene = new Scene(); const pm = new PMREM(r); scene.environment = pm.fromScene(new RoomEnv(), 0.04).texture; scene.environmentIntensity = 0.55; pm.dispose();
  const cam = new PerspCam(30, 1, 0.1, 200);
  scene.add(new HemiLight(0xeef4fb, 0x1b2733, 0.9));
  const sun = new DirLight(0xffffff, 2.2); sun.position.set(-8, 16, 10); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -12, right: 12, top: 12, bottom: -12, near: 1, far: 50 }); sun.shadow.bias = -4e-4; sun.shadow.normalBias = 0.03; sun.shadow.radius = 3; scene.add(sun);
  const mat = (c, o = {}) => new StdMat({ color: c, roughness: 0.7, metalness: 0, ...o });
  const M = { slab: mat(0x1c2a3c), panel: mat(0xf4f6f3, { roughness: 0.5 }), cap: mat(0x1d3048, { roughness: 0.6 }), white: mat(0xffffff, { roughness: 0.45 }),
    steel: mat(0xd5dce3, { metalness: 0.75, roughness: 0.28 }), top: mat(0xf3f5f7, { metalness: 0.1, roughness: 0.25 }), oak: mat(0xd8c3a5, { roughness: 0.55 }), vinyl: mat(0x3c4652, { roughness: 0.5 }),
    seat: mat(0x5b7fa6, { roughness: 0.7 }), dark: mat(0x27303a, { roughness: 0.4 }), plant: mat(0x3f8f5a, { roughness: 0.8 }), green: mat(0x17936a),
    stud: mat(0xb9c3cc, { metalness: 0.7, roughness: 0.35 }), batt: mat(0xf2d27a, { roughness: 0.95 }), board: mat(0xf4f6f8, { roughness: 0.6 }),
    poly: new StdMat({ color: 0x5fa4dd, roughness: 0.2, transparent: true, opacity: 0.85, depthWrite: false }),
    diff: new StdMat({ color: 0xffffff, emissive: 0x7cc0f0, emissiveIntensity: 0, roughness: 0.5 }), ret: new StdMat({ color: 0xffffff, emissive: 0xf0a34a, emissiveIntensity: 0, roughness: 0.5 }) };
  const box = (w, h, d, m, x = 0, y = 0, z = 0, sh = true) => { const g = new BoxGeo(w, h, d); g.translate(0, h / 2, 0); const o = new Mesh(g, m); o.position.set(x, y, z); o.castShadow = sh; o.receiveShadow = true; return o; };
  const run = (x1, z1, x2, z2, y, t, h, m) => { const len = Math.hypot(x2 - x1, z2 - z1) + t, g = new BoxGeo(len, h, t); g.translate(len / 2 - t / 2, h / 2, 0); const o = new Mesh(g, m); o.position.set(x1, y, z1); o.rotation.y = -Math.atan2(z2 - z1, x2 - x1); o.castShadow = true; o.receiveShadow = true; return o; };
  const urun = (u1, v1, u2, v2, y, t, h, m) => run(X(v1), Z(u1), X(v2), Z(u2), y, t, h, m);
  const add = o => { scene.add(o); return o; };
  const label = (tex, h, x, y, z) => { const o = add(new Mesh(new PlaneGeo(h * tex.image.width / tex.image.height, h), new BasicMat({ map: tex, transparent: true, opacity: 0, depthWrite: false, depthTest: false }))); o.renderOrder = 9; o.position.set(x, y, z); return o; };
  const flat = (tex, w, h, x, y, z) => { const o = add(new Mesh(new PlaneGeo(w, h), new BasicMat({ map: tex, transparent: true, opacity: 0, depthWrite: false }))); o.rotation.x = -Math.PI / 2; o.position.set(x, y, z); return o; };

  // floor: the real plan, drawn dark on a warm floor; it reads strongest in the plan chapter
  const fc = document.createElement('canvas'); fc.width = CW * 2; fc.height = CH * 2; const fx = fc.getContext('2d');
  const ftex = new CanvasTex(fc); ftex.colorSpace = SRGB; ftex.anisotropy = 8;
  const floorM = new StdMat({ map: ftex, roughness: 0.6 }); let planImg = null, planK = -1;
  const paintFloor = k => { if (Math.abs(k - planK) < 0.02) return; planK = k; fx.fillStyle = '#ece6dc'; fx.fillRect(0, 0, CW * 2, CH * 2);
    if (planImg) { fx.globalAlpha = 0.5 + 0.5 * k; fx.drawImage(planImg, 0, 0, CW * 2, CH * 2); fx.globalAlpha = 1; } ftex.needsUpdate = true; };
  paintFloor(0);
  const img = new Image(); img.onload = () => { planImg = img; planK = -1; paintFloor(0); r.render(scene, cam); }; img.src = PLAN;
  add(box(CH * K + 0.6, 0.3, CW * K + 0.6, M.slab, X(V0 + CH / 2), -0.3, Z(U0 + CW / 2), false));
  const fl = add(new Mesh(new PlaneGeo(CW * K, CH * K), floorM)); fl.rotation.set(-Math.PI / 2, 0, Math.PI / 2); fl.position.set(X(V0 + CH / 2), 0.012, Z(U0 + CW / 2)); fl.receiveShadow = true;

  const zones = ROOMS.map(([n, u0, v0, u1, v1, col], i) => { const o = add(box((v1 - v0) * K - 0.06, 0.02, (u1 - u0) * K - 0.06, new StdMat({ color: col, transparent: true, opacity: 0, depthWrite: false }), X((v0 + v1) / 2), 0.02, Z((u0 + u1) / 2), false)); o.userData.i = i; return o; });
  const walls = WALLS.map(w => add(urun(...w, 0, 0.12, H, M.panel)));
  const caps = WALLS.map(w => add(urun(...w, H, 0.15, 0.05, M.cap)));
  // furniture where the plan draws it
  const furn = add(new Group());
  const bed = (u, v, along) => { const g = new Group(); g.position.set(X(v), 0, Z(u)); g.rotation.y = along ? Math.PI / 2 : 0;
    g.add(box(0.6, 0.55, 1.7, M.white), box(0.66, 0.12, 1.78, M.vinyl, 0, 0.55, 0), box(0.5, 0.1, 0.3, M.white, 0, 0.67, -0.66)); const b = box(0.66, 0.1, 0.5, M.vinyl, 0, 0.62, -0.6); b.rotation.x = 0.4; g.add(b); return g; };
  BEDS.forEach(b => furn.add(bed(...b)));
  COUNTERS.forEach(([u1, v1, u2, v2], i) => { const h = i === 8 ? 1.05 : 0.9; furn.add(urun(u1, v1, u2, v2, 0, 0.6, h - 0.04, i > 6 ? M.oak : M.white), urun(u1, v1, u2, v2, h - 0.04, 0.62, 0.04, M.top)); });
  const chair = (u, v, ry) => { const g = new Group(); g.position.set(X(v), 0, Z(u)); g.rotation.y = ry; g.add(box(0.46, 0.42, 0.46, M.seat), box(0.46, 0.46, 0.08, M.seat, 0, 0.42, -0.19), box(0.48, 0.04, 0.48, M.dark)); return g; };
  for (let i = 0; i < 6; i++) furn.add(chair(95, 205 + i * 40, 0)); // waiting, along the window wall
  for (let i = 0; i < 4; i++) furn.add(chair(150 + i * 40, 440, -Math.PI / 2)); // waiting, facing reception
  for (const [u, v] of [[410, 250], [545, 215], [470, 370]]) furn.add(chair(u, v, Math.PI / 2));
  furn.add(box(1.9, 0.74, 0.9, M.oak, X(1215), 0, Z(700)), box(0.5, 0.9, 0.5, M.plant, X(430), 0, Z(560)));
  for (let i = 0; i < 4; i++) furn.add(chair(655, 1165 + i * 33, Math.PI), chair(745, 1165 + i * 33, 0));
  for (const [u, v] of [[445, 650], [690, 650], [150, 760], [150, 1020], [440, 985], [700, 985], [410, 1180]]) { const g = new Group(); g.position.set(X(v), 0, Z(u)); g.add(box(0.06, 0.45, 0.06, M.dark), box(0.4, 0.08, 0.4, M.seat, 0, 0.45, 0), box(0.46, 0.04, 0.46, M.dark)); furn.add(g); }
  furn.add(box(0.4, 0.42, 0.65, M.white, X(505), 0, Z(105)), box(0.5, 0.86, 0.45, M.white, X(500), 0, Z(235))); // accessible washroom: toilet and sink
  // hand-hygiene sinks: basin, tap and dispenser on each exam room's counter
  SINKS.forEach(([u, v]) => { const g = new Group(); g.position.set(X(v), 0, Z(u)); g.add(box(0.4, 0.03, 0.34, M.steel, 0, 0.9, 0), box(0.04, 0.28, 0.04, M.steel, 0, 0.9, 0.12), box(0.12, 0.22, 0.08, M.white, 0.3, 1.15, 0.15)); furn.add(g); });
  const rings = SINKS.map(([u, v]) => flat(ringTex('#2fb38a'), 1.0, 1.0, X(v), 0.06, Z(u)));
  const tags = SINKS.map(([u, v]) => label(pillTex('Hand-hygiene sink', '#2fb38a'), 0.4, X(v), 1.75, Z(u)));
  // accessible washroom: the turning circle drawn on the plan
  const turn = flat(ringTex('#1f6fd1'), 1.6, 1.6, X(560), 0.06, Z(170));
  // waiting in view: sight lines from the reception desk to the waiting chairs
  const sight = [[195, 260], [140, 440], [95, 340]].map(([u, v]) => { const x0 = X(330), z0 = Z(450), x1 = X(v), z1 = Z(u), len = Math.hypot(x1 - x0, z1 - z0); const o = flat(dashTex('#9b83d6'), len, 0.14, (x0 + x1) / 2, 0.08, (z0 + z1) / 2); o.rotation.z = Math.atan2(-(z1 - z0), x1 - x0); return o; });
  // exploded acoustic wall between Exam 4 and Exam 5: studs, insulation, two layers of board each side
  const pw = WALLS[PRIV], lay = add(new Group()); lay.position.set(X((pw[1] + pw[3]) / 2), 0, Z(pw[0])); const LEN = (pw[3] - pw[1]) * K;
  const LAY = [['stud', 0], ['batt', 0], ['board', -0.09], ['board', -0.12], ['board', 0.09], ['board', 0.12]].map(([k, z]) => { const o = k === 'stud' ? new Group() : box(LEN, H - 0.05, 0.025, M[k]);
    if (k === 'stud') for (let i = 0; i < 4; i++) o.add(box(0.04, H - 0.05, 0.09, M.stud, -LEN / 2 + 0.1 + i * 0.6, 0, 0)); if (k === 'batt') o.scale.set(0.95, 1, 3.2); o.userData.z = z; lay.add(o); return o; });
  const waves = [0, 1, 2].map(i => { const o = add(new Mesh(new PlaneGeo(1, 1), new BasicMat({ map: ringTex('#7cc0f0'), transparent: true, opacity: 0, depthWrite: false }))); o.position.set(X(985), 1.2, Z(450)); o.userData.i = i; return o; });
  // supply diffusers and a return grille in every room, for the air chapter
  const DIFF = ROOMS.filter(r => r[0] !== 'Check-in').map(([, u0, v0, u1, v1]) => [X((v0 + v1) / 2), Z((u0 + u1) / 2)]);
  DIFF.forEach(([x, z]) => { add(box(0.6, 0.05, 0.6, M.diff, x, H - 0.03, z, false)); add(box(0.5, 0.05, 0.3, M.ret, x + 0.7, H - 0.03, z, false)); });
  const dummy = new Obj3D(), N = 300; const air = add(new InstMesh(new SphereGeo(0.04, 6, 4), new BasicMat({ color: 0x3f9ee8, transparent: true, opacity: 0.9 }), N)); air.frustumCulled = false;
  // working clinic (accordion clip only): Exam 7 sealed off in hoarding with a negative-air machine
  const hoard = add(new Group());
  hoard.add(urun(336, 1086, 336, 1334, 0, 0.06, H + 0.35, M.poly), urun(336, 1086, 524, 1086, 0, 0.06, H + 0.35, M.poly), urun(524, 1086, 524, 1334, 0, 0.06, H + 0.35, M.poly), urun(336, 1334, 524, 1334, 0, 0.06, H + 0.35, M.poly),
    box(0.7, 0.75, 0.55, M.dark, X(1300), 0, Z(380)), box(0.22, 1.6, 0.22, M.steel, X(1300), 0.75, Z(380)), box(0.9, 0.006, 0.7, M.seat, X(1385), 0.03, Z(375), false));
  // names and commissioning ticks
  const names = ROOMS.map(([n, u0, v0, u1, v1, col, , show]) => show ? label(pillTex(n, '#' + col.toString(16).padStart(6, '0')), 0.5, X((v0 + v1) / 2), H + 0.9, Z((u0 + u1) / 2)) : null);
  const ticks = ROOMS.map(([, u0, v0, u1, v1], i) => { const g = new Group(); g.position.set(X((v0 + v1) / 2), H + 0.3, Z((u0 + u1) / 2) - 0.6); g.add(box(0.7, 0.08, 0.7, M.green, 0, 0, 0, false));
    const a = box(0.1, 0.04, 0.26, M.white, -0.1, 0.08, 0.05, false); a.rotation.y = Math.PI / 4; const b = box(0.1, 0.04, 0.48, M.white, 0.1, 0.08, -0.03, false); b.rotation.y = -Math.PI / 4; g.add(a, b); add(g); return { o: g, t: 0.06 + i * 0.055 }; });

  let VW = 1, VH = 1, zoom = 1, P = 0, T = 0, T0 = performance.now(), raf = 0, vis = true, C = [0, 0, 0, 0, 0, 0, 0], FIN = 1, D = 30, OV = null, RENO = 0;
  const tmp = new Vec3(), look = new Vec3();
  const io = new IntersectionObserver(es => { vis = es[0].isIntersecting; loop(); }); io.observe(canvas);
  function airFrame() {
    const c = C, sup = (1 - RENO) * Math.max(FIN * 0.5, rng(c[5], 0.12, 0.35) * (1 - rng(c[5], 0.92, 1))) * (1 - rng(P, 0.86, 0.9));
    for (let i = 0; i < N; i++) { const [dx, dz] = DIFF[i % DIFF.length], f = fr(T * 0.3 + rnd(i)), a = rnd(i * 3) * 6.283, rr = f * 0.8;
      dummy.position.set(dx + Math.cos(a) * rr, H - 0.1 - f * (H - 0.3), dz + Math.sin(a) * rr); dummy.scale.setScalar(sup > 0.01 ? Math.sin(Math.PI * f) * sup + 1e-4 : 1e-4); dummy.updateMatrix(); air.setMatrixAt(i, dummy.matrix); }
    air.instanceMatrix.needsUpdate = true;
    const pa = rng(c[4], 0.25, 0.5) * (1 - rng(c[4], 0.9, 1));
    waves.forEach(o => { const f = fr(T * 0.6 + o.userData.i / 3); o.scale.setScalar(0.3 + f * 1.4); o.material.opacity = pa * (1 - f); o.visible = pa > 0.01; o.quaternion.copy(cam.quaternion); });
    const hh = rng(c[3], 0.2, 0.45) * (1 - rng(c[3], 0.92, 1)); rings.forEach((o, i) => { o.material.opacity = hh * (0.55 + 0.45 * Math.sin(T * 3 + i)); o.visible = hh > 0.01; });
    const sl = rng(c[1], 0.3, 0.55) * (1 - rng(c[1], 0.92, 1)); sight.forEach((o, i) => { o.material.opacity = sl * (0.6 + 0.4 * Math.sin(T * 3 + i)); o.visible = sl > 0.01; });
  }
  function set(p) {
    P = p; FIN = 1 - ss(rng(p, 0.02, 0.07)); C = [0, 1, 2, 3, 4, 5, 6].map(i => chp(p, i)); const c = C, asp = Math.max(1, 1.35 / (VW / VH));
    let [tx, tz, az, po, di] = CAMS[0];
    for (let i = 0; i < 7; i++) { const k = ss(rng(p, PH.ch[i][0] - 0.035, PH.ch[i][0] + 0.03)), q = CAMS[i + 1]; tx = lerp(tx, q[0], k); tz = lerp(tz, q[1], k); az = lerp(az, q[2], k); po = lerp(po, q[3], k); di = lerp(di, q[4], k); }
    az += 4 * Math.sin(p * Math.PI * 2); look.set(tx, 0.7, tz);
    const A = az * Math.PI / 180, PO = po * Math.PI / 180; D = di * asp * zoom * (VW < 768 ? 0.82 : 1);
    cam.position.set(look.x + Math.sin(PO) * Math.sin(A) * D, look.y + Math.cos(PO) * D, look.z + Math.sin(PO) * Math.cos(A) * D); cam.lookAt(look);
    if (OV) { const [ox, oy, oz, oa, op, od] = OV, a2 = oa * Math.PI / 180, p2 = op * Math.PI / 180; D = od * 1.15; look.set(ox, oy, oz); cam.position.set(ox + Math.sin(p2) * Math.sin(a2) * od, oy + Math.cos(p2) * od, oz + Math.sin(p2) * Math.cos(a2) * od); cam.lookAt(look); }
    const foc = i => rng(c[i], 0, 0.15) * (1 - rng(c[i], 0.92, 1)), anyF = Math.max(...[1, 2, 3, 4, 5].map(foc));
    // chapter 0: the walls drop to the plan, then stand back up on it
    const down = eo(rng(c[0], 0.08, 0.35)) * (1 - eo(rng(c[0], 0.62, 0.95))), wh = 1 - down * 0.97;
    paintFloor(down);
    walls.forEach((o, i) => { o.scale.y = wh; caps[i].position.y = H * wh; o.visible = caps[i].visible = true; });
    furn.visible = wh > 0.3; furn.scale.y = Math.max(wh, 0.01);
    zones.forEach(o => { const i = o.userData.i, ch = ROOMS[i][6], sweep = rng(c[0], 0.35 + i * 0.03, 0.47 + i * 0.03) * (1 - rng(c[1], 0, 0.2)), f = ch ? foc(ch) : 0;
      o.material.opacity = Math.max(0.45 * sweep, 0.42 * f, 0.16 * FIN); o.visible = o.material.opacity > 0.01; });
    const ex = eo(rng(c[4], 0.05, 0.3)) * (1 - eo(rng(c[4], 0.85, 1)));
    walls[PRIV].visible = caps[PRIV].visible = ex < 0.02; lay.visible = ex >= 0.02; LAY.forEach((o, i) => { o.position.z = (i - 2.5) * 0.4 * ex + o.userData.z * (1 - ex); });
    const ls = D / zoom / asp / 23;
    tags.forEach((o, i) => { const v = eo(rng(c[3], 0.25 + i * 0.07, 0.4 + i * 0.07)) * (1 - rng(c[3], 0.92, 1)); o.material.opacity = v; o.visible = v > 0; o.quaternion.copy(cam.quaternion); o.scale.setScalar(ls * 0.85); });
    turn.material.opacity = Math.max(0.5 * FIN, 0.9 * rng(c[2], 0.2, 0.45) * (1 - rng(c[2], 0.92, 1))); turn.visible = turn.material.opacity > 0.01;
    M.diff.emissiveIntensity = 0.9 * Math.max(FIN * 0.5, rng(c[5], 0.1, 0.3)); M.ret.emissiveIntensity = Math.max(FIN * 0.4, rng(c[5], 0.35, 0.55));
    hoard.visible = RENO > 0.01; hoard.position.y = (1 - eo(RENO)) * 1.2;
    names.forEach((o, i) => { if (!o) return; const ch = ROOMS[i][6], f = ch ? foc(ch) : 0, base = Math.max(FIN, rng(c[0], 0.75, 0.95) * (1 - rng(c[6], 0, 0.1) * 0.6));
      o.material.opacity = Math.max(anyF > 0.3 ? 0.28 * base : base, f) * wh; o.visible = o.material.opacity > 0.01; o.quaternion.copy(cam.quaternion); o.scale.setScalar(ls); });
    ticks.forEach(t => { const v = eo(rng(c[6], t.t, t.t + 0.15)); t.o.visible = v > 0; t.o.scale.setScalar(Math.max(v, 1e-4) * Math.max(1, ls)); });
    airFrame(); loop();
  }
  function loop() { cancelAnimationFrame(raf); if (!(vis && P < 0.9)) return; raf = requestAnimationFrame(now => { T = (now - T0) / 1000; airFrame(); r.render(scene, cam); loop(); }); }
  function render() { r.render(scene, cam); }
  function resize(w, h, off = 0, offY = 0) { VW = w; VH = h; r.setSize(w, h, false); cam.aspect = w / h; off || offY ? cam.setViewOffset(w, h, -off, offY, w, h) : cam.clearViewOffset(); cam.updateProjectionMatrix(); }
  function project(x, y, z) { tmp.set(x, y, z).project(cam); return { x: (tmp.x + 1) / 2 * VW, y: (1 - tmp.y) / 2 * VH, front: tmp.z < 1 }; }
  function still(p, w, h, z = 0.85, t = 1.3) { const keep = [VW, VH], kt = T; r.setPixelRatio(1); resize(w, h); zoom = z; T = t; set(p); render(); zoom = 1; T = kt; const u = canvas.toDataURL('image/png'); r.setPixelRatio(Math.min(devicePixelRatio, 1.75)); resize(...keep); return u; }
  function frame(p, w, h, cv, t = 0, reno = 0) { const keep = [VW, VH], kt = T; r.setPixelRatio(1); r.setClearColor(0x040d1c, 1); resize(w, h); OV = cv; T = t; RENO = reno; set(p); render(); OV = null; RENO = 0; T = kt; const u = canvas.toDataURL('image/jpeg', 0.92); r.setClearColor(0x000000, 0); r.setPixelRatio(Math.min(devicePixelRatio, 1.75)); resize(...keep); return u; }
  function dispose() { cancelAnimationFrame(raf); io.disconnect(); scene.traverse(o => { o.geometry?.dispose(); const m = o.material; (Array.isArray(m) ? m : m ? [m] : []).forEach(x => { x.map?.dispose(); x.dispose(); }); }); scene.environment?.dispose(); r.dispose(); }
  return { frame, set, render, resize, project, still, dispose, setZoom: z => { zoom = z; } };
}
