#!/usr/bin/env python3
"""Dal's website review, 5 Dec 2026 (meeting 1:47 to 2:04). Applied to the built pages, like
_tools/audit-2026-12/apply.py. Run from anywhere after that script:  python3 _tools/dal-2026-12-05/apply.py
Idempotent: a second run changes nothing. Prints every change it makes.
"""
import glob, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
os.chdir(ROOT)
B = '/medico-website'
CSS_LINK = f'<link rel="stylesheet" href="{B}/dal-fixes.css?v=1">'
count = {}

def sub(s, old, new, label, regex=False, n=0):
    t = re.sub(old, new, s, count=n) if regex else s.replace(old, new)
    if t != s: count[label] = count.get(label, 0) + 1
    return t

# Dal's "keep" list, logos from the old site (1:54:37). His "add" list has no logo files yet.
LOGOS = [('pure-integrative-pharmacy.svg', 'Pure Integrative Pharmacy'), ('telus-health.svg', 'TELUS Health'),
         ('fraser-health.svg', 'Fraser Health'), ('island-health.svg', 'Island Health'),
         ('coastal-care-pharmacy.png', 'Coastal Care Pharmacy'), ('health-canada.png', 'Health Canada'),
         ('lark-group.png', 'Lark Group of Companies'), ('abvma.svg', 'Alberta Veterinary Medical Association'),
         ('alberta-college-of-pharmacy.svg', 'Alberta College of Pharmacy'),
         ('college-of-pharmacists-bc.svg', 'College of Pharmacists of British Columbia'),
         ('cpsbc.svg', 'College of Physicians and Surgeons of British Columbia')]

def clients(s):
    m = re.search(r'<ul class="pf-track" data-marquee (data-astro-cid-\w+)>.*?</ul> </div> <ul class="sr-only"[^>]*>.*?</ul>', s, re.S)
    if not m or 'img/clients/' in m.group(0): return s
    c = m.group(1)
    li = lambda f, a, hid: (f'<li{" aria-hidden=\"true\"" if hid else ""} {c}><span class="pf-logo" {c}>'
                            f'<img src="{B}/img/clients/{f}" alt="{"" if hid else a}" loading="lazy" decoding="async"></span></li>')
    new = (f'<ul class="pf-track" data-marquee {c}>' + ''.join(li(f, a, 0) for f, a in LOGOS)
           + ''.join(li(f, a, 1) for f, a in LOGOS) + ' </ul> </div> <ul class="sr-only">'
           + ''.join(f'<li>{a}</li>' for _, a in LOGOS) + '</ul>')
    count['clients: logos only'] = count.get('clients: logos only', 0) + 1
    return s[:m.start()] + new + s[m.end():]


# Photo swaps Dal asked for (1:49 to 1:53). Real portfolio photos only, swapped inside the clinic-type
# list, the form's "Pictured" photos and "Recently finished". Project pages keep their own photos.
I = f'{B}/img/'
W5 = [480, 960, 1440, 2048, 2560]; W4 = [480, 960, 1440, 2048, 2400]
def srcset(base, ws): return ', '.join(f'{I}{base}-{w}.avif {w}w' for w in ws)
def jpg(base, ws): return f'{I}{base}-{min(ws[-1], 1440)}.jpg'
# old image base, new image base, new widths, old caption, new caption
SWAPS = [
    ('2026/02/Meadowcure-3-1', '2021/09/Coastal_care_pharmacy_10-1', W5,
     'Meadowcure Pharmacy + Coffee, Victoria, BC', 'Coastal Care Pharmacy, Surrey, BC'),
    ('2024/10/coquitlam-animal-hospital-03', '2026/05/Woodland-veterinary-04', W5,
     'Coquitlam Animal Hospital, Coquitlam, BC', 'Woodland Veterinary Clinic, Vancouver, BC'),
    ('2026/02/WhatsApp-Image-2026-03-01-at-01.06.21-1', '2021/09/sd_3', [480, 960],
     'Smile Plus Dentistry, Surrey, BC', 'Chilliwack Dental, Chilliwack, BC'),
    ('2021/09/Crescent-Health-Clinic_03-1', '2026/02/Shangyee-Wellness-01-1', W4,
     'Crescent Health Clinic, South Surrey, BC', 'Shangyee Wellness, Vancouver, BC'),
    ('2026/02/Shangyee-Wellness-02', '2026/02/Shangyee-Wellness-09-1', W4, None, None),
    ('2026/02/Cornerstone-Pediatric-08-1', '2022/08/Pediatric-Clinic-1', W5,
     'Cornerstone Pediatric, Langley, BC', 'Pediatric Clinic, Surrey, BC'),
]
def swap_pics(block, swaps):
    def one(m):
        pic = m.group(0)
        for old, new, ws, *_ in swaps:
            if f'/img/{old}-' in pic:
                pic = re.sub(r'srcset="[^"]*"', f'srcset="{srcset(new, ws)}"', pic, count=1)
                pic = re.sub(r'src="[^"]*"', f'src="{jpg(new, ws)}"', pic, count=1)
                pic = re.sub(r' width="\d+" height="\d+"', ' width="1440" height="960"', pic, count=1)
        return pic
    block = re.sub(r'<picture\b.*?</picture>', one, block, flags=re.S)
    for *_, oc, nc in swaps:
        if oc: block = block.replace(oc, nc)
    return block

