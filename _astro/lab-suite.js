// Labs & Clean Rooms hero (Sandy 8 Dec: "It needs to be in 3D"; 11 PM: "pretty basic, confusing too").
// A compounding suite as a cutaway model, laid out the way Medico's compounding labs are built: a gowning hub, a non-hazardous
// anteroom and sterile clean room (positive), a hazardous anteroom and clean room (negative, exhausted outside), a non-sterile room.
// Opens on the finished suite with every room named and the air moving; each chapter then puts one room in focus.
// Same API as con-build (set, render, resize, project, still, dispose, setZoom), so con-scroll.js drives it.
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
const H = 2.2; // cutaway wall height
// rooms: name, x0, z0, x1, z1, Pa, kind, focus chapter
const ROOMS = [
  ['Gowning', -7, -4.5, -3.5, 4.5, 5, 'st', 2], ['Anteroom', -3.5, -4.5, 0, 0, 12.5, 'st', 2], ['Sterile clean room', 0, -4.5, 4, 0, 20, 'st', 3],
  ['Hazardous anteroom', -3.5, 0, 0, 4.5, -7.5, 'hz', 4], ['Hazardous clean room', 0, 0, 4, 4.5, -15, 'hz', 4], ['Non-sterile room', 4, -4.5, 7.5, 4.5, -2.5, 'ns', 1],
];
const KIND = { st: 0x5aa7ef, hz: 0xf0a34a, ns: 0x3f6f9c };
const WALLS = [
  [-7, -4.5, 0.6, -4.5], [3.2, -4.5, 7.5, -4.5], [-7, 4.5, 0.6, 4.5], [3.2, 4.5, 7.5, 4.5], [-7, -4.5, -7, 3.2], [7.5, -4.5, 7.5, 4.5],
  [-3.5, -4.5, -3.5, -2.8], [-3.5, -1.9, -3.5, 1.9], [-3.5, 2.8, -3.5, 4.5],
  [-3.5, 0, 0, 0], [0, 0, 4, 0], [0, -4.5, 0, -2.6], [0, -1.7, 0, -1.2], [0, -0.6, 0, 0], [0, 0, 0, 1.7], [0, 2.6, 0, 4.5],
  [4, -4.5, 4, -0.6], [4, 0.6, 4, 4.5],
];
const GLASS = [[0.6, -4.5, 3.2, -4.5], [0.6, 4.5, 3.2, 4.5]]; // view windows into the clean rooms
// air moves from higher to lower pressure through each door: [x, z, direction x]
const FLOWS = [[-3.5, -2.35, -1], [0, -2.15, -1], [-3.5, 2.35, 1], [0, 2.15, 1]];
// camera: hero, then per chapter: [target x, target z, azimuth, polar, distance]
const CAMS = [[1.5, 0.3, 32, 44, 39.5], [0.25, 0, 18, 22, 36], [5.2, 0, 55, 46, 26], [-3, -1, 20, 46, 27], [-0.7, -1.6, 22, 46, 30], [1.6, 2.2, 160, 46, 27], [0.25, 0, 24, 36, 34], [0.25, 0, 30, 40, 34]];

const canvasTex = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new CanvasTex(c); t.colorSpace = SRGB; t.anisotropy = 8; return t; };
const pillTex = (txt, dot = '#1a73bb', bg = '#0b1f3a', fg = '#ffffff') => { const m = document.createElement('canvas').getContext('2d'); m.font = '700 58px Inter, Arial, sans-serif'; const cw = Math.ceil(m.measureText(txt).width) + 140;
  return canvasTex(cw, 128, x => { x.fillStyle = bg; x.beginPath(); x.roundRect(4, 10, cw - 8, 108, 54); x.fill(); x.strokeStyle = 'rgba(124,192,240,0.55)'; x.lineWidth = 3; x.stroke(); x.fillStyle = dot; x.beginPath(); x.arc(60, 64, 15, 0, 7); x.fill();
    x.fillStyle = fg; x.font = '700 58px Inter, Arial, sans-serif'; x.textBaseline = 'middle'; x.fillText(txt, 96, 68); }); };
const arrowTex = col => canvasTex(256, 128, x => { x.fillStyle = col; for (let i = 0; i < 3; i++) { const o = 20 + i * 72; x.beginPath(); x.moveTo(o, 18); x.lineTo(o + 46, 64); x.lineTo(o, 110); x.lineTo(o + 22, 110); x.lineTo(o + 68, 64); x.lineTo(o + 22, 18); x.closePath(); x.fill(); } });

const glowTex = (c0, c1) => canvasTex(128, 128, x => { const g = x.createRadialGradient(64, 64, 2, 64, 64, 64); g.addColorStop(0, c0); g.addColorStop(1, c1); x.fillStyle = g; x.fillRect(0, 0, 128, 128); });
const tileTex = () => { const t = canvasTex(256, 256, x => { x.fillStyle = '#d3dde6'; x.fillRect(0, 0, 256, 256); x.strokeStyle = 'rgba(255,255,255,0.55)'; x.lineWidth = 2; x.strokeRect(1, 1, 254, 254); x.fillStyle = 'rgba(255,255,255,0.18)'; for (let i = 0; i < 60; i++) x.fillRect(rnd(i) * 256, rnd(i + 70) * 256, 3, 3); }); t.wrapS = t.wrapT = 1000; t.repeat.set(12, 7.5); return t; };

