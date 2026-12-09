"""Maintenance page substance (Sandy 9 Dec 9:27 PM IST: 'bring in more substance in maintenance as a page').
Adds three designed sections before the form: Origin Optometry story (real photos), what we look after
(icon grid), how a job runs (4 steps). Few words. Idempotent; run after maintenance2.py."""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F = os.path.join(ROOT, 'maintenance/index.html')
B = '/medico-website'

def ic(d):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true">{d}</svg>'

ICONS = [
    ('Doors and hardware', ic('<path d="M6 3h11v18H6z"/><path d="M14 12h.01"/><path d="M3 21h18"/>')),
    ('Plumbing and sinks', ic('<path d="M4 12h16v2a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5z"/><path d="M12 12V6a2 2 0 0 1 4 0"/>')),
    ('Electrical and lighting', ic('<path d="M9 18h6"/><path d="M10 21h4"/><path d="M12 3a6 6 0 0 0-4 10.5c.6.6 1 1.4 1 2.5h6c0-1.1.4-1.9 1-2.5A6 6 0 0 0 12 3z"/>')),
    ('Mechanical', ic('<circle cx="12" cy="12" r="2"/><path d="M12 10c0-3 1-6 4-6 2 0 3 2 1 4l-5 2"/><path d="M14 12c3 0 6 1 6 4 0 2-2 3-4 1l-2-5"/><path d="M12 14c0 3-1 6-4 6-2 0-3-2-1-4l5-2"/><path d="M10 12c-3 0-6-1-6-4 0-2 2-3 4-1l2 5"/>')),
    ('Flooring', ic('<path d="M3 17l9 4 9-4"/><path d="M3 12l9 4 9-4"/><path d="M3 7l9 4 9-4-9-4z"/>')),
    ('Walls and paint', ic('<path d="M5 3h12v5H5z"/><path d="M17 5h2v6h-7v3"/><path d="M11 14h2v7h-2z"/>')),
    ('Millwork and counters', ic('<path d="M3 10h18v10H3z"/><path d="M12 10v10"/><path d="M8 15h1"/><path d="M15 15h1"/><path d="M5 6h14l2 4H3z"/>')),
    ('Ceilings', ic('<path d="M3 5h18"/><path d="M3 5v4h18V5"/><path d="M8 9v2"/><path d="M16 9v2"/><path d="M8 13a2 2 0 1 0 0 .01"/><path d="M16 13a2 2 0 1 0 0 .01"/>')),
]
STEPS = [('Call or email', 'Tell us what needs doing.'), ('We look first', 'A site visit, with your drawings.'),
         ('A plan around your hours', 'Price and timing that keep patients coming in.'), ('Done and signed off', 'Cleaned up, inspected where needed.')]

def pic(base, alt, w=800):
    return (f'<picture><source type="image/avif" srcset="{B}/{base}-480.avif 480w"><img src="{B}/{base}-{w}.jpg" alt="{alt}" '
            f'loading="lazy" decoding="async" width="800" height="533"></picture>')

story = (f'<section class="mx-story" aria-labelledby="mx-story-h"><div class="wrap">'
         f'<div class="mx-story-t"><p class="mx-k">Ten years on</p><h2 id="mx-story-h">We built Origin Optometry. They called us back.</h2>'
         f'<p>Phase two is going up next door while the clinic keeps seeing patients.</p></div>'
         f'<div class="mx-story-p"><figure>{pic("img/2021/09/Origin-71", "Origin Optometry, Nanaimo: the building we finished")}<figcaption>Then: Origin Optometry, Nanaimo</figcaption></figure>'
         f'<figure>{pic("img/2021/09/Origin-48", "Origin Optometry dispensary and frame walls")}<figcaption>Inside, still running every day</figcaption></figure></div>'
         f'</div></section>')
grid = ''.join(f'<li>{svg}<span>{t}</span></li>' for t, svg in ICONS)
look = (f'<section class="mx-look" aria-labelledby="mx-look-h"><div class="wrap"><p class="mx-k">What we look after</p>'
        f'<h2 id="mx-look-h">Every part of the clinic we built.</h2><ul class="mx-grid">{grid}</ul></div></section>')
