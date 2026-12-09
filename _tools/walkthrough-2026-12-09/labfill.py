"""Labs hub: 'The numbers each room is built to' (facts already sourced on the Clean Room sub-pages: NAPRA, CPBC).
Compounding Lab: rail steps + 'Coastal Care came back' get one line each (facts from this site's own project pages).
Idempotent. Run after substance.py (reuses its zs-sb CSS)."""
import re, os
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SB = open(os.path.join(os.path.dirname(__file__), 'substance.py')).read()
CSS = eval('(' + re.search(r"CSS = \((.*?)\n '</style>'\)", SB, re.S).group(1) + "\n '</style>')")
B = '/medico-website/pharmacy-clean-rooms/'
NS = 'https://www.napra.ca/wp-content/uploads/2024/03/NAPRA-Mdl-Stnds-Pharmacy-Compounding-Hazardous-Sterile-Preparations-Sep-2016-Revised-b.pdf'
NN = 'https://www.napra.ca/wp-content/uploads/2022/09/NAPRA-Mdl-Stnds-Pharmacy-Compounding-Nonsterile-Preparations-EN-March-2018-CLAR-Jan-2022.pdf'
NST = 'https://www.napra.ca/wp-content/uploads/2024/03/NAPRA-Mdl-Stnds-Pharmacy-Compounding-Non-Hazardous-Sterile-Preparations-EN-Nov-2015-Revised-Nov-2016.pdf'
CP = 'https://library.bcpharmacists.org/5_Programs/5-2_PRP/5287-PRP_Sterile_Compounding_Review.pdf'
POD = 'https://library.bcpharmacists.org/6_Resources/6-1_Provincial_Legislation/5082-PODSA_Bylaws.pdf'
T = [
 ('Sterile Clean Room', 'An <em>ISO 7</em> room with HEPA supply air, held positive. Its anteroom is <em>ISO 8</em> at <em>+5 Pa</em> or more.', 'sterile-compounding/', 'Sterile compounding rooms'),
 ('Hazardous Clean Room', 'Negative, at least <em>2.5 Pa</em> below a positive <em>ISO 7</em> anteroom. <em>30 air changes</em> an hour in both, exhausted outside low on the walls.', 'hazardous-compounding/', 'Hazardous compounding rooms'),
 ('Non-sterile rooms', '<em>Level A</em>: its own space with a hot and cold sink close by. <em>Level C</em>: a separate negative room vented through HEPA, with a hood and an eyewash.', 'non-sterile-compounding-lab/', 'Non-sterile Compounding Labs'),
 ('No water in the Clean Room', 'Sinks, drains and water sources stay out of the Clean Room. They belong in the anteroom.', 'sterile-compounding/', 'Sterile compounding rooms'),
 ('Hoods that run all day', 'Hazardous work uses a Class II or III biological safety cabinet or an isolator, running <em>24 hours a day</em>.', 'hazardous-compounding/', 'Hazardous compounding rooms'),
 ('Tested twice a year', 'Hoods certified and particle counts taken every <em>6 months</em>. Pressure gauges calibrated every year.', 'certification-commissioning/', 'Certification and handover'),
]
tiles = ''.join('<li><b>%02d</b><h3>%s</h3><p>%s</p><a class="sb-more" href="%s%s">%s</a></li>' % (i + 1, a, b, B, u, l) for i, (a, b, u, l) in enumerate(T))
HUB = ('<section class="sb mist" aria-labelledby="sr-h"><div class="wrap">'
 '<p class="sb-k">In the standard</p><h2 id="sr-h">The numbers each room is built to.</h2>'
 '<p class="sb-lead">BC makes the NAPRA sterile compounding standards mandatory through the College of Pharmacists’ bylaws. These are the figures the rooms are designed, balanced and certified to.</p>'
 '<ul class="sb-grid">' + tiles + '</ul>'
 '<p class="sb-src">Sources: <a href="%s" rel="noopener">NAPRA, Hazardous sterile preparations</a> · <a href="%s" rel="noopener">NAPRA, Non-hazardous sterile preparations</a> · '
 '<a href="%s" rel="noopener">NAPRA, Non-sterile preparations</a> · <a href="%s" rel="noopener">CPBC, Sterile compounding review</a> · <a href="%s" rel="noopener">CPBC, PODSA Bylaws</a></p>'
 '</div></section>') % (NS, NST, NN, CP, POD)
MORE = '<style id="zs-more">.sb-grid .sb-more{margin-top:auto;padding-top:6px;font:600 .9rem/1.3 var(--display);color:#1A73BB;text-decoration:none}.sb-grid .sb-more::after{content:" →"}.sb-grid .sb-more:hover{text-decoration:underline}</style>'

f = os.path.join(R, 'pharmacy-clean-rooms', 'index.html')
s = open(f).read()
s = re.sub(r'<!--sr-start-->.*?<!--sr-end-->', '', s, flags=re.S)
i = s.find('What we build</h2>'); j = s.rfind('<section', 0, i)
s = s[:j] + '<!--sr-start-->' + HUB + '<!--sr-end-->' + s[j:]
if 'zs-sb' not in s: s = s.replace('</head>', CSS + '</head>', 1)
if 'zs-more' not in s: s = s.replace('</head>', MORE + '</head>', 1)
open(f, 'w').write(s); print('hub ok')

f = os.path.join(R, 'pharmacy-clean-rooms', 'projects', 'coastal-care-compounding-lab', 'index.html')
s = open(f).read()
RAIL = [('Slab and drains', 'Done. The floor the pod stands on.'),
        ('Pod set', 'Done. Mecart’s seven rooms are standing.'),
        ('Mezzanine steel, ducts and exhaust', 'December 2026. The air handler goes up on the new steel.'),
        ('Commissioning', 'Every fan, damper and alarm tested against the design.'),
        ('Certification', 'An independent certifier tests air changes, pressures, filters and hoods against NAPRA.'),
        ('College of Pharmacists inspection', 'The College inspects before the first preparation is made.')]
ra = s.find('<ol class="lx-rail"'); rb = s.find('</ol>', ra); seg = s[ra:rb]
for b, t in RAIL:
    seg = re.sub(r'(<b[^>]*>%s</b>)(<span[^>]*>[^<]*</span>)?' % re.escape(b), lambda m: m.group(1) + '<span>%s</span>' % t, seg, count=1)
s = s[:ra] + seg + s[rb:]
s = re.sub(r'(<p class="y y20"[^>]*><b[^>]*>2020</b>).*?</p>',
  lambda m: m.group(1) + ' One <a href="/medico-website/pharmacy-clean-rooms/projects/coastal-care-sterile-suite/">sterile suite</a>.<small>A Clean Room, two anterooms, 30 air changes an hour, interlocked doors.</small></p>', s, count=1, flags=re.S)
s = re.sub(r'(<p class="y y26"[^>]*><b[^>]*>2026</b>).*?</p>',
  lambda m: m.group(1) + ' Seven rooms.<small>Sterile and hazardous Clean Rooms, two non-sterile rooms, their anterooms and one garbing room, in a single pod.</small></p>', s, count=1, flags=re.S)
if 'zs-y' not in s:
    s = s.replace('</head>', '<style id="zs-y">.lx-again-copy .y small{display:block;margin-top:6px;font:400 1rem/1.5 var(--body-font,inherit);color:inherit;opacity:.78;max-width:34ch}</style></head>', 1)
open(f, 'w').write(s); print('lab ok', s.count('<small>A Clean Room'), s.count('Done. Trenched'))
