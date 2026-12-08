// CSA Z8000 page hero (Sandy 9 Dec 4:13 AM IST: the whole-clinic plan was too big to read while scrolling).
// One room, close up: Treatment 1 of a Medico Medical clinic and Pharmacy in Vancouver, sized from its construction
// drawing (4.35 m x 2.72 m). It opens on the finished, furnished room with its parts named, then each chapter puts one
// CSA Z8000 point in focus: the room on the drawing, speech-private walls, the hand-hygiene sink, supply and return air,
// the door and clear floor, plumbing and mechanical behind the finishes, commissioning.
// Same API as con-build / lab-suite, driven by con-scroll.js (data-mod="z8k").
import { W as Renderer, l as SRGB, o as ACES, P as PCFSoft, S as Scene, p as PerspCam, H as HemiLight, D as DirLight,
  d as StdMat, G as Group, V as Vec3, M as Mesh, B as BoxGeo, b as PlaneGeo, g as BasicMat, k as CanvasTex, h as SphereGeo,
  u as InstMesh, v as Obj3D, a as PMREM, C as CylGeo } from './three.module.BIpL_u75.js';
import { R as RoomEnv } from './RoomEnvironment.DTAE0OLq.js';

const cl = t => Math.min(Math.max(t, 0), 1), rng = (t, a, b) => cl((t - a) / (b - a)), eo = t => 1 - (1 - t) ** 3, ss = t => t * t * (3 - 2 * t);
const lerp = (a, b, t) => a + (b - a) * t, fr = x => x - Math.floor(x), rnd = i => fr(Math.sin(i * 127.1 + 311.7) * 43758.5453);
export const PH = { hero: [0, 0.04], ch: [[0.04, 0.16], [0.16, 0.28], [0.28, 0.4], [0.4, 0.52], [0.52, 0.64], [0.64, 0.76], [0.76, 0.88]], get real() { return innerWidth < 768 ? null : [0.9, 0.98]; } }; // phones end on the live room: the wide render is too small on a tall screen
const chp = (p, i) => rng(p, PH.ch[i][0], PH.ch[i][1]);
const RX = 2.175, RZ = 1.36, H = 2.7, T = 0.13; // room half-width, half-depth (from the drawing), ceiling, wall thickness
const SINK = [-1.45, 0.92, -1.06], DIFF = [-0.35, H, 0.25], RET = [1.35, H, -0.75], DOOR = [RX, 0.25, 1.25]; // door in the right wall, z 0.25..1.25
const TABLE = [0.75, -0.62];
// part names [text, x, y, z, chapter in focus, shown on the finished room]
const NAMES = [['Hand-hygiene sink', ...SINK, 2, 1], ['Exam table', TABLE[0], 1.0, TABLE[1], -1, 1], ['Supply air', DIFF[0], H + 0.05, DIFF[2], 3, 1],
  ['Return air', RET[0], H + 0.25, RET[2], 3, 0], ['Insulated wall', 1.2, 2.0, -RZ, 1, 0], ['Door', RX, 1.55, 0.75, 4, 1], ['Clear floor', 1.0, 0.1, 0.62, 4, 0],
  ['Water and drain', SINK[0] - 0.35, 0.5, -RZ - 0.1, 5, 0], ['Supply duct', DIFF[0], H + 0.75, DIFF[2] - 0.6, 5, 0]];
// camera per stop [target x, y, z, azimuth, polar, distance]: hero, then one per chapter
const CAMS = [[0.1, 1.0, -0.1, -38, 58, 10.5], [0, 0.4, 0, -10, 18, 11], [0.9, 1.3, -0.6, -22, 70, 10], [-1.2, 1.0, -0.6, -28, 64, 9.6],
  [0.4, 1.8, -0.1, -40, 72, 10.6], [0.2, 0.8, 0.3, -50, 52, 10.5], [-0.6, 1.4, -0.8, -48, 66, 10.2], [0.1, 1.1, -0.1, -36, 58, 10.5]];
const PF = [1.45, 1.2, 0.7, 0.58, 0.87, 0.69, 0.8, 1.45]; // phones: a little more room around the wide shots

