// Millwork: a reception desk and back counter in 3D beside "How it comes together". Opens finished; on scroll the desk
// comes apart into the pieces that are drawn, shows the services roughed in for it, then goes back together installed.
import * as THREE from '/medico-website/vendor/three-0.170.0.module.min.js';

const CAMS = [[0, 0.8, -0.5, 0.5, 1.0, 13.5], [0.2, 1.5, 0, 0.5, 1.0, 16], [0, 1.1, -0.7, 0.32, 0.86, 14.5], [0, 0.8, -0.3, 0.38, 1.05, 12]];
// tag text, the step it belongs to, anchor [x,y,z] and the part it rides with
const TAGS = [['Solid surface top', 1, [-0.5, 1.15, 0.85], 'ttop'], ['Laminate front', 1, [-0.9, 0.35, 0.95], 'front'], ['Cabinet boxes', 1, [-1.6, 0.55, 0.3], 'carc'], ['Lower check-in counter', 1, [1.75, 0.7, 1.0], 'ltop'],
  ['Outlets and data inside the desk', 2, [0, 0.75, 0.5]], ['Sink drain set by the drawing', 2, [0.7, 0.7, -2.05]], ['Backing in the wall', 2, [-0.4, 2.2, -2.1]], ['Sealed, adjusted and checked', 3, [-0.4, 1.55, 0.85]]];
