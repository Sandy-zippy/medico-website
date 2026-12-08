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

# ------------------------------------------------------------------ 3D scroll scene (sv)
CH = [  # (title, line, [(label, one-liner)]) -- anchors reuse the Services unit coordinates per phase
    ('Build-out', 'From an empty shell or an old fit-out to finished rooms.',
     [('Demolition and build-out', 'Framing, plumbing, electrical, mechanical, ceilings, flooring and finishes.'),
      ('Construction management', 'Trades coordinated early to avoid change orders and schedule delays.')]),
    ('Trades', 'One schedule and one budget to track.',
     [('Sub-trade management', 'We hire and manage every trade on site.'),
      ('Millwork', 'Desks and cabinets drawn with your clinic, built with it.'),
      ('City inspections', 'Booked and attended through to final occupancy.')]),
    ('Keys', 'From the last trade to your first patient.',
     [('Signage', 'Interior and exterior signage for your clinic’s brand.'),
      ('Final approvals', 'City final, occupancy and college approvals.')]),
]
RAIL = ['Build-out', 'Trades', 'Keys']

def sv_section():
    a = SVC.find('<section class="sv"'); b = SVC.find('<section class="scope"')
    t = SVC[a:b].rstrip()
    t = re.sub(r'(<span aria-current="page" ' + C + r'>)Services(</span>)', r'\1Construction\2', t)
    t = re.sub(r'(<p class="sv-kick" ' + C + r'>).*?(</p>)', r'\1Construction\2', t)
    t = re.sub(r'(<h1 id="sv-h1" ' + C + r'>).*?(</h1>)', r'\1Built and managed by the team that created it.\2', t)
    t = re.sub(r'(<p class="sv-lede" ' + C + r'>).*?(</p>)', r'\1Medical, dental, optometry, pharmacy and veterinary clinics, on one fixed-price contract.\2', t)
    t = re.sub(r'(<p class="sv-cue")', f'<div class="svh-ctas" {C}><a class="btn btn-primary" href="#consult" {C}>Check My Unit</a></div> ' + r'\1', t, count=1)
    rail = ''.join(f'<li {C}>{r}<i {C}><b {C}></b></i></li>' for r in RAIL)
    t = re.sub(r'(<ol class="sv-rail"[^>]*>).*?(</ol>)', lambda m: m.group(1) + ' ' + rail + ' ' + m.group(2), t, flags=re.S)
    def ch(m):
        art = m.group(0); i = int(m.group(1)); title, line, labs = CH[i]
        art = re.sub(r'(<div class="sv-txt" ' + C + r'> <h2 ' + C + r'>).*?(</h2>)', r'\g<1>' + title + r'\2', art)
        art = re.sub(r'(<p class="sv-line" ' + C + r'>).*?(</p>)', r'\g<1>' + line + r'\2', art)
        olds = re.findall(r'<li class="sv-lab"[^>]*>', art)
        new = ''.join(olds[k] + f'<b {C}>{l}</b><span {C}>{d}</span></li>' for k, (l, d) in enumerate(labs))
        art = re.sub(r'(<ul class="sv-labs"[^>]*>).*?(</ul>)', lambda mm: mm.group(1) + ' ' + new + ' ' + mm.group(2), art, flags=re.S)
        return art
    t = re.sub(r'<article class="sv-ch" data-ch="(\d)".*?</article>', ch, t, flags=re.S)
    done = (f'<figure class="sv-done" {C}> <a href="{B}/portfolio-2/freya-medical-surrey-bc/" class="sv-done-a" {C}> '
            + pic('img/2026/11/freya/freya-medical-surrey-2', 'Freya Medical in Surrey: marble reception desk, oak slat ceiling, waiting chairs', '(max-width: 767px) 120vh, 100vw', cls='sv-done-pic')
            + f' <figcaption {C}><span class="sv-done-k" {C}>Open for patients</span><b {C}>Freya Medical</b><span {C}>Surrey, BC, 1,725 sq ft</span></figcaption> </a> </figure>')
    t = re.sub(r'<figure class="sv-done".*?</figure>', lambda m: done, t, flags=re.S)
    return t

# ------------------------------------------------------------------ Full scope accordion
def item(title, line, body):
    return (f'<details class="sc-item" {C}> <summary {C}><span class="sc-t" {C}><b {C}>{title}</b><span {C}>{line}</span></span>{PLUS}</summary> '
            f'<div class="sc-body" {C}> <p {C}>{body}</p> </div> </details>')

def article(i, fig, h, lead, items, dark=False):
    return (f'<article class="sc-ch" aria-labelledby="sc-h-{i}" {C}> <figure class="sc-doc{" dark" if dark else ""}" {C}>{fig}</figure> '
            f'<div class="sc-col" {C}> <h3 id="sc-h-{i}" {C}>{h}</h3> <p class="sc-lead" {C}>{lead}</p> ' + ''.join(item(*x) for x in items) + ' </div> </article>')

