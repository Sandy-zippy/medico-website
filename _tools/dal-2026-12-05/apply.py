#!/usr/bin/env python3
"""Dal's website review, 5 Dec 2026 (meeting 1:47 to 2:04). Applied to the built pages, like
_tools/audit-2026-12/apply.py. Run from anywhere after that script:  python3 _tools/dal-2026-12-05/apply.py
Idempotent: a second run changes nothing. Prints every change it makes.
"""
import glob, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
os.chdir(ROOT)
B = '/medico-website'
CSS_LINK = f'<link rel="stylesheet" href="{B}/dal-fixes.css?v=3">'
count = {}

def sub(s, old, new, label, regex=False, n=0):
    t = re.sub(old, new, s, count=n) if regex else s.replace(old, new)
    if t != s: count[label] = count.get(label, 0) + 1
    return t

# Dal's "keep" list, logos from the old site (1:54:37), then his "add" list (1:55:38), logos from each company's own site.
# De Novo Home Health and Wellness: no website or logo found yet.
LOGOS = [('pure-integrative-pharmacy.svg', 'Pure Integrative Pharmacy'), ('telus-health.svg', 'TELUS Health'),
         ('fraser-health.svg', 'Fraser Health'), ('island-health.svg', 'Island Health'),
         ('coastal-care-pharmacy.png', 'Coastal Care Pharmacy'), ('health-canada.png', 'Health Canada'),
         ('lark-group.png', 'Lark Group of Companies'), ('abvma.svg', 'Alberta Veterinary Medical Association'),
         ('alberta-college-of-pharmacy.svg', 'Alberta College of Pharmacy'),
         ('college-of-pharmacists-bc.svg', 'College of Pharmacists of British Columbia'),
         ('cpsbc.svg', 'College of Physicians and Surgeons of British Columbia'),
         ('jim-pattison-group.png', 'The Jim Pattison Group'), ('tlc-medical.svg', 'TLC Medical'),
         ('pharmachoice.svg', 'PharmaChoice'), ('integra-eyecare.png', 'Integra Eyecare Centre'),
         ('cpri.png', 'CPRI Medical and Rehab')]
MONO = {'integra-eyecare.png'}  # their only logo file is white; show it in black

# Dal 1:52: walk-through photos too zoomed in (portrait hallway in a landscape frame), washroom shows a garbage can.
WALK = [('15', '03', 'Hallway to the exam rooms at Harvard Place Medical Clinic', 'Waiting room at Harvard Place Medical Clinic', 'Hallway', 'Waiting Room'),
        ('18', '08', 'Accessible washroom at Harvard Place Medical Clinic', 'Built-in supply cabinets at Harvard Place Medical Clinic', 'Washroom', 'Supply Station')]
def walk(s):
    i = s.find('<section class="walk"')
    if i < 0: return s
    j = s.find('</section>', i); t = s[i:j]
    for old, new, alt0, alt1, lab0, lab1 in WALK:
        m = re.search(r'<li class="wk-room"(?:(?!</li>).)*?Harvard-Place-Medical-Clinic-' + old + r'-.*?</li>', t, re.S)
        if not m: continue
        li = m.group(0).replace(f'Harvard-Place-Medical-Clinic-{old}-', f'Harvard-Place-Medical-Clinic-{new}-').replace(alt0, alt1)
        li = li.replace('width="2731" height="4096"', 'width="4096" height="2731"')
        li = re.sub(r'(<p class="wk-card"[^>]*>)' + re.escape(lab0) + r'(?=<|\s)', lambda k: k.group(1) + lab1, li)
        t = t[:m.start()] + li + t[m.end():]
        count['walk-through photo swapped'] = count.get('walk-through photo swapped', 0) + 1
    return s[:i] + t + s[j:]

