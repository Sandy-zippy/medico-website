"""Construction page rebuilt in the /services/ design language (Sandy 8 Dec, card: "Services style, Dal's words").

Runs AFTER _tools/audit-2026-12-07, _tools/mobile-2026-12-07 and _tools/home-2026-12-08.
- /construction/ main = the Services 3D scroll scene (sv) + the "Full Scope" accordion (scope) + the form.
  Words are Dal's (4 Dec page he approved on 5 Dec + his 5 Dec stage list), cut to labels.
- Every page: the form photo goes back to Harvard Place 03 (Sandy 8 Dec: never change it unasked).
Idempotent.
"""
import re, glob, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
B = '/medico-website'
C = 'data-astro-cid-mjittxup'
count = {}
def bump(k): count[k] = count.get(k, 0) + 1

SVC = open('services/index.html', encoding='utf-8').read()
PLUS = re.search(r'<svg\s+xmlns[^>]*class="sc-plus"\s*>.*?</svg>', SVC, re.S).group(0)

def pic(base, alt, sizes='(min-width: 1024px) 640px, 100vw', bg='232,232,232', eager=False, cls=''):
    ws = sorted(int(m.group(1)) for f in glob.glob(base + '-*.avif') if (m := re.fullmatch(re.escape(base) + r'-(\d+)\.avif', f)))
    js = [int(m.group(1)) for f in glob.glob(base + '-*.jpg') if (m := re.fullmatch(re.escape(base) + r'-(\d+)\.jpg', f))]
    jw = 1440 if 1440 in js else max(js)
    from PIL import Image; w, h = Image.open(f'{base}-{jw}.jpg').size
    ss = ', '.join(f'{B}/{base}-{x}.avif {x}w' for x in ws)
    load = 'loading="eager" fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<picture class="{cls}" style="background:rgb({bg});"><source type="image/avif" srcset="{ss}" sizes="{sizes}">'
            f'<img src="{B}/{base}-{jw}.jpg" alt="{alt}" width="{w}" height="{h}" {load} decoding="async"></picture>')

# ------------------------------------------------------------------ 3D scroll scene (Sandy 8 Dec round 2)
# Own scene (_astro/con-build.js + con-scroll.js): every chapter SHOWS its step. Words = Dal's (4 Dec page he approved, 5 Dec stage list).
H1 = 'From an empty shell to a finished clinic.'
LEDE = 'Medical, Dental, Optometry, Pharmacy and Veterinary clinics, built on one fixed-price contract.'
CH = [  # (rail, title, line, [(label, one-liner, anchor xyz, offset px, t)])
    ('Demolition', 'Demolition and build-out', 'From an empty shell or an old fit-out.',
     [('Demolition', 'The old fit-out comes out, down to the shell.', '-1,1.6,-3.4', '-60,-150', .1),
      ('Build-out', 'The new plan is set out on the slab.', '2,0,-1.4', '140,80', .65)]),
    ('Framing', 'Framing', 'Every new wall, framed in steel studs.',
     [('Framing', 'Steel studs and track, built to the drawings.', '-3.5,2.7,-3', '-40,-160', .15),
      ('Sub-trade management', 'We hire and manage every trade on site.', '3.5,1.4,-1.4', '150,-120', .5)]),
    ('Plumbing and electrical', 'Plumbing, electrical and mechanical', 'Run inside the walls before they close.',
     [('Plumbing', 'Water and drains to every sink.', '-4.35,0.6,-3.85', '-60,-160', .1),
      ('Electrical', 'Power and data to every room.', '0,2.55,-1.2', '150,-150', .4),
      ('Mechanical', 'Heating, cooling and fresh air.', '-4,2.8,1.6', '-80,120', .65)]),
    ('Ceilings and flooring', 'Ceilings, flooring and finishes', 'The walls close and the rooms appear.',
     [('Finishes', 'Drywall, paint and trims.', '-3.5,2.2,-2', '-60,-160', .1),
      ('Flooring', 'Laid wall to wall.', '-3,0,2.4', '-60,120', .45),
      ('Ceilings', 'Grid, tiles and lighting.', '3,2.9,2.6', '150,-150', .7)]),
    ('Millwork', 'Millwork', 'Drawn with your clinic and installed with the build.',
     [('Reception desk', 'The first thing every patient sees.', '3.1,1.1,2.6', '150,60', .05),
      ('Exam room cabinets', 'Sized for each room and each instrument.', '-1.95,1.6,-4.1', '-60,-160', .3),
      ('Medical-grade laminates', 'Non-porous where hands and fluids are.', '-5.6,0.9,0.55', '-80,110', .55)]),
    ('Final occupancy', 'Inspections and final occupancy', 'Inspected, signed off and handed over.',
     [('City inspections', 'Booked and attended through to final occupancy.', '-5.25,3.4,-3', '-60,-150', .3),
      ('Final college approvals', 'Ready for your college’s sign-off.', '1.75,3.4,-3', '150,-150', .45),
      ('Signage', 'Interior and exterior signage for your clinic’s brand.', '0,2.9,4.6', '150,40', .6),
      ('Keys', 'Handoff, client move-in and your first patient.', '0.9,1.2,4.5', '-80,90', .8)]),
]

