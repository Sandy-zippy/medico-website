#!/usr/bin/env python3
"""Independent audit, 7 Dec 2026: fixes for the 7 items the audit found still broken on the preview.
Applied to the built pages, after _tools/audit-2026-12/apply.py and _tools/dal-2026-12-05/apply.py.
Run:  python3 _tools/audit-2026-12-07/apply.py      Idempotent: a second run changes nothing.

1. "Dirt floors" testimonial: restore Dr. Petreman's own words (old site, signed Dr. JP), drop the paraphrase.
   Telehealth page: drop the imported quotes that name another company, ask for a competitive quote,
   or are the paraphrase, plus the signatures left without a quote.
2. Dal's six featured (rink board order): Find a clinic rows (Dal's own Dental and Pharmacy photos kept), the home strip after the newest projects, the collage, Sectors. The Projects page keeps newest first (Sandy 7 Dec 13:43Z).
3. No prices, no "free", no USD (Dal 5 Dec): marketing page, clean room pages; cost guide -> clean rooms hub.
4. HVAC -> mechanical, "BC Building Code" -> building code.
5. Old brand "Medico Construction" -> The Medico Group in visible text (privacy policy, blog category).
6. Hearing removed from every form and the sectors page.
7. Small: "Pulse Pharmacy" -> Pulse Medical Clinic, dal-fixes.css no longer loaded twice, US terms on telehealth.
"""
import glob, os, re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
os.chdir(ROOT)
B = '/medico-website'
count = {}

def sub(s, old, new, label, regex=False, flags=0):
    t = re.sub(old, new, s, flags=flags) if regex else s.replace(old, new)
    if t != s: count[label] = count.get(label, 0) + 1
    return t

# ---------- images ----------
try:
    from PIL import Image
except ImportError:
    Image = None

def info(base):
    """base like img/2022/08/mishe-optometry-01 -> (avif widths, jpg width, w, h)"""
    ws = sorted(int(m.group(1)) for f in glob.glob(base + '-*.avif')
                if (m := re.fullmatch(re.escape(base) + r'-(\d+)\.avif', f)))
    jw = [int(m.group(1)) for f in glob.glob(base + '-*.jpg') if (m := re.fullmatch(re.escape(base) + r'-(\d+)\.jpg', f))]
    jw = 1440 if 1440 in jw else max(jw)
    w, h = (Image.open(f'{base}-{jw}.jpg').size if Image else (1440, 960))
    return ws, jw, w, h

def repic(pic, base):
    ws, jw, w, h = info(base)
    srcset = ', '.join(f'{B}/{base}-{x}.avif {x}w' for x in ws)
    pic = re.sub(r'srcset="[^"]*"', f'srcset="{srcset}"', pic, count=1)
    pic = re.sub(r'<img src="[^"]*"', f'<img src="{B}/{base}-{jw}.jpg"', pic, count=1)
    pic = re.sub(r'width="\d+" height="\d+"', f'width="{w}" height="{h}"', pic, count=1)
    return pic

# Dal's six, in his order. (small() renames Pulse Pharmacy first, so the collage swap matches its new name.)
# Dal's six, in his order. (category, clinic, place, photo, page, meta)
SIX = [('Medical', 'Axis Primary Care', 'Surrey, BC', 'img/2021/09/Axis_care_clinic_10', 'axis-primary-care', 'Medical Clinic'),
       # Dal 5 Dec: show a sharp dental exam room, not the Smile Plus front desk (Smile Plus has no other photo) -> Chilliwack Dental exam room
       ('Dental', 'Chilliwack Dental', 'Chilliwack, BC', 'img/2021/09/sd_3', 'chilliwack-dental', 'Dental Clinic'),
       ('Veterinary', 'Woodland Veterinary Clinic', 'Vancouver, BC', 'img/2026/05/Woodland-veterinary-19', 'woodland-veterinary-clinic-vancouver-bc', 'Veterinary Clinic'),
       ('Optometry', 'Mishe Optometry', 'Surrey, BC', 'img/2023/05/mishe-optometry-31', 'mishe-optometry-surrey-bc', 'Optometry Clinic'),
       # Dal 5 Dec + Sandy 7 Dec: no coffee counter for Pharmacy -> Coastal Care, fully stocked aisle
       ('Pharmacy', 'Coastal Care Pharmacy', 'Surrey, BC', 'img/2021/09/Coastal_care_pharmacy_06-1', 'coastal-care-pharmacy', 'Pharmacy'),
       ('Physiotherapy', 'Legend Physiotherapy and Wellness', 'Surrey, BC', 'img/2022/08/legend-physiotherapy-04', 'legend-physiotherapy-and-wellness-surrey-bc', 'Physiotherapy Clinic')]

DAL_PHOTO = ()  # Dal picked these photos himself on 5 Dec (sharp dental exam room, Coastal Care): keep them
def find_a_clinic(s):
    i = s.find('<ol class="ti-list"')
    if i < 0: return s
    j = s.find('</ol>', i)
    rows = re.findall(r'<li class="ti-row".*?</li>', s[i:j], re.S)
    mm = list(re.finditer(r'<div class="ti-m" data-astro-cid-\w+>.*?</div>', s, re.S))
    if len(rows) != len(mm): raise SystemExit('ti-row / ti-m count differs')
    name = lambda r: re.search(r'class="ti-name"[^>]*>([^<]*)<', r).group(1)
    pairs = [(name(r), r, m.group(0)) for r, m in zip(rows, mm)]
    by = {n: (r, m) for n, r, m in pairs}
    order = [c[0] for c in SIX] + [n for n, _, _ in pairs if n not in [c[0] for c in SIX]]
    new = []
    for n in order:
        r, m = by[n]
        six = next((c for c in SIX if c[0] == n), None)
        if six and n not in DAL_PHOTO:
            cap = f'Pictured: {six[1]}, {six[2]}'
            r = re.sub(r'data-cap="[^"]*"', f'data-cap="{cap}"', r, count=1)
            r = re.sub(r'(<span class="ti-rcap"[^>]*>)[^<]*', lambda k: k.group(1) + cap, r, count=1)
            r = re.sub(r'<picture.*?</picture>', lambda k: repic(k.group(0), six[3]), r, count=1, flags=re.S)
            m = re.sub(r'<picture.*?</picture>', lambda k: repic(k.group(0), six[3]), m, count=1, flags=re.S)
        new.append((r, m))
    # rebuild: rows inside the list, backgrounds in place of the old ones (same order as rows)
    t = s
    for k in reversed(range(len(mm))):
        t = t[:mm[k].start()] + new[k][1] + t[mm[k].end():]
    i = t.find('<ol class="ti-list"'); j = t.find('</ol>', i)
    seg = t[i:j]
    a = seg.find('<li class="ti-row"'); b = seg.rfind('</li>') + 5
    seg = seg[:a] + ''.join(r for r, _ in new) + seg[b:]
    t = t[:i] + seg + t[j:]
    if t != s: count['Find a clinic: Dal\'s six first'] = 1
    return t

