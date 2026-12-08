// Labs & Clean Rooms hero (Sandy 8 Dec 10:28 PM IST: "It needs to be in 3D" — its own build, not the Construction unit).
// A compounding suite in 3D, laid out the way Medico's compounding labs are built: a gowning hub, a non-hazardous anteroom
// and sterile clean room (positive), a hazardous anteroom and clean room (negative, exhausted outside), and a non-sterile room.
// Moving air: HEPA supply falls through the clean rooms, hood exhaust rises through the roof, pressure signs read each room.
// Same API as con-build (set, render, resize, project, still, dispose, setZoom), so con-scroll.js drives it.
import { W as Renderer, l as SRGB, o as ACES, P as PCFSoft, S as Scene, p as PerspCam, H as HemiLight, D as DirLight,
  d as StdMat, G as Group, V as Vec3, M as Mesh, B as BoxGeo, b as PlaneGeo, g as BasicMat, k as CanvasTex, h as SphereGeo, u as InstMesh, v as Obj3D } from './three.module.BIpL_u75.js';

const cl = t => Math.min(Math.max(t, 0), 1);
const rng = (t, a, b) => cl((t - a) / (b - a));
const eo = t => 1 - (1 - t) ** 3;
const ss = t => t * t * (3 - 2 * t);
const lerp = (a, b, t) => a + (b - a) * t;
const fr = x => x - Math.floor(x);
const rnd = i => fr(Math.sin(i * 127.1 + 311.7) * 43758.5453);

export const PH = { hero: [0, 0.04], ch: [[0.04, 0.16], [0.16, 0.28], [0.28, 0.4], [0.4, 0.52], [0.52, 0.64], [0.64, 0.76], [0.76, 0.88]], real: [0.9, 0.98] };
const chp = (p, i) => rng(p, PH.ch[i][0], PH.ch[i][1]);
const H = 2.7;
// rooms: name, x0, z0, x1, z1, Pa, kind
const ROOMS = [
  ['Gowning', -7, -4.5, -3.5, 4.5, 5, 'st'], ['Anteroom', -3.5, -4.5, 0, 0, 12.5, 'st'], ['Sterile clean room', 0, -4.5, 4, 0, 20, 'st'],
  ['Hazardous anteroom', -3.5, 0, 0, 4.5, -7.5, 'hz'], ['Hazardous clean room', 0, 0, 4, 4.5, -15, 'hz'], ['Non-sterile', 4, -4.5, 7.5, 4.5, -2.5, 'ns'],
];
const KIND = { st: 0x5aa7ef, hz: 0xf0a34a, ns: 0x9b83d6 };
// walls [x1, z1, x2, z2] with door gaps left open
const WALLS = [
  [-7, -4.5, 7.5, -4.5], [-7, 4.5, 7.5, 4.5], [-7, -4.5, -7, 3.2], [7.5, -4.5, 7.5, 4.5],
  [-3.5, -4.5, -3.5, -2.8], [-3.5, -1.9, -3.5, 1.9], [-3.5, 2.8, -3.5, 4.5],
  [-3.5, 0, 0, 0], [0, 0, 4, 0], [0, -4.5, 0, -2.6], [0, -1.7, 0, 0], [0, 0, 0, 1.7], [0, 2.6, 0, 4.5],
  [4, -4.5, 4, -0.6], [4, 0.6, 4, 4.5],
];
const GLASS = [[0.6, -4.5, 3.2, -4.5], [0.6, 4.5, 3.2, 4.5]]; // view panels in the clean rooms' outer walls
// camera per chapter: [target x, target z, azimuth, polar, distance]
const CAMS = [[0, 0, 28, 34, 40], [4.5, -0.5, 40, 38, 34], [-2.5, -1, 8, 42, 31], [1.5, -1.5, 18, 44, 31], [2, 1.5, 150, 44, 31], [0, 0, 30, 34, 36], [0, 0, 22, 30, 38]];

const signTex = (txt, col) => {
  const c = document.createElement('canvas'); c.width = 256; c.height = 96; const x = c.getContext('2d');
  x.fillStyle = col; x.beginPath(); x.roundRect(4, 4, 248, 88, 44); x.fill();
  x.fillStyle = '#fff'; x.font = '800 46px Inter, Arial, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(txt, 128, 50);
  const t = new CanvasTex(c); t.colorSpace = SRGB; return t;
};