def sv_section():
    a = SVC.find('<section class="sv"'); b = SVC.find('<section class="scope"')
    t = SVC[a:b].rstrip()
    t = t.replace('<section class="sv" data-sv ', '<section class="sv con" data-con ', 1)
    t = re.sub(r'(<span aria-current="page" ' + C + r'>)Services(</span>)', r'\1Construction\2', t)
    t = re.sub(r'(<p class="sv-kick" ' + C + r'>).*?(</p>)', r'\1Construction\2', t)
    t = re.sub(r'(<h1 id="sv-h1" ' + C + r'>).*?(</h1>)', r'\g<1>' + H1 + r'\2', t)
    t = re.sub(r'(<p class="sv-lede" ' + C + r'>).*?(</p>)', r'\g<1>' + LEDE + r'\2', t)
    t = re.sub(r'(<p class="sv-cue")', f'<div class="svh-ctas" {C}><a class="btn btn-primary" href="#consult" {C}>Check My Unit</a></div> ' + r'\1', t, count=1)
    rail = ''.join(f'<li {C}>{c[0]}<i {C}><b {C}></b></i></li>' for c in CH)
    t = re.sub(r'(<ol class="sv-rail"[^>]*>).*?(</ol>)', lambda m: m.group(1) + ' ' + rail + ' ' + m.group(2), t, flags=re.S)
    arts = []
    for i, (_, title, line, labs) in enumerate(CH):
        li = ''.join(f'<li class="sv-lab" data-a="{a_}" data-o="{o_}" data-t="{t_}" {C}><b {C}>{l}</b><span {C}>{d}</span></li>' for l, d, a_, o_, t_ in labs)
        arts.append(f'<article class="sv-ch" data-ch="{i}" {C}> <img class="sv-still" src="{B}/construction/con-{i + 1}.webp" alt="3D model of the clinic unit at the {title.lower()} stage" width="1200" height="800" loading="lazy" decoding="async" {C}> '
                    f'<div class="sv-txt" {C}> <h2 {C}>{title}</h2> <p class="sv-line" {C}>{line}</p> </div> <ul class="sv-labs" role="list" {C}> {li} </ul> </article>')
    t = re.sub(r'<article class="sv-ch".*</article>', lambda m: ''.join(arts), t, count=1, flags=re.S)
    t = re.sub(r'\s*<figure class="sv-done".*?</figure>', '', t, flags=re.S)
    return t

# ------------------------------------------------------------------ What construction covers (Services accordion)
def item(title, line, body=''):
    if not body:
        return f'<details class="sc-item" {C}> <summary {C}><span class="sc-t" {C}><b {C}>{title}</b>' + (f'<span {C}>{line}</span>' if line else '') + '</span></summary> </details>'
    return (f'<details class="sc-item" {C}> <summary {C}><span class="sc-t" {C}><b {C}>{title}</b><span {C}>{line}</span></span>{PLUS}</summary> '
            f'<div class="sc-body" {C}> <p {C}>{body}</p> </div> </details>')