def rooms(s):
    i = s.find('<section class="rooms"')
    if i < 0: return s
    j = s.find('</section>', i) + 10
    sec = s[i:j]
    cid = re.search(r'data-astro-cid-\w+', sec).group(0)
    orig = re.findall(r'<li class="rm-slide".*?</li>', sec, re.S)
    if any(f'/portfolio-2/{SIX[0][4]}/' in li for li in orig): return s  # already done
    first = orig[0]
    have = [re.search(r'href="[^"]*/portfolio-2/([^/"]+)/"', li).group(1) for li in orig]
    slides = list(orig)  # newest projects first, as the site lists them; then Dal's six (Sandy 7 Dec 13:43Z)
    for k, (cat, clinic, place, photo, page, meta) in enumerate(SIX):
        if page in have: continue
        li = first
        li = re.sub(r'href="[^"]*"', f'href="{B}/portfolio-2/{page}/"', li, count=1)
        li = re.sub(r'<picture.*?</picture>', lambda m: repic(m.group(0), photo), li, count=1, flags=re.S)
        li = re.sub(r'alt="[^"]*"', f'alt="{clinic}, finished interior"', li, count=1)
        words = ''.join(f'<span class="rm-w" {cid}><span style="--j:{n}" {cid}>{w}</span></span>' for n, w in enumerate(clinic.split()))
        li = re.sub(r'(<span class="rm-name" [^>]*>).*?(</span> <span class="rm-meta")', lambda m: m.group(1) + words + m.group(2), li, count=1, flags=re.S)
        li = re.sub(r'(<span class="rm-meta" [^>]*>)[^<]*', lambda m: m.group(1) + f'{meta}, {place}', li, count=1)
        slides.append(li)
    slides = [re.sub(r'style="--i:\d+"', f'style="--i:{k}"', li, count=1) for k, li in enumerate(slides)]
    a = sec.find('<li class="rm-slide"'); b = sec.rfind('</li> </ol>') + 5
    sec = sec[:a] + ''.join(slides) + sec[b:]
    sec = re.sub(r'style="--n:\d+"', f'style="--n:{len(slides)}"', sec, count=1)
    sec = re.sub(r'(<span class="rm-bar" [^>]*>).*?(</span>)', lambda m: m.group(1) + f'<i {cid}><b {cid}></b></i>' * len(slides) + m.group(2), sec, count=1, flags=re.S)
    sec = re.sub(r'(<h2 id="rooms-h" class="rm-title" [^>]*>).*?(</h2>)', lambda m: m.group(1) + f'<span {cid}>Clinics</span> <span {cid}>we built.</span>' + m.group(2), sec, count=1, flags=re.S)
    # scatter thumbs: photos from the six instead of clinics outside the list
    for old, new in [('img/2026/11/goshen/goshen-port-moody-04077', 'img/2023/05/mishe-optometry-29'),
                     ('img/2026/11/vida/vida-medical-clinic-vancouver-2', 'img/2022/08/legend-physiotherapy-03'),
                     ('img/2024/10/Surrey-Ophthalmic-Surgeons-White-Rock-01', 'img/2021/09/Axis_care_clinic_03-1')]:
        sec = re.sub(r'<span class="rm-th"[^>]*><picture(?:(?!</picture>).)*' + re.escape(old) + r'.*?</picture>',
                     lambda m: re.sub(r'<picture.*?</picture>', lambda p: repic(p.group(0), new), m.group(0), flags=re.S), sec, flags=re.S)
    t = s[:i] + sec + s[j:]
    if t != s: count['Projects strip: Dal\'s six'] = 1
    return t

COLLAGE = [('Pulse Medical Clinic', 'Surrey, BC', 'Axis Primary Care', 'Surrey, BC', 'img/2021/09/Axis_care_clinic_03-1'),
           ('Optima Pharmacy', 'Surrey, BC, 1,450 sq ft', 'Mishe Optometry', 'Surrey, BC', 'img/2023/05/mishe-optometry-30'),
           ('Coquitlam Animal Hospital - Coquitlam', 'Coquitlam, BC, 3,229 sq ft', 'Legend Physiotherapy and Wellness', 'Surrey, BC', 'img/2022/08/legend-physiotherapy-02'),
           # Dal 5 Dec: no coffee bar next to pharmacy, no Smile Plus front desk -> Dal's own picks for these two types
           ('Meadowcure Pharmacy + Coffee', 'Victoria, BC, 2,854 sq ft', 'Coastal Care Pharmacy', 'Surrey, BC', 'img/2021/09/Coastal_care_pharmacy_06-1'),
           ('Smile Plus Dentistry', 'Surrey, BC, 2,840 sq ft', 'Chilliwack Dental', 'Chilliwack, BC', 'img/2021/09/sd_3')]
