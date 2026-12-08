// Labs & Clean Rooms page 3D (Sandy 8 Dec, "every page like Construction"): a compounding lab built room by room.
// Generic layout drawn for this page (not traced from any client drawing). NAPRA logic: sterile rooms sit behind anterooms,
// non-hazardous rooms are positive, hazardous rooms are negative and exhausted outside.
// Same API as con-build (set, render, resize, project, still, dispose, setZoom), so con-scroll.js drives it.
import { W as Renderer, l as SRGB, o as ACES, P as PCFSoft, S as Scene, p as PerspCam, H as HemiLight, D as DirLight,
  d as StdMat, G as Group, V as Vec3, M as Mesh, B as BoxGeo, e as BufGeo, F as F32Attr, L as LineMat, f as LineSegs } from './three.module.BIpL_u75.js';

const cl = t => Math.min(Math.max(t, 0), 1);
const rng = (t, a, b) => cl((t - a) / (b - a));
const eo = t => 1 - (1 - t) ** 3;
const ss = t => t * t * (3 - 2 * t);
const lerp = (a, b, t) => a + (b - a) * t;

export const PH = { hero: [0, 0.04], ch: [[0.04, 0.16], [0.16, 0.28], [0.28, 0.4], [0.4, 0.52], [0.52, 0.64], [0.64, 0.76], [0.76, 0.88]], real: [0.9, 0.98] };
const chp = (p, i) => rng(p, PH.ch[i][0], PH.ch[i][1]);

const R = 14, Z = 9, H = 2.7, X0 = -R / 2, Z0 = -Z / 2, FRONT = Z / 2;
// rooms: [key, x1, z1, x2, z2, pressure sign (+1 positive, -1 negative, 0 neutral), chapter it appears in]
const ROOMS = {
  ns: [-7, -4.5, -3.4, -1, 0, 1], nsh: [-3.4, -4.5, -1, -1, -1, 1],
  a1: [-1, -1, 1.5, 1.5, 0.6, 2], g: [1.5, -1, 4, 1.5, 0.3, 2], a2: [4, -1, 7, 1.5, -0.5, 2],
  c1: [-1, -4.5, 1.5, -1, 1, 3], s: [1.5, -4.5, 4, -1, -0.5, 3], c2: [4, -4.5, 7, -1, -1, 4],
};
const NS_WALLS = [[-3.4, -4.5, -3.4, -1], [-7, -1, -5.8, -1], [-4.8, -1, -2.9, -1], [-1.9, -1, -1, -1]];
const POD_WALLS = [[-1, 1.5, 2.25, 1.5], [3.25, 1.5, 7, 1.5], [-1, -4.5, -1, 1.5], [1.5, -0.3, 1.5, 1.5], [4, -0.3, 4, 1.5]];
const POD_BACK = [[1.5, -4.5, 1.5, -1], [4, -4.5, 4, -1], [-1, -1, -0.25, -1], [0.75, -1, 2.25, -1], [3.25, -1, 4.5, -1], [5.5, -1, 7, -1], [1.5, -1, 1.5, -0.3], [4, -1, 4, -0.3]];
// air moves from higher to lower pressure: [x1, z1, x2, z2]
const FLOWS = [[0.25, -2.4, 0.25, 0.6], [0.7, 0.1, 2.5, 0.1], [2.75, 0.7, 2.75, 3.2], [3.1, 0.1, 5.3, 0.1], [2.75, -0.4, 2.75, -2.7], [5.5, 0.7, 5.5, -2.6], [-2.2, 1.2, -2.2, -2.7]];

