#!/usr/bin/env python3
"""Sandy's phone review, 7 Dec 2026. Applied to the built pages after _tools/audit-2026-12-07/apply.py.
Run: python3 _tools/mobile-2026-12-07/apply.py   Idempotent: a second run changes nothing.

1. Phone menu: grouped (6 services as tiles, then Projects / About / Blog, then the two buttons); solid, scrolls inside itself.
   CSA Z8000 sits under Labs & Clean Rooms (desktop submenu + Labs pages), not top level; the duplicate "Contact" is gone.
2. Home: the "Every room, built by one team" walk-through section is removed (Sandy never approved it; Dal disliked its tagline 5 Dec).
3. Home process section: on phones the stage copy sits under the heading and above the 3D (CSS in mobile-fixes.css).
4. Footer: Marketing listed once.
5. Service pages Construction, Design, Millwork, Maintenance: designed sections built from Dal's 5 Dec asks
   (fixed price CCDC 2 contract, the three things that stop builds, financing paperwork, we start where you are,
   tenders, full team, porous / non-porous and medical-grade materials, pre-built displays, instrument cabinets).
   Hero photos move off Harvard Place (Dal 5 Dec: "Harvard is used a lot").
"""
import glob, os, re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
os.chdir(ROOT)
B = '/medico-website'
count = {}
try:
    from PIL import Image
except ImportError:
    Image = None

def sub(s, old, new, label, regex=False, flags=0, n=0):
    t = re.sub(old, new, s, count=n, flags=flags) if regex else s.replace(old, new)
    if t != s: count[label] = count.get(label, 0) + 1
    return t

def info(base):
    ws = sorted(int(m.group(1)) for f in glob.glob(base + '-*.avif') if (m := re.fullmatch(re.escape(base) + r'-(\d+)\.avif', f)))
    jw = [int(m.group(1)) for f in glob.glob(base + '-*.jpg') if (m := re.fullmatch(re.escape(base) + r'-(\d+)\.jpg', f))]
    if not jw: return None
    jw = 1440 if 1440 in jw else max(jw)
    w, h = Image.open(f'{base}-{jw}.jpg').size if Image else (1440, 960)
    return ws, jw, w, h

def pic(base, alt='', sizes='(min-width: 960px) 50vw, 130vw', eager=False):
    i = info(base)
    load = 'loading="eager" fetchpriority="high"' if eager else 'loading="lazy"'
    if i is None:  # webp-only photo set (lab site photos)
        ws = sorted(int(m.group(1)) for f in glob.glob(base + '-*.webp') if (m := re.fullmatch(re.escape(base) + r'-(\d+)\.webp', f)))
        big = max(ws); w, h = Image.open(f'{base}-{big}.webp').size
        ss = ', '.join(f'{B}/{base}-{x}.webp {x}w' for x in ws)
        return f'<picture><img src="{B}/{base}-{big}.webp" srcset="{ss}" sizes="{sizes}" alt="{alt}" width="{w}" height="{h}" {load} decoding="async"></picture>'
    ws, jw, w, h = i
    ss = ', '.join(f'{B}/{base}-{x}.avif {x}w' for x in ws)
    src = f'<source type="image/avif" srcset="{ss}" sizes="{sizes}">' if ws else ''
    return f'<picture>{src}<img src="{B}/{base}-{jw}.jpg" alt="{alt}" width="{w}" height="{h}" {load} decoding="async"></picture>'

def rv(tag='div'):  # reveal marker
    return 'data-rv'