def clients(s):
    m = re.search(r'<ul class="pf-track" data-marquee (data-astro-cid-\w+)>.*?</ul> </div> <ul class="sr-only"[^>]*>.*?</ul>', s, re.S)
    if not m or 'jim-pattison-group' in m.group(0): return s
    c = m.group(1)
    li = lambda f, a, hid: (f'<li{" aria-hidden=\"true\"" if hid else ""} {c}><span class="pf-logo" {c}>'
                            f'<img src="{B}/img/clients/{f}"{" style=\"filter:brightness(0)\"" if f in MONO else ""} alt="{"" if hid else a}" loading="lazy" decoding="async"></span></li>')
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
    ('2024/08/Harvard-Place-Medical-Clinic-03', '2026/11/freya/freya-medical-surrey-6', W4,
     'Harvard Place Medical Clinic, Vancouver, BC', 'Freya Medical, Surrey, BC'),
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

# ---- Full-site audit, 5 Dec (Sandy: "every page, don't skip one thing") ----
CLOSED = {'crescent-health-clinic': ('2026/11/freya/freya-medical-surrey-6', W4, 'freya-medical-surrey-bc', 'Freya Medical', "Women's Health Clinic, Surrey, BC"),
          'cur-laser-and-skin-west-vancouver-bc': ('2026/11/vida/vida-medical-clinic-vancouver-3', W4, 'vida-medical-clinic-vancouver-bc', 'Vida Medical Clinic', 'Family Medical Clinic, Vancouver, BC')}
STUBS = {'portfolio-2/crescent-health-clinic/index.html': f'{B}/portfolio/',
         'portfolio-2/cur-laser-and-skin-west-vancouver-bc/index.html': f'{B}/portfolio/',
         'portfolio-2/pulse-pharmacy-surrey-bc-2/index.html': f'{B}/portfolio-2/pulse-medical-clinic-surrey-bc/',
         'portfolio-category/naturopathy/index.html': f'{B}/portfolio/'}
def stub(url): return (f'<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex"><title>Moved</title>'
                       f'<link rel="canonical" href="{url}"><meta http-equiv="refresh" content="0; url={url}"><a href="{url}">Moved here</a>\n')
# photos of the two closed clinics used elsewhere -> newer builds (image base, widths, name for captions)
FR = lambda n: (f'2026/11/freya/freya-medical-surrey-{n}', W4, 'Freya Medical, Surrey, BC')
VI = lambda n: (f'2026/11/vida/vida-medical-clinic-vancouver-{n}', W4, 'Vida Medical Clinic, Vancouver, BC')
GO = lambda n: (f'2026/11/goshen/goshen-port-moody-{n}', W4, 'Goshen Pharmacy, Port Moody, BC')
SH = lambda n, ws=W4: (f'2026/02/Shangyee-Wellness-{n}', ws, 'Shangyee Wellness, Vancouver, BC')
CUR_PICS = {'01': FR(6), '02': FR(2), '04': VI(3), '05': GO('04056'), '07': GO('03882'), '08': ('2026/05/Woodland-veterinary-21', W5, 'Woodland Veterinary Clinic, Vancouver, BC'),
            '12': VI(8), '16': SH('04-1'), '21': SH('05-1', [480, 960, 1440]), '22': SH('08-1'), '29': FR(15)}
CRES_ROT = [SH('01-1'), SH('04-1'), SH('08-1'), SH('09-1'), SH('10')]
CLOSED_CAPS = [r'CüR Laser (?:and|&amp;) Skin(?:, West Vancouver,? BC)?', r'Crescent Health Clinic(?:, South Surrey,? BC)?']

def closed_pics(s):
    def one(m):
        pic = m.group(0)
        c = re.search(r'/img/2023/05/Cur-Laser-and-Skin-Park-Royal-(\d+)-', pic)
        k = re.search(r'/img/2021/09/Crescent-Health-Clinic_(\d+)', pic)
        if not (c or k): return pic
        base, ws, name = CUR_PICS.get(c.group(1), VI(3)) if c else CRES_ROT[int(k.group(1)) % len(CRES_ROT)]
        pic = re.sub(r'srcset="[^"]*"', f'srcset="{srcset(base, ws)}"', pic, count=1)
        pic = re.sub(r'src="[^"]*"', f'src="{jpg(base, ws)}"', pic, count=1)
        pic = re.sub(r' width="\d+" height="\d+"', ' width="1440" height="960"', pic, count=1)
        for rx in CLOSED_CAPS: pic = re.sub(rx, name.split(',')[0], pic)
        return pic + f'<!--cap:{name}-->'
    t = re.sub(r'<picture\b.*?</picture>', one, s, flags=re.S)
    # caption right after a swapped photo (within 300 chars) names the new clinic
    def cap(m):
        name = m.group(1); rest = m.group(2)
        for rx in CLOSED_CAPS: rest = re.sub(rx, name, rest, count=1)
        return rest
    t = re.sub(r'<!--cap:([^>]*)-->(.{0,300})', cap, t, flags=re.S)
    if t != s: count['closed clinics: photos swapped'] = count.get('closed clinics: photos swapped', 0) + 1
    return t

