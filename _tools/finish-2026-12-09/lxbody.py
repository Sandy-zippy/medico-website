"""Clean Room pages, body rebuilt into the site pattern (Sandy 9 Dec 6:07 PM IST: the Clean Room pages had "the same
problem": a new banner over the old wall of text). Each page's questions become rows that open like the sector pages,
each row with its own clip (slow camera moves on a real lab or Pharmacy photo, tagged "Room: Job"); tables and lists stay
inside the rows, unchanged. FAQ becomes a short accordion, Related and Sources a compact strip. The facts and sources are
the page's own; nothing new is claimed.
Usage: python3 lxbody.py [--clips] [page ...]   (--clips renders the row clips; without it only the HTML is rebuilt)
Run after labsub.py and lx_gatefix.py, then hero_css.py, then clips-play LAST. Idempotent."""
import os, re, sys, glob, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, '_tools/real-pages-2026-12-09')); sys.dont_write_bytecode = True
os.chdir(ROOT)
from lib import B, C, PLUS, video
from labsub_cfg import PAGES as LXP, SITE
from PIL import Image

L = 'img/2026/12/coastal-care-lab/'
LAB, HUM, CCP = 'Coastal Care Compounding Lab', 'Humble Compounding Pharmacy', 'Coastal Care Pharmacy'
# Photos for the row clips (no empty-shelf shots). key -> (base, room, job)
POOL = {
 'site-01': (L + 'site-01', 'Clean room', LAB), 'site-02': (L + 'site-02', 'Clean room', LAB),
 'site-05': (L + 'site-05', 'Modular pod', LAB), 'site-06': (L + 'site-06', 'Lab', LAB), 'site-07': (L + 'site-07', 'Outside the pod', LAB),
 'site-08': (L + 'site-08', 'Ductwork', LAB), 'site-09': (L + 'site-09', 'Mezzanine', LAB), 'site-01c': (L + 'site-01c', 'Clean room', LAB),
 'hood': ('img/2026/06/AME02901-HDR', 'Compounding room', HUM), 'sink': ('img/2026/06/AME02909-HDR', 'Compounding room sink', HUM),
 'h2879': ('img/2026/06/AME02879-HDR', 'Dispensing counter', HUM), 'h2878': ('img/2026/06/AME02878-HDR', 'Pharmacist workstation', HUM),
 'ccwin': ('img/2021/09/Coastal_care_pharmacy_02-1', 'Compounding lab window', CCP), 'ccdisp': ('img/2021/09/Coastal_care_pharmacy_11-1', 'Dispensary', CCP),
 'cc10': ('img/2021/09/Coastal_care_pharmacy_10-1', 'Dispensary shelving', CCP), 'cc09': ('img/2021/09/Coastal_care_pharmacy_09-1', 'Dispensary counter', CCP),
 'cc04': ('img/2021/09/Coastal_care_pharmacy_04-1', 'Prescription drop-off', CCP),
}
ORDER = ['site-02', 'site-01', 'site-05', 'site-08', 'hood', 'sink', 'ccwin', 'site-07', 'site-09', 'site-06', 'site-01c',  # rooms first
         'ccdisp', 'h2879', 'cc10', 'h2878', 'cc09', 'cc04']
NROOM = 11
H2 = {
 'certification-commissioning': 'What handover takes', 'compounding-pharmacy-design-build': 'How a compounding build runs',
 'hazardous-compounding': 'What a hazardous room needs', 'hospital-pharmacy': 'What a hospital upgrade involves',
 'modular-vs-built-in': 'How the two compare', 'non-sterile-compounding-lab': 'What a Compounding Lab needs',
 'sterile-compounding': 'What a sterile room needs', 'guides/cleanroom-project-timeline': 'Where the months go',
 'guides/hospital-pharmacy-phasing': 'How phasing works', 'guides/napra-cleanroom-requirements': 'What NAPRA asks for',
 'guides/pharmacy-renovation-approval': 'What the College asks for', 'guides/usp-797-vs-napra': 'Where the two differ',
 'projects/coastal-care-sterile-suite': 'How the suite was built', 'projects/humble-compounding': 'How the room was built',
}
MOVES = [(.5, 1.0, 1.1, .45, .55, .5, .5), (.5, 1.1, 1.0, .5, .5, .4, .6), (.5, 1.0, 1.1, .55, .45, .5, .5), (.5, 1.08, 1.0, .5, .5, .6, .4)]
F = [l.split(':')[0] for l in subprocess.run(['fc-list'], capture_output=True, text=True).stdout.splitlines()
     if 'Inter-' in l and 'SemiBold.otf' in l][0]


