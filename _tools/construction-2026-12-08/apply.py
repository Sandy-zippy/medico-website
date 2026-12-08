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
CH = [  # (rail, title, line, [(label, one-liner, anchor xyz, offset px, t)])  Sandy 8 Dec 7:14 PM: ceilings go with mechanical (HVAC), then flooring.
    ('Demolition', 'Demolition and build-out', 'From an empty shell or an old fit-out.',
     [('Demolition', 'The old fit-out comes out, down to the shell.', '-1,1.6,-3.4', '-60,-150', .1),
      ('Build-out', 'The new plan is set out on the slab.', '2,0,-1.4', '140,80', .65)]),
    ('Framing', 'Framing', 'Every new wall, framed in steel studs.',
     [('Framing', 'Steel studs and track, built to the drawings.', '-3.5,2.7,-3', '-40,-160', .15),
      ('Sub-trade management', 'We hire and manage every trade on site.', '3.5,1.4,-1.4', '150,-120', .5)]),
    ('Plumbing and electrical', 'Plumbing and electrical', 'Run inside the walls before they close.',
     [('Plumbing', 'Water and drains to every sink.', '-4.35,0.6,-3.85', '-60,-160', .1),
      ('Electrical', 'Power and data to every room.', '0,2.55,-1.2', '150,-150', .45)]),
    ('Mechanical and ceilings', 'Mechanical and ceilings', 'Heating, cooling and fresh air, then the ceiling closes under it.',
     [('Mechanical', 'Ducts and diffusers to every room.', '-4,2.8,1.6', '-80,120', .1),
      ('Ceilings', 'T-bar grid, tiles and lighting.', '3,2.9,2.6', '150,-150', .6)]),
    ('Flooring and finishes', 'Drywall, flooring and finishes', 'The walls close and the rooms appear.',
     [('Drywall', 'Every wall boarded, taped and painted.', '-3.5,2.2,-2', '-60,-160', .1),
      ('Flooring', 'Laid wall to wall.', '-3,0,2.4', '-60,120', .5)]),
    ('Millwork', 'Millwork', 'Drawn with your clinic and installed with the build.',
     [('Instrument cabinets', 'Sized for each room and each instrument.', '-1.95,1.6,-4.1', '-60,-160', .05),
      ('Medical-grade laminates', 'Non-porous where hands and fluids are.', '-5.6,0.9,0.55', '-80,110', .3),
      ('Reception desk', 'The first thing every patient sees.', '3.1,1.1,2.6', '150,60', .55)]),
    ('Final occupancy', 'Inspections and final occupancy', 'Inspected, signed off and handed over.',
     [('City inspections', 'Booked and attended through to final occupancy.', '-5.25,3.4,-3', '-60,-150', .3),
      ('Final college approvals', 'Ready for your college’s sign-off.', '1.75,3.4,-3', '150,-150', .45),
      ('Signage', 'Interior and exterior signage for your clinic’s brand.', '0,2.9,4.6', '150,40', .6),
      ('Keys', 'Handoff, client move-in and your first patient.', '0.9,1.2,4.5', '-80,90', .8)]),
]
REAL = ('img/2021/10/Axis_Coastal_exterior_01', 'Axis Primary Care Clinic storefront in Surrey with its sign lit, built by Medico', 'Axis Primary Care, Surrey. Built by Medico.')  # Sandy 8 Dec: end on a big project's entrance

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
    real = f'<figure class="con-real" {C}>' + pic(REAL[0], REAL[1], sizes='(min-width: 768px) 200vw, 340vw', bg='220,222,226') + f'<figcaption {C}>{REAL[2]}</figcaption></figure>'
    t = t.replace('</article> </div>', '</article> ' + real + ' </div>', 1) if 'con-real' not in t else t
    return t

# ------------------------------------------------------------------ What construction covers (Services accordion)
def item(title, line, body=''):
    if not body:
        return f'<details class="sc-item" {C}> <summary {C}><span class="sc-t" {C}><b {C}>{title}</b>' + (f'<span {C}>{line}</span>' if line else '') + '</span></summary> </details>'
    return (f'<details class="sc-item" {C}> <summary {C}><span class="sc-t" {C}><b {C}>{title}</b><span {C}>{line}</span></span>{PLUS}</summary> '
            f'<div class="sc-body" {C}> <p {C}>{body}</p> </div> </details>')

