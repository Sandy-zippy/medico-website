"""Alignment audit fixes (Sandy 9 Dec 17:20Z): footer columns, edge alignment, counts. Idempotent. Run LAST."""
import re, glob, os
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
B = '/medico-website/'
LINK = '<link rel="stylesheet" href="/medico-website/align-fixes.css?v=2">'
def ul(items):
    return '<ul>' + ''.join('<li><a href="%s%s">%s</a></li>' % (B, h, t) for t, h in items) + '</ul>'
NAV = ('<nav class="ft-nav ft-nav3" aria-label="Footer">'
       '<div><p class="ft-h">Services</p>' + ul([('Construction', 'construction/'), ('Design', 'design/'), ('Labs &amp; Clean Rooms', 'pharmacy-clean-rooms/'),
            ('Millwork', 'millwork/'), ('Marketing', 'marketing/'), ('Maintenance', 'maintenance/'), ('Telehealth', 'telehealth-equipment-integration/')]) + '</div>'
       '<div><p class="ft-h">Clinics we build</p>' + ul([('Medical Clinics', 'medical-clinic/'), ('Dental Clinics', 'dental-clinic/'), ('Optometry Clinics', 'optometry-clinic/'),
            ('Pharmacies', 'pharmacy-clinic/'), ('Veterinary Clinics', 'veterinary-clinic-construction/')]) + '</div>'
       '<div><p class="ft-h">Company</p>' + ul([('About Us', 'about-us/'), ('Our Services', 'services/'), ('Our Projects', 'portfolio/'), ('Testimonials', 'testimonials/'),
            ('Blog', 'blog/'), ('Contact Us', 'contact-us/')]) + '</div></nav>')
n = 0
for f in glob.glob(os.path.join(R, '**/index.html'), recursive=True):
    rel = os.path.relpath(f, R)
    if rel.startswith(('_', 'node_modules')): continue
    s = open(f).read(); t = s
    t = re.sub(r'<nav class="ft-nav[^"]*" aria-label="Footer"[^>]*>.*?</nav>', NAV, t, flags=re.S)
    if '<footer' in t and 'align-fixes.css' not in t:
        t = t.replace('</head>', LINK + '</head>', 1)
    t = re.sub(r'(<h2 id="sx-set-h"[^>]*>[^<]*</h2>) <p[^>]*>(?:All )?\d+(?: of \d+)?, sheet by sheet\.</p>', r'\1', t)
    t = re.sub(r'(drawn at its real floor area in sq ft\.) \d+ more ha(?:ve|s) no published size\.', r'\1', t)
    if t != s:
        open(f, 'w').write(t); n += 1
print('pages updated', n)
