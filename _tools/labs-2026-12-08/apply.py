"""Labs & Clean Rooms hub rebuilt like Construction (Sandy 8 Dec 8:56 PM IST: "other pages also, in as much detail").

Runs AFTER _tools/construction-2026-12-08/apply.py (reuses its helpers and zs-con-css).
- /pharmacy-clean-rooms/ main = a 3D compounding suite (gowning, anterooms, sterile and hazardous clean rooms, non-sterile room) with HEPA air, exhaust and pressures (_astro/lab-suite.js, driven by con-scroll.js with data-mod="lab"):
  what you compound -> non-sterile rooms -> gowning and anterooms -> sterile clean room -> hazardous clean room -> pressure cascade
  -> certification, ending on the real Coastal Care Pharmacy compounding lab window.
  The 3D layout is generic (drawn for this page), not traced from a client drawing.
- "What we build" accordion: each chapter has its own real photo; every line links to its detail page.
  CSA Z8000 has its own chapter (Dal 5 Dec: Z8000 is its own section).
- /pharmacy-clean-rooms/guides/ gets an index page (the menu link was a 404).
- Phone: wide tables on the clean room pages scroll inside their box instead of being cut off.
Idempotent.
"""
import os, re, glob, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True; sys.path.insert(0, HERE)
os.chdir(os.path.join(HERE, '..', '..'))
src = open('_tools/construction-2026-12-08/apply.py', encoding='utf-8').read()
ns = {'__file__': os.path.abspath('_tools/construction-2026-12-08/apply.py')}
exec(compile(src[:src.index('for path in sorted(glob.glob')], 'construction-helpers', 'exec'), ns)
B, C, pic, article = ns['B'], ns['C'], ns['pic'], ns['article']
SVC, PLUS = ns['SVC'], ns['PLUS']
FIG = '(min-width: 1024px) 1280px, 200vw'
PCR = f'{B}/pharmacy-clean-rooms'

H1 = 'Clean rooms and compounding labs, built to NAPRA.'
LEDE = 'Sterile, hazardous and non-sterile compounding rooms for hospital and private Pharmacies in BC and Alberta.'
CH = [
    ('Planning', 'What you compound', 'What you compound decides the rooms.',
     [('Sterile or non-sterile', 'Sterile work needs ISO 7 clean rooms behind anterooms.', '2,0.1,-2.25', '40,-60', .2),
      ('Hazardous drugs', 'Hazardous work adds negative pressure and outside exhaust.', '2,0.1,2.25', '40,40', .55)]),
    ('Non-sterile', 'Non-sterile compounding rooms', 'Creams, capsules and other non-sterile preparations, in their own rooms.',
     [('Containment hood', 'Powders handled inside a ventilated hood.', '6.55,1.4,-4.05', '50,-110', .45),
      ('Hazardous non-sterile', 'Negative pressure, exhausted outside.', '6.55,3.4,-4.05', '50,-40', .72)]),
    ('Anterooms', 'Gowning and anterooms', 'Staff wash, gown and step through an anteroom before every clean room.',
     [('Gowning', 'Hand washing and garbing at the clean line.', '-5.25,0.9,-1.2', '-60,-110', .3),
      ('Anterooms', 'ISO 7 or ISO 8 air, depending on the work.', '-1.75,1,-2.25', '50,40', .55)]),
    ('Clean room', 'Sterile clean room', 'ISO 7 air, HEPA filtered, at positive pressure.',
     [('ISO 5 hood', 'Where the sterile preparation is made.', '1.6,1.4,-4', '50,-110', .5),
      ('HEPA filters', 'Filtered supply air from the ceiling.', '3.1,2.15,-1', '50,40', .75)]),
    ('Hazardous', 'Hazardous drug clean room', 'Negative pressure, at least 30 air changes an hour, exhausted outside.',
     [('Negative pressure', 'At least 2.5 Pa below its anteroom.', '2,0.1,2.25', '-60,40', .2),
      ('Outside exhaust', 'Return air taken low on the walls and sent outside.', '2.35,4.6,4', '50,-80', .6)]),
    ('Pressure', 'Pressure cascade', 'Air moves from the cleanest room outward, room by room.',
     [('Positive rooms', 'Clean air pushes out, never in.', '2,2.65,-1.35', '-60,-100', .3),
      ('Negative rooms', 'Hazardous air is held in and exhausted.', '2,2.65,3.15', '40,-90', .5)]),
    ('Certification', 'Certification and handover', 'Rooms and hoods tested before the first preparation, then every six months.',
     [('Certification', 'Tested to NAPRA, with the CETA guides.', '1.6,2.55,-3.6', '50,-100', .4),
      ('Handover', 'Reports and records, handed to your team.', '-5.25,2.55,0.6', '-60,-100', .6)]),
]
REAL = ('img/2021/09/Coastal_care_pharmacy_02-1', 'Coastal Care Pharmacy in Surrey, with its compounding lab behind the glass, built by Medico', 'Coastal Care Pharmacy, Surrey. The compounding lab behind the glass, built by Medico.')