def article(i, fig, h, lead, items, dark=False, after=''):
    return (f'<article class="sc-ch" aria-labelledby="sc-h-{i}" {C}> <figure class="sc-doc{" dark" if dark else ""}" {C}>{fig}</figure> '
            f'<div class="sc-col" {C}> <h3 id="sc-h-{i}" {C}>{h}</h3> <p class="sc-lead" {C}>{lead}</p> ' + ''.join(item(*x) for x in items) + after + ' </div> </article>')

def mini(kind, still, alt):
    return f'<canvas class="sc-3d" data-con-mini="{kind}" aria-hidden="true" {C}></canvas><picture class style="background:rgb(238,243,248);"><img src="{B}/construction/{still}" alt="{alt}" width="1200" height="800" loading="lazy" decoding="async"></picture>'

MAINT = f'<a class="link" href="{B}/maintenance/">maintenance</a>'
def scope_section():
    arts = [
        article(0, mini('wall', 'acc-wall.webp', '3D model of a clinic wall built from steel studs, plumbing and wiring to paint'), 'Construction', 'From an empty shell or an old fit-out to finished rooms.', [
            ('Demolition and build-out', 'Framing, plumbing, electrical, mechanical, ceilings, flooring and finishes.', 'From an empty shell or an old fit-out to finished rooms: framing, plumbing, electrical, mechanical, ceilings, flooring and finishes.'),
            ('Construction management', 'Trades are coordinated early to avoid change orders and schedule delays.', 'You get one schedule and one budget to track.'),
            ('Sub-trade management', 'We hire and manage every trade on site.', 'Every trade we hire has years of healthcare experience and is accredited. We manage them all on site, so you never chase a plumber or an electrician yourself.'),
            ('City inspections', 'We book and attend the inspections through the build.', 'We book and attend the inspections through the build and through to final occupancy.'),
            ('Signage', 'Interior and exterior signage for your clinic’s brand.', 'Installed with the build.')]),
        article(1, mini('desk', 'acc-desk.webp', '3D model of a reception desk and cabinets being assembled'), 'Millwork', 'Reception desks, exam room cabinets and storage, drawn with your clinic and installed with the build.', [
            ('Medical-grade laminates', 'Non-porous where hands and fluids are.', 'Porous surfaces hold moisture and are hard to disinfect, so clinical areas get non-porous, medical-grade laminates and sealed edges.'),
            ('Instrument cabinets', 'Sized for each room and each instrument.', 'Upper and lower cabinets, counters and sinks, laid out with the room.'),
            ('Pre-built displays', 'For Optometry and Dental clinics.', f'Frame walls and displays, built and fitted on site. More on our <a class="link" href="{B}/millwork/">millwork</a>.')]),
        article(2, f'<canvas class="sc-3d" data-mini="plan" aria-hidden="true" {C}></canvas>' + pic('img/2021/09/design-side', 'Medico floor plan drawing for a clinic build'),
                'One fixed-price contract', 'The price is agreed before the first wall goes up.', [
            ('CCDC 2', 'The standard Canadian contract for a fixed-price build.', 'No surprise costs.'),
            ('One number', 'Scope changes are priced and approved by you first.', 'Every change is documented and signed off before the work is done.'),
            ('Every trade', 'Hired, scheduled and managed by us.', 'One team from the first wall to the keys.')]),
        article(3, mini('door', 'acc-door.webp', '3D model of the clinic entrance at handover: checks, sign, keys, doors open'), 'Handover', 'Six steps from the last trade to your first patient.', [
            ('Client walk-throughs', ''), ('Deficiency checklist', ''), ('Final city inspections', ''), ('Final occupancy', ''), ('Final college approvals', ''), ('Handoff and move-in', '')],
            after=f'<p class="sc-after" {C}>After handover, the same team stays on for {MAINT}.</p>'),
    ]
    return (f'<section class="scope" aria-labelledby="scope-h" {C}> <div class="wrap" {C}> <header class="sc-head" {C}> '
            f'<h2 id="scope-h" {C}>What construction covers</h2> <p {C}>One team on the contract, from demolition to keys. Open any line for the detail.</p> </header> '
            f'<div class="sc-cols" {C}> ' + ' '.join(arts) + ' </div> </div> </section>')

