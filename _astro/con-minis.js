// Construction page accordion minis (Sandy 8 Dec: "why only one animation throughout the page").
// Each accordion part gets its own looping 3D close-up instead of the scroll scene's clinic unit:
//   wall: one wall built up layer by layer (track, studs, plumbing, electrical, duct, drywall, paint, floor, ceiling)
//   desk: a reception desk assembled from its millwork parts
//   door: the clinic entrance at handover (checks, sign lights, lights on, key, doors open)
import { W as Renderer, l as SRGB, o as ACES, S as Scene, p as PerspCam, H as HemiLight, D as DirLight,
  d as StdMat, G as Group, M as Mesh, B as BoxGeo } from './three.module.BIpL_u75.js';

const cl = t => Math.min(Math.max(t, 0), 1), rng = (t, a, b) => cl((t - a) / (b - a));
const eo = t => 1 - (1 - t) ** 3, eb = t => { const c = 1.7; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2; };
const mat = (c, o = {}) => new StdMat({ color: c, roughness: 0.7, metalness: 0.05, ...o });
const C = { slab: 0xdfe5ec, steel: 0x8e99a6, pipe: 0x2f7fd8, elec: 0xe8892c, duct: 0xb8c1cb, board: 0xf3f4f6, paint: 0xfbf8f2,
  floor: 0xd9c4a0, grid: 0xffffff, wood: 0xc79a64, lam: 0xeef1f4, navy: 0x163a72, glass: 0xa9c6e3, frame: 0x1d2530, ok: 0x22a861 };

function box(w, h, d, m, x = 0, y = 0, z = 0, g) { const o = new Mesh(new BoxGeo(w, h, d), m); o.position.set(x, y, z); if (g) g.add(o); return o; }
// grow from the bottom (pivot group)
function riser(w, h, d, m, x, z, g, y0 = 0) { const p = new Group(); p.position.set(x, y0, z); box(w, h, d, m, 0, h / 2, 0, p); g.add(p); return p; }
const show = (o, t, axis = 'y') => { o.visible = t > 0.001; o.scale[axis] = Math.max(t, 0.001); };