def collage(s):
    for old, oplace, new, place, photo in COLLAGE:
        def fix(m):
            f = m.group(0)
            f = re.sub(r'<picture.*?</picture>', lambda p: repic(p.group(0), photo), f, count=1, flags=re.S)
            f = re.sub(r'(<b [^>]*>)' + re.escape(old) + r'(</b><span [^>]*>)' + re.escape(oplace), lambda k: k.group(1) + new + k.group(2) + place, f)
            return f
        s = sub(s, r'<figure class="tn-card"(?:(?!</figure>).)*<b [^>]*>' + re.escape(old) + r'</b>.*?</figure>', fix, 'collage: six clinics in', regex=True, flags=re.S)
    return s

# ---------- 1. testimonial ----------
HEAD = ('Team Medico completed a full build out of my 2600sf space from dirt floors to beautifully finished '
        'Optometry clinic and optical dispensary.')
REST = ('I was very particular in the look, function, and materials that I wanted for my building. The final product '
        'met and exceeded my original vision in both aesthetics and function. Medico’s method of communication is '
        'excellent and he managed the trades extremely well. I highly recommend Team Medico and their talented, '
        'skilled, experienced team for anyone wanting quality work.')
def quote(s):
    def fix(m):
        f = m.group(0)
        span = re.search(r'<p class="(?:pf-words|tm-head)" [^>]*>(<span[^>]*>)', f).group(1)
        words = ''.join(f'{span}{w} </span>' for w in HEAD.split())
        f = re.sub(r'(<p class="(?:pf-words|tm-head)" [^>]*>).*?(</p>)', lambda k: k.group(1) + words + k.group(2), f, count=1, flags=re.S)
        f = re.sub(r'(<summary [^>]*>[^<]*</summary><p [^>]*>)[^<]*', lambda k: k.group(1) + REST, f, count=1)
        return f
    return sub(s, r'<figure class="(?:pf-q|tm-fig)"(?:(?!</figure>).)*>dirt </span>.*?</figure>', fix, 'testimonial: Dr. Petreman verbatim', regex=True, flags=re.S)

def telehealth(s):
    p = lambda body: r'<p data-astro-cid-apjhz64k>' + body + r'</p>'
    for body in [r'I sought out Opria Group[^<]*', r'Dr\. Sarai', r'Medico Construction was able to provide a competitive quote[^<]*',
                 r'Dr\. ChiamSIGMA EYE CARE', r'Medico Construction completed a full build out[^<]*', r'Dr\. PetremanOrigins Optometry',
                 r'Dr\. NN', r'Dr\. PG', r'Team Medico was able to provide a competitive quote[^<]*', r'Dr\. AC']:
        s = sub(s, p(body), '', 'telehealth: imported quotes removed', regex=True)
    s = sub(s, '<p data-astro-cid-apjhz64k>Dr. JP</p>', '<p data-astro-cid-apjhz64k>Dr. Petreman, Origins Optometry</p>', 'telehealth: signature')
    # Canadian practice, not US
    for old, new in [('HIPAA-conscious designs that meet all infection control and state-level clinic requirements',
                      'Privacy-first designs that meet infection control and provincial clinic requirements'),
                     ('every detail meets HIPAA, infection control, and state regulatory requirements',
                      'every detail meets privacy, infection control, and provincial requirements')]:
        s = sub(s, old, new, 'telehealth: US terms')
    return s

# ---------- 3. prices ----------
STEPS = (' <ol class="pay" {c}><li {c}><b {c}>Clinic check</b>your Google, ads and gaps</li>'
         '<li {c}><b {c}>6-week setup</b>content, system and EMR</li><li {c}><b {c}>Day-90 score</b>results against your baseline</li></ol>')
def marketing(s):
    i = s.find('<section class="section night o-cost"')
    if i >= 0:
        j = s.find('</section>', i) + 10
        s = s[:i] + s[j:].lstrip(); count['marketing: cost comparison removed'] = 1
    R = [('Your EMR is part of the system. Included in the price.', 'Your EMR is part of the system.'),
         ('<b data-astro-cid-43r4ebo3>No extra fee.</b> Medico EMR, setup and hosting sit inside the USD 25,000 and USD 1,000 a month.',
          '<b data-astro-cid-43r4ebo3>Part of the system.</b> Medico EMR, setup and hosting come with it.'),
         ('<em data-astro-cid-43r4ebo3>CAD 43,300 a year to hire out</em>', '<em data-astro-cid-43r4ebo3>Included</em>'),
         ('<em data-astro-cid-43r4ebo3>CAD 17,100 software + desk time</em>', '<em data-astro-cid-43r4ebo3>Included</em>'),
         ('A free clinic check:', 'A clinic check:'),
         ('Start With A Free Clinic Check', 'Start With A Clinic Check'),
         ('Start with a free clinic check.', 'Start with a clinic check.'),
         ('Not live in 6 weeks? Every setup dollar back.', 'Not live in 6 weeks? Your setup is refunded.')]
    for old, new in R: s = sub(s, old, new, 'marketing: prices and "free" removed')
    s = sub(s, r'<p class="get-t" [^>]*>.*?</p>', '', 'marketing: prices and "free" removed', regex=True, flags=re.S)
    s = sub(s, r'<p class="pr-k" ([^>]*)>Your Price</p> <p class="pr-v" [^>]*>.*?</p> <ol class="pay" [^>]*>.*?</ol>',
            lambda m: f'<p class="pr-k" {m.group(1)}>How It Starts</p> <p class="pr-v" {m.group(1)}>A clinic check, then live in 6 weeks.</p>' + STEPS.format(c=m.group(1)),
            'marketing: prices and "free" removed', regex=True, flags=re.S)
    s = sub(s, r'<p class="pr-f" [^>]*>.*?</p> ', '', 'marketing: prices and "free" removed', regex=True, flags=re.S)
    s = sub(s, r'(<article class="found" [^>]*><p class="pm-k" [^>]*>)[^<]*(</p><h3 [^>]*>)First five clinics get three months free\.(</h3><p [^>]*>)[^<]*(</p></article>)',
            lambda m: m.group(1) + 'Founding clinics' + m.group(2) + 'The first five clinics shape what we build next.' + m.group(3) + 'A direct line to the team, and first say on new features.' + m.group(4),
            'marketing: founding card without free months', regex=True)
    s = sub(s, r',"offers":\{"@type":"Offer","price":"25000"[^}]*\}', '', 'marketing: prices and "free" removed', regex=True)
    return s

