"""Projects category banners: the moving photo wall shows only that category's own clinics.

Picks projects whose type is exactly the category (falls back to projects whose FIRST type is the
category, then any listed project), takes their preview photos, and lays them out as 6 looping
columns of small (480 px) images so the wall moves smoothly. Idempotent.
"""
import re, glob, os, html

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
NAMES = {'chiro': 'Chiro', 'dental-clinic': 'Dental Clinic', 'med-spa': 'Med Spa', 'medical-clinic': 'Medical Clinic',
         'medical-lab': 'Medical Lab', 'optometry-clinic': 'Optometry Clinic', 'pediatrics': 'Pediatrics',
         'pharmacy': 'Pharmacy', 'physio': 'Physiotherapy', 'veterinary': 'Veterinary'}
ITEM = re.compile(r'<div class="pg-it"[^>]*data-pv="([^"]*)".*?<span class="pg-name"[^>]*><span[^>]*>([^<]*)</span></span> <span class="pg-type"[^>]*>([^<]*)</span>', re.S)
WALL = re.compile(r'(<div class="pfw-plane"[^>]*>)(.*?)(</div>\s*</div>\s*<div class="pfh-scrim")', re.S)
CSS = ('<style id="zs-projwall">.pfw-run{will-change:transform;backface-visibility:hidden;transform:translateZ(0)}'
       '.pfw-ph{backface-visibility:hidden}</style>')


def tile(base, cid):
    a = f'/medico-website{base}-480.avif'
    j = next((f'/medico-website{base}-{w}.jpg' for w in (480, 900, 960, 1440) if os.path.exists(f'.{base}-{w}.jpg')), a)
    return (f'<span class="pfw-ph" {cid}><picture><source type="image/avif" srcset="{a}">'
            f'<img src="{j}" alt="" width="480" height="360" loading="eager" decoding="async"></picture></span>')


def run():
    for f in sorted(glob.glob('portfolio-category/*/index.html')):
        slug = f.split('/')[1]
        if slug not in NAMES:
            continue
        s = open(f).read()
        m = WALL.search(s)
        if not m:
            continue
        name = NAMES[slug]
        its = [(pv, n, [t.strip() for t in html.unescape(ty).split(',')]) for pv, n, ty in ITEM.findall(s)]
        pick = [i for i in its if i[2] == [name]] or [i for i in its if i[2][0] == name] or its
        imgs = []
        for pv, _, _ in pick:
            for p in pv.split('|'):
                b = re.sub(r'-(480|960|1440)\.avif$', '', p)
                if b not in imgs and os.path.exists(f'.{b}-480.avif'):
                    imgs.append(b)
        if not imgs:
            continue
        cid = re.search(r'(data-astro-cid-[a-z0-9]+)', m.group(1)).group(1) + '=""'
        cols = []
        for c in range(6):
            seq = [imgs[(c * 5 + k) % len(imgs)] for k in range(5)]
            if len(imgs) > 5:  # rotate so neighbouring columns differ
                seq = [imgs[(c * 3 + k * 7) % len(imgs)] for k in range(5)]
            body = ''.join(tile(b, cid) for b in seq)
            cols.append(f'<div class="pfw-col" style="--c:{c};--t:{46 + c * 4}s" {cid}><div class="pfw-run" {cid}>{body}{body}</div></div>')
        s = s[:m.start(2)] + ''.join(cols) + s[m.end(2):]
        if 'id="zs-projwall"' not in s:
            s = s.replace('</head>', CSS + '</head>', 1)
        open(f, 'w').write(s)
        print(slug, len(pick), 'projects', len(imgs), 'photos', [p[1] for p in pick][:8])


if __name__ == '__main__':
    run()
