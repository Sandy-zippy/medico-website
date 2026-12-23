"""Dal's 23 Dec 2026 call notes: text + structure changes. Run from repo root. Idempotent-ish: asserts each edit hits."""
import re, glob, os, sys
C = ' data-astro-cid-dmqpwcec'
done = []
def rw(path, fn):
    t = open(path, encoding='utf-8').read(); n = fn(t)
    if n != t: open(path, 'w', encoding='utf-8').write(n)
    return n != t
def rep(t, a, b, cnt=None, path=''):
    k = t.count(a)
    if k == 0 or (cnt is not None and k != cnt):
        sys.exit(f'FAIL {path}: {a[:70]!r} found {k}')
    return t.replace(a, b)

# 1. Site-wide nav, mobile sheet, footer
NAV_CSA_SUB = f'<li{C}><a href="/csa-z8000-standard/"{C}>CSA Z8000</a></li>'
NAV_MAINT = f'<li{C}><a href="/maintenance/"{C}>Maintenance</a></li>'
SH_CSA_SUB = f'<a href="/csa-z8000-standard/"{C}>CSA Z8000</a>'
SH_MAINT = f'<a href="/maintenance/"{C}>Maintenance</a>'
FT_MAINT = '<li><a href="/maintenance/">Maintenance</a></li>'
LABS_LI = f'<li class="has-sub"{C}> <a href="/pharmacy-clean-rooms/"{C}>Labs &amp; Clean Rooms</a>'
NEW_TOP = f'<li class{C}> <a href="/csa-z8000-standard/"{C}>CSA Z8000</a> </li>'
SH_LABS = f'<a class="sh-top" href="/pharmacy-clean-rooms/"{C}>Labs &amp; Clean Rooms</a>'
SH_NEW = f'<li{C}><a class="sh-top" href="/csa-z8000-standard/"{C}>CSA Z8000</a></li>'
nfiles = 0
for p in glob.glob('**/*.html', recursive=True):
    if p.startswith('_tools'): continue
    def f(t):
        if LABS_LI in t and NEW_TOP not in t:
            t = t.replace(NAV_CSA_SUB, '', 1)
            i = t.find(LABS_LI); j = t.find('</ul> </li>', i) + len('</ul> </li>')
            t = t[:j] + NEW_TOP + t[j:]
        t = t.replace(NAV_MAINT, '')
        if SH_LABS in t and SH_NEW not in t:
            i = t.find(SH_LABS); i2 = t.find(SH_CSA_SUB, i)
            if i2 > 0 and i2 - i < 600: t = t[:i2] + t[i2 + len(SH_CSA_SUB):]
            j = t.find('</span></li>', i) + len('</span></li>')
            t = t[:j] + SH_NEW + t[j:]
        t = t.replace(SH_MAINT, '')
        t = t.replace(FT_MAINT, '<li><a href="/csa-z8000-standard/">CSA Z8000</a></li>')
        return t
    if rw(p, f): nfiles += 1
done.append(f'nav/footer in {nfiles} files')

# 2. Home
def home(t):
    if 'we’ve built.' in t: return t
    t = rep(t, '>we built.</span>', '>we’ve built.</span>', 1, 'home')
    t = rep(t, 'Pictured: Med Spa treatment room, West Vancouver', 'Pictured: Med Spa Treatment Room, West Vancouver', path='home')
    return t
rw('index.html', home)

# 3. Construction (pages carry astro-cid attributes, so edit text runs, not tags)
def con(t):
    P = 'construction'
    for a in ['Plumbing and electrical','Mechanical and ceilings','Flooring and finishes','Final occupancy','Drywall, flooring and finishes','Inspections and final occupancy']:
        b = ' '.join(w if w == 'and' else w[0].upper() + w[1:] for w in a.split(' '))
        t = t.replace('>' + a + '<', '>' + b + '<')
    t = t.replace('>Demolition and build-out<', '>Demolition and Build-out<')
    for a, b in [('Framing, plumbing, electrical, mechanical, ceilings, flooring and finishes.<', 'Framing, Mechanical, Ceilings, Drywall, Flooring and Finishes.<'),
                 ('Trades are coordinated early to avoid change orders and schedule delays.<', 'Every trade hired, coordinated and managed by us.<'),
                 ('You get one schedule and one budget to track, start to finish.',
                  'We hire and manage every trade on site, so you never chase a plumber or an electrician yourself, and every sub-trade we use is accredited. You get one schedule and one budget to track, start to finish.')]:
        if b not in t: t = rep(t, a, b, path=P)
    t = re.sub(r'(<b[^>]*>)Sub-trade management(</b><span[^>]*>)We hire and manage every trade on site\.(</span></li>)', r'\1Construction management\2Every trade hired and managed by us.\3', t)
    t = re.sub(r'<details class="sc-item"[^>]*>\s*<summary[^>]*>\s*<span class="sc-t"[^>]*>\s*<b[^>]*>Sub-trade management</b>.*?</details>', '', t, flags=re.S)
    t = re.sub(r'<p class="sc-after"[^>]*>After handover, the same team stays on for <a class="link" href="/maintenance/"[^>]*>maintenance</a>\.</p>', '', t)
    for bad in ['Sub-trade management', 'href="/maintenance/"']:
        if bad in t: sys.exit('FAIL construction left: ' + bad)
    return t
