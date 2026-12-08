// CSA Z8000 page hero (Sandy 9 Dec 1:51 AM IST: build it on a real Medico clinic from its construction drawings).
// The model is a Medico clinic and pharmacy in Vancouver, traced to scale from its construction drawing (clinic layout plan,
// 1/4" = 1'-0"): walls, rooms, MOA desks, the 30-seat waiting area and the fixture pins come from csa-z8000-standard/z8k-plan.json
// (exported from the traced model by _tools/z8000-2026-12-09/plan2json.py). Opens on the finished clinic with the rooms named,
// then puts one CSA Z8000 point in focus per chapter: the plan, waiting in view of the MOA desks, the accessible washroom,
// hand-hygiene sinks in the treatment and cosmetic rooms, speech-private exam walls, fresh air, commissioning.
// The clinic is not open yet, so it ends on the finished model, not a photo, and the page does not name it.
// Same API as con-build / lab-suite, driven by con-scroll.js. frame() also renders the accordion clips (one per row).
import { W as Renderer, l as SRGB, o as ACES, P as PCFSoft, S as Scene, p as PerspCam, H as HemiLight, D as DirLight,
  d as StdMat, G as Group, V as Vec3, M as Mesh, B as BoxGeo, b as PlaneGeo, g as BasicMat, k as CanvasTex, h as SphereGeo,
  u as InstMesh, v as Obj3D, a as PMREM, e as BufGeo, F as BufAttr } from './three.module.BIpL_u75.js';
import { R as RoomEnv } from './RoomEnvironment.DTAE0OLq.js';

const cl = t => Math.min(Math.max(t, 0), 1), rng = (t, a, b) => cl((t - a) / (b - a)), eo = t => 1 - (1 - t) ** 3, ss = t => t * t * (3 - 2 * t);
const lerp = (a, b, t) => a + (b - a) * t, fr = x => x - Math.floor(x), rnd = i => fr(Math.sin(i * 127.1 + 311.7) * 43758.5453);
export const PH = { hero: [0, 0.04], ch: [[0.04, 0.16], [0.16, 0.28], [0.28, 0.4], [0.4, 0.52], [0.52, 0.64], [0.64, 0.76], [0.76, 0.88]], real: [0.9, 0.98] };
const chp = (p, i) => rng(p, PH.ch[i][0], PH.ch[i][1]);
const DATA = await fetch(new URL('../csa-z8000-standard/z8k-plan.json', import.meta.url)).then(r => r.json());
const WS = 1.25, H = 1.524 * WS; // the traced walls are cut at 5'-0"; shown a little taller so rooms read as rooms
const X0 = -19, X1 = 19, Z0 = -11, Z1 = 11; // plan extent (m)
const COL = { EXAM: 0x5aa7ef, TREA: 0x2fb38a, COSM: 0x2fb38a, ACCE: 0x1f6fd1, WASH: 0x1f6fd1, UTIL: 0xe0a03a, STAF: 0x7d8a96 };
const FOCUS = { EXAM: 4, TREA: 3, COSM: 3, ACCE: 2, WASH: 0, UTIL: 0, STAF: 0 };
const SINKS = DATA.pins.slice(0, 2); // pins 1: the hand-hygiene sinks the drawing shows in Treatment 1 and Cosmetic 2
const ACC = [8.86, 3.25], UTIL = [-12.49, 5.75];
const MOA = [6.9, -0.6], SEATS = [[12.29, -2.77], [9.55, -1.25], [9.55, -0.7], [12.37, -0.53], [13.13, -0.75]];
const PRIV = [-7.87, -5.18, -2.8]; // the wall between Exam 5 and Exam 6 [x1, x2, z]
// room names [text, x, z, chapter in focus, shown on the finished clinic]
const NAMES = [['Waiting, 30 seats', 11.4, -1.7, 1, 1], ['MOA desks', 3.4, -0.4, 1, 1], ['Intake', 6.12, 2.59, 1, 0], ['Pharmacy', 12.2, 4.7, 0, 1],
  ['Accessible washroom', ...ACC, 2, 1], ['Utility / janitor', ...UTIL, 0, 1], ['Staff lounge', -15.53, 4.83, 0, 1], ['10 exam rooms', -9.6, -4.4, 0, 1],
  ['Treatment 1', -4.89, 2.63, 3, 1], ['Cosmetic', 0.81, 3.78, 3, 0], ['Treatment 3', 0.97, 8.12, 3, 0], ['Treatment 4', 3.73, 8.1, 3, 0],
  ['Exam 5', -6.53, -4.24, 4, 0], ['Exam 6', -6.53, -1.35, 4, 0]];
