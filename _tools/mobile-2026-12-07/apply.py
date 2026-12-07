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
    if 'mobile-fixes.css?v=4' in s: return s
    if 'mobile-fixes.css' in s: return re.sub(r'mobile-fixes\.css\?v=\d+', 'mobile-fixes.css?v=4', s)
    return sub(s, r'(<link rel="stylesheet" href="' + B + r'/dal-fixes\.css\?v=\d+">)', r'\1<link rel="stylesheet" href="' + B + '/mobile-fixes.css?v=4">', 'css linked', regex=True, n=1)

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

START = ('No lease yet', 'We walk the unit with you and check it before you sign.', 'Before you sign')
DRAWN = ('Already have drawings', 'We review them against the unit, then permit, price or build.', 'Any stage')
BANK = ('Talking to the bank', 'We prepare the budget and drawings your lender asks for.', 'Financing')

def scene(items, label):
    """Sticky scroll scene: steps on one side, the photo for the active step on the other."""
    figs = ''.join(f'<figure class="sx-f{" on" if i == 0 else ""}" data-i="{i}">{pic(ph, alt, "(min-width: 960px) 70vw, 100vw")}<figcaption>{cap}</figcaption></figure>'
                   for i, (t, p, chips, ph, alt, cap) in enumerate(items))
    steps_ = ''.join(f'<li class="sx-s{" on" if i == 0 else ""}" data-i="{i}"><div class="sx-ph">{pic(ph, alt, "(min-width: 960px) 1px, 200vw")}</div><span class="sx-n">{i+1:02d}</span><h3>{t}</h3><p>{p}</p>'
                     + '<ul class="sx-chips">' + ''.join(f'<li>{c}</li>' for c in chips) + '</ul></li>'
                     for i, (t, p, chips, ph, alt, cap) in enumerate(items))
    return (f'<div class="sx" data-sx aria-label="{label}"><div class="sx-media">{figs}<span class="sx-count"><b>01</b> / {len(items):02d}</span>'
            f'<i class="sx-bar"><i></i></i></div><ol class="sx-steps">{steps_}</ol></div>')

def plan_checks(items):
    """Unit floor plan that draws itself, with the three checks pinned on it."""
    svg = ('<svg class="pc-svg" viewBox="0 0 600 400" role="img" aria-label="Plan of an empty unit with three checks marked: code, zoning, building services">'
           '<rect class="pc-floor" x="20" y="20" width="560" height="360" rx="4"/>'
           '<path class="pc-wall" d="M20 20H580V380H360M300 380H20V20"/>'
           '<path class="pc-wall thin" d="M220 20V170M220 230V380M220 170H300M360 170H580M400 170V20"/>'
           '<path class="pc-door" d="M300 380A60 60 0 0 1 360 320"/>'
           '<path class="pc-duct" d="M430 60H560M430 90H560M500 60V140"/>'
           '<text class="pc-lbl" x="300" y="300">Storefront</text><text class="pc-lbl" x="120" y="110">Exam</text><text class="pc-lbl" x="490" y="270">Reception</text>'
           '<g class="pc-pin" style="--d:.9s"><circle cx="250" cy="200" r="20"/><text x="250" y="207">1</text></g>'
           '<g class="pc-pin" style="--d:1.15s"><circle cx="330" cy="350" r="20"/><text x="330" y="357">2</text></g>'
           '<g class="pc-pin" style="--d:1.4s"><circle cx="530" cy="110" r="20"/><text x="530" y="117">3</text></g></svg>')
    lis = ''.join(f'<li><span class="pc-n">{i+1}</span><div><h3>{t}</h3><p>{p}</p></div></li>' for i, (t, p) in enumerate(items))
    return f'<div class="pc" data-rv><div class="pc-plan">{svg}</div><ol class="pc-list">{lis}</ol></div>'