CR = [  # clean room pages: money figures out, the sources stay
    ('Health authority budgets for this work are large. Recent BC listings run from about $0.5 million for the UHNBC',
     'Health authorities buy this work as public projects. Recent BC listings run from the UHNBC'),
    ('upgrade to $6.25 million for the Peace Arch', 'upgrade to the Peace Arch'),
    ('the province announced $54 million over three years for 33 hospital Pharmacies', 'the province announced upgrades for 33 hospital Pharmacies'),
    ('was open only to architects "prequalified for Acute Care Projects greater than $150K,"', 'was open only to architects prequalified for acute care projects,'),
    ('Interior Health keeps its own list in tiers of $200k to $1M, $1M to $5M and over $5M', 'Interior Health keeps its own list, tiered by project size'),
    (', noting they "may cost an organization more than US$1 million"', ''),
    ('<strong>As direction only. US sources put USP 797 compounding Cleanrooms at about US$500 to $1,200 per sq ft, with mechanical 35 to 55 percent.</strong>',
     '<strong>Mechanical work is the biggest part of a compounding Cleanroom.</strong>'),
    ('Those figures come from a US cost publication', 'That comes from a US cost publication'),
    ('Canadian public tenders give better reference points, from $0.35M for a small hospital NAPRA upgrade to $6.25M for Peace Arch Hospital\'s sterile compounding suites',
     'Canadian public tenders are the better reference, from small hospital NAPRA upgrades to Peace Arch Hospital\'s sterile compounding suites'),
    ('Richmond Hospital\'s Pharmacy HVAC upgrade, listed at $970,800, reclassified', 'Richmond Hospital\'s Pharmacy mechanical upgrade reclassified'),
    ('IV room, listed at $2.9M and later cancelled, named', 'IV room, later cancelled, named'),
    ('listed a "Modular Pharmacy Cleanroom Project" at $300,000 (', 'listed a "Modular Pharmacy Cleanroom Project" ('),
    ('<strong>Published US figures put modular at about $50 to $150 per sq ft more than built-in, but 25 to 40 percent faster to build.</strong>',
     '<strong>Published US figures put modular above built-in on cost, but faster to build.</strong>'),
    ('About US$50 to $150/sf more', 'Usually higher'),
    ('US sources put modular at about US$50 to $150 per sq ft more than built-in, but faster to build.', 'US sources put modular above built-in on cost, but faster to build.'),
    ('Peace Arch Hospital\'s sterile compounding suites at $6.25M, bought as construction management, (', 'Peace Arch Hospital\'s sterile compounding suites, bought as construction management ('),
    ('smaller "Pharmacy NAPRA Upgrades" tendered at $0.35M to $1.0M (', 'smaller "Pharmacy NAPRA Upgrades" ('),
    ('<th>Value listed</th>', ''),
    ('was open only to architects "prequalified for Acute Care Projects greater than $150K" (', 'was open only to architects prequalified for acute care projects ('),
    # sentences that only pointed at the cost guide
    ('It depends mostly on the mechanical work, which US sources put at about 35 to 55 percent of a Cleanroom budget. See our <a href="/medico-website/pharmacy-clean-rooms/guides/pharmacy-clean-room-cost/">cost guide</a>.',
     'It depends mostly on the mechanical work. We price it after a site visit.'),
    ('It depends mostly on HVAC, which US sources put at about 35 to 55 percent of a cleanroom budget. See our cost guide.',
     'It depends mostly on the mechanical work. We price it after a site visit.'),
    ('Terrapin also puts mechanical and filtration at 35 to 55 percent of a Cleanroom budget. That share does not go away with a modular room. Our <a href="/medico-website/pharmacy-clean-rooms/guides/pharmacy-clean-room-cost/">Pharmacy Clean Room cost</a> guide sets these figures beside Canadian tender values.',
     'Mechanical and filtration are the biggest part of a Cleanroom budget, and that does not go away with a modular room.'),
    (' Our <a href="/medico-website/pharmacy-clean-rooms/guides/pharmacy-clean-room-cost/">Pharmacy Clean Room cost</a> guide covers both.', ''),
    ('<p>Our <a href="/medico-website/pharmacy-clean-rooms/guides/pharmacy-clean-room-cost/">Pharmacy Clean Room cost</a> guide sets out public benchmarks and cost drivers. Our',
     '<p>Our'),
    ('<a href="/medico-website/pharmacy-clean-rooms/guides/pharmacy-clean-room-cost/">Pharmacy Clean Room cost</a>, ', ''),
    ('<li><a href="/medico-website/pharmacy-clean-rooms/guides/pharmacy-clean-room-cost/">Pharmacy Clean Room cost</a></li> ', ''),
]
COST = 'pharmacy-clean-rooms/guides/pharmacy-clean-room-cost/'
HUB = f'{B}/pharmacy-clean-rooms/'
def cleanrooms(s, path):
    for old, new in CR: s = sub(s, old, new, 'clean rooms: money figures out')
    if path == 'pharmacy-clean-rooms/hospital-pharmacy/index.html':  # drop the value column
        s = sub(s, r'(<tr><td>[^<]*</td>)<td>\$[^<]*</td>', r'\1', 'clean rooms: money figures out', regex=True)
    z8 = (f'<a class="cr-card" href="{B}/csa-z8000-standard/" data-astro-cid-ikoo4lfb>  <span class="cr-body" data-astro-cid-ikoo4lfb>'
          '<b data-astro-cid-ikoo4lfb>CSA Z8000: What The Healthcare Facility Standard Asks Of A Pharmacy</b>'
          '<span data-astro-cid-ikoo4lfb>The Canadian standard health authorities write into their contracts, and what it means for Clean Room design, rooms and air.</span></span> </a>')
    s = sub(s, r'<a class="cr-card" href="' + re.escape(B + '/' + COST) + r'".*?</a>', z8, 'clean rooms: cost guide card -> CSA Z8000 guide', regex=True, flags=re.S)
    return s

