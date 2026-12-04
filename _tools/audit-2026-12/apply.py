#!/usr/bin/env python3
"""Audit fixes, 4 Dec 2026 (Sandy approved the site audit).

The Astro source lives on Sandy's Mac and could not be reached, so these
fixes are applied to the built pages. Run from the repo root after any new
build to re-apply:  python3 _tools/audit-2026-12/apply.py
The script is idempotent: running it twice changes nothing the second time.
"""
import re, os, glob, html, shutil, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
os.chdir(ROOT)
B = '/medico-website'
HERE = os.path.dirname(os.path.abspath(__file__))
CSS_LINK = f'<link rel="stylesheet" href="{B}/audit-fixes.css?v=5">'

def read(p): return open(p, encoding='utf-8').read()
def write(p, s): open(p, 'w', encoding='utf-8').write(s)

# ---------------------------------------------------------------- menu
def nav_html(c):
    a = lambda href, t: f'<a href="{B}{href}" {c}>{t}</a>'
    li = lambda inner, cls='': f'<li class="{cls}" {c}> {inner} </li>' if cls else f'<li class {c}> {inner}  </li>'
    sub = lambda items: f'<ul class="sub glass" {c}> ' + ''.join(f'<li {c}>{a(h, t)}</li>' for h, t in items) + ' </ul>'
    more = [('/equipment/', 'Equipment <span class="mx-soon">Coming Soon</span>'), ('/millwork/', 'Millwork'),
            ('/marketing/', 'Marketing'), ('/maintenance/', 'Maintenance'), ('/services/', 'All Services')]
    proj = [('/portfolio/', 'All Projects'), ('/medical-clinic/', 'Medical Clinics'), ('/dental-clinic/', 'Dental Clinics'),
            ('/optometry-clinic/', 'Optometry Clinics'), ('/pharmacy-clinic/', 'Pharmacies'),
            ('/veterinary-clinic-construction/', 'Veterinary Clinics')]
    return (f'<nav aria-label="Main" class="nav-links" {c}> <ul {c}> '
            + li(a('/construction/', 'Construction'))
            + li(a('/design/', 'Design'))
            + li(a('/pharmacy-clean-rooms/', 'Labs &amp; Clean Rooms'))
            + li(a('/services/', 'More Services') + ' ' + sub(more), 'has-sub')
            + li(a('/portfolio/', 'Projects') + ' ' + sub(proj), 'has-sub')
            + li(a('/about-us/', 'About'))
            + f' </ul> </nav>')

def sheet_ul(c):
    items = [('/construction/', 'Construction'), ('/design/', 'Design'), ('/pharmacy-clean-rooms/', 'Labs &amp; Clean Rooms'),
             ('/equipment/', 'Equipment <span class="mx-soon">Coming Soon</span>'), ('/millwork/', 'Millwork'),
             ('/marketing/', 'Marketing'), ('/maintenance/', 'Maintenance'), ('/portfolio/', 'Projects'),
             ('/about-us/', 'About'), ('/blog/', 'Blog'), ('/contact-us/', 'Contact')]
    return f'<ul {c}> ' + ''.join(f'<li {c}><a href="{B}{h}" {c}>{t}</a></li>' for h, t in items) + ' </ul>'

FOOT_SERVICES = ('<ul class="ft-svc"><li><a href="{B}/construction/">Construction</a></li><li><a href="{B}/design/">Design</a></li>'
                 '<li><a href="{B}/pharmacy-clean-rooms/">Labs &amp; Clean Rooms</a></li><li><a href="{B}/equipment/">Equipment</a></li>'
                 '<li><a href="{B}/millwork/">Millwork</a></li><li><a href="{B}/marketing/">Marketing</a></li>'
                 '<li><a href="{B}/maintenance/">Maintenance</a></li></ul>').replace('{B}', B)

def fix_chrome(s):
    s = re.sub(r'audit-fixes\.css\?v=\d+', 'audit-fixes.css?v=5', s)
    m = re.search(r'<nav aria-label="Main" class="nav-links" (data-astro-cid-\w+)>.*?</nav>', s, re.S)
    if m:
        c = m.group(1)
        s = s[:m.start()] + nav_html(c) + s[m.end():]
        m2 = re.search(r'(<div class="sheet glass" id="nav-sheet" hidden ' + c + r'>\s*)<ul ' + c + r'>.*?</ul>', s, re.S)
        if m2:
            s = s[:m2.start()] + m2.group(1) + sheet_ul(c) + s[m2.end():]
    # footer: one-group line + services column
    s = s.replace('Planning, design and construction for healthcare clinics in British Columbia and Alberta.',
                  'Everything a healthcare clinic needs, from one group.')
    if 'class="ft-svc"' not in s:
        fm = re.search(r'<nav class="ft-nav"[^>]*>\s*', s)
        if fm:
            cm = re.search(r' data-astro-cid-\w+', fm.group(0)); c = cm.group(0) if cm else ''
            fs = re.sub(r'<(ul|li|a)( [^>]*)?>', lambda m: f'<{m.group(1)}{m.group(2) or ""}{c}>', FOOT_SERVICES)
            s = s[:fm.end()] + fs + ' ' + s[fm.end():]
    if CSS_LINK not in s:
        s = re.sub(r'<link rel="stylesheet" href="/medico-website/audit-fixes\.css[^"]*">', '', s)
        s = s.replace('</head>', CSS_LINK + '</head>', 1)
    return s

