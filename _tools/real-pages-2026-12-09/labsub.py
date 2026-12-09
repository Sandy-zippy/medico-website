"""Labs & Clean Rooms sub-pages: the 7 service pages, 5 guides and 2 project stories get the banner the other finished pages
have (Sandy 9 Dec 4:51 PM IST: "finish medico entire new site ... with all the pages done properly"): a framed clip of slow
camera moves on real compounding-room photos over a drifting wall of real lab and Pharmacy photos, a short H1, one-line lede
and the Check My Unit CTA. Headings go from Title Case to sentence case (category words keep their capitals); the article
copy, sources and form stay. Config in labsub_cfg.py; clips cut by cut.py. Run after apply.py, before clips-play. Idempotent."""
import os, re, sys, ast
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
os.chdir(os.path.join(HERE, '..', '..'))
from lib import B, C, hero, pic, install
from lab import site_pic
from labsub_cfg import PAGES, SITE, TAG

_MOB = ast.parse(open('_tools/mobile-2026-12-07/apply.py', encoding='utf-8').read())
SXJS = next(ast.literal_eval(n.value) for n in _MOB.body if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'SXJS')

PROPER = {'Canada', 'Canadian', 'Alberta', 'Surrey', 'Langley', 'Coastal', 'Humble', 'Medico', 'WorkSafeBC', 'Fraser', 'College',
          'Pharmacists', 'Pharmacist', 'Pharmacy', 'Pharmacies', 'Cleanroom', 'Cleanrooms', 'I', 'NAPRA’s', "NAPRA's"}


def sentence(t):
    """Title Case heading -> sentence case; acronyms, names and the category words (Pharmacy, Clean Room, Compounding
    Lab, College) keep their capitals."""
    ws = t.split(' ')
    out = []
    for i, w in enumerate(ws):
        core = re.sub(r'^[^\w]+|[^\w’\'.]+$', '', w)
        prev = re.sub(r'[^\w]', '', ws[i - 1]) if i else ''
        nxt = re.sub(r'[^\w]', '', ws[i + 1]) if i + 1 < len(ws) else ''
        keep = (i == 0 or not core or core.isupper() and len(core) > 1 or any(ch.isdigit() for ch in core)
                or core in PROPER or core.upper().replace('’S', '').replace("'S", '') in ('NAPRA', 'CPBC', 'USP')
                or core == 'Care' and prev == 'Coastal' or core == 'Health' and (prev == 'Fraser' or nxt == 'Canada')
                or core == 'Clean' and nxt in ('Room', 'Rooms') or core in ('Room', 'Rooms') and prev == 'Clean'
                or core == 'Compounding' and nxt in ('Lab', 'Labs') or core in ('Lab', 'Labs') and prev == 'Compounding'
                or core in ('Level', 'Class') and (len(nxt) == 1 and nxt.isupper() or nxt.isdigit())
                or len(core) == 1 and prev in ('Level', 'Class', 'level', 'class', 'A,', 'B'))
        if core.upper().endswith(("’S", "'S")) and core[:-2].isupper():
            w = w.replace(core, core[:-1] + 's')
        elif not keep:
            w = w.replace(core, '-'.join(p.lower() for p in core.split('-')))
        elif i == 0 and '-' in core:
            parts = core.split('-'); w = w.replace(core, '-'.join([parts[0]] + [p.lower() for p in parts[1:]]))
        out.append(w)
    return ' '.join(out).replace(' Vs ', ' vs ')


def headings(s):
    def fix(m):
        inner = m.group(2)
        if '<' in inner:  # keep inner tags; only touch the text runs
            inner = re.sub(r'>([^<]+)<', lambda n: '>' + sentence(n.group(1)) + '<', '>' + inner + '<')[1:-1]
        else:
            inner = sentence(inner)
        return m.group(1) + inner + m.group(3)
    i = s.find('<main'); j = s.find('</main>')
    body = re.sub(r'(<(h[2-4]|summary)\b[^>]*>)(.*?)(</\2>)', lambda m: fix(re.match(r'(.*?>)(.*)(</.*)', m.group(0), re.S)), s[i:j], flags=re.S)
    return s[:i] + body + s[j:]