BLOG = [('Costs vary widely but typically range from $50 to $200 per square foot, depending on the project scope.',
         'Costs vary widely with the project scope, so get a priced plan for your own unit.'),
        ('Costs typically range between $300-$500 per square foot, depending on design complexity and equipment needs.',
         'Costs depend on design complexity and equipment needs, so get a priced plan for your own unit.'),
        ('healthcare standards such as ADA (Accessibility), HIPAA (patient privacy), and local fire and safety codes.',
         'healthcare standards such as CSA Z8000, accessibility, patient privacy and the building code.')]

# ---------- 4. HVAC, building code ----------
HV = [('"CIVA HVAC and Pass-Through Upgrade", "Pharmacy Hub Negative Air Room" and "Pharmacy HVAC Upgrade"',
       '"Pharmacy Hub Negative Air Room", and CIVA and Pharmacy mechanical upgrades'),
      ('for HVAC by room type', 'for mechanical requirements by room type'),
      ('replacing HVAC', 'replacing mechanical systems'),
      ('Richmond HVAC', 'Richmond mechanical'),
      ('Fraser Health\'s Technical Design Requirements say "Work must align with CSA Z8000, CSA Z317.13, and the BC Building Code"',
       'Fraser Health\'s Technical Design Requirements say work must align with CSA Z8000, CSA Z317.13 and the building code')]
def hvac(s):
    for old, new in HV: s = sub(s, old, new, 'HVAC / BC building code reworded')
    # what is left: plain word swap in text and attribute values (URLs use lower case "hvac", untouched)
    s = sub(s, r'\bHVAC\b', 'mechanical', 'HVAC / BC building code reworded', regex=True)
    s = sub(s, r'\bBC [Bb]uilding [Cc]ode\b', 'building code', 'HVAC / BC building code reworded', regex=True)
    return s

# ---------- 5. brand ----------
def brand(s, path):
    s = sub(s, 'Medico Construction &amp; Design', 'The Medico Group', 'old brand -> The Medico Group')
    s = sub(s, 'Medico Construction & Design', 'The Medico Group', 'old brand -> The Medico Group')
    s = sub(s, '"name":"Medico Construction"', '"name":"The Medico Group"', 'old brand -> The Medico Group')
    s = sub(s, 'Medico Construction articles', 'News from The Medico Group', 'old brand -> The Medico Group')
    s = sub(s, r'>(\s*)Medico Construction(\s*)<', r'>\1The Medico Group\2<', 'old brand -> The Medico Group', regex=True)
    s = sub(s, r'(<(?:title|h1)[^>]*>)Medico Construction(?=[ <|])', r'\1The Medico Group', 'old brand -> The Medico Group', regex=True)
    return s

# ---------- 6. Hearing ----------
def hearing(s):
    s = sub(s, r'<label class="cf-chip" [^>]*> <input type="radio" name="sector" value="Hearing".*?</label>', '', 'Hearing removed', regex=True, flags=re.S)
    s = sub(s, r'<label class="chip" [^>]*><input type="radio" name="ct-sector" value="Hearing".*?</label>', '', 'Hearing removed', regex=True, flags=re.S)
    s = sub(s, r'<option value="Hearing" [^>]*>Hearing</option>', '', 'Hearing removed', regex=True)
    s = sub(s, r'<figure class="cf-shot" data-k="Hearing".*?</figure>', '', 'Hearing removed', regex=True, flags=re.S)
    if 'class="cf-chips"' in s and 'value="Hearing"' not in s:  # 8 chips left: 3 columns leaves a 3/3/2 orphan row, 2 columns gives 4 even rows
        s = sub(s, '.cf-chips[data-astro-cid-kokrr3jq]{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}',
                '.cf-chips[data-astro-cid-kokrr3jq]{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}', 'form chips: 2 even columns')
    m = re.search(r'<li class="pe" id="t-hearing" data-i="(\d+)"', s)
    if m:  # the sticky photo stage pairs div.pm[data-i] with li.pe[data-i]: drop both, renumber both
        s = sub(s, r'<li class="pe" id="t-hearing".*?</li>', '', 'Hearing removed', regex=True, flags=re.S)
        s = sub(s, r'<div class="pm[^"]*" data-i="' + m.group(1) + r'"[^>]*>.*?</span> </div>', '', 'Hearing removed', regex=True, flags=re.S)
        for pat in (r'(<li class="pe" id="t-[\w-]+" data-i=")\d+"', r'(<div class="pm[^"]*" data-i=")\d+"'):
            k = iter(range(100))
            s = sub(s, pat, lambda x: f'{x.group(1)}{next(k)}"', 'sectors: rows and photos numbered in order', regex=True)
    return s

# ---------- 7. small ----------
def small(s):
    s = sub(s, r'(>[^<]*|alt="[^"]*)Pulse Pharmacy', r'\1Pulse Medical Clinic', 'Pulse Pharmacy -> Pulse Medical Clinic', regex=True)
    for old, new in BLOG: s = sub(s, old, new, 'blog: price ranges and US terms out')
    s = sub(s, f'<link rel="stylesheet" href="{B}/dal-fixes.css?v=1">', '', 'dal-fixes.css loaded once')
    return s



