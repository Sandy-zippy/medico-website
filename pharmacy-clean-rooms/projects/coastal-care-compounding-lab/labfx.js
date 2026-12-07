// Coastal Care Compounding Lab: two more 3D scenes.
// 1. route(): the pod plan in 3D, with a walker taking each path from the garbing room.
// 2. building(): the section through the unit in 3D, lifting out each part of our scope.
// Plan geometry from Mecart C-3753 sheet M150 (drawing px); section geometry from our section drawing (cut.svg).
import * as THREE from '/medico-website/vendor/three-0.170.0.module.min.js';

const ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
const C = (h) => new THREE.Color(h);
const v3 = new THREE.Vector3();

function glowTex() {
  const c = document.createElement('canvas'); c.width = c.height = 64;
  const g = c.getContext('2d'); const r = g.createRadialGradient(32, 32, 0, 32, 32, 32);
  r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.3, 'rgba(255,255,255,.9)'); r.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = r; g.fillRect(0, 0, 64, 64);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

// shared stage: renderer, lights, camera fit, drag-to-turn, visibility-driven loop
function makeStage(stage, { reduced, corners, view }) {
  const canvas = stage.querySelector('canvas');
  let renderer;
  try { renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true }); } catch (e) { return null; }
  renderer.setPixelRatio(Math.min(2, devicePixelRatio || 1));
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(26, 1, 1, 3000);
  scene.add(new THREE.HemisphereLight(0xffffff, 0xb8c8d8, 1.8));
  const sun = new THREE.DirectionalLight(0xffffff, 2.2);
  sun.position.set(-30, 70, 40); sun.castShadow = true;
  Object.assign(sun.shadow.camera, { left: -45, right: 45, top: 40, bottom: -40, near: 1, far: 200 });
  sun.shadow.mapSize.set(2048, 2048); sun.shadow.radius = 4; sun.shadow.bias = -0.0005;
  scene.add(sun);

  const s = { renderer, scene, camera, canvas, fit: 80, theta: 0, phi: 1, target: new THREE.Vector3(), dTheta: 0, dPhi: 0, drag: null, narrow: false };
  s.place = (theta, phi, d, tg = s.target) => {
    camera.position.set(tg.x + d * Math.sin(phi) * Math.sin(theta), tg.y + d * Math.cos(phi), tg.z + d * Math.sin(phi) * Math.cos(theta));
    camera.lookAt(tg);
  };
  s.resize = () => {
    const w = stage.clientWidth, h = stage.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix();
    s.narrow = w / h < 1.15; const v = view(s.narrow); s.theta = v.theta; s.phi = v.phi; s.target.copy(v.target);
    camera.clearViewOffset();
    let ox = 0, oy = 0;
    for (let d = 20; d < 600; d += 1) {
      s.place(s.theta, s.phi, d); camera.updateMatrixWorld();
      let x0 = 9, x1 = -9, y0 = 9, y1 = -9;
      corners.forEach((c) => { v3.copy(c).project(camera); x0 = Math.min(x0, v3.x); x1 = Math.max(x1, v3.x); y0 = Math.min(y0, v3.y); y1 = Math.max(y1, v3.y); });
      if (x1 - x0 < 1.9 && y1 - y0 < 1.8) { s.fit = d; ox = ((x0 + x1) / 2) * w / 2; oy = -((y0 + y1) / 2) * h / 2; break; }
    }
    camera.setViewOffset(w, h, ox, oy, w, h);
  };
  s.resize(); new ResizeObserver(s.resize).observe(stage);

  canvas.addEventListener('pointerdown', (ev) => { s.drag = { x: ev.clientX, y: ev.clientY, th: s.dTheta, ph: s.dPhi }; canvas.setPointerCapture(ev.pointerId); });
  canvas.addEventListener('pointermove', (ev) => {
    if (!s.drag) return;
    s.dTheta = Math.max(-0.8, Math.min(0.8, s.drag.th - (ev.clientX - s.drag.x) * 0.006));
    if (ev.pointerType === 'mouse') s.dPhi = Math.max(-0.35, Math.min(0.25, s.drag.ph - (ev.clientY - s.drag.y) * 0.004));
    canvas.style.cursor = 'grabbing'; s.kick();
  });
  const up = () => { s.drag = null; canvas.style.cursor = 'grab'; };
  canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up);
  canvas.style.cursor = 'grab';

  let raf = 0, last = performance.now(), visible = false;
  s.started = reduced;
  s.tick = () => {};
  const frame = (now) => {
    raf = 0; const dt = Math.min(0.05, (now - last) / 1000); last = now;
    const more = s.tick(now, dt);
    renderer.render(scene, camera);
    if (s.after) s.after();
    if (visible && !document.hidden && (more || !reduced || s.drag)) s.kick();
  };
  s.kick = () => { if (!raf) { last = performance.now(); raf = requestAnimationFrame(frame); } };
  new IntersectionObserver((es) => {
    visible = es[0].isIntersecting;
    if (visible && es[0].intersectionRatio >= 0.3) s.started = true;
    if (visible) s.kick();
  }, { threshold: [0, 0.3, 0.6] }).observe(stage);
  document.addEventListener('visibilitychange', () => { if (!document.hidden && visible) s.kick(); });
  stage.classList.add('is-3d');
  return s;
}