def contract():
    return ('<div class="ct"><div class="ct-copy" data-rv><span class="sv-k">One contract</span><h2>One fixed price, agreed before the first wall goes up.</h2>'
            '<ul class="ct-facts"><li><b>CCDC 2</b><span>The standard Canadian contract for a fixed-price build</span></li>'
            '<li><b>One number</b><span>Scope changes are priced and approved by you first</span></li>'
            '<li><b>Every trade</b><span>Hired, scheduled and managed by us</span></li></ul></div>'
            '<div class="ct-doc" data-rv aria-hidden="true"><div class="ct-paper"><span class="ct-t">CCDC 2</span><span class="ct-st">Stipulated Price Contract</span>'
            '<i></i><i></i><i class="s"></i><i></i><i class="s"></i><i></i><div class="ct-sign"><span>Owner</span><span>Contractor</span></div>'
            '<span class="ct-stamp">Fixed price</span></div></div></div>')

def tiles(items):
    return '<ul class="sv-cards keep2 plain tl">' + ''.join(f'<li data-rv><div class="sv-ph">{pic(ph, alt, "(min-width: 960px) 34vw, 50vw")}</div><h3>{t}</h3></li>' for t, ph, alt in items) + '</ul>'

def construction():
    a = section(head('Before you sign', 'Three things stop clinic builds. We check them on the walk.')
                + plan_checks([('Space lost to code', 'Corridors, exits and an accessible washroom take real square footage.'),
                               ('Zoning', 'Some units need a development permit before a clinic can open.'),
                               ('Building services', 'Plumbing, electrical and mechanical capacity, priced up front.')]), 'mist')
    b = section(contract(), 'night')
    c = section(head('How a build runs', 'From bare concrete to the day your team moves in.')
                + scene([('Demolition and framing', 'The old fit-out comes out and your rooms go up, to the drawings you signed off.',
                          ['Demo and build-out', 'Framing', 'Sub-trades', 'Site supervision'], 'img/2026/12/coastal-care-lab/site-08', 'Coastal Care lab, Surrey, mid-build', 'Coastal Care Compounding Lab, Surrey'),
                         ('Services and finishes', 'Plumbing, electrical and mechanical go in, then ceilings, floors and millwork.',
                          ['Plumbing', 'Electrical', 'Mechanical', 'Millwork'], 'img/2026/12/coastal-care-lab/site-05', 'Coastal Care lab, Surrey, under construction', 'Coastal Care Compounding Lab, Surrey'),
                         ('Inspections and occupancy', 'We book and attend every inspection, through to final occupancy and your college approvals.',
                          ['City inspections', 'Deficiency list', 'Occupancy', 'College approvals'], 'img/2026/11/vida/vida-medical-clinic-vancouver-5', 'Reception at Vida Medical Clinic, Vancouver', 'Vida Medical Clinic, Vancouver'),
                         ('Move-in', 'Your team walks in to a finished clinic. We stay on for anything after.',
                          ['Handoff', 'Move-in', 'Opening day', 'Maintenance'], 'img/2026/05/Woodland-veterinary-19', 'Staff room at Woodland Veterinary Clinic, Vancouver', 'Woodland Veterinary Clinic, Vancouver')],
                        'How a build runs'))
    d = section(head('What the build covers', 'Everything between an empty unit and your first patient.')
                + tiles([('Demolition and build-out', 'img/2026/12/coastal-care-lab/site-09', 'Coastal Care lab, Surrey, services going in'),
                         ('Millwork', 'img/2024/03/Mt-Pleasant-Optometry-13-1', 'Reception desk at Mt Pleasant Optometry'),
                         ('Construction management', 'img/2026/12/coastal-care-lab/site-02', 'Finished corridor at the Coastal Care lab, Surrey'),
                         ('Sub-trade management', 'img/2023/11/Integra-Eyecare-Centre-10', 'Integra Eyecare Centre'),
                         ('City inspections', 'img/2021/09/Axis_care_clinic_10', 'Exam room at Axis Primary Care, Surrey'),
                         ('Signage', 'img/2021/09/Axis_care_clinic_03-1', 'Axis Primary Care reception and sign, Surrey')]), 'mist')
    f = section(head('Wherever you are', 'You do not need everything figured out to call.') + steps([START, DRAWN, BANK]), 'night')
    g = section(head('Questions owners ask', 'Straight answers before you commit.')
                + qa([('Doesn\'t one company for design and build cost more?', 'Usually it costs less. The price is checked against real build costs while the design develops, so there is no redesign when tenders come back.'),
                      ('How long will my build take?', 'Size, permits and design decide it. Once we have walked the unit, you get a schedule you can plan your opening around.'),
                      ('Can you build from another firm\'s drawings?', 'Yes. We review them against the unit first and build to tender.'),
                      ('Who is on my project?', 'Designers, project managers, site supervisors and coordinators, with the architects and engineers your clinic needs.'),
                      ('Do you build in Alberta?', 'Yes. We have offices in Vancouver, Victoria, Edmonton and Calgary.'),
                      ('What happens after we open?', 'The same team stays on for repairs and changes. See <a class="link" href="' + B + '/maintenance/">maintenance</a>.')]))
    return a + b + c + d + f + g