rw('construction/index.html', con)

# 4. Design: building permits + college approvals, CSA Z8000 off this page
def des(t):
    P = 'design'
    for a in ['Space planning', 'Architectural design', 'Interior design']:
        t = t.replace('<li>' + a + '<i', '<li>' + a.split()[0] + ' ' + a.split()[1].capitalize() + '<i')
    t = t.replace('<li>Walk-through<i', '<li>Virtual Walk-through<i')
    t = t.replace('>Permits<', '>Permits and College Approvals<')
    t = t.replace('>Permit drawings<', '>Building permit drawings<')
    t = t.replace('>Permits and CSA Z8000<', '>Building Permits and College Approvals<')
    t = t.replace('>CSA Z8000</b>', '>College approvals</b>')
    for a, b in [('at the permits and csa z8000 stage of design', 'at the permits and college approvals stage of design'),
                 ('Permit drawings, approvals and tender drawings, to the national standard.', 'Permit drawings, city approval and tender drawings, then your college’s sign-off.'),
                 ('BC’s College of Physicians and Surgeons points new procedure clinics to CSA Z8000, the Canadian standard for healthcare buildings. We design every clinic with it open on the desk.',
                  'BC’s College of Physicians and Surgeons reviews a new procedure clinic before construction starts. We plan the drawings around that review, and around your own college’s sign-off, from day one.'),
                 ('Structural, mechanical and electrical, then permits and approvals, to the CSA Z8000 standard.', 'Structural, mechanical and electrical, then building permits and college approvals.'),
                 ('Clinics are designed to CSA Z8000, the Canadian standard for healthcare facilities. Read our ', 'Every college sets its own rules for the rooms it approves. We draw them in from the first plan and get the clinic ready for the college’s inspection, so you open on time. Also see '),
                 ('>CSA Z8000 guide<', '>how we build to CSA Z8000<'),
                 ('permit drawings and a 3D walk-through, to the CSA Z8000 standard.', 'permit drawings, college approvals and a 3D walk-through.')]:
        if b not in t: t = rep(t, a, b, path=P)
    t = t.replace('The Canadian standard for healthcare facilities.<', 'Ready for your college’s sign-off.<')
    t = t.replace('Space planning, architecture, interiors, engineering and permit drawings, to CSA Z8000.', 'Space planning, architecture, interiors, engineering, building permits and college approvals.')
    return t
rw('design/index.html', des)
# services card text mentions CSA for design
def svc(t):
    if 'href="/maintenance/"' not in t: return t
    t = rep(t, 'Space planning, architecture, interiors, engineering and permit drawings, to CSA Z8000.', 'Space planning, architecture, interiors, engineering, building permits and college approvals.', path='services')
    i = t.find('<li><a class="svx-c" href="/maintenance/">'); j = t.find('</li>', i) + 5
    if i < 0: sys.exit('FAIL svc maint card')
    card = ('<li><a class="svx-c" href="/csa-z8000-standard/"><picture><source type="image/avif" srcset="/img/2026/11/vida/vida-medical-clinic-vancouver-8-480.avif 480w, /img/2026/11/vida/vida-medical-clinic-vancouver-8-960.avif 960w" sizes="(min-width: 1100px) 30vw, (min-width: 700px) 45vw, 92vw"><img src="/img/2026/11/vida/vida-medical-clinic-vancouver-8-1440.jpg" alt="Finished exam room with hand-hygiene sink and casework at Vida Medical Clinic, Vancouver" width="1440" height="972" loading="lazy" decoding="async"></picture>'
            '<span class="svx-n">CSA Z8000 <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M5 12l14 0"/><path d="M13 18l6 -6"/><path d="M13 6l6 6"/></svg></span>'
            '<b class="svx-h">Built to the Canadian healthcare standard.</b><span class="svx-l">Infection control, privacy, air and water, planned in from the first drawing.</span></a></li>')
    t = t[:i] + card + t[j:]
    t = t.replace('then the millwork, the labs, the rooms for video visits, the upkeep and the patients.', 'then the millwork, the labs, the rooms for video visits and the patients.')
    return t
rw('services/index.html', svc)

# 5. Labs: not only Pharmacies; lab-type form options
def labs_home(t):
    if 'licensed cannabis' in t: return t
    return rep(t, 'Sterile, hazardous and non-sterile compounding rooms for hospital and private Pharmacies in BC and Alberta.',
               'Sterile, hazardous and non-sterile rooms for Pharmacies, hospitals, healthcare labs and licensed cannabis producers in BC and Alberta.', path='labs')
