"""Coastal Care Compounding Lab: the banner in the same pattern as the sector pages (Sandy 9 Dec 6:20 AM IST: finish the
next pages "in as much detail as" the previous ones). The static site photo becomes a framed clip of slow camera moves on
the lab's own site photos (no footage of the lab exists), over a drifting wall of Coastal Care photos: the 2026 lab and the
2020 pharmacy. The facts strip, the pressure model, the scope, progress, lessons and form stay as they are.
Run after apply.py, before clips-play. Idempotent."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
os.chdir(os.path.join(HERE, '..', '..'))
from lib import B, C, hero, pic, install

PAGE = 'pharmacy-clean-rooms/projects/coastal-care-compounding-lab'
SITE = {'site-02': 1440, 'site-06': 960, 'site-07': 1320, 'site-08': 1200, 'site-01c': 840}
CC = ['img/2021/09/Coastal_care_pharmacy_01-1', 'img/2021/09/Coastal_care_pharmacy_05-1', 'img/2021/09/Coastal_care_pharmacy_09-1',
      'img/2021/09/Coastal_care_pharmacy_02-1', 'img/2021/09/Coastal_care_pharmacy_10-1', 'img/2021/09/Coastal_care_pharmacy_07-1',
      'img/2021/09/Coastal_care_pharmacy_11-1', 'img/2021/09/Coastal_care_pharmacy_03-2', 'img/2021/09/Coastal_care_pharmacy_06-1',
      'img/2021/09/Coastal_care_pharmacy_08-1']


def site_pic(k):
    """The lab photos ship as WebP + JPEG (no AVIF), so they get their own <picture>."""
    base = f'{B}/img/2026/12/coastal-care-lab/{k}'
    return (f'<picture style="background:rgb(200,200,200);"><source type="image/webp" srcset="{base}-480.webp 480w" sizes="320px">'
            f'<img src="{base}-480.jpg" alt="" width="480" height="600" loading="lazy" decoding="async"></picture>')


def build():
    p = f'{PAGE}/index.html'; s0 = s = open(p, encoding='utf-8').read()
    if '<section class="zh' not in s:
        i = s.find('<header class="lx-hero'); j = s.index('</header>', i) + len('</header>')
        facts = re.search(r'<dl class="lx-block">.*?</dl>', s[i:j], re.S).group(0)
        h = hero('Coastal Care Compounding Lab', 'Pharmacy clean rooms', 'Coastal Care Compounding Lab',
                 'Seven compounding rooms in one factory-built pod. We are building the lab around it.',
                 f'{B}/{PAGE}', 'lab-hero', 'Real Medico site photos, slow camera moves: a clean room through the pod window, the pod and the mezzanine at the Coastal Care Compounding Lab, Surrey, December 2026', CC[:1])
        # wall: lab photos and the 2020 pharmacy, three drifting columns
        tiles = [site_pic(k) for k in SITE] + [pic(b) for b in CC]
        order = [tiles[n] for n in (0, 5, 10, 1, 6, 11, 2, 7, 12, 3, 8, 13, 4, 9, 14)]
        cols = ''.join(f'<div class="zh-col" style="--d:{d}s" {C}>' + ''.join(order[c::3]) + '</div>' for c, d in enumerate((46, 38, 52)))
        h = re.sub(r'<div class="zh-plane" [^>]*>.*?</div></div> <div class="wrap"', lambda m: f'<div class="zh-plane" {C}>{cols}</div></div> <div class="wrap"', h, count=1, flags=re.S)
        h = h.replace(f'<span aria-current="page" {C}>Coastal Care Compounding Lab</span>',
                      f'<a href="{B}/pharmacy-clean-rooms/" {C}>Pharmacy Clean Rooms</a><span aria-hidden="true" {C}>/</span>'
                      f'<a href="{B}/pharmacy-clean-rooms/#projects" {C}>Projects</a><span aria-hidden="true" {C}>/</span>'
                      f'<span aria-current="page" {C}>Coastal Care Compounding Lab</span>')
        h = h.replace('href="#consult" ' + C + '>Check My Unit</a>', f'href="{B}/contact-us/" {C}>Book a clean room walk-through</a>'
                      f'<a class="zh-more" href="#pressure" {C}>See how the rooms work</a>')
        strip = (f'<div class="lx-hero lx-facts" data-dark style="padding:0 0 clamp(40px,7vh,80px);min-height:0;background:#040d1c">'
                 f'<div class="lx-wrap">{facts.replace("<dl class=\"lx-block\">", "<dl class=\"lx-block\" style=\"margin-top:0\">")}</div></div>')
        s = s[:i] + h + strip + s[j:]
        s = install(s)
    s = re.sub(r'<style id="zs-lab-hero">.*?</style>', '', s, flags=re.S)
    s = s.replace('</head>', '<style id="zs-lab-hero">.zh-more{display:inline-flex;align-items:center;margin-left:22px;color:#fff;font:500 15px/1 var(--body,Inter,sans-serif);'
                  'text-decoration:none;border-bottom:1px solid rgb(255 255 255/.4);padding-bottom:4px}.zh-more:hover{border-color:#fff}'
                  '.zh-crumbs{flex-wrap:wrap;row-gap:6px}.zh-crumbs>*{white-space:nowrap}@media(max-width:560px){.zh-more{margin:18px 0 0;display:flex;width:max-content}}</style></head>', 1)
    s = s.replace('<meta name="zs-gate" content="web">', '')  # a landing page now: the LP gate applies
    s = re.sub(r'(<img class="ft-logo" src="/medico-website/brand/the-medico-group\.png" alt="")(?! aria-hidden)', r'\1 aria-hidden="true"', s)
    s = s.replace('tell the next pharmacy', 'tell the next Pharmacy').replace('>Compounding pharmacy design-build<', '>Compounding Pharmacy design-build<')  # category capitals
    if 'name="zs-gate"' not in s:
        s = s.replace('</title>', '</title><meta name="zs-gate" content="landing-page-build">', 1)
    if s != s0:
        open(p, 'w', encoding='utf-8').write(s); print(PAGE, 'rebuilt')


if __name__ == "__main__":
    build()