def design():
    c = section(head('How design runs', 'From a sketch to a room you can walk through.')
                + scene([('Planning', 'We start with how your day runs: who waits where, and how patients reach the exam room.',
                          ['Space assessment', 'Zoning check', 'Patient flow', 'Preliminary budget'], 'img/2021/09/planning-side', 'Hand-drawn floor plan on a drafting table', 'Space planning'),
                         ('3D walk-through', 'You walk the clinic on screen, room by room, before anything is built.',
                          ['Renderings', 'Virtual walk-through', 'Room sign-off', 'Changes on screen'], 'img/hero/clinic-model', '3D rendering of a clinic reception', 'A 3D rendering, before the build'),
                         ('Finishes', 'Countertops, flooring, lighting and colours, chosen together on one board.',
                          ['Finishes', 'Lighting', 'Fixtures', 'Millwork'], 'img/2021/10/interior-design', 'Finishes board with countertop options', 'Finishes board'),
                         ('Permits, then the build', 'Permit and tender drawings go out, and the same team builds what you approved.',
                          ['Permit drawings', 'Tender drawings', 'Sub-consultants', 'Approvals'], 'img/2026/11/freya/freya-medical-surrey-1', 'Reception at Freya Medical, Surrey, as built', 'Freya Medical, Surrey, as built')],
                        'How design runs'), 'mist')
    b = section('<div class="ct-band" data-rv><span class="sv-k">Design and build, one team</span><h2>What you approve on screen is what gets built.</h2>'
                '<ul class="ct-facts"><li><b>Priced as it is drawn</b><span>Checked against real build costs as the design develops</span></li>'
                '<li><b>3D first</b><span>You walk it before construction starts</span></li>'
                '<li><b>CSA Z8000</b><span>Designed to the Canadian healthcare facility standard</span></li></ul></div>', 'night')
    d = section(head('What design covers', 'Every drawing your clinic needs, from one desk.')
                + tiles([('Space planning', 'img/2023/05/mishe-optometry-31', 'Mishe Optometry, Surrey'),
                         ('Architectural design', 'img/2026/11/vida/vida-medical-clinic-vancouver-3', 'Vida Medical Clinic, Vancouver'),
                         ('Interior design', 'img/2026/05/Woodland-veterinary-04', 'Woodland Veterinary Clinic, Vancouver'),
                         ('Engineering', 'img/2023/11/Integra-Eyecare-Centre-31', 'Exam room at Integra Eyecare Centre'),
                         ('Clinical rooms', 'img/2021/09/sd_3', 'Dental operatory at Chilliwack Dental'),
                         ('CSA Z8000', 'img/2021/09/Coastal_care_pharmacy_06-1', 'Coastal Care Pharmacy, Surrey')]), 'mist')
    f = section(head('Wherever you are', 'Start with design, or bring what you have.') + steps([START, DRAWN, BANK]), 'night')
    g = section(head('Questions owners ask', 'Before the first drawing.')
                + qa([('Do I need a signed lease before design starts?', 'No, and it is better if you don\'t. We check the unit and sketch a layout before you sign.'),
                      ('Will I see the clinic before it is built?', 'Yes. We model it in 3D and walk you through it, room by room.'),
                      ('Do you handle permits?', 'Yes. Permit drawings, approvals and the sub-consultants they need are part of design.'),
                      ('Can the design be used to get financing?', 'Yes. We prepare the budget and drawings your lender asks for.'),
                      ('What comes after design?', 'The same team builds it. See <a class="link" href="' + B + '/construction/">construction</a>.')]))
    return c + b + d + f + g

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