def sv_section():
    a = SVC.find('<section class="sv"'); b = SVC.find('<section class="scope"')
    t = SVC[a:b].rstrip()
    t = t.replace('<section class="sv" data-sv ', '<section class="sv con" data-con data-mod="lab" ', 1)
    t = re.sub(r'(<span aria-current="page" ' + C + r'>)Services(</span>)', r'\1Labs &amp; Clean Rooms\2', t)
    t = re.sub(r'(<p class="sv-kick" ' + C + r'>).*?(</p>)', r'\1Labs &amp; Clean Rooms\2', t)
    t = re.sub(r'(<h1 id="sv-h1" ' + C + r'>).*?(</h1>)', r'\g<1>' + H1 + r'\2', t)
    t = re.sub(r'(<p class="sv-lede" ' + C + r'>).*?(</p>)', r'\g<1>' + LEDE + r'\2', t)
    t = re.sub(r'(<p class="sv-cue")', f'<div class="svh-ctas" {C}><a class="btn btn-primary" href="#consult" {C}>Check My Unit</a></div> ' + r'\1', t, count=1)
    rail = ''.join(f'<li {C}>{c[0]}<i {C}><b {C}></b></i></li>' for c in CH)
    t = re.sub(r'(<ol class="sv-rail"[^>]*>).*?(</ol>)', lambda m: m.group(1) + ' ' + rail + ' ' + m.group(2), t, flags=re.S)
    arts = []
    for i, (_, title, line, labs) in enumerate(CH):
        li = ''.join(f'<li class="sv-lab" data-a="{a_}" data-o="{o_}" data-t="{t_}" {C}><b {C}>{l}</b><span {C}>{d}</span></li>' for l, d, a_, o_, t_ in labs)
        arts.append(f'<article class="sv-ch" data-ch="{i}" {C}> <img class="sv-still" src="{PCR}/lab-{i + 1}.webp" alt="3D model of a compounding suite built by Medico: {title.lower()}" width="1200" height="800" loading="lazy" decoding="async" {C}> '
                    f'<div class="sv-txt" {C}> <h2 {C}>{title}</h2> <p class="sv-line" {C}>{line}</p> </div> <ul class="sv-labs" role="list" {C}> {li} </ul> </article>')
    t = re.sub(r'<article class="sv-ch".*</article>', lambda m: ''.join(arts), t, count=1, flags=re.S)
    t = re.sub(r'\s*<figure class="sv-done".*?</figure>', '', t, flags=re.S)
    real = f'<figure class="con-real" {C}>' + pic(REAL[0], REAL[1], sizes='(min-width: 768px) 200vw, 340vw', bg='220,222,226') + f'<figcaption {C}>{REAL[2]}</figcaption></figure>'
    return t.replace('</article> </div>', '</article> ' + real + ' </div>', 1)

def lk(href, text): return f'<a class="link" href="{href}">{text}</a>'

def cards(items):
    cs = ''.join(f'<a class="con-six-c" href="{href}" {C}>' + pic(img, alt, sizes='(min-width: 600px) 640px, 100vw') + f'<span {C}><b {C}>{name}</b> {sub}</span></a>' for name, sub, img, alt, href in items)
    return f'<div class="con-six lab-two" {C}>{cs}</div>'

