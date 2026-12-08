// CSA Z8000 page hero (Sandy 9 Dec: "CSA Z8000, let's finish that one next ... in depth, like Construction, Design and Labs").
// A clinic wing as a cutaway model that shows what the standard changes in a real clinic: a hand-hygiene sink at every exam
// room door, clean supply and soiled utility kept apart, air that moves the right way (an airborne isolation exam room held
// negative), sound-insulated exam walls, hoarding and negative air when we build inside a working clinic, then commissioning.
// Opens on the finished wing with every room named, then puts one idea in focus per chapter.
// Same API as con-build / lab-suite (set, render, resize, project, still, frame, dispose, setZoom), driven by con-scroll.js.
import { W as Renderer, l as SRGB, o as ACES, P as PCFSoft, S as Scene, p as PerspCam, H as HemiLight, D as DirLight,
  d as StdMat, G as Group, V as Vec3, M as Mesh, B as BoxGeo, b as PlaneGeo, g as BasicMat, k as CanvasTex, h as SphereGeo, C as CylGeo,
  u as InstMesh, v as Obj3D, a as PMREM } from './three.module.BIpL_u75.js';
import { R as RoomEnv } from './RoomEnvironment.DTAE0OLq.js';

const cl = t => Math.min(Math.max(t, 0), 1);
const rng = (t, a, b) => cl((t - a) / (b - a));
const eo = t => 1 - (1 - t) ** 3;
const ss = t => t * t * (3 - 2 * t);
const lerp = (a, b, t) => a + (b - a) * t;
const fr = x => x - Math.floor(x);
const rnd = i => fr(Math.sin(i * 127.1 + 311.7) * 43758.5453);

export const PH = { hero: [0, 0.04], ch: [[0.04, 0.16], [0.16, 0.28], [0.28, 0.4], [0.4, 0.52], [0.52, 0.64], [0.64, 0.76], [0.76, 0.88]], real: [0.9, 0.98] };
const chp = (p, i) => rng(p, PH.ch[i][0], PH.ch[i][1]);
const H = 2.2;
// rooms: name, x0, z0, x1, z1, colour, focus chapter (0 = none)
const ROOMS = [
  ['Exam 1', -7.5, -4.5, -4, -1, 0x5aa7ef, 1], ['Exam 2', -4, -4.5, -0.5, -1, 0x5aa7ef, 1], ['Isolation exam', -0.5, -4.5, 3, -1, 0xf0a34a, 3],
  ['Clean supply', 3, -4.5, 5.25, -1, 0x2fb38a, 2], ['Soiled utility', 5.25, -4.5, 7.5, -1, 0xd9822b, 2],
  ['Waiting', -7.5, 1, -2.5, 4.5, 0x9b83d6, 0], ['Reception', -2.5, 1, 1, 4.5, 0x9b83d6, 0], ['Accessible washroom', 1, 1, 3.6, 4.5, 0x5aa7ef, 0], ['Renovation zone', 3.6, 1, 7.5, 4.5, 0xf0c04a, 5],
];
const CORR = ['Corridor', -7.5, -1, 7.5, 1];
// walls: corridor walls have door gaps; [x1, z1, x2, z2]
const WALLS = [
  [-7.5, -4.5, 7.5, -4.5], [-7.5, 4.5, 7.5, 4.5], [-7.5, -4.5, -7.5, 4.5], [7.5, -4.5, 7.5, 4.5],
  [-7.5, -1, -5.6, -1], [-4.6, -1, -2.1, -1], [-1.1, -1, 1.4, -1], [2.4, -1, 3.6, -1], [4.5, -1, 5.85, -1], [6.75, -1, 7.5, -1],
  [-4, -4.5, -4, -1], [-0.5, -4.5, -0.5, -1], [3, -4.5, 3, -1], [5.25, -4.5, 5.25, -1],
  [1, 1, 1.6, 1], [2.5, 1, 3.6, 1], [1, 1, 1, 4.5], [3.6, 1, 3.6, 4.5], [-2.5, 3.2, -2.5, 4.5],
];
// hand-hygiene sinks: at the latch side, just inside each exam room door, and in soiled utility
const SINKS = [[-6.15, -1.45, 0], [-2.65, -1.45, 0], [0.85, -1.45, 0], [6.95, -3.95, 0]];
// camera: hero, then per chapter: [target x, target z, azimuth, polar, distance]
const CAMS = [[0, 0, 28, 44, 36], [0, 0, 18, 24, 37], [-2.6, -2.6, 12, 40, 27], [5.4, -2.6, 118, 44, 21], [1.2, -2.2, 22, 42, 29], [-4, -2.6, 38, 48, 21], [5.4, 2.6, 32, 46, 23], [0, 0, 24, 38, 35]];

