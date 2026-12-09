// Telehealth: one consult room and the exam room next door, in 3D. Opens finished and furnished with both rooms named;
// each of the six points in "What makes a room work on camera" lights the part of the room it is about as you scroll.
import * as THREE from '/medico-website/vendor/three-0.170.0.module.min.js';

const TAGS = ['STC 50 wall, built to the structure', 'Gaskets and a drop seal', 'CAC 40 ceiling tiles', 'Soft light in front', 'Network point at the desk', 'Exam room down the hall'];
// camera per point: [target x, y, z, azimuth, polar from vertical, distance]; index 0 = the opening view
const CAMS = [[1.6, 0.8, 0.2, -0.5, 0.86, 17], [1.75, 1.6, 0, -0.25, 0.95, 15], [0.2, 0.9, 0.8, -0.15, 0.95, 12.5], [0.4, 1.6, 0, -0.5, 0.7, 15], [-0.2, 1.1, -0.6, -0.3, 0.95, 11], [0.2, 0.7, -0.9, -0.1, 0.95, 10], [2.6, 0.9, 0, -0.2, 0.85, 14]];
const lerp = (a, b, t) => a + (b - a) * t;
function radial(c0, c1) { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'), r = g.createRadialGradient(64, 64, 2, 64, 64, 64); r.addColorStop(0, c0); r.addColorStop(1, c1); g.fillStyle = r; g.fillRect(0, 0, 128, 128); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
function plankTex(base, line, n = 8, tile = false) { const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'); g.fillStyle = base; g.fillRect(0, 0, 256, 256); g.strokeStyle = line; g.lineWidth = 1.5; const st = 256 / n; for (let i = 0; i <= n; i++) { g.beginPath(); g.moveTo(0, i * st); g.lineTo(256, i * st); g.stroke(); } if (tile) for (let i = 0; i <= n; i++) { g.beginPath(); g.moveTo(i * st, 0); g.lineTo(i * st, 256); g.stroke(); } else for (let i = 0; i < n; i++) { const x = ((i * 97) % 200) + 20; g.beginPath(); g.moveTo(x, i * st); g.lineTo(x, (i + 1) * st); g.stroke(); g.globalAlpha = 0.06; g.fillStyle = i % 2 ? '#000' : '#fff'; g.fillRect(0, i * st, 256, st); g.globalAlpha = 1; } const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t; }
function screenTex() { const c = document.createElement('canvas'); c.width = 256; c.height = 160; const g = c.getContext('2d'); g.fillStyle = '#0c4379'; g.fillRect(0, 0, 256, 160); g.fillStyle = '#1a73bb'; g.fillRect(12, 12, 160, 136); g.fillStyle = '#7cc0f0'; g.fillRect(184, 12, 60, 40); g.fillStyle = '#bfe2fb'; for (let i = 0; i < 9; i++) g.fillRect(30 + i * 14, 80 - (i % 3) * 12 - 8, 8, 16 + (i % 3) * 24); g.fillStyle = '#17d38f'; g.beginPath(); g.arc(214, 120, 12, 0, 7); g.fill(); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }

function build(stage) {
  const canvas = stage.querySelector('canvas'), tagEl = stage.querySelector('.th3d-tag'), names = [...stage.querySelectorAll('.th3d-name')];
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(2, devicePixelRatio || 1)); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(30, 1, 0.1, 200);
  scene.add(new THREE.HemisphereLight(0x8fb2de, 0x0c1a2e, 0.35));
  const sun = new THREE.DirectionalLight(0xbcd6ff, 0.9); sun.position.set(-6, 12, 8); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -8, right: 8, top: 8, bottom: -8, near: 1, far: 40 }); sun.shadow.radius = 5; sun.shadow.bias = -4e-4; scene.add(sun);
  const mat = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.6, ...o });
  const glow = (c, e, i) => mat(c, { emissive: e, emissiveIntensity: i });
  const M = { slab: mat('#060f1e'), rim: glow('#1a73bb', '#1a73bb', 2), shell: mat('#0c2b4f', { roughness: 0.45 }), panel: glow('#f4efe4', '#ffdba6', 0.34), cap: mat('#0c4379'),
    oak: glow('#d9b98c', '#ffc97a', 0.22), vinyl: glow('#e6ecf1', '#ffe2b8', 0.2), mill: glow('#b98d5d', '#b98d5d', 0.15), white: glow('#ffffff', '#fff2dc', 0.3), dark: mat('#1d2a3a'),
    seat: glow('#1a73bb', '#1a73bb', 0.2), steel: mat('#cdd5dc', { metalness: 0.6, roughness: 0.3 }), leaf: mat('#3f8f4a'), pot: mat('#e9e4dc'),
    batt: glow('#f0c46a', '#f0a34a', 0.1), seal: glow('#0c4379', '#7cc0f0', 0), tile: new THREE.MeshStandardMaterial({ color: '#f7f9fb', emissive: '#bfe2fb', emissiveIntensity: 0.25, transparent: true, opacity: 0, roughness: 0.8 }),
    light: glow('#ffffff', '#fff1d6', 0.6), cable: glow('#1a73bb', '#7cc0f0', 0.2), plate: glow('#ffffff', '#7cc0f0', 0.2), glass: new THREE.MeshStandardMaterial({ color: '#bfe2fb', transparent: true, opacity: 0.3, roughness: 0.05, depthWrite: false }),
    screen: new THREE.MeshBasicMaterial({ map: screenTex() }), bed: glow('#2c7fa3', '#2c7fa3', 0.15), struct: mat('#33475e', { transparent: true, opacity: 0 }) };
  const box = (w, h, d, m, x, y, z, sh = true, parent = scene) => { const g = new THREE.BoxGeometry(w, h, d); g.translate(0, h / 2, 0); const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = sh; o.receiveShadow = true; parent.add(o); return o; };
  const cyl = (r, h, m, x, y, z) => { const g = new THREE.CylinderGeometry(r, r, h, 20); g.translate(0, h / 2, 0); const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = true; scene.add(o); return o; };
  const H = 2.5;
  // plinth. Consult room x -1.75..1.75, exam room x 1.75..5.0, both z -1.9..1.9, corridor in front to z 3.3
  box(8.4, 0.3, 6.8, M.slab, 1.6, -0.3, 0.6, false); box(8.5, 0.04, 6.9, M.rim, 1.6, -0.32, 0.6, false);
  { const s = new THREE.Mesh(new THREE.PlaneGeometry(18, 15), new THREE.MeshBasicMaterial({ map: radial('rgba(0,0,0,0.6)', 'rgba(0,0,0,0)'), transparent: true, depthWrite: false })); s.rotation.x = -Math.PI / 2; s.position.set(1.9, -0.34, 0.9); scene.add(s); }
  { const pk = plankTex('#d9b98c', 'rgba(90,60,30,0.35)', 9); pk.repeat.set(2, 2); M.oak.map = pk; M.oak.color.set('#ffffff'); const tl = plankTex('#e6ecf1', 'rgba(60,80,100,0.28)', 6, true); tl.repeat.set(2, 2); M.vinyl.map = tl; M.vinyl.color.set('#ffffff'); }
  box(3.5, 0.04, 3.8, M.oak, 0, 0, 0, false); box(3.25, 0.04, 3.8, M.vinyl, 3.375, 0, 0, false); box(6.75, 0.04, 1.4, M.oak, 1.625, 0, 2.6, false);
  // walls: back and left are the navy shell; the shared wall is the acoustic one
  box(6.95, H, 0.2, M.shell, 1.625, 0, -2.0); box(0.2, 1.0, 4.0, M.shell, -1.85, 0, 0); box(0.24, 0.05, 4.0, M.cap, -1.85, 1.0, 0, false); box(0.2, H, 4.0, M.shell, 5.1, 0, 0);
  const shared = box(0.1, H, 3.8, M.panel, 1.67, 0, 0), shared2 = box(0.1, H, 3.8, M.panel, 1.83, 0, 0), batt = box(0.06, H, 3.8, M.batt, 1.75, 0, 0, false);
  const up = [box(0.1, 1.1, 3.8, M.struct, 1.67, H, 0, false), box(0.1, 1.1, 3.8, M.struct, 1.83, H, 0, false), box(0.06, 1.1, 3.8, M.batt, 1.75, H, 0, false)], deck = box(7.2, 0.18, 4.2, M.struct, 1.6, H + 1.1, 0, false);
  up[2].material = M.batt.clone(); up[2].material.transparent = true; up[2].material.opacity = 0;
  // front wall, cut low, with a hinged door into each room
  for (const [a, b] of [[-1.75, -0.55], [0.45, 2.25], [3.25, 5.0]]) { box(b - a, 1.0, 0.12, M.panel, (a + b) / 2, 0, 1.9); box(b - a + 0.04, 0.05, 0.16, M.cap, (a + b) / 2, 1.0, 1.9, false); }
  const door = new THREE.Group(); door.position.set(-0.55, 0, 1.9); scene.add(door); box(1.0, 2.05, 0.06, M.white, 0.5, 0, 0, true, door); box(0.4, 0.7, 0.07, M.glass, 0.5, 1.1, 0, false, door);
  const seals = [box(0.06, 2.1, 0.14, M.seal, -0.58, 0, 1.9, false), box(0.06, 2.1, 0.14, M.seal, 0.48, 0, 1.9, false), box(1.0, 0.05, 0.1, M.seal, -0.05, 0.02, 1.9, false)];
  const door2 = new THREE.Group(); door2.position.set(2.25, 0, 1.9); door2.rotation.y = 1.1; scene.add(door2); box(1.0, 2.05, 0.06, M.white, 0.5, 0, 0, true, door2);
  // consult room: desk on the back wall, screen with a camera on it, a soft light above, two chairs, shelf, plant, a window off to the side
  box(1.7, 0.74, 0.7, M.mill, -0.2, 0, -1.5); box(1.76, 0.04, 0.74, M.white, -0.2, 0.74, -1.5);
  box(0.9, 0.55, 0.04, M.dark, -0.2, 0.92, -1.72); const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.84, 0.5), M.screen); scr.position.set(-0.2, 1.195, -1.695); scene.add(scr);
  box(0.06, 0.16, 0.06, M.dark, -0.2, 0.78, -1.72); box(0.12, 0.06, 0.06, M.dark, -0.2, 1.47, -1.7);
  const lamp = box(1.3, 0.1, 0.12, M.light, -0.2, 1.95, -1.84, false);
  const pool = new THREE.Mesh(new THREE.PlaneGeometry(3.4, 3.4), new THREE.MeshBasicMaterial({ map: radial('rgba(255,226,170,0.75)', 'rgba(255,226,170,0)'), transparent: true, depthWrite: false })); pool.rotation.x = -Math.PI / 2; pool.position.set(-0.2, 0.05, -0.6); scene.add(pool);
  const chair = (x, z, ry, m) => { const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; box(0.5, 0.1, 0.5, m, 0, 0.42, 0, true, g); box(0.5, 0.5, 0.08, m, 0, 0.5, 0.22, true, g); box(0.06, 0.42, 0.06, M.steel, 0, 0, 0, true, g); box(0.5, 0.04, 0.5, M.steel, 0, 0, 0, true, g); scene.add(g); };
  chair(-0.2, -0.75, 0, M.seat); chair(1.0, 0.6, 2.4, M.dark); chair(0.2, 0.9, 2.9, M.dark);
  box(0.4, 1.8, 1.1, M.mill, -1.5, 0, 0.9); for (const y of [0.5, 1.0, 1.5]) box(0.36, 0.03, 1.0, M.white, -1.48, y, 0.9, false);
  cyl(0.16, 0.36, M.pot, 1.3, 0, -1.5); { const l = new THREE.Mesh(new THREE.SphereGeometry(0.26, 14, 10), M.leaf); l.position.set(1.3, 0.58, -1.5); l.castShadow = true; scene.add(l); }
  const plate = box(0.12, 0.12, 0.03, M.plate, 0.45, 0.3, -1.88, false), cable = [box(0.03, 0.03, 0.34, M.cable, 0.45, 0.3, -1.72, false), box(0.03, 0.5, 0.03, M.cable, 0.45, 0.3, -1.56, false)];
  // exam room next door: exam bed, sink cabinet, stool, wall cabinet
  box(0.7, 0.55, 1.8, M.white, 3.0, 0, -0.6); box(0.74, 0.14, 1.86, M.bed, 3.0, 0.55, -0.6); box(0.6, 0.08, 0.4, M.white, 3.0, 0.7, -1.3);
  box(1.5, 0.86, 0.6, M.white, 4.2, 0, -1.6); box(1.54, 0.04, 0.64, M.white, 4.2, 0.86, -1.6); box(0.4, 0.03, 0.34, M.steel, 4.4, 0.9, -1.6, false); box(1.5, 0.6, 0.34, M.mill, 4.2, 1.5, -1.73);
  cyl(0.19, 0.06, M.dark, 4.1, 0.5, 0.2); cyl(0.03, 0.5, M.steel, 4.1, 0, 0.2);
  const pool2 = pool.clone(); pool2.material = pool.material.clone(); pool2.position.set(3.4, 0.05, -0.2); scene.add(pool2);
  const lights = [new THREE.PointLight(0xffd9a0, 9, 9, 1.6), new THREE.PointLight(0xffd9a0, 7, 9, 1.6)]; lights[0].position.set(0, 2.6, 0); lights[1].position.set(3.4, 2.6, 0); scene.add(...lights);
  // acoustic ceiling over the consult room: 0.6 m tiles that settle in for point 3
  const tiles = []; for (let i = 0; i < 6; i++) for (let j = 0; j < 6; j++) { const t = box(0.56, 0.03, 0.6, M.tile, -1.46 + i * 0.585, H, -1.6 + j * 0.635, false); t.userData = { i, j }; tiles.push(t); }

  // ---- detail pass: hardware, desk kit, fittings, finishes
  M.fabric = glow('#2f5f8f', '#1a73bb', 0.12); M.frame = mat('#0c2b4f'); M.art = glow('#bfe2fb', '#7cc0f0', 0.25); M.chrome = mat('#e8eef3', { metalness: 0.9, roughness: 0.18 }); M.blk = mat('#0e1620', { roughness: 0.4 }); M.paper = glow('#ffffff', '#ffffff', 0.25); M.red = mat('#c9463d'); M.base = mat('#0c4379');
  // wall base along every wall inside both rooms
  box(3.5, 0.1, 0.02, M.base, 0, 0.02, -1.89, false); box(3.25, 0.1, 0.02, M.base, 3.375, 0.02, -1.89, false); box(0.02, 0.1, 3.8, M.base, -1.74, 0.02, 0, false); box(0.02, 0.1, 3.8, M.base, 1.61, 0.02, 0, false); box(0.02, 0.1, 3.8, M.base, 1.89, 0.02, 0, false); box(0.02, 0.1, 3.8, M.base, 4.99, 0.02, 0, false);
  // acoustic fabric panels behind the desk, and two framed prints on the shared wall
  for (const x of [-1.35, 0.85]) box(0.62, 1.3, 0.04, M.fabric, x, 0.75, -1.88, false);
  for (const z of [-0.2, 0.75]) { box(0.03, 0.62, 0.5, M.frame, 1.6, 1.15, z, false); box(0.035, 0.52, 0.4, M.art, 1.598, 1.2, z, false); }
  // door hardware: lever, hinges, closer, sign plate
  box(0.14, 0.03, 0.05, M.chrome, 0.86, 1.0, 0.05, false, door); box(0.14, 0.03, 0.05, M.chrome, 0.86, 1.0, -0.05, false, door); for (const y of [0.25, 1.0, 1.8]) box(0.03, 0.12, 0.08, M.chrome, 0.01, y, 0, false, door); box(0.3, 0.05, 0.06, M.chrome, 0.2, 1.98, -0.05, false, door); box(0.22, 0.12, 0.012, M.frame, 0.5, 1.6, 0.036, false, door);
  box(0.14, 0.03, 0.05, M.chrome, 0.86, 1.0, 0.05, false, door2); for (const y of [0.25, 1.0, 1.8]) box(0.03, 0.12, 0.08, M.chrome, 0.01, y, 0, false, door2);
  // desk kit: keyboard, mouse, laptop, headset stand, lens on the camera, drawer pedestal with pulls, cable tray
  box(0.42, 0.015, 0.14, M.blk, -0.2, 0.78, -1.38, false); box(0.06, 0.02, 0.1, M.blk, 0.14, 0.78, -1.38, false); box(0.34, 0.012, 0.24, M.chrome, -0.82, 0.78, -1.45, false); { const l = box(0.34, 0.22, 0.012, M.blk, -0.82, 0.79, -1.57, false); l.rotation.x = -0.25; }
  { const lens = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 0.03, 12), M.chrome); lens.rotation.x = Math.PI / 2; lens.position.set(-0.2, 1.5, -1.66); scene.add(lens); const dot = new THREE.Mesh(new THREE.SphereGeometry(0.008, 8, 6), new THREE.MeshBasicMaterial({ color: '#17d38f' })); dot.position.set(-0.15, 1.5, -1.665); scene.add(dot); }
  cyl(0.05, 0.02, M.blk, 0.45, 0.78, -1.5); cyl(0.012, 0.24, M.chrome, 0.45, 0.8, -1.5); { const hs = new THREE.Mesh(new THREE.TorusGeometry(0.09, 0.014, 8, 20, Math.PI), M.blk); hs.position.set(0.45, 1.04, -1.5); scene.add(hs); }
  box(0.42, 0.58, 0.6, M.white, 0.4, 0.12, -1.5, false); for (const y of [0.2, 0.39, 0.56]) { box(0.38, 0.005, 0.01, M.dark, 0.4, y, -1.195, false); box(0.12, 0.015, 0.02, M.chrome, 0.4, y + 0.08, -1.19, false); }
  box(0.9, 0.04, 0.1, M.steel, -0.4, 0.6, -1.8, false);
  // chair arms and a five-point base on the doctor's chair, coat hook, light switch, bin
  box(0.04, 0.16, 0.3, M.blk, -0.47, 0.52, -0.75, false); box(0.04, 0.16, 0.3, M.blk, 0.07, 0.52, -0.75, false); for (let k = 0; k < 5; k++) { const b = box(0.04, 0.03, 0.3, M.blk, -0.2, 0.01, -0.75, false); b.rotation.y = k * Math.PI * 0.4; }
  box(0.08, 0.12, 0.012, M.white, -1.2, 1.15, 1.83, false); cyl(0.13, 0.3, M.steel, 1.35, 0, 1.3);
  // shelf contents: binders and boxes on the cabinet
  for (const [y, n] of [[0.53, 5], [1.03, 4], [1.53, 3]]) for (let k = 0; k < n; k++) box(0.22, 0.26, 0.07, k % 2 ? M.seat : M.white, -1.46, y, 0.5 + k * 0.1, false);
  // exam room: wall diagnostic set, paper roll, pillow, glove boxes, sharps, tap, soap, stool base, step
  box(0.5, 0.3, 0.05, M.white, 2.6, 1.35, -1.87, false); for (const x of [2.45, 2.6, 2.75]) box(0.04, 0.18, 0.05, M.blk, x, 1.4, -1.83, false); cyl(0.06, 0.74, M.paper, 3.0, 0.72, -1.48).rotation.z = Math.PI / 2;
  box(0.5, 0.07, 0.3, M.paper, 3.0, 0.78, -1.25, false); box(0.6, 0.012, 1.5, M.paper, 3.0, 0.692, -0.45, false);
  for (const x of [3.7, 3.95]) box(0.2, 0.1, 0.12, M.seat, x, 1.1, -1.84, false); box(0.14, 0.2, 0.12, M.red, 4.75, 1.05, -1.84, false);
  cyl(0.014, 0.2, M.chrome, 4.4, 0.93, -1.78); { const sp = box(0.03, 0.02, 0.14, M.chrome, 4.4, 1.12, -1.72, false); } cyl(0.03, 0.12, M.white, 4.66, 0.9, -1.78);
  for (const x of [3.6, 4.1, 4.6]) { box(0.02, 0.56, 0.01, M.dark, x + 0.23, 1.52, -1.555, false); box(0.02, 0.12, 0.02, M.chrome, x, 1.56, -1.55, false); } for (const x of [3.7, 4.2, 4.7]) { box(0.02, 0.78, 0.01, M.dark, x + 0.13, 0.06, -1.295, false); box(0.02, 0.12, 0.02, M.chrome, x - 0.1, 0.6, -1.29, false); }
  for (let k = 0; k < 5; k++) { const b = box(0.035, 0.03, 0.26, M.chrome, 4.1, 0.01, 0.2, false); b.rotation.y = k * Math.PI * 0.4; } box(0.4, 0.18, 0.3, M.steel, 2.45, 0, -0.2);
  // corridor: wayfinding sign by each door and a handrail
  box(0.2, 0.1, 0.02, M.frame, 0.62, 0.72, 1.97, false); box(0.2, 0.1, 0.02, M.frame, 3.42, 0.72, 1.97, false); box(1.4, 0.04, 0.04, M.chrome, 1.35, 0.86, 1.99, false);
  // light fixtures that sit in the ceiling grid (shown with the tiles)
  const fix = [[-0.9, -0.3], [0.5, -0.3]].map(([x, z]) => { const o = box(0.56, 0.035, 1.2, M.light, x, H - 0.005, z, false); o.visible = false; return o; }); const diff = box(0.5, 0.04, 0.5, M.steel, -0.2, H - 0.008, 1.2, false); diff.visible = false;

  let W = 1, Hh = 1, cur = 0, f = [0, 0, 0, 0, 0, 0, 0], want = 0, vis = false, raf = 0, last = performance.now(), camNow = CAMS[0].slice();
  const v = new THREE.Vector3();
  const resize = () => { W = stage.clientWidth; Hh = stage.clientHeight; if (!W || !Hh) return; renderer.setSize(W, Hh, false); camera.aspect = W / Hh; camera.updateProjectionMatrix(); };
  resize(); new ResizeObserver(() => { resize(); loop(); }).observe(stage);
  const put = (el, x, y, z) => { v.set(x, y, z).project(camera); el.style.transform = `translate(${((v.x + 1) / 2 * W).toFixed(1)}px, ${((1 - v.y) / 2 * Hh).toFixed(1)}px) translate(-50%, -100%)`; };
  const ANCH = [[1.75, 3.7, 0], [-0.05, 2.2, 1.9], [0, 2.75, 0], [-0.2, 2.2, -1.8], [0.45, 0.9, -1.8], [3.4, 2.7, 0]];
  function frame(now) {
    raf = 0; const dt = Math.min(0.05, (now - last) / 1000); last = now; let moving = false;
    for (let i = 0; i < 7; i++) { const t = i === want ? 1 : 0, d = (t - f[i]) * Math.min(1, dt * 5); if (Math.abs(t - f[i]) > 0.002) { f[i] += d; moving = true; } else f[i] = t; }
    const narrow = W / Hh < 1; const C = CAMS[want]; for (let i = 0; i < 6; i++) { const d = (C[i] - camNow[i]) * Math.min(1, dt * 3.2); if (Math.abs(C[i] - camNow[i]) > 0.002) { camNow[i] += d; moving = true; } }
    const [tx, ty, tz, az, po, di] = camNow, D = di * (narrow ? 1.1 : 1), sway = Math.sin(now / 2600) * 0.03;
    camera.position.set(tx + D * Math.sin(po) * Math.sin(az + sway), ty + D * Math.cos(po), tz + D * Math.sin(po) * Math.cos(az + sway)); camera.lookAt(tx, ty, tz);
    // 1 wall to the structure: the acoustic wall rises past the ceiling line to the deck, its insulation glowing
    const a1 = f[1]; M.struct.opacity = 0.9 * a1; up[2].material.opacity = a1; up.forEach((o) => { o.scale.y = Math.max(a1, 1e-3); o.visible = a1 > 0.01; }); deck.visible = a1 > 0.01; M.batt.emissiveIntensity = 0.1 + 1.3 * a1; up[2].material.emissiveIntensity = 0.1 + 1.3 * a1;
    // 2 door: swings shut, the gaskets and drop seal light up
    door.rotation.y = lerp(1.15, 0, f[2]); M.seal.emissiveIntensity = 2.4 * f[2] * (0.7 + 0.3 * Math.sin(now / 300));
    // 3 ceiling tiles settle in
    M.tile.opacity = 0.92 * f[3]; tiles.forEach((t) => { const k = Math.max(0, Math.min(1, f[3] * 2.2 - (t.userData.i + t.userData.j) * 0.1)); t.position.y = H + (1 - k) * 1.4; t.visible = f[3] > 0.01; }); fix.forEach((o) => { o.visible = f[3] > 0.5; }); diff.visible = f[3] > 0.5;
    // 4 front light
    M.light.emissiveIntensity = 0.6 + 2.6 * f[4]; pool.material.opacity = 0.75 + 0.25 * f[4]; lights[0].intensity = 9 + 10 * f[4];
    // 5 network point
    M.plate.emissiveIntensity = 0.2 + 2.4 * f[5] * (0.6 + 0.4 * Math.sin(now / 260)); M.cable.emissiveIntensity = 0.2 + 2 * f[5];
    // 6 exam room next door
    lights[1].intensity = 7 + 12 * f[6]; pool2.material.opacity = 0.75 + 0.25 * f[6]; M.bed.emissiveIntensity = 0.15 + 0.5 * f[6];
    renderer.render(scene, camera);
    put(names[0], 0, 2.9, -1.2); put(names[1], 3.4, 2.9, -1.2); names[0].style.opacity = String(1 - Math.max(f[1], f[2], f[3], f[4], f[5])); names[1].style.opacity = String(1 - Math.max(f[1], f[3], f[6]));
    if (want > 0) put(tagEl, ...ANCH[want - 1]); tagEl.style.opacity = want > 0 ? String(f[want]) : '0';
    if (vis && !document.hidden) loop();
  }
  function loop() { if (!raf) { last = performance.now(); raf = requestAnimationFrame(frame); } }
  new IntersectionObserver((es) => { vis = es[0].isIntersecting; if (vis) loop(); }).observe(stage);
  loop();
  return { focus(i) { if (i === cur) return; cur = want = i; if (i > 0) tagEl.textContent = TAGS[i - 1]; loop(); } };
}