steps = ''.join(f'<li><i>{i:02d}</i><b>{t}</b><span>{d}</span></li>' for i, (t, d) in enumerate(STEPS, 1))
how = (f'<section class="mx-how" aria-labelledby="mx-how-h"><div class="wrap"><p class="mx-k">How a job runs</p>'
       f'<h2 id="mx-how-h">One call. We handle the rest.</h2><ol class="mx-steps">{steps}</ol></div></section>')
BLOCK = '<!--mx-start-->' + story + look + how + '<!--mx-end-->'

CSS = ('<style id="zs-mnt3">'
       '.mx-story,.mx-look,.mx-how{padding-block:clamp(64px,8vw,120px)}'
       '.mx-k{font:400 .72rem/1.5 Michroma,var(--display),sans-serif;letter-spacing:.08em;text-transform:uppercase;color:#1A73BB;margin:0 0 14px}'
       '.mx-story,.mx-look,.mx-how{font-family:var(--body,inherit)}'
       '.mx-story h2,.mx-look h2,.mx-how h2{font:600 clamp(2rem,4.2vw,3.4rem)/1.02 var(--display);letter-spacing:-.04em;margin:0;max-width:18ch}'
       '.mx-story{background:#030d19;color:#c3d1e3}.mx-story h2{color:#f5f8fc}.mx-story .mx-k{color:#8fc9f5}'
       '.mx-story .wrap{display:grid;grid-template-columns:minmax(0,.9fr) minmax(0,1.4fr);gap:clamp(28px,5vw,72px);align-items:center}'
       '.mx-story-t p:not(.mx-k){margin:18px 0 0;font-size:1.1rem;line-height:1.6;max-width:34ch}'
       '.mx-story-p{display:grid;grid-template-columns:1.25fr 1fr;gap:16px;align-items:end}'
       '.mx-story-p figure{margin:0}.mx-story-p figure:nth-child(2){margin-bottom:-40px}'
       '.mx-story-p img{display:block;width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:14px}'
       '.mx-story-p figcaption{margin-top:10px;font-size:.85rem;color:#93a7c2}'
       '.mx-look{background:#f4f7fb}.mx-look h2{color:#0b1a33;margin-bottom:clamp(28px,4vw,48px)}'
       '.mx-grid{list-style:none;margin:0;padding:0;display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;gap:14px}.mx-grid li{grid-column:auto!important;width:auto!important}'
       '.mx-grid li{background:#fff;border:1px solid #e3e9f1;border-radius:16px;padding:22px 20px;display:flex;flex-direction:column;gap:18px;min-height:150px;justify-content:space-between}'
       '.mx-grid svg{width:34px;height:34px;fill:none;stroke:#1A73BB;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}'
       '.mx-grid span{font:600 1.02rem/1.3 var(--display);color:#0b1a33}'
       '.mx-how h2{color:#0b1a33;margin-bottom:clamp(28px,4vw,48px)}'
       '.mx-steps{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:0;border-top:2px solid #0b1a33}'
       '.mx-steps li{padding:22px 22px 0 0;display:flex;flex-direction:column;gap:8px;position:relative}'
       '.mx-steps li::before{content:"";position:absolute;top:-7px;left:0;width:12px;height:12px;border-radius:50%;background:#1A73BB}'
       '.mx-steps i{font:600 .85rem/1 var(--display);font-style:normal;color:#1A73BB;margin-top:8px}'
       '.mx-steps b{font:600 1.15rem/1.25 var(--display);color:#0b1a33}.mx-steps span{color:#5b6675;line-height:1.5}'
       '@media(max-width:900px){.mx-story .wrap{grid-template-columns:1fr}.mx-grid{grid-template-columns:repeat(2,minmax(0,1fr))!important}'
       '.mx-steps{grid-template-columns:1fr;border-top:0;border-left:2px solid #0b1a33;padding-left:22px;gap:26px}.mx-steps li{padding:0}.mx-steps li::before{left:-29px;top:4px}}'
       '@media(max-width:520px){.mx-story-p{grid-template-columns:1fr}.mx-story-p figure:nth-child(2){margin-bottom:0}}'
       '</style>')

s = open(F).read()
s = re.sub(r'<!--mx-start-->.*?<!--mx-end-->', '', s, flags=re.S)
s = s.replace('<section class="cf ', BLOCK + '<section class="cf ', 1)
s = re.sub(r'<style id="zs-mnt3">.*?</style>', '', s, flags=re.S)
s = s.replace('</head>', CSS + '</head>', 1)
open(F, 'w').write(s)
print('maintenance: story, look-after grid, steps')