# ---------------------------------------------------------------- 1. phone menu
SC = 'data-astro-cid-dmqpwcec'
def menu(s):
    m = re.search(r'(<div class="sheet glass" id="nav-sheet" hidden ' + SC + r'>).*?(</div> </header>)', s, re.S)
    if not m or 'class="sh-svc"' in m.group(0): return s
    def a(href, label, small=''):
        sm = f'<small>{small}</small>' if small else ''
        return f'<li {SC}><a href="{B}/{href}/" {SC}>{label}{sm}</a></li>'
    svc = [('construction', 'Construction', 'Build-out, trades'), ('design', 'Design', 'Plans, permits, 3D'),
           ('pharmacy-clean-rooms', 'Labs &amp; Clean Rooms', 'Compounding, Z8000'), ('millwork', 'Millwork', 'Desks, cabinets'),
           ('maintenance', 'Maintenance', 'After you open'), ('marketing', 'Marketing', 'Fill the schedule')]
    inner = (f' <p class="sh-k" {SC}>Services</p> <ul class="sh-svc" {SC}>' + ''.join(a(*x) for x in svc) + '</ul>'
             f' <p class="sh-k" {SC}>Company</p> <ul class="sh-co" {SC}>' + a('portfolio', 'Projects') + a('about-us', 'About') + a('blog', 'Blog') + '</ul>'
             f' <div class="sh-cta" {SC}><a class="btn btn-primary" href="{B}/contact-us/" {SC}>Check My Unit</a>'
             f' <a class="sheet-phone" href="{B}/contact-us/" {SC}>Contact Us</a></div> ')
    t = s[:m.start()] + m.group(1) + inner + m.group(2) + s[m.end():]
    count['phone menu grouped'] = count.get('phone menu grouped', 0) + 1
    return t

# ---------------------------------------------------------------- 2. home walk section out
def nowalk(s):
    m = re.search(r'<section class="walk" data-dark data-walk.*?</section>', s, re.S)
    if not m: return s
    count['home: walk-through section removed'] = 1
    return s[:m.start()] + s[m.end():]

# ---------------------------------------------------------------- 4. footer
def footer(s):
    return sub(s, r'(<ul[^>]*> <li[^>]*><a href="' + B + r'/about-us/"[^>]*>About Us</a></li>(?:(?!</ul>).)*?)<li[^>]*><a href="' + B + r'/marketing/"[^>]*>Marketing</a></li>',
               r'\1', 'footer: Marketing once', regex=True, flags=re.S, n=1)

def css(s):
    if 'mobile-fixes.css?v=2' in s: return s
    if 'mobile-fixes.css' in s: return re.sub(r'mobile-fixes\.css\?v=\d+', 'mobile-fixes.css?v=2', s)
    return sub(s, r'(<link rel="stylesheet" href="' + B + r'/dal-fixes\.css\?v=\d+">)', r'\1<link rel="stylesheet" href="' + B + '/mobile-fixes.css?v=2">', 'css linked', regex=True, n=1)

RVJS = ('<script>(()=>{const e=[...document.querySelectorAll(".sv [data-rv]")];if(!("IntersectionObserver"in window)){e.forEach(x=>x.classList.add("in"));return}'
        'const o=new IntersectionObserver(a=>a.forEach(x=>{if(x.isIntersecting){x.target.classList.add("in");o.unobserve(x.target)}}),{rootMargin:"0px 0px -10% 0px"});e.forEach(x=>o.observe(x))})();</script>')

# ---------------------------------------------------------------- 5. service pages
def head(k, h, p='', cls=''):
    pp = ''.join(f'<p>{x}</p>' for x in ([p] if isinstance(p, str) and p else (p or [])))
    return f'<div class="sv-head {cls}" data-rv><span class="sv-k">{k}</span><h2>{h}</h2>{pp}</div>'

def stages(cols, items):
    lis = ''.join(f'<li data-rv><div class="sv-ph">{pic(ph, alt, "(min-width: 960px) 40vw, (min-width: 600px) 34vw, 100vw")}</div><h3>{t}</h3><ul>' + ''.join(f'<li>{x}</li>' for x in xs) + '</ul></li>'
                  for t, ph, alt, xs in items)
    return f'<ol class="sv-stages" style="--cols:{cols}">{lis}</ol>'

def cards(items, cls=''):
    sz = '(min-width: 960px) 26vw, (min-width: 600px) 50vw, 50vw' if 'four' in cls else '(min-width: 960px) 34vw, 50vw'
    out = []
    for it in items:
        t, p = it[0], it[1]
        ph = f'<div class="sv-ph">{pic(it[2], it[3], sz)}</div>' if len(it) > 2 else ''
        out.append(f'<li data-rv>{ph}<h3>{t}</h3><p>{p}</p></li>')
    return f'<ul class="sv-cards {cls}">' + ''.join(out) + '</ul>'