def guide(title, line, href):
    return (f'<details class="sc-item" {C}> <summary {C}><span class="sc-t" {C}><b {C}>{title}</b><span {C}>{line}</span></span>{PLUS}</summary> '
            f'<div class="sc-body" {C}> <p {C}>{lk(href, "Read the guide")}</p> </div> </details>')

GUIDES = [
    ('NAPRA clean room requirements', 'ISO classes, air changes, pressures, exhaust and certification, in plain terms.', f'{PCR}/guides/napra-cleanroom-requirements/'),
    ('USP 797 vs NAPRA', 'Which clean room rules apply in Canada.', f'{PCR}/guides/usp-797-vs-napra/'),
    ('CPBC renovation approval', 'The College’s change-of-layout steps for clean rooms and labs.', f'{PCR}/guides/pharmacy-renovation-approval/'),
    ('How long a clean room takes', 'Design, College approval, long-lead items and certification.', f'{PCR}/guides/cleanroom-project-timeline/'),
    ('Hospital Pharmacy phasing', 'How to keep compounding during a NAPRA upgrade.', f'{PCR}/guides/hospital-pharmacy-phasing/'),
]

def vid(kind, alt):
    # Sandy 8 Dec 11 PM IST: sections were still flat 2D diagrams. Each is now a clip rendered from the 3D compounding suite.
    return (f'<video class="con-vid" poster="{PCR}/{kind}.webp" width="720" height="480" '
            f'autoplay muted loop playsinline preload="auto" aria-label="{alt}" {C}>'
            f'<source src="{PCR}/{kind}.webm" type="video/webm"><source src="{PCR}/{kind}.mp4" type="video/mp4"></video>')

