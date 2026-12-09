"""Sandy 9 Dec 2026: remove the separate Millwork page (added 4 Dec unasked; the
growth plan lists millwork as a future service). Millwork stays as a section of
Construction, per Dal's 5 Dec ask. Runs LAST, after every other apply.py."""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
B = '/medico-website'
L = r'<a href="/medico-website/millwork/"[^>]*>Millwork</a>'
REDIRECT = f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Millwork | The Medico Group</title>
<meta name="robots" content="noindex"><link rel="canonical" href="{B}/construction/">
<meta http-equiv="refresh" content="0; url={B}/construction/"></head>
<body><p>Millwork is part of our <a href="{B}/construction/">Construction</a> service.</p></body></html>
'''
n = 0
for d, _, fs in os.walk(ROOT):
    if '/.git' in d or '/_tools' in d or '/node_modules' in d: continue
    for f in fs:
        if not f.endswith('.html'): continue
        p = os.path.join(d, f); rel = os.path.relpath(p, ROOT)
        if rel == 'millwork/index.html':
            open(p, 'w').write(REDIRECT); continue
        s = open(p).read(); o = s
        s = re.sub(r'<li[^>]*>\s*' + L + r'\s*</li>', '', s)      # menu + footer list items
        s = re.sub(L, '', s)                                        # phone sheet links
        # footer services: 5 items left an orphan row on phones; All Services makes it 6 (2/2/2)
        s = re.sub(r'(<ul class="ft-svc"[^>]*>(?:(?!</ul>).)*?<a href="/medico-website/maintenance/"[^>]*>Maintenance</a></li>)(</ul>)',
                   lambda m: m.group(1) + ('' if 'ft-svc-all' in m.group(0) else
                   re.sub(r'<li([^>]*)><a href="/medico-website/maintenance/"([^>]*)>Maintenance</a></li>$',
                          r'<li\1 class="ft-svc-all"><a href="/medico-website/services/"\2>All Services</a></li>', re.search(r'<li[^>]*><a href="/medico-website/maintenance/"[^>]*>Maintenance</a></li>$', m.group(1)).group(0))) + m.group(2), s, flags=re.S)
        s = s.replace(' More on our <a class="link" href="/medico-website/millwork/">millwork</a>.', '')
        if s != o: open(p, 'w').write(s); n += 1
print('millwork off:', n, 'pages')