const canvasTex = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new CanvasTex(c); t.colorSpace = SRGB; t.anisotropy = 8; return t; };
const pillTex = (txt, dot = '#1a73bb', bg = '#ffffff', fg = '#0b1a33') => { const m = document.createElement('canvas').getContext('2d'); m.font = '700 58px Inter, Arial, sans-serif'; const cw = Math.ceil(m.measureText(txt).width) + 140;
  return canvasTex(cw, 128, x => { x.fillStyle = bg; x.beginPath(); x.roundRect(4, 10, cw - 8, 108, 54); x.fill(); x.fillStyle = dot; x.beginPath(); x.arc(60, 64, 15, 0, 7); x.fill();
    x.fillStyle = fg; x.font = '700 58px Inter, Arial, sans-serif'; x.textBaseline = 'middle'; x.fillText(txt, 96, 68); }); };
const ringTex = col => canvasTex(256, 256, x => { x.strokeStyle = col; x.lineWidth = 12; x.beginPath(); x.arc(128, 128, 112, 0, 7); x.stroke(); });
const discTex = (fill, edge) => canvasTex(256, 256, x => { x.fillStyle = fill; x.beginPath(); x.arc(128, 128, 120, 0, 7); x.fill(); x.strokeStyle = edge; x.lineWidth = 6; x.setLineDash([18, 12]); x.beginPath(); x.arc(128, 128, 116, 0, 7); x.stroke(); });
const tickTex = () => canvasTex(128, 128, x => { x.fillStyle = '#17936a'; x.beginPath(); x.arc(64, 64, 60, 0, 7); x.fill(); x.strokeStyle = '#fff'; x.lineWidth = 12; x.lineCap = 'round'; x.beginPath(); x.moveTo(36, 66); x.lineTo(56, 86); x.lineTo(94, 44); x.stroke(); });
const grilleTex = slots => canvasTex(256, 256, x => { x.fillStyle = '#f7f9fb'; x.fillRect(0, 0, 256, 256); x.strokeStyle = '#9aa7b4'; x.lineWidth = 6; x.strokeRect(6, 6, 244, 244);
  if (slots) for (let i = 1; i < 4; i++) x.strokeRect(6 + i * 28, 6 + i * 28, 244 - i * 56, 244 - i * 56); else for (let i = 1; i < 12; i++) { x.beginPath(); x.moveTo(6, i * 21); x.lineTo(250, i * 21); x.stroke(); } });
// the drawing on the floor: room outline, door swing and the two dimensions
const planTex = () => canvasTex(1024, 640, (x, w, h) => { const s = 200, ox = (w - 2 * RX * s) / 2, oz = (h - 2 * RZ * s) / 2;
  x.clearRect(0, 0, w, h); x.strokeStyle = '#1a73bb'; x.lineWidth = 10; x.strokeRect(ox, oz, 2 * RX * s, 2 * RZ * s);
  x.lineWidth = 4; x.setLineDash([16, 10]); x.beginPath(); x.arc(ox + 2 * RX * s, oz + (RZ + 1.25) * s, 1.0 * s, Math.PI, Math.PI * 1.5); x.stroke(); x.setLineDash([]);
  x.fillStyle = '#1a73bb'; x.font = '700 44px Inter, Arial, sans-serif'; x.textAlign = 'center'; x.fillText('4.35 m', w / 2, oz - 18); x.save(); x.translate(ox - 22, h / 2); x.rotate(-Math.PI / 2); x.fillText('2.72 m', 0, 0); x.restore(); });