# ---------------------------------------------------------------- words, every page
COPY = [
    ('Book A Free Consultation', 'Check My Unit'),
    ('Book My Free Consultation', 'Check My Unit'),
    ('Book A Consultation', 'Check My Unit'),
    ('Book A Free Clinic Check', 'Book A Clinic Check'),
    ('Your first call is free.', 'Talk to the team that built 100+ clinics.'),
    ('Contact us today for a free, no-obligation consultation to discuss your project needs.',
     'Tell us about your unit and what you want to open. We will tell you what it takes, from design to the first patient.'),
    (' 100+ healthcare projects. Free consultation.', ' 100+ healthcare projects. One team from empty unit to open clinic.'),
    ('Free consultation.', 'One team from empty unit to open clinic.'),
    ('A no-cost inspection against city requirements, before design starts.', 'An inspection against city requirements, before design starts.'),
    ('Our experts carry out a no-cost inspection', 'Our experts carry out an inspection'),
    ('Inaugration', 'Inauguration'),
    ('Thank you for reaching out to Medico Construction!', 'Thank you for reaching out to The Medico Group!'),
    ('At Medico Construction &#38; Design, we believe', 'At The Medico Group, we believe'),
    ('At Medico Construction &amp; Design, we pride', 'At The Medico Group, we pride'),
    ('the team at Medico Construction &amp; Design can help', 'the team at The Medico Group can help'),
    ('Contact-us for no-obligation project consultation.', 'Contact The Medico Group about your clinic project.'),
    ('>Your free consultation.</h2>', '>Your first call.</h2>'),
    ('A no-obligation conversation about your project needs.', 'We talk through your unit, your timeline and what it takes to open.'),
    ('Talk to us today &amp; book a free consultation.', 'Talk to us today.'),
    ('Contact us for a free consultation.', 'Contact us to talk it through.'),
    ('Contact us for free consultation.', 'Contact us to talk it through.'),
    ('Your consultation with us is free. Book now.', 'Book a call with our team.'),
    ('Medico Construction and Design aims', 'The Medico Group aims'),
    ('Medico Construction and Design believes', 'The Medico Group believes'),
    ('Medico Construction specializes', 'The Medico Group specializes'),
    ('Your health. our expertise', 'Pharmacies'),
    ('Clear design clear vision or optimizing your eye care space', 'Optometry clinics'),
    ('Design that gives you a reason to smile', 'Dental clinics'),
    ('Designing a better healthcare experience', 'Medical clinics'),
    ('Design aligned with your aesthetic', 'Chiropractic clinics'),
    ('Building healthy and healing environments', 'Naturopathy clinics'),
    ('The results you want, the design you deserve', 'Physiotherapy clinics'),
    ('Elevate wellness through design', 'Med spas'),
    ('Building a better future for your pets.', 'Clinics, hospitals and specialty practices for animal care.'),
    ('Building a better future for your pets', 'Veterinary clinics'),
    ('Medical construction is now about refining spaces to focus energy on core patient care elements. Every aspect of your design and build should support treatment functions, care efficiencies and create a positive experience for staff, patients and families.',
     'Real clinics we planned, designed and built across BC and Alberta. Filter by clinic type, then open any project for the photos, the size and the story.'),
]
TITLE_FIX = [(r'\| Medico(</title>|")', r'| The Medico Group\1'), (r'\| Medical Office Construction(</title>|")', r'| The Medico Group\1')]

def fix_copy(s):
    for a, b in COPY:
        s = s.replace(a, b)
    for a, b in TITLE_FIX:
        s = re.sub(a, b, s)
    s = s.replace('content="54 finished', 'content="Finished')
    s = re.sub(r'\b54 finished', 'Finished', s)
    return s

