"""Dal's 19 Dec 2026 meeting: homepage changes.
1. Chilliwack Dental (blurry 960px sd_3) -> Smile Plus Dentistry reception (EDSR x2 upscale, 1800px).
2. Pharmacy banner (Every kind of clinic) -> Optima Pharmacy banner photo (iCollab-Healthcare-01).
3. Origin Optometry quote: "to beautifully finished" -> "to a beautifully finished".
4. Remove the two short Google review cards (keep Dr. Petreman).
5. Hero 3D render: desktop pixel ratio cap 1.5 -> 2 (sharper on retina).
Run from repo root: python3 _tools/dal-2026-12-19/apply.py
"""
import re, sys
P = 'index.html'
h = open(P, encoding='utf-8').read()
n0 = len(h)

def must(cond, msg):
    if not cond:
        sys.exit('FAIL: ' + msg)

# ---- 1. Chilliwack Dental -> Smile Plus Dentistry
SP = '/img/2026/12/smile-plus/smile-plus-dentistry-surrey'
pic_re = re.compile(r'<source type="image/avif" srcset="/img/2021/09/sd_3-480\.avif 480w, /img/2021/09/sd_3-960\.avif 960w" sizes="([^"]*)"><img src="/img/2021/09/sd_3-960\.jpg" alt((?:="[^"]*")?) width="960" height="640"')
def pic_sub(m):
    alt = m.group(2)
    if 'Chilliwack' in alt:
        alt = '="Smile Plus Dentistry, reception"'
    return (f'<source type="image/avif" srcset="{SP}-480.avif 480w, {SP}-960.avif 960w, {SP}-1440.avif 1440w, {SP}-1800.avif 1800w" sizes="{m.group(1)}">'
            f'<img src="{SP}-1440.jpg" alt{alt} width="1440" height="960"')
h, k = pic_re.subn(pic_sub, h)
must(k == 5, f"sd_3 pictures replaced {k} (want 5)")
# tunnel card caption
old = '<b data-astro-cid-j7pv25f6>Chilliwack Dental</b><span data-astro-cid-j7pv25f6>Chilliwack, BC</span>'
must(h.count(old) == 1, 'tunnel caption'); h = h.replace(old, '<b data-astro-cid-j7pv25f6>Smile Plus Dentistry</b><span data-astro-cid-j7pv25f6>Surrey, BC, 2,840 sq ft</span>')
# tix captions
k = h.count('Pictured: Chilliwack Dental, Chilliwack, BC'); must(k == 2, f'tix caps {k}')
h = h.replace('Pictured: Chilliwack Dental, Chilliwack, BC', 'Pictured: Smile Plus Dentistry, Surrey, BC')
# rooms slide
old = '<a href="/portfolio-2/chilliwack-dental/" data-astro-cid-rf3yeipv>'
must(h.count(old) == 1, 'rooms link'); h = h.replace(old, '<a href="/portfolio-2/smile-plus-dentistry-surrey-bc/" data-astro-cid-rf3yeipv>')
old = ('<span class="rm-w" data-astro-cid-rf3yeipv><span style="--j:0" data-astro-cid-rf3yeipv>Chilliwack</span></span>'
       '<span class="rm-w" data-astro-cid-rf3yeipv><span style="--j:1" data-astro-cid-rf3yeipv>Dental</span></span>')
must(h.count(old) == 1, 'rooms name')
h = h.replace(old, ''.join(f'<span class="rm-w" data-astro-cid-rf3yeipv><span style="--j:{i}" data-astro-cid-rf3yeipv>{w}</span></span>' for i, w in enumerate(['Smile', 'Plus', 'Dentistry'])))
old = 'Dental Clinic, Chilliwack, BC<svg'
must(h.count(old) == 1, 'rooms meta'); h = h.replace(old, 'Dental Clinic, Surrey, BC<svg')
must('Chilliwack Dental' not in h and 'chilliwack-dental' not in h, 'Chilliwack Dental left on homepage')

# ---- 2. Pharmacy banner -> Optima
OP = '/img/2025/06/iCollab-Healthcare-01'
cc = re.compile(r'(<picture class(?:="ti-full")? style=")background:rgb\(168,152,136\);("><source type="image/avif" srcset=")/img/2021/09/Coastal_care_pharmacy_06-1-480\.avif 480w, /img/2021/09/Coastal_care_pharmacy_06-1-960\.avif 960w, /img/2021/09/Coastal_care_pharmacy_06-1-1440\.avif 1440w, /img/2021/09/Coastal_care_pharmacy_06-1-2048\.avif 2048w, /img/2021/09/Coastal_care_pharmacy_06-1-2560\.avif 2560w(" sizes="\(min-width: 768px\) (?:50|90)vw, 100vw"><img src=")/img/2021/09/Coastal_care_pharmacy_06-1-1440\.jpg')
s = h.find('<section class="tix'); e = h.find('</section>', s)
tix, k = cc.subn(lambda m: f'{m.group(1)}background:rgb(216,224,220);{m.group(2)}{OP}-480.avif 480w, {OP}-960.avif 960w, {OP}-1440.avif 1440w, {OP}-2048.avif 2048w, {OP}-2560.avif 2560w{m.group(3)}{OP}-1440.jpg', h[s:e])
must(k == 2, f'pharmacy banner pictures {k} (want 2)')
k = tix.count('Pictured: Coastal Care Pharmacy, Surrey, BC'); must(k == 2, f'pharmacy caps {k}')
tix = tix.replace('Pictured: Coastal Care Pharmacy, Surrey, BC', 'Pictured: Optima Pharmacy, Surrey, BC')
h = h[:s] + tix + h[e:]

# ---- 3. Optometry quote wording
old = '<span data-astro-cid-aadlzisc>to </span><span data-astro-cid-aadlzisc>beautifully </span>'
must(h.count(old) == 1, 'quote words')
h = h.replace(old, '<span data-astro-cid-aadlzisc>to </span><span data-astro-cid-aadlzisc>a </span><span data-astro-cid-aadlzisc>beautifully </span>')

# ---- 4. Remove the two short Google review cards
s = h.find('<section class="proof'); e = h.find('</section>', s); pf = h[s:e]
figs = list(re.finditer(r'<figure class="pf-q" data-astro-cid-aadlzisc>.*?</figure>\s*', pf, re.S))
must(len(figs) == 3, f'proof figures {len(figs)}')
keep = [f.group(0) for f in figs if 'Petreman' in f.group(0)]
must(len(keep) == 1, 'Petreman card')
pf = pf[:figs[0].start()] + keep[0] + pf[figs[-1].end():]
pf, k = re.subn(r'<div class="pf-bar" aria-hidden="true" data-astro-cid-aadlzisc>.*?</div>\s*', '', pf, flags=re.S); must(k == 1, 'pf-bar')
must(pf.count('style="--n:3"') == 1, 'pf --n'); pf = pf.replace('style="--n:3"', 'style="--n:1"')
h = h[:s] + pf + h[e:]
must('Google review' not in h, 'Google review left')

open(P, 'w', encoding='utf-8').write(h)

# ---- 5. Hero 3D sharper on desktop
J = '_astro/herobuild.DXVteGhL.js'
j = open(J, encoding='utf-8').read()
old = 'u.setPixelRatio(Math.min(devicePixelRatio,r?1.6:1.5))'
if old in j:
    j = j.replace(old, 'u.setPixelRatio(Math.min(devicePixelRatio,r?1.6:2))'); open(J, 'w', encoding='utf-8').write(j)
else:
    must('r?1.6:2))' in j, 'hero pixel ratio')
print('OK', n0, '->', len(h))