HEROES = {
    'construction': ('Clinic construction', 'Open on the day your patients are booked.',
                     'One team builds your clinic on a fixed-price CCDC 2 contract, from empty unit to occupancy.',
                     'See how a build runs', [('100+', 'clinics built'), ('CCDC 2', 'fixed-price contract'), ('One team', 'design to occupancy'), ('BC and Alberta', 'four offices')]),
    'design': ('Clinic design', 'Walk your clinic before a wall goes up.',
               'Floor plan, 3D walk-through and permit drawings, priced as they are drawn by the team that builds them.',
               'See how design runs', [('3D', 'walk-through first'), ('Permit', 'and tender drawings'), ('CSA Z8000', 'healthcare standard'), ('Same team', 'designs and builds')]),
    'millwork': ('Clinic millwork', 'Desks and cabinets made for clinic work.',
                 'Drawn with your clinic, built in non-porous laminates that stand up to disinfectant, installed by our team.',
                 'See what we build', [('Reception', 'desks'), ('Dispensary', 'and pharmacy'), ('Exam room', 'cabinetry'), ('Non-porous', 'medical finishes')]),
    'maintenance': ('Clinic maintenance', 'The team that built it keeps it running.',
                    'We already have your drawings, so repairs and changes start with the right answer.',
                    'See how it works', [('Your drawings', 'already on file'), ('Repairs', 'and changes'), ('Small', 'renovations'), ('BC and Alberta', 'four offices')]),
}
HC = 'data-astro-cid-cjp6lpap'
def hero_copy(s, name):
    if 'class="svh-copy"' in s: return s
    k, h, p_, more, facts = HEROES[name]
    copy = (f'<div class="svh-copy"><p class="svh-k">{k}</p><h1 class="ph-h1 svh-h1" {HC}>{h}</h1><p class="svh-sub">{p_}</p>'
            f'<div class="svh-ctas"><a class="btn btn-primary" href="#consult">Book a unit walk-through</a><a class="svh-more" href="#sv-first">{more} <span aria-hidden="true">&darr;</span></a></div></div>'
            '<ul class="svh-facts">' + ''.join(f'<li><b>{a}</b><span>{b}</span></li>' for a, b in facts) + '</ul>')
    s = sub(s, r'<h1 class="ph-h1" ' + HC + r'>[^<]*</h1>', copy, 'service hero copy', regex=True, n=1)
    s = s.replace('<header class="phead has-pic" data-dark ' + HC + '>', f'<header class="phead has-pic svh svh-{name}" data-dark ' + HC + '>', 1)
    return s

def nogroup(s):
    return sub(s, r'<section class="mx-group".*?</section>\s*', '', 'home services grid removed', regex=True, flags=re.S, n=1)

def nofootz(s):
    return sub(s, r'(<ul class="ft-svc"[^>]*>(?:(?!</ul>).)*?)<li[^>]*><a href="' + B + r'/csa-z8000-standard/"[^>]*>CSA Z8000</a></li>', r'\1', 'footer Z8000 dropped', regex=True, flags=re.S, n=1)

