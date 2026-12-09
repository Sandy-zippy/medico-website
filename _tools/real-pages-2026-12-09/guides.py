"""Clean room guides: the same real-media banner as the sector pages (Sandy 9 Dec 6:20 AM IST). The heading moves into the
banner (slow camera moves on the Coastal Care lab's site photos, over a drifting wall of Coastal Care photos); the list of
guides stays as it is. Run after apply.py, before clips-play. Idempotent."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
os.chdir(os.path.join(HERE, '..', '..'))
from lib import B, C, hero, pic, install
from lab import site_pic, CC
import ast
_MOB = ast.parse(open('_tools/mobile-2026-12-07/apply.py', encoding='utf-8').read())
SXJS = next(ast.literal_eval(n.value) for n in _MOB.body if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'SXJS')

PAGE = 'pharmacy-clean-rooms/guides'


def build():
    p = f'{PAGE}/index.html'; s0 = s = open(p, encoding='utf-8').read()
    if '<section class="zh' not in s:
        h = hero('Clean Room Guides', 'Labs &amp; Clean Rooms', 'Clean room guides',
                 'The rules, steps and timelines behind a Pharmacy clean room or compounding lab, in plain terms.',
                 f'{B}/{PAGE}', 'gd-hero', 'Real Medico site photos, slow camera moves: a clean room, the outside of the pod and the ductwork at the Coastal Care Compounding Lab, Surrey, December 2026', CC[:1])
        tiles = [site_pic(k) for k in ('site-01c', 'site-06', 'site-05', 'site-09', 'site-01')] + [pic(b) for b in CC]
        order = [tiles[n] for n in (5, 0, 10, 6, 1, 11, 7, 2, 12, 8, 3, 13, 9, 4, 14)]
        cols = ''.join(f'<div class="zh-col" style="--d:{d}s" {C}>' + ''.join(order[c::3]) + '</div>' for c, d in enumerate((46, 38, 52)))
        h = re.sub(r'<div class="zh-plane" [^>]*>.*?</div></div> <div class="wrap"', lambda m: f'<div class="zh-plane" {C}>{cols}</div></div> <div class="wrap"', h, count=1, flags=re.S)
        h = h.replace(f'<span aria-current="page" {C}>Clean Room Guides</span>',
                      f'<a href="{B}/pharmacy-clean-rooms/" {C}>Pharmacy Clean Rooms</a><span aria-hidden="true" {C}>/</span>'
                      f'<span aria-current="page" {C}>Clean Room Guides</span>')
        i = s.find('<section class="gi'); a = s.find('<p class="k">', i); b = s.find('<ul>', a)
        s = s[:a] + '<h2 id="guides">Six guides</h2>' + s[b:]
        s = s[:i] + h + ' ' + s[i:]
        s = install(s)
    s = re.sub(r'<style id="zs-gd">.*?</style>', '', s, flags=re.S)
    s = s.replace('</head>', '<style id="zs-gd">.zh-crumbs{flex-wrap:wrap;row-gap:6px}.zh-crumbs>*{white-space:nowrap}'
                  '.gi{padding-top:clamp(56px,7vw,96px)}.gi h2{scroll-margin-top:110px;font:600 clamp(1.8rem,3.4vw,2.6rem)/1.1 var(--display);margin:0}</style></head>', 1)
    s = s.replace('<meta name="zs-gate" content="web">', '')  # a landing page now: the LP gate applies
    s = re.sub(r'(<img class="ft-logo" src="/medico-website/brand/the-medico-group\.png" alt="")(?! aria-hidden)', r'\1 aria-hidden="true"', s)
    s = s.replace('tell the next pharmacy', 'tell the next Pharmacy')  # category capitals
    if SXJS not in s:  # one CTA on screen, as on the sector pages
        s = s.replace('</body>', SXJS + '</body>', 1)
    if 'name="zs-gate"' not in s:
        s = s.replace('</title>', '</title><meta name="zs-gate" content="landing-page-build">', 1)
    if s != s0:
        open(p, 'w', encoding='utf-8').write(s); print(PAGE, 'rebuilt')


build()
