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
function makeStage(stage, { reduced, corners, view, hemi = [0xffffff, 0xb8c8d8, 1.8], sunI = 2.2 }) {
  const canvas = stage.querySelector('canvas');
  let renderer;
  try { renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true }); } catch (e) { return null; }
  renderer.setPixelRatio(Math.min(2, devicePixelRatio || 1));
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(26, 1, 1, 3000);
  scene.add(new THREE.HemisphereLight(...hemi));
  const sun = new THREE.DirectionalLight(0xffffff, sunI);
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

  // no drag-to-turn (site rule: no drag gadgets); scenes are driven by scroll
  let raf = 0, last = performance.now(), visible = false;
  s.started = reduced;
  s.tick = () => {};
  const frame = (now) => {
    raf = 0; const dt = Math.min(0.05, (now - last) / 1000); last = now;
    const more = s.tick(now, dt);
    renderer.render(scene, camera);
    if (s.after) s.after();
    if (visible && !document.hidden && (more || !reduced)) s.kick();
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
// night plan: lit floors glow by pressure (blue rises, indigo sinks)
const GLOW = { 1: '#7cc4ff', 2: '#3d9bf0', 3: '#1f7fe0', 4: '#e39a3a', 5: '#c97a1e' };
function roomColour(id) { return C(GLOW[id] || '#2a4d72'); }
const DARK = C('#1b3b5e');

export function route(stage, { reduced = false } = {}) {
  const corners = [];
  [X(170), X(1270)].forEach((x) => [0, 3].forEach((y) => [Z(395), Z(915)].forEach((z) => corners.push(new THREE.Vector3(x, y, z)))));
  const s = makeStage(stage, {
    reduced, corners,
    view: (narrow) => ({ theta: narrow ? Math.PI / 2 + 0.2 : -0.12, phi: narrow ? 0.55 : 0.78, target: new THREE.Vector3(X(720), 0.6, Z(650)) }),
    hemi: [0xdbeaf8, 0x3b5f85, 1.5], sunI: 1.5,
  });
  if (!s) return null;
  const { scene } = s; stage._cam = s.camera;

  // floor plate with a faint drawing grid
  const plate = new THREE.Mesh(new THREE.BoxGeometry(X(1272) - X(168) + 2, 0.4, Z(840) - Z(392) + 2), new THREE.MeshStandardMaterial({ color: '#10304f', roughness: 0.9 }));
  plate.position.set((X(1272) + X(168)) / 2, -0.2, (Z(840) + Z(392)) / 2); plate.receiveShadow = true; scene.add(plate);
  const grid = new THREE.GridHelper(80, 80, '#2b5a86', '#1c4268'); grid.position.y = -0.18; grid.material.transparent = true; grid.material.opacity = 0.55; scene.add(grid);
  // rooms: floor tile + solid wall panels around each room
  const WALL = 1.9, T = 0.2;
  const tiles = [];
  const wallMat = new THREE.MeshStandardMaterial({ color: '#e6edf4', roughness: 0.55 });
  const capMat = new THREE.MeshBasicMaterial({ color: '#ffffff' });
  ROOMS.forEach(([id, x1, y1, x2, y2]) => {
    const w = X(x2) - X(x1), d = Z(y2) - Z(y1), cx = (X(x1) + X(x2)) / 2, cz = (Z(y1) + Z(y2)) / 2;
    const mat = new THREE.MeshStandardMaterial({ color: DARK.clone(), roughness: 0.6, emissive: '#000000' });
    const ext = id === '6' && x1 === 362 ? T * 2 : 0;
    const tile = new THREE.Mesh(new THREE.BoxGeometry(w - T + ext, 0.12, d - T), mat);
    tile.position.set(cx - ext / 2, 0.06, cz); tile.receiveShadow = true; tile.userData.id = id;
    scene.add(tile); tiles.push(tile);
    let sides = [[w, T, cx, cz - d / 2], [w, T, cx, cz + d / 2], [T, d, cx - w / 2, cz], [T, d, cx + w / 2, cz]];
    // room 6 is one L-shaped room: no wall where its two halves meet
    if (id === '6' && x1 === 362) sides = sides.filter((_, i) => i !== 2);
    if (id === '6' && x1 === 178) { const z0 = Z(403), z1 = Z(612); sides[3] = [T, z1 - z0, cx + w / 2, (z0 + z1) / 2]; }
    sides.forEach(([ww, dd, x, z]) => {
      const m = new THREE.Mesh(new THREE.BoxGeometry(ww, WALL, dd), wallMat); m.position.set(x, WALL / 2, z); m.castShadow = m.receiveShadow = true; scene.add(m);
      const c = new THREE.Mesh(new THREE.BoxGeometry(ww + 0.01, 0.04, dd + 0.01), capMat); c.position.set(x, WALL + 0.02, z); scene.add(c);
    });
  });
  // door into the pod
  const door = new THREE.Mesh(new THREE.BoxGeometry(X(985) - X(915), 0.2, 0.6), new THREE.MeshBasicMaterial({ color: '#7cc4ff' }));
  door.position.set(X(950), 0.1, Z(836)); scene.add(door);

  // paths as tubes, drawn progressively
  const curves = PATHS.map((pts) => new THREE.CatmullRomCurve3(pts.map(([x, y]) => new THREE.Vector3(X(x), 0.55, Z(y))), false, 'catmullrom', 0.2));
  const tubes = curves.map((c, i) => {
    const g = new THREE.TubeGeometry(c, 160, 0.16, 10, false);
    const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: i === 2 ? '#c3c8ff' : '#bfe3ff' }));
    m.geometry.setDrawRange(0, 0); scene.add(m); return m;
  });
  const walker = new THREE.Mesh(new THREE.SphereGeometry(0.5, 24, 16), new THREE.MeshBasicMaterial({ color: '#ffffff' }));
  walker.castShadow = true; scene.add(walker);
  const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: '#5aa9ec', transparent: true, depthWrite: false, opacity: 0.85 }));
  halo.scale.set(3.4, 3.4, 1); scene.add(halo);
  // air: motes that stream along each path in the direction the air moves
  // (non-hazardous: back out toward the door; hazardous: in toward the clean room)
  const AIRDIR = [-1, -1, 1], N = 26, tex = glowTex();
  const air = curves.map((c, i) => {
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(N * 3), 3));
    const pts = new THREE.Points(g, new THREE.PointsMaterial({ size: 1.0, map: tex, color: i === 2 ? '#c9ccff' : '#d6eeff', transparent: true, depthWrite: false, opacity: 0, blending: THREE.AdditiveBlending }));
    scene.add(pts); return { pts, c, len: c.getLength() };
  });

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

  let st = reduced ? 3 : 0, t0 = null, intro = reduced ? 1 : 0, i0 = null, ext = null;
  const lit = new Set();
  s.tick = (now) => {
    if (ext !== null) { intro = 1; }
    if (s.started && intro < 1) { if (i0 === null) i0 = now; intro = Math.min(1, (now - i0) / 1800); }
    const k = ease(intro);
    const sway = reduced ? 0 : Math.sin(now / 2600) * 0.05;
    const dl = ext !== null ? ext : 1;
    s.place(s.theta * k + (1 - k) * (s.theta - 0.5) + s.dTheta + sway + (ext !== null ? (dl - 0.5) * 0.7 : 0), 0.2 + (s.phi - 0.2) * k + s.dPhi - (ext !== null ? (1 - dl) * 0.35 : 0), s.fit * (ext !== null ? 1.15 - 0.15 * dl : 1));
    // walker progress
    let p = 1;
    if (ext !== null && st < 3) { st = Math.min(2, Math.floor(ext * 3)); p = Math.max(0, Math.min(1, (ext * 3 - st) * 1.3)); }
    else if (st < 3 && s.started) { if (t0 === null) t0 = now; p = Math.min(1, (now - t0) / 2600); }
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
      const target = on ? roomColour(t.userData.id) : DARK;
      t.material.color.lerp(target, 0.08);
      t.material.emissive.copy(roomColour(t.userData.id)); t.material.emissiveIntensity += ((on ? 0.55 : 0) - t.material.emissiveIntensity) * 0.08;
    });
    lit.clear(); want.forEach((x) => lit.add(x));
    air.forEach((a, i) => {
      const show = (st === 3 && i > 0) || (st === i && p >= 1) ? 1 : 0;
      a.pts.material.opacity += (show * 0.95 - a.pts.material.opacity) * 0.06;
      if (a.pts.material.opacity < 0.01) return;
      const arr = a.pts.geometry.attributes.position.array;
      for (let j = 0; j < N; j++) {
        let u = ((j / N) + AIRDIR[i] * now / (a.len * 900)) % 1; if (u < 0) u += 1;
        a.c.getPointAt(u, v3);
        arr[j * 3] = v3.x + Math.sin(j * 7.3) * 0.25; arr[j * 3 + 1] = 0.9 + Math.sin(j * 3.1 + now / 400) * 0.25; arr[j * 3 + 2] = v3.z + Math.cos(j * 5.7) * 0.25;
      }
      a.pts.geometry.attributes.position.needsUpdate = true;
    });
    return true;
  };
  s.after = () => place(tags.map((t) => ({ node: t.node, p: t.p, show: lit.has(t.id) })));
  s.kick();
  return { stage: (i) => { st = i; t0 = null; s.kick(); }, all: () => { st = 3; s.kick(); }, scrub: (q) => { ext = reduced ? null : q; if (reduced) st = 3; s.started = true; s.kick(); } };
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
    hemi: [0x8fb2de, 0x0c1a2e, 0.55], sunI: 1.1,
  });
  if (!s) return null;
  const { scene } = s; stage._cam = s.camera;

  const greyE = new THREE.LineBasicMaterial({ color: '#9fb0c2' });
  const blueE = new THREE.LineBasicMaterial({ color: '#ffffff', transparent: true, opacity: 0.6 });
  const shellMat = new THREE.MeshStandardMaterial({ color: '#0c2b4f', roughness: 0.5 });
  const glass = new THREE.MeshStandardMaterial({ color: '#eef3f8', transparent: true, opacity: 0.1, depthWrite: false });
  glass.visible = false; // end walls and roof shown as outlines only
  const conc = new THREE.MeshStandardMaterial({ color: '#0c2b4f', roughness: 0.5 });
  const cutF = new THREE.MeshStandardMaterial({ color: '#1a73bb', emissive: '#1a73bb', emissiveIntensity: 1.2, roughness: 1 });
  const podMat = new THREE.MeshStandardMaterial({ color: '#f4efe4', emissive: '#ffdba6', emissiveIntensity: 0.42, roughness: 0.5 });
  const greyMat = new THREE.MeshStandardMaterial({ color: '#33475e', roughness: 0.8 });

  // existing building (not ours): back wall, side walls cut low, roof as glass, mezzanine deck
  const bldg = new THREE.Group(); bldg.userData.edge = greyE; scene.add(bldg);
  box(bldg, 40, 100, 1160, 470, -DEPTH / 2 - 0.6, -DEPTH / 2, new THREE.MeshStandardMaterial({ color: '#0f3156', roughness: 0.6 }));
  // end walls and roof are cut: solid concrete at the back, dark cut faces where the section slices them
  box(bldg, 22, 100, 40, 470, -DEPTH / 2, -DEPTH / 2 + 7, conc);
  box(bldg, 1160, 100, 1178, 470, -DEPTH / 2, -DEPTH / 2 + 7, conc);
  box(bldg, 22, 100, 40, 470, -DEPTH / 2 + 7, -DEPTH / 2 + 7.25, cutF, false);
  box(bldg, 1160, 100, 1178, 470, -DEPTH / 2 + 7, -DEPTH / 2 + 7.25, cutF, false);
  box(bldg, 22, 100, 40, 470, -DEPTH / 2 + 7.25, DEPTH / 2, glass);
  box(bldg, 1160, 100, 1178, 470, -DEPTH / 2 + 7.25, DEPTH / 2, glass);
  box(bldg, 22, 88, 1178, 100, -DEPTH / 2, DEPTH / 2, glass);
  box(bldg, 780, 290, 1160, 302, -DEPTH / 2, DEPTH / 2, greyMat);
  const ground = new THREE.Mesh(new THREE.BoxGeometry(BX(1200) - BX(0), 0.4, DEPTH + 8), new THREE.MeshStandardMaterial({ color: '#060f1e', roughness: 1 }));
  ground.position.set(0, BY(512), 0); ground.receiveShadow = true; scene.add(ground);
  { const rim = new THREE.Mesh(new THREE.BoxGeometry(BX(1200) - BX(0) + 0.3, 0.08, DEPTH + 8.3), new THREE.MeshStandardMaterial({ color: '#1a73bb', emissive: '#1a73bb', emissiveIntensity: 2 })); rim.position.set(0, BY(512) - 0.2, 0); scene.add(rim);
    const warm = new THREE.PointLight(0xffd9a0, 260, 60, 1.6); warm.position.set(BX(400), BY(150), 10); scene.add(warm); }

  // the pod and its air handler (supplied with the pod)
  const pod = new THREE.Group(); pod.userData.edge = greyE; scene.add(pod);
  const PZ = [-8, 8];
  box(pod, 110, 264, 700, 470, PZ[0], PZ[1], podMat);
  box(pod, 110, 250, 700, 264, PZ[0], PZ[1], podMat);
  box(pod, 850, 208, 1000, 290, -4, 4, podMat);
  pipe(pod, [[850, 228], [640, 228], [640, 250]], 0.35, podMat, -2);
  pipe(pod, [[640, 228], [400, 228], [400, 250]], 0.35, podMat, -2);

  // detail on the pod: panel joints, base channel, entry door with a vision panel, view windows, filter housings on its roof
  { const D = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.5, ...o });
    const seam = D('#cfc4b0'), chan = D('#9aa7b4', { metalness: 0.6, roughness: 0.35 }), win = D('#bfe2fb', { emissive: '#ffe9c4', emissiveIntensity: 0.9, roughness: 0.1 }), door = D('#e6ecf2', { emissive: '#fff2dc', emissiveIntensity: 0.25 }), dk = D('#1d2a3a'), hep = D('#ffffff', { emissive: '#bfe2fb', emissiveIntensity: 0.8 }), ok = D('#17936a', { emissive: '#17d38f', emissiveIntensity: 1.5 });
    for (let x = 169; x < 700; x += 59) box(pod, x - 1, 266, x + 1, 468, 8, 8.04, seam, false);
    box(pod, 108, 462, 702, 470, -8.1, 8.1, chan, false); box(pod, 108, 248, 702, 253, -8.1, 8.1, chan, false);
    box(pod, 560, 330, 610, 468, 8, 8.1, door, false); box(pod, 574, 345, 596, 385, 8.1, 8.14, win, false); box(pod, 602, 395, 606, 415, 8.1, 8.2, chan, false); box(pod, 580, 320, 590, 326, 8, 8.15, ok, false);
    [[190, 280], [330, 420], [450, 520]].forEach(([a, b]) => { box(pod, a - 3, 327, b + 3, 403, 8, 8.05, chan, false); box(pod, a, 330, b, 400, 8.05, 8.09, win, false); });
    [[160, -4], [280, 3], [400, -3], [520, 4], [640, -2]].forEach(([x, z]) => { box(pod, x - 22, 240, x + 22, 250, z - 1.6, z + 1.6, hep, false); box(pod, x - 26, 236, x + 26, 240, z - 1.8, z + 1.8, chan, false); });
    // air handler: access doors, louvre, feet
    [880, 925, 970].forEach((x) => box(pod, x - 1, 212, x + 1, 286, 4, 4.04, seam, false)); for (let y = 222; y < 250; y += 7) box(pod, 935, y, 965, y + 3, 4, 4.08, dk, false); [895, 940].forEach((x) => box(pod, x, 244, x + 3, 258, 4.02, 4.12, chan, false)); [856, 990].forEach((x) => box(pod, x, 290, x + 6, 296, -3.6, 3.6, dk, false));
    // existing building: guard rail on the mezzanine, back wall panel joints
    for (let x = 782; x <= 1158; x += 47) box(bldg, x, 262, x + 2, 290, DEPTH / 2 - 0.3, DEPTH / 2 - 0.1, chan, false); box(bldg, 780, 260, 1160, 263, DEPTH / 2 - 0.35, DEPTH / 2 - 0.05, chan, false); box(bldg, 780, 275, 1160, 277, DEPTH / 2 - 0.3, DEPTH / 2 - 0.1, chan, false);
    for (let x = 180; x < 1160; x += 140) box(bldg, x - 1, 100, x + 1, 470, -DEPTH / 2, -DEPTH / 2 + 0.03, D('#0a2646'), false); }

  // our scope, part by part
  const parts = {};
  const mk = (k) => {
    const g = new THREE.Group(); g.userData.edge = blueE; g.userData.part = k; scene.add(g);
    g.userData.mat = new THREE.MeshStandardMaterial({ color: '#1a73bb', roughness: 0.4, metalness: 0.1, emissive: '#1a73bb', emissiveIntensity: 0.3, transparent: true, opacity: 1 });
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

  // detail on our scope: these ride with their part when it lifts out
  { const L = (k) => { const m = parts[k].userData.mat.clone(); m.color.set('#7cc0f0'); m.emissive.set('#7cc0f0'); (parts[k].userData.sub = parts[k].userData.sub || []).push(m); return m; };
    let d = L('slab'); for (let x = 300; x < 380; x += 8) box(parts.slab, x, 468.5, x + 3, 470.5, -3.4, 3.4, d, false); box(parts.slab, 294, 468.8, 382, 470.2, -4.2, -3.8, d, false); box(parts.slab, 294, 468.8, 382, 470.2, 3.8, 4.2, d, false); for (let x = 240; x < 1160; x += 200) box(parts.slab, x, 469.4, x + 1.5, 470.4, -DEPTH / 2, DEPTH / 2, d, false);
    d = L('structure'); [796, 946, 1136].forEach((x) => [-9, 9].forEach((z) => { box(parts.structure, x - 4, 312, x + 14, 316, z - 0.7, z + 0.7, d, false); box(parts.structure, x - 6, 488, x + 16, 492, z - 0.8, z + 0.8, d, false); })); [796, 946, 1136].forEach((x) => box(parts.structure, x + 2, 304, x + 8, 310, -9, 9, d, false)); for (let z = -9; z <= 9; z += 4.5) box(parts.structure, 780, 303, 1160, 306, z - 0.15, z + 0.15, d, false);
    d = L('support'); box(parts.support, 1000, 380, 1030, 468, 12, 12.1, d, false); box(parts.support, 1024, 420, 1027, 432, 12.1, 12.2, d, false); box(parts.support, 1050, 380, 1110, 420, 12, 12.08, d, false); box(parts.support, 1085, 225, 1125, 255, 12, 12.08, d, false); box(parts.support, 974, 336, 1128, 340, 1.8, 12.2, d, false);
    d = L('power'); box(parts.power, 55, 304, 83, 346, -9, -8.9, d, false); box(parts.power, 68, 304, 70, 346, -8.9, -8.85, d, false); for (let y = 374; y < 428; y += 9) box(parts.power, 58, y, 86, y + 4, -8, -7.9, d, false); pipe(parts.power, [[69, 300], [69, 130]], 0.12, d, -10); pipe(parts.power, [[69, 432], [69, 468]], 0.12, d, -10);
    d = L('air'); [[200, 3], [680, 3]].forEach(([x, z]) => { [140, 190, 240].forEach((y) => box(parts.air, x - 13, y, x + 13, y + 3, z - 0.62, z + 0.62, d, false)); box(parts.air, x - 26, 68, x + 26, 72, 1.1, 4.9, d, false); for (let y = 78; y < 98; y += 6) box(parts.air, x - 22, y, x + 22, y + 2, 4.6, 4.68, d, false); }); box(parts.air, 1012, 66, 1030, 84, -0.6, 0.6, d, false);
    d = L('roof'); [470, 530].forEach((x) => { const f = new THREE.Mesh(new THREE.CylinderGeometry(1.1, 1.1, 0.14, 24), d); f.position.set(BX(x), BY(54) + 0.07, 0); parts.roof.add(f); }); for (let x = 446; x < 558; x += 8) box(parts.roof, x, 62, x + 3, 90, 4, 4.06, d, false); for (let x = 1064; x < 1134; x += 6) box(parts.roof, x, 68, x + 2, 92, 2, 2.06, d, false); box(parts.roof, 436, 94, 564, 98, -4.3, 4.3, d, false); box(parts.roof, 1056, 94, 1140, 98, -2.3, 2.3, d, false); [150, 260, 360, 600].forEach((x) => box(parts.roof, x - 6, 244, x + 6, 250, -5.6, -4.4, d, false)); }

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
  let intro = reduced ? 1 : 0, i0 = null, sel = null, ext = null;
  const pull = Object.fromEntries(order.map((k) => [k, 0]));
  const tg = new THREE.Vector3(); let zoomK = 0;
  s.tick = (now, dt) => {
    if (ext !== null) intro = Math.min(1, ext * 1.25);
    else if (s.started && intro < 1) { if (i0 === null) i0 = now; intro = Math.min(1, (now - i0) / 2600); }
    order.forEach((k, i) => {
      const local = 1; // opens finished: every part is in place, scroll lifts each one out in turn
      const grp = parts[k];
      pull[k] += ((sel === k ? 1 : 0) - pull[k]) * Math.min(1, dt * 6);
      grp.position.set(0, (1 - local) * 14 + pull[k] * 0.8, pull[k] * 5);
      const m = grp.userData.mat;
      m.opacity = (0.15 + 0.85 * local) * (sel && sel !== k ? 0.4 : 1);
      m.emissiveIntensity = sel === k ? 1.5 + Math.sin(now / 260) * 0.3 : 0.3;
      m.color.lerp(C(sel === k ? '#7cc0f0' : sel ? '#1b4a78' : '#1a73bb'), 0.12);
      (grp.userData.sub || []).forEach((q) => { q.opacity = m.opacity; q.emissiveIntensity = sel === k ? 1.2 : 0.45; q.color.lerp(C(sel === k ? '#d6ecfb' : sel ? '#2a5c8c' : '#7cc0f0'), 0.12); });
    });
    // narrow screens: move in on the selected part
    const close = false;
    const t = close ? tags.find((x) => x.k === sel).c : s.target;
    tg.lerp(t, 0.08); zoomK += ((close ? 1 : 0) - zoomK) * 0.08;
    const sway = reduced ? 0 : Math.sin(now / 3000) * 0.06;
    s.place(s.theta + s.dTheta + sway - (1 - ease(intro)) * 0.4 + (ext !== null ? (0.5 - ext) * 0.7 : 0), s.phi + s.dPhi + (ext !== null ? (0.5 - ext) * 0.25 : 0), s.fit * (ext !== null ? 1.3 - 0.25 * ext : 1) * (1 - 0.22 * zoomK), tg);
    return intro < 1 || Math.abs(pull[sel] - 1) > 0.01 || !!sel;
  };
  tg.copy(s.target);
  s.after = () => place(tags.map((t) => ({ node: t.node, p: v3.copy(t.p).add(new THREE.Vector3(0, pull[t.k] * 0.8, pull[t.k] * 5)).clone(), show: sel === t.k })));
  s.kick();
  return {
    show: (k) => { sel = k || null; s.kick(); },
    // scroll: parts land one by one, each one highlighted as it lands
    scrub: (q) => { ext = reduced ? 1 : q; s.started = true; const i = Math.floor(q * 6.4); sel = q > 0.04 && i < order.length ? order[i] : null; s.kick(); return sel; },
  };
}