export function createBuild(canvas) {
  const r = new Renderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
  r.setPixelRatio(Math.min(devicePixelRatio, 1.75)); r.outputColorSpace = SRGB; r.toneMapping = ACES; r.shadowMap.enabled = true; r.shadowMap.type = PCFSoft;
  const scene = new Scene(); const pm = new PMREM(r); scene.environment = pm.fromScene(new RoomEnv(), 0.04).texture; scene.environmentIntensity = 0.6; pm.dispose();
  const cam = new PerspCam(30, 1, 0.5, 120);
  scene.add(new HemiLight(0xeef4fb, 0x1b2733, 0.9));
  const sun = new DirLight(0xffffff, 2.0); sun.position.set(-6, 12, 8); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -5, right: 5, top: 5, bottom: -5, near: 1, far: 30 }); sun.shadow.bias = -3e-4; sun.shadow.normalBias = 0.02; sun.shadow.radius = 3; scene.add(sun);
  const mat = (c, o = {}) => new StdMat({ color: c, roughness: 0.65, metalness: 0, ...o });
  const M = { slab: mat(0x1c2a3c), floor: mat(0xe6ebef, { roughness: 0.5 }), wall: mat(0xf4f6f3, { roughness: 0.55 }), cap: mat(0x1d3048), lam: mat(0xf7f8f9, { roughness: 0.35 }),
    oak: mat(0xd8c3a5, { roughness: 0.55 }), top: mat(0xe9e6e1, { roughness: 0.3 }), steel: mat(0xd5dce3, { metalness: 0.8, roughness: 0.25 }), seat: mat(0x5b7fa6, { roughness: 0.7 }),
    dark: mat(0x27303a, { roughness: 0.45 }), stud: mat(0xb9c3cc, { metalness: 0.7, roughness: 0.35 }), batt: mat(0xf2d27a, { roughness: 0.95 }), board: mat(0xf4f6f8, { roughness: 0.6 }),
    duct: mat(0x9fb3c4, { metalness: 0.6, roughness: 0.35 }), water: mat(0x2f7fd6, { emissive: 0x2f8fff, emissiveIntensity: 0.8 }), drain: mat(0x56616d), door: mat(0x2f6fb3, { roughness: 0.45 }) };
  const root = new Group(); scene.add(root);
  const add = (o, p = root) => { p.add(o); return o; };
  const box = (w, h, d, m, x, y, z, p = root) => { const o = add(new Mesh(new BoxGeo(w, h, d), m), p); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; return o; };
  // slab and floor
  box(2 * RX + 1.2, 0.12, 2 * RZ + 1.2, M.slab, 0, -0.07, 0).castShadow = false;
  const floor = box(2 * RX, 0.02, 2 * RZ, M.floor, 0, 0, 0);
  const plan = add(new Mesh(new PlaneGeo(2 * RX * 1024 / (2 * RX * 200), 640 / 200), new BasicMat({ map: planTex(), transparent: true, opacity: 0, depthWrite: false })));
  plan.rotation.x = -Math.PI / 2; plan.position.y = 0.025; plan.renderOrder = 3;
  // walls: back (with a section that opens into its layers) and right (with the door) stand full height; left and front are cut low so the room reads
  const walls = new Group(); root.add(walls);
  const LX = 0.35; // the back wall right of here is built from its layers
  box(LX + RX + T, H, T, M.wall, (-RX - T + LX) / 2, H / 2, -RZ - T / 2, walls);
  const lay = new Group(); walls.add(lay); const LW = RX + T - LX, LC = (LX + RX + T) / 2;
  const layers = [box(LW, H, 0.016, M.board, LC, H / 2, -RZ - 0.008, lay), box(LW, H, 0.07, M.batt, LC, H / 2, -RZ - T / 2, lay), box(LW, H, 0.016, M.board, LC, H / 2, -RZ - T + 0.008, lay)];
  layers.forEach((o, i) => { o.userData.z = o.position.z; o.userData.i = i; });
  const studs = new Group(); lay.add(studs); for (let x = LX + 0.2; x < RX + T; x += 0.406) box(0.04, H, 0.09, M.stud, x, H / 2, -RZ - T / 2, studs);
  box(T, H, 2 * RZ - 1.25 + T + 0.25, M.wall, RX + T / 2, H / 2, (-RZ - T + 0.25) / 2, walls);
  box(T, H - 2.15, 1.0, M.wall, RX + T / 2, (H + 2.15) / 2, 0.75, walls); box(T, H, RZ - 1.25 + T, M.wall, RX + T / 2, H / 2, (1.25 + RZ + T) / 2, walls);
  const LOW = 1.05; box(T, LOW, 2 * RZ + 2 * T, M.wall, -RX - T / 2, LOW / 2, 0, walls); box(2 * RX, LOW, T, M.wall, 0, LOW / 2, RZ + T / 2, walls);
  const capM = new BasicMat({ color: 0x1d3048 }); [[T, 2 * RZ + 2 * T, -RX - T / 2, 0], [2 * RX, T, 0, RZ + T / 2]].forEach(([w, d, x, z]) => { const c = add(new Mesh(new PlaneGeo(w, d), capM), walls); c.rotation.x = -Math.PI / 2; c.position.set(x, LOW + 0.002, z); });
  // door: leaf hinged at the front end of the opening
  const hinge = add(new Group(), walls); hinge.position.set(RX - 0.02, 0, 1.25); const leaf = box(0.045, 2.1, 1.0, M.door, 0, 1.05, -0.5, hinge); box(0.03, 0.03, 0.16, M.steel, -0.05, 1.05, -0.88, hinge);
  // casework on the back wall, the sink in it, uppers, soap and towels
  const cw = new Group(); root.add(cw);
  box(2.4, 0.86, 0.6, M.lam, -0.95, 0.45, -RZ + 0.3, cw); box(2.44, 0.04, 0.63, M.top, -0.95, 0.9, -RZ + 0.31, cw);
  for (let i = 0; i < 4; i++) box(0.56, 0.78, 0.01, M.oak, -1.85 + i * 0.6, 0.45, -RZ + 0.605, cw);
  box(2.4, 0.7, 0.35, M.lam, -0.95, 1.85, -RZ + 0.175, cw); for (let i = 0; i < 4; i++) box(0.56, 0.64, 0.01, M.oak, -1.85 + i * 0.6, 1.85, -RZ + 0.355, cw);
  box(0.5, 0.03, 0.38, M.dark, SINK[0], 0.905, SINK[2], cw); // basin
  const tap = add(new Mesh(new CylGeo(0.018, 0.018, 0.3, 12), M.steel), cw); tap.position.set(SINK[0], 1.06, SINK[2] - 0.17);
  const spout = add(new Mesh(new CylGeo(0.014, 0.014, 0.16, 12), M.steel), cw); spout.rotation.x = Math.PI / 2; spout.position.set(SINK[0], 1.2, SINK[2] - 0.1);
  box(0.12, 0.2, 0.08, M.lam, SINK[0] + 0.42, 1.3, -RZ + 0.04, cw); box(0.3, 0.36, 0.1, M.lam, SINK[0] - 0.55, 1.3, -RZ + 0.05, cw);
  // exam table, stool, chair, wall monitor
  const ft = new Group(); root.add(ft);
  box(1.6, 0.55, 0.5, M.lam, TABLE[0], 0.3, TABLE[1], ft); box(1.8, 0.1, 0.62, M.seat, TABLE[0], 0.62, TABLE[1], ft);
  const back = box(0.62, 0.1, 0.62, M.seat, TABLE[0] - 0.75, 0.78, TABLE[1], ft); back.rotation.z = -0.55;
  const stool = add(new Mesh(new CylGeo(0.2, 0.2, 0.08, 20), M.dark), ft); stool.position.set(-0.4, 0.55, -0.1); const sp = add(new Mesh(new CylGeo(0.03, 0.03, 0.5, 8), M.steel), ft); sp.position.set(-0.4, 0.27, -0.1);
  box(0.5, 0.06, 0.5, M.seat, -1.5, 0.46, 0.7, ft); box(0.5, 0.5, 0.06, M.seat, -1.5, 0.72, 0.95, ft); for (const [dx, dz] of [[-0.2, -0.2], [0.2, -0.2], [-0.2, 0.2], [0.2, 0.2]]) box(0.03, 0.44, 0.03, M.steel, -1.5 + dx, 0.22, 0.7 + dz, ft);
  box(0.6, 0.38, 0.04, M.dark, 1.6, 1.55, -RZ + 0.03, ft);
  // ceiling diffuser and return grille (the ceiling itself is left off so the room stays open)
  const air = new Group(); root.add(air);
  const diff = add(new Mesh(new PlaneGeo(0.6, 0.6), new BasicMat({ map: grilleTex(true), side: 2 })), air); diff.rotation.x = Math.PI / 2; diff.position.set(...DIFF);
  const ret = add(new Mesh(new PlaneGeo(0.6, 0.6), new BasicMat({ map: grilleTex(false), side: 2 })), air); ret.rotation.x = Math.PI / 2; ret.position.set(...RET);
  const frameM = new BasicMat({ color: 0x9aa7b4 }); [[DIFF], [RET]].forEach(([q]) => { const f = box(0.66, 0.04, 0.66, frameM, q[0], q[1] + 0.02, q[2], air); f.castShadow = false; });
  // services: supply duct over the diffuser, water and drain in the wall to the sink
  const svc = new Group(); root.add(svc);
  const duct = box(0.36, 0.3, 2.6, M.duct, DIFF[0], H + 0.55, DIFF[2] - 1.1, svc); box(0.4, 0.4, 0.4, M.duct, DIFF[0], H + 0.25, DIFF[2], svc);
  const pipes = [[M.water, SINK[0] - 0.1, 0.03], [M.water, SINK[0] + 0.1, 0.03], [M.drain, SINK[0], 0.05]].map(([m, x, rad], i) => { const o = add(new Mesh(new CylGeo(rad, rad, i < 2 ? 3.2 : 0.75, 12), m), svc); o.position.set(x, i < 2 ? 1.0 + 0.6 : 0.37, -RZ - T / 2); return o; });
  // focus helpers: sink ring, clear floor disc, door swing, sound rings, ticks
  const sprite = (tex, s, x, y, z, flat) => { const o = add(new Mesh(new PlaneGeo(s, s), new BasicMat({ map: tex, transparent: true, opacity: 0, depthWrite: false }))); o.position.set(x, y, z); if (flat) o.rotation.x = -Math.PI / 2; o.renderOrder = 6; return o; };
  const rings = [0, 1, 2].map(() => sprite(ringTex('#2fb38a'), 0.7, SINK[0], SINK[1] + 0.05, SINK[2], true));
  const disc = sprite(discTex('rgba(47,179,138,0.28)', '#2fb38a'), 1.4, 1.05, 0.03, 0.62, true);
  const waves = [0, 1, 2].map(i => { const o = sprite(ringTex('#7cc0f0'), 1, TABLE[0] - 0.2, 1.1, -0.4); o.userData.i = i; return o; });
  const tick = tickTex(); const ticks = [[SINK[0], 1.35, SINK[2]], [DIFF[0], H - 0.25, DIFF[2]], [RX - 0.1, 2.3, 0.75], [1.2, 1.6, -RZ + 0.05], [TABLE[0], 1.05, TABLE[1]]]
    .map(([x, y, z], i) => ({ o: sprite(tick, 0.32, x, y, z), t: i * 0.12 }));
  // air: supply puffs fall from the diffuser and drift to the return grille
  const N = 260, dummy = new Obj3D(), pts = add(new InstMesh(new SphereGeo(0.035, 8, 6), new BasicMat({ color: 0x6fc3ff, transparent: true, opacity: 0.9, depthWrite: false }), N));
  pts.renderOrder = 5; const seeds = Array.from({ length: N }, (_, i) => [rnd(i), rnd(i + 99) * 2 - 1, rnd(i + 7) * 2 - 1]);
  // names
  const names = NAMES.map(([t, x, y, z, ch, show]) => { const tex = pillTex(t, ch === 3 ? '#4fb0ff' : '#1a73bb'); const o = add(new Mesh(new PlaneGeo(0.42 * tex.image.width / 128, 0.42), new BasicMat({ map: tex, transparent: true, opacity: 0, depthWrite: false, depthTest: false })));
    o.position.set(x, y + 0.32, z); o.renderOrder = 9; return { o, ch, show }; });

  let VW = 1, VH = 1, zoom = 1, P = 0, Tm = 0, T0 = performance.now(), raf = 0, vis = true, C = [0, 0, 0, 0, 0, 0, 0], D = 10;
  const look = new Vec3(), tmp = new Vec3();
  const io = new IntersectionObserver(e => { vis = e[0].isIntersecting; loop(); }); io.observe(canvas);
  function motion() {
    const c = C, t = Tm, ap = Math.max(rng(c[3], 0.1, 0.3) * (1 - rng(c[3], 0.92, 1)), 0); pts.visible = ap > 0.01; pts.material.opacity = 0.85 * ap;
    if (pts.visible) seeds.forEach(([s, a, b], i) => { const f = fr(t * 0.22 + s), x0 = DIFF[0] + a * 0.25, z0 = DIFF[2] + b * 0.25;
      let x, y, z; if (f < 0.45) { const k = f / 0.45; x = x0 + a * 1.3 * k; z = z0 + b * 1.1 * k; y = H - 0.05 - k * 1.5; }
      else { const k = (f - 0.45) / 0.55; x = lerp(x0 + a * 1.3, RET[0] + a * 0.2, ss(k)); z = lerp(z0 + b * 1.1, RET[2] + b * 0.2, ss(k)); y = H - 1.55 + ss(k) * 1.5; }
      dummy.position.set(x, y, z); dummy.scale.setScalar(1 - 0.5 * Math.abs(f - 0.5)); dummy.updateMatrix(); pts.setMatrixAt(i, dummy.matrix); });
    pts.instanceMatrix.needsUpdate = true;
    const hh = rng(c[2], 0.2, 0.4) * (1 - rng(c[2], 0.92, 1)); rings.forEach((o, i) => { const f = fr(t * 0.8 + i / 3); o.scale.setScalar(0.4 + f * 1.2); o.material.opacity = hh * (1 - f); o.visible = hh > 0.01; });
    const sw = rng(c[1], 0.45, 0.6) * (1 - rng(c[1], 0.92, 1)); waves.forEach(o => { const f = fr(t * 0.6 + o.userData.i / 3); o.scale.setScalar(0.3 + f * 1.9); o.material.opacity = sw * (1 - f) * 0.9; o.visible = sw > 0.01; o.quaternion.copy(cam.quaternion); });
    const ws = rng(c[5], 0.2, 0.45) * (1 - rng(c[5], 0.92, 1)); pipes.forEach((o, i) => { if (i < 2) o.material.emissiveIntensity = 0.5 + 0.5 * ws * (0.5 + 0.5 * Math.sin(t * 4 + i)); });
  }
  function set(p) {
    P = p; C = [0, 1, 2, 3, 4, 5, 6].map(i => chp(p, i)); const c = C, asp = Math.max(1, 1.2 / (VW / VH)), phone = VW < 768;
    let [tx, ty, tz, az, po, di] = CAMS[0], pf = PF[0];
    for (let i = 0; i < 7; i++) { const k = ss(rng(p, PH.ch[i][0] - 0.035, PH.ch[i][0] + 0.03)), q = CAMS[i + 1]; tx = lerp(tx, q[0], k); ty = lerp(ty, q[1], k); tz = lerp(tz, q[2], k); az = lerp(az, q[3], k); po = lerp(po, q[4], k); di = lerp(di, q[5], k); pf = lerp(pf, PF[i + 1], k); }
    az += 3 * Math.sin(p * Math.PI * 2); look.set(tx, ty, tz); D = di * asp * zoom * (phone ? pf : 1);
    const A = az * Math.PI / 180, PO = po * Math.PI / 180; cam.position.set(tx + Math.sin(PO) * Math.sin(A) * D, ty + Math.cos(PO) * D, tz + Math.sin(PO) * Math.cos(A) * D); cam.lookAt(look);
    // chapter 0: the walls and furniture go down to the drawing, then stand back up on it
    const down = eo(rng(c[0], 0.08, 0.35)) * (1 - eo(rng(c[0], 0.62, 0.95))), wh = 1 - down * 0.985;
    walls.scale.y = wh; [cw, ft, air].forEach(g => { g.visible = wh > 0.25; g.scale.y = Math.max(wh, 0.01); }); air.position.y = 0;
    plan.material.opacity = Math.max(down, 0.0); plan.visible = down > 0.01;
    // chapter 1: the back wall opens into board, insulation and studs
    const ex = eo(rng(c[1], 0.05, 0.35)) * (1 - eo(rng(c[1], 0.85, 1)));
    layers.forEach(o => { o.position.z = o.userData.z + (o.userData.i - 1) * 0.55 * ex; o.position.y = H / 2 + ex * 0.15; }); studs.position.set(0, ex * 0.15, 0);
    // chapter 4: the door swings open, the clear floor shows
    const dr = Math.max(eo(rng(c[4], 0.1, 0.4)) * (1 - eo(rng(c[4], 0.85, 1))), 0); hinge.rotation.y = -dr * 1.35;
    disc.material.opacity = rng(c[4], 0.25, 0.45) * (1 - rng(c[4], 0.9, 1)); disc.visible = disc.material.opacity > 0.01;
    // chapter 5: services show through, the finishes fade back
    const sv = eo(rng(c[5], 0.05, 0.3)) * (1 - eo(rng(c[5], 0.88, 1))); svc.visible = sv > 0.01; svc.position.y = (1 - sv) * 0.6; duct.scale.z = Math.max(sv, 0.01);
    [M.wall, M.board].forEach(m => { m.transparent = sv > 0.01; m.opacity = 1 - 0.65 * sv; m.depthWrite = sv < 0.5; });
    // labels: all on the finished room, the chapter's own in focus
    const FIN = 1 - ss(rng(p, 0.02, 0.07)), anyF = Math.max(...c.map(x => rng(x, 0, 0.15) * (1 - rng(x, 0.92, 1)))), ls = D / zoom / asp / 11 * (phone ? 1.35 : 0.78);
    names.forEach(({ o, ch, show }) => { const f = ch >= 0 ? rng(c[ch], 0.1, 0.3) * (1 - rng(c[ch], 0.92, 1)) : 0, base = (show ? 1 : 0) * Math.max(FIN, rng(c[6], 0.4, 0.7));
      o.material.opacity = Math.max(anyF > 0.3 ? 0 : base, f) * Math.max(wh, ch === 0 ? 1 : 0); o.visible = o.material.opacity > 0.01; o.quaternion.copy(cam.quaternion); o.scale.setScalar(ls); });
    ticks.forEach(({ o, t }) => { const v = eo(rng(c[6], 0.1 + t, 0.25 + t)) * (1 - rng(c[6], 0.95, 1) * 0); o.material.opacity = v; o.visible = v > 0.01; o.quaternion.copy(cam.quaternion); o.scale.setScalar(Math.max(v, 1e-3) * Math.max(1, ls * 0.8)); });
    motion(); loop();
  }
  function loop() { cancelAnimationFrame(raf); if (!(vis && P > 0.04 && P < 0.9)) return; raf = requestAnimationFrame(now => { Tm = (now - T0) / 1000; motion(); r.render(scene, cam); loop(); }); }
  function render() { r.render(scene, cam); }
  function resize(w, h, off = 0, offY = 0) { VW = w; VH = h; r.setSize(w, h, false); cam.aspect = w / h; off || offY ? cam.setViewOffset(w, h, -off, offY, w, h) : cam.clearViewOffset(); cam.updateProjectionMatrix(); }
  function project(x, y, z) { tmp.set(x, y, z).project(cam); return { x: (tmp.x + 1) / 2 * VW, y: (1 - tmp.y) / 2 * VH, front: tmp.z < 1 }; }
  function still(p, w, h, z = 0.85, t = 1.3) { const keep = [VW, VH], kt = Tm; r.setPixelRatio(1); resize(w, h); zoom = z; Tm = t; set(p); render(); zoom = 1; Tm = kt; const u = canvas.toDataURL('image/png'); r.setPixelRatio(Math.min(devicePixelRatio, 1.75)); resize(...keep); return u; }
  function frame(p, w, h, _cv, t = 0) { const keep = [VW, VH], kt = Tm; r.setPixelRatio(1); r.setClearColor(0x040d1c, 1); resize(w, h); Tm = t; set(p); render(); Tm = kt; const u = canvas.toDataURL('image/jpeg', 0.92); r.setClearColor(0x000000, 0); r.setPixelRatio(Math.min(devicePixelRatio, 1.75)); resize(...keep); return u; }
  function dispose() { cancelAnimationFrame(raf); io.disconnect(); scene.traverse(o => { o.geometry?.dispose(); const m = o.material; (Array.isArray(m) ? m : m ? [m] : []).forEach(x => { x.map?.dispose(); x.dispose(); }); }); scene.environment?.dispose(); r.dispose(); }
  return { frame, set, render, resize, project, still, dispose, setZoom: z => { zoom = z; } };
}