# ---------------------------------------------------------------- home page
SECTORS_DROP = {'Hearing', 'Psychiatry', 'Cryotherapy'}
WALK = [('Reception', 'Harvard-Place-Medical-Clinic-02', 'Reception at Harvard Place Medical Clinic, Vancouver', 4096, 2731),
        ('Hallway', 'Harvard-Place-Medical-Clinic-15', 'Hallway to the exam rooms at Harvard Place Medical Clinic', 2731, 4096),
        ('Exam room', 'Harvard-Place-Medical-Clinic-10', 'Exam room at Harvard Place Medical Clinic', 4096, 2731),
        ('Clinical work area', 'Harvard-Place-Medical-Clinic-07', 'Clinical millwork and supply storage at Harvard Place Medical Clinic', 4096, 2731),
        ('Staff room', 'Harvard-Place-Medical-Clinic-17', 'Staff room at Harvard Place Medical Clinic', 4096, 2731),
        ('Washroom', 'Harvard-Place-Medical-Clinic-18', 'Accessible washroom at Harvard Place Medical Clinic', 4096, 2731)]
CLIENT_TEXT = ['Harvard Place Medical Clinic', 'Crescent Health Clinic', 'Origins Optometry', 'Sigma Eye Care',
               'Meadowcure Pharmacy + Coffee', 'Coquitlam Animal Hospital', 'Surrey Ophthalmic Surgeons', 'Restore Sports Medicine']

STRIP = '''<section class="mx-group" aria-labelledby="mx-group-h"><div class="mx-in">
<div class="mx-head"><p class="mx-kick">The Medico Group</p><h2 id="mx-group-h">Everything your clinic needs. One group.</h2>
<p class="mx-lead">Design and construction come first. Everything after opening comes from the same team, so nothing falls between contractors.</p></div>
<ul class="mx-grid" role="list">
<li><a href="{B}/construction/"><b>Construction</b><span>Build-out, trades, inspections and occupancy, run by one team.</span></a></li>
<li><a href="{B}/design/"><b>Design</b><span>Space planning, permit drawings and a 3D walk-through before anything is built.</span></a></li>
<li><a href="{B}/pharmacy-clean-rooms/"><b>Labs &amp; Clean Rooms</b><span>Compounding labs and sterile clean rooms for pharmacies.</span></a></li>
<li><a href="{B}/equipment/"><b>Equipment <em class="mx-soon">Coming Soon</em></b><span>Clinical and office equipment, supplied and installed.</span></a></li>
<li><a href="{B}/millwork/"><b>Millwork</b><span>Reception desks, dispensaries and cabinetry made for clinical use.</span></a></li>
<li><a href="{B}/marketing/"><b>Marketing</b><span>New patients after opening: content, ads and booked enquiries.</span></a></li>
<li><a href="{B}/maintenance/"><b>Maintenance</b><span>Repairs and changes after handover, from the team that built it.</span></a></li>
</ul></div></section>'''.replace('{B}', B)

def fix_proof(s):
    # testimonials: lead with named clinics, drop the price quote and the unnamed one
    p0 = s.find('<section class="proof'); p1 = s.find('<div class="pf-clients"', p0)
    if p0 > 0:
        sec = s[p0:p1]
        figs = list(re.finditer(r'<figure class="pf-q.*?</figure>', sec, re.S))
        keep = [f for f in figs if ('Dr. Chiam' not in f.group(0) and 'Dr. CY' not in f.group(0))]
        if len(keep) != len(figs):
            order = sorted(keep, key=lambda f: 0 if 'Nibber' in f.group(0) else 1 if 'Petreman' in f.group(0) else 2)
            body = ' '.join(f.group(0) for f in order)
            sec = sec[:figs[0].start()] + body + sec[figs[-1].end():]
            sec = sec.replace('style="--n:5"', f'style="--n:{len(keep)}"')
            bar = re.search(r'<div class="pf-bar" aria-hidden="true" (data-astro-cid-\w+)>.*?</div>', sec, re.S)
            if bar:
                c = bar.group(1)
                sec = sec[:bar.start()] + f'<div class="pf-bar" aria-hidden="true" {c}>' + ''.join(f'<i {c}><b {c}></b></i>' for _ in keep) + '</div>' + sec[bar.end():]
            s = s[:p0] + sec + s[p1:]
    return s