export function createBuild(canvas, opts = {}) {
  const r = new Renderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
  r.setPixelRatio(Math.min(devicePixelRatio, 1.75));
  r.outputColorSpace = SRGB; r.toneMapping = ACES; r.toneMappingExposure = 1.08;
  r.shadowMap.enabled = true; r.shadowMap.type = PCFSoft;
  const scene = new Scene();
  const cam = new PerspCam(30, 1, 0.1, 200);
  scene.add(new HemiLight(0xeef4fb, 0x1b2733, 1.6));
  const sun = new DirLight(0xffffff, 2.3); sun.position.set(-8, 16, 10); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -11, right: 11, top: 11, bottom: -11, near: 1, far: 50 });
  sun.shadow.bias = -5e-4; sun.shadow.normalBias = 0.03; scene.add(sun);
  const fill = new DirLight(0x9cc8ea, 0.7); fill.position.set(10, 6, -8); scene.add(fill);

  const mat = (c, o = {}) => new StdMat({ color: c, roughness: 0.7, metalness: 0, ...o });
  const M = {
    slab: mat(0x2a3a50), floor: mat(0xe9eef3, { roughness: 0.4 }), panel: mat(0xf8fafc, { roughness: 0.45, transparent: true }),
    edge: mat(0x9fb3c8), steel: mat(0xd5dce3, { metalness: 0.6, roughness: 0.3 }), top: mat(0xf3f5f7, { metalness: 0.4, roughness: 0.25 }),
    glass: new StdMat({ color: 0xa9d3ef, roughness: 0.05, transparent: true, opacity: 0.28, depthWrite: false }),
    hood: new StdMat({ color: 0xcfe6fb, roughness: 0.1, transparent: true, opacity: 0.45, depthWrite: false }),
    hepa: new StdMat({ color: 0xffffff, emissive: 0x7cc0f0, emissiveIntensity: 0, roughness: 0.5 }),
    duct: mat(0xc6ced6, { metalness: 0.5, roughness: 0.35 }), hzduct: mat(0xe3c9a6, { metalness: 0.3, roughness: 0.4 }),
    red: mat(0xd6453b), bench: mat(0x8fa3b8), green: mat(0x17936a), white: mat(0xffffff),
  };
  const box = (w, h, d, m, x = 0, y = 0, z = 0, shadow = true) => { const g = new BoxGeo(w, h, d); g.translate(0, h / 2, 0); const o = new Mesh(g, m); o.position.set(x, y, z); o.castShadow = shadow; o.receiveShadow = true; return o; };
  const run = (x1, z1, x2, z2, y, t, h, m) => { const len = Math.hypot(x2 - x1, z2 - z1) + t, g = new BoxGeo(len, h, t); g.translate(len / 2 - t / 2, h / 2, 0); const o = new Mesh(g, m); o.position.set(x1, y, z1); o.rotation.y = -Math.atan2(z2 - z1, x2 - x1); o.castShadow = true; o.receiveShadow = true; return o; };
  const add = o => { scene.add(o); return o; };

  add(box(16.4, 0.3, 10.8, M.slab, 0.25, -0.3, 0, false));
  const floor = add(box(14.5, 0.02, 9, M.floor, 0.25, 0, 0, false));
  // zones on the floor, by kind (planning) then by pressure
  const zones = ROOMS.map(([n, x0, z0, x1, z1, pa, k], i) => { const o = add(box(x1 - x0 - 0.1, 0.02, z1 - z0 - 0.1, new StdMat({ color: KIND[k], transparent: true, opacity: 0, depthWrite: false }), (x0 + x1) / 2, 0.02, (z0 + z1) / 2, false)); o.userData = { i, pa, k }; return o; });
  // walls and view panels
  const walls = WALLS.map(([a, b, c, d], i) => { const o = add(run(a, b, c, d, 0, 0.12, H, M.panel)); o.userData.t = i / WALLS.length; return o; });
  const caps = WALLS.map(([a, b, c, d]) => add(run(a, b, c, d, H, 0.16, 0.05, M.edge)));
  const glass = GLASS.map(([a, b, c, d]) => add(run(a, b, c, d, 0.9, 0.04, 1.2, M.glass)));
  // 1 non-sterile room: bench, containment hood, duct through the roof
  const ns = new Group(); add(ns);
  ns.add(box(3, 0.9, 0.7, M.bench, 5.75, 0, -3.9), box(3.05, 0.04, 0.75, M.top, 5.75, 0.9, -3.9), box(1.4, 0.8, 0.7, M.hood, 6.6, 0.94, -3.9), box(0.3, H + 1.4 - 1.74, 0.3, M.duct, 6.6, 1.74, -3.9), box(2.6, 0.9, 0.7, M.bench, 5.75, 0, 3.9), box(2.65, 0.04, 0.75, M.top, 5.75, 0.9, 3.9));
  // 2 gowning + anteroom: hand-wash sink, gowning bench, clean line on the floor, doors
  const an = new Group(); add(an);
  an.add(box(1.2, 0.9, 0.6, M.steel, -6.2, 0, -3.9), box(1.25, 0.05, 0.65, M.top, -6.2, 0.9, -3.9), box(0.45, 0.45, 2.2, M.bench, -5.25, 0, -1.2), box(1.6, 0.9, 0.6, M.steel, -1.75, 0, -3.9), box(1.65, 0.05, 0.65, M.top, -1.75, 0.9, -3.9), box(0.08, 0.005, 8.8, M.red, -5.0, 0.03, 0, false));
  const doors = [[-3.5, -2.35, 'z'], [0, -2.15, 'z'], [-3.5, 2.35, 'z'], [0, 2.15, 'z'], [4, 0, 'z']].map(([x, z]) => { const o = box(0.06, 2.1, 0.86, M.glass, x, 0, z, false); an.add(o); return o; });
  // 3 sterile clean room: ISO 5 hood (laminar airflow workbench), HEPA ceiling, pass-through
  const cr = new Group(); add(cr);
  cr.add(box(1.9, 0.95, 0.8, M.steel, 1.6, 0, -4.0), box(1.9, 0.9, 0.8, M.hood, 1.6, 0.95, -4.0), box(1.9, 0.35, 0.8, M.white, 1.6, 1.85, -4.0), box(0.7, 0.9, 0.6, M.steel, 3.4, 0, -1.5));
  const pass = box(0.6, 0.6, 0.3, M.steel, 0, 1.1, -0.9); pass.rotation.y = Math.PI / 2; cr.add(pass);
  const HEPA = [[-5.25, -2], [-1.75, -2.25], [1, -1.5], [2.6, -3], [3.1, -1], [-1.75, 2.25], [1, 1.5], [2.8, 3.2]];
  const hepas = HEPA.map(([x, z]) => add(box(0.9, 0.12, 0.9, M.hepa, x, H - 0.06, z, false)));
  // 4 hazardous clean room: containment cabinet, exhaust to the roof, low return grilles
  const hz = new Group(); add(hz);
  hz.add(box(1.8, 0.95, 0.8, M.steel, 1.8, 0, 4.0), box(1.8, 1.0, 0.8, M.hood, 1.8, 0.95, 4.0), box(1.8, 0.3, 0.8, M.white, 1.8, 1.95, 4.0), box(0.35, 2.2, 0.35, M.hzduct, 2.4, 2.25, 4.0), box(0.5, 0.6, 0.5, M.hzduct, 2.4, 4.45, 4.0));
  for (const [x, z] of [[0.15, 3.8], [3.85, 3.8], [-3.35, 3.8], [-0.15, 3.8]]) hz.add(box(0.06, 0.35, 0.6, M.duct, x, 0.15, z, false));
  // air: instanced particles (blue supply falling, amber exhaust rising)
  const dummy = new Obj3D(), N = 260, NE = 70;
  const air = add(new InstMesh(new SphereGeo(0.045, 6, 4), new BasicMat({ color: 0x5ab4f5, transparent: true, opacity: 0.9 }), N));
  const exh = add(new InstMesh(new SphereGeo(0.05, 6, 4), new BasicMat({ color: 0xf0a34a, transparent: true, opacity: 0.95 }), NE));
  air.frustumCulled = exh.frustumCulled = false;
  // pressure signs, one per room, always facing the camera
  const signs = ROOMS.map(([n, x0, z0, x1, z1, pa]) => { const o = add(new Mesh(new PlaneGeo(1.5, 0.56), new BasicMat({ map: signTex(`${pa > 0 ? '+' : '−'}${Math.abs(pa)} Pa`, pa > 0 ? '#1f6fd1' : '#c9771a'), transparent: true, opacity: 0, depthWrite: false }))); o.position.set((x0 + x1) / 2, H + 0.75, (z0 + z1) / 2); return o; });
  // certification ticks
  const ticks = [...ROOMS.map(([n, x0, z0, x1, z1]) => [(x0 + x1) / 2, (z0 + z1) / 2 + 1.1]), [1.6, -4.0], [1.8, 4.0]].map(([x, z], i) => {
    const g = new Group(); g.position.set(x, H + 0.3, z); g.add(box(0.7, 0.08, 0.7, M.green, 0, 0, 0, false));
    const a = box(0.1, 0.04, 0.26, M.white, -0.1, 0.08, 0.05, false); a.rotation.y = Math.PI / 4; const b = box(0.1, 0.04, 0.48, M.white, 0.1, 0.08, -0.03, false); b.rotation.y = -Math.PI / 4;
    g.add(a, b); add(g); return { o: g, t: 0.1 + i * 0.08 };
  });

  let VW = 1, VH = 1, zoom = 1, P = 0, T = 0, T0 = performance.now(), raf = 0, vis = true;
  const tmp = new Vec3(), look = new Vec3();
  const io = new IntersectionObserver(es => { vis = es[0].isIntersecting; loop(); }); io.observe(canvas);
  let C = [];

  function airFrame() {
    const c = C, sup = Math.max(rng(c[2], 0.3, 0.6) * 0.6, rng(c[3], 0.25, 0.55), rng(c[4], 0.3, 0.6) * 0.8, rng(c[5], 0, 0.2)) * (1 - rng(P, 0.86, 0.9));
    let k = 0;
    for (let i = 0; i < N; i++) {
      const [hx, hz2] = HEPA[i % HEPA.length], f = fr(T * 0.32 + rnd(i)), room = ROOMS.find(([n, x0, z0, x1, z1]) => hx > x0 && hx < x1 && hz2 > z0 && hz2 < z1);
      let x = hx + (rnd(i * 3) - 0.5) * 0.8, z = hz2 + (rnd(i * 7) - 0.5) * 0.8, y = H - 0.15 - f * (H - 0.3);
      if (room && f > 0.65) { const g = (f - 0.65) / 0.35, wx = x - room[1] < room[3] - x ? room[1] + 0.15 : room[3] - 0.15; x = lerp(x, wx, g * g); }
      dummy.position.set(x, y, z); dummy.scale.setScalar(sup > 0.01 ? Math.sin(Math.PI * f) * sup + 1e-4 : 1e-4); dummy.updateMatrix(); air.setMatrixAt(k++, dummy.matrix);
    }
    air.instanceMatrix.needsUpdate = true;
    const e1 = rng(c[1], 0.35, 0.6), e2 = rng(c[4], 0.35, 0.6), ev = Math.max(e1, e2, rng(c[5], 0, 0.2)) * (1 - rng(P, 0.86, 0.9));
    for (let i = 0; i < NE; i++) {
      const f = fr(T * 0.45 + rnd(i + 99)), hz3 = i % 2 === 0, [sx, sz, y0] = hz3 ? [2.4, 4.0, 1.95] : [6.6, -3.9, 1.74], on = hz3 ? Math.max(e2, rng(c[5], 0, 0.2)) : Math.max(e1, rng(c[5], 0, 0.2));
      dummy.position.set(sx + (rnd(i) - 0.5) * 0.18, y0 + f * 3.0, sz + (rnd(i + 5) - 0.5) * 0.18); dummy.scale.setScalar(on * ev > 0.01 ? (1 - f * 0.5) * on + 1e-4 : 1e-4); dummy.updateMatrix(); exh.setMatrixAt(i, dummy.matrix);
    }
    exh.instanceMatrix.needsUpdate = true;
  }

  function set(p) {
    P = p; C = [0, 1, 2, 3, 4, 5, 6].map(i => chp(p, i));
    const c = C, asp = Math.max(1, 1.35 / (VW / VH));
    // camera: blend from chapter to chapter
    let tx = CAMS[0][0], tz = CAMS[0][1], az = CAMS[0][2], po = CAMS[0][3], di = CAMS[0][4];
    for (let i = 1; i < 7; i++) { const k = ss(rng(p, PH.ch[i][0] - 0.035, PH.ch[i][0] + 0.03)); tx = lerp(tx, CAMS[i][0], k); tz = lerp(tz, CAMS[i][1], k); az = lerp(az, CAMS[i][2], k); po = lerp(po, CAMS[i][3], k); di = lerp(di, CAMS[i][4], k); }
    az += 6 * Math.sin(p * Math.PI * 2);
    look.set(tx, 0.8, tz);
    const A = az * Math.PI / 180, PO = po * Math.PI / 180, D = di * asp * zoom * (VW < 768 ? 1.3 : 1);
    cam.position.set(look.x + Math.sin(PO) * Math.sin(A) * D, look.y + Math.cos(PO) * D, look.z + Math.sin(PO) * Math.cos(A) * D); cam.lookAt(look);
    // planning: zones by kind
    zones.forEach(o => { const { i, pa } = o.userData; const kind = eo(rng(c[0], 0.05 + i * 0.07, 0.3 + i * 0.07)) * (1 - 0.6 * rng(c[1], 0.3, 0.8)); const pr = rng(c[5], 0.1 + i * 0.05, 0.4 + i * 0.05) * (1 - rng(c[5], 0.95, 1) * 0) * Math.min(1, Math.abs(pa) / 20); o.material.opacity = Math.max(0.4 * kind, 0.75 * pr) * (1 - rng(c[6], 0.8, 1) * 0.5); o.visible = o.material.opacity > 0.01; });
    // walls rise across the first chapters, room by room
    walls.forEach((o, i) => { const v = eo(rng(p, -0.03 + o.userData.t * 0.16, 0.03 + o.userData.t * 0.16)); o.scale.y = Math.max(v, 1e-4); o.visible = v > 0; caps[i].visible = v > 0.98; });
    M.panel.opacity = 1 - 0.55 * Math.max(rng(c[3], 0.05, 0.25) * (1 - rng(c[4], 0.85, 1)), rng(c[4], 0, 0.2) * (1 - rng(c[5], 0.85, 1)));
    glass.forEach(o => { o.visible = p > 0.2; });
    const show = (g, v) => { g.visible = v > 0; g.position.y = (1 - v) * 1.5; };
    show(ns, eo(rng(c[1], 0.1, 0.45))); show(an, eo(rng(c[2], 0.05, 0.4))); show(cr, eo(rng(c[3], 0.05, 0.4))); show(hz, eo(rng(c[4], 0.05, 0.4)));
    M.hepa.emissiveIntensity = 0.9 * Math.max(rng(c[3], 0.2, 0.5), rng(c[2], 0.3, 0.6) * 0.6);
    hepas.forEach((o, i) => { o.visible = i < 2 ? c[2] > 0.25 : i >= 5 ? c[4] > 0.25 : c[3] > 0.15; });
    signs.forEach((o, i) => { const v = eo(rng(c[5], 0.08 + i * 0.07, 0.25 + i * 0.07)) * (1 - rng(c[6], 0.85, 1)); o.material.opacity = v; o.visible = v > 0; o.quaternion.copy(cam.quaternion); });
    ticks.forEach(t => { const v = eo(rng(c[6], t.t, t.t + 0.15)); t.o.visible = v > 0; t.o.scale.setScalar(Math.max(v, 1e-4)); });
    airFrame(); loop();
  }
  function loop() {
    cancelAnimationFrame(raf);
    if (!(vis && P > 0.15 && P < 0.9)) return;
    raf = requestAnimationFrame(now => { T = (now - T0) / 1000; airFrame(); r.render(scene, cam); loop(); });
  }
  function render() { r.render(scene, cam); }
  function resize(w, h, off = 0, offY = 0) { VW = w; VH = h; r.setSize(w, h, false); cam.aspect = w / h; off || offY ? cam.setViewOffset(w, h, -off, offY, w, h) : cam.clearViewOffset(); cam.updateProjectionMatrix(); }
  function project(x, y, z) { tmp.set(x, y, z).project(cam); return { x: (tmp.x + 1) / 2 * VW, y: (1 - tmp.y) / 2 * VH, front: tmp.z < 1 }; }
  function still(p, w, h, z = 0.85) { const keep = [VW, VH]; r.setPixelRatio(1); resize(w, h); zoom = z; T = 1.3; set(p); render(); zoom = 1; const u = canvas.toDataURL('image/png'); r.setPixelRatio(Math.min(devicePixelRatio, 1.75)); resize(...keep); return u; }
  function dispose() { cancelAnimationFrame(raf); io.disconnect(); scene.traverse(o => { o.geometry?.dispose(); const m = o.material; (Array.isArray(m) ? m : m ? [m] : []).forEach(x => { x.map?.dispose(); x.dispose(); }); }); r.dispose(); }
  return { set, render, resize, project, still, dispose, setZoom: z => { zoom = z; } };
}