def steps(items):
    return '<ol class="sv-steps">' + ''.join(f'<li data-rv><h3>{t}</h3><p>{p}</p>' + (f'<span class="sv-when">{w}</span>' if w else '') + '</li>' for t, p, w in items) + '</ol>'

def qa(items):
    return '<div class="sv-qa" data-rv>' + ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in items) + '</div>'

def split(copy, photo, alt, cap='', tall=False, rev=False):
    media = f'<figure class="sv-media-wrap" data-rv style="margin:0"><div class="sv-media{" tall" if tall else ""}">{pic(photo, alt)}</div>' + (f'<figcaption class="sv-cap">{cap}</figcaption>' if cap else '') + '</figure>'
    return f'<div class="sv-split"><div data-rv>{copy}</div>{media}</div>'

def section(body, cls=''):
    dark = ' data-dark' if 'night' in cls else ''
    return f'<section class="sv {cls}"{dark}><div class="wrap">{body}</div></section>'

START = ('No lease yet', 'The best time to call. We walk the unit with you before you sign and check it against code, zoning and the building\'s services.', 'Before you sign')
DRAWN = ('Already have drawings', 'We start where you are. We review your drawings against the unit, then take it to permits, pricing or construction. We also build to tender.', 'Any stage')
BANK = ('Talking to the bank', 'Lenders ask for a budget and drawings before they commit. We prepare the preliminary budgetary proposal and the drawings that go with your financing paperwork.', 'Financing')