// HTML tags that follow 3D points
function tagger(stage, el) {
  return (list) => {
    const w = stage.clientWidth, h = stage.clientHeight;
    list.forEach(({ node, p, show }) => {
      v3.copy(p).project(stage._cam);
      node.style.transform = `translate(${((v3.x + 1) / 2) * w}px, ${((1 - v3.y) / 2) * h}px) translate(-50%, -100%)`;
      node.classList.toggle('on', !!show);
    });
  };
}

/* ---------------------------------------------------------------- route */
const PX = 20.8, CX = 721.5, CY = 615.5;
const X = (px) => (px - CX) / PX, Z = (py) => (py - CY) / PX;
const ROOMS = [
  ['6', 178, 403, 362, 830], ['6', 362, 612, 510, 830], ['7', 362, 403, 510, 612],
  ['3', 515, 403, 843, 614], ['2', 515, 619, 843, 830], ['1', 848, 403, 1053, 830],
  ['5', 1058, 403, 1262, 614], ['4', 1058, 619, 1262, 830],
];
const PA = { 1: 5, 2: 12.5, 3: 20, 4: -7.5, 5: -15, 6: 5, 7: -7.5 };
const RNAME = { 1: 'Garbing', 2: 'Anteroom', 3: 'Clean room', 4: 'Anteroom', 5: 'Clean room' };
const LIT = [['1'], ['1', '2', '3'], ['1', '4', '5']];
const PATHS = [
  [[950, 905], [950, 760]],
  [[950, 905], [950, 760], [848, 760], [770, 760], [760, 700], [760, 616], [700, 560], [700, 470]],
  [[950, 905], [950, 760], [1058, 760], [1150, 760], [1160, 700], [1160, 616], [1160, 470]],
];
function roomColour(id) {
  const pa = PA[id];
  if (id === '1') return C('#9cc3e6');
  if (pa > 0) return C('#7fb2de').lerp(C('#1a73bb'), (pa - 12.5) / 7.5);
  return C('#4c7aa6').lerp(C('#0c4379'), (-pa - 7.5) / 7.5);
}