const canvasTex = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new CanvasTex(c); t.colorSpace = SRGB; t.anisotropy = 8; return t; };
const pillTex = (txt, dot = '#1a73bb', bg = '#ffffff', fg = '#0b1a33') => { const m = document.createElement('canvas').getContext('2d'); m.font = '700 58px Inter, Arial, sans-serif'; const cw = Math.ceil(m.measureText(txt).width) + 140;
  return canvasTex(cw, 128, x => { x.fillStyle = bg; x.beginPath(); x.roundRect(4, 10, cw - 8, 108, 54); x.fill(); x.fillStyle = dot; x.beginPath(); x.arc(60, 64, 15, 0, 7); x.fill();
    x.fillStyle = fg; x.font = '700 58px Inter, Arial, sans-serif'; x.textBaseline = 'middle'; x.fillText(txt, 96, 68); }); };
const arrowTex = col => canvasTex(256, 128, x => { x.fillStyle = col; for (let i = 0; i < 3; i++) { const o = 20 + i * 72; x.beginPath(); x.moveTo(o, 18); x.lineTo(o + 46, 64); x.lineTo(o, 110); x.lineTo(o + 22, 110); x.lineTo(o + 68, 64); x.lineTo(o + 22, 18); x.closePath(); x.fill(); } });
const ringTex = col => canvasTex(256, 256, x => { x.strokeStyle = col; x.lineWidth = 14; x.beginPath(); x.arc(128, 128, 110, 0, 7); x.stroke(); });
const woodTex = () => canvasTex(512, 512, x => { x.fillStyle = '#d9c2a0'; x.fillRect(0, 0, 512, 512); for (let i = 0; i < 16; i++) { x.fillStyle = `rgba(${150 + rnd(i) * 40},${115 + rnd(i + 3) * 30},${80 + rnd(i + 7) * 20},0.22)`; x.fillRect(0, i * 32, 512, 30); x.fillStyle = 'rgba(90,60,30,0.16)'; x.fillRect(0, i * 32 + 30, 512, 2); x.fillRect((rnd(i + 11) * 512) | 0, i * 32, 2, 32); } });

