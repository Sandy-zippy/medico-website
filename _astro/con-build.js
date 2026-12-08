// Construction page 3D (Sandy 8 Dec round 2): one clinic unit built step by step, in Dal's words.
// Demolition -> Framing -> Plumbing, electrical, mechanical -> Ceilings, flooring, finishes -> Millwork -> Inspections and final occupancy.
// Same API as svc-unit (set, render, resize, project, still, dispose) so the Services scroll driver pattern applies.
import { W as Renderer, l as SRGB, o as ACES, P as PCFSoft, S as Scene, p as PerspCam, H as HemiLight, D as DirLight,
  d as StdMat, G as Group, V as Vec3, M as Mesh, B as BoxGeo, e as BufGeo, F as F32Attr, L as LineMat, f as LineSegs } from './three.module.BIpL_u75.js';

const cl = t => Math.min(Math.max(t, 0), 1);
const rng = (t, a, b) => cl((t - a) / (b - a));
const eo = t => 1 - (1 - t) ** 3;
const ss = t => t * t * (3 - 2 * t);
const lerp = (a, b, t) => a + (b - a) * t;

export const PH = { hero: [0, 0.05], ch: [[0.05, 0.2], [0.2, 0.36], [0.36, 0.52], [0.52, 0.68], [0.68, 0.84], [0.84, 1]] };
const chp = (p, i) => rng(p, PH.ch[i][0], PH.ch[i][1]);

const R = 14, Z = 9, H = 2.7, X0 = -R / 2, Z0 = -Z / 2, FRONT = Z / 2;
// new layout (interior partitions): [x1,z1,x2,z2]
const WALLS = [[-7, -1.4, -6.1, -1.4], [-5.2, -1.4, -2.6, -1.4], [-1.7, -1.4, 0.9, -1.4], [1.8, -1.4, 4.4, -1.4], [5.3, -1.4, 7, -1.4],
  [-3.5, -4.5, -3.5, -1.4], [0, -4.5, 0, -1.4], [3.5, -4.5, 3.5, -1.4], [-7, 0.2, -1.6, 0.2], [1.6, 0.2, 4.6, 0.2], [4.6, 0.2, 4.6, 1.8]];
// old fit-out torn out in Demolition
const OLD = [[-7, -2.4, -1, -2.4], [-1, -4.5, -1, -2.4], [2.5, -4.5, 2.5, 0.8], [2.5, 0.8, 7, 0.8], [-4.5, -2.4, -4.5, 1.5]];
const ROOMS = [[-5.25, -3], [-1.75, -3], [1.75, -3], [5.25, -3]]; // exam room centres

