// 3D pressure model of the Coastal Care clean room pod.
// Geometry and set pressures from Mecart C-3753 sheet M150 (pressure diagram), traced in drawing pixels.
import * as THREE from '/medico-website/vendor/three-0.170.0.module.min.js';

const PX = 20.8, CX = 721.5, CY = 615.5;          // drawing px per foot, pod centre
const X = (px) => (px - CX) / PX, Z = (py) => (py - CY) / PX;
const PARTS = [                                      // [room, x1, y1, x2, y2]
  ['6', 178, 403, 362, 830], ['6', 362, 612, 510, 830], ['7', 362, 403, 510, 612],
  ['3', 515, 403, 843, 614], ['2', 515, 619, 843, 830], ['1', 848, 403, 1053, 830],
  ['5', 1058, 403, 1262, 614], ['4', 1058, 619, 1262, 830],
];
const PA = { 1: 5, 2: 12.5, 3: 20, 4: -7.5, 5: -15, 6: 5, 7: -7.5 };
const NAME = { 1: 'Garbing', 2: 'Non-haz anteroom', 3: 'Non-haz clean room', 4: 'Haz anteroom', 5: 'Haz clean room', 6: 'Non-haz non-sterile', 7: 'Haz non-sterile' };
const TAG_AT = { 6: [262, 716] };
// air transfers on M150: [from, to, srcPx, edgePx, dstPx]
const FLOWS = [
  ['6', 'out', [227, 470], [227, 400], [227, 330]],
  ['6', '7', [436, 700], [436, 612], [436, 520]],
  ['3', '2', [795, 530], [795, 616], [795, 705]],
  ['2', '1', [770, 790], [845, 790], [925, 790]],
  ['1', 'out', [950, 470], [950, 400], [950, 330]],
  ['1', '4', [975, 790], [1055, 790], [1140, 790]],
  ['4', '5', [1160, 705], [1160, 616], [1160, 530]],
];
const WH = 4.6, GAP = 0.2;                          // cutaway wall height (ft)
// doors between rooms and to the corridor: [px, py, 'h' wall runs along x | 'v' wall runs along y]
const DOORS = [[436, 612, 'h'], [795, 616, 'h'], [845, 790, 'v'], [1055, 790, 'v'], [1160, 616, 'h'], [950, 830, 'h'], [270, 830, 'h']];

const C = (h) => new THREE.Color(h);
function colour(pa) {
  if (pa > 0) return C('#bcdcf5').lerp(C('#1a73bb'), Math.min(1, (pa - 5) / 15) * 0.9 + 0.1);
  return C('#f3c98a').lerp(C('#e39a3a'), Math.min(1, (-pa - 7.5) / 7.5));
}
const ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
function radial(c0, c1) {
  const c = document.createElement('canvas'); c.width = c.height = 128;
  const g = c.getContext('2d'); const r = g.createRadialGradient(64, 64, 2, 64, 64, 64);
  r.addColorStop(0, c0); r.addColorStop(1, c1); g.fillStyle = r; g.fillRect(0, 0, 128, 128);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

// the one-way route: who is in which room at each step, and the path they walk
const LIT = [['1'], ['1', '2', '3'], ['1', '4', '5']];
const PATHS = [
  [[950, 905], [950, 760]],
  [[950, 905], [950, 760], [848, 760], [770, 760], [760, 700], [760, 616], [700, 560], [700, 470]],
  [[950, 905], [950, 760], [1058, 760], [1150, 760], [1160, 700], [1160, 616], [1160, 470]],
];
const along = (pts, t) => { const L = pts.slice(1).map((p, i) => Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1])), T = L.reduce((a, b) => a + b, 0); let d = Math.max(0, Math.min(1, t)) * T;
  for (let i = 0; i < L.length; i++) { if (d <= L[i] || i === L.length - 1) { const k = L[i] ? Math.min(1, d / L[i]) : 0; return [pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k]; } d -= L[i]; } return pts[0]; };