def fix_home(s):
    # hero copy (Sandy 4 Dec: client POV, short, LP voice)
    c = 'data-astro-cid-j7pv25f6'
    s = re.sub(r'(<p class="callout" '+c+r'>)[^<]*(</p>)', r'\1Building or renovating a clinic?\2', s, count=1)
    s = re.sub(r'(<h1 id="hero-h" class="t-display" '+c+r'>)[^<]*(</h1>)', r'\1Stop juggling designers, permits and contractors.\2', s, count=1)
    s = re.sub(r'(<p class="t-lg sub" '+c+r'>)[^<]*(</p>)', r'\1One healthcare team designs, permits and builds your clinic, from empty unit to first patient.\2', s, count=1)
    s = re.sub(r'(<ul class="proof" aria-label="Proof" '+c+r'>).*?(</ul>)',
               r'\1 <li '+c+r'>100+ Healthcare Projects</li><li '+c+r'>15+ Years</li><li '+c+r'>Only Healthcare</li> \2', s, 1, flags=re.S)
    # one-group strip after the 3D hero
    if 'class="mx-group"' not in s:
        s = s.replace('<section class="tunnel tone-light"', STRIP + '  <section class="tunnel tone-light"', 1)
    # 100+ block
    s = s.replace('>Full-service general contracting.</h2>', '>100+ clinics. One group behind every one.</h2>')
    s = s.replace('100+ healthcare projects across BC and Alberta. Medical clinics need a contractor who knows healthcare: we plan, design and manage the build.',
                  '100+ healthcare projects across BC and Alberta. We plan, design and build the clinic, then help you equip it, fill it and keep it running.')
    # sector rows: drop rows with no matching build, rename Day care
    i = s.find('<ol class="ti-list"'); j = s.find('</ol>', i)
    if i > 0:
        rows = list(re.finditer(r'<li class="ti-row".*?</li>', s[i:j], re.S))
        names = [re.search(r'class="ti-name"[^>]*>([^<]*)', r.group(0)).group(1) for r in rows]
        drop = [k for k, n in enumerate(names) if n in SECTORS_DROP]
        if drop:
            # matching phone list (.ti-m), same order, sits before the list
            ms = s.rfind('<div class="ti-m"', 0, i)
            mstart = s.rfind('<div class="ti-ms', 0, ms) if False else None
            tim = [m for m in re.finditer(r'<div class="ti-m"[^>]*>.*?</picture> </div>', s[:i], re.S)]
            if len(tim) == len(rows):
                for k in sorted(drop, reverse=True):
                    m = tim[k]; s = s[:m.start()] + s[m.end():]
                shift = sum(tim[k].end() - tim[k].start() for k in drop)
                i -= shift; j -= shift
            seg = s[i:j]
            rows = list(re.finditer(r'<li class="ti-row".*?</li>', seg, re.S))
            for k in sorted(drop, reverse=True):
                r = rows[k]; seg = seg[:r.start()] + seg[r.end():]
            s = s[:i] + seg + s[j:]
    s = re.sub(r'(<a href=")/medico-website/sectors/("[^>]*> <span class="ti-ico"[^>]*>.*?</span> <span class="ti-name"[^>]*>)Day care',
               r'\1/medico-website/portfolio-category/pediatrics/\2Pediatrics', s, flags=re.S)
    # door to door: one real clinic, every room
    w0 = s.find('<section class="walk"'); w1 = s.find('</section>', w0)
    if w0 > 0 and 'Harvard Place Medical Clinic, Vancouver, BC. Every room' not in s[w0:w1]:
        sec = s[w0:w1]
        c = re.search(r'data-astro-cid-\w+', sec).group(0)
        rooms = ''.join(
            f'<li class="wk-room" style="--i:{k}" {c}> <div class="wk-img" {c}><picture class style="background:rgb(232,228,220);">'
            f'<source type="image/avif" srcset="{B}/img/2024/08/{f}-960.avif 960w, {B}/img/2024/08/{f}-1440.avif 1440w" sizes="100vw">'
            f'<img src="{B}/img/2024/08/{f}-1440.jpg" alt="{alt}" width="{w}" height="{h}" loading="eager" decoding="async"></picture></div> '
            f'<p class="wk-card" {c}>{name}</p> </li>' for k, (name, f, alt, w, h) in enumerate(WALK))
        sec = re.sub(r'<ol class="wk-rooms" role="list" ' + c + r'>.*?</ol>', f'<ol class="wk-rooms" role="list" {c}> {rooms} </ol>', sec, flags=re.S)
        sec = re.sub(r'<p ' + c + r'>My Health Centre, Surrey, BC\.[^<]*</p>', f'<p {c}>Harvard Place Medical Clinic, Vancouver, BC. Every room, planned, designed and built by Medico.</p>', sec)
        sec = sec.replace(f'{B}/portfolio-2/icollab-healthcare-surrey-bc/', f'{B}/portfolio-2/harvard-place-medical-clinic/')
        sec = sec.replace('See every photo of My Health Centre', 'See every photo of Harvard Place')
        s = s[:w0] + sec + s[w1:]
    s = fix_proof(s)
    # clients: real clients only
    t0 = s.find('<ul class="pf-track"'); t1 = s.find('</ul>', t0)
    if t0 > 0 and 'College of Dental Surgeons' in s[t0:t1]:
        ul = s[t0:t1]
        head = re.match(r'<ul[^>]*>', ul).group(0)
        c = re.search(r'data-astro-cid-\w+', head).group(0)
        lis = [l for l in re.findall(r'<li ' + c + r'>.*?</li>', ul, re.S)
               if not any(x in l for x in ('College of Dental', 'Health Canada', '>CPSA<', 'Alberta Health Services'))]
        lis += [f'<li {c}><span class="pf-name" {c}>{html.escape(n)}</span></li>' for n in CLIENT_TEXT]
        hidden = [l.replace(f'<li {c}>', f'<li aria-hidden="true" {c}>', 1) for l in lis]
        s = s[:t0] + head + ' ' + ''.join(lis + hidden) + ' ' + s[t1:]
    sr = re.search(r'(<ul class="sr-only" (data-astro-cid-\w+)>)(<li[^>]*>College of Dental.*?)</ul>', s, re.S)
    if sr:
        names = ['Coastal Care Pharmacy', 'CüR Laser and Skin', 'Lark Group of Companies'] + CLIENT_TEXT
        s = s[:sr.start()] + sr.group(1) + ''.join(f'<li {sr.group(2)}>{html.escape(n)}</li>' for n in names) + '</ul>' + s[sr.end():]
    return s