def drop_cards(s, slug):
    h = f'href="{B}/portfolio-2/{slug}/"'
    t = s
    t = re.sub(r'<div class="pg-it"(?:(?!<div class="pg-it").)*?' + re.escape(h) + r'.*?</a> </div>', '', t, flags=re.S)  # projects grid
    t = re.sub(r'<a class="pcard[^"]*" ' + re.escape(h) + r'.*?</a>\s?', '', t, flags=re.S)                          # "See it built" cards
    t = re.sub(r'<li\b[^>]*>(?:(?!</li>|<li\b).)*?' + re.escape(h) + r'(?:(?!</li>).)*?</li>', '', t, flags=re.S)    # list cards
    t = re.sub(r'<figure\b(?:(?!</figure>|<figure\b).)*?' + re.escape(h) + r'.*?</figure>', '', t, flags=re.S)       # blog photo figures
    t = re.sub(r'\{"@type":"CreativeWork","name":"[^"]*","url":"[^"]*/portfolio-2/' + slug + r'/"\},?', '', t)       # structured data
    if t != s: count['closed/duplicate project cards removed'] = count.get('closed/duplicate project cards removed', 0) + 1
    return t

def next_project(s):
    for slug, (base, ws, new, name, meta) in CLOSED.items():
        m = re.search(r'<a class="nx-a" href="' + B + '/portfolio-2/' + slug + r'/".*?</a>', s, re.S)
        if not m: continue
        a = m.group(0).replace(f'/portfolio-2/{slug}/', f'/portfolio-2/{new}/').replace(f'pf-{slug}', f'pf-{new}')
        a = re.sub(r'srcset="[^"]*"', f'srcset="{srcset(base, ws)}"', a, count=1)
        a = re.sub(r'src="[^"]*"', f'src="{jpg(base, ws)}"', a, count=1)
        a = re.sub(r' alt="[^"]*"', f' alt="{name}, finished interior"', a, count=1)
        a = re.sub(r' width="\d+" height="\d+"', ' width="1440" height="960"', a, count=1)
        cid = (re.search(r' data-astro-cid-\w+', a) or [''])[0]
        a = re.sub(r'(<span class="nx-name"[^>]*>).*?(</span> <span class="nx-cta")',
                   lambda k: k.group(1) + ''.join(f'<span class="nx-line"{cid}><span{cid}>{w}</span></span>' for w in name.split()) + k.group(2), a, count=1, flags=re.S)
        a = re.sub(r'(<span class="nx-cta"[^>]*>)[^<]*', lambda k: k.group(1) + meta.replace("'", '&#39;') + ' ', a, count=1)
        s = s[:m.start()] + a + s[m.end():]
        count['next project: closed clinic replaced'] = count.get('next project: closed clinic replaced', 0) + 1
    return s

KEEP_HVAC = re.compile(r'HVAC (?:and Pass-Through )?[Uu]pgrade|CIVA HVAC|Table 1 for HVAC|Richmond HVAC')
HVAC_FIX = [('Need Its Own HVAC?', 'Need Its Own Mechanical System?'), ('Why Does HVAC Take', 'Why Do Mechanical Systems Take'),
            ('It depends mostly on HVAC,', 'It depends mostly on the mechanical work,'), ('HVAC is often', 'Mechanical work is often'),
            ("centre's HVAC was", "centre's mechanical work was"), ('proves the HVAC, controls', 'proves the mechanical systems, controls'),
            ('HVAC (heating, ventilation, and air conditioning) systems', 'mechanical (heating, ventilation and air conditioning) systems'),
            ('energy-efficient HVAC', 'energy-efficient mechanical')]