def construction():
    a = section(split(
        '<span class="sv-k">Clinic construction</span><h2>Patients are booked for opening day. The build has to be ready first.</h2>'
        '<p>You are signing a lease, hiring staff and setting a first day while the unit is still bare concrete. The team that drew your clinic is the team on site, so the drawings, the budget and the schedule stay in one set of hands.</p>'
        '<p>We build Medical, Dental, Optometry, Pharmacy, Physiotherapy and Veterinary clinics in leased units and standalone buildings across BC and Alberta.</p>',
        'img/2026/12/coastal-care-lab/site-01', 'Coastal Care compounding lab, Surrey, near completion', 'Coastal Care Compounding Lab, Surrey, near completion', tall=True))
    b = section(head('One contract', 'One fixed price, agreed before the first wall goes up.',
                     'We price your build on a CCDC 2 stipulated price contract, the standard contract for commercial construction in Canada. You plan around one number. If you change the scope, the change is priced and approved by you before the work is done.')
                + '<ul class="sv-facts" data-rv><li>CCDC 2 fixed price contract</li><li>One schedule and one budget to track</li><li>Every trade hired and managed by us</li></ul>', 'night')
    c = section(head('Before you sign', 'Three things stop clinic builds. We check them when we walk the unit with you.')
                + steps([('Space lost to code', 'Building code and accessibility take real square footage: corridor widths, an accessible washroom, exits. We measure what is left for exam rooms before you count on it.', 'Building code and accessibility'),
                         ('Zoning', 'Some units need a development permit before a clinic can open there. We find out first, so the lease does not lock you into a long wait.', 'Zoning and development permits'),
                         ('The building\'s services', 'Many units do not have the plumbing, electrical or mechanical capacity a clinic needs. Upgrades are the costliest surprise, so we price them up front.', 'Plumbing, electrical, mechanical')]), 'mist')
    d = section(head('What the build covers', 'Everything between an empty unit and your first patient.')
                + cards([('Demolition and build-out', 'From an empty shell or an old fit-out to finished rooms: framing, plumbing, electrical, mechanical, ceilings, flooring and finishes.', 'img/2026/12/coastal-care-lab/site-09', 'Coastal Care lab, Surrey, services going in'),
                         ('Millwork', 'Reception desks, dispensaries and cabinetry are drawn with your clinic and built by the same team. <a class="link" href="' + B + '/millwork/">Millwork</a>', 'img/2024/03/Mt-Pleasant-Optometry-13-1', 'Reception desk at Mt Pleasant Optometry'),
                         ('Construction management', 'Trades and materials are coordinated early to avoid change orders and schedule delays.', 'img/2026/12/coastal-care-lab/site-05', 'Coastal Care lab, Surrey, under construction'),
                         ('Sub-trade management', 'Every trade we hire has years of healthcare experience. We manage them on site, so you never chase a plumber or an electrician yourself.', 'img/2026/12/coastal-care-lab/site-02', 'Finished corridor at the Coastal Care lab, Surrey'),
                         ('City inspections', 'We book and attend the inspections through the build, through to final occupancy and your college approvals.', 'img/2021/09/Axis_care_clinic_10', 'Exam room at Axis Primary Care, Surrey'),
                         ('Signage', 'Interior and exterior signage for your clinic\'s brand, installed with the build.', 'img/2021/09/Axis_care_clinic_03-1', 'Axis Primary Care reception and sign, Surrey')], 'keep2'))
    e = section(head('How a build runs', 'From demolition to the day your team moves in.')
                + stages(3, [('Construction', 'img/2026/12/coastal-care-lab/site-08', 'Coastal Care lab, Surrey, mid-build', ['Demo / build-out', 'Construction management', 'City inspections', 'Sub-trade management', 'Project schedule and budget management']),
                             ('Completion', 'img/2026/11/vida/vida-medical-clinic-vancouver-5', 'Reception at Vida Medical Clinic, Vancouver', ['Client walk-throughs', 'Deficiency checklist', 'Final city inspections', 'Final occupancy', 'Final college approvals']),
                             ('Post completion', 'img/2026/05/Woodland-veterinary-19', 'Staff room at Woodland Veterinary Clinic, Vancouver', ['Handoff to operations', 'Client move-in', 'Inauguration', 'Ongoing support and <a class="link" href="' + B + '/maintenance/">maintenance</a>'])]), 'mist')
    f = section(head('Wherever you are', 'You do not need everything figured out to call.') + steps([START, DRAWN, BANK]), 'night')
    g = section(head('Questions owners ask', 'Straight answers before you commit.')
                + qa([('Doesn\'t one company for design and build cost more?', 'Usually it costs less. The price is checked against real construction costs while the design develops, so you never pay for a redesign when tenders come back over budget.'),
                      ('How long will my build take?', 'Size, permits and design decide it. Once we have walked the unit and know which permits apply, you get a schedule you can plan your opening around.'),
                      ('Can you build from another firm\'s drawings?', 'Yes. We review them against the unit first, flag anything that would change the cost, and build to tender.'),
                      ('Who is on my project?', 'Interior designers, project managers, site supervisors and project coordinators, with the architects and engineers your clinic needs. One team from first sketch to first patient.'),
                      ('Do you build in Alberta?', 'Yes. We have offices in Vancouver, Victoria, Edmonton and Calgary.'),
                      ('What happens after we open?', 'The same team stays on for repairs, changes and small renovations. See <a class="link" href="' + B + '/maintenance/">maintenance</a>.')]))
    return a + b + c + d + e + f + g