export function route(stage, { reduced = false } = {}) {
  const corners = [];
  [X(170), X(1270)].forEach((x) => [0, 3].forEach((y) => [Z(395), Z(915)].forEach((z) => corners.push(new THREE.Vector3(x, y, z)))));
  const s = makeStage(stage, {
    reduced, corners,
    view: (narrow) => ({ theta: narrow ? Math.PI / 2 + 0.2 : -0.12, phi: narrow ? 0.55 : 0.78, target: new THREE.Vector3(X(720), 0.6, Z(650)) }),
  });
  if (!s) return null;
  const { scene } = s; stage._cam = s.camera;

  // floor plate
  const plate = new THREE.Mesh(new THREE.BoxGeometry(X(1272) - X(168), 0.4, Z(840) - Z(392)), new THREE.MeshStandardMaterial({ color: '#f4f7fa', roughness: 0.95 }));
  plate.position.set((X(1272) + X(168)) / 2, -0.2, (Z(840) + Z(392)) / 2); plate.receiveShadow = true; scene.add(plate);
  // rooms: floor tile + glassy low walls
  const WALL = 2.6;
  const tiles = [];
  const wallMat = new THREE.MeshStandardMaterial({ color: '#ffffff', transparent: true, opacity: 0.28, roughness: 0.2, depthWrite: false });
  const edgeMat = new THREE.LineBasicMaterial({ color: '#9fb3c8' });
  ROOMS.forEach(([id, x1, y1, x2, y2]) => {
    const w = X(x2) - X(x1) - 0.18, d = Z(y2) - Z(y1) - 0.18;
    const mat = new THREE.MeshStandardMaterial({ color: '#eef2f6', roughness: 0.7, emissive: '#000000' });
    const tile = new THREE.Mesh(new THREE.BoxGeometry(w, 0.16, d), mat);
    tile.position.set((X(x1) + X(x2)) / 2, 0.08, (Z(y1) + Z(y2)) / 2); tile.receiveShadow = true; tile.userData.id = id;
    scene.add(tile); tiles.push(tile);
    const box = new THREE.BoxGeometry(w, WALL, d);
    const wall = new THREE.Mesh(box, wallMat); wall.position.set(tile.position.x, WALL / 2, tile.position.z); wall.castShadow = true; scene.add(wall);
    const ed = new THREE.LineSegments(new THREE.EdgesGeometry(box), edgeMat); ed.position.copy(wall.position); scene.add(ed);
  });
  // door into the pod
  const door = new THREE.Mesh(new THREE.BoxGeometry(X(985) - X(915), 0.2, 0.5), new THREE.MeshStandardMaterial({ color: '#1a73bb' }));
  door.position.set(X(950), 0.1, Z(836)); scene.add(door);

  // paths as tubes, drawn progressively
  const curves = PATHS.map((pts) => new THREE.CatmullRomCurve3(pts.map(([x, y]) => new THREE.Vector3(X(x), 0.55, Z(y))), false, 'catmullrom', 0.2));
  const tubes = curves.map((c, i) => {
    const g = new THREE.TubeGeometry(c, 160, 0.16, 10, false);
    const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: i === 2 ? '#0c4379' : '#1a73bb', emissive: i === 2 ? '#0c4379' : '#1a73bb', emissiveIntensity: 0.35 }));
    m.geometry.setDrawRange(0, 0); scene.add(m); return m;
  });
  const walker = new THREE.Mesh(new THREE.SphereGeometry(0.5, 24, 16), new THREE.MeshStandardMaterial({ color: '#ffffff', emissive: '#1a73bb', emissiveIntensity: 0.9 }));
  walker.castShadow = true; scene.add(walker);
  const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: '#5aa9ec', transparent: true, depthWrite: false, opacity: 0.85 }));
  halo.scale.set(3.4, 3.4, 1); scene.add(halo);

  // tags
  const tagsEl = stage.querySelector('.lx-rtags');
  const tags = Object.keys(RNAME).map((id) => {
    const r = ROOMS.find((q) => q[0] === id);
    const node = document.createElement('div');
    node.className = 'lx-tag' + (PA[id] < 0 ? ' neg' : '');
    node.innerHTML = `<b>${PA[id] > 0 ? '+' : '−'}${Math.abs(PA[id])} Pa</b><span>${RNAME[id]}</span>`;
    tagsEl.appendChild(node);
    return { id, node, p: new THREE.Vector3((X(r[1]) + X(r[3])) / 2, WALL + 0.3, (Z(r[2]) + Z(r[4])) / 2) };
  });
  const place = tagger(stage, tagsEl);

  let st = reduced ? 3 : 0, t0 = null, intro = reduced ? 1 : 0, i0 = null;
  const lit = new Set();
  s.tick = (now) => {
    if (s.started && intro < 1) { if (i0 === null) i0 = now; intro = Math.min(1, (now - i0) / 1800); }
    const k = ease(intro);
    const sway = reduced || s.drag ? 0 : Math.sin(now / 2600) * 0.05;
    s.place(s.theta * k + (1 - k) * (s.theta - 0.5) + s.dTheta + sway, 0.2 + (s.phi - 0.2) * k + s.dPhi, s.fit);
    // walker progress
    let p = 1;
    if (st < 3 && s.started) { if (t0 === null) t0 = now; p = Math.min(1, (now - t0) / 2600); }
    const pe = ease(p);
    tubes.forEach((m, i) => {
      const n = m.geometry.index ? m.geometry.index.count : m.geometry.attributes.position.count;
      const on = st === 3 ? 1 : i === st ? pe : (i === 0 && st > 0 ? 1 : 0);
      m.geometry.setDrawRange(0, Math.floor(n * on / 6) * 6);
    });
    const cur = st === 3 ? curves[1] : curves[st];
    cur.getPointAt(st === 3 ? 1 : pe, walker.position);
    walker.position.y = 0.55 + Math.abs(Math.sin(now / 160)) * 0.18 * (p < 1 ? 1 : 0);
    halo.position.copy(walker.position); halo.material.opacity = 0.55 + Math.sin(now / 300) * 0.25;
    walker.visible = halo.visible = st !== 3;
    // rooms light as the walker reaches them
    const want = st === 3 ? ['1', '2', '3', '4', '5'] : LIT[st].slice(0, 1 + Math.floor(pe * (LIT[st].length - 1) + 0.15));
    tiles.forEach((t) => {
      const on = want.includes(t.userData.id);
      const target = on ? roomColour(t.userData.id) : C('#eef2f6').lerp(roomColour(t.userData.id), PA[t.userData.id] && RNAME[t.userData.id] ? 0.18 : 0);
      t.material.color.lerp(target, 0.08);
      t.material.emissive.copy(on ? roomColour(t.userData.id) : C('#000000')); t.material.emissiveIntensity = on ? 0.18 : 0;
    });
    lit.clear(); want.forEach((x) => lit.add(x));
    return intro < 1 || p < 1;
  };
  s.after = () => place(tags.map((t) => ({ node: t.node, p: t.p, show: lit.has(t.id) })));
  s.kick();
  return { stage: (i) => { st = i; t0 = null; s.kick(); }, all: () => { st = 3; s.kick(); } };
}