def fix_about(s):
    s = s.replace('<p class="ab-kick" ', '<p class="ab-kick mx-label" ') if 'ab-kick mx-label' not in s else s
    s = re.sub(r'(<p class="ab-kick[^"]*"[^>]*>)Planning, Design, And Construction Management', r'\1The Medico Group', s)
    s = re.sub(r'(<span class="ab-l"[^>]*><span[^>]*>)Clinics are(</span></span>\s*<span class="ab-l"[^>]*><span[^>]*>)all we build\.',
               r'\1One group for\2your whole clinic.', s)
    big = re.search(r'(<p class="ab-big"[^>]*>)(.*?)(</p>)', s, re.S)
    if big and 'equip' not in big.group(2):
        w = re.search(r'<span class="w"[^>]*>', big.group(2)).group(0)
        words = 'We only build clinics. Then we equip them, fill them and keep them running.'.split()
        s = s[:big.start()] + big.group(1) + ''.join(f'{w}{x} </span>' for x in words) + big.group(3) + s[big.end():]
    s = s.replace('aria-label="Why clinics only"', 'aria-label="One group"')
    return s

# ---------------------------------------------------------------- new pages
TEMPLATE = 'telehealth-equipment-integration/index.html'
PAGES = {}

def page(slug, title, desc, h1, img, alt, body):
    PAGES[slug] = dict(title=title, desc=desc, h1=h1, img=img, alt=alt, body=body)

def ul(items): return '<ul>' + ''.join(f'<li>{x}</li>' for x in items) + '</ul>'

page('construction', 'Clinic Construction', 'Healthcare clinic construction in BC and Alberta: build-out, trades, inspections and occupancy, managed by the team that designed it. 100+ healthcare projects.',
     'Clinic Construction', 'img/2024/10/Surrey-Ophthalmic-Surgeons-White-Rock-01-1440.jpg', 'Finished waiting room at Surrey Ophthalmic Surgeons, White Rock',
     f'''<h2>Built and managed by the team that drew it.</h2>
<p>We build medical, dental, optometry, pharmacy and veterinary clinics in leased units and standalone buildings across BC and Alberta. The same team that plans and designs your clinic runs the build, so the drawings, the budget and the schedule stay in one set of hands.</p>
<p>That matters in a clinic more than in an office. Exam rooms, sinks, sterilization, X-ray shielding and privacy all have to be right the first time, and the city has to sign off before you can see a patient.</p>
<h2>What construction covers</h2>
<h3>Demolition and build-out</h3><p>From an empty shell or an old fit-out to finished rooms: framing, plumbing, electrical, HVAC, ceilings, flooring and finishes.</p>
<h3>Construction management</h3><p>Trades are coordinated early to avoid change orders and schedule delays. You get one schedule and one budget to track.</p>
<h3>Sub-trade management</h3><p>We hire and manage every trade on site, so you never chase a plumber or an electrician yourself.</p>
<h3>City inspections</h3><p>We book and attend the inspections through the build and through to final occupancy.</p>
<h3>Signage</h3><p>Interior and exterior signage for your clinic's brand, installed with the build.</p>
<h2>How a build ends</h2>
{ul(['Client walk-throughs', 'Deficiency checklist', 'Final city inspections', 'Final occupancy', 'Handoff to operations and client move-in'])}
<p>After handover, the same team stays on for <a href="{B}/maintenance/">maintenance</a>, and can help you <a href="{B}/marketing/">fill the clinic</a>.</p>
<p>See the <a href="{B}/design/">design</a> side of the work, or browse <a href="{B}/portfolio/">100+ finished projects</a>.</p>''')