# ---------- Dal's 5 Dec checklist, every open point (Sandy 7 Dec 14:26Z) ----------
WALK = [('Reception', 'freya-medical-surrey-2', 'Reception at Freya Medical, Surrey'), ('Waiting Room', 'freya-medical-surrey-4', 'Waiting area at Freya Medical'), ('Exam Room', 'freya-medical-surrey-15', 'Exam room at Freya Medical'), ('Clinical Work Area', 'freya-medical-surrey-12-real', 'Sterilization and clinical work area at Freya Medical'), ('Staff Room', 'freya-medical-surrey-13', 'Staff room at Freya Medical'), ('Hallway', 'freya-medical-surrey-7', 'Hallway to the exam rooms at Freya Medical')]
DENOVO = '<li {c}><span class="pf-logo" {c}><span class="pf-wordmark" role="img" aria-label="De Novo Home Health and Wellness" style="font:700 clamp(.8rem,1.05vw,1.05rem)/1.1 var(--display);letter-spacing:-.01em;text-align:center;color:#16324f">De Novo<br>Home Health</span></span></li>'
def dal_checklist(s, path):
    # 1 no rotating clinic names above the form (Dal 1:56)
    s = sub(s, r'<figcaption data-astro-cid-kokrr3jq>Pictured: [^<]*</figcaption>', '', 'form photo: no clinic names', regex=True)
    # 2 form Pharmacy photo: the stocked Coastal Care aisle, not the half-empty dispensary
    s = sub(s, r'(<figure class="cf-shot[^"]*" data-k="Pharmacy".*?)(<picture.*?</picture>)', lambda m: m.group(1) + repic(m.group(2), 'img/2021/09/Coastal_care_pharmacy_06-1'), 'form Pharmacy photo: stocked aisle', regex=True, flags=re.S)
    # 3 Calgary address showed two unit numbers
    s = sub(s, '#301 14 St NW #309', '#309, 301 14 St NW', 'Calgary address: one unit number')
    # 4 Z8000 gets its own place under Labs & Clean Rooms
    m = re.search(r'<li class (data-astro-cid-\w+)> <a href="' + re.escape(B) + r'/pharmacy-clean-rooms/" data-astro-cid-\w+>Labs &amp; Clean Rooms</a>  </li>', s)
    if m:
        c = m.group(1)
        items = [('pharmacy-clean-rooms/', 'Pharmacy Clean Rooms'), ('pharmacy-clean-rooms/projects/coastal-care-compounding-lab/', 'Compounding Lab'),
                 ('csa-z8000-standard/', 'CSA Z8000'), ('pharmacy-clean-rooms/guides/', 'Clean Room Guides')]
        lab_sub = (f'<li class="has-sub" {c}> <a href="{B}/pharmacy-clean-rooms/" {c}>Labs &amp; Clean Rooms</a> <ul class="sub glass" {c}> '
                   + ''.join(f'<li {c}><a href="{B}/{u}" {c}>{t}</a></li>' for u, t in items) + ' </ul> </li>')
        s = s[:m.start()] + lab_sub + s[m.end():]; count['nav: Labs & Clean Rooms menu with CSA Z8000'] = count.get('nav: Labs & Clean Rooms menu with CSA Z8000', 0) + 1
    s = sub(s, r'(<li (data-astro-cid-\w+)><a href="' + re.escape(B) + r'/pharmacy-clean-rooms/" data-astro-cid-\w+>Labs &amp; Clean Rooms</a></li>)(?!<li[^>]*><a href="[^"]*/csa-z8000)',
            lambda m: m.group(1) + f'<li {m.group(2)}><a href="{B}/csa-z8000-standard/" {m.group(2)}>CSA Z8000</a></li>', 'mobile menu: CSA Z8000', regex=True)
    # 5 copy
    s = sub(s, 'Pharmacy Clean Room Construction For Hospitals And Compounding Pharmacies', 'Pharmacy clean room construction for hospitals and compounding pharmacies', 'clean rooms hub H1: sentence case')
    s = sub(s, 'Clinic Millwork has to be', 'Clinic millwork has to be', 'Millwork copy')
    s = sub(s, 'Hardware is chosen the same way, and coordinate sinks, power and data so the Millwork and the trades meet exactly.', 'Hardware is chosen the same way, and we coordinate sinks, power and data so the millwork and the trades meet exactly.', 'Millwork copy')
    s = sub(s, 'years designing and constructing Medical clinics', 'years designing and constructing healthcare clinics', '15+ years line: healthcare clinics')
    s = sub(s, r'(<b data-astro-cid-\w+>)Dr\. Gupta(</b>)', r'\1Dr. Gupta, Optometrist\2', 'Dr. Gupta: role under the quote', regex=True)
    if path == 'index.html':
        s = walk(s); s = denovo(s)
    return s

def walk(s):
    """Homepage walk-through: Freya Medical (newest) instead of 7 Harvard Place photos (Dal 1:57)."""
    i = s.find('<section class="walk"')
    if i < 0 or 'Harvard-Place' not in s[i:s.find('</section>', i)]: return s
    j = s.find('</section>', i)
    sec = s[i:j]
    sec = re.sub(r'(<header class="wk-head"[^>]*>.*?<p[^>]*>)[^<]*', lambda m: m.group(1) + 'Freya Medical, Surrey, BC. Every room, planned, designed and built by Medico.', sec, count=1, flags=re.S)
    rooms = re.findall(r'<li class="wk-room".*?</li>', sec, re.S)
    new = []
    for li, (card, base, alt) in zip(rooms, WALK):
        li = re.sub(r'<picture.*?</picture>', lambda m: repic(m.group(0), 'img/2026/11/freya/' + base), li, count=1, flags=re.S)
        li = re.sub(r'alt="[^"]*"', f'alt="{alt}"', li, count=1)
        li = re.sub(r'(<p class="wk-card"[^>]*>)[^<]*', lambda m: m.group(1) + card, li, count=1)
        new.append(li)
    a = sec.find(rooms[0]); b = sec.find(rooms[-1]) + len(rooms[-1])
    sec = sec[:a] + ''.join(new) + sec[b:]
    sec = re.sub(r'(<a class="wk-all" href=")[^"]*harvard-place-medical-clinic/("[^>]*>)See every photo of Harvard Place', lambda m: m.group(1) + f'{B}/portfolio-2/freya-medical-surrey-bc/' + m.group(2) + 'See every photo of Freya Medical', sec)
    count['homepage walk-through: Freya, not Harvard'] = 1
    return s[:i] + sec + s[j:]