function wall(root) {
  const g = new Group(); root.add(g);
  const L = 5, Hh = 2.7;
  box(7, 0.16, 4, mat(C.slab), 0, -0.08, 0, g);
  const floor = box(7, 0.02, 4, mat(C.floor), 0, 0.011, 0, g);
  const tb = box(L, 0.05, 0.12, mat(C.steel, { metalness: 0.5 }), 0, 0.03, 0, g), tt = box(L, 0.05, 0.12, mat(C.steel, { metalness: 0.5 }), 0, Hh - 0.03, 0, g);
  const studs = []; for (let i = 0; i <= 8; i++) studs.push(riser(0.05, Hh - 0.1, 0.12, mat(C.steel, { metalness: 0.5 }), -L / 2 + i * L / 8, 0, g, 0.05));
  const pv = riser(0.06, 2.2, 0.06, mat(C.pipe), -1.55, 0, g, 0), ph = box(1.6, 0.06, 0.06, mat(C.pipe), -0.8, 0.9, 0, g);
  const ev = riser(0.035, 2.4, 0.035, mat(C.elec), 0.95, 0, g, 0.3), eh = box(2.2, 0.035, 0.035, mat(C.elec), 1.2, 2.3, 0.02, g);
  const jb = box(0.14, 0.18, 0.06, mat(0x5a6573), 0.95, 0.4, 0.06, g);
  const duct = box(L + 1, 0.36, 0.5, mat(C.duct, { metalness: 0.4, roughness: 0.4 }), 0, Hh + 0.32, -0.5, g);
  const boards = []; for (let i = 0; i < 4; i++) { const b = box(1.2, Hh - 0.02, 0.03, mat(C.board), -L / 2 + 0.6 + i * 1.22, Hh / 2, 0.09, g); boards.push(b); }
  const base = box(4.9, 0.1, 0.02, mat(0xb9a07c), -0.05, 0.05, 0.115, g);
  const tiles = []; for (let x = 0; x < 5; x++) tiles.push(box(1.0, 0.03, 0.6, mat(0xe3e7ec), -2.0 + x * 1.0, Hh + 0.04, 0.45, g));
  const outlet = box(0.1, 0.14, 0.01, mat(0xffffff), 0.95, 0.4, 0.11, g), sink = box(0.7, 0.2, 0.45, mat(0xffffff, { roughness: 0.3 }), -0.8, 0.85, 0.35, g);
  return { cam: [5.6, 2.6, 8.6], look: [0, 1.35, 0], update(t) {
    show(tb, eo(rng(t, 0, 0.08)), 'x'); show(tt, eo(rng(t, 0.04, 0.12)), 'x');
    studs.forEach((s, i) => show(s, eb(rng(t, 0.08 + i * 0.015, 0.16 + i * 0.015))));
    show(pv, eo(rng(t, 0.3, 0.37))); show(ph, eo(rng(t, 0.34, 0.4)), 'x');
    show(ev, eo(rng(t, 0.38, 0.45))); show(eh, eo(rng(t, 0.42, 0.48)), 'x'); show(jb, eb(rng(t, 0.46, 0.5)));
    show(duct, eo(rng(t, 0.48, 0.55)), 'x');
    boards.forEach((b, i) => { const k = eo(rng(t, 0.57 + i * 0.03, 0.63 + i * 0.03)); b.visible = k > 0.001 && i < 3; b.position.z = 0.09 + (1 - k) * 1.5; b.material.opacity = k; b.material.transparent = k < 1; });
    const pk = rng(t, 0.72, 0.78); boards.forEach(b => b.material.color.setHex(C.board).lerp(new b.material.color.constructor(C.paint), pk));
    show(base, eo(rng(t, 0.76, 0.8)), 'x'); show(outlet, rng(t, 0.76, 0.78)); show(sink, eb(rng(t, 0.78, 0.83)));
    show(floor, eo(rng(t, 0.8, 0.86)), 'x');
    tiles.forEach((p, i) => { const k = eo(rng(t, 0.85 + i * 0.004, 0.9 + i * 0.004)); p.visible = k > 0.001; p.position.y = Hh + 0.04 + (1 - k) * 0.8; });
  } };
}

function desk(root) {
  const g = new Group(); root.add(g);
  box(6, 0.12, 4.4, mat(C.floor), 0, -0.06, 0, g);
  box(6, 2.8, 0.12, mat(C.paint), 0, 1.4, -2.2, g);
  const parts = [];
  const add = (o, from, a, b) => { o.userData = { home: o.position.clone(), from, a, b }; parts.push(o); return o; };
  add(box(0.06, 1.05, 0.8, mat(C.lam), -1.5, 0.525, 0, g), [0, 2.4, 0], 0.04, 0.14);
  add(box(0.06, 1.05, 0.8, mat(C.lam), 1.5, 0.525, 0, g), [0, 2.4, 0], 0.08, 0.18);
  add(box(3.0, 1.05, 0.05, mat(C.lam), 0, 0.525, -0.38, g), [0, 2.4, 0], 0.12, 0.22);
  add(box(3.0, 0.05, 0.8, mat(C.lam), 0, 0.72, 0, g), [0, 2.4, 0], 0.16, 0.26);
  for (let i = 0; i < 3; i++) add(box(0.9, 0.24, 0.7, mat(C.lam), -0.95 + i * 0.95, 0.45, 0.02, g), [0, 0, -1.6], 0.28 + i * 0.04, 0.38 + i * 0.04);
  add(box(3.12, 1.12, 0.05, mat(C.wood), 0, 0.56, 0.42, g), [0, 0, 1.8], 0.42, 0.52);
  add(box(3.12, 0.06, 0.06, mat(C.navy), 0, 0.2, 0.46, g), [0, 0, 1.8], 0.48, 0.56);
  add(box(3.24, 0.05, 0.95, mat(0xf7f7f5, { roughness: 0.35 }), 0, 1.075, 0.02, g), [0, 1.6, 0], 0.54, 0.62);
  add(box(3.24, 0.05, 0.3, mat(C.wood), 0, 1.25, 0.43, g), [0, 1.6, 0], 0.6, 0.68);
  for (let i = 0; i < 3; i++) add(box(0.04, 0.17, 0.3, mat(C.wood), -1.5 + i * 1.5, 1.165, 0.43, g), [0, 1.6, 0], 0.58, 0.66);
  for (let i = 0; i < 4; i++) add(box(0.9, 0.7, 0.4, mat(C.lam), -1.4 + i * 0.94, 2.0, -1.93, g), [0, 1.6, 0], 0.68 + i * 0.03, 0.76 + i * 0.03);
  for (let i = 0; i < 4; i++) add(box(0.88, 0.68, 0.03, mat(C.wood), -1.4 + i * 0.94, 2.0, -1.72, g), [0, 0, 1.2], 0.8 + i * 0.025, 0.86 + i * 0.025);
  const mon = box(0.5, 0.32, 0.03, mat(0x1b1f25, { roughness: 0.3 }), 0.6, 1.33, -0.1, g);
  return { cam: [4.6, 3.4, 5.6], look: [0, 0.9, -0.2], update(t) {
    parts.forEach(o => { const { home, from, a, b } = o.userData, k = eo(rng(t, a, b)); o.visible = k > 0.001; o.position.set(home.x + from[0] * (1 - k), home.y + from[1] * (1 - k), home.z + from[2] * (1 - k)); });
    show(mon, eb(rng(t, 0.9, 0.95)));
  } };
}