WALL_BASES = ['img/2021/09/Coastal_care_pharmacy_05-1', 'img/2021/09/Coastal_care_pharmacy_09-1', 'img/2021/09/Coastal_care_pharmacy_10-1',
              'img/2021/09/Coastal_care_pharmacy_07-1', 'img/2021/09/Coastal_care_pharmacy_03-2', 'img/2021/09/Coastal_care_pharmacy_06-1',
              'img/2021/09/Coastal_care_pharmacy_08-1', 'img/2026/06/AME02887-HDR', 'img/2026/06/AME02934-HDR', 'img/2026/06/AME02855-HDR']


def wall(photos):
    """Fifteen tiles: the lab's site photos and Coastal Care / Humble finished photos, none of them in this page's clip."""
    used = {SITE[k].rsplit('-', 1)[0] for k in photos}
    site = [site_pic(k) for k in ('site-01', 'site-01c', 'site-02', 'site-05', 'site-06', 'site-07', 'site-08', 'site-09')
            if f'img/2026/12/coastal-care-lab/{k}' not in used]
    fin = [pic(b) for b in WALL_BASES + ['img/2021/09/Coastal_care_pharmacy_02-1', 'img/2021/09/Coastal_care_pharmacy_01-1',
                                         'img/2021/09/Coastal_care_pharmacy_11-1', 'img/2026/06/AME02901-HDR', 'img/2026/06/AME02909-HDR',
                                         'img/2026/06/AME02800-HDR'] if b not in used]
    tiles = []
    while len(tiles) < 15 and (site or fin):
        for src in (fin, site, fin):
            if src and len(tiles) < 15: tiles.append(src.pop(0))
    return tiles


def build(page, cfg):
    group, h1, lede, photos = cfg
    path = f'pharmacy-clean-rooms/{page}'; p = f'{path}/index.html'
    s0 = s = open(p, encoding='utf-8').read()
    if '<section class="zh' not in s:
        alt = 'Real Medico photos, slow camera moves: ' + ', '.join(f'{TAG[k][0].lower()} at {TAG[k][1]}' for k in photos)
        h = hero(h1, 'Labs &amp; Clean Rooms', h1, lede, f'{B}/{path}', 'lx-hero', alt, [])
        cols = ''.join(f'<div class="zh-col" style="--d:{d}s" {C}>' + ''.join(wall(photos)[c::3]) + '</div>' for c, d in enumerate((46, 38, 52)))
        h = re.sub(r'<div class="zh-plane" [^>]*>.*?</div></div> <div class="wrap"', lambda m: f'<div class="zh-plane" {C}>{cols}</div></div> <div class="wrap"', h, count=1, flags=re.S)
        mid = f'<a href="{B}/pharmacy-clean-rooms/" {C}>Pharmacy Clean Rooms</a><span aria-hidden="true" {C}>/</span>'
        if group == 'Guides':
            mid += f'<a href="{B}/pharmacy-clean-rooms/guides/" {C}>Guides</a><span aria-hidden="true" {C}>/</span>'
        elif group == 'Projects':
            mid += f'<a href="{B}/pharmacy-clean-rooms/#projects" {C}>Projects</a><span aria-hidden="true" {C}>/</span>'
        h = h.replace(f'<span aria-current="page" {C}>{h1}</span>', mid + f'<span aria-current="page" {C}>{h1}</span>')
        i = s.find('<header class="phead'); j = s.index('</header>', i) + len('</header>')
        s = s[:i] + h + s[j:]
        s = install(s)
    s = headings(s)
    s = re.sub(r'<style id="zs-lx">.*?</style>', '', s, flags=re.S)
    s = s.replace('</head>', '<style id="zs-lx">.zh-crumbs{flex-wrap:wrap;row-gap:6px}.zh-crumbs>*{white-space:nowrap}</style></head>', 1)
    s = s.replace('<meta name="zs-gate" content="web">', '')
    s = re.sub(r'(<img class="ft-logo" src="/medico-website/brand/the-medico-group\.png" alt="")(?! aria-hidden)', r'\1 aria-hidden="true"', s)
    if SXJS not in s:
        s = s.replace('</body>', SXJS + '</body>', 1)
    if 'name="zs-gate"' not in s:
        s = s.replace('</title>', '</title><meta name="zs-gate" content="landing-page-build">', 1)
    if s != s0:
        open(p, 'w', encoding='utf-8').write(s); print(path, 'rebuilt')


if __name__ == '__main__':
    for pg, cfg in PAGES.items():
        if len(sys.argv) < 2 or pg in sys.argv[1:]:
            build(pg, cfg)