function boot() {
  const h = document.getElementById('sb-th-h'); if (!h || document.querySelector('[data-th3d]')) return;
  const sec = h.closest('section'), grid = sec.querySelector('.sb-grid'); if (!grid) return;
  const lis = [...grid.children];
  const stage = document.createElement('div'); stage.className = 'th3d'; stage.dataset.th3d = ''; stage.setAttribute('aria-hidden', 'true');
  stage.innerHTML = '<canvas></canvas><span class="th3d-name">Consult room</span><span class="th3d-name">Exam room</span><span class="th3d-tag"></span>';
  const wrap = document.createElement('div'); wrap.className = 'th3d-wrap'; grid.before(wrap); wrap.append(stage, grid);
  let api; try { api = build(stage); } catch (e) { stage.remove(); wrap.classList.add('th3d-off'); return; }
  sec.classList.add('th3d-on');
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  let q = 0; const run = () => { q = 0; const mid = innerHeight * (innerWidth < 900 ? 0.72 : 0.5); let best = 0;
    const r0 = lis[0].getBoundingClientRect(), rN = lis[lis.length - 1].getBoundingClientRect();
    if (r0.top < mid && rN.bottom > mid - 40) { best = 1; lis.forEach((li, i) => { if (li.getBoundingClientRect().top < mid) best = i + 1; }); }
    else if (rN.bottom <= mid - 40) best = lis.length;
    lis.forEach((li, i) => li.classList.toggle('on', i + 1 === best)); api.focus(best); };
  addEventListener('scroll', () => { if (!q) q = requestAnimationFrame(run); }, { passive: true }); addEventListener('resize', run); run();
}
boot(); document.addEventListener('astro:page-load', boot);