function door(root) {
  const g = new Group(); root.add(g);
  box(9, 0.14, 6, mat(0xc9ced4), 0, -0.07, 0.6, g);
  box(9, 0.02, 3, mat(C.floor), 0, 0.011, -1.5, g);
  box(9, 2.9, 0.12, mat(C.paint), 0, 1.45, -3, g);
  const glassM = mat(C.glass, { transparent: true, opacity: 0.32, roughness: 0.1, metalness: 0.2 });
  for (let i = -4; i <= 4; i++) if (Math.abs(i) > 1) { box(0.06, 2.8, 0.08, mat(C.frame), i * 1.0 + (i > 0 ? -0.5 : 0.5), 1.4, 0, g); }
  box(9, 0.08, 0.1, mat(C.frame), 0, 2.84, 0, g); box(9, 0.06, 0.1, mat(C.frame), 0, 0.03, 0, g);
  box(2.9, 2.76, 0.02, glassM, -2.95, 1.42, 0, g); box(2.9, 2.76, 0.02, glassM, 2.95, 1.42, 0, g);
  const dl = box(1.0, 2.7, 0.03, glassM, -0.5, 1.37, 0.03, g), dr = box(1.0, 2.7, 0.03, glassM, 0.5, 1.37, 0.03, g);
  const hl = box(0.04, 0.6, 0.06, mat(0x9aa4ae, { metalness: 0.8 }), -0.06, 1.2, 0.07, g), hr = box(0.04, 0.6, 0.06, mat(0x9aa4ae, { metalness: 0.8 }), 0.06, 1.2, 0.07, g);
  box(9.2, 0.7, 0.3, mat(0xe9edf1), 0, 3.25, 0.05, g);
  const signM = mat(C.navy, { emissive: 0x2f8bff, emissiveIntensity: 0 }), sign = box(3.2, 0.42, 0.06, signM, 0, 3.25, 0.23, g);
  box(2.4, 1.05, 0.7, mat(C.wood), 0.4, 0.53, -2.1, g); box(2.5, 0.05, 0.8, mat(0xf7f7f5), 0.4, 1.08, -2.1, g);
  const lampM = mat(0xffffff, { emissive: 0xfff3d6, emissiveIntensity: 0 }); const lamps = [];
  for (let i = 0; i < 3; i++) lamps.push(box(0.9, 0.03, 0.9, lampM, -2.6 + i * 2.6, 2.86, -1.5, g));
  box(0.9, 1.15, 0.04, mat(0xffffff), -3, 1.75, -2.96, g); box(1.0, 1.25, 0.02, mat(0x2b2f36), -3, 1.75, -2.975, g);
  const checks = []; for (let i = 0; i < 6; i++) { const c = new Group(); c.position.set(-3.9 + (i % 3) * 0.62, 2.3 - Math.floor(i / 3) * 0.62, 0.08); box(0.44, 0.44, 0.03, mat(C.ok, { emissive: C.ok, emissiveIntensity: 0.35 }), 0, 0, 0, c); box(0.22, 0.06, 0.02, mat(0xffffff), -0.06, -0.05, 0.02, c).rotation.z = -0.8; box(0.3, 0.06, 0.02, mat(0xffffff), 0.06, 0.02, 0.02, c).rotation.z = 0.9; g.add(c); checks.push(c); }
  const key = new Group(); const km = mat(0xf2c14e, { metalness: 0.25, roughness: 0.35, emissive: 0x6b4a00, emissiveIntensity: 0.4 });
  box(0.34, 0.34, 0.05, km, 0, 0, 0, key); box(0.6, 0.08, 0.05, km, 0.45, 0, 0, key); box(0.06, 0.14, 0.05, km, 0.62, -0.08, 0, key); box(0.06, 0.1, 0.05, km, 0.5, -0.07, 0, key);
  const tag = box(0.36, 0.5, 0.02, mat(C.navy), -0.35, -0.12, 0, key); tag.rotation.z = 0.35; g.add(key);
  return { cam: [3.2, 2.2, 9.4], look: [-0.3, 1.6, -0.6], update(t, now) {
    checks.forEach((c, i) => { const k = eb(rng(t, 0.06 + i * 0.07, 0.12 + i * 0.07)); c.visible = k > 0.001; c.scale.setScalar(Math.max(k, 0.001)); });
    const lk = rng(t, 0.5, 0.58); lampM.emissiveIntensity = 1.4 * lk;
    signM.emissiveIntensity = 1.6 * rng(t, 0.56, 0.64); signM.color.setHex(C.navy).lerp(new signM.color.constructor(0x2f8bff), rng(t, 0.56, 0.64) * 0.5);
    const kk = eo(rng(t, 0.62, 0.74)); key.visible = kk > 0.001; key.position.set(1.6 - 1.6 * kk + 0.2, 1.3 + 0.8 * (1 - kk), 1.6); key.rotation.set(0, (1 - kk) * 3 + Math.sin(now / 900) * 0.15, (1 - kk) * 0.6);
    const ok = eo(rng(t, 0.76, 0.9)); dl.position.x = -0.5 - 0.95 * ok; dr.position.x = 0.5 + 0.95 * ok; hl.position.x = -0.06 - 0.95 * ok; hr.position.x = 0.06 + 0.95 * ok;
  } };
}