const lerp = (a, b, t) => a + (b - a) * t;
function radial(c0, c1) { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'), r = g.createRadialGradient(64, 64, 2, 64, 64, 64); r.addColorStop(0, c0); r.addColorStop(1, c1); g.fillStyle = r; g.fillRect(0, 0, 128, 128); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }

function lineTex(base, line, n, mode) { const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'); g.fillStyle = base; g.fillRect(0, 0, 256, 256); if (mode === 'grain') { for (let i = 0; i < 90; i++) { const x = (i * 53) % 256; g.globalAlpha = 0.05 + ((i * 7) % 10) / 100; g.fillStyle = i % 3 ? '#5a3a1a' : '#fff'; g.fillRect(x, 0, 1 + (i % 3), 256); } g.globalAlpha = 1; } else { g.strokeStyle = line; g.lineWidth = 2; const st = 256 / n; for (let i = 0; i <= n; i++) { g.beginPath(); g.moveTo(0, i * st); g.lineTo(256, i * st); g.moveTo(i * st, 0); g.lineTo(i * st, 256); g.stroke(); } } const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t; }
function build(stage) {
  const canvas = stage.querySelector('canvas'), names = [...stage.querySelectorAll('.mw3d-name')], tags = [...stage.querySelectorAll('.mw3d-tag')];
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(2, devicePixelRatio || 1)); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(30, 1, 0.1, 200);
  scene.add(new THREE.HemisphereLight(0x8fb2de, 0x0c1a2e, 0.4));
  const sun = new THREE.DirectionalLight(0xbcd6ff, 0.9); sun.position.set(7, 12, 8); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -8, right: 8, top: 8, bottom: -8, near: 1, far: 40 }); sun.shadow.radius = 5; sun.shadow.bias = -4e-4; scene.add(sun);
  const mat = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.6, ...o });
  const glow = (c, e, i) => mat(c, { emissive: e, emissiveIntensity: i });
  const M = { slab: mat('#060f1e'), rim: glow('#1a73bb', '#1a73bb', 2), shell: mat('#0c2b4f', { roughness: 0.45 }), panel: glow('#f4efe4', '#ffdba6', 0.3), floor: glow('#d9cfc0', '#ffd9a8', 0.16),
    oak: glow('#c99a62', '#c98a4a', 0.2), white: glow('#ffffff', '#fff2dc', 0.3), stone: glow('#f3f1ec', '#fff2dc', 0.32, ), carc: glow('#e9e2d6', '#ffe2b8', 0.2), kick: mat('#1d2a3a'), dark: mat('#1d2a3a'),
    seat: glow('#1a73bb', '#1a73bb', 0.2), steel: mat('#cdd5dc', { metalness: 0.6, roughness: 0.3 }), led: glow('#fff1d6', '#ffe0a8', 0.3), pend: glow('#ffffff', '#ffe6b8', 0.8),
    back: glow('#f0c46a', '#f0a34a', 0.1), plate: glow('#ffffff', '#7cc0f0', 0.2), cable: glow('#1a73bb', '#7cc0f0', 0.2), drain: glow('#9fb4c6', '#7cc0f0', 0.1),
    screen: new THREE.MeshBasicMaterial({ color: '#1a73bb' }), leaf: mat('#3f8f4a'), pot: mat('#e9e4dc') };
  const box = (w, h, d, m, x, y, z, parent = scene, sh = true) => { const g = new THREE.BoxGeometry(w, h, d); g.translate(0, h / 2, 0); const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = sh; o.receiveShadow = true; parent.add(o); return o; };
  const part = (off) => { const g = new THREE.Group(); g.userData.off = off; scene.add(g); return g; };
  // room: plinth, floor, a full back wall and a left wall
  box(7.6, 0.3, 6.2, M.slab, 0, -0.3, 0, scene, false); box(7.7, 0.04, 6.3, M.rim, 0, -0.32, 0, scene, false);
  { const s = new THREE.Mesh(new THREE.PlaneGeometry(17, 14), new THREE.MeshBasicMaterial({ map: radial('rgba(0,0,0,0.6)', 'rgba(0,0,0,0)'), transparent: true, depthWrite: false })); s.rotation.x = -Math.PI / 2; s.position.set(0.3, -0.34, 0.4); scene.add(s); }
  box(7.0, 0.04, 5.6, M.floor, 0, 0, 0, scene, false);
  box(7.2, 2.7, 0.2, M.shell, 0, 0, -2.5); box(0.2, 2.7, 5.4, M.shell, -3.5, 0, 0.2); box(6.8, 2.6, 0.06, M.panel, 0.1, 0, -2.38, scene, false); box(0.06, 2.6, 5.0, M.panel, -3.38, 0, 0.2, scene, false);
  const pool = new THREE.Mesh(new THREE.PlaneGeometry(6, 5), new THREE.MeshBasicMaterial({ map: radial('rgba(255,226,170,0.7)', 'rgba(255,226,170,0)'), transparent: true, depthWrite: false })); pool.rotation.x = -Math.PI / 2; pool.position.set(0, 0.05, 0.4); scene.add(pool);
  const lamp = new THREE.PointLight(0xffd9a0, 12, 11, 1.6); lamp.position.set(0, 2.7, 0.6); scene.add(lamp);
  // reception desk, patient side facing the camera. Each part carries the offset it travels when the desk comes apart
  const P = {};
  P.kick = part([0, 0, 0]); box(3.0, 0.1, 0.56, M.kick, 0, 0, 0.5, P.kick); const led = box(3.0, 0.03, 0.02, M.led, 0, 0.02, 0.8, P.kick, false);
  P.carc = part([0, 0.55, -0.15]); for (const x of [-1.15, 1.15]) { box(0.86, 0.6, 0.6, M.carc, x, 0.1, 0.5, P.carc); for (const y of [0.16, 0.36, 0.56]) box(0.78, 0.16, 0.02, M.white, x, y, 0.19, P.carc, false); }
  P.work = part([0, 1.15, -0.25]); box(3.2, 0.04, 0.72, M.stone, 0, 0.7, 0.52, P.work); box(0.6, 0.38, 0.04, M.dark, -0.5, 0.86, 0.45, P.work); { const s = new THREE.Mesh(new THREE.PlaneGeometry(0.54, 0.32), M.screen); s.position.set(-0.5, 1.05, 0.428); s.rotation.y = Math.PI; P.work.add(s); } box(0.06, 0.12, 0.06, M.dark, -0.5, 0.74, 0.45, P.work);
  P.front = part([0, 0, 1.25]); box(2.2, 1.05, 0.05, M.oak, -0.5, 0, 0.9, P.front); box(1.0, 0.8, 0.05, M.oak, 1.1, 0, 0.9, P.front); for (const x of [-1.2, -0.5, 0.2]) box(0.02, 1.0, 0.012, M.kick, x + 0.35, 0.02, 0.93, P.front, false);
  P.ttop = part([0, 1.75, 0.6]); box(2.24, 0.05, 0.34, M.stone, -0.5, 1.05, 0.82, P.ttop);
  P.ltop = part([0.5, 1.3, 0.75]); box(1.04, 0.05, 0.4, M.stone, 1.1, 0.8, 0.8, P.ltop);
  // services that are roughed in before the desk arrives: floor box with outlets and data, and the cable to it
  const plate = box(0.34, 0.2, 0.05, M.plate, 0, 0.3, 0.72), stub = box(0.05, 0.3, 0.05, M.cable, 0, 0, 0.72, scene, false), run = box(0.04, 0.02, 3.1, M.cable, 0, 0.045, -0.83, scene, false);
  // back counter: base cabinets with a sink, uppers above on wall backing
  P.base = part([0, 0, 0.75]); box(2.8, 0.82, 0.58, M.carc, 0, 0.06, -2.05, P.base); box(2.84, 0.04, 0.62, M.stone, 0, 0.88, -2.05, P.base); box(0.42, 0.02, 0.34, M.steel, 0.7, 0.925, -2.05, P.base, false); box(0.03, 0.2, 0.03, M.steel, 0.7, 0.92, -2.24, P.base); for (const x of [-1.05, -0.35, 0.35, 1.05]) box(0.64, 0.7, 0.02, M.white, x, 0.12, -1.75, P.base, false); box(2.8, 0.06, 0.5, M.kick, 0, 0, -2.05, P.base);
  P.upper = part([0, 0.95, 0.3]); box(2.8, 0.7, 0.34, M.oak, 0, 1.5, -2.18, P.upper);
  const backing = [box(2.9, 0.14, 0.03, M.back, 0, 1.56, -2.34, scene, false), box(2.9, 0.14, 0.03, M.back, 0, 2.0, -2.34, scene, false)], drain = [box(0.07, 0.07, 0.3, M.drain, 0.7, 0.45, -2.22, scene, false), box(0.07, 0.4, 0.07, M.drain, 0.7, 0.45, -2.08, scene, false)];
  // the rest of the room: staff chair, two waiting chairs, a plant, three pendants over the desk
  const chair = (x, z, ry, m) => { const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; box(0.5, 0.1, 0.5, m, 0, 0.42, 0, g); box(0.5, 0.5, 0.08, m, 0, 0.5, 0.22, g); box(0.06, 0.42, 0.06, M.steel, 0, 0, 0, g); box(0.5, 0.04, 0.5, M.steel, 0, 0, 0, g); scene.add(g); };
  chair(-0.5, -0.35, Math.PI, M.seat); chair(-2.9, 1.3, -Math.PI / 2, M.dark); chair(-2.9, 2.0, -Math.PI / 2, M.dark);
  box(0.36, 0.4, 0.36, M.pot, -2.9, 0, -1.9); { const l = new THREE.Mesh(new THREE.SphereGeometry(0.36, 14, 10), M.leaf); l.position.set(-2.9, 0.78, -1.9); l.castShadow = true; scene.add(l); }
  for (const x of [-1.3, -0.5, 0.3]) { box(0.012, 0.75, 0.012, M.kick, x, 1.95, 0.82, scene, false); const g = new THREE.CylinderGeometry(0.1, 0.13, 0.16, 16); const o = new THREE.Mesh(g, M.pend); o.position.set(x, 1.9, 0.82); scene.add(o); }

  // ---- detail pass: finishes, hardware, edges, what sits on the counters
  { const gr = lineTex('#c99a62', '', 0, 'grain'); M.oak.map = gr; M.oak.color.set('#ffffff'); const tl = lineTex('#d9cfc0', 'rgba(70,60,45,0.3)', 2); tl.repeat.set(4, 3); M.floor.map = tl; M.floor.color.set('#ffffff'); }
  M.chrome = mat('#eef2f5', { metalness: 0.9, roughness: 0.16 }); M.blk = mat('#0e1620', { roughness: 0.4 }); M.edge = mat('#8a6238'); M.base = mat('#0c4379'); M.blue = glow('#1a73bb', '#1a73bb', 0.5); M.paper = glow('#ffffff', '#ffffff', 0.2);
  const cyl = (r, h, m, x, y, z, parent = scene) => { const g = new THREE.CylinderGeometry(r, r, h, 16); g.translate(0, h / 2, 0); const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = true; parent.add(o); return o; };
  // room: wall base, a framed plan on the left wall, side table between the waiting chairs
  box(6.8, 0.1, 0.02, M.base, 0.1, 0.02, -2.34, scene, false); box(0.02, 0.1, 5.0, M.base, -3.34, 0.02, 0.2, scene, false);
  box(0.03, 0.7, 0.9, M.blk, -3.36, 1.3, 1.65, scene, false); box(0.035, 0.6, 0.8, M.paper, -3.355, 1.35, 1.65, scene, false);
  cyl(0.2, 0.03, M.oak, -2.9, 0.4, 1.65); cyl(0.025, 0.4, M.chrome, -2.9, 0, 1.65); box(0.2, 0.015, 0.26, M.paper, -2.9, 0.43, 1.65, scene, false);
  // desk front: horizontal reveal, steel corner guards, lit strip under the transaction top, edge banding
  box(2.2, 0.012, 0.012, M.kick, -0.5, 0.52, 0.93, P.front, false); box(1.0, 0.012, 0.012, M.kick, 1.1, 0.4, 0.93, P.front, false); for (const x of [-1.6, 0.6]) box(0.03, 1.05, 0.06, M.chrome, x, 0, 0.9, P.front, false); box(0.03, 0.8, 0.06, M.chrome, 1.6, 0, 0.9, P.front, false);
  box(2.2, 0.02, 0.012, M.led, -0.5, 1.02, 0.93, P.front, false); box(0.9, 0.16, 0.012, M.blue, -0.5, 0.72, 0.93, P.front, false);
  // transaction top: sign-in tablet on a stand, pen cup, sanitiser, card reader. Lower counter: clipboard
  { const t = box(0.26, 0.18, 0.012, M.blk, 0.1, 1.12, 0.84, P.ttop, false); t.rotation.x = 0.5; box(0.04, 0.08, 0.04, M.chrome, 0.1, 1.1, 0.8, P.ttop, false); }
  cyl(0.04, 0.1, M.blk, -1.35, 1.1, 0.82, P.ttop); for (const dx of [-0.012, 0.012]) cyl(0.006, 0.17, M.blue, -1.35 + dx, 1.1, 0.82, P.ttop); cyl(0.035, 0.13, M.paper, -0.9, 1.1, 0.8, P.ttop); cyl(0.012, 0.04, M.blue, -0.9, 1.23, 0.8, P.ttop);
  box(0.24, 0.012, 0.32, M.edge, 0.95, 0.85, 0.8, P.ltop, false); box(0.21, 0.014, 0.28, M.paper, 0.95, 0.852, 0.79, P.ltop, false); box(0.1, 0.05, 0.16, M.blk, 1.35, 0.85, 0.8, P.ltop, false);
  // worktop: cable grommets, keyboard, mouse, phone, label printer
  for (const x of [-0.9, 0.5]) cyl(0.035, 0.006, M.blk, x, 0.74, 0.66, P.work); box(0.42, 0.015, 0.14, M.blk, -0.5, 0.74, 0.3, P.work, false); box(0.06, 0.02, 0.1, M.blk, -0.15, 0.74, 0.3, P.work, false); box(0.16, 0.06, 0.2, M.blk, 0.6, 0.74, 0.4, P.work, false); box(0.2, 0.14, 0.2, M.paper, -1.25, 0.74, 0.42, P.work, false);
  // drawer pulls on the staff side
  for (const x of [-1.15, 1.15]) for (const y of [0.23, 0.43, 0.63]) box(0.2, 0.015, 0.02, M.chrome, x, y, 0.17, P.carc, false);
  // back counter: bar pulls on every door, backsplash, gooseneck tap, soap, glove boxes, adjustable feet
  for (const x of [-1.05, -0.35, 0.35, 1.05]) box(0.016, 0.22, 0.02, M.chrome, x + (x < 0 ? 0.24 : -0.24), 0.55, -1.735, P.base, false);
  box(2.84, 0.3, 0.02, M.stone, 0, 0.92, -2.35, P.base, false); cyl(0.014, 0.26, M.chrome, 0.7, 0.92, -2.24, P.base); box(0.024, 0.02, 0.16, M.chrome, 0.7, 1.17, -2.17, P.base, false); cyl(0.03, 0.12, M.paper, 0.4, 0.92, -2.22, P.base);
  for (const x of [-1.1, -0.85]) box(0.2, 0.1, 0.12, M.seat, x, 0.92, -2.2, P.base, false); box(0.3, 0.02, 0.22, M.steel, -0.3, 0.92, -2.05, P.base, false);
  // uppers: door reveals, pulls, a lit strip underneath
  for (const x of [-0.7, 0, 0.7]) box(0.012, 0.68, 0.012, M.kick, x, 1.51, -2.008, P.upper, false); for (const x of [-0.78, -0.62, -0.08, 0.08, 0.62, 0.78]) box(0.016, 0.16, 0.02, M.chrome, x, 1.56, -2.0, P.upper, false);
  box(2.7, 0.015, 0.03, M.led, 0, 1.485, -2.06, P.upper, false); box(2.8, 0.02, 0.36, M.edge, 0, 2.2, -2.18, P.upper, false);
  // chair legs
  for (const [x, z] of [[-2.9, 1.3], [-2.9, 2.0]]) for (const [dx, dz] of [[-0.2, -0.2], [0.2, -0.2], [-0.2, 0.2], [0.2, 0.2]]) box(0.03, 0.42, 0.03, M.chrome, x + dx, 0, z + dz, scene, false);

  let W = 1, Hh = 1, want = 0, f = [0, 0, 0, 0], vis = false, raf = 0, last = performance.now(), camNow = CAMS[0].slice(), ex = 0, eb = 0;
  const v = new THREE.Vector3();
  const resize = () => { W = stage.clientWidth; Hh = stage.clientHeight; if (!W || !Hh) return; renderer.setSize(W, Hh, false); camera.aspect = W / Hh; camera.updateProjectionMatrix(); };
  resize(); new ResizeObserver(() => { resize(); loop(); }).observe(stage);
  const put = (el, x, y, z) => { v.set(x, y, z).project(camera); el.style.transform = `translate(${((v.x + 1) / 2 * W).toFixed(1)}px, ${((1 - v.y) / 2 * Hh).toFixed(1)}px) translate(-50%, -100%)`; };
  function frame(now) {
    raf = 0; const dt = Math.min(0.05, (now - last) / 1000); last = now; let moving = false; const k = Math.min(1, dt * 4);
    for (let i = 0; i < 4; i++) { const t = i === want ? 1 : 0; if (Math.abs(t - f[i]) > 0.002) { f[i] += (t - f[i]) * Math.min(1, dt * 5); moving = true; } else f[i] = t; }
    const exT = [0, 1, 0.6, 0][want], ebT = [0, 0.25, 1, 0][want]; ex += (exT - ex) * k; eb += (ebT - eb) * k;
    const narrow = W / Hh < 1, C = CAMS[want]; for (let i = 0; i < 6; i++) camNow[i] += (C[i] - camNow[i]) * Math.min(1, dt * 3.2);
    const [tx, ty, tz, az, po, di] = camNow, D = di * (narrow ? 1.08 : 1), sway = Math.sin(now / 2600) * 0.03;
    camera.position.set(tx + D * Math.sin(po) * Math.sin(az + sway), ty + D * Math.cos(po), tz + D * Math.sin(po) * Math.cos(az + sway)); camera.lookAt(tx, ty, tz);
    for (const key in P) { const g = P[key], o = g.userData.off, e = key === 'base' || key === 'upper' ? eb : ex; g.position.set(o[0] * e, o[1] * e, o[2] * e); }
    const pulse = 0.65 + 0.35 * Math.sin(now / 280);
    M.plate.emissiveIntensity = 0.2 + 2.4 * f[2] * pulse; M.cable.emissiveIntensity = 0.2 + 2 * f[2]; M.drain.emissiveIntensity = 0.1 + 2 * f[2] * pulse; M.back.emissiveIntensity = 0.1 + 1.5 * f[2];
    M.led.emissiveIntensity = 0.3 + 3 * f[3]; M.pend.emissiveIntensity = 0.8 + 2.4 * f[3]; lamp.intensity = 12 + 9 * f[3]; pool.material.opacity = 0.8 + 0.2 * f[3];
    renderer.render(scene, camera);
    put(names[0], 0, 1.75, 0.6); put(names[1], 0, 2.75, -2.2); names.forEach((n) => { n.style.opacity = String(f[0]); });
    tags.forEach((el, i) => { const [, st, a, key] = TAGS[i], o = key ? P[key].position : { x: 0, y: 0, z: 0 }; put(el, a[0] + o.x, a[1] + o.y, a[2] + o.z); el.style.opacity = String(f[st]); });
    if (vis && !document.hidden) loop();
  }
  function loop() { if (!raf) { last = performance.now(); raf = requestAnimationFrame(frame); } }
  new IntersectionObserver((es) => { vis = es[0].isIntersecting; if (vis) loop(); }).observe(stage);
  loop();
  return { focus(i) { if (i === want) return; want = i; loop(); } };
}