def design():
    a = section(split(
        '<span class="sv-k">Clinic design</span><h2>Walk through your clinic before it is built.</h2>'
        '<p>You know how your day runs: who waits where, how a patient gets from the front desk to the exam room, where your team charts and where supplies live. We design the clinic around that, then model it in 3D so you can walk through it before construction starts.</p>',
        'img/2021/09/design-side', '3D rendering of a clinic reception designed by Medico', 'A Medico 3D rendering, before the build', tall=False))
    b = section(head('Design and build, one team', 'What you approve on screen is what gets built.',
                     'When the designer and the builder are the same team, the price is checked against real construction costs as the design develops. No beautiful plan that nobody can afford to build, and no redesign after the tenders come back.')
                + '<ul class="sv-facts" data-rv><li>Priced while it is designed</li><li>3D walk-through before you build</li><li>Designed to CSA Z8000</li></ul>', 'night')
    c = section(head('How design runs', 'Planning first, then the drawings.')
                + stages(2, [('Planning', 'img/2021/10/medico_-design', 'Medico design boards: floor plan, finishes and furniture', ['Market analysis', 'Space assessments', 'Space planning', 'Zoning assessments', 'Feasibility assessments', 'Preliminary budgeting']),
                             ('Design', 'img/2026/11/freya/freya-medical-surrey-1', 'Reception at Freya Medical, Surrey, as built', ['Permit drawings and approvals', 'Tender drawings', 'Design sketches, plans and renderings', 'Virtual walk-throughs', 'Sub-consultant management', 'Conceptual and schematic designs'])]), 'mist')
    d = section(head('What design covers', 'Every drawing your clinic needs, from one desk.')
                + cards([('Space planning', 'A layout built around patient flow, privacy, staff and storage.', 'img/2023/05/mishe-optometry-31', 'Mishe Optometry, Surrey'),
                         ('Architectural design', 'Sketches, feasibility, schematics, approvals and tender documents.', 'img/2026/11/vida/vida-medical-clinic-vancouver-5', 'Vida Medical Clinic, Vancouver'),
                         ('Interior design', 'Permit drawings, 3D renderings, lighting, finishes and fixtures.', 'img/2026/05/Woodland-veterinary-19', 'Woodland Veterinary Clinic, Vancouver'),
                         ('Engineering', 'Structural, mechanical and electrical, coordinated with the consultants your clinic needs.', 'img/2023/11/Integra-Eyecare-Centre-31', 'Exam room at Integra Eyecare Centre'),
                         ('Clinical rooms', 'Exam, treatment, sterilization and dispensary rooms sized for the equipment that goes in them.', 'img/2021/09/sd_3', 'Dental operatory at Chilliwack Dental'),
                         ('CSA Z8000', 'Designed to the Canadian standard for healthcare facilities. <a class="link" href="' + B + '/csa-z8000-standard/">Read our guide</a>', 'img/2021/09/Coastal_care_pharmacy_06-1', 'Coastal Care Pharmacy, Surrey')], 'keep2'))
    f = section(head('Wherever you are', 'Start with design, or bring what you have.') + steps([START, DRAWN, BANK]), 'night')
    g = section(head('Questions owners ask', 'Before the first drawing.')
                + qa([('Do I need a signed lease before design starts?', 'No, and it is better if you don\'t. We can check a unit and sketch a layout before you sign, so you know it fits your clinic.'),
                      ('Will I see the clinic before it is built?', 'Yes. We model it in 3D and walk you through it, room by room, before construction starts.'),
                      ('Do you handle permits?', 'Yes. Permit drawings, approvals and the sub-consultants they need are part of design.'),
                      ('Can the design be used to get financing?', 'Yes. We prepare the preliminary budgetary proposal and drawings your lender asks for.'),
                      ('What comes after design?', 'The same team builds it. See <a class="link" href="' + B + '/construction/">construction</a>.')]))
    return a + b + c + d + f + g

