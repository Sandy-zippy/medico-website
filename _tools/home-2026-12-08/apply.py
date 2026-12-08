"""Home page: the two of Dal's 5 Dec asks that were still open on 8 Dec.

1. "One clinic, door to door" (call 1:51 to 1:52): Dal liked the walk-through ("it looks nice",
   "this clinic is great") but not its tagline, and wanted less zoomed photos and fewer Harvard
   shots. PR 5 removed the whole section. This puts the Freya Medical walk-through back (Freya, not
   Harvard) under a new headline. Saved markup: walk-section.html (from main 6f074a6).
2. Med Spa photo (call 1:50): "we need a better picture for Med Spa". Find a clinic showed Shangyee
   Wellness for both Naturopathy and Med Spa. Now a real Medico med spa treatment room (2023 Park
   Royal build), captioned without the clinic name.

Run on the built pages AFTER _tools/audit-2026-12-07/apply.py and _tools/mobile-2026-12-07/apply.py.
Idempotent.
"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
B = '/medico-website'
HERE = pathlib.Path(__file__).resolve().parent

H2_OLD = 'Every room, built by one team.'
H2_NEW = 'Picture your clinic, room by room.'
P_OLD = 'Freya Medical, Surrey, BC. Every room, planned, designed and built by Medico.'
P_NEW = 'This is Freya Medical in Surrey, BC. Reception to staff room, designed and built by Medico.'

SPA_OLD = '2026/02/Shangyee-Wellness-09-1'
SPA_NEW = '2023/05/Cur-Laser-and-Skin-Park-Royal-13'
SPA_W = [480, 960, 1440, 2048, 2560]
SPA_CAP = 'Pictured: Med Spa treatment room, West Vancouver, BC'

count = {}


def walk(s):
    if 'data-walk' not in s:
        sec = (HERE / 'walk-section.html').read_text()
        a = s.find('<section class="wall')
        if a < 0:
            sys.exit('home: "wall" section not found, walk-through not restored')
        s = s[:a] + sec + ' ' + s[a:]
        count['walk-through restored'] = 1
    if H2_OLD in s or P_OLD in s:
        s = s.replace(H2_OLD, H2_NEW).replace(P_OLD, P_NEW)
        count['walk-through headline'] = 1
    if 'id="zs-walk-css"' not in s:
        css = ('<style id="zs-walk-css">.walk .wk-head h2,.walk .wk-head p{text-shadow:0 1px 12px rgba(0,0,0,.55)}'
               '.walk .wk-head p{color:#fff;opacity:.92}</style>')
        s = s.replace('</head>', css + '</head>', 1)
        count['walk-through headline legibility'] = 1
    return s


def medspa(s):
    m = re.search(r'<li class="ti-row" data-cap="([^"]*)"[^>]*> <a href="' + B + r'/portfolio-category/med-spa/".*?</li>', s, re.S)
    if not m:
        sys.exit('home: Med Spa row not found')
    row = m.group(0)
    if SPA_NEW in row:
        return s
    srcset = ', '.join(f'{B}/img/{SPA_NEW}-{w}.avif {w}w' for w in SPA_W)
    new = re.sub(r'srcset="[^"]*"', f'srcset="{srcset}"', row, count=1)
    new = re.sub(r'(<img src=")[^"]*(")', rf'\g<1>{B}/img/{SPA_NEW}-1440.jpg\2', new, count=1)
    new = new.replace(f'data-cap="{m.group(1)}"', f'data-cap="{SPA_CAP}"', 1)
    new = re.sub(r'(<span class="ti-rcap"[^>]*>)[^<]*', rf'\g<1>{SPA_CAP}', new, count=1)
    count['Med Spa photo'] = 1
    return s[:m.start()] + new + s[m.end():]


def main():
    p = ROOT / 'index.html'
    s = p.read_text()
    t = medspa(walk(s))
    if t != s:
        p.write_text(t)
    for k, v in count.items():
        print(f'{k}: {v}')
    if not count:
        print('nothing to change')


if __name__ == '__main__':
    main()