def words(s):
    def txt(m):
        seg = m.group(0)
        if 'HVAC' in seg and not KEEP_HVAC.search(seg):
            for a, b in HVAC_FIX: seg = seg.replace(a, b)
            seg = re.sub(r'(^|[.?!]\s+|>\s*|\d\.\s)HVAC\b', lambda k: k.group(1) + 'Mechanical', seg)
            seg = re.sub(r'\bHVAC\b', 'mechanical', seg)
        seg = seg.replace('external venting', 'external exhaust')
        return seg
    # text nodes only, never inside script or style
    parts = re.split(r'(<script\b.*?</script>|<style\b.*?</style>)', s, flags=re.S)
    t = ''.join(x if x.startswith(('<script', '<style')) else re.sub(r'>[^<]+<', txt, x) for x in parts)
    t = t.replace('We only build clinics.', 'We only build healthcare.')
    t = re.sub(r'(only (?:</span>)?<span class="w"[^>]*>build (?:</span>)?<span class="w"[^>]*>)clinics\. ', r'\1healthcare. ', t)
    t = t.replace('under the BC Building Code', 'under the building code').replace('meet BC Building Code accessibility', 'meet building code accessibility')
    if t != s: count['wording: mechanical not HVAC, healthcare, building code'] = count.get('wording: mechanical not HVAC, healthcare, building code', 0) + 1
    return t

def phones(s):
    t = re.sub(r'\s?<a class="sx-tel" href="tel:\+16046444120".*?</a>', '', s, flags=re.S)          # service page heroes
    t = re.sub(r'<li[^>]*><span class="ct-k"[^>]*>Call</span>\s?<a class="ct-big" href="tel:\+16046444120".*?</li>\s?', '', t, flags=re.S)  # contact page
    if t != s: count['604: phone CTA removed (offices list kept)'] = count.get('604: phone CTA removed (offices list kept)', 0) + 1
    return t

def audit(p, s):
    if p in STUBS:
        if s != stub(STUBS[p]): count['closed/duplicate project page -> redirect'] = count.get('closed/duplicate project page -> redirect', 0) + 1
        return stub(STUBS[p])
    if 'http-equiv="refresh"' in s[:600]: return s
    s = next_project(s)
    # Dal: Meadowcure reads as a coffee shop, so it leaves the "See it built" carousels (grid and its own page keep it)
    mc = f'href="{B}/portfolio-2/meadowcure-pharmacy-coffee-victoria-bc/"'
    t2 = re.sub(r'<a class="pcard[^"]*" ' + re.escape(mc) + r'.*?</a>\s?', '', s, flags=re.S)
    if t2 != s: count['Meadowcure out of featured carousels'] = count.get('Meadowcure out of featured carousels', 0) + 1; s = t2
    both = f'{B}/portfolio-2/pulse-medical-clinic-surrey-bc/"' in s
    for slug in list(CLOSED) + (['pulse-pharmacy-surrey-bc-2'] if both else []):
        s = drop_cards(s, slug)
    s = s.replace(f'{B}/portfolio-2/pulse-pharmacy-surrey-bc-2/', f'{B}/portfolio-2/pulse-medical-clinic-surrey-bc/')
    s = s.replace(f'{B}/portfolio-category/naturopathy/', f'{B}/portfolio-2/shangyee-wellness-vancouver-bc/')
    # project counts follow the cards that are left
    n = s.count('class="pg-it"')
    if n:
        s = re.sub(r'(<b data-pg-n[^>]*>)\d+(</b>)', lambda k: k.group(1) + str(n) + k.group(2), s)
        s = re.sub(r'(<h1 class="pfh-h1[^>]*>)\d+( [A-Za-z ]+ projects?, finished\.)', lambda k: k.group(1) + str(n) + k.group(2), s)
    s = closed_pics(s)
    s = words(s)
    s = phones(s)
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
    s = walk(s)
    s = audit(p, s)
    if 'http-equiv="refresh"' in s[:600]: return s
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