def scope_section():
    arts = [
        article(0, vid('lab-ster', '3D compounding suite: the sterile clean room at +20 Pa pushes air out, the hazardous clean room at −15 Pa holds it in and exhausts it outside'),
                'Sterile and hazardous compounding', 'Clean rooms for IV, TPN, eye drops and hazardous drugs.', [
            ('Sterile compounding rooms', 'ISO 7 clean rooms behind an anteroom, at positive pressure.',
             f'ISO 7 clean rooms behind an anteroom, with HEPA-filtered air, a positive pressure cascade and an ISO 5 hood, built to the NAPRA model standards. {lk(PCR + "/sterile-compounding/", "Sterile compounding rooms")}'),
            ('Hazardous drug compounding rooms', 'Negative pressure, 30 air changes an hour, exhausted outside.',
             f'At least 2.5 Pa negative to the anteroom, at least 30 air changes an hour, and return air exhausted outside, low on the walls. {lk(PCR + "/hazardous-compounding/", "Hazardous drug compounding rooms")}'),
            ('Hospital Pharmacy NAPRA upgrades', 'IV rooms and compounding suites, phased so the Pharmacy stays open.',
             f'For hospital and health authority Pharmacy teams: IV rooms and sterile compounding suites, phased so the Pharmacy keeps compounding during the work. {lk(PCR + "/hospital-pharmacy/", "Hospital Pharmacy upgrades")}')]),
        article(1, vid('lab-pod', '3D compounding suite laid out room by room: gowning, anterooms, sterile and hazardous clean rooms and a non-sterile room'),
                'Compounding labs', 'Non-sterile rooms, full labs, and the choice between a pod and a built room.', [
            ('Non-sterile compounding labs', 'Rooms for NAPRA Level A, B and C work.',
             f'Dedicated rooms for NAPRA Level A, B and C non-sterile compounding, and full labs that combine them with sterile clean rooms. {lk(PCR + "/non-sterile-compounding-lab/", "Compounding lab design")}'),
            ('Compounding Pharmacy design-build', 'One team from the site check to certified rooms.',
             f'One team plans, designs and builds the lab, from the site check and the College paperwork to certified rooms. {lk(PCR + "/compounding-pharmacy-design-build/", "Compounding Pharmacy design-build")}'),
            ('Modular or built-in', 'A factory-built pod, or a room built on site.',
             f'Cost, schedule and disruption compared, and what the builder still does around a pod. {lk(PCR + "/modular-vs-built-in/", "Modular vs built-in")}')]),
        article(2, vid('lab-cert', '3D compounding suite: each room and hood is ticked off as it is tested and certified'),
                'Certification and handover', 'Tested before the first preparation, then every six months.', [
            ('Certification and commissioning', 'NAPRA tests, the six-month cycle and the CETA guides.',
             f'Rooms and hoods are tested and certified before the first preparation, then every six months. We book the certifier and hand the reports to your team. {lk(PCR + "/certification-commissioning/", "Certification and commissioning")}'),
            ('College approval', 'The CPBC change-of-layout steps, planned from day one.',
             f'The College of Pharmacists of BC steps for a new or changed layout are planned into the schedule. {lk(PCR + "/guides/pharmacy-renovation-approval/", "Renovation approval guide")}')]),
        article(3, vid('lab-z8k', 'The finished 3D compounding suite, planned, designed and built to CSA Z8000 and NAPRA'),
                'CSA Z8000', 'The Canadian standard for healthcare facilities.', [
            ('What CSA Z8000 is', 'The standard health authorities write into their contracts.',
             f'CSA Z8000 is the Canadian standard for planning, designing and building healthcare facilities. Health authorities write it into their contracts. {lk(B + "/csa-z8000-standard/", "Our CSA Z8000 guide")}'),
            ('What it asks of a Pharmacy', 'Rooms, air and layout for compounding.',
             f'How the standard shapes clean room design, room sizes and air. {lk(B + "/csa-z8000-standard/", "Read the guide")}')]),
        article(4, cards([
            ('Coastal Care Compounding Lab', 'Surrey · 3,388 sq ft · in progress', 'img/2026/12/coastal-care-lab/site-05', 'The clean room pod going in at the Coastal Care Compounding Lab in Surrey', f'{PCR}/projects/coastal-care-compounding-lab/'),
            ('Coastal Care Pharmacy sterile suite', 'Surrey · 2020', 'img/2021/09/Coastal_care_pharmacy_01-1', 'Coastal Care Pharmacy in Surrey, with its sterile compounding suite, built by Medico', f'{PCR}/projects/coastal-care-sterile-suite/'),
        ]), 'Projects', 'Compounding work we have built.', [
            ('Humble Compounding, Langley', 'A hazardous non-sterile compounding room.',
             f'A negative-pressure non-sterile hazardous compounding room with HEPA supply and exhaust, built into a combined Pharmacy and clinic. {lk(PCR + "/projects/humble-compounding/", "Read the project")}')]),
    ]
    guides = (f'<div class="lab-guides" {C}> <h3 {C}>Guides</h3> ' + ''.join(guide(*g) for g in GUIDES) +
              f'<p class="sc-after" {C}>{lk(PCR + "/guides/", "All clean room guides")}</p> </div>')
    return (f'<section class="scope" aria-labelledby="scope-h" {C}> <div class="wrap" {C}> <header class="sc-head" {C}> '
            f'<h2 id="scope-h" {C}>What we build</h2> <p {C}>Clean rooms and compounding labs, from one team. Open any line for the detail.</p> </header> '
            f'<div class="sc-cols" {C}> ' + ' '.join(arts) + ' </div> ' + guides + ' </div> </section>')

LAB_CSS = ('<style id="zs-lab-css">@media(max-width:767px){.con-real img{object-position:14% 50%!important}}.lab-two{grid-template-columns:1fr 1fr!important}.lab-guides{max-width:760px;margin:clamp(40px,5vw,64px) 0 0 auto}'
           '.lab-guides h3{font:600 var(--fs-xl,1.5rem)/1.2 var(--display);margin:0 0 12px}</style>')

ns['sv_section'], ns['scope_section'] = sv_section, scope_section
p = 'pharmacy-clean-rooms/index.html'
s0 = open(p, encoding='utf-8').read()
s = ns['construction'](s0)
# The hub never had the Services page styles (sv scene, accordion): bring the same block over, or the scene renders blank.
if 'mjittxup' not in ''.join(re.findall(r'<style>.*?</style>', s, re.S)):
    SVC = [m for m in re.findall(r'<style>.*?</style>', open('services/index.html', encoding='utf-8').read(), re.S) if 'mjittxup' in m][0]
    s = s.replace('</head>', SVC + '</head>', 1)
