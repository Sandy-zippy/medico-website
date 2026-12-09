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


# Sandy 8 Dec: Reception and Waiting Room both showed the Freya logo desk ("coming twice"), the portrait
# exam and work-area photos cropped to something else. One clear photo per room; work area dropped
# (its only photo is a tall autoclave close-up). (room, photo, alt, object-position)
ROOMS = [
    ('Reception', 'freya-medical-surrey-2', 'Reception at Freya Medical, Surrey', '50% 50%'),
    ('Waiting Room', 'freya-medical-surrey-4', 'Waiting area and reception at Freya Medical, Surrey', '50% 50%'),
    ('Exam Room', 'freya-medical-surrey-9', 'Exam room at Freya Medical, Surrey', '50% 50%'),
    ('Staff Room', 'freya-medical-surrey-13', 'Staff room at Freya Medical, Surrey', '50% 50%'),
    ('Hallway', 'freya-medical-surrey-7', 'Hallway at Freya Medical, Surrey', '50% 50%'),
]
FW = [480, 960, 1440, 2048, 2400]


def rooms(sec):
    lis = re.findall(r'<li class="wk-room".*?</li>', sec, re.S)
    tpl = lis[0]
    out = []
    for i, (name, base, alt, pos) in enumerate(ROOMS):
        li = re.sub(r'--i:\d+', f'--i:{i}', tpl, count=1)
        li = re.sub(r'freya-medical-surrey-[\w-]+?-(\d+)\.(avif|jpg)', rf'{base}-\1.\2', li)
        li = re.sub(r'alt="[^"]*"', f'alt="{alt}"', li, count=1)
        li = li.replace('<img ', f'<img style="object-position:{pos}" ', 1)
        li = re.sub(r'(<p class="wk-card"[^>]*>)[^<]*', rf'\g<1>{name}', li, count=1)
        if base.endswith('-waiting'):  # crop of freya-4 (sofa side), only 480/960/1400 exist
            d = f'{B}/img/2026/11/freya/{base}'
            li = re.sub(r'srcset="[^"]*"', f'srcset="{d}-480.avif 480w, {d}-960.avif 960w, {d}-1400.avif 1400w"', li, count=1)
            li = re.sub(r'(<img [^>]*?src=")[^"]*(")', rf'\g<1>{d}-1400.jpg\2', li, count=1)
            li = re.sub(r'width="\d+" height="\d+"', 'width="1400" height="875"', li, count=1)
        if i: li = li.replace('loading="eager"', 'loading="lazy"')
        out.append(li)
    a = sec.find(lis[0]); b = sec.find(lis[-1]) + len(lis[-1])
    sec = sec[:a] + ''.join(out) + sec[b:]
    return re.sub(r'style="--n:\d+"', f'style="--n:{len(ROOMS)}"', sec, count=1)


def walk(s):
    sec = rooms((HERE / 'walk-section.html').read_text())
    m = re.search(r'<section class="walk" data-dark data-walk.*?</section>', s, re.S)
    if m:
        if m.group(0) != sec.replace(H2_OLD, H2_NEW).replace(P_OLD, P_NEW):
            s = s[:m.start()] + sec + s[m.end():]
            count['walk-through rooms'] = 1
    else:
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
    # Dal + Sandy 9 Dec: the rooms felt "zoomed in". No scale-up and whole-room framing on every screen.
    if 'id="zs-walk-whole"' not in s:
        css = ('<style id="zs-walk-whole">.walk .wk-img img{transform:none!important}'
               '@media(max-width:767px){.walk .wk-img,.walk .wk-img picture,.walk .wk-img img{aspect-ratio:3/2!important;height:auto!important}}</style>')
        s = s.replace('</head>', css + '</head>', 1)
        count['walk-through whole rooms'] = 1
    return s