def article(i, fig, h, lead, items, dark=False, after=''):
    six = 'con-six' in fig
    return (f'<article class="sc-ch" aria-labelledby="sc-h-{i}" {C}> <figure class="{"con-six-fig" if six else "sc-doc"}{" dark" if dark else ""}" {C}>{fig}</figure> '
            f'<div class="sc-col" {C}> <h3 id="sc-h-{i}" {C}>{h}</h3> <p class="sc-lead" {C}>{lead}</p> ' + ''.join(item(*x) for x in items) + after + ' </div> </article>')

def mini(kind, still, alt):
    # Real Medico site footage (Sandy 8 Dec 7:39 PM): muted loops cut from Medico's own Instagram reels.
    # Moving clips, never a still (Sandy 8 Dec 9:11 PM): WebM first, MP4 for older Safari.
    return (f'<video class="con-vid" poster="{B}/construction/{kind}.webp" width="720" height="480" '
            f'autoplay muted loop playsinline preload="auto" aria-label="{alt}" {C}>'
            f'<source src="{B}/construction/{kind}.webm" type="video/webm"><source src="{B}/construction/{kind}.mp4" type="video/mp4"></video>')

MAINT = f'<a class="link" href="{B}/maintenance/">maintenance</a>'
# Dal's six featured clinics, in his order (rink board, 5 Dec). Handover shows real finished clinics (Sandy 8 Dec 7:14 PM).
SIX = [('Medical', 'Axis Primary Care', 'Surrey', 'img/2021/09/Axis_care_clinic_10', 'axis-primary-care'),
       ('Dental', 'Smile Plus Dentistry', 'Surrey', 'img/2026/02/WhatsApp-Image-2026-03-01-at-01.06.21-1', 'smile-plus-dentistry-surrey-bc'),
       ('Veterinary', 'Woodland Veterinary Clinic', 'Vancouver', 'img/2026/05/Woodland-veterinary-19', 'woodland-veterinary-clinic-vancouver-bc'),
       ('Optometry', 'Mishe Optometry', 'Surrey', 'img/2023/05/mishe-optometry-31', 'mishe-optometry-surrey-bc'),
       ('Pharmacy', 'Meadowcure Pharmacy + Coffee', 'Victoria', 'img/2026/02/Meadowcure-8', 'meadowcure-pharmacy-coffee-victoria-bc'),
       ('Physiotherapy', 'Legend Physiotherapy and Wellness', 'Surrey', 'img/2022/08/legend-physiotherapy-04', 'legend-physiotherapy-and-wellness-surrey-bc')]
def six_fig():
    cards = ''.join(f'<a class="con-six-c" href="{B}/portfolio-2/{slug}/" {C}>' + pic(img, f'{name}, {city}: a {cat} clinic built by Medico', sizes='(min-width: 600px) 480px, 100vw') +
                    f'<span {C}><b {C}>{name}</b> {cat} · {city}</span></a>' for cat, name, city, img, slug in SIX)
    return f'<div class="con-six" {C}>{cards}</div>'