def denovo(s):
    """Client logos: De Novo Home Health and Wellness (Dal 1:55). No logo file exists, so it is set in type like a wordmark."""
    if 'De Novo' in s: return s
    m = re.search(r'<li (data-astro-cid-\w+)><span class="pf-logo" data-astro-cid-\w+><img src="[^"]*pharmachoice.svg"[^>]*></span></li>', s)
    if not m: return s
    c = m.group(1)
    count['client logos: De Novo added'] = 1
    return s[:m.end()] + DENOVO.format(c=c) + s[m.end():]

# ---------- re-audit 7 Dec (independent thread) ----------
def _close_div(s, i):
    d = 0
    for m in re.finditer(r'<div\b|</div>', s[i:]):
        d += 1 if m.group(0) == '<div' else -1
        if d == 0: return i + m.end()

def projects(s):
    """Projects page: newest first as built; the compounding lab card moves up to 4th, next to the newest builds (Dal: "a big one")."""
    st = [m.start() for m in re.finditer(r'<div class="pg-it"', s)]
    if not st: return s
    items = [s[x:_close_div(s, x)] for x in st]
    end = st[-1] + len(items[-1])
    lab = [t for t in items if '/coastal-care-compounding-lab/' in t[:900]]
    if not lab or items.index(lab[0]) == 3: return s
    rest = [t for t in items if t is not lab[0]]
    order = rest[:3] + lab + rest[3:]
    k = iter(range(1000))
    new = ' '.join(re.sub(r'--o:\d+', lambda m: f'--o:{next(k)}', t, count=1) for t in order)
    t = s[:st[0]] + new + s[end:]
    if t != s: count["Projects page: lab card 4th"] = 1
    return t

def testimonials_page(s):
    """Drop the "competitive quote" testimonial (old brand + banned price language) and its index entry."""
    m = re.search(r'<section id="(q\d+)" class="tm-q[^"]*" aria-label="[^"]*"(?:(?!</section>).)*>competitive </span>.*?</section>', s, re.S)
    if not m: return s
    s = s[:m.start()] + s[m.end():]
    s = re.sub(r'<li [^>]*><a href="#' + m.group(1) + r'".*?</li>', '', s, count=1, flags=re.S)
    count['testimonials: competitive-quote testimonial removed'] = 1
    return s

def offer_words(s):
    for old, new in [('Book A Free Discovery Call To Learn How We Can Help You “outrun” Your Competition.', 'Book A Discovery Call And See How We Help You Outrun Your Competition.'),
                     ('Get A Taste Of How We Can Help, Book A Discovery Call', 'Book A Discovery Call'),
                     ('Book A Free Discovery Call', 'Book A Discovery Call'),
                     ('>See The Price<', '>See The Offer<')]:
        s = sub(s, old, new, 'free / price buttons reworded')
    s = sub(s, r'<li><a href="' + re.escape(B + '/' + COST) + r'">[^<]*</a></li>\s?', '', 'clean rooms: links to the cost guide removed', regex=True)
    return s

def llms(t):
    """llms.txt / llms-full.txt: the same rules as the pages (they are what AI search reads)."""
    out = []; lines = t.split('\n'); i = 0
    bad_quote = re.compile(r'Opria Group|Crescent Health|competitive quote|dirt floors to a finished optometry')
    while i < len(lines):
        L = lines[i]
        if bad_quote.search(L):
            i += 2 if i + 1 < len(lines) and lines[i + 1].startswith('Dr.') else 1; continue
        if L.strip() in ('Dr. PG', 'Dr. NN', '- Hearing') or 'hearing facilities' in L or 'NEEDS ARE HEARD' in L: i += 1; continue
        if re.match(r'(## |- \[)', L) and re.search(r'CüR|Crescent|Preston', L):  # closed clinics (Dal 5 Dec)
            i += 1
            if L.startswith('## '):
                while i < len(lines) and not lines[i].startswith('## '): i += 1
            continue
        if re.match(r'URL: .*/(crescent-health-clinic|cur-laser|preston)', L):  # entry without its own heading
            i += 1
            while i < len(lines) and not lines[i].startswith('## '): i += 1
            continue
        if L.startswith('- [Pulse Pharmacy, Surrey') or L.startswith('## Pulse Pharmacy, Surrey'):  # same clinic as Pulse Medical Clinic; the Projects grid lists it once
            i += 1
            if L.startswith('## '):
                while i < len(lines) and not lines[i].startswith('## '): i += 1
            continue
        if L.strip() == '#### HEARING': i += 3; continue
        if L.strip() == '### Hearing': i += 2; continue
        out.append(L); i += 1
    t = '\n'.join(out).replace('Dr. JP', 'Dr. Petreman, Origins Optometry')
    for old, new in [('Medico Construction & Design', 'The Medico Group'), ('Medico Construction and Design', 'The Medico Group'),
                     ('The Medico Group ,', 'The Medico Group,'), ('Medico Construction', 'The Medico Group'), ('Medico construction', 'The Medico Group'),
                     ('for a free, no-obligation consultation', 'for a consultation'), ('- Free consultation.', '- Consultation.'), ('book a free consultation', 'book a consultation'), ('for a free consultation', 'for a consultation'), ('for free consultation', 'for a consultation'),
                     ('Get A Taste Of How We Can Help, Book A Free Discovery Call To Learn How We Can Help You “outrun” Your Competition.', 'Book A Discovery Call And See How We Help You Outrun Your Competition.'),
                     ('BC Building Code', 'building code')] + BLOG:
        t = t.replace(old, new)
    t = re.sub(r'\bHVAC\b', 'mechanical', t)
    m = re.search(r'## Completed projects \(\d+\)\n(.*?)(?=\n## |\Z)', t, re.S)
    if m:  # the count must match the list (and the Projects grid)
        n = sum(1 for x in m.group(1).split('\n') if x.startswith('- ['))
        t = t[:m.start()] + f'## Completed projects ({n})\n' + m.group(1) + t[m.end():]
    return t