page('design', 'Clinic Design', 'Healthcare clinic design in BC and Alberta: space planning, architectural and interior design, permit drawings and a 3D walk-through, to the CSA Z8000 standard.',
     'Clinic Design', 'img/2024/08/Harvard-Place-Medical-Clinic-04-1440.jpg', 'Reception desk designed by Medico at Harvard Place Medical Clinic, Vancouver',
     f'''<h2>Walk through your clinic before it is built.</h2>
<p>We design the clinic around how you see patients: where they wait, how they move from reception to the exam room, where staff work and where supplies live. Then we model it in 3D so you can walk through it before construction starts.</p>
<h2>What design covers</h2>
<h3>Planning</h3><p>Site assessments against city requirements, market analysis, zoning and feasibility checks, and a preliminary budget, before design starts.</p>
<h3>Space planning</h3><p>A layout built around patient flow, privacy, staff and storage.</p>
<h3>Architectural design</h3><p>Sketches, feasibility, schematics, approvals and tender documents.</p>
<h3>Interior design</h3><p>Permit drawings, 3D renderings, lighting, finishes and fixtures.</p>
<h3>Engineering</h3><p>Structural, mechanical and electrical work, coordinated with the consultants your clinic needs.</p>
<h3>CSA Z8000</h3><p>Designed to the Canadian standard for healthcare facilities. Read our <a href="{B}/csa-z8000-standard/">CSA Z8000 guide</a>.</p>
<h2>Why design and build together</h2>
<p>When the designer and the builder are the same team, what you approve on screen is what gets built, and the price is checked against real construction costs as the design develops.</p>
<p>Next: <a href="{B}/construction/">how we build it</a>, or see <a href="{B}/portfolio/">finished clinics</a>.</p>''')

page('equipment', 'Clinic Equipment (Coming Soon)', 'Clinic equipment from The Medico Group is coming soon: clinical and office equipment supplied and installed with your build.',
     'Clinic Equipment', 'img/2024/08/Harvard-Place-Medical-Clinic-12-1440.jpg', 'Exam room with equipment at Harvard Place Medical Clinic, Vancouver',
     f'''<p class="mx-note"><b>Coming soon.</b> Equipment supply is the next service joining The Medico Group.</p>
<h2>A clinic that opens ready for patients.</h2>
<p>Today, most clinic owners buy equipment from several suppliers after the build is done, then hope it fits the rooms. We are adding equipment to the group so the clinic we design and build can arrive equipped, with one team responsible for both.</p>
<h2>Until it launches</h2>
<p>We already plan equipment into every design: exam tables, sinks, sterilization, dispensary and office equipment are placed on the drawings, with the power, data and plumbing each one needs. Our <a href="{B}/telehealth-equipment-integration/">telehealth and equipment integration</a> page covers how we set up rooms for it.</p>
<p>Want to hear when equipment opens? <a href="{B}/contact-us/">Tell us what you are planning</a> and we will keep you posted.</p>''')

page('millwork', 'Clinic Millwork', 'Custom millwork for healthcare clinics: reception desks, nurse stations, dispensaries, cabinetry and storage, designed with your clinic and built for clinical use.',
     'Clinic Millwork', 'img/2024/08/Harvard-Place-Medical-Clinic-08-1440.jpg', 'Clinical cabinetry at Harvard Place Medical Clinic, Vancouver',
     f'''<h2>Millwork drawn with the clinic, not added after.</h2>
<p>Reception desks, nurse stations, dispensary counters, exam room cabinetry and storage are some of the hardest-working pieces in a clinic. We draw them with the rest of the design, so they fit the room, the workflow and the equipment.</p>
<h2>What we make</h2>
{ul(['Reception desks and check-in counters', 'Nurse stations and clinical work areas', 'Pharmacy dispensaries and retail shelving', 'Exam room and treatment room cabinetry', 'Staff rooms, storage and display units'])}
<h2>Built for clinical use</h2>
<p>Clinic millwork has to be easy to clean, durable and accessible. We choose surfaces and hardware with that in mind, and coordinate sinks, power and data so the millwork and the trades meet exactly.</p>
<p>See it in our <a href="{B}/portfolio/">finished projects</a>, or start with <a href="{B}/design/">design</a>.</p>''')