def best(base):
    c = []
    for f in glob.glob(os.path.join(ROOT, base) + '-*'):
        m = re.fullmatch(re.escape(os.path.join(ROOT, base)) + r'-(\d+)\.(avif|jpg|webp)', f)
        if m: c.append((int(m.group(1)), m.group(2) != 'avif', f))
    return max(c)[2]


def esc(t): return t.replace(':', '\\:').replace("'", '’').replace(',', '\\,')


def render(page, key, photo, mv):
    """One photo, 4 s slow move, 3:2, up to 1080x720, tagged. Same four files as every other clip."""
    base, room, job = POOL[photo]
    im = Image.open(best(base)).convert('RGB'); w, h = im.size
    O = tempfile.mkdtemp(prefix='lx-'); p = f'{O}/src.png'; im.save(p)
    a = 1.5; cw, ch = (round(h * a), h) if w / h > a else (w, round(w / a))
    ow = min(1080, cw); ow -= ow % 2; oh = round(ow / a); oh -= oh % 2; s = ow / 1080
    cx, z0, z1, x0, x1, y0, y1 = mv; n = 120; t = f'on/{n - 1}'
    txt = (f"drawtext=fontfile={F}:text='{esc(room + ': ' + job)}':x={round(24 * s)}:y=h-th-{round(26 * s)}:fontsize={round(28 * s)}:"
           f"fontcolor=0x0b1a33:box=1:boxcolor=white@0.95:boxborderw={round(12 * s)}")
    vf = (f"crop={cw}:{ch}:{round((w - cw) * cx)}:{round((h - ch) / 2)},scale={ow * 2}:{oh * 2}:flags=lanczos,"
          f"zoompan=z='{z0}+({z1 - z0})*{t}':x='(iw-iw/zoom)*({x0}+({x1 - x0})*{t})':y='(ih-ih/zoom)*({y0}+({y1 - y0})*{t})':d={n}:s={ow}x{oh}:fps=30,setsar=1,{txt}")
    nn = f'{O}/{key}'
    r = lambda c: subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + c, check=True)
    r(['-i', p, '-vf', vf, '-frames:v', str(n), '-c:v', 'libx264', '-crf', '21', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', nn + '.mp4'])
    r(['-i', nn + '.mp4', '-c:v', 'libvpx-vp9', '-b:v', '0', '-crf', '33', '-row-mt', '1', nn + '.webm'])
    r(['-ss', '0.3', '-i', nn + '.mp4', '-frames:v', '1', '-c:v', 'libwebp', '-q:v', '84', nn + '.webp'])
    r(['-i', nn + '.mp4', '-vf', 'fps=12,scale=720:-2:flags=lanczos', '-c:v', 'libwebp', '-lossless', '0', '-q:v', '55',
       '-compression_level', '6', '-loop', '0', '-an', nn + '.anim.webp'])
    for ext in ('mp4', 'webm', 'webp', 'anim.webp'):
        subprocess.run(['cp', f'{nn}.{ext}', os.path.join(ROOT, 'pharmacy-clean-rooms', page, f'{key}.{ext}')], check=True)
    subprocess.run(['rm', '-r', O])


def strip(t): return re.sub(r'<[^>]+>', '', t).strip()


def parse(prose):
    """-> intro paragraph html, [(h2 text, bold line html, body html)], [(q, a html)], related ul html, sources ol html"""
    parts = re.split(r'(<h2 id="[^"]*">.*?</h2>)', prose, flags=re.S)
    head, secs = parts[0], [(strip(parts[i]), re.search(r'id="([^"]*)"', parts[i]).group(1), parts[i + 1]) for i in range(1, len(parts), 2)]
    ps = re.findall(r'<p>(.*?)</p>', head, re.S)
    intro = next(p for p in ps if not p.startswith('<em>') and not p.startswith('<strong><a'))
    rows, faq, rel, src = [], [], '', ''
    for title, hid, body in secs:
        if hid == 'faq':
            faq = [(strip(q), a.strip()) for q, a in re.findall(r'<h3 id="[^"]*">(.*?)</h3>\s*(.*?)(?=<h3 |\Z)', body, re.S)]
        elif hid == 'related':
            rel = re.search(r'<ul>.*?</ul>', body, re.S).group(0)
        elif hid == 'sources':
            src = re.search(r'<ol>.*?</ol>', body, re.S).group(0)
        else:
            m = re.match(r'\s*<p><strong>(.*?)</strong></p>\s*', body, re.S)
            line, rest = (m.group(1), body[m.end():]) if m else ('', body)
            rest = re.sub(r'<hr>.*', '', rest, flags=re.S).strip()
            rows.append((title, line, rest))
    return intro, rows, faq, rel, src


def row(title, line, body, k):
    return (f'<details class="sc-item" data-clip="{k}" {C}> <summary {C}><span class="sc-t" {C}><b {C}>{title}</b>'
            f'<span {C}>{line}</span></span>{PLUS}</summary> <div class="sc-body lxb" {C}>{body}</div> </details>')


CSS = ('<style id="zs-lxbody">'
       '.lx-scope{padding-bottom:clamp(48px,6vw,88px)}.lx-scope .sc-cols{display:block}.lx-scope .sc-ch{grid-template-columns:minmax(0,1fr) minmax(0,1.05fr)}'
       '.lx-scope .sc-head p{max-width:62ch}.lx-scope .sc-ch{align-items:start}'
       '@media(min-width:901px){.lx-scope .sc-doc{position:sticky;top:112px}}'
       '.lxb{font-size:16px;line-height:1.65;color:var(--ink-2,#334155)}.lxb>*{margin:0 0 14px}.lxb>:last-child{margin-bottom:4px}'
       '.lxb a{color:var(--primary-ink,#155e9c);text-decoration:underline;text-underline-offset:2px}'
       '.lxb ul,.lxb ol{padding-left:20px}.lxb li{margin:0 0 6px}.lxb .tbl{overflow:visible;margin:6px 0 16px}'
       '.lxb table{width:100%;border-collapse:collapse;font-size:14px;line-height:1.45}.lxb th,.lxb td{text-align:left;vertical-align:top;padding:9px 10px;border-bottom:1px solid #e3e8ef}'
       '.lxb th{font-weight:600;background:#f3f6fa;color:#0b1a33}'
       '.lx-more{padding:clamp(48px,6vw,88px) 0;background:#f5f7fa}.lx-more .wrap{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,1fr);gap:clamp(32px,5vw,72px);align-items:start}'
       '.lx-more h2{font:700 clamp(26px,2.6vw,36px)/1.1 var(--display,Inter Tight,sans-serif);letter-spacing:-.03em;margin:0 0 18px;color:#0b1a33}'
       '.lx-more h3{font:600 15px/1.3 var(--display,Inter Tight,sans-serif);margin:0 0 10px;color:#0b1a33}'
       '.lx-faq{border-top:1px solid #dde3ea}.lx-faq details{border-bottom:1px solid #dde3ea}.lx-faq summary{list-style:none;cursor:pointer;display:flex;justify-content:space-between;gap:16px;'
       'padding:16px 0;font:600 17px/1.35 var(--display,Inter Tight,sans-serif);color:#0b1a33}.lx-faq summary::-webkit-details-marker{display:none}'
       '.lx-faq summary:after{content:"+";font-weight:400;font-size:22px;line-height:1;color:#1a73bb;transition:transform .3s}.lx-faq details[open] summary:after{transform:rotate(45deg)}'
       '.lx-faq .lxb{padding:0 0 16px}'
       '.lx-notes{display:grid;gap:28px;font-size:14px;line-height:1.5;color:#475569}.lx-notes ul,.lx-notes ol{margin:0;padding-left:18px}.lx-notes li{margin:0 0 6px}'
       '.lx-notes a{color:#155e9c}.lx-notes details summary{cursor:pointer;font:600 15px/1.3 var(--display,Inter Tight,sans-serif);color:#0b1a33;margin-bottom:10px}'
       '.lx-by{font-size:13px;color:#64748b;margin:0}'
       '@media(max-width:900px){.lx-scope .sc-ch{grid-template-columns:1fr}.lx-more .wrap{grid-template-columns:1fr}}'
       '@media(max-width:760px){.lxb table,.lxb thead,.lxb tbody,.lxb tr,.lxb td{display:block}.lxb thead{display:none}.lxb tr{padding:10px 0;border-bottom:1px solid #e3e8ef}'
       '.lxb td{border:0;padding:2px 0}.lxb td[data-label]:not([data-label=""]):before{content:attr(data-label) ": ";font-weight:600;color:#0b1a33}'
       '.lxb td[data-label=""]{font-weight:600;color:#0b1a33}}'
       '</style>')


def build(page, clips=False):
    p = f'pharmacy-clean-rooms/{page}/index.html'; s0 = s = open(p, encoding='utf-8').read()
    m = re.search(r'<section class="wrap page-body"[^>]*>\s*<div class="prose cr-prose"[^>]*>(.*?)</div>\s*<aside class="rail"[^>]*>.*?</aside>\s*</section>', s, re.S)
    if not m:
        if 'class="scope lx-scope' in s:  # refresh the CSS only
            s = re.sub(r'<style id="zs-lxbody">.*?</style>', '', s, flags=re.S).replace('</head>', CSS + '</head>', 1)
            if s != s0: open(p, 'w', encoding='utf-8').write(s); print(page, 'css refreshed')
        else: print(page, 'NO page-body')
        return
    prose = m.group(1)
    by = re.search(r'<p><em>(.*?)</em></p>', prose, re.S)
    intro, rows, faq, rel, src = parse(prose)
    hero = set(LXP[page][3])
    rooms = [k for k in ORDER[:NROOM] if k not in hero]; rest = [k for k in ORDER[NROOM:] if k not in hero]
    off = list(LXP).index(page) * 2 % len(rooms); pool = rooms[off:] + rooms[:off] + rest
    assert len(rows) <= len(pool), (page, len(rows))
    src_dir = f'{B}/pharmacy-clean-rooms/{page}'
    items, vids = [], []
    for n, (title, line, body) in enumerate(rows):
        k = f'lx-r{n + 1}'; ph = pool[n]; base, room, job = POOL[ph]
        if clips: render(page, k, ph, MOVES[n % len(MOVES)])
        vids.append(video('rc-v', src_dir, k, f'{room} at {job}, slow camera move on a real photo', 1080, 720, n == 0))
        items.append(row(title, line, body, k))
    art = (f'<article class="sc-ch" aria-label="{H2[page]}" {C}> <figure class="sc-doc rc-fig" {C}><div class="rc-clips" {C}>{"".join(vids)}</div></figure> '
           f'<div class="sc-col" {C}> ' + ''.join(items) + ' </div> </article>')
    scope = (f'<section class="scope lx-scope" aria-labelledby="scope-h" {C}> <div class="wrap" {C}> <header class="sc-head" {C}> '
             f'<h2 id="scope-h" {C}>{H2[page]}</h2> <p {C}>{intro}</p> </header> <div class="sc-cols" {C}> {art} </div> </div> </section>')
    faqh = ''.join(f'<details><summary>{q}</summary><div class="lxb">{a}</div></details>' for q, a in faq)
    notes = ''
    if rel: notes += f'<div><h3>Related</h3>{rel}</div>'
    if src: notes += f'<details><summary>Sources</summary>{src}</details>'
    if by: notes += f'<p class="lx-by">{by.group(1)}</p>'
    more = (f'<section class="lx-more" aria-labelledby="lx-faq-h"> <div class="wrap"> <div> <h2 id="lx-faq-h">Common questions</h2> '
            f'<div class="lx-faq">{faqh}</div> </div> <div class="lx-notes">{notes}</div> </div> </section>') if faq or notes else ''
    s = s[:m.start()] + scope + more + s[m.end():]
    s = re.sub(r'<style id="zs-lxbody">.*?</style>', '', s, flags=re.S).replace('</head>', CSS + '</head>', 1)
    if s != s0:
        open(p, 'w', encoding='utf-8').write(s); print(page, len(rows), 'rows', len(faq), 'faq', flush=True)


if __name__ == '__main__':
    a = sys.argv[1:]; clips = '--clips' in a; a = [x for x in a if x != '--clips']
    for pg in a or list(LXP):
        build(pg, clips)
