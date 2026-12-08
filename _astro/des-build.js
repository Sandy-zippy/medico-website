// Design page 3D (Sandy 8 Dec, "every page like Construction"): one clinic unit DESIGNED step by step, in Dal's words.
// Planning -> Space planning -> Architectural design -> Interior design -> Engineering -> Permits and CSA Z8000 -> Virtual walk-through.
// Same API as con-build (set, render, resize, project, still, dispose, setZoom), so con-scroll.js drives it.
import { W as Renderer, l as SRGB, o as ACES, P as PCFSoft, S as Scene, p as PerspCam, H as HemiLight, D as DirLight,
  d as StdMat, G as Group, V as Vec3, M as Mesh, B as BoxGeo, e as BufGeo, F as F32Attr, L as LineMat, f as LineSegs } from './three.module.BIpL_u75.js';

const cl = t => Math.min(Math.max(t, 0), 1);
const rng = (t, a, b) => cl((t - a) / (b - a));
const eo = t => 1 - (1 - t) ** 3;
const ss = t => t * t * (3 - 2 * t);
const lerp = (a, b, t) => a + (b - a) * t;

export const PH = { hero: [0, 0.04], ch: [[0.04, 0.16], [0.16, 0.28], [0.28, 0.4], [0.4, 0.52], [0.52, 0.64], [0.64, 0.76], [0.76, 0.9]], real: [0.91, 0.98] };
const chp = (p, i) => rng(p, PH.ch[i][0], PH.ch[i][1]);

const R = 14, Z = 9, H = 2.7, X0 = -R / 2, Z0 = -Z / 2, FRONT = Z / 2;
const WALLS = [[-7, -1.4, -6.1, -1.4], [-5.2, -1.4, -2.6, -1.4], [-1.7, -1.4, 0.9, -1.4], [1.8, -1.4, 4.4, -1.4], [5.3, -1.4, 7, -1.4],
  [-3.5, -4.5, -3.5, -1.4], [0, -4.5, 0, -1.4], [3.5, -4.5, 3.5, -1.4], [-7, 0.2, -1.6, 0.2], [1.6, 0.2, 4.6, 0.2], [4.6, 0.2, 4.6, 1.8]];
const ROOMS = [[-5.25, -3], [-1.75, -3], [1.75, -3], [5.25, -3]];
// space plan zones: [x, z, w, d, colour]  exam rooms, staff, waiting, reception, corridor
const ZONES = [...ROOMS.map(([x, z]) => [x, z, 3.3, 2.9, 0x1a73bb]), [-4.3, -0.6, 5.4, 1.4, 0x7cc0f0], [-4.3, 2.4, 5.4, 3.9, 0x2fa86a], [3.1, 2.9, 2.8, 2.6, 0xf2a33a], [5.8, 1, 2.2, 1.6, 0xb48ee0]];
// patient path: door -> reception -> waiting -> corridor -> exam room 2
const PATH = [[0, 5.2], [0, 3.6], [2.2, 3.1], [0.6, 2.4], [-2.6, 2.6], [-1, 0.6], [-1, -0.6], [-1.6, -1.6], [-1.75, -2.6]];
// virtual walk-through: a low glide over the open rooms (no ceiling), door -> reception -> corridor -> exam room: [t, x, z, azimuth]
const WALK = [[0, 0, 0.2, 22], [0.25, 0.4, 3.2, 14], [0.5, 2.8, 2.4, 2], [0.75, -1, 0.2, -8], [1, -1.75, -2.6, -14]];