page('maintenance', 'Clinic Maintenance', 'Clinic maintenance and support after handover: repairs, changes and small renovations from the team that built your clinic.',
     'Clinic Maintenance', 'img/2024/08/Harvard-Place-Medical-Clinic-15-1440.jpg', 'Hallway at Harvard Place Medical Clinic, Vancouver',
     f'''<h2>The team that built it stays on.</h2>
<p>Handover is not the end of the job. After move-in we stay on for ongoing support and maintenance, so when something needs fixing or changing you call the people who know how your clinic was built.</p>
<h2>What we help with</h2>
{ul(['Repairs and deficiencies after opening', 'Changes as your team grows: new exam rooms, moved walls, extra storage', 'Small renovations and refreshes', 'Coordinating trades and city requirements for the work'])}
<p>For a bigger change, see <a href="{B}/construction/">construction</a>. To bring in more patients, see <a href="{B}/marketing/">marketing</a>.</p>
<p><a href="{B}/contact-us/">Get in touch</a> with what you need.</p>''')

def make_pages():
    t = read(TEMPLATE)
    for slug, p in PAGES.items():
        s = t
        title = f"{p['title']} | The Medico Group"
        s = re.sub(r'<title>[^<]*</title>', f'<title>{html.escape(title)}</title>', s)
        s = re.sub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*', lambda m: m.group(1) + html.escape(p['desc']), s)
        s = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + html.escape(title), s)
        s = s.replace('/telehealth-equipment-integration/"', f'/{slug}/"')
        s = re.sub(r'(<span aria-current="page"[^>]*>)Telehealth &amp; Equipment Integration', lambda m: m.group(1) + p['h1'], s)
        s = re.sub(r'(<h1 class="ph-h1"[^>]*>)[^<]*', lambda m: m.group(1) + html.escape(p['h1']), s)
        s = re.sub(r'<div class="ph-pic" data-parallax([^>]*)><picture[^>]*>(?:<source[^>]*>)*<img [^>]*></picture></div>',
                   lambda m: f'<div class="ph-pic" data-parallax{m.group(1)}><picture class style="background:rgb(8,8,8);"><img src="{B}/{p["img"]}" alt="{html.escape(p["alt"])}" width="1440" height="960" loading="eager" decoding="sync" fetchpriority="high"></picture></div>', s)
        pr = re.search(r'(<div class="prose" (data-astro-cid-\w+)>).*?(</div>\s*<aside class="rail")', s, re.S)
        s = s[:pr.start()] + pr.group(1) + ' ' + p['body'] + ' ' + pr.group(3) + s[pr.end():]
        s = re.sub(r'<div class="gallery" [^>]*>(?:<picture.*?</picture>)*</div>', '', s, flags=re.S)
        s = s.replace('<section class="wrap page-body"', '<section class="wrap page-body mx-page"', 1)
        os.makedirs(slug, exist_ok=True)
        write(f'{slug}/index.html', s)

# ---------------------------------------------------------------- clean rooms section (built 27 Nov, branch preview-cleanrooms)
def import_cleanrooms():
    if os.path.isdir('pharmacy-clean-rooms'):
        return
    os.makedirs('/tmp/pcr', exist_ok=True)
    subprocess.run('git fetch -q origin preview-cleanrooms && git archive FETCH_HEAD pharmacy-clean-rooms | tar -x -C .', shell=True, check=True)
    for p in glob.glob('pharmacy-clean-rooms/**/index.html', recursive=True):
        s = read(p).replace('/medico-cleanrooms-preview/', f'{B}/')
        s = s.replace('By Dal Riarh, President and CEO, The Medico Group.', 'By Team Medico, The Medico Group.')
        s = s.replace('<strong>About the author.</strong>', '<strong>About us.</strong>')
        s = s.replace('Dal Riarh is President and CEO of The Medico Group, a', 'The Medico Group is a')
        s = s.replace('"author":{"@type":"Person","name":"Dal Riarh"}', '"author":{"@id":"https://www.medicoconstruction.com/#org"}')
        write(p, s)


# ---------------------------------------------------------------- category capitals (Dal: clinic types and services always start with a capital)
CAT_WORDS = ['dental','optometry','veterinary','vet','physio','physiotherapy','pediatrics','pediatric','chiropractic',
             'naturopathy','naturopathic','ophthalmology','dermatology','audiology','pharmacy','pharmacies','millwork']
CAT_MULTI = {'med spa':'Med Spa','med spas':'Med Spas','eye care':'Eye Care','clean rooms':'Clean Rooms','clean room':'Clean Room',
             'cleanrooms':'Cleanrooms','cleanroom':'Cleanroom','compounding labs':'Compounding Labs','compounding lab':'Compounding Lab',
             'Compounding labs':'Compounding Labs','Compounding lab':'Compounding Lab','Clean rooms':'Clean Rooms','Clean room':'Clean Room','Eye care':'Eye Care'}