s = re.sub(r'<style id="zs-lab-css">.*?</style>', '', s, flags=re.S)
s = s.replace('<style id="zs-con-css">', LAB_CSS + '<style id="zs-con-css">', 1)
s = re.sub(r'<title>[^<]*</title>', '<title>Labs &amp; Clean Rooms | The Medico Group</title>', s, count=1)
if 'name="zs-gate"' not in s:
    s = s.replace('</title>', '</title><meta name="zs-gate" content="landing-page-build">', 1)
if s != s0: open(p, 'w', encoding='utf-8').write(s); print('hub rebuilt')

# ---- guides index (the menu's "Clean Room Guides" link was a 404)
GI = 'pharmacy-clean-rooms/guides/index.html'
ALLG = GUIDES[:3] + [('CSA Z8000 for Pharmacies', 'What the healthcare facility standard asks of a Pharmacy.', f'{B}/csa-z8000-standard/')] + GUIDES[3:]
base = open('pharmacy-clean-rooms/guides/napra-cleanroom-requirements/index.html', encoding='utf-8').read()
m0 = base.find('<main id="main">'); cf = base.find('<section class="cf', m0)
items = ''.join(f'<li><a class="gi-a" href="{h}"><b>{t}</b><span>{d}</span></a></li>' for t, d, h in ALLG)
body = ('<main id="main"><style id="zs-gi-css">.gi{padding:clamp(120px,14vw,180px) 0 clamp(56px,7vw,96px)}.gi .wrap{max-width:900px}.gi h1{font:600 clamp(2.2rem,5vw,3.6rem)/1.05 var(--display);margin:8px 0 14px}'
        '.gi p.k{font:600 .8rem/1 var(--display);letter-spacing:.08em;text-transform:uppercase;color:var(--accent,#1a73bb)}.gi ul{list-style:none;margin:32px 0 0;padding:0;border-top:1px solid rgb(11 18 24 / .12)}'
        '.gi li{border-bottom:1px solid rgb(11 18 24 / .12)}.gi-a{display:grid;gap:4px;padding:20px 0;color:inherit;text-decoration:none}.gi-a b{font:600 1.15rem/1.3 var(--display)}.gi-a span{color:#5b6570;font-size:.95rem}.gi-a:hover b{color:var(--accent,#1a73bb)}</style>'
        f'<section class="gi"><div class="wrap"><p class="k">Labs &amp; Clean Rooms</p><h1>Clean room guides</h1><p>The rules, steps and timelines behind a Pharmacy clean room or compounding lab, in plain terms.</p><ul>{items}</ul></div></section> ')
g = base[:m0] + body + base[cf:]
g = re.sub(r'<title>[^<]*</title>', '<title>Clean Room Guides | The Medico Group</title>', g, count=1)
g = re.sub(r'<meta name="description" content="[^"]*"', '<meta name="description" content="Guides to Pharmacy clean rooms and compounding labs in Canada: NAPRA requirements, USP 797 vs NAPRA, CPBC approval, CSA Z8000, timelines and hospital phasing."', g, count=1)
g = re.sub(r'<link rel="canonical" href="[^"]*"', '<link rel="canonical" href="https://sandy-zippy.github.io/medico-website/pharmacy-clean-rooms/guides/"', g, count=1)
g = re.sub(r'<script type="application/ld\+json">.*?</script>', '', g, flags=re.S)
if not os.path.exists(GI) or open(GI, encoding='utf-8').read() != g:
    open(GI, 'w', encoding='utf-8').write(g); print('guides index written')

# ---- phone: tables scroll inside their box on every clean room page and the Z8000 guide
TB = '<style id="zs-tbl">@media(max-width:767px){.page-body table,.prose table,article table{display:block;max-width:100%;overflow-x:auto;-webkit-overflow-scrolling:touch}.page-body th,.page-body td,.prose th,.prose td,article th,article td{min-width:140px}}</style>'
for f in sorted(glob.glob('pharmacy-clean-rooms/**/index.html', recursive=True)) + ['csa-z8000-standard/index.html']:
    t = open(f, encoding='utf-8').read()
    if '<table' in t and 'id="zs-tbl"' not in t:
        open(f, 'w', encoding='utf-8').write(t.replace('</head>', TB + '</head>', 1)); print('tables:', f)
print('\n'.join(f'{v:4}  {k}' for k, v in sorted(ns['count'].items())))
