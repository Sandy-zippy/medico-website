# "More <type> projects" on every project page lists only projects of that type (audit 9 Dec: Smile Plus Dentistry
# showed Freya Medical, Vida Medical and Goshen Pharmacy). Cards are reused from the existing lists; re-runnable.
import re, os, glob, html
os.chdir(os.path.join(os.path.dirname(__file__), '..', '..'))
C = 'data-astro-cid-46fmlofg'
pages = sorted(glob.glob('portfolio-2/*/index.html'))
txt = lambda m: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', m))).strip()
info, cards = {}, {}
for f in pages:
    s = open(f, encoding='utf8').read()
    url = '/medico-website/' + os.path.dirname(f) + '/'
    dl = dict(zip([txt(a) for a in re.findall(r'(?s)<dt[^>]*>(.*?)</dt>', s)], [txt(a) for a in re.findall(r'(?s)<dd[^>]*>(.*?)</dd>', s)]))
    info[url] = dl.get('Clinic type', '')
    m = re.search(r'(?s)<section class="cs-rel wrap".*?</section>', s)
    if m:
        for li in re.findall(r'(?s)<li ' + C + r'><a href="([^"]+)".*?</li>', m.group(0)):
            pass
        for li in re.finditer(r'(?s)<li ' + C + r'><a href="([^"]+)".*?</a></li>', m.group(0)):
            cards.setdefault(li.group(1), li.group(0))
TOK = {'Medical clinic': 'Medical Clinic', 'Dental clinic': 'Dental', 'Pharmacy': 'Pharmacy', 'Optometry clinic': 'Optometry',
       'Veterinary': 'Veterinary', 'Physiotherapy': 'Physiotherapy', 'Med Spa': 'Med Spa', 'Pediatrics': 'Pediatric', 'Chiro': 'Chiro'}
ARROW = re.search(r'(?s)<svg.*?</svg>', next(iter(cards.values()))).group(0)
for f in pages:  # build a card for every project that has none yet, from its own page
    url = '/medico-website/' + os.path.dirname(f) + '/'
    if url in cards: continue
    s = open(f, encoding='utf8').read()
    name = re.sub(r',[^,|]*\|.*$', '', html.unescape(re.search(r'<title>(.*?)</title>', s).group(1))).strip()
    loc = dict(re.findall(r'<dt[^>]*>([^<]*)</dt>\s*<dd[^>]*>([^<]*)', s)).get('Location', '')
    pm = re.search(r"(?s)<picture class[^>]*>.*?</picture>", s)
    if not pm or not info.get(url): continue
    pic = pm.group(0)
    pic = re.sub(r'sizes="[^"]*"', 'sizes="160px"', pic).replace('loading="eager" decoding="sync" fetchpriority="high"', 'loading="lazy" decoding="async" fetchpriority="auto"')
    pic = re.sub(r' alt="[^"]*"', ' alt', pic)
    cards[url] = (f'<li {C}><a href="{url}" {C}> <span class="rel-ph" {C}>{pic}</span> <span class="rel-name" {C}>{html.escape(name)}</span>'
                  f' <span class="rel-meta" {C}>{html.escape(loc)}</span> {ARROW} </a></li>')
DAL = ['axis-primary-care', 'smile-plus-dentistry-surrey-bc', 'woodland-veterinary-clinic-vancouver-bc', 'mishe-optometry-surrey-bc',
       'meadowcure-pharmacy-coffee-victoria-bc', 'legend-physiotherapy-and-wellness-surrey-bc']
order = sorted(cards, key=lambda u: (u.split('/')[-2] not in DAL, list(cards).index(u)))  # Dal's six lead, then the site's order
missing, changed = [], 0
for f in pages:
    s = open(f, encoding='utf8').read()
    m = re.search(r'(?s)(<section class="cs-rel wrap"[^>]*> <h2 id="rel-h" ' + C + r'>More (.+?) projects\.</h2> <ul role="list" ' + C + r'>)(.*?)(</ul>)', s)
    if not m: continue
    tok = TOK.get(m.group(2))
    if not tok: missing.append((f, m.group(2))); continue
    me = '/medico-website/' + os.path.dirname(f) + '/'
    same = [u for u in order if u != me and tok.lower() in info.get(u, '').lower()]
    same.sort(key=lambda u: not info[u].lower().startswith(tok.lower()))  # primary type first
    pick = same[:3]
    if not pick: missing.append((f, 'no same-type cards')); continue
    new = m.group(1) + ''.join(cards[u] for u in pick) + m.group(4)
    if new != m.group(0):
        s = s[:m.start()] + new + s[m.end():]; open(f, 'w', encoding='utf8').write(s); changed += 1
    print(f'{os.path.dirname(f)[12:50]:38} {info[me][:26]:26} -> ' + ', '.join(u.split('/')[-2][:22] for u in pick))
print('changed', changed, 'skipped', missing, 'cards', len(cards), 'projects', len(info))