MAINT = f'<a class="link" href="{B}/maintenance/">maintenance</a>'
MILL = f'<a class="link" href="{B}/millwork/">millwork</a>'
def scope_section():
    arts = [
        article(0, f'<canvas class="sc-3d" data-mini="build" aria-hidden="true" {C}></canvas>' + pic('img/2021/09/construction-side', 'Medico trade cutting steel on a clinic build', bg='8,8,8'),
                'Construction', 'From an empty shell to finished rooms.', [
            ('Demolition and build-out', 'From an empty shell or an old fit-out to finished rooms.', 'Framing, plumbing, electrical, mechanical, ceilings, flooring and finishes, built for exam rooms, sinks, sterilization, X-ray shielding and privacy.'),
            ('Construction management', 'One schedule and one budget to track.', 'Trades and materials are coordinated early to avoid change orders and schedule delays.'),
            ('Sub-trade management', 'We hire and manage every trade on site.', 'Every trade we hire has years of healthcare experience and is accredited. We manage them all on site, so you never chase a plumber or an electrician yourself.'),
            ('City inspections', 'Booked and attended through to final occupancy.', 'We book and attend the inspections through the build and through to final occupancy.'),
            ('Signage', 'Interior and exterior signage for your clinic’s brand.', 'Designed with your clinic and installed with the build.')], dark=True),
        article(1, pic('img/2024/03/Mt-Pleasant-Optometry-13-1', 'Curved reception desk built by Medico at Mt Pleasant Optometry, Vancouver'),
                'Millwork', 'Drawn with your clinic. Installed with the build.', [
            ('Reception desks', 'The first thing every patient sees.', 'Drawn with the rest of your clinic so it fits the room, the workflow and the equipment.'),
            ('Exam room and instrument cabinets', 'Sized for each room and each instrument.', 'Upper and lower cabinets, counters and sinks, laid out with the room.'),
            ('Optometry and dental displays', 'Frame walls and displays built in.', 'Pre-built displays for optometry and dental clinics, lit and fitted on site.'),
            ('Medical-grade laminates', 'Non-porous where hands and fluids are.', f'Porous surfaces hold moisture and are hard to disinfect, so clinical areas get non-porous, medical-grade laminates and sealed edges. More on our {MILL}.')]),
        article(2, f'<canvas class="sc-3d" data-mini="plan" aria-hidden="true" {C}></canvas>' + pic('img/2021/09/design-side', 'Medico floor plan drawing for a clinic build'),
                'One fixed-price contract', 'The price is agreed before the first wall goes up.', [
            ('CCDC 2', 'The standard Canadian contract for a fixed-price build.', 'Stipulated price. No surprise costs.'),
            ('One number', 'Scope changes are priced and approved by you first.', 'Every change is documented, priced and signed off before the work is done.'),
            ('One team', 'What you approve on screen is what gets built.', 'When the designer and the builder are the same team, the price is checked against real construction costs as the design develops.')]),
        article(3, pic('img/2026/11/vida/vida-medical-clinic-vancouver-5', 'Finished reception at Vida Medical Clinic, Vancouver'),
                'Handover', 'From the last trade to your first patient.', [
            ('Walk-through and deficiency check', 'We walk the clinic with you, room by room.', 'Anything not right goes on the deficiency list and gets fixed before handover.'),
            ('Final city inspection and occupancy', 'Signed off by the city.', 'We book and attend the final inspection and get your occupancy.'),
            ('Final college approvals', 'Ready for your college’s sign-off.', 'Built so your college can approve the clinic before you see a patient.'),
            ('Move-in, inauguration and support', 'The same team stays on.', f'After handover we stay on for {MAINT}.')]),
    ]
    return (f'<section class="scope" aria-labelledby="scope-h" {C}> <div class="wrap" {C}> <header class="sc-head" {C}> '
            f'<h2 id="scope-h" {C}>What construction covers</h2> <p {C}>One team on the contract, from demolition to keys. Open any line for the detail.</p> </header> '
            f'<div class="sc-cols" {C}> ' + ' '.join(arts) + ' </div> </div> </section>')

import ast
_MOB = ast.parse(open('_tools/mobile-2026-12-07/apply.py', encoding='utf-8').read())
SXJS = next(ast.literal_eval(n.value) for n in _MOB.body if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'SXJS')

SVC_JS = [m for m in re.findall(r'<script type="module" src="/medico-website/_astro/services\.astro[^"]+"></script>', SVC)]

def construction(s):
    m0 = s.find('<main id="main">'); cf = s.find('<section class="cf', m0)
    lead_js = re.match(r'<main id="main">(<script type="module">.*?</script>)', s[m0:], re.S)
    keep = lead_js.group(1) if lead_js else ''
    body = '<main id="main">' + keep + '<style id="zs-con-css">#sv-h1{max-width:11.5ch}.sv-hero .svh-ctas{margin:22px 0 6px}</style>' + sv_section() + ' ' + scope_section() + ' '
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
    for js in SVC_JS:
        if js not in s:
            s = s.replace('<script type="module" src="/medico-website/_astro/Base.astro', js + '<script type="module" src="/medico-website/_astro/Base.astro', 1); bump('services scene script added')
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
