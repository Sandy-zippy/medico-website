// Small 3D kit for the Equipment page clips: materials, primitives, flowing service lines, and an offline renderer
// that averages many jittered light samples per frame so shadows and corners come out soft.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
export { THREE };
export const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const ease = x => { x = cl(x); return x * x * (3 - 2 * x); };
export const mix = (a, b, k) => a + (b - a) * k;
export const BG = '#e6eef6';
const M = (c, r = .6, m = 0, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: m, ...o });
function planks() {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 1024; const g = c.getContext('2d'); let s = 7; const R = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 8; i++) { const y = i * 128, off = R() * 700; for (let k = -1; k < 3; k++) { const x = k * 700 + off; const l = 50 + R() * 9; g.fillStyle = `hsl(${31 + R() * 4},${30 + R() * 6}%,${l}%)`; g.fillRect(x, y, 700, 128);
    for (let n = 0; n < 34; n++) { g.fillStyle = `hsla(28,30%,${42 + R() * 14}%,${.05 + R() * .09})`; g.fillRect(x, y + R() * 128, 700, 1 + R() * 2.5) } g.fillStyle = 'rgba(70,48,30,.35)'; g.fillRect(x, y, 2, 128) } g.fillStyle = 'rgba(70,48,30,.35)'; g.fillRect(0, y, 1024, 2) }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