export async function start(stage, { reduced = false, onPick = () => {}, mode = 'press' } = {}) {
  const ROUTE = mode === 'route';
  const canvas = stage.querySelector('canvas');
  const tagsEl = stage.querySelector('.lx-tags, .lx-rtags');
  let renderer;
  try { renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true }); } catch (e) { return null; }
  renderer.setPixelRatio(Math.min(2, devicePixelRatio || 1));
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(26, 1, 1, 2000);
  // lit from inside: a dim cool sky outside, warm light in every room
  scene.add(new THREE.HemisphereLight(0x9cc0ea, 0x0c1a2e, 0.55));
  const sun = new THREE.DirectionalLight(0xcfe2ff, 1.1);
  sun.position.set(-28, 60, 30); sun.castShadow = true;
  Object.assign(sun.shadow.camera, { left: -40, right: 40, top: 30, bottom: -30, near: 1, far: 160 });
  sun.shadow.mapSize.set(2048, 2048); sun.shadow.radius = 5; sun.shadow.bias = -0.0005;
  scene.add(sun);

  const mat = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.6, metalness: 0, ...o });
  const M = {
    slab: mat('#071325'), rim: mat('#1a73bb', { emissive: '#1a73bb', emissiveIntensity: 1.8 }),
    shell: mat('#0c2b4f', { roughness: 0.45 }), cap: mat('#0c4379'),
    panel: mat('#f4efe4', { emissive: '#ffdba6', emissiveIntensity: 0.3 }), cove: mat('#b9c6d3'),
    steel: mat('#d5dce3', { metalness: 0.7, roughness: 0.3, emissive: '#d5dce3', emissiveIntensity: 0.12 }),
    top: mat('#f6f7f8', { roughness: 0.25, emissive: '#fff2dc', emissiveIntensity: 0.3 }),
    white: mat('#ffffff', { emissive: '#fff2dc', emissiveIntensity: 0.3 }), dark: mat('#1d2a3a'),
    lit: mat('#ffffff', { emissive: '#e6f4ff', emissiveIntensity: 1.5 }), amber: mat('#e39a3a', { emissive: '#e39a3a', emissiveIntensity: 0.25 }),
    blue: mat('#1a73bb', { emissive: '#1a73bb', emissiveIntensity: 0.25 }), garb: mat('#8fc3ea', { roughness: 0.9 }),
    glass: new THREE.MeshStandardMaterial({ color: '#bfe2fb', roughness: 0.05, transparent: true, opacity: 0.35, depthWrite: false }),
    door: mat('#e6ecf2', { emissive: '#fff2dc', emissiveIntensity: 0.2 }), ok: mat('#17936a', { emissive: '#17d38f', emissiveIntensity: 1.5 }),
    hepa: mat('#ffffff', { emissive: '#bfe2fb', emissiveIntensity: 1.2 }),
  };
  const box = (w, h, d, m, x, y, z, sh = true) => { const g = new THREE.BoxGeometry(w, h, d); g.translate(0, h / 2, 0); const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = sh; o.receiveShadow = true; scene.add(o); return o; };
  const cyl = (r, h, m, x, y, z) => { const g = new THREE.CylinderGeometry(r, r, h, 18); g.translate(0, h / 2, 0); const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = true; scene.add(o); return o; };

  const px1 = X(174), px2 = X(1268), pz1 = Z(398), pz2 = Z(834), MG = 3;
  box(px2 - px1 + 2 * MG, 0.8, pz2 - pz1 + 2 * MG, M.slab, (px1 + px2) / 2, -0.8, (pz1 + pz2) / 2, false);
  box(px2 - px1 + 2 * MG + 0.3, 0.1, pz2 - pz1 + 2 * MG + 0.3, M.rim, (px1 + px2) / 2, -0.86, (pz1 + pz2) / 2, false);
  { const sh = new THREE.Mesh(new THREE.PlaneGeometry(110, 60), new THREE.MeshBasicMaterial({ map: radial('rgba(0,0,0,0.65)', 'rgba(0,0,0,0)'), transparent: true, depthWrite: false })); sh.rotation.x = -Math.PI / 2; sh.position.set(1.5, -0.9, 1.5); scene.add(sh); }

  // floors: one per room part, warm vinyl that takes the room's pressure colour as you scroll
  const meshes = [], mats = {}, NEUTRAL = C('#e9e2d6');
  PARTS.forEach(([id, x1, y1, x2, y2]) => {
    const m = mats[id] || (mats[id] = mat(NEUTRAL.clone(), { roughness: 0.4, emissive: '#ffe2b8', emissiveIntensity: 0.12 }));
    const f = box(X(x2) - X(x1), 0.08, Z(y2) - Z(y1), m, (X(x1) + X(x2)) / 2, 0, (Z(y1) + Z(y2)) / 2, false);
    f.userData.id = id; meshes.push(f);
  });
  // walls: every room edge, with openings at the doors; outside faces are the navy pod shell
  const seen = new Set();
  const edges = [];
  PARTS.forEach(([id, x1, y1, x2, y2]) => [[x1, y1, x2, y1, 'h'], [x1, y2, x2, y2, 'h'], [x1, y1, x1, y2, 'v'], [x2, y1, x2, y2, 'v']].forEach((e) => {
    if (id === '6' && e[4] === 'v' && e[0] === 362 && y1 === 612) return;            // inside the L-shaped room
    if (id === '6' && e[4] === 'v' && e[0] === 362 && y1 === 403 && false) return;
    const k = e.join(','); if (seen.has(k)) return; seen.add(k); edges.push(e);
  }));
  // room 6 is L-shaped: its first part's right edge is only a wall beside room 7 (y 403 to 612)
  const wall = (a, b, c, d, dir) => {
    const outer = (dir === 'h' && (b <= 404 || b >= 829)) || (dir === 'v' && (a <= 179 || a >= 1261));
    const len = dir === 'h' ? X(c) - X(a) : Z(d) - Z(b); if (len < 0.2) return;
    const t = outer ? 0.45 : 0.25, m = outer ? M.shell : M.panel;
    const w = dir === 'h' ? len + t : t, dp = dir === 'h' ? t : len + t;
    const x = dir === 'h' ? (X(a) + X(c)) / 2 : X(a), z = dir === 'h' ? Z(b) : (Z(b) + Z(d)) / 2;
    const hh = dir === 'h' && b >= 829 ? 1.5 : WH;                                     // the wall nearest you is cut low
    box(w, hh, dp, m, x, 0, z); box(w + 0.06, 0.12, dp + 0.06, M.cap, x, hh, z, false);
    if (!outer) box(w + 0.1, 0.3, dp + 0.1, M.cove, x, 0.08, z, false);
  };
  edges.forEach(([a, b, c, d, dir]) => {
    if (dir === 'v' && a === 362 && b === 403 && d === 830) d = 612;                    // see note above
    const cuts = DOORS.filter(([dx, dy, dd]) => dd === dir && (dir === 'h' ? Math.abs(dy - b) < 7 && dx > a && dx < c : Math.abs(dx - a) < 7 && dy > b && dy < d)).map((q) => (dir === 'h' ? q[0] : q[1])).sort((p, q) => p - q);
    let s0 = dir === 'h' ? a : b; const end = dir === 'h' ? c : d, HALF = 31;
    cuts.forEach((q) => { dir === 'h' ? wall(s0, b, q - HALF, b, dir) : wall(a, s0, a, q - HALF, dir); s0 = q + HALF; });
    dir === 'h' ? wall(s0, b, end, b, dir) : wall(a, s0, a, end, dir);
  });
  // door leaves held open, with a vision panel and a green interlock light
  DOORS.forEach(([dx, dy, dir]) => {
    const g = new THREE.Group(); g.position.set(X(dx - (dir === 'h' ? 31 : 0)), 0, Z(dy - (dir === 'v' ? 31 : 0))); g.rotation.y = dir === 'h' ? 0.95 : -Math.PI / 2 + 0.95;
    const leaf = new THREE.Mesh(new THREE.BoxGeometry(2.8, 4.2, 0.12), M.door); leaf.position.set(1.4, 2.1, 0); leaf.castShadow = true;
    const vis = new THREE.Mesh(new THREE.BoxGeometry(1.1, 1.5, 0.14), M.glass); vis.position.set(1.5, 2.9, 0);
    const pull = new THREE.Mesh(new THREE.BoxGeometry(0.08, 1.1, 0.3), M.steel); pull.position.set(2.5, 2.2, 0); const kick = new THREE.Mesh(new THREE.BoxGeometry(2.7, 0.7, 0.15), M.steel); kick.position.set(1.4, 0.45, 0);
    g.add(leaf, vis, pull, kick); scene.add(g);
    // pressure monitor on the wall beside each door
    { const ox = dir === 'h' ? 46 : 0, oz = dir === 'v' ? 46 : 0; box(dir === 'h' ? 0.6 : 0.5, 0.6, dir === 'h' ? 0.5 : 0.6, M.white, X(dx + ox), 3.1, Z(dy + oz), false); box(dir === 'h' ? 0.34 : 0.62, 0.3, dir === 'h' ? 0.62 : 0.34, M.blue, X(dx + ox), 3.25, Z(dy + oz), false); }
    box(0.3, 0.2, 0.3, M.ok, X(dx), WH + 0.12, Z(dy), false);
  });

  // equipment. hood: steel base, lit work zone, glass sash, blower box
  const hood = (x, z, w, ry, hz) => { const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry;
    const add = (bw, bh, bd, m, bx, by, bz) => { const geo = new THREE.BoxGeometry(bw, bh, bd); geo.translate(0, bh / 2, 0); const o = new THREE.Mesh(geo, m); o.position.set(bx, by, bz); o.castShadow = true; g.add(o); };
    add(w, 2.9, 2.5, M.steel, 0, 0, 0); add(w, 0.12, 2.5, M.top, 0, 2.9, 0); add(0.2, 2.6, 2.5, M.white, -w / 2 + 0.1, 3, 0); add(0.2, 2.6, 2.5, M.white, w / 2 - 0.1, 3, 0);
    add(w, 0.15, 2.5, M.lit, 0, 5.5, 0); add(w, 1.2, 2.5, hz ? M.amber : M.white, 0, 5.65, 0); add(w - 0.4, 2.0, 0.08, M.glass, 0, 3.4, 1.2);
    add(w, 0.34, 0.06, M.dark, 0, 6.2, 1.26); add(0.14, 0.14, 0.08, M.ok, w / 2 - 0.5, 6.3, 1.27); add(0.5, 0.2, 0.08, M.lit, -w / 2 + 0.7, 6.27, 1.27);
    add(0.04, 2.6, 0.03, M.dark, 0, 0.15, 1.26); add(0.06, 0.7, 0.08, M.top, -0.2, 1.3, 1.28); add(0.06, 0.7, 0.08, M.top, 0.2, 1.3, 1.28); add(w, 0.3, 0.06, M.dark, 0, 0, 1.24);
    add(w - 0.8, 0.06, 0.06, M.steel, 0, 5.1, -0.5); add(0.5, 0.9, 0.08, M.glass, w * 0.25, 4.2, -0.5); add(0.4, 0.7, 0.08, M.glass, -w * 0.2, 4.4, -0.5);
    [-0.3, -0.12, 0.08, 0.3].forEach((k, i) => add(0.2, 0.3 + (i % 2) * 0.15, 0.2, hz ? M.amber : i % 2 ? M.blue : M.white, k * w, 3.02, 0.1)); add(0.9, 0.05, 0.6, M.garb, 0, 3.02, 0.6);
    scene.add(g); return g; };
  const bench = (x, z, w, d, m = M.steel) => { box(w, 2.9, d, m, x, 0, z); box(w + 0.1, 0.12, d + 0.1, M.top, x, 2.9, z); };
  const stool = (x, z) => { cyl(0.6, 0.18, M.dark, x, 1.9, z); cyl(0.09, 1.9, M.steel, x, 0, z); cyl(0.7, 0.08, M.steel, x, 0, z); };
  const cart = (x, z) => { [0.5, 1.6, 2.7].forEach((y) => box(2.2, 0.1, 1.4, M.steel, x, y, z)); [[-1, -0.6], [1, -0.6], [-1, 0.6], [1, 0.6]].forEach(([a, b]) => { box(0.1, 2.8, 0.1, M.steel, x + a, 0, z + b); cyl(0.14, 0.14, M.dark, x + a, -0.02, z + b); }); box(1.7, 0.45, 1.0, M.garb, x, 0.6, z, false); box(0.8, 0.4, 0.9, M.white, x - 0.5, 1.7, z, false); box(0.7, 0.3, 0.7, M.blue, x + 0.5, 1.7, z, false); box(2.0, 0.08, 0.08, M.steel, x, 3.1, z - 0.7, false); };
  // 3 non-hazardous clean room, 5 hazardous clean room: hoods against the back wall
  hood(X(620), Z(425), 6, 0, false); stool(X(620), Z(500)); hood(X(760), Z(425), 4.5, 0, false); cart(X(560), Z(570));
  hood(X(1130), Z(425), 6, 0, true); stool(X(1130), Z(500)); cart(X(1225), Z(570)); box(1.4, 2.2, 1.4, M.amber, X(1235), 0, Z(440));
  // 2 and 4 anterooms: staging bench, cart, pass-through into the clean room
  bench(X(600), Z(805), 7, 2.2); cart(X(730), Z(680)); box(2, 2, 0.9, M.steel, X(640), 3, Z(616));
  bench(X(1215), Z(730), 2.2, 7); cart(X(1110), Z(790)); box(2, 2, 0.9, M.steel, X(1215), 3, Z(616));
  // 1 garbing: hand-wash sink, garb shelving, bench across the clean line
  bench(X(900), Z(425), 4, 2.2); box(1.4, 0.2, 1.2, M.dark, X(900), 3.0, Z(425)); box(0.12, 1, 0.12, M.steel, X(900), 3.0, Z(410));
  box(1.6, 6, 5, M.white, X(1035), 0, Z(520)); [1.6, 3.2, 4.6].forEach((y) => box(1.3, 0.8, 4.4, M.garb, X(1032), y, Z(520), false));
  box(7, 1.5, 1.4, M.dark, X(950), 0, Z(640)); box(8.6, 0.03, 0.3, mat('#d6453b'), X(950), 0.09, Z(690), false);
  // 6 non-sterile room: long benches, a powder hood, shelving with stock, a fridge
  bench(X(200), Z(600), 2.2, 16, M.white); hood(X(265), Z(425), 5, 0, false); stool(X(265), Z(500)); bench(X(435), Z(808), 6, 2.2, M.white); stool(X(435), Z(740));
  box(2.4, 6.2, 2.3, M.white, X(335), 0, Z(425)); cart(X(300), Z(700));
  for (let i = 0; i < 8; i++) cyl(0.18, 0.55, i % 3 ? M.white : M.amber, X(190), 3.05, Z(480 + i * 34));
  // 7 hazardous non-sterile room: containment hood and bench
  hood(X(436), Z(425), 5, 0, true); stool(X(436), Z(500)); bench(X(385), Z(575), 2, 2.2, M.white);
  // warm light in every room, HEPA filters over the clean rooms
  const lamps = [];
  Object.keys(PA).forEach((id) => { const p = PARTS.find((q) => q[0] === id); const cx = X((p[1] + p[3]) / 2), cz = Z((p[2] + p[4]) / 2);
    const l = new THREE.PointLight(0xffd9a0, 22, 24, 1.6); l.position.set(cx, WH + 1.5, cz); scene.add(l); lamps.push(l);
    const pool = new THREE.Mesh(new THREE.PlaneGeometry(10, 10), new THREE.MeshBasicMaterial({ map: radial('rgba(255,226,170,0.35)', 'rgba(255,226,170,0)'), transparent: true, depthWrite: false })); pool.rotation.x = -Math.PI / 2; pool.position.set(cx, 0.1, cz); scene.add(pool); });
  [[600, 520], [760, 540], [680, 725], [1130, 520], [1160, 725]].forEach(([x, y]) => box(2.4, 0.15, 2.4, M.hepa, X(x), WH - 0.1, Z(y), false));

  // ---- detail pass: what sits on the benches, low-wall air returns, garbing fittings, fridge, hazardous waste
  // scale with a draft shield, capsule tray and screen in the non-sterile room
  box(0.9, 0.3, 0.9, M.dark, X(205), 3.02, Z(770)); box(0.8, 0.9, 0.8, M.glass, X(205), 3.3, Z(770), false); box(1.3, 0.25, 0.9, M.white, X(400), 3.02, Z(808)); box(1.4, 1.0, 0.1, M.dark, X(470), 3.3, Z(822)); box(1.2, 0.05, 0.4, M.dark, X(470), 3.02, Z(800), false);
  // bins on the staging benches: blue on the non-hazardous side, amber on the hazardous side
  [545, 600, 655].forEach((x, i) => box(1.1, 0.6, 1.2, i === 1 ? M.white : M.blue, X(x), 3.02, Z(805), false)); [680, 730, 780].forEach((y, i) => box(1.2, 0.6, 1.1, i === 1 ? M.white : M.amber, X(1215), 3.02, Z(y), false));
  // pass-through doors and interlock light
  [640, 1215].forEach((x) => { box(1.7, 1.7, 0.08, M.glass, X(x), 3.15, Z(616) + 0.48, false); box(1.7, 1.7, 0.08, M.glass, X(x), 3.15, Z(616) - 0.48, false); box(0.2, 0.2, 0.2, M.ok, X(x) + 0.75, 5.05, Z(616) + 0.4, false); });
  // low-wall air returns
  const grille = (x, z) => { box(0.1, 1.3, 2.2, M.steel, x, 0.5, z, false); [0.75, 1.05, 1.35].forEach((y) => box(0.12, 0.06, 2.0, M.dark, x, y, z, false)); };
  grille(X(515) + 0.16, Z(520)); grille(X(515) + 0.16, Z(735)); grille(X(1262) - 0.27, Z(520)); grille(X(178) + 0.27, Z(780));
  // garbing: mirror and dispensers over the sink, gooseneck tap, tacky mat at the way in, bin, shoe covers under the bench
  box(2.4, 1.8, 0.06, M.glass, X(900), 3.6, Z(403) + 0.27, false); [-1.7, 1.7].forEach((k) => box(0.5, 0.8, 0.3, M.white, X(900) + k, 3.7, Z(403) + 0.35, false)); box(0.1, 0.1, 0.6, M.steel, X(900), 4.0, Z(414), false);
  box(2.8, 0.03, 1.8, M.blue, X(950), 0.09, Z(795), false); cyl(0.5, 1.5, M.steel, X(870), 0, Z(560)); [-2, 0, 2].forEach((k) => box(1.2, 0.5, 0.9, M.garb, X(950) + k, 1.52, Z(640), false));
  // fridge: door split, handles, temperature display
  box(0.04, 6.0, 0.04, M.dark, X(335), 0.1, Z(425) + 1.16, false); [-0.2, 0.2].forEach((k) => box(0.07, 1.5, 0.1, M.steel, X(335) + k, 2.6, Z(425) + 1.2, false)); box(0.6, 0.25, 0.04, M.lit, X(335) - 0.7, 5.6, Z(425) + 1.16, false);
  // hazardous side: eyewash and a waste bin
  cyl(0.06, 3.0, M.steel, X(1080), 0, Z(590)); cyl(0.4, 0.12, M.amber, X(1080), 3.0, Z(590)); cyl(0.55, 1.6, M.amber, X(1085), 0, Z(660)); cyl(0.58, 0.1, M.dark, X(1085), 1.6, Z(660));
  // stool backs
  [[620, 500], [1130, 500], [265, 500], [436, 500], [435, 740]].forEach(([x, y]) => box(1.0, 0.9, 0.12, M.dark, X(x), 2.3, Z(y) + 0.55, false));

  // route mode: rooms you are not in yet stay dark; a marker walks the path
  const shades = {}, walkers = [];
  if (ROUTE) {
    PARTS.forEach(([id, x1, y1, x2, y2]) => { const m = shades[id] || (shades[id] = new THREE.MeshBasicMaterial({ color: '#04101f', transparent: true, opacity: 0.64, depthWrite: false }));
      const o = new THREE.Mesh(new THREE.PlaneGeometry(X(x2) - X(x1), Z(y2) - Z(y1)), m); o.rotation.x = -Math.PI / 2; o.position.set((X(x1) + X(x2)) / 2, WH + 0.3, (Z(y1) + Z(y2)) / 2); o.renderOrder = 5; scene.add(o); });
    for (let i = 0; i < 7; i++) { const o = new THREE.Mesh(new THREE.SphereGeometry(i ? 0.42 - i * 0.04 : 0.7, 16, 12), new THREE.MeshBasicMaterial({ color: i ? '#7cc0f0' : '#ffffff', transparent: true, opacity: i ? 0.8 - i * 0.1 : 1, depthTest: false })); o.renderOrder = 8; scene.add(o); walkers.push(o); }
  }
  let beat = 0, bt = 0;
  let ext = null;                                   // scroll progress when the section is pinned (0..1)
  const cl = (v) => Math.max(0, Math.min(1, v));
  const lit = {}; Object.keys(PA).forEach((id) => { lit[id] = 0; });
  const on = (id) => (ROUTE ? lit[id] : ext === null ? 1 : ease(cl(PA[id] > 0 ? ext * 3.2 : ext * 3 - 1.05)));
  const top = (id) => (id === 'out' ? 0 : WH);

  // tags
  const tags = {};
  Object.keys(PA).forEach((id) => {
    const t = document.createElement('div');
    t.className = 'lx-tag' + (PA[id] < 0 ? ' neg' : '');
    const v = (PA[id] > 0 ? '+' : '−') + Math.abs(PA[id]);
    t.innerHTML = `<b>${v} Pa</b><span>${NAME[id]}</span>`;
    tagsEl.appendChild(t);
    const p = PARTS.find((q) => q[0] === id);
    const at = TAG_AT[id] || [(p[1] + p[3]) / 2, (p[2] + p[4]) / 2];
    tags[id] = { id, el: t, x: X(at[0]), z: Z(at[1]) };
  });

  // air moving through the doors and grilles, from higher pressure to lower
  const PER = 9;
  const pos = new Float32Array(FLOWS.length * PER * 3);
  const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const pts = new THREE.Points(pg, new THREE.PointsMaterial({ size: 1.3, map: radial('rgba(255,255,255,1)', 'rgba(255,255,255,0)'), color: '#7cc0f0', transparent: true, depthWrite: false, opacity: 0 }));
  scene.add(pts);
  const phase = FLOWS.map(() => Array.from({ length: PER }, (_, i) => i / PER));
  const v3 = new THREE.Vector3();
  function flowPoint(f, t, out) {
    const [, , s, m, d] = f;
    const P0 = [X(s[0]), 2.2, Z(s[1])], P1 = [X(m[0]), 2.6, Z(m[1])], P2 = [X(d[0]), 2.2, Z(d[1])];
    const u = 1 - t;
    for (let k = 0; k < 3; k++) out[k] = u * u * P0[k] + 2 * u * t * P1[k] + t * t * P2[k];
  }

  // camera pose
  const target = new THREE.Vector3(0, 1, 0);
  let fit = 80, theta1 = -0.3, phi1 = 0.56, offX = 0, offY = 0;
  const corners = [];
  [px1 - MG, px2 + MG].forEach((x) => [-0.8, 9].forEach((y) => [pz1 - MG, pz2 + MG].forEach((z) => corners.push(new THREE.Vector3(x, y, z)))));
  function place(theta, phi, d) {
    camera.position.set(target.x + d * Math.sin(phi) * Math.sin(theta), target.y + d * Math.cos(phi), target.z + d * Math.sin(phi) * Math.cos(theta));
    camera.lookAt(target);
  }
  function resize() {
    const w = stage.clientWidth, h = stage.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix();
    const narrow = w / h < 1.15; theta1 = narrow ? Math.PI / 2 + 0.25 : -0.3; phi1 = narrow ? 0.6 : 0.56;
    camera.clearViewOffset();
    const bx = () => { let x0 = 9, x1 = -9, y0 = 9, y1 = -9; camera.updateMatrixWorld();
      corners.forEach((c) => { v3.copy(c).project(camera); x0 = Math.min(x0, v3.x); x1 = Math.max(x1, v3.x); y0 = Math.min(y0, v3.y); y1 = Math.max(y1, v3.y); });
      return { x0, x1, y0, y1 }; };
    for (let d = 30; d < 400; d += 1) {
      place(theta1, phi1, d); const b = bx();
      if (b.x1 - b.x0 < 1.86 && b.y1 - b.y0 < 1.72) { fit = d; offX = ((b.x0 + b.x1) / 2) * w / 2; offY = -((b.y0 + b.y1) / 2) * h / 2; break; }
    }
    camera.setViewOffset(w, h, offX, offY, w, h);
  }
  resize();
  new ResizeObserver(resize).observe(stage);

  let visible = false, sel = null, dTheta = 0;
  const ray = new THREE.Raycaster(), ndc = new THREE.Vector2();
  function pick(ev) {
    const r = canvas.getBoundingClientRect();
    ndc.set(((ev.clientX - r.left) / r.width) * 2 - 1, -((ev.clientY - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(ndc, camera);
    const hit = ray.intersectObjects(meshes, false)[0];
    return hit ? hit.object.userData.id : null;
  }
  // no drag (site rule): tap picks a room, and the model turns as the page scrolls past it
  canvas.addEventListener('pointermove', (ev) => { if (ev.pointerType !== 'mouse') return; canvas.style.cursor = pick(ev) ? 'pointer' : 'default'; });
  canvas.addEventListener('click', (ev) => { const id = pick(ev); if (id) onPick(id); });
  const scrollTurn = () => {
    if (reduced || ext !== null) return;
    const r = stage.getBoundingClientRect(), vh = innerHeight;
    dTheta = (Math.max(0, Math.min(1, (vh - r.top) / (vh + r.height))) - 0.5) * 0.9;
    if (visible) loop();
  };
  addEventListener('scroll', scrollTurn, { passive: true });
  scrollTurn();

  function select(id) { sel = id; Object.entries(tags).forEach(([k, t]) => t.el.classList.toggle('on', k === id)); }

  new IntersectionObserver((es) => { visible = es[0].isIntersecting; if (visible) loop(); }, { threshold: [0, 0.35] }).observe(stage);
  stage.classList.add('is-3d');

  let raf = 0, last = performance.now();
  const tmpC = new THREE.Color();
  function frame(now) {
    raf = 0;
    const dt = Math.min(0.05, (now - last) / 1000); last = now;
    const sway = reduced ? 0 : Math.sin(now / 2200) * 0.035;
    place(theta1 + dTheta + sway, phi1, fit);
    if (ROUTE) {
      Object.keys(lit).forEach((id) => { const want = LIT[beat].includes(id) ? 1 : 0; lit[id] += (want - lit[id]) * Math.min(1, dt * 6); if (shades[id]) shades[id].opacity = 0.64 * (1 - lit[id]); });
      walkers.forEach((o, i) => { const [wx, wy] = along(PATHS[beat], bt * 1.25 - i * 0.035); o.position.set(X(wx), 2.4, Z(wy)); o.visible = bt * 1.25 - i * 0.035 > 0; });
    }
    // floors take their pressure colour room by room: positive rooms first, then the hazardous side
    let any = 0;
    Object.entries(mats).forEach(([id, m]) => { const k = on(id); any = Math.max(any, k);
      m.color.copy(NEUTRAL).lerp(tmpC.copy(colour(PA[id])), 0.92 * k); m.emissive.set(sel === id ? '#7cc0f0' : '#ffe2b8'); m.emissiveIntensity = sel === id ? 0.45 : 0.12; });
    pts.material.opacity = reduced || ROUTE ? 0 : 0.95 * any;
    if (!reduced && !ROUTE && any > 0.05) {
      let n = 0; const o = [0, 0, 0];
      FLOWS.forEach((f, i) => phase[i].forEach((p, j) => {
        phase[i][j] = (p + dt * 0.28) % 1;
        const lit = f[0] === 'out' ? 1 : on(f[0]) * (f[1] === 'out' ? 1 : on(f[1]));
        if (lit > 0.5) flowPoint(f, phase[i][j], o); else o[0] = o[1] = o[2] = 9999;
        pos[n++] = o[0]; pos[n++] = o[1]; pos[n++] = o[2];
      }));
      pg.attributes.position.needsUpdate = true;
    }
    renderer.render(scene, camera);
    // tags: every room is named from the start; its pressure lights up as the scroll reaches it
    const w = stage.clientWidth, h = stage.clientHeight;
    const L = Object.entries(tags).map(([id, t]) => {
      v3.set(t.x, top(id) + 1.2, t.z).project(camera);
      return { t, x: ((v3.x + 1) / 2) * w, y: ((1 - v3.y) / 2) * h, w: t.el.offsetWidth || 60, h: (t.el.firstChild.offsetHeight || 24) + 2 };
    });
    for (let it = 0; it < 24; it++) {               // push overlapping tags apart
      for (let i = 0; i < L.length; i++) for (let j = i + 1; j < L.length; j++) {
        const a = L[i], b = L[j];
        const ox = (a.w + b.w) / 2 - Math.abs(a.x - b.x), oy = (a.h + b.h) / 2 - Math.abs(a.y - b.y);
        if (ox > 0 && oy > 0) { const d = oy / 2 + 2, s = a.y <= b.y ? 1 : -1; a.y -= d * s; b.y += d * s; }
      }
    }
    L.forEach((l) => { l.t.el.style.transform = `translate(${l.x}px, ${l.y}px) translate(-50%, -100%)`; });
    if (visible && !document.hidden && !reduced) loop();
  }
  function loop() { if (!raf) { last = performance.now(); raf = requestAnimationFrame(frame); } }
  document.addEventListener('visibilitychange', () => { if (!document.hidden && visible) loop(); });
  loop();
  return {
    select: (id) => { select(id); loop(); },
    scrub: (p) => { if (ROUTE) { const q = cl(p) * 3 * 0.999; beat = Math.min(2, Math.floor(q)); bt = reduced ? 1 : q - beat; dTheta = reduced ? 0 : (p - 0.5) * 0.3;
        Object.entries(tags).forEach(([k, t]) => t.el.classList.toggle('on', LIT[beat].includes(k))); loop(); return; }
      ext = reduced ? 1 : p; dTheta = reduced ? 0 : (p - 0.5) * 0.45;
      Object.entries(tags).forEach(([k, t]) => t.el.classList.toggle('dim', ext < (PA[k] > 0 ? 0.12 : 0.55))); loop(); },
  };
}