import ast
_MOB = ast.parse(open('_tools/mobile-2026-12-07/apply.py', encoding='utf-8').read())
SXJS = next(ast.literal_eval(n.value) for n in _MOB.body if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'SXJS')

SVC_JS = [m for m in re.findall(r'<script type="module" src="/medico-website/_astro/services\.astro_astro_type_script_index_0[^"]+"></script>', SVC)] + ['<script type="module" src="/medico-website/_astro/con-scroll.js"></script>']
DROP_JS = re.findall(r'<script type="module" src="/medico-website/_astro/services\.astro_astro_type_script_index_1[^"]+"></script>', SVC)

def construction(s):
    m0 = s.find('<main id="main">'); cf = s.find('<section class="cf', m0)
    lead_js = re.match(r'<main id="main">(<script type="module">.*?</script>)', s[m0:], re.S)
    keep = lead_js.group(1) if lead_js else ''
    body = '<main id="main">' + keep + '<style id="zs-con-css">#sv-h1{max-width:12ch}.sv-hero .svh-ctas{margin:22px 0 6px}.sc-item summary:not(:has(.sc-plus)){cursor:default}.sc-after{margin-top:var(--s-4,16px);font-size:var(--fs-sm)}.con .sv-rail li{font-size:12px}</style>' + sv_section() + ' ' + scope_section() + ' '
    if s[m0:cf] != body:
        s = s[:m0] + body + s[cf:]; bump('construction main rebuilt')
    # old page scripts (reveal + hero CTA toggle that hid the nav button) go; Services scene scripts come in
    for pat in [r'<script>\(\(\)=>\{const e=\[\.\.\.document\.querySelectorAll\("\.sv \[data-rv\]"\)\].*?</script>',
]:
        t = re.sub(pat, '', s, flags=re.S)
        if t != s: s = t; bump('old service-page script removed')
    if SXJS not in s:
        s = s.replace('</body>', SXJS + '</body>', 1); bump('one-CTA toggle script added')
    t = re.sub(r'(<img class="ft-logo" src="/medico-website/brand/the-medico-group\.png" alt="")(?: aria-hidden="true")+', r'\1 aria-hidden="true"', s)
    t = re.sub(r'(<img class="ft-logo" src="/medico-website/brand/the-medico-group\.png" alt="") (?!aria-hidden)', r'\1 aria-hidden="true" ', t)
    if t != s: s = t; bump('footer logo marked decorative')
    for js in DROP_JS:
        if js in s: s = s.replace(js, ''); bump('services scene driver removed')
    for js in SVC_JS:
        if js not in s:
            s = s.replace('<script type="module" src="/medico-website/_astro/Base.astro', js + '<script type="module" src="/medico-website/_astro/Base.astro', 1); bump('services scene script added')
    # Construction is a landing page: it carries the gate marker so nothing ungated ships.
    if '<meta name="zs-gate" content="web"' in s:
        s = s.replace('<meta name="zs-gate" content="web"', '<meta name="zs-gate" content="landing-page-build"', 1); bump('gate marker set')
    return s

FORM_OLD = 'img/2026/11/freya/freya-medical-surrey-6'
FORM_NEW = 'img/2024/08/Harvard-Place-Medical-Clinic-03'
def form_photo(s):
    def fig(m):
        t = m.group(0)
        if FORM_OLD not in t: return t
        bump('form photo back to Harvard Place')
        p = pic(FORM_NEW, 'Reception at Harvard Place Medical Clinic, Vancouver', sizes='(min-width: 960px) 40vw, 100vw', bg='200,200,200')
        return re.sub(r'<picture.*?</picture>', lambda _: p, t, count=1, flags=re.S)
    return re.sub(r'<figure class="cf-shot[^"]*"[^>]*>.*?</figure>', fig, s, flags=re.S)

for path in sorted(glob.glob('**/index.html', recursive=True)):
    if path.startswith('_'): continue
    s0 = open(path, encoding='utf-8').read(); s = form_photo(s0)
    if path == 'construction/index.html': s = construction(s)
    if s != s0: open(path, 'w', encoding='utf-8').write(s)

print('\n'.join(f'{v:4}  {k}' for k, v in sorted(count.items())) or 'nothing to change')
