"""Sandy 9 Dec 9:18 PM IST header: bring back Our Services (Millwork, Marketing, Maintenance, Telehealth)
and Our Projects (the project pages, with each clinic type's project list). Contact Us stays the one button.
Rewrites the desktop menu, the phone menu and the footer service list on every page. Idempotent; runs LAST."""
import pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[2]
B = '/medico-website'
PC = B + '/portfolio-category/'

MENU = [
    ('Construction', B + '/construction/', []),
    ('Design', B + '/design/', []),
    ('Labs &amp; Clean Rooms', B + '/pharmacy-clean-rooms/', [
        ('Compounding Lab', B + '/pharmacy-clean-rooms/projects/coastal-care-compounding-lab/'),
        ('CSA Z8000', B + '/csa-z8000-standard/'),
        ('Clean Room Guides', B + '/pharmacy-clean-rooms/guides/')]),
    ('Our Services', B + '/services/', [
        ('Millwork', B + '/millwork/'),
        ('Marketing', B + '/marketing/'),
        ('Maintenance', B + '/maintenance/'),
        ('Telehealth', B + '/telehealth-equipment-integration/')]),
    ('Our Projects', B + '/portfolio/', [
        ('All Projects', B + '/portfolio/'),
        ('Medical Clinics', PC + 'medical-clinic/'),
        ('Dental Clinics', PC + 'dental-clinic/'),
        ('Optometry Clinics', PC + 'optometry-clinic/'),
        ('Pharmacies', PC + 'pharmacy/'),
        ('Veterinary Clinics', PC + 'veterinary/')]),
    ('About', B + '/about-us/', []),
]


def desktop(cid):
    out = []
    for name, href, sub in MENU:
        if sub:
            items = ''.join(f'<li {cid}><a href="{h}" {cid}>{t}</a></li>' for t, h in sub)
            out.append(f'<li class="has-sub" {cid}> <a href="{href}" {cid}>{name}</a> <ul class="sub glass" {cid}> {items} </ul> </li>')
        else:
            out.append(f'<li class {cid}> <a href="{href}" {cid}>{name}</a> </li>')
    return f'<ul {cid}> ' + ''.join(out) + ' </ul>'


def phone(cid):
    out = []
    for name, href, sub in MENU:
        subs = ''.join(f'<a href="{h}" {cid}>{t}</a>' for t, h in sub if h != href)
        out.append(f'<li {cid}><a class="sh-top" href="{href}" {cid}>{name}</a>' + (f'<span class="sh-sub" {cid}>{subs}</span>' if subs else '') + '</li>')
    return f'<ul class="sh-main" {cid}>' + ''.join(out) + '</ul>'


n = 0
for f in ROOT.rglob('*.html'):
    if '_tools' in f.parts or 'node_modules' in f.parts or '.git' in f.parts:
        continue
    s = o = f.read_text(errors='ignore')
    m = re.search(r'<nav aria-label="Main" class="nav-links" (data-astro-cid-[a-z0-9]+)>', s)
    if not m:
        continue
    cid = m.group(1)
    i = s.index('<ul', m.end())
    depth, k = 0, i
    for t in re.finditer(r'<ul\b|</ul>', s[i:]):
        depth += 1 if t.group(0) == '<ul' else -1
        if depth == 0:
            k = i + t.end(); break
    s = s[:i] + desktop(cid) + s[k:]
    s = re.sub(r'<ul class="sh-main"[^>]*>.*?</ul>(?=\s*<div class="sh-cta")', phone(cid), s, count=1, flags=re.S)
    # footer services: add Millwork back, keep the 6-item grid (Construction, Design, Labs, Millwork, Marketing, Maintenance)
    s = re.sub(r'<li[^>]*class="ft-svc-all"[^>]*><a href="' + B + r'/services/"[^>]*>All Services</a></li>', '', s)
    if f'href="{B}/millwork/"' not in s.split('class="ft-svc"', 1)[-1][:2000]:
        s = re.sub(r'(<ul class="ft-svc"[^>]*>(?:(?!</ul>).)*?Labs &amp; Clean Rooms</a></li>)',
                   lambda k: k.group(1) + f'<li {cid.replace("dmqpwcec", "sz7xmlte")}><a href="{B}/millwork/" {cid.replace("dmqpwcec", "sz7xmlte")}>Millwork</a></li>', s, count=1, flags=re.S)
    if s != o:
        f.write_text(s)
        n += 1
print('header updated on', n, 'pages')