def millwork():
    a = section(split(
        '<span class="sv-k">Clinic millwork</span><h2>The pieces your team touches all day, drawn with the clinic.</h2>'
        '<p>Your front desk, your dispensary and your exam room cabinets get used hundreds of times a day and wiped down after every patient. We draw them with the rest of your clinic, so they fit the room, the workflow and the equipment, and the build team installs them.</p>',
        'img/2024/03/Mt-Pleasant-Optometry-08', 'Frame display walls and cabinets at Mt Pleasant Optometry', 'Frame displays and cabinetry, Mt Pleasant Optometry'))
    b = section(head('Materials', 'Non-porous where it matters for infection control.',
                     'Porous surfaces hold moisture and bacteria and are hard to disinfect. In clinical areas we use medical-grade laminates and non-porous surfaces, and we keep exposed porous materials out of the rooms where cleaning matters most.')
                + '<div class="sv-compare" data-rv><div class="was"><h3>Kept out of clinical areas</h3><ul><li>Raw or unsealed wood</li><li>Exposed board edges and cut-outs</li><li>Open seams where fluids can sit</li><li>Fabric and soft finishes on work surfaces</li></ul></div>'
                  '<div class="now"><h3>Used where hands and fluids are</h3><ul><li>Medical-grade laminates</li><li>Non-porous solid and quartz surfaces</li><li>Sealed edges and tight seams</li><li>Hardware that wipes clean</li></ul></div></div>', 'night')
    c = section(head('What we make', 'Built for the room it goes in.')
                + cards([('Reception desks', 'Check-in counters with accessible heights and room for the screens.', 'img/2024/03/Mt-Pleasant-Optometry-13-1', 'Reception desk at Mt Pleasant Optometry'),
                         ('Pharmacy dispensaries', 'Dispensing counters, drop-off and pick-up, and retail shelving.', 'img/2026/02/Meadowcure-8-1', 'Pharmacy counter at Meadowcure Pharmacy, Victoria'),
                         ('Optometry displays', 'Pre-built frame displays and lit frame walls for your dispensary.', 'img/2023/11/Integra-Eyecare-Centre-10', 'Frame display at Integra Eyecare Centre'),
                         ('Instrument cabinets', 'Dental and exam room cabinetry with instrument storage, sinks and power.', 'img/2021/09/sd_3', 'Dental operatory cabinetry at Chilliwack Dental'),
                         ('Exam room cabinetry', 'Upper and lower cabinets, counters and sinks sized for each room.', 'img/2021/09/Axis_care_clinic_10', 'Exam room cabinets at Axis Primary Care'),
                         ('Clinical work areas', 'Nurse stations and sterilization counters with space for the equipment.', 'img/2026/11/freya/freya-medical-surrey-12-real', 'Clinical work area at Freya Medical, Surrey'),
                         ('Staff rooms', 'Kitchens, lockers and storage for the people who run the clinic.', 'img/2026/05/Woodland-veterinary-19', 'Staff room at Woodland Veterinary Clinic'),
                         ('Retail shelving', 'Front-of-store shelving that holds stock and keeps aisles clear.', 'img/2021/09/Coastal_care_pharmacy_06-1', 'Retail shelving at Coastal Care Pharmacy')], 'four keep2'), 'mist')
    d = section(head('How it comes together', 'Drawn, coordinated, installed by one team.')
                + steps([('Drawn with the design', 'Every piece is on the plans from the start, sized to the room and the equipment that goes in it.', 'Design'),
                         ('Coordinated with the trades', 'Sinks, power and data are placed so plumbing, electrical and millwork meet exactly.', 'Construction'),
                         ('Installed by the build team', 'The same team that builds your clinic installs it, so there is no gap between contractors.', 'Completion')]))
    g = section(head('Questions owners ask', 'About millwork.')
                + qa([('Can you build millwork for a clinic you did not design?', 'Yes. We measure the space and draw the pieces to your rooms and equipment.'),
                      ('Do you make displays for optometry and dental clinics?', 'Yes. Pre-built frame displays, dispensary counters and instrument cabinets are some of what we make most.'),
                      ('Is laminate hard enough for a clinic?', 'Medical-grade laminates are made for it. We pair them with sealed edges and non-porous counters where cleaning matters most.')]), 'mist')
    return a + b + c + d + g

