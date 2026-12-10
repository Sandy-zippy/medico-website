"""Sandy 10 Dec, first-load glitches (on top of audit-fix-2026-12-09/perf.py). Idempotent. JS only, no page HTML.
- clinic-type pages: build-section 3D (three.js, 530 KB) imports only when the visitor is ~1600px from it
  (perf.py no longer modulepreloads it on pages without the home hero 3D).
- Design/Labs/Construction 3D canvas gets .zs-on after its first frame; align-fixes.css fades it in.
Banner clips: vids.sh (re-encode, same size and look, about half the bytes)."""
import os
os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
C = '_astro/scenes.58XKSPjG.js'; s = open(C).read()
old = 'D(()=>import("./build3d.oGFksA7D.js"),__vite__mapDeps([0,1,2])).then(t=>{o||(e=t.mountBuild(I,q,W))})'
new = 'new IntersectionObserver((z,y)=>{z[0].isIntersecting&&(y.disconnect(),D(()=>import("./build3d.oGFksA7D.js"),__vite__mapDeps([0,1,2])).then(t=>{o||(e=t.mountBuild(I,q,W))}))},{rootMargin:"1600px 0px"}).observe(I)'
if old in s: open(C, 'w').write(s.replace(old, new)); print('build3d: lazy')
S = '_astro/con-scroll.js'; s = open(S).read()
old = "let u; try { u = createBuild(cv); } catch { sec.classList.add('sv-static'); return () => {}; }"
if old in s and 'zs-on' not in s:
    open(S, 'w').write(s.replace(old, old + " requestAnimationFrame(() => requestAnimationFrame(() => cv.classList.add('zs-on')));")); print('sv canvas: zs-on')