export function createBuild(canvas, opts = {}) {
  const r = new Renderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
  r.setPixelRatio(Math.min(devicePixelRatio, 1.75));
  r.outputColorSpace = SRGB; r.toneMapping = ACES; r.toneMappingExposure = 1.05;
  r.shadowMap.enabled = true; r.shadowMap.type = PCFSoft;
  const scene = new Scene();
  const cam = new PerspCam(30, 1, 0.1, 200);
  const target = new Vec3(0, 0.6, 0.2);
  scene.add(new HemiLight(0xe4ecf6, 0x1b2733, 1.5));
  const sun = new DirLight(0xfff4e4, 2.6); sun.position.set(-9, 16, 11); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -11, right: 11, top: 11, bottom: -11, near: 1, far: 50 });
  sun.shadow.bias = -5e-4; sun.shadow.normalBias = 0.03; scene.add(sun);
  const fill = new DirLight(0x9cc8ea, 0.6); fill.position.set(10, 6, -6); scene.add(fill);

  const mat = (c, o = {}) => new StdMat({ color: c, roughness: 0.82, metalness: 0, ...o });
  const M = {
    shell: mat(0xeef1f4), slab: mat(0xd5dbe2),
    wire: new StdMat({ color: 0xdff0fc, roughness: 0.5, transparent: true, opacity: 0.18, depthWrite: false }),
    board: mat(0xf7f8fa, { roughness: 0.6, transparent: true }), accent: mat(0xa9c9b8, { roughness: 0.7 }),
    floor: mat(0xd8c2a0, { roughness: 0.7 }), wood: mat(0xc8a27a, { roughness: 0.6 }), top: mat(0xfbfbfb, { roughness: 0.35 }),
    dark: mat(0x2b3138, { roughness: 0.5 }), green: mat(0x2fa86a, { roughness: 0.5 }), white: mat(0xffffff, { roughness: 0.5 }), seat: mat(0x1a73bb, { roughness: 0.6 }),
    water: mat(0x1a73bb, { roughness: 0.45 }), elec: mat(0xf2a33a, { roughness: 0.5 }), duct: mat(0xc6ced6, { metalness: 0.5, roughness: 0.35 }),
    ceil: mat(0xf4f6f8, { roughness: 0.9, transparent: true }),
    glass: new StdMat({ color: 0xa9d3ef, roughness: 0.08, transparent: true, opacity: 0.22, depthWrite: false }),
    sign: new StdMat({ color: 0x0c4379, emissive: 0x1a73bb, emissiveIntensity: 0 }),
    lamp: new StdMat({ color: 0xfff6dc, emissive: 0xffe9b0, emissiveIntensity: 0 }),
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

  // shell: slab, back + left walls, storefront
  scene.add(box(R + 0.6, 0.3, Z + 0.6, M.slab, 0, -0.3, 0, false));
  scene.add(box(R + 0.2, 3, 0.2, M.shell, 0, 0, Z0 - 0.1));
  scene.add(box(0.2, 3, Z, M.shell, X0 - 0.1, 0, 0));
  const front = new Group(); scene.add(front);
  front.add(box(R, H, 0.04, M.glass, 0, 0, FRONT, false));
  front.add(box(R + 0.2, 0.32, 0.2, M.shell, 0, H, FRONT));
  for (const x of [-7, -5, -3, -0.9, 0.9, 3, 5, 7]) front.add(box(0.08, H, 0.12, M.dark, x, 0, FRONT));
  const doorL = box(0.88, 2.3, 0.05, M.glass, -0.45, 0, FRONT + 0.02, false), doorR = box(0.88, 2.3, 0.05, M.glass, 0.45, 0, FRONT + 0.02, false);
  front.add(doorL, doorR);
  front.add(box(3.2, 0.42, 0.12, M.sign, 0, 2.72, FRONT + 0.14, false));
  const gp = []; for (let i = -12; i <= 12; i++) gp.push(i, -0.3, -9, i, -0.3, 9); for (let i = -9; i <= 9; i++) gp.push(-12, -0.3, i, 12, -0.3, i);
  const grid = lines(gp, lm(0x7cc0f0, 0)); scene.add(grid);

  // 0 Planning: the unit is measured (dimension strings) and checked against the city's rules
  const dims = [];
  const dim = (x1, z1, x2, z2, ox, oz) => {
    const p = [x1 + ox, 0.05, z1 + oz, x2 + ox, 0.05, z2 + oz, x1, 0.05, z1, x1 + ox * 1.25, 0.05, z1 + oz * 1.25, x2, 0.05, z2, x2 + ox * 1.25, 0.05, z2 + oz * 1.25];
    const t = 0.18; // ticks
    p.push(x1 + ox - t, 0.05, z1 + oz - t, x1 + ox + t, 0.05, z1 + oz + t, x2 + ox - t, 0.05, z2 + oz - t, x2 + ox + t, 0.05, z2 + oz + t);
    const o = lines(p, lm(0x7cc0f0, 0)); scene.add(o); dims.push(o);
  };
  dim(X0, FRONT, -X0, FRONT, 0, 1.2); dim(-X0, Z0, -X0, FRONT, 1.2, 0); dim(X0, Z0, X0, FRONT, -1.2, 0);
  const lot = box(R + 3.2, 0.02, Z + 3.2, new StdMat({ color: 0x1a73bb, transparent: true, opacity: 0, depthWrite: false }), 0, -0.29, 0, false); scene.add(lot);

  // 1 Space planning: the plan is drawn, rooms are zoned, the patient's route is traced
  const pp = []; for (const [a, b, c, d] of WALLS) pp.push(a, 0.04, b, c, 0.04, d);
  const plan = lines(pp, lm(0x1a73bb, 0)); scene.add(plan);
  const zones = ZONES.map(([x, z, w, d, c], i) => { const o = box(w, 0.02, d, new StdMat({ color: c, transparent: true, opacity: 0, depthWrite: false, roughness: 0.9 }), x, 0.02, z, false); o.userData.t = i * 0.05; scene.add(o); return o; });
  const dashes = []; { let acc = 0; for (let i = 0; i < PATH.length - 1; i++) { const [x1, z1] = PATH[i], [x2, z2] = PATH[i + 1], L = Math.hypot(x2 - x1, z2 - z1); for (let s = 0; s < L; s += 0.42) { const t0 = s / L, t1 = Math.min((s + 0.22) / L, 1), d = run(lerp(x1, x2, t0), lerp(z1, z2, t0), lerp(x1, x2, t1), lerp(z1, z2, t1), 0.05, 0.08, 0.02, M.seat); d.castShadow = false; d.userData.at = acc + s; scene.add(d); dashes.push(d); } acc += L; } dashes.forEach(d => { d.userData.at /= acc; }); }

  // 2 Architectural design: walls rise as a drawing (glass panels with blue edges), then turn solid
  const wires = WALLS.map(([a, b, c, d]) => { const o = run(a, b, c, d, 0, 0.12, H, M.wire); o.castShadow = false; scene.add(o); return o; });
  const ep = []; for (const [a, b, c, d] of WALLS) ep.push(a, H, b, c, H, d, a, 0, b, a, H, b, c, 0, d, c, H, d);
  const edges = lines(ep, lm(0x5fb0ec, 0)); scene.add(edges);
  const boards = WALLS.map(([a, b, c, d]) => { const o = run(a, b, c, d, 0, 0.16, H, M.board); scene.add(o); return o; });

  // 3 Interior design: floor finish, a feature wall, lighting, reception desk, cabinets, waiting chairs
  const floor = box(R - 0.2, 0.025, Z - 0.2, M.floor, X0 + 0.1, 0.005, 0, false, true); scene.add(floor);
  const feature = run(-7, 0.32, -1.6, 0.32, 0, 0.04, H, M.accent); scene.add(feature);
  const lamps = []; for (const [x, z] of [...ROOMS, [-4, 2.4], [0, 2.4], [3, 2.6], [-1, -0.7], [4, -0.7]]) { const o = box(0.6, 0.04, 0.6, M.lamp, x, 2.88, z, false); scene.add(o); lamps.push(o); }
  const furn = [];
  const desk = new Group(); desk.position.set(3.1, 0, 2.6);
  desk.add(box(2.4, 1.05, 0.7, M.wood), box(2.5, 0.05, 0.8, M.top, 0, 1.05, 0), box(0.7, 0.75, 1.4, M.wood, 0.85, 0, -0.9), box(0.75, 0.04, 1.45, M.top, 0.85, 0.75, -0.9));
  furn.push({ o: desk, t: 0 });
  ROOMS.forEach(([x, z], i) => { const g = new Group(); g.position.set(x - 0.2, 0, -4.12); g.add(box(2.2, 0.88, 0.6, M.wood), box(2.24, 0.04, 0.64, M.top, 0, 0.88, 0), box(2.2, 0.7, 0.35, M.wood, 0, 1.6, -0.12)); furn.push({ o: g, t: 0.1 + i * 0.06 });
    const b = new Group(); b.position.set(x, 0, z + 0.4); b.add(box(0.7, 0.75, 1.8, M.white), box(0.08, 0.75, 0.08, M.dark)); furn.push({ o: b, t: 0.2 + i * 0.06 }); });
  for (let i = 0; i < 5; i++) { const g = new Group(); g.position.set(-5.8 + i * 0.95, 0, 3.6); g.add(box(0.7, 0.45, 0.6, M.seat), box(0.7, 0.5, 0.1, M.seat, 0, 0.45, 0.25)); furn.push({ o: g, t: 0.4 + i * 0.04 }); }
  furn.forEach(f => scene.add(f.o));

  // 4 Engineering: the walls go see-through and the mechanical, plumbing and electrical systems are drawn in
  const pipes = [], elec = [], ducts = [];
  pipes.push(run(-7, -4.25, 7, -4.25, 0.05, 0.09, 0.09, M.water));
  for (const [x] of ROOMS) { pipes.push(run(x + 0.9, -4.25, x + 0.9, -3.85, 0.05, 0.09, 0.09, M.water)); pipes.push(box(0.08, 0.9, 0.08, M.water, x + 0.9, 0.05, -3.85)); }
  WALLS.forEach(([a, b, c, d], i) => { if (i % 2) return; const mx = lerp(a, c, 0.5), mz = lerp(b, d, 0.5); elec.push(box(0.05, H - 0.1, 0.05, M.elec, mx, 0, mz)); });
  elec.push(run(-7, -1.2, 7, -1.2, 2.55, 0.05, 0.05, M.elec));
  ducts.push(run(-6.8, -0.7, 6.8, -0.7, 2.75, 0.55, 0.3, M.duct));
  for (const [x] of ROOMS) ducts.push(run(x, -0.7, x, -2.8, 2.8, 0.35, 0.22, M.duct));
  ducts.push(run(-4, -0.7, -4, 2.6, 2.8, 0.35, 0.22, M.duct));
  const sys = [...pipes.map((o, i) => ({ o, ax: i && i % 2 === 0 ? 'y' : 'x' })), ...elec.map((o, i) => ({ o, ax: i === elec.length - 1 ? 'x' : 'y' })), ...ducts.map(o => ({ o, ax: 'x' }))];
  sys.forEach((s, i) => { s.t = (i / sys.length) * 0.6; scene.add(s.o); });

  // 5 Permits and CSA Z8000: every room is checked against the code and the standard, then signed off
  const checks = [...ROOMS, [-4, 2.4], [3.1, 1.2], [-4.3, -0.6]].map(([x, z], i) => {
    const g = new Group(); g.position.set(x, 3.4, z);
    g.add(box(0.9, 0.08, 0.9, M.green, 0, 0, 0, false));
    const a = box(0.12, 0.04, 0.34, M.white, -0.12, 0.08, 0.06, false); a.rotation.y = Math.PI / 4;
    const b = box(0.12, 0.04, 0.6, M.white, 0.12, 0.08, -0.04, false); b.rotation.y = -Math.PI / 4;
    g.add(a, b); scene.add(g); return { o: g, t: 0.08 + i * 0.07 };
  });

  // 6 Virtual walk-through: the camera glides in over the open rooms, doll-house style (no ceiling)
  const ceiling = box(R, 0.04, Z, M.ceil, 0, 2.95, 0, false); ceiling.material.side = 2; scene.add(ceiling);

  // camera path: [p, azimuth deg, polar deg (from straight down), distance]
  const CAM = [[0, 30, 32, 40], [0.16, 22, 18, 33], [0.28, 16, 14, 30], [0.4, 34, 48, 29], [0.52, 26, 44, 28], [0.64, 30, 40, 28], [0.76, 22, 52, 30], [1, 22, 52, 30]];
  let VW = 1, VH = 1, zoom = 1;
  const tmp = new Vec3(), eye = new Vec3(), look = new Vec3();
  const grow = (o, t, axis = 'y') => { const u = Math.max(t, 1e-4); o.scale[axis] = u; o.visible = t > 0; };

  function set(p) {
    let i = 0; while (i < CAM.length - 2 && p > CAM[i + 1][0]) i++;
    const [p0, a0, b0, d0] = CAM[i], [p1, a1, b1, d1] = CAM[i + 1], t = ss(rng(p, p0, p1));
    const az = lerp(a0, a1, t) * Math.PI / 180, po = lerp(b0, b1, t) * Math.PI / 180, dist = lerp(d0, d1, t) * Math.max(1, 1.45 / (VW / VH)) * zoom;
    const c0 = chp(p, 0), c1 = chp(p, 1), c2 = chp(p, 2), c3 = chp(p, 3), c4 = chp(p, 4), c5 = chp(p, 5), c6 = chp(p, 6);
    // walk-through: the camera drops low and glides from the door to an exam room
    const wk = ss(rng(c6, 0, 0.25)), q = rng(c6, 0.05, 1); let j = 0; while (j < WALK.length - 2 && q > WALK[j + 1][0]) j++;
    const A = WALK[j], Bw = WALK[j + 1], u = ss(rng(q, A[0], Bw[0]));
    look.set(lerp(target.x, lerp(A[1], Bw[1], u), wk), 0.6, lerp(target.z, lerp(A[2], Bw[2], u), wk));
    const AZ = lerp(az, lerp(A[3], Bw[3], u) * Math.PI / 180, wk), PO = lerp(po, 48 * Math.PI / 180, wk), DI = lerp(dist, 19 * Math.max(1, 1.45 / (VW / VH)) * zoom, wk);
    cam.position.set(look.x + Math.sin(PO) * Math.sin(AZ) * DI, look.y + Math.cos(PO) * DI, look.z + Math.sin(PO) * Math.cos(AZ) * DI);
    cam.lookAt(look);
    grid.material.opacity = 0.16 * eo(rng(p, 0, 0.06)) * (1 - wk);
    // planning
    dims.forEach((o, k) => { o.material.opacity = 0.95 * eo(rng(c0, 0.1 + k * 0.15, 0.4 + k * 0.15)) * (1 - rng(c1, 0.6, 1)); });
    lot.material.opacity = 0.18 * Math.sin(Math.PI * rng(c0, 0.45, 1));
    // space planning
    plan.material.opacity = 0.95 * eo(rng(c1, 0, 0.35)) * (1 - rng(c3, 0, 0.4));
    zones.forEach(o => { o.material.opacity = 0.32 * eo(rng(c1, 0.2 + o.userData.t, 0.45 + o.userData.t)) * (1 - rng(c2, 0.3, 0.7)); o.visible = o.material.opacity > 0.001; });
    dashes.forEach(d => { const u = rng(c1, 0.5 + d.userData.at * 0.4, 0.52 + d.userData.at * 0.4) * (1 - rng(c2, 0.5, 0.8)); d.visible = u > 0; d.scale.setScalar(Math.max(u, 1e-4)); });
    // architectural design: drawn walls rise, then become solid board
    wires.forEach((o, k) => grow(o, eo(rng(c2, 0.05 + k * 0.03, 0.4 + k * 0.03))));
    edges.material.opacity = 0.9 * eo(rng(c2, 0.2, 0.6)) * (1 - rng(c3, 0.1, 0.5)) + 0.7 * rng(c4, 0, 0.2) * (1 - rng(c4, 0.85, 1));
    const solid = eo(rng(c3, 0, 0.35)) * (1 - 0.82 * rng(c4, 0, 0.25)) + 0.82 * rng(c4, 0.8, 1) * eo(rng(c3, 0, 0.35));
    M.board.opacity = solid; boards.forEach(o => { o.visible = solid > 0.01; o.castShadow = solid > 0.9; }); M.board.depthWrite = solid > 0.9;
    wires.forEach(o => { if (c3 > 0.35) o.visible = false; });
    // interior design
    grow(floor, eo(rng(c3, 0.2, 0.55)), 'x');
    grow(feature, eo(rng(c3, 0.35, 0.6)));
    M.lamp.emissiveIntensity = 1.4 * rng(c3, 0.75, 0.95); lamps.forEach(o => { o.visible = c3 > 0.7; });
    furn.forEach(f => { const u = eo(rng(c3, 0.3 + f.t * 0.8, 0.55 + f.t * 0.8)); f.o.visible = u > 0; f.o.position.y = (1 - u) * 2; f.o.scale.setScalar(lerp(0.75, 1, u)); });
    // engineering
    const xr = 1 - rng(c4, 0.85, 1);
    sys.forEach(s => grow(s.o, eo(rng(c4, 0.15 + s.t, 0.4 + s.t)) * xr, s.ax));
    // permits
    checks.forEach(c => { const u = eo(rng(c5, 0.15 + c.t, 0.3 + c.t)) * (1 - rng(c5, 0.88, 1)); c.o.visible = u > 0; c.o.scale.setScalar(Math.max(u, 1e-4)); });
    M.sign.emissiveIntensity = 2.2 * eo(rng(c5, 0.6, 0.9));
    // walk-through
    ceiling.visible = false;
    const open = eo(rng(c6, 0.1, 0.3)); doorL.position.x = -0.45 - open * 0.85; doorR.position.x = 0.45 + open * 0.85;
  }
  function render() { r.render(scene, cam); }
  function resize(w, h, off = 0, offY = 0) { VW = w; VH = h; r.setSize(w, h, false); cam.aspect = w / h; off || offY ? cam.setViewOffset(w, h, -off, offY, w, h) : cam.clearViewOffset(); cam.updateProjectionMatrix(); }
  function project(x, y, z) { tmp.set(x, y, z).project(cam); return { x: (tmp.x + 1) / 2 * VW, y: (1 - tmp.y) / 2 * VH, front: tmp.z < 1 }; }
  function still(p, w, h, z = 0.85) { const keep = [VW, VH]; r.setPixelRatio(1); resize(w, h); zoom = z; set(p); render(); zoom = 1; const u = canvas.toDataURL('image/png'); r.setPixelRatio(Math.min(devicePixelRatio, 1.75)); resize(...keep); return u; }
  function dispose() { scene.traverse(o => { o.geometry?.dispose(); const m = o.material; (Array.isArray(m) ? m : m ? [m] : []).forEach(x => x.dispose()); }); r.dispose(); }
  return { set, render, resize, project, still, dispose, setZoom: z => { zoom = z; } };
}
