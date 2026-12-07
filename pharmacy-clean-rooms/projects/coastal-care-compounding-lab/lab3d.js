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
const K = 0.3, BASE = -5.5, GAP = 0.2;

const C = (h) => new THREE.Color(h);
function colour(pa) {
  if (pa > 0) return C('#e3eef8').lerp(C('#1a73bb'), Math.min(1, (pa - 5) / 15) * 0.95 + 0.05);
  return C('#4c7aa6').lerp(C('#0c4379'), Math.min(1, (-pa - 7.5) / 7.5));
}
const ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);

function dot() {
  const c = document.createElement('canvas'); c.width = c.height = 64;
  const g = c.getContext('2d'); const r = g.createRadialGradient(32, 32, 0, 32, 32, 32);
  r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.35, 'rgba(255,255,255,1)'); r.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = r; g.fillRect(0, 0, 64, 64);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

export async function start(stage, { reduced = false, onPick = () => {} } = {}) {
  const canvas = stage.querySelector('canvas');
  const tagsEl = stage.querySelector('.lx-tags');
  let renderer;
  try { renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true }); } catch (e) { return null; }
  renderer.setPixelRatio(Math.min(2, devicePixelRatio || 1));
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(26, 1, 1, 2000);
  scene.add(new THREE.HemisphereLight(0xffffff, 0xb8c8d8, 1.9));
  const sun = new THREE.DirectionalLight(0xffffff, 2.4);
  sun.position.set(-28, 60, 30); sun.castShadow = true;
  Object.assign(sun.shadow.camera, { left: -40, right: 40, top: 30, bottom: -30, near: 1, far: 160 });
  sun.shadow.mapSize.set(2048, 2048); sun.shadow.radius = 4; sun.shadow.bias = -0.0005;
  scene.add(sun);

  // base: the 0 Pa level around the pod, cut away where the pod sits
  const baseMat = new THREE.MeshStandardMaterial({ color: '#f6f8fb', roughness: 0.9 });
  const px1 = X(174), px2 = X(1268), pz1 = Z(398), pz2 = Z(834), M = 3;
  const ring = [
    [px1 - M, px2 + M, pz1 - M, pz1], [px1 - M, px2 + M, pz2, pz2 + M],
    [px1 - M, px1, pz1, pz2], [px2, px2 + M, pz1, pz2],
  ];
  ring.forEach(([a, b, c, d]) => {
    const m = new THREE.Mesh(new THREE.BoxGeometry(b - a, -BASE, d - c), baseMat);
    m.position.set((a + b) / 2, BASE / 2, (c + d) / 2); m.receiveShadow = true; scene.add(m);
  });
  const rim = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(px2 - px1 + 2 * M, -BASE, pz2 - pz1 + 2 * M)),
    new THREE.LineBasicMaterial({ color: '#c9d4df' }));
  rim.position.set((px1 + px2) / 2, BASE / 2, (pz1 + pz2) / 2); scene.add(rim);

  // room columns
  const unit = new THREE.BoxGeometry(1, 1, 1); unit.translate(0, 0.5, 0);
  const edgeGeo = new THREE.EdgesGeometry(unit);
  const meshes = [];
  const mats = {};
  // room 6 is one L-shaped room on M150: draw it as one solid, not two boxes
  const g6 = GAP / 2, L6 = [[178, 403], [362, 403], [362, 612], [510, 612], [510, 830], [178, 830]];
  const sh = new THREE.Shape(L6.map(([x, y]) => new THREE.Vector2(X(x) + (x === 178 ? g6 : -g6), -(Z(y) + (y === 403 || y === 612 ? g6 : -g6)))));
  const lGeo = new THREE.ExtrudeGeometry(sh, { depth: 1, bevelEnabled: false }); lGeo.rotateX(-Math.PI / 2);
  PARTS.forEach(([id, x1, y1, x2, y2], idx) => {
    const mat = mats[id] || (mats[id] = new THREE.MeshStandardMaterial({ color: colour(PA[id]), roughness: 0.55, metalness: 0.02 }));
    if (id === '6' && idx > 0) return;
    const isL = id === '6';
    const m = new THREE.Mesh(isL ? lGeo : unit, mat);
    if (isL) { m.position.set(0, BASE, 0); m.castShadow = m.receiveShadow = true; m.userData.id = id;
      m.add(new THREE.LineSegments(new THREE.EdgesGeometry(lGeo), new THREE.LineBasicMaterial({ color: '#ffffff', transparent: true, opacity: 0.9 })));
      scene.add(m); meshes.push(m); return; }
    m.scale.set(X(x2) - X(x1) - GAP, 1, Z(y2) - Z(y1) - GAP);
    m.position.set((X(x1) + X(x2)) / 2, BASE, (Z(y1) + Z(y2)) / 2);
    m.castShadow = m.receiveShadow = true; m.userData.id = id;
    m.add(new THREE.LineSegments(edgeGeo, new THREE.LineBasicMaterial({ color: '#ffffff', transparent: true, opacity: PA[id] > 0 ? 0.9 : 0.35 })));
    scene.add(m); meshes.push(m);
  });
  let ext = null;                                   // scroll progress when the section is pinned (0..1)
  const cl = (v) => Math.max(0, Math.min(1, v));
  const top = (id, e) => (id === 'out' ? 0 : PA[id] * K * (ext === null ? e : ease(cl(PA[id] > 0 ? ext * 3.2 : ext * 3 - 1.05))));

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
  tagsEl.classList.add('pre');

  // air particles
  const PER = 9;
  const pos = new Float32Array(FLOWS.length * PER * 3);
  const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const pts = new THREE.Points(pg, new THREE.PointsMaterial({ size: 1.7, map: dot(), color: '#1a73bb', transparent: true, depthWrite: false, opacity: 0 }));
  scene.add(pts);
  const phase = FLOWS.map(() => Array.from({ length: PER }, (_, i) => i / PER));
  const v3 = new THREE.Vector3();
  function flowPoint(f, t, e, out) {
    const [a, b, s, m, d] = f;
    const ya = top(a, e) + 0.5, yb = top(b, e) + 0.5, ym = Math.max(ya, yb) + 1.4;
    const P0 = [X(s[0]), ya, Z(s[1])], P1 = [X(m[0]), ym, Z(m[1])], P2 = [X(d[0]), yb, Z(d[1])];
    const u = 1 - t;
    for (let k = 0; k < 3; k++) out[k] = u * u * P0[k] + 2 * u * t * P1[k] + t * t * P2[k];
  }

  // camera pose
  const target = new THREE.Vector3(0, -0.5, 0);
  let fit = 80, theta1 = -0.22, phi1 = 0.9, offX = 0, offY = 0;
  const corners = [];
  [px1 - M, px2 + M].forEach((x) => [BASE, 7].forEach((y) => [pz1 - M, pz2 + M].forEach((z) => corners.push(new THREE.Vector3(x, y, z)))));
  function place(theta, phi, d) {
    camera.position.set(target.x + d * Math.sin(phi) * Math.sin(theta), target.y + d * Math.cos(phi), target.z + d * Math.sin(phi) * Math.cos(theta));
    camera.lookAt(target);
  }
  function resize() {
    const w = stage.clientWidth, h = stage.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix();
    const narrow = w / h < 1.15; theta1 = narrow ? Math.PI / 2 + 0.25 : -0.22; phi1 = narrow ? 0.62 : 0.9;
    camera.clearViewOffset();
    const box = () => { let x0 = 9, x1 = -9, y0 = 9, y1 = -9; camera.updateMatrixWorld();
      corners.forEach((c) => { v3.copy(c).project(camera); x0 = Math.min(x0, v3.x); x1 = Math.max(x1, v3.x); y0 = Math.min(y0, v3.y); y1 = Math.max(y1, v3.y); });
      return { x0, x1, y0, y1 }; };
    for (let d = 30; d < 400; d += 1) {
      place(theta1, phi1, d); const b = box();
      if (b.x1 - b.x0 < 1.86 && b.y1 - b.y0 < 1.72) { fit = d; offX = ((b.x0 + b.x1) / 2) * w / 2; offY = -((b.y0 + b.y1) / 2) * h / 2; break; }
    }
    camera.setViewOffset(w, h, offX, offY, w, h);
  }
  resize();
  new ResizeObserver(resize).observe(stage);

  // state
  let e = reduced ? 1 : 0, t0 = null, started = reduced, visible = false, sel = null, hover = null;
  let dTheta = 0; const dPhi = 0;
  const ray = new THREE.Raycaster(), ndc = new THREE.Vector2();
  function pick(ev) {
    const r = canvas.getBoundingClientRect();
    ndc.set(((ev.clientX - r.left) / r.width) * 2 - 1, -((ev.clientY - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(ndc, camera);
    const hit = ray.intersectObjects(meshes, false)[0];
    return hit ? hit.object.userData.id : null;
  }
  // no drag (site rule): tap picks a room, and the model turns as the page scrolls past it
  canvas.addEventListener('pointermove', (ev) => { if (ev.pointerType !== 'mouse') return; hover = pick(ev); canvas.style.cursor = hover ? 'pointer' : 'default'; });
  canvas.addEventListener('click', (ev) => { const id = pick(ev); if (id) onPick(id); });
  const scrollTurn = () => {
    if (reduced || ext !== null) return;
    const r = stage.getBoundingClientRect(), vh = innerHeight;
    const p = Math.max(0, Math.min(1, (vh - r.top) / (vh + r.height)));   // 0 entering, 1 leaving
    dTheta = (p - 0.5) * 0.9;
    if (visible) loop();
  };
  addEventListener('scroll', scrollTurn, { passive: true });
  scrollTurn();
  canvas.addEventListener('pointerleave', () => { hover = null; });

  function select(id) {
    sel = id;
    Object.entries(mats).forEach(([k, m]) => m.emissive.set(k === id ? (PA[k] > 0 ? '#1a73bb' : '#2a6fb0') : '#000000'));
    Object.entries(mats).forEach(([k, m]) => { m.emissiveIntensity = k === id ? 0.35 : 0; });
    Object.entries(tags).forEach(([k, t]) => t.el.classList.toggle('on', k === id));
  }

  new IntersectionObserver((es) => {
    visible = es[0].isIntersecting;
    if (visible && es[0].intersectionRatio >= 0.35) started = true;
    if (visible) loop();
  }, { threshold: [0, 0.35, 0.6] }).observe(stage);
  stage.classList.add('is-3d');

  let raf = 0, last = performance.now();
  function frame(now) {
    raf = 0;
    const dt = Math.min(0.05, (now - last) / 1000); last = now;
    if (started && e < 1) { if (t0 === null) t0 = now; e = Math.min(1, (now - t0) / 2600); }
    const k = ease(e);
    meshes.forEach((m) => { const tp = top(m.userData.id, k); m.scale.y = tp - BASE; });
    const sway = reduced ? 0 : Math.sin(now / 2200) * 0.035 * k;
    place(theta1 * k + dTheta + sway, 0.12 + (phi1 - 0.12) * k + dPhi, fit);
    // particles
    const show = !reduced && k > 0.85;
    pts.material.opacity = show ? Math.min(0.9, (k - 0.85) * 6) : 0;
    if (show) {
      let n = 0; const o = [0, 0, 0];
      FLOWS.forEach((f, i) => phase[i].forEach((p, j) => {
        phase[i][j] = (p + dt * 0.28) % 1;
        flowPoint(f, phase[i][j], 1, o); pos[n++] = o[0]; pos[n++] = o[1]; pos[n++] = o[2];
      }));
      pg.attributes.position.needsUpdate = true;
    }
    renderer.render(scene, camera);
    // tags
    const w = stage.clientWidth, h = stage.clientHeight;
    if (k > 0.6) tagsEl.classList.remove('pre');
    const L = Object.entries(tags).map(([id, t]) => {
      v3.set(t.x, top(id, k) + 0.4, t.z).project(camera);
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
    if (visible && !document.hidden && (e < 1 || !reduced)) loop();
  }
  function loop() { if (!raf) { last = performance.now(); raf = requestAnimationFrame(frame); } }
  document.addEventListener('visibilitychange', () => { if (!document.hidden && visible) loop(); });
  canvas.addEventListener('pointermove', () => reduced && loop());
  loop();
  return {
    select: (id) => { select(id); loop(); },
    scrub: (p) => { ext = reduced ? 1 : p; e = 1; started = true; dTheta = reduced ? 0 : (p - 0.5) * 0.45; tagsEl.classList.remove('pre');
      Object.entries(tags).forEach(([k, t]) => t.el.classList.toggle('dim', ext < (PA[k] > 0 ? 0.12 : 0.55))); loop(); },
  };
}