def noequip(s):
    return sub(s, r'<li[^>]*><a href="' + B + r'/equipment/"[^>]*>.*?</a></li>', '', 'equipment link removed', regex=True, flags=re.S)

SXJS = ('<script>(()=>{const hb=document.querySelector(".svh-ctas .btn");if(hb&&"IntersectionObserver"in window)new IntersectionObserver(a=>document.documentElement.classList.toggle("svh-cta-on",a[0].isIntersecting)).observe(hb);const fb=document.querySelector(".ft-top .btn");if(fb&&"IntersectionObserver"in window)new IntersectionObserver(a=>document.documentElement.classList.toggle("svh-foot-on",a[0].isIntersecting)).observe(fb);document.querySelectorAll("[data-sx]").forEach(x=>{const f=[...x.querySelectorAll(".sx-f")],st=[...x.querySelectorAll(".sx-s")],c=x.querySelector(".sx-count b"),bar=x.querySelector(".sx-bar i");'
        'const set=i=>{f.forEach((e,k)=>e.classList.toggle("on",k===i));st.forEach((e,k)=>e.classList.toggle("on",k===i));if(c)c.textContent=String(i+1).padStart(2,"0");if(bar)bar.style.transform="scaleX("+((i+1)/st.length)+")"};'
        'if(!("IntersectionObserver"in window))return;const io=new IntersectionObserver(a=>a.forEach(e=>{if(e.isIntersecting)set(+e.target.dataset.i)}),{rootMargin:innerWidth<960?"-62% 0px -30% 0px":"-45% 0px -45% 0px"});st.forEach(e=>io.observe(e))})})();</script>')

PAGES = {'construction': (construction, None),
         'design': (design, 'img/hero/suite-model'),
         'millwork': (millwork, 'img/2024/03/Mt-Pleasant-Optometry-07'),
         'maintenance': (maintenance, 'img/2026/05/Woodland-veterinary-06')}
HERO_ALT = {'design': 'Exploded 3D model of a clinic suite', 'millwork': 'Frame displays and desks at Mt Pleasant Optometry', 'maintenance': 'Reception at Woodland Veterinary Clinic, Vancouver'}

def service(s, name):
    fn, hero = PAGES[name]
    m = re.search(r'<section class="wrap page-body mx-page".*?</section>', s, re.S) or re.search(r'<div class="sv-page" id="sv-first">.*?<!--/sv-page-->', s, re.S)
    if m:
        body = '<div class="sv-page" id="sv-first">' + fn() + '</div><!--/sv-page-->'
        if m.group(0) != body:
            s = s[:m.start()] + body + s[m.end():]
            count['service page built'] = count.get('service page built', 0) + 1
    s = hero_copy(s, name)
    if 'name="zs-gate"' not in s:
        s = sub(s, '</title>', '</title><meta name="zs-gate" content="web">', 'gate marker', n=1)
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
    if 'svh-ctas' in s and 'data-sx' not in s and SXJS not in s:
        s = s.replace('</body>', SXJS + '</body>', 1)
    if 'data-sx' in s and SXJS not in s:
        s = s.replace('</body>', SXJS + '</body>', 1)
    return s

for path in sorted(glob.glob('**/*.html', recursive=True)):
    if path.startswith(('_', 'node_modules')): continue
    with open(path, encoding='utf-8') as f: s0 = f.read()
    s = s0
    s = css(s); s = menu(s); s = footer(s)
    if path == 'index.html': s = nowalk(s); s = nogroup(s)
    s = noequip(s); s = nofootz(s)
    name = path.split('/')[0]
    if path == name + '/index.html' and name in PAGES: s = service(s, name)
    if s != s0:
        with open(path, 'w', encoding='utf-8') as f: f.write(s)

if count:
    for k, v in sorted(count.items()): print(f'{v:4}  {k}')
else:
    print('no changes')