def maintenance():
    a = section(split(
        '<span class="sv-k">Clinic maintenance</span><h2>When something needs fixing, call the people who built it.</h2>'
        '<p>A leak under a sink, a door that won\'t close, a new exam room because the practice has grown. You have patients booked, so you need someone who already knows what is behind your walls. After move-in we stay on for ongoing support and maintenance.</p>',
        'img/2022/08/legend-physiotherapy-04', 'Treatment room at Legend Physiotherapy and Wellness, Surrey', 'Legend Physiotherapy and Wellness, Surrey'))
    b = section(head('What we help with', 'Small fixes to the next phase of your clinic.')
                + cards([('Repairs after opening', 'Deficiencies, wear and the things that break in a busy clinic.', 'img/2021/09/Axis_care_clinic_10', 'Exam room at Axis Primary Care, Surrey'),
                         ('Changes as you grow', 'New exam rooms, moved walls, extra storage.', 'img/2023/11/Integra-Eyecare-Centre-31', 'Exam room at Integra Eyecare Centre'),
                         ('Small renovations', 'Refreshes to finishes, millwork and lighting.', 'img/2024/04/White-Rock-Optometry-02', 'Reception at White Rock Optometry'),
                         ('Trades and permits', 'We coordinate the trades and any city requirements the work needs.', 'img/2026/12/coastal-care-lab/site-09', 'Trades at work on the Coastal Care lab, Surrey')], 'four keep2'), 'mist')
    c = section(head('Why the same team', 'We already have your drawings.')
                + steps([('We know the building', 'Our drawings show what is behind every wall, so repairs start with answers, not exploratory holes.', ''),
                         ('We know the trades', 'The trades who built your clinic know its systems and its finishes.', ''),
                         ('We work around patients', 'We plan the work around your hours, so your schedule keeps running.', '')]), 'night')
    g = section(head('Questions owners ask', 'About maintenance.')
                + qa([('How do I ask for work?', 'Send us what you need through the form below or the contact page, and we will set a time to look.'),
                      ('Can you add rooms to a clinic you built?', 'Yes. Bigger changes run like a small build, with drawings and permits where they are needed. See <a class="link" href="' + B + '/construction/">construction</a>.')]))
    return a + b + c + g

PAGES = {'construction': (construction, None),
         'design': (design, 'img/2024/04/White-Rock-Optometry-01'),
         'millwork': (millwork, 'img/2024/03/Mt-Pleasant-Optometry-07'),
         'maintenance': (maintenance, 'img/2026/05/Woodland-veterinary-06')}
HERO_ALT = {'design': 'White Rock Optometry, finished clinic', 'millwork': 'Frame displays and desks at Mt Pleasant Optometry', 'maintenance': 'Reception at Woodland Veterinary Clinic, Vancouver'}

def service(s, name):
    fn, hero = PAGES[name]
    m = re.search(r'<section class="wrap page-body mx-page".*?</section>', s, re.S)
    if m:
        s = s[:m.start()] + '<div class="sv-page">' + fn() + '</div>' + s[m.end():]
        count['service page built'] = count.get('service page built', 0) + 1
    if hero:
        def fixhero(h):
            t = h.group(0)
            ws, jw, w, hh = info(hero)
            ss = ', '.join(f'{B}/{hero}-{x}.avif {x}w' for x in ws)
            t = re.sub(r'<picture.*?</picture>', f'<picture class style="background:rgb(8,8,8);"><source type="image/avif" srcset="{ss}" sizes="(max-width: 600px) 260vw, (max-width: 960px) 150vw, 100vw"><img src="{B}/{hero}-{jw}.jpg" alt="{HERO_ALT[name]}" width="{w}" height="{hh}" loading="eager" decoding="sync" fetchpriority="high"></picture>', t, count=1, flags=re.S)
            return t
        s = sub(s, r'<div class="ph-pic" data-parallax[^>]*>.*?</div>', fixhero, 'service hero off Harvard', regex=True, flags=re.S, n=1)
    if 'sv-page' in s and RVJS not in s:
        s = s.replace('</body>', RVJS + '</body>', 1)
    return s

for path in sorted(glob.glob('**/*.html', recursive=True)):
    if path.startswith(('_', 'node_modules')): continue
    with open(path, encoding='utf-8') as f: s0 = f.read()
    s = s0
    s = css(s); s = menu(s); s = footer(s)
    if path == 'index.html': s = nowalk(s)
    name = path.split('/')[0]
    if path == name + '/index.html' and name in PAGES: s = service(s, name)
    if s != s0:
        with open(path, 'w', encoding='utf-8') as f: f.write(s)

if count:
    for k, v in sorted(count.items()): print(f'{v:4}  {k}')
else:
    print('no changes')
