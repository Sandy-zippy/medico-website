"""Design: 'What you hold at the end of each stage' (deliverables; permit facts sourced, read 9 Dec). Idempotent, reuses zs-sb CSS."""
import re, os
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SB = open(os.path.join(os.path.dirname(__file__), 'substance.py')).read()
CSS = eval('(' + re.search(r"CSS = \((.*?)\n '</style>'\)", SB, re.S).group(1) + "\n '</style>')")
T = [('Planning', 'A site check against city zoning, a test-fit layout in your unit and a first budget, before you commit to the lease.'),
     ('Space planning', 'A floor plan with every room, the patient route from door to exam room, and where the team works out of sight.'),
     ('Architectural design', 'Schematic drawings you sign off, then a tender set every trade can price and build from.'),
     ('Interior design', '3D renderings, a finish schedule and a lighting plan, room by room, so nothing is picked on site.'),
     ('Engineering', 'Mechanical, electrical and plumbing drawings. In Surrey, electrical work in patient care areas needs an <em>electrical engineer’s drawings</em>.'),
     ('Permits', 'Permit drawings submitted and followed through to approval. In Vancouver, <em>moving walls, plumbing or wiring</em> needs a permit.')]
tiles = ''.join('<li><b>%02d</b><h3>%s</h3><p>%s</p></li>' % (i + 1, a, b) for i, (a, b) in enumerate(T))
BLK = ('<section class="sb mist" aria-labelledby="sr-h"><div class="wrap">'
 '<p class="sb-k">What you get</p><h2 id="sr-h">What you hold at the end of each stage.</h2>'
 '<p class="sb-lead">Every stage ends with something on paper you can keep, check and take to your lender, your landlord or your city.</p>'
 '<ul class="sb-grid">' + tiles + '</ul>'
 '<p class="sb-note">BC’s College of Physicians and Surgeons points new procedure clinics to CSA Z8000, the Canadian standard for healthcare buildings. We design every clinic with it open on the desk.</p>'
 '<p class="sb-src">Sources: <a href="https://www.surrey.ca/renovating-building-development/building/commercial-building-permits/tenant-and-landlord-improvement-building-permit" rel="noopener">City of Surrey, Tenant improvement building permit</a> · '
 '<a href="https://vancouver.ca/home-property-development/when-you-need-a-permit.aspx" rel="noopener">City of Vancouver, When you need a permit</a> · '
 '<a href="https://www.cpsbc.ca/files/pdf/NH-New-Facility-Pre-construction.pdf" rel="noopener">CPSBC, Non-hospital facility pre-construction</a></p>'
 '</div></section>')
f = os.path.join(R, 'design', 'index.html'); s = open(f).read()
s = re.sub(r'<!--sr-start-->.*?<!--sr-end-->', '', s, flags=re.S)
i = s.find('What design covers</h2>'); j = s.rfind('<section', 0, i)
s = s[:j] + '<!--sr-start-->' + BLK + '<!--sr-end-->' + s[j:]
if 'zs-sb' not in s: s = s.replace('</head>', CSS + '</head>', 1)
open(f, 'w').write(s); print(s.count('sr-start'))
# Row photos paint ~624 css px wide at desktop; sizes said 40vw (576 px), so the browser picked a file the gate read as upscaled.
s = open(f).read(); s = s.replace('sizes="(min-width: 900px) 40vw, 100vw"', 'sizes="(min-width: 900px) 640px, 100vw"'); open(f, 'w').write(s)