def section(s, start, fn, label):
    a = s.find(start)
    if a < 0: return s
    b = s.find('</section>', a)
    t = s[:a] + fn(s[a:b]) + s[b:]
    if t != s: count[label] = count.get(label, 0) + 1
    return t

def form_shots(s):
    t = re.sub(r'<figure class="cf-shot.*?</figure>', lambda m: swap_pics(m.group(0), SWAPS), s, flags=re.S)
    if t != s: count['form photos'] = count.get('form photos', 0) + 1
    return t

# Recently finished: Freya, Vida, Goshen, Woodland, then Surrey Ophthalmic (kept).
ROOMS = [
    ('harvard-place-medical-clinic/', 'freya-medical-surrey-bc/', '2026/11/freya/freya-medical-surrey-1', W4,
     'Freya Medical', "Women's Health Clinic, Surrey, BC"),
    ('coquitlam-animal-hospital-bc/', 'vida-medical-clinic-vancouver-bc/', '2026/11/vida/vida-medical-clinic-vancouver-5', W4,
     'Vida Medical Clinic', 'Family Medical Clinic, Vancouver, BC'),
    ('meadowcure-pharmacy-coffee-victoria-bc/', 'goshen-pharmacy-medical-clinic-port-moody-bc/', '2026/11/goshen/goshen-port-moody-04053', W4,
     'Goshen Pharmacy', 'Pharmacy and Medical Clinic, Port Moody, BC'),
    ('the-motion-lab-surrey-bc/', 'woodland-veterinary-clinic-vancouver-bc/', '2026/05/Woodland-veterinary-08', W5,
     'Woodland Veterinary', 'Veterinary Clinic, Vancouver, BC'),
]
SCATTER = [('2024/10/coquitlam-animal-hospital-04', '2026/05/Woodland-veterinary-04', W5, None, None),
           ('2026/02/Meadowcure-3-1', '2026/11/goshen/goshen-port-moody-04077', W4, None, None),
           ('2025/06/iCollab-Healthcare-19-1', '2026/11/vida/vida-medical-clinic-vancouver-2', [480, 960, 1440], None, None)]
def rooms(sec):
    def slide(m):
        li = m.group(0)
        for old, new, base, ws, name, meta in ROOMS:
            if f'/portfolio-2/{old}"' not in li: continue
            li = li.replace(f'/portfolio-2/{old}"', f'/portfolio-2/{new}"')
            li = re.sub(r'srcset="[^"]*"', f'srcset="{srcset(base, ws)}"', li, count=1)
            li = re.sub(r'src="[^"]*"', f'src="{jpg(base, ws)}"', li, count=1)
            li = re.sub(r' alt="[^"]*"', f' alt="{name}, finished interior"', li, count=1)
            c = re.search(r'data-astro-cid-\w+', li).group(0)
            words = ''.join(f'<span class="rm-w" {c}><span style="--j:{j}" {c}>{w}</span></span>' for j, w in enumerate(name.split()))
            li = re.sub(r'(<span class="rm-name" [^>]*>).*?(</span> <span class="rm-meta")', lambda k: k.group(1) + words + k.group(2), li, count=1, flags=re.S)
            li = re.sub(r'(<span class="rm-meta" [^>]*>)[^<]*', lambda k: k.group(1) + meta.replace("'", '&#39;'), li, count=1)
        return li
    sec = re.sub(r'<li class="rm-slide".*?</li>', slide, sec, flags=re.S)
    a = sec.find('class="rm-scatter"'); b = sec.find('</div>', a)
    return sec[:a] + swap_pics(sec[a:b], SCATTER) + sec[b:]

