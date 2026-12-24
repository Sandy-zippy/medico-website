"""Home page on phones: run the desktop scroll scenes (clinic types, clinics we built, room by room, 100+ wall)
with a phone layout instead of falling back to stacked lists. Idempotent. Run from the repo root, last."""
import re
P = '_astro/scenes.58XKSPjG.js'
s = open(P).read()
def sub(a, b):
    global s
    if b in s: return
    assert s.count(a) == 1, (s.count(a), a)
    s = s.replace(a, b)
# PH = phone.css is loaded and motion is allowed (the variable only exists there), so a stale cache falls back to the old lists
sub('const B=q.matchMedia(),k=', 'const PH=innerWidth<768&&getComputedStyle(document.documentElement).getPropertyValue("--ph").trim()==="1";PH&&document.documentElement.classList.add("ph");const B=q.matchMedia(),k=')
# 1 clinic types
sub('if(innerWidth>=768){const t=A.querySelector', 'if(PH||innerWidth>=768){const t=A.querySelector')
sub('(f.clientHeight*.45-u*(y+.5))', '(f.clientHeight*(PH?.755:.45)-u*(y+.5))')
sub('Math.max(0,Math.min(1,1-Math.abs(y-g)*1.5))', 'Math.max(0,Math.min(1,PH?2-Math.abs(y-g)*2.4:1-Math.abs(y-g)*1.5))')
# 2 clinics we built
sub('if(innerWidth>=768){const t=P.querySelector', 'if(PH||innerWidth>=768){const t=P.querySelector')
sub('e.forEach((a,b)=>a.style.setProperty("--z",', 'PH&&e.forEach((a,b)=>a.style.setProperty("--pan",(b?.14+.72*u((H-b+.6)/1.6):.5+.36*u(H/1)).toFixed(4))),e.forEach((a,b)=>a.style.setProperty("--z",')
# 3 room by room
sub('if(innerWidth>=768){const s=x=>{', 'if(PH||innerWidth>=768){const s=x=>{')
sub('n.style.setProperty("--v",h>.001', 'PH&&n.style.setProperty("--pan",(.14+.72*t((d-r+.6)/1.6)).toFixed(4)),n.style.setProperty("--v",h>.001')
# 4 wall
sub('if(L&&innerWidth>=900){', 'if(L&&(PH||innerWidth>=900)){')
sub('t=9,f=Math.ceil(o.length/t)', 't=PH?5:9,f=Math.ceil(o.length/t)')
sub('trigger:L,start:"top top"', 'trigger:L,start:PH?"top 65%":"top top"')
open(P, 'w').write(s)

H = 'index.html'
h = open(H).read()
if '/phone.css' not in h:
    m = re.search(r'<link[^>]*href="/align-fixes\.css[^>]*>', h)
    h = h[:m.end()] + '<link rel="stylesheet" href="/phone.css?v=1">' + h[m.end():]
# photo sizes for the panning phone stage (150svh wide)
i, j = h.index('<section class="rooms'), h.index('<section class="build')
h = h[:i] + h[i:j].replace('(max-width: 767px) 120vh, 100vw', '(max-width: 767px) 55vh, 100vw') + h[j:]
i, j = h.index('<section class="walk'), h.index('<section class="wall')
h = h[:i] + h[i:j].replace('sizes="100vw"', 'sizes="(max-width: 767px) 55vh, 100vw"') + h[j:]
# 55vh, not the painted 75vh: a 3x phone then loads the 1440 file, so the photo decodes in time for the name to rise
h = h.replace('(max-width: 767px) 75vh', '(max-width: 767px) 55vh')
open(H, 'w').write(h)