export function createBuild(canvas, opts = {}) {
  const r = new Renderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
  r.setPixelRatio(Math.min(devicePixelRatio, 1.75));
  r.outputColorSpace = SRGB; r.toneMapping = ACES; r.toneMappingExposure = 1.0;
  r.shadowMap.enabled = true; r.shadowMap.type = PCFSoft;
  const scene = new Scene();
  const pm = new PMREM(r); scene.environment = pm.fromScene(new RoomEnv(), 0.04).texture; scene.environmentIntensity = 0.55; pm.dispose();
  const cam = new PerspCam(30, 1, 0.1, 200);
  scene.add(new HemiLight(0xeef4fb, 0x1b2733, 0.9));
  const sun = new DirLight(0xffffff, 2.2); sun.position.set(-8, 16, 10); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -11, right: 11, top: 11, bottom: -11, near: 1, far: 50 });
  sun.shadow.bias = -4e-4; sun.shadow.normalBias = 0.03; sun.shadow.radius = 3; scene.add(sun);

  const mat = (c, o = {}) => new StdMat({ color: c, roughness: 0.7, metalness: 0, ...o });
  const wt = woodTex(); wt.wrapS = wt.wrapT = 1000; wt.repeat.set(5, 3);
  const M = {
    slab: mat(0x1c2a3c), floor: mat(0xffffff, { map: wt, roughness: 0.55 }), corr: mat(0xe6eaee, { roughness: 0.45 }), tile: mat(0xeef2f5, { roughness: 0.3 }),
    panel: mat(0xf8fafc, { roughness: 0.5 }), cap: mat(0x1d3048, { roughness: 0.6 }), white: mat(0xffffff, { roughness: 0.45 }),
    steel: mat(0xd5dce3, { metalness: 0.75, roughness: 0.28 }), top: mat(0xf3f5f7, { metalness: 0.2, roughness: 0.25 }), oak: mat(0xd8c3a5, { roughness: 0.55 }),
    vinyl: mat(0x3c4652, { roughness: 0.5 }), seat: mat(0x5b7fa6, { roughness: 0.7 }), dark: mat(0x27303a, { roughness: 0.4 }), plant: mat(0x3f8f5a, { roughness: 0.8 }),
    green: mat(0x17936a), amber: mat(0xf0a34a), blue: mat(0x1a73bb), red: mat(0xd6453b),
    stud: mat(0xb9c3cc, { metalness: 0.7, roughness: 0.35 }), batt: mat(0xf2d27a, { roughness: 0.95 }), board: mat(0xf4f6f8, { roughness: 0.6 }),
    poly: new StdMat({ color: 0xbfd9ee, roughness: 0.2, transparent: true, opacity: 0.8, depthWrite: false }),
    diff: new StdMat({ color: 0xffffff, emissive: 0x7cc0f0, emissiveIntensity: 0, roughness: 0.5 }),
    ret: new StdMat({ color: 0xffffff, emissive: 0xf0a34a, emissiveIntensity: 0, roughness: 0.5 }),
    lit: new StdMat({ color: 0xffffff, emissive: 0xdff1ff, emissiveIntensity: 1.0 }),
  };
  const box = (w, h, d, m, x = 0, y = 0, z = 0, shadow = true) => { const g = new BoxGeo(w, h, d); g.translate(0, h / 2, 0); const o = new Mesh(g, m); o.position.set(x, y, z); o.castShadow = shadow; o.receiveShadow = true; return o; };
  const run = (x1, z1, x2, z2, y, t, h, m) => { const len = Math.hypot(x2 - x1, z2 - z1) + t, g = new BoxGeo(len, h, t); g.translate(len / 2 - t / 2, h / 2, 0); const o = new Mesh(g, m); o.position.set(x1, y, z1); o.rotation.y = -Math.atan2(z2 - z1, x2 - x1); o.castShadow = true; o.receiveShadow = true; return o; };
  const add = o => { scene.add(o); return o; };
  const label = (tex, h, x, y, z) => { const o = add(new Mesh(new PlaneGeo(h * tex.image.width / tex.image.height, h), new BasicMat({ map: tex, transparent: true, opacity: 0, depthWrite: false, depthTest: false }))); o.renderOrder = 9; o.position.set(x, y, z); return o; };
  const flat = (tex, w, h, x, y, z) => { const o = add(new Mesh(new PlaneGeo(w, h), new BasicMat({ map: tex, transparent: true, opacity: 0, depthWrite: false }))); o.rotation.x = -Math.PI / 2; o.position.set(x, y, z); return o; };
  // furniture
  const bed = (x, z, ry = 0) => { const g = new Group(); g.position.set(x, 0, z); g.rotation.y = ry;
    g.add(box(0.62, 0.55, 1.75, M.white), box(0.66, 0.12, 1.8, M.vinyl, 0, 0.55, 0), box(0.5, 0.1, 0.32, M.white, 0, 0.67, -0.68)); const b = box(0.66, 0.1, 0.5, M.vinyl, 0, 0.62, -0.6); b.rotation.x = 0.4; g.add(b); return g; };
  const stool = (x, z) => { const g = new Group(); g.position.set(x, 0, z); g.add(box(0.06, 0.45, 0.06, M.dark), box(0.42, 0.08, 0.42, M.seat, 0, 0.45, 0), box(0.5, 0.04, 0.5, M.dark)); return g; };
  const desk = (x, z, w, d, ry = 0) => { const g = new Group(); g.position.set(x, 0, z); g.rotation.y = ry; g.add(box(w, 0.74, d, M.oak), box(w + 0.04, 0.04, d + 0.04, M.top, 0, 0.74, 0), box(0.5, 0.32, 0.03, M.dark, 0, 0.78, -d / 2 + 0.1)); return g; };
  const sink = (x, z, ry = 0) => { const g = new Group(); g.position.set(x, 0, z); g.rotation.y = ry;
    g.add(box(0.6, 0.86, 0.5, M.oak), box(0.64, 0.04, 0.54, M.top, 0, 0.86, 0), box(0.36, 0.03, 0.28, M.steel, 0, 0.9, 0.02), box(0.04, 0.26, 0.04, M.steel, 0, 0.9, -0.17),
      box(0.04, 0.03, 0.16, M.steel, 0, 1.13, -0.1), box(0.16, 0.24, 0.08, M.white, 0.3, 1.2, -0.22), box(0.26, 0.34, 0.1, M.white, -0.3, 1.25, -0.22)); return g; };
  const chair = (x, z, ry = 0) => { const g = new Group(); g.position.set(x, 0, z); g.rotation.y = ry; g.add(box(0.5, 0.42, 0.5, M.seat), box(0.5, 0.5, 0.08, M.seat, 0, 0.42, -0.21), box(0.52, 0.04, 0.52, M.dark)); return g; };
  const shelf = (x, z, w, ry = 0, m = M.white) => { const g = new Group(); g.position.set(x, 0, z); g.rotation.y = ry; for (const y of [0.25, 0.75, 1.25, 1.75]) g.add(box(w, 0.03, 0.45, M.steel, 0, y, 0)); for (const a of [-w / 2, w / 2]) for (const b of [-0.2, 0.2]) g.add(box(0.03, 1.8, 0.03, M.steel, a, 0, b)); for (const y of [0.28, 0.78, 1.28]) g.add(box(w * 0.85, 0.3, 0.35, m, 0, y, 0)); return g; };

  add(box(16.4, 0.3, 10.4, M.slab, 0, -0.3, 0, false));
  add(box(15, 0.02, 9, M.floor, 0, 0, 0, false));
  add(box(15, 0.025, 2, M.corr, 0, 0, 0, false));
  add(box(2.6, 0.03, 3.5, M.tile, 2.3, 0, 2.75, false));
  const zones = ROOMS.map(([n, x0, z0, x1, z1, col], i) => { const o = add(box(x1 - x0 - 0.1, 0.03, z1 - z0 - 0.1, new StdMat({ color: col, transparent: true, opacity: 0, depthWrite: false, roughness: 0.6 }), (x0 + x1) / 2, 0.03, (z0 + z1) / 2, false)); o.userData = { i }; return o; });
  const walls = WALLS.map(([a, b, c, d], i) => { const o = add(run(a, b, c, d, 0, 0.12, H, M.panel)); o.userData.t = i / WALLS.length; return o; });
  const caps = WALLS.map(([a, b, c, d]) => add(run(a, b, c, d, H, 0.15, 0.05, M.cap)));
  // rooms
  const exam = add(new Group());
  for (const [x, flip] of [[-5.75, 0], [-2.25, 0], [1.25, 0]]) exam.add(bed(x + 0.9, -3.2), stool(x - 0.2, -2.6), desk(x - 0.9, -4.1, 1.1, 0.55), box(1.4, 0.06, 0.04, M.white, x + 0.9, 1.4, -4.42));
  const sinks = SINKS.map(([x, z, ry]) => exam.add(sink(x, z + (z < -3 ? 0 : -0.25), ry)) && exam.children[exam.children.length - 1]);
  const util = add(new Group());
  util.add(shelf(4.1, -4.1, 1.6, 0, M.white), shelf(3.4, -2.5, 1.2, Math.PI / 2, M.white), box(1.2, 0.9, 0.6, M.steel, 6.1, 0, -2.0), box(0.55, 0.8, 0.55, M.amber, 7.0, 0, -2.2), box(0.55, 0.8, 0.55, M.red, 6.3, 0, -4.05));
  const front = add(new Group());
  for (let i = 0; i < 4; i++) for (let j = 0; j < 2; j++) front.add(chair(-6.8 + i * 1.25, 2.1 + j * 1.6, j ? Math.PI : 0));
  front.add(box(0.5, 0.9, 0.5, M.plant, -2.9, 0, 4.1), desk(-0.75, 2.6, 2.6, 0.7, Math.PI), box(2.7, 1.1, 0.1, M.oak, -0.75, 0, 2.15), stool(-1.3, 3.3), stool(-0.1, 3.3));
  front.add(box(0.7, 0.42, 0.45, M.white, 3.2, 0, 4.15), box(0.6, 0.86, 0.5, M.white, 1.5, 0, 3.95), box(0.04, 0.04, 0.7, M.steel, 2.6, 0.85, 4.4));
  // accessible washroom: a turning circle on the floor
  const turn = flat(ringTex('#1f6fd1'), 1.5, 1.5, 2.3, 0.07, 2.6);
  // renovation zone: hoarding with a sealed door, sticky mat, negative-air machine, ducted outside
  const hoard = add(new Group());
  hoard.add(run(3.7, 1.12, 7.4, 1.12, 0, 0.06, H, M.poly), run(3.72, 1.12, 3.72, 4.4, 0, 0.06, H, M.poly), box(0.9, 0.006, 0.7, M.blue, 4.8, 0.04, 0.45, false),
    box(0.7, 0.75, 0.55, M.dark, 6.6, 0, 3.7), box(0.22, 1.6, 0.22, M.steel, 6.6, 0.75, 4.15), box(0.22, 0.22, 0.6, M.steel, 6.6, 2.15, 4.5));
  for (const x of [4.6, 5.6, 6.6]) hoard.add(box(0.04, H, 0.04, M.stud, x, 0, 1.14));
  const finish = add(new Group()); // the finished room that the zone becomes
  finish.add(bed(6.4, 3.3, Math.PI), desk(4.4, 3.9, 1.0, 0.55, Math.PI), stool(5.4, 2.6), sink(4.55, 1.45, Math.PI));
  // exploded acoustic wall between Exam 1 and Exam 2: studs, insulation, two layers of board each side
  const lay = add(new Group()); lay.position.set(-4, 0, -2.75);
  const L = [['stud', 0], ['batt', 0], ['board', -0.09], ['board', -0.12], ['board', 0.09], ['board', 0.12]].map(([k, z]) => { const o = k === 'stud' ? new Group() : box(0.025, H - 0.05, 3.3, M[k], 0, 0, 0); if (k === 'stud') for (let i = 0; i < 6; i++) o.add(box(0.09, H - 0.05, 0.04, M.stud, 0, 0, -1.6 + i * 0.64)); if (k === 'batt') { o.scale.set(3.2, 1, 1); } o.userData.z = z; lay.add(o); return o; });
  const waves = [0, 1, 2].map(i => { const o = add(new Mesh(new PlaneGeo(1, 1), new BasicMat({ map: ringTex('#7cc0f0'), transparent: true, opacity: 0, depthWrite: false }))); o.rotation.y = Math.PI / 2; o.position.set(-5.6, 1.2, -2.75); o.userData.i = i; return o; });
  // ceiling diffusers (supply) in every room, a low exhaust grille in isolation
  const DIFF = [[-5.75, -2.75], [-2.25, -2.75], [1.25, -2.0], [4.1, -2.75], [6.4, -2.75], [-5, 2.75], [-0.75, 2.75], [2.3, 2.75], [5.5, 2.75], [-4.5, 0], [2, 0]];
  const diffs = DIFF.map(([x, z]) => add(box(0.6, 0.05, 0.6, M.diff, x, H - 0.03, z, false)));
  const exGr = add(box(0.6, 0.35, 0.06, M.ret, 2.6, 0.15, -4.4, false));
  const exDuct = add(box(0.3, 2.6, 0.3, M.amber, 2.6, H, -4.2));
  // moving air: blue supply, amber exhaust out of isolation, and a stream drawn into isolation through its door
  const dummy = new Obj3D(), N = 260, NE = 70, NI = 40;
  const air = add(new InstMesh(new SphereGeo(0.04, 6, 4), new BasicMat({ color: 0x3f9ee8, transparent: true, opacity: 0.9 }), N));
  const exh = add(new InstMesh(new SphereGeo(0.05, 6, 4), new BasicMat({ color: 0xf0a34a, transparent: true, opacity: 0.95 }), NE));
  const inn = add(new InstMesh(new SphereGeo(0.045, 6, 4), new BasicMat({ color: 0x1f6fd1, transparent: true, opacity: 0.95 }), NI));
  air.frustumCulled = exh.frustumCulled = inn.frustumCulled = false;
  const arrows = [add(new Mesh(new PlaneGeo(0.9, 0.45), new BasicMat({ map: arrowTex('#f0a34a'), transparent: true, opacity: 0, depthWrite: false })))];
  arrows[0].rotation.set(-Math.PI / 2, 0, Math.PI / 2); arrows[0].position.set(1.9, 0.06, -0.6);
  // clean and soiled: one-way paths through separate doors
  const cArr = flat(arrowTex('#17936a'), 0.9, 0.45, 4.05, 0.07, -0.55), sArr = flat(arrowTex('#d9822b'), 0.9, 0.45, 6.3, 0.07, -0.55);
  cArr.rotation.z = -Math.PI / 2; sArr.rotation.z = -Math.PI / 2;
  // sink rings (hand hygiene)
  const rings = SINKS.map(([x, z]) => flat(ringTex('#2fb38a'), 1.0, 1.0, x, 0.08, z + (z < -3 ? 0.15 : -0.1)));
  // labels
  const names = [...ROOMS, CORR].map(([n, x0, z0, x1, z1, col]) => label(pillTex(n, '#' + (col || 0x7d8a96).toString(16).padStart(6, '0')), 0.5, (x0 + x1) / 2, H + 0.9, (z0 + z1) / 2));
  const neg = label(pillTex('Negative pressure', '#ffffff', '#d9822b', '#ffffff'), 0.5, 1.25, H + 0.3, -3.4);
  const tags = [['Hand hygiene', -6.15, -1.6], ['Hand hygiene', -2.65, -1.6], ['Hand hygiene', 0.85, -1.6]].map(([t, x, z]) => label(pillTex(t, '#2fb38a'), 0.42, x, 1.75, z));
  const ticks = [...ROOMS.slice(0, 8).map(([n, x0, z0, x1, z1]) => [(x0 + x1) / 2, (z0 + z1) / 2 + 0.6]), [0, 0], [5.5, 2.75]].map(([x, z], i) => {
    const g = new Group(); g.position.set(x, H + 0.3, z); g.add(box(0.7, 0.08, 0.7, M.green, 0, 0, 0, false));
    const a = box(0.1, 0.04, 0.26, M.white, -0.1, 0.08, 0.05, false); a.rotation.y = Math.PI / 4; const b = box(0.1, 0.04, 0.48, M.white, 0.1, 0.08, -0.03, false); b.rotation.y = -Math.PI / 4;
    g.add(a, b); add(g); return { o: g, t: 0.08 + i * 0.07 };
  });

  let VW = 1, VH = 1, zoom = 1, P = 0, T = 0, T0 = performance.now(), raf = 0, vis = true, C = [0, 0, 0, 0, 0, 0, 0], FIN = 1, D = 30, OV = null;
  const tmp = new Vec3(), look = new Vec3();
  const io = new IntersectionObserver(es => { vis = es[0].isIntersecting; loop(); }); io.observe(canvas);

  function airFrame() {
    const c = C, end = 1 - rng(P, 0.86, 0.9), sup = Math.max(FIN * 0.7, rng(c[3], 0.15, 0.4)) * end;
    for (let i = 0; i < N; i++) {
      const [dx, dz] = DIFF[i % DIFF.length], f = fr(T * 0.3 + rnd(i)), a = rnd(i * 3) * 6.283, rr = f * 0.9;
      dummy.position.set(dx + Math.cos(a) * rr, H - 0.1 - f * (H - 0.3), dz + Math.sin(a) * rr);
      dummy.scale.setScalar(sup > 0.01 ? Math.sin(Math.PI * f) * sup + 1e-4 : 1e-4); dummy.updateMatrix(); air.setMatrixAt(i, dummy.matrix);
    }
    air.instanceMatrix.needsUpdate = true;
    const ex = Math.max(FIN, rng(c[3], 0.3, 0.55)) * end;
    for (let i = 0; i < NE; i++) {
      const f = fr(T * 0.45 + rnd(i + 99)), up = f > 0.3, g = up ? (f - 0.3) / 0.7 : f / 0.3;
      const x = up ? 2.6 + (rnd(i) - 0.5) * 0.16 : lerp(1.2, 2.6, g) + (rnd(i) - 0.5) * 0.3, y = up ? 0.4 + g * 4.4 : 0.25, z = up ? -4.2 + (rnd(i + 5) - 0.5) * 0.16 : lerp(-2.6, -4.3, g);
      dummy.position.set(x, y, z); dummy.scale.setScalar(ex > 0.01 ? (1 - f * 0.4) * ex + 1e-4 : 1e-4); dummy.updateMatrix(); exh.setMatrixAt(i, dummy.matrix);
    }
    exh.instanceMatrix.needsUpdate = true;
    const ni = Math.max(FIN * 0.8, rng(c[3], 0.45, 0.7)) * end;
    for (let i = 0; i < NI; i++) {
      const f = fr(T * 0.5 + rnd(i + 31)); dummy.position.set(1.9 + (rnd(i) - 0.5) * 0.8, 0.4 + rnd(i + 2) * 1.4, lerp(0.2, -1.8, f));
      dummy.scale.setScalar(ni > 0.01 ? Math.sin(Math.PI * f) * ni + 1e-4 : 1e-4); dummy.updateMatrix(); inn.setMatrixAt(i, dummy.matrix);
    }
    inn.instanceMatrix.needsUpdate = true;
    arrows[0].material.opacity = ni * (0.6 + 0.4 * Math.sin(T * 4)); arrows[0].visible = ni > 0.01; arrows[0].position.z = -0.4 - 0.3 * fr(T * 0.8);
    const pa = rng(c[4], 0.25, 0.5) * (1 - rng(c[4], 0.9, 1));
    waves.forEach(o => { const f = fr(T * 0.6 + o.userData.i / 3); o.scale.setScalar(0.3 + f * 1.2); o.material.opacity = pa * (1 - f); o.visible = pa > 0.01; });
    const cs = rng(c[2], 0.3, 0.55) * (1 - rng(c[2], 0.92, 1)); [cArr, sArr].forEach(o => { o.material.opacity = cs * (0.6 + 0.4 * Math.sin(T * 4)); o.visible = cs > 0.01; });
    cArr.position.z = -0.4 - 0.35 * fr(T * 0.7); sArr.position.z = -0.4 - 0.35 * fr(T * 0.7 + 0.5);
  }

  function set(p) {
    P = p; FIN = 1 - ss(rng(p, 0.02, 0.07)); C = [0, 1, 2, 3, 4, 5, 6].map(i => chp(p, i));
    const c = C, asp = Math.max(1, 1.35 / (VW / VH));
    let tx = CAMS[0][0], tz = CAMS[0][1], az = CAMS[0][2], po = CAMS[0][3], di = CAMS[0][4];
    for (let i = 0; i < 7; i++) { const k = ss(rng(p, PH.ch[i][0] - 0.035, PH.ch[i][0] + 0.03)); tx = lerp(tx, CAMS[i + 1][0], k); tz = lerp(tz, CAMS[i + 1][1], k); az = lerp(az, CAMS[i + 1][2], k); po = lerp(po, CAMS[i + 1][3], k); di = lerp(di, CAMS[i + 1][4], k); }
    az += 5 * Math.sin(p * Math.PI * 2);
    look.set(tx, 0.7, tz);
    const A = az * Math.PI / 180, PO = po * Math.PI / 180; D = di * asp * zoom * (VW < 768 ? 1.25 : 1);
    cam.position.set(look.x + Math.sin(PO) * Math.sin(A) * D, look.y + Math.cos(PO) * D, look.z + Math.sin(PO) * Math.cos(A) * D); cam.lookAt(look);
    if (OV) { const [ox, oy, oz, oa, op, od] = OV, a2 = oa * Math.PI / 180, p2 = op * Math.PI / 180; D = od * 1.15; look.set(ox, oy, oz); cam.position.set(ox + Math.sin(p2) * Math.sin(a2) * od, oy + Math.cos(p2) * od, oz + Math.sin(p2) * Math.cos(a2) * od); cam.lookAt(look); }
    const foc = [1, 2, 3, 4, 5].map(i => rng(c[i], 0, 0.15) * (1 - rng(c[i], 0.92, 1))), anyF = Math.max(...foc);
    // chapter 0: the standard covers every room, so every room lights up in turn
    zones.forEach(o => { const i = o.userData.i, ch = ROOMS[i][6], sweep = rng(c[0], 0.2 + i * 0.06, 0.32 + i * 0.06) * (1 - rng(c[1], 0, 0.2)), f = ch ? foc[ch - 1] || 0 : 0;
      o.material.opacity = Math.max(0.5 * sweep, 0.45 * f, 0.18 * FIN); o.visible = o.material.opacity > 0.01; });
    walls.forEach((o, i) => { o.visible = true; caps[i].visible = true; });
    // chapter 4: the wall between Exam 1 and Exam 2 opens into its layers
    const ex = eo(rng(c[4], 0.05, 0.3)) * (1 - eo(rng(c[4], 0.85, 1)));
    walls[10].visible = ex < 0.02; caps[10].visible = ex < 0.02; lay.visible = ex >= 0.02;
    L.forEach((o, i) => { o.position.x = (i - 2.5) * 0.42 * ex + o.userData.z * (1 - ex); });
    // chapter 5: renovation zone in hoarding, then it becomes a finished exam room
    const hz = Math.max(rng(c[5], 0.05, 0.25) * (1 - rng(c[5], 0.75, 0.9)), 0); hoard.visible = hz > 0.01; hoard.position.y = (1 - eo(hz)) * 1.2;
    const fin = 1 - hz; finish.visible = fin > 0.5;
    // sinks: highlighted in chapter 1
    const hh = rng(c[1], 0.2, 0.45) * (1 - rng(c[1], 0.92, 1));
    rings.forEach((o, i) => { o.material.opacity = hh * (0.55 + 0.45 * Math.sin(T * 3 + i)); o.visible = hh > 0.01 || (i === 3 && rng(c[2], 0.3, 0.6) > 0); if (i === 3) o.material.opacity = Math.max(o.material.opacity, rng(c[2], 0.3, 0.6) * (1 - rng(c[2], 0.92, 1)) * 0.8); });
    const ls = D / zoom / asp / 23;
    tags.forEach((o, i) => { const v = eo(rng(c[1], 0.3 + i * 0.1, 0.45 + i * 0.1)) * (1 - rng(c[1], 0.92, 1)); o.material.opacity = v; o.visible = v > 0; o.quaternion.copy(cam.quaternion); o.scale.setScalar(ls * 0.95); });
    turn.material.opacity = Math.max(0.55 * FIN, 0.8 * rng(c[0], 0.6, 0.8) * (1 - rng(c[1], 0, 0.2))); turn.visible = turn.material.opacity > 0.01;
    M.diff.emissiveIntensity = 0.9 * Math.max(FIN * 0.6, rng(c[3], 0.1, 0.35));
    M.ret.emissiveIntensity = 1.1 * Math.max(FIN * 0.6, rng(c[3], 0.3, 0.5)); exDuct.visible = FIN > 0.5 || c[3] > 0.25;
    neg.material.opacity = Math.max(FIN * 0.9, eo(rng(c[3], 0.5, 0.7)) * (1 - rng(c[3], 0.92, 1))); neg.visible = neg.material.opacity > 0.01; neg.quaternion.copy(cam.quaternion); neg.scale.setScalar(ls);
    names.forEach((o, i) => { const ch = i < ROOMS.length ? ROOMS[i][6] : 0, f = ch ? foc[ch - 1] || 0 : 0, base = Math.max(FIN, rng(c[0], 0.2, 0.5) * (1 - rng(c[6], 0, 0.1) * 0.6));
      o.material.opacity = Math.max(anyF > 0.3 ? 0.3 * base : base, f); if (i === 8 && hz < 0.05) o.material.opacity *= FIN; o.visible = o.material.opacity > 0.01; o.quaternion.copy(cam.quaternion); o.scale.setScalar(ls); });
    ticks.forEach(t => { const v = eo(rng(c[6], t.t, t.t + 0.15)); t.o.visible = v > 0; t.o.scale.setScalar(Math.max(v, 1e-4) * Math.max(1, ls)); });
    airFrame(); loop();
  }
  function loop() {
    cancelAnimationFrame(raf);
    if (!(vis && P < 0.9)) return;
    raf = requestAnimationFrame(now => { T = (now - T0) / 1000; airFrame(); r.render(scene, cam); loop(); });
  }
  function render() { r.render(scene, cam); }
  function resize(w, h, off = 0, offY = 0) { VW = w; VH = h; r.setSize(w, h, false); cam.aspect = w / h; off || offY ? cam.setViewOffset(w, h, -off, offY, w, h) : cam.clearViewOffset(); cam.updateProjectionMatrix(); }
  function project(x, y, z) { tmp.set(x, y, z).project(cam); return { x: (tmp.x + 1) / 2 * VW, y: (1 - tmp.y) / 2 * VH, front: tmp.z < 1 }; }
  function still(p, w, h, z = 0.85, t = 1.3) { const keep = [VW, VH], kt = T; r.setPixelRatio(1); resize(w, h); zoom = z; T = t; set(p); render(); zoom = 1; T = kt; const u = canvas.toDataURL('image/png'); r.setPixelRatio(Math.min(devicePixelRatio, 1.75)); resize(...keep); return u; }
  function frame(p, w, h, cv, t = 0) { const keep = [VW, VH], kt = T; r.setPixelRatio(1); r.setClearColor(0x040d1c, 1); resize(w, h); OV = cv; T = t; set(p); render(); OV = null; T = kt; const u = canvas.toDataURL('image/jpeg', 0.92); r.setClearColor(0x000000, 0); r.setPixelRatio(Math.min(devicePixelRatio, 1.75)); resize(...keep); return u; }
  function dispose() { cancelAnimationFrame(raf); io.disconnect(); scene.traverse(o => { o.geometry?.dispose(); const m = o.material; (Array.isArray(m) ? m : m ? [m] : []).forEach(x => { x.map?.dispose(); x.dispose(); }); }); scene.environment?.dispose(); r.dispose(); }
  return { frame, set, render, resize, project, still, dispose, setZoom: z => { zoom = z; } };
}