// camera: hero, then per chapter [target x, target z, azimuth, polar, distance]
const CAMS = [[-4.5, 0.4, 14, 42, 60], [-3.5, 0.2, 2, 12, 62], [5.0, -0.8, 22, 40, 48], [3.6, 3.0, 18, 38, 42], [-4.6, 5.0, 12, 38, 44], [-9.0, -2.6, 22, 40, 38], [-3.5, 0.4, 14, 44, 56], [-3.5, 0.4, 20, 40, 58]];

// phones: wide shots show the whole clinic, close-ups move in on the point the chapter is about
const PF = [1.25, 1.25, 0.62, 0.58, 0.62, 0.58, 1.15, 1.25], PX = [3, 3, 0.5, 3.4, 0.6, 0.4, 3, 3];
const canvasTex = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new CanvasTex(c); t.colorSpace = SRGB; t.anisotropy = 8; return t; };
const pillTex = (txt, dot = '#1a73bb', bg = '#ffffff', fg = '#0b1a33') => { const m = document.createElement('canvas').getContext('2d'); m.font = '700 58px Inter, Arial, sans-serif'; const cw = Math.ceil(m.measureText(txt).width) + 140;
  return canvasTex(cw, 128, x => { x.fillStyle = bg; x.beginPath(); x.roundRect(4, 10, cw - 8, 108, 54); x.fill(); x.fillStyle = dot; x.beginPath(); x.arc(60, 64, 15, 0, 7); x.fill();
    x.fillStyle = fg; x.font = '700 58px Inter, Arial, sans-serif'; x.textBaseline = 'middle'; x.fillText(txt, 96, 68); }); };
const ringTex = col => canvasTex(256, 256, x => { x.strokeStyle = col; x.lineWidth = 14; x.beginPath(); x.arc(128, 128, 110, 0, 7); x.stroke(); });
const dashTex = col => canvasTex(512, 64, x => { x.fillStyle = col; for (let i = 0; i < 8; i++) x.fillRect(i * 64 + 8, 22, 40, 20); });
const hex = c => '#' + c.toString(16).padStart(6, '0');
const geo = (p, idx, y) => { const g = new BufGeo(), n = y === undefined ? p.length / 3 : p.length / 2, a = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) if (y === undefined) { a[i * 3] = p[i * 3] / 100; a[i * 3 + 1] = p[i * 3 + 1] / 100; a[i * 3 + 2] = p[i * 3 + 2] / 100; } else { a[i * 3] = p[i * 2] / 100; a[i * 3 + 1] = y; a[i * 3 + 2] = p[i * 2 + 1] / 100; }
  g.setAttribute('position', new BufAttr(a, 3)); g.setIndex(idx); const f = g.toNonIndexed(); f.computeVertexNormals(); return f; };