def row_photo(s, href, base, ws, cap, label):
    m = re.search(r'<li class="ti-row" data-cap="([^"]*)"[^>]*> <a href="' + B + href + r'".*?</li>', s, re.S)
    if not m:
        sys.exit(f'home: {label} row not found')
    row = m.group(0)
    if f'/img/{base}-' in row:
        return s
    srcset = ', '.join(f'{B}/img/{base}-{w}.avif {w}w' for w in ws)
    new = re.sub(r'srcset="[^"]*"', f'srcset="{srcset}"', row, count=1)
    new = re.sub(r'(<img src=")[^"]*(")', rf'\g<1>{B}/img/{base}-1440.jpg\2', new, count=1)
    new = new.replace(f'data-cap="{m.group(1)}"', f'data-cap="{cap}"', 1)
    new = re.sub(r'(<span class="ti-rcap"[^>]*>)[^<]*', rf'\g<1>{cap}', new, count=1)
    count[f'{label} photo'] = 1
    return s[:m.start()] + new + s[m.end():]


def medspa(s):
    return row_photo(s, '/portfolio-category/med-spa/', SPA_NEW, SPA_W, SPA_CAP, 'Med Spa')


# Sandy 8 Dec: Medical needs a better setup than the Axis corner; Optometry should show glasses.
def medical_optometry(s):
    s = row_photo(s, '/medical-clinic/', '2026/11/vida/vida-medical-clinic-vancouver-7', [480, 960, 1440, 2048, 2400],
                  'Pictured: Vida Medical Clinic, Vancouver, BC', 'Medical')
    s = re.sub(r'(<span data-ix-cap[^>]*>)Pictured: [^<]*', r'\g<1>Pictured: Vida Medical Clinic, Vancouver, BC', s, count=1)
    return row_photo(s, '/optometry-clinic/', '2023/02/ClearLight-Eyecare-12', [480, 960, 1440, 2048, 2560],
                     'Pictured: ClearLight Eyecare, North Vancouver, BC', 'Optometry')


# Desktop "Find a clinic" shows a separate stack (div.ti-m, one per row, same order as the list).
STACK = {0: ('2026/11/vida/vida-medical-clinic-vancouver-7', [480, 960, 1440, 2048, 2400]),
         3: ('2023/02/ClearLight-Eyecare-12', [480, 960, 1440, 2048, 2560]),
         8: (SPA_NEW, SPA_W)}


def stack(s):
    out, last, n = [], 0, 0
    for i, m in enumerate(re.finditer(r'<div class="ti-m"[^>]*>\s*<picture.*?</picture>', s, re.S)):
        out.append(s[last:m.start()]); blk = m.group(0); last = m.end()
        if i in STACK and f'/img/{STACK[i][0]}-' not in blk:
            base, ws = STACK[i]
            blk = re.sub(r'srcset="[^"]*"', 'srcset="' + ', '.join(f'{B}/img/{base}-{w}.avif {w}w' for w in ws) + '"', blk, count=1)
            blk = re.sub(r'(<img src=")[^"]*(")', rf'\g<1>{B}/img/{base}-1440.jpg\2', blk, count=1)
            n += 1
        out.append(blk)
    if n: count['desktop find-a-clinic photos'] = n
    return ''.join(out) + s[last:]


# Sandy 8 Dec: the form photo goes back to the original (Harvard Place reception), changed on 5 Dec without his OK.
def form_photo(s):
    old, new = '2026/11/freya/freya-medical-surrey-6', '2024/08/Harvard-Place-Medical-Clinic-03'
    ws = [480, 960, 1440, 2048, 2560]
    def one(m):
        f = m.group(0)
        if f'/img/{old}-' not in f:
            return f
        f = re.sub(r'srcset="[^"]*"', 'srcset="' + ', '.join(f'{B}/img/{new}-{w}.avif {w}w' for w in ws) + '"', f, count=1)
        f = re.sub(r'(<img src=")[^"]*(")', rf'\g<1>{B}/img/{new}-1440.jpg\2', f, count=1)
        count['form photo back to Harvard Place'] = count.get('form photo back to Harvard Place', 0) + 1
        return f
    return re.sub(r'<figure class="cf-shot.*?</figure>', one, s, flags=re.S)


def main():
    p = ROOT / 'index.html'
    s = p.read_text()
    t = form_photo(stack(medical_optometry(medspa(walk(s)))))
    if t != s:
        p.write_text(t)
    for k, v in count.items():
        print(f'{k}: {v}')
    if not count:
        print('nothing to change')


if __name__ == '__main__':
    main()