def drop_closed_testimonial(s):
    # Crescent Health Clinic closed: its quote goes everywhere it appears (3 layouts).
    while 'Dr. Navnirat Nibber' in s:
        i = s.find('Dr. Navnirat Nibber')
        a = s.rfind('<figure class="pf-q', 0, i); fe = s.find('</figure>', i)
        if a >= 0 and s.rfind('</figure>', a, i) < 0:            # home and service pages: quote card
            b = fe + len('</figure>')
        elif '<section id="q1"' in s and s.find('<section id="q1"') < i:   # testimonials page: q1
            a = s.find('<section id="q1"'); b = s.find('</section>', a) + len('</section>')
            s = re.sub(r'<li[^>]*><a href="#q1"[^>]*>.*?</li>', '', s, count=1, flags=re.S)
        elif re.search(r'<li[^>]*><a href="#q1"', s[:i]):          # testimonials page: index entry
            s = re.sub(r'<li[^>]*><a href="#q1"[^>]*>.*?</li>', '', s, count=1, flags=re.S); continue
        else:                                                       # old body copy: <p>quote</p>...<p>name</p>
            a = s.rfind('<p', 0, s.rfind('built our first clinic', 0, i)); b = s.find('</p>', i) + 4
            if a < 0 or i - a > 4000: break
        count['testimonial: Crescent (closed) removed'] = count.get('testimonial: Crescent (closed) removed', 0) + 1
        s = s[:a] + s[b:]
    return s

def page(p, s):
    # every page
    s = sub(s, r'<a class="nav-phone" href="tel:\+16046444120" (data-astro-cid-\w+)>604-644-4120</a>',
            rf'<a class="nav-phone" href="{B}/contact-us/" \1>Contact Us</a>', 'header: Contact Us not 604', regex=True)
    s = sub(s, r'<a class="sheet-phone" href="tel:\+16046444120" (data-astro-cid-\w+)>Call 604-644-4120</a>',
            rf'<a class="sheet-phone" href="{B}/contact-us/" \1>Contact Us</a>', 'menu sheet: Contact Us', regex=True)
    s = sub(s, r'(<p class="cf-direct" data-astro-cid-\w+>) <a href="tel:\+16046444120" data-astro-cid-\w+>604-644-4120</a>',
            r'\1', 'form: no phone under it', regex=True)
    s = sub(s, 'Design Sketches, Plans and Rendering<', 'Design Sketches, Plans and Renderings<', 'Renderings')
    s = sub(s, r'(<li data-astro-cid-\w+>Final City Inspections</li>)(<li (data-astro-cid-\w+)>Final Occupancy</li>)(?!<li[^>]*>Final College)',
            r'\1\2<li \3>Final College Approvals</li>', 'completion: college approvals', regex=True)
    s = sub(s, 'one team that only builds clinics.', 'one team that only builds healthcare.', 'hero: only builds healthcare')
    s = sub(s, '>Planning to keys. One contract.<', '>From first sketch to first patient. One fixed price contract.<', 'process heading')
    s = sub(s, '>One clinic, door to door.<', '>Every room, built by one team.<', 'walk-through heading')
    s = clients(s)
    s = form_shots(s)
    s = drop_closed_testimonial(s)
    if p == 'index.html':
        s = section(s, '<section class="tix', lambda x: swap_pics(x, SWAPS), 'clinic types: photos')
        s = section(s, '<section class="rooms', rooms, 'recently finished: Freya, Vida, Goshen, Woodland')
    if CSS_LINK not in s:
        s = sub(s, '</head>', CSS_LINK + '</head>', 'css link', n=1)
    # construction page
    if p == 'construction/index.html':
        s = sub(s, 'Built and managed by the team that drew it.', 'Built and managed by the team that created it.', 'construction: created it')
        s = sub(s, 'framing, plumbing, electrical, HVAC, ceilings, flooring and finishes.',
                'framing, plumbing, electrical, mechanical, ceilings, millwork, flooring and finishes.', 'construction: millwork, mechanical')
        s = sub(s, 'We hire and manage every trade on site, so you never chase a plumber or an electrician yourself.',
                'Every trade we hire has years of healthcare experience and is accredited. We manage them all on site, so you never chase a plumber or an electrician yourself.',
                'construction: accredited trades')
        s = sub(s, r'(<li>Final city inspections</li><li>Final occupancy</li>)(?!<li>Final college)',
                r'\1<li>Final college approvals</li>', 'construction: college approvals', regex=True)
    # millwork page
    if p == 'millwork/index.html':
        s = sub(s, r'(<li>Staff rooms, storage and display units</li>)(?!<li>Pre-built)',
                r'\1<li>Pre-built displays for optometry and dental clinics</li><li>Instrument cabinets</li>',
                'millwork: displays, instrument cabinets', regex=True)
        s = sub(s, 'Clinic Millwork has to be easy to clean, durable and accessible. We choose surfaces and hardware with that in mind,',
                'Clinic Millwork has to be easy to clean, durable and accessible. We use medical-grade laminates and materials, and non-porous surfaces wherever infection control matters, because porous surfaces hold moisture and bacteria. Hardware is chosen the same way,',
                'millwork: medical-grade, non-porous')
    return s

files = sorted(glob.glob('**/*.html', recursive=True))
for p in files:
    s = open(p, encoding='utf-8').read()
    t = page(p, s)
    if t != s: open(p, 'w', encoding='utf-8').write(t)
for k, v in sorted(count.items()): print(f'{v:4d}  {k}')
if not count: print('nothing to change')
