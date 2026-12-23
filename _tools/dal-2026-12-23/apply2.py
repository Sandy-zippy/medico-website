"""Dal 23 Dec, round 2: Mechanical stage without ceilings; Title Case on item titles of the service pages."""
import re, glob, sys, html as H
def rw(p, fn):
    t = open(p, encoding='utf-8').read(); n = fn(t)
    if n != t: open(p, 'w', encoding='utf-8').write(n); return True
    return False
def con(t):
    t = t.replace('>Mechanical and Ceilings<', '>Mechanical<')
    t = t.replace('Heating, cooling and fresh air, then the ceiling closes under it.', 'Heating, cooling and fresh air to every room.')
    t = t.replace('at the mechanical and ceilings stage', 'at the mechanical stage')
    t = re.sub(r'<li class="sv-lab"[^>]*><b[^>]*>Ceilings</b><span[^>]*>T-bar grid, tiles and lighting\.</span></li>', '', t)
    t = t.replace('Framing, Mechanical, Ceilings, Drywall, Flooring and Finishes.', 'Framing, Plumbing, Electrical, Mechanical, Drywall, Flooring and Finishes.')
    t = t.replace('Then framing, plumbing, electrical, mechanical, ceilings, flooring and finishes,', 'Then framing, plumbing, electrical, mechanical, drywall, flooring and finishes,')
    if re.search(r'>[^<]*Ceilings?[^<]*<', t): sys.exit('ceiling left on construction')
    return t
rw('construction/index.html', con)

SMALL = {'and','or','of','the','a','an','to','in','on','for','at','by','with','from','vs','per','into','as'}
KEEP = {'ISO','HEPA','CSA','NAPRA','USP','CCDC','IVF','MRI','CT','BC','AB','HVAC','UV','PPE','IT','3D','Z8000','Pa'}
def tc(s):
    words = s.split(' ')
    out = []
    for i, w in enumerate(words):
        if w in KEEP or not w: out.append(w); continue
        lw = w.lower()
        if 0 < i < len(words) - 1 and lw in SMALL: out.append(w); continue
        out.append('-'.join(p[:1].upper() + p[1:] if p else p for p in w.split('-')))
    return ' '.join(out)
PAGES = ['construction/index.html','design/index.html','csa-z8000-standard/index.html','millwork/index.html',
         'telehealth-equipment-integration/index.html'] + [p for p in glob.glob('pharmacy-clean-rooms/**/index.html', recursive=True)]
TAG = re.compile(r'(<(h3|h4|b|strong|summary)\b[^>]*>)([^<>]{2,60})(</\2>)')
changed = []
for p in PAGES:
    def f(t):
        head = t.find('</header>'); foot = t.rfind('<footer')
        body = t[head:foot] if head > 0 and foot > 0 else t
        def r(m):
            s = H.unescape(m.group(3)).strip()
            if s.endswith(('.', '?', '!', ':')) or len(s.split()) > 7 or s.lower().startswith(('comments or', 'name', 'phone', 'email')): return m.group(0)
            if s.lower() in SMALL or s[:1].isdigit() or '’' in s or "'" in s: return m.group(0)
            n = tc(s)
            if n == s: return m.group(0)
            changed.append((p.split('/')[-2], s, n))
            return m.group(1) + H.escape(n, quote=False) + m.group(4)
        nb = TAG.sub(r, body)
        return t.replace(body, nb) if nb != body else t
    rw(p, f)
seen = set()
for c in changed:
    if c[1:] not in seen: seen.add(c[1:]); print(c[0], '|', c[1], '->', c[2])
print(len(changed))

# stage tabs and stage headings of the 3D tours
for p in PAGES:
    def g(t):
        t = re.sub(r'(<li data-astro-cid-\w+>)([A-Za-z][^<>]{1,40})(<i )', lambda m: m.group(1) + tc(m.group(2)) + m.group(3), t)
        t = re.sub(r'(<div class="sv-txt"[^>]*>\s*<h2[^>]*>)([^<>]{2,50})(</h2>)', lambda m: m.group(1) + tc(m.group(2)) + m.group(3), t)
        return t
    if rw(p, g): print('stages', p)

# CSA Z8000: the clinic types Dal listed, as a visible section under the hero
TYPES = ['Medical Clinics','Specialist Clinics','Outpatient Surgical Centres','Surgical Suites','Day Procedures and Local Anaesthesia',
         'Urgent Care','Hospitals','Endoscopy','Fertility and IVF Clinics','Infusion Clinics','Dialysis Clinics',
         'Diagnostic Imaging, MRI and CT','Hair Transplant Clinics','Chronic Pain Clinics','Dental Clinics','Pharmacies and Compounding Labs']
SEC = ('<section class="z8k-types" aria-labelledby="z8k-types-h"><div class="wrap"><header class="z8k-types-head">'
       '<h2 id="z8k-types-h">Clinics We Build to CSA Z8000</h2>'
       '<p>Every clinic where patients are examined, treated or tested. These are the ones we are asked about most.</p></header>'
       '<ul class="z8k-chips" role="list">' + ''.join(f'<li>{x}</li>' for x in TYPES) + '</ul></div></section> ')
def csa(t):
    if 'z8k-types' in t: return t
    a = '<section class="scope" aria-labelledby="scope-h"'
    assert t.count(a) == 1
    return t.replace(a, SEC + a)
rw('csa-z8000-standard/index.html', csa)
# Design: no CSA Z8000 link in the page body (Dal: "not needed" on Design)
rw('design/index.html', lambda t: t.replace(' Also see <a class="link" href="/csa-z8000-standard/">how we build to CSA Z8000</a>.', ''))
# FAQ heading: 'Common Questions' everywhere
import glob
for p in glob.glob('**/index.html', recursive=True):
    t=open(p).read(); n=t.replace('>Common questions<','>Common Questions<')
    if n!=t: open(p,'w').write(n)