SECT = {'t-medical': 0, 't-dental': 1, 't-veterinary': 2, 't-optometry': 3, 't-pharmacy': 4, 't-physiotherapy': 5}
def sectors(s):
    """Sectors page: each matching row shows Dal's clinic, rows in his order; stage photos stay paired."""
    lis = list(re.finditer(r'<li class="pe" id="(t-[\w-]+)" data-i="(\d+)".*?</li>', s, re.S))
    pms = {m.group(1): m for m in re.finditer(r'<div class="pm[^"]*" data-i="(\d+)"[^>]*>.*?</span> </div>', s, re.S)}
    if not lis or len(lis) != len(pms): return s
    rows = []
    for m in lis:
        li, pm = m.group(0), pms[m.group(2)].group(0)
        k = SECT.get(m.group(1))
        if k is not None:
            cat, clinic, place, photo = SIX[k][:4]
            li = re.sub(r'<picture.*?</picture>', lambda x: repic(x.group(0), photo), li, count=1, flags=re.S)
            li = re.sub(r'alt="[^"]*"', f'alt="{clinic}, finished interior"', li, count=1)
            li = re.sub(r'(<span class="pe-cap"[^>]*>)[^<]*', lambda x: x.group(1) + f'{clinic}, {place}', li, count=1)
            pm = re.sub(r'<picture.*?</picture>', lambda x: repic(x.group(0), photo), pm, count=1, flags=re.S)
            pm = re.sub(r'(<span class="pl-tag"[^>]*>)[^<]*', lambda x: x.group(1) + f'{clinic}, {place}', pm, count=1)
        rows.append((SECT.get(m.group(1), 100 + len(rows)), li, pm))
    rows.sort(key=lambda r: r[0])
    new_li, new_pm = [], []
    for n, (_, li, pm) in enumerate(rows):
        new_li.append(re.sub(r'data-i="\d+"', f'data-i="{n}"', li, count=1))
        pm = re.sub(r'<div class="pm[^"]*" data-i="\d+"', f'<div class="pm{" on" if n == 0 else ""}" data-i="{n}"', pm, count=1)
        new_pm.append(pm)
    # rebuild: pm block then li block (each contiguous in the page)
    pm_ms = sorted(pms.values(), key=lambda m: m.start())
    t = s[:pm_ms[0].start()] + ''.join(new_pm) + s[pm_ms[-1].end():]
    lis = list(re.finditer(r'<li class="pe" id="(t-[\w-]+)" data-i="(\d+)".*?</li>', t, re.S))
    t = t[:lis[0].start()] + ''.join(new_li) + t[lis[-1].end():]
    t = re.sub(r'(aria-labelledby="pi-h" style="--n:)\d+', lambda x: x.group(1) + str(len(rows)), t, count=1)
    if t != s: count["Sectors page: Dal's six in their rows"] = 1
    return t

REDIRECT = (f'<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex"><title>Moved</title>'
            f'<link rel="canonical" href="{HUB}"><meta http-equiv="refresh" content="0; url={HUB}"><a href="{HUB}">Moved here</a>')

LAB = 'pharmacy-clean-rooms/projects/coastal-care-compounding-lab/index.html'  # owned by the compounding lab thread
for path in sorted(glob.glob('**/*.html', recursive=True)):
    if path.startswith(('_', 'node_modules')): continue
    if path == COST + 'index.html':
        with open(path, encoding='utf-8') as f: s = f.read()
        if s != REDIRECT:
            with open(path, 'w', encoding='utf-8') as f: f.write(REDIRECT)
            count['cost guide -> clean rooms hub'] = 1
        continue
    with open(path, encoding='utf-8') as f: s0 = f.read()
    s = s0
    s = hearing(s); s = small(s); s = brand(s, path); s = quote(s)
    if path != LAB:
        if path.startswith('pharmacy-clean-rooms/'): s = cleanrooms(s, path)
        s = hvac(s)
    if path == 'index.html': s = find_a_clinic(s); s = rooms(s)
    if path == LAB: s = sub(s, 'lab.css?v=1"', 'lab.css?v=3"', 'lab page: css version')
    if 'tn-card' in s: s = collage(s)
    if path == 'index.html':  # Dal 5 Dec: Smile Plus front desk out of every home photo -> Chilliwack Dental exam room
        s = sub(s, r'<picture(?:(?!</picture>).)*WhatsApp-Image-2026-03-01-at-01\.06\.21-1.*?</picture>',
                lambda m: repic(m.group(0), 'img/2021/09/sd_3'), 'home: Smile Plus front desk thumbs out', regex=True, flags=re.S)
    if path == 'marketing/index.html': s = marketing(s)
    if path == 'telehealth-equipment-integration/index.html': s = telehealth(s)
    if path == 'portfolio/index.html': s = projects(s)  # newest first kept (Sandy 7 Dec 13:43Z); only the lab card moves up
    s = dal_checklist(s, path)
    if path == 'sectors/index.html': s = sectors(s)
    if path == 'testimonials/index.html': s = testimonials_page(s)
    s = offer_words(s)
    # Dal 5 Dec: the Meadowcure coffee-bar shot (3-1) never stands for a pharmacy; use its pharmacy counter (8-1).
    # Meadowcure's own project page keeps its full gallery.
    if path != 'portfolio-2/meadowcure-pharmacy-coffee-victoria-bc/index.html' and '/img/2026/02/Meadowcure-3-1-' in s:
        s = s.replace('/img/2026/02/Meadowcure-3-1-', '/img/2026/02/Meadowcure-8-1-'); count['Meadowcure coffee shot -> pharmacy counter'] = count.get('Meadowcure coffee shot -> pharmacy counter', 0) + 1
    if s != s0:
        with open(path, 'w', encoding='utf-8') as f: f.write(s)

for path in ('llms.txt', 'llms-full.txt'):
    if not os.path.exists(path): continue
    with open(path, encoding='utf-8') as f: t0 = f.read()
    t = llms(t0)
    if t != t0:
        with open(path, 'w', encoding='utf-8') as f: f.write(t)
        count['llms files: same rules as the pages'] = count.get('llms files: same rules as the pages', 0) + 1

for k, v in sorted(count.items()): print(f'{v:4}  {k}')
print('no changes' if not count else '')