export function createBuild(canvas, opts = {}) {
  const r = new Renderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
  r.setPixelRatio(Math.min(devicePixelRatio, 1.75));
  r.outputColorSpace = SRGB; r.toneMapping = ACES; r.toneMappingExposure = 1.0;
  r.shadowMap.enabled = true; r.shadowMap.type = PCFSoft;
  const scene = new Scene();
  const pm = new PMREM(r); scene.environment = pm.fromScene(new RoomEnv(), 0.04).texture; scene.environmentIntensity = 0.14; pm.dispose();
  const cam = new PerspCam(30, 1, 0.1, 200);
  scene.add(new HemiLight(0x7fa3d0, 0x0c1a2e, 0.2));
  const sun = new DirLight(0x9cc0ee, 0.7); sun.position.set(-9, 15, 11); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -11, right: 11, top: 11, bottom: -11, near: 1, far: 50 });
  sun.shadow.bias = -4e-4; sun.shadow.normalBias = 0.03; sun.shadow.radius = 5; scene.add(sun);

  const mat = (c, o = {}) => new StdMat({ color: c, roughness: 0.7, metalness: 0, ...o });
  const M = {
    slab: mat(0x060f1e, { roughness: 0.55 }), shell: mat(0x0c2b4f, { roughness: 0.45 }), floor: new StdMat({ color: 0xfff4e2, map: tileTex(), roughness: 0.28, metalness: 0.05, emissive: 0xffe2b8, emissiveIntensity: 0.3 }), cove: mat(0x9fb2c4, { roughness: 0.5 }), door: mat(0xe4ebf1, { roughness: 0.4 }), frame: mat(0x1d3048, { roughness: 0.5 }), rim: new StdMat({ color: 0x1a73bb, emissive: 0x1a73bb, emissiveIntensity: 2.2 }), okl: new StdMat({ color: 0x17936a, emissive: 0x17d38f, emissiveIntensity: 1.4 }), screen: new StdMat({ color: 0x0c4379, emissive: 0x3f9ee8, emissiveIntensity: 0.9 }), panel: new StdMat({ color: 0xf4efe4, roughness: 0.5, emissive: 0xffdba6, emissiveIntensity: 0.42 }), cap: mat(0x0c4379, { roughness: 0.6 }),
    steel: new StdMat({ color: 0xd5dce3, metalness: 0.6, roughness: 0.3, emissive: 0xd5dce3, emissiveIntensity: 0.3 }), top: new StdMat({ color: 0xf3f5f7, metalness: 0.3, roughness: 0.2, emissive: 0xfff2dc, emissiveIntensity: 0.35 }), white: new StdMat({ color: 0xffffff, roughness: 0.45, emissive: 0xfff2dc, emissiveIntensity: 0.4 }),
    glass: new StdMat({ color: 0xa9d3ef, roughness: 0.05, metalness: 0.1, transparent: true, opacity: 0.3, depthWrite: false }),
    sash: new StdMat({ color: 0xbfe2fb, roughness: 0.05, transparent: true, opacity: 0.4, depthWrite: false }),
    lit: new StdMat({ color: 0xffffff, emissive: 0xdff1ff, emissiveIntensity: 1.2 }),
    ceil: new StdMat({ color: 0xcfe7fb, roughness: 0.3, transparent: true, opacity: 0, depthWrite: false }),
    hepa: new StdMat({ color: 0xffffff, emissive: 0x7cc0f0, emissiveIntensity: 0, roughness: 0.5 }),
    duct: mat(0xc6ced6, { metalness: 0.6, roughness: 0.3 }), hzduct: mat(0xf0a34a, { metalness: 0.2, roughness: 0.45 }),
    red: mat(0xd6453b), mat: mat(0x2f6fb0, { roughness: 0.9 }), green: mat(0x17936a), blue: mat(0x1a73bb), amber: mat(0xf0a34a), dark: mat(0x27303a, { roughness: 0.4 }),
    shelf: new StdMat({ color: 0xe9edf1, roughness: 0.5, emissive: 0xfff2dc, emissiveIntensity: 0.3 }), garb: mat(0x8fc3ea, { roughness: 0.9 }), bin: mat(0xe8eef3, { roughness: 0.6 }),
  };
  const box = (w, h, d, m, x = 0, y = 0, z = 0, shadow = true) => { const g = new BoxGeo(w, h, d); g.translate(0, h / 2, 0); const o = new Mesh(g, m); o.position.set(x, y, z); o.castShadow = shadow; o.receiveShadow = true; return o; };
  const run = (x1, z1, x2, z2, y, t, h, m) => { const len = Math.hypot(x2 - x1, z2 - z1) + t, g = new BoxGeo(len, h, t); g.translate(len / 2 - t / 2, h / 2, 0); const o = new Mesh(g, m); o.position.set(x1, y, z1); o.rotation.y = -Math.atan2(z2 - z1, x2 - x1); o.castShadow = true; o.receiveShadow = true; return o; };
  const add = o => { scene.add(o); return o; };
  const label = (tex, h, x, y, z) => { const o = add(new Mesh(new PlaneGeo(h * tex.image.width / tex.image.height, h), new BasicMat({ map: tex, transparent: true, opacity: 0, depthWrite: false, depthTest: false }))); o.renderOrder = 9; o.position.set(x, y, z); return o; };
  // a laminar-airflow hood: steel base, work tray, glass sash, blower box, lit work zone
  const hood = (w, d, x, z, ry, hzd) => { const g = new Group(); g.position.set(x, 0, z); g.rotation.y = ry;
    g.add(box(w, 0.86, d, M.steel), box(w, 0.04, d, M.top, 0, 0.86, 0), box(0.06, 0.9, d, M.white, -w / 2 + 0.03, 0.9, 0), box(0.06, 0.9, d, M.white, w / 2 - 0.03, 0.9, 0),
      box(w, 0.06, d, M.lit, 0, 1.74, 0), box(w, 0.42, d, hzd ? M.amber : M.white, 0, 1.8, 0), box(w * 0.9, 0.04, 0.02, M.dark, 0, 1.05, d / 2 - 0.02));
    const sh = box(w - 0.1, 0.68, 0.02, M.sash, 0, 1.06, d / 2 - 0.05, false); sh.rotation.x = -0.12; g.add(sh);
    g.add(box(w, 0.1, 0.02, M.dark, 0, 1.86, d / 2 + 0.005, false), box(0.05, 0.05, 0.02, M.green, w / 2 - 0.15, 1.885, d / 2 + 0.012, false), box(0.18, 0.06, 0.02, M.lit, -w / 2 + 0.22, 1.88, d / 2 + 0.012, false), box(0.012, 0.8, 0.012, M.dark, 0, 0.04, d / 2 + 0.003, false), box(0.02, 0.2, 0.03, M.top, -0.07, 0.45, d / 2 + 0.01, false), box(0.02, 0.2, 0.03, M.top, 0.07, 0.45, d / 2 + 0.01, false), box(w, 0.08, 0.02, M.dark, 0, 0, d / 2 + 0.002, false),
      box(w * 0.8, 0.02, 0.02, M.steel, 0, 1.62, -d / 4, false), box(0.14, 0.24, 0.03, M.sash, w * 0.22, 1.36, -d / 4, false), box(0.11, 0.2, 0.03, M.sash, -w * 0.2, 1.4, -d / 4, false), box(0.3, 0.015, 0.2, M.garb, 0, 0.9, 0.1, false));
    [-0.3, -0.12, 0.1, 0.3].forEach((k, i) => g.add(box(0.06, 0.1 + (i % 2) * 0.05, 0.06, hzd ? M.amber : i % 2 ? M.blue : M.white, k * w, 0.9, -0.05, false))); return g; };
  const cart = (x, z) => { const g = new Group(); g.position.set(x, 0, z); for (const y of [0.15, 0.5, 0.85]) g.add(box(0.7, 0.03, 0.45, M.steel, 0, y, 0)); for (const [a, b] of [[-0.33, -0.2], [0.33, -0.2], [-0.33, 0.2], [0.33, 0.2]]) g.add(box(0.03, 0.88, 0.03, M.steel, a, 0, b)); g.add(box(0.5, 0.14, 0.32, M.garb, 0, 0.18, 0, false), box(0.26, 0.12, 0.3, M.white, -0.17, 0.53, 0, false), box(0.22, 0.1, 0.24, M.blue, 0.18, 0.53, 0, false), box(0.66, 0.025, 0.025, M.steel, 0, 0.95, -0.22, false)); return g; };

  add(box(16.4, 0.3, 10.8, M.slab, 0.25, -0.3, 0, false));
  add(box(14.5, 0.02, 9, M.floor, 0.25, 0, 0, false));
  // a lit brand-blue edge and a soft ground shadow, so the model sits on the page instead of floating
  add(box(16.5, 0.035, 10.9, M.rim, 0.25, -0.31, 0, false));
  { const sh = add(new Mesh(new PlaneGeo(30, 22), new BasicMat({ map: glowTex('rgba(0,0,0,0.6)', 'rgba(0,0,0,0)'), transparent: true, depthWrite: false }))); sh.rotation.x = -Math.PI / 2; sh.position.set(0.6, -0.33, 0.6); }
  // coved wall base on every wall
  WALLS.forEach(([a, b, c, d]) => add(run(a, b, c, d, 0, 0.17, 0.11, M.cove)));
  // doors: frame posts, a leaf held open with a vision panel, an interlock light above. [hinge x, z, axis, width, swing]
  const DOORS = [[-7, 3.2, 'z', 1.3, -1.1], [-3.5, -2.8, 'z', 0.9, 1.15], [-3.5, 1.9, 'z', 0.9, -1.15], [0, -2.6, 'z', 0.9, 1.15], [0, 1.7, 'z', 0.9, -1.15], [4, -0.6, 'z', 1.2, 1.2]];
  const doors = DOORS.map(([x, z, ax, w, sw]) => { const g = new Group(); g.position.set(x, 0, z);
    g.add(box(0.16, H, 0.06, M.frame, 0, 0, 0), box(0.16, H, 0.06, M.frame, 0, 0, w), box(0.1, 0.07, 0.1, M.okl, 0, H + 0.05, w / 2, false));
    const lf = new Group(); lf.rotation.y = sw; lf.add(box(0.05, 2.0, w - 0.06, M.door, 0, 0, w / 2), box(0.06, 0.7, w * 0.42, M.glass, 0, 1.05, w / 2, false), box(0.09, 0.04, 0.16, M.steel, 0, 1.0, w - 0.18, false), box(0.06, 0.24, w - 0.12, M.steel, 0, 0.04, w / 2, false), box(0.06, 0.3, 0.12, M.steel, 0, 1.1, w - 0.2, false)); g.add(lf);
    g.add(box(0.2, 0.16, 0.16, M.white, 0, 1.3, -0.28, false), box(0.22, 0.07, 0.1, M.blue, 0, 1.36, -0.28, false)); add(g); return g; });
  // pools of light on the floor under every HEPA filter and at each hood
  const pools = [[-1.75, -2.25, 2.6], [1, -1.6, 2.4], [2.6, -3, 2.4], [3.1, -1, 2.2], [-1.75, 2.25, 2.6], [1, 1.6, 2.4], [2.8, 3, 2.4], [-5.25, 0, 4.2], [5.75, 0, 3.6]].map(([x, z, s]) => { const o = add(new Mesh(new PlaneGeo(s, s), new BasicMat({ map: glowTex('rgba(255,222,160,0.85)', 'rgba(255,222,160,0)'), transparent: true, depthWrite: false }))); o.rotation.x = -Math.PI / 2; o.position.set(x, 0.045, z); o.renderOrder = 2; return o; });
  // room floors tinted by kind (planning), brighter when the room is in focus
  const zones = ROOMS.map(([n, x0, z0, x1, z1, pa, k], i) => { const o = add(box(x1 - x0 - 0.1, 0.02, z1 - z0 - 0.1, new StdMat({ color: KIND[k], transparent: true, opacity: 0, depthWrite: false, roughness: 0.6 }), (x0 + x1) / 2, 0.02, (z0 + z1) / 2, false)); o.userData = { i }; return o; });
  // walls, caps, view windows
  const walls = WALLS.map(([a, b, c, d], i) => { const o = add(run(a, b, c, d, 0, i < 6 ? 0.2 : 0.12, H, i < 6 ? M.shell : M.panel)); o.userData.t = i / WALLS.length; return o; });
  const caps = WALLS.map(([a, b, c, d]) => add(run(a, b, c, d, H, 0.15, 0.05, M.cap)));
  const glass = GLASS.map(([a, b, c, d]) => [add(run(a, b, c, d, 0, 0.12, 0.85, M.panel)), add(run(a, b, c, d, 0.85, 0.04, H - 0.85, M.glass)), add(run(a, b, c, d, H, 0.15, 0.05, M.cap))]).flat();
  // 1 non-sterile room: two benches, a powder containment hood with its duct, a balance, a fridge, a cart
  const ns = add(new Group());
  ns.add(box(3, 0.9, 0.7, M.white, 5.75, 0, -4.05), box(3.05, 0.04, 0.75, M.top, 5.75, 0.9, -4.05), hood(1.3, 0.7, 6.55, -4.05, 0, false), box(0.3, 1.2, 0.3, M.duct, 6.55, 2.22, -4.05),
    box(2.6, 0.9, 0.7, M.white, 5.75, 0, 4.05), box(2.65, 0.04, 0.75, M.top, 5.75, 0.9, 4.05), box(0.3, 0.1, 0.3, M.dark, 5.1, 0.94, 4.05), box(0.4, 0.2, 0.3, M.blue, 6.1, 0.94, 4.05), box(0.7, 1.8, 0.65, M.white, 7.05, 0, 1.4), cart(5.75, 0.2));
  // 2 gowning hub + anteroom: hand-wash sink, garb shelves, bench, clean line, sticky mats, pass-through
  const an = add(new Group());
  an.add(box(1.2, 0.9, 0.6, M.steel, -6.2, 0, -4.05), box(1.25, 0.05, 0.65, M.top, -6.2, 0.9, -4.05), box(0.5, 0.06, 0.35, M.dark, -6.2, 0.93, -4.05),
    box(0.45, 1.9, 1.6, M.shelf, -6.72, 0, -1.3), box(0.36, 0.25, 1.4, M.garb, -6.7, 0.5, -1.3), box(0.36, 0.25, 1.4, M.garb, -6.7, 1.0, -1.3), box(0.36, 0.2, 1.4, M.white, -6.7, 1.45, -1.3),
    box(0.45, 0.45, 2.2, M.dark, -5.0, 0, 1.2), box(0.08, 0.006, 8.8, M.red, -4.4, 0.03, 0, false), box(0.7, 0.006, 0.9, M.mat, -3.9, 0.03, -2.35, false), box(0.7, 0.006, 0.9, M.mat, -3.9, 0.03, 2.35, false),
    box(1.6, 0.9, 0.6, M.steel, -1.75, 0, -4.05), box(1.65, 0.05, 0.65, M.top, -1.75, 0.9, -4.05), box(0.6, 0.06, 0.4, M.dark, -1.75, 0.93, -4.05), cart(-2.4, -0.7));
  an.add(box(0.5, 0.55, 0.6, M.steel, 0, 0.95, -0.9));
  // 3 sterile clean room: ISO 5 hood, carts
  const cr = add(new Group());
  cr.add(hood(1.9, 0.8, 1.6, -4.0, 0, false), cart(3.3, -1.1), cart(0.8, -0.8), box(0.5, 0.5, 0.5, M.bin, 3.6, 0, -3.9));
  // 4 hazardous clean room: containment cabinet, exhaust to the roof, low return grilles
  const hz = add(new Group());
  hz.add(hood(1.8, 0.8, 1.8, 4.0, Math.PI, true), box(0.36, 2.4, 0.36, M.hzduct, 2.35, 2.2, 4.0), box(0.6, 0.2, 0.6, M.hzduct, 2.35, 4.6, 4.0), cart(3.3, 1.2), box(0.5, 0.5, 0.5, M.amber, 0.5, 0, 0.5));
  for (const [x, z] of [[0.15, 3.6], [3.85, 3.6], [-3.35, 3.6], [-0.15, 3.6]]) hz.add(box(0.06, 0.35, 0.6, M.duct, x, 0.15, z, false));
  const stool = (x, z) => { const g = new Group(); g.position.set(x, 0, z); const s = new Mesh(new CylGeo(0.19, 0.19, 0.06, 20), M.dark); s.position.y = 0.6; s.castShadow = true; const l = new Mesh(new CylGeo(0.03, 0.03, 0.6, 8), M.steel); l.position.y = 0.3; const f = new Mesh(new CylGeo(0.22, 0.22, 0.03, 20), M.steel); f.position.y = 0.015; g.add(s, l, f); return g; };
  const screen = (x, y, z, ry = 0) => { const g = new Group(); g.position.set(x, y, z); g.rotation.y = ry; g.add(box(0.5, 0.32, 0.03, M.dark, 0, 0.1, 0), box(0.46, 0.27, 0.01, M.screen, 0, 0.125, 0.02, false), box(0.06, 0.1, 0.06, M.dark, 0, 0, 0)); return g; };
  const stock = (x, y, z, n, dz, m) => { const g = new Group(); for (let i = 0; i < n; i++) { const b = new Mesh(new CylGeo(0.05, 0.05, 0.16, 10), i % 3 === 0 ? M.amber : m); b.position.set(x, y + 0.08, z + i * dz); b.castShadow = true; g.add(b); } return g; };
  ns.add(stool(6.55, -3.3), stool(5.3, 3.35), screen(4.9, 0.94, -4.15), stock(5.6, 0.94, -4.2, 1, 0, M.white), box(2.6, 0.04, 0.28, M.shelf, 5.75, 1.55, 4.3), stock(4.7, 1.59, 4.3, 1, 0, M.white));
  for (let i = 0; i < 9; i++) { const b = new Mesh(new CylGeo(0.05, 0.05, 0.16, 10), i % 3 === 0 ? M.amber : i % 3 === 1 ? M.white : M.blue); b.position.set(4.75 + i * 0.25, 1.67, 4.3); b.castShadow = true; ns.add(b); }
  an.add(box(0.03, 0.3, 0.03, M.steel, -6.2, 0.95, -4.25), box(0.03, 0.03, 0.2, M.steel, -6.2, 1.24, -4.16), box(0.5, 0.6, 0.06, M.white, -5.2, 1.2, -4.42), screen(-1.3, 0.95, -4.15), stool(-1.75, -3.3), box(0.4, 0.55, 0.4, M.bin, -6.6, 0, 3.9), box(0.4, 0.55, 0.4, M.blue, -6.1, 0, 3.9));
  cr.add(stool(1.6, -3.2), box(0.9, 0.9, 0.55, M.steel, 3.45, 0, -2.6), box(0.95, 0.04, 0.6, M.top, 3.45, 0.9, -2.6), screen(3.45, 0.94, -2.6, -Math.PI / 2));
  hz.add(stool(1.8, 3.2), box(0.9, 0.9, 0.55, M.steel, 3.45, 0, 2.3), box(0.95, 0.04, 0.6, M.top, 3.45, 0.9, 2.3), box(0.45, 0.6, 0.45, M.amber, -2.9, 0, 3.9), box(0.6, 1.7, 0.5, M.shelf, -0.5, 0, 0.45));
  // detail pass: cabinet fronts and pulls, scale shield, fridge, gown rail, dispensers, pass-through doors, eyewash, waste
  for (const x of [4.6, 5.3]) ns.add(box(0.012, 0.8, 0.012, M.dark, x, 0.05, -3.695, false), box(0.02, 0.16, 0.025, M.steel, x + 0.1, 0.55, -3.69, false));
  for (const x of [4.9, 5.75, 6.6]) ns.add(box(0.012, 0.8, 0.012, M.dark, x, 0.05, 3.695, false), box(0.02, 0.16, 0.025, M.steel, x - 0.1, 0.55, 3.69, false));
  ns.add(box(0.26, 0.26, 0.26, M.sash, 5.1, 1.04, 4.05, false), box(0.012, 1.75, 0.012, M.dark, 6.695, 0.02, 1.4, false), box(0.025, 0.4, 0.03, M.steel, 6.685, 0.8, 1.34, false), box(0.025, 0.4, 0.03, M.steel, 6.685, 0.8, 1.46, false), box(0.012, 0.07, 0.2, M.lit, 6.695, 1.6, 1.2, false), box(0.34, 0.22, 0.3, M.bin, 4.55, 0.94, -4.05, false), box(0.4, 0.5, 0.4, M.bin, 4.4, 0, 3.0));
  an.add(box(0.04, 0.04, 1.5, M.steel, -6.88, 1.72, 0.9, false)); for (const z of [0.35, 0.9, 1.45]) an.add(box(0.07, 0.75, 0.34, M.garb, -6.86, 0.95, z, false));
  an.add(box(0.25, 0.12, 0.1, M.blue, -6.65, 1.3, -4.4, false), box(0.25, 0.12, 0.1, M.blue, -6.65, 1.5, -4.4, false), box(0.7, 0.6, 0.03, M.sash, -6.2, 1.25, -4.42, false), box(0.4, 0.2, 0.9, M.garb, -5.0, 0.05, 1.2, false),
    box(0.02, 0.45, 0.5, M.sash, 0.26, 1.0, -0.9, false), box(0.02, 0.45, 0.5, M.sash, -0.26, 1.0, -0.9, false), box(0.05, 0.05, 0.05, M.green, 0.27, 1.52, -0.7, false), box(0.3, 0.16, 0.3, M.blue, -1.5, 0.95, -4.0, false), box(0.3, 0.16, 0.3, M.bin, -2.1, 0.95, -4.0, false));
  cr.add(box(0.3, 0.14, 0.3, M.blue, 3.45, 0.94, -2.85, false), box(0.012, 0.8, 0.5, M.dark, 3.0, 0.05, -2.6, false), box(0.5, 0.04, 0.5, M.dark, 3.6, 0.5, -3.9, false));
  hz.add(box(0.04, 0.95, 0.04, M.steel, 0.35, 0, 1.2), box(0.28, 0.05, 0.28, M.amber, 0.35, 0.95, 1.2, false), box(0.22, 0.34, 0.22, M.red, 3.75, 0, 3.2), box(0.3, 0.14, 0.3, M.amber, 3.45, 0.94, 2.1, false), box(0.012, 0.8, 0.5, M.dark, 3.0, 0.05, 2.3, false), box(0.5, 0.04, 0.5, M.dark, 0.5, 0.5, 0.5, false));
  for (const y of [0.45, 0.9, 1.35]) hz.add(box(0.5, 0.2, 0.4, y === 0.9 ? M.bin : M.amber, -0.5, y, 0.45, false));
  // glass ceilings with HEPA filters over the clean rooms, so the rooms stay readable
  const CEIL = [[-3.5, -4.5, 4, 0], [-3.5, 0, 4, 4.5]];
  const ceils = CEIL.map(([x0, z0, x1, z1]) => add(box(x1 - x0 - 0.15, 0.03, z1 - z0 - 0.15, M.ceil, (x0 + x1) / 2, H, (z0 + z1) / 2, false)));
  const HEPA = [[-1.75, -2.25], [1, -1.6], [2.6, -3], [3.1, -1], [-1.75, 2.25], [1, 1.6], [2.8, 3]];
  const hepas = HEPA.map(([x, z]) => add(box(0.9, 0.06, 0.9, M.hepa, x, H - 0.02, z, false)));
  // moving air: blue supply falling from the HEPA filters, amber exhaust rising from the hoods
  const dummy = new Obj3D(), N = 300, NE = 80;
  const air = add(new InstMesh(new SphereGeo(0.04, 6, 4), new BasicMat({ color: 0x3f9ee8, transparent: true, opacity: 0.9 }), N));
  const exh = add(new InstMesh(new SphereGeo(0.05, 6, 4), new BasicMat({ color: 0xf0a34a, transparent: true, opacity: 0.95 }), NE));
  air.frustumCulled = exh.frustumCulled = false;
  // pressure: arrows through each door (high to low), a pressure tag over every room
  const arrows = FLOWS.map(([x, z, dx]) => { const o = add(new Mesh(new PlaneGeo(0.9, 0.45), new BasicMat({ map: arrowTex(dx > 0 ? '#f0a34a' : '#1f6fd1'), transparent: true, opacity: 0, depthWrite: false }))); o.rotation.set(-Math.PI / 2, 0, dx > 0 ? 0 : Math.PI); o.position.set(x, 0.06, z); o.userData = { x, dx }; return o; });
  const signs = ROOMS.map(([n, x0, z0, x1, z1, pa]) => label(pillTex(`${pa > 0 ? '+' : '−'}${Math.abs(pa)} Pa`, '#ffffff', pa > 0 ? '#1f6fd1' : '#d9822b', '#ffffff'), 0.5, (x0 + x1) / 2, H + 0.45, (z0 + z1) / 2 + 0.9));
  const names = ROOMS.map(([n, x0, z0, x1, z1, pa, k]) => label(pillTex(n, '#' + KIND[k].toString(16).padStart(6, '0')), 0.5, (x0 + x1) / 2, H + 1.05, (z0 + z1) / 2 - (k === 'ns' ? 2.6 : 0.4)));
  // certification ticks over every room and both hoods
  const ticks = [...ROOMS.map(([n, x0, z0, x1, z1]) => [(x0 + x1) / 2, (z0 + z1) / 2 + 0.6]), [1.6, -3.6], [1.8, 3.6]].map(([x, z], i) => {
    const g = new Group(); g.position.set(x, H + 0.3, z); g.add(box(0.7, 0.08, 0.7, M.green, 0, 0, 0, false));
    const a = box(0.1, 0.04, 0.26, M.white, -0.1, 0.08, 0.05, false); a.rotation.y = Math.PI / 4; const b = box(0.1, 0.04, 0.48, M.white, 0.1, 0.08, -0.03, false); b.rotation.y = -Math.PI / 4;
    g.add(a, b); add(g); return { o: g, t: 0.1 + i * 0.08 };
  });

  let VW = 1, VH = 1, zoom = 1, P = 0, T = 0, T0 = performance.now(), raf = 0, vis = true, C = [0, 0, 0, 0, 0, 0, 0], FIN = 1, D = 30;
  const tmp = new Vec3(), look = new Vec3();
  const io = new IntersectionObserver(es => { vis = es[0].isIntersecting; loop(); }); io.observe(canvas);

  function airFrame() {
    const c = C, end = 1 - rng(P, 0.86, 0.9);
    const sup = Math.max(FIN, rng(c[2], 0.3, 0.6) * 0.6, rng(c[3], 0.25, 0.55), rng(c[4], 0.3, 0.6) * 0.8, rng(c[5], 0, 0.2), rng(c[6], 0, 0.2)) * end;
    for (let i = 0; i < N; i++) {
      const [hx, hz2] = HEPA[i % HEPA.length], f = fr(T * 0.32 + rnd(i)), room = ROOMS.find(([n, x0, z0, x1, z1]) => hx > x0 && hx < x1 && hz2 > z0 && hz2 < z1);
      let x = hx + (rnd(i * 3) - 0.5) * 0.8, z = hz2 + (rnd(i * 7) - 0.5) * 0.8; const y = H - 0.1 - f * (H - 0.2);
      if (room && f > 0.65) { const g = (f - 0.65) / 0.35, wx = x - room[1] < room[3] - x ? room[1] + 0.15 : room[3] - 0.15; x = lerp(x, wx, g * g); }
      dummy.position.set(x, y, z); dummy.scale.setScalar(sup > 0.01 ? Math.sin(Math.PI * f) * sup + 1e-4 : 1e-4); dummy.updateMatrix(); air.setMatrixAt(i, dummy.matrix);
    }
    air.instanceMatrix.needsUpdate = true;
    const e1 = Math.max(FIN, rng(c[1], 0.35, 0.6), rng(c[5], 0, 0.2)), e2 = Math.max(FIN, rng(c[4], 0.35, 0.6), rng(c[5], 0, 0.2));
    for (let i = 0; i < NE; i++) {
      const f = fr(T * 0.45 + rnd(i + 99)), h2 = i % 2 === 0, [sx, sz, y0] = h2 ? [2.35, 4.0, 2.2] : [6.55, -4.05, 2.1], on = (h2 ? e2 : e1) * end;
      dummy.position.set(sx + (rnd(i) - 0.5) * 0.18, y0 + f * 2.6, sz + (rnd(i + 5) - 0.5) * 0.18); dummy.scale.setScalar(on > 0.01 ? (1 - f * 0.5) * on + 1e-4 : 1e-4); dummy.updateMatrix(); exh.setMatrixAt(i, dummy.matrix);
    }
    exh.instanceMatrix.needsUpdate = true;
    const pr = Math.max(FIN * 0.9, rng(c[5], 0.05, 0.3) * (1 - rng(c[6], 0.8, 1)));
    arrows.forEach(o => { o.material.opacity = pr * (0.6 + 0.4 * Math.sin(T * 4)); o.visible = pr > 0.01; o.position.x = o.userData.x + o.userData.dx * 0.18 * fr(T * 0.8); });
  }

  function set(p) {
    P = p; FIN = 1 - ss(rng(p, 0.02, 0.07)); C = [0, 1, 2, 3, 4, 5, 6].map(i => chp(p, i));
    const c = C, asp = Math.max(1, 1.35 / (VW / VH));
    let tx = CAMS[0][0], tz = CAMS[0][1], az = CAMS[0][2], po = CAMS[0][3], di = CAMS[0][4];
    for (let i = 0; i < 7; i++) { const k = ss(rng(p, PH.ch[i][0] - 0.035, PH.ch[i][0] + 0.03)); tx = lerp(tx, CAMS[i + 1][0], k); tz = lerp(tz, CAMS[i + 1][1], k); az = lerp(az, CAMS[i + 1][2], k); po = lerp(po, CAMS[i + 1][3], k); di = lerp(di, CAMS[i + 1][4], k); }
    az += 5 * Math.sin(p * Math.PI * 2);
    if (VW >= 768 && VW < 1000) { tx -= 3.4 * FIN; tz -= 2.6 * FIN; }
    look.set(tx, 0.7, tz);
    const A = az * Math.PI / 180, PO = po * Math.PI / 180; D = di * asp * zoom * (VW < 768 ? 1.25 : 1);
    cam.position.set(look.x + Math.sin(PO) * Math.sin(A) * D, look.y + Math.cos(PO) * D, look.z + Math.sin(PO) * Math.cos(A) * D); cam.lookAt(look); if (OV) { const [ox, oy, oz, oa, op, od] = OV, a2 = oa * Math.PI / 180, p2 = op * Math.PI / 180; D = od * 1.15; look.set(ox, oy, oz); cam.position.set(ox + Math.sin(p2) * Math.sin(a2) * od, oy + Math.cos(p2) * od, oz + Math.sin(p2) * Math.cos(a2) * od); cam.lookAt(look); }
    // which room is in focus: chapter 1 non-sterile, 2 gowning + anteroom, 3 sterile, 4 hazardous
    const foc = [1, 2, 3, 4].map(i => rng(c[i], 0, 0.15) * (1 - rng(c[i], 0.92, 1)));
    const anyF = Math.max(...foc);
    zones.forEach(o => { const ch = ROOMS[o.userData.i][7], kind = rng(c[0], 0.1, 0.4) * (1 - rng(c[1], 0, 0.2)), f = foc[ch - 1] || 0, pr = rng(c[5], 0.05, 0.3) * (1 - rng(c[6], 0.8, 1));
      o.material.opacity = Math.max(0.5 * kind, 0.5 * f, 0.34 * FIN, 0.4 * pr); o.visible = o.material.opacity > 0.01; });
    // walls rise in chapter 0 (and stand finished in the hero)
    walls.forEach((o, i) => { const v = Math.max(FIN, eo(rng(c[0], 0.35 + o.userData.t * 0.4, 0.55 + o.userData.t * 0.4))); o.scale.y = Math.max(v, 1e-4); o.visible = v > 0; caps[i].visible = v > 0.98; });
    const gl = Math.max(FIN, rng(c[0], 0.85, 1)); glass.forEach(o => { o.visible = gl > 0.5; }); doors.forEach(o => { o.visible = gl > 0.5; }); const pl = Math.max(FIN, rng(c[1], 0, 0.3)); pools.forEach(o => { o.material.opacity = pl; o.visible = pl > 0.01; });
    const show = (g, v) => { g.visible = v > 0; g.position.y = (1 - v) * 1.2; };
    show(ns, Math.max(FIN, eo(rng(c[1], 0.1, 0.45)))); show(an, Math.max(FIN, eo(rng(c[2], 0.05, 0.4)))); show(cr, Math.max(FIN, eo(rng(c[3], 0.05, 0.4)))); show(hz, Math.max(FIN, eo(rng(c[4], 0.05, 0.4))));
    M.hepa.emissiveIntensity = 0.9 * Math.max(FIN, rng(c[3], 0.2, 0.5), rng(c[2], 0.3, 0.6) * 0.6, c[4] > 0.25 ? 1 : 0);
    hepas.forEach((o, i) => { o.visible = FIN > 0.5 || (i === 0 ? c[2] > 0.25 : i >= 4 ? c[4] > 0.25 : c[3] > 0.15); });
    M.ceil.opacity = 0.16 * Math.max(FIN, rng(c[2], 0.3, 0.6)); ceils.forEach(o => { o.visible = M.ceil.opacity > 0.01; });
    // room names: always readable, the focused room's name brightest; sized to stay legible at every distance
    const ls = D / zoom / asp / 26 * (VW < 768 ? 1.5 : 1);
    names.forEach((o, i) => { const f = foc[ROOMS[i][7] - 1] || 0, base = Math.max(FIN, rng(c[0], 0.2, 0.5) * (1 - rng(c[5], 0, 0.15)));
      o.material.opacity = Math.max(base * (1 - rng(anyF, 0.05, 0.3)), f); o.visible = o.material.opacity > 0.01; o.quaternion.copy(cam.quaternion); o.scale.setScalar(ls); });
    signs.forEach((o, i) => { const v = eo(rng(c[5], 0.08 + i * 0.07, 0.25 + i * 0.07)) * (1 - rng(c[6], 0.85, 1)); o.material.opacity = v; o.visible = v > 0.01; o.quaternion.copy(cam.quaternion); o.scale.setScalar(ls); });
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
  function dispose() { cancelAnimationFrame(raf); io.disconnect(); scene.traverse(o => { o.geometry?.dispose(); const m = o.material; (Array.isArray(m) ? m : m ? [m] : []).forEach(x => { x.map?.dispose(); x.dispose(); }); }); scene.environment?.dispose(); r.dispose(); }
  let OV = null;
  // section clips: render one frame of state p from a given camera [x, y, z, azimuth, polar, distance] at time t
  function frame(p, w, h, cv, t = 0) { const keep = [VW, VH], kt = typeof T === 'number' ? T : 0; r.setPixelRatio(1); r.setClearColor(0x040d1c, 1); resize(w, h); OV = cv; if (typeof T === 'number') T = t; set(p); render(); OV = null; if (typeof T === 'number') T = kt; const u = canvas.toDataURL('image/jpeg', 0.92); r.setClearColor(0x000000, 0); r.setPixelRatio(Math.min(devicePixelRatio, 1.75)); resize(...keep); return u; }
  return { frame, set, render, resize, project, still, dispose, setZoom: z => { zoom = z; } };
}