const wood = planks();
export const mat = {
  wall: M('#f4f6f8', .9), wallcut: M('#b9c7d6', .9), slab: M('#c6ced7', .95), white: M('#fbfcfd', .35), steel: M('#c3cad1', .28, .85), dsteel: M('#7f8994', .35, .8), dark: M('#1d2836', .45), navy: M('#0c4379', .5), blue: M('#1a73bb', .45),
  pad: M('#2a5f8f', .55), top: M('#e9edf0', .3), oak: M('#c79f73', .55), glass: new THREE.MeshStandardMaterial({ color: '#cfe4f5', roughness: .08, metalness: 0, transparent: true, opacity: .2, depthWrite: false }),
  floor: M('#ffffff', .55, 0, { map: wood }), tile: M('#b9c5cf', .5), screen: M('#0c2036', .2, 0, { emissive: '#1a73bb', emissiveIntensity: .35 }), lead: M('#5d6b7b', .5, .4), stud: M('#d9b98c', .8), card: M('#c69c6d', .85), green: M('#5b8a63', .8), rubber: M('#39434f', .8), kraft: M('#dfe9f2', .7),
};
export const m2 = (c, r, m, o) => M(c, r, m, o);
const fin = (g, m, x, y, z) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = m !== mat.glass; o.receiveShadow = true; return o };
// box by size and centre-bottom position
export const box = (w, h, d, m, x = 0, y = 0, z = 0, r = .015) => fin(r ? new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w / 2.01, h / 2.01, d / 2.01)) : new THREE.BoxGeometry(w, h, d), m, x, y + h / 2, z);
export const cyl = (r, h, m, x = 0, y = 0, z = 0, r2 = r, s = 40) => fin(new THREE.CylinderGeometry(r2, r, h, s), m, x, y + h / 2, z);
export const ball = (r, m, x, y, z) => fin(new THREE.SphereGeometry(r, 32, 20), m, x, y, z);
export const grp = (...k) => { const g = new THREE.Group(); g.add(...k); return g };
export const V = (x, y, z) => new THREE.Vector3(x, y, z);
export function path(pts, rad = .09) { // polyline with rounded corners
  const c = new THREE.CurvePath(); let p = V(...pts[0]);
  for (let i = 1; i < pts.length; i++) { const q = V(...pts[i]); if (i === pts.length - 1) { c.add(new THREE.LineCurve3(p, q)); break }
    const n = V(...pts[i + 1]), a = q.clone().add(p.clone().sub(q).setLength(Math.min(rad, p.distanceTo(q) / 2))), b = q.clone().add(n.clone().sub(q).setLength(Math.min(rad, n.distanceTo(q) / 2)));
    c.add(new THREE.LineCurve3(p, a)); c.add(new THREE.QuadraticBezierCurve3(a, q, b)); p = b }
  return c;
}
export const pipe = (pts, r, m, rad) => fin(new THREE.TubeGeometry(path(pts, rad), 120, r, 14), m, 0, 0, 0);
export const SV = { water: '#1a86e0', drain: '#5c6f85', air: '#35c3d6', power: '#f39a1f', data: '#7b5cd6', gas: '#2fa56b' };
// a service line: draws itself on, then pulses travel along it
export function flow(kind, pts, r = .028, rad = .1) {
  const g = new THREE.TubeGeometry(path(pts, rad), 220, r, 14), len = path(pts, rad).getLength(), u = { g: { value: 0 }, p: { value: 0 }, L: { value: len } };
  const m = M(SV[kind], .35); m.onBeforeCompile = s => { Object.assign(s.uniforms, { uG: u.g, uP: u.p, uL: u.L });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying float vU;').replace('#include <uv_vertex>', '#include <uv_vertex>\nvU=uv.x;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vU;uniform float uG,uP,uL;').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\nif(vU>uG)discard;float q=fract(vU*uL/.42-uP);float k=smoothstep(.0,.25,q)*(1.-smoothstep(.3,.55,q));totalEmissiveRadiance+=mix(diffuseColor.rgb*.25,vec3(1.)*.75+diffuseColor.rgb*.5,k);') };
  m.defines = { USE_UV: '' }; const o = fin(g, m, 0, 0, 0); o.castShadow = false; o.set = (grow, phase) => { u.g.value = grow; u.p.value = phase; o.visible = grow > .002 }; return o;
}
// floor slab with an optional trench, back wall and left wall, all cut like a model
export function room({ w = 4.2, d = 3.2, h = 2.5, floor = mat.floor, trench, left = true, back = true, th = .34 }) {
  const g = new THREE.Group(), s = new THREE.Shape([[-w / 2, -d / 2], [w / 2, -d / 2], [w / 2, d / 2], [-w / 2, d / 2]].map(p => new THREE.Vector2(p[0], -p[1])));
  const flat = (m, y0, t) => { const e = new THREE.ExtrudeGeometry(s, { depth: t, bevelEnabled: false }); e.rotateX(-Math.PI / 2); const o = fin(e, m, 0, y0, 0); return o };
  if (trench) { const [x0, x1, z0, z1] = trench, p = new THREE.Path([[x0, z0], [x1, z0], [x1, z1], [x0, z1]].map(q => new THREE.Vector2(q[0], -q[1]))); s.holes.push(p) }
  const f = flat(floor, -.04, .04); { const a = f.geometry.attributes.uv; for (let i = 0; i < a.count; i++) a.setXY(i, a.getX(i) * .42, a.getY(i) * .42) } g.add(f, flat(mat.slab, -.04 - th, th));
  if (trench) g.add(box(w - .02, .03, d - .02, mat.slab, 0, -.05 - th, 0, 0));
  if (back) g.add(box(w + .12, h, .12, mat.wall, -.06, 0, -d / 2 - .06, 0), box(w + .125, .03, .125, mat.wallcut, -.06, h, -d / 2 - .06, 0), box(w, .09, .015, mat.white, 0, 0, -d / 2 + .008, 0));
  if (left) g.add(box(.12, h, d, mat.wall, -w / 2 - .06, 0, 0, 0), box(.125, .03, d, mat.wallcut, -w / 2 - .06, h, 0, 0), box(.015, .09, d, mat.white, -w / 2 + .008, 0, 0, 0));
  return g;
}
export function cabinet(w, h, d, n, m = mat.white, top = mat.top) { const g = grp(box(w, h - .1, d - .02, m, 0, .1, 0, .004), box(w - .02, .1, d - .1, mat.dark, 0, 0, -.03, 0)); if (top) g.add(box(w + .03, .04, d + .03, top, 0, h, .01, .008));
  for (let i = 0; i < n; i++) { const cw = w / n; g.add(box(cw - .012, h - .125, .02, m, -w / 2 + cw * (i + .5), .112, d / 2, .005), box(.012, .14, .02, mat.dsteel, -w / 2 + cw * (i + .5) + cw * .38, h - .28, d / 2 + .018, .004)) } return g }
const DIR = []; { const N = 64; for (let i = 0; i < N; i++) { const h = i * .618034 % 1, v = (i + .5) / N, y = Math.sqrt(1 - v * .86), r = Math.sqrt(1 - y * y), a = h * 6.28318; DIR.push([Math.cos(a) * r, y, Math.sin(a) * r]) } }
export function studio({ W, H, cam, look, fov = 24, exposure = 1 }) {
  const R = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true }); R.setSize(W, H, false); document.body.style.margin = 0; document.body.append(R.domElement);
  R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap; R.toneMapping = THREE.NoToneMapping;
  const S = new THREE.Scene(); S.background = new THREE.Color(BG); const C = new THREE.PerspectiveCamera(fov, W / H, .5, 60);
  const gnd = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.ShadowMaterial({ color: '#0c2744', opacity: .3 })); gnd.rotation.x = -Math.PI / 2; gnd.position.y = -.4; gnd.receiveShadow = true; S.add(gnd);
  const mk = (i, sz) => { const l = new THREE.DirectionalLight('#fff', i); l.castShadow = true; l.shadow.mapSize.set(sz, sz); Object.assign(l.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4, near: 1, far: 26 }); l.shadow.bias = -.0006; l.shadow.normalBias = .018; S.add(l, l.target); return l };
  const key = mk(1.5, 1536), sky = mk(1.75, 1024); key.color.set('#fff6ea'); sky.color.set('#eaf3ff'); S.add(new THREE.HemisphereLight('#ffffff', '#d5dbe3', .68));
  const env = new THREE.Scene(); { const b = (c, x, y, z, sx, sy, sz) => { const o = new THREE.Mesh(new THREE.BoxGeometry(sx, sy, sz), new THREE.MeshBasicMaterial({ color: c, side: THREE.DoubleSide })); o.position.set(x, y, z); env.add(o) }; b('#9fb2c6', 0, 0, 0, 20, 12, 20); b(new THREE.Color(5, 5, 5), 0, 5.8, 0, 8, .1, 8); b(new THREE.Color(3, 3, 3), 9.8, 1, 3, .1, 6, 6); b(new THREE.Color(2.5, 2.6, 2.8), -3, 1, 9.8, 7, 5, .1); b('#5d6b7a', 0, -5.9, 0, 20, .1, 20) }
  S.environment = new THREE.PMREMGenerator(R).fromScene(env, .02).texture; S.environmentIntensity = .42;
  const rt = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType }), ac = new THREE.WebGLRenderTarget(W, H, { type: THREE.FloatType, depthBuffer: false });
  const q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), qs = new THREE.Scene(), qc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); q.frustumCulled = false; qs.add(q); const vs = 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
  const add = new THREE.ShaderMaterial({ vertexShader: vs, fragmentShader: 'varying vec2 v;uniform sampler2D t;void main(){gl_FragColor=vec4(min(texture2D(t,v).rgb,vec3(4.)),1.);}', uniforms: { t: { value: rt.texture } }, blending: THREE.AdditiveBlending, depthTest: false, depthWrite: false, transparent: true });
  const out = new THREE.ShaderMaterial({ vertexShader: vs, fragmentShader: `varying vec2 v;uniform sampler2D t;uniform float n,e;vec3 f(vec3 x){vec3 a=max(x-.72,0.);return min(x,.72)+.28*(1.-exp(-a/.28));}void main(){vec3 c=f(texture2D(t,v).rgb/n*e);c=mix(c*12.92,1.055*pow(max(c,vec3(1e-5)),vec3(1./2.4))-.055,step(.0031308,c));gl_FragColor=vec4(c,1.);}`, uniforms: { t: { value: ac.texture }, n: { value: 1 }, e: { value: exposure } }, depthTest: false });
  C.position.set(...cam); C.lookAt(...look);
  return { S, C, R, draw(N = 16) { R.setRenderTarget(ac); R.setClearColor(0, 0); R.clear(); R.autoClear = false;
    for (let i = 0; i < N; i++) { const a = i * 2.399963, r = Math.sqrt((i + .5) / N) * 1.5; key.position.set(5.2 + Math.cos(a) * r, 8.4, 5.6 + Math.sin(a) * r); const d = DIR[Math.floor((i + .5) * 64 / N)]; sky.position.set(d[0] * 11, d[1] * 11, d[2] * 11);
      C.setViewOffset(W, H, ((i * .7549 + .5) % 1) - .5, ((i * .5698 + .5) % 1) - .5, W, H); R.setRenderTarget(rt); R.setClearColor(BG, 1); R.clear(); R.render(S, C); q.material = add; R.setRenderTarget(ac); R.render(qs, qc) }
    out.uniforms.n.value = N; q.material = out; R.setRenderTarget(null); R.clear(); R.render(qs, qc); R.autoClear = true },
    at(x, y, z) { C.clearViewOffset(); C.updateMatrixWorld(); const p = V(x, y, z).project(C); return [+(50 + p.x * 50).toFixed(1), +(50 - p.y * 50).toFixed(1)] } };
}