export function createBuild(canvas, opts = {}) {
  const r = new Renderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
  r.setPixelRatio(Math.min(devicePixelRatio, opts.mini ? 1.5 : 1.75));
  r.outputColorSpace = SRGB; r.toneMapping = ACES; r.toneMappingExposure = 1.05;
  r.shadowMap.enabled = !opts.mini; r.shadowMap.type = PCFSoft;
  const scene = new Scene();
  const cam = new PerspCam(30, 1, 0.5, 200);
  const target = new Vec3(0, 0.6, 0.2);
  scene.add(new HemiLight(0xe4ecf6, 0x1b2733, 1.5));
  const sun = new DirLight(0xfff4e4, 2.6); sun.position.set(-9, 16, 11); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -11, right: 11, top: 11, bottom: -11, near: 1, far: 50 });
  sun.shadow.bias = -5e-4; sun.shadow.normalBias = 0.03; scene.add(sun);
  const fill = new DirLight(0x9cc8ea, 0.6); fill.position.set(10, 6, -6); scene.add(fill);

  const mat = (c, o = {}) => new StdMat({ color: c, roughness: 0.82, metalness: 0, ...o });
  const M = {
    shell: mat(0xeef1f4), slab: mat(0xd5dbe2), old: mat(0xc9b9a3, { transparent: true }), oldFloor: mat(0x7d6f63, { transparent: true }),
    stud: mat(0xaeb8c2, { metalness: 0.55, roughness: 0.4 }), track: mat(0x8e99a5, { metalness: 0.55, roughness: 0.4 }),
    water: mat(0x1a73bb, { roughness: 0.45 }), elec: mat(0xf2a33a, { roughness: 0.5 }), duct: mat(0xc6ced6, { metalness: 0.5, roughness: 0.35 }),
    board: mat(0xf7f8fa, { roughness: 0.6 }), floor: mat(0xd8c2a0, { roughness: 0.7 }), wood: mat(0xc8a27a, { roughness: 0.6 }),
    top: mat(0xfbfbfb, { roughness: 0.35 }), dark: mat(0x2b3138, { roughness: 0.5 }), green: mat(0x2fa86a, { roughness: 0.5 }),
    white: mat(0xffffff, { roughness: 0.5 }), seat: mat(0x1a73bb, { roughness: 0.6 }),
    glass: new StdMat({ color: 0xa9d3ef, roughness: 0.08, transparent: true, opacity: 0.22, depthWrite: false }),
    sign: new StdMat({ color: 0x0c4379, emissive: 0x1a73bb, emissiveIntensity: 0 }),
    lamp: new StdMat({ color: 0xfff6dc, emissive: 0xffe9b0, emissiveIntensity: 0 }),
  };
  const lm = (c, o = 1) => new LineMat({ color: c, transparent: true, opacity: o, depthWrite: false });
  // box with its base on y=0 (or its start on x=0 when fromStart)
  const box = (w, h, d, m, x = 0, y = 0, z = 0, shadow = true, fromStart = false) => {
    const g = new BoxGeo(w, h, d); g.translate(fromStart ? w / 2 : 0, h / 2, 0);
    const o = new Mesh(g, m); o.position.set(x, y, z); o.castShadow = shadow && !opts.mini; o.receiveShadow = true; return o;
  };
  const lines = (pts, m) => { const g = new BufGeo(); g.setAttribute('position', new F32Attr(pts, 3)); return new LineSegs(g, m); };
  // a run from (x1,z1) to (x2,z2) at height y: a box that grows along its length
  const run = (x1, z1, x2, z2, y, t, h, m) => {
    const len = Math.hypot(x2 - x1, z2 - z1), o = box(len, h, t, m, x1, y, z1, true, true);
    o.rotation.y = -Math.atan2(z2 - z1, x2 - x1); return o;
  };

  // shell: slab, back + left walls, storefront
  scene.add(box(R + 0.6, 0.3, Z + 0.6, M.slab, 0, -0.3, 0, false));
  scene.add(box(R + 0.2, 3, 0.2, M.shell, 0, 0, Z0 - 0.1));
  scene.add(box(0.2, 3, Z, M.shell, X0 - 0.1, 0, 0));
  const front = new Group(); scene.add(front);
  const glass = box(R, H, 0.04, M.glass, 0, 0, FRONT, false); front.add(glass);
  front.add(box(R + 0.2, 0.32, 0.2, M.shell, 0, H, FRONT));
  for (const x of [-7, -5, -3, -0.9, 0.9, 3, 5, 7]) front.add(box(0.08, H, 0.12, M.dark, x, 0, FRONT));
  const doorL = box(0.88, 2.3, 0.05, M.glass, -0.45, 0, FRONT + 0.02, false), doorR = box(0.88, 2.3, 0.05, M.glass, 0.45, 0, FRONT + 0.02, false);
  front.add(doorL, doorR);
  const sign = box(3.2, 0.42, 0.12, M.sign, 0, 2.72, FRONT + 0.14, false); front.add(sign);
  // grid on the ground
  const gp = []; for (let i = -12; i <= 12; i++) gp.push(i, -0.3, -9, i, -0.3, 9); for (let i = -9; i <= 9; i++) gp.push(-12, -0.3, i, 12, -0.3, i);
  const grid = lines(gp, lm(0x7cc0f0, 0)); scene.add(grid);

  // 0 Demolition: old walls and old carpet come out; the new plan is drawn on the slab
  const old = OLD.map(([a, b, c, d]) => { const o = run(a, b, c, d, 0, 0.14, H, M.old); scene.add(o); return o; });
  const carpet = box(R - 0.4, 0.03, Z - 0.4, M.oldFloor, 0, 0, 0, false); scene.add(carpet);
  const pp = []; for (const [a, b, c, d] of WALLS) pp.push(a, 0.04, b, c, 0.04, d);
  const plan = lines(pp, lm(0x1a73bb, 0)); scene.add(plan);

  // 1 Framing: steel studs on every new wall, with top and bottom track
  const studs = [], tracks = [];
  WALLS.forEach(([a, b, c, d], wi) => {
    const len = Math.hypot(c - a, d - b), n = Math.max(2, Math.round(len / 0.6));
    for (let k = 0; k <= n; k++) { const t = k / n, s = box(0.06, H, 0.1, M.stud, lerp(a, c, t), 0, lerp(b, d, t)); s.rotation.y = -Math.atan2(d - b, c - a); s.userData.w = wi; s.userData.k = t; scene.add(s); studs.push(s); }
    for (const y of [0, H - 0.05]) { const tr = run(a, b, c, d, y, 0.12, 0.05, M.track); tr.userData.w = wi; scene.add(tr); tracks.push(tr); }
  });

  // 2 Plumbing (blue), electrical (orange), mechanical (ducts)
  const pipes = [], elec = [], ducts = [];
  pipes.push(run(-7, -4.25, 7, -4.25, 0.05, 0.09, 0.09, M.water));
  for (const [x] of ROOMS) pipes.push(run(x + 0.9, -4.25, x + 0.9, -3.85, 0.05, 0.09, 0.09, M.water));
  for (const [x] of ROOMS) { const v = box(0.08, 0.9, 0.08, M.water, x + 0.9, 0.05, -3.85); pipes.push(v); }
  pipes.push(run(2.2, 0.35, 4.4, 0.35, 0.05, 0.09, 0.09, M.water));
  WALLS.forEach(([a, b, c, d], i) => { if (i % 2) return; const mx = lerp(a, c, 0.5), mz = lerp(b, d, 0.5); elec.push(box(0.05, H - 0.1, 0.05, M.elec, mx, 0, mz)); elec.push(box(0.16, 0.24, 0.08, M.elec, mx, 1.1, mz + 0.06)); });
  elec.push(run(-7, -1.2, 7, -1.2, 2.55, 0.05, 0.05, M.elec));
  ducts.push(run(-6.8, -0.7, 6.8, -0.7, 2.75, 0.55, 0.3, M.duct));
  for (const [x] of ROOMS) { ducts.push(run(x, -0.7, x, -2.8, 2.8, 0.35, 0.22, M.duct)); ducts.push(box(0.5, 0.06, 0.5, M.duct, x, 2.74, -2.8)); }
  ducts.push(run(-4, -0.7, -4, 2.6, 2.8, 0.35, 0.22, M.duct));
  [...pipes, ...elec, ...ducts].forEach(o => scene.add(o));

  // 3 Ceilings, flooring, finishes: drywall closes the walls, the floor goes down, ceiling grid and lights
  const boards = WALLS.map(([a, b, c, d]) => { const o = run(a, b, c, d, 0, 0.16, H, M.board); scene.add(o); return o; });
  const floor = box(R - 0.2, 0.025, Z - 0.2, M.floor, X0 + 0.1, 0.005, 0, false, true); scene.add(floor);
  const cg = []; for (let x = -7; x <= 7; x += 1.2) cg.push(x, 2.92, Z0, x, 2.92, FRONT); for (let z = Z0; z <= FRONT; z += 0.6) cg.push(-7, 2.92, z, 7, 2.92, z);
  const ceil = lines(cg, lm(0xffffff, 0)); scene.add(ceil);
  const lamps = []; for (const [x, z] of [...ROOMS, [-4, 2.4], [0, 2.4], [3, 2.6], [-1, -0.7], [4, -0.7]]) { const o = box(0.6, 0.04, 0.6, M.lamp, x, 2.88, z, false); scene.add(o); lamps.push(o); }

  // 4 Millwork: reception desk, exam room cabinets, staff storage
  const mill = [];
  const desk = new Group(); desk.position.set(3.1, 0, 2.6);
  desk.add(box(2.4, 1.05, 0.7, M.wood), box(2.5, 0.05, 0.8, M.top, 0, 1.05, 0), box(0.7, 0.75, 1.4, M.wood, 0.85, 0, -0.9), box(0.75, 0.04, 1.45, M.top, 0.85, 0.75, -0.9));
  mill.push({ o: desk, y: 0, t: 0 });
  ROOMS.forEach(([x], i) => { const g = new Group(); g.position.set(x - 0.2, 0, -4.12); g.add(box(2.2, 0.88, 0.6, M.wood), box(2.24, 0.04, 0.64, M.top, 0, 0.88, 0), box(2.2, 0.7, 0.35, M.wood, 0, 1.6, -0.12)); mill.push({ o: g, y: 0, t: 0.12 + i * 0.08 }); });
  const staff = new Group(); staff.position.set(-5.6, 0, 0.55); staff.add(box(2.4, 0.9, 0.6, M.wood), box(2.44, 0.04, 0.64, M.top, 0, 0.9, 0)); mill.push({ o: staff, y: 0, t: 0.5 });
  mill.forEach(m => scene.add(m.o));

  // 5 Inspections and final occupancy: exam tables, waiting chairs, inspection checks, sign lights, doors open
  const fit = [];
  ROOMS.forEach(([x, z], i) => { const g = new Group(); g.position.set(x, 0, z + 0.4); g.add(box(0.7, 0.75, 1.8, M.white), box(0.08, 0.75, 0.08, M.dark, 0, 0, 0)); fit.push({ o: g, t: 0.02 + i * 0.04 }); });
  for (let i = 0; i < 5; i++) { const g = new Group(); g.position.set(-5.8 + i * 0.95, 0, 3.6); g.add(box(0.7, 0.45, 0.6, M.seat), box(0.7, 0.5, 0.1, M.seat, 0, 0.45, 0.25)); fit.push({ o: g, t: 0.1 + i * 0.03 }); }
  fit.forEach(f => scene.add(f.o));
  const checks = [...ROOMS.map(([x, z]) => [x, z]), [-4, 2], [3.1, 1.2]].map(([x, z], i) => {
    const g = new Group(); g.position.set(x, 3.4, z);
    g.add(box(0.9, 0.08, 0.9, M.green, 0, 0, 0, false));
    const a = box(0.12, 0.04, 0.34, M.white, -0.12, 0.08, 0.06, false); a.rotation.y = Math.PI / 4;
    const b = box(0.12, 0.04, 0.6, M.white, 0.12, 0.08, -0.04, false); b.rotation.y = -Math.PI / 4;
    g.add(a, b); scene.add(g); return { o: g, t: 0.05 + i * 0.06 };
  });

  // camera path: [p, azimuth deg, polar deg (from straight down), distance]
  const CAM = [[0, 30, 32, 40], [0.2, 26, 40, 33], [0.36, 34, 50, 29], [0.52, 22, 44, 27], [0.68, 30, 46, 30], [0.84, 36, 54, 25], [1, 22, 56, 31]];
  let VW = 1, VH = 1, zoom = 1;
  const tmp = new Vec3();
  const grow = (o, t, axis = 'y') => { const u = Math.max(t, 1e-4); o.scale[axis] = u; o.visible = t > 0; };

  function set(p) {
    let i = 0; while (i < CAM.length - 2 && p > CAM[i + 1][0]) i++;
    const [p0, a0, b0, d0] = CAM[i], [p1, a1, b1, d1] = CAM[i + 1], t = ss(rng(p, p0, p1));
    const az = lerp(a0, a1, t) * Math.PI / 180, po = lerp(b0, b1, t) * Math.PI / 180, dist = lerp(d0, d1, t) * Math.max(1, 1.45 / (VW / VH)) * zoom;
    cam.position.set(target.x + Math.sin(po) * Math.sin(az) * dist, target.y + Math.cos(po) * dist, target.z + Math.sin(po) * Math.cos(az) * dist); cam.lookAt(target);
    const c0 = chp(p, 0), c1 = chp(p, 1), c2 = chp(p, 2), c3 = chp(p, 3), c4 = chp(p, 4), c5 = chp(p, 5);
    grid.material.opacity = 0.16 * eo(rng(p, 0, 0.06)) * (1 - 0.7 * c3);
    // demolition
    old.forEach((o, k) => { const u = 1 - eo(rng(c0, 0.1 + k * 0.08, 0.4 + k * 0.08)); o.scale.y = Math.max(u, 1e-4); o.visible = u > 0.001; });
    M.old.opacity = 1; carpet.visible = c0 < 0.75; M.oldFloor.opacity = 1 - rng(c0, 0.45, 0.75);
    plan.material.opacity = 0.9 * eo(rng(c0, 0.7, 1)) * (1 - rng(c3, 0, 0.3));
    // framing
    studs.forEach(s => grow(s, eo(rng(c1, 0.05 + s.userData.w * 0.05, 0.3 + s.userData.w * 0.05))));
    tracks.forEach(s => grow(s, eo(rng(c1, s.userData.w * 0.05, 0.25 + s.userData.w * 0.05)), 'x'));
    // services
    pipes.forEach((o, k) => grow(o, eo(rng(c2, 0.02 + k * 0.03, 0.3 + k * 0.03)), k < 6 || k === pipes.length - 1 ? 'x' : 'y'));
    elec.forEach((o, k) => grow(o, eo(rng(c2, 0.25 + k * 0.025, 0.5 + k * 0.025)), k === elec.length - 1 ? 'x' : 'y'));
    ducts.forEach((o, k) => grow(o, eo(rng(c2, 0.45 + k * 0.035, 0.75 + k * 0.035)), 'x'));
    const hideMep = rng(c3, 0.2, 0.6); [...elec, ...ducts].forEach(o => { if (hideMep >= 1) o.visible = false; });
    // finishes
    boards.forEach((o, k) => grow(o, eo(rng(c3, 0.05 + k * 0.03, 0.35 + k * 0.03))));
    studs.forEach(s => { if (c3 > 0.6) s.visible = false; }); tracks.forEach(s => { if (c3 > 0.6) s.visible = false; });
    grow(floor, eo(rng(c3, 0.35, 0.75)), 'x');
    ceil.material.opacity = 0.55 * eo(rng(c3, 0.6, 0.85)) * (1 - rng(c4, 0, 0.25));
    M.lamp.emissiveIntensity = 1.4 * rng(c3, 0.75, 1);
    lamps.forEach(o => { o.visible = c3 > 0.7; });
    // millwork
    mill.forEach(m => { const u = eo(rng(c4, m.t, m.t + 0.35)); m.o.visible = u > 0; m.o.position.y = (1 - u) * 2.2; m.o.scale.setScalar(lerp(0.75, 1, u)); });
    // inspections and keys
    fit.forEach(f => { const u = eo(rng(c5, f.t, f.t + 0.25)); f.o.visible = u > 0; f.o.position.y = (1 - u) * 1.5; });
    checks.forEach(c => { const u = eo(rng(c5, 0.25 + c.t, 0.4 + c.t)) * (1 - rng(c5, 0.85, 1)); c.o.visible = u > 0; c.o.scale.setScalar(Math.max(u, 1e-4)); });
    M.sign.emissiveIntensity = 2.2 * eo(rng(c5, 0.6, 0.8));
    const open = eo(rng(c5, 0.72, 0.95)); doorL.position.x = -0.45 - open * 0.85; doorR.position.x = 0.45 + open * 0.85;
  }
  function render() { r.render(scene, cam); }
  function resize(w, h, off = 0) { VW = w; VH = h; r.setSize(w, h, false); cam.aspect = w / h; off ? cam.setViewOffset(w, h, -off, 0, w, h) : cam.clearViewOffset(); cam.updateProjectionMatrix(); }
  function project(x, y, z) { tmp.set(x, y, z).project(cam); return { x: (tmp.x + 1) / 2 * VW, y: (1 - tmp.y) / 2 * VH, front: tmp.z < 1 }; }
  function still(p, w, h, z = 0.85) { const keep = [VW, VH]; r.setPixelRatio(1); resize(w, h); zoom = z; set(p); render(); zoom = 1; const u = canvas.toDataURL('image/png'); r.setPixelRatio(Math.min(devicePixelRatio, 1.75)); resize(...keep); return u; }
  function dispose() { scene.traverse(o => { o.geometry?.dispose(); const m = o.material; (Array.isArray(m) ? m : m ? [m] : []).forEach(x => x.dispose()); }); r.dispose(); }
  return { set, render, resize, project, still, dispose, setZoom: z => { zoom = z; } };
}

// small looping copies for the "What construction covers" figures
const LOOPS = { build: [0.05, 1], mill: [0.68, 0.84], keys: [0.84, 1] };
export function mountMini(canvas, kind) {
  const u = createBuild(canvas, { mini: true }), [a, b] = LOOPS[kind] || LOOPS.build, dur = kind === 'build' ? 9000 : 4200;
  let raf = 0, on = false, t0 = performance.now();
  const size = () => { const w = canvas.clientWidth || 600, h = canvas.clientHeight || 400; u.resize(w, h); };
  const tick = now => { const k = ((now - t0) % (dur + 1800)) / dur, p = lerp(a, b, ss(Math.min(k, 1))); u.setZoom(kind === 'build' ? 0.92 : 0.78); u.set(kind === 'build' ? p : Math.max(p, a + 0.001)); u.render(); if (on) raf = requestAnimationFrame(tick); };
  size(); addEventListener('resize', size);
  const io = new IntersectionObserver(e => { const vis = e[0].isIntersecting; if (vis && !on) { on = true; raf = requestAnimationFrame(tick); } else if (!vis) { on = false; cancelAnimationFrame(raf); } });
  io.observe(canvas);
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) { io.disconnect(); u.set(b); u.render(); }
}