def scope_section():
    arts = [
        article(0, mini('con-build', None, 'Real Medico site footage: Coquitlam Animal Hospital as an empty shell, steel studs cut and framed, plumbing and electrical rough-in, drywall and paint, then the finished reception'), 'Construction', 'From an empty shell or an old fit-out to finished rooms.', [
            ('Demolition and build-out', 'Framing, plumbing, electrical, mechanical, ceilings, flooring and finishes.',
             'We take the unit back to the shell, or keep what an old fit-out can give. Then framing, plumbing, electrical, mechanical, ceilings, flooring and finishes, in that order, to the drawings you approved. In an existing unit, the plumbing, electrical and mechanical are checked first: if they are too small for a clinic, the upgrade is priced before you sign.'),
            ('Construction management', 'Trades are coordinated early to avoid change orders and schedule delays.',
             'Trades and materials are coordinated before the first wall goes up, so change orders and schedule delays are avoided. You get one schedule and one budget to track, start to finish.'),
            ('Sub-trade management', 'We hire and manage every trade on site.',
             'We hire and manage every trade on site, so you never chase a plumber or an electrician yourself. Every sub-trade we use is accredited and brings years of experience.'),
            ('City inspections', 'We book and attend the inspections through the build.',
             'We book and attend every inspection through the build, through to final occupancy. When the designer and the builder are the same team, what you approve on screen is what gets built.'),
            ('Signage', 'Interior and exterior signage for your clinic’s brand.',
             'Interior and exterior signage for your clinic’s brand, made and installed with the build so it is up for opening day.')]),
        article(1, mini('con-mill', None, 'Real Medico millwork: laminate exam-room cabinets at Axis Primary Care, instrument cabinets and pull-out drawers at CU Vision, cabinets levelled on site and exam-room counters at Apra'), 'Millwork', 'Instrument cabinets, medical-grade laminates and displays, drawn with your clinic and installed with the build.', [
            ('Medical-grade laminates', 'Non-porous where hands and fluids are.',
             'Porous materials hold moisture and are hard to disinfect. Exam rooms, labs and counters get non-porous, medical-grade laminates and sealed edges that stand up to daily cleaning.'),
            ('Instrument cabinets', 'Sized for each room and each instrument.',
             'Upper and lower cabinets sized for each room and each instrument, with counters and sinks set out with the plumbing.'),
            ('Pre-built displays', 'For Optometry and Dental clinics.',
             f'Frame walls for Optometry clinics and display units for Dental clinics, pre-built and fitted on site. More on our <a class="link" href="{B}/millwork/">millwork</a>.'),
            ('Reception desks', 'The first thing every patient sees.',
             'Drawn with your brand and your front-desk workflow, in the same medical-grade materials.')]),
        article(2, mini('con-trades', None, 'Every trade on a Medico site under one contract: framing, mechanical, electrical, paint and millwork, then one fixed price'),
                'One fixed-price contract', 'The price is agreed before the first wall goes up.', [
            ('CCDC 2', 'The standard Canadian contract for a fixed-price build.',
             'CCDC 2 is the standard Canadian stipulated-price contract. The price for the agreed scope is fixed when you sign, so there are no surprise costs.'),
            ('One number', 'Scope changes are priced and approved by you first.',
             'Every change during the build is documented, priced and approved by you before the work is done. The number you signed stays the number unless you change the scope.'),
            ('Every trade', 'Hired, scheduled and managed by us.',
             'One contract covers every trade, from demolition to keys. Because the designer and the builder are the same team, the price is checked against real construction costs while the design is drawn.')]),
        article(3, six_fig(), 'Handover', 'Six steps from the last trade to your first patient. Clinics we have handed over:', [
            ('Client walk-throughs', 'We walk every room with you before handover.'), ('Deficiency checklist', 'Anything not right goes on one list, closed before move-in.'),
            ('Final city inspections', 'Booked and attended by us.'), ('Final occupancy', 'The permit to open your doors to patients.'),
            ('Final college approvals', 'The clinic is ready for your college’s sign-off.'), ('Handoff and move-in', 'Keys in hand, and we help you move in.')],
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
    body = '<main id="main">' + keep + '<style id="zs-con-css">#sv-h1{max-width:12ch}@media(min-width:768px)and (prefers-reduced-motion:no-preference){.js .sv.con[data-astro-cid-mjittxup]:not(.sv-static){height:900svh;padding:0}.js .sv.con[data-astro-cid-mjittxup]:not(.sv-static) .sv-hero[data-astro-cid-mjittxup]{bottom:auto;top:clamp(112px, 15svh, 180px);transform:translateY(calc((1 - var(--hero, 1)) * -40px))}.js .sv.con:not(.sv-static) .con-real{position:absolute;inset:0;z-index:5;margin:0;border-radius:0;aspect-ratio:auto;opacity:0;visibility:hidden}}.con-real{position:relative;margin:var(--s-7,32px) 0 0;aspect-ratio:3/2;overflow:hidden;border-radius:var(--r-md,12px);background:#dcdee2}.con-real picture,.con-real img{display:block;width:100%;height:100%;object-fit:cover}.con-real figcaption{position:absolute;left:0;right:0;bottom:0;padding:48px max(var(--gutter),calc((100vw - var(--container)) / 2)) 28px;font:600 var(--fs-sm)/1.3 var(--display);color:#fff;background:linear-gradient(transparent,rgb(3 13 25 / .7))}.con-six-fig{margin:0}.con-six{display:grid;grid-template-columns:repeat(2,1fr);gap:12px}@media(min-width:600px){.con-six{grid-template-columns:repeat(3,1fr)}}.con-six-c{display:block;color:inherit;text-decoration:none}.con-six-c picture{display:block;aspect-ratio:4/3;overflow:hidden;border-radius:var(--r-sm,8px)}.con-six-c img{display:block;width:100%;height:100%;object-fit:cover;transition:transform .5s}.con-six-c:hover img{transform:scale(1.04)}.con-six-c span{display:block;margin-top:8px;font-size:12px;line-height:1.35;color:#5b6570}.con-six-c b{display:block;font:600 13px/1.25 var(--display);color:#0b1218}.con-tag{position:absolute;left:0;top:0;z-index:2;pointer-events:none;font:600 12px/1.2 var(--display);background:#fff;color:#0b1218;border:1px solid rgb(11 18 24 / .12);border-radius:999px;padding:6px 10px 6px 8px;box-shadow:0 4px 14px rgb(11 18 24 / .1);white-space:nowrap;opacity:0;transition:opacity .35s}.con-tag:before{content:'';display:inline-block;width:7px;height:7px;margin-right:7px;border-radius:50%;background:var(--tc,#1a73bb);vertical-align:1px}.sv-hero .svh-ctas{margin:22px 0 6px}.sc-item summary:not(:has(.sc-plus)){cursor:default}.sc-after{margin-top:var(--s-4,16px);font-size:var(--fs-sm)}.con .sv-rail li{font-size:12px}.scope .sc-ch{padding-block:clamp(40px,5vw,64px)}.scope .sc-ch:first-child{padding-top:0}.scope .sc-ch:last-child{padding-bottom:0}.scope{padding-bottom:clamp(56px,7vw,88px)}.split .sw{padding:0 .1em .08em 0;margin-right:-.1em}.con-vid{display:block;width:100%;height:100%;aspect-ratio:3/2;object-fit:cover;background:#dcdee2}@media(max-width:767px)and (prefers-reduced-motion:no-preference){.js .sv.con:not(.sv-static){height:760svh!important;padding:0!important}.js .sv.con:not(.sv-static) .sv-stick{position:sticky!important;top:0;height:100svh!important;max-width:none!important;padding:0!important;margin:0!important;overflow:hidden}.js .sv.con:not(.sv-static) .sv-stick:after{content:"";position:absolute;left:0;right:0;bottom:0;height:58%;z-index:2;pointer-events:none;background:linear-gradient(rgb(7 13 20 / 0),rgb(7 13 20 / .94) 42%)}.js .sv.con:not(.sv-static) .sv-cv{display:block!important;position:absolute;inset:0;width:100%;height:100%;opacity:0;transition:opacity .9s}.js .sv.con.is-ready .sv-cv{opacity:1}.js .sv.con:not(.sv-static) .sv-lead,.js .sv.con:not(.sv-static) .sv-rail,.js .sv.con:not(.sv-static) .sv-still{display:none!important}.js .sv.con:not(.sv-static) .sv-hero{position:absolute!important;z-index:3;left:var(--gutter,20px);right:var(--gutter,20px);top:auto!important;bottom:max(28px,5svh);max-width:none!important;margin:0!important;opacity:var(--hero,1);visibility:var(--hero-v,visible);transform:translateY(calc((1 - var(--hero,1)) * -30px))!important}.js .sv.con:not(.sv-static) .sv-ch{position:absolute!important;z-index:3;left:var(--gutter,20px);right:var(--gutter,20px);bottom:max(24px,4svh);margin:0!important;padding:0!important;display:block!important;pointer-events:none}.js .sv.con:not(.sv-static) .sv-txt{position:static!important;width:auto!important;opacity:var(--o,0);visibility:var(--v,hidden);transform:translateY(calc((1 - var(--o,0)) * 20px))!important}.js .sv.con:not(.sv-static) .sv-ch h2{font-size:clamp(1.7rem,7.6vw,2.2rem)!important;margin:0 0 6px!important}.js .sv.con:not(.sv-static) .sv-labs{display:grid!important;grid-template-columns:1fr 1fr;gap:8px;margin:14px 0 0!important;padding:0!important;border:0!important}.js .sv.con:not(.sv-static) .sv-lab{position:static!important;transform:none!important;width:auto!important;margin:0!important;padding:9px 10px!important;border:1px solid rgb(124 192 240 / .35)!important;border-radius:8px;background:rgb(11 18 24 / .86)!important;opacity:var(--o,0);visibility:var(--v,hidden)}.js .sv.con:not(.sv-static) .sv-lab b{font-size:.82rem!important}.js .sv.con:not(.sv-static) .sv-lab span{font-size:.72rem!important;line-height:1.35!important}.js .sv.con:not(.sv-static) .con-real{position:absolute;inset:0;z-index:5;margin:0;border-radius:0;aspect-ratio:auto;opacity:0;visibility:hidden}}</style>' + sv_section() + ' ' + scope_section() + ' '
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