const KINDS = { wall, desk, door };
export function mountConMini(canvas, kind) {
  const r = new Renderer({ canvas, antialias: true, alpha: true });
  r.setPixelRatio(Math.min(devicePixelRatio, 1.5)); r.outputColorSpace = SRGB; r.toneMapping = ACES; r.toneMappingExposure = 1.05;
  const scene = new Scene(), cam = new PerspCam(32, 1, 0.1, 100);
  scene.add(new HemiLight(0xffffff, 0xcfd6de, 1.6)); const sun = new DirLight(0xffffff, 1.5); sun.position.set(5, 9, 6); scene.add(sun);
  const s = (KINDS[kind] || wall)(scene); cam.position.set(...s.cam); cam.lookAt(...s.look);
  const dur = 8000, hold = 2200;
  const size = () => { const w = canvas.clientWidth || 600, h = canvas.clientHeight || 400; r.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); };
  let raf = 0, on = false; const t0 = performance.now();
  const draw = (t, now) => { s.update(t, now); r.render(scene, cam); };
  const tick = now => { const k = ((now - t0) % (dur + hold)) / dur; draw(Math.min(k, 1), now); if (on) raf = requestAnimationFrame(tick); };
  size(); addEventListener('resize', size);
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) { draw(1, 0); return { still: () => (draw(1, 0), canvas.toDataURL('image/webp', 0.85)) }; }
  const io = new IntersectionObserver(e => { const v = e[0].isIntersecting; if (v && !on) { on = true; raf = requestAnimationFrame(tick); } else if (!v) { on = false; cancelAnimationFrame(raf); } });
  io.observe(canvas);
  return { at: t => draw(t, 0), still: (t = 1) => { draw(t, 0); return canvas.toDataURL('image/png'); } };
}