/* ---------------------------------------------------------------- building */
// section px -> world: x right, y up, z depth (toward viewer)
const BX = (x) => (x - 600) / 20, BY = (y) => (492 - y) / 20;
const DEPTH = 26;

function box(group, x1, y1, x2, y2, z1, z2, mat, edge = true) {
  const w = BX(x2) - BX(x1), h = BY(y1) - BY(y2), d = z2 - z1;
  const g = new THREE.BoxGeometry(Math.abs(w), Math.abs(h), d);
  const m = new THREE.Mesh(g, mat);
  m.position.set((BX(x1) + BX(x2)) / 2, (BY(y1) + BY(y2)) / 2, (z1 + z2) / 2);
  m.castShadow = m.receiveShadow = true; group.add(m);
  if (edge) { const e = new THREE.LineSegments(new THREE.EdgesGeometry(g), group.userData.edge); e.position.copy(m.position); group.add(e); }
  return m;
}
function pipe(group, pts, r, mat, z = 0) {
  const c = new THREE.CatmullRomCurve3(pts.map(([x, y]) => new THREE.Vector3(BX(x), BY(y), z)), false, 'catmullrom', 0.01);
  const m = new THREE.Mesh(new THREE.TubeGeometry(c, 40, r, 12, false), mat); m.castShadow = true; group.add(m); return m;
}