export function createBuild(canvas, opts = {}) {
  const r = new Renderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
  r.setPixelRatio(Math.min(devicePixelRatio, 1.75)); r.outputColorSpace = SRGB; r.toneMapping = ACES; r.shadowMap.enabled = true; r.shadowMap.type = PCFSoft;
  const scene = new Scene(); const pm = new PMREM(r); scene.environment = pm.fromScene(new RoomEnv(), 0.04).texture; scene.environmentIntensity = 0.55; pm.dispose();
  const cam = new PerspCam(30, 1, 1, 400); // near plane at 1 m: keeps the depth buffer fine enough that floor layers never flicker on phones
  scene.add(new HemiLight(0xeef4fb, 0x1b2733, 0.9));
  const sun = new DirLight(0xffffff, 2.2); sun.position.set(-14, 30, 18); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -24, right: 24, top: 16, bottom: -16, near: 1, far: 90 }); sun.shadow.bias = -4e-4; sun.shadow.normalBias = 0.03; sun.shadow.radius = 3; scene.add(sun);
  const mat = (c, o = {}) => new StdMat({ color: c, roughness: 0.7, metalness: 0, ...o });
  const M = { slab: mat(0x1c2a3c), panel: mat(0xf4f6f3, { roughness: 0.5 }), cap: mat(0x1d3048, { roughness: 0.6 }), white: mat(0xffffff, { roughness: 0.45 }),
    steel: mat(0xd5dce3, { metalness: 0.75, roughness: 0.28 }), oak: mat(0xd8c3a5, { roughness: 0.55 }), seat: mat(0x5b7fa6, { roughness: 0.7 }), dark: mat(0x27303a, { roughness: 0.4 }),
    green: mat(0x17936a), stud: mat(0xb9c3cc, { metalness: 0.7, roughness: 0.35 }), batt: mat(0xf2d27a, { roughness: 0.95 }), board: mat(0xf4f6f8, { roughness: 0.6 }),
    pipe: mat(0x2f7fd6, { metalness: 0.3, roughness: 0.35, emissive: 0x2f8fff, emissiveIntensity: 0.9 }),
    poly: new StdMat({ color: 0x5fa4dd, roughness: 0.2, transparent: true, opacity: 0.85, depthWrite: false }),
    diff: new StdMat({ color: 0xffffff, emissive: 0x7cc0f0, emissiveIntensity: 0, roughness: 0.5 }) };
  const box = (w, h, d, m, x = 0, y = 0, z = 0, sh = true) => { const g = new BoxGeo(w, h, d); g.translate(0, h / 2, 0); const o = new Mesh(g, m); o.position.set(x, y, z); o.castShadow = sh; o.receiveShadow = true; return o; };
  const run = (x1, z1, x2, z2, y, t, h, m) => { const len = Math.hypot(x2 - x1, z2 - z1) + t, g = new BoxGeo(len, h, t); g.translate(len / 2 - t / 2, h / 2, 0); const o = new Mesh(g, m); o.position.set(x1, y, z1); o.rotation.y = -Math.atan2(z2 - z1, x2 - x1); o.castShadow = true; o.receiveShadow = true; return o; };
  const add = o => { scene.add(o); return o; };
  const label = (tex, h, x, y, z) => { const o = add(new Mesh(new PlaneGeo(h * tex.image.width / tex.image.height, h), new BasicMat({ map: tex, transparent: true, opacity: 0, depthWrite: false, depthTest: false }))); o.renderOrder = 9; o.position.set(x, y, z); return o; };
  const flat = (tex, w, h, x, y, z) => { const o = add(new Mesh(new PlaneGeo(w, h), new BasicMat({ map: tex, transparent: true, opacity: 0, depthWrite: false }))); o.rotation.x = -Math.PI / 2; o.position.set(x, y, z); return o; };

  // floor: the plan drawn from the traced walls (ink strengthens in the plan chapter)
  const FW = 2048, FH = Math.round(FW * (Z1 - Z0) / (X1 - X0)), fc = document.createElement('canvas'); fc.width = FW; fc.height = FH; const fx = fc.getContext('2d');
  const px = x => (x - X0) / (X1 - X0) * FW, pz = z => (z - Z0) / (Z1 - Z0) * FH;
  const tri = (p, idx, k, fill) => { fx.fillStyle = fill; fx.beginPath(); for (let i = 0; i < idx.length; i += 3) { for (let j = 0; j < 3; j++) { const v = idx[i + j]; const x = p[v * k] / 100, z = p[v * k + (k - 1)] / 100; j ? fx.lineTo(px(x), pz(z)) : fx.moveTo(px(x), pz(z)); } fx.closePath(); } fx.fill(); };
  const ftex = new CanvasTex(fc); ftex.colorSpace = SRGB; ftex.anisotropy = 8; let planK = -1;
  const paintFloor = k => { if (Math.abs(k - planK) < 0.02) return; planK = k; fx.clearRect(0, 0, FW, FH); tri(DATA.slab.p, DATA.slab.i, 2, '#ece6dc');
    fx.globalAlpha = 0.18 + 0.7 * k; tri(DATA.walls.p, DATA.walls.i, 3, '#22344a'); fx.globalAlpha = 1; ftex.needsUpdate = true; };
  paintFloor(0);
  const slab = add(new Mesh(geo(DATA.slab.p, DATA.slab.i, -0.02), M.slab)); slab.receiveShadow = true;
  const fl = add(new Mesh(new PlaneGeo(X1 - X0, Z1 - Z0), new StdMat({ map: ftex, transparent: true, roughness: 0.6 }))); fl.rotation.x = -Math.PI / 2; fl.position.set((X0 + X1) / 2, 0.012, (Z0 + Z1) / 2); fl.receiveShadow = true;
  const zones = DATA.rooms.map(rm => { const o = add(new Mesh(geo(rm.p, rm.i, 0.06), new StdMat({ color: COL[rm.k], transparent: true, opacity: 0, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }))); o.userData = rm; return o; });
  const wallG = add(new Group()); wallG.scale.y = WS;
  const wm = new Mesh(geo(DATA.walls.p, DATA.walls.i), M.panel); wm.castShadow = wm.receiveShadow = true; wallG.add(wm);
  M.cap.polygonOffset = true; M.cap.polygonOffsetFactor = -2; M.cap.polygonOffsetUnits = -2; const cm = new Mesh(geo(DATA.caps.p, DATA.caps.i), M.cap); cm.position.y = 0.004; wallG.add(cm);
  // furniture from the drawing: waiting seat rows and the MOA desks
  const furn = add(new Group());
  DATA.furn.forEach(([x, z, sx, sy, sz], i) => furn.add(box(sx, sy, sz, i < 5 ? M.seat : M.oak, x, 0, z)));
  // hand-hygiene sinks where the drawing puts them
  SINKS.forEach(([x, z]) => { const g = new Group(); g.position.set(x, 0, z); g.add(box(0.6, 0.86, 0.5, M.white), box(0.42, 0.04, 0.34, M.steel, 0, 0.86, 0), box(0.04, 0.3, 0.04, M.steel, 0, 0.88, 0.14)); furn.add(g); });
  const rings = SINKS.map(([x, z]) => flat(ringTex('#2fb38a'), 1.8, 1.8, x, 0.95, z));
  const uring = flat(ringTex('#e0a03a'), 2.6, 2.6, UTIL[0], 0.08, UTIL[1]);
  const tags = SINKS.map(([x, z]) => label(pillTex('Hand-hygiene sink', '#2fb38a'), 0.4, x, H + 0.5, z));
  const turn = flat(ringTex('#1f6fd1'), 1.5, 1.5, ...[ACC[0], 0.06, ACC[1]]);
  const sight = SEATS.map(([x1, z1]) => { const [x0, z0] = MOA, len = Math.hypot(x1 - x0, z1 - z0); const o = flat(dashTex('#b9a2ff'), len, 0.32, (x0 + x1) / 2, 0.08, (z0 + z1) / 2); o.rotation.z = Math.atan2(-(z1 - z0), x1 - x0); return o; });
  // exploded wall between Exam 5 and Exam 6: studs, insulation, two layers of board each side (lifted out of the wall)
  const LEN = PRIV[1] - PRIV[0], lay = add(new Group()); lay.position.set((PRIV[0] + PRIV[1]) / 2, 0, PRIV[2]);
  const LAY = [['stud', 0], ['batt', 0], ['board', -0.09], ['board', -0.12], ['board', 0.09], ['board', 0.12]].map(([k, z]) => { const o = k === 'stud' ? new Group() : box(LEN, H - 0.05, 0.025, M[k]);
    if (k === 'stud') for (let i = 0; i < 5; i++) o.add(box(0.04, H - 0.05, 0.09, M.stud, -LEN / 2 + 0.1 + i * 0.6, 0, 0)); if (k === 'batt') o.scale.set(0.95, 1, 3.2); o.userData.z = z; lay.add(o); return o; });
  const waves = [0, 1, 2].map(i => { const o = add(new Mesh(new PlaneGeo(1, 1), new BasicMat({ map: ringTex('#7cc0f0'), transparent: true, opacity: 0, depthWrite: false }))); o.position.set(-6.53, 1.2, -1.35); o.userData.i = i; return o; });
  // supply diffusers in every room and the open areas
  const DIFF = [...DATA.rooms.map(rm => rm.c), [3.4, -0.2], [9.6, -1.8], [12.4, -1.8], [11.6, 4.4], [6.1, 2.6]];
  const diffG = add(new Group()); DIFF.forEach(([x, z]) => diffG.add(box(0.6, 0.05, 0.6, M.diff, x, H - 0.03, z, false)));
  const dummy = new Obj3D(), N = 420; const air = add(new InstMesh(new SphereGeo(0.08, 6, 4), new BasicMat({ color: 0x3f9ee8, transparent: true, opacity: 0.9 }), N)); air.frustumCulled = false;
  // plumbing (accordion clip): a main above the ceiling with drops to every sink, washroom and the mop sink
  const FIX = [...SINKS, ACC, UTIL, [-9.33, -5.03], [-16.08, 2.03], [-15.53, 4.83], [11.6, 4.4]];
  const pipes = add(new Group()), PY = H + 0.35, MAINZ = 1.0;
  const pmain = run(-16.5, MAINZ, 11.6, MAINZ, PY, 0.22, 0.22, M.pipe); pipes.add(pmain);
  const branches = FIX.map(([x, z]) => { const g = new Group(); g.add(run(x, MAINZ, x, z, PY, 0.15, 0.15, M.pipe)); const d = box(0.15, PY, 0.15, M.pipe, x, 0.9, z, false); d.scale.y = (PY - 0.9) / PY; g.add(d); pipes.add(g); return g; });
  // building in a working clinic (accordion clip): Exam 7 sealed in hoarding with a negative-air machine
  const hoard = add(new Group()), HX = [-17.92, -16.08], HZ = [-3.04, 0.75];
  hoard.add(run(HX[0], HZ[0], HX[1], HZ[0], 0, 0.06, H + 0.35, M.poly), run(HX[1], HZ[0], HX[1], HZ[1], 0, 0.06, H + 0.35, M.poly), run(HX[1], HZ[1], HX[0], HZ[1], 0, 0.06, H + 0.35, M.poly), run(HX[0], HZ[1], HX[0], HZ[0], 0, 0.06, H + 0.35, M.poly),
    box(0.7, 0.75, 0.55, M.dark, -17.4, 0, -2.4), box(0.22, 1.6, 0.22, M.steel, -17.4, 0.75, -2.4));
  // names and commissioning ticks
  const names = NAMES.map(([n, x, z, ch, show]) => ({ o: label(pillTex(n, ch === 2 ? '#1f6fd1' : ch === 3 ? '#2fb38a' : ch === 1 ? '#9b83d6' : '#1a73bb'), 0.5, x, H + 1.2, z), ch, show }));
  const TK = [...DATA.rooms.map(rm => rm.c), [3.4, -0.4], [11.4, -1.7], [12.2, 4.7]];
  const ticks = TK.map(([x, z], i) => { const g = new Group(); g.position.set(x, H + 0.3, z); g.add(box(0.8, 0.08, 0.8, M.green, 0, 0, 0, false));
    const a = box(0.12, 0.04, 0.3, M.white, -0.12, 0.08, 0.06, false); a.rotation.y = Math.PI / 4; const b = box(0.12, 0.04, 0.56, M.white, 0.12, 0.08, -0.03, false); b.rotation.y = -Math.PI / 4; g.add(a, b); add(g); return { o: g, t: 0.06 + (x + 18) / 36 * 0.7 }; });

  let VW = 1, VH = 1, zoom = 1, P = 0, T = 0, T0 = performance.now(), raf = 0, vis = true, C = [0, 0, 0, 0, 0, 0, 0], FIN = 1, D = 30, OV = null, MODE = {};
  const tmp = new Vec3(), look = new Vec3();
  const io = new IntersectionObserver(es => { vis = es[0].isIntersecting; loop(); }); io.observe(canvas);
  function airFrame() {
    const c = C, iso = MODE.iso || 0, sup = (MODE.noair ? 0 : 1) * (1 - (MODE.reno || 0)) * Math.max(MODE.air || 0, rng(c[5], 0.12, 0.35) * (1 - rng(c[5], 0.92, 1))) * (1 - rng(P, 0.86, 0.9));
    for (let i = 0; i < N; i++) { const f = fr(T * 0.3 + rnd(i));
      if (iso) { // isolation room: air drawn in from the corridor side, out through a ceiling exhaust
        const [ex, ez] = [-14.44, -1.93], a = rnd(i * 3) * 6.283, r0 = 1.5 * (1 - f); dummy.position.set(ex + Math.cos(a) * r0, 0.5 + f * (H - 0.6), ez + 1.6 * (1 - f) * (0.4 + 0.6 * rnd(i * 7)) + Math.sin(a) * r0 * 0.4);
        dummy.scale.setScalar(Math.sin(Math.PI * f) * iso + 1e-4); }
      else { const [dx, dz] = DIFF[i % DIFF.length], a = rnd(i * 3) * 6.283, rr = f * 0.9;
        dummy.position.set(dx + Math.cos(a) * rr, H - 0.1 - f * (H - 0.3), dz + Math.sin(a) * rr); dummy.scale.setScalar(sup > 0.01 ? Math.sin(Math.PI * f) * sup + 1e-4 : 1e-4); }
      dummy.updateMatrix(); air.setMatrixAt(i, dummy.matrix); }
    air.instanceMatrix.needsUpdate = true;
    const pa = rng(c[4], 0.25, 0.5) * (1 - rng(c[4], 0.9, 1));
    waves.forEach(o => { const f = fr(T * 0.6 + o.userData.i / 3); o.scale.setScalar(0.3 + f * 1.6); o.material.opacity = pa * (1 - f); o.visible = pa > 0.01; o.quaternion.copy(cam.quaternion); });
    const hh = Math.max(rng(c[3], 0.2, 0.45) * (1 - rng(c[3], 0.92, 1)), MODE.sink || 0); rings.forEach((o, i) => { o.material.opacity = hh * (0.55 + 0.45 * Math.sin(T * 3 + i)); o.visible = hh > 0.01; });
    const uu = MODE.util || 0; uring.material.opacity = uu * (0.6 + 0.4 * Math.sin(T * 3)); uring.visible = uu > 0.01;
    const sl = Math.max(rng(c[1], 0.3, 0.55) * (1 - rng(c[1], 0.92, 1)), MODE.sight || 0); sight.forEach((o, i) => { o.material.opacity = sl * (0.6 + 0.4 * Math.sin(T * 3 + i)); o.visible = sl > 0.01; });
  }
  function set(p) {
    P = p; FIN = 1 - ss(rng(p, 0.02, 0.07)); C = [0, 1, 2, 3, 4, 5, 6].map(i => chp(p, i)); const c = C, asp = Math.max(1, 1.35 / (VW / VH));
    let [tx, tz, az, po, di] = CAMS[0], pf = PF[0], px = PX[0];
    for (let i = 0; i < 7; i++) { const k = ss(rng(p, PH.ch[i][0] - 0.035, PH.ch[i][0] + 0.03)), q = CAMS[i + 1]; pf = lerp(pf, PF[i + 1], k); px = lerp(px, PX[i + 1], k); tx = lerp(tx, q[0], k); tz = lerp(tz, q[1], k); az = lerp(az, q[2], k); po = lerp(po, q[3], k); di = lerp(di, q[4], k); }
    az += 4 * Math.sin(p * Math.PI * 2); if (VW < 768) tx += px; look.set(tx, 0.7, tz); // phones: wide shots re-centre the whole clinic; close-ups stay on their subject
    const A = az * Math.PI / 180, PO = po * Math.PI / 180; D = di * asp * zoom * (VW < 768 ? pf : 1);
    cam.position.set(look.x + Math.sin(PO) * Math.sin(A) * D, look.y + Math.cos(PO) * D, look.z + Math.sin(PO) * Math.cos(A) * D); cam.lookAt(look);
    if (OV) { const [ox, oy, oz, oa, op, od] = OV, a2 = oa * Math.PI / 180, p2 = op * Math.PI / 180; D = od * 1.15; look.set(ox, oy, oz); cam.position.set(ox + Math.sin(p2) * Math.sin(a2) * od, oy + Math.cos(p2) * od, oz + Math.sin(p2) * Math.cos(a2) * od); cam.lookAt(look); }
    const foc = i => rng(c[i], 0, 0.15) * (1 - rng(c[i], 0.92, 1)), anyF = Math.max(...[1, 2, 3, 4, 5].map(foc));
    // chapter 0: the walls drop to the plan, then stand back up on it
    const down = eo(rng(c[0], 0.08, 0.35)) * (1 - eo(rng(c[0], 0.62, 0.95))), wh = 1 - down * 0.97;
    paintFloor(Math.max(down, MODE.plan || 0));
    wallG.scale.y = WS * wh; furn.visible = wh > 0.3; furn.scale.y = Math.max(wh, 0.01);
    const ph = MODE.phase; // phased work: three zones, one after another (amber = working, green = done)
    zones.forEach((o, i) => { const rm = o.userData, ch = FOCUS[rm.k], sweep = rng(c[0], 0.35 + i * 0.02, 0.47 + i * 0.02) * (1 - rng(c[1], 0, 0.2)), f = ch ? foc(ch) : 0;
      let op = Math.max(0.45 * sweep, 0.45 * f, 0.16 * FIN, MODE.util && rm.k === 'UTIL' ? MODE.util * 0.95 : 0, MODE.sink && (rm.k === 'TREA' || rm.k === 'COSM') ? MODE.sink * 0.6 : 0);
      if (ph !== undefined) { const zi = rm.c[0] < -11 ? 0 : rm.c[0] < 0 ? 1 : 2, k = ph * 3 - zi; o.material.color.setHex(k >= 1 ? 0x17936a : k > 0 ? 0xe0a03a : COL[rm.k]); op = k > 0 ? 0.7 : 0.14; }
      else o.material.color.setHex(COL[rm.k]);
      o.material.opacity = op; o.visible = op > 0.01; });
    const ex = eo(rng(c[4], 0.05, 0.3)) * (1 - eo(rng(c[4], 0.85, 1)));
    lay.visible = ex >= 0.02; lay.position.y = ex * 0.6; LAY.forEach((o, i) => { o.position.z = (i - 2.5) * 0.45 * ex + o.userData.z * (1 - ex); });
    const ls = D / zoom / asp / 30 * (OV ? 1.9 : VW < 768 ? 2.3 : 1); // phones: names large enough to read on a 390 px screen
    tags.forEach((o, i) => { const v = Math.max(eo(rng(c[3], 0.25 + i * 0.1, 0.4 + i * 0.1)) * (1 - rng(c[3], 0.92, 1)), MODE.sink || 0); o.material.opacity = v; o.visible = v > 0; o.quaternion.copy(cam.quaternion); o.scale.setScalar(ls * 0.9); });
    turn.material.opacity = Math.max(0.5 * FIN, 0.9 * rng(c[2], 0.2, 0.45) * (1 - rng(c[2], 0.92, 1))); turn.visible = turn.material.opacity > 0.01;
    const dv = Math.max(MODE.air || 0, rng(c[5], 0.05, 0.2) * (1 - rng(c[6], 0.3, 0.5))); diffG.visible = dv > 0.01; diffG.scale.set(1, 1, 1); M.diff.emissiveIntensity = 0.9 * dv;
    hoard.visible = (MODE.reno || 0) > 0.01; hoard.position.y = (1 - eo(MODE.reno || 0)) * 1.2;
    const pg = MODE.pipe || 0; pipes.visible = pg > 0.001; pmain.scale.x = Math.max(eo(rng(pg, 0, 0.4)), 1e-3); branches.forEach((b, i) => { const v = eo(rng(pg, 0.3 + i * 0.05, 0.55 + i * 0.05)); b.visible = v > 0.01; b.scale.setScalar(Math.max(v, 1e-3)); b.position.set(FIX[i][0] * (1 - v), PY * (1 - v), FIX[i][1] * (1 - v)); });
    names.forEach(({ o, ch, show }) => { const f = ch ? foc(ch) : 0, base = (show ? 1 : 0) * Math.max(FIN, rng(c[0], 0.75, 0.95) * (1 - rng(c[6], 0, 0.1) * 0.6));
      const m = MODE.names ? MODE.names.includes(o) : false; o.material.opacity = (MODE.quiet ? (m ? 1 : 0) : Math.max(anyF > 0.3 ? 0.25 * base : base, f)) * wh; o.visible = o.material.opacity > 0.01; o.quaternion.copy(cam.quaternion); o.scale.setScalar(ls); });
    ticks.forEach(t => { const v = eo(rng(c[6], t.t, t.t + 0.15)); t.o.visible = v > 0; t.o.scale.setScalar(Math.max(v, 1e-4) * Math.max(1, ls)); });
    airFrame(); loop();
  }
  function loop() { cancelAnimationFrame(raf); if (!(vis && P < 0.9)) return; raf = requestAnimationFrame(now => { T = (now - T0) / 1000; airFrame(); r.render(scene, cam); loop(); }); }
  function render() { r.render(scene, cam); }
  function resize(w, h, off = 0, offY = 0) { VW = w; VH = h; r.setSize(w, h, false); cam.aspect = w / h; off || offY ? cam.setViewOffset(w, h, -off, offY, w, h) : cam.clearViewOffset(); cam.updateProjectionMatrix(); }
  function project(x, y, z) { tmp.set(x, y, z).project(cam); return { x: (tmp.x + 1) / 2 * VW, y: (1 - tmp.y) / 2 * VH, front: tmp.z < 1 }; }
  function still(p, w, h, z = 0.85, t = 1.3) { const keep = [VW, VH], kt = T; r.setPixelRatio(1); resize(w, h); zoom = z; T = t; set(p); render(); zoom = 1; T = kt; const u = canvas.toDataURL('image/png'); r.setPixelRatio(Math.min(devicePixelRatio, 1.75)); resize(...keep); return u; }
  // accordion clip frames: p = scroll point, cv = camera [x, y, z, azimuth, polar, distance], mode = { reno, pipe, phase, iso, sink, sight, util, plan, quiet, noair, show: [names] }
  function frame(p, w, h, cv, t = 0, mode = {}) { const keep = [VW, VH], kt = T; r.setPixelRatio(1); r.setClearColor(0x040d1c, 1); resize(w, h); OV = cv; T = t;
    MODE = typeof mode === 'number' ? { reno: mode } : { ...mode, names: (mode.show || []).map(n => names.find(x => NAMES[names.indexOf(x)][0] === n)?.o).filter(Boolean) };
    set(p); render(); OV = null; MODE = {}; T = kt; const u = canvas.toDataURL('image/jpeg', 0.92); r.setClearColor(0x000000, 0); r.setPixelRatio(Math.min(devicePixelRatio, 1.75)); resize(...keep); return u; }
  function dispose() { cancelAnimationFrame(raf); io.disconnect(); scene.traverse(o => { o.geometry?.dispose(); const m = o.material; (Array.isArray(m) ? m : m ? [m] : []).forEach(x => { x.map?.dispose(); x.dispose(); }); }); scene.environment?.dispose(); r.dispose(); }
  return { frame, set, render, resize, project, still, dispose, setZoom: z => { zoom = z; } };
}