export function createBuild(canvas) {
  const r = new Renderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
  r.setPixelRatio(Math.min(devicePixelRatio, 1.75));
  r.outputColorSpace = SRGB; r.toneMapping = ACES; r.toneMappingExposure = 1.05;
  r.shadowMap.enabled = true; r.shadowMap.type = PCFSoft;
  const scene = new Scene();
  const cam = new PerspCam(30, 1, 0.5, 200);
  const target = new Vec3(0, 0.6, -0.4);
  scene.add(new HemiLight(0xe4ecf6, 0x1b2733, 1.5));
  const sun = new DirLight(0xfff4e4, 2.6); sun.position.set(-9, 16, 11); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -11, right: 11, top: 11, bottom: -11, near: 1, far: 50 });
  sun.shadow.bias = -5e-4; sun.shadow.normalBias = 0.03; scene.add(sun);
  const fill = new DirLight(0x9cc8ea, 0.6); fill.position.set(10, 6, -6); scene.add(fill);

  const mat = (c, o = {}) => new StdMat({ color: c, roughness: 0.82, metalness: 0, ...o });
  const M = {
    shell: mat(0xeef1f4), slab: mat(0xd5dbe2), floor: mat(0xe6e9ed, { roughness: 0.5 }),
    panel: mat(0xfafbfc, { roughness: 0.35 }), wall: mat(0xf2f4f6, { roughness: 0.6 }), trim: mat(0x8fa6bb, { roughness: 0.4, metalness: 0.3 }),
    hood: mat(0xc9d2db, { metalness: 0.45, roughness: 0.35 }), hoodGlass: new StdMat({ color: 0x9cc8ea, roughness: 0.1, transparent: true, opacity: 0.45 }),
    hepa: mat(0xffffff, { roughness: 0.3, emissive: 0x7cc0f0, emissiveIntensity: 0 }), duct: mat(0xc6ced6, { metalness: 0.5, roughness: 0.35 }),
    dark: mat(0x2b3138, { roughness: 0.5 }), green: mat(0x2fa86a, { roughness: 0.5 }), white: mat(0xffffff, { roughness: 0.5 }), wood: mat(0xc8a27a, { roughness: 0.6 }),
    pos: mat(0x1a73bb, { roughness: 0.6 }), neg: mat(0xf2a33a, { roughness: 0.6 }),
    glass: new StdMat({ color: 0xa9d3ef, roughness: 0.08, transparent: true, opacity: 0.22, depthWrite: false }),
    sign: new StdMat({ color: 0x0c4379, emissive: 0x1a73bb, emissiveIntensity: 0 }),
  };
  const lm = (c, o = 1) => new LineMat({ color: c, transparent: true, opacity: o, depthWrite: false });
  const box = (w, h, d, m, x = 0, y = 0, z = 0, shadow = true, fromStart = false) => {
    const g = new BoxGeo(w, h, d); g.translate(fromStart ? w / 2 : 0, h / 2, 0);
    const o = new Mesh(g, m); o.position.set(x, y, z); o.castShadow = shadow; o.receiveShadow = true; return o;
  };
  const lines = (pts, m) => { const g = new BufGeo(); g.setAttribute('position', new F32Attr(pts, 3)); return new LineSegs(g, m); };
  const run = (x1, z1, x2, z2, y, t, h, m) => {
    const len = Math.hypot(x2 - x1, z2 - z1), o = box(len, h, t, m, x1, y, z1, true, true);
    o.rotation.y = -Math.atan2(z2 - z1, x2 - x1); return o;
  };

  // shell
  scene.add(box(R + 0.6, 0.3, Z + 0.6, M.slab, 0, -0.3, 0, false));
  scene.add(box(R + 0.2, 3, 0.2, M.shell, 0, 0, Z0 - 0.1));
  scene.add(box(0.2, 3, Z, M.shell, X0 - 0.1, 0, 0));
  const front = new Group(); scene.add(front);
  front.add(box(R, H, 0.04, M.glass, 0, 0, FRONT, false));
  front.add(box(R + 0.2, 0.32, 0.2, M.shell, 0, H, FRONT));
  for (const x of [-7, -5, -3, -0.9, 0.9, 3, 5, 7]) front.add(box(0.08, H, 0.12, M.dark, x, 0, FRONT));
  front.add(box(3.2, 0.42, 0.12, M.sign, 0, 2.72, FRONT + 0.14, false));
  const floor = box(R - 0.2, 0.02, Z - 0.2, M.floor, 0, 0.005, 0, false); scene.add(floor);
  const gp = []; for (let i = -12; i <= 12; i++) gp.push(i, -0.3, -9, i, -0.3, 9); for (let i = -9; i <= 9; i++) gp.push(-12, -0.3, i, 12, -0.3, i);
  const grid = lines(gp, lm(0x7cc0f0, 0)); scene.add(grid);

  // 0 Planning: the rooms are drawn on the slab, sterile side and non-sterile side
  const pp = []; for (const [a, b, c, d] of [...NS_WALLS, ...POD_WALLS, ...POD_BACK]) pp.push(a, 0.04, b, c, 0.04, d);
  const plan = lines(pp, lm(0x1a73bb, 0)); scene.add(plan);
  const tint = {};
  for (const [k, [x1, z1, x2, z2, pr]] of Object.entries(ROOMS)) {
    const c = pr > 0 ? 0x1a73bb : pr < 0 ? 0xf2a33a : 0x8fa6bb;
    const o = box(x2 - x1 - 0.1, 0.02, z2 - z1 - 0.1, new StdMat({ color: c, transparent: true, opacity: 0, depthWrite: false, roughness: 0.9 }), (x1 + x2) / 2, 0.03, (z1 + z2) / 2, false);
    o.userData.pr = pr; scene.add(o); tint[k] = o;
  }

  // 1 Non-sterile rooms: walls, a containment hood, a counter
  const nsWalls = NS_WALLS.map(([a, b, c, d]) => { const o = run(a, b, c, d, 0, 0.14, H, M.wall); scene.add(o); return o; });
  const nsFit = [];
  { const g = new Group(); g.position.set(-5.2, 0, -4.05); g.add(box(1.6, 0.9, 0.7, M.hood), box(1.6, 0.7, 0.7, M.hoodGlass, 0, 0.9, 0), box(1.6, 0.4, 0.7, M.hood, 0, 1.6, 0)); nsFit.push(g); }
  { const g = new Group(); g.position.set(-2.2, 0, -4.05); g.add(box(1.6, 0.9, 0.7, M.hood), box(1.6, 0.7, 0.7, M.hoodGlass, 0, 0.9, 0), box(1.6, 0.4, 0.7, M.hood, 0, 1.6, 0)); nsFit.push(g); }
  { const g = new Group(); g.position.set(-5.2, 0, -1.7); g.add(box(2.6, 0.9, 0.6, M.white), box(2.64, 0.04, 0.64, M.white, 0, 0.9, 0)); nsFit.push(g); }
  nsFit.forEach(o => scene.add(o));
  const nsDuct = box(0.35, 1.6, 0.35, M.duct, -2.2, 2, -4.1); scene.add(nsDuct);

  // 2 Gowning and anterooms: the clean room pod's front rooms (white wall panels with a steel trim line)
  const podFront = POD_WALLS.map(([a, b, c, d]) => { const g = new Group(); const w = run(a, b, c, d, 0, 0.12, H, M.panel), t = run(a, b, c, d, 2.2, 0.14, 0.05, M.trim); g.add(w, t); scene.add(g); return g; });
  const bench = box(1.4, 0.45, 0.45, M.wood, 2.75, 0, 0.9); scene.add(bench);
  const sink = box(0.9, 0.9, 0.5, M.white, 2.0, 0, -0.65); scene.add(sink);

  // 3 Sterile clean room: back walls of the pod, HEPA ceiling filters, the ISO 5 hood
  const podBack = POD_BACK.map(([a, b, c, d]) => { const g = new Group(); g.add(run(a, b, c, d, 0, 0.12, H, M.panel), run(a, b, c, d, 2.2, 0.14, 0.05, M.trim)); scene.add(g); return g; });
  const hood = (x) => { const g = new Group(); g.position.set(x, 0, -4.05); g.add(box(1.8, 0.95, 0.75, M.hood), box(1.8, 0.75, 0.75, M.hoodGlass, 0, 0.95, 0), box(1.8, 0.45, 0.75, M.hood, 0, 1.7, 0)); scene.add(g); return g; };
  const hood1 = hood(0.25), hood2 = hood(5.5);
  const hepa = [];
  for (const [x, z] of [[-0.3, -3.2], [0.8, -2.2], [2.75, -3], [5, -3.2], [6.1, -2.2], [0.25, 0.25], [2.75, 0.25], [5.5, 0.25]]) {
    const g = new Group(); g.position.set(x, H, z); g.add(box(0.8, 0.06, 0.8, M.hepa, 0, 0, 0, false));
    const gl = []; for (let i = -1; i <= 1; i++) gl.push(i * 0.2, 0.07, -0.4, i * 0.2, 0.07, 0.4, -0.4, 0.07, i * 0.2, 0.4, 0.07, i * 0.2);
    g.add(lines(gl, lm(0x1a73bb, 0.9))); scene.add(g); hepa.push(g);
  }

  // 4 Hazardous clean room: exhaust ducts out through the roof, low wall returns
  const exh = [box(0.4, 2.4, 0.4, M.duct, 6.6, 0, -4.2), box(0.4, 1.8, 0.4, M.duct, 6.6, 2.4, -4.2), box(0.4, 1.8, 0.4, M.duct, 2.0, 2.4, -4.2), box(0.4, 2.4, 0.4, M.duct, 2.0, 0, -4.2)];
  exh.forEach(o => scene.add(o));
  const grilles = [box(0.6, 0.25, 0.04, M.dark, 4.6, 0.2, -4.47, false), box(0.6, 0.25, 0.04, M.dark, 6.3, 0.2, -4.47, false)]; grilles.forEach(o => scene.add(o));

  // 5 Pressure cascade: arrows show air moving from clean to less clean
  const arrows = [];
  FLOWS.forEach(([x1, z1, x2, z2], fi) => {
    const L = Math.hypot(x2 - x1, z2 - z1), ang = -Math.atan2(z2 - z1, x2 - x1);
    for (let s = 0.2; s < L - 0.2; s += 0.55) {
      const g = new Group(); g.position.set(lerp(x1, x2, s / L), 0.12, lerp(z1, z2, s / L)); g.rotation.y = ang;
      const m = fi === 5 || fi === 4 || fi === 3 || fi === 6 ? M.neg : M.pos;
      const a = box(0.32, 0.03, 0.07, m, -0.08, 0, 0.09, false); a.rotation.y = Math.PI / 4;
      const b = box(0.32, 0.03, 0.07, m, -0.08, 0, -0.09, false); b.rotation.y = -Math.PI / 4;
      g.add(a, b); g.userData.s = s / L; g.userData.f = fi; scene.add(g); arrows.push(g);
    }
  });

  // 6 Certification: every room and hood tested and signed off
  const checks = [[-5.2, -2.8], [-2.2, -2.8], [0.25, -2.8], [2.75, -2.8], [5.5, -2.8], [0.25, 0.25], [2.75, 0.25], [5.5, 0.25]].map(([x, z], i) => {
    const g = new Group(); g.position.set(x, 3.5, z);
    g.add(box(0.9, 0.08, 0.9, M.green, 0, 0, 0, false));
    const a = box(0.12, 0.04, 0.34, M.white, -0.12, 0.08, 0.06, false); a.rotation.y = Math.PI / 4;
    const b = box(0.12, 0.04, 0.6, M.white, 0.12, 0.08, -0.04, false); b.rotation.y = -Math.PI / 4;
    g.add(a, b); scene.add(g); return { o: g, t: 0.05 + i * 0.06 };
  });

  const CAM = [[0, 30, 32, 40], [0.16, 18, 22, 32], [0.28, 34, 46, 29], [0.4, 24, 40, 27], [0.52, 30, 34, 27], [0.64, 40, 42, 27], [0.76, 14, 26, 30], [0.88, 24, 40, 31], [1, 24, 40, 31]];
  let VW = 1, VH = 1, zoom = 1;
  const tmp = new Vec3();
  const grow = (o, t, axis = 'y') => { const u = Math.max(t, 1e-4); o.scale[axis] = u; o.visible = t > 0; };
  const drop = (o, u, h = 2) => { o.visible = u > 0; o.position.y = (o.userData.y0 ??= o.position.y) + (1 - u) * h; };

  function set(p) {
    let i = 0; while (i < CAM.length - 2 && p > CAM[i + 1][0]) i++;
    const [p0, a0, b0, d0] = CAM[i], [p1, a1, b1, d1] = CAM[i + 1], t = ss(rng(p, p0, p1));
    const az = lerp(a0, a1, t) * Math.PI / 180, po = lerp(b0, b1, t) * Math.PI / 180, dist = lerp(d0, d1, t) * Math.max(1, 1.45 / (VW / VH)) * zoom * (VW < 768 ? 1.02 : 1.2);
    cam.position.set(target.x + Math.sin(po) * Math.sin(az) * dist, target.y + Math.cos(po) * dist, target.z + Math.sin(po) * Math.cos(az) * dist); cam.lookAt(target);
    const c0 = chp(p, 0), c1 = chp(p, 1), c2 = chp(p, 2), c3 = chp(p, 3), c4 = chp(p, 4), c5 = chp(p, 5), c6 = chp(p, 6);
    grid.material.opacity = 0.16 * eo(rng(p, 0, 0.06));
    // planning: the plan draws, sterile and non-sterile sides tint
    plan.material.opacity = 0.95 * eo(rng(c0, 0.1, 0.6)) * (1 - rng(c3, 0.3, 0.8));
    const tAll = eo(rng(c0, 0.5, 0.9)) * (1 - 0.7 * rng(c1, 0, 0.3));
    // pressure chapter turns the tints up again, by sign
    const tP = eo(rng(c5, 0, 0.3)) * (1 - rng(c6, 0.6, 1));
    for (const [k, o] of Object.entries(tint)) {
      const pr = o.userData.pr, base = 0.28 * tAll, pres = Math.abs(pr) * 0.55 * tP, hz = k === 'c2' ? 0.5 * Math.sin(Math.PI * rng(c4, 0.1, 0.9)) : 0;
      o.material.opacity = Math.max(base, pres, hz); o.visible = o.material.opacity > 0.005;
    }
    // non-sterile rooms
    nsWalls.forEach((o, k) => grow(o, eo(rng(c1, 0.05 + k * 0.08, 0.35 + k * 0.08))));
    nsFit.forEach((o, k) => drop(o, eo(rng(c1, 0.4 + k * 0.12, 0.7 + k * 0.12))));
    drop(nsDuct, eo(rng(c1, 0.75, 1)), 1.5);
    // gowning and anterooms
    podFront.forEach((o, k) => grow(o, eo(rng(c2, 0.05 + k * 0.08, 0.4 + k * 0.08))));
    drop(bench, eo(rng(c2, 0.55, 0.8))); drop(sink, eo(rng(c2, 0.65, 0.9)));
    // sterile clean room
    podBack.forEach((o, k) => grow(o, eo(rng(c3, 0.02 + k * 0.05, 0.3 + k * 0.05))));
    drop(hood1, eo(rng(c3, 0.45, 0.75)));
    hepa.forEach((o, k) => drop(o, eo(rng(c3, 0.6 + k * 0.03, 0.8 + k * 0.03)), 1.5));
    M.hepa.emissiveIntensity = 0.6 * rng(c3, 0.85, 1);
    // hazardous clean room
    drop(hood2, eo(rng(c4, 0.05, 0.35)));
    exh.forEach((o, k) => grow(o, eo(rng(c4, 0.3 + k * 0.1, 0.55 + k * 0.1))));
    grilles.forEach((o, k) => { o.visible = c4 > 0.6 + k * 0.1; });
    // pressure cascade: arrows march along each flow
    const am = eo(rng(c5, 0.1, 0.4)) * (1 - rng(c6, 0.5, 0.9));
    arrows.forEach(a => { const u = am * eo(rng(c5, 0.1 + a.userData.f * 0.05, 0.35 + a.userData.f * 0.05)); a.visible = u > 0.01; a.scale.setScalar(Math.max(u, 1e-4)); a.position.y = 0.12 + 0.05 * Math.sin((a.userData.s * 6 - p * 160) % (Math.PI * 2)); });
    // certification
    checks.forEach(c => { const u = eo(rng(c6, 0.2 + c.t, 0.35 + c.t)) * (1 - rng(c6, 0.92, 1)); c.o.visible = u > 0; c.o.scale.setScalar(Math.max(u, 1e-4)); });
    M.sign.emissiveIntensity = 2.2 * eo(rng(c6, 0.6, 0.9));
  }
  function render() { r.render(scene, cam); }
  function resize(w, h, off = 0, offY = 0) { VW = w; VH = h; r.setSize(w, h, false); cam.aspect = w / h; off || offY ? cam.setViewOffset(w, h, -off, offY, w, h) : cam.clearViewOffset(); cam.updateProjectionMatrix(); }
  function project(x, y, z) { tmp.set(x, y, z).project(cam); return { x: (tmp.x + 1) / 2 * VW, y: (1 - tmp.y) / 2 * VH, front: tmp.z < 1 }; }
  function still(p, w, h, z = 0.85) { const keep = [VW, VH]; r.setPixelRatio(1); resize(w, h); zoom = z; set(p); render(); zoom = 1; const u = canvas.toDataURL('image/png'); r.setPixelRatio(Math.min(devicePixelRatio, 1.75)); resize(...keep); return u; }
  function dispose() { scene.traverse(o => { o.geometry?.dispose(); const m = o.material; (Array.isArray(m) ? m : m ? [m] : []).forEach(x => x.dispose()); }); r.dispose(); }
  return { set, render, resize, project, still, dispose, setZoom: z => { zoom = z; } };
}