export function building(stage, { reduced = false } = {}) {
  const corners = [];
  [BX(20), BX(1180)].forEach((x) => [BY(520), BY(40)].forEach((y) => [-DEPTH / 2, DEPTH / 2].forEach((z) => corners.push(new THREE.Vector3(x, y, z)))));
  const s = makeStage(stage, {
    reduced, corners,
    view: (narrow) => ({ theta: narrow ? 0.5 : 0.42, phi: narrow ? 1.1 : 1.12, target: new THREE.Vector3(0, BY(280), 0) }),
  });
  if (!s) return null;
  const { scene } = s; stage._cam = s.camera;

  const greyE = new THREE.LineBasicMaterial({ color: '#b8c6d4' });
  const blueE = new THREE.LineBasicMaterial({ color: '#ffffff', transparent: true, opacity: 0.6 });
  const shellMat = new THREE.MeshStandardMaterial({ color: '#e9eef3', roughness: 0.95 });
  const glass = new THREE.MeshStandardMaterial({ color: '#dfe8f1', transparent: true, opacity: 0.22, depthWrite: false });
  const podMat = new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: 0.5 });
  const greyMat = new THREE.MeshStandardMaterial({ color: '#cdd6df', roughness: 0.8 });

  // existing building (not ours): back wall, side walls cut low, roof as glass, mezzanine deck
  const bldg = new THREE.Group(); bldg.userData.edge = greyE; scene.add(bldg);
  box(bldg, 40, 100, 1160, 470, -DEPTH / 2 - 0.6, -DEPTH / 2, new THREE.MeshStandardMaterial({ color: '#f1f5f9', roughness: 1 }));
  box(bldg, 22, 100, 40, 470, -DEPTH / 2, DEPTH / 2, glass);
  box(bldg, 1160, 100, 1178, 470, -DEPTH / 2, DEPTH / 2, glass);
  box(bldg, 40, 92, 1160, 100, -DEPTH / 2, DEPTH / 2, glass);
  box(bldg, 780, 290, 1160, 302, -DEPTH / 2, DEPTH / 2, greyMat);
  const ground = new THREE.Mesh(new THREE.BoxGeometry(BX(1200) - BX(0), 0.4, DEPTH + 8), new THREE.MeshStandardMaterial({ color: '#f3f6f9' }));
  ground.position.set(0, BY(512), 0); ground.receiveShadow = true; scene.add(ground);

  // the pod and its air handler (supplied with the pod)
  const pod = new THREE.Group(); pod.userData.edge = greyE; scene.add(pod);
  const PZ = [-8, 8];
  box(pod, 110, 264, 700, 470, PZ[0], PZ[1], podMat);
  box(pod, 110, 250, 700, 264, PZ[0], PZ[1], podMat);
  box(pod, 850, 208, 1000, 290, -4, 4, podMat);
  pipe(pod, [[850, 228], [640, 228], [640, 250]], 0.35, podMat, -2);
  pipe(pod, [[640, 228], [400, 228], [400, 250]], 0.35, podMat, -2);

  // our scope, part by part
  const parts = {};
  const mk = (k) => {
    const g = new THREE.Group(); g.userData.edge = blueE; g.userData.part = k; scene.add(g);
    g.userData.mat = new THREE.MeshStandardMaterial({ color: '#8fb8de', roughness: 0.45, emissive: '#1a73bb', emissiveIntensity: 0, transparent: true, opacity: 1 });
    parts[k] = g; return g;
  };
  let g = mk('slab'); const sm = g.userData.mat;
  box(g, 40, 470, 1160, 492, -DEPTH / 2, DEPTH / 2, sm);
  box(g, 296, 492, 380, 512, -4, 4, sm);
  g = mk('structure'); const st = g.userData.mat;
  box(g, 780, 302, 1160, 312, -DEPTH / 2, DEPTH / 2, st);
  [796, 946, 1136].forEach((x) => [-9, 9].forEach((z) => { box(g, x, 312, x + 10, 470, z - 0.4, z + 0.4, st); box(g, x - 10, 492, x + 20, 508, z - 1, z + 1, st); }));
  g = mk('support'); const su = g.userData.mat;
  box(g, 976, 340, 1126, 470, 2, 12, su);
  box(g, 1068, 208, 1152, 290, 2, 12, su);
  box(g, 722, 380, 744, 420, 6, 7, su);
  g = mk('power'); const pw = g.userData.mat;
  box(g, 52, 300, 86, 350, -11, -9, pw);
  box(g, 52, 366, 92, 432, -11, -8, pw);
  g = mk('air'); const am = g.userData.mat;
  pipe(g, [[200, 250], [200, 100]], 0.45, am, 3);
  pipe(g, [[680, 250], [680, 100]], 0.45, am, 3);
  box(g, 178, 72, 222, 100, 1.4, 4.6, am);
  box(g, 658, 72, 702, 100, 1.4, 4.6, am);
  pipe(g, [[985, 208], [985, 75], [1012, 75]], 0.4, am, 0);
  g = mk('roof'); const rm = g.userData.mat;
  box(g, 440, 54, 560, 94, -4, 4, rm);
  box(g, 1060, 64, 1136, 94, -2, 2, rm);
  pipe(g, [[60, 124], [760, 124]], 0.14, rm, -5);
  [150, 260, 360, 600].forEach((x) => pipe(g, [[x, 124], [x, 248]], 0.08, rm, -5));

  // tags for the selected part
  const tagsEl = stage.querySelector('.lx-btags');
  const NAMES = { slab: 'Slab and drains', structure: 'New steel', support: 'Washrooms and staff room', power: 'Power', air: 'Exhaust and fresh air', roof: 'Rooftop unit and condenser' };
  const tags = Object.entries(parts).map(([k, grp]) => {
    const node = document.createElement('div'); node.className = 'lx-tag'; node.innerHTML = `<b>${NAMES[k]}</b>`;
    tagsEl.appendChild(node);
    const bb = new THREE.Box3().setFromObject(grp); const c = bb.getCenter(new THREE.Vector3());
    return { k, node, p: new THREE.Vector3(c.x, bb.max.y + 0.6, Math.min(bb.max.z, DEPTH / 2)), c };
  });
  const place = tagger(stage, tagsEl);

  // intro: parts drop into place one after another; then the selected part slides out toward you
  const order = ['slab', 'structure', 'power', 'support', 'air', 'roof'];
  let intro = reduced ? 1 : 0, i0 = null, sel = null;
  const pull = Object.fromEntries(order.map((k) => [k, 0]));
  const tg = new THREE.Vector3(); let zoomK = 0;
  s.tick = (now, dt) => {
    if (s.started && intro < 1) { if (i0 === null) i0 = now; intro = Math.min(1, (now - i0) / 2600); }
    order.forEach((k, i) => {
      const local = ease(Math.max(0, Math.min(1, intro * 1.6 - i * 0.12)));
      const grp = parts[k];
      pull[k] += ((sel === k ? 1 : 0) - pull[k]) * Math.min(1, dt * 6);
      grp.position.set(0, (1 - local) * 14 + pull[k] * 0.8, pull[k] * 5);
      const m = grp.userData.mat;
      m.opacity = (0.15 + 0.85 * local) * (sel && sel !== k ? 0.35 : 1);
      m.emissiveIntensity = sel === k ? 0.55 + Math.sin(now / 260) * 0.12 : (k === 'structure' || k === 'air') && !sel ? 0.18 + Math.sin(now / 400) * 0.12 : 0.05;
      m.color.lerp(C(sel === k ? '#1a73bb' : '#8fb8de'), 0.12);
    });
    // narrow screens: move in on the selected part
    const close = sel && stage.clientWidth < 600;
    const t = close ? tags.find((x) => x.k === sel).c : s.target;
    tg.lerp(t, 0.08); zoomK += ((close ? 1 : 0) - zoomK) * 0.08;
    const sway = reduced || s.drag ? 0 : Math.sin(now / 3000) * 0.06;
    s.place(s.theta + s.dTheta + sway - (1 - ease(intro)) * 0.4, s.phi + s.dPhi, s.fit * (1 - 0.4 * zoomK), tg);
    return intro < 1;
  };
  tg.copy(s.target);
  s.after = () => place(tags.map((t) => ({ node: t.node, p: v3.copy(t.p).add(new THREE.Vector3(0, pull[t.k] * 0.8, pull[t.k] * 5)).clone(), show: sel === t.k })));
  s.kick();
  return { show: (k) => { sel = k || null; s.kick(); } };
}