rw('pharmacy-clean-rooms/index.html', labs_home)
def lab_form(t):
    m0 = re.search(r'<div class="cf-chips"[^>]*>', t)
    if not m0 or '"Healthcare Lab"' in t: return t
    i = m0.start(); open_tag = m0.group(0)
    j = t.find('</div>', i)
    block = t[i:j]
    labels = re.findall(r'<label class="cf-chip"[^>]*>.*?</label>', block, re.S)
    by = {re.search(r'value="([^"]+)"', l).group(1): l for l in labels}
    def mk(src, val, ico=None, checked=False):
        l = by[src]
        l = re.sub(r'value="[^"]+"( checked)?', f'value="{val}"' + (' checked' if checked else ''), l)
        l = re.sub(r'(<span[^>]*>)[^<]*(</span>)', lambda m: m.group(1) + val + m.group(2), l)
        if ico: l = re.sub(r'<svg.*?</svg>', ico, l, flags=re.S)
        return l
    svg = lambda paths: ('<svg xmlns="http://www.w3.org/2000/svg" width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false" class="ico">' + paths + '</svg>')
    HOSP = svg('<path d="M3 21l18 0"/><path d="M5 21v-14l7 -4l7 4v14"/><path d="M10 13h4"/><path d="M12 11v4"/><path d="M10 21v-3h4v3"/>')
    FLASK = svg('<path d="M9 3l6 0"/><path d="M10 9l4 0"/><path d="M10 3v6l-4 11a.7 .7 0 0 0 .5 1h11a.7 .7 0 0 0 .5 -1l-4 -11v-6"/>')
    DOTS = svg('<path d="M5 12m-1 0a1 1 0 1 0 2 0a1 1 0 1 0 -2 0"/><path d="M12 12m-1 0a1 1 0 1 0 2 0a1 1 0 1 0 -2 0"/><path d="M19 12m-1 0a1 1 0 1 0 2 0a1 1 0 1 0 -2 0"/>')
    new = [mk('Pharmacy', 'Pharmacy', checked=True), mk('Medical', 'Hospital', HOSP), mk('Medical', 'Healthcare Lab', FLASK),
           mk('Naturopathy', 'Cannabis'), mk('Medical', 'Clinic'), mk('Dental', 'Other', DOTS)]
    return t[:i] + open_tag + ' '.join(new) + t[j:]
nl = 0
for p in glob.glob('pharmacy-clean-rooms/**/index.html', recursive=True):
    if rw(p, lab_form): nl += 1
done.append(f'lab form options on {nl} pages')
def cc(t):
    if 'or a Clean Room?' in t: return t
    t = rep(t, 'Planning a Compounding Lab?', 'Planning a Compounding Lab or a Clean Room?', path='cclab')
    t = rep(t, 'Tell us about your space and the compounding you plan to do. We will walk you through what it takes, from design to certification.',
            'They are not only for Pharmacies: hospitals, healthcare labs and licensed cannabis producers need them too. Tell us about your space and what you plan to make. We will walk you through it, from design to certification.', path='cclab')
    return t
rw('pharmacy-clean-rooms/projects/coastal-care-compounding-lab/index.html', cc)

# 6. CSA Z8000: specialist clinic keywords
def csa(t):
    q = 'Which clinics does it cover?'
    if q in t: return t
    i = t.find('>Does it apply to a small clinic?</b>'); s = t.rfind('<details', 0, i); e = t.find('</details>', i) + 10
    item = t[s:e]
    body = ('Every kind of healthcare space, from a family practice to a hospital. That includes the specialist clinics: hair transplant, chronic pain, '
            'fertility and IVF, endoscopy, infusion and dialysis, diagnostic imaging with MRI and CT, urgent care, day procedures under local anesthesia, '
            'outpatient surgical centres and surgical suites. The rules change with what happens in each room, so we start from the procedures you plan to do.')
    new = re.sub(r'(<b[^>]*>)[^<]*(</b><span[^>]*>)[^<]*(</span>)', lambda m: m.group(1) + q + m.group(2) + 'Specialist clinics too.' + m.group(3), item, 1)
    new = re.sub(r'(<div class="sc-body"[^>]*>\s*<p[^>]*>).*?(</p>)', lambda m: m.group(1) + body + m.group(2), new, 1, flags=re.S)
    t = t[:e] + new + t[e:]
    t = rep(t, '{"@type":"Question","name":"Is a Pharmacy covered?"', '{"@type":"Question","name":"' + q + '","acceptedAnswer":{"@type":"Answer","text":"' + body + '"}},{"@type":"Question","name":"Is a Pharmacy covered?"', path='csa')
    return t
rw('csa-z8000-standard/index.html', csa)

# 7. Maintenance: off the site until Dal confirms (page kept, hidden from search)
def mnt(t):
    if 'name="robots" content="noindex' in t: return t
    return t.replace('<head>', '<head><meta name="robots" content="noindex, nofollow">', 1)
rw('maintenance/index.html', mnt)
if os.path.exists('sitemap.xml'):
    rw('sitemap.xml', lambda t: re.sub(r'<url><loc>[^<]*/maintenance/</loc>.*?</url>', '', t, flags=re.S))
print('\n'.join(done)); print('OK')