CAT_RE = re.compile(r'\b(' + '|'.join(CAT_WORDS) + r')\b')
MULTI_RE = re.compile(r'\b(' + '|'.join(CAT_MULTI) + r')\b')
MED_RE = re.compile(r'\bmedical(?=(?: |-)(?:clinics?|practices?|offices?|labs?|projects?|construction)\b|,\s|\s(?:and|or)\s(?:[Dd]ental|[Oo]ptometry|[Pp]harmacy|[Vv]eterinary))')
SERVICE_LISTS = [
    ('Then equipment, marketing and maintenance from the same group.', 'Then Equipment, Marketing and Maintenance from the same group.'),
    ('Design and construction come first.', 'Design and Construction come first.'),
    
    ('Planning, design and construction under one roof.', 'Planning, Design and Construction under one roof.'),
    ('Planning, design and construction under one firm.', 'Planning, Design and Construction under one firm.'),
    ('What construction covers', 'What Construction covers'),
    ('What design covers', 'What Design covers'),
    ('Why design and build together', 'Why Design and Build together'),
    ('or start with <a href="/medico-website/design/">design</a>', 'or start with <a href="/medico-website/design/">Design</a>'),
    ('>telehealth and equipment integration</a>', '>Telehealth and Equipment Integration</a>'),
    ('When equipment opens?', 'When Equipment opens?'),
    ('Want to hear when equipment opens?', 'Want to hear when Equipment opens?'),
    ('See our marketing studio work', 'See our Marketing studio work'),
]


LABEL_FIX = [('Med spa','Med Spa'),('Architectural design','Architectural Design'),('Interior design','Interior Design'),
    ('CSA Z8000 standard','CSA Z8000 Standard'),('Construction management','Construction Management'),('Exam room','Exam Room'),
    ('Clinical work area','Clinical Work Area'),('Staff room','Staff Room'),('Client move-in','Client Move-In'),
    ('Virtual Walk-throughs','Virtual Walk-Throughs'),('Sub-trade Management','Sub-Trade Management'),
    
    ('Babylon By Telus Health','Babylon by TELUS Health'),('Design of substructures and superstructures','Design of Substructures and Superstructures')]

def _case_text(t):
    t = MULTI_RE.sub(lambda m: CAT_MULTI[m.group(1)], t)
    t = CAT_RE.sub(lambda m: m.group(1)[0].upper() + m.group(1)[1:], t)
    t = MED_RE.sub('Medical', t)
    # rules file: never "Vet" or "Physio" on screen; clinic names (Marine Drive Vet Clinic) keep theirs
    t = re.sub(r'(?<!Drive )\bVets?\b', 'Veterinary', t)
    t = re.sub(r'\bPhysio\b', 'Physiotherapy', t)
    return t

def fix_case(s):
    out, pos, skip, quote = [], 0, None, False
    for m in re.finditer(r'<[^>]+>', s):
        text = s[pos:m.start()]
        out.append(text if (skip or quote) else _case_text(text))
        tag = m.group(0)
        low = tag[:12].lower()
        if low.startswith('<blockquote'): quote = True
        elif low.startswith('</blockquote'): quote = False
        if low.startswith(('<script', '<style')): skip = True
        elif low.startswith(('</script', '</style')): skip = None
        if not skip and tag.lower().startswith('<meta') and re.search(r'name="description"|property="og:(title|description)"|name="twitter:(title|description)"', tag):
            tag = re.sub(r'content="([^"]*)"', lambda c: 'content="' + _case_text(c.group(1)) + '"', tag)
        out.append(tag); pos = m.end()
    out.append(s[pos:])
    s = ''.join(out)
    for a, b in SERVICE_LISTS:
        s = s.replace(a, b)
    for a, b in LABEL_FIX:
        s = re.sub(r'>(\s*)' + re.escape(a) + r'(?=[\s<,.])', lambda m: '>' + m.group(1) + b, s)
        s = s.replace(f'<title>{a}', f'<title>{b}')
    return s

# ---------------------------------------------------------------- run
def main():
    import_cleanrooms()
    make_pages()
    shutil.copy(os.path.join(HERE, 'audit-fixes.css'), 'audit-fixes.css')
    n = 0
    for p in sorted(glob.glob('**/index.html', recursive=True)):
        if p.startswith(('_tools', '_drafts')):
            continue
        s0 = s = read(p)
        if '<title>Moved' in s[:600]:
            continue
        s = fix_chrome(s)
        s = fix_copy(s)
        if p == 'index.html': s = fix_home(s)
        if p == 'about-us/index.html': s = fix_about(s)
        if p.startswith('pharmacy-clean-rooms/'):
            s = s.replace('Base.astro_astro_type_script_index_0_lang.BwoYbP8k.js', 'Base.astro_astro_type_script_index_0_lang._uM7CkEO.js')
        if '<section class="proof' in s: s = fix_proof(s)
        s = fix_case(s)
        if s != s0:
            write(p, s); n += 1
    print('pages changed:', n)

if __name__ == '__main__':
    main()