function boot() {
  if (document.querySelector('[data-mw3d]')) return;
  const steps = document.querySelector('ol.sv-steps'); if (!steps) return;
  const sec = steps.closest('section'), lis = [...steps.children];
  const stage = document.createElement('div'); stage.className = 'mw3d'; stage.dataset.mw3d = ''; stage.setAttribute('aria-hidden', 'true');
  stage.innerHTML = '<canvas></canvas><span class="mw3d-name">Reception desk</span><span class="mw3d-name">Back counter</span>' + TAGS.map((t) => `<span class="mw3d-tag">${t[0]}</span>`).join('');
  const wrap = document.createElement('div'); wrap.className = 'mw3d-wrap'; steps.before(wrap); wrap.append(stage, steps);
  let api; try { api = build(stage); } catch (e) { stage.remove(); return; }
  sec.classList.add('mw3d-on');
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  let q = 0; const run = () => { q = 0; const mid = innerHeight * (innerWidth < 900 ? 0.74 : 0.5); let best = 0;
    lis.forEach((li, i) => { if (li.getBoundingClientRect().top < mid) best = i + 1; });
    lis.forEach((li, i) => li.classList.toggle('on', i + 1 === best)); api.focus(best); };
  addEventListener('scroll', () => { if (!q) q = requestAnimationFrame(run); }, { passive: true }); addEventListener('resize', run); run();
}
boot(); document.addEventListener('astro:page-load', boot);
